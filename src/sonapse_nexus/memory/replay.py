"""NEXUS-MEMORY: Storage-matched constrained continual replay with encoder-version safety."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import torch


def _pool_8x8_to_4x4(x: np.ndarray) -> np.ndarray:
    """Compresses 64-float 8x8 observation to 16-float 4x4 mean-pooled representation."""
    if x.shape[-1] == 64:
        return x.reshape(-1, 4, 2, 4, 2).mean(axis=(2, 4)).reshape(-1, 16).astype(np.float32)
    # Generic 4x strided block average
    d = x.shape[-1]
    k = max(1, d // 4)
    out = np.array([x[..., i * 4 : (i + 1) * 4].mean(axis=-1) for i in range(k)]).T
    return out.astype(np.float32)


def _unpool_4x4_to_8x8(z: np.ndarray, target_dim: int = 64) -> np.ndarray:
    if z.shape[-1] == 16 and target_dim == 64:
        return np.repeat(np.repeat(z.reshape(-1, 4, 4), 2, axis=1), 2, axis=2).reshape(-1, 64).astype(np.float32)
    reps = int(np.ceil(target_dim / z.shape[-1]))
    return np.repeat(z, reps, axis=-1)[..., :target_dim].astype(np.float32)


@dataclass
class ReplayEntry:
    kind: str  # "raw" | "compressed"
    payload: np.ndarray  # shape (D,) or (D_comp,)
    original_dim: int
    label: int
    task_id: int
    error_priority: float
    latent_cache: Optional[np.ndarray] = None
    encoder_version: Optional[str] = None
    intervention_tag: Optional[str] = None

    def float_cost(self) -> int:
        return int(self.payload.size)


class ConstrainedReplayMemory:
    """Persistent replay memory strictly bounded by float budget and encoder-version checks."""

    VALID_STRATEGIES = (
        "none",
        "uniform",
        "reservoir",
        "prioritised",
        "diversity",
        "error_aware",
        "compressed",
    )

    def __init__(
        self,
        max_floats: int = 1280,
        strategy: str = "none",
        replay_fraction: float = 0.50,
        seed: int = 42,
    ) -> None:
        if strategy not in self.VALID_STRATEGIES:
            raise ValueError(f"Unsupported replay strategy '{strategy}'.")
        self.max_floats = max(0, int(max_floats))
        self.strategy = strategy
        self.replay_fraction = float(np.clip(replay_fraction, 0.0, 0.85))
        self.rng = np.random.default_rng(int(seed))
        self.entries: List[ReplayEntry] = []
        self.class_gaussians: Dict[Tuple[int, int], Tuple[np.ndarray, np.ndarray]] = {}
        self.total_seen: int = 0
        self.current_encoder_version: Optional[str] = None
        self.stale_latent_invalidations: int = 0
        self.replay_batches_served: int = 0

    def is_active(self) -> bool:
        return self.strategy != "none" and self.max_floats > 0 and len(self.entries) > 0

    def floats_used(self) -> int:
        entry_floats = sum(e.float_cost() for e in self.entries)
        gauss_floats = sum(int(m.size + v.size) for m, v in self.class_gaussians.values())
        return int(entry_floats + gauss_floats)

    def activate(self, strategy: str = "compressed", max_floats: Optional[int] = None) -> None:
        if strategy not in self.VALID_STRATEGIES:
            raise ValueError(f"Unknown strategy '{strategy}'")
        self.strategy = strategy
        if max_floats is not None:
            self.max_floats = int(max_floats)
        self._enforce_budget()

    def on_encoder_updated(self, model: Any) -> int:
        """Invalidates or migrates cached latent embeddings when NEXUS-CORE topology/encoder mutates."""
        new_ver = model.encoder_version_hash() if hasattr(model, "encoder_version_hash") else None
        invalidated = 0
        if self.current_encoder_version is not None and new_ver != self.current_encoder_version:
            for e in self.entries:
                if e.latent_cache is not None and e.encoder_version != new_ver:
                    e.latent_cache = None
                    e.encoder_version = None
                    invalidated += 1
        self.current_encoder_version = new_ver
        self.stale_latent_invalidations += invalidated
        return invalidated

    def get_latent(self, entry: ReplayEntry) -> Optional[np.ndarray]:
        """Safe accessor: refuses to return latent representations from an outdated encoder version."""
        if entry.latent_cache is None:
            return None
        if self.current_encoder_version is not None and entry.encoder_version != self.current_encoder_version:
            raise RuntimeError(
                f"Stale latent access blocked: entry encoder '{entry.encoder_version}' != current '{self.current_encoder_version}'"
            )
        return entry.latent_cache

    def record_batch(
        self,
        x: torch.Tensor,
        y: torch.Tensor,
        task_id: int,
        per_sample_loss: Optional[torch.Tensor] = None,
        latents: Optional[torch.Tensor] = None,
        encoder_version: Optional[str] = None,
        intervention_tag: Optional[str] = None,
    ) -> None:
        if self.max_floats <= 0:
            return
        if encoder_version is not None:
            self.current_encoder_version = encoder_version

        x_np = x.detach().cpu().numpy().astype(np.float32)
        y_np = y.detach().cpu().numpy().astype(int)
        losses_np = (
            per_sample_loss.detach().cpu().numpy().astype(float)
            if per_sample_loss is not None
            else np.ones(len(x_np), dtype=float)
        )
        lat_np = latents.detach().cpu().numpy().astype(np.float32) if latents is not None else None

        # Subsample up to 8 candidates per batch to keep CPU insertion O(1)
        order = np.argsort(losses_np)[::-1] if self.strategy in ("prioritised", "error_aware") else self.rng.permutation(len(x_np))
        for idx in order[:8]:
            self.total_seen += 1
            xi = x_np[idx]
            yi = int(y_np[idx])
            err = float(losses_np[idx])
            if self.strategy == "compressed":
                comp = _pool_8x8_to_4x4(xi[None])[0]
                entry = ReplayEntry(
                    kind="compressed",
                    payload=comp,
                    original_dim=int(xi.shape[-1]),
                    label=yi,
                    task_id=int(task_id),
                    error_priority=err,
                    latent_cache=lat_np[idx] if lat_np is not None else None,
                    encoder_version=encoder_version,
                    intervention_tag=intervention_tag,
                )
            else:
                entry = ReplayEntry(
                    kind="raw",
                    payload=xi.copy(),
                    original_dim=int(xi.shape[-1]),
                    label=yi,
                    task_id=int(task_id),
                    error_priority=err,
                    latent_cache=lat_np[idx] if lat_np is not None else None,
                    encoder_version=encoder_version,
                    intervention_tag=intervention_tag,
                )

            if self.strategy == "reservoir" and self.floats_used() + entry.float_cost() > self.max_floats and len(self.entries) > 0:
                j = int(self.rng.integers(0, self.total_seen))
                if j < len(self.entries):
                    self.entries[j] = entry
            else:
                self.entries.append(entry)

        self._enforce_budget()

    def _enforce_budget(self) -> None:
        while self.floats_used() > self.max_floats and len(self.entries) > 0:
            if self.strategy in ("prioritised", "error_aware"):
                # Drop lowest-error entry while preserving class diversity where possible
                drop_idx = int(np.argmin([e.error_priority for e in self.entries]))
            elif self.strategy == "diversity" and len(self.entries) >= 4:
                vecs = np.array(
                    [
                        (e.payload if e.kind == "raw" else _unpool_4x4_to_8x8(e.payload[None], e.original_dim)[0])
                        for e in self.entries
                    ]
                )
                norms = vecs / (np.linalg.norm(vecs, axis=-1, keepdims=True) + 1e-8)
                sim = norms @ norms.T
                np.fill_diagonal(sim, -1.0)
                # Drop one of the two most redundant items
                drop_idx = int(np.argmax(sim.max(axis=1)))
            else:
                # Class-balanced uniform eviction (evict from most populated class)
                counts: Dict[int, List[int]] = {}
                for i, e in enumerate(self.entries):
                    counts.setdefault(e.label, []).append(i)
                biggest_cls = max(counts.values(), key=len)
                drop_idx = int(biggest_cls[int(self.rng.integers(len(biggest_cls)))])
            self.entries.pop(drop_idx)

    def sample(self, k: int, device: torch.device = torch.device("cpu")) -> Optional[Tuple[torch.Tensor, torch.Tensor]]:
        if not self.is_active() or k <= 0:
            return None
        n = len(self.entries)
        if self.strategy in ("prioritised", "error_aware"):
            weights = np.array([max(1e-4, e.error_priority) for e in self.entries], dtype=float)
            probs = weights / weights.sum()
            idxs = self.rng.choice(n, size=k, replace=(k > n), p=probs)
        else:
            idxs = self.rng.choice(n, size=k, replace=True)

        xs: List[np.ndarray] = []
        ys: List[int] = []
        for idx in idxs:
            e = self.entries[int(idx)]
            if e.kind == "compressed":
                xi = _unpool_4x4_to_8x8(e.payload[None], e.original_dim)[0]
            else:
                xi = e.payload
            xs.append(xi)
            ys.append(e.label)
        self.replay_batches_served += 1
        return (
            torch.tensor(np.asarray(xs, dtype=np.float32), device=device),
            torch.tensor(np.asarray(ys, dtype=np.int64), device=device),
        )

    def mix_with_batch(
        self, x_cur: torch.Tensor, y_cur: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        if not self.is_active():
            return x_cur, y_cur
        k = max(1, int(round(len(x_cur) * self.replay_fraction)))
        sampled = self.sample(k, device=x_cur.device)
        if sampled is None:
            return x_cur, y_cur
        mx, my = sampled
        keep = max(1, len(x_cur) - k)
        return torch.cat([x_cur[:keep], mx], dim=0), torch.cat([y_cur[:keep], my], dim=0)

    def snapshot(self) -> Dict[str, Any]:
        return {
            "max_floats": self.max_floats,
            "strategy": self.strategy,
            "replay_fraction": self.replay_fraction,
            "entries": deepcopy(self.entries),
            "class_gaussians": deepcopy(self.class_gaussians),
            "total_seen": self.total_seen,
            "current_encoder_version": self.current_encoder_version,
            "stale_latent_invalidations": self.stale_latent_invalidations,
        }

    def restore(self, snap: Dict[str, Any]) -> None:
        self.max_floats = int(snap["max_floats"])
        self.strategy = str(snap["strategy"])
        self.replay_fraction = float(snap["replay_fraction"])
        self.entries = deepcopy(snap["entries"])
        self.class_gaussians = deepcopy(snap["class_gaussians"])
        self.total_seen = int(snap["total_seen"])
        self.current_encoder_version = snap["current_encoder_version"]
        self.stale_latent_invalidations = int(snap["stale_latent_invalidations"])

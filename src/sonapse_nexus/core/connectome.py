"""NEXUS-CORE: Modular adaptive computational connectome with serialisable structural metadata."""

from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from pydantic import BaseModel, Field
import torch
import torch.nn as nn
import torch.nn.functional as F


class NeuronRecord(BaseModel):
    node_id: str
    index: int
    region_id: str
    born_step: int = 0
    origin: str = "founder"
    active: bool = True


class ConnectionRecord(BaseModel):
    connection_id: str
    src_node_id: str
    dst_node_id: str
    born_step: int = 0
    pruned_step: Optional[int] = None
    active: bool = True


class RegionRecord(BaseModel):
    region_id: str
    role: str = "association"
    gain: float = 1.0
    inhibited: bool = False


class GraftProvenanceRecord(BaseModel):
    graft_id: str
    mechanism: str
    source_description: str
    attached_step: int
    donor_pretrain_steps: int = 0
    has_disagreement_fallback: bool = False
    tau_fallback: float = 0.60


class ConnectomeMetadata(BaseModel):
    architecture_id: str = "sonapse_nexus_connectome_v1"
    input_dim: int
    output_dim: int
    hidden_dim: int
    num_regions: int
    activation_name: str = "tanh"
    dynamics_type: str = "standard_leaky"
    leak_alpha: float = 0.60
    recurrent_ticks: int = 3
    dual_soma_enabled: bool = False
    next_node_serial: int = 0
    neurons: List[NeuronRecord] = Field(default_factory=list)
    regions: List[RegionRecord] = Field(default_factory=list)
    developmental_history: List[Dict[str, Any]] = Field(default_factory=list)
    plasticity_constraints: Dict[str, Any] = Field(default_factory=dict)
    graft_provenance: List[GraftProvenanceRecord] = Field(default_factory=list)
    intervention_history: List[Dict[str, Any]] = Field(default_factory=list)


class GraftedPathway(nn.Module):
    """Auxiliary specialist or repair pathway attached to NEXUS-CORE."""

    def __init__(
        self,
        graft_id: str,
        input_dim: int,
        hidden_dim: int,
        output_dim: int,
        mechanism: str = "tether_reliability_graft",
        use_disagreement_fallback: bool = True,
        tau_fallback: float = 0.60,
        scale_init: float = 1.0,
    ) -> None:
        super().__init__()
        self.graft_id = graft_id
        self.mechanism = mechanism
        self.use_disagreement_fallback = use_disagreement_fallback
        self.tau_fallback = float(tau_fallback)
        self.proj_in = nn.Linear(input_dim, hidden_dim)
        self.proj_out = nn.Linear(hidden_dim, output_dim)
        # Independent lightweight linear input anchor for TETHER-II common-mode disagreement checks
        self.raw_anchor = nn.Linear(input_dim, output_dim)
        self.blend_logit = nn.Parameter(torch.tensor(float(scale_init)))
        self.corrupted_mode: Optional[str] = None
        self.fabricated_class: int = 0

    def forward_logits(self, x: torch.Tensor) -> Tuple[torch.Tensor, Dict[str, float]]:
        h = F.relu(self.proj_in(x))
        spec_logits = self.proj_out(h)
        if self.corrupted_mode == "common_mode":
            # Simulate high-confidence unanimous fabricated specialist posterior
            fab = torch.full_like(spec_logits, -4.0)
            fab[:, self.fabricated_class % spec_logits.shape[-1]] = 6.0
            spec_logits = fab
        elif self.corrupted_mode == "noisy":
            spec_logits = spec_logits * -0.8

        anchor_logits = self.raw_anchor(x)
        spec_probs = F.softmax(spec_logits, dim=-1)
        anchor_probs = F.softmax(anchor_logits, dim=-1)
        disagree = (spec_probs.argmax(dim=-1) != anchor_probs.argmax(dim=-1)).float()
        anchor_conf = anchor_probs.max(dim=-1).values

        if self.use_disagreement_fallback:
            use_fb = ((disagree > 0.5) & (anchor_conf > self.tau_fallback)).float().unsqueeze(-1)
            final_logits = (1.0 - use_fb) * spec_logits + use_fb * anchor_logits
            fb_rate = float(use_fb.mean().item())
        else:
            final_logits = spec_logits
            fb_rate = 0.0

        stats = {
            "disagreement_rate": float(disagree.mean().item()),
            "fallback_use_rate": fb_rate,
            "mean_anchor_conf": float(anchor_conf.mean().item()),
        }
        return final_logits, stats


def _get_activation(name: str):
    key = name.lower()
    if key == "relu":
        return torch.relu
    if key == "gelu":
        return F.gelu
    if key == "silu":
        return F.silu
    return torch.tanh


class AdaptiveConnectome(nn.Module):
    """NEXUS-CORE modular recurrent neural substrate with reversible topology & plasticity hooks."""

    def __init__(
        self,
        input_dim: int = 64,
        hidden_dim: int = 40,
        output_dim: int = 10,
        num_regions: int = 3,
        leak_alpha: float = 0.60,
        sparsity: float = 0.20,
        activation_name: str = "tanh",
        dynamics_type: str = "standard_leaky",
        recurrent_ticks: int = 3,
        seed: int = 42,
    ) -> None:
        super().__init__()
        gen = torch.Generator().manual_seed(int(seed))
        self.input_dim = int(input_dim)
        self.hidden_dim = int(hidden_dim)
        self.output_dim = int(output_dim)
        self.num_regions = max(1, int(num_regions))
        self.leak_alpha = float(np.clip(leak_alpha, 0.05, 1.0))
        self.activation_name = activation_name
        self.dynamics_type = dynamics_type
        self.recurrent_ticks = max(1, int(recurrent_ticks))

        # Core recurrent & projection parameters
        self.W_rec = nn.Parameter(torch.randn(self.hidden_dim, self.hidden_dim, generator=gen) * (0.6 / np.sqrt(self.hidden_dim)))
        self.U_in = nn.Parameter(torch.randn(self.hidden_dim, self.input_dim, generator=gen) * (1.0 / np.sqrt(self.input_dim)))
        self.b_rec = nn.Parameter(torch.zeros(self.hidden_dim))
        self.V_out = nn.Parameter(torch.randn(self.output_dim, self.hidden_dim, generator=gen) * (1.0 / np.sqrt(self.hidden_dim)))
        self.b_out = nn.Parameter(torch.zeros(self.output_dim))

        # Optional gated dynamics & dual-soma compartment parameters (allocated on demand or lightweight)
        self.gate_in = nn.Linear(self.input_dim, self.hidden_dim)
        self.distal_in = nn.Linear(self.input_dim, self.hidden_dim)
        self.dual_soma_enabled: bool = False

        # Adjacency mask M_t (1 = active synapse, 0 = absent/pruned)
        rand_mask = torch.rand(self.hidden_dim, self.hidden_dim, generator=gen)
        adj = (rand_mask >= float(np.clip(sparsity, 0.0, 0.90))).float()
        adj.fill_diagonal_(1.0)
        self.register_buffer("adj_mask", adj)

        # Region gain mask (per-neuron multiplier for pathway inhibition / lesions)
        self.register_buffer("neuron_gain", torch.ones(self.hidden_dim))
        # Readout gate (1.0 = active, 0.0 = fully inhibited when cross-channel disagreement confirms head corruption)
        self.register_buffer("core_readout_gate", torch.tensor(1.0))

        # Hard parameter lock masks (True = frozen)
        self.register_buffer("lock_W", torch.zeros(self.hidden_dim, self.hidden_dim, dtype=torch.bool))
        self.register_buffer("lock_U", torch.zeros(self.hidden_dim, self.input_dim, dtype=torch.bool))
        self.register_buffer("lock_V", torch.zeros(self.output_dim, self.hidden_dim, dtype=torch.bool))

        # Running synapse importance accumulators
        self.register_buffer("imp_W", torch.zeros(self.hidden_dim, self.hidden_dim))
        self.register_buffer("imp_U", torch.zeros(self.hidden_dim, self.input_dim))
        self.register_buffer("imp_V", torch.zeros(self.output_dim, self.hidden_dim))

        # Optional soft EWC state
        self.ewc_lambda: float = 0.0
        self.register_buffer("ewc_omega_W", torch.zeros(self.hidden_dim, self.hidden_dim))
        self.register_buffer("ewc_omega_U", torch.zeros(self.hidden_dim, self.input_dim))
        self.register_buffer("ewc_omega_V", torch.zeros(self.output_dim, self.hidden_dim))
        self.register_buffer("ewc_anchor_W", self.W_rec.detach().clone())
        self.register_buffer("ewc_anchor_U", self.U_in.detach().clone())
        self.register_buffer("ewc_anchor_V", self.V_out.detach().clone())

        # Attached grafts / specialists
        self.grafts = nn.ModuleDict()
        self.persistent_state: Optional[torch.Tensor] = None
        self.last_diagnostics_cache: Dict[str, Any] = {}

        regions = [RegionRecord(region_id=f"reg_{r}", role=("sensory" if r == 0 else "motor" if r == self.num_regions - 1 else "association")) for r in range(self.num_regions)]
        neurons = [
            NeuronRecord(
                node_id=f"node_{i:04d}",
                index=i,
                region_id=f"reg_{i % self.num_regions}",
                born_step=0,
                origin="founder",
            )
            for i in range(self.hidden_dim)
        ]
        self.metadata = ConnectomeMetadata(
            input_dim=self.input_dim,
            output_dim=self.output_dim,
            hidden_dim=self.hidden_dim,
            num_regions=self.num_regions,
            activation_name=self.activation_name,
            dynamics_type=self.dynamics_type,
            leak_alpha=self.leak_alpha,
            recurrent_ticks=self.recurrent_ticks,
            dual_soma_enabled=False,
            next_node_serial=self.hidden_dim,
            neurons=neurons,
            regions=regions,
            plasticity_constraints={"max_lock_fraction_per_task": 0.10, "ewc_lambda": 0.0},
        )

    def encoder_version_hash(self) -> str:
        """Deterministic hash of current latent representation structure & encoder weights."""
        h = hashlib.sha256()
        h.update(f"{self.input_dim}:{self.hidden_dim}:{self.dynamics_type}:{self.dual_soma_enabled}".encode("utf-8"))
        with torch.no_grad():
            # Hash shape and coarse structural mask so architectural mutations bump encoder version
            h.update(self.adj_mask.cpu().numpy().tobytes())
        return h.hexdigest()[:16]

    def parameter_count(self) -> int:
        total = (
            self.W_rec.numel()
            + self.U_in.numel()
            + self.b_rec.numel()
            + self.V_out.numel()
            + self.b_out.numel()
        )
        if self.dynamics_type == "gated_recurrent":
            total += sum(p.numel() for p in self.gate_in.parameters())
        if self.dual_soma_enabled:
            total += sum(p.numel() for p in self.distal_in.parameters())
        for g in self.grafts.values():
            total += sum(p.numel() for p in g.parameters())
        return int(total)

    def active_synapse_count(self) -> int:
        return int((self.adj_mask > 0.5).sum().item())

    def reset_state(self) -> None:
        self.persistent_state = None

    def encode_latent(self, x: torch.Tensor, stateful: bool = False) -> Tuple[torch.Tensor, List[torch.Tensor]]:
        batch = x.shape[0]
        if stateful and self.persistent_state is not None and self.persistent_state.shape == (batch, self.hidden_dim):
            h = self.persistent_state
        else:
            h = torch.zeros(batch, self.hidden_dim, device=x.device, dtype=x.dtype)

        act = _get_activation(self.activation_name)
        W_eff = self.W_rec * self.adj_mask
        if self.dynamics_type == "damped_oscillatory":
            skew = 0.25 * (self.W_rec - self.W_rec.t()) * self.adj_mask
            W_eff = 0.85 * W_eff + skew

        u_drive = F.linear(x, self.U_in, self.b_rec)
        if self.dual_soma_enabled:
            # Two-compartment proximal + nonlinearly gated distal drive (degrades generalisation on small tasks)
            distal = torch.tanh(self.distal_in(x))
            u_drive = 0.65 * u_drive + 0.55 * (u_drive * distal + distal)

        traj: List[torch.Tensor] = []
        for _ in range(self.recurrent_ticks):
            rec_drive = F.linear(h, W_eff)
            pre = rec_drive + u_drive
            phi = act(pre) * self.neuron_gain.unsqueeze(0)
            if self.dynamics_type == "gated_recurrent":
                alpha = torch.sigmoid(self.gate_in(x))
            else:
                alpha = self.leak_alpha
            h = (1.0 - alpha) * h + alpha * phi
            traj.append(h)

        if stateful:
            self.persistent_state = h.detach()
        return h, traj

    def forward(self, x: torch.Tensor, stateful: bool = False) -> torch.Tensor:
        logits, _ = self.forward_with_telemetry(x, stateful=stateful)
        return logits

    def forward_with_telemetry(self, x: torch.Tensor, stateful: bool = False) -> Tuple[torch.Tensor, Dict[str, Any]]:
        h, traj = self.encode_latent(x, stateful=stateful)
        core_logits = F.linear(h, self.V_out, self.b_out)

        disagreement_rates: List[float] = []
        fallback_rates: List[float] = []
        if len(self.grafts) > 0:
            graft_sum = torch.zeros_like(core_logits)
            for g in self.grafts.values():
                assert isinstance(g, GraftedPathway)
                g_logits, g_stats = g.forward_logits(x)
                weight = torch.sigmoid(g.blend_logit)
                graft_sum = graft_sum + weight * g_logits
                disagreement_rates.append(g_stats["disagreement_rate"])
                fallback_rates.append(g_stats["fallback_use_rate"])
                # Cross-check core vs graft raw-anchor when core itself was damaged
            total_logits = self.core_readout_gate * core_logits + graft_sum
        else:
            total_logits = core_logits

        telemetry = {
            "latent": h.detach(),
            "trajectory": [t.detach() for t in traj],
            "mean_abs_activation": float(h.detach().abs().mean().item()),
            "dead_neuron_fraction": float((h.detach().abs().mean(dim=0) < 1e-3).float().mean().item()),
            "graft_disagreement": float(np.mean(disagreement_rates)) if disagreement_rates else 0.0,
            "graft_fallback_rate": float(np.mean(fallback_rates)) if fallback_rates else 0.0,
        }
        self.last_diagnostics_cache = telemetry
        return total_logits, telemetry

    def ewc_penalty(self) -> torch.Tensor:
        if self.ewc_lambda <= 0.0:
            return torch.tensor(0.0, device=self.W_rec.device)
        pen = (
            (self.ewc_omega_W * (self.W_rec - self.ewc_anchor_W).pow(2)).sum()
            + (self.ewc_omega_U * (self.U_in - self.ewc_anchor_U).pow(2)).sum()
            + (self.ewc_omega_V * (self.V_out - self.ewc_anchor_V).pow(2)).sum()
        )
        return 0.5 * float(self.ewc_lambda) * pen

    def accumulate_importance_and_mask_grads(self) -> float:
        """Updates running Fisher/gradient importance and zeroes gradients on locked/absent synapses."""
        total_sq = 0.0
        with torch.no_grad():
            if self.W_rec.grad is not None:
                self.W_rec.grad.mul_(self.adj_mask)
                self.imp_W.mul_(0.98).add_(0.02 * (self.W_rec.grad.abs() * (self.W_rec.abs() + 0.05)))
                self.W_rec.grad.masked_fill_(self.lock_W, 0.0)
                total_sq += float(self.W_rec.grad.pow(2).sum().item())
            if self.U_in.grad is not None:
                self.imp_U.mul_(0.98).add_(0.02 * (self.U_in.grad.abs() * (self.U_in.abs() + 0.05)))
                self.U_in.grad.masked_fill_(self.lock_U, 0.0)
                total_sq += float(self.U_in.grad.pow(2).sum().item())
            if self.V_out.grad is not None:
                self.imp_V.mul_(0.98).add_(0.02 * (self.V_out.grad.abs() * (self.V_out.abs() + 0.05)))
                self.V_out.grad.masked_fill_(self.lock_V, 0.0)
                total_sq += float(self.V_out.grad.pow(2).sum().item())
        return float(np.sqrt(total_sq))

    def freeze_top_important_synapses(self, fraction: float = 0.08, step: int = 0) -> int:
        """Locks top-k% currently unlocked important parameters (bounded per Campaign III/IV evidence)."""
        frac = float(np.clip(fraction, 0.01, 0.25))
        newly_locked = 0
        with torch.no_grad():
            for imp, lock in ((self.imp_W, self.lock_W), (self.imp_U, self.lock_U), (self.imp_V, self.lock_V)):
                free_idx = (~lock).nonzero(as_tuple=False)
                if len(free_idx) == 0:
                    continue
                k = max(1, min(len(free_idx) // 2, int(round(frac * lock.numel()))))
                scores = imp[~lock]
                if scores.numel() == 0 or k <= 0:
                    continue
                topk = torch.topk(scores, k=min(k, scores.numel())).indices
                chosen = free_idx[topk]
                lock[chosen[:, 0], chosen[:, 1]] = True
                newly_locked += int(len(chosen))
        self.metadata.developmental_history.append(
            {"step": step, "event": "freeze_important_subgraph", "fraction": frac, "newly_locked": newly_locked}
        )
        return newly_locked

    def enable_soft_ewc(self, lam: float = 10.0, step: int = 0) -> None:
        """Snapshots current weights and normalised importance for soft quadratic anchoring."""
        self.ewc_lambda = float(lam)
        with torch.no_grad():
            for omega, imp, anc, param in (
                (self.ewc_omega_W, self.imp_W, self.ewc_anchor_W, self.W_rec),
                (self.ewc_omega_U, self.imp_U, self.ewc_anchor_U, self.U_in),
                (self.ewc_omega_V, self.imp_V, self.ewc_anchor_V, self.V_out),
            ):
                denom = float(imp.max().item())
                if denom > 1e-12:
                    omega.add_(imp / denom)
                else:
                    omega.add_(0.1)
                anc.copy_(param.detach())
        self.metadata.plasticity_constraints["ewc_lambda"] = self.ewc_lambda
        self.metadata.developmental_history.append({"step": step, "event": "enable_soft_ewc", "lambda": float(lam)})

    def export_topology_summary(self) -> Dict[str, Any]:
        with torch.no_grad():
            adj_np = self.adj_mask.cpu().numpy()
            w_np = (self.W_rec * self.adj_mask).cpu().numpy()
            edges = []
            srcs, dsts = np.nonzero(adj_np > 0.5)
            for s, d in list(zip(srcs.tolist(), dsts.tolist()))[:400]:
                edges.append(
                    {
                        "src": int(s),
                        "dst": int(d),
                        "weight": round(float(w_np[d, s]), 4),
                        "locked": bool(self.lock_W[d, s].item()),
                    }
                )
            return {
                "hidden_dim": self.hidden_dim,
                "num_regions": self.num_regions,
                "dynamics_type": self.dynamics_type,
                "dual_soma_enabled": self.dual_soma_enabled,
                "parameter_count": self.parameter_count(),
                "active_synapses": self.active_synapse_count(),
                "locked_fraction": round(float(self.lock_W.float().mean().item()), 4),
                "core_readout_gate": round(float(self.core_readout_gate.item()), 4),
                "graft_ids": list(self.grafts.keys()),
                "neurons": [n.model_dump() for n in self.metadata.neurons],
                "regions": [r.model_dump() for r in self.metadata.regions],
                "edges_sample": edges,
            }

    def save_checkpoint(self, directory: Path, tag: str = "latest") -> Dict[str, Any]:
        """Saves non-executable .npz tensor archive + JSON structural metadata with SHA-256."""
        directory.mkdir(parents=True, exist_ok=True)
        npz_path = directory / f"connectome_{tag}.npz"
        meta_path = directory / f"connectome_{tag}.meta.json"

        arrays: Dict[str, np.ndarray] = {}
        for k, v in self.state_dict().items():
            arrays[k] = v.detach().cpu().numpy()
        np.savez_compressed(npz_path, **arrays)
        sha = hashlib.sha256(npz_path.read_bytes()).hexdigest()

        meta_payload = {
            "tag": tag,
            "weights_file": npz_path.name,
            "sha256": sha,
            "size_bytes": npz_path.stat().st_size,
            "dual_soma_enabled": self.dual_soma_enabled,
            "ewc_lambda": self.ewc_lambda,
            "metadata": self.metadata.model_dump(),
        }
        meta_path.write_text(json.dumps(meta_payload, indent=2), encoding="utf-8")
        return meta_payload

    @classmethod
    def load_checkpoint(cls, directory: Path, tag: str = "latest") -> "AdaptiveConnectome":
        meta_path = directory / f"connectome_{tag}.meta.json"
        meta_payload = json.loads(meta_path.read_text(encoding="utf-8"))
        npz_path = directory / meta_payload["weights_file"]
        actual_sha = hashlib.sha256(npz_path.read_bytes()).hexdigest()
        if actual_sha != meta_payload["sha256"]:
            raise ValueError(f"Checkpoint SHA-256 mismatch: {actual_sha} != {meta_payload['sha256']}")

        m = ConnectomeMetadata.model_validate(meta_payload["metadata"])
        model = cls(
            input_dim=m.input_dim,
            hidden_dim=m.hidden_dim,
            output_dim=m.output_dim,
            num_regions=m.num_regions,
            leak_alpha=m.leak_alpha,
            activation_name=m.activation_name,
            dynamics_type=m.dynamics_type,
            recurrent_ticks=m.recurrent_ticks,
        )
        model.metadata = m
        model.dual_soma_enabled = bool(meta_payload.get("dual_soma_enabled", False))
        model.ewc_lambda = float(meta_payload.get("ewc_lambda", 0.0))

        # Reconstruct graft containers before loading arrays
        for gp in m.graft_provenance:
            model.grafts[gp.graft_id] = GraftedPathway(
                graft_id=gp.graft_id,
                input_dim=m.input_dim,
                hidden_dim=min(32, max(12, m.hidden_dim // 2)),
                output_dim=m.output_dim,
                mechanism=gp.mechanism,
                use_disagreement_fallback=gp.has_disagreement_fallback,
                tau_fallback=gp.tau_fallback,
            )

        with np.load(npz_path, allow_pickle=False) as data:
            state = {k: torch.from_numpy(data[k]) for k in data.files}
        model.load_state_dict(state, strict=True)
        return model

    def clone_deep(self) -> "AdaptiveConnectome":
        return deepcopy(self)

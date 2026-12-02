"""Hardware resource guardrails, compute accounting, and sealed evaluation protection."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, field
import hashlib
import json
from pathlib import Path
import shutil
import time
from typing import Any, Dict, Iterator, Optional

import psutil
import torch
import yaml


class ResourceGuardrailError(RuntimeError):
    """Raised when disk, memory, parameter, or pause safety limits are violated."""


class SealedEvaluationAccessError(RuntimeError):
    """Raised when training, replay, governor, or validation attempts to access sealed benchmarks."""


_ADAPTATION_CONTEXT_DEPTH: int = 0


@contextmanager
def adaptation_or_training_guard() -> Iterator[None]:
    """Marks execution as inside training, replay, governor, or candidate validation."""
    global _ADAPTATION_CONTEXT_DEPTH
    _ADAPTATION_CONTEXT_DEPTH += 1
    try:
        yield
    finally:
        _ADAPTATION_CONTEXT_DEPTH = max(0, _ADAPTATION_CONTEXT_DEPTH - 1)


def is_in_adaptation_context() -> bool:
    return _ADAPTATION_CONTEXT_DEPTH > 0


@dataclass
class ResourceLimits:
    min_free_disk_gb: float = 15.0
    max_ram_mb: float = 2560.0
    max_parameters: int = 32768
    max_memory_floats: int = 2560
    max_adaptation_steps: int = 120
    max_wall_seconds: float = 1800.0
    cpu_threads: int = 4


@dataclass
class ResourceLedger:
    """Tracks actual compute, memory, interaction, and donor pretraining costs."""

    limits: ResourceLimits = field(default_factory=ResourceLimits)
    upstream_root: Optional[Path] = None
    start_time: float = field(default_factory=time.perf_counter)
    training_steps: int = 0
    adaptation_steps: int = 0
    simulation_rollout_steps: int = 0
    pretrained_donor_steps: int = 0
    environment_interactions: int = 0
    peak_rss_mb: float = 0.0
    min_observed_free_disk_gb: float = 9999.0
    sealed_eval_access_log: list[Dict[str, Any]] = field(default_factory=list)

    def configure_cpu(self) -> None:
        threads = max(1, min(8, int(self.limits.cpu_threads)))
        try:
            torch.set_num_threads(threads)
        except Exception:
            pass
        if self.upstream_root is not None:
            nexus_yaml = self.upstream_root / "nexus.yaml"
            if nexus_yaml.exists():
                try:
                    raw = yaml.safe_load(nexus_yaml.read_text(encoding="utf-8")) or {}
                    prof = raw.get("resource_profile", {})
                    upstream_floor = float(prof.get("minimum_free_disk_gb", 15.0))
                    # Respect the stricter floor between local and upstream policy
                    self.limits.min_free_disk_gb = max(self.limits.min_free_disk_gb, upstream_floor)
                except Exception:
                    pass

    def elapsed_seconds(self) -> float:
        return float(time.perf_counter() - self.start_time)

    def current_rss_mb(self) -> float:
        proc = psutil.Process()
        rss = proc.memory_info().rss / (1024 * 1024)
        self.peak_rss_mb = max(self.peak_rss_mb, rss)
        return float(rss)

    def current_free_disk_gb(self, check_path: Optional[Path] = None) -> float:
        target = check_path or self.upstream_root or Path.cwd()
        if not target.exists():
            target = Path.cwd()
        free_gb = shutil.disk_usage(target).free / (1024**3)
        self.min_observed_free_disk_gb = min(self.min_observed_free_disk_gb, free_gb)
        return float(free_gb)

    def is_upstream_pause_requested(self) -> bool:
        if self.upstream_root is None:
            return False
        for rel in ("data/control/PAUSE_REQUESTED", "PAUSE_REQUESTED"):
            if (self.upstream_root / rel).exists():
                return True
        return False

    def check_safety(self, check_path: Optional[Path] = None, parameter_count: int = 0) -> None:
        if self.is_upstream_pause_requested():
            raise ResourceGuardrailError("Upstream NEXUS PAUSE_REQUESTED flag is active; halting politely.")
        free_gb = self.current_free_disk_gb(check_path)
        if free_gb < self.limits.min_free_disk_gb:
            raise ResourceGuardrailError(
                f"Free disk {free_gb:.2f} GiB is below safety floor {self.limits.min_free_disk_gb:.2f} GiB."
            )
        rss = self.current_rss_mb()
        if rss > self.limits.max_ram_mb:
            raise ResourceGuardrailError(
                f"Process RSS {rss:.1f} MiB exceeds configured ceiling {self.limits.max_ram_mb:.1f} MiB."
            )
        if parameter_count > self.limits.max_parameters:
            raise ResourceGuardrailError(
                f"Connectome parameter count {parameter_count} exceeds limit {self.limits.max_parameters}."
            )
        if self.elapsed_seconds() > self.limits.max_wall_seconds:
            raise ResourceGuardrailError(
                f"Wall-clock runtime {self.elapsed_seconds():.1f}s exceeded max {self.limits.max_wall_seconds:.1f}s."
            )

    def remaining_adaptation_steps(self) -> int:
        return max(0, int(self.limits.max_adaptation_steps - self.adaptation_steps))

    def record_training_step(self, n: int = 1, interactions: int = 0) -> None:
        self.training_steps += int(n)
        self.environment_interactions += int(interactions)
        self.current_rss_mb()

    def record_adaptation_step(self, n: int = 1) -> None:
        self.adaptation_steps += int(n)
        self.current_rss_mb()

    def record_simulation_steps(self, n: int = 1) -> None:
        self.simulation_rollout_steps += int(n)

    def record_donor_pretraining(self, n: int) -> None:
        self.pretrained_donor_steps += int(n)

    def summary(self) -> Dict[str, Any]:
        return {
            "elapsed_seconds": round(self.elapsed_seconds(), 4),
            "peak_rss_mb": round(self.current_rss_mb(), 2),
            "free_disk_gb": round(self.current_free_disk_gb(), 3),
            "min_observed_free_disk_gb": round(self.min_observed_free_disk_gb, 3),
            "training_steps": self.training_steps,
            "adaptation_steps": self.adaptation_steps,
            "simulation_rollout_steps": self.simulation_rollout_steps,
            "pretrained_donor_steps": self.pretrained_donor_steps,
            "total_accounted_steps_with_donors": (
                self.training_steps + self.adaptation_steps + self.pretrained_donor_steps
            ),
            "environment_interactions": self.environment_interactions,
            "limits": {
                "min_free_disk_gb": self.limits.min_free_disk_gb,
                "max_ram_mb": self.limits.max_ram_mb,
                "max_parameters": self.limits.max_parameters,
                "max_memory_floats": self.limits.max_memory_floats,
                "max_adaptation_steps": self.limits.max_adaptation_steps,
                "max_wall_seconds": self.limits.max_wall_seconds,
            },
            "sealed_eval_access_count": len(self.sealed_eval_access_log),
        }


class SealedEvaluationGuard:
    """Cryptographically verifies SUPERMIX Level A-E freeze hashes and blocks leakage."""

    def __init__(self, upstream_root: Path, ledger: Optional[ResourceLedger] = None) -> None:
        self.upstream_root = upstream_root
        self.ledger = ledger
        self.eval_dir = upstream_root / "SUPERMIX-central" / "research" / "campaign_iv" / "supermix_eval_sets"
        self.freeze_path = self.eval_dir / "FREEZE.json"

    def verify_integrity(self) -> Dict[str, Any]:
        if not self.freeze_path.exists():
            return {"available": False, "verified": False, "reason": "FREEZE.json not present"}
        meta = json.loads(self.freeze_path.read_text(encoding="utf-8"))
        files = meta.get("files", {})
        checked: Dict[str, bool] = {}
        total_problems = 0
        for fname, spec in files.items():
            fpath = self.eval_dir / fname
            if not fpath.exists():
                checked[fname] = False
                continue
            digest = hashlib.sha256(fpath.read_bytes()).hexdigest()
            checked[fname] = digest == spec.get("sha256")
            total_problems += int(spec.get("n", 0))
        return {
            "available": True,
            "verified": bool(checked) and all(checked.values()),
            "total_problems": total_problems,
            "files": checked,
            "freeze_sha256": hashlib.sha256(self.freeze_path.read_bytes()).hexdigest(),
        }

    def load_sealed_level(self, level: str, caller_purpose: str = "final_benchmark_only") -> list[Dict[str, Any]]:
        if is_in_adaptation_context() or caller_purpose != "final_benchmark_only":
            raise SealedEvaluationAccessError(
                f"Blocked access to sealed SUPERMIX evaluation level '{level}' during '{caller_purpose}' "
                f"(in_adaptation_context={is_in_adaptation_context()})."
            )
        integrity = self.verify_integrity()
        if not integrity.get("verified", False):
            raise SealedEvaluationAccessError(f"Sealed evaluation integrity check failed: {integrity}")
        fname = f"level_{level.upper()}.jsonl"
        fpath = self.eval_dir / fname
        if not fpath.exists():
            raise FileNotFoundError(f"Unknown SUPERMIX frozen evaluation level: {fname}")
        if self.ledger is not None:
            self.ledger.sealed_eval_access_log.append(
                {"level": level.upper(), "purpose": caller_purpose, "timestamp": time.time()}
            )
        return [
            json.loads(line)
            for line in fpath.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

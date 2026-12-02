"""Regression tests: deterministic baseline execution and bounded evolution failed-candidate logging."""

from pathlib import Path
import torch

from sonapse_nexus.core.connectome import AdaptiveConnectome
from sonapse_nexus.diagnostics.engine import SystemStateDescriptor
from sonapse_nexus.evaluation.benchmark import run_lifecycle_arm
from sonapse_nexus.evidence.store import EvidenceStore
from sonapse_nexus.evolution.search import BoundedEvolutionEngine
from sonapse_nexus.resources.budget import ResourceLedger, ResourceLimits


def test_deterministic_seed_reproducibility() -> None:
    r1 = run_lifecycle_arm(arm="A", seed=303, steps_per_phase=20)
    r2 = run_lifecycle_arm(arm="A", seed=303, steps_per_phase=20)
    assert r1["metrics"]["final_composite_accuracy"] == r2["metrics"]["final_composite_accuracy"]
    assert r1["sealed_task_accuracies"] == r2["sealed_task_accuracies"]


def test_bounded_evolution_preserves_failed_candidates() -> None:
    parent = AdaptiveConnectome(input_dim=64, hidden_dim=16, output_dim=10, seed=12)
    store = EvidenceStore.from_upstream(Path("C:/Users/kai99/Desktop/kjk"))
    evo = BoundedEvolutionEngine(max_population=4, seed=12)
    st = SystemStateDescriptor(step=0, primary_failure="insufficient_capacity", parameter_count=parent.parameter_count())
    x_tr = torch.randn(32, 64)
    y_tr = torch.randint(0, 10, (32,))
    x_val = torch.randn(24, 64)
    y_val = torch.randint(0, 10, (24,))
    ledger = ResourceLedger(limits=ResourceLimits(max_adaptation_steps=40))

    _, recs = evo.run_generation(parent, "evidence_guided", st, store, x_tr, y_tr, x_val, y_val, ledger)
    assert len(recs) == 4
    assert len(evo.evaluated_history) == 4
    # Rejected/non-improving candidates must be preserved rather than deleted
    rejected_count = sum(1 for r in recs if not r.accepted)
    assert len(evo.failed_candidates) == rejected_count

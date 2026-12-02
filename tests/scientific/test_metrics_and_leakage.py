"""Scientific tests: metrics, paired stats, grouped split isolation, stale-latent protection, and sealed eval guard."""

from pathlib import Path
import numpy as np
import pytest
import torch

from sonapse_nexus.core.connectome import AdaptiveConnectome
from sonapse_nexus.evaluation.statistics import (
    holm_bonferroni,
    paired_statistical_comparison,
    relative_functional_recovery,
)
from sonapse_nexus.evidence.store import EvidenceStore
from sonapse_nexus.genesis.plasticity import expand_neurons_function_preserving
from sonapse_nexus.memory.replay import ConstrainedReplayMemory
from sonapse_nexus.resources.budget import (
    SealedEvaluationAccessError,
    SealedEvaluationGuard,
    adaptation_or_training_guard,
)


def test_relative_functional_recovery_and_zero_denominator() -> None:
    assert abs(relative_functional_recovery(0.90, 0.10, 0.90) - 1.0) < 1e-6
    assert abs(relative_functional_recovery(0.90, 0.10, 0.50) - 0.5) < 1e-6
    # Near-zero denominator handled safely without NaN/Inf
    val = relative_functional_recovery(0.85, 0.85, 0.85)
    assert np.isfinite(val) and val == 1.0


def test_paired_statistics_and_holm_bonferroni() -> None:
    treat = [0.82, 0.85, 0.79, 0.88, 0.84, 0.86, 0.81, 0.87]
    ctrl = [0.51, 0.55, 0.49, 0.53, 0.52, 0.54, 0.50, 0.56]
    res = paired_statistical_comparison(treat, ctrl, seed=42)
    assert res["mean_diff"] > 0.25
    assert res["ci95_low"] > 0.20
    assert res["permutation_p"] < 0.02
    assert res["wins_ties_losses"] == [8, 0, 0]

    holm = holm_bonferroni({"c1": 0.004, "c2": 0.020, "c3": 0.200}, alpha=0.05)
    assert holm["c1"]["significant_at_alpha"] is True
    assert holm["c2"]["significant_at_alpha"] is True
    assert holm["c3"]["significant_at_alpha"] is False


def test_grouped_evidence_splits_have_zero_lineage_leakage() -> None:
    store = EvidenceStore.from_upstream(Path("C:/Users/kai99/Desktop/kjk"))
    assert len(store.capability_records) >= 15

    # Leave-one-project-out must completely exclude held-out project_group from train_store
    for pg in {"Supermix-Tether", "SONAPSE-central", "Two-Soma-Neuron-Lab"}:
        tr_store, te_recs = store.split_leave_one_project_out(pg)
        assert all(r.provenance.project_group != pg for r in tr_store.capability_records)
        assert all(r.provenance.project_group == pg for r in te_recs)

    # Leave-one-task-family-out must completely exclude held-out task_family
    tr_task, te_task = store.split_leave_one_task_family_out("damage_recovery")
    assert all(r.context.task_family != "damage_recovery" for r in tr_task.capability_records)
    assert len(te_task) > 0


def test_memory_budget_cap_and_encoder_version_migration() -> None:
    model = AdaptiveConnectome(input_dim=64, hidden_dim=16, output_dim=10, seed=11)
    mem = ConstrainedReplayMemory(max_floats=256, strategy="compressed", seed=11)
    x = torch.rand(24, 64)
    y = torch.randint(0, 10, (24,))
    lat, _ = model.encode_latent(x)
    ver1 = model.encoder_version_hash()
    mem.record_batch(x, y, task_id=0, latents=lat, encoder_version=ver1)

    assert mem.floats_used() <= 256
    assert all(e.latent_cache is not None for e in mem.entries)

    # Mutating connectome structure changes encoder_version_hash and invalidates stale latents cleanly
    expand_neurons_function_preserving(model, num_new=4, step=1)
    invalidated = mem.on_encoder_updated(model)
    assert invalidated == len(mem.entries)
    assert all(e.latent_cache is None for e in mem.entries)
    # Raw/compressed replay sampling remains valid!
    sampled = mem.sample(8)
    assert sampled is not None and sampled[0].shape == (8, 64)


def test_sealed_supermix_evaluation_guard_blocks_adaptation_access() -> None:
    upstream = Path("C:/Users/kai99/Desktop/kjk")
    guard = SealedEvaluationGuard(upstream_root=upstream)
    integrity = guard.verify_integrity()
    assert integrity["verified"] is True
    assert integrity["total_problems"] == 685

    # Accessing inside adaptation_or_training_guard MUST raise SealedEvaluationAccessError
    with adaptation_or_training_guard():
        with pytest.raises(SealedEvaluationAccessError):
            guard.load_sealed_level("A", caller_purpose="final_benchmark_only")

    # Non-final caller purpose MUST also be rejected
    with pytest.raises(SealedEvaluationAccessError):
        guard.load_sealed_level("A", caller_purpose="governor_selection")

    # Legitimate final benchmark read outside adaptation guard succeeds
    rows = guard.load_sealed_level("A", caller_purpose="final_benchmark_only")
    assert len(rows) == 205

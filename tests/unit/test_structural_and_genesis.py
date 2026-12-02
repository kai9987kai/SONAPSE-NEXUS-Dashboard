"""Structural tests: connectome identifiers, exact function-preserving neurogenesis, pruning, grafts, and checkpoints."""

from pathlib import Path
import pytest
import torch

from sonapse_nexus.core.connectome import AdaptiveConnectome, GraftedPathway
from sonapse_nexus.genesis.plasticity import (
    add_zero_init_connections,
    expand_neurons_function_preserving,
    prune_unimportant_connections,
)
from sonapse_nexus.graft.tether_graft import validate_graft_compatibility


def test_connectome_stable_ids_and_exact_function_preserving_growth() -> None:
    model = AdaptiveConnectome(input_dim=64, hidden_dim=20, output_dim=10, sparsity=0.4, seed=42)
    assert len(model.metadata.neurons) == 20
    orig_ids = [n.node_id for n in model.metadata.neurons]
    assert len(set(orig_ids)) == 20

    x = torch.randn(16, 64)
    model.eval()
    with torch.no_grad():
        y_before = model(x)

    # Function-preserving neuron birth must leave forward logits identical at birth
    added = expand_neurons_function_preserving(model, num_new=8, step=10, max_neurons=64, seed=42)
    assert added == 8
    assert model.hidden_dim == 28
    assert [n.node_id for n in model.metadata.neurons[:20]] == orig_ids
    with torch.no_grad():
        y_after_neurons = model(x)
    assert torch.allclose(y_before, y_after_neurons, atol=1e-6)

    # Zero-init connection addition must also preserve exact forward output
    added_edges = add_zero_init_connections(model, fraction=0.25, step=11, seed=42)
    assert added_edges > 0
    with torch.no_grad():
        y_after_edges = model(x)
    assert torch.allclose(y_before, y_after_edges, atol=1e-6)


def test_importance_locking_and_pruning_respects_frozen_synapses() -> None:
    model = AdaptiveConnectome(input_dim=64, hidden_dim=16, output_dim=10, sparsity=0.1, seed=7)
    x = torch.randn(12, 64)
    y = torch.randint(0, 10, (12,))
    loss = torch.nn.functional.cross_entropy(model(x), y)
    loss.backward()
    grad_norm = model.accumulate_importance_and_mask_grads()
    assert grad_norm > 0.0

    locked_count = model.freeze_top_important_synapses(fraction=0.10, step=1)
    assert locked_count > 0
    locked_positions = model.lock_W.clone()

    pruned = prune_unimportant_connections(model, fraction=0.20, step=2)
    assert pruned > 0
    # Locked recurrent synapses must remain active in adj_mask where originally active
    still_active = model.adj_mask[locked_positions & (model.adj_mask > 0.5)]
    assert torch.all(still_active > 0.5)


def test_graft_compatibility_and_checkpoint_sha256_integrity(tmp_path: Path) -> None:
    model = AdaptiveConnectome(input_dim=64, hidden_dim=20, output_dim=10, seed=19)
    x = torch.randn(8, 64)

    bad_graft = GraftedPathway("bad_out", input_dim=64, hidden_dim=12, output_dim=7)
    ok, reason = validate_graft_compatibility(model, x, bad_graft)
    assert not ok and "output_dim_mismatch" in reason

    good_graft = GraftedPathway("good", input_dim=64, hidden_dim=12, output_dim=10)
    ok2, _ = validate_graft_compatibility(model, x, good_graft)
    assert ok2
    model.grafts["good"] = good_graft
    from sonapse_nexus.core.connectome import GraftProvenanceRecord
    model.metadata.graft_provenance.append(
        GraftProvenanceRecord(graft_id="good", mechanism="tether_reliability_graft", source_description="unit", attached_step=1)
    )

    with torch.no_grad():
        expected = model(x)

    meta = model.save_checkpoint(tmp_path, tag="v1")
    assert len(meta["sha256"]) == 64

    reloaded = AdaptiveConnectome.load_checkpoint(tmp_path, tag="v1")
    with torch.no_grad():
        actual = reloaded(x)
    assert torch.allclose(expected, actual, atol=1e-6)

    # Corrupting checkpoint bytes must trigger SHA-256 verification failure
    npz_file = tmp_path / meta["weights_file"]
    raw = bytearray(npz_file.read_bytes())
    raw[-1] ^= 0xFF
    npz_file.write_bytes(bytes(raw))
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        AdaptiveConnectome.load_checkpoint(tmp_path, tag="v1")


def test_disagreement_confirmed_damaged_head_inhibition() -> None:
    from sonapse_nexus.environments.suite import SequentialLifecycleEnvironment
    from sonapse_nexus.graft.tether_graft import (
        PretrainedDonorBank,
        apply_verified_tether_graft,
        inject_connectome_damage,
    )
    from sonapse_nexus.resources.budget import ResourceLedger, ResourceLimits

    env = SequentialLifecycleEnvironment(seed=42)
    t0 = env.tasks[0]
    model = AdaptiveConnectome(input_dim=64, hidden_dim=24, output_dim=10, seed=42)
    inject_connectome_damage(model, mode="common_mode_failure", seed=42)

    ledger = ResourceLedger(limits=ResourceLimits(max_adaptation_steps=20))
    donor = PretrainedDonorBank(input_dim=64, hidden_dim=16, output_dim=10, seed=42)
    apply_verified_tether_graft(
        model, t0.x_train, t0.y_train, ledger=ledger, adapt_steps=12, donor_bank=donor, inhibit_corrupted_core=True
    )
    assert float(model.core_readout_gate.item()) == 0.0

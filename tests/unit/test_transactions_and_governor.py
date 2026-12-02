"""Transaction and Governor tests: rollback, exception recovery, negative evidence, OOD abstention, and resource bounds."""

from pathlib import Path
import torch

from sonapse_nexus.core.connectome import AdaptiveConnectome
from sonapse_nexus.diagnostics.engine import DiagnosticEvent, SystemStateDescriptor
from sonapse_nexus.evidence.store import EvidenceStore
from sonapse_nexus.genesis.plasticity import expand_neurons_function_preserving
from sonapse_nexus.governor.controller import InterventionProposal, NexusGovernor
from sonapse_nexus.memory.replay import ConstrainedReplayMemory
from sonapse_nexus.resources.budget import ResourceLedger, ResourceLimits
from sonapse_nexus.transactions.manager import CandidateValidator, TransactionManager


def test_transaction_commit_rollback_and_exception_recovery() -> None:
    torch.manual_seed(5)
    model = AdaptiveConnectome(input_dim=64, hidden_dim=16, output_dim=10, seed=5)
    opt = torch.optim.Adam(model.parameters(), lr=0.03)
    mem = ConstrainedReplayMemory(max_floats=256, strategy="none", seed=5)
    xv = torch.randn(20, 64)
    # Set labels equal to model's initial predictions so zeroing readout strictly degrades accuracy
    with torch.no_grad():
        orig_out = model(xv).clone()
        yv = orig_out.argmax(dim=-1)

    ev = DiagnosticEvent(step=1, primary_failure="insufficient_capacity", confidence=0.8, severity=0.5)
    prop = InterventionProposal(action="enable_dual_soma", mechanism="dual_soma_conversion", utility=0.1)
    txm = TransactionManager(validator=CandidateValidator(min_improvement=0.05))
    ledger = ResourceLedger(limits=ResourceLimits())

    # 1. Failed validation -> exact rollback of topology, weights, and memory strategy
    tx1 = txm.begin(1, model, opt, mem, ev, prop)
    def degrading_mutation(cand: AdaptiveConnectome, lr: float, cm: ConstrainedReplayMemory):
        expand_neurons_function_preserving(cand, num_new=8, step=1)
        cm.activate("compressed")
        with torch.no_grad():
            cand.V_out.zero_()
            cand.b_out.fill_(-5.0)
        return cand, lr, 2

    model_rb, _, rec1 = tx1.execute_and_validate(degrading_mutation, txm.validator, 0, {0: (xv, yv)}, ledger)
    assert rec1.rolled_back is True and rec1.committed is False
    assert model_rb.hidden_dim == 16
    assert mem.strategy == "none"
    with torch.no_grad():
        assert torch.allclose(model_rb(xv), orig_out, atol=1e-6)

    # 2. Exception during mutation -> graceful rollback without corrupting working agent
    tx2 = txm.begin(2, model_rb, opt, mem, ev, prop)
    def exploding_mutation(cand: AdaptiveConnectome, lr: float, cm: ConstrainedReplayMemory):
        expand_neurons_function_preserving(cand, num_new=6, step=2)
        raise RuntimeError("Simulated candidate explosion")

    model_exc, _, rec2 = tx2.execute_and_validate(exploding_mutation, txm.validator, 0, {0: (xv, yv)}, ledger)
    assert rec2.rolled_back is True and "Simulated candidate explosion" in (rec2.error_message or "")
    assert model_exc.hidden_dim == 16


def test_governor_healthy_noop_negative_evidence_and_ood_abstention() -> None:
    store = EvidenceStore.from_upstream(Path("C:/Users/kai99/Desktop/kjk"))
    gov = NexusGovernor(mode="evidence_guided", abstain_threshold=0.015)
    model = AdaptiveConnectome(input_dim=64, hidden_dim=20, output_dim=10, seed=3)
    ledger = ResourceLedger(limits=ResourceLimits(max_parameters=32768))

    # 1. Healthy state -> mandatory no_op
    st_healthy = SystemStateDescriptor(step=10, primary_failure="healthy", parameter_count=model.parameter_count())
    compat = gov.compatible_interventions(st_healthy, model, ledger)
    prop_h = gov.select(st_healthy, compat, store, model=model, ledger=ledger)
    assert prop_h.action == "no_op"

    # 2. Catastrophic forgetting -> prefers Tier A replay / subgraph freeze over Tier E soft_ewc_anchoring
    st_forget = SystemStateDescriptor(
        step=20,
        primary_failure="catastrophic_forgetting",
        forgetting_gap=0.30,
        parameter_count=model.parameter_count(),
    )
    compat_f = gov.compatible_interventions(st_forget, model, ledger)
    u_replay = gov.compute_utility(st_forget, next(s for s in compat_f if s.action == "activate_memory_replay"), store)
    u_ewc = gov.compute_utility(st_forget, next(s for s in compat_f if s.action == "apply_soft_ewc_anchor"), store)
    assert u_replay.utility > u_ewc.utility
    assert u_ewc.utility < 0.0
    chosen_f = gov.select(st_forget, compat_f, store, model=model, ledger=ledger)
    assert chosen_f.action in ("activate_memory_replay", "freeze_important_subgraph")

    # 3. Common-mode failure -> prefers disagreement-gated Tether graft over confidence-only recompute & uncalibrated graft
    st_cm = SystemStateDescriptor(
        step=30,
        architecture_family="modular_specialist",
        task_family="damage_recovery",
        primary_failure="common_mode_failure",
        parameter_count=model.parameter_count(),
    )
    compat_cm = gov.compatible_interventions(st_cm, model, ledger)
    chosen_cm = gov.select(st_cm, compat_cm, store, model=model, ledger=ledger)
    assert chosen_cm.action == "graft_verified_specialist"

    # 4. Empty evidence store (complete OOD) -> abstains via no_op rather than guessing blindly
    empty_store = EvidenceStore(records=[])
    chosen_ood = gov.select(st_forget, compat_f, empty_store, model=model, ledger=ledger)
    assert chosen_ood.action == "no_op"

    # 5. Tight parameter ceiling excludes growth/graft interventions
    tight_ledger = ResourceLedger(limits=ResourceLimits(max_parameters=model.parameter_count() + 100))
    tight_compat = gov.compatible_interventions(st_cm, model, tight_ledger)
    assert all(s.param_delta_estimate <= 100 for s in tight_compat)

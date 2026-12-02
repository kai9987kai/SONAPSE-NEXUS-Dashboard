"""NEXUS-GOVERNOR: Evidence-guided multi-objective architectural decision-making."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

import numpy as np
from pydantic import BaseModel, Field

from sonapse_nexus.core.connectome import AdaptiveConnectome
from sonapse_nexus.diagnostics.engine import SystemStateDescriptor
from sonapse_nexus.evidence.store import EvidenceStore
from sonapse_nexus.resources.budget import ResourceLedger


class UtilityWeights(BaseModel):
    performance: float = 1.00
    retention: float = 0.90
    resilience: float = 0.85
    cost: float = 0.25
    uncertainty: float = 0.30


class InterventionSpec(BaseModel):
    action: str
    mechanism: str
    default_cost: float
    param_delta_estimate: int = 0
    memory_floats_delta: int = 0
    adaptation_steps_required: int = 12
    requires_structural_headroom: bool = False
    description: str = ""


class InterventionProposal(BaseModel):
    action: str
    mechanism: str
    utility: float
    predicted_perf_delta: float = 0.0
    predicted_retention_delta: float = 0.0
    predicted_recovery_delta: float = 0.0
    estimated_cost: float = 0.0
    uncertainty: float = 0.0
    simulation_score: Optional[float] = None
    adaptation_steps_budget: int = 0
    supporting_experiment_ids: List[str] = Field(default_factory=list)
    negative_experiment_ids: List[str] = Field(default_factory=list)
    rationale: str = ""


def default_intervention_catalog() -> List[InterventionSpec]:
    """Allowlisted typed interventions shared identically across Arms B-G."""
    return [
        InterventionSpec(
            action="no_op",
            mechanism="no_op",
            default_cost=0.0,
            adaptation_steps_required=0,
            description="Perform no architectural intervention.",
        ),
        InterventionSpec(
            action="activate_memory_replay",
            mechanism="constrained_experience_replay",
            default_cost=0.10,
            memory_floats_delta=640,
            adaptation_steps_required=14,
            description="Activate/upgrade storage-constrained prioritised & compressed experience replay.",
        ),
        InterventionSpec(
            action="freeze_important_subgraph",
            mechanism="importance_subgraph_freeze",
            default_cost=0.04,
            adaptation_steps_required=8,
            description="Lock top-8% high-importance synapses to protect consolidated task pathways.",
        ),
        InterventionSpec(
            action="apply_soft_ewc_anchor",
            mechanism="soft_ewc_anchoring",
            default_cost=0.09,
            adaptation_steps_required=12,
            description="Apply soft quadratic EWC anchor (lambda=10) to current weights.",
        ),
        InterventionSpec(
            action="graft_verified_specialist",
            mechanism="tether_ii_cross_channel_fallback",
            default_cost=0.12,
            param_delta_estimate=1600,
            adaptation_steps_required=16,
            description="Graft calibrated specialist pathway with TETHER-II raw-anchor disagreement fallback.",
        ),
        InterventionSpec(
            action="uncalibrated_direct_graft",
            mechanism="unvalidated_direct_grafting",
            default_cost=0.10,
            param_delta_estimate=1600,
            adaptation_steps_required=8,
            description="Transplant raw donor weights directly without interface calibration (ODDITY control).",
        ),
        InterventionSpec(
            action="confidence_gated_recompute",
            mechanism="confidence_only_common_mode_gate",
            default_cost=0.06,
            adaptation_steps_required=6,
            description="Gate specialist recomputation solely on softmax max-probability.",
        ),
        InterventionSpec(
            action="add_function_preserving_neurons",
            mechanism="function_preserving_neurogenesis",
            default_cost=0.14,
            param_delta_estimate=1200,
            adaptation_steps_required=16,
            requires_structural_headroom=True,
            description="Expand hidden connectome by 8 zero-init function-preserving neurons.",
        ),
        InterventionSpec(
            action="prune_connections",
            mechanism="magnitude_synapse_pruning",
            default_cost=0.04,
            adaptation_steps_required=8,
            description="Prune lowest-importance 15% unlocked recurrent synapses.",
        ),
        InterventionSpec(
            action="enable_dual_soma",
            mechanism="dual_soma_conversion",
            default_cost=0.16,
            param_delta_estimate=2600,
            adaptation_steps_required=14,
            description="Enable proximal/distal dual-soma compartment integration.",
        ),
        InterventionSpec(
            action="introduce_uncalibrated_moe_router",
            mechanism="marker_free_learned_moe_routing",
            default_cost=0.18,
            param_delta_estimate=1800,
            adaptation_steps_required=14,
            description="Attach marker-free soft gating router without domain identifiers.",
        ),
        InterventionSpec(
            action="stabilise_dynamics_and_lr",
            mechanism="local_homeostatic_scaling",
            default_cost=0.03,
            adaptation_steps_required=6,
            description="Rescale unstable spectral radius and decay learning rate conservatively.",
        ),
    ]


class OnlineBanditTracker:
    """Tabula-rasa online UCB tracker for Arm G (zero historical NEXUS priors)."""

    def __init__(self, c_explore: float = 0.18) -> None:
        self.c_explore = float(c_explore)
        self.counts: Dict[Tuple[str, str], int] = {}
        self.sums: Dict[Tuple[str, str], float] = {}
        self.total_pulls: int = 0

    def score(self, failure: str, action: str, cost: float) -> Tuple[float, float]:
        key = (failure, action)
        n = self.counts.get(key, 0)
        if n == 0:
            # Optimistic uninformative prior: explores compatible actions without historical guidance
            return 0.12 - 0.25 * cost, 0.20
        mean = self.sums[key] / n
        bonus = self.c_explore * np.sqrt(np.log(max(2, self.total_pulls + 1)) / n)
        return float(mean + bonus - 0.25 * cost), float(bonus)

    def update(self, failure: str, action: str, delta: float) -> None:
        key = (failure, action)
        self.counts[key] = self.counts.get(key, 0) + 1
        self.sums[key] = self.sums.get(key, 0.0) + float(delta)
        self.total_pulls += 1


class NexusGovernor:
    """Selects allowlisted interventions according to configured experimental arm/mode."""

    VALID_MODES = (
        "static",
        "random_compatible",
        "manual_rules",
        "evidence_guided",
        "evidence_plus_simulation",
        "shuffled_evidence",
        "online_only",
        "conventional_cl_baseline",
        "human_supervised",
    )

    def __init__(
        self,
        mode: str = "evidence_guided",
        weights: Optional[UtilityWeights] = None,
        abstain_threshold: float = 0.015,
        check_interval_steps: int = 30,
        seed: int = 42,
        catalog: Optional[List[InterventionSpec]] = None,
        human_callback: Optional[Callable[[SystemStateDescriptor, List[InterventionProposal]], InterventionProposal]] = None,
    ) -> None:
        if mode not in self.VALID_MODES:
            raise ValueError(f"Unsupported governor mode '{mode}'. Valid: {self.VALID_MODES}")
        self.mode = mode
        self.weights = weights or UtilityWeights()
        self.abstain_threshold = float(abstain_threshold)
        self.check_interval_steps = max(1, int(check_interval_steps))
        self.rng = np.random.default_rng(int(seed))
        self.catalog = catalog or default_intervention_catalog()
        self.online_bandit = OnlineBanditTracker()
        self.human_callback = human_callback
        self.decision_log: List[InterventionProposal] = []

    def intervention_due(self, step: int, force: bool = False) -> bool:
        if self.mode in ("static", "conventional_cl_baseline"):
            return False
        return force or (step > 0 and step % self.check_interval_steps == 0)

    def compatible_interventions(
        self,
        state: SystemStateDescriptor,
        model: AdaptiveConnectome,
        ledger: ResourceLedger,
        replay_already_active: bool = False,
    ) -> List[InterventionSpec]:
        """Hard resource, structural, and state-compatibility filter (Section 10)."""
        rem_steps = ledger.remaining_adaptation_steps()
        compat: List[InterventionSpec] = []
        for spec in self.catalog:
            if spec.action == "no_op":
                compat.append(spec)
                continue
            if spec.adaptation_steps_required > rem_steps:
                continue
            if state.parameter_count + spec.param_delta_estimate > ledger.limits.max_parameters:
                continue
            if spec.action == "activate_memory_replay" and replay_already_active:
                # Replay already enabled within budget
                continue
            if spec.action == "enable_dual_soma" and model.dual_soma_enabled:
                continue
            if spec.action in ("graft_verified_specialist", "uncalibrated_direct_graft") and len(model.grafts) >= 2:
                continue
            if spec.requires_structural_headroom and model.hidden_dim >= 96:
                continue
            compat.append(spec)
        return compat

    def compute_utility(
        self,
        state: SystemStateDescriptor,
        spec: InterventionSpec,
        evidence_store: EvidenceStore,
        simulator: Optional[Any] = None,
        model: Optional[AdaptiveConnectome] = None,
        val_probe: Optional[Any] = None,
        ledger: Optional[ResourceLedger] = None,
    ) -> InterventionProposal:
        if spec.action == "no_op":
            return InterventionProposal(
                action="no_op",
                mechanism="no_op",
                utility=self.abstain_threshold,
                rationale="Mandatory no-intervention baseline threshold.",
            )

        pred = evidence_store.predict_intervention(
            state=state,
            action=spec.action,
            mechanism=spec.mechanism,
            default_cost=spec.default_cost,
            use_online_supplement=True,
        )
        if pred.insufficient_evidence:
            return InterventionProposal(
                action=spec.action,
                mechanism=spec.mechanism,
                utility=-1.0,
                predicted_perf_delta=pred.predicted_perf_delta,
                estimated_cost=pred.estimated_cost,
                uncertainty=pred.uncertainty,
                adaptation_steps_budget=spec.adaptation_steps_required,
                rationale=f"Abstained due to OOD / insufficient historical evidence (ood={pred.ood_score:.2f}).",
            )

        w = self.weights
        # Context-weight resilience higher during active damage and retention higher during continual learning
        ret_scale = 1.25 if state.forgetting_gap > 0.10 else 0.75
        res_scale = 1.35 if state.primary_failure in ("common_mode_failure", "correlated_module_failure") else 0.65

        sim_score: Optional[float] = None
        perf_est = pred.predicted_perf_delta
        if self.mode == "evidence_plus_simulation" and simulator is not None and model is not None:
            sim_eval = simulator.evaluate_candidate_dynamics(
                model=model,
                action=spec.action,
                val_probe=val_probe,
                ledger=ledger,
            )
            if sim_eval.get("trusted", False):
                sim_score = float(sim_eval["predicted_stability_gain"])
                perf_est = 0.70 * perf_est + 0.30 * sim_score
                if not sim_eval.get("stable", True):
                    return InterventionProposal(
                        action=spec.action,
                        mechanism=spec.mechanism,
                        utility=-2.0,
                        simulation_score=sim_score,
                        adaptation_steps_budget=spec.adaptation_steps_required,
                        rationale="Vetoed by NEXUS-RECURSION internal stability simulation.",
                    )

        u = (
            w.performance * perf_est
            + w.retention * ret_scale * pred.predicted_retention_delta
            + w.resilience * res_scale * pred.predicted_recovery_delta
            - w.cost * pred.estimated_cost
            - w.uncertainty * pred.uncertainty
        )
        return InterventionProposal(
            action=spec.action,
            mechanism=spec.mechanism,
            utility=round(float(u), 5),
            predicted_perf_delta=round(float(perf_est), 5),
            predicted_retention_delta=pred.predicted_retention_delta,
            predicted_recovery_delta=pred.predicted_recovery_delta,
            estimated_cost=pred.estimated_cost,
            uncertainty=pred.uncertainty,
            simulation_score=round(sim_score, 5) if sim_score is not None else None,
            adaptation_steps_budget=spec.adaptation_steps_required,
            supporting_experiment_ids=pred.supporting_experiment_ids,
            negative_experiment_ids=pred.negative_experiment_ids,
            rationale=f"Empirical utility U={u:.4f} (pos_refs={len(pred.supporting_experiment_ids)}, neg_refs={len(pred.negative_experiment_ids)})",
        )

    def select(
        self,
        state: SystemStateDescriptor,
        compatible: List[InterventionSpec],
        evidence_store: EvidenceStore,
        model: Optional[AdaptiveConnectome] = None,
        simulator: Optional[Any] = None,
        val_probe: Optional[Any] = None,
        ledger: Optional[ResourceLedger] = None,
    ) -> InterventionProposal:
        # Healthy connectome: never intervene gratuitously in structured modes!
        if state.primary_failure == "healthy" and self.mode in (
            "manual_rules",
            "evidence_guided",
            "evidence_plus_simulation",
            "shuffled_evidence",
            "online_only",
        ):
            prop = InterventionProposal(
                action="no_op",
                mechanism="no_op",
                utility=self.abstain_threshold,
                rationale="System state diagnosed healthy; mandatory non-intervention.",
            )
            self.decision_log.append(prop)
            return prop

        if self.mode == "static" or len(compatible) == 0:
            prop = InterventionProposal(action="no_op", mechanism="no_op", utility=0.0, rationale="Static mode.")
            self.decision_log.append(prop)
            return prop

        if self.mode == "random_compatible":
            chosen = compatible[int(self.rng.integers(len(compatible)))]
            prop = InterventionProposal(
                action=chosen.action,
                mechanism=chosen.mechanism,
                utility=0.0,
                estimated_cost=chosen.default_cost,
                adaptation_steps_budget=chosen.adaptation_steps_required,
                rationale="Uniform random selection from compatible interventions (Arm B).",
            )
            self.decision_log.append(prop)
            return prop

        if self.mode == "manual_rules":
            prop = self._select_manual_rule(state, compatible)
            self.decision_log.append(prop)
            return prop

        if self.mode == "online_only":
            best_prop: Optional[InterventionProposal] = None
            for spec in compatible:
                if spec.action == "no_op":
                    cand = InterventionProposal(action="no_op", mechanism="no_op", utility=0.01, rationale="Online abstain floor.")
                else:
                    u_val, unc = self.online_bandit.score(state.primary_failure, spec.action, spec.default_cost)
                    cand = InterventionProposal(
                        action=spec.action,
                        mechanism=spec.mechanism,
                        utility=round(u_val, 5),
                        uncertainty=round(unc, 5),
                        estimated_cost=spec.default_cost,
                        adaptation_steps_budget=spec.adaptation_steps_required,
                        rationale=f"Online UCB score={u_val:.4f} (zero historical prior, Arm G).",
                    )
                if best_prop is None or cand.utility > best_prop.utility:
                    best_prop = cand
            assert best_prop is not None
            self.decision_log.append(best_prop)
            return best_prop

        # Historical evidence-driven modes: evidence_guided (Arm D), evidence_plus_simulation (Arm E), shuffled_evidence (Arm F), human_supervised
        scored = [
            self.compute_utility(
                state=state,
                spec=spec,
                evidence_store=evidence_store,
                simulator=simulator,
                model=model,
                val_probe=val_probe,
                ledger=ledger,
            )
            for spec in compatible
        ]
        scored.sort(key=lambda p: p.utility, reverse=True)
        if self.mode == "human_supervised" and self.human_callback is not None:
            chosen_prop = self.human_callback(state, scored)
        else:
            chosen_prop = scored[0]
        self.decision_log.append(chosen_prop)
        return chosen_prop

    def _select_manual_rule(
        self, state: SystemStateDescriptor, compatible: List[InterventionSpec]
    ) -> InterventionProposal:
        """Conventional hand-crafted textbook heuristics without NEXUS empirical priors (Arm C)."""
        by_action = {c.action: c for c in compatible}
        preferred_order: List[str] = ["no_op"]
        if state.primary_failure == "catastrophic_forgetting":
            # Conventional textbook rule tries EWC quadratic anchoring first, then hard freeze
            preferred_order = ["apply_soft_ewc_anchor", "freeze_important_subgraph", "activate_memory_replay", "no_op"]
        elif state.primary_failure == "common_mode_failure":
            # Conventional heuristic relies on softmax confidence gating or direct weight swap
            preferred_order = ["confidence_gated_recompute", "uncalibrated_direct_graft", "graft_verified_specialist", "no_op"]
        elif state.primary_failure == "correlated_module_failure":
            preferred_order = ["uncalibrated_direct_graft", "graft_verified_specialist", "no_op"]
        elif state.primary_failure == "insufficient_capacity":
            preferred_order = ["introduce_uncalibrated_moe_router", "enable_dual_soma", "add_function_preserving_neurons", "no_op"]
        elif state.primary_failure == "unstable_recurrent_dynamics":
            preferred_order = ["stabilise_dynamics_and_lr", "no_op"]
        elif state.primary_failure == "redundant_pathways":
            preferred_order = ["prune_connections", "no_op"]

        for act in preferred_order:
            if act in by_action:
                spec = by_action[act]
                return InterventionProposal(
                    action=spec.action,
                    mechanism=spec.mechanism,
                    utility=0.10 if act != "no_op" else 0.0,
                    estimated_cost=spec.default_cost,
                    adaptation_steps_budget=spec.adaptation_steps_required,
                    rationale=f"Manual textbook rule triggered by '{state.primary_failure}' (Arm C).",
                )
        return InterventionProposal(action="no_op", mechanism="no_op", utility=0.0, rationale="Manual fallback no_op.")

    def observe_transaction_result(
        self, failure: str, proposal: InterventionProposal, score_delta: float, evidence_store: EvidenceStore
    ) -> None:
        if proposal.action == "no_op":
            return
        self.online_bandit.update(failure, proposal.action, score_delta)
        evidence_store.record_online_outcome(failure, proposal.action, proposal.mechanism, score_delta)

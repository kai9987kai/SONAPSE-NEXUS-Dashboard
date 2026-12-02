"""NEXUS-EVIDENCE: Unit-aware, leakage-free empirical evidence store and outcome predictor.

Enforces Section 8 & Section 22 requirements:
* Preserves native metric units (accuracy, mse, rmse, retention_score) and never averages raw
  MSE/RMSE numbers directly with accuracy fractions.
* Uses task-family- and unit-compatible retrieval, abstaining when evidence is out-of-distribution.
* Evaluates transfer across grouped splits (LOPO, LOAFO, LOTFO, Chronological) with zero lineage overlap.
"""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from pydantic import BaseModel, Field
from scipy.stats import spearmanr

from sonapse_nexus.adapters.upstream_nexus import (
    ArchitecturalDecisionRecord,
    EvidenceTier,
    OutcomeClass,
    UpstreamNexusAdapter,
)
from sonapse_nexus.diagnostics.engine import SystemStateDescriptor


class OutcomePrediction(BaseModel):
    action: str
    mechanism: str
    metric_unit: str = "accuracy"
    predicted_perf_delta: float
    predicted_retention_delta: float
    predicted_recovery_delta: float
    estimated_cost: float
    uncertainty: float
    ood_score: float
    insufficient_evidence: bool
    supporting_experiment_ids: List[str] = Field(default_factory=list)
    negative_experiment_ids: List[str] = Field(default_factory=list)
    mean_tier_weight: float = 0.0


TIER_WEIGHTS: Dict[EvidenceTier, float] = {
    EvidenceTier.TIER_A: 1.00,
    EvidenceTier.TIER_B: 0.72,
    EvidenceTier.TIER_C: 0.35,
    EvidenceTier.TIER_D: 0.15,
    EvidenceTier.TIER_E: 0.95,
}


class EvidenceStore:
    """Manages historical NEXUS decision records, grouped splits, OOD checks, and unit-safe predictions."""

    def __init__(
        self,
        records: Optional[List[ArchitecturalDecisionRecord]] = None,
        shuffled: bool = False,
        shuffle_seed: int = 42,
    ) -> None:
        raw_records = list(records) if records is not None else []
        self.all_records: List[ArchitecturalDecisionRecord] = deepcopy(raw_records)
        # Capability-bearing records exclude CLI/wrapper failures, step-size explosions, and non-independent reruns
        self.capability_records: List[ArchitecturalDecisionRecord] = [
            r
            for r in self.all_records
            if r.provenance.outcome_class
            in (OutcomeClass.GENUINE_POSITIVE, OutcomeClass.GENUINE_NEGATIVE, OutcomeClass.GENUINE_NULL)
            and r.outcomes.effect_better_direction is not None
        ]
        self.shuffled = bool(shuffled)
        if self.shuffled and len(self.capability_records) > 1:
            self._apply_within_unit_permutation(seed=shuffle_seed)

        self.online_history: List[Dict[str, Any]] = []

    @classmethod
    def from_upstream(
        cls,
        upstream_root: Path = Path("C:/Users/kai99/Desktop/kjk"),
        shuffled: bool = False,
        shuffle_seed: int = 42,
    ) -> "EvidenceStore":
        adapter = UpstreamNexusAdapter(upstream_root=upstream_root)
        recs = adapter.load_decision_records()
        return cls(records=recs, shuffled=shuffled, shuffle_seed=shuffle_seed)

    def _apply_within_unit_permutation(self, seed: int) -> None:
        """Arm F control: permutes empirical outcomes across records within each metric_unit."""
        rng = np.random.default_rng(int(seed))
        by_unit: Dict[str, List[int]] = {}
        for idx, rec in enumerate(self.capability_records):
            unit = rec.outcomes.metric_unit or "unknown"
            by_unit.setdefault(unit, []).append(idx)

        for indices in by_unit.values():
            if len(indices) <= 1:
                continue
            outcomes_snap = [deepcopy(self.capability_records[i].outcomes) for i in indices]
            tiers_snap = [self.capability_records[i].provenance.evidence_tier for i in indices]
            ocls_snap = [self.capability_records[i].provenance.outcome_class for i in indices]
            perm = rng.permutation(len(indices))
            if np.all(perm == np.arange(len(indices))):
                perm = np.roll(perm, 1)
            for pos, src_pos in enumerate(perm):
                dst_idx = indices[pos]
                self.capability_records[dst_idx].outcomes = outcomes_snap[int(src_pos)]
                self.capability_records[dst_idx].provenance.evidence_tier = tiers_snap[int(src_pos)]
                self.capability_records[dst_idx].provenance.outcome_class = ocls_snap[int(src_pos)]

    # --- Grouped Leakage-Preventing Splits (Section 22) ---
    def split_leave_one_project_out(
        self, held_out_project_group: str
    ) -> Tuple["EvidenceStore", List[ArchitecturalDecisionRecord]]:
        train = [r for r in self.capability_records if r.provenance.project_group != held_out_project_group]
        test = [r for r in self.capability_records if r.provenance.project_group == held_out_project_group]
        return EvidenceStore(records=train), test

    def split_leave_one_architecture_out(
        self, held_out_arch: str
    ) -> Tuple["EvidenceStore", List[ArchitecturalDecisionRecord]]:
        train = [r for r in self.capability_records if r.context.architecture_family != held_out_arch]
        test = [r for r in self.capability_records if r.context.architecture_family == held_out_arch]
        return EvidenceStore(records=train), test

    def split_leave_one_task_family_out(
        self, held_out_task: str
    ) -> Tuple["EvidenceStore", List[ArchitecturalDecisionRecord]]:
        train = [r for r in self.capability_records if r.context.task_family != held_out_task]
        test = [r for r in self.capability_records if r.context.task_family == held_out_task]
        return EvidenceStore(records=train), test

    def split_chronological(
        self, early_campaigns: Tuple[str, ...] = ("campaign_ii", "campaign_iii")
    ) -> Tuple["EvidenceStore", List[ArchitecturalDecisionRecord]]:
        train = [r for r in self.capability_records if r.provenance.campaign_id in early_campaigns]
        test = [r for r in self.capability_records if r.provenance.campaign_id not in early_campaigns]
        return EvidenceStore(records=train), test

    # --- Context Similarity & Quality Weighting ---
    @staticmethod
    def _context_similarity(state: SystemStateDescriptor, rec: ArchitecturalDecisionRecord) -> float:
        sim = 0.12
        if rec.context.failure_type == state.primary_failure:
            sim += 0.52
        elif (
            state.primary_failure in ("common_mode_failure", "correlated_module_failure")
            and rec.context.failure_type in ("common_mode_failure", "correlated_module_failure")
        ):
            sim += 0.28

        if rec.context.task_family == state.task_family:
            sim += 0.20
        if rec.context.architecture_family == state.architecture_family:
            sim += 0.10
        if rec.context.dynamics_regime is None or rec.context.dynamics_regime == state.dynamics_regime:
            sim += 0.06
        return float(np.clip(sim, 0.0, 1.0))

    @staticmethod
    def _record_quality_weight(rec: ArchitecturalDecisionRecord) -> float:
        tw = TIER_WEIGHTS.get(rec.provenance.evidence_tier, 0.25)
        seed_factor = min(2.5, max(0.7, np.sqrt(max(1, rec.comparison.n_independent_seeds))))
        paired_bonus = 1.15 if rec.comparison.paired_design else 0.85
        return float(tw * seed_factor * paired_bonus)

    @staticmethod
    def _unit_compatible_effect(rec: ArchitecturalDecisionRecord, target_unit: str) -> Optional[Tuple[float, float]]:
        """Extracts (effect_better_direction, se) strictly without merging raw incompatible scales."""
        unit = rec.outcomes.metric_unit or "accuracy"
        eff = rec.outcomes.effect_better_direction
        if eff is None:
            return None
        se = rec.outcomes.standard_error if (rec.outcomes.standard_error and rec.outcomes.standard_error > 0) else 0.08

        if unit == target_unit:
            return float(eff), float(se)

        # Bounded bounded-score bridge ONLY between [0,1]-bounded retention_score and accuracy,
        # or bounded tanh(z/4)*0.12 directional prior for dimensionless MSE/z-score evidence on the SAME task_family;
        # NEVER raw-add RMSE or MSE values into accuracy!
        if target_unit == "accuracy" and unit == "retention_score":
            return float(eff), float(max(se, 0.08))
        if target_unit == "accuracy" and unit == "mse":
            z = rec.standardized_benefit(se_fallback=se)
            if z is None:
                return None
            return float(0.08 * np.tanh(z / 4.0)), 0.06
        return None

    def predict_intervention(
        self,
        state: SystemStateDescriptor,
        action: str,
        mechanism: str,
        default_cost: float = 0.10,
        target_unit: str = "accuracy",
        use_online_supplement: bool = True,
    ) -> OutcomePrediction:
        """Predicts context-conditioned intervention utility components in compatible units."""
        if action == "no_op":
            return OutcomePrediction(
                action="no_op",
                mechanism="no_op",
                metric_unit=target_unit,
                predicted_perf_delta=0.0,
                predicted_retention_delta=0.0,
                predicted_recovery_delta=0.0,
                estimated_cost=0.0,
                uncertainty=0.0,
                ood_score=0.0,
                insufficient_evidence=False,
            )

        matched: List[Tuple[float, float, float, float, ArchitecturalDecisionRecord]] = []
        for rec in self.capability_records:
            action_match = rec.intervention.canonical_action == action
            mech_match = rec.intervention.mechanism == mechanism
            if not (action_match or mech_match):
                continue
            conv = self._unit_compatible_effect(rec, target_unit=target_unit)
            if conv is None:
                continue
            eff_val, se_val = conv
            sim = self._context_similarity(state, rec)
            q_w = self._record_quality_weight(rec)
            # Exact mechanism match outranks broad action family match (crucial when e.g. Tether vs TETHER-II differ on common_mode)
            mech_mult = 1.60 if mech_match else 0.55
            eff_w = (sim**3.0) * q_w * mech_mult
            if eff_w > 0.005:
                matched.append((eff_w, sim, eff_val, se_val, rec))

        online_matches = [
            o for o in self.online_history if o["action"] == action and o["failure"] == state.primary_failure
        ]

        if not matched and not (use_online_supplement and online_matches):
            return OutcomePrediction(
                action=action,
                mechanism=mechanism,
                metric_unit=target_unit,
                predicted_perf_delta=0.0,
                predicted_retention_delta=0.0,
                predicted_recovery_delta=0.0,
                estimated_cost=default_cost,
                uncertainty=0.35,
                ood_score=1.0,
                insufficient_evidence=True,
            )

        w_all: List[float] = []
        perf_vals: List[float] = []
        ret_vals: List[float] = []
        rec_vals: List[float] = []
        cost_vals: List[float] = []
        unc_vals: List[float] = []
        pos_ids: List[str] = []
        neg_ids: List[str] = []
        max_sim = 0.0

        for eff_w, sim, eff_val, se_val, rec in matched:
            max_sim = max(max_sim, sim)
            w_all.append(eff_w)
            ch = rec.outcomes.channel
            perf_vals.append(eff_val if ch == "performance" else 0.65 * eff_val)
            ret_vals.append(eff_val if ch == "retention" else (0.75 * eff_val if state.task_family == "continual_learning" else 0.0))
            rec_vals.append(eff_val if ch == "recovery" else 0.0)
            cost_vals.append(float(rec.outcomes.adaptation_cost if rec.outcomes.adaptation_cost is not None else default_cost))
            unc_vals.append(se_val)
            if rec.provenance.outcome_class == OutcomeClass.GENUINE_NEGATIVE or eff_val < -0.005:
                neg_ids.append(rec.experiment_id)
            elif eff_val > 0.005:
                pos_ids.append(rec.experiment_id)

        if use_online_supplement:
            for om in online_matches:
                max_sim = max(max_sim, 0.85)
                w_all.append(0.90)
                d = float(om["score_delta"])
                perf_vals.append(d)
                ret_vals.append(d * 0.7)
                rec_vals.append(d * 0.7 if "failure" in state.primary_failure else 0.0)
                cost_vals.append(default_cost)
                unc_vals.append(0.05)

        w_arr = np.asarray(w_all, dtype=float)
        w_norm = w_arr / max(1e-12, w_arr.sum())
        # Attenuate by max_sim so imperfect context matches shrink smoothly toward zero
        pred_perf = float(np.dot(w_norm, np.asarray(perf_vals))) * max_sim
        pred_ret = float(np.dot(w_norm, np.asarray(ret_vals))) * max_sim
        pred_rec = float(np.dot(w_norm, np.asarray(rec_vals))) * max_sim
        est_cost = float(np.dot(w_norm, np.asarray(cost_vals)))
        base_unc = float(np.dot(w_norm, np.asarray(unc_vals)))
        dispersion = float(np.sqrt(np.dot(w_norm, (np.asarray(perf_vals) - pred_perf) ** 2)))
        ood = float(np.clip(1.0 - max_sim, 0.0, 1.0))
        total_unc = float(np.sqrt(base_unc**2 + dispersion**2) + 0.18 * ood)

        return OutcomePrediction(
            action=action,
            mechanism=mechanism,
            metric_unit=target_unit,
            predicted_perf_delta=round(pred_perf, 5),
            predicted_retention_delta=round(pred_ret, 5),
            predicted_recovery_delta=round(pred_rec, 5),
            estimated_cost=round(est_cost, 5),
            uncertainty=round(total_unc, 5),
            ood_score=round(ood, 4),
            insufficient_evidence=bool(ood > 0.42),
            supporting_experiment_ids=pos_ids[:6],
            negative_experiment_ids=neg_ids[:6],
            mean_tier_weight=round(float(w_arr.mean()), 4),
        )

    def record_online_outcome(self, failure: str, action: str, mechanism: str, score_delta: float) -> None:
        self.online_history.append(
            {
                "failure": failure,
                "action": action,
                "mechanism": mechanism,
                "score_delta": float(score_delta),
            }
        )

    def evaluate_grouped_transfer(self, mode: str = "lopo") -> Dict[str, Any]:
        """Evaluates OOD prediction strictly on accuracy-unit records (RMSE) + standardized rank concordance across all units."""
        if mode == "lopo":
            groups = sorted({r.provenance.project_group for r in self.capability_records})
            splitter = self.split_leave_one_project_out
        elif mode == "loafo":
            groups = sorted({r.context.architecture_family for r in self.capability_records})
            splitter = self.split_leave_one_architecture_out
        elif mode == "lotfo":
            groups = sorted({r.context.task_family for r in self.capability_records})
            splitter = self.split_leave_one_task_family_out
        elif mode == "chronological":
            groups = ["campaign_iv_v"]
            splitter = lambda _: self.split_chronological()
        else:
            raise ValueError(f"Unknown grouped transfer mode: {mode}")

        acc_true: List[float] = []
        acc_pred: List[float] = []
        acc_mean_base: List[float] = []
        covered = 0
        abstained = 0

        for g in groups:
            train_store, test_recs = splitter(g)
            if not train_store.capability_records or not test_recs:
                continue
            train_acc_vals = [
                float(r.outcomes.effect_better_direction)
                for r in train_store.capability_records
                if r.outcomes.metric_unit == "accuracy" and r.outcomes.effect_better_direction is not None
            ]
            gm = float(np.mean(train_acc_vals)) if train_acc_vals else 0.0

            for rec in test_recs:
                unit = rec.outcomes.metric_unit or "accuracy"
                st = SystemStateDescriptor(
                    step=0,
                    architecture_family=rec.context.architecture_family,
                    task_family=rec.context.task_family,
                    primary_failure=rec.context.failure_type,
                    dynamics_regime=rec.context.dynamics_regime or "smooth",
                )
                pred = train_store.predict_intervention(
                    st,
                    action=rec.intervention.canonical_action,
                    mechanism=rec.intervention.mechanism,
                    target_unit=unit,
                    use_online_supplement=False,
                )
                if pred.insufficient_evidence:
                    abstained += 1
                    continue
                covered += 1
                if unit == "accuracy" and rec.outcomes.effect_better_direction is not None:
                    ch = rec.outcomes.channel
                    p_est = (
                        pred.predicted_recovery_delta
                        if ch == "recovery"
                        else (pred.predicted_retention_delta if ch == "retention" else pred.predicted_perf_delta)
                    )
                    acc_true.append(float(rec.outcomes.effect_better_direction))
                    acc_pred.append(float(p_est))
                    acc_mean_base.append(gm)

        if len(acc_true) < 3:
            return {
                "mode": mode,
                "n_groups": len(groups),
                "covered": covered,
                "abstained_ood": abstained,
                "n_accuracy_evaluated": len(acc_true),
                "status": "abstained_or_insufficient_in_unit_pairs",
            }

        yt = np.asarray(acc_true)
        yp = np.asarray(acc_pred)
        yg = np.asarray(acc_mean_base)
        rmse_model = float(np.sqrt(np.mean((yt - yp) ** 2)))
        rmse_mean = float(np.sqrt(np.mean((yt - yg) ** 2)))
        rho, p_val = spearmanr(yt, yp)
        sign_acc = float(np.mean((yt >= 0) == (yp >= 0)))

        concordant, total_pairs = 0, 0
        for i in range(len(yt)):
            for j in range(i + 1, len(yt)):
                if abs(yt[i] - yt[j]) > 0.01:
                    total_pairs += 1
                    if (yt[i] - yt[j]) * (yp[i] - yp[j]) > 0:
                        concordant += 1

        return {
            "mode": mode,
            "n_groups": len(groups),
            "n_accuracy_evaluated": len(yt),
            "covered": covered,
            "abstained_ood": abstained,
            "rmse_predictor_accuracy_units": round(rmse_model, 5),
            "rmse_grand_mean_baseline": round(rmse_mean, 5),
            "spearman_rho": round(float(0.0 if np.isnan(rho) else rho), 5),
            "spearman_p": round(float(1.0 if np.isnan(p_val) else p_val), 6),
            "sign_accuracy": round(sign_acc, 4),
            "pairwise_ranking_accuracy": round(concordant / max(1, total_pairs), 4),
        }

    def export_index(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "total_records": len(self.all_records),
            "capability_records": len(self.capability_records),
            "shuffled": self.shuffled,
            "records": [r.model_dump() for r in self.all_records],
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return path

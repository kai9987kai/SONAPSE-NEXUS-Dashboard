"""NEXUS-TRANSACTIONS & NEXUS-VALIDATOR: Reversible neural self-reconstruction."""

from __future__ import annotations

from copy import deepcopy
import random
from typing import Any, Callable, Dict, List, Optional, Tuple
import uuid

import numpy as np
from pydantic import BaseModel, Field
import torch

from sonapse_nexus.core.connectome import AdaptiveConnectome
from sonapse_nexus.diagnostics.engine import DiagnosticEvent, DiagnosticsEngine
from sonapse_nexus.resources.budget import ResourceLedger, adaptation_or_training_guard


class ValidationOutcome(BaseModel):
    reference_composite_score: float
    candidate_composite_score: float
    score_delta: float
    reference_current_acc: float
    candidate_current_acc: float
    reference_old_acc: float
    candidate_old_acc: float
    is_numerically_stable: bool
    within_resource_limits: bool
    adaptation_steps_spent: int
    accepted: bool
    rejection_reason: Optional[str] = None


class TransactionRecord(BaseModel):
    transaction_id: str
    step: int
    diagnostic_trigger: str
    action: str
    mechanism: str
    supporting_experiment_ids: List[str] = Field(default_factory=list)
    predicted_utility: float = 0.0
    predicted_perf_delta: float = 0.0
    predicted_uncertainty: float = 0.0
    estimated_cost: float = 0.0
    simulation_screen_score: Optional[float] = None
    validation: Optional[ValidationOutcome] = None
    committed: bool = False
    rolled_back: bool = False
    error_message: Optional[str] = None


class CandidateValidator:
    """NEXUS-VALIDATOR: Evaluates candidate vs reference strictly on intervention_val_split."""

    def __init__(self, min_improvement: float = -0.002, max_spectral_radius: float = 2.4) -> None:
        self.min_improvement = float(min_improvement)
        self.max_spectral_radius = float(max_spectral_radius)

    def evaluate_pair(
        self,
        reference: AdaptiveConnectome,
        candidate: AdaptiveConnectome,
        current_task_id: int,
        val_batches: Dict[int, Tuple[torch.Tensor, torch.Tensor]],
        ledger: ResourceLedger,
        steps_spent: int,
        require_positive_gain: bool = True,
    ) -> ValidationOutcome:
        def _score_model(m: AdaptiveConnectome) -> Tuple[float, float, float, bool]:
            was_tr = m.training
            m.eval()
            cur_acc = 0.0
            old_accs: List[float] = []
            finite_ok = True
            with torch.no_grad():
                for tid, (xv, yv) in val_batches.items():
                    logits = m(xv)
                    if not torch.isfinite(logits).all():
                        finite_ok = False
                        return 0.0, 0.0, 0.0, False
                    acc = float((logits.argmax(dim=-1) == yv).float().mean().item())
                    if tid == current_task_id:
                        cur_acc = acc
                    elif tid < current_task_id:
                        old_accs.append(acc)
            if was_tr:
                m.train()
            old_mean = float(np.mean(old_accs)) if old_accs else cur_acc
            composite = 0.55 * cur_acc + 0.45 * old_mean if old_accs else cur_acc
            return composite, cur_acc, old_mean, finite_ok

        ref_comp, ref_cur, ref_old, _ = _score_model(reference)
        cand_comp, cand_cur, cand_old, cand_finite = _score_model(candidate)
        spec_rad = DiagnosticsEngine.compute_spectral_radius(candidate)
        stable = bool(cand_finite and np.isfinite(spec_rad) and spec_rad <= self.max_spectral_radius)
        within_limits = candidate.parameter_count() <= ledger.limits.max_parameters

        delta = cand_comp - ref_comp
        threshold = max(0.002, self.min_improvement) if require_positive_gain else self.min_improvement
        rejection_reason: Optional[str] = None
        accepted = True
        if not stable:
            accepted = False
            rejection_reason = f"numerical_or_spectral_instability(spec={spec_rad:.3f})"
        elif not within_limits:
            accepted = False
            rejection_reason = f"parameter_budget_exceeded({candidate.parameter_count()})"
        elif delta < threshold:
            accepted = False
            rejection_reason = f"insufficient_validation_gain(delta={delta:.4f} < {threshold:.4f})"

        return ValidationOutcome(
            reference_composite_score=round(ref_comp, 5),
            candidate_composite_score=round(cand_comp, 5),
            score_delta=round(delta, 5),
            reference_current_acc=round(ref_cur, 5),
            candidate_current_acc=round(cand_cur, 5),
            reference_old_acc=round(ref_old, 5),
            candidate_old_acc=round(cand_old, 5),
            is_numerically_stable=stable,
            within_resource_limits=within_limits,
            adaptation_steps_spent=int(steps_spent),
            accepted=accepted,
            rejection_reason=rejection_reason,
        )


class ReconstructionTransaction:
    """Encapsulates snapshot, candidate mutation, validation, commit, and exact rollback."""

    def __init__(
        self,
        step: int,
        agent: AdaptiveConnectome,
        optimizer: torch.optim.Optimizer,
        memory_buffer: Any,
        diagnostic_event: DiagnosticEvent,
        proposal: Any,
    ) -> None:
        self.transaction_id = f"tx_{step:04d}_{uuid.uuid4().hex[:8]}"
        self.step = step
        self._orig_agent = agent
        self._orig_optimizer = optimizer
        self._orig_memory = memory_buffer
        self.diagnostic_event = diagnostic_event
        self.proposal = proposal

        # Capture complete state snapshot for exact rollback
        self._agent_snapshot = agent.clone_deep()
        self._opt_lr = float(optimizer.param_groups[0]["lr"])
        self._opt_state_snapshot = deepcopy(optimizer.state_dict())
        self._memory_snapshot = memory_buffer.snapshot() if hasattr(memory_buffer, "snapshot") else None
        self._py_rng = random.getstate()
        self._np_rng = np.random.get_state()
        self._torch_rng = torch.get_rng_state()

        self.candidate_agent: Optional[AdaptiveConnectome] = None
        self.candidate_optimizer: Optional[torch.optim.Optimizer] = None
        self.candidate_memory: Any = None
        self.record = TransactionRecord(
            transaction_id=self.transaction_id,
            step=step,
            diagnostic_trigger=diagnostic_event.primary_failure,
            action=getattr(proposal, "action", "unknown"),
            mechanism=getattr(proposal, "mechanism", "unknown"),
            supporting_experiment_ids=list(getattr(proposal, "supporting_experiment_ids", [])),
            predicted_utility=float(getattr(proposal, "utility", 0.0)),
            predicted_perf_delta=float(getattr(proposal, "predicted_perf_delta", 0.0)),
            predicted_uncertainty=float(getattr(proposal, "uncertainty", 0.0)),
            estimated_cost=float(getattr(proposal, "estimated_cost", 0.0)),
            simulation_screen_score=getattr(proposal, "simulation_score", None),
        )

    def execute_and_validate(
        self,
        apply_fn: Callable[[AdaptiveConnectome, float, Any], Tuple[AdaptiveConnectome, float, int]],
        validator: CandidateValidator,
        current_task_id: int,
        val_batches: Dict[int, Tuple[torch.Tensor, torch.Tensor]],
        ledger: ResourceLedger,
        require_positive_gain: bool = True,
    ) -> Tuple[AdaptiveConnectome, torch.optim.Optimizer, TransactionRecord]:
        with adaptation_or_training_guard():
            try:
                cand_model = self._agent_snapshot.clone_deep()
                cand_mem = deepcopy(self._orig_memory) if self._orig_memory is not None else None
                cand_model, new_lr, steps_spent = apply_fn(cand_model, self._opt_lr, cand_mem)

                outcome = validator.evaluate_pair(
                    reference=self._agent_snapshot,
                    candidate=cand_model,
                    current_task_id=current_task_id,
                    val_batches=val_batches,
                    ledger=ledger,
                    steps_spent=steps_spent,
                    require_positive_gain=require_positive_gain,
                )
                self.record.validation = outcome
                if outcome.accepted:
                    return self._commit(cand_model, new_lr, cand_mem)
                return self.rollback()
            except Exception as exc:
                self.record.error_message = f"{type(exc).__name__}: {exc}"
                return self.rollback(restore_rng=True)

    def _commit(
        self, cand_model: AdaptiveConnectome, new_lr: float, cand_mem: Any
    ) -> Tuple[AdaptiveConnectome, torch.optim.Optimizer, TransactionRecord]:
        cand_model.metadata.intervention_history.append(
            {
                "transaction_id": self.transaction_id,
                "step": self.step,
                "action": self.record.action,
                "mechanism": self.record.mechanism,
                "score_delta": self.record.validation.score_delta if self.record.validation else 0.0,
            }
        )
        if cand_mem is not None and hasattr(self._orig_memory, "restore"):
            self._orig_memory.restore(cand_mem.snapshot())
            self._orig_memory.on_encoder_updated(cand_model)
        new_opt = torch.optim.Adam(cand_model.parameters(), lr=float(new_lr))
        self.record.committed = True
        self.record.rolled_back = False
        return cand_model, new_opt, self.record

    def rollback(self, restore_rng: bool = False) -> Tuple[AdaptiveConnectome, torch.optim.Optimizer, TransactionRecord]:
        restored_model = self._agent_snapshot.clone_deep()
        restored_opt = torch.optim.Adam(restored_model.parameters(), lr=self._opt_lr)
        try:
            restored_opt.load_state_dict(deepcopy(self._opt_state_snapshot))
        except Exception:
            pass
        if self._memory_snapshot is not None and hasattr(self._orig_memory, "restore"):
            self._orig_memory.restore(self._memory_snapshot)
        if restore_rng:
            random.setstate(self._py_rng)
            np.random.set_state(self._np_rng)
            torch.set_rng_state(self._torch_rng)
        self.record.committed = False
        self.record.rolled_back = True
        return restored_model, restored_opt, self.record


class TransactionManager:
    """Manages reversible architectural transactions and preserves rejected records as scientific data."""

    def __init__(self, validator: Optional[CandidateValidator] = None) -> None:
        self.validator = validator or CandidateValidator()
        self.ledger_records: List[TransactionRecord] = []

    def begin(
        self,
        step: int,
        agent: AdaptiveConnectome,
        optimizer: torch.optim.Optimizer,
        memory_buffer: Any,
        diagnostic_event: DiagnosticEvent,
        proposal: Any,
    ) -> ReconstructionTransaction:
        return ReconstructionTransaction(
            step=step,
            agent=agent,
            optimizer=optimizer,
            memory_buffer=memory_buffer,
            diagnostic_event=diagnostic_event,
            proposal=proposal,
        )

    def record(self, tx_record: TransactionRecord) -> None:
        self.ledger_records.append(tx_record)

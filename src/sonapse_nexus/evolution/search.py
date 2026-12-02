"""NEXUS-EVOLUTION: Bounded CPU-friendly architecture mutation search recording failed candidates."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple

import numpy as np
from pydantic import BaseModel
import torch
import torch.nn.functional as F

from sonapse_nexus.core.connectome import AdaptiveConnectome
from sonapse_nexus.diagnostics.engine import SystemStateDescriptor
from sonapse_nexus.evidence.store import EvidenceStore
from sonapse_nexus.genesis.plasticity import (
    add_zero_init_connections,
    expand_neurons_function_preserving,
    prune_unimportant_connections,
)
from sonapse_nexus.resources.budget import ResourceLedger


class CandidateEvalRecord(BaseModel):
    candidate_id: str
    policy: str
    mutation_operator: str
    val_accuracy: float
    parameter_count: int
    fitness: float
    accepted: bool


class BoundedEvolutionEngine:
    """Small sequential candidate evaluator (max population <= 4) preserving all negative results."""

    MUTATION_OPERATORS = (
        "add_function_preserving_neurons",
        "add_connections",
        "prune_connections",
        "switch_damped_oscillatory",
        "enable_dual_soma",
    )

    def __init__(self, max_population: int = 4, seed: int = 42) -> None:
        self.max_population = max(1, min(6, int(max_population)))
        self.rng = np.random.default_rng(int(seed))
        self.evaluated_history: List[CandidateEvalRecord] = []
        self.failed_candidates: List[CandidateEvalRecord] = []

    def propose_mutations(
        self,
        policy: str,
        state: SystemStateDescriptor,
        evidence_store: EvidenceStore,
    ) -> List[str]:
        if policy == "random":
            return list(self.rng.choice(self.MUTATION_OPERATORS, size=self.max_population, replace=True))
        if policy == "evidence_guided":
            scored = []
            for op in self.MUTATION_OPERATORS:
                mech_map = {
                    "add_function_preserving_neurons": "function_preserving_neurogenesis",
                    "add_connections": "function_preserving_neurogenesis",
                    "prune_connections": "magnitude_synapse_pruning",
                    "switch_damped_oscillatory": "nonlinear_recursion_host",
                    "enable_dual_soma": "dual_soma_conversion",
                }
                pred = evidence_store.predict_intervention(state, action=op, mechanism=mech_map[op])
                scored.append((pred.predicted_perf_delta - 0.25 * pred.estimated_cost, op))
            scored.sort(reverse=True)
            return [op for _, op in scored[: self.max_population]]
        return list(self.MUTATION_OPERATORS[: self.max_population])

    def run_generation(
        self,
        parent: AdaptiveConnectome,
        policy: str,
        state: SystemStateDescriptor,
        evidence_store: EvidenceStore,
        x_tr: torch.Tensor,
        y_tr: torch.Tensor,
        x_val: torch.Tensor,
        y_val: torch.Tensor,
        ledger: ResourceLedger,
        fine_tune_steps: int = 6,
    ) -> Tuple[AdaptiveConnectome, List[CandidateEvalRecord]]:
        with torch.no_grad():
            base_acc = float((parent(x_val).argmax(dim=-1) == y_val).float().mean().item())
        base_fitness = base_acc - 0.02 * (parent.parameter_count() / max(1, ledger.limits.max_parameters))

        best_model = parent
        best_fitness = base_fitness
        gen_records: List[CandidateEvalRecord] = []

        ops = self.propose_mutations(policy=policy, state=state, evidence_store=evidence_store)
        for idx, op in enumerate(ops):
            cand = parent.clone_deep()
            if op == "add_function_preserving_neurons":
                expand_neurons_function_preserving(cand, num_new=6, max_neurons=96, seed=idx + 11)
            elif op == "add_connections":
                add_zero_init_connections(cand, fraction=0.15, seed=idx + 23)
            elif op == "prune_connections":
                prune_unimportant_connections(cand, fraction=0.15)
            elif op == "switch_damped_oscillatory":
                cand.dynamics_type = "damped_oscillatory"
            elif op == "enable_dual_soma":
                cand.dual_soma_enabled = True

            if cand.parameter_count() <= ledger.limits.max_parameters:
                opt = torch.optim.Adam(cand.parameters(), lr=0.025)
                for _ in range(fine_tune_steps):
                    if ledger.remaining_adaptation_steps() <= 0:
                        break
                    opt.zero_grad()
                    loss = F.cross_entropy(cand(x_tr[:48]), y_tr[:48])
                    loss.backward()
                    opt.step()
                    ledger.record_adaptation_step(1)

            with torch.no_grad():
                val_acc = float((cand(x_val).argmax(dim=-1) == y_val).float().mean().item())
            fit = val_acc - 0.02 * (cand.parameter_count() / max(1, ledger.limits.max_parameters))
            accepted = fit > best_fitness + 0.002 and cand.parameter_count() <= ledger.limits.max_parameters
            rec = CandidateEvalRecord(
                candidate_id=f"evo_{policy}_{len(self.evaluated_history):03d}",
                policy=policy,
                mutation_operator=op,
                val_accuracy=round(val_acc, 5),
                parameter_count=cand.parameter_count(),
                fitness=round(fit, 5),
                accepted=accepted,
            )
            self.evaluated_history.append(rec)
            gen_records.append(rec)
            if accepted:
                best_model = cand
                best_fitness = fit
            else:
                self.failed_candidates.append(rec)

        return best_model, gen_records

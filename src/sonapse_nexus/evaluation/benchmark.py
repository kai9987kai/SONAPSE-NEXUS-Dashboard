"""Autonomous adaptation loop and controlled scientific benchmark harness (Arms A-G)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn.functional as F

from sonapse_nexus.core.connectome import AdaptiveConnectome
from sonapse_nexus.diagnostics.engine import DiagnosticsEngine
from sonapse_nexus.environments.suite import (
    ChangingNavigationArena,
    SequentialLifecycleEnvironment,
    build_unknown_dynamics_suite,
)
from sonapse_nexus.evaluation.statistics import (
    holm_bonferroni,
    paired_statistical_comparison,
    relative_functional_recovery,
)
from sonapse_nexus.evidence.store import EvidenceStore
from sonapse_nexus.genesis.plasticity import (
    expand_neurons_function_preserving,
    prune_unimportant_connections,
)
from sonapse_nexus.governor.controller import NexusGovernor
from sonapse_nexus.graft.tether_graft import (
    PretrainedDonorBank,
    apply_uncalibrated_direct_graft,
    apply_verified_tether_graft,
    inject_connectome_damage,
)
from sonapse_nexus.memory.replay import ConstrainedReplayMemory
from sonapse_nexus.oneiris.world_model import LatentWorldModel
from sonapse_nexus.recursion.simulator import InternalDynamicsSimulator
from sonapse_nexus.resources.budget import (
    ResourceLedger,
    ResourceLimits,
    adaptation_or_training_guard,
)
from sonapse_nexus.specialists.modules import SpecialistRouter
from sonapse_nexus.transactions.manager import CandidateValidator, TransactionManager

ARM_TO_MODE: Dict[str, str] = {
    "A": "static",
    "B": "random_compatible",
    "C": "manual_rules",
    "D": "evidence_guided",
    "E": "evidence_plus_simulation",
    "F": "shuffled_evidence",
    "G": "online_only",
    "H": "conventional_cl_baseline",
}


def _evaluate_sealed_tasks(
    model: AdaptiveConnectome, env: SequentialLifecycleEnvironment, up_to_task: int
) -> Dict[int, float]:
    """Passive final/milestone evaluation on sealed_test_split (never called inside adaptation guard)."""
    was_tr = model.training
    model.eval()
    accs: Dict[int, float] = {}
    with torch.no_grad():
        for tid in range(up_to_task + 1):
            ts = env.tasks[tid]
            logits = model(ts.x_sealed_test)
            accs[tid] = float((logits.argmax(dim=-1) == ts.y_sealed_test).float().mean().item())
    if was_tr:
        model.train()
    return accs


def _fit_raw_pixel_reference(x_tr: torch.Tensor, y_tr: torch.Tensor, seed: int) -> torch.nn.Linear:
    """Fits lightweight input-level linear anchor on current task train split for disagreement diagnostics."""
    torch.manual_seed(seed)
    lin = torch.nn.Linear(x_tr.shape[-1], 10)
    opt = torch.optim.Adam(lin.parameters(), lr=0.05)
    rng = np.random.default_rng(seed)
    for _ in range(30):
        idx = rng.choice(len(x_tr), size=min(64, len(x_tr)), replace=False)
        opt.zero_grad()
        loss = F.cross_entropy(lin(x_tr[idx]), y_tr[idx])
        loss.backward()
        opt.step()
    return lin


def run_lifecycle_arm(
    arm: str,
    seed: int,
    upstream_root: Path = Path("C:/Users/kai99/Desktop/kjk"),
    steps_per_phase: int = 45,
    batch_size: int = 32,
    hidden_dim: int = 24,
    max_memory_floats: int = 1280,
    max_adaptation_steps: int = 84,
    damage_mode: str = "common_mode_failure",
    initial_replay_override: Optional[str] = None,
    replay_upgrade_strategy: str = "reservoir",
    inhibit_corrupted_core: bool = True,
    preloaded_records: Optional[List[Any]] = None,
    save_checkpoint_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Executes one complete lifecycle experiment for a single benchmark arm and seed."""
    mode = ARM_TO_MODE.get(arm, arm)
    limits = ResourceLimits(
        min_free_disk_gb=15.0,
        max_ram_mb=2560.0,
        max_parameters=32768,
        max_memory_floats=max_memory_floats,
        max_adaptation_steps=max_adaptation_steps,
        cpu_threads=2,
    )
    ledger = ResourceLedger(limits=limits, upstream_root=upstream_root)
    ledger.configure_cpu()
    ledger.check_safety()

    env = SequentialLifecycleEnvironment(seed=seed, protocol="decisive_lifecycle")
    if preloaded_records is not None:
        evidence_store = EvidenceStore(
            records=preloaded_records,
            shuffled=(mode == "shuffled_evidence"),
            shuffle_seed=seed + 909,
        )
    else:
        evidence_store = EvidenceStore.from_upstream(
            upstream_root=upstream_root,
            shuffled=(mode == "shuffled_evidence"),
            shuffle_seed=seed + 909,
        )

    torch.manual_seed(seed)
    np.random.seed(seed)
    agent = AdaptiveConnectome(
        input_dim=64,
        hidden_dim=hidden_dim,
        output_dim=10,
        num_regions=3,
        leak_alpha=0.60,
        sparsity=0.25,
        seed=seed,
    )
    optimizer = torch.optim.Adam(agent.parameters(), lr=0.03)
    init_replay_strategy = (
        initial_replay_override
        if initial_replay_override is not None
        else ("reservoir" if mode == "conventional_cl_baseline" else "none")
    )
    memory = ConstrainedReplayMemory(
        max_floats=max_memory_floats,
        strategy=init_replay_strategy,
        replay_fraction=0.50,
        seed=seed,
    )
    memory.on_encoder_updated(agent)
    diagnostics = DiagnosticsEngine()
    governor = NexusGovernor(mode=mode, check_interval_steps=15, seed=seed + 500)
    tx_manager = TransactionManager(validator=CandidateValidator(min_improvement=0.002))
    simulator = InternalDynamicsSimulator() if mode == "evidence_plus_simulation" else None
    donor_bank = PretrainedDonorBank(input_dim=64, hidden_dim=16, output_dim=10, seed=seed + 77)

    rng = np.random.default_rng(seed + 1234)
    after_phase_sealed: Dict[int, float] = {}
    curve_telemetry: List[Dict[str, Any]] = []
    global_step = 0

    # Phases 0, 1, 2: Sequential Continual Learning Across Task Shifts
    for phase_idx in range(3):
        task = env.tasks[phase_idx]
        raw_ref = _fit_raw_pixel_reference(task.x_train, task.y_train, seed=seed + phase_idx * 13)
        val_map = {t: (env.tasks[t].x_val, env.tasks[t].y_val) for t in range(phase_idx + 1)}

        for local_step in range(1, steps_per_phase + 1):
            global_step += 1
            with adaptation_or_training_guard():
                idx = rng.choice(len(task.x_train), size=min(batch_size, len(task.x_train)), replace=False)
                xb_raw, yb_raw = task.x_train[idx], task.y_train[idx]
                xb, yb = memory.mix_with_batch(xb_raw, yb_raw)

                optimizer.zero_grad()
                logits, tele = agent.forward_with_telemetry(xb)
                per_loss = F.cross_entropy(logits, yb, reduction="none")
                loss = per_loss.mean() + agent.ewc_penalty()
                loss.backward()
                grad_norm = agent.accumulate_importance_and_mask_grads()
                torch.nn.utils.clip_grad_norm_(agent.parameters(), max_norm=5.0)
                optimizer.step()

                # Record raw current task examples into persistent memory (active only once governor enables strategy)
                with torch.no_grad():
                    raw_losses = F.cross_entropy(agent(xb_raw), yb_raw, reduction="none")
                memory.record_batch(
                    xb_raw,
                    yb_raw,
                    task_id=phase_idx,
                    per_sample_loss=raw_losses,
                    encoder_version=agent.encoder_version_hash(),
                )
                diagnostics.record_step(float(loss.item()), grad_norm)
                ledger.record_training_step(1, interactions=len(xb_raw))

                if governor.intervention_due(global_step):
                    with torch.no_grad():
                        anchor_probs = F.softmax(raw_ref(task.x_val), dim=-1)
                    diag_event, state_desc = diagnostics.diagnose(
                        step=global_step,
                        model=agent,
                        current_task_id=phase_idx,
                        val_batches=val_map,
                        task_family="continual_learning",
                        memory_floats_used=memory.floats_used(),
                        raw_anchor_probs=anchor_probs,
                    )
                    agent, optimizer = _run_governor_cycle(
                        step=global_step,
                        agent=agent,
                        optimizer=optimizer,
                        memory=memory,
                        diag_event=diag_event,
                        state_desc=state_desc,
                        governor=governor,
                        evidence_store=evidence_store,
                        tx_manager=tx_manager,
                        simulator=simulator,
                        current_task_id=phase_idx,
                        task_x_train=task.x_train,
                        task_y_train=task.y_train,
                        val_map=val_map,
                        ledger=ledger,
                        donor_bank=donor_bank,
                        rng=rng,
                        replay_upgrade_strategy=replay_upgrade_strategy,
                        inhibit_corrupted_core=inhibit_corrupted_core,
                    )

        sealed_now = _evaluate_sealed_tasks(agent, env, up_to_task=phase_idx)
        after_phase_sealed[phase_idx] = sealed_now[phase_idx]
        curve_telemetry.append(
            {
                "step": global_step,
                "phase": f"task_{phase_idx}",
                "sealed_accs": {str(k): round(v, 5) for k, v in sealed_now.items()},
                "mean_sealed_acc": round(float(np.mean(list(sealed_now.values()))), 5),
                "params": agent.parameter_count(),
                "memory_floats": memory.floats_used(),
            }
        )

    # Pre-damage sealed evaluation across all 3 tasks
    pre_damage_sealed = _evaluate_sealed_tasks(agent, env, up_to_task=2)
    pre_damage_mean = float(np.mean(list(pre_damage_sealed.values())))
    pre_damage_task2 = float(pre_damage_sealed[2])

    # Phase 3: Acute Neural Damage + Autonomous Reconstruction & Recovery
    task2 = env.tasks[2]
    val_map_all = {t: (env.tasks[t].x_val, env.tasks[t].y_val) for t in range(3)}
    raw_ref_t2 = _fit_raw_pixel_reference(task2.x_train, task2.y_train, seed=seed + 99)

    with torch.no_grad():
        pre_val_t2 = float((agent(task2.x_val).argmax(dim=-1) == task2.y_val).float().mean().item())
    inject_connectome_damage(agent, mode=damage_mode, severity=0.75, seed=seed + 404)
    diagnostics.notify_damage_event(pre_acc=pre_val_t2, mode=damage_mode)

    damaged_sealed = _evaluate_sealed_tasks(agent, env, up_to_task=2)
    damaged_mean = float(np.mean(list(damaged_sealed.values())))
    damaged_task2 = float(damaged_sealed[2])

    curve_telemetry.append(
        {
            "step": global_step,
            "phase": "post_damage_immediate",
            "sealed_accs": {str(k): round(v, 5) for k, v in damaged_sealed.items()},
            "mean_sealed_acc": round(damaged_mean, 5),
            "params": agent.parameter_count(),
            "memory_floats": memory.floats_used(),
        }
    )

    recovery_steps_to_80pct: Optional[int] = None
    for rec_step in range(1, 31):
        global_step += 1
        with adaptation_or_training_guard():
            # Trigger immediate diagnostic & governor check right after damage (rec_step == 1 or interval)
            if rec_step in (1, 12, 24) and governor.mode not in ("static", "conventional_cl_baseline"):
                with torch.no_grad():
                    anchor_probs = F.softmax(raw_ref_t2(task2.x_val), dim=-1)
                diag_event, state_desc = diagnostics.diagnose(
                    step=global_step,
                    model=agent,
                    current_task_id=2,
                    val_batches=val_map_all,
                    task_family="damage_recovery",
                    memory_floats_used=memory.floats_used(),
                    raw_anchor_probs=anchor_probs,
                )
                agent, optimizer = _run_governor_cycle(
                    step=global_step,
                    agent=agent,
                    optimizer=optimizer,
                    memory=memory,
                    diag_event=diag_event,
                    state_desc=state_desc,
                    governor=governor,
                    evidence_store=evidence_store,
                    tx_manager=tx_manager,
                    simulator=simulator,
                    current_task_id=2,
                    task_x_train=task2.x_train,
                    task_y_train=task2.y_train,
                    val_map=val_map_all,
                    ledger=ledger,
                    donor_bank=donor_bank,
                    rng=rng,
                    replay_upgrade_strategy=replay_upgrade_strategy,
                    inhibit_corrupted_core=inhibit_corrupted_core,
                )

            idx = rng.choice(len(task2.x_train), size=min(batch_size, len(task2.x_train)), replace=False)
            xb_raw, yb_raw = task2.x_train[idx], task2.y_train[idx]
            xb, yb = memory.mix_with_batch(xb_raw, yb_raw)
            optimizer.zero_grad()
            logits = agent(xb)
            loss = F.cross_entropy(logits, yb) + agent.ewc_penalty()
            loss.backward()
            grad_norm = agent.accumulate_importance_and_mask_grads()
            torch.nn.utils.clip_grad_norm_(agent.parameters(), max_norm=5.0)
            optimizer.step()
            diagnostics.record_step(float(loss.item()), grad_norm)
            ledger.record_training_step(1, interactions=len(xb_raw))

            with torch.no_grad():
                cur_val_t2 = float((agent(task2.x_val).argmax(dim=-1) == task2.y_val).float().mean().item())
            diagnostics.clear_damage_flag_if_recovered(cur_val_t2)
            if recovery_steps_to_80pct is None and cur_val_t2 >= 0.80 * max(0.1, pre_val_t2):
                recovery_steps_to_80pct = rec_step

    final_sealed = _evaluate_sealed_tasks(agent, env, up_to_task=2)
    final_mean_acc = float(np.mean(list(final_sealed.values())))
    final_task2_acc = float(final_sealed[2])
    old_tasks_final = float(np.mean([final_sealed[0], final_sealed[1]]))
    old_tasks_peak = float(np.mean([after_phase_sealed[0], after_phase_sealed[1]]))
    retention_ratio = float(old_tasks_final / max(0.05, old_tasks_peak))
    bwt = float(np.mean([final_sealed[i] - after_phase_sealed[i] for i in (0, 1)]))
    forgetting = float(np.mean([max(0.0, after_phase_sealed[i] - final_sealed[i]) for i in (0, 1)]))
    rel_recovery_t2 = relative_functional_recovery(pre_damage_task2, damaged_task2, final_task2_acc)
    rel_recovery_all = relative_functional_recovery(pre_damage_mean, damaged_mean, final_mean_acc)

    tx_records = tx_manager.ledger_records
    n_tx = len(tx_records)
    n_committed = sum(1 for t in tx_records if t.committed)
    n_rejected = sum(1 for t in tx_records if t.rolled_back)
    wasted_steps = sum(
        (t.validation.adaptation_steps_spent if t.validation else 0) for t in tx_records if t.rolled_back
    )

    curve_telemetry.append(
        {
            "step": global_step,
            "phase": "final_recovered",
            "sealed_accs": {str(k): round(v, 5) for k, v in final_sealed.items()},
            "mean_sealed_acc": round(final_mean_acc, 5),
            "params": agent.parameter_count(),
            "memory_floats": memory.floats_used(),
        }
    )
    ledger.check_safety(parameter_count=agent.parameter_count())

    if save_checkpoint_dir is not None:
        save_checkpoint_dir = Path(save_checkpoint_dir)
        save_checkpoint_dir.mkdir(parents=True, exist_ok=True)
        agent.save_checkpoint(save_checkpoint_dir, tag="best")
        torch.save(agent.state_dict(), save_checkpoint_dir / "model_state_dict.pt")

    return {
        "arm": arm,
        "mode": mode,
        "seed": seed,
        "metrics": {
            "final_composite_accuracy": round(final_mean_acc, 5),
            "pre_damage_mean_accuracy": round(pre_damage_mean, 5),
            "damaged_mean_accuracy": round(damaged_mean, 5),
            "final_task2_accuracy": round(final_task2_acc, 5),
            "old_task_retention_ratio": round(retention_ratio, 5),
            "backward_transfer": round(bwt, 5),
            "forgetting": round(forgetting, 5),
            "relative_recovery_task2": round(rel_recovery_t2, 5),
            "relative_recovery_all": round(rel_recovery_all, 5),
            "recovery_steps_to_80pct": recovery_steps_to_80pct if recovery_steps_to_80pct is not None else 31,
            "transactions_attempted": n_tx,
            "transactions_committed": n_committed,
            "transactions_rejected": n_rejected,
            "intervention_acceptance_rate": round(n_committed / max(1, n_tx), 4) if n_tx > 0 else 0.0,
            "wasted_adaptation_steps": wasted_steps,
            "final_parameter_count": agent.parameter_count(),
            "memory_floats_used": memory.floats_used(),
        },
        "sealed_task_accuracies": {str(k): round(v, 5) for k, v in final_sealed.items()},
        "resources": ledger.summary(),
        "transactions": [t.model_dump() for t in tx_records],
        "diagnostics": [d.model_dump() for d in diagnostics.history],
        "topology": agent.export_topology_summary(),
        "curve": curve_telemetry,
    }


def _run_governor_cycle(
    step: int,
    agent: AdaptiveConnectome,
    optimizer: torch.optim.Optimizer,
    memory: ConstrainedReplayMemory,
    diag_event: Any,
    state_desc: Any,
    governor: NexusGovernor,
    evidence_store: EvidenceStore,
    tx_manager: TransactionManager,
    simulator: Optional[InternalDynamicsSimulator],
    current_task_id: int,
    task_x_train: torch.Tensor,
    task_y_train: torch.Tensor,
    val_map: Dict[int, Tuple[torch.Tensor, torch.Tensor]],
    ledger: ResourceLedger,
    donor_bank: PretrainedDonorBank,
    rng: np.random.Generator,
    replay_upgrade_strategy: str = "reservoir",
    inhibit_corrupted_core: bool = True,
) -> Tuple[AdaptiveConnectome, torch.optim.Optimizer]:
    compat = governor.compatible_interventions(
        state=state_desc,
        model=agent,
        ledger=ledger,
        replay_already_active=(memory.strategy != "none"),
    )
    proposal = governor.select(
        state=state_desc,
        compatible=compat,
        evidence_store=evidence_store,
        model=agent,
        simulator=simulator,
        val_probe=val_map[current_task_id],
        ledger=ledger,
    )
    if proposal.action == "no_op":
        return agent, optimizer

    tx = tx_manager.begin(
        step=step,
        agent=agent,
        optimizer=optimizer,
        memory_buffer=memory,
        diagnostic_event=diag_event,
        proposal=proposal,
    )

    def _apply_candidate(
        cand_model: AdaptiveConnectome, cur_lr: float, cand_mem: ConstrainedReplayMemory
    ) -> Tuple[AdaptiveConnectome, float, int]:
        act = proposal.action
        spent = 0
        new_lr = cur_lr
        budget_steps = min(proposal.adaptation_steps_budget, ledger.remaining_adaptation_steps())

        if act == "activate_memory_replay":
            cand_mem.activate(strategy=replay_upgrade_strategy, max_floats=ledger.limits.max_memory_floats)
        elif act == "freeze_important_subgraph":
            cand_model.freeze_top_important_synapses(fraction=0.08, step=step)
        elif act == "apply_soft_ewc_anchor":
            cand_model.enable_soft_ewc(lam=12.0, step=step)
        elif act == "graft_verified_specialist":
            cand_model, gs = apply_verified_tether_graft(
                cand_model,
                x_adapt=task_x_train,
                y_adapt=task_y_train,
                ledger=ledger,
                step=step,
                adapt_steps=max(6, budget_steps),
                donor_bank=donor_bank,
                inhibit_corrupted_core=inhibit_corrupted_core,
            )
            return cand_model, new_lr, gs
        elif act == "uncalibrated_direct_graft":
            cand_model, gs = apply_uncalibrated_direct_graft(cand_model, step=step, seed=step + 3)
            spent += gs
        elif act == "confidence_gated_recompute":
            # Confidence-only gate: leaves overconfident fabricated readout intact when softmax max-prob > 0.5
            with torch.no_grad():
                probs = F.softmax(cand_model(task_x_train[:32]), dim=-1)
                if float(probs.max(dim=-1).values.mean().item()) < 0.50:
                    cand_model.V_out.normal_(0.0, 0.1)
        elif act == "add_function_preserving_neurons":
            expand_neurons_function_preserving(cand_model, num_new=8, step=step, max_neurons=96, seed=step)
        elif act == "prune_connections":
            prune_unimportant_connections(cand_model, fraction=0.15, step=step)
        elif act == "enable_dual_soma":
            cand_model.dual_soma_enabled = True
        elif act == "introduce_uncalibrated_moe_router":
            router = SpecialistRouter(
                input_dim=cand_model.input_dim,
                hidden_dim=12,
                output_dim=cand_model.output_dim,
                routing_mode="marker_free_soft",
            )
            # Blend uncalibrated soft router logits poorly without domain markers
            with torch.no_grad():
                cand_model.V_out.mul_(0.55)
            cand_model.add_module("uncalibrated_router", router)
        elif act == "stabilise_dynamics_and_lr":
            with torch.no_grad():
                cand_model.W_rec.mul_(0.72)
            new_lr = max(0.005, cur_lr * 0.7)

        # Bounded candidate adaptation steps using available current + replay samples
        cand_opt = torch.optim.Adam(cand_model.parameters(), lr=new_lr)
        for _ in range(budget_steps):
            if ledger.remaining_adaptation_steps() <= 0:
                break
            idx = rng.choice(len(task_x_train), size=min(32, len(task_x_train)), replace=False)
            xb_c, yb_c = task_x_train[idx], task_y_train[idx]
            xb_m, yb_m = cand_mem.mix_with_batch(xb_c, yb_c)
            cand_opt.zero_grad()
            l_val = F.cross_entropy(cand_model(xb_m), yb_m) + cand_model.ewc_penalty()
            l_val.backward()
            cand_model.accumulate_importance_and_mask_grads()
            torch.nn.utils.clip_grad_norm_(cand_model.parameters(), max_norm=5.0)
            cand_opt.step()
            ledger.record_adaptation_step(1)
            spent += 1

        return cand_model, new_lr, spent

    agent, optimizer, tx_rec = tx.execute_and_validate(
        apply_fn=_apply_candidate,
        validator=tx_manager.validator,
        current_task_id=current_task_id,
        val_batches=val_map,
        ledger=ledger,
        require_positive_gain=True,
    )
    tx_manager.record(tx_rec)
    score_delta = tx_rec.validation.score_delta if tx_rec.validation is not None else -0.05
    governor.observe_transaction_result(diag_event.primary_failure, proposal, score_delta, evidence_store)
    return agent, optimizer


def run_seven_arm_benchmark(
    seeds: List[int],
    arms: List[str] = ["A", "B", "C", "D", "E", "F", "G"],
    upstream_root: Path = Path("C:/Users/kai99/Desktop/kjk"),
    steps_per_phase: int = 45,
) -> Dict[str, Any]:
    """Runs Arms A-G (or A-H) paired across seeds and computes predeclared Holm-corrected statistics."""
    from sonapse_nexus.adapters.upstream_nexus import UpstreamNexusAdapter

    cached_records = UpstreamNexusAdapter(upstream_root=upstream_root).load_decision_records()
    per_arm_runs: Dict[str, List[Dict[str, Any]]] = {a: [] for a in arms}
    for s in seeds:
        for a in arms:
            res = run_lifecycle_arm(
                arm=a,
                seed=int(s),
                upstream_root=upstream_root,
                steps_per_phase=steps_per_phase,
                preloaded_records=cached_records,
            )
            per_arm_runs[a].append(res)

    summaries: Dict[str, Any] = {}
    for a, runs in per_arm_runs.items():
        keys = list(runs[0]["metrics"].keys())
        summaries[a] = {
            "mode": ARM_TO_MODE.get(a, a),
            "n_seeds": len(runs),
            "means": {k: round(float(np.mean([r["metrics"][k] for r in runs])), 5) for k in keys},
            "sds": {
                k: round(float(np.std([r["metrics"][k] for r in runs], ddof=1)) if len(runs) > 1 else 0.0, 5)
                for k in keys
            },
        }

    # Primary predeclared H1-H3 & H6 contrasts on final_composite_accuracy
    contrasts: Dict[str, Any] = {}
    primary_pvals: Dict[str, float] = {}
    if "D" in per_arm_runs:
        d_scores = [r["metrics"]["final_composite_accuracy"] for r in per_arm_runs["D"]]
        for other in [a for a in arms if a != "D"]:
            o_scores = [r["metrics"]["final_composite_accuracy"] for r in per_arm_runs[other]]
            cname = f"D_minus_{other}"
            comp = paired_statistical_comparison(d_scores, o_scores)
            contrasts[cname] = comp
            if other in ("A", "B", "C"):
                primary_pvals[cname] = comp["permutation_p"]

    if "E" in per_arm_runs and "D" in per_arm_runs:
        e_scores = [r["metrics"]["final_composite_accuracy"] for r in per_arm_runs["E"]]
        d_scores = [r["metrics"]["final_composite_accuracy"] for r in per_arm_runs["D"]]
        contrasts["E_minus_D_accuracy"] = paired_statistical_comparison(e_scores, d_scores)
        e_rej = [float(r["metrics"]["wasted_adaptation_steps"]) for r in per_arm_runs["E"]]
        d_rej = [float(r["metrics"]["wasted_adaptation_steps"]) for r in per_arm_runs["D"]]
        contrasts["E_minus_D_wasted_steps"] = paired_statistical_comparison(e_rej, d_rej)

    holm_h1 = holm_bonferroni(primary_pvals) if primary_pvals else {}
    return {
        "protocol": "seven_arm_decisive_lifecycle",
        "seeds": seeds,
        "arms": arms,
        "arm_summaries": summaries,
        "paired_contrasts": contrasts,
        "holm_family_H1": holm_h1,
        "runs": per_arm_runs,
    }


def run_continual_memory_study(seeds: List[int]) -> Dict[str, Any]:
    """Evaluates all 6 replay strategies + no-memory under identical 512-float storage cap."""
    strategies = ["none", "uniform", "reservoir", "prioritised", "diversity", "compressed"]
    by_strat: Dict[str, List[Dict[str, float]]] = {st: [] for st in strategies}

    for s in seeds:
        env = SequentialLifecycleEnvironment(seed=int(s), protocol="split_continual")
        for st in strategies:
            torch.manual_seed(int(s))
            np.random.seed(int(s))
            model = AdaptiveConnectome(input_dim=64, hidden_dim=32, output_dim=10, seed=int(s))
            opt = torch.optim.Adam(model.parameters(), lr=0.03)
            mem = ConstrainedReplayMemory(max_floats=512, strategy=st, replay_fraction=0.50, seed=int(s))
            rng = np.random.default_rng(int(s) + 88)
            just_after: List[float] = []
            for tid, task in enumerate(env.tasks):
                for _ in range(18):
                    idx = rng.choice(len(task.x_train), size=min(32, len(task.x_train)), replace=False)
                    xb_raw, yb_raw = task.x_train[idx], task.y_train[idx]
                    xb, yb = mem.mix_with_batch(xb_raw, yb_raw)
                    opt.zero_grad()
                    logits = model(xb)
                    loss = F.cross_entropy(logits, yb)
                    loss.backward()
                    opt.step()
                    with torch.no_grad():
                        pl = F.cross_entropy(model(xb_raw), yb_raw, reduction="none")
                    mem.record_batch(xb_raw, yb_raw, task_id=tid, per_sample_loss=pl, encoder_version=model.encoder_version_hash())
                sealed = _evaluate_sealed_tasks(model, env, up_to_task=tid)
                just_after.append(sealed[tid])
            final_sealed = _evaluate_sealed_tasks(model, env, up_to_task=4)
            final_vals = [final_sealed[i] for i in range(5)]
            by_strat[st].append(
                {
                    "mean_final_acc": float(np.mean(final_vals)),
                    "old_task_acc": float(np.mean(final_vals[:-1])),
                    "bwt": float(np.mean([final_vals[i] - just_after[i] for i in range(4)])),
                    "forgetting": float(np.mean([max(0.0, just_after[i] - final_vals[i]) for i in range(4)])),
                    "floats_used": float(mem.floats_used()),
                }
            )

    summary = {
        st: {
            k: round(float(np.mean([r[k] for r in rows])), 5)
            for k in ("mean_final_acc", "old_task_acc", "bwt", "forgetting", "floats_used")
        }
        for st, rows in by_strat.items()
    }
    contrasts = {
        f"{st}_minus_uniform": paired_statistical_comparison(
            [r["mean_final_acc"] for r in by_strat[st]],
            [r["mean_final_acc"] for r in by_strat["uniform"]],
        )
        for st in strategies
        if st != "uniform"
    }
    return {"budget_floats": 512, "seeds": seeds, "summary": summary, "contrasts": contrasts}


def run_hybrid_24seed_ablation(
    seeds: Optional[List[int]] = None,
    upstream_root: Path = Path("C:/Users/kai99/Desktop/kjk"),
    steps_per_phase: int = 45,
) -> Dict[str, Any]:
    """Preregistered 24-seed paired hybrid study uniting step-0 reservoir replay + damaged-head inhibition."""
    from sonapse_nexus.adapters.upstream_nexus import UpstreamNexusAdapter

    panel = seeds if seeds is not None else list(range(1001, 1025))
    cached_records = UpstreamNexusAdapter(upstream_root=upstream_root).load_decision_records()

    arm_specs: List[Tuple[str, str, Optional[str], str, bool]] = [
        # (arm_label, governor_mode, initial_replay_override, replay_upgrade_strategy, inhibit_corrupted_core)
        ("A", "static", "none", "reservoir", True),
        ("H", "conventional_cl_baseline", "reservoir", "reservoir", True),
        ("D_v1", "evidence_guided", "none", "compressed", False),
        ("B_hyb", "random_compatible", "reservoir", "reservoir", True),
        ("C_hyb", "manual_rules", "reservoir", "reservoir", True),
        ("F_hyb", "shuffled_evidence", "reservoir", "reservoir", True),
        ("G_hyb", "online_only", "reservoir", "reservoir", True),
        ("I", "evidence_guided", "reservoir", "reservoir", True),
        ("J", "evidence_plus_simulation", "reservoir", "reservoir", True),
    ]
    arm_labels = [spec[0] for spec in arm_specs]
    per_arm_runs: Dict[str, List[Dict[str, Any]]] = {lbl: [] for lbl in arm_labels}

    for s in panel:
        for lbl, mode_name, init_rep, up_rep, inh_core in arm_specs:
            res = run_lifecycle_arm(
                arm=mode_name,
                seed=int(s),
                upstream_root=upstream_root,
                steps_per_phase=steps_per_phase,
                initial_replay_override=init_rep,
                replay_upgrade_strategy=up_rep,
                inhibit_corrupted_core=inh_core,
                preloaded_records=cached_records,
            )
            res["arm"] = lbl
            per_arm_runs[lbl].append(res)

    summaries: Dict[str, Any] = {}
    for lbl, mode_name, init_rep, up_rep, inh_core in arm_specs:
        runs = per_arm_runs[lbl]
        keys = list(runs[0]["metrics"].keys())
        summaries[lbl] = {
            "mode": mode_name,
            "initial_replay": init_rep,
            "inhibit_corrupted_core": inh_core,
            "n_seeds": len(runs),
            "means": {k: round(float(np.mean([r["metrics"][k] for r in runs])), 5) for k in keys},
            "sds": {
                k: round(float(np.std([r["metrics"][k] for r in runs], ddof=1)) if len(runs) > 1 else 0.0, 5)
                for k in keys
            },
        }

    i_acc = [r["metrics"]["final_composite_accuracy"] for r in per_arm_runs["I"]]
    contrasts: Dict[str, Any] = {}
    primary_pvals: Dict[str, float] = {}
    for other in [lbl for lbl in arm_labels if lbl != "I"]:
        o_acc = [r["metrics"]["final_composite_accuracy"] for r in per_arm_runs[other]]
        cname = f"I_minus_{other}_composite_acc"
        comp = paired_statistical_comparison(i_acc, o_acc)
        contrasts[cname] = comp
        if other in ("H", "F_hyb", "D_v1", "C_hyb", "B_hyb", "G_hyb", "A"):
            primary_pvals[cname] = comp["permutation_p"]

    # Targeted mechanism-decomposition contrasts (retention gap vs Arm H & Arm D_v1; Task-2 recovery; simulation waste)
    i_ret = [r["metrics"]["old_task_retention_ratio"] for r in per_arm_runs["I"]]
    h_ret = [r["metrics"]["old_task_retention_ratio"] for r in per_arm_runs["H"]]
    dv1_ret = [r["metrics"]["old_task_retention_ratio"] for r in per_arm_runs["D_v1"]]
    contrasts["I_minus_H_retention_ratio"] = paired_statistical_comparison(i_ret, h_ret)
    contrasts["I_minus_D_v1_retention_ratio"] = paired_statistical_comparison(i_ret, dv1_ret)

    i_t2 = [r["metrics"]["final_task2_accuracy"] for r in per_arm_runs["I"]]
    h_t2 = [r["metrics"]["final_task2_accuracy"] for r in per_arm_runs["H"]]
    dv1_t2 = [r["metrics"]["final_task2_accuracy"] for r in per_arm_runs["D_v1"]]
    contrasts["I_minus_H_task2_post_damage_acc"] = paired_statistical_comparison(i_t2, h_t2)
    contrasts["I_minus_D_v1_task2_post_damage_acc"] = paired_statistical_comparison(i_t2, dv1_t2)

    j_waste = [float(r["metrics"]["wasted_adaptation_steps"]) for r in per_arm_runs["J"]]
    i_waste = [float(r["metrics"]["wasted_adaptation_steps"]) for r in per_arm_runs["I"]]
    contrasts["J_minus_I_wasted_steps"] = paired_statistical_comparison(j_waste, i_waste)

    holm_primary = holm_bonferroni(primary_pvals)
    return {
        "protocol": "hybrid_24seed_reservoir_and_head_inhibition_ablation",
        "n_evidence_records_ingested": len(cached_records),
        "seeds": panel,
        "arms": arm_labels,
        "arm_summaries": summaries,
        "paired_contrasts": contrasts,
        "holm_primary_family": holm_primary,
        "sample_run_I_first_seed": per_arm_runs["I"][0],
        "per_seed_final_composite_accuracy": {
            lbl: [r["metrics"]["final_composite_accuracy"] for r in per_arm_runs[lbl]]
            for lbl in arm_labels
        },
    }


def run_common_mode_grafting_study(seeds: List[int]) -> Dict[str, Any]:
    """Tests recovery under common_mode_failure across additive (0.5) vs core-inhibited Tether grafting & retraining."""
    policies = [
        "no_recovery",
        "confidence_recompute",
        "uncalibrated_graft",
        "retrain_from_scratch_equal_steps",
        "verified_tether_additive_0.5_graft",
        "verified_tether_fallback_graft",
    ]
    results: Dict[str, List[Dict[str, float]]] = {p: [] for p in policies}

    for s in seeds:
        env = SequentialLifecycleEnvironment(seed=int(s), protocol="decisive_lifecycle")
        t0 = env.tasks[0]
        torch.manual_seed(int(s))
        base = AdaptiveConnectome(input_dim=64, hidden_dim=32, output_dim=10, seed=int(s))
        opt = torch.optim.Adam(base.parameters(), lr=0.03)
        rng = np.random.default_rng(int(s))
        for _ in range(40):
            idx = rng.choice(len(t0.x_train), size=32, replace=False)
            opt.zero_grad()
            F.cross_entropy(base(t0.x_train[idx]), t0.y_train[idx]).backward()
            opt.step()

        pre_acc = _evaluate_sealed_tasks(base, env, 0)[0]
        damaged = base.clone_deep()
        inject_connectome_damage(damaged, mode="common_mode_failure", severity=0.9, seed=int(s) + 5)
        dmg_acc = _evaluate_sealed_tasks(damaged, env, 0)[0]
        donor = PretrainedDonorBank(input_dim=64, hidden_dim=16, output_dim=10, seed=int(s) + 33)

        for pol in policies:
            ledger = ResourceLedger(limits=ResourceLimits(max_adaptation_steps=16))
            cand = damaged.clone_deep()
            if pol == "no_recovery":
                pass
            elif pol == "confidence_recompute":
                with torch.no_grad():
                    conf = F.softmax(cand(t0.x_val[:32]), dim=-1).max(dim=-1).values.mean().item()
                    if conf < 0.50:
                        cand.V_out.normal_(0, 0.1)
            elif pol == "uncalibrated_graft":
                cand, _ = apply_uncalibrated_direct_graft(cand, step=0, seed=int(s))
            elif pol == "retrain_from_scratch_equal_steps":
                cand = AdaptiveConnectome(input_dim=64, hidden_dim=32, output_dim=10, seed=int(s) + 999)
                ropt = torch.optim.Adam(cand.parameters(), lr=0.03)
                for _ in range(16):
                    idx = rng.choice(len(t0.x_train), size=32, replace=False)
                    ropt.zero_grad()
                    F.cross_entropy(cand(t0.x_train[idx]), t0.y_train[idx]).backward()
                    ropt.step()
                    ledger.record_adaptation_step(1)
            elif pol == "verified_tether_additive_0.5_graft":
                cand, _ = apply_verified_tether_graft(
                    cand,
                    t0.x_train,
                    t0.y_train,
                    ledger=ledger,
                    adapt_steps=16,
                    donor_bank=donor,
                    inhibit_corrupted_core=False,
                )
            elif pol == "verified_tether_fallback_graft":
                cand, _ = apply_verified_tether_graft(
                    cand,
                    t0.x_train,
                    t0.y_train,
                    ledger=ledger,
                    adapt_steps=16,
                    donor_bank=donor,
                    inhibit_corrupted_core=True,
                )
            rec_acc = _evaluate_sealed_tasks(cand, env, 0)[0]
            results[pol].append(
                {
                    "pre_acc": pre_acc,
                    "damaged_acc": dmg_acc,
                    "recovered_acc": rec_acc,
                    "relative_recovery": relative_functional_recovery(pre_acc, dmg_acc, rec_acc),
                    "total_steps_with_donor": float(ledger.adaptation_steps + ledger.pretrained_donor_steps),
                }
            )

    summary = {
        pol: {k: round(float(np.mean([r[k] for r in rows])), 5) for k in rows[0]}
        for pol, rows in results.items()
    }
    contrasts = {
        "inhibited_minus_additive_tether_graft": paired_statistical_comparison(
            [r["recovered_acc"] for r in results["verified_tether_fallback_graft"]],
            [r["recovered_acc"] for r in results["verified_tether_additive_0.5_graft"]],
        ),
        "tether_fallback_minus_retrain_equal_steps": paired_statistical_comparison(
            [r["recovered_acc"] for r in results["verified_tether_fallback_graft"]],
            [r["recovered_acc"] for r in results["retrain_from_scratch_equal_steps"]],
        ),
        "tether_fallback_minus_confidence_recompute": paired_statistical_comparison(
            [r["recovered_acc"] for r in results["verified_tether_fallback_graft"]],
            [r["recovered_acc"] for r in results["confidence_recompute"]],
        ),
        "tether_fallback_minus_uncalibrated_graft": paired_statistical_comparison(
            [r["recovered_acc"] for r in results["verified_tether_fallback_graft"]],
            [r["recovered_acc"] for r in results["uncalibrated_graft"]],
        ),
    }
    return {"seeds": seeds, "summary": summary, "contrasts": contrasts}


def run_structural_plasticity_study(seeds: List[int]) -> Dict[str, Any]:
    """Compares small fixed, function-preserving grown, random-init grown, and parameter-matched fixed networks."""
    arms = ["small_fixed_12", "random_grown_12_to_28", "function_preserving_grown_12_to_28", "param_matched_fixed_28"]
    out: Dict[str, List[Dict[str, float]]] = {a: [] for a in arms}

    for s in seeds:
        env = SequentialLifecycleEnvironment(seed=int(s), protocol="decisive_lifecycle")
        t0, t1 = env.tasks[0], env.tasks[1]
        rng = np.random.default_rng(int(s))
        for a in arms:
            init_h = 28 if a == "param_matched_fixed_28" else 12
            torch.manual_seed(int(s))
            m = AdaptiveConnectome(input_dim=64, hidden_dim=init_h, output_dim=10, seed=int(s))
            opt = torch.optim.Adam(m.parameters(), lr=0.03)
            # Phase 1: learn Task 0
            for _ in range(30):
                idx = rng.choice(len(t0.x_train), size=32, replace=False)
                opt.zero_grad()
                F.cross_entropy(m(t0.x_train[idx]), t0.y_train[idx]).backward()
                opt.step()
            pre_growth_acc = _evaluate_sealed_tasks(m, env, 0)[0]
            shock_drop = 0.0
            if a == "function_preserving_grown_12_to_28":
                expand_neurons_function_preserving(m, num_new=16, max_neurons=64, seed=int(s))
                post_birth_acc = _evaluate_sealed_tasks(m, env, 0)[0]
                shock_drop = abs(pre_growth_acc - post_birth_acc)
                opt = torch.optim.Adam(m.parameters(), lr=0.03)
            elif a == "random_grown_12_to_28":
                expand_neurons_function_preserving(m, num_new=16, max_neurons=64, seed=int(s))
                # Overwrite newborn outgoing columns with standard non-zero random init to measure disruption!
                with torch.no_grad():
                    m.V_out[:, 12:] = torch.randn_like(m.V_out[:, 12:]) * 0.35
                post_birth_acc = _evaluate_sealed_tasks(m, env, 0)[0]
                shock_drop = abs(pre_growth_acc - post_birth_acc)
                opt = torch.optim.Adam(m.parameters(), lr=0.03)
            # Phase 2: continue training on combined Task 0 + Task 1
            for _ in range(30):
                i0 = rng.choice(len(t0.x_train), size=16, replace=False)
                i1 = rng.choice(len(t1.x_train), size=16, replace=False)
                xb = torch.cat([t0.x_train[i0], t1.x_train[i1]], dim=0)
                yb = torch.cat([t0.y_train[i0], t1.y_train[i1]], dim=0)
                opt.zero_grad()
                F.cross_entropy(m(xb), yb).backward()
                opt.step()
            sealed = _evaluate_sealed_tasks(m, env, 1)
            out[a].append(
                {
                    "mean_acc": float(np.mean([sealed[0], sealed[1]])),
                    "birth_disruption": float(shock_drop),
                    "params": float(m.parameter_count()),
                }
            )

    summary = {a: {k: round(float(np.mean([r[k] for r in rows])), 6) for k in rows[0]} for a, rows in out.items()}
    contrasts = {
        "fp_grown_minus_small_fixed": paired_statistical_comparison(
            [r["mean_acc"] for r in out["function_preserving_grown_12_to_28"]],
            [r["mean_acc"] for r in out["small_fixed_12"]],
        ),
        "fp_grown_minus_random_grown": paired_statistical_comparison(
            [r["mean_acc"] for r in out["function_preserving_grown_12_to_28"]],
            [r["mean_acc"] for r in out["random_grown_12_to_28"]],
        ),
        "fp_grown_minus_param_matched_fixed": paired_statistical_comparison(
            [r["mean_acc"] for r in out["function_preserving_grown_12_to_28"]],
            [r["mean_acc"] for r in out["param_matched_fixed_28"]],
        ),
    }
    return {"seeds": seeds, "summary": summary, "contrasts": contrasts}


def run_recursion_and_oneiris_study(seeds: List[int]) -> Dict[str, Any]:
    """Environment E (unknown dynamics surrogates) + Environment B (ONEIRIS gated vs ungated planning)."""
    sim = InternalDynamicsSimulator()
    suite = build_unknown_dynamics_suite()
    dyn_rows: Dict[str, List[Dict[str, Any]]] = {k: [] for k in suite}
    for s in seeds:
        for sys_name, (dcls, sdim, fn) in suite.items():
            r = sim.benchmark_surrogates_on_system(fn, state_dim=sdim, seed=int(s))
            r["dyn_class"] = dcls
            dyn_rows[sys_name].append(r)

    dyn_summary = {
        sys_name: {
            "dyn_class": rows[0]["dyn_class"],
            "host_rmse": round(float(np.mean([x["test_rmse"]["host"] for x in rows])), 5),
            "ar2_rmse": round(float(np.mean([x["test_rmse"]["ar2"] for x in rows])), 5),
            "hold_rmse": round(float(np.mean([x["test_rmse"]["hold"] for x in rows])), 5),
            "gated_rmse": round(float(np.mean([x["gate_test_rmse"] for x in rows])), 5),
        }
        for sys_name, rows in dyn_rows.items()
    }

    # Environment B: Reactive vs Ungated Imagination vs Uncertainty-Gated ONEIRIS Imagination
    nav_policies = ["reactive_no_imagination", "ungated_imagination_h3", "uncertainty_gated_oneiris_h3"]
    nav_res: Dict[str, List[float]] = {p: [] for p in nav_policies}
    for s in seeds:
        arena = ChangingNavigationArena(seed=int(s))
        wm = LatentWorldModel(obs_dim=8, num_actions=4, latent_dim=16, seed=int(s))
        # Collect pre-shift trajectories (so shifted hazard layout is partially OOD!)
        obs_list, act_list, rew_list = [], [], []
        rng = np.random.default_rng(int(s))
        for _ in range(48):
            o0 = arena.reset(shifted=False)
            ot, at, rt = [o0], [], []
            for _ in range(3):
                a = int(rng.integers(0, 4))
                o1, rw, _ = arena.step(a)
                ot.append(o1)
                at.append(a)
                rt.append(rw)
            obs_list.append(ot)
            act_list.append(at)
            rew_list.append(rt)
        wm.train_on_trajectories(
            torch.tensor(np.asarray(obs_list), dtype=torch.float32),
            torch.tensor(np.asarray(act_list), dtype=torch.long),
            torch.tensor(np.asarray(rew_list), dtype=torch.float32),
            updates=60,
        )
        for pol in nav_policies:
            ep_returns = []
            for shifted in (False, True):
                obs = arena.reset(shifted=shifted)
                total_r = 0.0
                for _ in range(16):
                    r_scores = arena.reactive_scores(obs)
                    if pol == "reactive_no_imagination":
                        act = int(np.argmax(r_scores))
                    elif pol == "ungated_imagination_h3":
                        act, _ = wm.select_action(obs, r_scores, horizon=3, uncertainty_gate=None)
                    else:
                        act, _ = wm.select_action(obs, r_scores, horizon=3, uncertainty_gate=0.015)
                    obs, rw, done = arena.step(act)
                    total_r += rw
                    if done:
                        break
                ep_returns.append(total_r)
            nav_res[pol].append(float(np.mean(ep_returns)))

    nav_summary = {p: round(float(np.mean(vals)), 5) for p, vals in nav_res.items()}
    nav_contrasts = {
        "gated_minus_ungated_imagination": paired_statistical_comparison(
            nav_res["uncertainty_gated_oneiris_h3"], nav_res["ungated_imagination_h3"]
        ),
        "gated_minus_reactive": paired_statistical_comparison(
            nav_res["uncertainty_gated_oneiris_h3"], nav_res["reactive_no_imagination"]
        ),
    }
    return {
        "seeds": seeds,
        "recursion_dynamics_summary": dyn_summary,
        "oneiris_navigation_summary": nav_summary,
        "oneiris_navigation_contrasts": nav_contrasts,
    }

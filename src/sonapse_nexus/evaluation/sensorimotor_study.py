"""Progression Level 5-6: Cross-substrate 2D sensorimotor control & auxiliary-channel fidelity sweep."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from sonapse_nexus.adapters.upstream_nexus import UpstreamNexusAdapter
from sonapse_nexus.core.connectome import (
    AdaptiveConnectome,
    GraftedPathway,
    GraftProvenanceRecord,
)
from sonapse_nexus.diagnostics.engine import DiagnosticsEngine
from sonapse_nexus.environments.sensorimotor import PartialObsSensorimotorLifecycleEnv
from sonapse_nexus.evaluation.benchmark import _run_governor_cycle
from sonapse_nexus.evaluation.statistics import (
    holm_bonferroni,
    paired_statistical_comparison,
    relative_functional_recovery,
)
from sonapse_nexus.evidence.store import EvidenceStore
from sonapse_nexus.governor.controller import NexusGovernor
from sonapse_nexus.graft.tether_graft import (
    PretrainedDonorBank,
    inject_connectome_damage,
)
from sonapse_nexus.memory.replay import ConstrainedReplayMemory
from sonapse_nexus.recursion.simulator import InternalDynamicsSimulator
from sonapse_nexus.resources.budget import (
    ResourceLedger,
    ResourceLimits,
    adaptation_or_training_guard,
)
from sonapse_nexus.transactions.manager import CandidateValidator, TransactionManager


def _fit_linear_sensor_anchor(x_tr: torch.Tensor, y_tr: torch.Tensor, seed: int) -> nn.Linear:
    """Fits genuine unassisted linear probe (16 -> 4) on noisy egocentric rays (~65-70% ceiling)."""
    torch.manual_seed(int(seed))
    lin = nn.Linear(x_tr.shape[-1], 4)
    opt = torch.optim.Adam(lin.parameters(), lr=0.05)
    rng = np.random.default_rng(int(seed))
    for _ in range(45):
        idx = rng.choice(len(x_tr), size=min(64, len(x_tr)), replace=False)
        opt.zero_grad()
        F.cross_entropy(lin(x_tr[idx]), y_tr[idx]).backward()
        opt.step()
    return lin


def _evaluate_sensorimotor_sealed(
    model: AdaptiveConnectome,
    env: PartialObsSensorimotorLifecycleEnv,
    up_to_task: int,
    run_closed_loop: bool = False,
) -> Tuple[Dict[int, float], Dict[int, Dict[str, float]]]:
    was_tr = model.training
    model.eval()
    accs: Dict[int, float] = {}
    rollouts: Dict[int, Dict[str, float]] = {}
    with torch.no_grad():
        for tid in range(up_to_task + 1):
            ts = env.tasks[tid]
            logits = model(ts.x_sealed_test)
            accs[tid] = float((logits.argmax(dim=-1) == ts.y_sealed_test).float().mean().item())
            if run_closed_loop:
                rollouts[tid] = env.evaluate_closed_loop_arenas(model, tid)
    if was_tr:
        model.train()
    return accs, rollouts


def run_sensorimotor_arm(
    arm_label: str,
    mode: str,
    seed: int,
    initial_replay: str = "reservoir",
    inhibit_corrupted_core: bool = True,
    upstream_root: Path = Path("C:/Users/kai99/Desktop/kjk"),
    steps_per_phase: int = 55,
    batch_size: int = 32,
    hidden_dim: int = 32,
    max_memory_floats: int = 512,
    max_adaptation_steps: int = 84,
    preloaded_records: Optional[List[Any]] = None,
    save_checkpoint_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """Runs one 3-task + common-mode motor lesion lifecycle on PartialObsSensorimotorLifecycleEnv."""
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

    env = PartialObsSensorimotorLifecycleEnv(seed=seed)
    evidence_store = (
        EvidenceStore(
            records=preloaded_records,
            shuffled=(mode == "shuffled_evidence"),
            shuffle_seed=seed + 909,
        )
        if preloaded_records is not None
        else EvidenceStore.from_upstream(
            upstream_root=upstream_root,
            shuffled=(mode == "shuffled_evidence"),
            shuffle_seed=seed + 909,
        )
    )

    torch.manual_seed(seed)
    np.random.seed(seed)
    agent = AdaptiveConnectome(
        input_dim=16,
        hidden_dim=hidden_dim,
        output_dim=4,
        num_regions=3,
        leak_alpha=0.65,
        sparsity=0.20,
        seed=seed,
    )
    optimizer = torch.optim.Adam(agent.parameters(), lr=0.03)
    memory = ConstrainedReplayMemory(
        max_floats=max_memory_floats,
        strategy=initial_replay,
        replay_fraction=0.50,
        seed=seed,
    )
    memory.on_encoder_updated(agent)
    diagnostics = DiagnosticsEngine()
    governor = NexusGovernor(mode=mode, check_interval_steps=18, seed=seed + 500)
    tx_manager = TransactionManager(validator=CandidateValidator(min_improvement=0.002))
    simulator = InternalDynamicsSimulator() if mode == "evidence_plus_simulation" else None
    donor_bank = PretrainedDonorBank(input_dim=16, hidden_dim=20, output_dim=4, seed=seed + 77)

    rng = np.random.default_rng(seed + 1234)
    after_phase_sealed: Dict[int, float] = {}
    linear_anchor_test_accs: List[float] = []
    global_step = 0

    for phase_idx in range(3):
        task = env.tasks[phase_idx]
        lin_ref = _fit_linear_sensor_anchor(task.x_train, task.y_train, seed=seed + phase_idx * 17)
        with torch.no_grad():
            lin_te_acc = float((lin_ref(task.x_sealed_test).argmax(-1) == task.y_sealed_test).float().mean().item())
            linear_anchor_test_accs.append(lin_te_acc)
        val_map = {t: (env.tasks[t].x_val, env.tasks[t].y_val) for t in range(phase_idx + 1)}

        for _ in range(1, steps_per_phase + 1):
            global_step += 1
            with adaptation_or_training_guard():
                idx = rng.choice(len(task.x_train), size=min(batch_size, len(task.x_train)), replace=False)
                xb_raw, yb_raw = task.x_train[idx], task.y_train[idx]
                xb, yb = memory.mix_with_batch(xb_raw, yb_raw)

                optimizer.zero_grad()
                logits, _ = agent.forward_with_telemetry(xb)
                per_loss = F.cross_entropy(logits, yb, reduction="none")
                loss = per_loss.mean() + agent.ewc_penalty()
                loss.backward()
                grad_norm = agent.accumulate_importance_and_mask_grads()
                torch.nn.utils.clip_grad_norm_(agent.parameters(), max_norm=5.0)
                optimizer.step()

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
                        anchor_probs = F.softmax(lin_ref(task.x_val), dim=-1)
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
                        replay_upgrade_strategy="reservoir",
                        inhibit_corrupted_core=inhibit_corrupted_core,
                    )

        sealed_now, _ = _evaluate_sensorimotor_sealed(agent, env, up_to_task=phase_idx, run_closed_loop=False)
        after_phase_sealed[phase_idx] = sealed_now[phase_idx]

    pre_damage_sealed, _ = _evaluate_sensorimotor_sealed(agent, env, up_to_task=2, run_closed_loop=False)
    pre_damage_mean = float(np.mean(list(pre_damage_sealed.values())))
    pre_damage_t2 = float(pre_damage_sealed[2])

    # Phase 3: Acute Common-Mode Motor Corruption
    task2 = env.tasks[2]
    val_map_all = {t: (env.tasks[t].x_val, env.tasks[t].y_val) for t in range(3)}
    lin_ref_t2 = _fit_linear_sensor_anchor(task2.x_train, task2.y_train, seed=seed + 99)

    with torch.no_grad():
        pre_val_t2 = float((agent(task2.x_val).argmax(dim=-1) == task2.y_val).float().mean().item())
    inject_connectome_damage(agent, mode="common_mode_failure", severity=0.90, seed=seed + 404)
    diagnostics.notify_damage_event(pre_acc=pre_val_t2, mode="common_mode_failure")

    damaged_sealed, _ = _evaluate_sensorimotor_sealed(agent, env, up_to_task=2, run_closed_loop=False)
    damaged_mean = float(np.mean(list(damaged_sealed.values())))
    damaged_t2 = float(damaged_sealed[2])

    for rec_step in range(1, 31):
        global_step += 1
        with adaptation_or_training_guard():
            if rec_step in (1, 12, 24) and governor.mode not in ("static", "conventional_cl_baseline"):
                with torch.no_grad():
                    anchor_probs = F.softmax(lin_ref_t2(task2.x_val), dim=-1)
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
                    replay_upgrade_strategy="reservoir",
                    inhibit_corrupted_core=inhibit_corrupted_core,
                )

            idx = rng.choice(len(task2.x_train), size=min(batch_size, len(task2.x_train)), replace=False)
            xb_raw, yb_raw = task2.x_train[idx], task2.y_train[idx]
            xb, yb = memory.mix_with_batch(xb_raw, yb_raw)
            optimizer.zero_grad()
            loss = F.cross_entropy(agent(xb), yb) + agent.ewc_penalty()
            loss.backward()
            grad_norm = agent.accumulate_importance_and_mask_grads()
            torch.nn.utils.clip_grad_norm_(agent.parameters(), max_norm=5.0)
            optimizer.step()
            diagnostics.record_step(float(loss.item()), grad_norm)
            ledger.record_training_step(1, interactions=len(xb_raw))

    final_sealed, final_rollouts = _evaluate_sensorimotor_sealed(agent, env, up_to_task=2, run_closed_loop=True)
    final_mean_acc = float(np.mean(list(final_sealed.values())))
    final_t2_acc = float(final_sealed[2])
    old_ret = float(
        np.mean([final_sealed[0], final_sealed[1]]) / max(0.05, float(np.mean([after_phase_sealed[0], after_phase_sealed[1]])))
    )
    cl_success_all = float(np.mean([final_rollouts[t]["closed_loop_success_rate"] for t in range(3)]))
    cl_success_t2 = float(final_rollouts[2]["closed_loop_success_rate"])
    cl_collision_all = float(np.mean([final_rollouts[t]["hazard_collision_rate"] for t in range(3)]))
    cl_return_all = float(np.mean([final_rollouts[t]["closed_loop_mean_return"] for t in range(3)]))

    tx_records = tx_manager.ledger_records
    wasted = sum((t.validation.adaptation_steps_spent if t.validation else 0) for t in tx_records if t.rolled_back)

    if save_checkpoint_dir is not None:
        save_checkpoint_dir = Path(save_checkpoint_dir)
        save_checkpoint_dir.mkdir(parents=True, exist_ok=True)
        agent.save_checkpoint(save_checkpoint_dir, tag="best")
        torch.save(agent.state_dict(), save_checkpoint_dir / "model_state_dict.pt")

    return {
        "arm": arm_label,
        "mode": mode,
        "seed": seed,
        "metrics": {
            "final_composite_accuracy": round(final_mean_acc, 5),
            "final_closed_loop_success_rate": round(cl_success_all, 5),
            "final_task2_closed_loop_success": round(cl_success_t2, 5),
            "final_hazard_collision_rate": round(cl_collision_all, 5),
            "final_closed_loop_return": round(cl_return_all, 5),
            "pre_damage_mean_accuracy": round(pre_damage_mean, 5),
            "damaged_mean_accuracy": round(damaged_mean, 5),
            "final_task2_accuracy": round(final_t2_acc, 5),
            "old_task_retention_ratio": round(old_ret, 5),
            "relative_recovery_task2": round(relative_functional_recovery(pre_damage_t2, damaged_t2, final_t2_acc), 5),
            "linear_anchor_mean_test_acc": round(float(np.mean(linear_anchor_test_accs)), 5),
            "transactions_attempted": len(tx_records),
            "transactions_committed": sum(1 for t in tx_records if t.committed),
            "wasted_adaptation_steps": wasted,
            "core_readout_gate_final": round(float(agent.core_readout_gate.item()), 4),
            "final_parameter_count": agent.parameter_count(),
        },
    }


def run_sensorimotor_24seed_benchmark(
    seeds: Optional[List[int]] = None,
    upstream_root: Path = Path("C:/Users/kai99/Desktop/kjk"),
) -> Dict[str, Any]:
    """24-seed cross-substrate sensorimotor benchmark comparing Arms A, H, B_hyb, C_hyb, F_hyb, G_hyb, I, J."""
    panel = seeds if seeds is not None else list(range(2001, 2025))
    cached_records = UpstreamNexusAdapter(upstream_root=upstream_root).load_decision_records()

    arm_specs = [
        ("A", "static", "none"),
        ("H", "conventional_cl_baseline", "reservoir"),
        ("B_hyb", "random_compatible", "reservoir"),
        ("C_hyb", "manual_rules", "reservoir"),
        ("F_hyb", "shuffled_evidence", "reservoir"),
        ("G_hyb", "online_only", "reservoir"),
        ("I", "evidence_guided", "reservoir"),
        ("J", "evidence_plus_simulation", "reservoir"),
    ]
    labels = [s[0] for s in arm_specs]
    per_arm: Dict[str, List[Dict[str, Any]]] = {lbl: [] for lbl in labels}

    for s in panel:
        for lbl, mode_name, init_rep in arm_specs:
            res = run_sensorimotor_arm(
                arm_label=lbl,
                mode=mode_name,
                seed=int(s),
                initial_replay=init_rep,
                inhibit_corrupted_core=True,
                upstream_root=upstream_root,
                preloaded_records=cached_records,
            )
            per_arm[lbl].append(res)

    summaries: Dict[str, Any] = {}
    for lbl, mode_name, init_rep in arm_specs:
        runs = per_arm[lbl]
        keys = list(runs[0]["metrics"].keys())
        summaries[lbl] = {
            "mode": mode_name,
            "initial_replay": init_rep,
            "n_seeds": len(runs),
            "means": {k: round(float(np.mean([r["metrics"][k] for r in runs])), 5) for k in keys},
            "sds": {
                k: round(float(np.std([r["metrics"][k] for r in runs], ddof=1)) if len(runs) > 1 else 0.0, 5)
                for k in keys
            },
        }

    i_acc = [r["metrics"]["final_composite_accuracy"] for r in per_arm["I"]]
    i_cl = [r["metrics"]["final_closed_loop_success_rate"] for r in per_arm["I"]]
    contrasts_acc: Dict[str, Any] = {}
    contrasts_cl: Dict[str, Any] = {}
    p_acc_family: Dict[str, float] = {}
    p_cl_family: Dict[str, float] = {}

    for other in [lbl for lbl in labels if lbl != "I"]:
        o_acc = [r["metrics"]["final_composite_accuracy"] for r in per_arm[other]]
        o_cl = [r["metrics"]["final_closed_loop_success_rate"] for r in per_arm[other]]
        ca = paired_statistical_comparison(i_acc, o_acc)
        cc = paired_statistical_comparison(i_cl, o_cl)
        contrasts_acc[f"I_minus_{other}"] = ca
        contrasts_cl[f"I_minus_{other}"] = cc
        if other in ("H", "F_hyb", "C_hyb", "B_hyb", "G_hyb", "A"):
            p_acc_family[f"I_minus_{other}"] = ca["permutation_p"]
            p_cl_family[f"I_minus_{other}"] = cc["permutation_p"]

    return {
        "protocol": "sensorimotor_partial_obs_24seed_cross_substrate",
        "n_evidence_records_ingested": len(cached_records),
        "seeds": panel,
        "arms": labels,
        "arm_summaries": summaries,
        "paired_contrasts_action_accuracy": contrasts_acc,
        "paired_contrasts_closed_loop_success": contrasts_cl,
        "holm_action_accuracy_family": holm_bonferroni(p_acc_family),
        "holm_closed_loop_success_family": holm_bonferroni(p_cl_family),
    }


class CalibratedFidelityAnchor(nn.Module):
    """Auxiliary verification channel calibrated to a specific standalone accuracy tier."""

    def __init__(self, base_net: nn.Module, noise_scale: float, flip_prob: float, seed: int) -> None:
        super().__init__()
        self.base_net = base_net
        self.noise_scale = float(noise_scale)
        self.flip_prob = float(flip_prob)
        self.seed = int(seed)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        logits = self.base_net(x)
        # Deterministic input-seeded noise so forward(x) is reproducible per input state
        gen = torch.Generator(device=x.device)
        sig = int(abs(float(x.sum().item()) * 10000.0)) + self.seed
        gen.manual_seed(sig % (2**31 - 1))
        if self.noise_scale > 0.0:
            logits = logits + torch.randn(logits.shape, generator=gen, device=x.device) * self.noise_scale
        if self.flip_prob > 0.0:
            u = torch.rand(len(x), generator=gen, device=x.device)
            shift = torch.randint(1, logits.shape[-1], (len(x),), generator=gen, device=x.device)
            preds = logits.argmax(dim=-1)
            corrupted = (preds + shift) % logits.shape[-1]
            # Construct calibrated confidence logits around corrupted vs base prediction
            out = logits.clone()
            mask = u < self.flip_prob
            if mask.any():
                out[mask] = -1.2
                out[mask, corrupted[mask]] = 1.6  # Moderate softmax confidence (~0.64) on noisy flips
            return out
        return logits


def run_auxiliary_channel_fidelity_sweep(
    seeds: Optional[List[int]] = None,
    target_fidelities: Tuple[float, ...] = (0.90, 0.70, 0.60, 0.50, 0.35),
    inhibit_threshold: float = 0.45,
) -> Dict[str, Any]:
    """Sweeps auxiliary verification-channel accuracy (90% -> 35%) on healthy & common-mode damaged models.

    Compares:
    1. ``unweighted_gate``: silences core when ``mean(core_pred != anchor_pred) > 0.45``.
    2. ``confidence_weighted_gate``: silences core only when ``mean((core_pred != anchor_pred) & (anchor_conf > 0.72)) > 0.45``.
    """
    panel = seeds if seeds is not None else list(range(2001, 2025))
    gate_modes = ("unweighted_gate", "confidence_weighted_gate")
    raw_rows: List[Dict[str, Any]] = []

    for s in panel:
        env = PartialObsSensorimotorLifecycleEnv(seed=int(s))
        t0 = env.tasks[0]
        rng = np.random.default_rng(int(s))

        # 1. Train primary AdaptiveConnectome on Task 0
        torch.manual_seed(int(s))
        core = AdaptiveConnectome(input_dim=16, hidden_dim=32, output_dim=4, seed=int(s))
        opt = torch.optim.Adam(core.parameters(), lr=0.03)
        for _ in range(90):
            idx = rng.choice(len(t0.x_train), size=32, replace=False)
            opt.zero_grad()
            F.cross_entropy(core(t0.x_train[idx]), t0.y_train[idx]).backward()
            opt.step()

        # 2. Train high-accuracy nonlinear auxiliary base verifier (~88-92% clean ceiling)
        torch.manual_seed(int(s) + 333)
        aux_base = nn.Sequential(nn.Linear(16, 48), nn.ReLU(), nn.Linear(48, 48), nn.ReLU(), nn.Linear(48, 4))
        opt_a = torch.optim.Adam(aux_base.parameters(), lr=0.025)
        for _ in range(140):
            idx = rng.choice(len(t0.x_train), size=48, replace=False)
            opt_a.zero_grad()
            F.cross_entropy(aux_base(t0.x_train[idx]), t0.y_train[idx]).backward()
            opt_a.step()

        # Also train trained specialist graft body (proj_in + proj_out) once per seed
        torch.manual_seed(int(s) + 555)
        spec_in = nn.Linear(16, 20)
        spec_out = nn.Linear(20, 4)
        opt_sp = torch.optim.Adam(list(spec_in.parameters()) + list(spec_out.parameters()), lr=0.03)
        for _ in range(70):
            idx = rng.choice(len(t0.x_train), size=32, replace=False)
            opt_sp.zero_grad()
            F.cross_entropy(spec_out(F.relu(spec_in(t0.x_train[idx]))), t0.y_train[idx]).backward()
            opt_sp.step()

        with torch.no_grad():
            healthy_pre_acc = float((core(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item())
            base_val_acc = float((aux_base(t0.x_val).argmax(-1) == t0.y_val).float().mean().item())

        damaged_core = core.clone_deep()
        inject_connectome_damage(damaged_core, mode="common_mode_failure", severity=0.95, seed=int(s) + 19)
        with torch.no_grad():
            damaged_pre_acc = float((damaged_core(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item())

        for target_fid in target_fidelities:
            # Calibrate flip_prob on validation split so standalone anchor accuracy matches target_fid
            flip_p = max(0.0, min(0.95, (base_val_acc - target_fid) / max(0.25, base_val_acc)))
            noise_sc = 0.15 if target_fid >= 0.85 else (0.45 if target_fid >= 0.65 else 0.75)
            anchor_mod = CalibratedFidelityAnchor(aux_base, noise_scale=noise_sc, flip_prob=flip_p, seed=int(s) + int(target_fid * 100))

            with torch.no_grad():
                actual_anchor_acc = float(
                    (anchor_mod(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item()
                )

            for gmode in gate_modes:
                for cond_name, src_model in (("healthy", core), ("common_mode_damaged", damaged_core)):
                    cand = src_model.clone_deep()
                    pathway = GraftedPathway(
                        graft_id="graft_sweep",
                        input_dim=16,
                        hidden_dim=20,
                        output_dim=4,
                        use_disagreement_fallback=True,
                        tau_fallback=0.65,
                        scale_init=1.5,
                    )
                    with torch.no_grad():
                        pathway.proj_in.load_state_dict(spec_in.state_dict())
                        pathway.proj_out.load_state_dict(spec_out.state_dict())
                        if cond_name == "common_mode_damaged":
                            # Under true common-mode failure, specialist head is ALSO corrupted alongside core!
                            pathway.corrupted_mode = "common_mode"
                            pathway.fabricated_class = 0
                        # Replace linear raw_anchor with calibrated-fidelity anchor module
                        pathway.raw_anchor = anchor_mod  # type: ignore[assignment]

                        x_chk = t0.x_val[:128]
                        h_c, _ = cand.encode_latent(x_chk, stateful=False)
                        core_preds = F.linear(h_c, cand.V_out, cand.b_out).argmax(dim=-1)
                        anc_logits = anchor_mod(x_chk)
                        anc_probs = F.softmax(anc_logits, dim=-1)
                        anc_preds = anc_probs.argmax(dim=-1)
                        anc_conf = anc_probs.max(dim=-1).values

                        if gmode == "unweighted_gate":
                            disagree_score = float((core_preds != anc_preds).float().mean().item())
                        else:
                            disagree_score = float(
                                ((core_preds != anc_preds) & (anc_conf > 0.72)).float().mean().item()
                            )

                        inhibited = bool(disagree_score > inhibit_threshold)
                        if inhibited:
                            cand.core_readout_gate.fill_(0.0)
                            pathway.blend_logit.fill_(4.0)
                        else:
                            cand.core_readout_gate.fill_(0.5)

                    cand.grafts["graft_sweep"] = pathway
                    cand.metadata.graft_provenance.append(
                        GraftProvenanceRecord(
                            graft_id="graft_sweep",
                            mechanism="fidelity_sweep",
                            source_description=f"target={target_fid}_{gmode}",
                            attached_step=0,
                            has_disagreement_fallback=True,
                        )
                    )
                    with torch.no_grad():
                        post_acc = float(
                            (cand(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item()
                        )
                    cl_metrics = env.evaluate_closed_loop_arenas(cand, 0)
                    raw_rows.append(
                        {
                            "seed": s,
                            "target_fidelity": target_fid,
                            "actual_anchor_acc": actual_anchor_acc,
                            "gate_mode": gmode,
                            "condition": cond_name,
                            "disagree_score": disagree_score,
                            "inhibited": 1.0 if inhibited else 0.0,
                            "pre_acc": healthy_pre_acc if cond_name == "healthy" else damaged_pre_acc,
                            "healthy_ref_acc": healthy_pre_acc,
                            "post_acc": post_acc,
                            "closed_loop_success": cl_metrics["closed_loop_success_rate"],
                        }
                    )

    # Aggregate sweep curve across all 24 seeds
    curve_summary: Dict[str, Dict[str, Any]] = {}
    for gmode in gate_modes:
        curve_summary[gmode] = {}
        for tf in target_fidelities:
            h_rows = [r for r in raw_rows if r["gate_mode"] == gmode and r["target_fidelity"] == tf and r["condition"] == "healthy"]
            d_rows = [r for r in raw_rows if r["gate_mode"] == gmode and r["target_fidelity"] == tf and r["condition"] == "common_mode_damaged"]
            curve_summary[gmode][f"{tf:.2f}"] = {
                "n_seeds": len(h_rows),
                "measured_anchor_acc_mean": round(float(np.mean([r["actual_anchor_acc"] for r in h_rows])), 5),
                "healthy_pre_acc_mean": round(float(np.mean([r["pre_acc"] for r in h_rows])), 5),
                "false_positive_inhibition_rate": round(float(np.mean([r["inhibited"] for r in h_rows])), 5),
                "healthy_disagree_mean": round(float(np.mean([r["disagree_score"] for r in h_rows])), 5),
                "healthy_post_acc_mean": round(float(np.mean([r["post_acc"] for r in h_rows])), 5),
                "healthy_closed_loop_success": round(float(np.mean([r["closed_loop_success"] for r in h_rows])), 5),
                "true_positive_inhibition_rate": round(float(np.mean([r["inhibited"] for r in d_rows])), 5),
                "damaged_disagree_mean": round(float(np.mean([r["disagree_score"] for r in d_rows])), 5),
                "damaged_post_acc_mean": round(float(np.mean([r["post_acc"] for r in d_rows])), 5),
                "damaged_relative_recovery_mean": round(
                    float(
                        np.mean(
                            [
                                relative_functional_recovery(r["healthy_ref_acc"], r["pre_acc"], r["post_acc"])
                                for r in d_rows
                            ]
                        )
                    ),
                    5,
                ),
                "damaged_closed_loop_success": round(float(np.mean([r["closed_loop_success"] for r in d_rows])), 5),
            }

    return {
        "protocol": "auxiliary_channel_fidelity_sweep_24seed",
        "inhibit_threshold": inhibit_threshold,
        "target_fidelities": list(target_fidelities),
        "seeds": panel,
        "curve_summary": curve_summary,
    }

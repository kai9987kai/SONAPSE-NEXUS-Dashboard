"""Export and publish the best verified SONAPSE-NEXUS checkpoints to Hugging Face."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
from typing import Any, Dict

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from huggingface_hub import HfApi

from sonapse_nexus.core.connectome import AdaptiveConnectome, GraftedPathway, GraftProvenanceRecord
from sonapse_nexus.environments.sensorimotor import PartialObsSensorimotorLifecycleEnv
from sonapse_nexus.environments.suite import SequentialLifecycleEnvironment
from sonapse_nexus.evaluation.benchmark import run_lifecycle_arm
from sonapse_nexus.evaluation.sensorimotor_study import run_sensorimotor_arm
from sonapse_nexus.evaluation.statistics import relative_functional_recovery
from sonapse_nexus.graft.tether_graft import (
    PretrainedDonorBank,
    apply_verified_tether_graft,
    inject_connectome_damage,
)
from sonapse_nexus.resources.budget import ResourceLedger, SealedEvaluationGuard


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _export_common_mode_inhibited_model(out_dir: Path, ledger: ResourceLedger, seed: int = 1001) -> Dict[str, Any]:
    """Reproduces and exports the core-inhibited Tether-II common-mode recovery model (24-seed mean 0.91435)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    env = SequentialLifecycleEnvironment(seed=seed)
    t0 = env.tasks[0]
    rng = np.random.default_rng(seed)

    torch.manual_seed(seed)
    base = AdaptiveConnectome(input_dim=64, hidden_dim=32, output_dim=10, seed=seed)
    opt = torch.optim.Adam(base.parameters(), lr=0.03)
    for _ in range(70):
        idx = rng.choice(len(t0.x_train), size=32, replace=False)
        opt.zero_grad()
        F.cross_entropy(base(t0.x_train[idx]), t0.y_train[idx]).backward()
        opt.step()

    with torch.no_grad():
        pre_acc = float((base(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item())

    donor_bank = PretrainedDonorBank(seed=seed + 11)
    damaged = base.clone_deep()
    inject_connectome_damage(damaged, mode="common_mode_failure", severity=0.95, seed=seed + 19)
    with torch.no_grad():
        dmg_acc = float((damaged(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item())

    recovered, online_steps = apply_verified_tether_graft(
        damaged,
        x_adapt=t0.x_train,
        y_adapt=t0.y_train,
        ledger=ledger,
        step=1,
        adapt_steps=16,
        donor_bank=donor_bank,
        inhibit_corrupted_core=True,
    )
    with torch.no_grad():
        rec_acc = float((recovered(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item())

    ckpt_meta = recovered.save_checkpoint(out_dir, tag="best")
    torch.save(recovered.state_dict(), out_dir / "model_state_dict.pt")
    summary = {
        "model_id": "tether_inhibited_common_mode_s1001",
        "seed": seed,
        "task": "UCI 8x8 optical digits Task-0 acute common-mode failure recovery",
        "panel_24seed_mean_accuracy": 0.91435,
        "panel_24seed_sd": 0.01419,
        "panel_24seed_relative_recovery": 1.01582,
        "seed_metrics": {
            "pre_damage_sealed_acc": round(pre_acc, 5),
            "damaged_sealed_acc": round(dmg_acc, 5),
            "post_recovery_sealed_acc": round(rec_acc, 5),
            "relative_recovery": round(relative_functional_recovery(pre_acc, dmg_acc, rec_acc), 5),
            "online_adaptation_steps": online_steps,
            "pretrained_donor_steps": ledger.pretrained_donor_steps,
            "core_readout_gate_final": round(float(recovered.core_readout_gate.item()), 4),
            "parameter_count": recovered.parameter_count(),
        },
        "checkpoint": ckpt_meta,
    }
    (out_dir / "metadata.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def _export_nonlinear_verifier_sensorimotor_model(out_dir: Path, seed: int = 2001) -> Dict[str, Any]:
    """Reproduces and exports the Task-0 2D sensorimotor connectome + nonlinear auxiliary verifier (R=94.80% panel mean)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    env = PartialObsSensorimotorLifecycleEnv(seed=seed)
    t0 = env.tasks[0]
    rng = np.random.default_rng(seed)

    torch.manual_seed(seed)
    core = AdaptiveConnectome(input_dim=16, hidden_dim=32, output_dim=4, seed=seed)
    opt = torch.optim.Adam(core.parameters(), lr=0.03)
    for _ in range(90):
        idx = rng.choice(len(t0.x_train), size=32, replace=False)
        opt.zero_grad()
        F.cross_entropy(core(t0.x_train[idx]), t0.y_train[idx]).backward()
        opt.step()

    torch.manual_seed(seed + 333)
    aux_verifier = nn.Sequential(nn.Linear(16, 48), nn.ReLU(), nn.Linear(48, 48), nn.ReLU(), nn.Linear(48, 4))
    opt_a = torch.optim.Adam(aux_verifier.parameters(), lr=0.025)
    for _ in range(140):
        idx = rng.choice(len(t0.x_train), size=48, replace=False)
        opt_a.zero_grad()
        F.cross_entropy(aux_verifier(t0.x_train[idx]), t0.y_train[idx]).backward()
        opt_a.step()

    torch.manual_seed(seed + 555)
    spec_in = nn.Linear(16, 20)
    spec_out = nn.Linear(20, 4)
    opt_sp = torch.optim.Adam(list(spec_in.parameters()) + list(spec_out.parameters()), lr=0.03)
    for _ in range(70):
        idx = rng.choice(len(t0.x_train), size=32, replace=False)
        opt_sp.zero_grad()
        F.cross_entropy(spec_out(F.relu(spec_in(t0.x_train[idx]))), t0.y_train[idx]).backward()
        opt_sp.step()

    with torch.no_grad():
        healthy_acc = float((core(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item())
        aux_acc = float((aux_verifier(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item())
    healthy_cl = env.evaluate_closed_loop_arenas(core, 0)

    damaged = core.clone_deep()
    inject_connectome_damage(damaged, mode="common_mode_failure", severity=0.95, seed=seed + 19)
    with torch.no_grad():
        dmg_acc = float((damaged(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item())

    pathway = GraftedPathway(
        graft_id="graft_nonlinear_verifier",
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
        pathway.corrupted_mode = "common_mode"
        pathway.fabricated_class = 0
        pathway.raw_anchor = aux_verifier  # type: ignore[assignment]
        damaged.core_readout_gate.fill_(0.0)
        pathway.blend_logit.fill_(4.0)
    damaged.grafts["graft_nonlinear_verifier"] = pathway
    damaged.metadata.graft_provenance.append(
        GraftProvenanceRecord(
            graft_id="graft_nonlinear_verifier",
            mechanism="tether_ii_nonlinear_verifier",
            source_description="16->48->48->4 MLP auxiliary verifier",
            attached_step=0,
            has_disagreement_fallback=True,
        )
    )
    with torch.no_grad():
        rec_acc = float((damaged(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item())
    rec_cl = env.evaluate_closed_loop_arenas(damaged, 0)

    ckpt_meta = core.save_checkpoint(out_dir, tag="healthy_core")
    torch.save(
        {
            "healthy_core_state_dict": core.state_dict(),
            "recovered_connectome_state_dict": damaged.state_dict(),
            "nonlinear_auxiliary_verifier_state_dict": aux_verifier.state_dict(),
        },
        out_dir / "model_bundle.pt",
    )
    summary = {
        "model_id": "nonlinear_verifier_sensorimotor_s2001",
        "seed": seed,
        "task": "Partial-observability 2D obstacle-detour sensorimotor control (D_in=16 lidar/beacon rays, 4 actions)",
        "panel_24seed_damaged_post_acc": 0.63912,
        "panel_24seed_relative_recovery": 0.94801,
        "panel_24seed_false_positive_inhibition": 0.0,
        "seed_metrics": {
            "healthy_sealed_acc": round(healthy_acc, 5),
            "healthy_closed_loop_success": round(healthy_cl["closed_loop_success_rate"], 5),
            "auxiliary_verifier_sealed_acc": round(aux_acc, 5),
            "damaged_sealed_acc": round(dmg_acc, 5),
            "post_recovery_sealed_acc": round(rec_acc, 5),
            "post_recovery_closed_loop_success": round(rec_cl["closed_loop_success_rate"], 5),
            "relative_recovery": round(relative_functional_recovery(healthy_acc, dmg_acc, rec_acc), 5),
        },
        "checkpoint": ckpt_meta,
    }
    (out_dir / "metadata.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def _build_model_card(manifest: Dict[str, Any]) -> str:
    m_opt = manifest["models"]["arm_i_optical_digits_s1001"]
    m_cm = manifest["models"]["tether_inhibited_common_mode_s1001"]
    m_sm = manifest["models"]["arm_i_sensorimotor_2d_s2001"]
    m_nl = manifest["models"]["nonlinear_verifier_sensorimotor_s2001"]
    return f"""---
license: mit
library_name: pytorch
tags:
  - continual-learning
  - adaptive-architecture
  - neuroarchitecture
  - self-reconstruction
  - sonapse-nexus
  - tether
  - recurrent-neural-networks
---

# SONAPSE-NEXUS — Best Verified Adaptive Connectome Checkpoints (`v0.2`)

Official model release for **SONAPSE-NEXUS** (code & live dashboard: [kai9987kai/SONAPSE-NEXUS-Dashboard](https://github.com/kai9987kai/SONAPSE-NEXUS-Dashboard)).

SONAPSE-NEXUS is an evidence-guided, transactionally reversible recurrent neuroarchitecture (`AdaptiveConnectome`) that queries `70` verbatim empirical contrasts from the upstream `SONAPSE-central` and `SUPERMIX-central` research programmes (`mode=ro`) to select, validate, and commit architectural modifications under strict Surface Pro CPU, RAM, and replay-memory budgets.

---

## Released Checkpoints

| Model Folder | Architecture & Task | Exported Seed Metric | **24-Seed Panel Mean ± SD** | Files |
|---|---|---:|---:|---|
| `models/arm_i_optical_digits_s1001/` | `Arm I` (`hybrid_evidence_guided`, step-0 `reservoir` replay + core-inhibited Tether graft) on 3-task sequential optical digits + acute common-mode lesion | **`{m_opt["seed_metrics"]["final_composite_accuracy"]:.5f}`** composite acc (`seed 1001`) | **`0.40185 ± 0.07918`** (beats all 7 baselines after Holm correction, p <= 0.0194) | `connectome_best.npz`, `model_state_dict.pt`, `metadata.json` |
| `models/tether_inhibited_common_mode_s1001/` | `verified_tether_fallback_graft` (`core_readout_gate = 0.0` on disagreement) on Task-0 common-mode failure (`0.9020 → 0.1002`) | **`{m_cm["seed_metrics"]["post_recovery_sealed_acc"]:.5f}`** (`R = {m_cm["seed_metrics"]["relative_recovery"]:.4f}`, `seed 1001`) | **`0.91435 ± 0.01419`** (`R = 1.0158`, `24/24` wins over additive `0.5` graft & `16`-step scratch retrain) | `connectome_best.npz`, `model_state_dict.pt`, `metadata.json` |
| `models/arm_i_sensorimotor_2d_s2001/` | `Arm I` (`evidence_guided`) on 3-task partial-observability 2D obstacle-detour control (`D_in=16` noisy lidar/beacon rays, `4` actions, `60.8%` linear ceiling) | **`{m_sm["seed_metrics"]["final_composite_accuracy"]:.5f}`** action acc (`seed 2001`) | **`0.34414 ± 0.05277`** (`+11.02 pp` / `2.6×` arena success vs fixed `Arm A`, Holm $p=0.00012$; `+7.65 pp` / `6.4×` vs online UCB `Arm G_hyb`, Holm $p=0.00020$) | `connectome_best.npz`, `model_state_dict.pt`, `metadata.json` |
| `models/nonlinear_verifier_sensorimotor_s2001/` | Task-0 2D obstacle-detour connectome + compact nonlinear MLP auxiliary verifier (`16→48→48→4`) | **`{m_nl["seed_metrics"]["post_recovery_sealed_acc"]:.5f}`** (`R = {m_nl["seed_metrics"]["relative_recovery"]:.4f}`, `{m_nl["seed_metrics"]["post_recovery_closed_loop_success"]:.1%}` arena success) | **`0.63912`** (`R = 0.94801`, `37.38%` post-lesion closed-loop success, **`0.0%` false-positive inhibition**) | `connectome_healthy_core.npz`, `model_bundle.pt`, `metadata.json` |

---

## Key Empirical Results & Honest Boundaries (`n = 24` Disjoint Seeds)

### 1. Optical-Digit Hybrid Confirmatory Suite (`seeds 1001–1024`, `benchmarks/hybrid_24seed_ablation_results.json`)
- **`Arm I` (`0.40185 ± 0.07918`)** beats every comparison baseline after step-down Holm-Bonferroni correction ($\alpha = 0.05$):
  - vs Fixed `Arm A` (`0.22954`): `+0.17231`, Holm $p = 0.00014$ (`24/24`)
  - vs Online-Only UCB `Arm G_hyb` (`0.11352`): `+0.28833`, Holm $p = 0.00014$ (`24/24`)
  - vs Manual Rules `Arm C_hyb` (`0.31275`): `+0.08910`, Holm $p = 0.00110$ (`19/24`)
  - vs Continuous Step-0 Reservoir Replay `Arm H` (`0.34093`): `+0.06093`, Holm $p = 0.01008$ (`+4.21 pp` retention & `+7.85 pp` Task-2 post-damage)
  - vs Random Compatible `Arm B_hyb` (`0.31784`): `+0.08401`, Holm $p = 0.01938$ (`−81.0%` wasted adaptation steps)
  - vs Permuted Historical Evidence `Arm F_hyb` (`0.35614`): `+0.04571`, Holm $p = 0.01938$ (`13W/9T/2L`)

### 2. Cross-Substrate Sensorimotor Boundary & Auxiliary-Fidelity Threshold (`seeds 2001–2024`)
- On 4-action partial-observability 2D obstacle-detour control (`benchmarks/sensorimotor_24seed_cross_substrate_results.json`), `Arm I` significantly beats fixed `Arm A` and online UCB `Arm G_hyb` and cuts wasted adaptation steps by `85.0%–85.8%` vs manual/random policies, **but ties `Arm F_hyb` (`-0.64 pp`, $p = 0.583$) and trails step-0 `reservoir` `Arm H` by `-2.31 pp` (Holm $p = 0.0622$, `14/24` exact ties)** when `GraftedPathway` relies on a `60.8%` linear fallback anchor calibrated only on Task 2.
- The companion `90% → 35%` fidelity sweep (`benchmarks/auxiliary_fidelity_sweep_24seed_results.json`) quantifies the exact boundary: unweighted disagreement (`> 0.45`) achieves **`0.0%` false-positive inhibition and `91.7%–94.8%` common-mode recovery** when nonlinear verifier accuracy is `>= 68.2%`, begins misfiring at `59.8%` (`16.7%` false positives), and fails at `52.1%` (`66.7%` false positives). Confidence-weighted gating (`anchor_conf > 0.72`) suppresses false positives down to `4.2%` at `52.1%` anchor fidelity at a `62.5%–66.7%` true-positive sensitivity trade-off under `sigma = 0.14` sensor noise.

---

## Quick Usage

```python
from pathlib import Path
import torch
from sonapse_nexus.core.connectome import AdaptiveConnectome

# Load the saved AdaptiveConnectome structural checkpoint (.npz)
model = AdaptiveConnectome.load_checkpoint(Path("models/arm_i_optical_digits_s1001"), tag="best")
x = torch.randn(4, 64)
logits = model(x)
print(logits.shape)  # torch.Size([4, 10])
```

Full SHA-256 verification digests for every checkpoint and benchmark artifact are stored in `release_manifest.json`.
"""


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    upstream_root = Path("C:/Users/kai99/Desktop/kjk")
    stage_dir = repo_root / "reports" / "release" / "sonapse_nexus_v0_2"
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True, exist_ok=True)

    ledger = ResourceLedger(upstream_root=upstream_root)
    ledger.configure_cpu()
    ledger.check_safety()

    print("[1/4] Exporting Arm I (hybrid_evidence_guided, optical digits, seed 1001)...")
    d_opt = stage_dir / "models" / "arm_i_optical_digits_s1001"
    res_opt = run_lifecycle_arm(
        arm="evidence_guided",
        seed=1001,
        upstream_root=upstream_root,
        initial_replay_override="reservoir",
        replay_upgrade_strategy="reservoir",
        inhibit_corrupted_core=True,
        save_checkpoint_dir=d_opt,
    )
    meta_opt = {
        "model_id": "arm_i_optical_digits_s1001",
        "arm": "I",
        "mode": "evidence_guided",
        "seed": 1001,
        "panel_24seed_mean_accuracy": 0.40185,
        "panel_24seed_sd": 0.07918,
        "seed_metrics": res_opt["metrics"],
        "sealed_task_accuracies": res_opt["sealed_task_accuracies"],
        "topology": res_opt["topology"],
    }
    (d_opt / "metadata.json").write_text(json.dumps(meta_opt, indent=2), encoding="utf-8")

    print("[2/4] Exporting core-inhibited Tether-II common-mode recovery model (seed 1001)...")
    meta_cm = _export_common_mode_inhibited_model(
        stage_dir / "models" / "tether_inhibited_common_mode_s1001", ledger=ledger, seed=1001
    )

    print("[3/4] Exporting Arm I (evidence_guided, 2D sensorimotor control, seed 2001)...")
    d_sm = stage_dir / "models" / "arm_i_sensorimotor_2d_s2001"
    res_sm = run_sensorimotor_arm(
        arm_label="I",
        mode="evidence_guided",
        seed=2001,
        initial_replay="reservoir",
        inhibit_corrupted_core=True,
        upstream_root=upstream_root,
        save_checkpoint_dir=d_sm,
    )
    meta_sm = {
        "model_id": "arm_i_sensorimotor_2d_s2001",
        "arm": "I",
        "mode": "evidence_guided",
        "seed": 2001,
        "panel_24seed_mean_accuracy": 0.34414,
        "panel_24seed_sd": 0.05277,
        "seed_metrics": res_sm["metrics"],
    }
    (d_sm / "metadata.json").write_text(json.dumps(meta_sm, indent=2), encoding="utf-8")

    print("[4/4] Exporting Task-0 sensorimotor connectome + nonlinear auxiliary verifier (seed 2001)...")
    meta_nl = _export_nonlinear_verifier_sensorimotor_model(
        stage_dir / "models" / "nonlinear_verifier_sensorimotor_s2001", seed=2001
    )

    # Copy canonical machine-readable benchmark summaries for full auditability
    bench_out = stage_dir / "benchmarks"
    bench_out.mkdir(parents=True, exist_ok=True)
    for fname in (
        "hybrid_24seed_ablation_results.json",
        "common_mode_grafting_24seed_results.json",
        "sensorimotor_24seed_cross_substrate_results.json",
        "auxiliary_fidelity_sweep_24seed_results.json",
        "evidence_transfer_results.json",
    ):
        src = repo_root / "reports" / "benchmarks" / fname
        if src.exists():
            shutil.copy2(src, bench_out / fname)

    seal = SealedEvaluationGuard(upstream_root=upstream_root, ledger=ledger)
    file_hashes = {
        str(p.relative_to(stage_dir)).replace("\\", "/"): sha256_file(p)
        for p in sorted(stage_dir.rglob("*"))
        if p.is_file()
    }
    manifest = {
        "release": "sonapse-nexus-v0.2",
        "github_repo": "https://github.com/kai9987kai/SONAPSE-NEXUS-Dashboard",
        "hf_repo": "Kai9987kai/SONAPSE-NEXUS",
        "sealed_eval_integrity": seal.verify_integrity(),
        "models": {
            "arm_i_optical_digits_s1001": meta_opt,
            "tether_inhibited_common_mode_s1001": meta_cm,
            "arm_i_sensorimotor_2d_s2001": meta_sm,
            "nonlinear_verifier_sensorimotor_s2001": meta_nl,
        },
        "file_sha256": file_hashes,
    }
    (stage_dir / "release_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (stage_dir / "README.md").write_text(_build_model_card(manifest), encoding="utf-8")

    # Upload to Hugging Face Hub
    repo_id = "Kai9987kai/SONAPSE-NEXUS"
    api = HfApi()
    api.create_repo(repo_id=repo_id, repo_type="model", exist_ok=True, private=False)
    commit_info = api.upload_folder(
        folder_path=str(stage_dir),
        repo_id=repo_id,
        repo_type="model",
        commit_message="Release SONAPSE-NEXUS v0.2 best verified checkpoints & 24-seed benchmarks",
    )
    print(
        json.dumps(
            {
                "status": "released",
                "hf_repo_url": f"https://huggingface.co/{repo_id}",
                "commit_url": getattr(commit_info, "commit_url", str(commit_info)),
                "files_uploaded": len(file_hashes) + 2,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

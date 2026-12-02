# SONAPSE-NEXUS — Lifecycle Baseline & 24-Seed Hybrid Confirmatory Results

**Date:** 2026-12-02  
**Machine-Readable Artifacts:**
- Phase-1 8-Seed Benchmark (`seeds 101..808`): [`reports/benchmarks/seven_arm_lifecycle_summary.json`](../../reports/benchmarks/seven_arm_lifecycle_summary.json) (full raw file SHA-256: `968ffd52ec82f90f1d1a5956926b10a9c57d130992504a63002707b5cc76ab78`)
- **Phase-2 24-Seed Hybrid Confirmatory Ablation (`seeds 1001..1024`):** [`reports/benchmarks/hybrid_24seed_ablation_results.json`](../../reports/benchmarks/hybrid_24seed_ablation_results.json) (SHA-256: `f040e7e7282c665097aec09aca6e0f56b991fe8d1a15d26e8c2f19509ad46108`)

---

## 1. Phase-2 Confirmatory Study (`n = 24` Disjoint Seeds `1001..1024`)

Following the Phase-1 `8`-seed study (Section 3 below), which revealed (i) a retention gap between delayed-replay `Arm D` (`0.3673`) and continuous step-0 `reservoir` replay `Arm H` (`0.4519`), (ii) residual `-4/+6` fabricated bias leakage through `0.5` core readout blending during common-mode grafting, and (iii) insufficient statistical power (`n = 8`, $p = 0.281$) between authentic (`Arm D`) and permuted (`Arm F`) evidence, we executed a preregistered **`24`-seed paired hybrid ablation** on completely disjoint seeds (`1001–1024`).

All hybrid arms (`H`, `B_hyb`, `C_hyb`, `F_hyb`, `G_hyb`, `I`, `J`) share identical step-0 `reservoir` replay (`1,280` floats), identical initial `AdaptiveConnectome` parameters (`2,386` params), identical minibatch streams, identical `84`-step adaptation budgets, and identical `core_readout_gate` damaged-head inhibition when cross-channel disagreement exceeds `0.45`.

### 1.1 24-Seed Arm Summary (`sealed_test_split`)

| Arm | Policy & Substrate | Final Composite Acc (Mean ± SD) | Pre-Damage Acc | Damaged Acc | Final Task-2 Acc | Old-Task Retention Ratio | Task-2 Rel. Recovery $R$ | Tx Attempted / Committed | Wasted Adapt Steps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **A** | `static` (`replay=none`) | `0.22954 ± 0.06978` | 0.36071 | 0.10102 | 0.34093 | 0.20208 | 0.89677 | 0.00 / 0.00 | 0.00 |
| **H** | `conventional_cl_baseline` (`step-0 reservoir`, no governor) | `0.34093 ± 0.05659` | 0.51398 | 0.10102 | 0.28426 | 0.45560 | 0.72928 | 0.00 / 0.00 | 0.00 |
| **D_v1** | `v0.1.0 evidence_guided` (`delayed compressed`, `0.5` additive graft) | `0.33126 ± 0.10023` | 0.44352 | **0.21031** | 0.34750 | 0.35762 | 0.68764 | 1.63 / 1.33 | 3.92 |
| **B_hyb** | `random_compatible` (`step-0 reservoir` + head inhibition) | `0.31784 ± 0.10653` | 0.52593 | 0.14133 | 0.32602 | 0.38082 | 0.60599 | 7.88 / 3.38 | 47.33 |
| **C_hyb** | `manual_rules` (`step-0 reservoir` + head inhibition) | `0.31275 ± 0.08096` | 0.54799 | 0.10102 | 0.22093 | 0.43063 | 1.60816* | 9.54 / 4.04 | 36.50 |
| **F_hyb** | `shuffled_evidence` (`step-0 reservoir` + head inhibition) | `0.35614 ± 0.07555` | 0.48250 | 0.15796 | 0.32046 | 0.44855 | 0.70746 | 2.13 / 1.33 | 8.00 |
| **G_hyb** | `online_only` UCB (`step-0 reservoir` + head inhibition) | `0.11352 ± 0.04014` | **0.60191** | 0.10102 | 0.11481 | 0.13113 | 0.03720 | 9.13 / 4.88 | 26.00 |
| **I** | **`hybrid_evidence_guided` (`step-0 reservoir` + head inhibition)** | **`0.40185 ± 0.07918`** | 0.49972 | 0.18796 | **0.36278** | **0.49767** | **0.97035** | 2.42 / 1.67 | **9.00** |
| **J** | `hybrid_evidence_plus_simulation` (`Arm I` + `NEXUS-RECURSION`) | **`0.40185 ± 0.07918`** | 0.49972 | 0.18796 | **0.36278** | **0.49767** | **0.97035** | 2.42 / 1.67 | **9.00** |

*(\*`C_hyb` mean `relative_recovery_task2` is skewed by one small-denominator seed where pre-damage Task-2 accuracy had already been depressed by manual EWC anchoring; overall `relative_recovery_all` for `C_hyb` is `0.47855` vs **`0.74769`** for `Arm I`.)*

---

### 1.2 24-Seed Predeclared Contrasts & Holm-Bonferroni Family (`alpha = 0.05`)

Every single one of the 7 predeclared primary contrasts for **`Arm I` (`hybrid_evidence_guided`)** survives step-down Holm-Bonferroni correction:

| Contrast (`n = 24` Paired Seeds) | Mean Diff ($\bar{\Delta}$) | 95% Bootstrap CI | Hedges' $g_z$ | Perm $p$ (50k) | Wilcoxon $p$ | **Holm-Adjusted $p$** | Wins / Ties / Losses |
|---|---:|---|---:|---:|---:|---:|---|
| **`I − A` (`hybrid_evid − static`)** | **`+0.17231`** | `[+0.13188, +0.21265]` | `1.5947` | `0.00002` | `< 0.00001` | **`0.00014` (Sig)** | `24 / 0 / 0` |
| **`I − G_hyb` (`hybrid_evid − online_only`)** | **`+0.28833`** | `[+0.25336, +0.32188]` | `3.1760` | `0.00002` | `< 0.00001` | **`0.00014` (Sig)** | `24 / 0 / 0` |
| **`I − C_hyb` (`hybrid_evid − manual_rules`)** | **`+0.08910`** | `[+0.05127, +0.12562]` | `0.9088` | `0.00022` | `0.000239` | **`0.00110` (Sig)** | `19 / 0 / 5` |
| **`I − H` (`hybrid_evid − conv_reservoir_cl`)** | **`+0.06093`** | `[+0.02796, +0.09478]` | `0.6925` | `0.00252` | `0.002319` | **`0.01008` (Sig)** | `12 / 10 / 2` |
| **`I − B_hyb` (`hybrid_evid − random`)** | **`+0.08401`** | `[+0.02985, +0.14084]` | `0.5717` | `0.00646` | `0.007921` | **`0.01938` (Sig)** | `19 / 0 / 5` |
| **`I − F_hyb` (`hybrid_evid − shuffled_evid`, H2)** | **`+0.04571`** | `[+0.01639, +0.07907]` | `0.5460` | `0.00650` | `0.006714` | **`0.01938` (Sig)** | `13 / 9 / 2` |
| **`I − D_v1` (`hybrid v0.2 − v0.1.0 Arm D`)** | **`+0.07059`** | `[+0.01978, +0.12062]` | `0.5224` | `0.01586` | `0.021127` | **`0.01938` (Sig)** | `17 / 0 / 7` |

### 1.3 Targeted Mechanism-Decomposition Contrasts (`n = 24`)

| Secondary Endpoint Contrast | Mean Diff ($\bar{\Delta}$) | 95% Bootstrap CI | Hedges' $g_z$ | Perm $p$ | Wilcoxon $p$ | Interpretation |
|---|---:|---|---:|---:|---:|---|
| `I − H` (`old_task_retention_ratio`) | **`+0.04208`** | `[+0.01172, +0.07292]` | `0.5229` | `0.01382` | `0.01660` | Eliminates `v0.1.0` retention deficit; bounded `8%` subgraph freeze + `reservoir` beats `reservoir` alone. |
| `I − D_v1` (`old_task_retention_ratio`) | **`+0.14005`** | `[+0.07837, +0.20284]` | `0.8384` | `0.00044` | `0.00096` | `+14.01 pp` retention gain from step-0 `reservoir` replay. |
| `I − H` (`final_task2_accuracy` post-damage) | **`+0.07852`** | `[+0.03213, +0.12695]` | `0.6232` | `0.00398` | `0.00525` | Disagreement-triggered Tether grafting rescues post-damage task performance (`R = 97.0%`). |
| `J − I` (`composite_acc` & `wasted_steps`) | `0.00000` | `[0.00000, 0.00000]` | `0.0000` | `1.00000` | `null` (`24` ties) | Stricter OOD shrinkage (`ood <= 0.42`) already cut `Arm I` wasted steps to `9.0`, leaving zero unstable proposals for `Arm J` to veto. |

---

## 2. Phase-1 Exploratory/Initial 8-Seed Results (`seeds 101..808`, Preserved for Lineage)

In the initial `v0.1.0` 8-seed run (`Arms A–H` without step-0 replay in `Arm D` and with `0.5` additive readout blending):
- `Arm D` (`0.35463 ± 0.09416`) beat `Arm A` (`0.21269`, Holm $p = 0.0313$), `Arm B` (`0.20398`, Holm $p = 0.0313`), `Arm C` (`0.20509`, Holm $p = 0.0234`), and `Arm G` (`0.11435`, $p = 0.0078$), tied `Arm H` (`0.34102`, $p = 0.672$), showed a non-significant `+0.06204` directional lead over `Arm F` (`0.29259`, $p = 0.281$), and `Arm E` reduced wasted adaptation steps by `-32.0` (`18.5` vs `50.5`, $p = 0.0156$) under looser `ood <= 0.62` candidate filtering. Both the Phase-1 limitations (`Arm D vs Arm H` and `Arm D vs Arm F`) are now decisively resolved by the `24`-seed `Arm I` hybrid evaluation above.

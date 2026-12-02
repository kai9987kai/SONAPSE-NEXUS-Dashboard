# SONAPSE-NEXUS — Primary 8-Arm Lifecycle & Baseline Results

**Date:** 2026-12-02  
**Machine-Readable Artifact:** [`reports/benchmarks/seven_arm_lifecycle_results.json`](../../reports/benchmarks/seven_arm_lifecycle_results.json)  
**Artifact SHA-256:** `968ffd52ec82f90f1d1a5956926b10a9c57d130992504a63002707b5cc76ab78`  
**Preregistered Seed Panel (`n = 8`):** `[101, 202, 303, 404, 505, 606, 707, 808]`

---

## 1. Experimental Summary (`decisive_lifecycle`)

Each seed initialises all 8 arms with identical `AdaptiveConnectome` weights (`hidden_dim = 24`, `2,386` parameters, `sparsity = 0.25`), identical minibatch sequences across 3 domain-incremental optical-digit tasks (`canonical`, `90°-rotated`, `inverted-permuted`; `45` steps/phase, batch `32`), identical replay ceiling (`1,280` floats), identical parameter cap (`32,768`), identical adaptation step budget (`84` steps), and an identical acute `common_mode_failure` lesion at the start of Phase 3 followed by `30` recovery steps. All accuracies below are evaluated strictly on the held-out `sealed_test_split`.

| Arm | Policy Mode | Final Composite Acc (Mean ± SD) | Pre-Damage Acc | Damaged Acc | Final Task-2 Acc | Old-Task Retention Ratio | BWT | Tx Attempted / Committed | Wasted Adapt Steps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **A** | `static` (Fixed Baseline) | `0.21269 ± 0.08704` | 0.35417 | 0.09861 | 0.28917 | 0.20304 | −0.68569 | 0.00 / 0.00 | 0.00 |
| **B** | `random_compatible` | `0.20398 ± 0.08983` | 0.47639 | 0.09861 | 0.26111 | 0.20661 | −0.67236 | 7.75 / 2.75 | 50.25 |
| **C** | `manual_rules` | `0.20509 ± 0.08996` | 0.44398 | 0.09861 | 0.20222 | 0.23662 | −0.66111 | 9.13 / 2.13 | 48.00 |
| **D** | **`evidence_guided`** | **`0.35463 ± 0.09416`** | 0.45620 | 0.19315 | 0.40083 | 0.36727 | −0.56764 | 6.88 / 2.25 | 50.50 |
| **E** | `evidence_plus_simulation` | `0.34093 ± 0.08161` | 0.47407 | **0.24000** | **0.46945** | 0.30412 | −0.62736 | 3.00 / 1.63 | **18.50** |
| **F** | `shuffled_evidence` | `0.29259 ± 0.16473` | 0.47000 | 0.14435 | 0.39000 | 0.26981 | −0.65667 | 7.25 / 3.88 | 34.00 |
| **G** | `online_only` (Tabula-Rasa UCB) | `0.11435 ± 0.02508` | **0.52000** | 0.09861 | 0.14861 | 0.10791 | −0.80389 | 9.13 / 4.13 | 30.50 |
| **H** | `conventional_cl_baseline` (Reservoir Replay) | `0.34102 ± 0.07092` | 0.50648 | 0.09861 | 0.29056 | **0.45188** | **−0.44278** | 0.00 / 0.00 | 0.00 |

---

## 2. Predeclared Paired Contrasts (`final_composite_accuracy`)

| Contrast | Mean Diff ($\bar{\Delta}$) | 95% Bootstrap CI | Hedges' $g_z$ | Exact Perm $p$ | Wilcoxon $p$ | Holm $p$ (H1) | Wins / Ties / Losses | Verdict |
|---|---:|---|---:|---:|---:|---:|---|---|
| **D − C (`evidence − manual`)** | **+0.14954** | `[+0.08147, +0.22371]` | 1.2053 | 0.007812 | 0.007812 | **0.023436** | `8 / 0 / 0` | **Confirmed (H1)** |
| **D − A (`evidence − fixed`)** | **+0.14194** | `[+0.07083, +0.21601]` | 1.1320 | 0.015625 | 0.015625 | **0.031250** | `7 / 0 / 1` | **Confirmed (H1)** |
| **D − B (`evidence − random`)** | **+0.15065** | `[+0.07037, +0.23537]` | 1.0484 | 0.023438 | 0.023438 | **0.031250** | `7 / 0 / 1` | **Confirmed (H1)** |
| **D − G (`evidence − online_only`)** | **+0.24028** | `[+0.18213, +0.29509]` | 2.4194 | 0.007812 | 0.007812 | — | `8 / 0 / 0` | **Confirmed (H3)** |
| **D − F (`evidence − shuffled`)** | +0.06204 | `[−0.03667, +0.15833]` | 0.3623 | 0.281250 | 0.218750 | — | `5 / 1 / 2` | **Directional, non-sig ($n=8$)** |
| **D − H (`evidence − conv_replay`)** | +0.01361 | `[−0.04945, +0.07714]` | 0.1233 | 0.671875 | 0.546875 | — | `5 / 0 / 3` | **Null on mean; trade-off** |
| **E − D (`sim+evid − evidence` acc)** | −0.01370 | `[−0.06426, +0.03871]` | −0.1543 | 0.609375 | 0.640625 | — | `4 / 0 / 4` | **Null on accuracy** |
| **E − D (`wasted_adaptation_steps`)** | **−32.000** | `[−48.500, −15.250]` | −1.1115 | **0.015625** | 0.015625 | — | `1 / 0 / 7` (lower=better) | **63.4% waste reduction** |

---

## 3. Key Takeaways

1. **H1 & H3 Pass Rigorously:** Historical NEXUS evidence (`Arm D`) significantly outperforms Fixed (`Arm A`), Random (`Arm B`), Manual Textbook Rules (`Arm C`), and Online-Only Bandit Exploration (`Arm G`).
2. **Comparison Against Strong Conventional Continual Learning (`Arm H`):** Standard reservoir replay active from step 1 (`Arm H`) achieves `0.3410` composite accuracy—statistically tied with `Arm D` (`0.3546`)! Decomposing the phases reveals why: `Arm H` retains earlier tasks better (`0.4519` vs `0.3673`) because `Arm D` began without replay until forgetting was diagnosed, whereas `Arm D` and `Arm E` achieve substantially higher post-damage Task 2 accuracy (`0.4008` and `0.4695` vs `0.2906`) via verified specialist grafting.
3. **Aspirational Threshold Check (Section 23):** Neither `Arm D` nor `Arm H` reached the aspirational `90%` old-task retention target under the tight `1,280`-float (`20` raw `8×8` digit equivalents) cap (`Arm H` reached `45.2%`, `Arm D` `36.7%`). On adaptation compute efficiency, `Arm E` reduced wasted candidate adaptation steps by `63.4%` (`18.5` vs `50.5`, exceeding the `30%` cost-reduction target relative to unscreened search).

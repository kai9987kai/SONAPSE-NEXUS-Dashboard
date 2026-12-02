# SONAPSE-NEXUS — Common-Mode Failure & Resilience Results

**Date:** 2026-12-02  
**Machine-Readable Artifact:** [`reports/benchmarks/common_mode_grafting_results.json`](../../reports/benchmarks/common_mode_grafting_results.json)  
**Artifact SHA-256:** `c9078fb85c511aec2a79c274009195277184f53c81958e48c5de46f0b1f619ed`  
**Seeds (`n = 8`):** `[101, 202, 303, 404, 505, 606, 707, 808]`

---

## 1. Common-Mode Failure Recovery (`8` Independent Seeds)

After training a `32`-unit `AdaptiveConnectome` to `0.90722` mean sealed accuracy on Task 0, an acute `common_mode_failure` lesion forces the primary readout & any existing specialist heads to emit unanimous high-confidence fabricated logits (`-4.0` background, `+6.0` on a single fabricated class), dropping sealed accuracy to **`0.10083`**. Each recovery policy is allotted at most `16` online adaptation steps; donor pretraining (`35` steps) is explicitly accounted in `total_steps_with_donor`.

| Recovery Policy | Pre-Damage Acc | Damaged Acc | Post-Recovery Sealed Acc | Relative Recovery $R$ | Total Steps (incl. Donor) |
|---|---:|---:|---:|---:|---:|
| `no_recovery` | 0.90722 | 0.10083 | `0.10083` | `0.00000` | 0.0 |
| `confidence_recompute` (`tau = 0.50`) | 0.90722 | 0.10083 | `0.10083` | `0.00000` | 0.0 |
| `uncalibrated_graft` (`ODDITY` control) | 0.90722 | 0.10083 | `0.10056` | `−0.00037` | 0.0 |
| **`verified_tether_fallback_graft`** | 0.90722 | 0.10083 | **`0.73944`** | **`0.79285`** | 51.0 (`16` online + `35` donor) |
| **`retrain_from_scratch_equal_steps`** | 0.90722 | 0.10083 | **`0.83167`** | **`0.90652`** | **16.0 (`16` online + `0` donor)** |

---

## 2. Paired Statistical Contrasts

| Contrast | Mean Diff ($\bar{\Delta}$) | 95% Bootstrap CI | Hedges' $g_z$ | Exact Perm $p$ | Wins / Ties / Losses |
|---|---:|---|---:|---:|---|
| **`tether_fallback − confidence_recompute`** | **`+0.63861`** | `[+0.59194, +0.68445]` | `7.8460` | **0.007812** | `8 / 0 / 0` |
| **`tether_fallback − uncalibrated_graft`** | **`+0.63889`** | `[+0.59250, +0.68444]` | `7.9223` | **0.007812** | `8 / 0 / 0` |
| **`tether_fallback − retrain_equal_steps`** | **`−0.09222`** | `[−0.15000, −0.03333]` | `−0.8992` | **0.039062** | `2 / 0 / 6` |

---

## 3. Critical Scientific Insights

1. **8-Seed Confirmation of Campaign V `TETHER-II` Overconfidence Trap:** `confidence_recompute` achieves **`0.0%` recovery (`8/8` seeds failed)** because unanimous fabricated consensus produces high softmax max-probability (`> 0.99`), preventing confidence-only gates from firing. Cross-channel disagreement (`verified_tether_fallback_graft`) rescues `79.3%` of lost accuracy (`0.1008 → 0.7394`, $p = 0.0078$).
2. **Why Clean Re-Initialisation Beats Additive Blending When Labels Are Abundant:** Under `16` supervised steps on clean Task 0 labels, resetting the connectome from scratch (`retrain_from_scratch_equal_steps`, `0.8317`, `16` total steps) outperforms additive grafting (`0.7394`, `51` total steps including donor pretraining, $p = 0.0391$) because `AdaptiveConnectome` blends `0.5 * core_logits + graft_logits`, allowing residual `+3.0` fabricated bias from the unpurged `V_out` head to contaminate borderline predictions! In multi-task settings where historical task labels are *unavailable* (`decisive_lifecycle`), full scratch reset destroys prior tasks unless paired with replay.

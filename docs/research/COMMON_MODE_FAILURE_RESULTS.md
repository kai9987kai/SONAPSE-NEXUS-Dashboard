# SONAPSE-NEXUS — Common-Mode Failure & Damaged-Head Inhibition Results

**Date:** 2026-12-02  
**Machine-Readable Artifacts:**
- **24-Seed Confirmatory Study (`seeds 1001..1024`):** [`reports/benchmarks/common_mode_grafting_24seed_results.json`](../../reports/benchmarks/common_mode_grafting_24seed_results.json) (SHA-256: `9fd587b438889c39bf6542a9d9dd3b37dbc13c2f9d3888a038e39ebb30d4d742`)
- **24-Seed Auxiliary Verification-Channel Fidelity Sweep (`seeds 2001..2024`, 2D Sensorimotor Control):** [`reports/benchmarks/auxiliary_fidelity_sweep_24seed_results.json`](../../reports/benchmarks/auxiliary_fidelity_sweep_24seed_results.json) (SHA-256: `92505e737a3a148f7bd843f58518fde18d13a7861fec9b1d2e42a6e0893002ab`)
- Initial 8-Seed Study (`seeds 101..808`): [`reports/benchmarks/common_mode_grafting_results.json`](../../reports/benchmarks/common_mode_grafting_results.json) (SHA-256: `c9078fb85c511aec2a79c274009195277184f53c81958e48c5de46f0b1f619ed`)

---

## 1. 24-Seed Confirmatory Common-Mode Recovery Study (`seeds 1001..1024`)

A `32`-neuron `AdaptiveConnectome` trained to **`0.90204`** sealed accuracy on Task 0 undergoes an acute `common_mode_failure` lesion (`V_out` zeroed, `b_out` forced to `-4.0` with `+6.0` on a single fabricated class; specialist heads forced to unanimous fabricated consensus), collapsing accuracy to **`0.10019`**. Recovery policies receive at most `16` online adaptation steps; historical donor pretraining (`35` steps) is explicitly accounted in `total_steps_with_donor`.

| Recovery Policy | Pre-Damage Acc | Damaged Acc | Post-Recovery Sealed Acc | Relative Recovery $R$ | Total Steps (`Online + Donor`) |
|---|---:|---:|---:|---:|---:|
| `no_recovery` | 0.90204 | 0.10019 | `0.10019 ± 0.00261` | `0.00000` | `0.0` (`0 + 0`) |
| `confidence_recompute` (`tau = 0.50`) | 0.90204 | 0.10019 | `0.10019 ± 0.00261` | `0.00000` | `0.0` (`0 + 0`) |
| `uncalibrated_graft` (`ODDITY` control) | 0.90204 | 0.10019 | `0.10019 ± 0.00261` | `0.00000` | `0.0` (`0 + 0`) |
| `verified_tether_additive_0.5_graft` (`core_readout_gate = 0.5`) | 0.90204 | 0.10019 | `0.72630 ± 0.13197` | `0.78132` | `51.0` (`16 + 35`) |
| `retrain_from_scratch_equal_steps` | 0.90204 | 0.10019 | `0.83417 ± 0.02796` | `0.91602` | **`16.0` (`16 + 0`)** |
| **`verified_tether_fallback_graft` (`core_readout_gate = 0.0` on disagreement)** | 0.90204 | 0.10019 | **`0.91435 ± 0.01419`** | **`1.01582`** | `51.0` (`16 + 35`) |

---

## 2. 24-Seed Paired Statistical Contrasts

| Contrast (`n = 24` Paired Seeds) | Mean Diff ($\bar{\Delta}$) | 95% Bootstrap CI | Hedges' $g_z$ | Perm $p$ (50k) | Wilcoxon $p$ | Wins / Ties / Losses |
|---|---:|---|---:|---:|---:|---|
| **`inhibited − additive_0.5_tether_graft`** | **`+0.18806`** | `[+0.13907, +0.23991]` | `1.4139` | **`0.00002`** | **`0.000018`** | **`24 / 0 / 0`** |
| **`tether_fallback (inhibited) − retrain_equal_steps`** | **`+0.08019`** | `[+0.07000, +0.09065]` | `2.9418` | **`0.00002`** | **`0.000018`** | **`24 / 0 / 0`** |
| **`tether_fallback (inhibited) − confidence_recompute`** | **`+0.81417`** | `[+0.80833, +0.81954]` | `55.3135` | **`0.00002`** | **`0.000018`** | **`24 / 0 / 0`** |
| **`tether_fallback (inhibited) − uncalibrated_graft`** | **`+0.81417`** | `[+0.80833, +0.81954]` | `55.3135` | **`0.00002`** | **`0.000018`** | **`24 / 0 / 0`** |

---

## 3. Causal Resolution of the Phase-1 Grafting Deficit

1. **Damaged-Head Inhibition (`core_readout_gate = 0.0`) Adds `+18.81 pp` (`24/24` Seeds):** In Phase-1 (`v0.1.0`), blending `0.5 * core_logits + graft_logits` allowed residual `+3.0` fabricated class bias from `b_out` to leak into borderline predictions (`0.7263` accuracy, high `0.132` SD). Gating `core_readout_gate` to `0.0` whenever empirical core-vs-anchor disagreement exceeds `0.45` raises recovery to **`0.91435 ± 0.01419` (`101.6%` relative recovery, exceeding the Section 23 `90%` recovery target on all 24 seeds)** and slashes seed SD almost `10×` (`0.1320 → 0.0142`).
2. **Equal-Online-Step vs Total-Accounted-Step Trade-Off:** At equal `16` online adaptation steps, core-inhibited Tether grafting (`0.91435`) beats scratch retraining (`0.83417`) by **`+8.02 pp` (`24/24` seeds, $p = 1.8 \times 10^{-5}$)** while keeping `W_rec`, `U_in`, and `lock_W` intact. However, accounting honestly for the `35` historical donor pretraining steps (`51.0` total steps vs `16.0` for scratch retraining) shows that the `+8.02 pp` gain leverages amortised prior specialist training rather than free compute.

---

## 4. 24-Seed Auxiliary Verification-Channel Fidelity Sweep (`90% → 35%`, 2D Sensorimotor Control)

To verify common-mode recovery without a `95%` linear pixel shortcut and quantify the exact false-positive threshold of `core_readout_gate` inhibition (`> 0.45`), we swept standalone auxiliary-channel fidelity across `24` disjoint seeds (`2001..2024`) on `PartialObsSensorimotorLifecycleEnv` Task 0 (`healthy_pre_acc = 0.66412`, `53.94%` closed-loop success; `95%` common-mode damaged acc `~0.250`; full details in [`SENSORIMOTOR_AND_FIDELITY_SWEEP_RESULTS.md`](SENSORIMOTOR_AND_FIDELITY_SWEEP_RESULTS.md)):

- **Nonlinear Auxiliary Verifiers (`68.2%–70.1%` measured accuracy) Achieve `0%` False Positives & `91.7%–94.8%` Sensorimotor Recovery:** Under `unweighted_gate`, `0/24` healthy models are falsely silenced (`0.6830–0.6903` healthy acc; `53.9%–55.7%` closed-loop success), while `95.8%–100.0%` of common-mode damaged models are inhibited, restoring **`91.67%–94.80%` relative recovery** (`37.4%–39.5%` closed-loop success).
- **Exact Breakdown Curve of Unweighted Disagreement (`> 0.45`):** False-positive head silencing on healthy connectomes begins at **`59.8%` anchor fidelity (`16.7%`, `4/24` seeds)**, escalates sharply at **`52.1%` (`66.7%`, `16/24` seeds, `-11.62 pp` healthy accuracy loss)**, and reaches **`100.0%` (`24/24`) at `39.5%`** (`5.1%` closed-loop success).
- **Confidence-Weighted Disagreement (`anchor_conf > 0.72`):** Suppresses false-positive head silencing to **`0.0%` (`0/24`) at `59.8%`** and **`4.2%` (`1/24`) at `52.1%` anchor fidelity** (`+6.02 pp` healthy closed-loop success over unweighted gating while preserving `100%` damaged-head detection at `52.1%`), trading off true-positive sensitivity (`62.5%–66.7%` vs `95.8%–100%`) at `68.2%–70.1%` when sensor noise (`sigma = 0.14`) softens clean verifier posteriors near `0.72`.

# SONAPSE-NEXUS — Function-Preserving Structural Plasticity Results

**Date:** 2026-12-02  
**Machine-Readable Artifact:** [`reports/benchmarks/structural_plasticity_results.json`](../../reports/benchmarks/structural_plasticity_results.json)  
**Artifact SHA-256:** `07de3b830c09372d7cf3c8d94a0af50aa98416aecfab3cafd38cdb6ef7fcf348`  
**Seeds (`n = 8`):** `[101, 202, 303, 404, 505, 606, 707, 808]`

---

## 1. Parameter- and Step-Matched Growth Comparison

All 4 arms execute identical gradient update counts (`30` steps on Task 0 + `30` joint steps on Task 0 & Task 1):

| Architecture Arm | Final Parameters | Immediate Birth Disruption ($\lvert \Delta \text{Acc} \rvert$) | Final Mean Sealed Acc (Tasks 0 & 1) |
|---|---:|---:|---:|
| `small_fixed_12` (`hidden_dim = 12`) | 1,054 | `0.000000` | `0.714306` |
| `random_grown_12_to_28` (non-zero outgoing init at step 30) | 2,894 | `0.035556` | `0.800139` |
| **`function_preserving_grown_12_to_28`** (zero outgoing init at step 30) | **2,894** | **`0.000000`** | **`0.800417`** |
| `param_matched_fixed_28` (`hidden_dim = 28` from step 0) | 2,894 | `0.000000` | `0.760833` |

---

## 2. Paired Contrasts (`n = 8` seeds)

| Contrast | Mean Diff ($\bar{\Delta}$) | 95% Bootstrap CI | Hedges' $g_z$ | Exact Perm $p$ | Wilcoxon $p$ | Wins / Ties / Losses |
|---|---:|---|---:|---:|---:|---|
| **`fp_grown − small_fixed_12`** | **`+0.08611`** | `[+0.06194, +0.10819]` | `2.1388` | **0.007812** | **0.007812** | `8 / 0 / 0` |
| `fp_grown − param_matched_fixed_28` | `+0.03958` | `[+0.01014, +0.06958]` | `0.7590` | `0.070312` | `0.054688` | `7 / 0 / 1` |
| `fp_grown − random_grown_12_to_28` | `+0.00028` | `[−0.02486, +0.02417]` | `0.0065` | `0.976562` | `1.000000` | `4 / 0 / 4` |

---

## 3. Interpretation

1. **Zero-Shock Morphism Verified:** `expand_neurons_function_preserving` preserves forward predictions to `< 10^-6` at the moment of neuron birth (`birth_disruption = 0.000000` vs `3.56 pp` immediate drop for random outgoing weights), ensuring zero transient regression if adaptation budget is truncated early.
2. **Modest Marginal Trend Over Parameter-Matched Fixed Network (`+3.96 pp`, `p = 0.070`):** Allocating `12` founder neurons on Task 0 before adding `16` fresh neurons at the Task 1 transition won on `7/8` seeds over training all `28` neurons from step 0 (`param_matched_fixed_28`), while spending fewer FLOPs during the first 30 updates, though two-sided permutation significance (`p = 0.0703`) remains marginal at `n = 8`.
3. **Null Post-Adaptation Difference vs Random Growth (`p = 0.977`):** Given `30` subsequent Adam updates on clean labels, `random_grown` recovers from its `3.56 pp` birth shock to match `function_preserving_grown` (`0.8001` vs `0.8004`). Function-preserving initialisation is therefore primarily valuable for **zero-step safety and short-budget transactional validation**, not asymptotic accuracy.

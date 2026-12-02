# SONAPSE-NEXUS — Catalogue of Empirical Negative & Null Findings

**Date:** 2026-12-02  

> Per Section 4, 5, 23, and 36, negative and null outcomes are first-class scientific findings in `SONAPSE-NEXUS` and are never suppressed or reframed as successes.

---

## 1. Newly Measured Negative & Null Findings in `SONAPSE-NEXUS` (`n = 8` Seeds)

| Finding | Measured Result | Statistical Evidence | Root Cause |
|---|---|---|---|
| **1. Online-Only Bandit Adaptation (`Arm G`) Degrades Below Fixed Network (`Arm A`)** | `0.11435` (`Arm G`) vs `0.21269` (`Arm A`), `−0.09834` | `8/8` seeds worse than `Arm D` ($p = 0.0078$) | Uninformed UCB exploration commits suboptimal early mutations (`dual_soma`, `soft_ewc`, `marker_free_moe`) that pass short-horizon local validation on a single task while destroying multi-task plasticity and common-mode recovery headroom. |
| **2. Loss-Prioritised & Cosine-Diversity Eviction Fail on Class-Incremental Split Digits** | `prioritised` `0.12573` & `diversity` `0.15030` vs `uniform` `0.27926` (`512`-float cap) | `−0.1535` ($p = 0.0156$) and `−0.1290` ($p = 0.0078$) | Newly arriving classes always produce higher cross-entropy loss than mastered old classes; evicting low-loss buffer entries systematically erases earlier classes. |
| **3. Additive Tether Grafting Loses to Equal-Step Scratch Retraining When Full Clean Labels Exist** | `verified_tether_fallback_graft` `0.73944` (`51` total steps) vs `retrain_from_scratch` `0.83167` (`16` steps) | `−0.09222` (`[−0.1500, −0.0333]`, $p = 0.0391$) | Blending `0.5 * damaged_core + graft` retains residual fabricated bias from the damaged `V_out` head, whereas clean re-initialisation eliminates it when full Task 0 supervision is available. |
| **4. Leave-One-Architecture-Out (`LOAFO`) & Leave-One-Task-Family-Out (`LOTFO`) Evidence Extrapolation Fail** | `LOAFO` Spearman $\rho = −0.4096$ ($p = 0.165$); `LOTFO` `56/56` OOD abstention | [`evidence_transfer_results.json`](../../reports/benchmarks/evidence_transfer_results.json) | `56` heterogeneous upstream capability records are too sparse to extrapolate effect magnitudes across disjoint architecture families (`mlp` vs `supermix_moe`) or unseen task families without shared failure modes. |
| **5. `Arm D` vs `Arm F` (Shuffled Evidence) Is Non-Significant at `n = 8`** | `0.35463` vs `0.29259` (`+0.06204`, `5W / 1T / 2L`) | `95% CI [−0.0367, +0.1583]`, $p = 0.2813$ | `NEXUS-VALIDATOR` rollback + OOD abstention already filters out most destructive random/shuffled proposals, reducing statistical power for isolating pure prior-ranking differences at `n = 8`. |
| **6. Internal Simulation (`Arm E`) Adds Zero Final Accuracy Gain Over `Arm D`** | `0.34093` (`Arm E`) vs `0.35463` (`Arm D`), `−0.01370` | `95% CI [−0.0643, +0.0387]`, $p = 0.6094$ | Simulation pre-screening improves compute efficiency (`−63.4%` wasted steps) rather than terminal model accuracy. |
| **7. Ungated Multi-Step Latent Imagination Collapses Under Arena Shift (`NEXUS-ONEIRIS`)** | `−5.54815` (`ungated h=3`) vs `−0.99322` (`reactive`) | `8/8` seeds worse ($p = 0.0078$); uncertainty gate recovers to `−1.2012` (null vs reactive, $p = 0.281$) | Pre-shift world models hallucinate obsolete goal rewards and miss relocated hazards; epistemic gating prevents catastrophe without beating reactive control prior to online world-model updates. |
| **8. Confidence-Only Gating & Uncalibrated Direct Grafting Yield `0%` Common-Mode Recovery** | `0.10083` (`R = 0.000`) & `0.10056` (`R = −0.0004`) | `0/8` seeds recovered | Unanimous fabricated posteriors exhibit high softmax confidence, and dimension-matched random readouts carry misaligned class semantics. |
| **9. Function-Preserving vs Random Outgoing Init Shows Null Asymptotic Difference After 30 Updates** | `0.80042` vs `0.80014` (`+0.00028`) | $p = 0.9766$ (`4W / 4L`) | Zero outgoing init eliminates birth shock (`0.000` vs `0.0356`), which matters immediately at step 0, whereas 30 supervised updates wash out initial readout noise. |

---

## 2. Preserved Upstream Negative Findings (Campaigns II–V)

All upstream `Tier E` negatives (`Two-Soma` `-2.1` to `-3.2` pts over 20 seeds, `marker_free_learned_moe_routing` `-3.28` pp over 12 seeds, `Supermix v93` inert CNS fly-connectome gates `209/210`, `Poseidon AURA/CHIMERA`, `SUPERMIX-ANTIPODE`, `CORTEX-ECCNR`, `ODDITY-LAB`, `SYNAPSE-X` imagination-GA, `LATTICE` pulse codes, and `soft_ewc` Pareto dominance / $\lambda \ge 100$ divergence) remain permanently archived in `reports/evidence_index.json` as active constraints.

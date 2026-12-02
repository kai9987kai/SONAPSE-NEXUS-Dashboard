# SONAPSE-NEXUS — Catalogue of Empirical Negative & Null Findings

**Date:** 2026-12-02  

> Negative, null, and boundary results are preserved as primary scientific outputs across both the Phase-1 (`8`-seed) and Phase-2 (`24`-seed) benchmark suites.

---

## 1. Confirmed Negative & Boundary Findings (`n = 8` & `n = 24` Seeds)

| Finding | Measured Result | Statistical Evidence | Root Cause |
|---|---|---|---|
| **1. Online-Only Bandit Adaptation (`Arm G` / `Arm G_hyb`) Collapses Even With Step-0 Reservoir Replay** | `0.11352` (`Arm G_hyb`) vs `0.34093` (`Arm H`) and `0.40185` (`Arm I`) | `24/24` seeds worse than `Arm I` (Holm $p = 0.00014$) | Optimistic uninformative exploration commits locally passable single-task mutations (`dual_soma`, `soft_ewc`, `marker_free_moe`) that erode multi-task retention (`0.1311`) and exhaust adaptation budget before acute damage. |
| **2. Additive `0.5` Graft Blending Leaks Corrupted Readout Bias (`−18.81 pp` vs Inhibited Core)** | `0.72630` (`additive_0.5`) vs `0.91435` (`core_readout_gate = 0.0`) | `24/24` seeds worse ($p = 1.8 \times 10^{-5}$) | Under `common_mode_failure`, an uninhibited `+6.0` fabricated bias in `b_out` contaminates borderline predictions unless gated off upon confirmed cross-channel disagreement. |
| **3. Loss-Prioritised & Cosine-Diversity Eviction Fail on Class-Incremental Split Digits** | `prioritised` `0.12573` & `diversity` `0.15030` vs `uniform` `0.27926` (`512`-float cap) | `−0.1535` ($p = 0.0156$) and `−0.1290` ($p = 0.0078$) | Newly arriving classes always exhibit maximal cross-entropy loss, causing low-loss eviction to purge mastered earlier classes. |
| **4. Leave-One-Task-Family-Out (`LOTFO`) Extrapolation Abstains `59/59` (`100%`)** | `0` covered / `59` OOD abstained; open-loop `LOPO`/`LOAFO` $\rho = +0.280$ ($p = 0.245$) | [`evidence_transfer_results.json`](../../reports/benchmarks/evidence_transfer_results.json) | `59` heterogeneous upstream capability contrasts cannot extrapolate to completely unseen task families without shared failure modes, and open-loop point RMSE remains noisy even where closed-loop top-1 selection (`Arm I` vs `Arm F_hyb`, Holm $p = 0.0194$) succeeds. |
| **5. Internal Simulation (`Arm J` vs `Arm I`) Is Redundant Once Strict OOD Shrinkage (`ood <= 0.42`) Is Applied** | `Arm J` `0.40185` (`9.0` wasted steps) $\equiv$ `Arm I` `0.40185` (`9.0` wasted steps) | `24/24` exact ties ($p = 1.0$) in `v0.2` (vs `−32.0` wasted steps, $p = 0.0156$ in `v0.1.0`) | Internal stability pre-screening saves compute (`−63.4%`) only when candidate generation includes speculative structural mutations (`v0.1.0`); strict empirical OOD gating already filters those out (`50.5 → 9.0` wasted steps). |
| **6. Ungated Multi-Step Latent Imagination Collapses Under Arena Shift (`NEXUS-ONEIRIS`)** | `−5.54815` (`ungated h=3`) vs `−0.99322` (`reactive`) | `8/8` seeds worse ($p = 0.0078$); uncertainty gate recovers to `−1.2012` (null vs reactive, $p = 0.281$) | Pre-shift world models hallucinate obsolete goal trajectories; epistemic gating prevents collapse without beating greedy reactive control prior to post-shift world-model updates. |
| **7. Confidence-Only Gating & Uncalibrated Direct Grafting Yield `0%` Common-Mode Recovery** | `0.10019` (`R = 0.000`) across both policies | `0/24` seeds recovered | Unanimous fabricated posteriors carry high softmax confidence (`> 0.99`), and uncalibrated transplants have misaligned class semantics. |
| **8. Cross-Unit Ecological Metric Contamination Bug Caught & Resolved** | Bridging unbounded `ecological_foraging` (`c5_genesis`) into `[0,1]` accuracy without `max_sim` shrinkage caused `Arm D` to mis-select neurogenesis during forgetting (`pytest` catch) | Verified by `test_governor_healthy_noop_negative_evidence_and_ood_abstention` | Validates Section 8's prohibition against merging incompatible metric units without unit isolation and context-mismatch shrinkage. |

---

## 2. Preserved Upstream Negative Findings (Campaigns II–V)

All upstream `Tier E` negatives (`Two-Soma` `-2.1` to `-3.2` pts over 20 seeds, `marker_free_learned_moe_routing` `-3.28` pp over 12 seeds, `Supermix v93` inert CNS fly-connectome gates `209/210`, `Poseidon AURA/CHIMERA`, `SUPERMIX-ANTIPODE` replicated in `c4_rep_SUPERMIX-ANTIPODE.json`, `CORTEX-ECCNR`, `ODDITY-LAB`, `SYNAPSE-X`, `LATTICE`, and `soft_ewc` Pareto dominance / $\lambda \ge 100$ divergence) remain archived in `reports/evidence_index.json`.

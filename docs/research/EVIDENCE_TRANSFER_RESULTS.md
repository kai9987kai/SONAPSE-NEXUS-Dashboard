# SONAPSE-NEXUS — Historical Evidence Transfer & Grouped Split Results

**Date:** 2026-12-02  
**Machine-Readable Artifact:** [`reports/benchmarks/evidence_transfer_results.json`](../../reports/benchmarks/evidence_transfer_results.json)  
**Evidence Index:** [`reports/evidence_index.json`](../../reports/evidence_index.json) (`61` verbatim upstream records; `56` capability-bearing records across `accuracy`, `mse`, `rmse`, and `retention_score`; `5` infrastructure/instability/non-capability records)

---

## 1. Methodology & Leakage Controls (Hypothesis H4)

To evaluate whether historical empirical evidence from `SONAPSE-central` and `SUPERMIX-central` predicts intervention outcomes out-of-distribution without lineage or metric-scale leakage:

1. **Zero Invented Values & Zero Cross-Unit Averaging:** Every record in `EvidenceStore` uses verbatim effect estimates and standard errors extracted from upstream Campaign II–V JSON/Markdown artifacts. Accuracy-unit RMSE is evaluated strictly on held-out `accuracy`-unit records (`metric_unit == "accuracy"`), never mixing `mse` or `rmse` scales.
2. **Four Grouped Splits:**
   - **Chronological (`Campaign II + III` $\to$ `Campaign IV + V`):** Tests forward temporal generalisation from earlier research campaigns to later confirmatory and pilot studies.
   - **Leave-One-Project-Out (`LOPO`, `7` project groups):** Holds out every record sharing a `project_group` (e.g., `Supermix-Tether`, `SONAPSE-central`, `SUPERMIX-central`, `Two-Soma-Neuron-Lab`).
   - **Leave-One-Architecture-Family-Out (`LOAFO`, `6` architecture families):** Holds out an entire substrate class (`mlp`, `supermix_moe`, `sonapse_connectome`, `modular_specialist`, `modular_recurrent`, `recurrent_surrogate`).
   - **Leave-One-Task-Family-Out (`LOTFO`, `3` task families):** Holds out an entire problem domain (`continual_learning`, `damage_recovery`, `dynamics_simulation`).
3. **Shuffled Control (`Arm F` Prior):** Permutes empirical outcome vectors within each `metric_unit` (`shuffle_seed = 101`) while keeping context similarity and OOD thresholds identical.

---

## 2. Measured Transfer Results

| Partition | Evidence Source | Groups | Covered (`accuracy`) | Abstained (`OOD`) | Predictor RMSE | Grand-Mean RMSE | Spearman $\rho$ | $p$-value | Sign Acc | Pairwise Rank Acc |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Chronological (`C-II/III` $\to$ `C-IV/V`)** | **Authentic** | 1 | 17 | 12 | **0.22692** | 0.25898 | **+0.45751** | 0.0648 | **0.7647** | **0.5433** |
| Chronological (`C-II/III` $\to$ `C-IV/V`) | Shuffled Control | 1 | 17 | 12 | 0.11513 | 0.10911 | −0.31122 | 0.2240 | 0.6471 | 0.2222 |
| **Leave-One-Project-Out (`LOPO`)** | **Authentic** | 7 | 16 | 40 | 0.13543 | 0.12534 | **+0.27729** | 0.2985 | **0.7500** | **0.4299** |
| Leave-One-Project-Out (`LOPO`) | Shuffled Control | 7 | 16 | 40 | 0.09537 | 0.09262 | −0.26103 | 0.3288 | 0.6875 | 0.2476 |
| **Leave-One-Architecture-Out (`LOAFO`)** | **Authentic** | 6 | 13 | 43 | 0.15021 | 0.13145 | **−0.40962** | 0.1645 | 0.6923 | 0.1045 |
| Leave-One-Architecture-Out (`LOAFO`) | Shuffled Control | 6 | 13 | 43 | 0.09780 | 0.09746 | −0.32799 | 0.2739 | 0.6154 | 0.2083 |
| **Leave-One-Task-Family-Out (`LOTFO`)** | **Authentic** | 3 | 0 | **56** | `null` | `null` | `null` | `null` | `null` | `null` |

*(Note: Shuffled Control exhibits lower grand-mean variance on chronological splits because permuting across all campaigns mixes large Campaign IV/V effects into the training fold, whereas authentic `C-II/III` training contains smaller magnitudes; ranking metrics Spearman $\rho$, Sign Accuracy, and Pairwise Concordance are scale-invariant.)*

---

## 3. Scientific Interpretation (Mixed & Negative Findings Highlighted)

1. **Forward Chronological Transfer Succeeds Directionally (`\rho = +0.458`, `76.5%` Sign Accuracy):** Training exclusively on Campaign II and III records predicts the direction and relative ordering of Campaign IV and V accuracy interventions substantially better than shuffled evidence (`\rho = -0.311`, pairwise concordance `54.3%` vs `22.2%`), and lowers point-prediction RMSE below the training grand mean (`0.2269` vs `0.2590`), though at `n = 17` the two-sided $p$-value (`0.0648`) sits just above $\alpha = 0.05$.
2. **Project-Unique Mechanisms Properly Trigger OOD Abstention in `LOPO`:** When `Supermix-Tether` or `SONAPSE-RECURSION` is held out in full, `40/56` records exceed `ood_score > 0.62` because no other upstream repository tested those mechanisms. On the `16` cross-project accuracy records (replay and MoE routing), authentic evidence maintains positive directional concordance (`75.0%` sign accuracy, `\rho = +0.277` vs `−0.261` shuffled) without reaching standalone statistical significance (`p = 0.298`).
3. **Falsification of Unrestricted Cross-Architecture (`LOAFO`) and Cross-Task (`LOTFO`) Extrapolation:**
   - Under **`LOTFO`**, holding out an entire task family removes all matching `failure_type` priors, causing `NEXUS-EVIDENCE` to **abstain on `56/56` (`100%`) records**. While safe (preventing hallucinated interventions), this demonstrates zero cross-task-family transfer without shared failure modes.
   - Under **`LOAFO`**, rank correlation turns negative (`\rho = -0.410`, `p = 0.165`) because holding out the `mlp` real-digits continual-learning group (`+0.359` replay gain) leaves only `supermix_moe` (`+0.005` replay null) in accuracy units alongside parameter-scale differences.
   - **Conclusion on H4:** Hypothesis H4 is **partially supported chronologically within shared mechanism-task lineages** and **refuted for disjoint architecture/task-family extrapolation** at current archive size (`56` capability records). This directly motivates `NEXUS-GOVERNOR`'s mandatory `no_op` OOD abstention gate and transactional holdout validator (`NEXUS-VALIDATOR`).

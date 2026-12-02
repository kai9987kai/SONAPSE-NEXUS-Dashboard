# SONAPSE-NEXUS — Preregistered Scientific Hypothesis Register

**Preregistered Prior to Benchmark Execution:** 2026-12-02T00:32:00Z  
**Statistical Unit:** Independently seeded full multi-phase run (or held-out project/task-family group for evidence transfer). Individual gradient steps are NEVER treated as independent replications.

---

## Primary & Secondary Hypotheses

### H1 — Historical Evidence Improves Architectural Adaptation (Primary Decisive Hypothesis)
- **Statement:** On sequential continual learning + capacity shift + module damage benchmarks under matched initial weights, data streams, parameter caps, memory budgets, and adaptation compute budgets, the historical evidence-guided governor (**Arm D**) achieves higher composite end-of-life task accuracy and recovery than Fixed (**Arm A**), Random compatible interventions (**Arm B**), and Manual heuristic rules (**Arm C**).
- **Primary Endpoint:** End-of-sequence mean accuracy across all seen tasks & post-damage evaluation (`final_composite_accuracy`), paired by seed.
- **Statistical Test:** Seed-paired 10,000-resample percentile bootstrap 95% CI, exact paired permutation test, Wilcoxon signed-rank test, and Holm-Bonferroni correction across the 3 primary contrasts (`D − A`, `D − B`, `D − C`).

### H2 — Causal Role of Evidence Attribution Quality (Shuffled-Evidence Control)
- **Statement:** **Arm D** (authentic historical evidence mapping) outperforms **Arm F** (identical empirical effect records randomly permuted across mechanism-context pairs) on `final_composite_accuracy` and `intervention_acceptance_rate`, demonstrating that empirical context-to-mechanism alignment—not mere bias toward fewer or smaller interventions—drives performance.
- **Primary Endpoint:** Paired difference `Arm D − Arm F` on `final_composite_accuracy` and `accepted_intervention_precision`.

### H3 — Historical Evidence Reduces Cold-Start Adaptation Waste vs Online-Only Learning
- **Statement:** **Arm D** requires fewer rejected/wasted candidate transactions and achieves higher cumulative performance than **Arm G** (online contextual UCB/bandit learner initialised with uninformative priors) under finite adaptation budgets.
- **Primary Endpoint:** Paired difference `Arm D − Arm G` on `wasted_adaptation_compute_fraction` and `final_composite_accuracy`.

### H4 — Out-of-Distribution Generalisation Under Grouped Evidence Splits
- **Statement:** Intervention utility predictors trained on historical NEXUS records generalise across **leave-one-project-out (LOPO)**, **leave-one-architecture-family-out (LOAFO)**, and **leave-one-task-family-out (LOTFO)** grouped partitions, achieving positive Spearman rank correlation ($\rho > 0$) and lower calibration RMSE than grand-mean and shuffled predictors without lineage leakage.
- **Primary Endpoint:** Grouped held-out pairwise intervention ranking accuracy and Spearman $\rho$.

### H5 — Common-Mode Specialist Resilience via Disagreement-Gated Grafting
- **Statement:** Under unanimous correlated specialist corruption (`common_mode_damage`), disagreement-triggered fallback + interface-calibrated grafting (`tether_ii_fallback_graft`) achieves substantial relative functional recovery $R$, whereas confidence-only recomputation and unadapted weight transplantation fail.
- **Primary Endpoint:** Relative functional recovery $R = (P_{\text{recovered}} - P_{\text{damaged}}) / \max(\epsilon, P_{\text{pre}} - P_{\text{damaged}})$ and post-damage accuracy.

### H6 — Marginal Value & Boundaries of Internal Predictive Simulation (Arm E vs Arm D)
- **Statement:** Adding dynamics-gated `NEXUS-RECURSION` pre-screening (**Arm E**) reduces empirical candidate validation failures on smooth/oscillatory recurrent regimes, while its validation gate prevents catastrophic misranking on discontinuous/spiking regimes (Environment E). Whether Arm E improves end-to-end `final_composite_accuracy` over Arm D at matched wall-clock cost is treated as an open two-sided test; null or negative net efficiency after accounting for simulation overhead will be reported transparently.
- **Primary Endpoint:** Paired `Arm E − Arm D` on `candidate_rejection_rate`, `net_adaptation_steps`, and `final_composite_accuracy`, plus Environment E regime-stratified surrogate RMSE and ranking accuracy.

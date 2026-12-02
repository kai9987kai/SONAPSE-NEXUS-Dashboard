# SONAPSE-NEXUS — Experimental Protocols & Leakage Controls

**Version:** 1.0.0 (Predeclared before benchmark execution)

---

## 1. Seven Benchmark Arms (Section 21)

All arms start from identical seed-controlled `NEXUS-CORE` initial parameters, identical environment transition streams, identical maximum parameter ceiling (`max_parameters`), identical replay storage cap (`max_memory_floats`), and identical maximum adaptation step budget (`max_adaptation_steps`).

| Arm | Identifier | Governor Policy | Evidence Access | Internal Simulation |
|---|---|---|---|---|
| **A** | `fixed` | `static` (`no_op` only) | None | Disabled |
| **B** | `random_compatible` | Uniform random selection over constraint-valid interventions (including `no_op`) | None | Disabled |
| **C** | `manual_rules` | Hand-engineered threshold rules (e.g., forgetting $\to$ EWC soft anchor; damage $\to$ confidence-gated recompute / direct graft; high loss $\to$ random hidden growth) | None | Disabled |
| **D** | `evidence_guided` | Multi-objective empirical utility $U(a \mid s)$ over grouped-split historical NEXUS evidence | Authentic upstream NEXUS evidence | Disabled |
| **E** | `evidence_plus_simulation` | Empirical utility + `NEXUS-RECURSION` validation-gated trajectory stability & loss-delta surrogate screening | Authentic upstream NEXUS evidence | Enabled (dynamics-gated) |
| **F** | `shuffled_evidence` | Identical predictor & $U(a \mid s)$ formula as Arm D, fit on seed-permuted mechanism/context labels | Permuted historical NEXUS evidence | Disabled |
| **G** | `online_only` | Online ridge/UCB contextual bandit updated solely from within-lifetime transaction outcomes | None (zero historical prior) | Disabled |

---

## 2. Five Lightweight Reproducible Environments (Section 20)

1. **Environment A (`sequential_continual`):** 4-phase class- and domain-incremental classification/regression stream derived from `sklearn` `8×8` optical digits and structured feature transformations (disjoint train / intervention-validation / sealed test splits per seed). Tests catastrophic forgetting, constrained replay under float caps, and capacity saturation.
2. **Environment B (`changing_navigation`):** Embodied 2D continuous/grid foraging arena with mid-lifetime reward-beacon relocation and hazard mirroring (EnvirGen/ONEIRIS-compatible). Tests `NEXUS-ONEIRIS` latent multi-step prediction vs reactive control and policy recovery.
3. **Environment C (`neural_damage`):** Controlled acute lesions applied mid-task: (i) random synapse ablation (`40%`), (ii) region silencing, (iii) 2-specialist posterior corruption (`damage_two`), and (iv) unanimous 3-specialist fabricated consensus (`common_mode_failure`), accounting explicitly for donor pretraining steps.
4. **Environment D (`compositional_specialists`):** Multi-operation modular arithmetic & visual-feature composition tasks where previously learned parity/magnitude/spatial specialists must be routed and composed in unseen combinations without privileged domain markers.
5. **Environment E (`unknown_neural_dynamics`):** Held-out synthetic neural circuits across 5 dynamical classes (`linear_damped`, `nonlinear_smooth`, `oscillatory`, `plastic_hebbian`, `spiking_discontinuous`) with unseen topologies and structural perturbations. Evaluates `NEXUS-RECURSION` exact vs linear/AR(2) vs learned nonlinear surrogate rollouts and validation gating.

---

## 3. Four-Way Partitioning & Evidence Leakage Prevention (Section 22)

1. **Historical Evidence Group Splits:** Every upstream record ingested from `nexus.db` and Campaign II–V reports is assigned lineage keys `(project_id, architecture_family, task_family, campaign_id, checkpoint_lineage)`.
   - Duplicate/smoke/non-independent runs (e.g., `morpheus` deterministic reruns, Campaign II 61 placeholder records) are removed prior to splitting.
   - Predictors are evaluated under **Leave-One-Project-Out (LOPO)**, **Leave-One-Architecture-Family-Out (LOAFO)**, **Leave-One-Task-Family-Out (LOTFO)**, and **Chronological (`Campaign II+III` $\to$ `Campaign IV+V`)** splits.
   - During `SONAPSE-NEXUS` benchmark execution (Arms D & E), any records originating from `sonapse_nexus` itself are strictly excluded from historical training (`leave-platform-out`).
2. **Data Split Isolation Within Runs:**
   - `train_split` (`50%`): Online agent learning & replay storage.
   - `intervention_val_split` (`25%`): Used exclusively by `NEXUS-DIAGNOSTICS` and `NEXUS-VALIDATOR` to accept/rollback transactions and calibrate gates.
   - `sealed_test_split` (`25%`): Accessed ONLY by `NEXUS-BENCHMARK` for passive scientific logging—never visible to the agent, memory buffer, governor, or validator.
3. **SUPERMIX Frozen Level A–E Seal:** Guarded by `SealedEvaluationGuard` verifying `FREEZE.json` SHA-256 digests (`d6a39c4e...`).

---

## 4. Statistical Analysis Protocol (Section 24)

- **Seed Panels:** Disjoint preregistered seed panel (`seeds = [101, 202, 303, 404, 505, 606, 707, 808]` for primary 8-seed confirmations; `5`–`8` seeds for secondary ablations; `3` seeds for rapid smoke verification).
- **Paired Estimators:** Mean paired difference $\bar{\Delta}$, sample SD of differences, Hedges' $g_z$ (paired small-sample corrected effect size), 10,000-resample paired percentile bootstrap 95% CI, exact $2^n$ sign-flip permutation $p$-value, and Wilcoxon signed-rank $p$-value.
- **Multiplicity Control:** Holm-Bonferroni step-down adjustment across predeclared primary family contrasts at $\alpha = 0.05$.

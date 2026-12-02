# SONAPSE-NEXUS: Evidence-Guided Neural Self-Reconstruction Through Continual Learning, Predictive Internal Simulation and Structural Adaptation

**Status:** Internal Pre-Print / Working Research Manuscript Draft (Not Peer-Reviewed; External Level-7 Validation Pending)  
**Author:** SONAPSE-NEXUS Research Programme (`kai9987kai`)  
**Date:** December 2, 2026  

---

## Abstract

Adaptive neural architectures capable of modifying their own topology, plasticity rules, and specialist pathways face a severe cold-start and search-space hazard: most structurally valid self-modifications either fail to improve performance or actively degrade previously acquired capabilities. We introduce **SONAPSE-NEXUS**, a modular, reversible adaptive neuroarchitecture that consumes accumulated empirical findings—including replicated negative results—from the upstream SONAPSE and SUPERMIX research programmes (`61` verbatim contrasts extracted read-only across Campaigns II–V and `2,179` logged runs) to govern transactional self-reconstruction on a CPU-constrained Surface Pro substrate. Across an 8-seed preregistered lifecycle benchmark combining sequential domain shifts with acute common-mode neural damage, an evidence-guided transactional governor (**Arm D**, final composite sealed accuracy `0.3546 ± 0.0942`) significantly outperforms a fixed recurrent connectome (**Arm A**, `0.2127 ± 0.0870`, Holm-adjusted $p = 0.0313$), random compatible interventions (**Arm B**, `0.2040 ± 0.0898`, Holm $p = 0.0313$), textbook heuristic rules (**Arm C**, `0.2051 ± 0.0900`, Holm $p = 0.0234$), and tabula-rasa online bandit adaptation (**Arm G**, `0.1144 ± 0.0251`, $p = 0.0078$). At the same time, rigorous negative and baseline controls reveal sharp boundaries: (1) continuous reservoir replay active from step 1 (**Arm H**, `0.3410 ± 0.0709`) matches **Arm D** on overall mean accuracy (`p = 0.672`), outperforming **Arm D** on old-task retention (`0.4519` vs `0.3673`) while trailing on post-damage recovery (`0.2906` vs `0.4008`); (2) permuting historical evidence (**Arm F**, `0.2926 ± 0.1647`) yields a non-significant `-6.20 pp` drop ($p = 0.281$) because transactional holdout rollback absorbs most destructive proposals; (3) adding internal neural simulation (**Arm E**, `0.3409`) leaves terminal accuracy unchanged ($p = 0.609$) while reducing wasted candidate adaptation steps by **63.4%** (`18.5` vs `50.5` steps, $p = 0.0156$); and (4) historical outcome predictors transfer chronologically (`Spearman \rho = +0.458`) within shared mechanism lineages while failing or abstaining across disjoint architecture (`\rho = -0.410`) and task families (`100%` OOD abstention).

---

## 1. Introduction

Conventional neural networks fix their computational graph prior to deployment, leaving them vulnerable to catastrophic forgetting under non-stationary task streams and catastrophic collapse under correlated module corruption. Conversely, unrestricted self-modifying or evolutionary architectures suffer high rates of destructive mutations and prohibitive adaptation compute costs. Over four longitudinal campaigns (`Campaigns II–V`), the SONAPSE and SUPERMIX programmes evaluated dozens of biologically inspired and specialist mechanisms, discovering that intuitive extensions—including dual-soma multi-compartment neurons, marker-free learned Mixture-of-Experts (MoE) routers, uncalibrated weight grafting, high-strength quadratic EWC anchoring, and confidence-only specialist recomputation—consistently failed or underperformed simpler baselines under matched budgets, whereas bounded experience replay, low-fraction importance subgraph locking, and disagreement-triggered specialist fallback (`Supermix-Tether` / `TETHER-II`) succeeded within sharply defined operating regimes.

SONAPSE-NEXUS tests a falsifiable meta-architectural hypothesis: *can an artificial connectome exploit structured empirical records of prior successes and failures to select, validate, and commit reversible modifications to its own architecture more effectively than fixed, random, heuristic, or online-only controllers?*

---

## 2. Related Work

SONAPSE-NEXUS synthesizes four lines of prior literature:
- **Continual Learning:** Parameter regularization (EWC, Kirkpatrick et al., 2017; SI, Zenke et al., 2017) and experience replay (Chaudhry et al., 2019; Dark Experience Replay, Buzzega et al., 2020), extending storage-matched replay buffers with explicit encoder-version invalidation across topology mutations.
- **Structural Plasticity & Model Stitching:** Progressive Networks (Rusu et al., 2016), Net2Net function-preserving transformations (Chen et al., 2016), Network Morphism (Wei et al., 2016), and learned stitching interfaces (Lenc & Vedaldi, 2015; Bansal et al., 2021).
- **World Models & Dynamical Surrogates:** Latent imagination (Ha & Schmidhuber, 2018; Hafner et al., 2020), horizon truncation under epistemic uncertainty (Janner et al., 2019), reservoir computing (Jaeger, 2001), and neural operators (Lu et al., 2021; Li et al., 2021).
- **Bandit & Predictor-Guided Search:** Contextual bandits (Li et al., 2010) and NAS performance predictors (White et al., 2021). Unlike single-space NAS surrogates, SONAPSE-NEXUS queries cross-study empirical records with explicit out-of-distribution (OOD) abstention and copy-on-write transactional rollback.

---

## 3. Research Hypotheses

Six hypotheses were preregistered prior to benchmark execution (`docs/research/HYPOTHESIS_REGISTER.md`):
- **H1 (Primary):** Historical evidence-guided selection (**Arm D**) outperforms Fixed (**Arm A**), Random (**Arm B**), and Manual Heuristic (**Arm C**) controllers on `final_composite_accuracy` (Holm-Bonferroni corrected at $\alpha = 0.05$).
- **H2 (Evidence Attribution):** **Arm D** outperforms within-unit permuted historical evidence (**Arm F**).
- **H3 (Cold-Start Savings):** **Arm D** outperforms tabula-rasa online UCB adaptation (**Arm G**).
- **H4 (Grouped Evidence Transfer):** Historical predictors generalise across grouped LOPO, LOAFO, LOTFO, and chronological splits without lineage leakage.
- **H5 (Common-Mode Resilience):** Disagreement-gated specialist fallback recovers common-mode accuracy where confidence-only recomputation and uncalibrated grafting fail.
- **H6 (Internal Simulation):** Dynamics-gated internal simulation (**Arm E**) reduces candidate rejection waste vs **Arm D** while preventing spiking/discontinuous surrogate divergence.

---

## 4. Architecture

SONAPSE-NEXUS comprises modular subsystems operating around `NEXUS-CORE` (`AdaptiveConnectome`):

$$h_{t+1} = (1 - \alpha) h_t + \alpha \, \phi\!\left( (M_t \odot W_t) h_t + U_t x_t + b_t \right)$$

with serialisable neuron/region UUIDs, synapse importance accumulators, hard lock masks $L_t$, and optional `GraftedPathway` specialists equipped with TETHER-II linear input-anchor disagreement checks. `NEXUS-DIAGNOSTICS` combines validation retention/accuracy tracking, spectral radius $\rho(M \odot W)$, SVD effective rank, cross-channel disagreement, and counterfactual causal region ablations. `NEXUS-GOVERNOR` ranks allowlisted interventions under:

$$U(a \mid s) = w_P \widehat{\Delta P}(a \mid s) + w_M \widehat{\Delta M}(a \mid s) + w_R \widehat{\Delta R}(a \mid s) - w_C \widehat{C}(a) - w_U \sigma(a \mid s)$$

with mandatory `no_op` abstention when healthy or OOD (`ood_score > 0.62`). Every chosen mutation executes inside `NEXUS-TRANSACTIONS`, which snapshots connectome topology, weights, optimiser state, `NEXUS-MEMORY` (`ConstrainedReplayMemory` with `encoder_version_hash` tracking), and RNG states, committing only if `NEXUS-VALIDATOR` confirms net improvement on an isolated `intervention_val_split`.

---

## 5. Historical Evidence & Experimental Methodology

`UpstreamNexusAdapter` opens `nexus.db` strictly read-only (`mode=ro`) and ingests `61` verbatim records (`56` capability records, `5` infrastructure/instability records) from Campaigns II–V without fabricating missing fields (`adaptation_cost = null`) or merging incompatible units (`accuracy`, `mse`, `rmse`, `retention_score`). Data within every benchmark run is split `50%` `train`, `25%` `intervention_val`, and `25%` `sealed_test` (with SUPERMIX Frozen Levels A–E guarded by `SealedEvaluationGuard` SHA-256 checks). Paired comparisons across `n = 8` disjoint seeds (`101..808`) use 10,000-resample paired percentile bootstrap 95% CIs, exact $2^8$ sign-flip permutation tests, Wilcoxon signed-rank tests, and Hedges' $g_z$.

---

## 6. Results & Ablations

### 6.1 Eight-Arm Lifecycle Benchmark (`n = 8` Seeds)

- **Confirmation of H1 & H3:** **Arm D** (`0.3546 ± 0.0942`) beat **Arm C** (`0.2051`, $\bar{\Delta} = +0.1495$, Holm $p = 0.0234$, `8/8`), **Arm A** (`0.2127`, $\bar{\Delta} = +0.1419$, Holm $p = 0.0313$, `7/8`), **Arm B** (`0.2040`, $\bar{\Delta} = +0.1507$, Holm $p = 0.0313$, `7/8`), and **Arm G** (`0.1144`, $\bar{\Delta} = +0.2403$, $p = 0.0078$, `8/8`).
- **Baseline Parity & Trade-Off Against Continuous Replay (`Arm H`):** **Arm H** (`0.3410 ± 0.0709`) statistically tied **Arm D** overall ($\bar{\Delta} = +0.0136$, $p = 0.672$), achieving higher old-task retention (`0.4519` vs `0.3673`) because replay was active from step 1, whereas **Arm D** and **Arm E** achieved superior post-lesion Task 2 accuracy (`0.4008` and `0.4695` vs `0.2906`).
- **Shuffled Control (`Arm F`, H2 Inconclusive at `n = 8`):** **Arm F** scored `0.2926 ± 0.1647` ($\bar{\Delta}_{D-F} = +0.0620$, 95% CI `[−0.0367, +0.1583]`, $p = 0.281$), showing that transactional validation absorbs most bad proposals while authentic evidence halves seed-to-seed variance.
- **Internal Simulation (`Arm E`, H6):** **Arm E** (`0.3409`) matched **Arm D** in accuracy ($p = 0.609$) while slashing wasted adaptation steps from `50.50` to `18.50` (`−63.4%`, $p = 0.0156$).

### 6.2 Subsystem & Transfer Studies (`n = 8` Seeds Each)

- **Grouped Evidence Transfer (H4):** Chronological transfer (`C-II/III` $\to$ `C-IV/V`) achieved Spearman $\rho = +0.458$ (`p = 0.0648`, `76.5%` sign accuracy vs `−0.311` shuffled) and `LOPO` achieved $\rho = +0.277$ (`75.0%` sign accuracy, `p = 0.298`), whereas `LOAFO` ($\rho = −0.410$) and `LOTFO` (`56/56` OOD abstention) failed to extrapolate across disjoint architectures or unseen task families.
- **Storage-Matched Continual Learning (`512` floats):** `reservoir` (`0.3186`) and `uniform` (`0.2793`) outperformed `none` (`0.1207`, $p = 0.0078$), while loss-`prioritised` eviction collapsed (`0.1257`, $p = 0.0156$ vs `uniform`) by evicting low-loss mastered classes.
- **Common-Mode Failure & Grafting (H5):** Disagreement-gated `verified_tether_fallback_graft` recovered accuracy from `0.1008` to `0.7394` (`R = 0.7929`, $p = 0.0078$ vs `0.1008` `confidence_recompute` and `0.1006` `uncalibrated_graft`), while trailing `16`-step clean-label scratch retraining (`0.8317`, $p = 0.0391$) due to residual `0.5` blending with the corrupted core head.
- **Function-Preserving Neurogenesis:** Zero outgoing projection weights eliminated birth disruption (`0.0000` vs `0.0356` random init), beat `small_fixed_12` by `+0.0861` ($p = 0.0078$), and showed a marginal `+0.0396` trend over `param_matched_fixed_28` ($p = 0.0703$).
- **Dynamics & World-Model Gating:** Validation gating eliminated nonlinear surrogate saturation on spiking `LIF` (`0.5986` vs `4.8581` RMSE), and epistemic uncertainty gating rescued `ONEIRIS` 3-step planning under arena shift (`−1.201` vs `−5.548` ungated, $p = 0.0078$), tying reactive control (`−0.993`, $p = 0.281$).

---

## 7. Resource Limitations & Reproducibility

All 6 benchmark studies (`8` seeds each) completed sequentially in `705.66 s` on 2 Snapdragon X Plus CPU threads (`457.01 MiB` peak RSS, `18.671 GiB` minimum free disk above the `15.0 GiB` safety floor, `0` sealed evaluation accesses). Full source code, 14 automated tests, and SHA-256-verified JSON records are provided in the repository.

---

## 8. Discussion & Future Work

In terms of the Section 25 progression criteria, SONAPSE-NEXUS establishes **Level 1 (Functional Reversible Architecture)**, **Level 2 (Mechanism-Level Improvement)**, and partial **Level 4 (Integrated Adaptation Advantage over Fixed, Random, Manual, and Online-Only Controllers)** on small-scale CPU benchmarks, while explicitly falling short of **Level 3** universal cross-architecture/cross-task transfer (`LOAFO`/`LOTFO`) and **Level 6/7** broad multi-domain generalisation. Combining baseline `reservoir` replay from step 1 (`Arm H`) with evidence-guided structural/grafting repair (`Arm D/E` with full damaged-head inhibition) and ingesting the queued Campaign V multi-seed panels represent the immediate next experimental steps.

---

## References

- Bansal, Y., Nakkiran, P., & Barak, B. (2021). Revisiting model stitching to compare neural representations. *NeurIPS*.
- Buzzega, P., Boschini, M., Porrello, A., Abati, D., & Calderara, S. (2020). Dark experience for general continual learning. *NeurIPS*.
- Chaudhry, A., Rohrbach, M., Elhoseiny, M., Ajanthan, T., Dokania, P. K., Torr, P. H., & Ranzato, M. (2019). On tiny episodic memories in continual learning. *arXiv:1902.10486*.
- Chen, T., Goodfellow, I., & Shlens, J. (2016). Net2Net: Accelerating learning via knowledge transfer. *ICLR*.
- Dietterich, T. G. (2000). Ensemble methods in machine learning. *Multiple Classifier Systems*.
- Farquhar, S., & Gal, Y. (2018). Towards robust evaluations of continual learning. *arXiv:1805.09733*.
- Ha, D., & Schmidhuber, J. (2018). World models. *NeurIPS*.
- Hafner, D., Lillicrap, T., Ba, J., & Norouzi, M. (2020). Dream to control: Learning behaviors by latent imagination. *ICLR*.
- Jaeger, H. (2001). The "echo state" approach to analysing and training recurrent neural networks. *GMD Report 148*.
- Janner, M., Fu, J., Zhang, M., & Levine, S. (2019). When to trust your model: Model-based policy optimization. *NeurIPS*.
- Kirkpatrick, J., Pascanu, R., Rabinowitz, N., Veness, J., Desjardins, G., Rusu, A. A., ... & Hadsell, R. (2017). Overcoming catastrophic forgetting in neural networks. *PNAS*, 114(13), 3521–3526.
- Lenc, K., & Vedaldi, A. (2015). Understanding image representations by measuring their equivariance and equivalence. *CVPR*.
- Li, L., Chu, W., Langford, J., & Schapire, R. E. (2010). A contextual-bandit approach to personalized news article recommendation. *WWW*.
- Li, Z., Kovachki, N., Azizzadenesheli, K., Liu, B., Bhattacharya, K., Stuart, A., & Anandkumar, A. (2021). Fourier neural operator for parametric partial differential equations. *ICLR*.
- Lu, L., Jin, P., Pang, G., Zhang, Z., & Karniadakis, G. E. (2021). Learning nonlinear operators via DeepONet. *Nature Machine Intelligence*, 3(3), 218–229.
- Mordvintsev, A., Randazzo, E., Niklasson, E., & Levin, M. (2020). Growing neural cellular automata. *Distill*.
- Rusu, A. A., Rabinowitz, N. C., Desjardins, G., Soyer, H., Kirkpatrick, J., Kavukcuoglu, K., ... & Hadsell, R. (2016). Progressive neural networks. *arXiv:1606.04671*.
- van de Ven, G. M., & Tolias, A. S. (2019). Three scenarios for continual learning. *arXiv:1904.07734*.
- Wei, T., Wang, C., Rui, Y., & Chen, C. W. (2016). Network morphism. *ICML*.
- White, C., Zela, A., Ru, R., Liu, Y., & Hutter, F. (2021). How powerful are performance predictors in neural architecture search? *NeurIPS*.
- Zenke, F., Poole, B., & Ganguli, S. (2017). Continual learning through synaptic intelligence. *ICML*.

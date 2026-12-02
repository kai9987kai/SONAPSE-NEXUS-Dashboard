# SONAPSE-NEXUS — Scientific Literature Positioning & Novelty Assessment

**Date:** 2026-12-02  

---

## 1. Grounding in Primary Scientific Literature

`SONAPSE-NEXUS` builds upon established research threads across continual learning, structural plasticity, world models, dynamical surrogates, and decision theory, without claiming that assembling known modules is inherently novel:

1. **Continual Learning & Experience Replay:**
   - Synaptic regularization methods such as Elastic Weight Consolidation (EWC; Kirkpatrick et al., *PNAS* 2017) and Synaptic Intelligence (Zenke et al., *ICML* 2017) penalize parameter drift weighted by Fisher or path-integral importance. Consistent with broader continual-learning benchmarks (Farquhar & Gal, 2018; van de Ven & Tolias, 2019), upstream NEXUS Campaign IV demonstrated that replay buffers—and logit/compressed replay inspired by Reservoir Experience Replay (Chaudhry et al., 2019) and Dark Experience Replay (Buzzega et al., *NeurIPS* 2020)—strictly Pareto-dominate quadratic EWC penalties on class-incremental splits under tight memory caps.
2. **Function-Preserving Structural Plasticity & Modular Networks:**
   - Progressive Neural Networks (Rusu et al., 2016) freeze prior columns and allocate lateral adapters per task, trading forgetting for linear parameter growth. Net2Net (Chen, Goodfellow & Shlens, *ICLR* 2016) and Network Morphism (Wei et al., *ICML* 2016) formalize function-preserving width/depth transformations. `NEXUS-GENESIS` adapts zero-outgoing-projection neuron/synapse birth to leaky recurrent connectomes inside reversible validation transactions.
3. **Self-Healing Systems, Grafting, and Ensemble Reliability:**
   - Neural Cellular Automata (Mordvintsev et al., *Distill* 2020) demonstrate local regenerative dynamics on fixed targets, while model stitching/grafting (Lenc & Vedaldi, 2015; Bansal et al., *NeurIPS* 2021) establishes that compatible representations require learned affine stitching interfaces—directly echoing upstream `ODDITY-LAB`'s `-27.5 pp` failure when grafting without calibration. `Supermix-Tether` and `TETHER-II` address correlated and common-mode specialist corruption where standard ensembles fail (Dietterich, 2000).
4. **Latent World Models & Learned Dynamical Surrogates:**
   - Action-conditioned latent imagination follows world-model architectures (Ha & Schmidhuber, *NeurIPS* 2018; Hafner et al., *ICLR* 2020 *Dreamer*), while explicit rollout-horizon truncation under epistemic model error aligns with Model-Based Policy Optimization (Janner et al., *NeurIPS* 2019 *MBPO*)—explaining why ungated multi-step rollouts hurt control in Campaign V's `ONEIRIS` pilot.
   - Internal dynamical approximation in `NEXUS-RECURSION` connects Echo State / Reservoir Computing (Jaeger, 2001) and neural operator / reduced-order surrogates (Lu et al., *Nature Machine Intelligence* 2021; Li et al., *ICLR* 2021) with explicit dynamical-regime validation gates where discontinuous/spiking hybrid flows violate smooth operator assumptions.
5. **Performance Prediction & Bandit Meta-Selection:**
   - Architecture performance predictors in NAS (White et al., 2021) typically interpolate within a single fixed DAG search space on one static dataset, whereas contextual bandits (Li et al., *WWW* 2010) learn online from scratch at cold-start cost.

---

## 2. Precise Scientific Contribution of SONAPSE-NEXUS

`SONAPSE-NEXUS` does **not** claim a new universal learning rule, consciousness, or biological equivalence. Its specific, falsifiable empirical contribution is:

> **Testing whether a heterogeneous archive of real prior positive and negative neural experiments—partitioned without project/lineage leakage—can serve as an effective prior for a transactional self-reconstruction governor (`NEXUS-GOVERNOR`), reducing cold-start adaptation failures and preventing empirically refuted interventions (such as uncalibrated grafting, overconfident common-mode gating, dual-soma bloat, and high-$\lambda$ EWC) under strict CPU and memory budgets.**

Where historical evidence fails to transfer across unseen task families (`LOTFO` OOD abstention) or where internal dynamical simulation adds overhead without accuracy gain over direct transactional validation (`Arm E` vs `Arm D`), `SONAPSE-NEXUS` measures and reports those exact boundaries transparently.

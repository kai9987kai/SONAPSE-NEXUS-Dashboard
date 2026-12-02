# SONAPSE-NEXUS: Evidence-Guided Neural Self-Reconstruction Through Continual Learning, Predictive Internal Simulation and Structural Adaptation

**Status:** Internal Working Research Manuscript Draft (Not Peer-Reviewed; External Level-7 Validation Pending)  
**Author:** SONAPSE-NEXUS Research Programme (`kai9987kai`)  
**Date:** December 2, 2026  

---

## Abstract

Self-modifying neural architectures face a fundamental cold-start and search-space dilemma: most structurally valid runtime interventions either waste adaptation compute or degrade previously learned capabilities. We present **SONAPSE-NEXUS**, a modular, reversible neuroarchitecture that queries structured empirical records—including replicated negative findings—from the upstream SONAPSE and SUPERMIX research programmes (`70` verbatim contrasts extracted read-only across `9` project groups and `2,201` logged runs, including completed `8`-seed `TETHER-II`, `9`-seed `Constrained-Replay`, and `20`-seed `RECURSION` panels) to govern transactional self-reconstruction on a CPU-constrained Surface Pro substrate. Following an initial `8`-seed exploratory lifecycle study (`seeds 101–808`) that exposed delayed replay onset and residual corrupted-head bias during `0.5` additive grafting, we executed two **`24`-seed paired confirmatory campaigns**: (1) on sequential 10-class optical-digit shifts + acute common-mode lesions (`seeds 1001–1024`), the hybrid evidence-guided governor (**Arm I**, `0.4019 ± 0.0792`) outperformed **all seven** comparison baselines after Holm-Bonferroni correction ($\alpha = 0.05$), including fixed networks (**Arm A**, `0.2295`, Holm $p = 0.00014$), online UCB bandits (**Arm G_hyb**, `0.1135`, Holm $p = 0.00014$), manual heuristics (**Arm C_hyb**, `0.3128`, Holm $p = 0.00110$), continuous step-0 reservoir replay alone (**Arm H**, `0.3409`, Holm $p = 0.01008$), random mutations (**Arm B_hyb**, `0.3178`, Holm $p = 0.01938$, `−81.0%` wasted steps), and **within-unit permuted historical evidence** (**Arm F_hyb**, `0.3561`, Holm $p = 0.01938$); and (2) on partial-observability 2D obstacle-detour sensorimotor control (`D_in = 16` noisy lidar/beacon rays, `60.8%` linear ceiling, `seeds 2001–2024`), **Arm I** (`0.3441`) beat **Arm A** (`0.2340`, Holm $p = 0.00012$, `2.6×` closed-loop success) and **Arm G_hyb** (`0.2676`, Holm $p = 0.00020$, `6.4×` closed-loop success) and cut wasted adaptation steps by `85.0%–85.8%` vs manual/random baselines, while revealing a clear **domain boundary** against continuous reservoir replay (**Arm H**, `0.3672`, `-2.31 pp`, Holm $p = 0.0622$, `14/24` ties) and **Arm F_hyb** (`0.3506`, $p = 0.58$) when `GraftedPathway` relies on a `60.8%` linear fallback anchor calibrated only on Task 2. A companion **`24`-seed auxiliary-channel fidelity sweep (`90% → 35%`)** explains this boundary quantitatively: nonlinear auxiliary verifiers (`>= 68.2%` accuracy) restore **`91.7%–94.8%` common-mode sensorimotor recovery** with **`0.0%` (`0/24`) false-positive inhibition**, whereas unweighted disagreement (`> 0.45`) begins misfiring at `59.8%` (`16.7%` false positives) and breaks down at `52.1%` (`66.7%` false positives)—a cliff shifted down to `52.1%` (`4.2%` false positives) by confidence-weighted gating (`conf > 0.72`).

---

## 1. Introduction

Artificial neural networks typically freeze their computational topology prior to deployment, rendering them brittle to sequential distribution shifts and acute correlated module failures. Yet unconstrained structural adaptation frequently underperforms simple fixed baselines: across Campaigns II–V of the SONAPSE and SUPERMIX programmes, numerous plausible mechanisms—dual-soma compartments (`−2.1` to `−3.2` pts over 20 seeds), marker-free learned MoE gates (`−3.28` pp over 12 seeds), fly-connectome CNS gates (`209/210` inert replies), uncalibrated weight grafts (`−27.5` pp), high-$\lambda$ EWC anchoring, and confidence-gated specialist recomputation (`1.0%` common-mode accuracy)—failed controlled replication, whereas bounded experience replay, low-fraction importance subgraph locking, and disagreement-triggered fallback (`Supermix-Tether` / `TETHER-II`) succeeded reliably.

SONAPSE-NEXUS investigates whether an adaptive connectome can consume this heterogeneous archive of positive and negative findings as a decision-theoretic prior to govern reversible self-modifications more effectively than fixed, random, manual, online-only, or misattributed-evidence policies.

---

## 2. Related Work

SONAPSE-NEXUS connects continual learning via parameter regularization (Kirkpatrick et al., 2017; Zenke et al., 2017) and tiny episodic/logit replay (Chaudhry et al., 2019; Buzzega et al., 2020), function-preserving network morphisms (Chen et al., 2016; Wei et al., 2016; Rusu et al., 2016), calibrated model stitching and ensemble diversity (Lenc & Vedaldi, 2015; Bansal et al., 2021; Dietterich, 2000), uncertainty-gated latent world models (Ha & Schmidhuber, 2018; Janner et al., 2019; Hafner et al., 2020), dynamical surrogates (Jaeger, 2001; Lu et al., 2021; Li et al., 2021), and contextual bandits / NAS predictors (Li et al., 2010; White et al., 2021). Rather than proposing a new local synaptic update rule, SONAPSE-NEXUS evaluates cross-campaign empirical evidence retrieval coupled with copy-on-write transactional validation.

---

## 3. Architecture & Transactional Governance

`NEXUS-CORE` (`AdaptiveConnectome`) evolves leaky regional recurrent states:

$$h_{t+1} = (1 - \alpha) h_t + \alpha \, \phi\!\left( (M_t \odot W_t) h_t + U_t x_t + b_t \right), \qquad \hat{y}_t = g_{\text{core}} (V_t h_T + c_t) + \sum_{k \in \mathcal{G}_t} \sigma(\beta_k) s_k(x_t)$$

where $M_t \in \{0,1\}^{N \times N}$ is the structural synapse mask, $g_{\text{core}} \in \{0, 0.5, 1\}$ (`core_readout_gate`) gates the primary readout head, and $s_k(x_t)$ are attached `GraftedPathway` modules incorporating an independent linear input anchor for TETHER-II disagreement fallback ($\tau_{\text{fb}} = 0.60$). When empirical disagreement between the core readout and calibrated input anchor exceeds `0.45`, `NEXUS-GRAFT` sets $g_{\text{core}} = 0$ to silence corrupted/fabricated core logits while preserving recurrent latent weights $W_t, U_t$.

`NEXUS-EVIDENCE` ingests `70` verbatim upstream records (`mode=ro`, `65` capability-bearing contrasts across `accuracy`, `mse`, `rmse`, `retention_score`, and `ecological_foraging`), strictly isolating incompatible metric units, shrinking predictions by context similarity `max_sim`, and abstaining (`ood_score > 0.42`) when no matching failure-mode evidence exists. `NEXUS-GOVERNOR` ranks allowlisted compatible interventions under:

$$U(a \mid s) = w_P \widehat{\Delta P}(a \mid s) + w_M \widehat{\Delta M}(a \mid s) + w_R \widehat{\Delta R}(a \mid s) - w_C \widehat{C}(a) - w_U \sigma(a \mid s)$$

Every non-trivial proposal executes inside `NEXUS-TRANSACTIONS`, committing only if `NEXUS-VALIDATOR` verifies net composite improvement on a strictly disjoint `intervention_val_split`, and otherwise rolling back topology, weights, optimiser state, and `NEXUS-MEMORY` (`ConstrainedReplayMemory` with `encoder_version_hash` protection) bit-for-bit.

---

## 4. Iterative Experimental Progression & Results

### 4.1 Phase-1 Exploratory 8-Seed Lifecycle Study (`seeds 101–808`)

In our initial `v0.1.0` configuration (starting with `replay="none"` and `g_core = 0.5` additive grafting), `Arm D` (`0.3546 ± 0.0942`) beat `Arm A` (`0.2127`, Holm $p = 0.0313$), `Arm B` (`0.2040`, Holm $p = 0.0313$), `Arm C` (`0.2051`, Holm $p = 0.0234$), and `Arm G` (`0.1144`, $p = 0.0078$), while `Arm E` (`NEXUS-RECURSION` simulation) reduced wasted candidate adaptation steps by `63.4%` (`18.5` vs `50.5`, $p = 0.0156$). However, two clear weaknesses emerged:
1. Continuous step-0 `reservoir` replay (**Arm H**, `0.3410`) tied `Arm D` overall ($p = 0.672$), beating `Arm D` on old-task retention (`0.4519` vs `0.3673`) while losing on post-damage Task-2 recovery (`0.2906` vs `0.4008`).
2. `Arm D` vs `Arm F` (`shuffled_evidence`, `0.2926`) was positive (`+6.20 pp`) but statistically underpowered at `n = 8` ($p = 0.281$).

### 4.2 Phase-2 Confirmatory 24-Seed Hybrid Study (`seeds 1001–1024`)

Combining continuous step-0 `reservoir` replay (`1,280` floats) with disagreement-confirmed damaged-head inhibition ($g_{\text{core}} = 0$) across all adaptive hybrid arms (`B_hyb, C_hyb, F_hyb, G_hyb, I, J`, ensuring 100% operator parity) on `24` fresh disjoint seeds resolved both Phase-1 bottlenecks:

| Arm (`n = 24` Seeds `1001–1024`) | Composite Sealed Acc | Old-Task Retention | Final Task-2 Acc | Task-2 Recovery $R$ | Contrast `I − Arm` (95% CI) | **Holm-Adjusted $p$** |
|---|---:|---:|---:|---:|---|---:|
| **`I` (`hybrid_evidence_guided`)** | **`0.40185 ± 0.07918`** | **`0.49767`** | **`0.36278`** | **`0.97035`** | Reference | — |
| `F_hyb` (`shuffled_evidence`) | `0.35614 ± 0.07555` | `0.44855` | `0.32046` | `0.70746` | **`+0.04571` (`[+0.0164, +0.0791]`)** | **`0.01938`** (`13W/9T/2L`) |
| `H` (`conventional_cl_baseline`) | `0.34093 ± 0.05659` | `0.45560` | `0.28426` | `0.72928` | **`+0.06093` (`[+0.0280, +0.0948]`)** | **`0.01008`** (`12W/10T/2L`) |
| `D_v1` (`v0.1.0` delayed + additive) | `0.33126 ± 0.10023` | `0.35762` | `0.34750` | `0.68764` | **`+0.07059` (`[+0.0198, +0.1206]`)** | **`0.01938`** (`17W/0T/7L`) |
| `B_hyb` (`random_compatible`) | `0.31784 ± 0.10653` | `0.38082` | `0.32602` | `0.60599` | **`+0.08401` (`[+0.0299, +0.1408]`)** | **`0.01938`** (`19W/0T/5L`) |
| `C_hyb` (`manual_rules`) | `0.31275 ± 0.08096` | `0.43063` | `0.22093` | `1.60816*` | **`+0.08910` (`[+0.0513, +0.1256]`)** | **`0.00110`** (`19W/0T/5L`) |
| `A` (`static` fixed) | `0.22954 ± 0.06978` | `0.20208` | `0.34093` | `0.89677` | **`+0.17231` (`[+0.1319, +0.2127]`)** | **`0.00014`** (`24W/0T/0L`) |
| `G_hyb` (`online_only` UCB) | `0.11352 ± 0.04014` | `0.13113` | `0.11481` | `0.03720` | **`+0.28833` (`[+0.2534, +0.3219]`)** | **`0.00014`** (`24W/0T/0L`) |
| `J` (`hybrid_evid + simulation`) | `0.40185 ± 0.07918` | `0.49767` | `0.36278` | `0.97035` | `0.00000` (`24` exact ties) | `1.00000` (Redundant w/ strict OOD) |

### 4.3 Subsystem, Grafting, and Transfer Findings

1. **Damaged-Head Inhibition (`n = 24` Seeds):** On acute Task-0 common-mode failure (`0.9020 → 0.1002`), silencing `core_readout_gate` upon confirmed disagreement raised recovery from `0.7263` (`additive 0.5`) to **`0.9144 ± 0.0142` (`R = 1.0158`, `+18.81 pp`, $p = 1.8 \times 10^{-5}$, `24/24` wins)**, surpassing `16`-step scratch retraining (`0.8342`, `+8.02 pp`, `24/24` wins, $p = 1.8 \times 10^{-5}$) while spending `51` total steps (`16` online + `35` explicitly accounted donor steps).
2. **Constrained Replay (`512` floats, `n = 8`):** `reservoir` (`0.3186`) and `uniform` (`0.2793`) outperformed `none` (`0.1207`, $p = 0.0078$), whereas loss-`prioritised` eviction failed (`0.1257`, $p = 0.0156$ vs `uniform`) by evicting low-loss mastered classes.
3. **Function-Preserving Neurogenesis (`n = 8`):** Zero outgoing projection weights achieved `0.0000` birth shock (vs `0.0356` random init), beat `small_fixed_12` by `+0.0861` ($p = 0.0078$), and showed a `+0.0396` trend over `param_matched_fixed_28` ($p = 0.0703$).
4. **Dynamics & World-Model Gating (`n = 8`):** Validation gating prevented nonlinear surrogate saturation on spiking `LIF` (`0.5986` vs `4.8581` RMSE), and epistemic uncertainty gating rescued `ONEIRIS` 3-step planning under arena shift (`−1.201` vs `−5.548` ungated, $p = 0.0078$), matching reactive control (`−0.993`, $p = 0.281$).
5. **Grouped Evidence Transfer (`70` Records):** Authentic evidence reduced point RMSE by `26.8%` vs shuffled controls (`0.1601` vs `0.2187`, $\rho = +0.1874$ vs `-0.0004`, `72.0%` sign accuracy) in `LOPO` and `LOAFO` (`n = 25`), reached `80.0%` chronological sign accuracy (`n = 20`, RMSE `0.2470 < 0.2747` grand-mean), and abstained `65/65` (`100%`) under `LOTFO`.

### 4.4 Phase-3 Cross-Substrate 2D Sensorimotor Generalisation & Auxiliary-Fidelity Phase Transition (`n = 24` Seeds `2001–2024`)

To test generalisation beyond optical digits (`~95.5%` linear shortcut), we evaluated `Arms A, H, B_hyb, C_hyb, F_hyb, G_hyb, I, J` across `24` fresh seeds on `PartialObsSensorimotorLifecycleEnv` (`D_in = 16` noisy egocentric lidar/beacon rays around lethal circular obstacles, where unassisted `16 → 4` linear probes achieve only **`0.6080 ± 0.0177`** accuracy):
- **Protective Generalisation:** `Arm I` (`0.3441 ± 0.0528` action acc, `0.0448` 3-arena post-lesion closed-loop success) outperformed fixed connectomes (**`Arm A`**, `0.2340`, `+0.1102`, **Holm $p = 0.00012$**; closed-loop `+0.0278`, **Holm $p = 0.0322$**) and tabula-rasa online UCB bandits (**`Arm G_hyb`**, `0.2676`, `+0.0765`, **Holm $p = 0.00020$**; closed-loop `+0.0378`, **Holm $p = 0.00216$**), led manual rules (**`Arm C_hyb`**, `0.3136`, `+0.0305`, raw $p = 0.0257$, Holm $p = 0.0771$), and cut wasted adaptation steps by **`85.0%–85.8%`** vs manual (`62.42`) and random (`65.92`) policies (`9.33` steps).
- **Cross-Substrate Boundary (`I` vs `H` and `F_hyb`):** Unlike 10-class digits, `Arm I` tied `Arm F_hyb` (`0.3506`, `-0.0064`, $p = 0.583$) and showed a non-significant `-2.31 pp` deficit against step-0 `reservoir` replay **`Arm H`** (`0.3672`, raw $p = 0.0156$, **Holm $p = 0.0622$**, `14/24` exact ties), because `GraftedPathway`'s linear `raw_anchor` sits at a `60.8%` ceiling and Task-2-only graft calibration reduced Task-0/1 retention (`0.5686` vs `0.6091` in `Arm H`).
- **Auxiliary-Channel Fidelity Sweep (`90% → 35%`, `n = 24` Seeds):** Equipping Task-0 sensorimotor connectomes (`healthy_pre_acc = 0.6641`, `53.9%` closed-loop success) with calibrated **nonlinear** auxiliary verifiers proved that common-mode recovery generalises cleanly (`R = 91.67%–94.80%`, `37.4%–39.5%` closed-loop success, **`0.0%` false-positive inhibition**) whenever standalone verifier accuracy is **`>= 68.2%`**. Unweighted disagreement (`> 0.45`) begins false-positive head silencing at **`59.8%` (`16.7%`)**, degrades sharply at **`52.1%` (`66.7%` false positives, `-11.62 pp` healthy acc)**, and collapses at **`39.5%` (`100.0%`)**; confidence-weighted gating (`anchor_conf > 0.72`) suppresses false positives to **`0.0%` at `59.8%`** and **`4.2%` (`1/24`) at `52.1%`** (`+6.02 pp` healthy closed-loop success), trading off `62.5%–66.7%` true-positive sensitivity at `68.2%–70.1%` under `sigma = 0.14` sensor noise.

---

## 5. Limitations, Resource Footprint, & Breakthrough Assessment

All three campaigns executed politely on 2 Snapdragon X Plus CPU threads alongside the active upstream NEXUS worker (`705.7 s` Phase-1; `1,210.9 s` Phase-2; `2,743.5 s` Phase-3 across `672` sensorimotor models + `1,056` arena rollouts; `333.0–481.0 MiB` peak RSS; `>= 16.63 GiB` free disk above the `15.0 GiB` floor; `0` sealed SUPERMIX benchmark accesses). Under the Section 25 criteria, SONAPSE-NEXUS achieves **Level 1**, **Level 2**, and **Level 4 on sequential multi-class tasks with high-fidelity (`>= 68%`) verification channels**, **partial Level 3** (`72%–80%` sign accuracy & `-26.8%` RMSE vs shuffled, `LOTFO` abstention), and **conditional Level 5**, while **Level 6** (`Cross-Substrate Generalisation`) is **partially achieved** (protective advantage over fixed/online/manual baselines and `91.7%–94.8%` single-task sensorimotor recovery with nonlinear verifiers, bounded on multi-task 4-action control until `GraftedPathway` incorporates nonlinear anchors and replay-mixed multi-task calibration).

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

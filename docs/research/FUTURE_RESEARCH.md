# SONAPSE-NEXUS — Future Research Directions & Next Scientific Actions

**Date:** 2026-12-02  

---

## 1. Single Highest-Priority Next Experiment

**Cross-Substrate Generalisation on Partial-Observability Continuous Control & Low-Fidelity Auxiliary Channels (Testing Progression Level 5–6):**

With the `24`-seed hybrid ablation (`Arm I`, `hybrid_24seed_ablation_results.json`) having statistically resolved both the continuous-replay retention gap (`I − H`: `+6.09 pp` composite accuracy, Holm $p = 0.0101$; `+4.21 pp` retention, $p = 0.0138$) and the shuffled-evidence causal attribution gap (`I − F_hyb`: `+4.57 pp`, Holm $p = 0.0194$) on transformed `8×8` optical digits, the decisive remaining uncertainty is **domain transfer beyond low-dimensional digit classification**:
1. Evaluate `Arm I` vs `Arm H` and `Arm F_hyb` on a **sequential 2D embodied sensorimotor control suite** (`ChangingNavigationArena` / `ONEIRIS` checkpoints once the `52` remaining upstream worker jobs complete), where observations are continuous egocentric sensor rays and no `95%`-accurate linear pixel shortcut exists.
2. Degrade the TETHER-II auxiliary verification anchor systematically (`90%` $\to$ `70%` $\to$ `50%` standalone accuracy) to identify the exact auxiliary-channel fidelity threshold below which `core_readout_gate` disagreement inhibition (`> 0.45`) produces false-positive head silencing.

---

## 2. Secondary Follow-Ups

1. **Re-Run `nexus-agent build-evidence-index` After Upstream Worker Queue Drains (`52` Jobs Remaining):** `UpstreamNexusAdapter` already dynamically aggregates `data/workspaces/c5_tether2/seed_*.json`, `c5_cl/*.json`, and `c5_genesis/*.json`, automatically promoting `Tier B` pilots to `Tier A` multi-seed posteriors as soon as the worker finishes them.
2. **Test `NEXUS-RECURSION` (`Arm J`) Under High-Cost Candidate Regimes (`10^2–10^3` Adaptation Steps):** In `v0.2`, strict OOD gating (`ood <= 0.42`) reduced `Arm I` wasted steps to `9.0`, leaving zero unstable candidates for `Arm J` to veto (`J ≡ I`). Evaluating `Arm J` when multiple `Tier B` structural expansions compete on unseen dynamical regimes will establish whether learned dynamical surrogates can achieve **Level 5** (`Predictive Self-Reconstruction`).

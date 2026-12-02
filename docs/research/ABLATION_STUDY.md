# SONAPSE-NEXUS — Controlled Architectural & Governor Ablation Study

**Date:** 2026-12-02  
**Source Artifacts:**
- 24-Seed Hybrid Confirmatory Ablation (`seeds 1001..1024`): [`reports/benchmarks/hybrid_24seed_ablation_results.json`](../../reports/benchmarks/hybrid_24seed_ablation_results.json)
- 8-Seed Phase-1 Lifecycle Study (`seeds 101..808`): [`reports/benchmarks/seven_arm_lifecycle_summary.json`](../../reports/benchmarks/seven_arm_lifecycle_summary.json)

---

## 1. 24-Seed Single-Factor Attribution Matrix (`seeds 1001..1024`)

Each paired contrast isolates exactly one architectural or informational factor while holding seed, minibatch order, parameter budget (`32,768`), memory budget (`1,280` floats), and operator parity identical:

| Factor Isolated | Paired Contrast (`n = 24`) | Composite Acc $\bar{\Delta}$ (95% CI) | Raw $p$ / **Holm $p$** | Causal Conclusion |
|---|---|---|---|---|
| **1. Evidence-guided reconstruction on top of continuous replay** | `I − H` (`hybrid_evid − reservoir_cl`) | **`+0.06093`** (`[+0.0280, +0.0948]`) | `0.00252` / **`0.01008`** | Improves *both* old-task retention (`+0.0421`, $p=0.0138$) and post-damage Task-2 accuracy (`+0.0785`, $p=0.0040$). |
| **2. Authentic vs permuted NEXUS empirical evidence (H2)** | `I − F_hyb` (`hybrid_evid − shuffled_evid`) | **`+0.04571`** (`[+0.0164, +0.0791]`) | `0.00650` / **`0.01938`** | Proves statistically (`13W/9T/2L`) that accurate historical mechanism-context attribution adds significant lift beyond transactional validation alone. |
| **3. Step-0 `reservoir` + head inhibition vs `v0.1.0` `Arm D`** | `I − D_v1` (`v0.2 − v0.1.0`) | **`+0.07059`** (`[+0.0198, +0.1206]`) | `0.01586` / **`0.01938`** | Raises old-task retention by **`+14.01 pp`** (`0.3576 → 0.4977`, $p=0.00044$) and overall composite accuracy by `+7.06 pp`. |
| **4. Empirical utility vs uniform random compatible mutations** | `I − B_hyb` (`hybrid_evid − random`) | **`+0.08401`** (`[+0.0299, +0.1408]`) | `0.00646` / **`0.01938`** | Cuts wasted adaptation steps by **`81.0%`** (`9.0` vs `47.33`) and wins `19/24` seeds. |
| **5. Empirical utility vs textbook heuristic rules** | `I − C_hyb` (`hybrid_evid − manual_rules`) | **`+0.08910`** (`[+0.0513, +0.1256]`) | `0.00022` / **`0.00110`** | Avoids EWC plasticity drag and overconfident `confidence_gated_recompute` (`19/24` wins). |
| **6. Historical priors vs tabula-rasa online UCB bandit (H3)** | `I − G_hyb` (`hybrid_evid − online_only`) | **`+0.28833`** (`[+0.2534, +0.3219]`) | `0.00002` / **`0.00014`** | `24/24` wins; cold-start online exploration commits locally attractive single-task mutations that destroy multi-task & damage resilience. |
| **7. Full adaptive system vs fixed connectome** | `I − A` (`hybrid_evid − static`) | **`+0.17231`** (`[+0.1319, +0.2127]`) | `0.00002` / **`0.00014`** | `24/24` wins across domain shifts and common-mode damage. |
| **8. Internal simulation under strict vs loose OOD filtering (H6)** | `J − I` (`v0.2`, `ood <= 0.42`) vs `E − D` (`v0.1.0`, `ood <= 0.62`) | `0.0` wasted steps (`v0.2`) vs **`−32.0` wasted steps** (`v0.1.0`, $p=0.0156$) | `1.0000` (`v0.2`) / **`0.0156`** (`v0.1.0`) | Internal simulation saves `63.4%` wasted adaptation compute when candidate filtering is broad (`v0.1.0`), and becomes redundant (`J ≡ I`) once strict OOD shrinkage (`ood <= 0.42`) already restricts proposals to high-confidence stable actions (`9.0` wasted steps). |

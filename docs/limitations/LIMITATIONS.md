# SONAPSE-NEXUS — Scientific, Architectural, and Resource Limitations

**Date:** 2026-12-02  

---

## 1. Benchmark Task & Scale Scope

1. **Controlled Small-Scale CPU Substrate:** Primary lifecycle, continual learning, grafting, and structural plasticity experiments in `SONAPSE-NEXUS` v0.1.0 execute on transformed `8×8` optical-digit tasks (`sklearn` UCI digits, `D_in = 64`, `10` classes), 2D embodied navigation arenas, and 2-state dynamical systems (`smooth`, `oscillatory`, `plastic`, `discontinuous`, `spiking`) sized for sequential execution on a Snapdragon X Plus Windows Surface Pro (`PyTorch 2.11.0+cpu`, `CUDA: False`). Findings on `10^3`–`3×10^4` parameter recurrent connectomes do **not** establish scaling behaviour on billion-parameter transformers or high-resolution visual control.
2. **Toy Raw-Input Fallback Channel in Common-Mode Studies:** Consistent with the upstream Campaign V `TETHER-II` caveat (`CAMPAIGN_V_SCIENTIFIC_RESULTS.md`), a linear classifier on clean `8×8` pixels already achieves `~0.95` digit accuracy. Consequently, cross-channel disagreement (`tether_ii_cross_channel_fallback`) demonstrates *mechanistic* common-mode detection and recovery when an independent sensory check exists, rather than proving universal common-mode resilience in domains where no low-cost independent channel is available.

---

## 2. Historical Evidence Store Constraints

1. **Pending Upstream Campaign V Multi-Seed Panels:** At the time of ingestion (`2026-12-02`), `TETHER-II` (`7` seeds), `Constrained-Replay CL` (`10` seeds), `RECURSION` (`20` seeds), `Evo-OMEGA` (`16` preregistered seeds), `GenesisEngine` (`6 × 20` generations), and `ONEIRIS` planning horizons (`1/4/8`, `5` seeds) remain queued on the persistent upstream NEXUS worker. Single-seed and 2-seed Campaign V pilots are explicitly flagged as `Tier B` with inflated uncertainty rather than treated as `Tier A` replicated facts.
2. **Heterogeneous Upstream Metric Units:** Upstream experiments span accuracy (`Supermix-Tether`, `STUDY_IIB`, `CAMPAIGN_IV_RESULTS.json`), MSE (`Campaign III M1`), retention scores (`STUDY_IIA`), and rollout RMSE (`SONAPSE-RECURSION`). `NEXUS-EVIDENCE` avoids raw cross-unit averaging and abstains when task-family/unit similarity falls below the out-of-distribution threshold (`ood_score > 0.62`), which restricts coverage when an entirely novel failure class (`leave-one-task-family-out`) is encountered for the first time.
3. **Pretrained Donor Accounting:** Reusing a donor specialist pathway (`NEXUS-GRAFT`) is not cost-free intelligence. `ResourceLedger` explicitly records `pretrained_donor_steps` alongside online `adaptation_steps`, and equal-online-step comparisons vs equal-total-step comparisons must both be inspected when interpreting grafting efficiency.

---

## 3. Dynamical Simulation & Biological Realism Boundaries

1. **Internal Simulation Horizon & Discontinuity Limits:** Both upstream `c5_recursion` and `SONAPSE-NEXUS` Environment E confirm that learned nonlinear recurrent surrogates saturate or diverge on discontinuous/hybrid switching and spiking (`LIF`) dynamics, and offer no advantage over simple linear/AR(2) or persistence baselines on chaotic trajectories. `NEXUS-RECURSION` is therefore valid only as a bounded, validation-gated stability/drift filter, not an exact universal neural emulator.
2. **No Biological Equivalence or AGI Claims:** `NEXUS-CORE` regions, synapse masks, neurogenesis, and grafting are mathematical engineering abstractions. Furthermore, upstream replications (`Two-Soma-Neuron-Lab` 20-seed negative, `CORTEX-ECCNR` 5-replicate null, `Supermix v93` inert fly-connectome CNS gates) actively demonstrate that adding superficial biological realism degrades or fails to improve held-out task performance.

---

## 4. Hardware & Storage Headroom

- All runs operated under tight Surface Pro physical resource bounds (`15.61 GiB` total RAM, `~18.7–21.0 GiB` free disk against a `15.0 GiB` safety floor, `2` CPU threads shared politely alongside the upstream NEXUS research worker). Wall-clock timings reflect contended ARM64 CPU execution and should be interpreted via paired step/interaction counts alongside wall-clock seconds.

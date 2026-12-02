# SONAPSE-NEXUS — Scientific, Architectural, and Resource Limitations

**Date:** 2026-12-02  

---

## 1. Benchmark Task & Scale Scope

1. **Controlled Small-Scale CPU Substrate:** Primary lifecycle, continual learning, grafting, structural plasticity, and sensorimotor experiments in `SONAPSE-NEXUS` execute on transformed `8×8` optical-digit tasks (`D_in = 64`, `10` classes), partial-observability continuous 2D obstacle-detour sensorimotor arenas (`D_in = 16` noisy egocentric lidar/beacon rays, `4` motor actions, `60.8%` linear ceiling), and 2-state dynamical systems (`smooth`, `oscillatory`, `plastic`, `discontinuous`, `spiking`) sized for sequential execution on a Snapdragon X Plus Windows Surface Pro (`PyTorch 2.11.0+cpu`, `CUDA: False`). Findings on `10^3`–`3×10^4` parameter recurrent connectomes do **not** establish scaling behaviour on billion-parameter transformers or high-resolution visual control.
2. **Auxiliary-Channel Fidelity & Task-Specific Graft Calibration Boundary:** Our Phase-3 `24`-seed cross-substrate studies ([`SENSORIMOTOR_AND_FIDELITY_SWEEP_RESULTS.md`](../research/SENSORIMOTOR_AND_FIDELITY_SWEEP_RESULTS.md)) establish two concrete mechanistic boundaries: (a) `core_readout_gate` unweighted disagreement inhibition (`> 0.45`) requires an auxiliary verification channel with standalone accuracy roughly matching primary model fidelity (`>= 68%` for `0%` false-positive silencing on `66.4%` sensorimotor models; confidence weighting `conf > 0.72` extends safe false-positive suppression down to `~52%` but fails at `39.5%`), and (b) when `GraftedPathway` uses only a `60.8%` linear `raw_anchor` and calibrates a single task-agnostic graft head on Task 2 alone, `Arm I` beats fixed (`Arm A`) and online-bandit (`Arm G_hyb`) baselines after Holm correction and cuts wasted steps by `85.8%`, but does **not** beat continuous step-0 `reservoir` replay (`Arm H`: `-2.31 pp`, Holm $p = 0.0622$, `14/24` ties) or `shuffled_evidence` (`Arm F_hyb`: `-0.64 pp`, $p = 0.58$) on 4-action multi-task control.

---

## 2. Historical Evidence Store Constraints

1. **Remaining Upstream Campaign V Worker Queue (`21` Jobs):** During this session, upstream Campaign V completed the full **`8`-seed `TETHER-II` (`c5_tether2`)**, **`9`-seed `Constrained-Replay CL` (`c5_cl`)**, and **`20`-seed `RECURSION` (`c5_recursion/panel.json`)** panels—all now dynamically ingested into `reports/evidence_index.json` (`70` verbatim records). However, `Evo-OMEGA` (`16` preregistered seeds), full `GenesisEngine` (`6 × 20` generations), and `ONEIRIS` multi-horizon planning (`1/4/8`, `5` seeds) remain among the `21` queued jobs on the upstream NEXUS worker (`pid 21752`).
2. **Heterogeneous Upstream Metric Units:** Upstream experiments span accuracy (`Supermix-Tether`, `STUDY_IIB`, `CAMPAIGN_IV_RESULTS.json`, `c5_cl`), MSE (`Campaign III M1`), retention scores (`STUDY_IIA`), ecological foraging counts (`c5_genesis`), and rollout RMSE (`SONAPSE-RECURSION`). `NEXUS-EVIDENCE` strictly isolates native units, shrinks predictions by `max_sim`, and abstains when similarity falls below the out-of-distribution threshold (`ood_score > 0.42`), producing `100%` (`65/65`) OOD abstention when an entire task family (`leave-one-task-family-out`) is held out.
3. **Pretrained Donor Accounting:** Reusing a donor specialist pathway (`NEXUS-GRAFT`) is not cost-free intelligence. `ResourceLedger` explicitly records `pretrained_donor_steps` alongside online `adaptation_steps`, and equal-online-step comparisons vs equal-total-step comparisons must both be inspected when interpreting grafting efficiency.

---

## 3. Dynamical Simulation & Biological Realism Boundaries

1. **Internal Simulation Horizon & Discontinuity Limits:** Both upstream `c5_recursion` and `SONAPSE-NEXUS` Environment E confirm that learned nonlinear recurrent surrogates saturate or diverge on discontinuous/hybrid switching and spiking (`LIF`) dynamics, and offer no advantage over simple linear/AR(2) or persistence baselines on chaotic trajectories. `NEXUS-RECURSION` is therefore valid only as a bounded, validation-gated stability/drift filter, not an exact universal neural emulator.
2. **No Biological Equivalence or AGI Claims:** `NEXUS-CORE` regions, synapse masks, neurogenesis, and grafting are mathematical engineering abstractions. Furthermore, upstream replications (`Two-Soma-Neuron-Lab` 20-seed negative, `CORTEX-ECCNR` 5-replicate null, `Supermix v93` inert fly-connectome CNS gates) actively demonstrate that adding superficial biological realism degrades or fails to improve held-out task performance.

---

## 4. Hardware & Storage Headroom

- All runs operated under tight Surface Pro physical resource bounds (`15.61 GiB` total RAM, `~18.7–21.0 GiB` free disk against a `15.0 GiB` safety floor, `2` CPU threads shared politely alongside the upstream NEXUS research worker). Wall-clock timings reflect contended ARM64 CPU execution and should be interpreted via paired step/interaction counts alongside wall-clock seconds.

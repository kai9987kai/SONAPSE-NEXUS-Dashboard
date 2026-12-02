# SONAPSE-NEXUS — Future Research Directions & Next Scientific Actions

**Date:** 2026-12-02  

---

## 1. Single Highest-Priority Next Experiment

**Replay-Mixed Multi-Task Graft Calibration With Compact Nonlinear Auxiliary Verifiers on Partial-Observability Control:**

Our Phase-3 `24`-seed studies ([`SENSORIMOTOR_AND_FIDELITY_SWEEP_RESULTS.md`](SENSORIMOTOR_AND_FIDELITY_SWEEP_RESULTS.md)) pinpointed the exact causal gap between optical digits (where `Arm I` beat all 7 baselines after Holm correction, including `I − H = +6.09 pp`, $p = 0.0101$ and `I − F_hyb = +4.57 pp`, $p = 0.0194$) and 4-action partial-observability obstacle-detour control (where `Arm I` beat `Arm A` and `Arm G_hyb` after Holm correction and cut wasted steps by `85.8%`, yet finished `-2.31 pp` behind `Arm H` with `14/24` ties):
1. Study B proved across `24` seeds that replacing the `60.8%` linear `raw_anchor` with a **`68%–70%` compact nonlinear auxiliary verifier** yields **`0.0%` false-positive inhibition** and **`91.7%–94.8%` common-mode recovery** on single-task obstacle-detour control.
2. The single highest-value next experiment is therefore a **paired `24`-seed ablation (`seeds 3001–3024`) upgrading `GraftedPathway` to (a) use a compact 2-layer nonlinear sensor anchor (`>= 68%` accuracy) with sensor-noise-calibrated confidence gating, and (b) calibrate grafted readout heads on a `50/50` mix of current-task validation/train examples and `ConstrainedReplayMemory` exemplars** so post-lesion grafting preserves Task-0/1 motor mappings (`old_task_retention_ratio`) rather than overwriting them on Task-2 polarity alone.

---

## 2. Secondary Follow-Ups

1. **Re-Run `nexus-agent build-evidence-index` After Remaining `21` Upstream Worker Jobs Drain:** `c5_tether2` (`8` seeds), `c5_cl` (`9` seeds), and `c5_recursion` (`20` seeds) are now ingested (`70` records); ingesting the final `Evo-OMEGA` (`16` seeds), `GenesisEngine` (`6 × 20` gens), and `ONEIRIS` multi-horizon runs will complete the Campaign V archive.
2. **Evaluate `SUPERMIX` Frozen Level A–E Checkpoints (`v89`, `v93`, `v93 CNS-off`) Upstream:** Remains strictly isolated behind `SealedEvaluationGuard` (`0` training/governor accesses) for independent external benchmark scoring.

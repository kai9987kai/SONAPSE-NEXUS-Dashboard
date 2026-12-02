# SONAPSE-NEXUS — Neural Grafting & Compatibility Results

**Date:** 2026-12-02  
**Primary Artifacts:** [`reports/benchmarks/common_mode_grafting_results.json`](../../reports/benchmarks/common_mode_grafting_results.json), [`reports/benchmarks/seven_arm_lifecycle_results.json`](../../reports/benchmarks/seven_arm_lifecycle_results.json)

---

## 1. Summary of Grafting Strategies Tested

`NEXUS-GRAFT` (`src/sonapse_nexus/graft/tether_graft.py`) enforces structural shape verification, numerical finiteness, logit-norm bounds (`std <= 50.0`), donor step accounting (`pretrained_donor_steps`), and interface calibration before `NEXUS-VALIDATOR` commits any graft.

| Strategy | Interface Calibration | Disagreement Fallback | Post-Lesion Recovery (`n=8`) | Lifecycle Behaviour |
|---|---|---|---:|---|
| `uncalibrated_direct_graft` | None (dimension-matched random/permuted readout) | Disabled | `0.10056 ± 0.00486` (`R = -0.0004`) | Consistently rolled back by `NEXUS-VALIDATOR` in `Arm B` & `Arm C`, wasting adaptation budget when attempted. |
| `verified_tether_fallback_graft` | `16` Adam steps on interface + `raw_anchor` (`tau = 0.60`) | Enabled | **`0.73944 ± 0.07426` (`R = 0.7929`)** | Selected by `Arm D` and `Arm E` upon Phase 3 lesion; lifts Task 2 final sealed accuracy to `0.4008` (`Arm D`) and `0.4695` (`Arm E`) vs `0.2892` (`Arm A`). |

---

## 2. Donor Pretraining Cost Accounting

Per Section 11 ("Do not treat checkpoint reuse as cost-free intelligence"), every invocation of `PretrainedDonorBank` charges `35` historical donor training steps to `ResourceLedger.pretrained_donor_steps`. Across single-task acute recovery where fresh labelled examples are immediately available, scratch retraining (`16` total steps, `0.8317` acc) is more compute-efficient than donor-assisted additive grafting (`51` total steps, `0.7394` acc). Grafting is justified specifically when preserving an existing connectome's surviving sub-pathways or transferring pre-learned features without wiping `lock_W`-protected weights, provided the damaged readout pathway is fully inhibited rather than blended at `0.5` weight.

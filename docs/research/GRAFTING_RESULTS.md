# SONAPSE-NEXUS — Neural Grafting & Readout-Inhibition Results

**Date:** 2026-12-02  
**Primary Artifacts:** [`reports/benchmarks/common_mode_grafting_24seed_results.json`](../../reports/benchmarks/common_mode_grafting_24seed_results.json), [`reports/benchmarks/hybrid_24seed_ablation_results.json`](../../reports/benchmarks/hybrid_24seed_ablation_results.json)

---

## 1. Comparative Evaluation of Grafting Variants (`n = 24` Seeds)

| Grafting Variant | Interface Calibration | Disagreement Fallback | Corrupted Core Readout Handling | Post-Lesion Sealed Acc (`n=24`) | Relative Recovery $R$ |
|---|---|---|---:|---:|---:|
| `uncalibrated_direct_graft` | None | Disabled | Additive | `0.10019 ± 0.00261` | `0.00000` |
| `verified_tether_additive_0.5_graft` (`v0.1.0`) | `16` Adam steps | Enabled (`tau=0.60`) | Blended (`0.5 * core + graft`) | `0.72630 ± 0.13197` | `0.78132` |
| **`verified_tether_fallback_graft` (`v0.2`)** | `16` Adam steps | Enabled (`tau=0.60`) | **Silenced (`core_readout_gate = 0.0` when disagree `> 0.45`)** | **`0.91435 ± 0.01419`** | **`1.01582`** |

---

## 2. Key Engineering & Scientific Conclusions

1. **Pathway Inhibition Is Essential Alongside Pathway Attachment:** Attaching a calibrated replacement module (`GraftedPathway`) without silencing a high-confidence corrupted readout head leaves destructive interference active (`0.7263`). Empirically gating `core_readout_gate = 0.0` upon confirmed cross-channel disagreement (`> 0.45`) recovers `0.9144` (`+18.81 pp`, `24/24` seeds) while preserving the underlying `W_rec` and `U_in` connectome tensors for multi-task retention (`0.4977` retention ratio in `Arm I`).
2. **Historical Cost Transparency:** Every `PretrainedDonorBank` graft logs `35` donor pretraining steps in `ResourceLedger.pretrained_donor_steps` (`51` total steps including `16` interface calibration updates).

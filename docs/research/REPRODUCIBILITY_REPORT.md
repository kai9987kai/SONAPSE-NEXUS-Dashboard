# SONAPSE-NEXUS — Reproducibility & Verification Report

**Date:** 2026-12-02  

---

## 1. Environment & Upstream Pins

- **OS & CPU:** Windows 11 (`Snapdragon X Plus`, ARM64, Python `3.12.10`, `torch==2.11.0+cpu`, `numpy==2.4.3`, `scipy==1.17.1`, `pydantic==2.13.4`, `pytest==8.4.2`)
- **Upstream Read-Only Commits:**
  - `SONAPSE-central`: `32a69fe352ef77aaf5cad515bbe5e164ff48be9d`
  - `SUPERMIX-central`: `a305d3a0e476f590b33a84de5a442cafb09abfdd`
  - `SUPERMIX` Frozen Level A–E `FREEZE.json` SHA-256: `d6a39c4e509c47946bc9151f5a3bd683774365fbbacf205a8b5f1bfa1a78add4` (`685` problems verified)

---

## 2. Cryptographic Hashes of All Benchmark Artifacts (`reports/benchmarks/`)

| Artifact File | Seed Panel | SHA-256 Digest |
|---|---|---|
| `sensorimotor_24seed_cross_substrate_results.json` | `24` seeds (`2001..2024`) | `3316e729677b6c9f1d6a77a2439fa274a7e4926653df80325ef7daa9f0c49278` |
| `auxiliary_fidelity_sweep_24seed_results.json` | `24` seeds (`2001..2024`) | `92505e737a3a148f7bd843f58518fde18d13a7861fec9b1d2e42a6e0893002ab` |
| `hybrid_24seed_ablation_results.json` | `24` seeds (`1001..1024`) | `f040e7e7282c665097aec09aca6e0f56b991fe8d1a15d26e8c2f19509ad46108` |
| `common_mode_grafting_24seed_results.json` | `24` seeds (`1001..1024`) | `9fd587b438889c39bf6542a9d9dd3b37dbc13c2f9d3888a038e39ebb30d4d742` |
| `evidence_transfer_results.json` (`70` records) | Grouped splits | `4d605f578e511165c3683ef24a2931684b76e2b83f4013c00f686b1d20b42d54` |
| `seven_arm_lifecycle_results.json` (`v0.1.0`) | `8` seeds (`101..808`) | `968ffd52ec82f90f1d1a5956926b10a9c57d130992504a63002707b5cc76ab78` |
| `continual_learning_results.json` | `8` seeds (`101..808`) | `4f6547852473f84763cb47902fa7b99ae6a3f096cbcd27c43bf87f19a15e12db` |
| `common_mode_grafting_results.json` (`v0.1.0`) | `8` seeds (`101..808`) | `c9078fb85c511aec2a79c274009195277184f53c81958e48c5de46f0b1f619ed` |
| `structural_plasticity_results.json` | `8` seeds (`101..808`) | `07de3b830c09372d7cf3c8d94a0af50aa98416aecfab3cafd38cdb6ef7fcf348` |
| `recursion_and_oneiris_results.json` | `8` seeds (`101..808`) | `ea56f33a8212cd743dd320e8aea3f3af4314b2be6fd22b6645e37101f85283ec` |

---

## 3. Exact Reproduction Commands

```powershell
pip install -e . --no-deps --no-build-isolation
pytest -v                                                       # 17 passed
python experiments/protocols/run_complete_benchmark_suite.py    # Phase-1 8-seed suite (seeds 101..808)
python experiments/protocols/run_hybrid_24seed_study.py         # Phase-2 24-seed hybrid optical-digit suite (seeds 1001..1024)
python experiments/protocols/run_sensorimotor_and_sweep_study.py # Phase-3 24-seed sensorimotor & fidelity-sweep suite (seeds 2001..2024)
nexus-agent inspect --run-id latest                             # Offline HTML5 Connectome Inspector
```

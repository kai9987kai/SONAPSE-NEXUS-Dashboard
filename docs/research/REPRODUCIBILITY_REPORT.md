# SONAPSE-NEXUS — Reproducibility & Verification Report

**Date:** 2026-12-02  

---

## 1. Environment & Dependency Pin

- **OS:** Windows 11 (`win32` / ARM64 Snapdragon X Plus)
- **Python:** `3.12.10`
- **Core Packages:** `torch==2.11.0+cpu`, `numpy==2.4.3`, `scipy==1.17.1`, `pydantic==2.13.4`, `pytest==8.4.2`, `scikit-learn` (UCI digits builtin)
- **Upstream Knowledge Sources (Read-Only):**
  - `SONAPSE-central` commit: `32a69fe352ef77aaf5cad515bbe5e164ff48be9d`
  - `SUPERMIX-central` commit: `a305d3a0e476f590b33a84de5a442cafb09abfdd`
  - `SUPERMIX` Frozen Level A–E `FREEZE.json` SHA-256: `d6a39c4e509c47946bc9151f5a3bd683774365fbbacf205a8b5f1bfa1a78add4` (`685` problems verified)

---

## 2. Cryptographic Hashes of Generated Benchmark Artifacts

All empirical tables reported across `docs/research/*.md` and `reports/PAPER_DRAFT_SONAPSE_NEXUS.md` are derived directly from the following SHA-256-verified machine-readable JSON outputs in `reports/benchmarks/`:

| Artifact File | SHA-256 Digest |
|---|---|
| `evidence_transfer_results.json` | `ce35046f6aec6d6b7c6a415f8e52f99fc4dcd432afb135d03a876ae3a5d3a6be` |
| `seven_arm_lifecycle_results.json` | `968ffd52ec82f90f1d1a5956926b10a9c57d130992504a63002707b5cc76ab78` |
| `continual_learning_results.json` | `4f6547852473f84763cb47902fa7b99ae6a3f096cbcd27c43bf87f19a15e12db` |
| `common_mode_grafting_results.json` | `c9078fb85c511aec2a79c274009195277184f53c81958e48c5de46f0b1f619ed` |
| `structural_plasticity_results.json` | `07de3b830c09372d7cf3c8d94a0af50aa98416aecfab3cafd38cdb6ef7fcf348` |
| `recursion_and_oneiris_results.json` | `ea56f33a8212cd743dd320e8aea3f3af4314b2be6fd22b6645e37101f85283ec` |

---

## 3. Exact Reproduction Commands

```powershell
# 1. Editable installation
pip install -e . --no-deps --no-build-isolation

# 2. Verify hardware, upstream read-only DB, and sealed SUPERMIX Level A-E hashes
nexus-agent doctor
nexus-agent audit-evidence

# 3. Run full 14-test structural, scientific, transaction, governor, and integration suite
pytest -v

# 4. Reproduce all six 8-seed benchmark studies (seeds: 101,202,303,404,505,606,707,808)
python experiments/protocols/run_complete_benchmark_suite.py

# 5. Export and view telemetry offline in browser
nexus-agent inspect --run-id latest
# Open inspector/index.html in any modern browser
```

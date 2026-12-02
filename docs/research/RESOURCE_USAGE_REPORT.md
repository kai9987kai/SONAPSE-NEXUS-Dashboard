# SONAPSE-NEXUS — Computational Resource Usage & Surface Pro Compliance Report

**Date:** 2026-12-02  
**Manifests:** [`reports/benchmarks/suite_execution_manifest.json`](../../reports/benchmarks/suite_execution_manifest.json), [`reports/benchmarks/hybrid_24seed_manifest.json`](../../reports/benchmarks/hybrid_24seed_manifest.json), [`reports/benchmarks/sensorimotor_and_sweep_manifest.json`](../../reports/benchmarks/sensorimotor_and_sweep_manifest.json)

---

## 1. Hardware & Polite Coexistence

- **Device:** Windows 11 Surface Pro (`Snapdragon X Plus`, 8 cores @ 3.30 GHz, `15.61 GiB` physical RAM, `CUDA: False`).
- **Coexistence:** All three benchmark campaigns executed at `cpu_threads = 2` (`torch.set_num_threads(2)`) alongside the active upstream NEXUS worker (`pid 21752`, which progressed cleanly from `62` down to **`21`** queued jobs while completing `c5_tether2`, `c5_cl`, and `c5_recursion`) and local observatory servers (`ports 8765, 8788`), opening `nexus.db` strictly `mode=ro`.

---

## 2. Measured Resource Telemetry Across All Three Benchmark Suites

| Resource Dimension | Configured Limit | Phase-1 (`6` Studies × `8` Seeds) | Phase-2 Hybrid (`9` Arms × `24` Seeds + `24`-Seed Graft) | Phase-3 Sensorimotor & Sweep (`8` Arms × `24` Seeds + `480` Sweep Runs) | Compliance |
|---|---:|---:|---:|---:|---|
| **Wall-Clock Runtime** | Polite CPU batch | `705.66 s` (`11.76 min`) | `1,210.90 s` (`20.18 min`) | **`2,743.48 s` (`45.72 min`, `672` models + `1,056` arena evals)** | Polite 2-thread execution |
| **Peak Process RSS Memory** | `2,560.0 MiB` | `457.01 MiB` | `480.96 MiB` | **`332.96 MiB`** | Within budget (`13.0%–18.8%`) |
| **Minimum Observed Free Disk (`C:`)** | `>= 15.000 GiB` | `18.671 GiB` | `18.966 GiB` | **`16.628 GiB`** (`16.730 GiB` at finish) | `+1.628 GiB` safety margin |
| **Connectome Parameter Count** | `<= 32,768` | `2,386` – `3,947` | `2,386` – `4,235` | **`1,700` – `2,107`** (`1,887` mean for `Arm I`) | Within budget (`< 13%`) |
| **Replay Buffer Storage** | `<= 1,280` floats | `1,280` floats (`512` in CL) | `1,280` floats (`5.12 KB`) | **`512` floats** (`2.05 KB`) | Exact cap enforced |
| **Wasted Adaptation Steps (`Arm I` vs `Arm B_hyb`)** | `<= 84` steps | `50.5` (`D` v0.1) / `18.5` (`E`) | **`9.00`** vs `47.33` (**`−81.0%`**) | **`9.33`** vs `65.92` (**`−85.8%`**) | High efficiency |
| **Sealed SUPERMIX Level A–E Accesses** | `0` | `0` | `0` | **`0`** (`FREEZE.json` SHA-256 verified) | Zero leakage |

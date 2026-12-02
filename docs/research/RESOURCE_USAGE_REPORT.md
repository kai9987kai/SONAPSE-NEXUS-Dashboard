# SONAPSE-NEXUS — Computational Resource Usage & Surface Pro Compliance Report

**Date:** 2026-12-02  
**Manifests:** [`reports/benchmarks/suite_execution_manifest.json`](../../reports/benchmarks/suite_execution_manifest.json), [`reports/benchmarks/hybrid_24seed_manifest.json`](../../reports/benchmarks/hybrid_24seed_manifest.json)

---

## 1. Hardware & Polite Coexistence

- **Device:** Windows 11 Surface Pro (`Snapdragon X Plus`, 8 cores @ 3.30 GHz, `15.61 GiB` physical RAM, `CUDA: False`).
- **Coexistence:** Both benchmark campaigns executed at `cpu_threads = 2` (`torch.set_num_threads(2)`) alongside the active upstream NEXUS worker (`pid 21752`, which progressed cleanly from `62` to `52` queued jobs during the session) and local observatory servers (`ports 8765, 8788`), opening `nexus.db` strictly `mode=ro`.

---

## 2. Measured Resource Telemetry Across Both Benchmark Suites

| Resource Dimension | Configured Limit | Phase-1 (`6` Studies × `8` Seeds) | Phase-2 Hybrid (`9` Arms × `24` Seeds + `24`-Seed Graft) | Compliance |
|---|---:|---:|---:|---|
| **Wall-Clock Runtime** | `1,800.0 s` / suite | `705.66 s` (`11.76 min`) | **`1,210.90 s` (`20.18 min`)** (`216` lifecycles + `144` graft runs) | Within budget (`67.3%`) |
| **Peak Process RSS Memory** | `2,560.0 MiB` | `457.01 MiB` | **`480.96 MiB`** | Within budget (`18.8%`) |
| **Minimum Observed Free Disk (`C:`)** | `>= 15.000 GiB` | `18.671 GiB` | **`18.966 GiB`** (`19.377 GiB` at completion) | `+3.966 GiB` safety margin |
| **Connectome Parameter Count** | `<= 32,768` | `2,386` – `3,947` | **`2,386` – `4,235`** (`3,817` mean for `Arm I`) | Within budget (`< 13%`) |
| **Replay Buffer Storage** | `<= 1,280` floats | `1,280` floats (`512` in CL) | **`1,280` floats** (`5.12 KB`) | Exact cap enforced |
| **Wasted Adaptation Steps (`Arm I` vs `Arm B_hyb`)** | `<= 84` steps | `50.5` (`Arm D` v0.1) / `18.5` (`Arm E`) | **`9.00` (`Arm I`)** vs `47.33` (`Arm B_hyb`, **`−81.0%`**) | High efficiency |
| **Sealed SUPERMIX Level A–E Accesses** | `0` | `0` | **`0`** (`FREEZE.json` SHA-256 verified) | Zero leakage |

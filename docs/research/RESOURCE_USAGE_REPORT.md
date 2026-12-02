# SONAPSE-NEXUS — Computational Resource Usage & Surface Pro Compliance Report

**Date:** 2026-12-02  
**Manifest:** [`reports/benchmarks/suite_execution_manifest.json`](../../reports/benchmarks/suite_execution_manifest.json)

---

## 1. Hardware & Contention Context

- **Device:** Windows 11 Surface Pro (`Snapdragon X Plus`, 8 cores @ 3.30 GHz, `15.61 GiB` physical RAM, `CUDA: False`).
- **Polite Coexistence:** Executed with `cpu_threads = 2` (`torch.set_num_threads(2)`) alongside the active upstream NEXUS worker and local dashboard processes (`ports 8765, 8788`), with zero upstream process interruptions and strictly read-only `mode=ro` SQLite connections to `C:/Users/kai99/Desktop/kjk/data/nexus.db`.

---

## 2. Measured Suite Resource Telemetry

| Resource Dimension | Configured Limit (`surface_pro` / `benchmark`) | Observed Value | Status |
|---|---:|---:|---|
| **Total 6-Study × 8-Seed Wall-Clock Runtime** | `1,800.0 s` (`30 min`) | **`705.66 s` (`11.76 min`)** | Within budget (`39.2%`) |
| **Peak Process RSS Memory** | `2,560.0 MiB` | **`457.01 MiB`** | Within budget (`17.9%`) |
| **Minimum Observed Free Disk Space (`C:`)** | `>= 15.000 GiB` | **`18.671 GiB`** | `+3.671 GiB` safety margin |
| **Connectome Parameter Count (`Arms A–H`)** | `<= 32,768` params | **`2,386` – `3,947` params** (`7,156` in `smoke_s42`) | Within budget (`< 22%`) |
| **Replay Buffer Storage (`decisive_lifecycle`)** | `<= 1,280` floats (`5.12 KB`) | **`1,280` floats** (`512` floats in CL study) | Exact cap enforced |
| **Checkpoint File Size (`.npz` + `.meta.json`)** | Compact, non-executable | **`~18 KB` – `42 KB`** per checkpoint | Verified SHA-256 |
| **Total `reports/` Artifact Footprint on Disk** | `< 100 MB` | **`< 3.5 MB`** across all JSONs, checkpoints, & manifests | Minimal disk impact |
| **Sealed SUPERMIX Level A–E Accesses During Adaptation** | `0` | **`0`** (`FREEZE.json` SHA-256 verified) | Zero leakage |

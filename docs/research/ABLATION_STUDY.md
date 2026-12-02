# SONAPSE-NEXUS — Controlled Architectural & Governor Ablation Study

**Date:** 2026-12-02  
**Source Artifacts:** [`reports/benchmarks/seven_arm_lifecycle_results.json`](../../reports/benchmarks/seven_arm_lifecycle_results.json), [`reports/benchmarks/evidence_transfer_results.json`](../../reports/benchmarks/evidence_transfer_results.json)

---

## 1. Component Contribution Decomposition (`n = 8` Paired Seeds)

The 8-arm experimental matrix isolates each architectural component of `SONAPSE-NEXUS` one factor at a time:

| Ablation Question | Treatment vs Ablated Control | Primary Metric Change | $p$-value | Scientific Attribution |
|---|---|---:|---:|---|
| **Value of any adaptation vs static** | `Arm D` (`evidence_guided`) vs `Arm A` (`static`) | **`+0.14194`** composite acc | `0.0156` | Reversible interventions + replay/grafting prevent catastrophic failure (`7/8` seeds). |
| **Value of empirical selection vs blind search** | `Arm D` vs `Arm B` (`random_compatible`) | **`+0.15065`** composite acc | `0.0234` | Transactional validation alone (`Arm B`, `0.2040`) cannot rescue random intervention waste (`7/8` seeds). |
| **Value of empirical evidence vs textbook heuristics** | `Arm D` vs `Arm C` (`manual_rules`) | **`+0.14954`** composite acc | `0.0078` | Avoids EWC-first forgetting rules and confidence-only common-mode recomputation (`8/8` seeds). |
| **Value of historical priors vs tabula-rasa online learning** | `Arm D` vs `Arm G` (`online_only`) | **`+0.24028`** composite acc | `0.0078` | Cold-start bandit exploration (`Arm G`, `0.1144`) exhausts budget on harmful structural options before damage (`8/8` seeds). |
| **Value of authentic evidence mapping vs shuffled evidence** | `Arm D` vs `Arm F` (`shuffled_evidence`) | `+0.06204` acc (`SD: 0.094 vs 0.165`) | `0.2813` | `NEXUS-VALIDATOR` + OOD abstention lifts `Arm F` to `0.2926`, while authentic priors add `+6.2 pp` mean gain and halve seed variance (`n=8` underpowered for significance). |
| **Value of internal simulation pre-screening** | `Arm E` (`evidence+sim`) vs `Arm D` | `−0.01370` acc / **`−32.00` wasted steps** | `0.6094` / **`0.0156`** | `NEXUS-RECURSION` leaves mean accuracy unchanged while cutting wasted adaptation steps by **`63.4%`**. |
| **Value of governor vs continuous reservoir replay** | `Arm D` vs `Arm H` (`conventional_cl_baseline`) | `+0.01361` mean / **`+0.11027` Task-2 post-damage** / `−0.08461` old retention | `0.6719` | Continuous replay from step 1 (`Arm H`) beats delayed replay on retention (`0.4519` vs `0.3673`), while `Arm D` beats `Arm H` on post-lesion Task 2 recovery (`0.4008` vs `0.2906`). |

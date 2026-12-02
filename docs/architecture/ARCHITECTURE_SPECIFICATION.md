# SONAPSE-NEXUS — Architecture Specification & ADRs

**Version:** 0.1.0  
**Status:** Implemented & Benchmarked  

---

## 1. Architectural Overview

`SONAPSE-NEXUS` is a modular, evidence-guided adaptive neuroarchitecture designed to test whether empirical findings from prior neural experiments (`SONAPSE-central`, `SUPERMIX-central`, and `nexus.db`) enable an artificial connectome to diagnose its own computational failures and execute reversible structural/functional interventions more effectively than fixed, random, heuristic, online-only, or misattributed-evidence controllers.

```mermaid
flowchart TD
    ENV["Experimental Environments (A–E)"] --> CORE["NEXUS-CORE Connectome"]
    CORE --> ENV
    CORE --> MEM["NEXUS-MEMORY (Constrained Versioned Replay)"]
    CORE --> DIAG["NEXUS-DIAGNOSTICS (Functional & Causal Probes)"]
    DIAG --> GOV["NEXUS-GOVERNOR (Multi-Objective Utility U(a|s))"]
    UP["Upstream NEXUS (nexus.db + Campaigns II–V, Read-Only)"] --> AD["UpstreamNexusAdapter"]
    AD --> EVID["NEXUS-EVIDENCE (Grouped Splits & Predictor)"]
    EVID --> GOV
    REC["NEXUS-RECURSION (Dynamics-Gated Surrogate)"] --> GOV
    GOV --> TX["NEXUS-TRANSACTIONS (Snapshot / Candidate / Rollback)"]
    TX --> GRAFT["NEXUS-GRAFT (Tether & Interface Projection)"]
    TX --> GEN["NEXUS-GENESIS (Function-Preserving Growth & Pruning)"]
    TX --> SPEC["NEXUS-SPECIALISTS (Calibrated Routing & Seal Guard)"]
    TX --> ONE["NEXUS-ONEIRIS (Latent World Model)"]
    TX --> EVO["NEXUS-EVOLUTION (Bounded Multi-Objective Candidates)"]
    TX --> VAL["NEXUS-VALIDATOR (Independent Holdout Gate)"]
    VAL -->|Accept: Commit| CORE
    VAL -->|Reject: Rollback + Log Negative| EVID
    TX --> INSP["NEXUS-INSPECTOR (Browser Telemetry UI)"]
```

---

## 2. Core Equations & Contracts

### 2.1 NEXUS-CORE Adaptive Connectome

State updates follow leaky modular recurrent dynamics across typed regions $r \in \mathcal{R}$:

$$h_{t+1} = (1 - \alpha) h_t + \alpha \, \phi\!\left( (M_t \odot W_t) h_t + U_t x_t + \sum_{k \in \mathcal{S}_t} g_k(x_t, h_t) s_k(x_t, h_t) + b_t \right)$$

where:
- $\alpha \in (0, 1]$ is the region-configurable leak/integration rate (`dynamics_type`: `standard_leaky`, `damped_oscillatory`, `gated_recurrent`, or optional `dual_soma` for negative-control testing).
- $M_t \in \{0, 1\}^{N \times N}$ is the explicit structural adjacency mask paired with stable node/connection/module UUIDs and graft/intervention provenance.
- $s_k$ are optional attached `NEXUS-SPECIALISTS` or `NEXUS-GRAFT` pathways with disagreement-monitored Tether fallback gates $g_k$.
- Parameter-level plasticity masks $L_t \in \{0, 1\}$ enforce bounded importance-weighted protection ($\le 10\%$ per task).

### 2.2 NEXUS-GOVERNOR Multi-Objective Decision Utility

Given system diagnostic state $s$ and allowlisted compatible intervention $a \in \mathcal{A}_{\text{compat}}(s, B)$:

$$U(a \mid s) = w_P \widehat{\Delta P}(a \mid s) + w_M \widehat{\Delta M}(a \mid s) + w_R \widehat{\Delta R}(a \mid s) - w_C \widehat{C}(a) - w_U \sigma(a \mid s)$$

- Hard constraints (`parameter_count <= max_params`, `memory_bytes <= max_memory_bytes`, `free_disk_gb >= 15.0`, numerical stability checks) strictly filter $\mathcal{A}_{\text{compat}}$ before utility ranking.
- Mandatory `no_op` (`Perform no intervention`) has $U(\text{no\_op} \mid s) = \tau_{\text{abstain}} \ge 0$, ensuring the governor abstains whenever expected net utility fails to clear uncertainty and cost penalties or when evidence is out-of-distribution (`ood_score > tau_ood`).

### 2.3 Transactional Self-Reconstruction (`NEXUS-TRANSACTIONS`)

Every non-trivial proposal executes inside a `ReconstructionTransaction`:
1. Captures deep structural graph metadata, parameter tensors, optimiser state, `NEXUS-MEMORY` buffer & encoder version, and Python/NumPy/PyTorch RNG states.
2. Applies the typed intervention to an isolated candidate clone.
3. Runs bounded adaptation + `NEXUS-VALIDATOR` evaluation on a strictly separate **intervention-validation split** (never the final test set or frozen SUPERMIX Level A–E).
4. Commits only if validation composite score exceeds the pre-intervention reference by at least $\epsilon_{\text{accept}}$ without stability/retention violation; otherwise restores the exact pre-transaction state bit-for-bit and logs the rejected transaction as empirical evidence.

---

## 3. Architecture Decision Records (ADRs)

- **ADR-001 (Read-Only Upstream Consumption):** `C:/Users/kai99/Desktop/kjk/data/nexus.db` is opened exclusively via SQLite URI `mode=ro`. New `SONAPSE-NEXUS` records are written locally under `reports/` and exported as `nexus_research`-compatible JSON manifests.
- **ADR-002 (Versioned Memory Encoders):** `NEXUS-MEMORY` tags every stored latent/compressed vector with `encoder_version_hash`. Any structural modification that alters input-to-latent dimensionality or projection weights triggers explicit raw re-encoding or invalidates stale latent slots—never silently reinterpreting mismatched embeddings.
- **ADR-003 (Function-Preserving Neurogenesis):** `NEXUS-GENESIS` initialises newly added neurons/residual pathways with zero outgoing projection weights and small orthogonal incoming weights so $f_{\text{post}}(x, h) \equiv f_{\text{pre}}(x, h)$ at the moment of birth prior to fine-tuning, while migrating SGD/Adam moment buffers cleanly.
- **ADR-004 (Validation-Gated Internal Simulation):** Following Campaign V `c5_recursion` findings, `NEXUS-RECURSION` fits both a linear/AR(2) reduced-order model and a compact nonlinear recurrent surrogate on recent activation trajectories and **abstains or selects the lower-validation-error surrogate** when dynamics exhibit spiking/discontinuous clipping.
- **ADR-005 (Sealed Benchmark Isolation):** `SealedEvaluationGuard` hashes `SUPERMIX-central/.../FREEZE.json` and raises `SealedEvaluationAccessError` if accessed from any training, replay, governor, or validator call stack.

# SONAPSE-NEXUS — Evidence-Guided Adaptive Neuroarchitecture

**Programme:** Next-generation synthesis of `SONAPSE-central` and `SUPERMIX-central`  
**Upstream Empirical Store (Read-Only):** `C:/Users/kai99/Desktop/kjk` (`nexus_research` v0.1.0)  
**CLI Entrypoint:** `nexus-agent` (non-colliding with upstream `nexus` CLI)  
**Released Checkpoints (Hugging Face):** https://huggingface.co/Kai9987kai/SONAPSE-NEXUS

## Central Scientific Question

> Can an artificial neural system use accumulated empirical evidence to select, predict, implement, and evaluate reversible modifications to its own computational architecture more effectively than conventional fixed architectures or manually designed adaptive systems?

## Key Subsystems

| Module | Package Path | Description |
|---|---|---|
| `NEXUS-CORE` | `sonapse_nexus.core` | Serialisable modular recurrent connectome with stable UUIDs, plasticity masks, and graft provenance |
| `NEXUS-EVIDENCE` | `sonapse_nexus.evidence` | Read-only upstream NEXUS adapter, grouped LOPO/LOAFO/LOTFO splits, similarity-weighted & ridge predictors |
| `NEXUS-DIAGNOSTICS` | `sonapse_nexus.diagnostics` | Functional/structural failure detection and causal lesion/ablation probes |
| `NEXUS-GOVERNOR` | `sonapse_nexus.governor` | Multi-objective empirical utility $U(a \mid s)$ supporting Arms A–G + human-supervised mode |
| `NEXUS-TRANSACTIONS` | `sonapse_nexus.transactions` | Copy-on-write state snapshots, `NEXUS-VALIDATOR` holdout acceptance gate, and exact rollback |
| `NEXUS-MEMORY` | `sonapse_nexus.memory` | Storage-matched constrained replay (uniform, reservoir, prioritised, diversity, error, compressed/Gaussian) with encoder-version checks |
| `NEXUS-GRAFT` | `sonapse_nexus.graft` | Tether reliability & TETHER-II disagreement-gated raw-anchor fallback, interface projection, distillation |
| `NEXUS-GENESIS` | `sonapse_nexus.genesis` | Function-preserving zero-init neurogenesis, synapse addition/pruning, and optimiser state migration |
| `NEXUS-ONEIRIS` | `sonapse_nexus.oneiris` | Action-conditioned latent world model with rollout horizon & uncertainty gating |
| `NEXUS-RECURSION` | `sonapse_nexus.recursion` | Validation-gated internal neural dynamics simulator (exact vs linear/AR(2) vs nonlinear surrogate) |
| `NEXUS-EVOLUTION` | `sonapse_nexus.evolution` | CPU-bounded multi-objective candidate search preserving failed-candidate records |
| `NEXUS-SPECIALISTS` | `sonapse_nexus.specialists` | Calibrated specialist routing + cryptographic `SealedEvaluationGuard` for SUPERMIX Level A–E |
| `NEXUS-INSPECTOR` | `inspector/` | Offline/live interactive HTML5 Canvas connectome, graft, replay, and governor decision provenance viewer |

## Quick Start (Windows Surface Pro CPU)

```powershell
pip install -e . --no-build-isolation
nexus-agent doctor
nexus-agent audit-evidence
nexus-agent build-evidence-index
nexus-agent train --config configs/smoke.yaml
nexus-agent benchmark --protocol decisive_mve --seeds 101,202,303,404,505,606,707,808
nexus-agent benchmark --protocol hybrid_confirmatory_24 --seeds 1001..1024
nexus-agent benchmark --protocol sensorimotor_cross_substrate --seeds 2001..2024
nexus-agent benchmark --protocol auxiliary_fidelity_sweep --seeds 2001..2024
nexus-agent inspect --run-id latest
nexus-agent gui --port 8790
```

## Research Documentation

- [Evidence Readiness Report](docs/research/EVIDENCE_READINESS_REPORT.md)
- [Mechanism Compatibility Matrix](docs/research/MECHANISM_COMPATIBILITY_MATRIX.md)
- [Architecture Specification](docs/architecture/ARCHITECTURE_SPECIFICATION.md)
- [Hypothesis Register](docs/research/HYPOTHESIS_REGISTER.md)
- [Experimental Protocols](docs/methodology/EXPERIMENTAL_PROTOCOLS.md)
- [24-Seed Lifecycle & Hybrid Confirmatory Results](docs/research/BASELINE_RESULTS.md)
- [24-Seed Sensorimotor & Auxiliary-Fidelity Sweep Results](docs/research/SENSORIMOTOR_AND_FIDELITY_SWEEP_RESULTS.md)
- [Common-Mode Failure & Head Inhibition Results](docs/research/COMMON_MODE_FAILURE_RESULTS.md)
- [Negative & Boundary Findings Catalogue](docs/research/NEGATIVE_RESULTS.md)
- [Working Research Manuscript Draft](reports/PAPER_DRAFT_SONAPSE_NEXUS.md)

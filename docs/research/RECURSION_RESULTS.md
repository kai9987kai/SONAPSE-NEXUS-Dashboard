# SONAPSE-NEXUS — Internal Neural Simulation (`RECURSION`) & World-Model (`ONEIRIS`) Results

**Date:** 2026-12-02  
**Machine-Readable Artifact:** [`reports/benchmarks/recursion_and_oneiris_results.json`](../../reports/benchmarks/recursion_and_oneiris_results.json)  
**Artifact SHA-256:** `ea56f33a8212cd743dd320e8aea3f3af4314b2be6fd22b6645e37101f85283ec`  
**Seeds (`n = 8`):** `[101, 202, 303, 404, 505, 606, 707, 808]`

---

## 1. Environment E — Held-Out Neural Dynamics Surrogates (`96`-Step Step-Shock Rollout)

| Held-Out System | Dynamics Class | Nonlinear Host RMSE | Linear AR(2) RMSE | Zero/Hold RMSE | **Validation-Gated RMSE** |
|---|---|---:|---:|---:|---:|
| `smooth_rc` | `smooth` | `0.29983` | **`0.05267`** | `0.36670` | **`0.05267`** |
| `oscillatory_duffing` | `oscillatory` | `4.44820` | **`0.26394`** | `0.73858` | **`0.26394`** |
| `plastic_hebbian_trace` | `plastic` | `2.52808` | **`0.11480`** | `0.44858` | **`0.11480`** |
| `discontinuous_schmitt_relay` | `discontinuous` | `3.47724` | **`1.09182`** | `1.76592` | `1.39951` |
| `spiking_lif_neuron` | `spiking` | `4.85814` | **`0.59860`** | `0.84828` | **`0.59860`** |

- **Finding:** Unregularised nonlinear reservoir/recurrent rollout (`NonlinearHostSurrogate` with hyperbolic residual amplification) diverges/clips across `96`-step step-perturbed horizons (`RMSE 2.53–4.86`), especially on spiking `LIF` (`4.858`) and nonlinear Duffing (`4.448`). Classical ridge `AR(2)` dominates on these low-dimensional trajectories, and the **validation model-selection gate** prevents catastrophic nonlinear rollout errors across all 5 dynamical classes (`gated_rmse = 0.0527` to `1.3995`).

---

## 2. Environment B — `NEXUS-ONEIRIS` World-Model Planning Under Distribution Shift

Trained for `60` updates exclusively on pre-shift arena trajectories, then evaluated across both pre-shift and hazard-relocated arenas (`16` steps/episode):

| Control Policy | Mean Episode Return (`n = 8` seeds) | Contrast vs Control | 95% Bootstrap CI | Exact Perm $p$ |
|---|---:|---|---|---:|
| `ungated_imagination_h3` (always plan 3 steps) | `−5.54815` | reference | — | — |
| **`uncertainty_gated_oneiris_h3`** (`gate = 0.015`) | **`−1.20121`** | **`+4.34694` vs ungated** | **`[+3.21240, +5.33260]`** | **0.007812 (`8/8`)** |
| `reactive_no_imagination` (greedy goal vector) | **`−0.99322`** | `−0.20799` (`gated − reactive`) | `[−0.53677, +0.08716]` | `0.281250` (null) |

- **8-Seed Replication of Campaign V `ONEIRIS` Pilot Warning:** Open-loop 3-step latent imagination trained solely on pre-shift dynamics **catastrophically misplans (`−5.55` return)** when the goal and hazard relocate! Adding epistemic dual-head disagreement gating (`uncertainty_gated_oneiris_h3`) rescues return to `−1.20` (`+4.35`, $p = 0.0078$), statistically matching reactive control (`−0.99`, $p = 0.281$) without beating it before post-shift world-model fine-tuning.

---

## 3. Lifecycle Impact of Internal Simulation (`Arm E` vs `Arm D`)

In `seven_arm_lifecycle_results.json`, enabling `InternalDynamicsSimulator.evaluate_candidate_dynamics` (`Arm E`) yielded no gain in mean composite accuracy (`0.34093` vs `0.35463`, $p = 0.609$), **but significantly reduced wasted candidate adaptation steps from `50.50` to `18.50` (`−63.4%`, $\bar{\Delta} = −32.00$, 95% CI `[−48.50, −15.25]`, $p = 0.015625$)** and raised transaction acceptance precision from `32.4%` to `51.7%`.

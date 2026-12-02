# SONAPSE-NEXUS — Constrained Replay Continual Learning Results

**Date:** 2026-12-02  
**Machine-Readable Artifact:** [`reports/benchmarks/continual_learning_results.json`](../../reports/benchmarks/continual_learning_results.json)  
**Artifact SHA-256:** `4f6547852473f84763cb47902fa7b99ae6a3f096cbcd27c43bf87f19a15e12db`  
**Seeds (`n = 8`):** `[101, 202, 303, 404, 505, 606, 707, 808]`

---

## 1. Protocol & Storage Constraint

Evaluated on 5-task class-incremental `split_continual` optical digits (`[0,1], [2,3], [4,5], [6,7], [8,9]`, `18` updates/task, `AdaptiveConnectome` `hidden_dim = 32`) under an identical hard storage cap of **`512` floats total** (`8` raw `64`-float `8×8` examples or `32` `4×4` mean-pooled `16`-float examples across the entire lifetime).

| Strategy | Final Mean Acc | Old-Task Acc (Tasks 0–3) | Backward Transfer (BWT) | Forgetting | Floats Used |
|---|---:|---:|---:|---:|---:|
| **`reservoir`** | **`0.31862`** | **`0.27789`** | **`−0.49258`** | **`0.50404`** | 512.0 |
| **`uniform`** (Class-balanced eviction) | `0.27926` | `0.18288` | `−0.66659` | `0.66659` | 512.0 |
| `compressed` (`4×4` mean-pool, 16 floats/ex) | `0.20424` | `0.09231` | `−0.65433` | `0.65433` | 512.0 |
| `diversity` (Cosine redundancy eviction) | `0.15030` | `0.03056` | `−0.76625` | `0.76625` | 512.0 |
| `prioritised` (High-loss retention) | `0.12573` | `0.11846` | `−0.54403` | `0.54403` | 512.0 |
| `none` (No memory) | `0.12074` | `0.00000` | `−0.85810` | `0.85810` | 0.0* |

*(Note: `none` never samples replay (`is_active() == False`); the buffer tracker recorded candidate insertions without replaying them.)*

---

## 2. Paired Contrasts Against `uniform` Replay (`n = 8` seeds)

| Contrast | Mean Diff ($\bar{\Delta}$) | 95% Bootstrap CI | Hedges' $g_z$ | Exact Perm $p$ | Wins / Ties / Losses |
|---|---:|---|---:|---:|---|
| `reservoir − uniform` | `+0.03936` | `[−0.05745, +0.12603]` | `0.2454` | `0.398438` | `6 / 0 / 2` |
| `compressed − uniform` | `−0.07501` | `[−0.14873, −0.00934]` | `−0.6115` | `0.078125` | `2 / 0 / 6` |
| `diversity − uniform` | `−0.12896` | `[−0.20452, −0.07329]` | `−1.0973` | **0.007812** | `0 / 0 / 8` |
| `prioritised − uniform` | `−0.15353` | `[−0.21358, −0.08904]` | `−1.4147` | **0.015625** | `1 / 0 / 7` |
| `none − uniform` | `−0.15852` | `[−0.21915, −0.09734]` | `−1.4970` | **0.007812** | `0 / 0 / 8` |

---

## 3. Scientific Findings

1. **Unbiased Reservoir / Class-Balanced Uniform Replay Wins at Extreme Micro-Budgets (`512` floats):** Both `reservoir` (`0.3186`) and `uniform` (`0.2793`) more than double the accuracy of `none` (`0.1207`, $p = 0.0078$).
2. **Why Loss-Prioritised Eviction Fails Under Class-Incremental Splits (`Negative Finding`):** Unlike `NEUROGRAFT`'s stationary single-task tabular environment (where high TD/value error identifies informative states), in **class-incremental split learning** newly introduced classes always exhibit maximal cross-entropy loss (`> 2.3`) while already-mastered old classes have low loss (`< 0.2`). Evicting lowest-loss buffer items therefore **systematically purges old classes**, collapsing `prioritised` replay (`0.1257`) nearly to `none` (`0.1207`)!
3. **Spatial `2×2` Pooling Trade-Off:** Storing `32` `4×4`-pooled digits (`compressed`, `0.2042`) retains more than `none` (`+0.0835`), but nearest-neighbour `2×2` upsampling blurs fine stroke boundaries on `8×8` digits compared to `8` crisp class-balanced exemplars (`uniform`, `0.2793`).

# SONAPSE-NEXUS — Phase-3 Cross-Substrate 2D Sensorimotor Control & Auxiliary-Channel Fidelity Sweep (`n = 24` Seeds)

**Date:** 2026-12-02  
**Disjoint Seed Panel:** `24` seeds (`2001..2024`)  
**Machine-Readable Artifacts:**
- **24-Seed Sensorimotor Cross-Substrate Benchmark:** [`reports/benchmarks/sensorimotor_24seed_cross_substrate_results.json`](../../reports/benchmarks/sensorimotor_24seed_cross_substrate_results.json) (SHA-256: `3316e729677b6c9f1d6a77a2439fa274a7e4926653df80325ef7daa9f0c49278`)
- **24-Seed Auxiliary Verification-Channel Fidelity Sweep:** [`reports/benchmarks/auxiliary_fidelity_sweep_24seed_results.json`](../../reports/benchmarks/auxiliary_fidelity_sweep_24seed_results.json) (SHA-256: `92505e737a3a148f7bd843f58518fde18d13a7861fec9b1d2e42a6e0893002ab`)
- **Execution & Resource Manifest:** [`reports/benchmarks/sensorimotor_and_sweep_manifest.json`](../../reports/benchmarks/sensorimotor_and_sweep_manifest.json)

---

## 1. Scientific Motivation (Progression Level 5–6 Gate)

While the Phase-2 `24`-seed hybrid ablation (`seeds 1001..1024`) demonstrated statistically significant superiority of **`Arm I` (`hybrid_evidence_guided`)** over all seven comparison baselines after Holm-Bonferroni correction on sequential optical-digit tasks (`D_in = 64`, `10` classes), two domain-validity questions remained open:
1. **Cross-Substrate Non-Linearity:** On `8×8` optical digits, an unassisted linear probe reaches `~95.5%` clean accuracy. Does evidence-guided self-reconstruction generalise to a **partial-observability continuous 2D sensorimotor obstacle-detour task** where linear state-to-action shortcuts fail?
2. **Auxiliary-Channel Fidelity Boundary:** At what exact standalone verification-channel accuracy does `core_readout_gate` disagreement inhibition (`disagreement > 0.45`) transition from true-positive common-mode recovery to false-positive silencing of healthy connectomes, and can confidence-weighted disagreement gating extend that operating envelope?

---

## 2. Environment Verification: `PartialObsSensorimotorLifecycleEnv`

Implemented in [`src/sonapse_nexus/environments/sensorimotor.py`](../../src/sonapse_nexus/environments/sensorimotor.py), the agent navigates continuous `[-1, 1]^2` 2D arenas containing **lethal circular obstacles** (terminal `-2.0` collision penalty) using only **`D_in = 16` noisy egocentric lidar/beacon rays** (`sigma = 0.14`, no global `(x, y)` coordinates) across 3 sequential sensorimotor shifts:
- **Task 0:** Normal egocentric beacon + obstacle proximity rays (`4` cardinal motor actions).
- **Task 1:** Sensor-permuted + `90°` rotated motor frame (`(a + 1) mod 4`).
- **Task 2:** Reflected/inverted sensorimotor polarity (`(3 - a) mod 4`) + channel scaling, followed in **Phase 3** by acute `common_mode_failure` (`severity = 0.90`).

**Verified Elimination of the Linear Shortcut:** Across all `24` seeds × `3` tasks (`72` fitted linear probes), an unassisted `16 → 4` linear classifier achieves only **`0.60803 ± 0.01766` (`60.80%`)** sealed action accuracy (vs `~95.5%` on `8×8` digits), because straight-line pursuit toward the goal ray rams blocking obstacles whenever an obstacle sits along the goal bearing (`47.2%` crash rate on diagnostic Task-0 rollouts vs `25.0%` for `AdaptiveConnectome(32)`).

---

## 3. Study A — 24-Seed Multi-Task Sensorimotor Lifecycle Benchmark (`seeds 2001..2024`)

All hybrid arms (`H`, `B_hyb`, `C_hyb`, `F_hyb`, `G_hyb`, `I`, `J`) shared identical step-0 `reservoir` replay (`512` floats), identical initial `AdaptiveConnectome(32)` weights (`1,700` parameters), identical minibatch streams, `84` max adaptation steps, and `70` ingested upstream NEXUS records (including the newly completed `8`-seed `c5_tether2`, `9`-seed `c5_cl`, and `20`-seed `c5_recursion` panels).

### 3.1 24-Seed Arm Summary (`sealed_test_split` + Closed-Loop 2D Arena Rollouts)

| Arm | Policy & Substrate | Action Acc (Mean ± SD) | Closed-Loop Arena Success | Hazard Crash Rate | Pre-Damage Acc | Damaged Acc | Final Task-2 Acc | Old-Task Retention | Tx Attempted / Committed | Wasted Steps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **A** | `static` (`replay=none`) | `0.23395 ± 0.03226` | `0.01698 ± 0.02359` | `0.18904` | `0.23607` | `0.24880` | **0.40602** | `0.22209` | `0.00 / 0.00` | `0.00` |
| **H** | `conventional_cl_baseline` (`step-0 reservoir`) | **`0.36721 ± 0.06835`** | **`0.05749 ± 0.05528`** | `0.25309` | `0.50239` | `0.24880` | `0.30451` | `0.60913` | `0.00 / 0.00` | `0.00` |
| **B_hyb** | `random_compatible` (`step-0 reservoir`) | `0.36400 ± 0.05703` | `0.05054 ± 0.03861` | `0.26620` | `0.50617` | `0.24880` | `0.29687` | **`0.61176`** | `7.96 / 1.58` | `65.92` |
| **F_hyb** | `shuffled_evidence` (`step-0 reservoir`) | `0.35058 ± 0.05356` | `0.05363 ± 0.04411` | `0.22029` | `0.50127` | `0.25309` | `0.29178` | `0.58103` | `1.83 / 0.75` | `12.83` |
| **I** | **`evidence_guided` (`step-0 reservoir`)** | **`0.34414 ± 0.05277`** | **`0.04475 ± 0.04010`** | `0.21489` | `0.49468` | `0.25139` | `0.28947` | `0.56857` | **`1.04 / 0.46`** | **`9.33`** |
| **J** | `evidence_plus_simulation` (`NEXUS-RECURSION`) | `0.34109 ± 0.05797` | `0.04553 ± 0.05336` | `0.20370` | `0.49695` | `0.25170` | `0.28275` | `0.56826` | **`1.00 / 0.46`** | **`8.67`** |
| **C_hyb** | `manual_rules` (`step-0 reservoir`) | `0.31362 ± 0.05168` | `0.02199 ± 0.02485` | `0.19483` | **`0.51458`** | `0.24880` | `0.28206` | `0.50116` | `10.63 / 2.83` | `62.42` |
| **G_hyb** | `online_only` UCB (`step-0 reservoir`) | `0.26759 ± 0.03849` | `0.00694 ± 0.01551` | `0.19753` | `0.49668` | `0.24880` | `0.25405` | `0.42364` | `11.88 / 4.50` | `46.83` |

*(Note: Multi-task post-lesion 3-arena closed-loop success rates (`1%–6%`) reflect compounding sequential action errors across 28 continuous physics ticks with lethal obstacle rims after three coordinate inversions plus a `90%` motor readout lesion; single-task closed-loop arena success is `53.9%–61.1%` pre-lesion and `37.4%–39.5%` post-recovery in Study B below.)*

### 3.2 Paired Contrasts & Holm-Bonferroni Correction (`n = 24`, $\alpha = 0.05$)

| Contrast (`I − Baseline`) | Action Acc $\bar{\Delta}$ (95% CI) | Action Raw $p$ / **Holm $p$** | W/T/L | Closed-Loop Success $\bar{\Delta}$ (95% CI) | Closed-Loop Raw $p$ / **Holm $p$** | Verdict |
|---|---|---|---|---|---|---|
| **`I − A` (`static`)** | **`+0.11019` (`[+0.0852, +0.1347]`)** | `0.00002` / **`0.00012`** | `23/0/1` | **`+0.02778` (`[+0.0100, +0.0463]`)** | `0.00644` / **`0.03220`** | **Significant (`2.6×` arena success)** |
| **`I − G_hyb` (`online_only`)** | **`+0.07654` (`[+0.0501, +0.1012]`)** | `0.00004` / **`0.00020`** | `21/0/3` | **`+0.03781` (`[+0.0208, +0.0559]`)** | `0.00036` / **`0.00216`** | **Significant (`6.4×` arena success)** |
| **`I − C_hyb` (`manual_rules`)** | **`+0.03052` (`[+0.0062, +0.0546]`)** | `0.02570` / `0.07710` | `13/0/11` | **`+0.02276` (`[+0.0062, +0.0409]`)** | `0.01872` / `0.07488` | Unadjusted $p < 0.03$, marginal after Holm; **`−85.0%` wasted steps** |
| **`I − B_hyb` (`random`)** | `-0.01987` (`[-0.0474, +0.0051]`) | `0.15964` / `0.31927` | `12/1/11` | `-0.00579` (`[-0.0262, +0.0143]`) | `0.57787` / `0.71815` | **Null accuracy; `−85.8%` wasted steps (`9.33` vs `65.92`)** |
| **`I − F_hyb` (`shuffled_evid`)** | `-0.00644` (`[-0.0281, +0.0157]`) | `0.58255` / `0.58255` | `7/7/10` | `-0.00887` (`[-0.0274, +0.0093]`) | `0.35907` / `0.71815` | **Genuine Null on 4-action linear-anchor substrate** |
| **`I − H` (`conv_reservoir_cl`)** | `-0.02307` (`[-0.0426, -0.0066]`) | `0.01556` / `0.06224` | `2/14/8` | `-0.01273` (`[-0.0266, -0.0008]`) | `0.07014` / `0.21042` | **Boundary Result: non-sig `-2.31 pp` drag (`14/24` exact ties)** |
| **`I − J` (`simulation`)** | `+0.00305` (`[-0.0174, +0.0206]`) | `0.77195` / — | `9/12/3` | `-0.00077` (`[-0.0143, +0.0100]`) | `0.91774` / — | **Equivalent (`9.33` vs `8.67` wasted steps)** |

### 3.3 Causal Diagnosis of the Cross-Substrate Boundary (`I` vs `H` and `F_hyb`)

Why did `Arm I` significantly beat `Arm H` (`+6.09 pp`, Holm $p = 0.0101$) and `Arm F_hyb` (`+4.57 pp`, Holm $p = 0.0194$) on 10-class optical digits, yet tie `Arm F_hyb` (`-0.64 pp`, $p = 0.58$) and finish `14` ties / `8` losses / `2` wins (`-2.31 pp`, Holm $p = 0.0622$) against `Arm H` on 4-action partial-observability sensorimotor control?

1. **Linear Fallback Ceiling (`60.80%`) + Task-2-Only Graft Calibration:** Inside `GraftedPathway`, the built-in `raw_anchor` is a `16 → 4` linear map whose accuracy ceiling on obstacle-detour rays is only `60.80%` (right at the `~60%` boundary quantified in Study B below). Moreover, when `Arm I` commits `graft_verified_specialist` during Phase 3 (`~10/24` seeds; on `14/24` seeds `Arm I` and `Arm H` tie identically), the graft head (`16 → 20 → 4`) is calibrated solely on Task-2 sensorimotor polarity while silencing `core_readout_gate` (`mean = 0.7708`), which reduces old-task (`Task 0/1`) retention from `0.6091` (`Arm H`) to `0.5686` (`Arm I`, `-4.06 pp`). By contrast, `Arm H` retrains its unlocked linear readout `V_out` directly on `50%` multi-task `reservoir` replay + `50%` Task-2 data.
2. **Low Diagnostic Trigger Rate Under 4-Class Reservoir Replay:** With `4` actions (`25%` chance baseline) and step-0 `reservoir` replay already holding retention at `60.9%`, Phases 0–2 rarely cross the `catastrophic_forgetting` trigger (`1.04` total attempted transactions per lifecycle), leaving little room for `Arm I` vs `Arm F_hyb` differentiation prior to Phase 3.
3. **Preserved Protective Value:** Even on this unfavourable linear-anchor substrate, `Arm I` decisively prevents online-bandit collapse (`I − G_hyb`: `+7.65 pp`, Holm $p = 0.00020$, `6.4×` closed-loop success), beats fixed networks (`I − A`: `+11.02 pp`, Holm $p = 0.00012$, `2.6×` closed-loop success), edges manual EWC/recompute rules (`+3.05 pp` acc, `+2.28 pp` closed-loop success, unadjusted $p < 0.03$), and slashes wasted adaptation steps by **`85.0%–85.8%`** relative to manual (`62.42`) and random (`65.92`) policies.

---

## 4. Study B — 24-Seed Auxiliary Verification-Channel Fidelity Sweep (`90% → 35%`)

To isolate whether common-mode TETHER-II recovery *does* work on partial-observability 2D sensorimotor control when paired with a **nonlinear** auxiliary verifier—and to map the exact breakdown threshold—we trained a `32`-neuron `AdaptiveConnectome` on Task-0 obstacle-detour navigation (`healthy_pre_acc = 0.66412`, `53.94%` closed-loop success; `95%` common-mode damaged acc `~0.250`) across all `24` seeds (`2001..2024`) and swept a calibrated nonlinear MLP auxiliary channel (`16 → 48 → 48 → 4` with controlled noise/flip injection) across 5 target tiers (`0.90, 0.70, 0.60, 0.50, 0.35`, yielding measured standalone test accuracies **`70.14% → 68.22% → 59.76% → 52.07% → 39.48%`** due to `sigma = 0.14` irreducible sensor noise).

We compared two `core_readout_gate` inhibition rules at threshold `0.45`:
- **`unweighted_gate`:** Silences `core_readout_gate = 0.0` when `mean(core_pred != anchor_pred) > 0.45`.
- **`confidence_weighted_gate`:** Silences `core_readout_gate = 0.0` only when `mean((core_pred != anchor_pred) & (anchor_conf > 0.72)) > 0.45`.

### 4.1 24-Seed Fidelity-Threshold & Gate Comparison Table

| Target Tier | Measured Anchor Acc | Gate Policy | Healthy Disagree | **False-Positive Inhibition Rate** | Healthy Post Acc (`Pre = 0.6641`) | Healthy Closed-Loop Success | Damaged Disagree | **True-Positive Inhibition Rate** | Damaged Post Acc | **Damaged Rel. Recovery $R$** | Damaged Closed-Loop Success |
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `0.90` | **`0.70139`** | `unweighted` | `0.2721` | **`0.0000` (`0/24`)** | **`0.69028`** | **`0.53935`** | `0.7113` | **`0.9583` (`23/24`)** | **`0.63912`** | **`0.94801`** | **`0.37384`** |
| `0.90` | **`0.70139`** | `conf_weighted` | `0.1094` | **`0.0000` (`0/24`)** | **`0.69028`** | **`0.53935`** | `0.4684` | `0.6667` (`16/24`) | `0.60509` | `0.86208` | `0.33102` |
| `0.70` | **`0.68218`** | `unweighted` | `0.2930` | **`0.0000` (`0/24`)** | **`0.68299`** | **`0.55671`** | `0.7165` | **`1.0000` (`24/24`)** | **`0.62743`** | **`0.91674`** | **`0.39468`** |
| `0.70` | **`0.68218`** | `conf_weighted` | `0.1364` | **`0.0000` (`0/24`)** | **`0.68299`** | **`0.55671`** | `0.4844` | `0.6250` (`15/24`) | `0.58657` | `0.81589` | `0.33565` |
| `0.60` | **`0.59757`** | `unweighted` | `0.3835` | `0.1667` (`4/24`) | `0.63576` | `0.50810` | `0.7240` | **`1.0000` (`24/24`)** | **`0.55799`** | **`0.74752`** | **`0.31482`** |
| `0.60` | **`0.59757`** | `conf_weighted` | `0.2441` | **`0.0000` (`0/24`)** | **`0.64086`** | **`0.51157`** | `0.5192` | `0.8750` (`21/24`) | `0.55197` | `0.73313` | `0.29977` |
| `0.50` | **`0.52072`** | `unweighted` | `0.4688` | **`0.6667` (`16/24`)** | `0.54792` | `0.36574` | `0.7298` | `1.0000` (`24/24`) | `0.48414` | `0.57382` | `0.20602` |
| `0.50` | **`0.52072`** | `conf_weighted` | `0.3493` | **`0.0417` (`1/24`)** | **`0.59780`** | **`0.42593`** | `0.5615` | **`1.0000` (`24/24`)** | **`0.48414`** | **`0.57382`** | **`0.20602`** |
| `0.35` | **`0.39479`** | `unweighted` | `0.6048` | `1.0000` (`24/24`) | `0.39595` | `0.05093` | `0.7324` | `1.0000` (`24/24`) | `0.37326` | `0.31057` | `0.03241` |
| `0.35` | **`0.39479`** | `conf_weighted` | `0.5208` | `0.9583` (`23/24`) | `0.40208` | `0.06250` | `0.6214` | `1.0000` (`24/24`) | `0.37326` | `0.31057` | `0.03241` |

### 4.2 Key Mechanistic Conclusions from the Fidelity Sweep

1. **Common-Mode Recovery (`> 91%`) Generalises to Nonlinear Sensorimotor Control When Anchor Fidelity $\ge 68\%$:** Even though **no `95%` linear shortcut exists**, a compact nonlinear auxiliary verifier scoring `68.2%–70.1%` achieves **`0.0%` (`0/24`) false-positive inhibition** on healthy connectomes (`53.9%–55.7%` closed-loop success) and **`95.8%–100.0%` true-positive inhibition** under common-mode failure (when *both* core and specialist heads emit unanimous fabricated actions), restoring **`91.67%–94.80%` relative functional recovery** (`37.4%–39.5%` closed-loop arena success vs `~3%` unrecovered).
2. **Exact False-Positive Breakdown Threshold for Unweighted Disagreement (`> 0.45`):**
   - **Safe Zone (`>= 68.2%` anchor accuracy, i.e., $\ge$ primary model accuracy `66.4%`):** `0.0%` false-positive silencing.
   - **Onset Boundary (`~59.8%` anchor accuracy — matching Study A's `60.8%` linear anchor!):** `16.7%` (`4/24`) false-positive silencing (`-2.84 pp` healthy accuracy).
   - **Failure Zone (`<= 52.1%` anchor accuracy):** `66.7%` (`16/24`) false-positive silencing at `52.1%` (`-11.62 pp` healthy accuracy; closed-loop success drops `53.9% → 36.6%`) and `100.0%` (`24/24`) at `39.5%` (`5.1%` closed-loop success).
3. **Confidence Weighting (`anchor_conf > 0.72`) Shifts the False-Positive Cliff from `60%` Down to `52%` With a Clean Sensitivity Trade-Off:**
   - At `59.8%` and `52.1%` anchor fidelity, confidence weighting slashes false-positive head silencing from `16.7% → 0.0%` and **`66.7% → 4.2%`** (`1/24`), preserving **`+4.99 pp` higher healthy accuracy** (`0.5978` vs `0.5479`) and **`+6.02 pp` higher closed-loop arena success** (`42.59%` vs `36.57%`) while retaining `100%` (`24/24`) damaged-head detection at `52.1%`.
   - Conversely, at high fidelity (`68.2%–70.1%`) on noisy continuous sensors (`sigma = 0.14`), fixed `> 0.72` confidence filtering is slightly conservative on true common-mode lesions (`62.5%–66.7%` sensitivity vs `95.8%–100%` unweighted, `R = 81.6%–86.2%` vs `91.7%–94.8%`), showing that threshold calibration should match the sensor noise floor.

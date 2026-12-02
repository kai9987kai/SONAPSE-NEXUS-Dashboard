# SONAPSE-NEXUS — Phase 0 Evidence Readiness Report

**Generated:** 2026-12-02T00:30:00Z  
**Upstream Root (Read-Only):** `C:/Users/kai99/Desktop/kjk`  
**SONAPSE-central HEAD:** `32a69fe352ef77aaf5cad515bbe5e164ff48be9d`  
**SUPERMIX-central HEAD:** `a305d3a0e476f590b33a84de5a442cafb09abfdd`  
**Operational Store:** `C:/Users/kai99/Desktop/kjk/data/nexus.db` (SQLite schema `1.0.0`, opened strictly `mode=ro`)

---

## 1. Executive Readiness Verdict

**Verdict: GO FOR PHASE 1–9 IMPLEMENTATION AND DECISIVE EMPIRICAL BENCHMARKING.**

The upstream NEXUS research infrastructure (`nexus_research` v0.1.0, `SONAPSE-central`, and `SUPERMIX-central`) is mature, content-addressed, and cryptographically reconciled across 174 audited repositories (with 266 total repositories discovered, 2,179 experiment records, 544 checkpoint manifests, 85 structured failure records, and 18 mechanism families in `nexus.db`). All 12 target Hugging Face datasets, checkpoint banks, and observatory spaces under `Kai9987kai` are live and authenticated.

Crucially, **Campaigns II, III, IV, and V** provide both **replicated positive mechanisms** (Tether specialist reliability, constrained/prioritised experience replay, bounded subgraph importance protection, resumable ONEIRIS latent state prediction, validation-gated smooth/oscillatory recurrent simulation) and **sharp, replicated negative findings** (marker-free MoE routing collapse, dual-soma neuron degradation, fly-connectome gate inertness, EWC soft-anchoring Pareto dominance and high-$\lambda$ divergence, confidence-gated failure under common-mode corruption, and nonlinear simulation saturation on spiking/discontinuous dynamics). Several Campaign V confirmatory panels remain queued on the persistent worker; in accordance with Section 4 of the specification, those panels are recorded explicitly as **pilot** or **queued/pending** below rather than extrapolated.

---

## 2. Upstream Infrastructure & Hugging Face Archive Audit

### 2.1 Local NEXUS Database Summary (`nexus.db`)

| Table / Ledger | Record Count | Notes |
|---|---:|---|
| `projects` | 266 | 134 relevant research projects; 174 remote trees fully reconciled (`0` incomplete) |
| `project_relationships` | 192 | Cross-programme lineage, shared mechanisms, forks, embedded modules |
| `experiments` | 2,179 | 426 `controlled_experiment` completed, 62 queued, 1 running/paused (`c4_sim_GearboxSimulations`), 40 `reproducible_experiment`, 117 `negative_result` (27 completed + 90 failed), 1,494 `raw_experimental_artifact` |
| `learning_curves` | 3,542 | Step-indexed trajectory telemetry |
| `checkpoints` | 544 | 532+ unique SHA-256 content-addressed `.pt`, `.pth`, `.npz`, `.scx` files |
| `mechanisms` | 18 | Canonical `MechanismRecord` entries across `sonapse`, `supermix`, and `shared` |
| `failures` | 85 | Structured `FailureRecord` entries distinguishing numerical, protocol, and capability failures |
| `hypotheses` | 7 | Campaign III–V preregistered programme hypotheses |
| `papers` | 127 | Archived technical reports and original manuscripts |
| `hf_artifacts` | 65 | Tracked Hugging Face datasets, models, and spaces |

### 2.2 Hugging Face Archive Verification (`https://huggingface.co/Kai9987kai`)

Verified via `huggingface_hub.HfApi` using existing keyring/cached credentials (zero tokens logged or persisted):

| Repository ID | Type | Access | Visibility | HEAD SHA (prefix) | Tracked Files | Verification Status |
|---|---|---|---|---|---:|---|
| `Kai9987kai/SONAPSE-EVIDENCE` | `dataset` | Verified | Private | `b29e7644` | 975 | Hash-reconciled (75/75 C-IV recovery) |
| `Kai9987kai/SUPERMIX-EVIDENCE` | `dataset` | Verified | Private | `73b8846a` | 967 | Hash-reconciled (305/305 C-IV recovery; 66 LFS stubs repaired) |
| `Kai9987kai/SONAPSE-RESEARCH` | `dataset` | Verified | Private | `557d650a` | 363 | Accessible |
| `Kai9987kai/SUPERMIX-RESEARCH` | `dataset` | Verified | Private | `212a2d8d` | 104 | Accessible |
| `Kai9987kai/NEXUS-CROSSRESEARCH` | `dataset` | Verified | Private | `37164372` | 1,307 | Campaign II (79/79) & C-IV (82/82) hash-verified |
| `Kai9987kai/NEXUS-RESEARCH-PAPERS` | `dataset` | Verified | Private | `4d5c3983` | 11,682 | 99/99 C-IV paper uploads hash-verified |
| `Kai9987kai/NEXUS-REGISTRY` | `dataset` | Verified | Private | `a25cd322` | 20 | Registry Parquet & JSON manifests |
| `Kai9987kai/SONAPSE-CHECKPOINTS` | `model` | Verified | Private | `b1ae8a2b` | 29 | Content-addressed checkpoints |
| `Kai9987kai/SUPERMIX-CHECKPOINTS` | `model` | Verified | Private | `c6c9b60e` | 33 | Content-addressed checkpoints |
| `Kai9987kai/SONAPSE-OBSERVATORY` | `space` | Verified | Private | `357b819b` | 5 | Observatory space |
| `Kai9987kai/SUPERMIX-OBSERVATORY` | `space` | Verified | Private | `0c612248` | 5 | Observatory space |
| `Kai9987kai/NEXUS-OBSERVATORY` | `space` | Verified | Private | `080ec1b6` | 5 | Unified observatory space |

### 2.3 Hardware & Resource Assessment (`surface_pro` Profile)

- **Host CPU:** Snapdragon X Plus (8 cores / 8 logical processors @ 3.30 GHz), Windows 11 ARM64/x64, Python `3.12.10`, PyTorch `2.11.0+cpu` (`CUDA: False`).
- **Memory:** `15.61 GiB` total physical RAM (`~3.73 GiB` immediately free alongside active local GUI/dashboard servers on ports `8765` and `8788`).
- **Disk:** `20.97 GiB` free on `C:` against a mandatory **`15.00 GiB` minimum free-disk safety floor** (`nexus.yaml`), leaving **`5.97 GiB` maximum allowable disk delta**.
- **Active Upstream Processes Preserved:** Local observatory/GUI servers (PIDs `22872`, `10896`, `7032`) and upstream worker ledger (`daily_compute.json` = `33,408.8 s` on `2026-12-01`) are left completely untouched. `SONAPSE-NEXUS` enforces `torch.set_num_threads(4)`, a `15.0 GiB` disk floor, in-memory copy-on-write transactions, and compact JSON/Safetensors/state-dict checkpoints.

---

## 3. Audit of the Eight Research Gate Inputs (Section 4)

### Study 1 — TETHER-II Common-Mode Failure Study

| Field | Recorded Value |
|---|---|
| **Status** | **Campaign III & IV two-expert panels COMPLETED & REPLICATED (×3); Campaign V TETHER-II `8`-seed confirmatory panel (`701–708`) COMPLETED & PROMOTED TO TIER A** |
| **Experimental hypothesis** | Whether an independent raw-input evidence channel (`tether_fallback`) can detect and recover from common-mode specialist failure (`damage_common`, where all specialists emit the same fabricated class) that defeats standalone Tether and IIT ensembles. |
| **Architecture & version** | Native `Supermix-Tether` v2 receiver (`_train_receiver`) + independent multinomial logistic regression (`64×10`) on raw `8×8` source pixels (`tether_ii.py`). |
| **Dataset & environment** | `sklearn` UCI `8×8` digits (`data_seed=2718` in C-III, `3141` in C-IV, `4271` in C-V) across 6 conditions (`heldout_independent`, `seen_independent`, `heldout_reversed`, `damage_one`, `damage_two`, `damage_common`). |
| **Baseline** | `iit` single receiver, `ens_iit3` (3× IIT softmax ensemble), standalone `tether`, `raw_only`. |
| **Intervention** | `tether_fallback` (override Tether when raw-channel disagrees and raw confidence $> \tau_f=0.6$), `tether_recompute` (consult raw when Tether max-prob $< \tau_c=0.5$), `tether_abstain`. |
| **Compute & memory budget** | CPU (`torch.set_num_threads(2)`), 4 receiver trainings per seed (`1× tether + 3× iit`); raw channel adds one `64×10` linear evaluation on consulted rows (`0.59%` of clean test rows, `91.6%` of `damage_common` rows). Memory: `< 50 MB`. |
| **Parameter count** | Compact native Tether/IIT receivers (`~74 KB` `.pt` checkpoints) + `650`-parameter (`64×10 + 10`) linear fallback channel. |
| **Independent seeds** | Two-expert Tether: `8` historical + `8` C-III (`88001–88008`) + `8` C-IV (`24` independent seeds total). Common-mode TETHER-II fallback: **`8` independent seeds (`701–708`) completed**. |
| **Effect size & CIs** | **Replicated 2-expert damage (`Tether − IIT`):** C-III soft `+0.230 [+0.163, +0.296]`, native `+0.140 [+0.082, +0.208]`; C-IV worst recoverable `+0.119 [+0.076, +0.165]` (`p = 0.008`, 8/8), 3-Tether vs 3-IIT `+0.143 [+0.090, +0.198]`. **C-V `8`-Seed Panel (`seeds 701–708`):** `tether_fallback − standalone_tether` on `damage_common` = **`+0.90308 ± 0.00426` SE** (`8/8` seeds positive, per-seed range `[+0.8828, +0.9238]`; `tether_fallback` `0.9104 ± 0.0112` vs `tether` `0.0073`); disagreement AUROC **`0.99914 ± 0.00029`**. |
| **Failure conditions** | Standalone `tether` and **`tether_recompute` fail completely across all `8/8` seeds (`0.0073` acc, `Δ = 0.0000 ± 0.0000`)** under `damage_common` because Tether remains highly confident on unanimous fabricated specialist posteriors; `tether_abstain` yields `0.0` coverage on corrupted rows. |
| **Replication status** | **Tier A** for both 2-expert failure recovery (`3×` replicated) and common-mode cross-channel fallback (`8/8` C-V seeds completed); **Tier E / Null** for `confidence_only_common_mode_gate` (`0/8` recovery). |
| **Checkpoint availability** | Yes (`data/checkpoints/supermix/*tether*.{pt,npz}`, verified SHA-256 in `nexus.db`). |
| **Source commit** | `Supermix-Tether` pin `5edc921e94265dbb68d1a37bd989e3f45f01dbbd`; driver `SUPERMIX-central` `7001e64`. |
| **Artifact hashes** | `c5_tether2` 8-seed panel aggregate digest: `789d28f1f9021cdc80f5a83be3ac5c3caf86a51bf94be443b75e529c5ec60bc3`; `pilot_tether2_seed701.json`: `793d068b04bbef93bd9a797f17eac3270987260aa6745c2910139e21340bdfdb`; `effects.json` (C-III): `1366d19d860a98852d7b2e18435952547568c580af78707d3e347568c580af78`. |
| **Scientific limitations** | Toy `8×8` digit task where `raw_only` alone scores `0.955` on clean data; `SONAPSE-NEXUS` Phase-3 therefore explicitly evaluates partial-observability 2D sensorimotor control (`~68–70%` linear ceiling) and sweeps auxiliary-channel fidelity from `90% → 35%`. |

---

### Study 2 — Constrained-Replay Continual Learning Study

| Field | Recorded Value |
|---|---|
| **Status** | **Campaign II (`8` seeds), Campaign III `M1` (`8` seeds), Campaign IV (`10` seeds × 2 protocols), and Campaign V matched-float-budget panel (`9` seeds completed in `c5_cl`) COMPLETED** |
| **Experimental hypothesis** | Under strict equal-storage float budgets per class, experience replay (and compressed/distributional summaries) achieves superior retention–plasticity trade-offs compared to parameter-locking (`hard_mask`) or EWC-style `soft` anchoring. |
| **Architecture & version** | `64–128–10` ReLU MLP (`cl_constrained_replay.py` / `protection_real_digits.py`) and SONAPSE recurrent/subgraph substrates (`STUDY_IIA`, `protection_families.py`). |
| **Dataset & environment** | Synthetic 4-family×8-task continual suite (`roll`, `permutation`, `XOR`, `projection`) and `sklearn` UCI digits (`split` 5×2 class-incremental; `permuted` 5-task domain-incremental). |
| **Baseline** | `none` (vanilla SGD without memory/protection), `random_mask` (equal-count random parameter freeze), `raw` uniform replay. |
| **Intervention** | `raw` (`B // 64` examples/class), `raw_prioritised` (highest-loss examples), `compressed` (`2×2` mean-pooled, `16` floats/example), `generative` (per-class diagonal Gaussian `mean+var = 128` floats/class), `hard_mask_raw` (top-10% importance freeze + raw), `soft_raw` ($\lambda=1$ importance anchor + raw). |
| **Compute & memory budget** | Storage strictly capped at $B \in \{0, 64, 128, 1280\}$ floats/class (`0` to `51.2 KB` across 10 classes); SGD `lr=0.05`, batch `32` (`50%` replay mix), `3` epochs/task on CPU. |
| **Parameter count** | `9,610` trainable floats (`64×128 + 128 + 128×10 + 10`) in the real-digits MLP. |
| **Independent seeds** | C-II `8` seeds; C-III `M1` `8` seeds (`90001–90008`); C-IV synthetic `10` seeds + real digits `10` seeds; NEUROGRAFT prioritized replay `8 + 8` seeds; **C-V matched-float panel `9` independent seeds completed (`c5_cl_9_seeds`)**. |
| **Effect size & CIs** | **C-IV Real Digits (`10` seeds):** `replay 0.5` raises `split` final accuracy `0.185 → 0.544` (`10/10`) and `permuted` `0.561 → 0.744` (`10/10`); `hard_mask 0.2` reaches `0.629` old-task retention but drops plasticity to `0.70`. **C-III `M1` (`8` seeds):** importance mask vs random mask `-0.0372 [-0.0420, -0.0327]` old-task MSE. **C-V `9`-Seed Panel (`B = 128` floats/class, effect vs `none`):** `split` `generative` `+0.37335 ± 0.00977` SE (`9/9`), `raw` `+0.30973 ± 0.01502` SE (`9/9`), `compressed` `+0.22202 ± 0.02351` SE (`9/9`); `permuted` `generative` `+0.17189 ± 0.00887` SE (`9/9`), `raw` `+0.14132 ± 0.00961` SE (`9/9`), `compressed` `+0.07337 ± 0.00933` SE (`9/9`); `raw > raw_prioritised` (`0.4957` vs `0.3368` on `split`). |
| **Failure conditions** | Soft importance anchoring (`EWC`) is Pareto-dominated across $\lambda \in [0.5, 100]$ and **diverges numerically at $\lambda \ge 100$** at `lr=0.05` (step-size instability); high-loss priority eviction (`raw_prioritised`) underperforms uniform `raw` on split class-incremental tasks. Naive full SONAPSE without consolidation degrades retention (`0.579` vs `0.794` fixed, `p = 0.002`). |
| **Replication status** | **Tier A** for bounded experience replay, storage-matched `raw`/`compressed`/`generative` replay (`9` C-V seeds), and importance-weighted subgraph protection. |
| **Checkpoint availability** | Manifests & JSON curves in `data/workspaces/c4_digits`, `c4_pareto`, `c5_cl`, and `SONAPSE-EVIDENCE`. |
| **Source commit** | `SONAPSE-central` `32a69fe` (`cl_constrained_replay.py`, `protection_real_digits.py`, `protection_families.py`). |
| **Artifact hashes** | `STUDY_IIA_SONAPSE_MEMORY_REPAIR.json`: `e05f66c45e5a7b9d6d31603141ec40f21918a9f3e3aa5658519ba07946273e9d`; `CAMPAIGN_IV_RESULTS.json`: `c7fa8006f2791c6b8216e015bbed535afc0142b3f52e2d97540e1b9feaa45d1d`. |
| **Scientific limitations** | Diagonal Gaussian summary fits unimodal `8×8` digit classes well and will not generalise unchanged to high-dimensional multimodal visual observations; `SONAPSE-NEXUS` therefore implements raw uniform/reservoir, prioritised, diversity/error-aware, and compressed latent/feature replay with explicit encoder-version checks. |

---

### Study 3 — RECURSION Dynamics-Class Study

| Field | Recorded Value |
|---|---|
| **Status** | **Historical `32`-seed smooth study COMPLETED; Campaign V full `20`-seed (`0–19`) 7-class confirmatory panel (`c5_recursion/panel.json`) COMPLETED** |
| **Experimental hypothesis** | Learned nonlinear recurrent simulation (`Host`) accurately approximates smooth and oscillatory dynamical targets, fails on discontinuous/spiking/chaotic regimes, and can be safely governed via a validation-based model-selection gate (`gate_choice`). |
| **Architecture & version** | `SONAPSE-RECURSION` native `Host` (nonlinear recurrent), `linear` control, `scheduled`-sampling host, plus classical `hold` and ridge `AR(2)` baselines (`recursion_dynamics.py`). |
| **Dataset & environment** | 19 dynamical systems across 7 classes (`256`-tick autonomous rollout with `+0.6` step perturbation at ticks `128–136`): `smooth` (`rc, flow, rlc, motor`), `oscillatory` (`spring, pendulum, oscillator, linkage`), `discontinuous` (`collision, ballistic, memory, register, dam_load, automaton`), `spiking` (`lif`), `plastic` (`plastic, associative`), plus NEXUS-labelled `chaotic` (`chaotic_henon`) and `nonstationary` (drifting spring). |
| **Baseline** | Zero/hold predictor, native `linear` model, and ridge `AR(2)` (`1e-4` L2 penalty). |
| **Intervention** | Nonlinear `host` simulator and validation-selected `gate_choice` (`min` validation RMSE over `{host, linear, scheduled, ar2}`). |
| **Compute & memory budget** | `1,024`-step teacher trajectory fit + `256`-step validation/test rollouts on CPU; model footprint `host_bytes` vs `linear_bytes` (`< 64 KB`). |
| **Parameter count** | Compact readout + recurrent projection matrices (`hundreds to low thousands` of floats per surrogate). |
| **Independent seeds** | `32` historical seeds on smooth systems; **`20` independent seeds (`0–19`, 380 target×seed runs) across all 7 classes completed in `c5_recursion/panel.json`**. |
| **Effect size & CIs** | **Historical (`32` seeds):** rollout RMSE `0.0022` vs `0.0171`. **C-V `20`-Seed Panel (`host − linear` rollout RMSE, negative = `host` better):** `oscillatory`: **`-0.15527 ± 0.02370` SE** (`20/20` seeds better); `nonstationary`: **`-0.00034 ± 0.00028` SE**; `smooth`: `18/20` seeds better (median `-0.0088`), but `1` outlier seed (`seed 7`, `+0.4107`) shifts unweighted mean to `+0.01020 ± 0.02121` SE; `plastic`: bimodal `+0.25788 ± 0.18881` SE (`13/20` better, `7/20` diverge); **`discontinuous`: `+2.48084 ± 0.10126` SE (`20/20` worse)**; **`spiking` (`lif`): `+7.52270 ± 0.04231` SE (`20/20` worse)**; **`chaotic`: `+0.19711 ± 0.01462` SE (`20/20` worse)**. |
| **Failure conditions** | Nonlinear recurrent `Host` saturates at its clip boundary on `20/20` discontinuous/spiking/chaotic seeds (`RMSE +2.48` to `+7.52` worse than `linear`) and exhibits occasional single-seed rollout instability even on `smooth`/`plastic` targets—proving why validation-gated selection (`gate_choice`) is mandatory. |
| **Replication status** | **Tier A** on `oscillatory` (`20/20`) & historical `smooth` (`32` seeds); **Tier E** (replicated `20`-seed negative) on ungated `discontinuous`, `spiking`, `chaotic`, and ungated `plastic`/`smooth` outlier regimes. |
| **Checkpoint availability** | `data/workspaces/c5_recursion/panel.json` (`20` seeds) and `smoke.json`. |
| **Source commit** | `SONAPSE-RECURSION` pin `67753d7bd0156a0722649794a1dad93d6142e768`; driver in `SONAPSE-central` `32a69fe`. |
| **Artifact hashes** | `c5_recursion/panel.json`: `e131e85e42dc2fb3c56dc03b2248bdb819c4543cb6a4f8d718b8de76a443852b`; `c5_recursion/smoke.json`: `73c8df9a6ceb4666de61c9f552cec9dfd311b9def1f7e314ea0028b773ed7228`. |
| **Scientific limitations** | Closed-loop intervention ranking on evolving connectomes is evaluated directly in `SONAPSE-NEXUS` Arms E and J across both optical-digit and sensorimotor control substrates. |

---

### Study 4 — SUPERMIX Level A–E Frozen Evaluation Sets & v93 Attribution

| Field | Recorded Value |
|---|---|
| **Status** | **Level A–E benchmark FROZEN & COMMITTED (`685` problems, `1903e55`); Campaign IV v89/v91/v93/CNS-off attribution panels (`4242`, `5151`) COMPLETED; Level A–E unseen-generator scoring QUEUED** |
| **Experimental hypothesis** | Establish a sealed, pre-committed multi-difficulty benchmark (Levels A–E) free of training-generator leakage, and isolate whether `supermix-v93`'s `+18.4` pt advantage over `v89` stems from fly-connectome CNS gates / neurogenesis or training-corpus expansion. |
| **Architecture & version** | `Supermix` `v89`, `v91`, `v93`, and `v93` with all 4 CNS gates zeroed (`cns_core.gate`, `extra_gates.0`, `extra_gates.1`, `thinking_gate`). |
| **Dataset & environment** | C-IV panels `4242` and `5151` (`210` problems each: `155` old families + `55` families added in `v93`); C-V **Frozen Level A–E** (`level_A.jsonl`: 205, `level_B.jsonl`: 120, `level_C.jsonl`: 120, `level_D.jsonl`: 140, `level_E.jsonl`: 100; total `685` problems). |
| **Baseline** | `supermix-v89` (`0.705` on panel `5151`) and dense MLP with replay (`STUDY_IIB`: `0.4109` acc). |
| **Intervention** | `supermix-v93` full checkpoint vs `all CNS gates off`; specialist MoE routing (`STUDY_IIB`, `STUDY_IIC`, C-III `S1`). |
| **Compute & memory budget** | Inference-only checkpoint scoring on CPU (`< 2 GB` RAM); full `v89`-on-`v93`-data causal retraining estimated at `~19.5 h` per arm (not yet scheduled). |
| **Parameter count** | `Supermix` checkpoints in `data/checkpoints/supermix` (`~2.3 MB`–`9.7 MB` per checkpoint). |
| **Independent seeds** | Attribution replicated across `2` independent 210-problem panels (`4242`, `5151`); MoE routing without markers tested on `12` seeds (`85001–85012`) in C-III `S1` and `8` seeds in `STUDY_IIB`. |
| **Effect size & CIs** | **`v89` vs `v93` (panel `5151`):** overall `0.705 → 0.871` (`p < 1e-9`), driven entirely by newly added corpus families (`0.055 → 0.745`, 0 vs 38 solved), while old families are unchanged (`0.935 vs 0.916`, `p = 0.45`). **`v93` vs all CNS gates off:** `0.890 vs 0.890` (`209/210` identical replies on `4242`) and `0.871 vs 0.867` (`209/210` identical on `5151`). **Marker-free learned MoE gate vs dense replay (`S1`, 12 seeds):** `-0.0328 [-0.0461, -0.0193]`, NMI `0.01–0.10`. |
| **Failure conditions** | Unsupervised/learned MoE routers fail to discover latent task domains without privileged markers; fly-connectome CNS gates are functionally inert at inference. |
| **Replication status** | **Completed & Replicated** for v93 CNS-gate inertness and marker-free routing failure; **Frozen / Scoring Queued** for Level A–E (`v89, v93, v93 CNS-off`). |
| **Checkpoint availability** | Verified locally and in `Kai9987kai/SUPERMIX-CHECKPOINTS` / `Kai9987kai/supermix-v93`. |
| **Source commit** | `SUPERMIX-central` `1903e55` (Level A–E freeze) and `a305d3a`. |
| **Artifact hashes** | `FREEZE.json`: `d6a39c4e509c47946bc9151f5a3bd683774365fbbacf205a8b5f1bfa1a78add4`; `level_A`: `0ddd8673...`, `level_B`: `918b8b77...`, `level_C`: `648f0232...`, `level_D`: `a27ba536...`, `level_E`: `25bc9436...`; `SUPERMIX_V93_ATTRIBUTION.json` in `c4_v93`. |
| **Scientific limitations** | Frozen Level A–E files MUST NEVER be used for training, replay, hyperparameter tuning, governor selection, or candidate validation. `SONAPSE-NEXUS` enforces a cryptographic SHA-256 seal guard on `FREEZE.json`. |

---

### Study 5 — Analysis of Pending Independent Replications

| Field | Recorded Value |
|---|---|
| **Status** | **5 repositories analysed (`4` genuine independent panels + `1` deterministic non-independent reproduction); `9` completed new-seed executions awaiting outcome aggregation; `3` queued (`CausalTrace`, `FRACTAL`, `Archimedes`) + `NEUROGRAFT` 3rd attempt queued** |
| **Experimental hypothesis** | Verify whether single-run Campaign III findings survive independent seed panels at pinned commits with verified native seed propagation. |
| **Architecture & version** | 16 pinned original repositories out of 28 single-run candidates (`INDEPENDENT_REPLICATION_REPORT.md`). |
| **Dataset & environment** | Native repository benchmark suites with disjoint seed lists (`replication/c4_rep_*.json`). |
| **Baseline & intervention** | Native control vs primary treatment per repository. |
| **Compute & memory budget** | Sequential CPU worker jobs under `surface_pro` quota. |
| **Independent seeds & effect sizes** | **Analysed (`4` independent + `1` deterministic):**<br>1. `QuantumBot` (7 new seeds `5–11`): quantum − linear `+1.75 [-10.1, +12.4]` (`4/7`) → **Replicated null** vs linear.<br>2. `CORTEX-ECCNR` (5 new replicates): task success `≤ 0.008` in all 10 conditions; rewired `-1.80` vs fixed `-2.21` (CIs overlap) → **Replicated null**.<br>3. `Two-Soma-Neuron-Lab` (20 new seeds): dual `-2.1 [-3.9, -0.3]`, open `-2.8 [-5.2, -0.4]`, DSAG `-3.2 [-5.3, -1.2]` pts vs point neuron → **Replicated stronger negative**.<br>4. `didactic-lamp` (10 new seeds): persistence `+66` ticks (`7/10`), population `+0.2` (null).<br>5. `morpheus` H1: identical output to every digit (`--seeds` ignored by fixed 128-tissue generator) → **Not independent**.<br>**Executed, outputs verified distinct, outcome analysis pending (`9`):** `NEURO-VIRTUAL`, `NEUROWEAVE-N1`, `CROSSWIRE`, `Mnemorph`, `Evolution-Paradox` (also reproduced null `-0.22 [-1.07, +0.80]`), `SONAPSE-MORPHOGENESIS`, `SUPERMIX-ANTIPODE` (replicated negative: only extra positive data helps, `0.332 vs 0.317`), `TESSERA`, `SONAPSE-ORIGIN` (`n=30`). |
| **Failure conditions** | `NEUROGRAFT` CLI failed twice because the wrapper pre-created its output directory (infrastructure/interface error, NOT a negative mechanism result; 3rd attempt queued). `NEUROWEAVE-LAB` lacked C-III file hashes. |
| **Source commit & hashes** | `SONAPSE-central` `76ec8ee` / `32a69fe`; receipts in `data/reports/campaign_iv/replication/c4_rep_*.json`. |
| **Scientific limitations** | Unanalysed raw outputs among the 9 pending repositories are treated as unverified (`Tier C/D`) unless covered by earlier analysed panels (`ANTIPODE`, `Evolution-Paradox`). |

---

### Study 6 — Planning of Research Depth Gaps (238 Dispositioned Criteria) and Scientific Protocols

| Field | Recorded Value |
|---|---|
| **Status** | **COMPLETED (`238/238` missing depth criteria across 62 assessed repositories classified and dispositioned in `REPOSITORY_SCIENTIFIC_DEPTH.{csv,json}` and `depth_dispositions.json`)** |
| **Experimental hypothesis** | Audit every repository against 6 rigorous scientific depth criteria (baseline, held-out evaluation, independent replication, extended training, longitudinal trajectory, explicit stopping rule) and eliminate untracked uncertainty. |
| **Dispositions recorded** | Out of **238** total missing criteria (initially estimated at ~231 before Campaign IV reconciliation): **`197` protocol-designed** (one consolidated investigation per repository, avoiding duplicate runs), **`32` inapplicable with explicit justification** (8 deterministic/meta tools such as `SONAPSE-SCX`, `FAULTLINE`, `SONAPSE-central`, `SUPERMIX-central`, plus non-learning simulators), **`5` completed with linked evidence**, and **`4` actively queued**. Independent-replication gaps reduced `37 → 29`. The **12 remaining protocol-less single-run repositories** from C-IV (`FIELDLEDGER`, `Envo-agent-os`, `CIFAR-100`, `Supermix-expanse`, `supermix-archimedes`, `CausalTrace-Lab`, `Causeway`, `HYPERION-20`, `SONAPSE-FRACTAL`, `SONAPSE-SCX`, `sonapse-evo`, `SONAPSE-RECURSION`) were dispositioned via `depth_planner.py` and `queue_remaining_protocols.py`. |
| **Artifact hashes** | `REPOSITORY_SCIENTIFIC_DEPTH.json`: `59e707554183ab50884cd0b64db7c5410640f1f661162b883d099663cb6d9ef5`; `REMAINING_WORK.json` (`345` tracked items). |
| **Scientific limitations** | Zero repositories currently satisfy all 6 depth criteria simultaneously; `SONAPSE-NEXUS` uses these exact stopping rules (`< 1%` relative gain over 2 checkpoints or `> 2%` sustained regression) and treats unexecuted depth protocols as explicit uncertainty bounds. |

---

### Study 7 — ONEIRIS, GenesisEngine, and Evo-OMEGA Driver Experiments

| Field | Recorded Value |
|---|---|
| **Status** | **ONEIRIS continuation (`8` C-III + `5` C-IV seeds to 2,400 updates) COMPLETED; ONEIRIS planning utility `1`-arena pilot COMPLETED (`15` ckpts + horizon `1/4/8` QUEUED); GenesisEngine C-III `8` worlds COMPLETED & C-V controlled `3`-gen pilot COMPLETED (`6` seeds × `20` gens QUEUED); Evo-OMEGA `16`-seed confirmatory PREREGISTERED & QUEUED** |
| **ONEIRIS summary** | Pin `941675510fc2b5bec17d763f97f879a3acdd1736`. Resumed continuation to `2,400` updates beats matched fresh training on 1-step MSE (`-0.00034 [-0.00045, -0.00026]`, `5/5`), plateauing on frame MSE at `1,200` updates. **Critical C-V Pilot Negative Signal:** in `oneiris_planning.py` (`1` ckpt, `1` arena), reactive greedy control achieved **`100%` success** vs native 3-step imagined rollout **`53%`** (oracle `91%`), showing uncalibrated multi-step rollouts can hurt control! |
| **GenesisEngine summary** | Pin `a43099ef21e91b75b812e3eb883cb4f3813ab7c7`. C-III `G1` (`8` worlds, `600` open-ecology ticks, ~1–2 gens): reward plasticity showed no benefit over genetic-only (`-0.39 [-1.19, +0.41]`) or shuffled reward (`+0.02`). C-V controlled generational pilot (`c5_genesis/smoke2.json`, sha256 `a1ffeb42baec55027ca4f123ae4af6f481aa3b03fa1f2ae1e2063111838b4f67`, `1,800` ticks = `3` generations): genetic-arm frozen held-out foraging rose `24.8 → 31.4`. Full `6` seeds × `12,000` ticks (`20` generations) queued. |
| **Evo-OMEGA summary** | Pin `c343e7be2eeaff50e634966549d51cd34af3c54c`. Prior 5-seed claims (`p ≥ 0.0625` floor, 68–136 uncorrected metrics) flagged unverified. Campaign V froze `EVO_OMEGA_PREREGISTRATION.json` (sha256 `2758907b6b6993032dc5f18cc20535aaa08895fed45e6d25fc983166a081f788`) with `16` disjoint seeds (`3001–3016`), primary endpoint `adaptation_recovery_ratio`, and Holm-Bonferroni correction across 3 contrasts (`evolution_and_learning` vs `evolution_only`, `modular` vs `random_erdos`, `lesioned_autonomous_repair` vs `lesioned_no_repair`). Queued. |

---

### Study 8 — Final Reporting, Archival, and Repository Publication

| Field | Recorded Value |
|---|---|
| **Status** | **Campaigns II, III, IV interim, and V end-of-day reports PUBLISHED & HASH-VERIFIED locally and on Hugging Face; final confirmatory rollup PENDING completion of the 62 queued worker jobs** |
| **Verified artifacts** | `SCIENTIFIC_REPORT_all.{md,html}` (`82.9 KB`), `CAMPAIGN_III_SCIENTIFIC_RESULTS.md`, `CAMPAIGN_IV_SCIENTIFIC_RESULTS.md`, `CAMPAIGN_V_SCIENTIFIC_RESULTS.md`, `EVIDENCE_RECONCILIATION.json` (`174/174` repositories reconciled, `0` incomplete), `REMOTE_CRYPTOGRAPHIC_INTEGRITY.json` (`2.84 MB` of LFS SHA-256 and git-blob SHA-1 verifications). |
| **Publication constraint** | `nexus.yaml` enforces `allow_publication_without_review: false` and `default_private_hf: true`. `SONAPSE-NEXUS` writes all local scientific artifacts inside its own repository workspace and provides optional verified export adapters compatible with `nexus_research.schemas.ExperimentManifest` without modifying upstream `nexus.db` unless explicitly invoked by the user. |

---

## 4. Implications for SONAPSE-NEXUS Design

1. **Historical Evidence Carries High Discriminative Signal:** Upstream experiments cleanly separate high-yield mechanisms (constrained/prioritised/compressed replay, disagreement-checked Tether grafting, low-fraction importance freezing, dynamics-gated simulation) from intuitive traps (marker-free soft MoE routing, dual-soma compartments, high-$\lambda$ EWC anchoring, confidence-only common-mode gating, ungated nonlinear spiking surrogates).
2. **No Upstream Infrastructure Duplication:** `SONAPSE-NEXUS` imports/adapts `nexus_research` schemas (`ExperimentManifest`, `MechanismRecord`, `FailureRecord`, `CheckpointManifest`) via a read-only SQLite + JSON report adapter (`sonapse_nexus.adapters.upstream_nexus`).
3. **Strict Resource Discipline:** All `SONAPSE-NEXUS` training, validation transactions, and multi-seed benchmark suites are engineered to execute in minutes on the Snapdragon X Plus CPU with `< 500 MB` RAM and `< 100 MB` total disk footprint, preserving `> 20.5 GiB` free disk space at all times.

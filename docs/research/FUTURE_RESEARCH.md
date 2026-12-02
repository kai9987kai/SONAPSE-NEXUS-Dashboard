# SONAPSE-NEXUS — Future Research Directions & Prioritised Next Experiments

**Date:** 2026-12-02  

---

## 1. Single Highest-Priority Next Experiment

**Ingest Completed Campaign V Multi-Seed Panels & Test Cross-Substrate Evidence Transfer on Unseen Continual Vision/Control Tasks (`CIFAR-100` / `ONEIRIS` Arena Suite):**

Once the active upstream NEXUS worker finishes its 62 queued jobs—specifically the preregistered `16`-seed `Evo-OMEGA` lesion-repair study, the `7`-seed `TETHER-II` common-mode panel, the `10`-seed matched-float constrained-replay panel, and the `20`-seed `RECURSION` dynamics panel—re-run `nexus-agent build-evidence-index` and evaluate whether upgrading those `Tier B` pilot priors to `Tier A` multi-seed posteriors measurably reduces `NEXUS-GOVERNOR` predictive uncertainty $\sigma(a \mid s)$ and improves intervention acceptance precision on a **held-out non-digit substrate** (e.g., continual 2D embodied control with partial observability).

---

## 2. Targeted Follow-Up Investigations (Ordered by Uncertainty Reduction)

1. **Common-Mode Failure Without Clean Raw-Input Shortcuts:**
   - In `TETHER-II` and `SONAPSE-NEXUS` Environment C, raw `8×8` linear anchors easily separate digits. Test disagreement-triggered recovery on tasks where the auxiliary verification channel has *substantially lower* standalone accuracy (`~50–65%`, e.g., coarse spatial energy or temporal consistency invariant) to establish the minimum auxiliary channel fidelity required for reliable common-mode detection.
2. **Causal Isolation of Neurogenesis vs Data Coverage (`Supermix v89` on `v93` Corpus):**
   - Upstream Campaign IV showed `supermix-v93`'s `+18.4` pt jump over `v89` is concentrated on 11 newly added corpus task families while its 4 CNS fly-connectome gates are inert (`209/210` identical outputs). Executing the `v89` fixed architecture on the exact `v93` corpus mix remains essential before crediting layer/expert neurogenesis in large specialist models.
3. **Closed-Loop Amortised Cost of Internal Simulation (`Arm E` vs `Arm D`):**
   - Quantify the exact regime boundary (candidate adaptation cost $C_{\text{adapt}}$ vs surrogate dry-run cost $C_{\text{sim}}$) where `NEXUS-RECURSION` pre-screening saves net wall-clock compute. When empirical candidate rollbacks are cheap (`< 15` gradient steps), direct transactional validation (`Arm D`) is already fast; simulation pre-screening is expected to yield net compute savings primarily when candidate fine-tuning costs `10^2–10^4` steps.
4. **Contextual Bandit Meta-Learning Over Larger Cross-Repository Corpora:**
   - Expand `UpstreamNexusAdapter` as the `197` designed depth-gap protocols execute, testing hierarchical Empirical Bayes shrinkage across `(architecture_family, failure_type)` clusters once `> 200` independent multi-seed comparative contrasts share standardised holdout units.

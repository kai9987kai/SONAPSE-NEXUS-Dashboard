"""NEXUS-DIAGNOSTICS: Functional failure detection and causal ablation probes."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from pydantic import BaseModel, Field
import torch
import torch.nn.functional as F

from sonapse_nexus.core.connectome import AdaptiveConnectome


class DiagnosticEvent(BaseModel):
    step: int
    primary_failure: str
    secondary_failures: List[str] = Field(default_factory=list)
    confidence: float
    severity: float
    metrics: Dict[str, float] = Field(default_factory=dict)
    causal_attributions: Dict[str, float] = Field(default_factory=dict)
    recommended_actions: List[str] = Field(default_factory=list)


class SystemStateDescriptor(BaseModel):
    step: int
    architecture_family: str = "modular_recurrent"
    task_family: str = "continual_learning"
    primary_failure: str = "healthy"
    dynamics_regime: str = "smooth"
    current_val_acc: float = 0.0
    old_task_retention: float = 1.0
    forgetting_gap: float = 0.0
    pre_damage_acc: Optional[float] = None
    damage_drop: float = 0.0
    common_mode_disagreement: float = 0.0
    spectral_radius: float = 0.0
    effective_rank_ratio: float = 1.0
    dead_neuron_fraction: float = 0.0
    grad_norm: float = 0.0
    parameter_count: int = 0
    memory_floats_used: int = 0
    diagnostic_confidence: float = 0.5


class DiagnosticsEngine:
    """Monitors functional health and runs counterfactual causal lesion probes on validation data."""

    def __init__(self) -> None:
        self.peak_task_acc: Dict[int, float] = {}
        self.latest_task_acc: Dict[int, float] = {}
        self.recent_losses: List[float] = []
        self.recent_grad_norms: List[float] = []
        self.pre_damage_reference_acc: Optional[float] = None
        self.damage_active: bool = False
        self.damage_mode: Optional[str] = None
        self.history: List[DiagnosticEvent] = []

    def record_step(self, loss: float, grad_norm: float) -> None:
        self.recent_losses.append(float(loss))
        self.recent_grad_norms.append(float(grad_norm))
        if len(self.recent_losses) > 50:
            self.recent_losses.pop(0)
            self.recent_grad_norms.pop(0)

    def update_task_validation(self, task_accs: Dict[int, float]) -> None:
        for tid, acc in task_accs.items():
            self.latest_task_acc[tid] = float(acc)
            if not self.damage_active:
                self.peak_task_acc[tid] = max(self.peak_task_acc.get(tid, 0.0), float(acc))

    def notify_damage_event(self, pre_acc: float, mode: str) -> None:
        self.pre_damage_reference_acc = float(pre_acc)
        self.damage_active = True
        self.damage_mode = mode

    def clear_damage_flag_if_recovered(self, current_acc: float) -> None:
        if self.damage_active and self.pre_damage_reference_acc is not None:
            if current_acc >= 0.85 * self.pre_damage_reference_acc:
                self.damage_active = False

    @staticmethod
    def compute_spectral_radius(model: AdaptiveConnectome) -> float:
        with torch.no_grad():
            W = (model.W_rec * model.adj_mask).detach().cpu().numpy()
            if W.size == 0:
                return 0.0
            eigvals = np.linalg.eigvals(W)
            return float(np.max(np.abs(eigvals)))

    @staticmethod
    def compute_effective_rank_ratio(latents: torch.Tensor) -> float:
        with torch.no_grad():
            if latents.ndim != 2 or latents.shape[0] < 4:
                return 1.0
            centered = latents - latents.mean(dim=0, keepdim=True)
            svals = torch.linalg.svdvals(centered)
            p = svals.pow(2)
            total = float(p.sum().item())
            if total <= 1e-12:
                return 0.0
            p = p / total
            eff_rank = float(1.0 / (p.pow(2).sum().item() + 1e-12))
            max_rank = float(min(latents.shape[0], latents.shape[1]))
            return float(np.clip(eff_rank / max(1.0, max_rank), 0.0, 1.0))

    def causal_region_ablation(
        self, model: AdaptiveConnectome, x_val: torch.Tensor, y_val: torch.Tensor
    ) -> Dict[str, float]:
        """Counterfactually silences each neural region to measure true causal loss delta."""
        was_training = model.training
        model.eval()
        attributions: Dict[str, float] = {}
        with torch.no_grad():
            base_logits = model(x_val)
            base_loss = float(F.cross_entropy(base_logits, y_val).item())
            orig_gain = model.neuron_gain.clone()
            for r_idx in range(model.num_regions):
                reg_id = f"reg_{r_idx}"
                mask = torch.tensor(
                    [0.0 if (n.region_id == reg_id) else 1.0 for n in model.metadata.neurons],
                    device=orig_gain.device,
                    dtype=orig_gain.dtype,
                )
                model.neuron_gain.copy_(orig_gain * mask)
                ablated_logits = model(x_val)
                ablated_loss = float(F.cross_entropy(ablated_logits, y_val).item())
                # Positive causal_delta => region actively reduces task loss; negative => region is corrupted/harmful!
                attributions[reg_id] = round(ablated_loss - base_loss, 5)
            model.neuron_gain.copy_(orig_gain)
        if was_training:
            model.train()
        return attributions

    def diagnose(
        self,
        step: int,
        model: AdaptiveConnectome,
        current_task_id: int,
        val_batches: Dict[int, Tuple[torch.Tensor, torch.Tensor]],
        task_family: str = "continual_learning",
        memory_floats_used: int = 0,
        raw_anchor_probs: Optional[torch.Tensor] = None,
    ) -> Tuple[DiagnosticEvent, SystemStateDescriptor]:
        """Evaluates validation state + causal probes and classifies primary computational weakness."""
        was_training = model.training
        model.eval()

        task_accs: Dict[int, float] = {}
        cur_latents: Optional[torch.Tensor] = None
        graft_disagree = 0.0
        common_mode_disagree = 0.0
        numerical_diverged = False

        with torch.no_grad():
            for tid, (xv, yv) in val_batches.items():
                logits, tele = model.forward_with_telemetry(xv)
                if not torch.isfinite(logits).all():
                    numerical_diverged = True
                    task_accs[tid] = 0.0
                    continue
                preds = logits.argmax(dim=-1)
                task_accs[tid] = float((preds == yv).float().mean().item())
                if tid == current_task_id:
                    cur_latents = tele["latent"]
                    graft_disagree = float(tele["graft_disagreement"])
                    if raw_anchor_probs is not None and len(raw_anchor_probs) == len(xv):
                        # Cross-channel disagreement (TETHER-II insight: detects common-mode corruption at 0.999 AUROC)
                        common_mode_disagree = float((preds != raw_anchor_probs.argmax(dim=-1)).float().mean().item())

        if was_training:
            model.train()

        self.update_task_validation(task_accs)
        cur_acc = task_accs.get(current_task_id, 0.0)
        old_tids = [t for t in task_accs if t < current_task_id]
        if old_tids:
            forgetting_gaps = [max(0.0, self.peak_task_acc.get(t, task_accs[t]) - task_accs[t]) for t in old_tids]
            mean_forgetting = float(np.mean(forgetting_gaps))
            old_retention = float(
                np.mean(
                    [
                        task_accs[t] / max(0.05, self.peak_task_acc.get(t, max(0.05, task_accs[t])))
                        for t in old_tids
                    ]
                )
            )
        else:
            mean_forgetting = 0.0
            old_retention = 1.0

        spec_radius = self.compute_spectral_radius(model)
        eff_rank = self.compute_effective_rank_ratio(cur_latents) if cur_latents is not None else 1.0
        dead_frac = float(model.last_diagnostics_cache.get("dead_neuron_fraction", 0.0))
        mean_grad = float(np.mean(self.recent_grad_norms[-10:])) if self.recent_grad_norms else 0.0

        causal_attr: Dict[str, float] = {}
        if current_task_id in val_batches and not numerical_diverged:
            xv_c, yv_c = val_batches[current_task_id]
            causal_attr = self.causal_region_ablation(model, xv_c[:64], yv_c[:64])

        damage_drop = 0.0
        if self.damage_active and self.pre_damage_reference_acc is not None:
            damage_drop = max(0.0, self.pre_damage_reference_acc - cur_acc)

        harmful_region = any(v < -0.08 for v in causal_attr.values())
        disagree_signal = max(graft_disagree, common_mode_disagree)

        # Classify primary failure mode using empirical signals + causal attributions
        secondary: List[str] = []
        primary = "healthy"
        confidence = 0.80
        severity = 0.0
        recs: List[str] = ["no_op"]

        if numerical_diverged or (not np.isfinite(mean_grad)) or mean_grad > 25.0 or spec_radius > 2.2:
            primary = "unstable_recurrent_dynamics"
            confidence = 0.95
            severity = 0.95
            recs = ["stabilise_dynamics_and_lr", "restore_checkpoint"]
        elif (self.damage_active and self.damage_mode == "common_mode") or (disagree_signal > 0.45 and cur_acc < 0.55):
            primary = "common_mode_failure"
            confidence = 0.92
            severity = max(0.75, damage_drop)
            recs = ["graft_verified_specialist"]
        elif (self.damage_active and damage_drop > 0.12) or harmful_region:
            primary = "correlated_module_failure"
            confidence = 0.88
            severity = max(0.55, damage_drop)
            recs = ["graft_verified_specialist", "add_function_preserving_neurons"]
        elif len(old_tids) > 0 and mean_forgetting > 0.14:
            primary = "catastrophic_forgetting"
            confidence = min(0.95, 0.65 + mean_forgetting)
            severity = mean_forgetting
            recs = ["activate_memory_replay", "freeze_important_subgraph"]
        elif cur_acc < 0.72 and (eff_rank < 0.38 or dead_frac > 0.30 or model.hidden_dim < 36):
            primary = "insufficient_capacity"
            confidence = 0.76
            severity = max(0.25, 0.80 - cur_acc)
            recs = ["add_function_preserving_neurons", "add_connections"]
        elif dead_frac > 0.45 or (model.active_synapse_count() > 0.85 * (model.hidden_dim**2) and cur_acc > 0.82):
            primary = "redundant_pathways"
            confidence = 0.70
            severity = 0.25
            recs = ["prune_connections", "no_op"]

        if len(old_tids) > 0 and mean_forgetting > 0.12 and primary != "catastrophic_forgetting":
            secondary.append("catastrophic_forgetting")

        dyn_regime = "oscillatory" if model.dynamics_type == "damped_oscillatory" else "smooth"
        state = SystemStateDescriptor(
            step=step,
            architecture_family="modular_specialist" if len(model.grafts) > 0 else "modular_recurrent",
            task_family=task_family,
            primary_failure=primary,
            dynamics_regime=dyn_regime,
            current_val_acc=round(cur_acc, 5),
            old_task_retention=round(min(1.2, old_retention), 5),
            forgetting_gap=round(mean_forgetting, 5),
            pre_damage_acc=self.pre_damage_reference_acc,
            damage_drop=round(damage_drop, 5),
            common_mode_disagreement=round(disagree_signal, 5),
            spectral_radius=round(spec_radius, 5),
            effective_rank_ratio=round(eff_rank, 5),
            dead_neuron_fraction=round(dead_frac, 5),
            grad_norm=round(mean_grad, 5),
            parameter_count=model.parameter_count(),
            memory_floats_used=memory_floats_used,
            diagnostic_confidence=round(confidence, 4),
        )
        event = DiagnosticEvent(
            step=step,
            primary_failure=primary,
            secondary_failures=secondary,
            confidence=round(confidence, 4),
            severity=round(severity, 4),
            metrics={
                "current_val_acc": round(cur_acc, 5),
                "old_task_retention": round(old_retention, 5),
                "forgetting_gap": round(mean_forgetting, 5),
                "damage_drop": round(damage_drop, 5),
                "disagreement": round(disagree_signal, 5),
                "spectral_radius": round(spec_radius, 5),
                "effective_rank_ratio": round(eff_rank, 5),
            },
            causal_attributions=causal_attr,
            recommended_actions=recs,
        )
        self.history.append(event)
        return event, state

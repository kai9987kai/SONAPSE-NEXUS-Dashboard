"""NEXUS-SPECIALISTS: SUPERMIX-compatible specialist routing with confidence calibration."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F


class SpecialistExpert(nn.Module):
    def __init__(self, capability: str, input_dim: int, hidden_dim: int, output_dim: int) -> None:
        super().__init__()
        self.capability = capability
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, output_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class SpecialistRouter(nn.Module):
    """Supports explicit routing, confidence-aware top-k routing, and marker-free soft routing (negative control)."""

    def __init__(
        self,
        input_dim: int = 64,
        hidden_dim: int = 24,
        output_dim: int = 10,
        num_specialists: int = 3,
        routing_mode: str = "confidence_calibrated",
        max_active_specialists: int = 2,
    ) -> None:
        super().__init__()
        self.routing_mode = routing_mode
        self.max_active_specialists = max(1, int(max_active_specialists))
        caps = ["spatial_pattern", "parity_symbolic", "sequence_magnitude"]
        self.experts = nn.ModuleList(
            [
                SpecialistExpert(caps[i % len(caps)], input_dim, hidden_dim, output_dim)
                for i in range(num_specialists)
            ]
        )
        self.soft_gate = nn.Linear(input_dim, num_specialists)
        # Lightweight prototype anchors per expert for calibrated input-affinity matching
        self.register_buffer("prototypes", torch.zeros(num_specialists, input_dim))
        self.register_buffer("prototype_counts", torch.zeros(num_specialists))

    def update_prototype(self, expert_idx: int, x_batch: torch.Tensor) -> None:
        with torch.no_grad():
            mean_x = x_batch.mean(dim=0)
            c = float(self.prototype_counts[expert_idx].item())
            self.prototypes[expert_idx] = (c * self.prototypes[expert_idx] + mean_x) / (c + 1.0)
            self.prototype_counts[expert_idx] += 1.0

    def forward(
        self, x: torch.Tensor, explicit_expert_id: Optional[int] = None
    ) -> Tuple[torch.Tensor, Dict[str, float]]:
        expert_logits = torch.stack([e(x) for e in self.experts], dim=1)  # (B, E, C)

        if self.routing_mode == "explicit" and explicit_expert_id is not None:
            eid = int(explicit_expert_id) % len(self.experts)
            return expert_logits[:, eid, :], {"active_fraction": 1.0 / len(self.experts)}

        if self.routing_mode == "marker_free_soft":
            # Uncalibrated soft router without domain markers (Campaign II/III S1 negative control)
            w = F.softmax(self.soft_gate(x), dim=-1).unsqueeze(-1)
            ent = float(-(w.squeeze(-1) * (w.squeeze(-1) + 1e-8).log()).sum(dim=-1).mean().item())
            return (w * expert_logits).sum(dim=1), {"gate_entropy": ent, "active_fraction": 1.0}

        # Default: prototype-distance + predictive margin confidence-aware top-k selection
        dists = torch.cdist(x, self.prototypes)  # (B, E)
        affinity = F.softmax(-2.5 * dists, dim=-1)
        probs = F.softmax(expert_logits, dim=-1)
        top2 = torch.topk(probs, k=min(2, probs.shape[-1]), dim=-1).values
        margin = top2[..., 0] - top2[..., 1]  # (B, E)
        combined = F.softmax(2.0 * affinity + 1.5 * margin, dim=-1)

        k = min(self.max_active_specialists, len(self.experts))
        topk_vals, topk_idx = torch.topk(combined, k=k, dim=-1)
        mask = torch.zeros_like(combined).scatter(1, topk_idx, topk_vals)
        mask = mask / (mask.sum(dim=-1, keepdim=True) + 1e-8)
        out = (mask.unsqueeze(-1) * expert_logits).sum(dim=1)
        return out, {"active_fraction": float(k / len(self.experts))}

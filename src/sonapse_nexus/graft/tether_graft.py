"""NEXUS-GRAFT: Tether specialist grafting, interface calibration, and common-mode resilience."""

from __future__ import annotations

from typing import Dict, Optional, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from sonapse_nexus.core.connectome import (
    AdaptiveConnectome,
    GraftedPathway,
    GraftProvenanceRecord,
)
from sonapse_nexus.resources.budget import ResourceLedger


class PretrainedDonorBank:
    """Provides small trained donor modules while strictly accounting their historical training steps."""

    def __init__(self, input_dim: int = 64, hidden_dim: int = 20, output_dim: int = 10, seed: int = 1337) -> None:
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim
        self.seed = seed
        self._cached_donor: Optional[Tuple[nn.Linear, nn.Linear, nn.Linear, int]] = None

    def get_or_fit_donor(
        self, x_train: torch.Tensor, y_train: torch.Tensor, donor_steps: int = 35
    ) -> Tuple[nn.Linear, nn.Linear, nn.Linear, int]:
        if self._cached_donor is not None:
            return self._cached_donor
        torch.manual_seed(self.seed)
        l1 = nn.Linear(self.input_dim, self.hidden_dim)
        l2 = nn.Linear(self.hidden_dim, self.output_dim)
        raw_anchor = nn.Linear(self.input_dim, self.output_dim)
        opt = torch.optim.Adam(list(l1.parameters()) + list(l2.parameters()) + list(raw_anchor.parameters()), lr=0.04)
        n = len(x_train)
        rng = np.random.default_rng(self.seed)
        for _ in range(donor_steps):
            idx = rng.choice(n, size=min(64, n), replace=False)
            xb, yb = x_train[idx], y_train[idx]
            opt.zero_grad()
            loss = F.cross_entropy(l2(F.relu(l1(xb))), yb) + F.cross_entropy(raw_anchor(xb), yb)
            loss.backward()
            opt.step()
        self._cached_donor = (l1, l2, raw_anchor, donor_steps)
        return self._cached_donor


def validate_graft_compatibility(
    model: AdaptiveConnectome, x_sample: torch.Tensor, graft: GraftedPathway
) -> Tuple[bool, str]:
    """Validates input/output shapes, numerical finiteness, and logit scale alignment."""
    if x_sample.shape[-1] != model.input_dim:
        return False, f"input_dim_mismatch({x_sample.shape[-1]} != {model.input_dim})"
    with torch.no_grad():
        g_logits, _ = graft.forward_logits(x_sample[:8])
        if g_logits.shape[-1] != model.output_dim:
            return False, f"output_dim_mismatch({g_logits.shape[-1]} != {model.output_dim})"
        if not torch.isfinite(g_logits).all():
            return False, "non_finite_graft_outputs"
        std_val = float(g_logits.std().item())
        if std_val > 50.0:
            return False, f"logit_norm_explosion(std={std_val:.2f})"
    return True, "compatible"


def apply_verified_tether_graft(
    model: AdaptiveConnectome,
    x_adapt: torch.Tensor,
    y_adapt: torch.Tensor,
    ledger: ResourceLedger,
    step: int = 0,
    adapt_steps: int = 14,
    tau_fallback: float = 0.60,
    donor_bank: Optional[PretrainedDonorBank] = None,
    inhibit_corrupted_core: bool = True,
) -> Tuple[AdaptiveConnectome, int]:
    """Attaches a calibrated specialist graft with TETHER-II raw-anchor disagreement fallback.

    When ``inhibit_corrupted_core`` is True and cross-channel disagreement between the existing core readout
    and the calibrated input anchor exceeds 0.45, ``core_readout_gate`` is zeroed so fabricated core logits
    do not contaminate the repaired prediction pathway.
    """
    graft_id = f"graft_tether_{len(model.grafts)}"
    ghid = min(24, max(12, model.hidden_dim // 2))
    pathway = GraftedPathway(
        graft_id=graft_id,
        input_dim=model.input_dim,
        hidden_dim=ghid,
        output_dim=model.output_dim,
        mechanism="tether_ii_cross_channel_fallback",
        use_disagreement_fallback=True,
        tau_fallback=tau_fallback,
        scale_init=1.5,
    )

    donor_steps_charged = 0
    if donor_bank is not None:
        l1, l2, anchor, d_steps = donor_bank.get_or_fit_donor(x_adapt, y_adapt)
        with torch.no_grad():
            if l1.weight.shape == pathway.proj_in.weight.shape:
                pathway.proj_in.load_state_dict(l1.state_dict())
                pathway.proj_out.load_state_dict(l2.state_dict())
            pathway.raw_anchor.load_state_dict(anchor.state_dict())
        donor_steps_charged = d_steps
        ledger.record_donor_pretraining(d_steps)

    # Calibrate interface & raw anchor on available current/replay adaptation batch
    opt = torch.optim.Adam(pathway.parameters(), lr=0.035)
    n = len(x_adapt)
    rng = np.random.default_rng(step + 17)
    spent = 0
    for _ in range(adapt_steps):
        if ledger.remaining_adaptation_steps() <= 0:
            break
        idx = rng.choice(n, size=min(32, n), replace=(n < 32))
        xb, yb = x_adapt[idx], y_adapt[idx]
        opt.zero_grad()
        h = F.relu(pathway.proj_in(xb))
        loss = F.cross_entropy(pathway.proj_out(h), yb) + F.cross_entropy(pathway.raw_anchor(xb), yb)
        loss.backward()
        opt.step()
        ledger.record_adaptation_step(1)
        spent += 1

    ok, reason = validate_graft_compatibility(model, x_adapt, pathway)
    if not ok:
        raise ValueError(f"Graft compatibility failed: {reason}")

    # Measure empirical disagreement between existing core readout and calibrated input anchor
    with torch.no_grad():
        x_check = x_adapt[:64]
        h_core, _ = model.encode_latent(x_check, stateful=False)
        core_preds = F.linear(h_core, model.V_out, model.b_out).argmax(dim=-1)
        anchor_preds = pathway.raw_anchor(x_check).argmax(dim=-1)
        core_disagree = float((core_preds != anchor_preds).float().mean().item())

        if inhibit_corrupted_core and core_disagree > 0.45:
            # Confirmed common-mode / severe readout corruption: fully silence damaged readout head
            model.core_readout_gate.fill_(0.0)
            # Boost graft blend weight to unity since core readout is silenced
            pathway.blend_logit.fill_(4.0)
        else:
            model.core_readout_gate.fill_(0.5)
            model.V_out.mul_(0.5)

    model.grafts[graft_id] = pathway
    model.metadata.graft_provenance.append(
        GraftProvenanceRecord(
            graft_id=graft_id,
            mechanism="tether_ii_cross_channel_fallback",
            source_description=(
                "Calibrated specialist + raw-pixel fallback (corrupted core inhibited)"
                if (inhibit_corrupted_core and core_disagree > 0.45)
                else "Calibrated specialist + raw-pixel fallback (0.5 additive blend)"
            ),
            attached_step=step,
            donor_pretrain_steps=donor_steps_charged,
            has_disagreement_fallback=True,
            tau_fallback=tau_fallback,
        )
    )
    return model, spent


def apply_uncalibrated_direct_graft(
    model: AdaptiveConnectome,
    step: int = 0,
    seed: int = 99,
) -> Tuple[AdaptiveConnectome, int]:
    """ODDITY-LAB control: transplants dimension-compatible weights with permuted class semantics."""
    gen = torch.Generator().manual_seed(int(seed + step))
    graft_id = f"graft_raw_{len(model.grafts)}"
    ghid = min(24, max(12, model.hidden_dim // 2))
    pathway = GraftedPathway(
        graft_id=graft_id,
        input_dim=model.input_dim,
        hidden_dim=ghid,
        output_dim=model.output_dim,
        mechanism="unvalidated_direct_grafting",
        use_disagreement_fallback=False,
        scale_init=2.0,
    )
    with torch.no_grad():
        pathway.proj_out.weight.copy_(torch.randn_like(pathway.proj_out.weight, generator=gen) * 1.8)
    model.grafts[graft_id] = pathway
    model.metadata.graft_provenance.append(
        GraftProvenanceRecord(
            graft_id=graft_id,
            mechanism="unvalidated_direct_grafting",
            source_description="Dimension-matched uncalibrated transplant",
            attached_step=step,
            donor_pretrain_steps=0,
            has_disagreement_fallback=False,
        )
    )
    return model, 0


def inject_connectome_damage(
    model: AdaptiveConnectome,
    mode: str = "correlated_module_failure",
    severity: float = 0.70,
    seed: int = 777,
) -> Dict[str, float]:
    """Controlled lesion injector for Environment C & resilience benchmarks."""
    rng = np.random.default_rng(int(seed))
    with torch.no_grad():
        if mode == "random_synapse_lesion":
            keep = torch.tensor(
                (rng.random((model.hidden_dim, model.hidden_dim)) >= severity).astype(np.float32),
                device=model.adj_mask.device,
            )
            model.adj_mask.mul_(keep)
        elif mode == "region_failure":
            # Silence two-thirds of regions
            for i, n in enumerate(model.metadata.neurons):
                if n.region_id != "reg_0":
                    model.neuron_gain[i] = 0.0
            model.V_out.mul_(-0.4)
        elif mode == "correlated_module_failure":
            # Flip/corrupt primary readout & recurrent block
            perm = torch.tensor(rng.permutation(model.output_dim), device=model.V_out.device)
            model.V_out.copy_(model.V_out[perm] * -0.85)
            for g in model.grafts.values():
                if isinstance(g, GraftedPathway):
                    g.corrupted_mode = "noisy"
        elif mode == "common_mode_failure":
            # Unanimous high-confidence wrong class fabrication across core and specialist heads!
            fab_cls = int(rng.integers(0, model.output_dim))
            model.V_out.zero_()
            model.b_out.fill_(-4.0)
            model.b_out[fab_cls] = 6.0
            for g in model.grafts.values():
                if isinstance(g, GraftedPathway):
                    g.corrupted_mode = "common_mode"
                    g.fabricated_class = fab_cls
        else:
            raise ValueError(f"Unknown damage mode '{mode}'")
    return {"mode_code": 1.0, "severity": float(severity)}

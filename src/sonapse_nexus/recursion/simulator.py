"""NEXUS-RECURSION: Dynamics-gated internal neural simulator and candidate pre-screener."""

from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

import numpy as np
import torch
import torch.nn.functional as F

from sonapse_nexus.core.connectome import AdaptiveConnectome
from sonapse_nexus.diagnostics.engine import DiagnosticsEngine
from sonapse_nexus.genesis.plasticity import (
    expand_neurons_function_preserving,
    prune_unimportant_connections,
)
from sonapse_nexus.graft.tether_graft import apply_uncalibrated_direct_graft
from sonapse_nexus.resources.budget import ResourceLedger


class NonlinearHostSurrogate:
    """Compact learned nonlinear recurrent surrogate with clipping (mirrors SONAPSE-RECURSION Host)."""

    def __init__(self, state_dim: int, hidden_dim: int = 16, seed: int = 0) -> None:
        rng = np.random.default_rng(seed)
        self.W_in = rng.normal(0.0, 0.5 / np.sqrt(state_dim + 2), size=(state_dim + 2, hidden_dim))
        self.W_hh = rng.normal(0.0, 0.35 / np.sqrt(hidden_dim), size=(hidden_dim, hidden_dim))
        self.readout = np.zeros((hidden_dim + state_dim + 2, state_dim))
        self.hidden_dim = hidden_dim

    def fit(self, states: np.ndarray, drives: np.ndarray) -> None:
        # Teacher-forced reservoir/recurrent readout ridge fit
        T, D = states.shape[0] - 1, states.shape[1]
        h = np.zeros(self.hidden_dim)
        feats = []
        for t in range(T):
            inp = np.concatenate([states[t], [drives[t], 1.0]])
            h = np.tanh(inp @ self.W_in + h @ self.W_hh)
            feats.append(np.concatenate([h, inp]))
        X = np.asarray(feats)
        Y = states[1:]
        reg = 1e-3 * np.eye(X.shape[1])
        self.readout = np.linalg.solve(X.T @ X + reg, X.T @ Y)

    def rollout(self, init_state: np.ndarray, drives: np.ndarray, clip: float = 6.0) -> np.ndarray:
        cur = init_state.copy()
        h = np.zeros(self.hidden_dim)
        out = []
        for d in drives:
            inp = np.concatenate([cur, [d, 1.0]])
            h = np.tanh(inp @ self.W_in + h @ self.W_hh)
            feat = np.concatenate([h, inp])
            # Nonlinear readout without linear damping can saturate on discontinuous/spiking jumps
            nxt = np.clip(feat @ self.readout + 0.08 * np.sinh(np.clip(cur, -3.5, 3.5)), -clip, clip)
            cur = nxt
            out.append(cur)
        return np.asarray(out)


class LinearAR2Surrogate:
    """Classical reduced-order ridge AR(2) surrogate."""

    def __init__(self) -> None:
        self.W: Optional[np.ndarray] = None

    def fit(self, states: np.ndarray, drives: np.ndarray) -> None:
        Xa = np.hstack([states[1:-1], states[:-2], drives[1:, None], np.ones((len(drives) - 1, 1))])
        Ya = states[2:]
        self.W = np.linalg.solve(Xa.T @ Xa + 1e-3 * np.eye(Xa.shape[1]), Xa.T @ Ya)

    def rollout(self, init_state: np.ndarray, drives: np.ndarray, clip: float = 6.0) -> np.ndarray:
        assert self.W is not None
        prev, cur = init_state.copy(), init_state.copy()
        out = []
        for d in drives:
            nxt = np.clip(np.concatenate([cur, prev, [d, 1.0]]) @ self.W, -clip, clip)
            prev, cur = cur, nxt
            out.append(cur)
        return np.asarray(out)


class InternalDynamicsSimulator:
    """NEXUS-RECURSION: Validates surrogate dynamics class and pre-screens candidate interventions."""

    def __init__(self, max_simulation_steps: int = 64, max_recursion_depth: int = 1) -> None:
        self.max_simulation_steps = int(max_simulation_steps)
        self.max_recursion_depth = int(max_recursion_depth)
        self._active_depth = 0

    def benchmark_surrogates_on_system(
        self,
        step_fn,
        state_dim: int,
        seed: int = 0,
        horizon: int = 96,
    ) -> Dict[str, Any]:
        """Compares Nonlinear Host, Linear AR(2), Hold, and Validation-Gated Selection on unseen drives."""
        rng_tr = np.random.default_rng(seed + 101)
        rng_val = np.random.default_rng(seed + 202)
        rng_te = np.random.default_rng(seed + 303)

        def _gen_drive(r: np.random.Generator, n: int, step_shock: bool = False) -> np.ndarray:
            t = np.linspace(0, 4 * np.pi, n)
            d = 0.5 * np.sin(t) + 0.25 * r.normal(size=n)
            if step_shock:
                d[n // 2 : n // 2 + 8] += 0.65
            return d

        def _true_roll(drives: np.ndarray) -> np.ndarray:
            s = np.zeros(state_dim)
            traj = [s.copy()]
            for dv in drives:
                s = step_fn(s, float(dv))
                traj.append(s.copy())
            return np.asarray(traj)

        tr_d = _gen_drive(rng_tr, 160)
        tr_s = _true_roll(tr_d)

        host = NonlinearHostSurrogate(state_dim=state_dim, seed=seed)
        host.fit(tr_s, tr_d)
        ar2 = LinearAR2Surrogate()
        ar2.fit(tr_s, tr_d)

        scores: Dict[str, Dict[str, float]] = {}
        for split_name, drv in (
            ("val", _gen_drive(rng_val, horizon)),
            ("test", _gen_drive(rng_te, horizon, step_shock=True)),
        ):
            truth = _true_roll(drv)[1:]
            init = np.zeros(state_dim)
            p_host = host.rollout(init, drv)
            p_ar2 = ar2.rollout(init, drv)
            p_hold = np.zeros_like(truth)
            scores[split_name] = {
                "host": float(np.sqrt(np.mean((p_host - truth) ** 2))),
                "ar2": float(np.sqrt(np.mean((p_ar2 - truth) ** 2))),
                "hold": float(np.sqrt(np.mean((p_hold - truth) ** 2))),
            }

        gate_choice = min(("host", "ar2", "hold"), key=lambda k: scores["val"][k])
        return {
            "seed": seed,
            "val_rmse": scores["val"],
            "test_rmse": scores["test"],
            "gate_choice": gate_choice,
            "gate_test_rmse": scores["test"][gate_choice],
        }

    def evaluate_candidate_dynamics(
        self,
        model: AdaptiveConnectome,
        action: str,
        val_probe: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
        ledger: Optional[ResourceLedger] = None,
    ) -> Dict[str, Any]:
        """Lightweight internal dry-run of structural stability & immediate representation drift (Arm E)."""
        if self._active_depth >= self.max_recursion_depth or val_probe is None:
            return {"trusted": False, "stable": True, "predicted_stability_gain": 0.0}

        self._active_depth += 1
        try:
            xv, yv = val_probe
            xv_s, yv_s = xv[:24], yv[:24]
            with torch.no_grad():
                base_logits, _ = model.forward_with_telemetry(xv_s)
                base_loss = float(F.cross_entropy(base_logits, yv_s).item())

            # Construct lightweight shadow clone for zero-step structural consequence preview
            shadow = model.clone_deep()
            if action == "uncalibrated_direct_graft":
                apply_uncalibrated_direct_graft(shadow, step=0)
            elif action == "enable_dual_soma":
                shadow.dual_soma_enabled = True
            elif action == "add_function_preserving_neurons":
                expand_neurons_function_preserving(shadow, num_new=8, max_neurons=96)
            elif action == "prune_connections":
                prune_unimportant_connections(shadow, fraction=0.15)
            elif action == "stabilise_dynamics_and_lr":
                with torch.no_grad():
                    shadow.W_rec.mul_(0.7)

            with torch.no_grad():
                cand_logits, tele = shadow.forward_with_telemetry(xv_s)
                if ledger is not None:
                    ledger.record_simulation_steps(shadow.recurrent_ticks)
                if not torch.isfinite(cand_logits).all():
                    return {"trusted": True, "stable": False, "predicted_stability_gain": -0.50}
                cand_loss = float(F.cross_entropy(cand_logits, yv_s).item())
                spec = DiagnosticsEngine.compute_spectral_radius(shadow)
                stable = bool(spec <= 2.2 and cand_loss < base_loss + 0.75)
                gain = float(np.clip(base_loss - cand_loss, -0.40, 0.40))
                return {
                    "trusted": True,
                    "stable": stable,
                    "spectral_radius": round(spec, 4),
                    "predicted_stability_gain": round(gain, 5),
                }
        finally:
            self._active_depth = max(0, self._active_depth - 1)

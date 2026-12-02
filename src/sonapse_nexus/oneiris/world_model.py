"""NEXUS-ONEIRIS: Action-conditioned latent predictive world model with uncertainty gating."""

from __future__ import annotations

import time
from typing import Dict, List, Tuple

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


class LatentWorldModel(nn.Module):
    """z_{t+1} = f_theta(z_t, a_t, h_t) with dual-head disagreement uncertainty."""

    def __init__(self, obs_dim: int = 8, num_actions: int = 4, latent_dim: int = 16, seed: int = 42) -> None:
        super().__init__()
        torch.manual_seed(int(seed))
        self.obs_dim = int(obs_dim)
        self.num_actions = int(num_actions)
        self.latent_dim = int(latent_dim)

        self.encoder = nn.Sequential(nn.Linear(self.obs_dim, self.latent_dim), nn.Tanh())
        self.decoder = nn.Linear(self.latent_dim, self.obs_dim)
        self.reward_head = nn.Linear(self.latent_dim + self.num_actions, 1)
        # Two transition heads to quantify epistemic rollout disagreement
        in_d = self.latent_dim + self.num_actions
        self.trans_a = nn.Sequential(nn.Linear(in_d, 24), nn.ReLU(), nn.Linear(24, self.latent_dim))
        self.trans_b = nn.Sequential(nn.Linear(in_d, 24), nn.Tanh(), nn.Linear(24, self.latent_dim))
        self.updates_completed: int = 0

    def encode(self, obs: torch.Tensor) -> torch.Tensor:
        return self.encoder(obs)

    def step_latent(self, z: torch.Tensor, action_onehot: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        inp = torch.cat([z, action_onehot], dim=-1)
        za = z + 0.5 * self.trans_a(inp)
        zb = z + 0.5 * self.trans_b(inp)
        z_next = 0.5 * (za + zb)
        unc = (za - zb).pow(2).mean(dim=-1)
        r_pred = self.reward_head(inp).squeeze(-1)
        return z_next, r_pred, unc

    def rollout(self, obs0: torch.Tensor, action_seq: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Multi-step latent rollout given action_seq of shape (B, H)."""
        z = self.encode(obs0)
        pred_obs: List[torch.Tensor] = []
        pred_rew: List[torch.Tensor] = []
        uncertainties: List[torch.Tensor] = []
        for t in range(action_seq.shape[1]):
            a_oh = F.one_hot(action_seq[:, t].long(), num_classes=self.num_actions).float()
            z, r_hat, unc = self.step_latent(z, a_oh)
            pred_obs.append(self.decoder(z))
            pred_rew.append(r_hat)
            uncertainties.append(unc)
        return {
            "pred_obs": torch.stack(pred_obs, dim=1),
            "pred_rewards": torch.stack(pred_rew, dim=1),
            "uncertainties": torch.stack(uncertainties, dim=1),
        }

    def train_on_trajectories(
        self,
        obs_seq: torch.Tensor,
        act_seq: torch.Tensor,
        rew_seq: torch.Tensor,
        updates: int = 80,
        lr: float = 0.015,
    ) -> Dict[str, float]:
        """Trains 1-step & multi-step latent consistency (stopping rule informed by Campaign IV 1200-step plateau)."""
        opt = torch.optim.Adam(self.parameters(), lr=lr)
        t0 = time.perf_counter()
        n_traj = obs_seq.shape[0]
        rng = np.random.default_rng(self.updates_completed + 7)
        last_loss = 0.0
        for _ in range(updates):
            idx = rng.choice(n_traj, size=min(32, n_traj), replace=(n_traj < 32))
            ob = obs_seq[idx]  # (B, H+1, D)
            ab = act_seq[idx]  # (B, H)
            rb = rew_seq[idx]  # (B, H)
            opt.zero_grad()
            roll = self.rollout(ob[:, 0], ab)
            obs_mse = F.mse_loss(roll["pred_obs"], ob[:, 1:])
            rew_mse = F.mse_loss(roll["pred_rewards"], rb)
            # Latent target alignment
            with torch.no_grad():
                z_true1 = self.encode(ob[:, 1])
            a0 = F.one_hot(ab[:, 0].long(), num_classes=self.num_actions).float()
            z1_hat, _, _ = self.step_latent(self.encode(ob[:, 0]), a0)
            lat_mse = F.mse_loss(z1_hat, z_true1)
            loss = obs_mse + 0.5 * rew_mse + 0.3 * lat_mse
            loss.backward()
            opt.step()
            last_loss = float(loss.item())
            self.updates_completed += 1
        return {"final_loss": round(last_loss, 5), "wall_seconds": round(time.perf_counter() - t0, 4)}

    def select_action(
        self,
        obs: np.ndarray,
        reactive_scores: np.ndarray,
        horizon: int = 3,
        uncertainty_gate: Optional[float] = 0.08,
    ) -> Tuple[int, Dict[str, float]]:
        """Chooses action via imagined rollouts; falls back to reactive policy if rollout uncertainty is high."""
        obs_t = torch.tensor(obs[None], dtype=torch.float32)
        # Enumerate all action sequences of length <= 3 (4^3 = 64 sequences -> fast vectorised rollout!)
        h = max(1, min(3, int(horizon)))
        grids = np.meshgrid(*([np.arange(self.num_actions)] * h), indexing="ij")
        seqs = np.stack([g.reshape(-1) for g in grids], axis=-1)  # (4^h, h)
        obs_rep = obs_t.repeat(len(seqs), 1)
        seq_t = torch.tensor(seqs, dtype=torch.long)

        with torch.no_grad():
            roll = self.rollout(obs_rep, seq_t)
            discounts = torch.tensor([0.92**t for t in range(h)], dtype=torch.float32).unsqueeze(0)
            returns = (roll["pred_rewards"] * discounts).sum(dim=1).numpy()
            mean_unc = roll["uncertainties"].mean(dim=1).numpy()

        best_idx = int(np.argmax(returns - (0.5 * mean_unc if uncertainty_gate is not None else 0.0)))
        best_unc = float(mean_unc[best_idx])
        if uncertainty_gate is not None and best_unc > uncertainty_gate:
            # Uncertainty gate fires -> avoid compounding imagination error (Campaign V ONEIRIS insight!)
            return int(np.argmax(reactive_scores)), {"used_imagination": 0.0, "uncertainty": best_unc}
        return int(seqs[best_idx, 0]), {"used_imagination": 1.0, "uncertainty": best_unc}

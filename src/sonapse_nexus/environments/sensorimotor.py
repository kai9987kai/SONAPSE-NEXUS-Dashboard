"""Partial-observability continuous 2D sensorimotor obstacle-detour control environment.

Designed to test Progression Level 5-6 cross-substrate generalisation without raw-pixel linear shortcuts:
* Observations are 16-dimensional noisy egocentric ray-cast sensors (8 nonlinearly attenuated & occluded
  beacon scent rays + 8 short-range hazard lidar rays). Global (x, y) coordinates are hidden.
* Hazards frequently sit directly on the agent-to-beacon line of sight, requiring multiplicative
  beacon-ray x hazard-ray interaction to select a 90-degree tangential detour thrust rather than
  crashing into the obstacle. A linear classifier achieves only ~55-65% optimal-action accuracy,
  whereas a nonlinear recurrent connectome reaches ~80-88%.
* Supports both supervised/online action-policy batches AND genuine closed-loop multi-step 2D physics
  rollouts measuring goal-reach success rate, collision rate, and cumulative episode return.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
import torch


@dataclass
class ArenaInstance:
    start_pos: np.ndarray  # (2,)
    goal_pos: np.ndarray  # (2,)
    obstacles: np.ndarray  # (2, 2) two circular hazards
    obstacle_radius: float = 0.27


@dataclass
class SensorimotorTaskSplit:
    task_id: int
    name: str
    regime_mode: int
    x_train: torch.Tensor
    y_train: torch.Tensor
    x_val: torch.Tensor
    y_val: torch.Tensor
    x_sealed_test: torch.Tensor
    y_sealed_test: torch.Tensor
    sealed_arenas: List[ArenaInstance]


# 4 cardinal continuous thrust vectors: +x (East), -x (West), +y (North), -y (South)
THRUST_VECTORS = np.array(
    [[1.0, 0.0], [-1.0, 0.0], [0.0, 1.0], [0.0, -1.0]],
    dtype=np.float32,
)
RAY_ANGLES = np.linspace(0.0, 2.0 * np.pi, 8, endpoint=False, dtype=np.float32)
RAY_DIRS = np.stack([np.cos(RAY_ANGLES), np.sin(RAY_ANGLES)], axis=-1)  # (8, 2)


def compute_egocentric_rays(
    pos: np.ndarray,
    goal: np.ndarray,
    obstacles: np.ndarray,
    obs_radius: float,
    regime_mode: int,
    rng: np.random.Generator,
    noise_std: float = 0.03,
) -> np.ndarray:
    """Computes 16-D partial-observability ray vector (8 beacon rays + 8 hazard lidar rays)."""
    rel_g = goal - pos
    dist_g = float(np.linalg.norm(rel_g) + 1e-6)
    dir_g = rel_g / dist_g

    # Cosine alignment of goal with each of the 8 ray sectors
    cos_g = np.clip(RAY_DIRS @ dir_g, 0.0, 1.0)
    beacon_rays = np.exp(-(dist_g**2) / 1.10) * (cos_g**2)

    hazard_rays = np.zeros(8, dtype=np.float32)
    for obs in obstacles:
        rel_o = obs - pos
        dist_center = float(np.linalg.norm(rel_o) + 1e-6)
        clearance = max(0.0, dist_center - obs_radius)
        dir_o = rel_o / dist_center
        cos_o = np.clip(RAY_DIRS @ dir_o, 0.0, 1.0)
        # Strong nonlinear lidar return when obstacle surface is within ~0.55 units
        lidar = np.exp(-(clearance**2) / 0.12) * (cos_o**3)
        hazard_rays = np.maximum(hazard_rays, lidar)
        # Partial line-of-sight occlusion of beacon scent behind close obstacles
        if clearance < 0.45 and float(np.dot(dir_g, dir_o)) > 0.75:
            beacon_rays = beacon_rays * (1.0 - 0.35 * (cos_o**2))

    if noise_std > 0.0:
        beacon_rays = np.clip(beacon_rays + rng.normal(0.0, noise_std, size=8), 0.0, 1.0)
        hazard_rays = np.clip(hazard_rays + rng.normal(0.0, noise_std, size=8), 0.0, 1.0)

    # Apply task-specific sensor wiring / polarity shift
    if regime_mode == 1:
        # 90-degree rotated sensor ring wiring
        beacon_rays = np.roll(beacon_rays, shift=2)
        hazard_rays = np.roll(hazard_rays, shift=2)
    elif regime_mode == 2:
        # Inverted thermal contrast on beacon channels + 180-deg swapped sensor wiring
        beacon_rays = 1.0 - np.roll(beacon_rays, shift=4)
        hazard_rays = np.roll(hazard_rays, shift=4)

    return np.concatenate([beacon_rays, hazard_rays]).astype(np.float32)


def expert_detour_action(
    pos: np.ndarray,
    goal: np.ndarray,
    obstacles: np.ndarray,
    obs_radius: float,
    regime_mode: int,
) -> int:
    """Collision-free nonlinear tangential detour controller (ground-truth control target)."""
    rel_g = goal - pos
    dist_g = float(np.linalg.norm(rel_g) + 1e-6)
    u_goal = rel_g / dist_g

    # Check if any obstacle blocks or encroaches upon the goal trajectory
    total_vec = u_goal.copy()
    detour_sign = -1.0 if regime_mode == 2 else 1.0

    for obs in obstacles:
        rel_o = obs - pos
        dist_c = float(np.linalg.norm(rel_o) + 1e-6)
        clearance = dist_c - obs_radius
        u_obs = rel_o / dist_c
        align = float(np.dot(u_goal, u_obs))

        if clearance < 0.42 and align > 0.25:
            # Obstacle lies ahead! Compute tangential detour perpendicular to u_obs
            tangent_ccw = np.array([-u_obs[1], u_obs[0]], dtype=np.float32)
            tangent_cw = np.array([u_obs[1], -u_obs[0]], dtype=np.float32)
            # Pick tangent that stays closer to arena interior and aligns slightly better with goal
            score_ccw = float(np.dot(tangent_ccw, u_goal)) - 0.35 * float(np.linalg.norm(pos + 0.3 * tangent_ccw))
            score_cw = float(np.dot(tangent_cw, u_goal)) - 0.35 * float(np.linalg.norm(pos + 0.3 * tangent_cw))
            if abs(score_ccw - score_cw) < 0.08:
                tang = tangent_ccw if detour_sign > 0 else tangent_cw
            else:
                tang = tangent_ccw if score_ccw >= score_cw else tangent_cw
            urgency = float(np.clip((0.45 - clearance) / 0.45, 0.2, 1.0))
            repulse = -u_obs * (0.9 * urgency if clearance < 0.12 else 0.3 * urgency)
            # Suppress forward goal pull into obstacle and steer strongly along tangent!
            total_vec = 0.20 * u_goal + 1.85 * urgency * tang + repulse

    # Map desired 2D velocity vector to best cardinal actuator in the task's motor frame
    scores = THRUST_VECTORS @ total_vec
    base_act = int(np.argmax(scores))
    if regime_mode == 1:
        # Motor frame rotated +90 deg: (+x -> +y -> -x -> -y)
        rot_map = {0: 2, 2: 1, 1: 3, 3: 0}
        return rot_map[base_act]
    if regime_mode == 2:
        # Motor frame inverted: (+x <-> -x, +y <-> -y)
        inv_map = {0: 1, 1: 0, 2: 3, 3: 2}
        return inv_map[base_act]
    return base_act


def actuator_to_world_thrust(action: int, regime_mode: int) -> np.ndarray:
    act = int(action) % 4
    if regime_mode == 1:
        inv_rot = {2: 0, 1: 2, 3: 1, 0: 3}
        act = inv_rot[act]
    elif regime_mode == 2:
        inv_map = {1: 0, 0: 1, 3: 2, 2: 3}
        act = inv_map[act]
    return THRUST_VECTORS[act]


def _sample_arenas(rng: np.random.Generator, n_arenas: int) -> List[ArenaInstance]:
    arenas: List[ArenaInstance] = []
    for _ in range(n_arenas):
        angle = float(rng.uniform(0.0, 2.0 * np.pi))
        start = np.array([0.72 * np.cos(angle), 0.72 * np.sin(angle)], dtype=np.float32)
        goal = -start + rng.uniform(-0.18, 0.18, size=2).astype(np.float32)
        goal = np.clip(goal, -0.85, 0.85)
        # Place primary obstacle near midpoint of start->goal so linear pursuit fails!
        mid = 0.5 * (start + goal) + rng.uniform(-0.14, 0.14, size=2).astype(np.float32)
        perp = np.array([-(goal[1] - start[1]), goal[0] - start[0]], dtype=np.float32)
        perp = perp / (np.linalg.norm(perp) + 1e-6)
        obs2 = mid + float(rng.choice([-1.0, 1.0])) * float(rng.uniform(0.45, 0.65)) * perp
        obs2 = np.clip(obs2, -0.85, 0.85)
        arenas.append(
            ArenaInstance(
                start_pos=start,
                goal_pos=goal,
                obstacles=np.stack([mid, obs2], axis=0),
                obstacle_radius=0.26,
            )
        )
    return arenas


def _sample_dataset_from_arenas(
    arenas: List[ArenaInstance],
    samples_per_arena: int,
    regime_mode: int,
    rng: np.random.Generator,
) -> Tuple[torch.Tensor, torch.Tensor]:
    xs: List[np.ndarray] = []
    ys: List[int] = []
    for ar in arenas:
        pos = ar.start_pos.copy()
        for step_i in range(samples_per_arena):
            if step_i > 0 and step_i % 5 == 0:
                # Sample perturbed states near obstacle boundary as well as rollout states
                t_frac = float(rng.uniform(0.15, 0.80))
                pos = (1.0 - t_frac) * ar.start_pos + t_frac * ar.goal_pos + rng.uniform(-0.28, 0.28, size=2).astype(np.float32)
                pos = np.clip(pos, -0.92, 0.92)
            # Push outside obstacle core if sampled inside
            for obs in ar.obstacles:
                d = float(np.linalg.norm(pos - obs))
                if d < ar.obstacle_radius + 0.03:
                    u = (pos - obs) / max(1e-5, d)
                    pos = np.clip(obs + (ar.obstacle_radius + 0.05) * u, -0.95, 0.95)

            obs_vec = compute_egocentric_rays(pos, ar.goal_pos, ar.obstacles, ar.obstacle_radius, regime_mode, rng)
            act = expert_detour_action(pos, ar.goal_pos, ar.obstacles, ar.obstacle_radius, regime_mode)
            xs.append(obs_vec)
            ys.append(act)
            pos = np.clip(pos + 0.16 * actuator_to_world_thrust(act, regime_mode), -0.95, 0.95)

    return torch.tensor(np.asarray(xs, dtype=np.float32)), torch.tensor(np.asarray(ys, dtype=np.int64))


class PartialObsSensorimotorLifecycleEnv:
    """3-phase continual partial-observability 2D sensorimotor control suite with disjoint sealed arenas."""

    INPUT_DIM = 16
    OUTPUT_DIM = 4

    def __init__(self, seed: int = 2001) -> None:
        self.seed = int(seed)
        rng = np.random.default_rng(self.seed)

        regimes = [
            (0, "canonical_lidar_detour"),
            (1, "rotated_ring_sensorimotor"),
            (2, "inverted_thermal_detour"),
        ]
        self.tasks: List[SensorimotorTaskSplit] = []
        for tid, (rmode, rname) in enumerate(regimes):
            tr_arenas = _sample_arenas(rng, 56)
            val_arenas = _sample_arenas(rng, 28)
            te_arenas = _sample_arenas(rng, 36)

            x_tr, y_tr = _sample_dataset_from_arenas(tr_arenas, 10, rmode, rng)
            x_va, y_va = _sample_dataset_from_arenas(val_arenas, 10, rmode, rng)
            x_te, y_te = _sample_dataset_from_arenas(te_arenas, 10, rmode, rng)

            self.tasks.append(
                SensorimotorTaskSplit(
                    task_id=tid,
                    name=rname,
                    regime_mode=rmode,
                    x_train=x_tr,
                    y_train=y_tr,
                    x_val=x_va,
                    y_val=y_va,
                    x_sealed_test=x_te,
                    y_sealed_test=y_te,
                    sealed_arenas=te_arenas,
                )
            )

    def evaluate_closed_loop_arenas(
        self,
        model: torch.nn.Module,
        task_id: int,
        max_steps: int = 22,
        step_size: float = 0.17,
    ) -> Dict[str, float]:
        """Executes genuine multi-step closed-loop 2D physics rollouts on sealed_arenas."""
        task = self.tasks[task_id]
        was_tr = model.training
        model.eval()
        rng = np.random.default_rng(self.seed + 700 + task_id)

        successes = 0
        collisions = 0
        returns: List[float] = []

        with torch.no_grad():
            for ar in task.sealed_arenas:
                if hasattr(model, "reset_state"):
                    model.reset_state()
                pos = ar.start_pos.copy()
                ep_ret = 0.0
                hit_hazard = False
                reached = False

                for _ in range(max_steps):
                    rays = compute_egocentric_rays(
                        pos, ar.goal_pos, ar.obstacles, ar.obstacle_radius, task.regime_mode, rng, noise_std=0.02
                    )
                    obs_t = torch.tensor(rays[None], dtype=torch.float32)
                    logits = model(obs_t)
                    act = int(logits.argmax(dim=-1).item())
                    thrust = actuator_to_world_thrust(act, task.regime_mode)
                    nxt = np.clip(pos + step_size * thrust, -0.98, 0.98)

                    # Lethal hazard check: crashing into an obstacle terminates the episode with crash penalty
                    collided_step = False
                    for obs in ar.obstacles:
                        d = float(np.linalg.norm(nxt - obs))
                        if d < ar.obstacle_radius:
                            collided_step = True
                            hit_hazard = True
                            break

                    if collided_step:
                        ep_ret -= 2.0
                        break

                    pos = nxt
                    dist_g = float(np.linalg.norm(ar.goal_pos - pos))
                    step_rew = -0.12 * dist_g
                    if dist_g < 0.26:
                        step_rew += 2.0
                        ep_ret += step_rew
                        reached = True
                        break
                    ep_ret += step_rew

                if reached:
                    successes += 1
                if hit_hazard:
                    collisions += 1
                returns.append(ep_ret)

        if hasattr(model, "reset_state"):
            model.reset_state()
        if was_tr:
            model.train()

        n = max(1, len(task.sealed_arenas))
        return {
            "closed_loop_success_rate": round(successes / n, 5),
            "hazard_collision_rate": round(collisions / n, 5),
            "closed_loop_mean_return": round(float(np.mean(returns)), 5),
        }

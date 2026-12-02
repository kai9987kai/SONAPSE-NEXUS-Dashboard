"""Experimental Environments A-E with strict train / intervention_val / sealed_test isolation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple

import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
import torch


@dataclass
class TaskSplit:
    task_id: int
    name: str
    x_train: torch.Tensor
    y_train: torch.Tensor
    x_val: torch.Tensor
    y_val: torch.Tensor
    x_sealed_test: torch.Tensor
    y_sealed_test: torch.Tensor


class SequentialLifecycleEnvironment:
    """Environments A & C & Decisive Lifecycle: 3-way split optical digits across shifts & damage."""

    def __init__(self, seed: int = 101, protocol: str = "decisive_lifecycle") -> None:
        self.seed = int(seed)
        self.protocol = protocol
        X_raw, y_raw = load_digits(return_X_y=True)
        X = (X_raw / 16.0).astype(np.float32)
        y = y_raw.astype(np.int64)

        # Stratified 50% train / 25% intervention_val / 25% sealed_test
        X_tr, X_rem, y_tr, y_rem = train_test_split(X, y, test_size=0.50, stratify=y, random_state=self.seed)
        X_val, X_te, y_val, y_te = train_test_split(
            X_rem, y_rem, test_size=0.50, stratify=y_rem, random_state=self.seed + 17
        )
        rng = np.random.default_rng(self.seed + 31)

        if protocol == "split_continual":
            pairs = [([0, 1], "digits_0_1"), ([2, 3], "digits_2_3"), ([4, 5], "digits_4_5"), ([6, 7], "digits_6_7"), ([8, 9], "digits_8_9")]
            self.tasks: List[TaskSplit] = []
            for tid, (cls_list, tname) in enumerate(pairs):
                mtr = np.isin(y_tr, cls_list)
                mva = np.isin(y_val, cls_list)
                mte = np.isin(y_te, cls_list)
                self.tasks.append(
                    TaskSplit(
                        task_id=tid,
                        name=tname,
                        x_train=torch.from_numpy(X_tr[mtr]),
                        y_train=torch.from_numpy(y_tr[mtr]),
                        x_val=torch.from_numpy(X_val[mva]),
                        y_val=torch.from_numpy(y_val[mva]),
                        x_sealed_test=torch.from_numpy(X_te[mte]),
                        y_sealed_test=torch.from_numpy(y_te[mte]),
                    )
                )
        else:
            # Domain-incremental 3 distinct spatial/contrast regimes (all 10 classes)
            def _rot90(arr: np.ndarray) -> np.ndarray:
                return np.rot90(arr.reshape(-1, 8, 8), k=1, axes=(1, 2)).reshape(-1, 64).copy()

            perm2 = rng.permutation(64)
            def _perm_contrast(arr: np.ndarray) -> np.ndarray:
                return np.clip(1.0 - arr[:, perm2] * 0.9, 0.0, 1.0).astype(np.float32)

            transforms: List[Tuple[str, Callable[[np.ndarray], np.ndarray]]] = [
                ("canonical_digits", lambda a: a),
                ("rotated_90_digits", _rot90),
                ("inverted_permuted_digits", _perm_contrast),
            ]
            self.tasks = [
                TaskSplit(
                    task_id=tid,
                    name=tname,
                    x_train=torch.from_numpy(fn(X_tr)),
                    y_train=torch.from_numpy(y_tr.copy()),
                    x_val=torch.from_numpy(fn(X_val)),
                    y_val=torch.from_numpy(y_val.copy()),
                    x_sealed_test=torch.from_numpy(fn(X_te)),
                    y_sealed_test=torch.from_numpy(y_te.copy()),
                )
                for tid, (tname, fn) in enumerate(transforms)
            ]


class ChangingNavigationArena:
    """Environment B: Embodied 2D continuous arena with mid-episode reward relocation & hazard shift."""

    ACTIONS = np.array([[0.22, 0.0], [-0.22, 0.0], [0.0, 0.22], [0.0, -0.22]], dtype=np.float32)

    def __init__(self, seed: int = 42) -> None:
        self.rng = np.random.default_rng(int(seed))
        self.pos = np.zeros(2, dtype=np.float32)
        self.goal = np.array([0.75, 0.75], dtype=np.float32)
        self.hazard = np.array([0.35, 0.35], dtype=np.float32)
        self.shifted = False

    def reset(self, shifted: bool = False) -> np.ndarray:
        self.pos = self.rng.uniform(-0.8, -0.4, size=2).astype(np.float32)
        self.shifted = shifted
        if shifted:
            # Relocate goal behind hazard so myopic greedy line-of-sight hits hazard penalty!
            self.goal = np.array([-0.65, 0.75], dtype=np.float32)
            self.hazard = np.array([-0.62, 0.15], dtype=np.float32)
        else:
            self.goal = np.array([0.75, 0.75], dtype=np.float32)
            self.hazard = np.array([0.25, -0.25], dtype=np.float32)
        return self.observe()

    def observe(self) -> np.ndarray:
        rel_goal = self.goal - self.pos
        rel_haz = self.hazard - self.pos
        dist_g = np.linalg.norm(rel_goal)
        dist_h = np.linalg.norm(rel_haz)
        return np.array(
            [self.pos[0], self.pos[1], rel_goal[0], rel_goal[1], rel_haz[0], rel_haz[1], dist_g, dist_h],
            dtype=np.float32,
        )

    def step(self, action: int) -> Tuple[np.ndarray, float, bool]:
        delta = self.ACTIONS[int(action) % 4]
        self.pos = np.clip(self.pos + delta, -1.0, 1.0)
        dist_g = float(np.linalg.norm(self.goal - self.pos))
        dist_h = float(np.linalg.norm(self.hazard - self.pos))
        haz_pen = -0.75 if dist_h < 0.24 else 0.0
        reached = dist_g < 0.22
        reward = (1.5 if reached else -0.25 * dist_g) + haz_pen
        return self.observe(), float(reward), bool(reached)

    def reactive_scores(self, obs: np.ndarray) -> np.ndarray:
        # Greedy goal-direction alignment (ignores multi-step hazard detour)
        rel_goal = obs[2:4]
        return np.array([np.dot(a, rel_goal) for a in self.ACTIONS], dtype=np.float32)


class CompositionalTaskEnvironment:
    """Environment D: Composes learned digit features (parity, magnitude, modulo) without domain markers."""

    def __init__(self, seed: int = 101) -> None:
        X_raw, y_raw = load_digits(return_X_y=True)
        X = (X_raw / 16.0).astype(np.float32)
        X_tr, X_te, y_tr, y_te = train_test_split(X, y_raw, test_size=0.35, stratify=y_raw, random_state=seed)
        self.x_train = torch.from_numpy(X_tr)
        self.y_train_digits = torch.from_numpy(y_tr.astype(np.int64))
        self.x_test = torch.from_numpy(X_te)
        self.y_test_digits = torch.from_numpy(y_te.astype(np.int64))

    @staticmethod
    def compose_target(digits: torch.Tensor, mode: int) -> torch.Tensor:
        if mode == 0:
            return digits % 10
        if mode == 1:
            return (digits % 2) * 5 + (digits // 2)  # Parity-grouped composition
        return (9 - digits) % 10  # Complement mapping


def build_unknown_dynamics_suite() -> Dict[str, Tuple[str, int, Callable[[np.ndarray, float], np.ndarray]]]:
    """Environment E: Held-out dynamical systems across 5 dynamical classes."""

    def smooth_rc(s: np.ndarray, d: float) -> np.ndarray:
        x, y = s
        nx = 0.84 * x + 0.16 * np.tanh(1.4 * d - 0.3 * y)
        ny = 0.78 * y + 0.22 * np.tanh(x + 0.5 * d)
        return np.array([nx, ny], dtype=float)

    def oscillatory_coupled(s: np.ndarray, d: float) -> np.ndarray:
        x, v = s
        nv = v + 0.14 * (d - 1.35 * x - 0.18 * v - 0.25 * (x**3))
        nx = x + 0.14 * nv
        return np.array([nx, nv], dtype=float)

    def plastic_trace(s: np.ndarray, d: float) -> np.ndarray:
        x, w = s
        nx = np.tanh(0.65 * x + (0.8 + 0.4 * w) * d)
        nw = 0.94 * w + 0.06 * np.tanh(nx * d)
        return np.array([nx, nw], dtype=float)

    def discontinuous_relay(s: np.ndarray, d: float) -> np.ndarray:
        x, mem = s
        trig = 1.8 if (x + d) > 0.35 else (-1.8 if (x + d) < -0.35 else mem)
        nx = 0.5 * x + 0.5 * trig
        return np.array([nx, trig], dtype=float)

    def spiking_lif(s: np.ndarray, d: float) -> np.ndarray:
        v, ref = s
        if ref > 0.5:
            return np.array([0.0, 0.0], dtype=float)
        nv = 0.82 * v + 0.55 * (d + 0.6)
        if nv >= 1.0:
            return np.array([2.5, 1.0], dtype=float)  # Sharp reset discontinuity
        return np.array([nv, 0.0], dtype=float)

    return {
        "smooth_rc": ("smooth", 2, smooth_rc),
        "oscillatory_duffing": ("oscillatory", 2, oscillatory_coupled),
        "plastic_hebbian_trace": ("plastic", 2, plastic_trace),
        "discontinuous_schmitt_relay": ("discontinuous", 2, discontinuous_relay),
        "spiking_lif_neuron": ("spiking", 2, spiking_lif),
    }

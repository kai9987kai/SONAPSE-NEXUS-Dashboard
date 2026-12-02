"""Statistical methodology: paired bootstrap, exact permutation, Wilcoxon, Hedges' g, and Holm."""

from __future__ import annotations

import itertools
from typing import Any, Dict, List, Sequence

import numpy as np
from scipy.stats import wilcoxon


def relative_functional_recovery(
    p_pre_damage: float, p_damaged: float, p_recovered: float, min_drop: float = 1e-3
) -> float:
    """Calculates R = (P_recovered - P_damaged) / (P_pre_damage - P_damaged) safely."""
    denom = float(p_pre_damage - p_damaged)
    if abs(denom) < min_drop:
        return 1.0 if p_recovered >= p_pre_damage - min_drop else 0.0
    return float((p_recovered - p_damaged) / denom)


def paired_statistical_comparison(
    treatment: Sequence[float],
    control: Sequence[float],
    n_bootstrap: int = 10000,
    seed: int = 2026,
) -> Dict[str, Any]:
    """Computes paired differences, 95% percentile bootstrap CI, exact sign-flip permutation p, Wilcoxon, and Hedges' g_z."""
    t_arr = np.asarray(treatment, dtype=float)
    c_arr = np.asarray(control, dtype=float)
    if len(t_arr) != len(c_arr) or len(t_arr) == 0:
        raise ValueError("Treatment and control arrays must be non-empty and equal length.")

    diffs = t_arr - c_arr
    n = len(diffs)
    mean_diff = float(np.mean(diffs))
    sd_diff = float(np.std(diffs, ddof=1)) if n > 1 else 0.0

    # Paired Hedges' g_z with small-sample J correction
    if sd_diff > 1e-12 and n > 1:
        dz = mean_diff / sd_diff
        j_corr = 1.0 - (3.0 / max(1.0, 4.0 * (n - 1) - 1.0))
        hedges_gz = float(dz * j_corr)
    else:
        hedges_gz = 0.0

    # Seed-paired percentile bootstrap 95% CI
    rng = np.random.default_rng(int(seed))
    if n > 1:
        boot_idx = rng.integers(0, n, size=(int(n_bootstrap), n))
        boot_means = diffs[boot_idx].mean(axis=1)
        ci_low, ci_high = float(np.percentile(boot_means, 2.5)), float(np.percentile(boot_means, 97.5))
    else:
        ci_low = ci_high = mean_diff

    # Exact two-sided paired sign-flip permutation p-value (exact for n <= 16, Monte Carlo above)
    obs_abs = abs(mean_diff)
    if np.all(np.abs(diffs) < 1e-12):
        perm_p = 1.0
    elif n <= 16:
        signs = np.array(list(itertools.product([-1.0, 1.0], repeat=n)))
        perm_means = np.abs((signs * diffs[None, :]).mean(axis=1))
        perm_p = float(np.mean(perm_means >= obs_abs - 1e-12))
    else:
        signs = rng.choice([-1.0, 1.0], size=(50000, n))
        perm_means = np.abs((signs * diffs[None, :]).mean(axis=1))
        perm_p = float((np.sum(perm_means >= obs_abs - 1e-12) + 1) / 50001.0)

    # Wilcoxon signed-rank test where non-zero differences exist
    nonzero = diffs[np.abs(diffs) > 1e-12]
    if len(nonzero) >= 5:
        try:
            _, wilc_p = wilcoxon(nonzero, zero_method="wilcox", alternative="two-sided")
            wilcoxon_p = float(wilc_p)
        except Exception:
            wilcoxon_p = perm_p
    else:
        wilcoxon_p = None

    return {
        "n_seeds": n,
        "treatment_mean": round(float(np.mean(t_arr)), 5),
        "treatment_sd": round(float(np.std(t_arr, ddof=1)) if n > 1 else 0.0, 5),
        "control_mean": round(float(np.mean(c_arr)), 5),
        "control_sd": round(float(np.std(c_arr, ddof=1)) if n > 1 else 0.0, 5),
        "mean_diff": round(mean_diff, 5),
        "sd_diff": round(sd_diff, 5),
        "ci95_low": round(ci_low, 5),
        "ci95_high": round(ci_high, 5),
        "hedges_gz": round(hedges_gz, 4),
        "permutation_p": round(perm_p, 6),
        "wilcoxon_p": round(wilcoxon_p, 6) if wilcoxon_p is not None else None,
        "wins_ties_losses": [
            int(np.sum(diffs > 1e-6)),
            int(np.sum(np.abs(diffs) <= 1e-6)),
            int(np.sum(diffs < -1e-6)),
        ],
    }


def holm_bonferroni(p_values: Dict[str, float], alpha: float = 0.05) -> Dict[str, Dict[str, Any]]:
    """Applies step-down Holm-Bonferroni multiplicity correction across a predeclared family."""
    ordered = sorted(p_values.items(), key=lambda kv: kv[1])
    m = len(ordered)
    out: Dict[str, Dict[str, Any]] = {}
    running_max = 0.0
    rejected_so_far = True
    for rank_idx, (name, p) in enumerate(ordered):
        adj = min(1.0, p * (m - rank_idx))
        running_max = max(running_max, adj)
        if running_max > alpha:
            rejected_so_far = False
        out[name] = {
            "raw_p": round(float(p), 6),
            "holm_adjusted_p": round(float(running_max), 6),
            "significant_at_alpha": bool(rejected_so_far),
        }
    return out

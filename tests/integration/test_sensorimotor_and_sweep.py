"""Integration tests for partial-observability 2D sensorimotor control & auxiliary-channel fidelity sweep."""

import torch
import torch.nn as nn
import torch.nn.functional as F

from sonapse_nexus.core.connectome import AdaptiveConnectome
from sonapse_nexus.environments.sensorimotor import PartialObsSensorimotorLifecycleEnv
from sonapse_nexus.evaluation.sensorimotor_study import (
    run_auxiliary_channel_fidelity_sweep,
    run_sensorimotor_arm,
)


def test_sensorimotor_has_no_95pct_linear_shortcut_and_arm_i_beats_static() -> None:
    env = PartialObsSensorimotorLifecycleEnv(seed=2001)
    t0 = env.tasks[0]
    torch.manual_seed(2001)
    lin = nn.Linear(16, 4)
    opt = torch.optim.Adam(lin.parameters(), lr=0.05)
    for _ in range(100):
        opt.zero_grad()
        F.cross_entropy(lin(t0.x_train), t0.y_train).backward()
        opt.step()
    with torch.no_grad():
        lin_acc = float((lin(t0.x_sealed_test).argmax(-1) == t0.y_sealed_test).float().mean().item())
    # Linear probe must NOT have a 95% shortcut on obstacle-detour sensor rays
    assert 0.45 <= lin_acc <= 0.80

    static_res = run_sensorimotor_arm("A", "static", seed=2001, initial_replay="none", steps_per_phase=25)
    hyb_res = run_sensorimotor_arm("I", "evidence_guided", seed=2001, initial_replay="reservoir", steps_per_phase=25)
    assert hyb_res["metrics"]["final_composite_accuracy"] > static_res["metrics"]["final_composite_accuracy"]


def test_auxiliary_fidelity_sweep_exposes_low_fidelity_false_positive_regime() -> None:
    res = run_auxiliary_channel_fidelity_sweep(seeds=[2001, 2002], target_fidelities=(0.90, 0.50, 0.35))
    unw = res["curve_summary"]["unweighted_gate"]
    # At 90% anchor fidelity, false-positive head silencing on healthy connectomes must be 0.0
    assert unw["0.90"]["false_positive_inhibition_rate"] == 0.0
    assert unw["0.90"]["true_positive_inhibition_rate"] == 1.0
    # At 35% anchor fidelity, unweighted disagreement rises sharply on healthy connectomes
    assert unw["0.35"]["healthy_disagree_mean"] > unw["0.90"]["healthy_disagree_mean"] + 0.25

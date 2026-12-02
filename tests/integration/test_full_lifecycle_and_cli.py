"""Integration tests: complete adaptation cycle, damage recovery, recursion gate, and CLI commands."""

import json
from pathlib import Path
import subprocess
import sys

from sonapse_nexus.evaluation.benchmark import (
    run_lifecycle_arm,
    run_recursion_and_oneiris_study,
)


def test_end_to_end_evidence_guided_beats_fixed_under_shift_and_damage() -> None:
    fixed = run_lifecycle_arm(arm="A", seed=101, steps_per_phase=30)
    evid = run_lifecycle_arm(arm="D", seed=101, steps_per_phase=30)

    assert evid["metrics"]["final_composite_accuracy"] > fixed["metrics"]["final_composite_accuracy"] + 0.10
    assert evid["metrics"]["relative_recovery_task2"] > fixed["metrics"]["relative_recovery_task2"]
    assert evid["metrics"]["transactions_committed"] >= 1


def test_recursion_gate_avoids_spiking_saturation_and_cli_smoke(tmp_path: Path) -> None:
    rec = run_recursion_and_oneiris_study(seeds=[0, 1])
    spiking = rec["recursion_dynamics_summary"]["spiking_lif_neuron"]
    assert spiking["gated_rmse"] <= spiking["host_rmse"] + 1e-6

    repo_root = Path(__file__).resolve().parents[2]
    cmd = [sys.executable, "-m", "sonapse_nexus.cli.main", "doctor"]
    proc = subprocess.run(cmd, cwd=repo_root, capture_output=True, text=True, check=True)
    payload = json.loads(proc.stdout)
    assert payload["status"] == "ok"
    assert payload["upstream_nexus"]["available"] is True

"""Minimal runnable demonstration of SONAPSE-NEXUS evidence-guided adaptation vs fixed baseline."""

from sonapse_nexus.evaluation.benchmark import run_lifecycle_arm


def main() -> None:
    fixed = run_lifecycle_arm(arm="A", seed=101, steps_per_phase=30)
    evid = run_lifecycle_arm(arm="D", seed=101, steps_per_phase=30)
    print("Fixed (Arm A):", fixed["metrics"])
    print("Evidence-Guided (Arm D):", evid["metrics"])


if __name__ == "__main__":
    main()

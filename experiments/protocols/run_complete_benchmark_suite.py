"""Master sequential CPU benchmark runner for SONAPSE-NEXUS (Phases 3-9)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time
from typing import Any, Dict

from sonapse_nexus.adapters.upstream_nexus import (
    UpstreamNexusAdapter,
    export_nexus_compatible_manifest,
)
from sonapse_nexus.evaluation.benchmark import (
    run_common_mode_grafting_study,
    run_continual_memory_study,
    run_recursion_and_oneiris_study,
    run_seven_arm_benchmark,
    run_structural_plasticity_study,
)
from sonapse_nexus.evidence.store import EvidenceStore
from sonapse_nexus.resources.budget import ResourceLedger, SealedEvaluationGuard


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    t0 = time.perf_counter()
    repo_root = Path(__file__).resolve().parents[2]
    upstream_root = Path("C:/Users/kai99/Desktop/kjk")
    out_dir = repo_root / "reports" / "benchmarks"
    out_dir.mkdir(parents=True, exist_ok=True)

    ledger = ResourceLedger(upstream_root=upstream_root)
    ledger.configure_cpu()
    ledger.check_safety()

    primary_seeds = [101, 202, 303, 404, 505, 606, 707, 808]
    print(f"[1/6] Auditing upstream NEXUS & building grouped evidence transfer results...")
    store = EvidenceStore.from_upstream(upstream_root=upstream_root)
    store.export_index(repo_root / "reports" / "evidence_index.json")
    shuf_store = EvidenceStore.from_upstream(upstream_root=upstream_root, shuffled=True, shuffle_seed=101)
    transfer_res = {
        "total_records": len(store.all_records),
        "capability_records": len(store.capability_records),
        "authentic": {
            m: store.evaluate_grouped_transfer(m) for m in ("lopo", "loafo", "lotfo", "chronological")
        },
        "shuffled_control": {
            m: shuf_store.evaluate_grouped_transfer(m) for m in ("lopo", "loafo", "lotfo", "chronological")
        },
    }
    p_transfer = out_dir / "evidence_transfer_results.json"
    p_transfer.write_text(json.dumps(transfer_res, indent=2), encoding="utf-8")

    print(f"[2/6] Running Primary 8-Arm Decisive Lifecycle Benchmark across 8 seeds {primary_seeds}...")
    seven_arm_res = run_seven_arm_benchmark(
        seeds=primary_seeds,
        arms=["A", "B", "C", "D", "E", "F", "G", "H"],
        upstream_root=upstream_root,
        steps_per_phase=45,
    )
    p_seven = out_dir / "seven_arm_lifecycle_results.json"
    p_seven.write_text(json.dumps(seven_arm_res, indent=2), encoding="utf-8")

    # Export Arm D seed-101 telemetry to Inspector & NEXUS-compatible manifest
    arm_d_s101 = seven_arm_res["runs"]["D"][0]
    (repo_root / "inspector" / "assets" / "latest_telemetry.js").write_text(
        "window.SONAPSE_NEXUS_TELEMETRY = " + json.dumps(arm_d_s101, indent=2) + ";\n",
        encoding="utf-8",
    )
    export_nexus_compatible_manifest(
        experiment_id="sonapse_nexus_decisive_arm_D_seed101",
        protocol="seven_arm_decisive_lifecycle",
        hypothesis="H1: Historical NEXUS empirical evidence improves reversible connectome adaptation",
        architecture_identity="sonapse_nexus_connectome_v1",
        seed=101,
        training_config={"arm": "D", "mode": "evidence_guided", "seeds_in_panel": primary_seeds},
        evaluation_metrics=arm_d_s101["metrics"],
        computational_budget=arm_d_s101["resources"],
        training_steps=int(arm_d_s101["resources"]["training_steps"]),
        environment_interactions=int(arm_d_s101["resources"]["environment_interactions"]),
        known_limitations=[
            "Controlled 8x8 optical-digit continual & damage benchmark on Surface Pro CPU",
            "Campaign V multi-seed upstream panels remain queued; pilot uncertainties explicitly retained",
        ],
        output_path=repo_root / "reports" / "manifests" / "sonapse_nexus_arm_D_seed101.json",
    )

    print(f"[3/6] Running Constrained Replay Continual Learning Study (8 seeds, equal 512-float cap)...")
    cl_res = run_continual_memory_study(seeds=primary_seeds)
    p_cl = out_dir / "continual_learning_results.json"
    p_cl.write_text(json.dumps(cl_res, indent=2), encoding="utf-8")

    print(f"[4/6] Running Common-Mode Failure & Tether Grafting Study (8 seeds)...")
    cm_res = run_common_mode_grafting_study(seeds=primary_seeds)
    p_cm = out_dir / "common_mode_grafting_results.json"
    p_cm.write_text(json.dumps(cm_res, indent=2), encoding="utf-8")

    print(f"[5/6] Running Function-Preserving Structural Plasticity Study (8 seeds)...")
    sp_res = run_structural_plasticity_study(seeds=primary_seeds)
    p_sp = out_dir / "structural_plasticity_results.json"
    p_sp.write_text(json.dumps(sp_res, indent=2), encoding="utf-8")

    print(f"[6/6] Running Internal Neural Simulation (RECURSION) & ONEIRIS World-Model Study (8 seeds)...")
    rec_res = run_recursion_and_oneiris_study(seeds=primary_seeds)
    p_rec = out_dir / "recursion_and_oneiris_results.json"
    p_rec.write_text(json.dumps(rec_res, indent=2), encoding="utf-8")

    seal = SealedEvaluationGuard(upstream_root=upstream_root, ledger=ledger)
    meta_summary: Dict[str, Any] = {
        "total_suite_wall_seconds": round(time.perf_counter() - t0, 3),
        "resource_summary": ledger.summary(),
        "upstream_audit": UpstreamNexusAdapter(upstream_root).summary_audit(),
        "sealed_eval_integrity": seal.verify_integrity(),
        "artifact_hashes": {
            p_transfer.name: sha256_file(p_transfer),
            p_seven.name: sha256_file(p_seven),
            p_cl.name: sha256_file(p_cl),
            p_cm.name: sha256_file(p_cm),
            p_sp.name: sha256_file(p_sp),
            p_rec.name: sha256_file(p_rec),
        },
    }
    p_meta = out_dir / "suite_execution_manifest.json"
    p_meta.write_text(json.dumps(meta_summary, indent=2), encoding="utf-8")
    print("BENCHMARK SUITE COMPLETE:", json.dumps(meta_summary["artifact_hashes"], indent=2))


if __name__ == "__main__":
    main()

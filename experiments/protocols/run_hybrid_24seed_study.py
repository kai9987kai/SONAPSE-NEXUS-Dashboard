"""Preregistered 24-seed paired hybrid ablation & damaged-head-inhibition study runner."""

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
    run_hybrid_24seed_ablation,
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

    panel_24 = list(range(1001, 1025))

    print("[1/3] Re-indexing upstream NEXUS evidence & running grouped transfer evaluation...")
    store = EvidenceStore.from_upstream(upstream_root=upstream_root)
    store.export_index(repo_root / "reports" / "evidence_index.json")
    shuf_store = EvidenceStore.from_upstream(upstream_root=upstream_root, shuffled=True, shuffle_seed=1001)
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

    print(f"[2/3] Running 24-seed paired Hybrid Lifecycle Ablation across 9 arms (seeds 1001..1024)...")
    hyb_res = run_hybrid_24seed_ablation(
        seeds=panel_24,
        upstream_root=upstream_root,
        steps_per_phase=45,
    )
    sample_run = hyb_res.pop("sample_run_I_first_seed")
    p_hyb = out_dir / "hybrid_24seed_ablation_results.json"
    p_hyb.write_text(json.dumps(hyb_res, indent=2), encoding="utf-8")

    # Export Arm I seed-1001 telemetry to Inspector & NEXUS-compatible manifest
    (repo_root / "inspector" / "assets" / "latest_telemetry.js").write_text(
        "window.SONAPSE_NEXUS_TELEMETRY = " + json.dumps(sample_run, indent=2) + ";\n",
        encoding="utf-8",
    )
    export_nexus_compatible_manifest(
        experiment_id="sonapse_nexus_hybrid_arm_I_seed1001",
        protocol="hybrid_24seed_reservoir_and_head_inhibition_ablation",
        hypothesis="Uniting step-0 reservoir replay with disagreement-confirmed damaged-head inhibition resolves both retention and shuffled-evidence power gaps across n=24 paired seeds",
        architecture_identity="sonapse_nexus_connectome_v0.2_hybrid",
        seed=1001,
        training_config={"arm": "I", "mode": "evidence_guided", "initial_replay": "reservoir", "inhibit_corrupted_core": True, "n_seeds": 24},
        evaluation_metrics=hyb_res["arm_summaries"]["I"]["means"],
        computational_budget=ledger.summary(),
        training_steps=int(sample_run["resources"]["training_steps"]),
        environment_interactions=int(sample_run["resources"]["environment_interactions"]),
        known_limitations=[
            "Controlled 8x8 optical-digit continual & common-mode damage suite on Surface Pro CPU",
            "Upstream Campaign V worker had 46 C-V jobs queued behind 8 C-IV simulator jobs at time of run",
        ],
        output_path=repo_root / "reports" / "manifests" / "sonapse_nexus_hybrid_arm_I_24seed.json",
    )

    print(f"[3/3] Running 24-seed Common-Mode Grafting Head-Inhibition Study (seeds 1001..1024)...")
    cm24_res = run_common_mode_grafting_study(seeds=panel_24)
    p_cm24 = out_dir / "common_mode_grafting_24seed_results.json"
    p_cm24.write_text(json.dumps(cm24_res, indent=2), encoding="utf-8")

    seal = SealedEvaluationGuard(upstream_root=upstream_root, ledger=ledger)
    meta = {
        "hybrid_suite_wall_seconds": round(time.perf_counter() - t0, 3),
        "resource_summary": ledger.summary(),
        "upstream_audit": UpstreamNexusAdapter(upstream_root).summary_audit(),
        "sealed_eval_integrity": seal.verify_integrity(),
        "artifact_hashes": {
            p_transfer.name: sha256_file(p_transfer),
            p_hyb.name: sha256_file(p_hyb),
            p_cm24.name: sha256_file(p_cm24),
        },
    }
    p_meta = out_dir / "hybrid_24seed_manifest.json"
    p_meta.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("HYBRID 24-SEED SUITE COMPLETE:", json.dumps(meta["artifact_hashes"], indent=2))


if __name__ == "__main__":
    main()

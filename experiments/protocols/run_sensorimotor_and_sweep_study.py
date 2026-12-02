"""Runner for Progression Level 5-6: 24-seed cross-substrate sensorimotor control & auxiliary fidelity sweep."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time

from sonapse_nexus.adapters.upstream_nexus import UpstreamNexusAdapter
from sonapse_nexus.evaluation.sensorimotor_study import (
    run_auxiliary_channel_fidelity_sweep,
    run_sensorimotor_24seed_benchmark,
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

    panel_24 = list(range(2001, 2025))

    print("[1/3] Re-indexing newly completed upstream Campaign V multi-seed panels...")
    store = EvidenceStore.from_upstream(upstream_root=upstream_root)
    store.export_index(repo_root / "reports" / "evidence_index.json")
    shuf_store = EvidenceStore.from_upstream(upstream_root=upstream_root, shuffled=True, shuffle_seed=2001)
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

    print("[2/3] Running 24-seed Partial-Observability 2D Sensorimotor Cross-Substrate Benchmark (seeds 2001..2024)...")
    sm_res = run_sensorimotor_24seed_benchmark(seeds=panel_24, upstream_root=upstream_root)
    p_sm = out_dir / "sensorimotor_24seed_cross_substrate_results.json"
    p_sm.write_text(json.dumps(sm_res, indent=2), encoding="utf-8")

    print("[3/3] Running 24-seed Auxiliary Verification-Channel Fidelity Sweep (90% -> 70% -> 60% -> 50% -> 35%)...")
    sw_res = run_auxiliary_channel_fidelity_sweep(
        seeds=panel_24,
        target_fidelities=(0.90, 0.70, 0.60, 0.50, 0.35),
        inhibit_threshold=0.45,
    )
    p_sw = out_dir / "auxiliary_fidelity_sweep_24seed_results.json"
    p_sw.write_text(json.dumps(sw_res, indent=2), encoding="utf-8")

    seal = SealedEvaluationGuard(upstream_root=upstream_root, ledger=ledger)
    meta = {
        "sensorimotor_and_sweep_wall_seconds": round(time.perf_counter() - t0, 3),
        "resource_summary": ledger.summary(),
        "upstream_audit": UpstreamNexusAdapter(upstream_root).summary_audit(),
        "sealed_eval_integrity": seal.verify_integrity(),
        "artifact_hashes": {
            p_transfer.name: sha256_file(p_transfer),
            p_sm.name: sha256_file(p_sm),
            p_sw.name: sha256_file(p_sw),
        },
    }
    p_meta = out_dir / "sensorimotor_and_sweep_manifest.json"
    p_meta.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("SENSORIMOTOR & FIDELITY SWEEP COMPLETE:", json.dumps(meta["artifact_hashes"], indent=2))


if __name__ == "__main__":
    main()

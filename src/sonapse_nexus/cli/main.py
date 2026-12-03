"""CLI entrypoint `nexus-agent` (non-colliding with upstream `nexus` CLI)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any, Dict, List

import torch
import torch.nn.functional as F
import yaml

from sonapse_nexus.adapters.upstream_nexus import (
    UpstreamNexusAdapter,
    export_nexus_compatible_manifest,
)
from sonapse_nexus.core.connectome import AdaptiveConnectome
from sonapse_nexus.diagnostics.engine import DiagnosticsEngine
from sonapse_nexus.environments.suite import SequentialLifecycleEnvironment
from sonapse_nexus.evaluation.benchmark import (
    run_common_mode_grafting_study,
    run_continual_memory_study,
    run_hybrid_24seed_ablation,
    run_lifecycle_arm,
    run_recursion_and_oneiris_study,
    run_seven_arm_benchmark,
    run_structural_plasticity_study,
)
from sonapse_nexus.evaluation.sensorimotor_study import (
    run_auxiliary_channel_fidelity_sweep,
    run_sensorimotor_24seed_benchmark,
)
from sonapse_nexus.evidence.store import EvidenceStore
from sonapse_nexus.governor.controller import NexusGovernor, UtilityWeights
from sonapse_nexus.memory.replay import ConstrainedReplayMemory
from sonapse_nexus.resources.budget import (
    ResourceLedger,
    ResourceLimits,
    SealedEvaluationGuard,
)
from sonapse_nexus.transactions.manager import CandidateValidator, TransactionManager

DEFAULT_UPSTREAM = Path("C:/Users/kai99/Desktop/kjk")


def _parse_seeds(raw: str) -> List[int]:
    return [int(x.strip()) for x in raw.split(",") if x.strip()]


def _write_inspector_bundle(payload: Dict[str, Any], repo_root: Path) -> Path:
    target = repo_root / "inspector" / "assets" / "latest_telemetry.js"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "window.SONAPSE_NEXUS_TELEMETRY = " + json.dumps(payload, indent=2) + ";\n",
        encoding="utf-8",
    )
    return target


def cmd_doctor(args: argparse.Namespace) -> int:
    upstream = Path(args.upstream)
    ledger = ResourceLedger(upstream_root=upstream)
    ledger.configure_cpu()
    adapter = UpstreamNexusAdapter(upstream_root=upstream)
    seal = SealedEvaluationGuard(upstream_root=upstream, ledger=ledger)
    report = {
        "status": "ok",
        "python": sys.version.split()[0],
        "pytorch": torch.__version__,
        "cuda_available": torch.cuda.is_available(),
        "resources": ledger.summary(),
        "upstream_nexus": adapter.summary_audit(),
        "supermix_sealed_eval_integrity": seal.verify_integrity(),
    }
    ledger.check_safety()
    print(json.dumps(report, indent=2))
    return 0


def cmd_audit_evidence(args: argparse.Namespace) -> int:
    upstream = Path(args.upstream)
    store = EvidenceStore.from_upstream(upstream_root=upstream)
    by_tier: Dict[str, int] = {}
    by_outcome: Dict[str, int] = {}
    for r in store.all_records:
        by_tier[r.provenance.evidence_tier.value] = by_tier.get(r.provenance.evidence_tier.value, 0) + 1
        by_outcome[r.provenance.outcome_class.value] = by_outcome.get(r.provenance.outcome_class.value, 0) + 1
    out = {
        "total_records_ingested": len(store.all_records),
        "capability_records": len(store.capability_records),
        "by_evidence_tier": by_tier,
        "by_outcome_class": by_outcome,
    }
    print(json.dumps(out, indent=2))
    return 0


def cmd_build_evidence_index(args: argparse.Namespace) -> int:
    upstream = Path(args.upstream)
    store = EvidenceStore.from_upstream(upstream_root=upstream)
    out_path = Path(args.output)
    store.export_index(out_path)
    transfer = {
        m: store.evaluate_grouped_transfer(mode=m)
        for m in ("lopo", "loafo", "lotfo", "chronological")
    }
    transfer_path = out_path.parent / "evidence_transfer_eval.json"
    transfer_path.write_text(json.dumps(transfer, indent=2), encoding="utf-8")
    print(json.dumps({"index_path": str(out_path), "transfer": transfer}, indent=2))
    return 0


def cmd_initialise(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir)
    model = AdaptiveConnectome(seed=int(args.seed))
    meta = model.save_checkpoint(run_dir, tag="initial")
    print(json.dumps({"status": "initialised", "run_dir": str(run_dir), "checkpoint": meta}, indent=2))
    return 0


def cmd_train(args: argparse.Namespace) -> int:
    cfg_path = Path(args.config)
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    seed = int(args.seed if args.seed is not None else cfg.get("seed", 42))
    mode = str(cfg.get("governor", {}).get("mode", "evidence_guided"))
    total_steps = int(cfg.get("environment", {}).get("total_steps", 90))
    steps_per_phase = max(15, total_steps // 3)
    hidden_dim = int(cfg.get("connectome", {}).get("hidden_dim", 24))
    max_mem = int(cfg.get("resources", {}).get("max_memory_floats", 1280))

    run_id = args.run_id or f"run_{cfg.get('profile_name', 'custom')}_s{seed}"
    out_dir = Path(cfg.get("output_dir", "reports/runs")) / run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    res = run_lifecycle_arm(
        arm=mode,
        seed=seed,
        upstream_root=Path(cfg.get("upstream_root", str(DEFAULT_UPSTREAM))),
        steps_per_phase=steps_per_phase,
        hidden_dim=hidden_dim,
        max_memory_floats=max_mem,
    )
    res["run_id"] = run_id
    res["config_file"] = str(cfg_path)

    # Persist lightweight connectome checkpoint & JSON run record
    model = AdaptiveConnectome(hidden_dim=hidden_dim, seed=seed)
    model.save_checkpoint(out_dir, tag="latest")
    run_json = out_dir / "run_result.json"
    run_json.write_text(json.dumps(res, indent=2), encoding="utf-8")
    _write_inspector_bundle(res, Path.cwd())
    print(json.dumps({"run_id": run_id, "output": str(run_json), "metrics": res["metrics"]}, indent=2))
    return 0


def cmd_resume(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir)
    model = AdaptiveConnectome.load_checkpoint(run_dir, tag="latest")
    env = SequentialLifecycleEnvironment(seed=int(args.seed))
    opt = torch.optim.Adam(model.parameters(), lr=0.02)
    t0 = env.tasks[0]
    for _ in range(int(args.extra_steps)):
        opt.zero_grad()
        loss = F.cross_entropy(model(t0.x_train[:32]), t0.y_train[:32])
        loss.backward()
        opt.step()
    meta = model.save_checkpoint(run_dir, tag="latest")
    print(json.dumps({"status": "resumed", "extra_steps": int(args.extra_steps), "checkpoint": meta}, indent=2))
    return 0


def cmd_evaluate(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir)
    model = AdaptiveConnectome.load_checkpoint(run_dir, tag="latest")
    env = SequentialLifecycleEnvironment(seed=int(args.seed))
    model.eval()
    accs = {}
    with torch.no_grad():
        for tid, ts in enumerate(env.tasks):
            accs[ts.name] = round(float((model(ts.x_sealed_test).argmax(-1) == ts.y_sealed_test).float().mean().item()), 5)
    print(json.dumps({"run_dir": str(run_dir), "sealed_accuracies": accs}, indent=2))
    return 0


def cmd_diagnose(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir)
    model = AdaptiveConnectome.load_checkpoint(run_dir, tag="latest")
    env = SequentialLifecycleEnvironment(seed=int(args.seed))
    diag = DiagnosticsEngine()
    ev, state = diag.diagnose(
        step=0,
        model=model,
        current_task_id=0,
        val_batches={0: (env.tasks[0].x_val, env.tasks[0].y_val)},
    )
    print(json.dumps({"event": ev.model_dump(), "state": state.model_dump()}, indent=2))
    return 0


def cmd_propose_intervention(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir)
    model = AdaptiveConnectome.load_checkpoint(run_dir, tag="latest")
    env = SequentialLifecycleEnvironment(seed=int(args.seed))
    diag = DiagnosticsEngine()
    _, state = diag.diagnose(0, model, 0, {0: (env.tasks[0].x_val, env.tasks[0].y_val)})
    if args.force_failure:
        state.primary_failure = args.force_failure
    store = EvidenceStore.from_upstream(Path(args.upstream))
    gov = NexusGovernor(mode="evidence_guided", weights=UtilityWeights())
    ledger = ResourceLedger(limits=ResourceLimits())
    compat = gov.compatible_interventions(state, model, ledger)
    prop = gov.select(state, compat, store, model=model, ledger=ledger)
    print(json.dumps(prop.model_dump(), indent=2))
    return 0


def cmd_test_intervention(args: argparse.Namespace) -> int:
    run_dir = Path(args.run_dir)
    model = AdaptiveConnectome.load_checkpoint(run_dir, tag="latest")
    env = SequentialLifecycleEnvironment(seed=int(args.seed))
    opt = torch.optim.Adam(model.parameters(), lr=0.03)
    mem = ConstrainedReplayMemory(max_floats=1280)
    diag = DiagnosticsEngine()
    ev, state = diag.diagnose(0, model, 0, {0: (env.tasks[0].x_val, env.tasks[0].y_val)})
    state.primary_failure = "catastrophic_forgetting"
    store = EvidenceStore.from_upstream(Path(args.upstream))
    gov = NexusGovernor(mode="evidence_guided")
    ledger = ResourceLedger(limits=ResourceLimits())
    prop = gov.select(state, gov.compatible_interventions(state, model, ledger), store)
    txm = TransactionManager(validator=CandidateValidator(min_improvement=-0.05))
    tx = txm.begin(1, model, opt, mem, ev, prop)
    _, _, rec = tx.execute_and_validate(
        apply_fn=lambda m, lr, mb: (m, lr, 0),
        validator=txm.validator,
        current_task_id=0,
        val_batches={0: (env.tasks[0].x_val, env.tasks[0].y_val)},
        ledger=ledger,
        require_positive_gain=False,
    )
    print(json.dumps(rec.model_dump(), indent=2))
    return 0


def cmd_benchmark(args: argparse.Namespace) -> int:
    seeds = _parse_seeds(args.seeds)
    proto = args.protocol
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    upstream = Path(args.upstream)

    if proto in ("decisive_mve", "all_arms"):
        res = run_seven_arm_benchmark(seeds=seeds, upstream_root=upstream)
        if "D" in res.get("runs", {}) and res["runs"]["D"]:
            _write_inspector_bundle(res["runs"]["D"][0], Path.cwd())
    elif proto == "hybrid_24seed":
        res = run_hybrid_24seed_ablation(seeds=seeds, upstream_root=upstream)
        if "sample_run_I_first_seed" in res:
            _write_inspector_bundle(res["sample_run_I_first_seed"], Path.cwd())
    elif proto == "sensorimotor_cross_substrate":
        res = run_sensorimotor_24seed_benchmark(seeds=seeds, upstream_root=upstream)
    elif proto == "auxiliary_fidelity_sweep":
        res = run_auxiliary_channel_fidelity_sweep(seeds=seeds)
    elif proto == "continual_learning":
        res = run_continual_memory_study(seeds=seeds)
    elif proto == "common_mode_failure":
        res = run_common_mode_grafting_study(seeds=seeds)
    elif proto == "structural_plasticity":
        res = run_structural_plasticity_study(seeds=seeds)
    elif proto == "recursion":
        res = run_recursion_and_oneiris_study(seeds=seeds)
    elif proto == "evidence_transfer":
        store = EvidenceStore.from_upstream(upstream_root=upstream)
        shuf_store = EvidenceStore.from_upstream(upstream_root=upstream, shuffled=True, shuffle_seed=seeds[0])
        res = {
            "authentic_evidence": {
                m: store.evaluate_grouped_transfer(m) for m in ("lopo", "loafo", "lotfo", "chronological")
            },
            "shuffled_control": {
                m: shuf_store.evaluate_grouped_transfer(m) for m in ("lopo", "loafo", "lotfo", "chronological")
            },
        }
    else:
        raise SystemExit(f"Unsupported benchmark protocol '{proto}'.")

    target = out_dir / f"benchmark_{proto}.json"
    target.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({"protocol": proto, "saved_to": str(target)}, indent=2))
    return 0


def cmd_ablation(args: argparse.Namespace) -> int:
    seeds = _parse_seeds(args.seeds)
    arms = ["A", "C", "D", "E", "F", "G"]
    res = run_seven_arm_benchmark(seeds=seeds, arms=arms, upstream_root=Path(args.upstream), steps_per_phase=35)
    out_path = Path(args.output_dir) / "ablation_governor.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({"ablation_saved": str(out_path), "contrasts": res["paired_contrasts"]}, indent=2))
    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    repo_root = Path.cwd()
    run_id = args.run_id
    if run_id == "latest":
        candidates = sorted((repo_root / "reports").rglob("run_result.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        src = candidates[0] if candidates else None
    else:
        src = repo_root / "reports" / "runs" / run_id / "run_result.json"

    if src is not None and src.exists():
        data = json.loads(src.read_text(encoding="utf-8"))
        js_bundle = _write_inspector_bundle(data, repo_root)
    else:
        js_bundle = repo_root / "inspector" / "assets" / "latest_telemetry.js"

    html_path = (repo_root / "inspector" / "index.html").resolve()
    print(
        json.dumps(
            {
                "inspector_html": str(html_path),
                "telemetry_bundle": str(js_bundle),
                "note": "Open inspector/index.html directly in any browser for offline telemetry inspection.",
            },
            indent=2,
        )
    )
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    src = Path(args.run_json)
    data = json.loads(src.read_text(encoding="utf-8"))
    out = Path(args.output)
    export_nexus_compatible_manifest(
        experiment_id=str(data.get("run_id", f"sonapse_nexus_s{data.get('seed', 0)}")),
        protocol="sonapse_nexus_lifecycle",
        hypothesis="Evidence-guided self-reconstruction outperforms fixed/random/heuristic baselines",
        architecture_identity="sonapse_nexus_connectome_v1",
        seed=int(data.get("seed", 0)),
        training_config={"arm": data.get("arm"), "mode": data.get("mode")},
        evaluation_metrics=data.get("metrics", {}),
        computational_budget=data.get("resources", {}),
        training_steps=int(data.get("resources", {}).get("training_steps", 0)),
        environment_interactions=int(data.get("resources", {}).get("environment_interactions", 0)),
        known_limitations=["Evaluated on controlled optical-digit continual & damage suite on Surface Pro CPU"],
        output_path=out,
    )
    print(json.dumps({"exported_manifest": str(out)}, indent=2))
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    bench_dir = Path(args.benchmark_dir)
    files = sorted(bench_dir.glob("*.json"))
    print(json.dumps({"available_benchmark_artifacts": [str(f) for f in files]}, indent=2))
    return 0


def cmd_gui(args: argparse.Namespace) -> int:
    from sonapse_nexus.gui.server import serve_dashboard

    serve_dashboard(
        repo_root=Path(args.repo_root),
        upstream_root=Path(args.upstream),
        port=int(args.port),
        open_browser=not bool(args.no_browser),
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="nexus-agent", description="SONAPSE-NEXUS Research CLI")
    sub = p.add_subparsers(dest="command", required=True)

    s_doc = sub.add_parser("doctor")
    s_doc.add_argument("--upstream", default=str(DEFAULT_UPSTREAM))
    s_doc.set_defaults(func=cmd_doctor)

    s_aud = sub.add_parser("audit-evidence")
    s_aud.add_argument("--upstream", default=str(DEFAULT_UPSTREAM))
    s_aud.set_defaults(func=cmd_audit_evidence)

    s_idx = sub.add_parser("build-evidence-index")
    s_idx.add_argument("--upstream", default=str(DEFAULT_UPSTREAM))
    s_idx.add_argument("--output", default="reports/evidence_index.json")
    s_idx.set_defaults(func=cmd_build_evidence_index)

    s_init = sub.add_parser("initialise")
    s_init.add_argument("--run-dir", default="reports/runs/init_default")
    s_init.add_argument("--seed", type=int, default=42)
    s_init.set_defaults(func=cmd_initialise)

    s_tr = sub.add_parser("train")
    s_tr.add_argument("--config", default="configs/smoke.yaml")
    s_tr.add_argument("--seed", type=int, default=None)
    s_tr.add_argument("--run-id", default=None)
    s_tr.set_defaults(func=cmd_train)

    s_res = sub.add_parser("resume")
    s_res.add_argument("--run-dir", required=True)
    s_res.add_argument("--seed", type=int, default=42)
    s_res.add_argument("--extra-steps", type=int, default=10)
    s_res.set_defaults(func=cmd_resume)

    s_ev = sub.add_parser("evaluate")
    s_ev.add_argument("--run-dir", required=True)
    s_ev.add_argument("--seed", type=int, default=42)
    s_ev.set_defaults(func=cmd_evaluate)

    s_dg = sub.add_parser("diagnose")
    s_dg.add_argument("--run-dir", required=True)
    s_dg.add_argument("--seed", type=int, default=42)
    s_dg.set_defaults(func=cmd_diagnose)

    s_pr = sub.add_parser("propose-intervention")
    s_pr.add_argument("--run-dir", required=True)
    s_pr.add_argument("--seed", type=int, default=42)
    s_pr.add_argument("--force-failure", default=None)
    s_pr.add_argument("--upstream", default=str(DEFAULT_UPSTREAM))
    s_pr.set_defaults(func=cmd_propose_intervention)

    s_ti = sub.add_parser("test-intervention")
    s_ti.add_argument("--run-dir", required=True)
    s_ti.add_argument("--seed", type=int, default=42)
    s_ti.add_argument("--upstream", default=str(DEFAULT_UPSTREAM))
    s_ti.set_defaults(func=cmd_test_intervention)

    s_bm = sub.add_parser("benchmark")
    s_bm.add_argument(
        "--protocol",
        choices=[
            "decisive_mve",
            "all_arms",
            "hybrid_24seed",
            "sensorimotor_cross_substrate",
            "auxiliary_fidelity_sweep",
            "continual_learning",
            "common_mode_failure",
            "structural_plasticity",
            "recursion",
            "evidence_transfer",
        ],
        default="decisive_mve",
    )
    s_bm.add_argument("--seeds", default="101,202,303,404,505,606,707,808")
    s_bm.add_argument("--output-dir", default="reports/benchmarks")
    s_bm.add_argument("--upstream", default=str(DEFAULT_UPSTREAM))
    s_bm.set_defaults(func=cmd_benchmark)

    s_ab = sub.add_parser("ablation")
    s_ab.add_argument("--seeds", default="101,202,303,404,505")
    s_ab.add_argument("--output-dir", default="reports/benchmarks")
    s_ab.add_argument("--upstream", default=str(DEFAULT_UPSTREAM))
    s_ab.set_defaults(func=cmd_ablation)

    s_in = sub.add_parser("inspect")
    s_in.add_argument("--run-id", default="latest")
    s_in.set_defaults(func=cmd_inspect)

    s_ex = sub.add_parser("export")
    s_ex.add_argument("--run-json", required=True)
    s_ex.add_argument("--output", default="reports/manifests/exported_manifest.json")
    s_ex.set_defaults(func=cmd_export)

    s_rp = sub.add_parser("report")
    s_rp.add_argument("--benchmark-dir", default="reports/benchmarks")
    s_rp.set_defaults(func=cmd_report)

    s_gui = sub.add_parser("gui", help="Start the local SONAPSE-NEXUS research dashboard (127.0.0.1)")
    s_gui.add_argument("--port", type=int, default=8790)
    s_gui.add_argument("--upstream", default=str(DEFAULT_UPSTREAM))
    s_gui.add_argument("--repo-root", default=".")
    s_gui.add_argument("--no-browser", action="store_true")
    s_gui.set_defaults(func=cmd_gui)

    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()

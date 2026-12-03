"""Localhost-only research dashboard for SONAPSE-NEXUS.

Standard-library HTTP server (no new dependencies) that:

* serves the dashboard SPA (``gui/static``) and the existing offline
  Connectome Inspector (``inspector/``);
* exposes read-only JSON views of ``reports/benchmarks/*.json`` and
  ``reports/evidence_index.json``;
* launches a small allowlist of ``nexus-agent`` sub-commands as subprocesses,
  enforcing ``max_concurrent_experiments = 1``, the ``15.0 GiB`` free-disk
  floor and the upstream ``PAUSE_REQUESTED`` flag before every launch.

Safety boundaries:

* binds to ``127.0.0.1`` only and rejects requests whose ``Host`` header is not
  a loopback name (DNS-rebinding defence);
* state-changing requests require ``Content-Type: application/json`` plus a
  per-process session token, so cross-origin pages cannot trigger jobs;
* never opens ``nexus.db`` for writing, never touches the upstream checkout and
  never reads SUPERMIX sealed Level A–E files.
"""

from __future__ import annotations

import hashlib
import json
import mimetypes
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List, Optional
from urllib.parse import unquote, urlparse

MIN_FREE_DISK_GB = 15.0
MAX_JSON_BYTES = 2_000_000
LOG_TAIL_CHARS = 12_000

# Allowlisted jobs: id -> (label, argv after ``nexus-agent``, rough duration)
JOB_SPECS: Dict[str, Dict[str, Any]] = {
    "doctor": {
        "label": "Environment & upstream health check",
        "argv": ["doctor"],
        "estimate": "~10 s",
    },
    "audit_evidence": {
        "label": "Audit ingested upstream evidence tiers",
        "argv": ["audit-evidence"],
        "estimate": "~10 s",
    },
    "build_evidence_index": {
        "label": "Rebuild evidence index from upstream (read-only)",
        "argv": ["build-evidence-index"],
        "estimate": "~30 s",
    },
    "smoke_train": {
        "label": "Smoke lifecycle run (evidence-guided, seed 42) + refresh Inspector",
        "argv": ["train", "--config", "configs/smoke.yaml"],
        "estimate": "~1–3 min",
    },
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class JobRunner:
    """Runs at most one allowlisted CLI job at a time."""

    def __init__(self, repo_root: Path, upstream_root: Path) -> None:
        self.repo_root = repo_root
        self.upstream_root = upstream_root
        self._lock = threading.Lock()
        self._proc: Optional[subprocess.Popen] = None
        self._job: Optional[Dict[str, Any]] = None
        self._log_path = repo_root / "reports" / "gui" / "last_job.log"
        self.history: List[Dict[str, Any]] = []

    # -- guardrails -------------------------------------------------------
    def pause_requested(self) -> bool:
        return any(
            (self.upstream_root / rel).exists()
            for rel in ("data/control/PAUSE_REQUESTED", "PAUSE_REQUESTED")
        )

    def free_disk_gb(self) -> float:
        return shutil.disk_usage(self.repo_root).free / (1024**3)

    def running(self) -> bool:
        return self._proc is not None and self._proc.poll() is None

    # -- lifecycle --------------------------------------------------------
    def start(self, job_id: str) -> Dict[str, Any]:
        if job_id not in JOB_SPECS:
            raise ValueError(f"Unknown job '{job_id}'.")
        with self._lock:
            self._reap()
            if self.running():
                raise RuntimeError("Another experiment is already running (max_concurrent_experiments = 1).")
            if self.pause_requested():
                raise RuntimeError("Upstream PAUSE_REQUESTED flag is active; not launching.")
            free = self.free_disk_gb()
            if free < MIN_FREE_DISK_GB:
                raise RuntimeError(f"Free disk {free:.2f} GiB is below the {MIN_FREE_DISK_GB} GiB floor.")

            spec = JOB_SPECS[job_id]
            argv = [sys.executable, "-m", "sonapse_nexus.cli.main", *spec["argv"]]
            self._log_path.parent.mkdir(parents=True, exist_ok=True)
            log_fh = self._log_path.open("w", encoding="utf-8")
            env = dict(os.environ)
            env.setdefault("OMP_NUM_THREADS", "2")
            env.setdefault("MKL_NUM_THREADS", "2")
            env["PYTHONUNBUFFERED"] = "1"
            creationflags = 0
            if os.name == "nt":
                creationflags = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
            self._proc = subprocess.Popen(
                argv,
                cwd=str(self.repo_root),
                stdout=log_fh,
                stderr=subprocess.STDOUT,
                env=env,
                creationflags=creationflags,
            )
            log_fh.close()
            self._job = {
                "job_id": job_id,
                "label": spec["label"],
                "command": "nexus-agent " + " ".join(spec["argv"]),
                "started_at": time.time(),
                "finished_at": None,
                "exit_code": None,
                "pid": self._proc.pid,
            }
            return dict(self._job)

    def cancel(self) -> bool:
        with self._lock:
            if self.running() and self._proc is not None:
                self._proc.terminate()
                return True
            return False

    def _reap(self) -> None:
        if self._proc is not None and self._job is not None and self._job["exit_code"] is None:
            code = self._proc.poll()
            if code is not None:
                self._job["exit_code"] = code
                self._job["finished_at"] = time.time()
                self.history.insert(0, dict(self._job))
                del self.history[10:]

    def status(self) -> Dict[str, Any]:
        with self._lock:
            self._reap()
            log = ""
            if self._log_path.exists():
                text = self._log_path.read_text(encoding="utf-8", errors="replace")
                log = text[-LOG_TAIL_CHARS:]
            job = dict(self._job) if self._job else None
            if job is not None:
                end = job["finished_at"] or time.time()
                job["elapsed_seconds"] = round(end - job["started_at"], 1)
                job["running"] = self.running()
            return {"job": job, "log_tail": log, "history": list(self.history)}


class DashboardState:
    def __init__(self, repo_root: Path, upstream_root: Path) -> None:
        self.repo_root = repo_root.resolve()
        self.upstream_root = upstream_root
        self.bench_dir = self.repo_root / "reports" / "benchmarks"
        self.static_dir = Path(__file__).resolve().parent / "static"
        self.inspector_dir = self.repo_root / "inspector"
        self.token = secrets.token_urlsafe(24)
        self.jobs = JobRunner(self.repo_root, upstream_root)
        self._hash_cache: Dict[str, tuple] = {}

    # -- read-only data views ---------------------------------------------
    def list_benchmarks(self) -> List[Dict[str, Any]]:
        out = []
        if not self.bench_dir.exists():
            return out
        for p in sorted(self.bench_dir.glob("*.json")):
            st = p.stat()
            key = p.name
            cached = self._hash_cache.get(key)
            if cached is None or cached[0] != st.st_mtime_ns:
                cached = (st.st_mtime_ns, _sha256(p))
                self._hash_cache[key] = cached
            out.append(
                {
                    "name": p.name,
                    "bytes": st.st_size,
                    "modified": st.st_mtime,
                    "sha256": cached[1],
                    "viewable": st.st_size <= MAX_JSON_BYTES,
                    "kind": "manifest" if "manifest" in p.name else "results",
                }
            )
        return out

    def read_benchmark(self, name: str) -> Any:
        safe = Path(name).name
        if safe != name or not safe.endswith(".json"):
            raise FileNotFoundError(name)
        p = self.bench_dir / safe
        if not p.is_file():
            raise FileNotFoundError(name)
        if p.stat().st_size > MAX_JSON_BYTES:
            raise ValueError(f"{name} exceeds {MAX_JSON_BYTES} bytes; open it with a JSON tool instead.")
        return json.loads(p.read_text(encoding="utf-8"))

    def evidence(self) -> Dict[str, Any]:
        p = self.repo_root / "reports" / "evidence_index.json"
        if not p.exists():
            return {"available": False, "records": []}
        raw = json.loads(p.read_text(encoding="utf-8"))
        rows = []
        for r in raw.get("records", []):
            ctx, itv, cmp_, out, prov = (
                r.get("context", {}),
                r.get("intervention", {}),
                r.get("comparison", {}),
                r.get("outcomes", {}),
                r.get("provenance", {}),
            )
            rows.append(
                {
                    "id": r.get("experiment_id"),
                    "project": prov.get("project_group"),
                    "campaign": prov.get("campaign_id"),
                    "mechanism": itv.get("mechanism"),
                    "task_family": ctx.get("task_family"),
                    "failure_type": ctx.get("failure_type"),
                    "metric": out.get("metric_name"),
                    "unit": out.get("metric_unit"),
                    "effect": out.get("effect_better_direction"),
                    "se": out.get("standard_error"),
                    "n_seeds": cmp_.get("n_independent_seeds"),
                    "tier": prov.get("evidence_tier"),
                    "outcome": prov.get("outcome_class"),
                    "replication": prov.get("replication_status"),
                    "source_file": prov.get("source_file"),
                    "notes": prov.get("notes"),
                }
            )
        return {
            "available": True,
            "total_records": raw.get("total_records", len(rows)),
            "capability_records": raw.get("capability_records"),
            "records": rows,
        }

    def status(self) -> Dict[str, Any]:
        latest_manifest = None
        manifests = sorted(self.bench_dir.glob("*manifest*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if manifests:
            try:
                m = json.loads(manifests[0].read_text(encoding="utf-8"))
                latest_manifest = {
                    "file": manifests[0].name,
                    "resource_summary": m.get("resource_summary"),
                    "sealed_eval_integrity": m.get("sealed_eval_integrity"),
                    "upstream_tables": (m.get("upstream_audit") or {}).get("tables"),
                }
            except (OSError, json.JSONDecodeError):
                latest_manifest = None
        return {
            "repo_root": str(self.repo_root),
            "upstream_root": str(self.upstream_root),
            "upstream_available": (self.upstream_root / "data" / "nexus.db").exists(),
            "pause_requested": self.jobs.pause_requested(),
            "free_disk_gb": round(self.jobs.free_disk_gb(), 3),
            "min_free_disk_gb": MIN_FREE_DISK_GB,
            "job_running": self.jobs.running(),
            "python": sys.version.split()[0],
            "latest_manifest": latest_manifest,
            "jobs_available": {k: {"label": v["label"], "estimate": v["estimate"]} for k, v in JOB_SPECS.items()},
        }


def _make_handler(state: DashboardState):
    allowed_hosts = {"127.0.0.1", "localhost", "[::1]"}

    class Handler(BaseHTTPRequestHandler):
        server_version = "SONAPSE-NEXUS-GUI/1.0"

        def log_message(self, fmt: str, *args: Any) -> None:  # quieter console
            if os.environ.get("NEXUS_GUI_VERBOSE"):
                super().log_message(fmt, *args)

        # -- helpers -------------------------------------------------------
        def _host_ok(self) -> bool:
            host = (self.headers.get("Host") or "").rsplit(":", 1)[0].lower()
            return host in allowed_hosts

        def _send_json(self, payload: Any, status: int = 200) -> None:
            body = json.dumps(payload, default=str).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def _send_file(self, path: Path, inject_token: bool = False) -> None:
            if not path.is_file():
                self._send_json({"error": "not found"}, 404)
                return
            data = path.read_bytes()
            if inject_token:
                data = data.replace(b"__NEXUS_SESSION_TOKEN__", state.token.encode("ascii"))
            ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
            if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
                ctype += "; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(data)

        @staticmethod
        def _safe_join(root: Path, rel: str) -> Optional[Path]:
            target = (root / unquote(rel)).resolve()
            try:
                target.relative_to(root.resolve())
            except ValueError:
                return None
            return target

        # -- routes ----------------------------------------------------------
        def do_GET(self) -> None:  # noqa: N802
            if not self._host_ok():
                self._send_json({"error": "forbidden host"}, 403)
                return
            path = urlparse(self.path).path
            try:
                if path in ("/", "/index.html"):
                    self._send_file(state.static_dir / "index.html", inject_token=True)
                elif path.startswith("/static/"):
                    target = self._safe_join(state.static_dir, path[len("/static/"):])
                    self._send_file(target) if target else self._send_json({"error": "bad path"}, 400)
                elif path == "/inspector" or path == "/inspector/":
                    self._send_file(state.inspector_dir / "index.html")
                elif path.startswith("/inspector/"):
                    target = self._safe_join(state.inspector_dir, path[len("/inspector/"):])
                    self._send_file(target) if target else self._send_json({"error": "bad path"}, 400)
                elif path == "/api/status":
                    self._send_json(state.status())
                elif path == "/api/benchmarks":
                    self._send_json({"files": state.list_benchmarks()})
                elif path.startswith("/api/benchmarks/"):
                    name = unquote(path[len("/api/benchmarks/"):])
                    self._send_json({"name": name, "data": state.read_benchmark(name)})
                elif path == "/api/evidence":
                    self._send_json(state.evidence())
                elif path == "/api/jobs":
                    self._send_json(state.jobs.status())
                else:
                    self._send_json({"error": "not found"}, 404)
            except FileNotFoundError:
                self._send_json({"error": "not found"}, 404)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, 413)

        def do_POST(self) -> None:  # noqa: N802
            if not self._host_ok():
                self._send_json({"error": "forbidden host"}, 403)
                return
            if not (self.headers.get("Content-Type") or "").startswith("application/json"):
                self._send_json({"error": "JSON body required"}, 415)
                return
            if not secrets.compare_digest(self.headers.get("X-Nexus-Token") or "", state.token):
                self._send_json({"error": "invalid session token"}, 403)
                return
            length = min(int(self.headers.get("Content-Length") or 0), 10_000)
            try:
                body = json.loads(self.rfile.read(length) or b"{}")
            except json.JSONDecodeError:
                self._send_json({"error": "malformed JSON"}, 400)
                return
            path = urlparse(self.path).path
            if path == "/api/jobs":
                try:
                    job = state.jobs.start(str(body.get("job_id", "")))
                    self._send_json({"started": job}, 202)
                except ValueError as exc:
                    self._send_json({"error": str(exc)}, 400)
                except RuntimeError as exc:
                    self._send_json({"error": str(exc)}, 409)
            elif path == "/api/jobs/cancel":
                self._send_json({"cancelled": state.jobs.cancel()})
            else:
                self._send_json({"error": "not found"}, 404)

    return Handler


def serve_dashboard(
    repo_root: Path,
    upstream_root: Path,
    port: int = 8790,
    open_browser: bool = True,
) -> None:
    state = DashboardState(repo_root=repo_root, upstream_root=upstream_root)
    httpd = ThreadingHTTPServer(("127.0.0.1", int(port)), _make_handler(state))
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    print(json.dumps({"dashboard_url": url, "repo_root": str(state.repo_root), "stop": "Ctrl+C"}, indent=2), flush=True)
    if open_browser:
        import webbrowser

        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        state.jobs.cancel()
        httpd.server_close()

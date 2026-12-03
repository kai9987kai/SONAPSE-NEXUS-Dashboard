"""Unit tests for the local SONAPSE-NEXUS research dashboard HTTP server."""

from __future__ import annotations

from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import threading
import pytest

from sonapse_nexus.gui.server import DashboardState, _make_handler


@pytest.fixture()
def gui_server(tmp_path: Path):
    repo_root = Path(__file__).resolve().parents[2]
    fake_upstream = tmp_path / "upstream"
    fake_upstream.mkdir()
    state = DashboardState(repo_root=repo_root, upstream_root=fake_upstream)
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _make_handler(state))
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield port, state, fake_upstream
    httpd.shutdown()
    httpd.server_close()


def _req(port: int, method: str, path: str, headers: dict | None = None, body: str | None = None):
    conn = HTTPConnection("127.0.0.1", port, timeout=5)
    conn.request(method, path, body=body, headers=headers or {})
    resp = conn.getresponse()
    raw = resp.read()
    conn.close()
    return resp.status, raw


def test_gui_serves_spa_inspector_and_readonly_apis(gui_server) -> None:
    port, state, _ = gui_server

    status, html = _req(port, "GET", "/")
    assert status == 200
    assert state.token.encode("ascii") in html
    assert b"SONAPSE-NEXUS Research Dashboard" in html

    status, css = _req(port, "GET", "/static/dashboard.css")
    assert status == 200 and b".tablist" in css

    status, js = _req(port, "GET", "/static/dashboard.js")
    assert status == 200 and b"sortEvidenceBy" in js

    status, insp = _req(port, "GET", "/inspector/")
    assert status == 200 and b"SONAPSE-NEXUS Connectome Inspector" in insp

    status, raw = _req(port, "GET", "/api/status")
    assert status == 200
    payload = json.loads(raw)
    assert payload["min_free_disk_gb"] == 15.0
    assert payload["pause_requested"] is False
    assert "smoke_train" in payload["jobs_available"]

    status, raw = _req(port, "GET", "/api/benchmarks")
    assert status == 200
    files = json.loads(raw)["files"]
    assert any(f["name"] == "hybrid_24seed_ablation_results.json" for f in files)

    status, raw = _req(port, "GET", "/api/evidence")
    assert status == 200
    ev = json.loads(raw)
    assert ev["available"] is True
    assert ev["total_records"] >= 64


def test_gui_enforces_host_token_path_and_pause_guardrails(gui_server) -> None:
    port, state, fake_upstream = gui_server

    # Non-loopback Host header rejected (DNS-rebinding defence)
    status, _ = _req(port, "GET", "/api/status", headers={"Host": "evil.example:8790"})
    assert status == 403

    # POST without session token rejected
    status, _ = _req(
        port,
        "POST",
        "/api/jobs",
        headers={"Content-Type": "application/json"},
        body=json.dumps({"job_id": "doctor"}),
    )
    assert status == 403

    # Unknown job rejected with 400
    status, _ = _req(
        port,
        "POST",
        "/api/jobs",
        headers={"Content-Type": "application/json", "X-Nexus-Token": state.token},
        body=json.dumps({"job_id": "rm_rf_everything"}),
    )
    assert status == 400

    # Path traversal rejected
    status, _ = _req(port, "GET", "/static/../server.py")
    assert status in (400, 404)
    status, _ = _req(port, "GET", "/api/benchmarks/..%2Fevidence_index.json")
    assert status == 404

    # Upstream PAUSE_REQUESTED blocks job launch with 409
    ctrl = fake_upstream / "data" / "control"
    ctrl.mkdir(parents=True)
    (ctrl / "PAUSE_REQUESTED").write_text("paused\n", encoding="utf-8")
    status, raw = _req(
        port,
        "POST",
        "/api/jobs",
        headers={"Content-Type": "application/json", "X-Nexus-Token": state.token},
        body=json.dumps({"job_id": "doctor"}),
    )
    assert status == 409
    assert "PAUSE_REQUESTED" in json.loads(raw)["error"]

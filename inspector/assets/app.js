(function () {
  function render(data) {
    if (!data) {
      document.getElementById("runBadge").textContent = "No telemetry loaded yet — run `nexus-agent train` or load JSON";
      return;
    }
    document.getElementById("runBadge").textContent =
      `Arm ${data.arm || "?"} (${data.mode || "run"}) | Seed ${data.seed}`;

    // Metrics summary
    const mp = document.getElementById("metricsPanel");
    mp.innerHTML = "";
    const entries = Object.entries(data.metrics || {});
    const res = data.resources || {};
    entries.push(["elapsed_seconds", res.elapsed_seconds]);
    entries.push(["peak_rss_mb", res.peak_rss_mb]);
    entries.push(["pretrained_donor_steps", res.pretrained_donor_steps]);
    for (const [k, v] of entries) {
      const row = document.createElement("div");
      row.className = "kv-row";
      row.innerHTML = `<span>${k}</span><strong>${v ?? "null"}</strong>`;
      mp.appendChild(row);
    }

    drawTopology(data.topology || {});
    drawCurve(data.curve || []);
    renderTransactions(data.transactions || []);
    renderDiagnostics(data.diagnostics || []);
  }

  function drawTopology(topo) {
    const canvas = document.getElementById("topologyCanvas");
    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const neurons = topo.neurons || [];
    const edges = topo.edges_sample || [];
    const grafts = topo.graft_ids || [];
    const W = canvas.width, H = canvas.height;
    const cx = W * 0.45, cy = H * 0.50, rad = Math.min(W, H) * 0.37;

    const coords = neurons.map((n, idx) => {
      const ang = (2 * Math.PI * idx) / Math.max(1, neurons.length);
      return {
        x: cx + rad * Math.cos(ang),
        y: cy + rad * Math.sin(ang),
        meta: n
      };
    });

    for (const e of edges) {
      const a = coords[e.src], b = coords[e.dst];
      if (!a || !b) continue;
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.strokeStyle = e.locked
        ? "rgba(56, 189, 248, 0.55)"
        : e.weight >= 0
        ? "rgba(52, 211, 153, 0.16)"
        : "rgba(248, 113, 113, 0.16)";
      ctx.lineWidth = e.locked ? 1.5 : 0.8;
      ctx.stroke();
    }

    const regionColors = ["#38bdf8", "#a78bfa", "#34d399", "#f472b6"];
    coords.forEach((pt, idx) => {
      const regIdx = parseInt((pt.meta.region_id || "reg_0").split("_")[1] || "0", 10);
      const isBorn = pt.meta.origin && pt.meta.origin !== "founder";
      ctx.beginPath();
      ctx.arc(pt.x, pt.y, isBorn ? 6.5 : 4.8, 0, 2 * Math.PI);
      ctx.fillStyle = isBorn ? "#fbbf24" : regionColors[regIdx % regionColors.length];
      ctx.fill();
    });

    // Render attached grafts on right side
    grafts.forEach((gid, idx) => {
      const gx = W * 0.86, gy = 90 + idx * 80;
      ctx.beginPath();
      ctx.moveTo(gx, gy);
      ctx.lineTo(cx + rad * 0.5, cy);
      ctx.strokeStyle = "rgba(251, 191, 36, 0.7)";
      ctx.lineWidth = 2;
      ctx.stroke();

      ctx.fillStyle = "#fbbf24";
      ctx.fillRect(gx - 48, gy - 16, 96, 32);
      ctx.fillStyle = "#0c1117";
      ctx.font = "bold 11px sans-serif";
      ctx.fillText(gid, gx - 42, gy + 4);
    });

    document.getElementById("topologyStats").innerHTML =
      `<span>Neurons: <strong>${topo.hidden_dim ?? 0}</strong></span>` +
      `<span>Active Synapses: <strong>${topo.active_synapses ?? 0}</strong></span>` +
      `<span>Locked Fraction: <strong>${topo.locked_fraction ?? 0}</strong></span>` +
      `<span>Dynamics: <strong>${topo.dynamics_type ?? "n/a"}</strong></span>` +
      `<span>Grafts: <strong>${grafts.length}</strong></span>`;
  }

  function drawCurve(curve) {
    const canvas = document.getElementById("curveCanvas");
    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (!curve.length) return;

    const padL = 60, padR = 30, padT = 24, padB = 38;
    const W = canvas.width - padL - padR;
    const H = canvas.height - padT - padB;

    ctx.strokeStyle = "#263244";
    ctx.beginPath();
    ctx.moveTo(padL, padT);
    ctx.lineTo(padL, padT + H);
    ctx.lineTo(padL + W, padT + H);
    ctx.stroke();

    ctx.fillStyle = "#93a1b5";
    ctx.font = "11px sans-serif";
    [0.0, 0.5, 1.0].forEach((v) => {
      const y = padT + H * (1 - v);
      ctx.fillText(v.toFixed(1), 24, y + 4);
    });

    ctx.beginPath();
    curve.forEach((pt, idx) => {
      const x = padL + (W * idx) / Math.max(1, curve.length - 1);
      const y = padT + H * (1 - (pt.mean_sealed_acc || 0));
      if (idx === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 2.5;
    ctx.stroke();

    curve.forEach((pt, idx) => {
      const x = padL + (W * idx) / Math.max(1, curve.length - 1);
      const y = padT + H * (1 - (pt.mean_sealed_acc || 0));
      ctx.beginPath();
      ctx.arc(x, y, 4.5, 0, 2 * Math.PI);
      ctx.fillStyle = pt.phase.includes("damage") ? "#f87171" : "#34d399";
      ctx.fill();
      ctx.fillStyle = "#cbd5e1";
      ctx.fillText(`${pt.phase} (${(pt.mean_sealed_acc * 100).toFixed(1)}%)`, Math.max(padL, x - 45), padT + H + 22);
    });
  }

  function renderTransactions(txs) {
    const container = document.getElementById("transactionsList");
    container.innerHTML = "";
    if (!txs.length) {
      container.innerHTML = `<div class="tx-meta">No architectural interventions executed (Static / No-Op).</div>`;
      return;
    }
    txs.forEach((tx) => {
      const el = document.createElement("div");
      el.className = "tx-item";
      const statusCls = tx.committed ? "tag-commit" : "tag-rollback";
      const statusTxt = tx.committed ? "COMMITTED" : "ROLLED BACK";
      const v = tx.validation || {};
      const refs = (tx.supporting_experiment_ids || []).join(", ") || "none";
      el.innerHTML = `
        <div class="tx-head">
          <span>Step ${tx.step}: ${tx.action} (${tx.mechanism})</span>
          <span class="${statusCls}">${statusTxt}</span>
        </div>
        <div class="tx-meta">
          Trigger: <strong>${tx.diagnostic_trigger}</strong> |
          Pred Utility: <strong>${tx.predicted_utility}</strong> (ΔP=${tx.predicted_perf_delta}, σ=${tx.predicted_uncertainty}, C=${tx.estimated_cost})<br/>
          Validation Δ: <strong>${v.score_delta ?? "n/a"}</strong> (${v.reference_composite_score ?? "?"} → ${v.candidate_composite_score ?? "?"})
          ${v.rejection_reason ? ` | Reason: ${v.rejection_reason}` : ""}<br/>
          Retrieved NEXUS Evidence IDs: <code>${refs}</code>
        </div>
      `;
      container.appendChild(el);
    });
  }

  function renderDiagnostics(diags) {
    const container = document.getElementById("diagnosticsList");
    container.innerHTML = "";
    diags.forEach((d) => {
      const el = document.createElement("div");
      el.className = "tx-item";
      const causal = Object.entries(d.causal_attributions || {})
        .map(([r, val]) => `${r}:${val}`)
        .join(", ");
      el.innerHTML = `
        <div class="tx-head">
          <span>Step ${d.step}: ${d.primary_failure}</span>
          <span>conf=${d.confidence}</span>
        </div>
        <div class="tx-meta">
          Val Acc: ${d.metrics?.current_val_acc} | Forgetting: ${d.metrics?.forgetting_gap} | Disagreement: ${d.metrics?.disagreement}<br/>
          Causal Region ΔLoss: <code>${causal || "n/a"}</code>
        </div>
      `;
      container.appendChild(el);
    });
  }

  document.getElementById("fileInput").addEventListener("change", (ev) => {
    const f = ev.target.files[0];
    if (!f) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        render(JSON.parse(reader.result));
      } catch (err) {
        alert("Invalid JSON telemetry file: " + err);
      }
    };
    reader.readAsText(f);
  });

  render(window.SONAPSE_NEXUS_TELEMETRY || null);
})();

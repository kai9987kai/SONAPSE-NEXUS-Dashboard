// SONAPSE-NEXUS research dashboard (vanilla JS, no external dependencies).
const TOKEN = document.querySelector('meta[name="nexus-session-token"]').content;
const $ = (sel) => document.querySelector(sel);

function el(tag, attrs = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v === true ? '' : v);
  }
  for (const c of children.flat()) {
    if (c === null || c === undefined || c === false) continue;
    node.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return node;
}

const SVG_NS = 'http://www.w3.org/2000/svg';
function svg(tag, attrs = {}, text) {
  const n = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (text !== undefined) n.textContent = text;
  return n;
}

const fmt = (v, d = 4) => {
  if (v === null || v === undefined) return 'null';
  if (typeof v === 'number') {
    if (!Number.isFinite(v)) return String(v);
    if (Number.isInteger(v) && Math.abs(v) >= 1) return v.toLocaleString();
    if (v !== 0 && Math.abs(v) < 0.001) return v.toExponential(2);
    return v.toFixed(d);
  }
  if (Array.isArray(v)) return v.join(' / ');
  return String(v);
};
const fmtP = (p) => (typeof p === 'number' ? (p < 0.001 ? p.toExponential(1) : p.toFixed(4)) : fmt(p));

async function api(path, opts = {}) {
  const res = await fetch(path, {
    ...opts,
    headers: { 'Content-Type': 'application/json', 'X-Nexus-Token': TOKEN, ...(opts.headers || {}) },
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(body.error || `HTTP ${res.status}`);
  return body;
}

/* ---------------- Tabs (focusgroup with roving-tabindex fallback) ---------------- */
const tablist = $('.tablist');
const tabs = [...tablist.querySelectorAll('button')];
const nativeFocusgroup = Object.hasOwn(HTMLElement.prototype, 'focusGroup');
const tabLoaders = { 'tab-results': loadFileList, 'tab-evidence': loadEvidence, 'tab-inspector': loadInspector };
const loaded = new Set();

function panelFor(tab) {
  return document.querySelector(`[role="tabpanel"][aria-labelledby="${tab.id}"]`);
}

function selectTab(selected, { focus = false } = {}) {
  for (const tab of tabs) {
    const on = tab === selected;
    tab.ariaSelected = String(on);
    tab.toggleAttribute('focusgroupstart', on);
    if (!nativeFocusgroup) tab.tabIndex = on ? 0 : -1;
    const panel = panelFor(tab);
    if (on) { panel.hidden = false; panel.tabIndex = 0; } else { panel.hidden = 'until-found'; panel.removeAttribute('tabindex'); }
  }
  selected.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  if (focus) selected.focus();
  if (!loaded.has(selected.id) && tabLoaders[selected.id]) {
    loaded.add(selected.id);
    tabLoaders[selected.id]();
  }
}

if (!nativeFocusgroup) {
  tablist.setAttribute('role', 'tablist');
  for (const tab of tabs) tab.setAttribute('role', 'tab');
  tablist.addEventListener('keydown', (e) => {
    const i = tabs.indexOf(document.activeElement);
    if (i < 0) return;
    const map = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 };
    if (!(e.key in map)) return;
    e.preventDefault();
    selectTab(tabs[(map[e.key] + tabs.length) % tabs.length], { focus: true });
  });
}
for (const tab of tabs) {
  tab.addEventListener('click', () => selectTab(tab));
  tab.addEventListener('focus', () => { if (tab.ariaSelected !== 'true') selectTab(tab); }); // selection follows focus
  panelFor(tab).addEventListener('beforematch', () => selectTab(tab));
}
selectTab(tabs[0]);

/* ---------------- Overview: status + jobs ---------------- */
let statusCache = null;

function pill(label, state) {
  return el('span', { class: 'pill', 'data-state': state, text: label });
}

async function refreshStatus() {
  try {
    const s = await api('/api/status');
    statusCache = s;
    const diskOk = s.free_disk_gb >= s.min_free_disk_gb;
    $('#statusPills').replaceChildren(
      pill(`Disk ${s.free_disk_gb.toFixed(2)} GiB free`, diskOk ? 'ok' : 'bad'),
      pill(s.pause_requested ? 'Upstream PAUSE requested' : 'Upstream not paused', s.pause_requested ? 'warn' : 'ok'),
      pill(s.upstream_available ? 'nexus.db found (read-only)' : 'nexus.db missing', s.upstream_available ? 'ok' : 'warn'),
      pill(s.job_running ? 'Job running' : 'Idle', s.job_running ? 'warn' : 'ok'),
    );
    const m = s.latest_manifest || {};
    const rs = m.resource_summary || {};
    const seal = m.sealed_eval_integrity || {};
    const rows = [
      ['Python', s.python],
      ['Repository', s.repo_root],
      ['Upstream root', s.upstream_root],
      ['Free disk / floor', `${s.free_disk_gb.toFixed(2)} / ${s.min_free_disk_gb} GiB`],
      ['Latest manifest', m.file || 'none'],
      ['Last suite wall time', rs.elapsed_seconds != null ? `${fmt(rs.elapsed_seconds, 1)} s` : 'null'],
      ['Last suite peak RSS', rs.peak_rss_mb != null ? `${fmt(rs.peak_rss_mb, 1)} MiB` : 'null'],
      ['Sealed eval accesses', rs.sealed_eval_access_count ?? 'null'],
      ['FREEZE.json verified', seal.verified === undefined ? 'null' : String(seal.verified)],
      ['Upstream experiments', m.upstream_tables?.experiments ?? 'null'],
    ];
    $('#systemKv').replaceChildren(...rows.flatMap(([k, v]) => [el('dt', { text: k }), el('dd', { text: String(v) })]));
    renderJobButtons();
  } catch (err) {
    $('#statusPills').replaceChildren(pill(`Server unreachable: ${err.message}`, 'bad'));
  }
}

let jobRunning = false;
function renderJobButtons() {
  if (!statusCache) return;
  const blocked = statusCache.pause_requested || statusCache.free_disk_gb < statusCache.min_free_disk_gb;
  const buttons = Object.entries(statusCache.jobs_available).map(([id, j]) =>
    el('button', {
      type: 'button', class: 'btn', disabled: jobRunning || blocked,
      onclick: () => startJob(id),
    }, j.label, el('small', { text: j.estimate })));
  buttons.push(el('button', {
    type: 'button', class: 'btn danger', disabled: !jobRunning, onclick: cancelJob,
  }, 'Cancel running job'));
  $('#jobButtons').replaceChildren(...buttons);
}

async function startJob(id) {
  try {
    const r = await api('/api/jobs', { method: 'POST', body: JSON.stringify({ job_id: id }) });
    $('#jobStatus').textContent = `Started: ${r.started.command} (pid ${r.started.pid})`;
    jobRunning = true;
    renderJobButtons();
    pollJob();
  } catch (err) {
    $('#jobStatus').textContent = `Not started: ${err.message}`;
  }
}

async function cancelJob() {
  try { await api('/api/jobs/cancel', { method: 'POST', body: '{}' }); } catch (err) { $('#jobStatus').textContent = err.message; }
}

let pollTimer = null;
async function pollJob() {
  clearTimeout(pollTimer);
  try {
    const s = await api('/api/jobs');
    const log = $('#jobLog');
    const nearBottom = log.scrollHeight - log.scrollTop - log.clientHeight < 40;
    if (s.job) {
      log.textContent = s.log_tail || '(no output yet)';
      if (nearBottom) log.scrollTop = log.scrollHeight;
      jobRunning = Boolean(s.job.running);
      $('#jobStatus').textContent = jobRunning
        ? `Running: ${s.job.command} — ${s.job.elapsed_seconds}s elapsed`
        : `Finished: ${s.job.command} — exit code ${s.job.exit_code} after ${s.job.elapsed_seconds}s`;
      if (!jobRunning) { loaded.delete('tab-results'); loaded.delete('tab-evidence'); loadHeadlines(); }
    }
    renderJobButtons();
    if (jobRunning) pollTimer = setTimeout(pollJob, 1500);
  } catch (err) {
    $('#jobStatus').textContent = `Polling failed: ${err.message}`;
  }
}

/* ---------------- Headlines from Holm families ---------------- */
async function loadHeadlines() {
  const box = $('#headlines');
  try {
    const { files } = await api('/api/benchmarks');
    const cards = [];
    for (const f of files.filter((x) => x.viewable && x.kind === 'results')) {
      const { data } = await api(`/api/benchmarks/${encodeURIComponent(f.name)}`);
      const families = Object.entries(data).filter(([k, v]) => k.startsWith('holm') && v && typeof v === 'object');
      if (!families.length) continue;
      const contrasts = { ...(data.paired_contrasts || {}), ...(data.paired_contrasts_action_accuracy || {}) };
      const items = [];
      for (const [fam, entries] of families) {
        items.push(el('li', {}, el('strong', { text: fam.replaceAll('_', ' ') })));
        for (const [name, h] of Object.entries(entries)) {
          const c = (fam.includes('closed_loop') ? data.paired_contrasts_closed_loop_success : contrasts)?.[name];
          const diff = c?.mean_diff;
          const cls = h.significant_at_alpha ? 'sig' : (diff < 0 ? 'neg' : 'nonsig');
          items.push(el('li', { class: cls },
            `${name.replaceAll('_minus_', ' − ')}: Δ ${diff === undefined ? '?' : (diff >= 0 ? '+' : '') + fmt(diff)}, Holm p = ${fmtP(h.holm_adjusted_p)} ${h.significant_at_alpha ? '✓ significant' : '✗ n.s.'}`));
        }
      }
      cards.push(el('div', { class: 'headline' },
        el('h3', { text: `${f.name} (n = ${data.seeds?.length ?? '?'} seeds)` }), el('ul', {}, items)));
    }
    box.replaceChildren(...(cards.length ? cards : [el('p', { class: 'hint', text: 'No Holm-corrected families found.' })]));
  } catch (err) {
    box.replaceChildren(el('p', { class: 'hint', text: `Could not load headlines: ${err.message}` }));
  }
}

/* ---------------- Results tab ---------------- */
async function loadFileList() {
  const ul = $('#fileList');
  ul.replaceChildren(el('li', { class: 'hint', text: 'Loading…' }));
  try {
    const { files } = await api('/api/benchmarks');
    ul.replaceChildren(...files.map((f) => el('li', {},
      el('button', {
        type: 'button', disabled: !f.viewable, 'data-name': f.name,
        title: f.viewable ? `sha256 ${f.sha256}` : 'Too large for the dashboard (raw per-step telemetry)',
        onclick: (e) => openResult(f, e.currentTarget),
      }, f.name, el('span', { class: 'meta', text: `${(f.bytes / 1024).toFixed(1)} KB · ${new Date(f.modified * 1000).toLocaleString()} · ${f.sha256.slice(0, 12)}…` })))));
  } catch (err) {
    ul.replaceChildren(el('li', { class: 'hint', text: err.message }));
  }
}

async function openResult(file, button) {
  for (const b of $('#fileList').querySelectorAll('button')) b.removeAttribute('aria-current');
  button.setAttribute('aria-current', 'true');
  const view = $('#resultView');
  view.replaceChildren(el('p', { class: 'hint', text: 'Loading…' }));
  try {
    const { data } = await api(`/api/benchmarks/${encodeURIComponent(file.name)}`);
    view.replaceChildren(...renderResult(file, data));
  } catch (err) {
    view.replaceChildren(el('p', { class: 'hint', text: err.message }));
  }
}

const isObj = (v) => v && typeof v === 'object' && !Array.isArray(v);
const isScalar = (v) => v === null || ['number', 'string', 'boolean'].includes(typeof v) || (Array.isArray(v) && v.length <= 4 && v.every((x) => typeof x !== 'object'));

let tableId = 0;
function dataTable(caption, rowLabel, rows, columns, cellFn) {
  const id = `tbl-${++tableId}`;
  return el('div', { class: 'table-wrapper', tabindex: '0', role: 'region', 'aria-labelledby': id },
    el('table', {},
      el('caption', { id, text: caption }),
      el('thead', {}, el('tr', {}, el('th', { scope: 'col', text: rowLabel }), ...columns.map((c) => el('th', { scope: 'col', class: 'num', text: c.replaceAll('_', ' ') })))),
      el('tbody', {}, ...rows.map(([name, obj]) => el('tr', {},
        el('th', { scope: 'row', text: name }),
        ...columns.map((c) => cellFn(obj, c)))))));
}

function renderArmSummaries(title, summaries) {
  const arms = Object.entries(summaries);
  const metrics = Object.keys(arms[0][1].means);
  const preferred = ['final_composite_accuracy', 'final_closed_loop_success_rate', 'old_task_retention_ratio', 'final_task2_accuracy',
    'relative_recovery_task2', 'wasted_adaptation_steps', 'transactions_attempted', 'transactions_committed'];
  const cols = [...preferred.filter((m) => metrics.includes(m)), ...metrics.filter((m) => !preferred.includes(m))];
  const out = [el('h3', { text: `${title} (mean ± SD across seeds)` })];
  const primary = cols[0];
  out.push(barChart(arms.map(([a, s]) => ({ label: `${a} (${s.mode})`, mean: s.means[primary], sd: s.sds?.[primary] ?? 0 })), primary));
  out.push(dataTable(`${title}: per-arm metrics`, 'Arm', arms, ['mode', ...cols], (obj, c) =>
    c === 'mode' ? el('td', { text: `${obj.mode}${obj.initial_replay ? ` / ${obj.initial_replay}` : ''}` })
      : el('td', { class: 'num', text: `${fmt(obj.means[c])} ± ${fmt(obj.sds?.[c] ?? 0, 3)}` })));
  return out;
}

function renderContrasts(title, contrasts) {
  const cols = ['mean_diff', 'ci95', 'hedges_gz', 'permutation_p', 'wilcoxon_p', 'wins_ties_losses', 'treatment_mean', 'control_mean', 'n_seeds'];
  return [el('h3', { text: title }), dataTable(title, 'Contrast', Object.entries(contrasts), cols, (o, c) => {
    if (c === 'ci95') return el('td', { class: 'num', text: `[${fmt(o.ci95_low)}, ${fmt(o.ci95_high)}]` });
    const v = o[c];
    const cls = c === 'mean_diff' ? (o.ci95_low > 0 ? 'num sig' : o.ci95_high < 0 ? 'num neg' : 'num nonsig') : 'num';
    return el('td', { class: cls, text: c.endsWith('_p') ? fmtP(v) : fmt(v) });
  })];
}

function renderHolm(title, fam) {
  return [el('h3', { text: title }), dataTable(title, 'Contrast', Object.entries(fam), ['raw_p', 'holm_adjusted_p', 'significant_at_alpha'], (o, c) =>
    el('td', { class: c === 'significant_at_alpha' ? (o[c] ? 'num sig' : 'num nonsig') : 'num', text: c.endsWith('_p') ? fmtP(o[c]) : (o[c] ? 'yes' : 'no') }))];
}

function renderGeneric(title, obj) {
  const rows = Object.entries(obj);
  const cols = [...new Set(rows.flatMap(([, v]) => Object.keys(v).filter((k) => isScalar(v[k]))))];
  return [el('h3', { text: title }), dataTable(title, 'Key', rows, cols, (o, c) =>
    el('td', { class: typeof o[c] === 'number' ? 'num' : '', text: o[c] === undefined ? '—' : fmt(o[c]) }))];
}

function barChart(items, metric) {
  const W = 760, rowH = 26, padL = 230, padR = 70, H = items.length * rowH + 40;
  const max = Math.max(...items.map((i) => (i.mean ?? 0) + (i.sd ?? 0)), 1e-9);
  const min = Math.min(0, ...items.map((i) => (i.mean ?? 0) - (i.sd ?? 0)));
  const x = (v) => padL + ((v - min) / (max - min)) * (W - padL - padR);
  const root = svg('svg', { viewBox: `0 0 ${W} ${H}`, class: 'chart', role: 'img', 'aria-label': `Bar chart of ${metric} by arm with ±1 SD whiskers` });
  root.append(svg('text', { x: padL, y: 16 }, `${metric.replaceAll('_', ' ')} (±1 SD)`));
  root.append(svg('line', { x1: x(0), x2: x(0), y1: 24, y2: H - 8, class: 'axis' }));
  const best = Math.max(...items.map((i) => i.mean ?? -Infinity));
  items.forEach((it, idx) => {
    const y = 28 + idx * rowH;
    const m = it.mean ?? 0;
    root.append(svg('text', { x: padL - 8, y: y + 13, 'text-anchor': 'end' }, it.label));
    root.append(svg('rect', { x: Math.min(x(0), x(m)), y: y + 3, width: Math.max(1, Math.abs(x(m) - x(0))), height: rowH - 10, rx: 3, fill: m === best ? '#34d399' : '#38bdf8', 'fill-opacity': 0.8 }));
    if (it.sd) root.append(svg('line', { x1: x(m - it.sd), x2: x(m + it.sd), y1: y + rowH / 2 - 2, y2: y + rowH / 2 - 2, stroke: '#e2e8f0', 'stroke-width': 1.5 }));
    root.append(svg('text', { x: x(Math.max(m, m + (it.sd || 0))) + 6, y: y + 13 }, fmt(m)));
  });
  return root;
}

function fidelityChart(curve) {
  const W = 760, H = 300, pad = { l: 56, r: 20, t: 20, b: 44 };
  const gates = Object.keys(curve);
  const pts = gates.flatMap((g) => Object.values(curve[g]).map((r) => r.measured_anchor_acc_mean));
  const xmin = Math.min(...pts) - 0.02, xmax = Math.max(...pts) + 0.02;
  const x = (v) => pad.l + ((v - xmin) / (xmax - xmin)) * (W - pad.l - pad.r);
  const y = (v) => pad.t + (1 - v) * (H - pad.t - pad.b);
  const root = svg('svg', { viewBox: `0 0 ${W} ${H}`, class: 'chart', role: 'img', 'aria-label': 'False-positive and true-positive inhibition rate versus measured auxiliary anchor accuracy, per gate policy' });
  root.append(svg('line', { x1: pad.l, x2: W - pad.r, y1: y(0), y2: y(0), class: 'axis' }));
  root.append(svg('line', { x1: pad.l, x2: pad.l, y1: y(0), y2: y(1), class: 'axis' }));
  for (const t of [0, 0.25, 0.5, 0.75, 1]) root.append(svg('text', { x: pad.l - 8, y: y(t) + 4, 'text-anchor': 'end' }, `${t * 100}%`));
  for (const v of [...new Set(pts)]) root.append(svg('text', { x: x(v), y: H - 24, 'text-anchor': 'middle' }, `${(v * 100).toFixed(1)}%`));
  root.append(svg('text', { x: (W + pad.l) / 2, y: H - 6, 'text-anchor': 'middle' }, 'Measured standalone auxiliary-anchor accuracy'));
  const colors = { unweighted_gate: '#f87171', confidence_weighted_gate: '#38bdf8' };
  for (const g of gates) {
    const rows = Object.values(curve[g]).sort((a, b) => a.measured_anchor_acc_mean - b.measured_anchor_acc_mean);
    for (const [key, dash] of [['false_positive_inhibition_rate', ''], ['true_positive_inhibition_rate', '6 4']]) {
      const d = rows.map((r, i) => `${i ? 'L' : 'M'}${x(r.measured_anchor_acc_mean)},${y(r[key])}`).join(' ');
      root.append(svg('path', { d, fill: 'none', stroke: colors[g] || '#fbbf24', 'stroke-width': 2, 'stroke-dasharray': dash }));
      for (const r of rows) root.append(svg('circle', { cx: x(r.measured_anchor_acc_mean), cy: y(r[key]), r: 3, fill: colors[g] || '#fbbf24' }));
    }
  }
  const legend = el('div', { class: 'legend' }, ...gates.flatMap((g) => [
    el('span', { style: `--c:${colors[g]}`, text: `${g.replaceAll('_', ' ')} — false-positive rate (healthy)` }),
    el('span', { class: 'dashed', style: `--c:${colors[g]}`, text: `${g.replaceAll('_', ' ')} — true-positive rate (damaged)` }),
  ]));
  return [el('h3', { text: 'Inhibition-rate phase transition vs auxiliary-channel fidelity' }), root, legend];
}

function renderResult(file, data) {
  const out = [el('h2', { text: file.name }), el('p', { class: 'hint', text: `sha256 ${file.sha256} · ${(file.bytes / 1024).toFixed(1)} KB` })];
  const meta = Object.entries(data).filter(([, v]) => isScalar(v) || (Array.isArray(v) && v.every((x) => typeof x !== 'object')));
  if (meta.length) {
    out.push(el('dl', { class: 'kv' }, ...meta.flatMap(([k, v]) => [el('dt', { text: k }),
      el('dd', { text: Array.isArray(v) && v.length > 6 ? `${v.length} items (${v[0]} … ${v[v.length - 1]})` : fmt(v) })])));
  }
  if (isObj(data.curve_summary)) out.push(...fidelityChart(data.curve_summary));
  for (const [k, v] of Object.entries(data)) {
    if (!isObj(v)) continue;
    const vals = Object.values(v);
    const title = k.replaceAll('_', ' ');
    if (vals.length && vals.every((x) => isObj(x) && isObj(x.means))) out.push(...renderArmSummaries(title, v));
    else if (vals.length && vals.every((x) => isObj(x) && 'mean_diff' in x)) out.push(...renderContrasts(title, v));
    else if (vals.length && vals.every((x) => isObj(x) && 'holm_adjusted_p' in x)) out.push(...renderHolm(title, v));
    else if (vals.length && vals.every((x) => isObj(x) && Object.values(x).some(isScalar))) out.push(...renderGeneric(title, v));
    else if (vals.length && vals.every((x) => isObj(x) && Object.values(x).every(isObj))) {
      for (const [sub, inner] of Object.entries(v)) {
        const iv = Object.values(inner);
        if (iv.every((x) => isObj(x) && 'mean_diff' in x)) out.push(...renderContrasts(`${title} · ${sub}`, inner));
        else out.push(...renderGeneric(`${title} · ${sub}`, inner));
      }
    } else if (vals.every(isScalar)) {
      out.push(el('h3', { text: title }), el('dl', { class: 'kv' }, ...Object.entries(v).flatMap(([a, b]) => [el('dt', { text: a }), el('dd', { text: fmt(b) })])));
    }
  }
  out.push(el('details', {}, el('summary', { text: 'Raw JSON' }), el('pre', { text: JSON.stringify(data, null, 2) })));
  return out;
}

/* ---------------- Evidence tab (filterable, sortable table) ---------------- */
let evidenceRows = [];
const collator = new Intl.Collator(undefined, { numeric: true, sensitivity: 'base' });

async function loadEvidence() {
  const tbody = $('#evTable tbody');
  try {
    const ev = await api('/api/evidence');
    evidenceRows = ev.records.map((r) => {
      const tr = el('tr', {},
        el('th', { scope: 'row', text: r.id, title: [r.source_file, r.notes].filter(Boolean).join(' — ') }),
        el('td', { text: r.project ?? 'null' }),
        el('td', { text: r.mechanism ?? 'null' }),
        el('td', { text: r.failure_type ?? 'null' }),
        el('td', { text: r.unit ?? 'null' }),
        el('td', { class: `num ${r.effect > 0 ? 'sig' : r.effect < 0 ? 'neg' : ''}`, 'data-value': r.effect ?? '', text: fmt(r.effect) }),
        el('td', { class: 'num', 'data-value': r.se ?? '', text: fmt(r.se) }),
        el('td', { class: 'num', 'data-value': r.n_seeds ?? '', text: fmt(r.n_seeds) }),
        el('td', { text: r.tier ?? 'null' }),
        el('td', { text: r.outcome ?? 'null' }));
      tr.dataset.search = [r.id, r.project, r.mechanism, r.failure_type, r.task_family, r.metric, r.campaign, r.replication].join(' ').toLowerCase();
      tr.dataset.tier = r.tier ?? '';
      tr.dataset.outcome = r.outcome ?? '';
      return { r, tr };
    });
    tbody.replaceChildren(...evidenceRows.map((x) => x.tr));
    const fill = (sel, key) => {
      const opts = [...new Set(ev.records.map((r) => r[key]).filter(Boolean))].sort(collator.compare);
      $(sel).replaceChildren(el('option', { value: '', text: 'All' }), ...opts.map((o) => el('option', { value: o, text: o })));
    };
    fill('#evTier', 'tier');
    fill('#evOutcome', 'outcome');
    applyEvidenceFilter();
  } catch (err) {
    tbody.replaceChildren(el('tr', {}, el('td', { colspan: '10', text: err.message })));
  }
}

function applyEvidenceFilter() {
  const q = $('#evSearch').value.trim().toLowerCase();
  const tier = $('#evTier').value;
  const outcome = $('#evOutcome').value;
  let shown = 0;
  for (const { tr } of evidenceRows) {
    const ok = (!q || tr.dataset.search.includes(q)) && (!tier || tr.dataset.tier === tier) && (!outcome || tr.dataset.outcome === outcome);
    tr.hidden = !ok;
    if (ok) shown++;
  }
  $('#evCount').textContent = `${shown} of ${evidenceRows.length} records shown`;
}
$('#evSearch').addEventListener('input', applyEvidenceFilter);
$('#evTier').addEventListener('change', applyEvidenceFilter);
$('#evOutcome').addEventListener('change', applyEvidenceFilter);

const evTable = $('#evTable');
function sortEvidenceBy(button) {
  const th = button.closest('th');
  const direction = th.getAttribute('aria-sort') === 'ascending' ? 'descending' : 'ascending';
  for (const h of th.parentElement.cells) h.removeAttribute('aria-sort');
  th.setAttribute('aria-sort', direction);
  const key = button.dataset.key;
  const numeric = th.dataset.type === 'number';
  const factor = direction === 'ascending' ? 1 : -1;
  const val = (x) => x.r[key];
  evidenceRows.sort((a, b) => {
    const va = val(a), vb = val(b);
    if (va === null || va === undefined) return 1;
    if (vb === null || vb === undefined) return -1;
    return factor * (numeric ? va - vb : collator.compare(String(va), String(vb)));
  });
  const tbody = evTable.tBodies[0];
  const move = typeof tbody.moveBefore === 'function' ? (n) => tbody.moveBefore(n, null) : (n) => tbody.append(n);
  for (const { tr } of evidenceRows) move(tr);
  $('#sortStatus').textContent = `Sorted by ${button.textContent.trim()}, ${direction}, ${evidenceRows.length} rows`;
}
evTable.addEventListener('command', (e) => {
  if (e.command === '--sort') sortEvidenceBy(e.source);
});
if (!('commandForElement' in HTMLButtonElement.prototype)) {
  for (const button of evTable.tHead.querySelectorAll('button[command="--sort"]')) {
    button.addEventListener('click', () => sortEvidenceBy(button));
  }
}

/* ---------------- Inspector tab ---------------- */
function loadInspector() {
  const f = $('#inspectorFrame');
  f.src = `${f.dataset.src}?t=${Date.now()}`;
}

refreshStatus();
loadHeadlines();
pollJob();
setInterval(refreshStatus, 10000);

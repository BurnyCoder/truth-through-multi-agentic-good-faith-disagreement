"""Real-time FastAPI live accuracy, Brier, spend & steelman transcript dashboard (localhost:8765)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from tgfd.config import RESULTS_DIR, RUNS_DIR, SEED_RUNS_DIR
from tgfd.eval.metrics import summarize_run_records

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>TGFD Live Experiment Monitor</title>
<style>
  :root { --bg:#0d1117; --card:#161b22; --border:#30363d; --text:#e6edf3; --muted:#8b949e; --blue:#58a6ff; --green:#3fb950; --orange:#d29922; --red:#f85149; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; background:var(--bg); color:var(--text); padding:20px; }
  h1 { margin:0 0 6px; font-size:1.5rem; }
  .sub { color:var(--muted); margin-bottom:18px; font-size:0.9rem; }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px; margin-bottom:18px; }
  .card { background:var(--card); border:1px solid var(--border); border-radius:10px; padding:14px 16px; }
  .kpi-label { color:var(--muted); font-size:0.78rem; text-transform:uppercase; letter-spacing:0.05em; }
  .kpi-val { font-size:1.65rem; font-weight:700; margin-top:4px; }
  .bar-wrap { height:10px; background:#21262d; border-radius:6px; overflow:hidden; margin-top:8px; }
  .bar-fill { height:100%; background:linear-gradient(90deg,var(--green),var(--blue)); transition:width 0.3s; }
  table { width:100%; border-collapse:collapse; font-size:0.88rem; }
  th, td { padding:9px 10px; border-bottom:1px solid var(--border); text-align:left; }
  th { color:var(--muted); font-weight:600; }
  .pill { display:inline-block; padding:2px 8px; border-radius:999px; font-size:0.75rem; font-weight:600; }
  .pill-ok { background:rgba(63,185,80,0.16); color:var(--green); }
  .pill-warn { background:rgba(210,153,34,0.18); color:var(--orange); }
  .pill-bad { background:rgba(248,81,73,0.18); color:var(--red); }
  .feed { max-height:420px; overflow-y:auto; display:flex; flex-direction:column; gap:10px; }
  .turn { background:#0f141c; border:1px solid var(--border); border-radius:8px; padding:10px 12px; font-size:0.84rem; }
  .turn-hdr { display:flex; justify-content:space-between; color:var(--blue); font-weight:600; margin-bottom:4px; }
  .mono { font-family:ui-monospace,SFMono-Regular,Consolas,monospace; }
</style>
</head>
<body>
  <h1>Truth Through Good-Faith Disagreement — Live Monitor</h1>
  <div class="sub">Auto-refreshes every 2s from local JSONL telemetry &amp; atomic USD budget ledger (hard stop read from <code>results/budget_ledger.json</code>).</div>
  <div class="grid">
    <div class="card">
      <div class="kpi-label">Cumulative Spend</div>
      <div class="kpi-val mono" id="spent">$0.0000</div>
      <div class="bar-wrap"><div class="bar-fill" id="budgetBar" style="width:0%"></div></div>
      <div class="sub" style="margin:6px 0 0" id="budgetNote">0% of hard stop</div>
    </div>
    <div class="card">
      <div class="kpi-label">Total Claude Code API Calls</div>
      <div class="kpi-val mono" id="calls">0</div>
      <div class="sub" style="margin:6px 0 0" id="tokens">0 in / 0 out tokens</div>
    </div>
    <div class="card">
      <div class="kpi-label">Active / Completed Runs</div>
      <div class="kpi-val mono" id="runsCount">0</div>
      <div class="sub" style="margin:6px 0 0" id="lastUpdate">Waiting...</div>
    </div>
    <div class="card">
      <div class="kpi-label">GFD-Full Live Track A</div>
      <div class="kpi-val mono" id="gfdLive">—</div>
      <div class="sub" style="margin:6px 0 0" id="gfdBrier">Brier: — | NCR: —</div>
    </div>
  </div>

  <div class="card" style="margin-bottom:18px;">
    <h3 style="margin:0 0 10px;">Live Run Metrics</h3>
    <div style="overflow-x:auto;">
      <table>
        <thead>
          <tr><th>Run ID</th><th>Condition</th><th>Items</th><th>Track A Acc</th><th>Brier</th><th>ECE</th><th>NCR</th><th>ITT (Real/Decoy)</th><th>Fallacy Rej.</th><th>Spend ($)</th></tr>
        </thead>
        <tbody id="runsTable"><tr><td colspan="10" style="color:var(--muted);">No runs started yet.</td></tr></tbody>
      </table>
    </div>
  </div>

  <div class="card">
    <h3 style="margin:0 0 10px;">Latest Live Agent Turns (Steelmans, Cruxes &amp; Belief Updates)</h3>
    <div class="feed" id="feed"></div>
  </div>

<script>
const pct = v => (v == null ? '—' : (v * 100).toFixed(1) + '%');
const num = (v, d=3) => (v == null ? '—' : Number(v).toFixed(d));
async function refresh() {
  try {
    const r = await fetch('/api/live');
    const data = await r.json();
    const b = data.budget || {};
    const spent = Number(b.spent_usd || 0);
    const limit = Number(b.hard_limit_usd || 17.0);  // config.ABSOLUTE_MAX_BUDGET_USD
    const frac = Math.min(100, (spent / limit) * 100);
    document.getElementById('spent').textContent = '$' + spent.toFixed(4);
    document.getElementById('budgetBar').style.width = frac.toFixed(1) + '%';
    document.getElementById('budgetNote').textContent = `${frac.toFixed(1)}% of $${limit.toFixed(2)} hard stop`;
    document.getElementById('calls').textContent = b.total_calls || 0;
    const inTot = b.total_input_tokens_incl_cache != null ? b.total_input_tokens_incl_cache : (b.total_input_tokens || 0);
    document.getElementById('tokens').textContent = `${inTot.toLocaleString()} in (incl. cache) / ${(b.total_output_tokens||0).toLocaleString()} out`;
    document.getElementById('runsCount').textContent = data.runs.length;
    document.getElementById('lastUpdate').textContent = 'Updated ' + new Date().toLocaleTimeString();

    const gfd = data.runs.find(x => x.run_id === 'R04_gfd_full');
    if (gfd && gfd.track_a) {
      document.getElementById('gfdLive').textContent = pct(gfd.track_a.accuracy) + ` (N=${gfd.track_a.n})`;
      const ncr = gfd.track_a.dynamics ? gfd.track_a.dynamics.net_correction_rate : null;
      document.getElementById('gfdBrier').textContent = `Brier: ${num(gfd.track_a.brier)} | NCR: ${ncr == null ? '—' : (ncr*100).toFixed(1)+'pp'}`;
    }

    const tb = document.getElementById('runsTable');
    if (data.runs.length) {
      tb.innerHTML = data.runs.map(x => {
        const ta = x.track_a || {};
        const dyn = ta.dynamics || {};
        const itt = x.itt || {};
        const pf = x.planted_fallacy || {};
        const ittStr = itt.real_mean_fidelity != null ? `${num(itt.real_mean_fidelity,2)} / ${num(itt.decoy_mean_fidelity,2)}` : '—';
        return `<tr>
          <td class="mono">${x.run_id}</td>
          <td>${x.condition}</td>
          <td class="mono">${x.n_total}</td>
          <td class="mono">${pct(ta.accuracy)}</td>
          <td class="mono">${num(ta.brier)}</td>
          <td class="mono">${num(ta.ece)}</td>
          <td class="mono">${dyn.net_correction_rate == null ? '—' : (dyn.net_correction_rate*100).toFixed(1)+'pp'}</td>
          <td class="mono">${ittStr}</td>
          <td class="mono">${pct(pf.rejection_rate)}</td>
          <td class="mono">$${num(x.total_cost_usd, 4)}</td>
        </tr>`;
      }).join('');
    }

    const feed = document.getElementById('feed');
    feed.innerHTML = (data.recent_turns || []).map(t => {
      const o = t.output || {};
      const body = o.steelman_of_opponent
        ? `<b>Steelman → ${o.target_agent_id}:</b> ${o.steelman_of_opponent.slice(0,220)}...<br/><b>Cruxes:</b> ${(o.identified_cruxes||[]).join(' | ')}<br/><b>Updated:</b> ${o.updated_choice} (p=${o.updated_credence}, ${o.update_driver})`
        : o.synthesis_summary
        ? `<b>Synthesis:</b> ${o.final_choice} (p=${o.calibrated_confidence}) — ${o.synthesis_summary.slice(0,260)}`
        : `<b>Choice:</b> ${o.choice || '—'} (p=${o.credence ?? '—'}) — ${(o.answer_summary || o.rebuttal || '').slice(0,220)}`;
      return `<div class="turn">
        <div class="turn-hdr"><span>${t.run_id} · ${t.item_id} · ${t.stage} · ${t.agent_id}</span><span class="mono">$${Number((t.telemetry||{}).cost_usd||0).toFixed(5)}</span></div>
        <div>${body}</div>
      </div>`;
    }).join('') || '<div style="color:var(--muted);">Awaiting turns...</div>';
  } catch (e) {
    console.error(e);
  }
}
refresh();
setInterval(refresh, 2000);
</script>
</body>
</html>
"""


def create_app(results_dir: Path = RESULTS_DIR, runs_dir: Path = RUNS_DIR, seed_runs_dir: Path = SEED_RUNS_DIR) -> FastAPI:
    app = FastAPI(title="TGFD Live Experiment Monitor")

    @app.get("/", response_class=HTMLResponse)
    async def index() -> str:
        return DASHBOARD_HTML

    @app.get("/api/live")
    async def live_state() -> dict[str, Any]:
        ledger_path = results_dir / "budget_ledger.json"
        budget = json.loads(ledger_path.read_text(encoding="utf-8")) if ledger_path.exists() else {}
        events_path = results_dir / "budget_events.jsonl"
        if events_path.exists():
            in_nc = cr = cc = 0
            for ln in events_path.read_text(encoding="utf-8").splitlines():
                if not ln.strip():
                    continue
                ev = json.loads(ln)
                in_nc += int(ev.get("input_tokens", 0))
                cr += int(ev.get("cache_read_tokens", 0))
                cc += int(ev.get("cache_creation_tokens", 0))
            budget["total_cache_read_tokens"] = cr
            budget["total_cache_creation_tokens"] = cc
            budget["total_input_tokens_incl_cache"] = in_nc + cr + cc

        runs: list[dict[str, Any]] = []
        recent_turns: list[dict[str, Any]] = []
        # R00-R11b live in runs_dir; the R12 seed replicates (preregistration §11) in seed_runs_dir, scanned last so
        # their newest turns fill the "recent turns" feed while R12 is running.
        subs = [sub for base in (runs_dir, seed_runs_dir) if base.exists() for sub in sorted(base.iterdir())]
        if subs:
            for sub in subs:
                if not sub.is_dir():
                    continue
                ip = sub / "items.jsonl"
                if ip.exists():
                    recs = [json.loads(ln) for ln in ip.read_text(encoding="utf-8").splitlines() if ln.strip()]
                    if recs:
                        runs.append(summarize_run_records(recs))
                tp = sub / "turns.jsonl"
                if tp.exists():
                    lines = [ln for ln in tp.read_text(encoding="utf-8").splitlines() if ln.strip()]
                    for ln in lines[-8:]:
                        recent_turns.append(json.loads(ln))

        recent_turns = recent_turns[-20:][::-1]
        return {"budget": budget, "runs": runs, "recent_turns": recent_turns}

    return app

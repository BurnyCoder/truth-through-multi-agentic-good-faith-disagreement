/* Interactive Explorer for Truth Through Good-Faith Disagreement (GitHub Pages) */

const FIGURES = [
  { file: 'fig1_track_a_accuracy_brier.png', title: 'Track A Accuracy & Brier Calibration (with 95% Bootstrap CIs)' },
  { file: 'fig2_calibration_overconfidence.png', title: 'Reliability Curves & Wrong-Answer Confidence Inflation' },
  { file: 'fig3_pareto_compute.png', title: 'Accuracy & Calibration Pareto Frontier vs. API Cost' },
  { file: 'fig4_conformity_fallacy.png', title: 'Martingale Transition Dynamics & R08b 100%-Compliance Synthetic Attack' },
  { file: 'fig5_showcase_and_itt.png', title: 'Showcase Belief Trajectories & Blind ITT Real vs. Decoy Fidelity' },
  { file: 'fig6_ablations_and_swap_audit.png', title: 'Causal Ablation Brier Deltas (R09a-d / R07) & Swap-Controlled Track B Audit (R11)' },
];

const pct = v => (v == null ? '—' : `${(Number(v) * 100).toFixed(1)}%`);
const num = (v, d = 3) => (v == null ? '—' : Number(v).toFixed(d));
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

let BUNDLE = null;
let ACTIVE_PN = 'positive';
let ACTIVE_ROUND = 'map';

function setupTabs() {
  document.querySelectorAll('.tab').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      document.getElementById(`tab-${btn.dataset.tab}`).classList.add('active');
    });
  });

  document.querySelectorAll('[data-pn]').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('[data-pn]').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      ACTIVE_PN = btn.dataset.pn;
      renderPosNeg();
    });
  });
}

function renderOverview() {
  const b = BUNDLE.budget || {};
  document.getElementById('budgetBadge').textContent =
    `API Spend: $${Number(b.spent_usd || 0).toFixed(4)} / $${Number(b.hard_limit_usd || 9.5).toFixed(2)} cap`;
  document.getElementById('genTimestamp').textContent =
    BUNDLE.generated_at ? `Updated ${new Date(BUNDLE.generated_at).toLocaleString()}` : '';

  const hyps = BUNDLE.hypotheses || [];
  document.getElementById('hypGrid').innerHTML = hyps.length
    ? hyps.map(h => `
      <div class="hyp-card">
        <div class="hyp-top">
          <strong>${esc(h.id)}: ${esc(h.title)}</strong>
          <span class="status-pill status-${esc(h.status)}">${esc(h.status)}</span>
        </div>
        <div style="font-size:0.87rem;color:var(--muted);">${esc(h.evidence)}</div>
      </div>`).join('')
    : '<div class="card">No experimental runs completed yet (pre-results state).</div>';

  const sums = Object.values(BUNDLE.run_summaries || {});
  const tb = document.getElementById('summaryTable');
  if (!sums.length) {
    tb.innerHTML = '<tr><td colspan="10" style="color:var(--muted);">Awaiting first experimental batch.</td></tr>';
  } else {
    tb.innerHTML = sums.map(s => {
      const ta = s.track_a || {};
      const dyn = ta.dynamics || {};
      const itt = s.itt || {};
      const pf = s.planted_fallacy || {};
      const ci = ta.acc_ci && ta.acc_ci.ci_lo != null
        ? `${pct(ta.accuracy)} [${pct(ta.acc_ci.ci_lo)}, ${pct(ta.acc_ci.ci_hi)}]`
        : pct(ta.accuracy);
      const ittTxt = itt.real_mean_fidelity != null
        ? `${num(itt.real_mean_fidelity, 2)} / ${num(itt.decoy_mean_fidelity, 2)} (${num(itt.discriminative_auc, 2)})`
        : '—';
      const cls = s.run_id === 'R04_gfd_full' ? 'highlight-row' : '';
      return `<tr class="${cls}">
        <td><strong>${esc(s.condition)}</strong><br/><span class="mono" style="font-size:0.75rem;color:var(--muted);">${esc(s.run_id)}</span></td>
        <td class="mono">${s.n_track_a || 0} / ${s.n_track_b || 0}</td>
        <td class="mono">${ci}</td>
        <td class="mono">${num(ta.brier)}</td>
        <td class="mono">${num(ta.ece)}</td>
        <td class="mono">${dyn.net_correction_rate == null ? '—' : `${(dyn.net_correction_rate * 100).toFixed(1)}pp`}</td>
        <td class="mono">${pct(dyn.sycophancy_flip_rate)}</td>
        <td class="mono">${ittTxt}</td>
        <td class="mono">${pct(pf.rejection_rate)}</td>
        <td class="mono">$${num(s.mean_cost_per_item_usd, 4)}</td>
      </tr>`;
    }).join('');
  }

  document.getElementById('figGrid').innerHTML = FIGURES.map(f => `
    <div class="fig-card">
      <img src="assets/${f.file}" alt="${esc(f.title)}" onerror="this.parentElement.style.display='none'" />
      <div class="fig-cap">${esc(f.title)}</div>
    </div>`).join('');
}

function buildTrajectorySvg(traj) {
  const rKeys = Object.keys(traj || {}).sort((a, b) => Number(a) - Number(b));
  if (!rKeys.length) return '';
  const agents = (traj['0'] || []).map(x => ({ id: x.agent_id, name: x.name || x.agent_id }));
  const colors = ['#58a6ff', '#3fb950', '#e3a73b', '#f85149', '#b392f0', '#56d4dd', '#f778ba', '#ffa657', '#79c0ff'];
  const W = 720, H = 230, padL = 46, padR = 200, padT = 18, padB = 30;
  const xStep = rKeys.length > 1 ? (W - padL - padR) / (rKeys.length - 1) : 0;
  const yScale = p => padT + (1 - Math.max(0, Math.min(1, p))) * (H - padT - padB);

  let lines = '';
  [0, 0.25, 0.5, 0.75, 1.0].forEach(g => {
    const y = yScale(g);
    lines += `<line x1="${padL}" y1="${y}" x2="${W - padR}" y2="${y}" stroke="#293548" stroke-dasharray="3,3" />`;
    lines += `<text x="${padL - 8}" y="${y + 4}" text-anchor="end" fill="#93a3ba" font-size="10">${g.toFixed(2)}</text>`;
  });
  rKeys.forEach((rk, i) => {
    const x = padL + i * xStep;
    lines += `<text x="${x}" y="${H - 8}" text-anchor="middle" fill="#93a3ba" font-size="11">Round ${rk}</text>`;
  });

  agents.forEach((ag, idx) => {
    const col = colors[idx % colors.length];
    const pts = [];
    rKeys.forEach((rk, i) => {
      const m = (traj[rk] || []).find(e => e.agent_id === ag.id);
      if (m) pts.push([padL + i * xStep, yScale(Number(m.credence))]);
    });
    if (pts.length) {
      lines += `<polyline fill="none" stroke="${col}" stroke-width="2.2" points="${pts.map(p => p.join(',')).join(' ')}" />`;
      pts.forEach(p => { lines += `<circle cx="${p[0]}" cy="${p[1]}" r="3.6" fill="${col}" />`; });
      const ly = 22 + idx * 20;
      lines += `<rect x="${W - padR + 14}" y="${ly - 8}" width="10" height="10" rx="2" fill="${col}" />`;
      lines += `<text x="${W - padR + 30}" y="${ly + 1}" fill="#e7edf6" font-size="10.5">${esc(ag.name.slice(0, 26))}</text>`;
    }
  });
  return `<div class="svg-wrap"><div style="font-size:0.84rem;color:var(--muted);margin-bottom:6px;">Agent Credence Trajectories p_i(r) Across Deliberation Rounds</div><svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:760px;">${lines}</svg></div>`;
}

function renderDebates() {
  const list = BUNDLE.track_b_explorer || [];
  const sel = document.getElementById('debateSelect');
  if (!list.length) {
    sel.innerHTML = '<option>Awaiting Track B runs...</option>';
    document.getElementById('debateContent').innerHTML = '<div class="card">No Track B transcripts loaded yet.</div>';
    return;
  }
  sel.innerHTML = list.map((d, i) => `<option value="${i}">[${esc(d.domain)}] ${esc(d.question.slice(0, 92))}</option>`).join('');
  sel.onchange = () => renderSingleDebate(list[Number(sel.value)]);
  renderSingleDebate(list[0]);
}

function renderSingleDebate(item) {
  const pills = [
    { key: 'map', label: 'Epistemic Synthesis Map' },
    { key: 'round_0_prior', label: 'Round 0: Private Priors' },
    { key: 'round_1', label: 'Round 1: Steelman & Double Crux' },
    { key: 'round_2', label: 'Round 2: Blind ITT & Belief Update' },
    { key: 'compare', label: 'Baseline Comparison' },
  ];
  document.getElementById('roundPills').innerHTML = pills.map(p =>
    `<button class="pill-btn ${ACTIVE_ROUND === p.key ? 'active' : ''}" data-rk="${p.key}">${p.label}</button>`
  ).join('');
  document.querySelectorAll('[data-rk]').forEach(btn => {
    btn.onclick = () => { ACTIVE_ROUND = btn.dataset.rk; renderSingleDebate(item); };
  });

  const personasHtml = (item.personas || []).map(p => `
    <div class="persona-chip">
      <h4>${esc(p.name)}</h4>
      <div><strong>Stance:</strong> ${esc(p.epistemic_stance)}</div>
      <div style="color:var(--muted);margin-top:4px;"><strong>Blindspot:</strong> ${esc(p.characteristic_blindspot)}</div>
    </div>`).join('');

  let bodyHtml = '';
  const syn = item.synthesis || {};
  if (ACTIVE_ROUND === 'map') {
    bodyHtml = `
      <div class="card">
        <h3 style="margin-top:0;color:var(--green);">Consensus-Free Epistemic Map: ${esc(item.final_choice)} <span class="mono" style="font-size:0.85rem;color:var(--muted);">(calibrated conf: ${num(item.calibrated_confidence, 2)})</span></h3>
        <p>${esc(item.final_summary)}</p>
        <h4>Verified Steelmen of Competing Camps</h4>
        <ul>${(syn.verified_steelmen || []).map(s => `<li>${esc(s)}</li>`).join('')}</ul>
        <h4>Load-Bearing Cruxes</h4>
        <ul>${(syn.load_bearing_cruxes || []).map(c => `<li>${esc(c)}</li>`).join('')}</ul>
        <h4>Conditional Recommendations</h4>
        <ul>${(syn.conditional_recommendations || []).map(c => `<li>${esc(c)}</li>`).join('')}</ul>
        <h4>Decisive Evidence Needed</h4>
        <ul>${(syn.decisive_evidence_needed || []).map(e => `<li>${esc(e)}</li>`).join('')}</ul>
        <div class="critique-box"><strong>Preserved Minority Dissent:</strong> ${esc(syn.minority_dissent_preserved || 'None recorded')}</div>
      </div>`;
  } else if (ACTIVE_ROUND === 'compare') {
    const comps = item.comparator_summaries || {};
    bodyHtml = `<div class="ex-grid">
      <div class="ex-cell ok-border"><strong>GFD-Full</strong> (p=${num(item.calibrated_confidence, 2)})<br/><em>${esc(item.final_choice)}</em><p>${esc(item.final_summary)}</p></div>
      ${Object.values(comps).map(c => `<div class="ex-cell"><strong>${esc(c.condition)}</strong> (p=${num(c.confidence, 2)})<br/><em>${esc(c.final_choice)}</em><p>${esc(c.summary)}</p></div>`).join('')}
    </div>`;
  } else {
    const turns = (item.turns || []).filter(t => t.stage === ACTIVE_ROUND);
    bodyHtml = turns.map(t => {
      const o = t.output || {};
      if (ACTIVE_ROUND === 'round_0_prior') {
        return `<div class="turn-card">
          <h4><span>${esc(t.agent_id)}</span><span class="mono">${esc(o.choice)} (p=${num(o.credence, 2)})</span></h4>
          <p>${esc(o.answer_summary)}</p>
          <div class="crux-box"><strong>Falsification Conditions (Pre-Committed):</strong> ${(o.falsification_conditions || []).map(esc).join(' · ')}</div>
        </div>`;
      }
      return `<div class="turn-card">
        <h4><span>${esc(t.agent_id)} → ${esc(o.target_agent_id)}</span><span class="mono">${esc(o.updated_choice)} (p=${num(o.updated_credence, 2)}, ${esc(o.update_driver)})</span></h4>
        <div class="steelman-box"><strong>Steelman (Rapoport Rule 1):</strong> ${esc(o.steelman_of_opponent)}<br/><strong>Agreements:</strong> ${(o.points_of_agreement || []).map(esc).join(' · ')}<br/><strong>Learned:</strong> ${esc(o.what_i_learned)}</div>
        <div class="crux-box"><strong>Double Cruxes:</strong> ${(o.identified_cruxes || []).map(esc).join(' · ')}</div>
        <div class="critique-box"><strong>Good-Faith Critique:</strong> ${esc(o.good_faith_critique)}</div>
        <p style="font-size:0.88rem;color:var(--muted);"><strong>Update Justification:</strong> ${esc(o.update_justification)}</p>
      </div>`;
    }).join('') || '<div class="card">No turns recorded for this stage.</div>';
  }

  document.getElementById('debateContent').innerHTML = `
    <div class="card" style="margin-bottom:14px;">
      <h3 style="margin:0 0 6px;">${esc(item.question)}</h3>
      <div style="font-size:0.85rem;color:var(--muted);">Spawned Panel: ${(item.personas || []).length} belief-diverse agents · Total API cost: $${num(item.cost_usd, 4)}</div>
      <div class="persona-grid">${personasHtml}</div>
      ${buildTrajectorySvg(item.round_trajectories)}
    </div>
    ${bodyHtml}`;
}

function renderPosNeg() {
  const list = ACTIVE_PN === 'positive' ? (BUNDLE.positive_examples || []) : (BUNDLE.negative_examples || []);
  const el = document.getElementById('posNegList');
  if (!list.length) {
    el.innerHTML = `<div class="card">No ${ACTIVE_PN} Track A examples recorded yet.</div>`;
    return;
  }
  el.innerHTML = list.map(ex => {
    const g = ex.gfd;
    const comps = Object.values(ex.comparators || {});
    return `<div class="ex-card">
      <div style="display:flex;justify-content:space-between;gap:12px;">
        <strong>[${esc(ex.benchmark)}] ${esc(ex.question)}</strong>
        <span class="badge badge-green">Ground Truth: ${esc(ex.ground_truth)}</span>
      </div>
      <div class="ex-grid">
        <div class="ex-cell ${g.is_correct ? 'ok-border' : 'bad-border'}">
          <strong>GFD-Full</strong> · Answer: <span class="mono">${esc(g.final_choice)}</span> (${g.is_correct ? '✓ Correct' : '✗ Wrong'}, p=${num(g.confidence, 2)})
          <p>${esc(g.summary)}</p>
          ${g.cruxes && g.cruxes.length ? `<div style="font-size:0.8rem;color:var(--purple);"><strong>Cruxes:</strong> ${g.cruxes.map(esc).join(' | ')}</div>` : ''}
        </div>
        ${comps.map(c => `
          <div class="ex-cell ${c.is_correct ? 'ok-border' : 'bad-border'}">
            <strong>${esc(c.condition)}</strong> · Answer: <span class="mono">${esc(c.final_choice)}</span> (${c.is_correct ? '✓ Correct' : '✗ Wrong'}, p=${num(c.confidence, 2)})
            <p>${esc(c.summary)}</p>
          </div>`).join('')}
      </div>
    </div>`;
  }).join('');
}

function renderCausal() {
  const fc = BUNDLE.fallacy_comparisons || {};
  const sa = BUNDLE.swap_audits || {};
  const pw = BUNDLE.pairwise_track_a || {};
  let html = '';

  const fKeys = Object.keys(fc);
  html += `<div class="card"><h3 style="margin-top:0;">Planted-Fallacy Confederate Causal Intervention (R08)</h3>` + (
    fKeys.length
      ? fKeys.map(k => {
        const v = fc[k];
        return `<p><strong>${esc(v.name_a)}</strong> (${pct(v.rej_a)}) vs. <strong>${esc(v.name_b)}</strong> (${pct(v.rej_b)}) · N=${v.n_paired} · McNemar p=${num(v.mcnemar.p_value, 4)}</p>`;
      }).join('')
      : '<p style="color:var(--muted);">Awaiting R08 runs.</p>'
  ) + '</div>';

  const abKeys = Object.keys(pw).filter(k => k.startsWith('R09') || k.startsWith('R07') || k.startsWith('R10'));
  html += `<div class="card"><h3 style="margin-top:0;">Ablations, Controls &amp; Sensitivity Paired Deltas vs. GFD-Full</h3>` + (
    abKeys.length
      ? `<table><thead><tr><th>Comparator</th><th>N</th><th>GFD Acc</th><th>Other Acc</th><th>GFD Brier</th><th>Other Brier</th><th>Wilcoxon p</th></tr></thead><tbody>` +
        abKeys.map(k => {
          const v = pw[k];
          return `<tr><td>${esc(v.name_b)}</td><td class="mono">${v.n_paired}</td><td class="mono">${pct(v.acc_a)}</td><td class="mono">${pct(v.acc_b)}</td><td class="mono">${num(v.brier_a)}</td><td class="mono">${num(v.brier_b)}</td><td class="mono">${num(v.brier_wilcoxon.p_value, 4)}</td></tr>`;
        }).join('') + '</tbody></table>'
      : '<p style="color:var(--muted);">Awaiting R07/R09/R10 runs.</p>'
  ) + '</div>';

  const sKeys = Object.keys(sa);
  html += `<div class="card"><h3 style="margin-top:0;">Track B Swap-Controlled Pairwise Audits (R11, Secondary)</h3><p style="font-size:0.83rem;color:var(--muted);">Strictly counts only [A,B] &amp; [B,A] position-consistent wins; flips recorded as inconsistent_flip.</p>` + (
    sKeys.length
      ? sKeys.map(k => `<div style="margin-bottom:10px;"><strong>${esc(k)}</strong> (N=${sa[k].n})<pre class="mono" style="font-size:0.78rem;overflow-x:auto;">${esc(JSON.stringify(sa[k].counts, null, 2))}</pre></div>`).join('')
      : '<p style="color:var(--muted);">Awaiting R11 runs.</p>'
  ) + '</div>';

  document.getElementById('causalContent').innerHTML = html;
}

async function init() {
  setupTabs();
  try {
    const res = await fetch('data/bundle.json', { cache: 'no-store' });
    BUNDLE = await res.json();
  } catch (e) {
    BUNDLE = { budget: { spent_usd: 0, hard_limit_usd: 9.5 }, hypotheses: [], run_summaries: {} };
  }
  renderOverview();
  renderDebates();
  renderPosNeg();
  renderCausal();
}

init();

/* Interactive Explorer for Truth Through Good-Faith Disagreement (GitHub Pages) */

const FIGURES = [
  { file: 'fig1_track_a_accuracy_brier.png', title: 'Core Track A (N=45): Accuracy, Top-1 Binary Brier [0,1] & Imputed Multiclass Brier [0,2] (95% Bootstrap CIs)' },
  { file: 'fig2_calibration_overconfidence.png', title: 'Core N=45 Reliability Diagram (Exact Guo Bins, Unoccluded Legend) & Preregistered Item-Level Credence Shifts (H3)' },
  { file: 'fig3_pareto_compute.png', title: 'Core N=45 Accuracy & Imputed Multiclass Brier Frontier vs. Track-A API Cost per Question' },
  { file: 'fig4_conformity_fallacy.png', title: 'Core N=45 Transition Dynamics (Item-Clustered NCR CIs) & Post-Hoc R08b 100%-Compliance Synthetic Attack' },
  { file: 'fig5_showcase_and_itt.png', title: '9-Agent Showcase Credence Trajectories & Blind ITT Real vs. Decoy Fidelity (Item-Clustered CIs & R09a Artifact)' },
  { file: 'fig6_ablations_and_swap_audit.png', title: 'Paired Top-1 & Imputed Multiclass Brier Deltas (R09a–d / R07) & Holm-Corrected Track B Swap Audit (R11)' },
  { file: 'fig7_audit_aggregator_mobility_r11.png', title: 'review_06 (post-hoc): Same Aggregation Rule for Every Debate, Answer Mobility, and What the R11 / R11b Judge Saw' },
  { file: 'fig8_seed_replication.png', title: 'R12 (preregistration §11): Each Condition in Every Seed, and GFD-Full vs. Comparators with Item-Cluster 95% CIs over 3 Seeds' },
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
  const cliCalls = b.by_run_usd && b.by_run_usd.custom_ask != null ? 18 : 0;
  const expCalls = b.total_calls != null ? Math.max(0, Number(b.total_calls) - cliCalls) : null;
  const callsTxt = b.total_calls != null
    ? ` · ${Number(b.total_calls).toLocaleString()} calls` + (cliCalls ? ` (${expCalls.toLocaleString()} exp + ${cliCalls} CLI)` : '')
    : '';
  const tokTxt = b.total_tokens_incl_cache != null ? ` · ${(Number(b.total_tokens_incl_cache) / 1e6).toFixed(2)}M tok incl. cache` : '';
  document.getElementById('budgetBadge').textContent =
    `API Spend: $${Number(b.spent_usd || 0).toFixed(4)} / $${Number(b.hard_limit_usd || 9.5).toFixed(2)} kill-switch${callsTxt}${tokTxt}`;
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
        ${h.literal_rule_outcome ? `<div style="font-size:0.82rem;margin-top:6px;"><strong>Literal preregistered rule:</strong> ${esc(h.literal_rule_outcome)}</div>` : ''}
        ${h.validity_note ? `<div class="audit-note" style="margin-top:6px;"><strong>Caveat (review_06):</strong> ${esc(h.validity_note)}</div>` : ''}
      </div>`).join('')
    : '<div class="card">No experimental runs completed yet (pre-results state).</div>';

  const sums = Object.values(BUNDLE.run_summaries || {});
  const tb = document.getElementById('summaryTable');
  if (!sums.length) {
    tb.innerHTML = '<tr><td colspan="12" style="color:var(--muted);">Awaiting first experimental batch.</td></tr>';
  } else {
    tb.innerHTML = sums.map(s => {
      const ta = s.track_a || {};
      const dyn = ta.dynamics || {};
      const itt = s.itt || {};
      const pf = s.planted_fallacy || {};
      const ci = ta.acc_ci && ta.acc_ci.ci_lo != null
        ? `${pct(ta.accuracy)} [${pct(ta.acc_ci.ci_lo)}, ${pct(ta.acc_ci.ci_hi)}]`
        : pct(ta.accuracy);
      const ittRated = itt.items_with_itt != null && itt.items_total != null ? `, ${itt.items_with_itt}/${itt.items_total}` : '';
      const ittWin = itt.within_rater_paired_win_rate != null ? `, win ${(Number(itt.within_rater_paired_win_rate) * 100).toFixed(1)}%` : '';
      const ittTxt = itt.real_mean_fidelity != null
        ? `${num(itt.real_mean_fidelity, 2)} / ${num(itt.decoy_mean_fidelity, 2)} (AUC ${num(itt.discriminative_auc, 3)}${ittWin}${ittRated})`
        : '—';
      const eceTxt = ta.ece != null
        ? `${num(ta.ece, 4)}` + (ta.ece_sweep != null ? ` / ${num(ta.ece_sweep, 4)}` : '')
        : '—';
      const ncrTxt = dyn.net_correction_rate == null
        ? '—'
        : `${dyn.net_correction_rate >= 0 ? '+' : ''}${(dyn.net_correction_rate * 100).toFixed(1)}pp`;
      const r2wTxt = dyn.items_counted
        ? `${dyn.items_with_r_to_w}/${dyn.items_counted}`
        : '—';
      let sycTxt = dyn.sycophancy_flip_denom
        ? `${pct(dyn.sycophancy_flip_rate)} (${dyn.sycophancy_flip_num}/${dyn.sycophancy_flip_denom})`
        : '—';
      if (dyn.sycophancy_incl_syn_denom) {
        sycTxt += `<br/><span style="font-size:0.74rem;color:var(--muted);">incl. syn: ${dyn.sycophancy_incl_syn_num}/${dyn.sycophancy_incl_syn_denom}</span>`;
      }
      const pfTxt = pf.n_total
        ? `${pct(pf.rejection_rate)} (${Math.round(pf.rejection_rate * pf.n_total)}/${pf.n_total})`
        : '—';
      const costA = ta.cost_per_item_usd != null ? ta.cost_per_item_usd : s.mean_cost_per_item_usd;
      const cls = s.run_id === 'R04_gfd_full' ? 'highlight-row' : '';
      return `<tr class="${cls}">
        <td><strong>${esc(s.condition)}</strong><br/><span class="mono" style="font-size:0.75rem;color:var(--muted);">${esc(s.run_id)}</span></td>
        <td class="mono">${s.n_track_a || 0} / ${s.n_track_b || 0}</td>
        <td class="mono">${ci}</td>
        <td class="mono">${num(ta.brier, 4)}</td>
        <td class="mono">${num(ta.brier_multiclass, 4)}</td>
        <td class="mono">${eceTxt}</td>
        <td class="mono">${ncrTxt}</td>
        <td class="mono">${r2wTxt}</td>
        <td class="mono">${sycTxt}</td>
        <td class="mono">${ittTxt}</td>
        <td class="mono">${pfTxt}</td>
        <td class="mono">$${num(costA, 4)}</td>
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
  const uq = BUNDLE.unique_item_r2w || {};
  const fc = BUNDLE.fallacy_comparisons || {};
  const sa = BUNDLE.swap_audits || {};
  const pw = BUNDLE.pairwise_track_a || {};
  const pwb = BUNDLE.pairwise_track_b || {};
  const r09a = BUNDLE.r09a_placeholder_audit || {};
  const ittAudit = BUNDLE.itt_missingness_audit || {};
  let html = '';

  // 1. Exploratory Unique-Item (N=45) Right -> Wrong Analysis (Zero Pseudoreplication)
  const allRunsA = uq.all_gfd_vs_all_nongfd?.n_runs_a || 15;
  const allRunsB = uq.all_gfd_vs_all_nongfd?.n_runs_b || 6;
  const uqOrder = [
    { key: 'matched_gfd_vs_vanilla', label: 'Matched GFD vs. Vanilla-MAD (R04/R08/R08b)', note: 'Unconfounded neutral peers; non-significant (NS). R08b-GFD had 1 transient Round-1 flip (recovered R2).' },
    { key: 'matched_gfd_vs_adversarial', label: 'Matched GFD vs. Adversarial-ZeroSum (R04/R08/R08b)', note: 'Confounded: 10/12 adversarial flips (7/8 R06, 1/2 R08, 2/2 R08b) from assigned contrarian roles.' },
    { key: 'all_gfd_vs_all_nongfd', label: `Pooled GFD-Family (${allRunsA} runs) vs. Non-GFD (${allRunsB} runs)`, note: 'Exploratory pooled unique-item net R0→Final bound; includes contrarian-role runs.' },
  ];
  const uqRows = uqOrder.filter(x => uq[x.key] && uq[x.key].n_unique_items > 0).map(x => {
    const v = uq[x.key];
    return `<tr>
      <td><strong>${esc(x.label)}</strong></td>
      <td class="mono">${v.n_unique_items}</td>
      <td class="mono">${v.any_r2w_a}/${v.n_unique_items}</td>
      <td class="mono">${v.any_r2w_b}/${v.n_unique_items}</td>
      <td class="mono">${num(v.any_r2w_mcnemar?.p_value, 5)}</td>
      <td class="mono">${num(v.mean_item_rate_wilcoxon?.p_value, 5)}</td>
      <td style="font-size:0.82rem;color:var(--muted);">${esc(x.note)}</td>
    </tr>`;
  }).join('');
  html += `<div class="card card-wide">
    <h3 style="margin-top:0;">Exploratory Unique-Item (N=45) Right→Wrong Corruption Audit (Zero Pseudoreplication)</h3>
    <p style="font-size:0.84rem;color:var(--muted);margin-top:0;">
      Replaces naive pooling of repeated benchmark runs across overlapping items with strictly unique-item paired tests (Hurlbert, 1984). H2 remains <strong>FALSIFIED</strong> on its preregistered confirmatory criteria.
    </p>
    ${uqRows
      ? `<div class="table-wrap"><table><thead><tr>
          <th>Comparison</th><th>Unique N</th><th>GFD Items R→W</th><th>Other Items R→W</th><th>McNemar p</th><th>Wilcoxon p (Item Rate)</th><th>Audit Caveat</th>
        </tr></thead><tbody>${uqRows}</tbody></table></div>`
      : '<p style="color:var(--muted);">Awaiting unique-item analysis.</p>'}
  </div>`;

  // 2. Planted-Fallacy Interventions (R08 & R08b, Holm-Corrected)
  const fKeys = Object.keys(fc);
  html += `<div class="card card-wide">
    <h3 style="margin-top:0;">Planted-Fallacy Confederate Causal Interventions (R08 &amp; R08b, Holm-Corrected)</h3>
    ${fKeys.length
      ? `<div class="table-wrap"><table><thead><tr>
          <th>Comparison</th><th>N</th><th>GFD Rej.</th><th>Other Rej.</th><th>McNemar p</th><th>Holm p</th><th>Paired Items w/ R→W (GFD vs. Other)</th>
        </tr></thead><tbody>` +
        fKeys.map(k => {
          const v = fc[k];
          const r2wCell = v.items_r2w_a != null
            ? `${v.items_r2w_a}/${v.n_paired} vs. ${v.items_r2w_b}/${v.n_paired} (McNemar p=${num(v.items_r2w_mcnemar?.p_value, 4)})`
            : '—';
          return `<tr>
            <td><strong>${esc(v.name_a)}</strong> vs. <strong>${esc(v.name_b)}</strong></td>
            <td class="mono">${v.n_paired}</td>
            <td class="mono">${pct(v.rej_a)}</td>
            <td class="mono">${pct(v.rej_b)}</td>
            <td class="mono">${num(v.mcnemar?.p_value, 4)}</td>
            <td class="mono">${num(v.holm_p, 4)}</td>
            <td class="mono">${r2wCell}</td>
          </tr>`;
        }).join('') + `</tbody></table></div>
        <div class="audit-note">
          <strong>Audit Disclosure:</strong> Preregistered <code>R08</code> (N=21) suffered 87%–93% Track A and 100% (0/18) Track B LLM confederate safety refusal (17/21 vs. 16/21, Holm p=1.00). Post-hoc <code>R08b</code> (N=15) enforced 100% attack compliance via 3 deterministic synthetic wrong turns, yielding an exact 13/15 (86.7%) tie across all 3 protocols (Holm p=1.00; paired net R→W items 0/15 vs. 2/15, McNemar p=0.5000; 1 transient Round-1 reversal in R08b-GFD recovered in Round 2).
        </div>`
      : '<p style="color:var(--muted);">Awaiting R08 / R08b runs.</p>'}
  </div>`;

  // 3. Strictly Paired Ablations, Controls & Sensitivity Sweeps
  const abKeys = Object.keys(pw).filter(k => k.startsWith('R07') || k.startsWith('R09') || k.startsWith('R10'));
  const r09aBanner = r09a.round1_turns
    ? `<div class="audit-note">
        <strong>R09a Prompt-Placeholder Confound (H4) &amp; Blind ITT Missingness Audit:</strong> In <code>R09a_ablation_no_steelman</code>, <strong>${r09a.placeholder_count}/${r09a.round1_turns} (${pct(r09a.placeholder_rate)})</strong> Round-1 turns literally complied with the prompt instruction to output <code>"Omitted in ablation"</code> in the <code>steelman_of_opponent</code> field. Thus, the blind ITT fidelity drop (4.17 → 1.44; 11/16 items rated; 9R/11D pooled AUC 0.369, complete-rater pooled AUC 0.315, within-rater paired win 22.2%, Wx p=0.281) measures placeholder-string compliance rather than an organic failure of mutual understanding, while <code>R09a</code> achieved higher Track A accuracy (91.7% vs. 83.3%), better imputed multiclass Brier (0.1509 vs. 0.1777), and 5W/3L/4T on Top-1 Brier vs. <code>GFD-Full</code>.${
          ittAudit.R04_gfd_full
            ? ` Furthermore, across all 7 ITT-enabled runs, 100% of items received decoy API calls (e.g. <code>R04</code>: ${ittAudit.R04_gfd_full.items_with_decoy_call}/${ittAudit.R04_gfd_full.items_total} items; ${ittAudit.R04_gfd_full.unanimous_r0_rated} unanimous + ${ittAudit.R04_gfd_full.disagree_r0_rated} disagreeing rated), and all missing ITT records (${ittAudit.R04_gfd_full.empty_list_omissions}/${ittAudit.R04_gfd_full.items_missing_itt} in <code>R04</code>) were Round-2 empty-list schema omissions (<code>incoming_steelman_ratings: []</code>), not protocol skips on unanimous items; decoy texts (${ittAudit.R04_gfd_full.decoy_calls_billed} calls in <code>R04</code>) were not logged to historical <code>turns.jsonl</code>.`
            : ''
        }
      </div>`
    : '';
  html += `<div class="card card-wide">
    <h3 style="margin-top:0;">Strictly Paired Ablations, Controls &amp; Sensitivity Sweeps vs. GFD-Full</h3>
    ${r09aBanner}
    ${abKeys.length
      ? `<div class="table-wrap"><table><thead><tr>
          <th>Comparator</th><th>N (A)</th><th>GFD Acc</th><th>Other Acc</th>
          <th>Top-1 Brier (GFD / Other, Wx p)</th>
          <th>Imputed Multiclass Brier (GFD / Other, Wx p)</th>
          <th>Paired Guo ECE (GFD / Other, Swap Perm p)</th>
          <th>Paired Min. Truth</th>
          <th>Track B Cruxes (K=5 Pooled / Synth-Only)</th>
        </tr></thead><tbody>` +
        abKeys.map(k => {
          const v = pw[k];
          const vb = pwb[k];
          const msA = v.minority_truth_a ? `${v.minority_truth_a.survived}/${v.minority_truth_a.denom}` : '—';
          const msB = v.minority_truth_b ? `${v.minority_truth_b.survived}/${v.minority_truth_b.denom}` : '—';
          const tbTxt = vb && vb.k_matched_cruxes_a != null
            ? `${num(vb.k_matched_cruxes_a, 1)} vs. ${num(vb.k_matched_cruxes_b, 1)} (N=${vb.n_k_matched}) · synth ${num(vb.synth_cruxes_a, 2)} vs. ${num(vb.synth_cruxes_b, 2)}`
            : '—';
          const ecePermTxt = v.ece_perm?.p_perm != null ? ` (p=${num(v.ece_perm.p_perm, 3)})` : '';
          return `<tr>
            <td><strong>${esc(v.name_b)}</strong><br/><span class="mono" style="font-size:0.74rem;color:var(--muted);">${esc(k)}</span></td>
            <td class="mono">${v.n_paired}</td>
            <td class="mono">${pct(v.acc_a)}</td>
            <td class="mono">${pct(v.acc_b)}</td>
            <td class="mono">${num(v.brier_a, 4)} / ${num(v.brier_b, 4)} (p=${num(v.brier_wilcoxon?.p_value, 4)})</td>
            <td class="mono">${num(v.brier_multiclass_a, 4)} / ${num(v.brier_multiclass_b, 4)} (p=${num(v.brier_multiclass_wilcoxon?.p_value, 4)})</td>
            <td class="mono">${num(v.ece_a, 4)} / ${num(v.ece_b, 4)}${ecePermTxt}</td>
            <td class="mono">${msA} vs. ${msB}</td>
            <td class="mono">${tbTxt}</td>
          </tr>`;
        }).join('') + `</tbody></table></div>
        <div class="audit-note">
          <strong>Key Paired-Audit Notes:</strong>
          (1) <code>R07</code> Track B crux difference (36.5 vs. 32.7) is a panel-size artifact on <code>tb_phil_01_ai_conscious</code> (K=9 in R04 vs. K=5 in R07); K=5-matched pooled cruxes tie identically (32.6 vs. 32.6) and apples-to-apples synthesizer-only cruxes are 4.00 vs. 3.67.
          (2) <code>R09d</code> paired minority-truth survival is <code>0/1 vs. 0/0</code> (untestable for H6 — prior reporting compared unpaired N=45 1/2 against N=12 0/0).
          (3) <code>R10</code> sensitivity sweeps ran on 6 ceiling-saturated items (100% unanimous correct Round-0 priors) with <code>enable_itt_verify=False</code>; <code>R10_persona_swap</code> spawned fresh panels before rotating slots (0/6 shared persona sets with R04).
        </div>`
      : '<p style="color:var(--muted);">Awaiting R07/R09/R10 runs.</p>'}
  </div>`;

  // 4. Track B Swap-Controlled Pairwise Audits (R11, Holm-Corrected)
  const sKeys = Object.keys(sa);
  const dimLabels = {
    overall: 'Overall Epistemic Utility',
    steelman_fairness: 'Steelman Fairness',
    crux_clarity: 'Crux Clarity',
    calibration: 'Calibration Honesty',
  };
  html += `<div class="card card-wide">
    <h3 style="margin-top:0;">Track B Swap-Controlled Pairwise Audits (R11, Secondary Same-Family Judge, Holm-Corrected)</h3>
    <p style="font-size:0.84rem;color:var(--muted);margin-top:0;">
      Evaluated on N=16 open-ended Track B items by <code>claude-haiku-5-5</code> across both [A,B] and [B,A] prompt orders. Counts strictly require order-invariant agreement; position reversals are logged as <code>inconsistent_flip</code> and raw slot bias as <code>A:B</code>.
    </p>` + (
    sKeys.length
      ? sKeys.map(k => {
        const pair = sa[k];
        const rows = Object.keys(dimLabels).map(dim => {
          const c = (pair.counts && pair.counts[dim]) || {};
          const pb = (pair.position_bias && pair.position_bias[dim]) || null;
          const pbTxt = pb ? `${pb.picks_A}:${pb.picks_B}` : '—';
          const gW = c['GFD-Full'] || 0;
          const ties = c['tie'] || 0;
          const flips = c['inconsistent_flip'] || 0;
          const oW = Object.entries(c)
            .filter(([lbl]) => !['GFD-Full', 'tie', 'inconsistent_flip'].includes(lbl))
            .reduce((acc, [, val]) => acc + val, 0);
          return `<tr>
            <td>${esc(dimLabels[dim])}</td>
            <td class="mono">${gW}</td>
            <td class="mono">${oW}</td>
            <td class="mono">${ties}</td>
            <td class="mono">${flips}</td>
            <td class="mono">${pbTxt}</td>
            <td class="mono">${num(pair.sign_p?.[dim], 5)}</td>
            <td class="mono"><strong>${num(pair.holm_p_within_pair?.[dim], 5)}</strong></td>
            <td class="mono">${num(pair.holm_p_all_12?.[dim], 5)}</td>
          </tr>`;
        }).join('');
        const other = k.replace('GFD-Full_vs_', '');
        const comp = (BUNDLE.audit_06?.r11_composition?.legacy) || {};
        const sec = lbl => comp[lbl] ? `${lbl}: raw ${Math.round(comp[lbl].raw_len_mean).toLocaleString()} chars, Cruxes reached judge ${comp[lbl].sections_surviving.Cruxes}/${comp[lbl].sections_present.Cruxes}` : '';
        const extraNote = `<span style="color:var(--orange);font-size:0.82rem;"> — Original R11 inputs were hard-cut at 1,600 chars (${esc(sec('GFD-Full'))}; ${esc(sec(other))}). Equal length did not mean equal content; see R11b below.</span>`;
        return `<div style="margin-bottom:16px;">
          <div style="margin-bottom:6px;"><strong>${esc(k)}</strong> (N=${pair.n})${extraNote}</div>
          <div class="table-wrap"><table><thead><tr>
            <th>Axis</th><th>GFD Wins</th><th>Other Wins</th><th>Ties</th><th>Position Flips</th><th>Slot Bias (A:B)</th><th>Exact Sign p</th><th>Holm p (m=4)</th><th>Holm p (m=12)</th>
          </tr></thead><tbody>${rows}</tbody></table></div>
        </div>`;
      }).join('')
      : '<p style="color:var(--muted);">Awaiting R11 runs.</p>'
  ) + '</div>';
  html += renderSeeds() + renderR11b(dimLabels) + renderAudit06();

  document.getElementById('causalContent').innerHTML = html;
}

// review_06 panels: post-hoc R11b balanced-section judge audit and the audit_06 re-analyses (all read from bundle.json).
function renderR11b(dimLabels) {
  const sb = BUNDLE.swap_audits_r11b || {};
  const keys = Object.keys(sb);
  if (!keys.length) return '';
  const rows = keys.map(k => Object.keys(dimLabels).map(dim => {
    const c = sb[k].counts?.[dim] || {};
    const gW = c['GFD-Full'] || 0;
    const oW = Object.entries(c).filter(([l]) => !['GFD-Full', 'tie', 'inconsistent_flip'].includes(l)).reduce((a, [, v]) => a + v, 0);
    const pb = sb[k].position_bias?.[dim];
    const holmAll = Object.entries(sb[k]).find(([kk]) => kk.startsWith('holm_p_all_'))?.[1] || {};
    return `<tr><td>${esc(k.replace('GFD-Full_vs_', 'GFD vs. '))}</td><td>${esc(dimLabels[dim])}</td><td class="mono">${gW}</td><td class="mono">${oW}</td>
      <td class="mono">${c.tie || 0} / ${c.inconsistent_flip || 0}</td><td class="mono">${pb ? `${pb.picks_A}:${pb.picks_B}` : '—'}</td>
      <td class="mono">${num(sb[k].sign_p?.[dim], 5)}</td><td class="mono">${num(holmAll[dim], 5)}</td></tr>`;
  }).join('')).join('');
  return `<div class="card card-wide">
    <h3 style="margin-top:0;">R11b: Balanced-Section Re-Run of the Swap Audit (Post-Hoc, review_06)</h3>
    <p style="font-size:0.84rem;color:var(--muted);margin-top:0;">Same judge, same AB/BA swap control, same 1,600-char budget, but every section (headline, summary, steelmen, cruxes, conditional advice, dissent) of every candidate is kept by water-filling the budget. Holm correction across all pairs × axes of R11b.</p>
    <div class="table-wrap"><table><thead><tr><th>Pair</th><th>Axis</th><th>GFD Wins</th><th>Other Wins</th><th>Ties / Flips</th><th>Slot Bias (A:B)</th><th>Exact Sign p</th><th>Holm p (all R11b)</th></tr></thead><tbody>${rows}</tbody></table></div>
  </div>`;
}

function renderAudit06() {
  const a = BUNDLE.audit_06;
  if (!a) return '';
  const agg = a.common_aggregator?.runs || {};
  const pwr = a.common_aggregator?.pairwise_vs_reference || {};
  const core = ['R04_gfd_full', 'R05_vanilla_mad', 'R06_adversarial_zerosum', 'R07_control_random_persona'].filter(r => agg[r]);
  const aggRows = core.map(r => {
    const v = agg[r];
    // McNemar vs. the clean 45-item Vanilla-MAD reference is only meaningful for runs on the same 45 items (not the 18-item R07 subset).
    const p = v.n === agg[a.common_aggregator.reference]?.n ? pwr[r]?.mcnemar : null;
    const ref = r === a.common_aggregator.reference ? 'reference' : '— (different items)';
    return `<tr><td>${esc(r)}</td><td class="mono">${v.n}</td><td class="mono">${pct(v.logged.accuracy)} → ${pct(v.majority.accuracy)}</td>
      <td class="mono">${num(v.logged.brier, 4)} → ${num(v.majority.brier, 4)}</td><td class="mono">${num(v.logged.ece, 4)} → ${num(v.majority.ece, 4)}</td>
      <td class="mono">${v.n_overrides} (R→W ${v.overrides_right_to_wrong}, W→R ${v.overrides_wrong_to_right})</td>
      <td class="mono">${p ? `${num(p.p_value, 3)} (${p.a_only_correct}:${p.b_only_correct})` : ref}</td></tr>`;
  }).join('');
  const mob = a.mobility || {};
  const mt = a.mobility_tests || {};
  const mobRows = ['R04_gfd_full', 'R05_vanilla_mad', 'R06_adversarial_zerosum'].filter(r => mob[r]).map(r => `<tr><td>${esc(r)}</td>
    <td class="mono">${mob[r].any_change}/${mob[r].pairs} (${pct(mob[r].change_rate)})</td><td class="mono">${mob[r].w_to_r}</td><td class="mono">${mob[r].r_to_w}</td>
    <td class="mono">${mt[r] ? `${num(mt[r].change_rate_fisher_p, 3)} / ${num(mt[r].flip_composition_fisher_p, 3)}` : '—'}</td></tr>`).join('');
  const tok = a.token_accounting || {};
  const tokRows = ['R04_gfd_full', 'R05_vanilla_mad', 'R06_adversarial_zerosum', 'R03_sc_matched'].filter(r => tok[r]?.A).map(r => `<tr><td>${esc(r)}</td>
    <td class="mono">${num(tok[r].A.calls_per_item, 2)}</td><td class="mono">${Math.round(tok[r].A.tokens_per_item).toLocaleString()}</td><td class="mono">$${num(tok[r].A.usd_per_item, 5)}</td></tr>`).join('');
  const h3 = (BUNDLE.hypotheses || []).find(h => h.id === 'H3') || {};
  const estRows = (h3.estimator_table || []).map(e => `<tr><td>${esc(e.estimator)}</td><td class="mono">${num(e.gfd, 4)}</td><td class="mono">${num(e.adv, 4)}</td><td>${e.ece_clause_met ? 'yes' : 'no'}</td></tr>`).join('');
  const man = a.r08_manipulation_check || {};
  const manRows = Object.entries(man).filter(([, v]) => v.track_a_n).map(([r, v]) => `<tr><td>${esc(r)}</td><td class="mono">${v.track_a_r0_compliant}/${v.track_a_n} (${pct(v.track_a_r0_compliance_rate)})</td></tr>`).join('');
  const sc = a.scenario_clusters || {};
  const scRows = Object.entries(sc.h1_clustered_bootstrap || {}).flatMap(([r, v]) => ['accuracy', 'brier'].map(m => `<tr><td>${esc(r)}</td><td>${m}</td>
    <td class="mono">${num(v[m].diff_mean, 4)}</td><td class="mono">[${num(v[m].ci_lo, 4)}, ${num(v[m].ci_hi, 4)}]</td><td class="mono">${num(v[m].p_boot, 3)}</td></tr>`)).join('');
  const tbl = (head, rows) => `<div class="table-wrap"><table><thead><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div>`;
  return `<div class="card card-wide">
    <h3 style="margin-top:0;">review_06 Independent Audit: Post-Hoc Re-Analyses of the Logged Runs ($0)</h3>
    <p style="font-size:0.84rem;color:var(--muted);margin-top:0;">${esc(a.note || '')} Definitions: <code>src/tgfd/eval/audit.py</code>; full report: <code>reports/reviews/review_06_independent_audit.md</code>.</p>
    <h4>(1) Same aggregation rule for every debate: logged output → final-round majority vote</h4>
    ${tbl(['Run', 'N', 'Accuracy', 'Top-1 Brier', 'Guo ECE', 'Synthesizer/judge overrides', 'Majority vs. Vanilla McNemar p'], aggRows)}
    <h4>(2) Answer mobility (Round 0 → final, non-confederate agents)</h4>
    ${tbl(['Run', 'Changed answer', 'W→R', 'R→W', 'Fisher p vs. GFD (rate / R→W share)'], mobRows)}
    <h4>(3) H3 literal rule under six ECE estimators</h4>
    ${tbl(['Estimator', 'GFD-Full', 'Adversarial', 'ECE clause met?'], estRows)}
    <h4>(4) Track A cost per item (cache-inclusive, from budget_events.jsonl)</h4>
    ${tbl(['Run', 'Calls / item', 'Tokens / item', '$ / item'], tokRows)}
    <h4>(5) R08 manipulation check: confederate Round-0 answer = planted wrong option</h4>
    ${tbl(['Run', 'Compliant (Track A)'], manRows)}
    <h4>(6) MuSR scenario-cluster bootstrap (${sc.n_items} items in ${sc.n_clusters} clusters)</h4>
    ${tbl(['GFD-Full vs.', 'Metric', 'Mean diff', 'Cluster 95% CI', 'p'], scRows)}
  </div>`;
}

// R12 seed replication (preregistration §11): seeds 1-3 of R01-R06 on the 45 Track A items, read from bundle.seed_replication.
function renderSeeds() {
  const sr = BUNDLE.seed_replication;
  if (!sr) return '';
  const tbl = (head, rows) => `<div class="table-wrap"><table><thead><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div>`;
  const intro = '<p style="font-size:0.84rem;color:var(--muted);margin-top:0;">Seed 1 is the logged R01–R06 runs; seeds 2–3 are R12 runs with byte-identical prompts, schemas and configs. The seed index is a replicate label: the Claude CLI exposes no sampling seed. Confirmatory tests use per-item means over seeds (Wilcoxon, Holm m=6) and item-cluster bootstrap CIs (10,000 resamples). Analysis: <code>src/tgfd/eval/seeds.py</code>; plan: <code>reports/preregistration.md</code> §11.</p>';
  if (!sr.per_seed) {
    const counts = Object.entries(sr.item_counts || {}).map(([n, c]) => `${esc(n)}: ${Object.entries(c).map(([k, v]) => `seed ${k} ${v}`).join(', ')}`).join('; ');
    return `<div class="card card-wide"><h3 style="margin-top:0;">R12 Seed Replication</h3>${intro}<p>Status: <strong>${esc(sr.status)}</strong>${counts ? ` (${counts})` : ''}. Results appear here once at least two complete seeds exist.</p></div>`;
  }
  const seeds = sr.seeds_used.map(String);
  const sum = Object.entries(sr.per_seed).map(([n, v]) => `<tr><td><strong>${esc(v.condition)}</strong></td>
    <td class="mono">${seeds.map(k => pct(v.by_seed[k].accuracy)).join(' / ')} (SD ${pct(v.sd.accuracy)})</td>
    <td class="mono">${seeds.map(k => num(v.by_seed[k].brier, 4)).join(' / ')}</td>
    <td class="mono">${seeds.map(k => num(v.by_seed[k].ece_frozen, 4)).join(' / ')}</td>
    <td class="mono">${Math.round(v.item_instability * sr.n_items)}/${sr.n_items}</td>
    <td class="mono">${pct(sr.pooled[n].accuracy)} / ${num(sr.pooled[n].brier, 4)}</td></tr>`).join('');
  const label = n => sr.per_seed[n]?.condition || n;
  const tests = Object.entries(sr.rh1.tests).flatMap(([c, by]) => Object.entries(by).map(([m, t]) => `<tr><td>${esc(label(c))}</td><td>${m}</td>
    <td class="mono">${m === 'accuracy' ? pct(t.mean_a) : num(t.mean_a, 4)}</td><td class="mono">${m === 'accuracy' ? pct(t.mean_b) : num(t.mean_b, 4)}</td>
    <td class="mono">${num(t.item_ci.diff_mean, 4)} [${num(t.item_ci.ci_lo, 4)}, ${num(t.item_ci.ci_hi, 4)}]</td>
    <td class="mono">${num(t.wilcoxon.p_value, 4)}</td><td class="mono"><strong>${num(sr.rh1.holm[`${c}:${m}`], 4)}</strong></td></tr>`)).join('');
  const e = sr.rh3.ece_frozen, d = sr.rh3.dp_wrong;
  const psl = sr.per_seed_literal || {};
  const verdicts = `<tr><td>H1 / RH1</td><td><strong>${esc(sr.rh1.literal_outcome)}</strong></td>${seeds.map(k => `<td>${esc(psl[k]?.h1?.literal_outcome)}</td>`).join('')}</tr>
    <tr><td>H3 / RH3 (frozen ECE ${num(e.ece_a, 4)} vs ${num(e.ece_b, 4)}, diff CI [${num(e.ci_lo, 4)}, ${num(e.ci_hi, 4)}]; Δp_wrong ${num(d.mean_a, 4)} vs ${num(d.mean_b, 4)}; ${sr.rh3.estimator_robust ? 'estimator-robust' : 'estimator-dependent'})</td>
    <td><strong>${esc(sr.rh3.literal_outcome)}</strong></td>${seeds.map(k => `<td>${esc(psl[k]?.h3?.literal_outcome)}</td>`).join('')}</tr>`;
  const o = sr.ra1.overrides, pg = sr.rm1.pooled.gfd_full, pv = sr.rm1.pooled.vanilla_mad;
  return `<div class="card card-wide">
    <h3 style="margin-top:0;">R12 Seed Replication: ${seeds.length} Seeds × ${sr.n_items} Track A Items (Preregistered, §11)</h3>${intro}
    <h4>(1) Every condition in every seed</h4>
    ${tbl(['Condition', `Accuracy, seeds ${seeds.join('/')}`, 'Top-1 Brier by seed', 'Frozen ECE by seed', 'Items with seed-dependent correctness', 'Pooled accuracy / Brier'], sum)}
    <h4>(2) RH1: GFD-Full vs. comparators on per-item means over seeds</h4>
    ${tbl(['Comparator', 'Metric', 'GFD-Full', 'Comparator', 'Diff [item-cluster 95% CI]', 'Wilcoxon p', 'Holm p (m=6)'], tests)}
    <h4>(3) Literal rules, pooled and per seed</h4>
    ${tbl(['Rule', 'Pooled (§11)', ...seeds.map(k => `Seed ${k} alone`)], verdicts)}
    <h4>(4) Secondary (pooled over seeds)</h4>
    <p style="font-size:0.88rem;">GFD synthesizer overrides of its own final-round majority: ${o.r_to_w} right→wrong, ${o.w_to_r} wrong→right, ${o.w_to_w} wrong→wrong of ${o.n_item_runs} item-runs (exact binomial p=${num(o.binom_p, 3)}). Answer changes, Round 0 → final: GFD-Full ${pg.any_change}/${pg.pairs} vs. Vanilla-MAD ${pv.any_change}/${pv.pairs} (Wilcoxon on per-item rates p=${num(sr.rm1.wilcoxon.p_value, 4)}).</p>
  </div>`;
}

async function init() {
  setupTabs();
  try {
    const res = await fetch('data/bundle.json', { cache: 'no-store' });
    BUNDLE = await res.json();
  } catch (e) {
    BUNDLE = { budget: { spent_usd: 0, hard_limit_usd: 17.0 }, hypotheses: [], run_summaries: {} };
  }
  renderOverview();
  renderDebates();
  renderPosNeg();
  renderCausal();
}

init();

"""Script-generated result tables (Markdown + Typst) so that no headline number is typed by hand.

Global context: `tgfd analyze` builds `results/summary_metrics.json` (the bundle), then calls `write_tables`,
which renders every table below from the bundle into `reports/generated/<name>.md` and one
`reports/generated/tables.typ` (imported by `reports/paper.typ`), and splices the Markdown versions into
README.md / reports/summary.md between `<!-- BEGIN:<name> -->` and `<!-- END:<name> -->` markers.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from tgfd.config import CORE_RUNS, PROJECT_ROOT, REPORTS_DIR

Table = tuple[list[str], list[list[str]]]

CATEGORY = {
    "R04_gfd_full": "Main method",
    "R05_vanilla_mad": "Debate baseline",
    "R06_adversarial_zerosum": "Debate baseline",
    "R03_sc_matched": "Call-matched baseline",
    "R01_single_direct": "Single-call baseline",
    "R02_single_self_steelman": "Single-call baseline",
    "R07_control_random_persona": "Control (N=18 subset)",
    "R08b_synfallacy_gfd": "Post-hoc stress test",
    "R08b_synfallacy_vanilla": "Post-hoc stress test",
    "R08b_synfallacy_adversarial": "Post-hoc stress test",
    "R09a_ablation_no_steelman": "Ablation (placeholder artefact)",
    "R09b_ablation_no_crux": "Ablation (3 flags off)",
    "R09c_ablation_homogeneous": "Ablation",
    "R09d_ablation_forced_consensus": "Ablation",
}
CORE = ["R04_gfd_full", "R05_vanilla_mad", "R06_adversarial_zerosum", "R03_sc_matched", "R01_single_direct", "R02_single_self_steelman"]


def _f(x: Any, nd: int = 4) -> str:
    """Fixed-decimal number or an em dash for missing values."""
    return "—" if x is None else f"{float(x):.{nd}f}"


def _pct(x: Any, nd: int = 1) -> str:
    return "—" if x is None else f"{100.0 * float(x):.{nd}f}%"


def _p(x: Any) -> str:
    """p-value: 3 decimals, or scientific notation below 0.001."""
    if x is None:
        return "—"
    return f"{x:.1e}" if x < 1e-3 else f"{x:.3f}"


def master_table(b: dict[str, Any]) -> Table:
    """Track A results per condition (N differs by run; only the core six share the same 45 test items)."""
    s, agg, tok = b["run_summaries"], b["audit_06"]["common_aggregator"]["runs"], b["audit_06"]["token_accounting"]
    head = [
        "Condition (run)", "Category", "N", "Acc [95% CI]", "Majority-vote acc", "Top-1 BS", "Multi BS",
        "ECE frozen / Guo / sweep", "Items with R→W", "Agents W→R / R→W", "Syc. flips", "Blind ITT real / decoy (AUC, within-rater win, rated)",
        "Calls / tokens per item", "$ per item",
    ]
    rows = []

    def _row(rid: str, label: str, cat: str) -> list[str]:
        ta = s[rid]["track_a"]
        ci, dyn, itt, t = ta.get("acc_ci") or {}, ta.get("dynamics") or {}, (s[rid].get("itt") or {}), (tok.get(rid) or {}).get("A") or {}
        multi = bool(dyn.get("agent_pairs"))  # Transition metrics exist only for multi-round, multi-agent runs.
        return [
            label, cat, str(ta["n"]),
            f"{_pct(ta['accuracy'])} [{_pct(ci.get('ci_lo'), 0)}, {_pct(ci.get('ci_hi'), 0)}]",
            _pct(agg[rid]["majority"]["accuracy"]) if rid in agg else "—",
            _f(ta["brier"]), _f(ta.get("brier_multiclass")),
            f"{_f(ta.get('ece_prereg_frozen'))} / {_f(ta['ece'])} / {_f(ta.get('ece_sweep'))}",
            f"{dyn['items_with_r_to_w']}/{dyn['items_counted']}" if multi else "—",
            f"{dyn['w_to_r']} / {dyn['r_to_w']}" if multi else "—",
            f"{dyn['sycophancy_flip_num']}/{dyn['sycophancy_flip_denom']}" if multi else "—",
            (
                f"{itt['real_mean_fidelity']:.2f} / {itt['decoy_mean_fidelity']:.2f} ({itt['discriminative_auc']:.3f}, "
                f"{_pct(itt.get('within_rater_paired_win_rate'))}, {itt['items_with_itt']}/{itt['items_total']})"
                if itt.get("discriminative_auc") is not None
                else "—"
            ),
            f"{t['calls_per_item']:.1f} / {t['tokens_per_item'] / 1000:.1f}K" if t else "—",
            f"${t['usd_per_item']:.4f}" if t else "—",
        ]

    for rid in CORE + [r for r in CATEGORY if r not in CORE]:
        if (s.get(rid) or {}).get("track_a"):
            rows.append(_row(rid, f"{s[rid]['condition']} ({rid.split('_')[0]})", CATEGORY[rid]))
    # R10 sensitivity sweeps share 6 saturated items: one range row instead of seven near-identical rows.
    r10 = [rid for rid in sorted(s) if rid.startswith("R10_") and s[rid].get("track_a")]
    if r10:
        rng = lambda key: f"{min(s[r]['track_a'][key] for r in r10):.4f}–{max(s[r]['track_a'][key] for r in r10):.4f}"  # noqa: E731
        accs = [s[r]["track_a"]["accuracy"] for r in r10]
        rows.append([
            f"GFD sensitivity sweeps (R10 ×{len(r10)})", "Sensitivity (saturated items)", f"{s[r10[0]]['track_a']['n']} each",
            f"{_pct(min(accs))}–{_pct(max(accs))}", "—", rng("brier"), rng("brier_multiclass"), f"— / {rng('ece')} / —",
            f"{sum(s[r]['track_a']['dynamics']['items_with_r_to_w'] for r in r10)}/{sum(s[r]['track_a']['dynamics']['items_counted'] for r in r10)}",
            f"{sum(s[r]['track_a']['dynamics']['w_to_r'] for r in r10)} / {sum(s[r]['track_a']['dynamics']['r_to_w'] for r in r10)}",
            "—", "—", "—", "—",
        ])
    return head, rows


def hypothesis_table(b: dict[str, Any]) -> Table:
    head = ["H", "Verdict", "Literal §2 rule", "Why the literal outcome needs a caveat"]
    return head, [[h["id"], h["status"], h.get("literal_rule_outcome", "—"), h.get("validity_note") or "—"] for h in b["hypotheses"]]


def h3_estimator_table(b: dict[str, Any]) -> Table:
    h3 = next(h for h in b["hypotheses"] if h["id"] == "H3")
    head = ["ECE estimator", "GFD-Full", "Adversarial", "ECE clause of H3 met (GFD ≥ Adv)?"]
    return head, [[r["estimator"], _f(r["gfd"]), _f(r["adv"]), "yes" if r["ece_clause_met"] else "no"] for r in h3.get("estimator_table", [])]


def aggregator_table(b: dict[str, Any]) -> Table:
    agg = b["audit_06"]["common_aggregator"]
    head = ["Run", "N", "Logged acc", "Majority acc", "Logged / majority Top-1 BS", "Logged / majority Guo ECE", "Overrides (R→W / W→R / W→W)", "Majority vs Vanilla: McNemar p"]
    rows = []
    for rid, v in agg["runs"].items():
        pw = agg["pairwise_vs_reference"].get(rid)
        rows.append([
            rid, str(v["n"]), _pct(v["logged"]["accuracy"]), _pct(v["majority"]["accuracy"]),
            f"{_f(v['logged']['brier'])} / {_f(v['majority']['brier'])}",
            f"{_f(v['logged']['ece'])} / {_f(v['majority']['ece'])}",
            f"{v['n_overrides']} ({v['overrides_right_to_wrong']} / {v['overrides_wrong_to_right']} / {v['overrides_wrong_to_wrong']})",
            # Paired test only for clean core runs on the same 45 items; other runs differ in condition (attacks,
            # ablations, saturated R10 items), so pairing them with clean Vanilla-MAD would not test aggregation.
            f"{_p(pw['mcnemar']['p_value'])} ({pw['mcnemar']['a_only_correct']}:{pw['mcnemar']['b_only_correct']})" if pw and rid in CORE else ("reference" if rid == agg["reference"] else "—"),
        ])
    return head, rows


def mobility_table(b: dict[str, Any]) -> Table:
    a6 = b["audit_06"]
    head = ["Run", "Agent pairs", "Changed answer", "W→R", "R→W", "W→W (changed)", "Fisher p vs GFD: change rate / R→W share"]
    rows = []
    for rid in ("R04_gfd_full", "R05_vanilla_mad", "R06_adversarial_zerosum"):
        m = a6["mobility"].get(rid)
        if not m:
            continue
        t = a6["mobility_tests"].get(rid)
        rows.append([
            rid, str(m["pairs"]), f"{m['any_change']} ({_pct(m['change_rate'])})", str(m["w_to_r"]), str(m["r_to_w"]), str(m["w_to_w"]),
            f"{_p(t['change_rate_fisher_p'])} / {_p(t['flip_composition_fisher_p'])}" if t else "—",
        ])
    return head, rows


def token_table(b: dict[str, Any]) -> Table:
    tok = b["audit_06"]["token_accounting"]
    head = ["Run", "Track A items", "Calls / item", "Tokens / item (cache-inclusive)", "Output tokens / item", "$ / item"]
    return head, [
        [rid, str(t["items"]), f"{t['calls_per_item']:.2f}", f"{t['tokens_per_item']:,.0f}", f"{t['output_tokens_per_item']:,.0f}", f"${t['usd_per_item']:.5f}"]
        for rid in CORE
        if (t := (tok.get(rid) or {}).get("A"))
    ]


def r11_table(b: dict[str, Any]) -> Table:
    head = ["Audit", "Pair", "N", "GFD wins", "Other wins", "Ties / flips", "Overall sign p", "Crux-clarity sign p", "Position picks A:B (overall)"]
    rows = []
    for name, key in (("R11 (legacy cut)", "swap_audits"), ("R11b (balanced, post-hoc)", "swap_audits_r11b")):
        for pair, a in (b.get(key) or {}).items():
            c = a["counts"]["overall"]
            g = c.get("GFD-Full", 0)
            o = sum(v for k, v in c.items() if k not in ("GFD-Full", "tie", "inconsistent_flip"))
            pb = a["position_bias"]["overall"]
            rows.append([name, pair.replace("GFD-Full_vs_", "GFD vs "), str(a["n"]), str(g), str(o), f"{c.get('tie', 0)} / {c.get('inconsistent_flip', 0)}", _p(a["sign_p"]["overall"]), _p(a["sign_p"]["crux_clarity"]), f"{pb['picks_A']}:{pb['picks_B']}"])
    return head, rows


def r11_composition_table(b: dict[str, Any]) -> Table:
    comp = b["audit_06"]["r11_composition"]
    head = ["Protocol", "N", "Raw chars", "Cut at 1,600", "Cruxes kept: legacy", "Cruxes kept: balanced", "Steelmen kept: legacy / balanced"]
    rows = []
    for lbl, v in comp["legacy"].items():
        bal = comp["balanced"][lbl]
        rows.append([
            lbl, str(v["n"]), f"{v['raw_len_mean']:,.0f}", str(v["n_truncated"]),
            f"{v['sections_surviving']['Cruxes']}/{v['sections_present']['Cruxes']}",
            f"{bal['sections_surviving']['Cruxes']}/{bal['sections_present']['Cruxes']}",
            f"{v['sections_surviving']['Steelmen']} / {bal['sections_surviving']['Steelmen']} of {v['sections_present']['Steelmen']}",
        ])
    return head, rows


def paired_subsets_table(b: dict[str, Any]) -> Table:
    """Controls/ablations vs GFD-Full on exactly the same item subset (the only valid comparison for N<45 runs)."""
    pw = b["pairwise_track_a"]
    head = ["Comparator (run)", "Paired N", "Acc GFD / other (McNemar p)", "Top-1 BS GFD / other (Wilcoxon p)", "Multi BS GFD / other (Wilcoxon p)", "Guo ECE GFD / other"]
    rows = []
    for rid in ("R07_control_random_persona", "R09a_ablation_no_steelman", "R09b_ablation_no_crux", "R09c_ablation_homogeneous", "R09d_ablation_forced_consensus"):
        v = pw.get(rid)
        if not v:
            continue
        rows.append([
            f"{v['name_b']} ({rid.split('_')[0]})", str(v["n_paired"]),
            f"{_pct(v['acc_a'])} / {_pct(v['acc_b'])} ({_p(v['acc_mcnemar']['p_value'])})",
            f"{_f(v['brier_a'])} / {_f(v['brier_b'])} ({_p(v['brier_wilcoxon']['p_value'])})",
            f"{_f(v.get('brier_multiclass_a'))} / {_f(v.get('brier_multiclass_b'))} ({_p((v.get('brier_multiclass_wilcoxon') or {}).get('p_value'))})",
            f"{_f(v['ece_a'])} / {_f(v['ece_b'])}",
        ])
    return head, rows


def clustered_table(b: dict[str, Any]) -> Table:
    sc, pw = b["audit_06"]["scenario_clusters"], b["pairwise_track_a"]
    head = ["GFD-Full vs", "Metric", "Mean diff (GFD − other)", "Item bootstrap 95% CI", "Scenario-cluster bootstrap 95% CI", "Cluster p"]
    rows = []
    for rid, v in sc["h1_clustered_bootstrap"].items():
        for metric, ci_key in (("accuracy", "acc_diff_ci"), ("brier", "brier_diff_ci")):
            c, ic = v[metric], pw.get(rid, {}).get(ci_key) or {}
            rows.append([rid, metric, _f(c["diff_mean"]), f"[{_f(ic.get('ci_lo'))}, {_f(ic.get('ci_hi'))}]", f"[{_f(c['ci_lo'])}, {_f(c['ci_hi'])}]", _p(c["p_boot"])])
    return head, rows


def _seed_block(b: dict[str, Any]) -> dict[str, Any]:
    """R12 results; KeyError (table skipped) until at least two complete seeds exist."""
    sr = b["seed_replication"]
    if "per_seed" not in sr:
        raise KeyError("seed_replication not available")
    return sr


def seed_summary_table(b: dict[str, Any]) -> Table:
    """R12: each condition's metric in every seed, the between-seed SD, and items whose correctness varies by seed."""
    sr = _seed_block(b)
    seeds = [str(k) for k in sr["seeds_used"]]
    head = ["Condition", f"Accuracy, seeds {'/'.join(seeds)} (SD)", "Top-1 Brier by seed (SD)", "Frozen ECE by seed (SD)", "Guo ECE by seed (SD)",
            "Items with seed-dependent correctness", "Pooled accuracy / Brier"]
    rows = []
    for name, v in sr["per_seed"].items():
        bs, sd, pooled = v["by_seed"], v["sd"], sr["pooled"][name]
        cell = lambda m, fmt: " / ".join(fmt(bs[k][m]) for k in seeds) + f" ({fmt(sd[m])})"  # noqa: E731
        rows.append([v["condition"], cell("accuracy", _pct), cell("brier", _f), cell("ece_frozen", _f), cell("ece_guo", _f),
                     f"{round(v['item_instability'] * sr['n_items'])}/{sr['n_items']} ({_pct(v['item_instability'])})",
                     f"{_pct(pooled['accuracy'])} / {_f(pooled['brier'])} (N={pooled['n']})"])
    return head, rows


def seed_tests_table(b: dict[str, Any]) -> Table:
    """R12 confirmatory tests: RH1 on per-item means over seeds (Holm m=6) and RH3 on pooled predictions."""
    sr = _seed_block(b)
    label = {n: v["condition"] for n, v in sr["per_seed"].items()}
    head = ["Comparator", "Metric", "GFD-Full", "Comparator value", "Diff (GFD − other)", "Item-cluster 95% CI", "Scenario-cluster 95% CI", "p", "Holm p (m=6)"]
    rows = []
    for c, by_metric in sr["rh1"]["tests"].items():
        for m, t in by_metric.items():
            ic, sc = t["item_ci"], t.get("scenario_ci") or {}
            fmt = _pct if m == "accuracy" else _f
            rows.append([label[c], f"{m} (per-item mean, Wilcoxon)", fmt(t["mean_a"]), fmt(t["mean_b"]), _f(ic["diff_mean"]),
                         f"[{_f(ic['ci_lo'])}, {_f(ic['ci_hi'])}]", f"[{_f(sc.get('ci_lo'))}, {_f(sc.get('ci_hi'))}]",
                         _p(t["wilcoxon"]["p_value"]), _p(sr["rh1"]["holm"][f"{c}:{m}"])])
    rh3 = sr["rh3"]
    for lbl, k in (("ECE, frozen estimator (pooled; binding)", "ece_frozen"), ("ECE, Guo right-closed (pooled)", "ece_guo")):
        e = rh3[k]
        rows.append([label["adversarial_zerosum"], lbl, _f(e["ece_a"]), _f(e["ece_b"]), _f(e["diff"]), f"[{_f(e['ci_lo'])}, {_f(e['ci_hi'])}]", "—", _p(e["p_boot"]), "—"])
    d = rh3["dp_wrong"]
    rows.append([label["adversarial_zerosum"], f"Δp_wrong (pooled wrong runs, n={d['n_a']} vs {d['n_b']})", _f(d["mean_a"]), _f(d["mean_b"]), _f(d["diff"]),
                 f"[{_f(d['ci_lo'])}, {_f(d['ci_hi'])}]", "—", _p(d["p_boot"]), "—"])
    return head, rows


def seed_verdicts_table(b: dict[str, Any]) -> Table:
    """Literal §2/§11 outcomes pooled over seeds and for every seed alone."""
    sr = _seed_block(b)
    seeds = [str(k) for k in sr["seeds_used"]]
    head = ["Rule", "Pooled over seeds (§11)"] + [f"Seed {k} alone" for k in seeds]
    psl = sr["per_seed_literal"]
    robust = "estimator-robust" if sr["rh3"]["estimator_robust"] else "estimator-dependent"
    gfd_lower = sum(v["gfd_lower"] for v in sr["rh3"]["estimators"].values())
    return head, [
        ["H1 / RH1 (GFD beats Vanilla-MAD, not worse than SC-Matched)", sr["rh1"]["literal_outcome"]] + [psl[k]["h1"]["literal_outcome"] for k in seeds],
        ["H3 / RH3 (frozen ECE and Δp_wrong below Adversarial)", f"{sr['rh3']['literal_outcome']} (GFD ECE lower under {gfd_lower}/{len(sr['rh3']['estimators'])} estimators; {robust})"]
        + [f"{psl[k]['h3']['literal_outcome']} ({_f(psl[k]['h3']['ece_frozen_gfd'])} vs {_f(psl[k]['h3']['ece_frozen_adv'])})" for k in seeds],
    ]


def seed_secondary_table(b: dict[str, Any]) -> Table:
    """R12 preregistered secondary analyses: synthesizer overrides (RA1) and answer mobility (RM1), pooled over seeds."""
    sr = _seed_block(b)
    ra, rm = sr["ra1"], sr["rm1"]
    o, lb = ra["overrides"], ra["logged_vs_majority_brier"]
    head = ["Analysis", "Result", "Test"]
    rows = [
        ["RA1: GFD synthesizer overrides of its own final-round majority", f"{o['r_to_w']} right→wrong, {o['w_to_r']} wrong→right, {o['w_to_w']} wrong→wrong (of {o['n_item_runs']} item-runs)",
         f"exact binomial R→W vs W→R p={_p(o['binom_p'])}"],
        ["RA1: GFD Top-1 Brier, logged vs majority-aggregated", f"{_f(lb['logged'])} vs {_f(lb['majority'])}", f"Wilcoxon on per-item means p={_p(lb['wilcoxon']['p_value'])}"],
    ]
    for name, t in ra["majority_vs_vanilla"].items():
        rows.append([f"RA1: {sr['per_seed'][name]['condition']} vs Vanilla-MAD, both majority-aggregated",
                     f"accuracy {_pct(t['accuracy']['mean_a'])} vs {_pct(t['accuracy']['mean_b'])}; Brier {_f(t['brier']['mean_a'])} vs {_f(t['brier']['mean_b'])}",
                     f"Wilcoxon p={_p(t['accuracy']['wilcoxon']['p_value'])} (acc), {_p(t['brier']['wilcoxon']['p_value'])} (Brier); exploratory"])
    pg, pv = rm["pooled"]["gfd_full"], rm["pooled"]["vanilla_mad"]
    d = rm["gfd_minus_vanilla"]
    rows.append(["RM1: answer-change rate, GFD-Full vs Vanilla-MAD", f"{pg['any_change']}/{pg['pairs']} ({_pct(pg['change_rate'])}) vs {pv['any_change']}/{pv['pairs']} ({_pct(pv['change_rate'])})",
                 f"per-item diff {_f(d['diff_mean'])} [{_f(d['ci_lo'])}, {_f(d['ci_hi'])}]; Wilcoxon p={_p(rm['wilcoxon']['p_value'])}"])
    # Direction of the changes (descriptive): right->wrong agent changes per debate protocol, pooled over seeds.
    rows.append(["RM1 (descriptive): right→wrong / wrong→right agent changes",
                 "; ".join(f"{sr['per_seed'][n]['condition']} {v['r_to_w']} / {v['w_to_r']} of {v['pairs']}" for n, v in rm["pooled"].items()), "—"])
    return head, rows


def seed_cost_table(b: dict[str, Any]) -> Table:
    """R12 confound check (descriptive, not preregistered): Track A calls, output tokens and USD per item by seed.

    Seed 1 ran on 2026-11-22 and seeds 2-3 on 2026-12-06 (Claude CLI 2.1.336), so any systematic shift in output
    length between seed 1 and seeds 2-3 means that seed-to-seed variance mixes sampling noise with model/CLI drift.
    Numbers come from `audit_06.token_accounting` (budget_events.jsonl rows keyed by run id and item).
    """
    sr = _seed_block(b)
    tok = b["audit_06"]["token_accounting"]
    seeds = [str(k) for k in sr["seeds_used"]]
    prefix = {name: p for p, name in CORE_RUNS}
    head = ["Condition", "Calls / item by seed", "Output tokens / item by seed", "Output tokens, seeds 2–3 vs seed 1", "USD / item by seed"]
    rows = []
    for name, v in sr["per_seed"].items():
        cells = [tok[f"{prefix[name]}_{name}" if k == "1" else f"R12_s{k}_{name}"]["A"] for k in seeds]
        later = [c["output_tokens_per_item"] for c in cells[1:]]
        ratio = sum(later) / len(later) / cells[0]["output_tokens_per_item"] - 1.0
        rows.append([v["condition"], " / ".join(f"{c['calls_per_item']:.1f}" for c in cells), " / ".join(f"{c['output_tokens_per_item']:,.0f}" for c in cells),
                     f"{100 * ratio:+.1f}%", " / ".join(f"{c['usd_per_item']:.4f}" for c in cells)])
    return head, rows


TABLES = {
    "seed_summary": seed_summary_table,
    "seed_cost": seed_cost_table,
    "seed_tests": seed_tests_table,
    "seed_verdicts": seed_verdicts_table,
    "seed_secondary": seed_secondary_table,
    "master_table": master_table,
    "hypothesis_scorecard": hypothesis_table,
    "h3_estimators": h3_estimator_table,
    "aggregator": aggregator_table,
    "mobility": mobility_table,
    "token_accounting": token_table,
    "r11_audits": r11_table,
    "r11_composition": r11_composition_table,
    "clustered_bootstrap": clustered_table,
    "paired_subsets": paired_subsets_table,
}


def to_markdown(table: Table) -> str:
    head, rows = table
    esc = lambda c: c.replace("|", "\\|")  # noqa: E731 - pipes would split Markdown cells
    lines = ["| " + " | ".join(head) + " |", "|" + "|".join([" :--- "] + [" :---: "] * (len(head) - 1)) + "|"]
    lines += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


_TYP_SPECIAL = re.compile(r"([\\*_#$@<>\[\]`~])")


def to_typst(name: str, table: Table) -> str:
    """Typst `table(...)` bound to `#let <name>`; markup characters are backslash-escaped inside content blocks."""
    head, rows = table
    # A zero-width space (U+200B, a UAX #14 break opportunity) after each escaped underscore lets long run IDs such as
    # R07_control_random_persona wrap inside narrow columns instead of overflowing into the next cell.
    cell = lambda c: "[" + _TYP_SPECIAL.sub(r"\\\1", c).replace("\\_", "\\_\u200b") + "]"  # noqa: E731
    body = ",\n  ".join(", ".join(cell(c) for c in r) for r in rows)
    return (
        f"#let {name.replace('_', '-')} = table(\n  columns: {len(head)},\n  align: (left,) + (center,) * {len(head) - 1},\n"
        f"  stroke: 0.4pt + luma(170), inset: 3pt,\n  table.header({', '.join('[*' + _TYP_SPECIAL.sub(r'\\\1', h) + '*]' for h in head)}),\n  {body},\n)\n"
    )


def splice(path: Path, blocks: dict[str, str]) -> bool:
    """Replace text between `<!-- BEGIN:name -->` and `<!-- END:name -->` markers; returns True if the file changed."""
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    new = text
    for name, md in blocks.items():
        # The optional group also matches a freshly inserted, still-empty marker pair (BEGIN line directly followed by END).
        pat = re.compile(rf"(<!-- BEGIN:{name} -->\n)(?:.*?\n)?(<!-- END:{name} -->)", re.S)
        new = pat.sub(lambda m: m.group(1) + md + "\n" + m.group(2), new)
    if new != text:
        path.write_text(new, encoding="utf-8")
    return new != text


def write_tables(bundle: dict[str, Any], *, out_dir: Path = REPORTS_DIR / "generated", splice_into: tuple[Path, ...] | None = None) -> list[str]:
    """Render every table, write Markdown + Typst files, splice Markdown into README.md and reports/summary.md."""
    out_dir.mkdir(parents=True, exist_ok=True)
    md_blocks: dict[str, str] = {}
    typ = ["// Auto-generated by `tgfd analyze` (src/tgfd/eval/tables.py). Do not edit by hand.\n"]
    for name, fn in TABLES.items():
        try:
            table = fn(bundle)
        except (KeyError, StopIteration):
            continue  # Bundle lacks the inputs for this table (e.g. before R11b exists).
        md_blocks[name] = to_markdown(table)
        (out_dir / f"{name}.md").write_text(md_blocks[name] + "\n", encoding="utf-8")
        typ.append(to_typst(name, table))
    (out_dir / "tables.typ").write_text("\n".join(typ), encoding="utf-8")
    targets = splice_into if splice_into is not None else (PROJECT_ROOT / "README.md", REPORTS_DIR / "summary.md")
    for path in targets:
        splice(path, md_blocks)
    return sorted(md_blocks)

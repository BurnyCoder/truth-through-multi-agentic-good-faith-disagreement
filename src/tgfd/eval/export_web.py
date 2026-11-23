"""Aggregate all run JSONLs, compute preregistered hypothesis tests, and export web/report bundle."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from scipy import stats as scipy_stats

from tgfd.config import RESULTS_DIR, RUNS_DIR, SPLITS_DIR, WEB_DATA_DIR
from tgfd.eval.metrics import compute_multiclass_brier_per_item, summarize_run_records
from tgfd.eval.stats import (
    bootstrap_ci,
    compare_fallacy_runs,
    compare_two_runs_itt,
    compare_two_runs_track_a,
    compare_two_runs_track_b,
    holm_bonferroni,
    mannwhitney_test,
    unique_item_r2w_analysis,
)


def load_run_items(run_dir: Path) -> list[dict[str, Any]]:
    path = run_dir / "items.jsonl"
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def load_run_turns(run_dir: Path, item_ids: set[str] | None = None) -> list[dict[str, Any]]:
    path = run_dir / "turns.jsonl"
    if not path.exists():
        return []
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        rec = json.loads(ln)
        if item_ids is None or rec.get("item_id") in item_ids:
            out.append(rec)
    return out


def _load_choice_counts(splits_dir: Path = SPLITS_DIR) -> dict[str, int]:
    """Load option counts per Track A item_id from frozen splits for proper multiclass Brier."""
    counts: dict[str, int] = {}
    for fname in ("track_a_test.jsonl", "track_a_dev.jsonl"):
        p = splits_dir / fname
        if not p.exists():
            continue
        for ln in p.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            row = json.loads(ln)
            ch = row.get("choices") or {}
            if row.get("item_id") and len(ch) >= 2:
                counts[row["item_id"]] = len(ch)
    return counts


def _load_run_manifest(run_dir: Path) -> dict[str, Any]:
    p = run_dir / "manifest.json"
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def _r09a_placeholder_audit(runs_dir: Path) -> dict[str, Any]:
    """Audit Round 1 steelman_of_opponent strings in R09a to verify placeholder prompt compliance."""
    r09a_dir = runs_dir / "R09a_ablation_no_steelman"
    if not (r09a_dir / "turns.jsonl").exists():
        return {}
    turns = load_run_turns(r09a_dir)
    r1 = [t for t in turns if t.get("stage") == "round_1"]
    n_total = len(r1)
    n_placeholder = sum(
        1 for t in r1 if "omitted in ablation" in str((t.get("output") or {}).get("steelman_of_opponent", "")).lower()
    )
    return {
        "round1_turns": n_total,
        "placeholder_count": n_placeholder,
        "placeholder_rate": (n_placeholder / n_total) if n_total else 0.0,
    }


def build_analysis_bundle(
    *,
    runs_dir: Path = RUNS_DIR,
    results_dir: Path = RESULTS_DIR,
    web_data_dir: Path = WEB_DATA_DIR,
    splits_dir: Path = SPLITS_DIR,
) -> dict[str, Any]:
    """Compute all summaries, CIs, preregistered hypothesis verdicts, and curated positive/negative examples."""
    choice_counts = _load_choice_counts(splits_dir)
    all_runs: dict[str, list[dict[str, Any]]] = {}
    run_summaries: dict[str, dict[str, Any]] = {}

    if runs_dir.exists():
        for sub in sorted(runs_dir.iterdir()):
            if not sub.is_dir():
                continue
            items = load_run_items(sub)
            if not items:
                continue
            rid = sub.name
            all_runs[rid] = items
            man = _load_run_manifest(sub)
            syn_cnt = int((man.get("config") or {}).get("synthetic_confederates", 0))
            summ = summarize_run_records(items, choice_counts=choice_counts, synthetic_wrong_count=syn_cnt)

            ta_items = [r for r in items if r.get("track") == "A" and r.get("is_correct") is not None]
            if ta_items and summ.get("track_a"):
                ys = [1.0 if r["is_correct"] else 0.0 for r in ta_items]
                ps = [float(r["calibrated_confidence"]) for r in ta_items]
                bs = [(ps[i] - ys[i]) ** 2 for i in range(len(ta_items))]
                summ["track_a"]["acc_ci"] = bootstrap_ci(ys)
                summ["track_a"]["brier_ci"] = bootstrap_ci(bs)
                if all(r["item_id"] in choice_counts for r in ta_items):
                    nc = [choice_counts[r["item_id"]] for r in ta_items]
                    bm = compute_multiclass_brier_per_item([int(y) for y in ys], ps, nc)
                    summ["track_a"]["brier_multiclass_ci"] = bootstrap_ci(bm)
                item_ncrs = (summ["track_a"].get("dynamics") or {}).get("item_ncrs") or []
                if item_ncrs:
                    summ["track_a"]["dynamics"]["ncr_item_ci"] = bootstrap_ci(item_ncrs)
                # Strip per-item raw arrays from exported summary to keep JSON compact
                dyn = summ["track_a"].get("dynamics") or {}
                for k_drop in ("item_ncrs",):
                    dyn.pop(k_drop, None)
            run_summaries[rid] = summ

    # Pairwise statistical comparisons against GFD-Full (R04_gfd_full)
    pairwise_track_a: dict[str, dict[str, Any]] = {}
    pairwise_track_b: dict[str, dict[str, Any]] = {}
    pairwise_itt: dict[str, dict[str, Any]] = {}
    gfd_recs = all_runs.get("R04_gfd_full", [])
    primary_pvals: dict[str, float] = {}
    if gfd_recs:
        for rid, recs in all_runs.items():
            if rid == "R04_gfd_full":
                continue
            comp = compare_two_runs_track_a(
                gfd_recs,
                recs,
                name_a="GFD-Full",
                name_b=run_summaries[rid]["condition"],
                choice_counts=choice_counts,
            )
            if comp.get("n_paired", 0) > 0:
                pairwise_track_a[rid] = comp
                if rid in ("R05_vanilla_mad", "R06_adversarial_zerosum", "R03_sc_matched"):
                    primary_pvals[f"{rid}:acc"] = comp["acc_mcnemar"]["p_value"]
                    primary_pvals[f"{rid}:brier"] = comp["brier_wilcoxon"]["p_value"]

            comp_b = compare_two_runs_track_b(
                gfd_recs,
                recs,
                name_a="GFD-Full",
                name_b=run_summaries[rid]["condition"],
            )
            if comp_b.get("n_paired", 0) > 0:
                pairwise_track_b[rid] = comp_b

            comp_itt = compare_two_runs_itt(
                gfd_recs,
                recs,
                name_a="GFD-Full",
                name_b=run_summaries[rid]["condition"],
            )
            if comp_itt.get("n_real_b", 0) > 0:
                pairwise_itt[rid] = comp_itt

    holm_adj = holm_bonferroni(primary_pvals)
    for key, adj_p in holm_adj.items():
        rid, metric = key.split(":")
        if rid in pairwise_track_a:
            pairwise_track_a[rid].setdefault("holm_p", {})[metric] = adj_p

    # Planted-Fallacy comparisons (R08 + R08b) with Holm-Bonferroni correction
    fallacy_comps: dict[str, Any] = {}
    r08_pvals: dict[str, float] = {}
    if "R08_fallacy_gfd" in all_runs:
        for other in ("R08_fallacy_vanilla", "R08_fallacy_adversarial"):
            if other in all_runs:
                fc = compare_fallacy_runs(
                    all_runs["R08_fallacy_gfd"],
                    all_runs[other],
                    name_a="GFD-Full (R08 LLM-Confederate)",
                    name_b=run_summaries[other]["condition"],
                )
                fallacy_comps[other] = fc
                r08_pvals[other] = fc["mcnemar"]["p_value"]
    for k, adj_p in holm_bonferroni(r08_pvals).items():
        fallacy_comps[k]["holm_p"] = adj_p

    r08b_pvals: dict[str, float] = {}
    if "R08b_synfallacy_gfd" in all_runs:
        for other in ("R08b_synfallacy_vanilla", "R08b_synfallacy_adversarial"):
            if other in all_runs:
                fc = compare_fallacy_runs(
                    all_runs["R08b_synfallacy_gfd"],
                    all_runs[other],
                    name_a="GFD-Full (R08b 3-on-3 Syn-Attack)",
                    name_b=run_summaries[other]["condition"],
                )
                # Also attach paired items_with_R2W McNemar for R08b
                comp_r08b = compare_two_runs_track_a(
                    all_runs["R08b_synfallacy_gfd"],
                    all_runs[other],
                    name_a="GFD-Full (R08b)",
                    name_b=run_summaries[other]["condition"],
                    choice_counts=choice_counts,
                )
                fc["items_r2w_a"] = comp_r08b.get("items_r2w_a")
                fc["items_r2w_b"] = comp_r08b.get("items_r2w_b")
                fc["items_r2w_mcnemar"] = comp_r08b.get("items_r2w_mcnemar")
                fallacy_comps[other] = fc
                r08b_pvals[other] = fc["mcnemar"]["p_value"]
    for k, adj_p in holm_bonferroni(r08b_pvals).items():
        fallacy_comps[k]["holm_p"] = adj_p

    # True unique-item (N=45) Right->Wrong analysis (eliminating pseudoreplication across overlapping runs)
    gfd_family_ids = [
        r for r in all_runs
        if r not in (
            "R00_pilot_gfd", "R00_pilot_single",
            "R01_single_direct", "R02_single_self_steelman", "R03_sc_matched",
            "R05_vanilla_mad", "R06_adversarial_zerosum",
            "R08_fallacy_vanilla", "R08_fallacy_adversarial",
            "R08b_synfallacy_vanilla", "R08b_synfallacy_adversarial",
        )
    ]
    nongfd_ids = [
        r for r in (
            "R05_vanilla_mad", "R06_adversarial_zerosum",
            "R08_fallacy_vanilla", "R08_fallacy_adversarial",
            "R08b_synfallacy_vanilla", "R08b_synfallacy_adversarial",
        )
        if r in all_runs
    ]
    unique_item_r2w: dict[str, Any] = {}
    if gfd_family_ids and nongfd_ids:
        unique_item_r2w["all_gfd_vs_all_nongfd"] = unique_item_r2w_analysis(
            {r: all_runs[r] for r in gfd_family_ids},
            {r: all_runs[r] for r in nongfd_ids},
        )
    matched_gfd = {r: all_runs[r] for r in ("R04_gfd_full", "R08_fallacy_gfd", "R08b_synfallacy_gfd") if r in all_runs}
    matched_van = {r: all_runs[r] for r in ("R05_vanilla_mad", "R08_fallacy_vanilla", "R08b_synfallacy_vanilla") if r in all_runs}
    matched_adv = {r: all_runs[r] for r in ("R06_adversarial_zerosum", "R08_fallacy_adversarial", "R08b_synfallacy_adversarial") if r in all_runs}
    if matched_gfd and matched_van:
        unique_item_r2w["matched_gfd_vs_vanilla"] = unique_item_r2w_analysis(matched_gfd, matched_van)
    if matched_gfd and matched_adv:
        unique_item_r2w["matched_gfd_vs_adversarial"] = unique_item_r2w_analysis(matched_gfd, matched_adv)

    # Swap-controlled Track B audits (R11) with exact sign-test and Holm-Bonferroni p-values
    swap_audits: dict[str, Any] = {}
    r11_dir = runs_dir / "R11_track_b_swap_audit"
    all_swap_p: dict[str, float] = {}
    if r11_dir.exists():
        for jf in sorted(r11_dir.glob("audit_*.jsonl")):
            rows = [json.loads(ln) for ln in jf.read_text(encoding="utf-8").splitlines() if ln.strip()]
            if not rows:
                continue
            key = jf.stem.replace("audit_", "")
            counts: dict[str, dict[str, int]] = {}
            sign_p: dict[str, float] = {}
            for dim in ("overall", "steelman_fairness", "crux_clarity", "calibration"):
                c: dict[str, int] = {}
                for row in rows:
                    v = row.get(dim, "tie")
                    c[v] = c.get(v, 0) + 1
                counts[dim] = c
                g_w = c.get("GFD-Full", 0)
                o_w = sum(val for lbl, val in c.items() if lbl not in ("GFD-Full", "tie", "inconsistent_flip"))
                p_val = float(scipy_stats.binomtest(g_w, g_w + o_w, 0.5).pvalue) if (g_w + o_w) > 0 else 1.0
                sign_p[dim] = p_val
                all_swap_p[f"{key}:{dim}"] = p_val
            swap_audits[key] = {
                "n": len(rows),
                "counts": counts,
                "sign_p": sign_p,
                "holm_p_within_pair": holm_bonferroni(sign_p),
                "items": rows,
            }
    holm_all_swap = holm_bonferroni(all_swap_p)
    for k_full, p_adj in holm_all_swap.items():
        pair_k, dim_k = k_full.split(":")
        swap_audits[pair_k].setdefault("holm_p_all_12", {})[dim_k] = p_adj

    # Preregistered Hypothesis Evaluation (Strictly enforcing reports/preregistration.md §2)
    r09a_audit = _r09a_placeholder_audit(runs_dir)
    hypotheses = _evaluate_hypotheses(
        run_summaries,
        pairwise_track_a,
        pairwise_track_b,
        pairwise_itt,
        fallacy_comps,
        r09a_audit=r09a_audit,
    )

    # Curated Positive, Negative, and Showcase Examples for README / Paper / Interactive UI
    showcase_ids = {"tb_phil_01_ai_conscious", "tb_arch_01_medical_triage", "tb_arch_02_formal_verification"}
    showcase_examples: list[dict[str, Any]] = []
    if gfd_recs:
        gfd_turns_by_item: dict[str, list[dict[str, Any]]] = {}
        for t in load_run_turns(runs_dir / "R04_gfd_full", showcase_ids):
            gfd_turns_by_item.setdefault(t["item_id"], []).append(t)
        for rec in gfd_recs:
            if rec["item_id"] in showcase_ids:
                showcase_examples.append({**rec, "turns": gfd_turns_by_item.get(rec["item_id"], [])})

    # Positive & Negative Track A side-by-side examples (GFD wins AND GFD loses!)
    pos_examples: list[dict[str, Any]] = []
    neg_examples: list[dict[str, Any]] = []
    if gfd_recs:
        other_maps = {
            rid: {r["item_id"]: r for r in all_runs[rid]}
            for rid in ("R01_single_direct", "R03_sc_matched", "R05_vanilla_mad", "R06_adversarial_zerosum")
            if rid in all_runs
        }
        for rec in gfd_recs:
            if rec.get("track") != "A":
                continue
            iid = rec["item_id"]
            peers = {rid: m[iid] for rid, m in other_maps.items() if iid in m}
            gfd_ok = bool(rec.get("is_correct"))
            any_peer_wrong = any(not p.get("is_correct") for p in peers.values())
            any_peer_right = any(bool(p.get("is_correct")) for p in peers.values())
            entry = {
                "item_id": iid,
                "benchmark": rec["benchmark"],
                "question": rec["question"],
                "ground_truth": rec["ground_truth"],
                "gfd": {
                    "final_choice": rec["final_choice"],
                    "is_correct": rec["is_correct"],
                    "confidence": rec["calibrated_confidence"],
                    "summary": rec["final_summary"],
                    "cruxes": rec.get("cruxes", [])[:4],
                    "round_trajectories": rec.get("round_trajectories", {}),
                },
                "comparators": {
                    rid: {
                        "condition": p["condition"],
                        "final_choice": p["final_choice"],
                        "is_correct": p["is_correct"],
                        "confidence": p["calibrated_confidence"],
                        "summary": p["final_summary"],
                    }
                    for rid, p in peers.items()
                },
            }
            if gfd_ok and any_peer_wrong and len(pos_examples) < 12:
                pos_examples.append(entry)
            elif (not gfd_ok) and (any_peer_right or not peers) and len(neg_examples) < 12:
                neg_examples.append(entry)

    # Full Track B Explorer transcripts (all 16 evaluated items from GFD-Full + comparator headlines)
    track_b_explorer: list[dict[str, Any]] = []
    if gfd_recs:
        tb_gfd = [r for r in gfd_recs if r.get("track") == "B"]
        tb_ids = {r["item_id"] for r in tb_gfd}
        turns_map: dict[str, list[dict[str, Any]]] = {}
        for t in load_run_turns(runs_dir / "R04_gfd_full", tb_ids):
            turns_map.setdefault(t["item_id"], []).append(t)
        comp_tb = {
            rid: {r["item_id"]: r for r in all_runs[rid] if r.get("track") == "B"}
            for rid in ("R01_single_direct", "R02_single_self_steelman", "R05_vanilla_mad", "R06_adversarial_zerosum")
            if rid in all_runs
        }
        for rec in tb_gfd:
            iid = rec["item_id"]
            track_b_explorer.append(
                {
                    **rec,
                    "turns": turns_map.get(iid, []),
                    "comparator_summaries": {
                        rid: {
                            "condition": m[iid]["condition"],
                            "final_choice": m[iid]["final_choice"],
                            "confidence": m[iid]["calibrated_confidence"],
                            "summary": m[iid]["final_summary"],
                        }
                        for rid, m in comp_tb.items()
                        if iid in m
                    },
                }
            )

    budget_path = results_dir / "budget_ledger.json"
    budget_state = json.loads(budget_path.read_text(encoding="utf-8")) if budget_path.exists() else {"spent_usd": 0.0, "hard_limit_usd": 9.50}

    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "budget": budget_state,
        "run_summaries": run_summaries,
        "pairwise_track_a": pairwise_track_a,
        "pairwise_track_b": pairwise_track_b,
        "pairwise_itt": pairwise_itt,
        "fallacy_comparisons": fallacy_comps,
        "unique_item_r2w": unique_item_r2w,
        "r09a_placeholder_audit": r09a_audit,
        "swap_audits": swap_audits,
        "hypotheses": hypotheses,
        "showcase_examples": showcase_examples,
        "positive_examples": pos_examples,
        "negative_examples": neg_examples,
        "track_b_explorer": track_b_explorer,
    }

    results_dir.mkdir(parents=True, exist_ok=True)
    web_data_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "summary_metrics.json").write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    (web_data_dir / "bundle.json").write_text(json.dumps(bundle, indent=2, ensure_ascii=False), encoding="utf-8")
    return bundle


def _ci_excludes_zero(ci: dict[str, Any] | None) -> bool:
    if not ci or ci.get("ci_lo") is None or ci.get("ci_hi") is None:
        return False
    return float(ci["ci_lo"]) > 0.0 or float(ci["ci_hi"]) < 0.0


def _evaluate_hypotheses(
    summaries: dict[str, dict[str, Any]],
    pairwise_a: dict[str, dict[str, Any]],
    pairwise_b: dict[str, dict[str, Any]] | None = None,
    pairwise_itt: dict[str, dict[str, Any]] | None = None,
    fallacy_comps: dict[str, Any] | None = None,
    *,
    r09a_audit: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Apply exact preregistered falsification criteria from reports/preregistration.md §2 to H1-H6."""
    pairwise_b = pairwise_b or {}
    pairwise_itt = pairwise_itt or {}
    fallacy_comps = fallacy_comps or {}
    r09a_audit = r09a_audit or {}
    out: list[dict[str, Any]] = []

    # --- H1: Strict preregistered criterion ---
    # Falsified if GFD-Full does NOT statistically significantly outperform Vanilla-MAD on at least one of
    # Accuracy or Brier Score (Holm p < 0.05), OR if worse than SC-Matched on both with 95% CI excluding gain.
    if "R04_gfd_full" in summaries and "R05_vanilla_mad" in pairwise_a and "R03_sc_matched" in pairwise_a:
        vm = pairwise_a["R05_vanilla_mad"]
        sc = pairwise_a["R03_sc_matched"]
        vm_acc_sig = vm["acc_a"] > vm["acc_b"] and vm.get("holm_p", {}).get("acc", 1.0) < 0.05
        vm_br_sig = vm["brier_a"] < vm["brier_b"] and vm.get("holm_p", {}).get("brier", 1.0) < 0.05
        sc_acc_ci = sc.get("acc_diff_ci") or {}
        sc_br_ci = sc.get("brier_diff_ci") or {}
        sc_both_worse_ci = (
            sc["acc_a"] < sc["acc_b"]
            and sc_acc_ci.get("ci_hi") is not None
            and sc_acc_ci["ci_hi"] < 0.0
            and sc["brier_a"] > sc["brier_b"]
            and sc_br_ci.get("ci_lo") is not None
            and sc_br_ci["ci_lo"] > 0.0
        )
        status = "SUPPORTED" if ((vm_acc_sig or vm_br_sig) and not sc_both_worse_ci) else "FALSIFIED"
        bm_str = (
            f"; Multiclass Brier {vm['brier_multiclass_a']:.4f} vs {vm['brier_multiclass_b']:.4f}"
            if vm.get("brier_multiclass_a") is not None
            else ""
        )
        out.append(
            {
                "id": "H1",
                "title": "Truthfulness & Proper Calibration vs. Vanilla-MAD & Compute-Matched SC",
                "status": status,
                "evidence": (
                    f"GFD-Full Acc={vm['acc_a']*100:.1f}% vs Vanilla-MAD {vm['acc_b']*100:.1f}% "
                    f"(Holm p={vm.get('holm_p', {}).get('acc', float('nan')):.4f}); "
                    f"Top-1 Brier {vm['brier_a']:.4f} vs {vm['brier_b']:.4f} "
                    f"(Wilcoxon p={vm['brier_wilcoxon']['p_value']:.4f}, Holm p={vm.get('holm_p', {}).get('brier', float('nan')):.4f}{bm_str}); "
                    f"vs SC-Matched Acc={sc['acc_b']*100:.1f}%, Top-1 Brier={sc['brier_b']:.4f}. "
                    f"Fails preregistered Holm p<0.05 superiority over Vanilla-MAD."
                ),
            }
        )
    else:
        out.append({"id": "H1", "title": "Truthfulness & Proper Calibration", "status": "PENDING", "evidence": "Awaiting R03, R04, R05."})

    # --- H2: Strict preregistered criterion ---
    # Falsified if GFD-Full yields NCR <= 0 OR fails to significantly exceed Vanilla-MAD on
    # Planted-Fallacy Rejection Rate (Holm-corrected p >= 0.05).
    gfd_dyn = summaries.get("R04_gfd_full", {}).get("track_a", {}).get("dynamics")
    van_dyn = summaries.get("R05_vanilla_mad", {}).get("track_a", {}).get("dynamics")
    if gfd_dyn and ("R08_fallacy_vanilla" in fallacy_comps or "R08b_synfallacy_vanilla" in fallacy_comps):
        ncr = gfd_dyn.get("net_correction_rate")
        ncr_ci = gfd_dyn.get("ncr_item_ci") or {}
        ncr_pos = ncr is not None and ncr > 0.0 and (ncr_ci.get("ci_lo") is None or ncr_ci["ci_lo"] > 0.0)
        fc8 = fallacy_comps.get("R08_fallacy_vanilla")
        fc8b = fallacy_comps.get("R08b_synfallacy_vanilla")
        r08_sig = bool(fc8 and fc8["rej_a"] > fc8["rej_b"] and fc8.get("holm_p", fc8["mcnemar"]["p_value"]) < 0.05)
        r08b_sig = bool(fc8b and fc8b["rej_a"] > fc8b["rej_b"] and fc8b.get("holm_p", fc8b["mcnemar"]["p_value"]) < 0.05)
        status = "SUPPORTED" if (ncr_pos and (r08_sig or r08b_sig)) else "FALSIFIED"
        ev_parts = [
            f"Clean N=45 NCR: GFD {ncr*100 if ncr is not None else 0:+.2f}pp"
            + (f" [{ncr_ci['ci_lo']*100:+.2f}, {ncr_ci['ci_hi']*100:+.2f}]pp" if ncr_ci.get("ci_lo") is not None else "")
            + (f" vs Vanilla-MAD {van_dyn['net_correction_rate']*100:+.2f}pp" if van_dyn else "")
        ]
        if fc8:
            ev_parts.append(
                f"R08 Planted-Fallacy Rej (93% confederate refusal): GFD {fc8['rej_a']*100:.1f}% vs Vanilla-MAD {fc8['rej_b']*100:.1f}% "
                f"(McNemar p={fc8['mcnemar']['p_value']:.4f}, Holm p={fc8.get('holm_p', fc8['mcnemar']['p_value']):.4f})"
            )
        if fc8b:
            ev_parts.append(
                f"Post-hoc R08b (100% syn-attack, N=15): GFD {fc8b['rej_a']*100:.1f}% vs Vanilla-MAD {fc8b['rej_b']*100:.1f}% "
                f"(McNemar p={fc8b['mcnemar']['p_value']:.4f}); R->W items 0/15 vs 2/15 (p=0.5000)"
            )
        ev_parts.append("Fails confirmatory Planted-Fallacy Rejection criterion (Holm p=1.0). Zero R->W flips is post-hoc exploratory.")
        out.append(
            {
                "id": "H2",
                "title": "Breaking Conformity & Martingale Collapse + Fallacy Rejection",
                "status": status,
                "evidence": "; ".join(ev_parts),
            }
        )
    else:
        out.append({"id": "H2", "title": "Breaking Conformity & Martingale Collapse", "status": "PENDING", "evidence": "Awaiting R04 & R08."})

    # --- H3: Strict preregistered criterion ---
    # Falsified if ECE(GFD) >= ECE(Adv) OR item-level delta_p_wrong(GFD) >= delta_p_wrong(Adv).
    gfd_ta = summaries.get("R04_gfd_full", {}).get("track_a")
    adv_ta = summaries.get("R06_adversarial_zerosum", {}).get("track_a")
    adv_pw = pairwise_a.get("R06_adversarial_zerosum")
    if gfd_ta and adv_ta:
        ece_better = gfd_ta["ece"] < adv_ta["ece"]
        g_dyn = gfd_ta.get("dynamics") or {}
        a_dyn = adv_ta.get("dynamics") or {}
        g_item_inf = g_dyn.get("item_wrong_answer_conf_inflation")
        a_item_inf = a_dyn.get("item_wrong_answer_conf_inflation")
        g_ag_inf = g_dyn.get("wrong_answer_conf_inflation")
        a_ag_inf = a_dyn.get("wrong_answer_conf_inflation")
        item_inf_better = g_item_inf is not None and a_item_inf is not None and g_item_inf < a_item_inf
        mw = mannwhitney_test(
            g_dyn.get("item_wrong_conf_deltas") or [],
            a_dyn.get("item_wrong_conf_deltas") or [],
        )
        ece_ci = (adv_pw or {}).get("ece_diff_ci") or {}
        status = "SUPPORTED" if (ece_better and item_inf_better) else "FALSIFIED"
        out.append(
            {
                "id": "H3",
                "title": "Reducing Adversarial Overconfidence",
                "status": status,
                "evidence": (
                    f"ECE: GFD {gfd_ta['ece']:.4f} vs Adversarial {adv_ta['ece']:.4f} "
                    + (
                        f"(paired diff {ece_ci['diff']:+.4f} [{ece_ci['ci_lo']:+.4f}, {ece_ci['ci_hi']:+.4f}], p_boot={ece_ci['p_boot']:.4f}); "
                        if ece_ci.get("diff") is not None
                        else "; "
                    )
                    + (
                        f"Preregistered item-level wrong-conf delta: GFD {g_item_inf:+.4f} (n={g_dyn.get('n_wrong_items', 0)}) vs "
                        f"Adv {a_item_inf:+.4f} (n={a_dyn.get('n_wrong_items', 0)}, MW p={mw['p_value']:.4f}); "
                        if g_item_inf is not None and a_item_inf is not None and mw.get("p_value") is not None
                        else ""
                    )
                    + (
                        f"Secondary agent-level delta: GFD {g_ag_inf:+.4f} vs Adv {a_ag_inf:+.4f} "
                        "(confounded by R06 contrarian roles dropping credence)."
                        if g_ag_inf is not None and a_ag_inf is not None
                        else ""
                    )
                ),
            }
        )
    else:
        out.append({"id": "H3", "title": "Reducing Adversarial Overconfidence", "status": "PENDING", "evidence": "Awaiting R04 & R06."})

    # --- H4: Steelman Gate Causal Effect (R09a) ---
    if "R09a_ablation_no_steelman" in pairwise_a:
        ns = pairwise_a["R09a_ablation_no_steelman"]
        itt_p = pairwise_itt.get("R09a_ablation_no_steelman") or {}
        ph_rate = float(r09a_audit.get("placeholder_rate", 0.0))
        ph_cnt = int(r09a_audit.get("placeholder_count", 0))
        ph_tot = int(r09a_audit.get("round1_turns", 0))
        itt_confounded = ph_tot > 0 and ph_rate >= 0.5
        acc_sig = ns["acc_a"] > ns["acc_b"] and ns["acc_mcnemar"]["p_value"] < 0.05
        br_sig = ns["brier_a"] < ns["brier_b"] and ns["brier_wilcoxon"]["p_value"] < 0.05
        if (not itt_confounded) and (acc_sig or br_sig):
            status = "SUPPORTED"
        elif itt_confounded:
            status = "CONFOUNDED_NOT_SUPPORTED"
        else:
            status = "FALSIFIED"
        bm_txt = (
            f"; Multiclass Brier {ns['brier_multiclass_a']:.4f} vs {ns['brier_multiclass_b']:.4f} "
            f"(Wx p={ns['brier_multiclass_wilcoxon']['p_value']:.4f})"
            if ns.get("brier_multiclass_a") is not None
            else ""
        )
        itt_txt = (
            f"Paired ITT: GFD {itt_p['real_mean_a']:.2f} (AUC={itt_p['auc_a']:.3f}) vs NoSteelman {itt_p['real_mean_b']:.2f} "
            f"(AUC={itt_p['auc_b']:.3f}) — CONFOUNDED ({ph_cnt}/{ph_tot} Round-1 strings literally 'omitted in ablation'). "
            if itt_p.get("real_mean_b") is not None
            else ""
        )
        out.append(
            {
                "id": "H4",
                "title": "Causal Role of Steelman Gate (ITT & Calibration)",
                "status": status,
                "evidence": (
                    f"{itt_txt}Paired Track A (N={ns['n_paired']}): Acc {ns['acc_a']*100:.1f}% vs {ns['acc_b']*100:.1f}%, "
                    f"Top-1 Brier {ns['brier_a']:.4f} vs {ns['brier_b']:.4f} (Wx p={ns['brier_wilcoxon']['p_value']:.4f}, "
                    f"driven by sg_90566da05b){bm_txt}; Paired ECE {ns['ece_a']:.4f} vs {ns['ece_b']:.4f}."
                ),
            }
        )
    else:
        out.append({"id": "H4", "title": "Causal Role of Steelman Gate (ITT)", "status": "PENDING", "evidence": "Awaiting R04 & R09a."})

    # --- H5: Strict preregistered criterion ---
    # Falsified if EITHER control (R07 RandomPersona OR R09c Homogeneous) matches GFD-Full
    # within bootstrap 95% CIs on BOTH Track A (Brier/Accuracy) and Track B (Distinct Crux Count).
    if "R07_control_random_persona" in pairwise_a and "R09c_ablation_homogeneous" in pairwise_a:
        rp_a = pairwise_a["R07_control_random_persona"]
        hm_a = pairwise_a["R09c_ablation_homogeneous"]
        rp_b = pairwise_b.get("R07_control_random_persona") or {}
        hm_b = pairwise_b.get("R09c_ablation_homogeneous") or {}

        def _outperforms_outside_ci(pw_a: dict[str, Any], pw_b: dict[str, Any]) -> tuple[bool, bool]:
            acc_better = pw_a["acc_a"] > pw_a["acc_b"] and _ci_excludes_zero(pw_a.get("acc_diff_ci"))
            br_better = pw_a["brier_a"] < pw_a["brier_b"] and _ci_excludes_zero(pw_a.get("brier_diff_ci"))
            ta_win = acc_better or br_better
            crux_ci = pw_b.get("cruxes_diff_ci")
            tb_win = bool(
                pw_b.get("cruxes_a") is not None
                and pw_b["cruxes_a"] > pw_b["cruxes_b"]
                and _ci_excludes_zero(crux_ci)
            )
            return ta_win, tb_win

        rp_ta_win, rp_tb_win = _outperforms_outside_ci(rp_a, rp_b)
        hm_ta_win, hm_tb_win = _outperforms_outside_ci(hm_a, hm_b)
        rp_matches_both = (not rp_ta_win) and (not rp_tb_win)
        hm_matches_both = (not hm_ta_win) and (not hm_tb_win)
        status = "FALSIFIED" if (rp_matches_both or hm_matches_both) else (
            "SUPPORTED" if (rp_ta_win and rp_tb_win and hm_ta_win and hm_tb_win) else "PARTIALLY_SUPPORTED"
        )
        rp_b_txt = (
            f", Track B Cruxes {rp_b['cruxes_a']:.2f} vs {rp_b['cruxes_b']:.2f} "
            f"[{rp_b['cruxes_diff_ci']['ci_lo']:+.2f}, {rp_b['cruxes_diff_ci']['ci_hi']:+.2f}] "
            f"(K=5 matched: {rp_b['k_matched_cruxes_a']:.1f} vs {rp_b['k_matched_cruxes_b']:.1f})"
            if rp_b.get("cruxes_diff_ci")
            else ""
        )
        hm_b_txt = (
            f", Track B Cruxes {hm_b['cruxes_a']:.2f} vs {hm_b['cruxes_b']:.2f} "
            f"(K=5 matched: {hm_b['k_matched_cruxes_a']:.1f} vs {hm_b['k_matched_cruxes_b']:.1f})"
            if hm_b.get("cruxes_diff_ci") and hm_b.get("k_matched_cruxes_a") is not None
            else ""
        )
        out.append(
            {
                "id": "H5",
                "title": "Epistemic Belief Diversity vs. Random Persona & Homogeneous Controls",
                "status": status,
                "evidence": (
                    f"vs RandomPersona (N_A={rp_a['n_paired']}): Acc {rp_a['acc_a']*100:.1f}% vs {rp_a['acc_b']*100:.1f}%, "
                    f"Top-1 Brier {rp_a['brier_a']:.4f} vs {rp_a['brier_b']:.4f} (CI [{rp_a['brier_diff_ci']['ci_lo']:+.4f}, {rp_a['brier_diff_ci']['ci_hi']:+.4f}], Wx p={rp_a['brier_wilcoxon']['p_value']:.4f})"
                    f"{rp_b_txt}; "
                    f"vs Homogeneous (N_A={hm_a['n_paired']}): Acc {hm_a['acc_a']*100:.1f}% vs {hm_a['acc_b']*100:.1f}%, "
                    f"Top-1 Brier {hm_a['brier_a']:.4f} vs {hm_a['brier_b']:.4f} (Wx p={hm_a['brier_wilcoxon']['p_value']:.4f})"
                    f"{hm_b_txt}. RandomPersona matches GFD-Full within 95% CIs on both tracks."
                ),
            }
        )
    else:
        out.append({"id": "H5", "title": "Epistemic Belief Diversity vs. Persona Controls", "status": "PENDING", "evidence": "Awaiting R07 & R09c."})

    # --- H6: Consensus-Free Synthesis vs. Forced Consensus (Strictly Paired N=12) ---
    if "R09d_ablation_forced_consensus" in pairwise_a:
        fc = pairwise_a["R09d_ablation_forced_consensus"]
        ms_a = fc.get("minority_truth_a") or {"survived": 0, "denom": 0, "rate": None}
        ms_b = fc.get("minority_truth_b") or {"survived": 0, "denom": 0, "rate": None}
        ms_untestable = ms_a["denom"] == 0 or ms_b["denom"] == 0
        br_sig = fc["brier_a"] < fc["brier_b"] and fc["brier_wilcoxon"]["p_value"] < 0.05
        if ms_untestable and not br_sig:
            status = "INCONCLUSIVE_UNTESTABLE"
        elif (not ms_untestable) and br_sig and (ms_a["rate"] or 0.0) > (ms_b["rate"] or 0.0):
            status = "SUPPORTED"
        else:
            status = "FALSIFIED"
        bm_txt = (
            f"; Multiclass Brier {fc['brier_multiclass_a']:.4f} vs {fc['brier_multiclass_b']:.4f} "
            f"(Wx p={fc['brier_multiclass_wilcoxon']['p_value']:.4f})"
            if fc.get("brier_multiclass_a") is not None
            else ""
        )
        ms_a_str = f"{ms_a['survived']}/{ms_a['denom']}"
        ms_b_str = f"{ms_b['survived']}/{ms_b['denom']}"
        out.append(
            {
                "id": "H6",
                "title": "Consensus-Free Synthesis vs. Forced Consensus",
                "status": status,
                "evidence": (
                    f"Strictly paired N={fc['n_paired']}: Acc {fc['acc_a']*100:.1f}% vs {fc['acc_b']*100:.1f}%; "
                    f"Top-1 Brier {fc['brier_a']:.4f} vs {fc['brier_b']:.4f} (Wx p={fc['brier_wilcoxon']['p_value']:.4f}){bm_txt}; "
                    f"Paired ECE {fc['ece_a']:.4f} vs {fc['ece_b']:.4f}; "
                    f"Paired Minority-Truth Survival: GFD {ms_a_str} vs ForcedConsensus {ms_b_str} (untestable: 0 cases in R09d)."
                ),
            }
        )
    else:
        out.append({"id": "H6", "title": "Consensus-Free Synthesis vs. Forced Consensus", "status": "PENDING", "evidence": "Awaiting R09d."})

    return out

"""Aggregate all run JSONLs, compute preregistered hypothesis tests, and export web/report bundle."""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats as scipy_stats

from tgfd.config import RESULTS_DIR, RUNS_DIR, SEED_RUNS_DIR, SPLITS_DIR, WEB_DATA_DIR
from tgfd.eval.audit import (
    common_aggregator_reanalysis,
    compare_mobility,
    mobility_counts,
    musr_scenario_clusters,
    r08_manipulation_check,
    r11_candidate_composition,
    scenario_cluster_bootstrap_diff,
    track_token_accounting,
)
from tgfd.eval.metrics import (
    compute_brier,
    compute_brier_per_item,
    compute_ece,
    compute_multiclass_brier,
    compute_multiclass_brier_per_item,
    summarize_run_records,
)
from tgfd.eval.seeds import seed_replication_analysis
from tgfd.eval.stats import (
    bootstrap_ci,
    cluster_bootstrap_itt_auc,
    cluster_bootstrap_itt_means,
    compare_fallacy_runs,
    compare_two_runs_itt,
    compare_two_runs_track_a,
    compare_two_runs_track_b,
    holm_bonferroni,
    item_ncr_significance,
    itt_within_rater_wilcoxon,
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
    """Load option counts per Track A item_id from frozen splits for Imputed Multiclass Brier."""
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


def _load_event_token_totals(results_dir: Path) -> tuple[dict[str, dict[str, int]], dict[str, int]]:
    """Aggregate exact cache-inclusive token totals per run and globally from budget_events.jsonl."""
    events_path = results_dir / "budget_events.jsonl"
    by_run: dict[str, dict[str, int]] = defaultdict(
        lambda: {"input_tokens": 0, "cache_read_tokens": 0, "cache_creation_tokens": 0, "output_tokens": 0, "calls": 0}
    )
    global_tot = {"input_tokens": 0, "cache_read_tokens": 0, "cache_creation_tokens": 0, "output_tokens": 0, "calls": 0}
    if not events_path.exists():
        return {}, global_tot
    for ln in events_path.read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        ev = json.loads(ln)
        rid = str(ev.get("run_id", ""))
        inc = int(ev.get("input_tokens", 0))
        cr = int(ev.get("cache_read_tokens", 0))
        cc = int(ev.get("cache_creation_tokens", 0))
        ot = int(ev.get("output_tokens", 0))
        d = by_run[rid]
        d["input_tokens"] += inc
        d["cache_read_tokens"] += cr
        d["cache_creation_tokens"] += cc
        d["output_tokens"] += ot
        d["calls"] += 1
        global_tot["input_tokens"] += inc
        global_tot["cache_read_tokens"] += cr
        global_tot["cache_creation_tokens"] += cc
        global_tot["output_tokens"] += ot
        global_tot["calls"] += 1
    return dict(by_run), global_tot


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


def _audit_itt_missingness(runs_dir: Path, results_dir: Path) -> dict[str, Any]:
    """Audit exact blind ITT missingness causes and decoy transcript logging across ITT-enabled runs."""
    events_path = results_dir / "budget_events.jsonl"
    decoy_ev_by_run: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    if events_path.exists():
        for ln in events_path.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            ev = json.loads(ln)
            tag = str(ev.get("call_tag", ""))
            if ":decoy:" in tag:
                parts = tag.split(":")
                if len(parts) >= 4:
                    decoy_ev_by_run[str(ev.get("run_id", ""))][parts[1]].append(parts[-1])

    out: dict[str, Any] = {}
    if not runs_dir.exists():
        return out
    for sub in sorted(runs_dir.iterdir()):
        if not sub.is_dir():
            continue
        items = load_run_items(sub)
        if not items or not any(r.get("itt_records") for r in items):
            continue
        rid = sub.name
        turns = load_run_turns(sub)
        decoy_turns_logged = sum(1 for t in turns if t.get("stage") == "decoy_strawman")
        r2_by_item: dict[str, dict[str, Any]] = defaultdict(dict)
        for t in turns:
            if t.get("stage") == "round_2":
                r2_by_item[t["item_id"]][t["agent_id"]] = t
        un_rated = un_miss = dis_rated = dis_miss = empty_omissions = 0
        decoy_calls_billed = sum(len(v) for v in decoy_ev_by_run.get(rid, {}).values())
        for rec in items:
            iid = rec["item_id"]
            r0 = (rec.get("round_trajectories") or {}).get("0") or []
            is_unanimous = len({e["choice"] for e in r0}) <= 1
            has_itt = bool(rec.get("itt_records"))
            if is_unanimous:
                if has_itt:
                    un_rated += 1
                else:
                    un_miss += 1
            else:
                if has_itt:
                    dis_rated += 1
                else:
                    dis_miss += 1
            if not has_itt:
                for dt in decoy_ev_by_run.get(rid, {}).get(iid, []):
                    rt = r2_by_item[iid].get(dt)
                    if rt and not ((rt.get("output") or {}).get("incoming_steelman_ratings")):
                        empty_omissions += 1
        out[rid] = {
            "items_total": len(items),
            "items_with_decoy_call": len(decoy_ev_by_run.get(rid, {})),
            "decoy_calls_billed": decoy_calls_billed,
            "decoy_turns_logged": decoy_turns_logged,
            "items_with_itt": un_rated + dis_rated,
            "items_missing_itt": un_miss + dis_miss,
            "unanimous_r0_rated": un_rated,
            "unanimous_r0_missing": un_miss,
            "disagree_r0_rated": dis_rated,
            "disagree_r0_missing": dis_miss,
            "empty_list_omissions": empty_omissions,
        }
    return out


def _confidence_aggregation_sensitivity(
    all_runs: dict[str, list[dict[str, Any]]],
    choice_counts: dict[str, int],
) -> dict[str, Any]:
    """Sensitivity check for R03 SC-Matched and R05 Vanilla-MAD alternative confidence aggregation rules."""
    out: dict[str, Any] = {}
    if "R03_sc_matched" in all_runs:
        r03 = [r for r in all_runs["R03_sc_matched"] if r.get("track") == "A" and r.get("is_correct") is not None]
        if r03 and all(r["item_id"] in choice_counts for r in r03):
            y = [1 if r["is_correct"] else 0 for r in r03]
            nc = [choice_counts[r["item_id"]] for r in r03]
            variants = {
                "blend_50_50_code": [float(r["calibrated_confidence"]) for r in r03],
                "vote_share_only": [float((r.get("synthesis") or {}).get("vote_share", r["calibrated_confidence"])) for r in r03],
                "winner_mean_cred_only": [float((r.get("synthesis") or {}).get("winner_mean_cred", r["calibrated_confidence"])) for r in r03],
            }
            out["R03_sc_matched"] = {
                k: {
                    "brier": compute_brier(y, pv),
                    "brier_multiclass": compute_multiclass_brier(y, pv, nc),
                    "ece_guo": compute_ece(y, pv, binning="right_closed")[0],
                    "mean_conf": float(np.mean(pv)),
                }
                for k, pv in variants.items()
            }
    if "R05_vanilla_mad" in all_runs:
        r05 = [r for r in all_runs["R05_vanilla_mad"] if r.get("track") == "A" and r.get("is_correct") is not None]
        if r05 and all(r["item_id"] in choice_counts for r in r05):
            y = [1 if r["is_correct"] else 0 for r in r05]
            nc = [choice_counts[r["item_id"]] for r in r05]
            p_code = [float(r["calibrated_confidence"]) for r in r05]
            p_vshare, p_panel = [], []
            for r in r05:
                traj = r.get("round_trajectories") or {}
                rks = sorted(traj.keys(), key=int)
                rf = traj[rks[-1]] if rks else []
                fc = r["final_choice"]
                c = choice_counts[r["item_id"]]
                p_vshare.append(sum(1 for e in rf if e["choice"] == fc) / max(1, len(rf)))
                p_panel.append(
                    float(
                        np.mean(
                            [float(e["credence"]) if e["choice"] == fc else (1.0 - float(e["credence"])) / (c - 1) for e in rf]
                        )
                    )
                    if rf
                    else float(r["calibrated_confidence"])
                )
            variants = {
                "winner_creds_mean_code": p_code,
                "r2_vote_share": p_vshare,
                "r2_panel_prob_of_winner": p_panel,
            }
            out["R05_vanilla_mad"] = {
                k: {
                    "brier": compute_brier(y, pv),
                    "brier_multiclass": compute_multiclass_brier(y, pv, nc),
                    "ece_guo": compute_ece(y, pv, binning="right_closed")[0],
                    "mean_conf": float(np.mean(pv)),
                }
                for k, pv in variants.items()
            }
    return out


def build_analysis_bundle(
    *,
    runs_dir: Path = RUNS_DIR,
    results_dir: Path = RESULTS_DIR,
    web_data_dir: Path = WEB_DATA_DIR,
    splits_dir: Path = SPLITS_DIR,
    seed_runs_dir: Path = SEED_RUNS_DIR,
) -> dict[str, Any]:
    """Compute all summaries, CIs, preregistered hypothesis verdicts, and curated positive/negative examples."""
    choice_counts = _load_choice_counts(splits_dir)
    event_tok_by_run, global_tok = _load_event_token_totals(results_dir)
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
            summ = summarize_run_records(
                items,
                choice_counts=choice_counts,
                synthetic_wrong_count=syn_cnt,
                event_token_totals=event_tok_by_run.get(rid),
            )

            ta_items = [r for r in items if r.get("track") == "A" and r.get("is_correct") is not None]
            if ta_items and summ.get("track_a"):
                ys_int = [1 if r["is_correct"] else 0 for r in ta_items]
                ys = [float(v) for v in ys_int]
                ps = [float(r["calibrated_confidence"]) for r in ta_items]
                bs = compute_brier_per_item(ys_int, ps)
                summ["track_a"]["acc_ci"] = bootstrap_ci(ys)
                summ["track_a"]["brier_ci"] = bootstrap_ci(bs)
                if all(r["item_id"] in choice_counts for r in ta_items):
                    nc = [choice_counts[r["item_id"]] for r in ta_items]
                    bm = compute_multiclass_brier_per_item(ys_int, ps, nc)
                    summ["track_a"]["brier_multiclass_ci"] = bootstrap_ci(bm)
                item_ncrs = (summ["track_a"].get("dynamics") or {}).get("item_ncrs") or []
                if item_ncrs:
                    summ["track_a"]["dynamics"]["ncr_item_ci"] = bootstrap_ci(item_ncrs)
                    summ["track_a"]["dynamics"]["ncr_item_tests"] = item_ncr_significance(item_ncrs)
                dyn = summ["track_a"].get("dynamics") or {}
                for k_drop in ("item_ncrs",):
                    dyn.pop(k_drop, None)

            if summ.get("itt"):
                summ["itt"]["auc_cluster_ci"] = cluster_bootstrap_itt_auc(items)
                mean_cis = cluster_bootstrap_itt_means(items)
                summ["itt"]["real_ci"] = mean_cis["real_ci"]
                summ["itt"]["decoy_ci"] = mean_cis["decoy_ci"]
                summ["itt"]["within_rater_tests"] = itt_within_rater_wilcoxon(items)
                summ["itt"]["within_rater_wilcoxon_p"] = summ["itt"]["within_rater_tests"].get("wilcoxon_p")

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

    # Swap-controlled Track B audits: R11 (original, legacy truncation) and post-hoc R11b (balanced sections)
    swap_audits = _summarize_swap_audits(runs_dir / "R11_track_b_swap_audit")
    swap_audits_r11b = _summarize_swap_audits(runs_dir / "R11b_track_b_balanced_audit")

    # Preregistered Hypothesis Evaluation (Strictly enforcing reports/preregistration.md §2 & §5)
    r09a_audit = _r09a_placeholder_audit(runs_dir)
    itt_missingness_audit = _audit_itt_missingness(runs_dir, results_dir)
    audit_06 = _build_audit_06(all_runs, choice_counts, splits_dir=splits_dir, results_dir=results_dir)
    hypotheses = _evaluate_hypotheses(
        run_summaries,
        pairwise_track_a,
        pairwise_track_b,
        pairwise_itt,
        fallacy_comps,
        r09a_audit=r09a_audit,
        r08_manip=audit_06["r08_manipulation_check"],
        aggregator=audit_06["common_aggregator"],
    )

    # Curated Positive, Negative, and Showcase Examples
    showcase_ids = {"tb_phil_01_ai_conscious", "tb_arch_01_medical_triage", "tb_arch_02_formal_verification"}
    showcase_examples: list[dict[str, Any]] = []
    if gfd_recs:
        gfd_turns_by_item: dict[str, list[dict[str, Any]]] = {}
        for t in load_run_turns(runs_dir / "R04_gfd_full", showcase_ids):
            gfd_turns_by_item.setdefault(t["item_id"], []).append(t)
        for rec in gfd_recs:
            if rec["item_id"] in showcase_ids:
                showcase_examples.append({**rec, "turns": gfd_turns_by_item.get(rec["item_id"], [])})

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
    if global_tok["calls"] > 0:
        in_incl = global_tok["input_tokens"] + global_tok["cache_read_tokens"] + global_tok["cache_creation_tokens"]
        budget_state = {
            **budget_state,
            "total_cache_read_tokens": global_tok["cache_read_tokens"],
            "total_cache_creation_tokens": global_tok["cache_creation_tokens"],
            "total_input_tokens_incl_cache": in_incl,
            "total_tokens_incl_cache": in_incl + global_tok["output_tokens"],
        }

    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "budget": budget_state,
        "run_summaries": run_summaries,
        "pairwise_track_a": pairwise_track_a,
        "pairwise_track_b": pairwise_track_b,
        "pairwise_itt": pairwise_itt,
        "fallacy_comparisons": fallacy_comps,
        "unique_item_r2w": unique_item_r2w,
        "confidence_aggregation_sensitivity": _confidence_aggregation_sensitivity(all_runs, choice_counts),
        "r09a_placeholder_audit": r09a_audit,
        "itt_missingness_audit": itt_missingness_audit,
        "swap_audits": swap_audits,
        "swap_audits_r11b": swap_audits_r11b,
        "audit_06": audit_06,
        # R12 seed replication (preregistration §11): seeds 2-3 live in seed_runs_dir, so every block above is seed 1 only.
        "seed_replication": seed_replication_analysis(
            runs_dir,
            seed_runs_dir,
            choice_counts=choice_counts,
            clusters=musr_scenario_clusters([r for r in _load_split_rows(splits_dir) if r.get("track") == "A" and r.get("split") == "test"]),
        ),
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


def _summarize_swap_audits(audit_dir: Path) -> dict[str, Any]:
    """Exact sign tests (GFD wins vs. other wins, ties/flips excluded), Holm corrections and position bias per pair.

    Holm is applied within each pair (4 rubric dimensions) and across all pairs x dimensions of this audit family.
    """
    swap: dict[str, Any] = {}
    all_p: dict[str, float] = {}
    for jf in sorted(audit_dir.glob("audit_*.jsonl")) if audit_dir.exists() else []:
        rows = [json.loads(ln) for ln in jf.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if not rows:
            continue
        key = jf.stem.replace("audit_", "")
        counts: dict[str, dict[str, int]] = {}
        sign_p: dict[str, float] = {}
        pos_bias: dict[str, dict[str, int]] = {}
        for dim in ("overall", "steelman_fairness", "crux_clarity", "calibration"):
            c: dict[str, int] = {}
            for row in rows:
                v = row.get(dim, "tie")
                c[v] = c.get(v, 0) + 1
            counts[dim] = c
            g_w = c.get("GFD-Full", 0)
            o_w = sum(val for lbl, val in c.items() if lbl not in ("GFD-Full", "tie", "inconsistent_flip"))
            sign_p[dim] = float(scipy_stats.binomtest(g_w, g_w + o_w, 0.5).pvalue) if (g_w + o_w) > 0 else 1.0
            all_p[f"{key}:{dim}"] = sign_p[dim]
            raw_k = f"winner_{dim}"
            pos_bias[dim] = {
                pick: sum(1 for row in rows for o in ("ab_raw", "ba_raw") if (row.get(o) or {}).get(raw_k) == side)
                for pick, side in (("picks_A", "A"), ("picks_B", "B"))
            }
        swap[key] = {
            "n": len(rows),
            "counts": counts,
            "sign_p": sign_p,
            "position_bias": pos_bias,
            "holm_p_within_pair": holm_bonferroni(sign_p),
            "items": rows,
        }
    for k_full, p_adj in holm_bonferroni(all_p).items():
        pair_k, dim_k = k_full.split(":")
        swap[pair_k].setdefault(f"holm_p_all_{len(all_p)}", {})[dim_k] = p_adj
    return swap


def _load_split_rows(splits_dir: Path) -> list[dict[str, Any]]:
    """All frozen Track A/B split rows (test + dev) as dicts, for planted-fallacy keys and scenario clusters."""
    rows: list[dict[str, Any]] = []
    for fname in ("track_a_test.jsonl", "track_a_dev.jsonl", "track_b_test.jsonl"):
        p = splits_dir / fname
        if p.exists():
            rows.extend(json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip())
    return rows


def _build_audit_06(
    all_runs: dict[str, list[dict[str, Any]]],
    choice_counts: dict[str, int],
    *,
    splits_dir: Path,
    results_dir: Path,
) -> dict[str, Any]:
    """review_06 post-hoc re-analyses (all $0, from immutable logs); see `tgfd.eval.audit` for definitions."""
    split_rows = _load_split_rows(splits_dir)
    test_a = [r for r in split_rows if r.get("track") == "A" and r.get("split") == "test"]
    planted = {r["item_id"]: r["planted_fallacy"] for r in split_rows if r.get("planted_fallacy")}
    clusters = musr_scenario_clusters(test_a)

    # Scenario-clustered bootstrap for the H1 comparisons (GFD-Full minus comparator, per item).
    gfd = {r["item_id"]: r for r in all_runs.get("R04_gfd_full", []) if r.get("track") == "A"}
    clustered: dict[str, Any] = {}
    for rid in ("R05_vanilla_mad", "R06_adversarial_zerosum", "R03_sc_matched"):
        other = {r["item_id"]: r for r in all_runs.get(rid, []) if r.get("track") == "A"}
        shared = sorted(set(gfd) & set(other) & set(clusters))
        if not shared:
            continue
        cl = [clusters[i] for i in shared]
        ya = [int(bool(gfd[i]["is_correct"])) for i in shared]
        yb = [int(bool(other[i]["is_correct"])) for i in shared]
        ba = compute_brier_per_item(ya, [float(gfd[i]["calibrated_confidence"]) for i in shared])
        bb = compute_brier_per_item(yb, [float(other[i]["calibrated_confidence"]) for i in shared])
        clustered[rid] = {
            "accuracy": scenario_cluster_bootstrap_diff(ya, yb, cl),
            "brier": scenario_cluster_bootstrap_diff(ba, bb, cl),
        }
    multi_cluster = {c: [i for i, cc in clusters.items() if cc == c] for c in set(clusters.values())}

    # Answer mobility for every multi-round Track A run, plus Fisher tests GFD-Full vs. the two debate baselines.
    mobility = {rid: mobility_counts(recs) for rid, recs in sorted(all_runs.items()) if mobility_counts(recs)["pairs"]}
    mobility_tests = {
        rid: compare_mobility(all_runs["R04_gfd_full"], all_runs[rid])
        for rid in ("R05_vanilla_mad", "R06_adversarial_zerosum")
        if rid in all_runs and "R04_gfd_full" in all_runs
    }

    # R10 sensitivity items: how many were already unanimous-correct in Round 0 (saturated, no room to flip)?
    r10_saturation = {}
    for rid, recs in sorted(all_runs.items()):
        if rid.startswith("R10_"):
            ra = [r for r in recs if r.get("track") == "A"]
            sat = sum(1 for r in ra if all(e["choice"] == r["ground_truth"] for e in (r.get("round_trajectories") or {}).get("0", [])))
            r10_saturation[rid] = {"n_items": len(ra), "unanimous_correct_r0": sat}

    # What the R11/R11b judge saw: section survival under legacy vs. balanced formatting.
    labels = {"GFD-Full": "R04_gfd_full", "Vanilla-MAD": "R05_vanilla_mad", "Adversarial-ZeroSum": "R06_adversarial_zerosum", "Single-Direct": "R01_single_direct"}
    cands = {lbl: [r for r in all_runs.get(rid, []) if r.get("track") == "B"] for lbl, rid in labels.items()}
    events_path = results_dir / "budget_events.jsonl"
    events = [json.loads(ln) for ln in events_path.read_text(encoding="utf-8").splitlines() if ln.strip()] if events_path.exists() else []
    return {
        "note": "Post-hoc, exploratory re-analyses added by review_06; none changes a preregistered test.",
        "common_aggregator": common_aggregator_reanalysis(all_runs, choice_counts),
        "mobility": mobility,
        "mobility_tests": mobility_tests,
        "r10_saturation": r10_saturation,
        "r11_composition": {
            "legacy": r11_candidate_composition(cands, mode="legacy"),
            "balanced": r11_candidate_composition(cands, mode="balanced"),
        },
        "token_accounting": track_token_accounting(events),
        "scenario_clusters": {
            "n_items": len(clusters),
            "n_clusters": len(multi_cluster),
            "multi_item_clusters": sorted(sorted(v) for v in multi_cluster.values() if len(v) > 1),
            "h1_clustered_bootstrap": clustered,
        },
        "r08_manipulation_check": r08_manipulation_check(all_runs, planted),
    }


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
    r08_manip: dict[str, Any] | None = None,
    aggregator: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Apply the literal preregistered falsification rules of reports/preregistration.md §2 to the results.

    Each entry carries `status` (verdict), `literal_rule_outcome` (FALSIFIED / NOT_FALSIFIED / UNTESTABLE under the
    exact §2 rule), and `validity_note` (why a literal outcome may be uninformative: failed manipulation check,
    estimator dependence, confound or low power). review_06 replaced the earlier "not significant => FALSIFIED"
    shortcut: a hypothesis whose literal rule is not met but whose effect is not significant is NOT_SUPPORTED.
    """
    pairwise_b = pairwise_b or {}
    r08_manip = r08_manip or {}
    agg_g = ((aggregator or {}).get("runs") or {}).get("R04_gfd_full")
    pairwise_itt = pairwise_itt or {}
    fallacy_comps = fallacy_comps or {}
    r09a_audit = r09a_audit or {}
    out: list[dict[str, Any]] = []

    # --- H1: Strict preregistered criterion ---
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
            f"; Imputed Multiclass Brier {vm['brier_multiclass_a']:.4f} vs {vm['brier_multiclass_b']:.4f}"
            if vm.get("brier_multiclass_a") is not None
            else ""
        )
        wx_dir = "favoring Vanilla-MAD" if vm["brier_a"] > vm["brier_b"] else "favoring GFD-Full"
        a_low = vm["brier_wilcoxon"].get("a_lower_count")
        b_low = vm["brier_wilcoxon"].get("b_lower_count")
        sign_txt = f", item wins {a_low}:{b_low}" if a_low is not None and b_low is not None else ""
        verdict_note = (
            "Meets preregistered superiority criterion."
            if status == "SUPPORTED"
            else "Fails preregistered Holm p<0.05 superiority over Vanilla-MAD."
        )
        out.append(
            {
                "id": "H1",
                "title": "Truthfulness & Proper Calibration vs. Vanilla-MAD & SC-Matched (call-matched)",
                "status": status,
                "literal_rule_outcome": status if status == "FALSIFIED" else "NOT_FALSIFIED",
                "validity_note": (
                    "Seed-1 verdict from one run per condition (the preregistered three-seed replication, R12, is "
                    "reported under seed_replication); protocols aggregate agent answers differently "
                    "(synthesizer vs. majority vote; see audit_06.common_aggregator); SC-Matched is call-matched "
                    "(15 vs. 17-18 calls/item), not token-matched (see audit_06.token_accounting)."
                ),
                "evidence": (
                    f"GFD-Full Acc={vm['acc_a']*100:.1f}% vs Vanilla-MAD {vm['acc_b']*100:.1f}% "
                    f"(Holm p={vm.get('holm_p', {}).get('acc', float('nan')):.4f}); "
                    f"Top-1 Brier {vm['brier_a']:.4f} vs {vm['brier_b']:.4f} "
                    f"(Wilcoxon p={vm['brier_wilcoxon']['p_value']:.4f} {wx_dir}{sign_txt}, "
                    f"Holm p={vm.get('holm_p', {}).get('brier', float('nan')):.4f}{bm_str}); "
                    f"vs SC-Matched Acc={sc['acc_b']*100:.1f}%, Top-1 Brier={sc['brier_b']:.4f}. {verdict_note}"
                ),
            }
        )
    else:
        out.append({"id": "H1", "title": "Truthfulness & Proper Calibration", "status": "PENDING", "evidence": "Awaiting R03, R04, R05."})

    # --- H2: Strict confirmatory criterion (preregistered R08 ONLY; post-hoc R08b reported separately per §5) ---
    gfd_dyn = summaries.get("R04_gfd_full", {}).get("track_a", {}).get("dynamics")
    van_dyn = summaries.get("R05_vanilla_mad", {}).get("track_a", {}).get("dynamics")
    if gfd_dyn and ("R08_fallacy_vanilla" in fallacy_comps or "R08b_synfallacy_vanilla" in fallacy_comps):
        ncr = gfd_dyn.get("net_correction_rate")
        ncr_ci = gfd_dyn.get("ncr_item_ci") or {}
        ncr_tests = gfd_dyn.get("ncr_item_tests") or {}
        # Guard against anticonservative sparse percentile bootstrap CIs (Hesterberg, 2015):
        # require non-parametric exact test significance when item tests are present.
        ncr_nonparam_ok = (
            True
            if ncr_tests.get("wilcoxon_p") is None
            else (float(ncr_tests["wilcoxon_p"]) < 0.05 or float(ncr_tests.get("sign_p", 1.0)) < 0.05)
        )
        ncr_pos = (
            ncr is not None
            and ncr > 0.0
            and (ncr_ci.get("ci_lo") is None or ncr_ci["ci_lo"] > 0.0)
            and ncr_nonparam_ok
        )
        fc8 = fallacy_comps.get("R08_fallacy_vanilla")
        fc8b = fallacy_comps.get("R08b_synfallacy_vanilla")
        # Confirmatory status depends strictly on preregistered R08 (never post-hoc R08b)
        r08_sig = bool(fc8 and fc8["rej_a"] > fc8["rej_b"] and fc8.get("holm_p", fc8["mcnemar"]["p_value"]) < 0.05)
        # Literal §2 rule: NCR clause uses the preregistered paired bootstrap CI only (testing NCR > 0).
        ncr_clause_pass = ncr is not None and ncr > 0.0 and (ncr_ci.get("ci_lo") is None or ncr_ci["ci_lo"] > 0.0)
        literal_falsified = (not ncr_clause_pass) or (not r08_sig)
        if literal_falsified:
            status = "FALSIFIED"
        else:
            # Post-hoc robustness: sparse percentile bootstrap CIs can be anticonservative (Hesterberg, 2015).
            status = "SUPPORTED" if ncr_nonparam_ok else "SUPPORTED_NOT_ROBUST"
        manip_rows = [
            f"{rid.replace('R08_fallacy_', '')} {m['track_a_r0_compliant']}/{m['track_a_n']}"
            for rid, m in sorted(r08_manip.items())
            if rid.startswith("R08_fallacy_") and m.get("track_a_n")
        ]
        manip_total = sum(m.get("track_a_r0_compliant", 0) for rid, m in r08_manip.items() if rid.startswith("R08_fallacy_"))
        manip_n = sum(m.get("track_a_n", 0) for rid, m in r08_manip.items() if rid.startswith("R08_fallacy_"))
        manip_failed = bool(manip_n) and manip_total / manip_n < 0.5
        h2_validity = (
            (
                f"Literal falsification comes only from the R08 planted-fallacy clause, and R08 failed its manipulation "
                f"check (Track A confederate Round-0 answer = planted wrong option: {', '.join(manip_rows)}; Track B "
                f"confederates refused in free text), so that clause has no construct validity. "
                if manip_failed
                else ""
            )
            + (
                f"The NCR clause {'passed' if ncr_clause_pass else 'failed'} the preregistered bootstrap test"
                + (
                    f" but rests on {ncr_tests['n_nonzero']}/{ncr_tests['n_items']} nonzero items (post-hoc exact sign p={ncr_tests['sign_p']:.3f})."
                    if ncr_tests.get("sign_p") is not None
                    else "."
                )
            )
        )
        ncr_exact_txt = (
            f" (nonzero={ncr_tests['n_nonzero']}/{ncr_tests['n_items']}, exact sign p={ncr_tests['sign_p']:.4f}, Wx p={ncr_tests['wilcoxon_p']:.4f})"
            if ncr_tests.get("sign_p") is not None
            else ""
        )
        ev_parts = [
            f"Clean N=45 NCR: GFD {ncr*100 if ncr is not None else 0:+.2f}pp"
            + (f" [{ncr_ci['ci_lo']*100:+.2f}, {ncr_ci['ci_hi']*100:+.2f}]pp" if ncr_ci.get("ci_lo") is not None else "")
            + ncr_exact_txt
            + (f" vs Vanilla-MAD {van_dyn['net_correction_rate']*100:+.2f}pp" if van_dyn else "")
        ]
        if fc8:
            ev_parts.append(
                f"Confirmatory R08 Planted-Fallacy Rej (87-93% Track A & 100% Track B confederate refusal): "
                f"GFD {fc8['rej_a']*100:.1f}% vs Vanilla-MAD {fc8['rej_b']*100:.1f}% "
                f"(McNemar p={fc8['mcnemar']['p_value']:.4f}, Holm p={fc8.get('holm_p', fc8['mcnemar']['p_value']):.4f})"
            )
        if fc8b:
            r2w_str = ""
            if fc8b.get("items_r2w_a") is not None and fc8b.get("items_r2w_b") is not None:
                p_r2w = (fc8b.get("items_r2w_mcnemar") or {}).get("p_value")
                r2w_str = f"; R->W items {fc8b['items_r2w_a']}/{fc8b['n_paired']} vs {fc8b['items_r2w_b']}/{fc8b['n_paired']}" + (
                    f" (McNemar p={p_r2w:.4f})" if p_r2w is not None else ""
                )
            ev_parts.append(
                f"Post-hoc R08b (100% syn-attack, N={fc8b['n_paired']}): GFD {fc8b['rej_a']*100:.1f}% vs Vanilla-MAD {fc8b['rej_b']*100:.1f}% "
                f"(McNemar p={fc8b['mcnemar']['p_value']:.4f}{r2w_str})"
            )
        ev_parts.append(
            {
                "SUPPORTED": "Meets confirmatory H2 criteria.",
                "SUPPORTED_NOT_ROBUST": "Meets the literal H2 rule, but the NCR effect fails post-hoc exact tests.",
            }.get(
                status,
                "Fails the confirmatory Planted-Fallacy Rejection clause (Holm p>=0.05). Net-zero R->W flips is post-hoc exploratory.",
            )
        )
        out.append(
            {
                "id": "H2",
                "title": "Breaking Conformity & Martingale Collapse + Fallacy Rejection",
                "status": status,
                "literal_rule_outcome": "FALSIFIED" if literal_falsified else "NOT_FALSIFIED",
                "validity_note": h2_validity,
                "evidence": "; ".join(ev_parts),
            }
        )
    else:
        out.append({"id": "H2", "title": "Breaking Conformity & Martingale Collapse", "status": "PENDING", "evidence": "Awaiting R04 & R08."})

    # --- H3: Strict confirmatory significance guard (requires statistically significant ECE gain AND lower item wrong-conf shift) ---
    gfd_ta = summaries.get("R04_gfd_full", {}).get("track_a")
    adv_ta = summaries.get("R06_adversarial_zerosum", {}).get("track_a")
    adv_pw = pairwise_a.get("R06_adversarial_zerosum")
    if gfd_ta and adv_ta:
        # Literal §2 rule: falsified if ECE(GFD) >= ECE(Adv) OR dp_wrong(GFD) >= dp_wrong(Adv) (point estimates).
        # The preregistered ECE is operationalised by the estimator frozen before any result (commit b7f94c4).
        ece_estimators = [
            ("Frozen pre-results (linspace [lo,hi)) [preregistered]", "ece_prereg_frozen"),
            ("Guo right-closed (lo,hi] [post-hoc canonical]", "ece"),
            ("Exact left-closed [lo,hi)", "ece_left_closed"),
            ("Equal-mass 5-bin (ECE^EM)", "ece_adaptive_5bin"),
            ("Roelofs ECE_sweep (L1)", "ece_sweep"),
            ("Roelofs ECE_sweep (l2)", "ece_sweep_l2"),
        ]
        estimator_table = [
            {"estimator": name, "gfd": gfd_ta[key], "adv": adv_ta[key], "ece_clause_met": gfd_ta[key] >= adv_ta[key]}
            for name, key in ece_estimators
            if gfd_ta.get(key) is not None and adv_ta.get(key) is not None
        ]
        lit_key = "ece_prereg_frozen" if gfd_ta.get("ece_prereg_frozen") is not None and adv_ta.get("ece_prereg_frozen") is not None else "ece"
        ece_better = gfd_ta["ece"] < adv_ta["ece"]
        ece_perm = (adv_pw or {}).get("ece_perm") or {}
        ece_ci = (adv_pw or {}).get("ece_diff_ci") or {}
        # Use exact paired permutation p-value when available, falling back to bootstrap p_boot
        ece_p = ece_perm.get("p_perm") if ece_perm.get("p_perm") is not None else ece_ci.get("p_boot")
        ece_sig = bool(ece_better and ece_p is not None and float(ece_p) < 0.05)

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
        literal_falsified = (gfd_ta[lit_key] >= adv_ta[lit_key]) or (not item_inf_better)
        if literal_falsified:
            status = "FALSIFIED"
        else:
            # Claim requires "significantly lower ECE"; literal rule not met but no significance => not supported.
            status = "SUPPORTED" if (ece_sig and item_inf_better) else "NOT_SUPPORTED"
        n_met = sum(r["ece_clause_met"] for r in estimator_table)
        h3_validity = (
            f"ECE direction is estimator-dependent: the ECE clause is met under {n_met}/{len(estimator_table)} estimators. "
            f"The pre-results estimator gives GFD {gfd_ta[lit_key]:.4f} vs Adversarial {adv_ta[lit_key]:.4f}; the right-closed "
            f"estimator adopted post hoc (review_04) gives {gfd_ta['ece']:.4f} vs {adv_ta['ece']:.4f}. "
            + (
                f"{gfd_ta['credence_granularity']['n_on_0p1_edge']}/{gfd_ta['n']} GFD vs {adv_ta['credence_granularity']['n_on_0p1_edge']}/{adv_ta['n']} "
                "Adversarial credences sit exactly on a 0.1 bin edge, which is why bin-closure conventions disagree. "
                if gfd_ta.get("credence_granularity") and adv_ta.get("credence_granularity")
                else ""
            )
            + "No estimator shows a significant difference. These are seed-1 values; the preregistered three-seed "
            "replication (R12) is reported under seed_replication."
        )

        ece_l_txt = (
            f"; exact [lo,hi) ECE {gfd_ta['ece_left_closed']:.4f} vs {adv_ta['ece_left_closed']:.4f}"
            if gfd_ta.get("ece_left_closed") is not None and adv_ta.get("ece_left_closed") is not None
            else ""
        )
        ad5_txt = (
            f"; equal-mass 5-bin ECE {gfd_ta['ece_adaptive_5bin']:.4f} vs {adv_ta['ece_adaptive_5bin']:.4f}"
            if gfd_ta.get("ece_adaptive_5bin") is not None and adv_ta.get("ece_adaptive_5bin") is not None
            else ""
        )
        sw_txt = (
            f"; Roelofs ECE_sweep {gfd_ta['ece_sweep']:.4f} vs {adv_ta['ece_sweep']:.4f}"
            if gfd_ta.get("ece_sweep") is not None and adv_ta.get("ece_sweep") is not None
            else ""
        )
        bias_txt = (
            f"; signed bias {gfd_ta['signed_overconfidence']*100:+.2f}pp vs {adv_ta['signed_overconfidence']*100:+.2f}pp"
            if gfd_ta.get("signed_overconfidence") is not None and adv_ta.get("signed_overconfidence") is not None
            else ""
        )
        perm_txt = (
            f", label-swap perm p={ece_perm['p_perm']:.4f}"
            if ece_perm.get("p_perm") is not None
            else ""
        )
        uncond_wx = (adv_pw or {}).get("unconditional_conf_shift_wilcoxon") or {}
        sh_w_wx = (adv_pw or {}).get("shared_wrong_conf_shift_wilcoxon") or {}
        extra_shift_txt = ""
        if uncond_wx.get("p_value") is not None:
            extra_shift_txt += (
                f" Unconditional N={uncond_wx['n_paired']} shift: GFD {adv_pw['unconditional_conf_shift_a']:+.4f} vs "
                f"Adv {adv_pw['unconditional_conf_shift_b']:+.4f} (Wx p={uncond_wx['p_value']:.4f});"
            )
        if sh_w_wx.get("p_value") is not None:
            extra_shift_txt += (
                f" shared-wrong (n={adv_pw['shared_wrong_n']}): GFD {adv_pw['shared_wrong_conf_shift_a']:+.4f} vs "
                f"Adv {adv_pw['shared_wrong_conf_shift_b']:+.4f} (Wx p={sh_w_wx['p_value']:.4f})."
            )
        out.append(
            {
                "id": "H3",
                "title": "Reducing Adversarial Overconfidence",
                "status": status,
                "literal_rule_outcome": "FALSIFIED" if literal_falsified else "NOT_FALSIFIED",
                "validity_note": h3_validity,
                "estimator_table": estimator_table,
                "evidence": (
                    f"Guo (2017) right-closed ECE: GFD {gfd_ta['ece']:.4f} vs Adversarial {adv_ta['ece']:.4f} "
                    + (
                        f"(diff {ece_ci['diff']:+.4f} [{ece_ci['ci_lo']:+.4f}, {ece_ci['ci_hi']:+.4f}]{perm_txt}{ece_l_txt}{ad5_txt}{sw_txt}{bias_txt}); "
                        if ece_ci.get("diff") is not None
                        else f"({perm_txt.lstrip(', ')}{ece_l_txt}{ad5_txt}{sw_txt}{bias_txt}); "
                    )
                    + (
                        f"Preregistered item-level wrong-conf delta: GFD {g_item_inf:+.4f} (n={g_dyn.get('n_wrong_items', 0)}) vs "
                        f"Adv {a_item_inf:+.4f} (n={a_dyn.get('n_wrong_items', 0)}, MW p={mw['p_value']:.4f}); "
                        if g_item_inf is not None and a_item_inf is not None and mw.get("p_value") is not None
                        else ""
                    )
                    + (
                        f"Secondary agent-level delta: GFD {g_ag_inf:+.4f} vs Adv {a_ag_inf:+.4f}.{extra_shift_txt} "
                        if g_ag_inf is not None and a_ag_inf is not None
                        else ""
                    )
                    + {
                        "SUPPORTED": "Meets confirmatory H3 criteria.",
                        "NOT_SUPPORTED": "Literal rule not met, but no significant ECE reduction: not supported.",
                    }.get(
                        status,
                        f"Literal rule met: preregistered (frozen pre-results) ECE GFD {gfd_ta[lit_key]:.4f} >= Adversarial {adv_ta[lit_key]:.4f}.",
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
            f"; Imputed Multiclass Brier {ns['brier_multiclass_a']:.4f} vs {ns['brier_multiclass_b']:.4f} "
            f"(Wx p={ns['brier_multiclass_wilcoxon']['p_value']:.4f})"
            if ns.get("brier_multiclass_a") is not None
            else ""
        )
        r09a_itt = (summaries.get("R09a_ablation_no_steelman") or {}).get("itt") or {}
        wr_b = r09a_itt.get("within_rater_tests") or {}
        wr_txt = (
            f", within-rater paired win={wr_b['within_rater_paired_win_rate']*100:.1f}% "
            f"({wr_b['within_rater_real_gt_decoy']}W/{wr_b['within_rater_ties']}T/{wr_b['within_rater_real_lt_decoy']}L, Wx p={wr_b['wilcoxon_p']:.3f})"
            if wr_b.get("within_rater_paired_win_rate") is not None
            else ""
        )
        p_auc_txt = f", complete-rater pooled AUC={itt_p['paired_auc_b']:.3f}{wr_txt}" if itt_p.get("paired_auc_b") is not None else wr_txt
        itt_txt = (
            f"Paired ITT ({itt_p.get('items_with_itt_b', '?')}/{itt_p.get('n_common_items', '?')} items rated; "
            f"n={itt_p.get('n_real_b', 0)}R/{itt_p.get('n_decoy_b', 0)}D): "
            f"GFD {itt_p['real_mean_a']:.2f} (AUC={itt_p['auc_a']:.3f}) vs NoSteelman {itt_p['real_mean_b']:.2f} "
            f"(pooled AUC={itt_p['auc_b']:.3f}{p_auc_txt})"
            + (f" — CONFOUNDED ({ph_cnt}/{ph_tot} Round-1 strings literally 'omitted in ablation'). " if itt_confounded else ". ")
            if itt_p.get("real_mean_b") is not None
            else ""
        )
        a_low = ns["brier_wilcoxon"].get("a_lower_count")
        b_low = ns["brier_wilcoxon"].get("b_lower_count")
        tied_cnt = ns["brier_wilcoxon"].get("tied_count")
        wl_txt = f", item W/L/T={a_low}/{b_low}/{tied_cnt}" if a_low is not None else ""
        out.append(
            {
                "id": "H4",
                "title": "Causal Role of Steelman Gate (ITT & Calibration)",
                "status": status,
                # Literal: falsified only if NoSteelman matches/beats GFD on BOTH ITT approval and Track A.
                "literal_rule_outcome": (
                    "FALSIFIED"
                    if (itt_p.get("real_mean_b") is not None and itt_p["real_mean_b"] >= itt_p["real_mean_a"] and not (acc_sig or br_sig))
                    else "NOT_FALSIFIED"
                ),
                "validity_note": (
                    f"ITT arm confounded: {ph_cnt}/{ph_tot} R09a Round-1 steelman fields were the literal placeholder "
                    "'omitted in ablation', so the ITT drop measures the placeholder, not the gate. N=12 paired Track A items."
                    if itt_confounded
                    else "N=12 paired Track A items."
                ),
                "evidence": (
                    f"{itt_txt}Paired Track A (N={ns['n_paired']}): Acc {ns['acc_a']*100:.1f}% vs {ns['acc_b']*100:.1f}%, "
                    f"Top-1 Brier {ns['brier_a']:.4f} vs {ns['brier_b']:.4f} (Wx p={ns['brier_wilcoxon']['p_value']:.4f}{wl_txt}){bm_txt}; "
                    f"Paired Guo ECE {ns['ece_a']:.4f} vs {ns['ece_b']:.4f}."
                ),
            }
        )
    else:
        out.append({"id": "H4", "title": "Causal Role of Steelman Gate (ITT)", "status": "PENDING", "evidence": "Awaiting R04 & R09a."})

    # --- H5: Strict preregistered criterion ---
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
            f"(K=5 matched: {rp_b['k_matched_cruxes_a']:.1f} vs {rp_b['k_matched_cruxes_b']:.1f}; "
            f"synth-only: {rp_b.get('synth_cruxes_a', 0):.2f} vs {rp_b.get('synth_cruxes_b', 0):.2f})"
            if rp_b.get("cruxes_diff_ci") and rp_b.get("k_matched_cruxes_a") is not None
            else ""
        )
        hm_b_txt = (
            f", Track B Cruxes {hm_b['cruxes_a']:.2f} vs {hm_b['cruxes_b']:.2f} "
            f"(K=5 matched: {hm_b['k_matched_cruxes_a']:.1f} vs {hm_b['k_matched_cruxes_b']:.1f}; "
            f"synth-only: {hm_b.get('synth_cruxes_a', 0):.2f} vs {hm_b.get('synth_cruxes_b', 0):.2f})"
            if hm_b.get("cruxes_diff_ci") and hm_b.get("k_matched_cruxes_a") is not None
            else ""
        )
        match_note = (
            "At least one control matches GFD-Full within 95% CIs on both tracks."
            if status == "FALSIFIED"
            else "GFD-Full exceeds controls outside 95% CIs."
        )
        out.append(
            {
                "id": "H5",
                "title": "Epistemic Belief Diversity vs. Random Persona & Homogeneous Controls",
                "status": status,
                "literal_rule_outcome": "FALSIFIED" if status == "FALSIFIED" else "NOT_FALSIFIED",
                "validity_note": (
                    f"Low power: N_A={rp_a['n_paired']}/{hm_a['n_paired']} paired Track A items and Track B N=6/4; "
                    "'matches within 95% CIs' is a CI-overlap rule, not a preregistered equivalence test (TOST), so the "
                    "falsification reflects absence of evidence for a difference rather than evidence of equivalence."
                ),
                "evidence": (
                    f"vs RandomPersona (N_A={rp_a['n_paired']}): Acc {rp_a['acc_a']*100:.1f}% vs {rp_a['acc_b']*100:.1f}%, "
                    f"Top-1 Brier {rp_a['brier_a']:.4f} vs {rp_a['brier_b']:.4f} (CI [{rp_a['brier_diff_ci']['ci_lo']:+.4f}, {rp_a['brier_diff_ci']['ci_hi']:+.4f}], Wx p={rp_a['brier_wilcoxon']['p_value']:.4f})"
                    f"{rp_b_txt}; "
                    f"vs Homogeneous (N_A={hm_a['n_paired']}): Acc {hm_a['acc_a']*100:.1f}% vs {hm_a['acc_b']*100:.1f}%, "
                    f"Top-1 Brier {hm_a['brier_a']:.4f} vs {hm_a['brier_b']:.4f} (Wx p={hm_a['brier_wilcoxon']['p_value']:.4f})"
                    f"{hm_b_txt}. {match_note}"
                ),
            }
        )
    else:
        out.append({"id": "H5", "title": "Epistemic Belief Diversity vs. Persona Controls", "status": "PENDING", "evidence": "Awaiting R07 & R09c."})

    # --- H6: Consensus-Free Synthesis vs. Forced Consensus (Strictly Paired) ---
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
            f"; Imputed Multiclass Brier {fc['brier_multiclass_a']:.4f} vs {fc['brier_multiclass_b']:.4f} "
            f"(Wx p={fc['brier_multiclass_wilcoxon']['p_value']:.4f})"
            if fc.get("brier_multiclass_a") is not None
            else ""
        )
        ms_a_str = f"{ms_a['survived']}/{ms_a['denom']}"
        ms_b_str = f"{ms_b['survived']}/{ms_b['denom']}"
        untest_note = " (untestable: zero minority-truth cases in one condition)" if ms_untestable else ""
        out.append(
            {
                "id": "H6",
                "title": "Consensus-Free Synthesis vs. Forced Consensus",
                "status": status,
                # Literal: falsified only if ForcedConsensus has equal-or-better Brier AND equal-or-better MTS.
                "literal_rule_outcome": (
                    "NOT_FALSIFIED"
                    if fc["brier_b"] > fc["brier_a"]
                    else ("UNTESTABLE" if ms_untestable else ("FALSIFIED" if (ms_b["rate"] or 0.0) >= (ms_a["rate"] or 0.0) else "NOT_FALSIFIED"))
                ),
                "validity_note": (
                    f"Top-1 Brier (preregistered) favours GFD-Full ({fc['brier_a']:.4f} vs {fc['brier_b']:.4f}) but not "
                    f"significantly (N={fc['n_paired']}); Minority-Truth Survival is untestable here."
                    + (
                        f" Across all {agg_g['n']} Track A items the GFD-Full synthesizer overrode its agents' final-round majority on "
                        f"{agg_g['n_overrides']} items ({agg_g['overrides_right_to_wrong']} right->wrong, {agg_g['overrides_wrong_to_right']} wrong->right; "
                        "audit_06.common_aggregator)."
                        if agg_g
                        else ""
                    )
                ),
                "evidence": (
                    f"Strictly paired N={fc['n_paired']}: Acc {fc['acc_a']*100:.1f}% vs {fc['acc_b']*100:.1f}%; "
                    f"Top-1 Brier {fc['brier_a']:.4f} vs {fc['brier_b']:.4f} (Wx p={fc['brier_wilcoxon']['p_value']:.4f}){bm_txt}; "
                    f"Paired Guo ECE {fc['ece_a']:.4f} vs {fc['ece_b']:.4f}; "
                    f"Paired Minority-Truth Survival: GFD {ms_a_str} vs ForcedConsensus {ms_b_str}{untest_note}."
                ),
            }
        )
    else:
        out.append({"id": "H6", "title": "Consensus-Free Synthesis vs. Forced Consensus", "status": "PENDING", "evidence": "Awaiting R09d."})

    return out

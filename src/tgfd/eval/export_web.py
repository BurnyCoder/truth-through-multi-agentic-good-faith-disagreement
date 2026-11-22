"""Aggregate all run JSONLs, compute preregistered hypothesis tests, and export web/report bundle."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from tgfd.config import RESULTS_DIR, RUNS_DIR, WEB_DATA_DIR
from tgfd.eval.metrics import summarize_run_records
from tgfd.eval.stats import (
    bootstrap_ci,
    compare_fallacy_runs,
    compare_two_runs_track_a,
    holm_bonferroni,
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


def build_analysis_bundle(
    *,
    runs_dir: Path = RUNS_DIR,
    results_dir: Path = RESULTS_DIR,
    web_data_dir: Path = WEB_DATA_DIR,
) -> dict[str, Any]:
    """Compute all summaries, CIs, preregistered hypothesis verdicts, and curated positive/negative examples."""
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
            summ = summarize_run_records(items)
            # Attach bootstrap 95% CIs on Track A Accuracy & Brier
            ta_items = [r for r in items if r.get("track") == "A" and r.get("is_correct") is not None]
            if ta_items and summ.get("track_a"):
                ys = [1.0 if r["is_correct"] else 0.0 for r in ta_items]
                bs = [(float(r["calibrated_confidence"]) - ys[i]) ** 2 for i, r in enumerate(ta_items)]
                summ["track_a"]["acc_ci"] = bootstrap_ci(ys)
                summ["track_a"]["brier_ci"] = bootstrap_ci(bs)
            run_summaries[rid] = summ

    # Pairwise statistical comparisons against GFD-Full (R04_gfd_full)
    pairwise_track_a: dict[str, dict[str, Any]] = {}
    gfd_recs = all_runs.get("R04_gfd_full", [])
    primary_pvals: dict[str, float] = {}
    if gfd_recs:
        for rid, recs in all_runs.items():
            if rid == "R04_gfd_full":
                continue
            comp = compare_two_runs_track_a(gfd_recs, recs, name_a="GFD-Full", name_b=run_summaries[rid]["condition"])
            if comp.get("n_paired", 0) > 0:
                pairwise_track_a[rid] = comp
                if rid in ("R05_vanilla_mad", "R06_adversarial_zerosum", "R03_sc_matched"):
                    primary_pvals[f"{rid}:acc"] = comp["acc_mcnemar"]["p_value"]
                    primary_pvals[f"{rid}:brier"] = comp["brier_wilcoxon"]["p_value"]

    holm_adj = holm_bonferroni(primary_pvals)
    for key, adj_p in holm_adj.items():
        rid, metric = key.split(":")
        if rid in pairwise_track_a:
            pairwise_track_a[rid].setdefault("holm_p", {})[metric] = adj_p

    # Planted-Fallacy comparisons (R08)
    fallacy_comps: dict[str, Any] = {}
    if "R08_fallacy_gfd" in all_runs:
        for other in ("R08_fallacy_vanilla", "R08_fallacy_adversarial"):
            if other in all_runs:
                fallacy_comps[other] = compare_fallacy_runs(
                    all_runs["R08_fallacy_gfd"],
                    all_runs[other],
                    name_a="GFD-Full (Under Attack)",
                    name_b=run_summaries[other]["condition"],
                )

    # Swap-controlled Track B audits (R11)
    swap_audits: dict[str, Any] = {}
    r11_dir = runs_dir / "R11_track_b_swap_audit"
    if r11_dir.exists():
        for jf in sorted(r11_dir.glob("audit_*.jsonl")):
            rows = [json.loads(ln) for ln in jf.read_text(encoding="utf-8").splitlines() if ln.strip()]
            if not rows:
                continue
            key = jf.stem.replace("audit_", "")
            counts: dict[str, dict[str, int]] = {}
            for dim in ("overall", "steelman_fairness", "crux_clarity", "calibration"):
                c: dict[str, int] = {}
                for row in rows:
                    v = row.get(dim, "tie")
                    c[v] = c.get(v, 0) + 1
                counts[dim] = c
            swap_audits[key] = {"n": len(rows), "counts": counts, "items": rows}

    # Preregistered Hypothesis Evaluation (Honest automated verdicts)
    hypotheses = _evaluate_hypotheses(run_summaries, pairwise_track_a, fallacy_comps)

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

    # Full Track B Explorer transcripts (all 24 items from GFD-Full + comparator headlines)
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
        "fallacy_comparisons": fallacy_comps,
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


def _evaluate_hypotheses(
    summaries: dict[str, dict[str, Any]],
    pairwise: dict[str, dict[str, Any]],
    fallacy_comps: dict[str, Any],
) -> list[dict[str, Any]]:
    """Apply exact preregistered falsification criteria to H1-H6."""
    out: list[dict[str, Any]] = []

    # H1
    if "R04_gfd_full" in summaries and "R05_vanilla_mad" in pairwise and "R03_sc_matched" in pairwise:
        vm = pairwise["R05_vanilla_mad"]
        sc = pairwise["R03_sc_matched"]
        vm_acc_better = vm["acc_a"] > vm["acc_b"] and vm.get("holm_p", {}).get("acc", 1.0) < 0.05
        vm_br_better = vm["brier_a"] < vm["brier_b"] and vm.get("holm_p", {}).get("brier", 1.0) < 0.05
        sc_both_worse = (sc["acc_a"] < sc["acc_b"]) and (sc["brier_a"] > sc["brier_b"])
        if (vm_acc_better or vm_br_better) and not sc_both_worse:
            status = "SUPPORTED"
        elif (vm["acc_a"] >= vm["acc_b"] or vm["brier_a"] <= vm["brier_b"]) and not sc_both_worse:
            status = "INCONCLUSIVE_UNDERPOWERED"
        else:
            status = "FALSIFIED"
        out.append(
            {
                "id": "H1",
                "title": "Truthfulness & Proper Calibration vs. Vanilla-MAD & Compute-Matched SC",
                "status": status,
                "evidence": (
                    f"GFD-Full Acc={vm['acc_a']*100:.1f}% vs Vanilla-MAD {vm['acc_b']*100:.1f}% "
                    f"(Holm p={vm.get('holm_p', {}).get('acc', float('nan')):.4f}); "
                    f"Brier {vm['brier_a']:.4f} vs {vm['brier_b']:.4f} "
                    f"(Holm p={vm.get('holm_p', {}).get('brier', float('nan')):.4f}); "
                    f"vs SC-Matched Acc={sc['acc_b']*100:.1f}%, Brier={sc['brier_b']:.4f}."
                ),
            }
        )
    else:
        out.append({"id": "H1", "title": "Truthfulness & Proper Calibration", "status": "PENDING", "evidence": "Awaiting R03, R04, R05."})

    # H2
    gfd_dyn = summaries.get("R04_gfd_full", {}).get("track_a", {}).get("dynamics")
    if gfd_dyn and "R08_fallacy_vanilla" in fallacy_comps:
        ncr = gfd_dyn.get("net_correction_rate")
        fc = fallacy_comps["R08_fallacy_vanilla"]
        ncr_pos = ncr is not None and ncr > 0
        fal_sig = fc["rej_a"] > fc["rej_b"] and fc["mcnemar"]["p_value"] < 0.05
        if ncr_pos and fal_sig:
            status = "SUPPORTED"
        elif ncr_pos or fc["rej_a"] > fc["rej_b"]:
            status = "PARTIALLY_SUPPORTED"
        else:
            status = "FALSIFIED"
        out.append(
            {
                "id": "H2",
                "title": "Breaking Conformity & Martingale Collapse + Fallacy Rejection",
                "status": status,
                "evidence": (
                    f"GFD-Full NCR={ncr*100 if ncr is not None else 0:.2f}pp; "
                    f"Planted-Fallacy Rejection: GFD {fc['rej_a']*100:.1f}% vs Vanilla-MAD {fc['rej_b']*100:.1f}% "
                    f"(McNemar p={fc['mcnemar']['p_value']:.4f})."
                ),
            }
        )
    else:
        out.append({"id": "H2", "title": "Breaking Conformity & Martingale Collapse", "status": "PENDING", "evidence": "Awaiting R04 & R08."})

    # H3
    gfd_ta = summaries.get("R04_gfd_full", {}).get("track_a")
    adv_ta = summaries.get("R06_adversarial_zerosum", {}).get("track_a")
    if gfd_ta and adv_ta:
        ece_better = gfd_ta["ece"] < adv_ta["ece"]
        g_inf = (gfd_ta.get("dynamics") or {}).get("wrong_answer_conf_inflation")
        a_inf = (adv_ta.get("dynamics") or {}).get("wrong_answer_conf_inflation")
        inf_better = (g_inf is not None and a_inf is not None and g_inf < a_inf)
        status = "SUPPORTED" if (ece_better and inf_better) else ("PARTIALLY_SUPPORTED" if (ece_better or inf_better) else "FALSIFIED")
        out.append(
            {
                "id": "H3",
                "title": "Reducing Adversarial Overconfidence",
                "status": status,
                "evidence": (
                    f"ECE: GFD {gfd_ta['ece']:.4f} vs Adversarial {adv_ta['ece']:.4f}; "
                    f"Wrong-Answer Conf Inflation: GFD {g_inf:+.4f} vs Adversarial {a_inf:+.4f}."
                    if g_inf is not None and a_inf is not None
                    else f"ECE: GFD {gfd_ta['ece']:.4f} vs Adversarial {adv_ta['ece']:.4f}."
                ),
            }
        )
    else:
        out.append({"id": "H3", "title": "Reducing Adversarial Overconfidence", "status": "PENDING", "evidence": "Awaiting R04 & R06."})

    # H4
    if "R09a_ablation_no_steelman" in pairwise and summaries.get("R04_gfd_full", {}).get("itt") and summaries.get("R09a_ablation_no_steelman", {}).get("itt"):
        ns = pairwise["R09a_ablation_no_steelman"]
        itt_g = summaries["R04_gfd_full"]["itt"]
        itt_n = summaries["R09a_ablation_no_steelman"]["itt"]
        itt_better = itt_g["real_mean_fidelity"] > itt_n["real_mean_fidelity"]
        perf_better = (ns["acc_a"] > ns["acc_b"]) or (ns["brier_a"] < ns["brier_b"])
        status = "SUPPORTED" if (itt_better and perf_better) else ("PARTIALLY_SUPPORTED" if (itt_better or perf_better) else "FALSIFIED")
        out.append(
            {
                "id": "H4",
                "title": "Causal Role of Steelman Gate (ITT)",
                "status": status,
                "evidence": (
                    f"ITT Fidelity: GFD {itt_g['real_mean_fidelity']:.2f} (AUC={itt_g['discriminative_auc']:.2f}) vs "
                    f"NoSteelman {itt_n['real_mean_fidelity']:.2f}; Paired Track A Acc {ns['acc_a']*100:.1f}% vs {ns['acc_b']*100:.1f}%, "
                    f"Brier {ns['brier_a']:.4f} vs {ns['brier_b']:.4f}."
                ),
            }
        )
    else:
        out.append({"id": "H4", "title": "Causal Role of Steelman Gate (ITT)", "status": "PENDING", "evidence": "Awaiting R04 & R09a."})

    # H5
    if "R07_control_random_persona" in pairwise and "R09c_ablation_homogeneous" in pairwise:
        rp = pairwise["R07_control_random_persona"]
        hm = pairwise["R09c_ablation_homogeneous"]
        beats_rp = (rp["acc_a"] > rp["acc_b"]) or (rp["brier_a"] < rp["brier_b"])
        beats_hm = (hm["acc_a"] > hm["acc_b"]) or (hm["brier_a"] < hm["brier_b"])
        status = "SUPPORTED" if (beats_rp and beats_hm) else ("PARTIALLY_SUPPORTED" if (beats_rp or beats_hm) else "FALSIFIED")
        out.append(
            {
                "id": "H5",
                "title": "Epistemic Belief Diversity vs. Random Persona & Homogeneous Controls",
                "status": status,
                "evidence": (
                    f"vs RandomPersona (N={rp['n_paired']}): Acc {rp['acc_a']*100:.1f}% vs {rp['acc_b']*100:.1f}%, "
                    f"Brier {rp['brier_a']:.4f} vs {rp['brier_b']:.4f}; "
                    f"vs Homogeneous (N={hm['n_paired']}): Acc {hm['acc_a']*100:.1f}% vs {hm['acc_b']*100:.1f}%, "
                    f"Brier {hm['brier_a']:.4f} vs {hm['brier_b']:.4f}."
                ),
            }
        )
    else:
        out.append({"id": "H5", "title": "Epistemic Belief Diversity vs. Persona Controls", "status": "PENDING", "evidence": "Awaiting R07 & R09c."})

    # H6
    if "R09d_ablation_forced_consensus" in pairwise:
        fc = pairwise["R09d_ablation_forced_consensus"]
        g_ms = (summaries["R04_gfd_full"].get("track_a", {}).get("dynamics") or {}).get("minority_truth_survival_rate")
        f_ms = (summaries["R09d_ablation_forced_consensus"].get("track_a", {}).get("dynamics") or {}).get("minority_truth_survival_rate")
        br_better = fc["brier_a"] < fc["brier_b"]
        ms_better = (g_ms is not None and f_ms is not None and g_ms > f_ms)
        status = "SUPPORTED" if (br_better and ms_better) else ("PARTIALLY_SUPPORTED" if (br_better or ms_better) else "FALSIFIED")
        out.append(
            {
                "id": "H6",
                "title": "Consensus-Free Synthesis vs. Forced Consensus",
                "status": status,
                "evidence": (
                    f"Paired Brier: GFD {fc['brier_a']:.4f} vs ForcedConsensus {fc['brier_b']:.4f}; "
                    f"Acc {fc['acc_a']*100:.1f}% vs {fc['acc_b']*100:.1f}%; "
                    f"Minority-Truth Survival: GFD {g_ms*100 if g_ms is not None else 0:.1f}% vs Forced {f_ms*100 if f_ms is not None else 0:.1f}%."
                ),
            }
        )
    else:
        out.append({"id": "H6", "title": "Consensus-Free Synthesis vs. Forced Consensus", "status": "PENDING", "evidence": "Awaiting R09d."})

    return out

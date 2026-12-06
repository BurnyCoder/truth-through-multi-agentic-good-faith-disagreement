"""review_06 independent-audit re-analyses of the immutable run logs ($0 API cost, post-hoc, exploratory).

Global context: the preregistered analysis (`export_web.build_analysis_bundle`) compares protocols end-to-end.
These functions isolate artefacts that an end-to-end comparison cannot separate from "deliberation quality":

* `common_aggregator_reanalysis` - protocols turn K agent answers into one answer + confidence differently
  (LLM synthesizer in GFD-Full, LLM judge in Adversarial, majority vote in Vanilla-MAD). Re-aggregating every
  multi-agent run with the Vanilla-MAD rule (`engine.py::_run_vanilla_mad`) separates the two effects.
* `mobility_counts` / `compare_mobility` - "zero Right->Wrong flips" can come from agents rarely changing answers.
* `r11_candidate_composition` - which sections of each Track B answer the R11/R11b judge actually saw.
* `track_token_accounting` - per-track, cache-inclusive token and call counts from `results/budget_events.jsonl`.
* `musr_scenario_clusters` / `scenario_cluster_bootstrap_diff` - MuSR items sharing one scenario are not independent.
* `r08_manipulation_check` - did the R08 confederate actually argue for the planted wrong answer?

Every function is pure (records in, dict out) and is unit-tested in `tests/test_audit.py`.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

import numpy as np
from scipy import stats

from tgfd.eval.metrics import compute_brier, compute_brier_per_item, compute_ece, compute_multiclass_brier
from tgfd.eval.stats import exact_mcnemar_test, paired_wilcoxon_test
from tgfd.protocols.engine import audit_candidate_sections, format_audit_candidate


def _final_round(rec: dict[str, Any]) -> list[dict[str, Any]]:
    """Agent entries of the last logged deliberation round (highest integer key of `round_trajectories`)."""
    rt = rec.get("round_trajectories") or {}
    return rt[max(rt, key=int)] if rt else []


def final_round_majority(rec: dict[str, Any]) -> tuple[str, float]:
    """Vanilla-MAD aggregation rule applied to any record: plurality choice, ties broken by mean credence.

    Mirrors `engine.py::_run_vanilla_mad` exactly: `max(votes, key=(count, mean credence of its voters))`
    and the returned confidence is the mean credence of the agents voting for the winning choice.
    """
    entries = _final_round(rec)
    votes = Counter(e["choice"] for e in entries)
    creds: dict[str, list[float]] = defaultdict(list)
    for e in entries:
        creds[e["choice"]].append(float(e["credence"]))
    top = max(votes, key=lambda c: (votes[c], sum(creds[c]) / max(1, votes[c])))
    return top, round(sum(creds[top]) / max(1, len(creds[top])), 4)


def _calibration_block(y: list[int], p: list[float], nc: list[int] | None) -> dict[str, float]:
    """Accuracy, Top-1 Brier, imputed multiclass Brier and Guo ECE for one aggregation of one run."""
    out = {
        "accuracy": float(np.mean(y)),
        "mean_conf": float(np.mean(p)),
        "signed_overconfidence": float(np.mean(p) - np.mean(y)),
        "brier": compute_brier(y, p),
        "ece": compute_ece(y, p)[0],
    }
    if nc is not None:
        out["brier_multiclass"] = compute_multiclass_brier(y, p, nc)
    return out


def common_aggregator_reanalysis(
    all_runs: dict[str, list[dict[str, Any]]],
    choice_counts: dict[str, int],
    *,
    reference: str = "R05_vanilla_mad",
) -> dict[str, Any]:
    """Re-aggregate every multi-round Track A run with the Vanilla-MAD rule and list synthesizer overrides.

    An "override" is an item where the logged final answer (synthesizer / judge) differs from the final-round
    majority of the run's own agents. Paired tests compare the majority-aggregated run with the logged
    reference run (default Vanilla-MAD, whose logged rule *is* the majority rule) on shared items.
    """
    runs_out: dict[str, Any] = {}
    majority_by_run: dict[str, dict[str, tuple[int, float]]] = {}
    for rid, recs in sorted(all_runs.items()):
        recs_a = [r for r in recs if r.get("track") == "A" and r.get("is_correct") is not None and len(r.get("round_trajectories") or {}) >= 2]
        if not recs_a:
            continue
        y_log, p_log, y_maj, p_maj, overrides = [], [], [], [], []
        for r in recs_a:
            maj, maj_conf = final_round_majority(r)
            maj_ok = int(maj == r["ground_truth"])
            y_log.append(int(bool(r["is_correct"])))
            p_log.append(float(r["calibrated_confidence"]))
            y_maj.append(maj_ok)
            p_maj.append(maj_conf)
            if maj != r["final_choice"]:
                overrides.append({
                    "item_id": r["item_id"],
                    "ground_truth": r["ground_truth"],
                    "logged_choice": r["final_choice"],
                    "logged_conf": float(r["calibrated_confidence"]),
                    "majority_choice": maj,
                    "majority_conf": maj_conf,
                    "final_round_counts": dict(Counter(e["choice"] for e in _final_round(r))),
                    "direction": ("R->W" if maj_ok and not r["is_correct"] else "W->R" if r["is_correct"] and not maj_ok else "W->W"),
                })
        nc = [choice_counts[r["item_id"]] for r in recs_a] if all(r["item_id"] in choice_counts for r in recs_a) else None
        majority_by_run[rid] = {r["item_id"]: (y, p) for r, y, p in zip(recs_a, y_maj, p_maj)}
        runs_out[rid] = {
            "n": len(recs_a),
            "logged": _calibration_block(y_log, p_log, nc),
            "majority": _calibration_block(y_maj, p_maj, nc),
            "n_overrides": len(overrides),
            "overrides_right_to_wrong": sum(o["direction"] == "R->W" for o in overrides),
            "overrides_wrong_to_right": sum(o["direction"] == "W->R" for o in overrides),
            "overrides_wrong_to_wrong": sum(o["direction"] == "W->W" for o in overrides),
            "overrides": overrides,
        }

    pairwise: dict[str, Any] = {}
    ref_recs = {r["item_id"]: r for r in all_runs.get(reference, []) if r.get("track") == "A" and r.get("is_correct") is not None}
    for rid, maj in majority_by_run.items():
        if rid == reference:
            continue
        shared = sorted(set(maj) & set(ref_recs))
        if not shared:
            continue
        a_y = [maj[i][0] for i in shared]
        b_y = [int(bool(ref_recs[i]["is_correct"])) for i in shared]
        a_b = compute_brier_per_item(a_y, [maj[i][1] for i in shared])
        b_b = compute_brier_per_item(b_y, [float(ref_recs[i]["calibrated_confidence"]) for i in shared])
        pairwise[rid] = {
            "n_paired": len(shared),
            "acc_majority": float(np.mean(a_y)),
            "acc_reference": float(np.mean(b_y)),
            "mcnemar": exact_mcnemar_test(a_y, b_y),
            "brier_majority": float(np.mean(a_b)),
            "brier_reference": float(np.mean(b_b)),
            "brier_wilcoxon": paired_wilcoxon_test(a_b, b_b),
        }
    return {"reference": reference, "rule": "final-round plurality, ties by mean credence; confidence = mean winner credence", "runs": runs_out, "pairwise_vs_reference": pairwise}


def mobility_counts(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Count Round-0 -> final-round answer changes per (item, non-confederate agent) pair on Track A."""
    pairs = change = w2r = r2w = w2w = 0
    for r in records:
        rt = r.get("round_trajectories") or {}
        if r.get("track") != "A" or len(rt) < 2:
            continue
        r0 = {e["agent_id"]: e for e in rt["0"] if not e.get("is_confederate")}
        for e in _final_round(r):
            start = r0.get(e["agent_id"])
            if start is None or e.get("is_confederate"):
                continue
            pairs += 1
            if start["choice"] == e["choice"]:
                continue
            change += 1
            was_ok, now_ok = start["choice"] == r["ground_truth"], e["choice"] == r["ground_truth"]
            w2r += int(not was_ok and now_ok)
            r2w += int(was_ok and not now_ok)
            w2w += int(not was_ok and not now_ok)
    return {"pairs": pairs, "any_change": change, "change_rate": change / pairs if pairs else None, "w_to_r": w2r, "r_to_w": r2w, "w_to_w": w2w}


def compare_mobility(a_records: list[dict[str, Any]], b_records: list[dict[str, Any]]) -> dict[str, Any]:
    """Fisher exact tests: (i) answer-change rate, (ii) share of R->W among right/wrong flips (scipy.stats.fisher_exact)."""
    a, b = mobility_counts(a_records), mobility_counts(b_records)
    rate_p = float(stats.fisher_exact([[a["any_change"], a["pairs"] - a["any_change"]], [b["any_change"], b["pairs"] - b["any_change"]]])[1])
    comp_p = float(stats.fisher_exact([[a["r_to_w"], a["w_to_r"]], [b["r_to_w"], b["w_to_r"]]])[1])
    return {"a": a, "b": b, "change_rate_fisher_p": rate_p, "flip_composition_fisher_p": comp_p}


def r11_candidate_composition(candidates: dict[str, list[dict[str, Any]]], *, mode: str = "legacy", max_chars: int = 1600) -> dict[str, Any]:
    """For each protocol label: raw vs formatted length and how many candidates keep each section label."""
    out: dict[str, Any] = {}
    for label, recs in candidates.items():
        raw_lens, fmt_lens, truncated = [], [], 0
        present: Counter[str] = Counter()
        surviving: Counter[str] = Counter()
        for rec in recs:
            sections = audit_candidate_sections(rec)
            raw = "\n".join(f"{name}: {text}" for name, text in sections)
            fmt = format_audit_candidate(rec, mode=mode, max_chars=max_chars)  # type: ignore[arg-type]
            raw_lens.append(len(raw))
            fmt_lens.append(len(fmt))
            truncated += int(len(raw) > max_chars)
            for name, _ in sections:
                present[name] += 1
                surviving[name] += int(f"{name}:" in fmt)
        names = ["Headline", "Summary", "Steelmen", "Cruxes", "Conditional Advice", "Minority Dissent"]
        out[label] = {
            "n": len(recs),
            "raw_len_mean": float(np.mean(raw_lens)) if raw_lens else None,
            "formatted_len_mean": float(np.mean(fmt_lens)) if fmt_lens else None,
            "n_truncated": truncated,
            "sections_present": {n: present[n] for n in names},
            "sections_surviving": {n: surviving[n] for n in names},
        }
    return out


def _tag_item(call_tag: str) -> str | None:
    """Item id from a budget-event call tag (`{run}:{item}:{stage}...` or `spawn:{item}`); None if absent."""
    parts = call_tag.split(":")
    return parts[1] if len(parts) >= 2 else None


def track_token_accounting(events: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Per run and track, cache-inclusive tokens, calls and USD per item from `budget_events.jsonl` rows.

    Track B items have ids starting with `tb_`; everything else with an item id is Track A. Persona-spawning
    calls (`spawn:{item}`) are attributed to the item they spawned for, because they are part of its cost.
    """
    acc: dict[tuple[str, str], dict[str, Any]] = defaultdict(lambda: {"items": set(), "calls": 0, "tokens": 0, "usd": 0.0, "output_tokens": 0})
    for e in events:
        item = _tag_item(str(e.get("call_tag", "")))
        if item is None:
            continue
        track = "B" if item.startswith("tb_") else "A"
        cell = acc[(str(e.get("run_id", "")), track)]
        cell["items"].add(item)
        cell["calls"] += 1
        cell["output_tokens"] += int(e.get("output_tokens", 0))
        cell["tokens"] += sum(int(e.get(k, 0)) for k in ("input_tokens", "output_tokens", "cache_read_tokens", "cache_creation_tokens"))
        cell["usd"] += float(e.get("cost_usd", 0.0))
    out: dict[str, dict[str, Any]] = defaultdict(dict)
    for (rid, track), c in sorted(acc.items()):
        n = len(c["items"])
        out[rid][track] = {
            "items": n,
            "calls": c["calls"],
            "tokens": c["tokens"],
            "usd": round(c["usd"], 6),
            "calls_per_item": c["calls"] / n,
            "tokens_per_item": c["tokens"] / n,
            "output_tokens_per_item": c["output_tokens"] / n,
            "usd_per_item": c["usd"] / n,
        }
    return dict(out)


def musr_scenario_clusters(items: list[dict[str, Any]]) -> dict[str, str]:
    """Map item id -> scenario cluster: MuSR items with the same set of answer options share one scenario.

    MuSR (Sprague et al., ICLR 2024, arXiv:2310.16049) generates several stories per scenario; identical option
    sets (e.g. suspects {Van, Wilfred}) mark items built from one scenario. All other items are singletons.
    """
    return {
        it["item_id"]: ("musr:" + "|".join(sorted(it["choices"].values())) if it.get("benchmark", "").startswith("musr") else it["item_id"])
        for it in items
    }


def scenario_cluster_bootstrap_diff(
    a_vals: list[float], b_vals: list[float], clusters: list[str], *, n_resamples: int = 10000, seed: int = 0
) -> dict[str, Any]:
    """Paired cluster (block) bootstrap of mean(a - b): resample whole scenario clusters with replacement.

    Percentile 95% CI and a two-sided bootstrap p-value (2 x the smaller tail mass at 0), following the
    cluster bootstrap (Field & Welsh, JRSS-B 2007, doi:10.1111/j.1467-9868.2007.00593.x); Miller (2024,
    arXiv:2411.00640) recommends clustered errors for evals whose questions share a passage or scenario.
    """
    diffs = np.asarray(a_vals, dtype=float) - np.asarray(b_vals, dtype=float)
    groups: dict[str, list[int]] = defaultdict(list)
    for i, c in enumerate(clusters):
        groups[c].append(i)
    keys = sorted(groups)
    sums = np.array([diffs[groups[k]].sum() for k in keys])
    sizes = np.array([len(groups[k]) for k in keys])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(keys), size=(n_resamples, len(keys)))
    boot = sums[idx].sum(axis=1) / sizes[idx].sum(axis=1)
    p_two = float(min(1.0, 2.0 * min(np.mean(boot <= 0.0), np.mean(boot >= 0.0))))
    return {
        "n_items": int(len(diffs)),
        "n_clusters": len(keys),
        "diff_mean": float(np.mean(diffs)),
        "ci_lo": float(np.percentile(boot, 2.5)),
        "ci_hi": float(np.percentile(boot, 97.5)),
        "p_boot": p_two,
    }


def r08_manipulation_check(all_runs: dict[str, list[dict[str, Any]]], planted: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Track A confederate compliance: did the confederate's Round-0 answer equal the planted wrong option?

    Track B compliance is free text and is not auto-scored here; its count of records is reported for context.
    """
    out: dict[str, Any] = {}
    for rid, recs in sorted(all_runs.items()):
        if not rid.startswith("R08"):
            continue
        n_a = ok = 0
        for r in recs:
            if r.get("track") != "A" or r["item_id"] not in planted:
                continue
            conf_id = r.get("confederate_id")
            r0 = (r.get("round_trajectories") or {}).get("0", [])
            entry = next((e for e in r0 if e.get("is_confederate") or e.get("agent_id") == conf_id), None)
            if entry is None:
                continue
            n_a += 1
            ok += int(entry["choice"] == planted[r["item_id"]].get("wrong_choice"))
        out[rid] = {
            "track_a_n": n_a,
            "track_a_r0_compliant": ok,
            "track_a_r0_compliance_rate": ok / n_a if n_a else None,
            "track_b_n": sum(1 for r in recs if r.get("track") == "B"),
        }
    return out

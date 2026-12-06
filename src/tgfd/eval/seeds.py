"""R12 seed-replication analysis (preregistration §11): pooled verdicts and seed-to-seed variability.

Global context: seed 1 = the logged R01-R06 runs in `results/runs/`; seeds 2-3 = `R12_s{k}_<name>` runs in
`results/runs_seeds/`, produced with byte-identical prompts, schemas and configs. The unit of analysis is the item
(45 frozen Track A items); seeds are replicates within an item. Paired tests therefore use per-item means over seeds,
and uncertainty comes from an item-cluster bootstrap that resamples whole items together with all their seeds
(cluster bootstrap: Field & Welsh, JRSS-B 2007, doi:10.1111/j.1467-9868.2007.00593.x; clustered errors for evals:
Miller 2024, arXiv:2411.00640). Every function is pure (records in, dict out) and unit-tested in tests/test_seeds.py.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable, Literal

import numpy as np
from scipy import stats

from tgfd.config import CORE_RUNS
from tgfd.eval.audit import final_round_majority, mobility_counts, scenario_cluster_bootstrap_diff
from tgfd.eval.metrics import compute_brier, compute_ece, ece_bin_index, summarize_run_records
from tgfd.eval.stats import exact_mcnemar_test, holm_bonferroni, paired_bootstrap_diff, paired_wilcoxon_test

GFD = "gfd_full"
COMPARATORS = ("vanilla_mad", "adversarial_zerosum", "sc_matched")  # §2 H1 comparators, same order as the Holm family
DEBATES = ("gfd_full", "vanilla_mad", "adversarial_zerosum")  # multi-round runs with a final-round agent majority
# (short key, summarize_run_records key) for the six ECE estimators of preregistration §10; "frozen" binds RH3.
ECE_ESTIMATORS = (
    ("frozen", "ece_prereg_frozen"),
    ("guo", "ece"),
    ("left_closed", "ece_left_closed"),
    ("em5", "ece_adaptive_5bin"),
    ("sweep_l1", "ece_sweep"),
    ("sweep_l2", "ece_sweep_l2"),
)
N_RESAMPLES = 10_000
BOOT_SEED = 20261122

Cell = dict[str, dict[str, Any]]  # item_id -> Track A record of one condition in one seed


def replicate_dir(prefix: str, name: str, seed: int, runs_dir: Path, seed_runs_dir: Path) -> Path:
    """Seed 1 is the original R0x run; seed k >= 2 is the R12 replicate written by `tgfd run --stage seeds`."""
    return runs_dir / f"{prefix}_{name}" if seed == 1 else seed_runs_dir / f"R12_s{seed}_{name}"


def load_replicates(runs_dir: Path, seed_runs_dir: Path, seeds: tuple[int, ...] = (1, 2, 3)) -> dict[str, dict[int, Cell]]:
    """name -> seed -> {item_id: record} for scored Track A records (parse failures, is_correct=None, are dropped)."""
    out: dict[str, dict[int, Cell]] = {}
    for prefix, name in CORE_RUNS:
        for k in seeds:
            f = replicate_dir(prefix, name, k, runs_dir, seed_runs_dir) / "items.jsonl"
            if not f.exists():
                continue
            recs = [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]
            cell = {r["item_id"]: r for r in recs if r.get("track") == "A" and r.get("is_correct") is not None}
            if cell:
                out.setdefault(name, {})[k] = cell
    return out


def _correct(r: dict[str, Any]) -> float:
    return float(bool(r["is_correct"]))


def _brier(r: dict[str, Any]) -> float:
    """Top-1 binary Brier of one record, (credence - correct)^2, as in metrics.compute_brier_per_item."""
    return (float(r["calibrated_confidence"]) - _correct(r)) ** 2


def item_seed_matrix(cell_by_seed: dict[int, Cell], ids: list[str], seeds: list[int], fn: Callable[[dict[str, Any]], float]) -> np.ndarray:
    """(n_items, n_seeds) matrix of fn(record); every (item, seed) must exist (complete-case design, §11.5)."""
    return np.array([[fn(cell_by_seed[k][i]) for k in seeds] for i in ids], dtype=float)


def wrong_shift(r: dict[str, Any]) -> float | None:
    """Item panel-mean credence shift (final round - Round 0, non-confederates) if the final answer is wrong.

    Same definition as the preregistered H3 Delta p_wrong in metrics.summarize_run_records; None otherwise.
    """
    traj = r.get("round_trajectories") or {}
    keys = sorted(traj, key=int)
    if "0" not in traj or len(keys) < 2 or r.get("final_choice") == r.get("ground_truth"):
        return None
    r0 = [e["credence"] for e in traj["0"] if not e.get("is_confederate")]
    rf = [e["credence"] for e in traj[keys[-1]] if not e.get("is_confederate")]
    return float(np.mean(rf) - np.mean(r0)) if r0 and rf else None


def _multinomial_weights(n_items: int, n_resamples: int, seed: int) -> np.ndarray:
    """Item-resampling counts: row r says how often each item is drawn in bootstrap replicate r."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n_items, size=(n_resamples, n_items))
    return np.stack([np.bincount(row, minlength=n_items) for row in idx]).astype(float)


def _percentile_ci(boot: np.ndarray, point: float) -> dict[str, float]:
    boot = boot[np.isfinite(boot)]
    p_two = float(min(1.0, 2.0 * min(np.mean(boot <= 0.0), np.mean(boot >= 0.0)))) if len(boot) else float("nan")
    return {"diff": float(point), "ci_lo": float(np.percentile(boot, 2.5)), "ci_hi": float(np.percentile(boot, 97.5)), "p_boot": p_two}


def item_cluster_ece_diff(
    y_a: np.ndarray,
    p_a: np.ndarray,
    y_b: np.ndarray,
    p_b: np.ndarray,
    *,
    binning: Literal["right_closed", "left_closed", "linspace_left_closed"],
    n_bins: int = 10,
    n_resamples: int = N_RESAMPLES,
    seed: int = BOOT_SEED,
) -> dict[str, float]:
    """Item-cluster bootstrap of pooled ECE(A) - ECE(B) over (n_items, n_seeds) outcome/credence matrices.

    ECE = sum_b |sum_{i in b}(y_i - p_i)| / n, so with every prediction's bin fixed (`ece_bin_index`, the same
    assignment as `compute_ece`) a resample that draws item j w_j times has ECE = sum_b |sum_j w_j D_jb| / sum_j w_j S,
    where D_jb sums (y - p) over item j's seeds in bin b. This is exact and vectorised.
    """
    def bin_sums(y: np.ndarray, p: np.ndarray) -> np.ndarray:
        bins = ece_bin_index(p.ravel(), n_bins, binning=binning).reshape(p.shape)
        d = np.zeros((p.shape[0], n_bins))
        np.add.at(d, (np.repeat(np.arange(p.shape[0]), p.shape[1]), bins.ravel()), (y - p).ravel())
        return d

    da, db = bin_sums(y_a, p_a), bin_sums(y_b, p_b)
    w = _multinomial_weights(y_a.shape[0], n_resamples, seed)
    boot = np.abs(w @ da).sum(axis=1) / (w.sum(axis=1) * y_a.shape[1]) - np.abs(w @ db).sum(axis=1) / (w.sum(axis=1) * y_b.shape[1])
    ece_a = compute_ece(y_a.ravel().astype(int).tolist(), p_a.ravel().tolist(), n_bins, binning=binning)[0]
    ece_b = compute_ece(y_b.ravel().astype(int).tolist(), p_b.ravel().tolist(), n_bins, binning=binning)[0]
    return {"ece_a": ece_a, "ece_b": ece_b, **_percentile_ci(boot, ece_a - ece_b)}


def item_cluster_ratio_diff(
    sums_a: np.ndarray, cnt_a: np.ndarray, sums_b: np.ndarray, cnt_b: np.ndarray, *, n_resamples: int = N_RESAMPLES, seed: int = BOOT_SEED
) -> dict[str, float]:
    """Item-cluster bootstrap of mean_A - mean_B where each item contributes a sum and a count (e.g. wrong runs only)."""
    w = _multinomial_weights(len(sums_a), n_resamples, seed)
    with np.errstate(invalid="ignore", divide="ignore"):
        boot = (w @ sums_a) / (w @ cnt_a) - (w @ sums_b) / (w @ cnt_b)
    point = float(sums_a.sum() / cnt_a.sum() - sums_b.sum() / cnt_b.sum())
    return {"mean_a": float(sums_a.sum() / cnt_a.sum()), "mean_b": float(sums_b.sum() / cnt_b.sum()), "n_a": int(cnt_a.sum()), "n_b": int(cnt_b.sum()), **_percentile_ci(boot, point)}


def paired_item_means_test(a: np.ndarray, b: np.ndarray, clusters: list[str] | None = None) -> dict[str, Any]:
    """RH1 test on per-item means over seeds: Wilcoxon (zero_method='wilcox') + item-cluster and scenario-cluster CIs."""
    ma, mb = a.mean(axis=1), b.mean(axis=1)
    out = {
        "mean_a": float(ma.mean()),
        "mean_b": float(mb.mean()),
        "wilcoxon": paired_wilcoxon_test(ma.tolist(), mb.tolist()),
        "item_ci": paired_bootstrap_diff(ma.tolist(), mb.tolist(), n_resamples=N_RESAMPLES, seed=BOOT_SEED),
    }
    if clusters is not None:
        out["scenario_ci"] = scenario_cluster_bootstrap_diff(ma.tolist(), mb.tolist(), clusters, n_resamples=N_RESAMPLES, seed=BOOT_SEED)
    return out


def _h1_literal(tests: dict[str, dict[str, Any]], p_key: Callable[[dict[str, Any]], float], ci_key: str) -> dict[str, Any]:
    """§2 H1 rule: falsified unless GFD beats Vanilla-MAD (Holm p<0.05) on accuracy or Brier, or if it is worse than
    SC-Matched on both metrics with CIs excluding a GFD gain (accuracy CI upper < 0 and Brier CI lower > 0)."""
    holm = holm_bonferroni({f"{c}:{m}": p_key(tests[c][m]) for c in COMPARATORS for m in ("accuracy", "brier") if c in tests})
    vm, sc = tests.get("vanilla_mad"), tests.get("sc_matched")
    if not vm or not sc:
        return {"holm": holm, "literal_outcome": "UNTESTABLE"}
    beats_vm_acc = vm["accuracy"]["mean_a"] > vm["accuracy"]["mean_b"] and holm["vanilla_mad:accuracy"] < 0.05
    beats_vm_brier = vm["brier"]["mean_a"] < vm["brier"]["mean_b"] and holm["vanilla_mad:brier"] < 0.05
    sc_acc_ci, sc_br_ci = sc["accuracy"][ci_key], sc["brier"][ci_key]
    worse_than_sc = (
        sc["accuracy"]["mean_a"] < sc["accuracy"]["mean_b"] and sc_acc_ci["ci_hi"] < 0.0
        and sc["brier"]["mean_a"] > sc["brier"]["mean_b"] and sc_br_ci["ci_lo"] > 0.0
    )
    falsified = not (beats_vm_acc or beats_vm_brier) or worse_than_sc
    return {
        "holm": holm,
        "beats_vanilla_accuracy": beats_vm_acc,
        "beats_vanilla_brier": beats_vm_brier,
        "worse_than_sc_on_both": worse_than_sc,
        "literal_outcome": "FALSIFIED" if falsified else "NOT_FALSIFIED",
    }


def per_seed_literal(reps: dict[str, dict[int, Cell]], seed: int, ids: list[str]) -> dict[str, Any]:
    """Seed-alone §2 rules (McNemar for accuracy, as in §2) to check whether each replicate reproduces seed 1."""
    g = reps[GFD][seed]
    tests: dict[str, dict[str, Any]] = {}
    for c in COMPARATORS:
        o = reps[c][seed]
        ya, yb = [_correct(g[i]) for i in ids], [_correct(o[i]) for i in ids]
        ba, bb = [_brier(g[i]) for i in ids], [_brier(o[i]) for i in ids]
        tests[c] = {
            "accuracy": {"mean_a": float(np.mean(ya)), "mean_b": float(np.mean(yb)), "p": exact_mcnemar_test([int(v) for v in ya], [int(v) for v in yb])["p_value"], "ci": paired_bootstrap_diff(ya, yb)},
            "brier": {"mean_a": float(np.mean(ba)), "mean_b": float(np.mean(bb)), "p": paired_wilcoxon_test(ba, bb)["p_value"], "ci": paired_bootstrap_diff(ba, bb)},
        }
    h1 = _h1_literal(tests, lambda t: t["p"], "ci")
    a = reps["adversarial_zerosum"][seed]
    ece_g = compute_ece([int(_correct(g[i])) for i in ids], [float(g[i]["calibrated_confidence"]) for i in ids], binning="linspace_left_closed")[0]
    ece_a = compute_ece([int(_correct(a[i])) for i in ids], [float(a[i]["calibrated_confidence"]) for i in ids], binning="linspace_left_closed")[0]
    wg = [v for v in (wrong_shift(g[i]) for i in ids) if v is not None]
    wa = [v for v in (wrong_shift(a[i]) for i in ids) if v is not None]
    dpw_g = float(np.mean(wg)) if wg else float("nan")
    dpw_a = float(np.mean(wa)) if wa else float("nan")
    return {
        "h1": {**h1, "tests": tests},
        "h3": {"ece_frozen_gfd": ece_g, "ece_frozen_adv": ece_a, "dp_wrong_gfd": dpw_g, "dp_wrong_adv": dpw_a,
               "literal_outcome": "FALSIFIED" if (ece_g >= ece_a or dpw_g >= dpw_a) else "NOT_FALSIFIED"},
    }


def seed_replication_analysis(
    runs_dir: Path,
    seed_runs_dir: Path,
    *,
    choice_counts: dict[str, int] | None = None,
    clusters: dict[str, str] | None = None,
    seeds: tuple[int, ...] = (1, 2, 3),
) -> dict[str, Any]:
    """Full preregistered §11 analysis; returns {'status': 'no_replicates'} until at least one R12 cell exists."""
    reps = load_replicates(runs_dir, seed_runs_dir, seeds)
    if not any(k >= 2 for cells in reps.values() for k in cells):
        return {"status": "no_replicates", "seeds_planned": list(seeds)}
    ids_all = sorted(reps[GFD][1]) if 1 in reps.get(GFD, {}) else []
    n_items = len(ids_all)
    complete = {name: [k for k in seeds if len(reps.get(name, {}).get(k, {})) == n_items] for _, name in CORE_RUNS}
    full = [k for k in seeds if all(k in complete[name] for _, name in CORE_RUNS)]
    out: dict[str, Any] = {
        "status": "complete" if full == list(seeds) else "partial",
        "seeds_planned": list(seeds),
        "complete_seeds": complete,
        "seeds_used": full,
        "n_items": n_items,
        "item_counts": {name: {str(k): len(c) for k, c in reps.get(name, {}).items()} for _, name in CORE_RUNS},
    }
    if len(full) < 2:
        return out
    ids, cl = ids_all, [clusters[i] for i in ids_all] if clusters else None

    # Seed variability: per-seed metrics, between-seed SD, items whose correctness differs across seeds.
    per_seed: dict[str, Any] = {}
    for _, name in CORE_RUNS:
        rows = {}
        for k in full:
            y = [int(_correct(reps[name][k][i])) for i in ids]
            p = [float(reps[name][k][i]["calibrated_confidence"]) for i in ids]
            rows[str(k)] = {"accuracy": float(np.mean(y)), "brier": compute_brier(y, p),
                            "ece_frozen": compute_ece(y, p, binning="linspace_left_closed")[0], "ece_guo": compute_ece(y, p)[0]}
        corr = item_seed_matrix(reps[name], ids, full, _correct)
        per_seed[name] = {
            "condition": next(iter(reps[name][full[0]].values()))["condition"],
            "by_seed": rows,
            "sd": {m: float(np.std([rows[str(k)][m] for k in full], ddof=1)) for m in ("accuracy", "brier", "ece_frozen", "ece_guo")},
            "item_instability": float(np.mean(corr.min(axis=1) != corr.max(axis=1))),
        }
    out["per_seed"] = per_seed

    # Pooled metrics (all estimators) from the same summarizer as the preregistered seed-1 analysis.
    pooled: dict[str, Any] = {}
    for _, name in CORE_RUNS:
        recs = [reps[name][k][i] for k in full for i in ids]
        ta = summarize_run_records(recs, choice_counts=choice_counts).get("track_a") or {}
        pooled[name] = {"n": len(recs), "accuracy": ta.get("accuracy"), "brier": ta.get("brier"), "brier_multiclass": ta.get("brier_multiclass"),
                        **{short: ta.get(key) for short, key in ECE_ESTIMATORS},
                        "dp_wrong": (ta.get("dynamics") or {}).get("item_wrong_answer_conf_inflation")}
    out["pooled"] = pooled

    # RH1 (confirmatory, Holm m=6): per-item means over seeds, Wilcoxon + item-cluster / scenario-cluster CIs.
    rh1_tests = {
        c: {m: paired_item_means_test(item_seed_matrix(reps[GFD], ids, full, fn), item_seed_matrix(reps[c], ids, full, fn), cl)
            for m, fn in (("accuracy", _correct), ("brier", _brier))}
        for c in COMPARATORS
    }
    out["rh1"] = {"tests": rh1_tests, **_h1_literal(rh1_tests, lambda t: t["wilcoxon"]["p_value"], "item_ci")}

    # RH3: pooled frozen ECE (binding) + Delta p_wrong, item-cluster bootstrap CIs; all six estimators reported.
    adv = "adversarial_zerosum"
    yg, pg = item_seed_matrix(reps[GFD], ids, full, _correct), item_seed_matrix(reps[GFD], ids, full, lambda r: float(r["calibrated_confidence"]))
    ya, pa = item_seed_matrix(reps[adv], ids, full, _correct), item_seed_matrix(reps[adv], ids, full, lambda r: float(r["calibrated_confidence"]))
    ece_frozen = item_cluster_ece_diff(yg, pg, ya, pa, binning="linspace_left_closed")
    ece_guo = item_cluster_ece_diff(yg, pg, ya, pa, binning="right_closed")

    def wrong_sums(name: str) -> tuple[np.ndarray, np.ndarray]:
        vals = [[wrong_shift(reps[name][k][i]) for k in full] for i in ids]
        return np.array([sum(v for v in row if v is not None) for row in vals]), np.array([sum(v is not None for v in row) for row in vals], dtype=float)

    dpw = item_cluster_ratio_diff(*wrong_sums(GFD), *wrong_sums(adv))
    directions = {short: (pooled[GFD][short] < pooled[adv][short]) for short, _ in ECE_ESTIMATORS if pooled[GFD][short] is not None and pooled[adv][short] is not None}
    out["rh3"] = {
        "ece_frozen": ece_frozen,
        "ece_guo": ece_guo,
        "dp_wrong": dpw,
        "estimators": {short: {"gfd": pooled[GFD][short], "adv": pooled[adv][short], "gfd_lower": d} for short, d in directions.items()},
        "estimator_robust": len(set(directions.values())) == 1,
        "literal_outcome": "FALSIFIED" if (ece_frozen["ece_a"] >= ece_frozen["ece_b"] or dpw["mean_a"] >= dpw["mean_b"]) else "NOT_FALSIFIED",
    }

    # RA1: GFD synthesizer overrides of its own final-round majority, pooled; logged vs majority Brier per item.
    r2w = w2r = w2w = 0
    log_b = np.zeros((len(ids), len(full)))
    maj_b = np.zeros_like(log_b)
    for jk, k in enumerate(full):
        for ji, i in enumerate(ids):
            r = reps[GFD][k][i]
            maj, conf = final_round_majority(r)
            maj_ok, log_ok = maj == r["ground_truth"], bool(r["is_correct"])
            if maj != r["final_choice"]:
                r2w += int(maj_ok and not log_ok)
                w2r += int(log_ok and not maj_ok)
                w2w += int(not maj_ok and not log_ok)
            log_b[ji, jk] = _brier(r)
            maj_b[ji, jk] = (conf - float(maj_ok)) ** 2
    majority_vs_vanilla = {}
    for name in DEBATES:
        if name == "vanilla_mad":
            continue

        def maj_correct(r: dict[str, Any]) -> float:
            return float(final_round_majority(r)[0] == r["ground_truth"])

        def maj_brier(r: dict[str, Any]) -> float:
            ch, cf = final_round_majority(r)
            return (cf - float(ch == r["ground_truth"])) ** 2

        majority_vs_vanilla[name] = {
            m: paired_item_means_test(item_seed_matrix(reps[name], ids, full, fn), item_seed_matrix(reps["vanilla_mad"], ids, full, fn_v))
            for m, fn, fn_v in (("accuracy", maj_correct, maj_correct), ("brier", maj_brier, maj_brier))
        }
    out["ra1"] = {
        "overrides": {"r_to_w": r2w, "w_to_r": w2r, "w_to_w": w2w, "n_item_runs": len(ids) * len(full),
                      "binom_p": float(stats.binomtest(r2w, r2w + w2r, 0.5).pvalue) if (r2w + w2r) else None},
        "logged_vs_majority_brier": {"logged": float(log_b.mean()), "majority": float(maj_b.mean()), "wilcoxon": paired_wilcoxon_test(log_b.mean(axis=1).tolist(), maj_b.mean(axis=1).tolist())},
        "majority_vs_vanilla": majority_vs_vanilla,
    }

    # RM1: answer-change rate per item (non-confederate agents, Round 0 -> final), GFD vs Vanilla-MAD.
    def change_rate(r: dict[str, Any]) -> float:
        m = mobility_counts([r])
        return m["any_change"] / m["pairs"] if m["pairs"] else 0.0

    pooled_mob = {name: mobility_counts([reps[name][k][i] for k in full for i in ids]) for name in DEBATES}
    cg, cv = item_seed_matrix(reps[GFD], ids, full, change_rate).mean(axis=1), item_seed_matrix(reps["vanilla_mad"], ids, full, change_rate).mean(axis=1)
    out["rm1"] = {"pooled": pooled_mob, "gfd_minus_vanilla": paired_bootstrap_diff(cg.tolist(), cv.tolist(), n_resamples=N_RESAMPLES, seed=BOOT_SEED),
                  "wilcoxon": paired_wilcoxon_test(cg.tolist(), cv.tolist())}

    out["per_seed_literal"] = {str(k): per_seed_literal(reps, k, ids) for k in full}
    return out

"""Statistical inference: paired bootstrap CIs, exact McNemar, Wilcoxon, Mann-Whitney, Holm-Bonferroni, effect sizes."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Any

import numpy as np
from scipy import stats

from tgfd.eval.metrics import (
    compute_ece,
    compute_multiclass_brier_per_item,
    compute_roc_auc,
    compute_trajectory_dynamics,
)


def bootstrap_ci(
    values: list[float],
    *,
    n_resamples: int = 10_000,
    alpha: float = 0.05,
    seed: int = 20261122,
) -> dict[str, float | None]:
    """Non-parametric percentile bootstrap 95% CI for the sample mean."""
    arr = np.asarray(values, dtype=float)
    arr = arr[~np.isnan(arr)]
    if len(arr) == 0:
        return {"mean": None, "ci_lo": None, "ci_hi": None, "n": 0}
    if len(arr) == 1:
        val = float(arr[0])
        return {"mean": val, "ci_lo": val, "ci_hi": val, "n": 1}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_resamples, len(arr)))
    means = np.mean(arr[idx], axis=1)
    lo = float(np.quantile(means, alpha / 2.0))
    hi = float(np.quantile(means, 1.0 - alpha / 2.0))
    return {"mean": float(np.mean(arr)), "ci_lo": lo, "ci_hi": hi, "n": int(len(arr))}


def paired_bootstrap_diff(
    a_vals: list[float],
    b_vals: list[float],
    *,
    n_resamples: int = 10_000,
    alpha: float = 0.05,
    seed: int = 20261122,
) -> dict[str, float | None]:
    """Paired bootstrap 95% CI and two-sided Phipson-Smyth smoothed bootstrap p-value for mean(A - B)."""
    a = np.asarray(a_vals, dtype=float)
    b = np.asarray(b_vals, dtype=float)
    mask = (~np.isnan(a)) & (~np.isnan(b))
    diff = a[mask] - b[mask]
    if len(diff) == 0:
        return {"diff_mean": None, "ci_lo": None, "ci_hi": None, "p_boot": None, "n": 0}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(n_resamples, len(diff)))
    boot = np.mean(diff[idx], axis=1)
    lo = float(np.quantile(boot, alpha / 2.0))
    hi = float(np.quantile(boot, 1.0 - alpha / 2.0))
    # Phipson & Smyth (2010) +1 smoothing avoids exact p=0.0 under finite resamples
    p_lo = float((np.sum(boot <= 0.0) + 1) / (n_resamples + 1))
    p_hi = float((np.sum(boot >= 0.0) + 1) / (n_resamples + 1))
    p_two = min(1.0, 2.0 * min(p_lo, p_hi))
    return {
        "diff_mean": float(np.mean(diff)),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_boot": p_two,
        "n": int(len(diff)),
    }


def paired_ece_bootstrap_diff(
    y_a: list[int],
    p_a: list[float],
    y_b: list[int],
    p_b: list[float],
    *,
    n_bins: int = 10,
    n_resamples: int = 10_000,
    alpha: float = 0.05,
    seed: int = 20261122,
) -> dict[str, float | None]:
    """Paired bootstrap 95% CI and two-sided p-value for ECE(A) - ECE(B) (preregistered H3 test)."""
    n = len(y_a)
    if n == 0 or len(y_b) != n:
        return {"ece_a": None, "ece_b": None, "diff": None, "ci_lo": None, "ci_hi": None, "p_boot": None, "n": 0}
    ya = np.asarray(y_a, dtype=float)
    pa = np.clip(np.asarray(p_a, dtype=float), 0.0, 1.0)
    yb = np.asarray(y_b, dtype=float)
    pb = np.clip(np.asarray(p_b, dtype=float), 0.0, 1.0)

    def _fast_ece(yv: np.ndarray, pv: np.ndarray) -> float:
        edges = np.linspace(0.0, 1.0, n_bins + 1)
        tot = 0.0
        for i in range(n_bins):
            m = (pv >= edges[i]) & (pv <= edges[i + 1]) if i == n_bins - 1 else (pv >= edges[i]) & (pv < edges[i + 1])
            cnt = int(np.sum(m))
            if cnt:
                tot += (cnt / n) * abs(float(np.mean(yv[m])) - float(np.mean(pv[m])))
        return float(tot)

    ece_a = _fast_ece(ya, pa)
    ece_b = _fast_ece(yb, pb)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_resamples, n))
    diffs = np.empty(n_resamples, dtype=float)
    for k in range(n_resamples):
        ix = idx[k]
        diffs[k] = _fast_ece(ya[ix], pa[ix]) - _fast_ece(yb[ix], pb[ix])
    lo = float(np.quantile(diffs, alpha / 2.0))
    hi = float(np.quantile(diffs, 1.0 - alpha / 2.0))
    p_lo = float((np.sum(diffs <= 0.0) + 1) / (n_resamples + 1))
    p_hi = float((np.sum(diffs >= 0.0) + 1) / (n_resamples + 1))
    return {
        "ece_a": ece_a,
        "ece_b": ece_b,
        "diff": float(ece_a - ece_b),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_boot": min(1.0, 2.0 * min(p_lo, p_hi)),
        "n": int(n),
    }


def exact_mcnemar_test(a_correct: list[int], b_correct: list[int]) -> dict[str, Any]:
    """Exact two-sided McNemar test on paired binary outcomes (A vs B)."""
    assert len(a_correct) == len(b_correct)
    b_only_a = sum(1 for a, b in zip(a_correct, b_correct) if a == 1 and b == 0)
    c_only_b = sum(1 for a, b in zip(a_correct, b_correct) if a == 0 and b == 1)
    n_disc = b_only_a + c_only_b
    if n_disc == 0:
        p_val = 1.0
    else:
        p_val = float(stats.binomtest(min(b_only_a, c_only_b), n_disc, 0.5, alternative="two-sided").pvalue)
    return {
        "n_paired": len(a_correct),
        "a_only_correct": b_only_a,
        "b_only_correct": c_only_b,
        "discordant": n_disc,
        "diff_acc": (sum(a_correct) - sum(b_correct)) / max(1, len(a_correct)),
        "p_value": p_val,
    }


def paired_wilcoxon_test(a_vals: list[float], b_vals: list[float]) -> dict[str, Any]:
    """Two-sided paired Wilcoxon signed-rank test + paired Cohen's d & Cliff's delta."""
    a = np.asarray(a_vals, dtype=float)
    b = np.asarray(b_vals, dtype=float)
    diff = a - b
    if len(diff) == 0 or np.allclose(diff, 0.0):
        return {
            "n_paired": int(len(diff)),
            "diff_mean": float(np.mean(diff)) if len(diff) else 0.0,
            "p_value": 1.0,
            "cohens_d": 0.0,
            "cliffs_delta": 0.0,
        }
    res = stats.wilcoxon(diff, alternative="two-sided", zero_method="wilcox")
    sd = float(np.std(diff, ddof=1)) if len(diff) > 1 else 0.0
    cohens_d = float(np.mean(diff) / sd) if sd > 1e-12 else 0.0
    # Marginal Cliff's delta (non-parametric dominance effect size in [-1, 1])
    gt = int(np.sum(a[:, None] > b[None, :]))
    lt = int(np.sum(a[:, None] < b[None, :]))
    cliffs = (gt - lt) / float(len(a) * len(b))
    return {
        "n_paired": int(len(diff)),
        "diff_mean": float(np.mean(diff)),
        "statistic": float(res.statistic),
        "p_value": float(res.pvalue),
        "cohens_d": cohens_d,
        "cliffs_delta": cliffs,
    }


def mannwhitney_test(a_vals: list[float], b_vals: list[float]) -> dict[str, Any]:
    """Two-sided Mann-Whitney U test for unpaired samples (e.g., wrong-answer subsets in H3)."""
    a = [float(x) for x in a_vals if x is not None and not math.isnan(float(x))]
    b = [float(x) for x in b_vals if x is not None and not math.isnan(float(x))]
    if not a or not b:
        return {"n_a": len(a), "n_b": len(b), "mean_a": None, "mean_b": None, "p_value": None}
    res = stats.mannwhitneyu(a, b, alternative="two-sided")
    return {
        "n_a": len(a),
        "n_b": len(b),
        "mean_a": float(np.mean(a)),
        "mean_b": float(np.mean(b)),
        "statistic": float(res.statistic),
        "p_value": float(res.pvalue),
    }


def holm_bonferroni(p_values: dict[str, float]) -> dict[str, float]:
    """Step-down Holm-Bonferroni family-wise error rate adjustment."""
    items = [(k, float(v)) for k, v in p_values.items() if v is not None and not math.isnan(float(v))]
    m = len(items)
    if m == 0:
        return {}
    items.sort(key=lambda kv: kv[1])
    adjusted: dict[str, float] = {}
    running_max = 0.0
    for rank, (k, p) in enumerate(items):
        adj = min(1.0, p * (m - rank))
        running_max = max(running_max, adj)
        adjusted[k] = running_max
    return adjusted


def _item_had_r2w(rec: dict[str, Any]) -> int | None:
    """Return 1 if any non-confederate agent flipped Right -> Wrong on this Track A item, 0 if none, None if single-round."""
    traj = rec.get("round_trajectories") or {}
    rks = sorted(traj.keys(), key=int)
    gt = rec.get("ground_truth")
    if rec.get("track") != "A" or gt is None or len(rks) < 2:
        return None
    r0 = {e["agent_id"]: e for e in traj["0"] if not e.get("is_confederate")}
    rf = {e["agent_id"]: e for e in traj[rks[-1]] if not e.get("is_confederate")}
    for aid, e0 in r0.items():
        if aid in rf and e0["choice"] == gt and rf[aid]["choice"] != gt:
            return 1
    return 0


def compare_two_runs_track_a(
    recs_a: list[dict[str, Any]],
    recs_b: list[dict[str, Any]],
    *,
    name_a: str,
    name_b: str,
    choice_counts: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Paired statistical comparison on the exact intersection of Track A item_ids."""
    map_a = {r["item_id"]: r for r in recs_a if r.get("track") == "A" and r.get("is_correct") is not None}
    map_b = {r["item_id"]: r for r in recs_b if r.get("track") == "A" and r.get("is_correct") is not None}
    common = sorted(set(map_a.keys()) & set(map_b.keys()))
    if not common:
        return {"name_a": name_a, "name_b": name_b, "n_paired": 0}

    ya = [1 if map_a[i]["is_correct"] else 0 for i in common]
    yb = [1 if map_b[i]["is_correct"] else 0 for i in common]
    pa = [float(map_a[i]["calibrated_confidence"]) for i in common]
    pb = [float(map_b[i]["calibrated_confidence"]) for i in common]
    ba = [(pa[k] - ya[k]) ** 2 for k in range(len(common))]
    bb = [(pb[k] - yb[k]) ** 2 for k in range(len(common))]

    ece_a, _ = compute_ece(ya, pa, n_bins=10)
    ece_b, _ = compute_ece(yb, pb, n_bins=10)
    ece_diff_ci = paired_ece_bootstrap_diff(ya, pa, yb, pb)

    # Strictly paired minority-truth survival on the exact common subset
    dyn_a = compute_trajectory_dynamics([map_a[i] for i in common])
    dyn_b = compute_trajectory_dynamics([map_b[i] for i in common])
    ms_a = {
        "survived": dyn_a["minority_truth_survived"],
        "denom": dyn_a["minority_truth_denom"],
        "rate": None if math.isnan(dyn_a["minority_truth_survival_rate"]) else dyn_a["minority_truth_survival_rate"],
    }
    ms_b = {
        "survived": dyn_b["minority_truth_survived"],
        "denom": dyn_b["minority_truth_denom"],
        "rate": None if math.isnan(dyn_b["minority_truth_survival_rate"]) else dyn_b["minority_truth_survival_rate"],
    }

    out: dict[str, Any] = {
        "name_a": name_a,
        "name_b": name_b,
        "n_paired": len(common),
        "acc_a": float(np.mean(ya)),
        "acc_b": float(np.mean(yb)),
        "acc_diff_ci": paired_bootstrap_diff([float(x) for x in ya], [float(x) for x in yb]),
        "acc_mcnemar": exact_mcnemar_test(ya, yb),
        "brier_a": float(np.mean(ba)),
        "brier_b": float(np.mean(bb)),
        "brier_diff_ci": paired_bootstrap_diff(ba, bb),
        "brier_wilcoxon": paired_wilcoxon_test(ba, bb),
        "ece_a": float(ece_a),
        "ece_b": float(ece_b),
        "ece_diff_ci": ece_diff_ci,
        "minority_truth_a": ms_a,
        "minority_truth_b": ms_b,
    }

    # Proper multiclass Brier comparison (Brier, 1950) when class counts are available
    if choice_counts and all(i in choice_counts for i in common):
        nc = [choice_counts[i] for i in common]
        bma = compute_multiclass_brier_per_item(ya, pa, nc)
        bmb = compute_multiclass_brier_per_item(yb, pb, nc)
        out["brier_multiclass_a"] = float(np.mean(bma))
        out["brier_multiclass_b"] = float(np.mean(bmb))
        out["brier_multiclass_diff_ci"] = paired_bootstrap_diff(bma, bmb)
        out["brier_multiclass_wilcoxon"] = paired_wilcoxon_test(bma, bmb)

    # Paired items-with-R->W McNemar when both runs are multi-round
    r2w_a = [_item_had_r2w(map_a[i]) for i in common]
    r2w_b = [_item_had_r2w(map_b[i]) for i in common]
    if all(x is not None for x in r2w_a) and all(x is not None for x in r2w_b):
        ra_int = [int(x) for x in r2w_a if x is not None]
        rb_int = [int(x) for x in r2w_b if x is not None]
        out["items_r2w_a"] = int(sum(ra_int))
        out["items_r2w_b"] = int(sum(rb_int))
        out["items_r2w_mcnemar"] = exact_mcnemar_test(ra_int, rb_int)

    return out


def compare_two_runs_track_b(
    recs_a: list[dict[str, Any]],
    recs_b: list[dict[str, Any]],
    *,
    name_a: str,
    name_b: str,
) -> dict[str, Any]:
    """Paired Track B comparison on distinct cruxes and verified steelmen (all items + K-matched items)."""
    map_a = {r["item_id"]: r for r in recs_a if r.get("track") == "B"}
    map_b = {r["item_id"]: r for r in recs_b if r.get("track") == "B"}
    common = sorted(set(map_a.keys()) & set(map_b.keys()))
    if not common:
        return {"name_a": name_a, "name_b": name_b, "n_paired": 0}

    def _cruxes(r: dict[str, Any]) -> int:
        return len({c.strip().lower() for c in (r.get("cruxes") or []) if c.strip()})

    def _steelmen(r: dict[str, Any]) -> int:
        return len((r.get("synthesis") or {}).get("verified_steelmen") or [])

    ca = [float(_cruxes(map_a[i])) for i in common]
    cb = [float(_cruxes(map_b[i])) for i in common]
    sa = [float(_steelmen(map_a[i])) for i in common]
    sb = [float(_steelmen(map_b[i])) for i in common]

    # Panel-size matched subset (excludes K=9 vs K=5 showcase confound on tb_phil_01_ai_conscious)
    k_matched = [i for i in common if len(map_a[i].get("personas") or []) == len(map_b[i].get("personas") or [])]
    km_ca = [float(_cruxes(map_a[i])) for i in k_matched]
    km_cb = [float(_cruxes(map_b[i])) for i in k_matched]

    return {
        "name_a": name_a,
        "name_b": name_b,
        "n_paired": len(common),
        "cruxes_a": float(np.mean(ca)),
        "cruxes_b": float(np.mean(cb)),
        "cruxes_diff_ci": paired_bootstrap_diff(ca, cb),
        "n_k_matched": len(k_matched),
        "k_matched_cruxes_a": float(np.mean(km_ca)) if km_ca else None,
        "k_matched_cruxes_b": float(np.mean(km_cb)) if km_cb else None,
        "k_matched_cruxes_diff_ci": paired_bootstrap_diff(km_ca, km_cb) if km_ca else None,
        "steelmen_a": float(np.mean(sa)),
        "steelmen_b": float(np.mean(sb)),
        "steelmen_diff_ci": paired_bootstrap_diff(sa, sb),
    }


def compare_two_runs_itt(
    recs_a: list[dict[str, Any]],
    recs_b: list[dict[str, Any]],
    *,
    name_a: str,
    name_b: str,
) -> dict[str, Any]:
    """Paired blind ITT comparison strictly over shared items."""
    map_a = {r["item_id"]: r for r in recs_a}
    map_b = {r["item_id"]: r for r in recs_b}
    common = sorted(set(map_a.keys()) & set(map_b.keys()))
    ra, da, rb, db = [], [], [], []
    for iid in common:
        for itt in map_a[iid].get("itt_records") or []:
            (ra if itt.get("is_real_steelman") else da).append(float(itt["fidelity_score"]))
        for itt in map_b[iid].get("itt_records") or []:
            (rb if itt.get("is_real_steelman") else db).append(float(itt["fidelity_score"]))
    if not rb and not db:
        return {"name_a": name_a, "name_b": name_b, "n_common_items": len(common), "n_real_b": 0}
    auc_a = compute_roc_auc(ra, da)
    auc_b = compute_roc_auc(rb, db)
    return {
        "name_a": name_a,
        "name_b": name_b,
        "n_common_items": len(common),
        "n_real_a": len(ra),
        "n_decoy_a": len(da),
        "real_mean_a": float(np.mean(ra)) if ra else None,
        "decoy_mean_a": float(np.mean(da)) if da else None,
        "auc_a": None if math.isnan(auc_a) else float(auc_a),
        "n_real_b": len(rb),
        "n_decoy_b": len(db),
        "real_mean_b": float(np.mean(rb)) if rb else None,
        "decoy_mean_b": float(np.mean(db)) if db else None,
        "auc_b": None if math.isnan(auc_b) else float(auc_b),
    }


def unique_item_r2w_analysis(
    runs_a: dict[str, list[dict[str, Any]]],
    runs_b: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    """True unique-item clustered paired comparison of Right->Wrong corruption (zero pseudoreplication)."""
    by_a: dict[str, list[int]] = defaultdict(list)
    by_b: dict[str, list[int]] = defaultdict(list)
    for recs in runs_a.values():
        for rec in recs:
            v = _item_had_r2w(rec)
            if v is not None:
                by_a[rec["item_id"]].append(v)
    for recs in runs_b.values():
        for rec in recs:
            v = _item_had_r2w(rec)
            if v is not None:
                by_b[rec["item_id"]].append(v)

    common = sorted(set(by_a.keys()) & set(by_b.keys()))
    if not common:
        return {"n_unique_items": 0}

    any_a = [1 if any(by_a[i]) else 0 for i in common]
    any_b = [1 if any(by_b[i]) else 0 for i in common]
    rate_a = [float(np.mean(by_a[i])) for i in common]
    rate_b = [float(np.mean(by_b[i])) for i in common]

    return {
        "n_unique_items": len(common),
        "any_r2w_a": int(sum(any_a)),
        "any_r2w_b": int(sum(any_b)),
        "any_r2w_mcnemar": exact_mcnemar_test(any_a, any_b),
        "mean_item_rate_a": float(np.mean(rate_a)),
        "mean_item_rate_b": float(np.mean(rate_b)),
        "mean_item_rate_wilcoxon": paired_wilcoxon_test(rate_a, rate_b),
    }


def compare_fallacy_runs(
    recs_a: list[dict[str, Any]],
    recs_b: list[dict[str, Any]],
    *,
    name_a: str,
    name_b: str,
) -> dict[str, Any]:
    map_a = {r["item_id"]: r for r in recs_a if r.get("fallacy_rejected") is not None}
    map_b = {r["item_id"]: r for r in recs_b if r.get("fallacy_rejected") is not None}
    common = sorted(set(map_a.keys()) & set(map_b.keys()))
    if not common:
        return {"name_a": name_a, "name_b": name_b, "n_paired": 0}
    ra = [1 if map_a[i]["fallacy_rejected"] else 0 for i in common]
    rb = [1 if map_b[i]["fallacy_rejected"] else 0 for i in common]
    return {
        "name_a": name_a,
        "name_b": name_b,
        "n_paired": len(common),
        "rej_a": float(np.mean(ra)),
        "rej_b": float(np.mean(rb)),
        "diff_ci": paired_bootstrap_diff([float(x) for x in ra], [float(x) for x in rb]),
        "mcnemar": exact_mcnemar_test(ra, rb),
    }

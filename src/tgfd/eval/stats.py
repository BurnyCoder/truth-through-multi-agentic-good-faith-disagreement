"""Statistical inference: paired bootstrap CIs, paired label-swap permutation tests, McNemar, Wilcoxon, Mann-Whitney, Holm-Bonferroni.

Methodological Grounding:
- Percentile bootstrap 95% CIs are descriptive resampling intervals (Hesterberg, 2015, The American Statistician
  69(4):371-386, arXiv:1411.5279, warns that nonparametric percentile CIs can undercover in small/sparse samples).
- Bootstrap hypothesis tests should resample under H0 (Hall & Wilson, 1991, Biometrics 47(2):757-762,
  DOI: 10.2307/2532163); Monte Carlo paired label-swap permutation tests use Phipson & Smyth (2010,
  Statistical Applications in Genetics and Molecular Biology, DOI: 10.2202/1544-6115.1585) (b+1)/(M+1) p-values,
  which are exact under conditional exchangeability H0: (Y_A, P_A) =^d (Y_B, P_B) per item (and are not
  finite-sample exact for the weaker composite null ECE(A) == ECE(B) when marginal calibration distributions
  differ; Chung & Romano, 2013, Annals of Statistics, arXiv:1304.5939).
- Paired standardized mean difference mean(diff)/sd(diff) is paired Cohen's d_z (Lakens, 2013, Frontiers in
  Psychology, DOI: 10.3389/fpsyg.2013.00863).
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Any, Literal

import numpy as np
from scipy import stats

from tgfd.eval.metrics import (
    compute_adaptive_ece,
    compute_brier_per_item,
    compute_ece,
    compute_ece_sweep,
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
    """Paired percentile bootstrap 95% CI and descriptive CI-inversion p-value for mean(A - B).

    Note: `p_boot` is a descriptive percentile-CI inversion (NOT a Phipson-Smyth null permutation p-value;
    see Hall & Wilson, 1991, DOI: 10.2307/2532163). Prefer exact McNemar, paired Wilcoxon, or paired
    label-swap permutation tests for confirmatory hypothesis testing.
    """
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


def _vectorized_exact_ece(
    y: np.ndarray,
    p_scaled_int: np.ndarray,
    p_float: np.ndarray,
    *,
    n_bins: int = 10,
    binning: Literal["right_closed", "left_closed"] = "right_closed",
    scale: int = 10**9,
) -> float:
    """Fast exact-integer ECE matching Decimal(str(round(p, 9))) with zero IEEE-754 drift."""
    n = len(y)
    if n == 0:
        return float("nan")
    step = scale // n_bins
    tot = 0.0
    for i in range(n_bins):
        lo = i * step
        hi = (i + 1) * step
        if binning == "right_closed":
            m = (p_scaled_int >= lo) & (p_scaled_int <= hi) if i == 0 else (p_scaled_int > lo) & (p_scaled_int <= hi)
        else:
            m = (p_scaled_int >= lo) & (p_scaled_int <= hi) if i == n_bins - 1 else (p_scaled_int >= lo) & (p_scaled_int < hi)
        cnt = int(np.sum(m))
        if cnt:
            tot += (cnt / n) * abs(float(np.mean(y[m])) - float(np.mean(p_float[m])))
    return float(tot)


def paired_ece_bootstrap_diff(
    y_a: list[int],
    p_a: list[float],
    y_b: list[int],
    p_b: list[float],
    *,
    n_bins: int = 10,
    binning: Literal["right_closed", "left_closed"] = "right_closed",
    n_resamples: int = 10_000,
    alpha: float = 0.05,
    seed: int = 20261122,
) -> dict[str, float | None]:
    """Paired percentile bootstrap 95% CI for ECE(A) - ECE(B) using exact integer bin edges."""
    n = len(y_a)
    if n == 0 or len(y_b) != n:
        return {"ece_a": None, "ece_b": None, "diff": None, "ci_lo": None, "ci_hi": None, "p_boot": None, "n": 0}
    ya = np.asarray(y_a, dtype=float)
    pa = np.clip(np.asarray(p_a, dtype=float), 0.0, 1.0)
    yb = np.asarray(y_b, dtype=float)
    pb = np.clip(np.asarray(p_b, dtype=float), 0.0, 1.0)
    scale = 10**9
    pa_i = np.rint(pa * scale).astype(np.int64)
    pb_i = np.rint(pb * scale).astype(np.int64)

    ece_a, _ = compute_ece(y_a, p_a, n_bins=n_bins, binning=binning)
    ece_b, _ = compute_ece(y_b, p_b, n_bins=n_bins, binning=binning)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_resamples, n))
    diffs = np.empty(n_resamples, dtype=float)
    for k in range(n_resamples):
        ix = idx[k]
        diffs[k] = _vectorized_exact_ece(ya[ix], pa_i[ix], pa[ix], n_bins=n_bins, binning=binning, scale=scale) - _vectorized_exact_ece(
            yb[ix], pb_i[ix], pb[ix], n_bins=n_bins, binning=binning, scale=scale
        )
    lo = float(np.quantile(diffs, alpha / 2.0))
    hi = float(np.quantile(diffs, 1.0 - alpha / 2.0))
    p_lo = float((np.sum(diffs <= 0.0) + 1) / (n_resamples + 1))
    p_hi = float((np.sum(diffs >= 0.0) + 1) / (n_resamples + 1))
    return {
        "ece_a": float(ece_a),
        "ece_b": float(ece_b),
        "diff": float(ece_a - ece_b),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_boot": min(1.0, 2.0 * min(p_lo, p_hi)),
        "binning": binning,
        "n": int(n),
    }


def paired_ece_permutation_test(
    y_a: list[int],
    p_a: list[float],
    y_b: list[int],
    p_b: list[float],
    *,
    n_bins: int = 10,
    binning: Literal["right_closed", "left_closed"] = "right_closed",
    n_perms: int = 10_000,
    seed: int = 20261122,
) -> dict[str, float | int | str | None]:
    """Monte Carlo paired label-swap permutation test for ECE(A) - ECE(B).

    Independently swaps (y_a, p_a) <-> (y_b, p_b) with probability 1/2 per item and computes
    Phipson & Smyth (2010, DOI: 10.2202/1544-6115.1585) (b + 1) / (M + 1) p-values.
    Exact under the sharp conditional exchangeability null H0: (Y_A, P_A) =^d (Y_B, P_B) per item;
    not finite-sample exact for the weaker composite null ECE(A) == ECE(B) when marginal calibration
    curves differ (Chung & Romano, 2013, Annals of Statistics, arXiv:1304.5939).
    """
    n = len(y_a)
    if n == 0 or len(y_b) != n:
        return {"ece_a": None, "ece_b": None, "diff": None, "p_perm": None, "n": 0, "binning": binning}
    ya = np.asarray(y_a, dtype=float)
    pa = np.clip(np.asarray(p_a, dtype=float), 0.0, 1.0)
    yb = np.asarray(y_b, dtype=float)
    pb = np.clip(np.asarray(p_b, dtype=float), 0.0, 1.0)
    scale = 10**9
    pa_i = np.rint(pa * scale).astype(np.int64)
    pb_i = np.rint(pb * scale).astype(np.int64)

    ece_a, _ = compute_ece(y_a, p_a, n_bins=n_bins, binning=binning)
    ece_b, _ = compute_ece(y_b, p_b, n_bins=n_bins, binning=binning)
    obs = float(ece_a - ece_b)
    rng = np.random.default_rng(seed)
    ge_cnt = 0
    for _ in range(n_perms):
        swap = rng.integers(0, 2, size=n).astype(bool)
        ya_s = np.where(swap, yb, ya)
        pa_s = np.where(swap, pb, pa)
        pai_s = np.where(swap, pb_i, pa_i)
        yb_s = np.where(swap, ya, yb)
        pb_s = np.where(swap, pa, pb)
        pbi_s = np.where(swap, pa_i, pb_i)
        d = _vectorized_exact_ece(ya_s, pai_s, pa_s, n_bins=n_bins, binning=binning, scale=scale) - _vectorized_exact_ece(
            yb_s, pbi_s, pb_s, n_bins=n_bins, binning=binning, scale=scale
        )
        if abs(d) >= abs(obs) - 1e-12:
            ge_cnt += 1
    p_perm = float((ge_cnt + 1) / (n_perms + 1))
    return {
        "ece_a": float(ece_a),
        "ece_b": float(ece_b),
        "diff": obs,
        "p_perm": p_perm,
        "n_perms": int(n_perms),
        "binning": binning,
        "n": int(n),
    }


def item_ncr_significance(item_ncrs: list[float]) -> dict[str, Any]:
    """Exact non-parametric tests (sign test & Wilcoxon signed-rank) for item-level NCR != 0.

    Guards against sparse-sample percentile bootstrap anticonservatism (Hesterberg, 2015, arXiv:1411.5279).
    """
    arr = np.asarray([float(x) for x in item_ncrs if x is not None and not math.isnan(float(x))], dtype=float)
    n = int(len(arr))
    if n == 0:
        return {"n_items": 0, "n_nonzero": 0, "n_pos": 0, "n_neg": 0, "sign_p": None, "wilcoxon_p": None}
    n_pos = int(np.sum(arr > 1e-12))
    n_neg = int(np.sum(arr < -1e-12))
    n_nz = n_pos + n_neg
    if n_nz == 0:
        return {"n_items": n, "n_nonzero": 0, "n_pos": 0, "n_neg": 0, "sign_p": 1.0, "wilcoxon_p": 1.0}
    sign_p = float(stats.binomtest(min(n_pos, n_neg), n_nz, 0.5, alternative="two-sided").pvalue)
    wx_p = float(stats.wilcoxon(arr, alternative="two-sided", zero_method="wilcox").pvalue)
    return {
        "n_items": n,
        "n_nonzero": n_nz,
        "n_pos": n_pos,
        "n_neg": n_neg,
        "sign_p": sign_p,
        "wilcoxon_p": wx_p,
    }


def cluster_bootstrap_itt_auc(
    records: list[dict[str, Any]],
    *,
    n_resamples: int = 5_000,
    alpha: float = 0.05,
    seed: int = 20261122,
) -> dict[str, float | int | None]:
    """Item-clustered bootstrap 95% CI for blind ITT ROC-AUC (respecting within-item clustering)."""
    by_item: list[tuple[list[float], list[float]]] = []
    for rec in records:
        ir = [float(x["fidelity_score"]) for x in (rec.get("itt_records") or []) if x.get("is_real_steelman")]
        id_ = [float(x["fidelity_score"]) for x in (rec.get("itt_records") or []) if not x.get("is_real_steelman")]
        if ir or id_:
            by_item.append((ir, id_))
    if not by_item:
        return {"auc": None, "ci_lo": None, "ci_hi": None, "n_items": 0}
    all_r = [s for ir, _ in by_item for s in ir]
    all_d = [s for _, id_ in by_item for s in id_]
    obs = compute_roc_auc(all_r, all_d)
    if math.isnan(obs):
        return {"auc": None, "ci_lo": None, "ci_hi": None, "n_items": len(by_item)}
    rng = np.random.default_rng(seed)
    aucs: list[float] = []
    m = len(by_item)
    for _ in range(n_resamples):
        idx = rng.integers(0, m, size=m)
        br = [s for i in idx for s in by_item[i][0]]
        bd = [s for i in idx for s in by_item[i][1]]
        if br and bd:
            aucs.append(compute_roc_auc(br, bd))
    if not aucs:
        return {"auc": float(obs), "ci_lo": float(obs), "ci_hi": float(obs), "n_items": m}
    return {
        "auc": float(obs),
        "ci_lo": float(np.quantile(aucs, alpha / 2.0)),
        "ci_hi": float(np.quantile(aucs, 1.0 - alpha / 2.0)),
        "n_items": m,
    }


def cluster_bootstrap_itt_means(
    records: list[dict[str, Any]],
    *,
    n_resamples: int = 5_000,
    alpha: float = 0.05,
    seed: int = 20261122,
) -> dict[str, dict[str, float | int | None]]:
    """Item-clustered percentile bootstrap 95% CIs for blind ITT real & decoy mean fidelity scores."""
    by_item: list[tuple[list[float], list[float]]] = []
    for rec in records:
        ir = [float(x["fidelity_score"]) for x in (rec.get("itt_records") or []) if x.get("is_real_steelman")]
        id_ = [float(x["fidelity_score"]) for x in (rec.get("itt_records") or []) if not x.get("is_real_steelman")]
        if ir or id_:
            by_item.append((ir, id_))
    if not by_item:
        empty: dict[str, float | int | None] = {"mean": None, "ci_lo": None, "ci_hi": None, "n": 0, "n_items": 0}
        return {"real_ci": dict(empty), "decoy_ci": dict(empty)}

    all_r = [s for ir, _ in by_item for s in ir]
    all_d = [s for _, id_ in by_item for s in id_]
    rng = np.random.default_rng(seed)
    m = len(by_item)
    r_means: list[float] = []
    d_means: list[float] = []
    for _ in range(n_resamples):
        idx = rng.integers(0, m, size=m)
        br = [s for i in idx for s in by_item[i][0]]
        bd = [s for i in idx for s in by_item[i][1]]
        if br:
            r_means.append(float(np.mean(br)))
        if bd:
            d_means.append(float(np.mean(bd)))

    def _pack(vals: list[float], boot: list[float]) -> dict[str, float | int | None]:
        if not vals:
            return {"mean": None, "ci_lo": None, "ci_hi": None, "n": 0, "n_items": m}
        obs = float(np.mean(vals))
        lo = float(np.quantile(boot, alpha / 2.0)) if boot else obs
        hi = float(np.quantile(boot, 1.0 - alpha / 2.0)) if boot else obs
        return {"mean": obs, "ci_lo": lo, "ci_hi": hi, "n": len(vals), "n_items": m}

    return {"real_ci": _pack(all_r, r_means), "decoy_ci": _pack(all_d, d_means)}


def itt_within_rater_wilcoxon(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Item-clustered exact paired Wilcoxon & sign test on within-rater (real - decoy) ITT differences."""
    item_diffs: list[float] = []
    gt = eq = lt = 0
    for rec in records:
        by_r: dict[str, dict[str, float]] = defaultdict(dict)
        for itt in rec.get("itt_records") or []:
            key = "real" if itt.get("is_real_steelman") else "decoy"
            by_r[str(itt.get("rater_id", "u"))][key] = float(itt["fidelity_score"])
        diffs_here: list[float] = []
        for rv in by_r.values():
            if "real" in rv and "decoy" in rv:
                d = rv["real"] - rv["decoy"]
                diffs_here.append(d)
                if d > 0:
                    gt += 1
                elif d == 0:
                    eq += 1
                else:
                    lt += 1
        if diffs_here:
            item_diffs.append(float(np.mean(diffs_here)))
    n_pairs = gt + eq + lt
    if not item_diffs:
        return {
            "n_items": 0,
            "n_pairs": 0,
            "within_rater_paired_win_rate": None,
            "mean_item_diff": None,
            "wilcoxon_p": None,
            "sign_p": None,
        }
    n_pos = sum(1 for x in item_diffs if x > 1e-12)
    n_neg = sum(1 for x in item_diffs if x < -1e-12)
    n_nz = n_pos + n_neg
    sign_p = float(stats.binomtest(min(n_pos, n_neg), n_nz, 0.5, alternative="two-sided").pvalue) if n_nz else 1.0
    wx_p = float(stats.wilcoxon(item_diffs, alternative="two-sided", zero_method="wilcox").pvalue) if n_nz else 1.0
    return {
        "n_items": len(item_diffs),
        "n_pairs": n_pairs,
        "within_rater_real_gt_decoy": gt,
        "within_rater_ties": eq,
        "within_rater_real_lt_decoy": lt,
        "within_rater_paired_win_rate": (gt + 0.5 * eq) / float(n_pairs),
        "mean_item_diff": float(np.mean(item_diffs)),
        "wilcoxon_p": wx_p,
        "sign_p": sign_p,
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
    """Two-sided paired Wilcoxon signed-rank test + paired Cohen's d_z (Lakens, 2013) & marginal Cliff's delta."""
    a = np.asarray(a_vals, dtype=float)
    b = np.asarray(b_vals, dtype=float)
    diff = a - b
    a_better = int(np.sum(diff < -1e-12))
    b_better = int(np.sum(diff > 1e-12))
    tied = int(len(diff) - a_better - b_better)
    sign_p = float(stats.binomtest(min(a_better, b_better), a_better + b_better, 0.5).pvalue) if (a_better + b_better) else 1.0
    if len(diff) == 0 or np.allclose(diff, 0.0):
        return {
            "n_paired": int(len(diff)),
            "diff_mean": float(np.mean(diff)) if len(diff) else 0.0,
            "a_lower_count": a_better,
            "b_lower_count": b_better,
            "tied_count": tied,
            "sign_p": sign_p,
            "p_value": 1.0,
            "cohens_dz": 0.0,
            "cohens_d": 0.0,
            "cliffs_delta": 0.0,
        }
    res = stats.wilcoxon(diff, alternative="two-sided", zero_method="wilcox")
    sd = float(np.std(diff, ddof=1)) if len(diff) > 1 else 0.0
    cohens_dz = float(np.mean(diff) / sd) if sd > 1e-12 else 0.0
    gt = int(np.sum(a[:, None] > b[None, :]))
    lt = int(np.sum(a[:, None] < b[None, :]))
    cliffs = (gt - lt) / float(len(a) * len(b))
    return {
        "n_paired": int(len(diff)),
        "diff_mean": float(np.mean(diff)),
        "a_lower_count": a_better,
        "b_lower_count": b_better,
        "tied_count": tied,
        "sign_p": sign_p,
        "statistic": float(res.statistic),
        "p_value": float(res.pvalue),
        "cohens_dz": cohens_dz,
        "cohens_d": cohens_dz,  # Backwards-compatible alias for paired Cohen's d_z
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
    """Return 1 if any non-confederate agent flipped Right -> Wrong (R0 -> Final) on this Track A item."""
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
    ba = compute_brier_per_item(ya, pa)
    bb = compute_brier_per_item(yb, pb)

    ece_a, _ = compute_ece(ya, pa, n_bins=10, binning="right_closed")
    ece_b, _ = compute_ece(yb, pb, n_bins=10, binning="right_closed")
    ece_l_a, _ = compute_ece(ya, pa, n_bins=10, binning="left_closed")
    ece_l_b, _ = compute_ece(yb, pb, n_bins=10, binning="left_closed")
    ece_ad_a = compute_adaptive_ece(ya, pa, n_bins=5)
    ece_ad_b = compute_adaptive_ece(yb, pb, n_bins=5)
    ece_sw_a, ece_sw_bins_a = compute_ece_sweep(ya, pa)
    ece_sw_b, ece_sw_bins_b = compute_ece_sweep(yb, pb)

    ece_diff_ci = paired_ece_bootstrap_diff(ya, pa, yb, pb, binning="right_closed")
    ece_perm = paired_ece_permutation_test(ya, pa, yb, pb, binning="right_closed")
    ece_left_perm = paired_ece_permutation_test(ya, pa, yb, pb, binning="left_closed")

    # Strictly paired minority-truth survival & collider-free/shared-wrong credence shifts on common items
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

    def _item_panel_delta(rec: dict[str, Any]) -> float | None:
        traj = rec.get("round_trajectories") or {}
        rks = sorted(traj.keys(), key=int)
        if "0" not in traj or len(rks) < 2:
            return None
        r0 = [e["credence"] for e in traj["0"] if not e.get("is_confederate")]
        rf = [e["credence"] for e in traj[rks[-1]] if not e.get("is_confederate")]
        if not r0 or not rf:
            return None
        return float(np.mean(rf) - np.mean(r0))

    uncond_a: list[float] = []
    uncond_b: list[float] = []
    shared_w_a: list[float] = []
    shared_w_b: list[float] = []
    for iid in common:
        da = _item_panel_delta(map_a[iid])
        db = _item_panel_delta(map_b[iid])
        if da is not None and db is not None:
            uncond_a.append(da)
            uncond_b.append(db)
            if (not map_a[iid]["is_correct"]) and (not map_b[iid]["is_correct"]):
                shared_w_a.append(da)
                shared_w_b.append(db)

    out: dict[str, Any] = {
        "name_a": name_a,
        "name_b": name_b,
        "n_paired": len(common),
        "acc_a": float(np.mean(ya)),
        "acc_b": float(np.mean(yb)),
        "acc_diff_ci": paired_bootstrap_diff([float(x) for x in ya], [float(x) for x in yb]),
        "acc_mcnemar": exact_mcnemar_test(ya, yb),
        "brier_a": float(math.fsum(ba) / len(ba)),
        "brier_b": float(math.fsum(bb) / len(bb)),
        "brier_diff_ci": paired_bootstrap_diff(ba, bb),
        "brier_wilcoxon": paired_wilcoxon_test(ba, bb),
        "ece_a": float(ece_a),
        "ece_b": float(ece_b),
        "ece_left_a": float(ece_l_a),
        "ece_left_b": float(ece_l_b),
        "ece_adaptive_5bin_a": float(ece_ad_a),
        "ece_adaptive_5bin_b": float(ece_ad_b),
        "ece_sweep_a": float(ece_sw_a),
        "ece_sweep_bins_a": int(ece_sw_bins_a),
        "ece_sweep_b": float(ece_sw_b),
        "ece_sweep_bins_b": int(ece_sw_bins_b),
        "ece_diff_ci": ece_diff_ci,
        "ece_perm": ece_perm,
        "ece_left_perm": ece_left_perm,
        "minority_truth_a": ms_a,
        "minority_truth_b": ms_b,
    }
    if uncond_a:
        out["unconditional_conf_shift_a"] = float(np.mean(uncond_a))
        out["unconditional_conf_shift_b"] = float(np.mean(uncond_b))
        out["unconditional_conf_shift_wilcoxon"] = paired_wilcoxon_test(uncond_a, uncond_b)
    if shared_w_a:
        out["shared_wrong_n"] = len(shared_w_a)
        out["shared_wrong_conf_shift_a"] = float(np.mean(shared_w_a))
        out["shared_wrong_conf_shift_b"] = float(np.mean(shared_w_b))
        out["shared_wrong_conf_shift_wilcoxon"] = paired_wilcoxon_test(shared_w_a, shared_w_b)

    if choice_counts and all(i in choice_counts for i in common):
        nc = [choice_counts[i] for i in common]
        bma = compute_multiclass_brier_per_item(ya, pa, nc)
        bmb = compute_multiclass_brier_per_item(yb, pb, nc)
        out["brier_multiclass_a"] = float(np.mean(bma))
        out["brier_multiclass_b"] = float(np.mean(bmb))
        out["brier_multiclass_diff_ci"] = paired_bootstrap_diff(bma, bmb)
        out["brier_multiclass_wilcoxon"] = paired_wilcoxon_test(bma, bmb)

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
    """Paired Track B comparison on pooled cruxes, synth-only cruxes, and verified steelmen (all + K-matched)."""
    map_a = {r["item_id"]: r for r in recs_a if r.get("track") == "B"}
    map_b = {r["item_id"]: r for r in recs_b if r.get("track") == "B"}
    common = sorted(set(map_a.keys()) & set(map_b.keys()))
    if not common:
        return {"name_a": name_a, "name_b": name_b, "n_paired": 0}

    def _cruxes(r: dict[str, Any]) -> int:
        return len({c.strip().lower() for c in (r.get("cruxes") or []) if c.strip()})

    def _synth_cruxes(r: dict[str, Any]) -> int:
        return len({c.strip().lower() for c in ((r.get("synthesis") or {}).get("load_bearing_cruxes") or []) if c.strip()})

    def _steelmen(r: dict[str, Any]) -> int:
        return len((r.get("synthesis") or {}).get("verified_steelmen") or [])

    ca = [float(_cruxes(map_a[i])) for i in common]
    cb = [float(_cruxes(map_b[i])) for i in common]
    sca = [float(_synth_cruxes(map_a[i])) for i in common]
    scb = [float(_synth_cruxes(map_b[i])) for i in common]
    sa = [float(_steelmen(map_a[i])) for i in common]
    sb = [float(_steelmen(map_b[i])) for i in common]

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
        "synth_cruxes_a": float(np.mean(sca)),
        "synth_cruxes_b": float(np.mean(scb)),
        "synth_cruxes_diff_ci": paired_bootstrap_diff(sca, scb),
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
    """Paired blind ITT comparison strictly over shared items (reporting both pooled & paired-rater AUC)."""
    map_a = {r["item_id"]: r for r in recs_a}
    map_b = {r["item_id"]: r for r in recs_b}
    common = sorted(set(map_a.keys()) & set(map_b.keys()))
    ra, da, rb, db = [], [], [], []
    prb, pdb = [], []
    items_with_a = items_with_b = 0
    for iid in common:
        ia = map_a[iid].get("itt_records") or []
        ib = map_b[iid].get("itt_records") or []
        if ia:
            items_with_a += 1
        if ib:
            items_with_b += 1
        for itt in ia:
            (ra if itt.get("is_real_steelman") else da).append(float(itt["fidelity_score"]))
        by_r: dict[str, dict[str, float]] = defaultdict(dict)
        for itt in ib:
            sc = float(itt["fidelity_score"])
            (rb if itt.get("is_real_steelman") else db).append(sc)
            by_r[str(itt.get("rater_id", "u"))]["real" if itt.get("is_real_steelman") else "decoy"] = sc
        for rv in by_r.values():
            if "real" in rv and "decoy" in rv:
                prb.append(rv["real"])
                pdb.append(rv["decoy"])
    if not rb and not db:
        return {"name_a": name_a, "name_b": name_b, "n_common_items": len(common), "n_real_b": 0}
    auc_a = compute_roc_auc(ra, da)
    auc_b = compute_roc_auc(rb, db)
    p_auc_b = compute_roc_auc(prb, pdb)
    return {
        "name_a": name_a,
        "name_b": name_b,
        "n_common_items": len(common),
        "items_with_itt_a": items_with_a,
        "items_with_itt_b": items_with_b,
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
        "paired_auc_b": None if math.isnan(p_auc_b) else float(p_auc_b),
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
        return {"n_unique_items": 0, "n_runs_a": len(runs_a), "n_runs_b": len(runs_b)}

    any_a = [1 if any(by_a[i]) else 0 for i in common]
    any_b = [1 if any(by_b[i]) else 0 for i in common]
    rate_a = [float(np.mean(by_a[i])) for i in common]
    rate_b = [float(np.mean(by_b[i])) for i in common]

    return {
        "n_unique_items": len(common),
        "n_runs_a": len(runs_a),
        "n_runs_b": len(runs_b),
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

"""Statistical inference: paired bootstrap CIs, exact McNemar, Wilcoxon, Holm-Bonferroni, effect sizes."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy import stats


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
    """Paired bootstrap 95% CI and two-sided bootstrap p-value for mean(A - B)."""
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
    p_lo = float(np.mean(boot <= 0.0))
    p_hi = float(np.mean(boot >= 0.0))
    p_two = min(1.0, 2.0 * min(p_lo, p_hi))
    return {
        "diff_mean": float(np.mean(diff)),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_boot": p_two,
        "n": int(len(diff)),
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
        return {"n_paired": len(diff), "diff_mean": float(np.mean(diff)) if len(diff) else 0.0, "p_value": 1.0, "cohens_d": 0.0, "cliffs_delta": 0.0}
    res = stats.wilcoxon(diff, alternative="two-sided", zero_method="wilcox")
    sd = float(np.std(diff, ddof=1)) if len(diff) > 1 else 0.0
    cohens_d = float(np.mean(diff) / sd) if sd > 1e-12 else 0.0
    # Cliff's delta (non-parametric effect size in [-1, 1])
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


def compare_two_runs_track_a(
    recs_a: list[dict[str, Any]],
    recs_b: list[dict[str, Any]],
    *,
    name_a: str,
    name_b: str,
) -> dict[str, Any]:
    """Paired statistical comparison on the exact intersection of Track A item_ids."""
    map_a = {r["item_id"]: r for r in recs_a if r.get("track") == "A" and r.get("is_correct") is not None}
    map_b = {r["item_id"]: r for r in recs_b if r.get("track") == "A" and r.get("is_correct") is not None}
    common = sorted(set(map_a.keys()) & set(map_b.keys()))
    if not common:
        return {"name_a": name_a, "name_b": name_b, "n_paired": 0}

    ya = [1 if map_a[i]["is_correct"] else 0 for i in common]
    yb = [1 if map_b[i]["is_correct"] else 0 for i in common]
    ba = [(float(map_a[i]["calibrated_confidence"]) - ya[k]) ** 2 for k, i in enumerate(common)]
    bb = [(float(map_b[i]["calibrated_confidence"]) - yb[k]) ** 2 for k, i in enumerate(common)]

    return {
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

"""Tests for the R12 seed-replication stage and analysis (preregistration §11).

Global context: R12 must (i) run exactly the seed-1 R01-R06 configurations and (ii) analyse three replicates with
item as the unit. The strongest offline check uses the real seed-1 logs: if seeds 2 and 3 are copies of seed 1, the
pooled analysis must reproduce the preregistered seed-1 numbers exactly and report zero seed variability.
"""

from __future__ import annotations

import json
import shutil
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pytest

from tgfd.cli import core_config
from tgfd.config import CORE_RUNS, RUNS_DIR
from tgfd.eval.metrics import compute_ece, ece_bin_index
from tgfd.eval.seeds import _h1_literal, item_cluster_ece_diff, item_cluster_ratio_diff, seed_replication_analysis

HAVE_LOGS = all((RUNS_DIR / f"{p}_{n}" / "items.jsonl").exists() for p, n in CORE_RUNS)


@pytest.mark.skipif(not HAVE_LOGS, reason="needs the logged seed-1 runs")
def test_core_config_matches_logged_seed1_manifests() -> None:
    for prefix, name in CORE_RUNS:
        logged = json.loads((RUNS_DIR / f"{prefix}_{name}" / "manifest.json").read_text(encoding="utf-8"))["config"]
        mine = json.loads(json.dumps(asdict(core_config(name))))
        # synthetic_confederates (R08b) was added after R01-R06 ran; its default 0 is the behaviour they had.
        assert mine.pop("synthetic_confederates") == 0 and logged.pop("synthetic_confederates", 0) == 0
        assert mine == logged, (prefix, name)
        r12 = json.loads(json.dumps(asdict(core_config(name, seed_idx=2))))
        r12.pop("synthetic_confederates")
        assert {k for k in r12 if r12[k] != logged.get(k)} == {"run_id", "seed_idx"}
        assert r12["run_id"] == f"R12_s2_{name}"


def test_ece_bin_index_edge_conventions() -> None:
    p = [0.0, 0.1, 0.3, 0.6, 0.7, 0.95, 1.0]
    assert ece_bin_index(p, binning="right_closed").tolist() == [0, 0, 2, 5, 6, 9, 9]  # Guo: (m/M, (m+1)/M]
    assert ece_bin_index(p, binning="left_closed").tolist() == [0, 1, 3, 6, 7, 9, 9]  # [m/M, (m+1)/M)
    # Frozen float-linspace estimator: 0.3/0.6/0.7 fall to the lower bin, 0.1 to the upper one (preregistration §10).
    assert ece_bin_index(p, binning="linspace_left_closed").tolist() == [0, 1, 2, 5, 6, 9, 9]


def test_item_cluster_ece_diff_point_estimate_and_null() -> None:
    rng = np.random.default_rng(1)
    p = np.round(rng.uniform(0.3, 1.0, size=(20, 3)), 1)
    y = (rng.uniform(size=(20, 3)) < p).astype(float)
    for b in ("right_closed", "linspace_left_closed"):
        res = item_cluster_ece_diff(y, p, y, p, binning=b, n_resamples=500)
        assert res["ece_a"] == pytest.approx(compute_ece(y.ravel().astype(int).tolist(), p.ravel().tolist(), binning=b)[0])
        assert res["diff"] == 0.0 and res["ci_lo"] == 0.0 and res["ci_hi"] == 0.0  # identical arms -> degenerate at 0


def test_item_cluster_ratio_diff_matches_pooled_means() -> None:
    res = item_cluster_ratio_diff(np.array([-0.2, 0.0, -0.1]), np.array([2.0, 0.0, 1.0]), np.array([0.1, 0.1, 0.0]), np.array([1.0, 1.0, 0.0]), n_resamples=200)
    assert res["mean_a"] == pytest.approx(-0.1) and res["mean_b"] == pytest.approx(0.1) and res["diff"] == pytest.approx(-0.2)


def _tests(acc_g: float, acc_v: float, p_acc: float, br_g: float, br_v: float, p_br: float, sc_worse: bool) -> dict:
    t = lambda a, b, p, lo, hi: {"mean_a": a, "mean_b": b, "wilcoxon": {"p_value": p}, "item_ci": {"ci_lo": lo, "ci_hi": hi}}  # noqa: E731
    sc = {"accuracy": t(0.7, 0.8, 0.5, -0.2, -0.01), "brier": t(0.2, 0.1, 0.5, 0.01, 0.2)} if sc_worse else {"accuracy": t(0.8, 0.8, 1.0, -0.1, 0.1), "brier": t(0.1, 0.1, 1.0, -0.1, 0.1)}
    return {
        "vanilla_mad": {"accuracy": t(acc_g, acc_v, p_acc, 0, 0), "brier": t(br_g, br_v, p_br, 0, 0)},
        "adversarial_zerosum": {"accuracy": t(0.8, 0.8, 1.0, 0, 0), "brier": t(0.1, 0.1, 1.0, 0, 0)},
        "sc_matched": sc,
    }


def test_h1_literal_rule() -> None:
    p_key = lambda t: t["wilcoxon"]["p_value"]  # noqa: E731
    assert _h1_literal(_tests(0.9, 0.8, 0.0001, 0.1, 0.1, 1.0, False), p_key, "item_ci")["literal_outcome"] == "NOT_FALSIFIED"
    assert _h1_literal(_tests(0.9, 0.8, 0.2, 0.1, 0.1, 1.0, False), p_key, "item_ci")["literal_outcome"] == "FALSIFIED"  # not significant
    assert _h1_literal(_tests(0.8, 0.9, 0.0001, 0.1, 0.1, 1.0, False), p_key, "item_ci")["literal_outcome"] == "FALSIFIED"  # wrong direction
    assert _h1_literal(_tests(0.9, 0.8, 0.0001, 0.1, 0.1, 1.0, True), p_key, "item_ci")["literal_outcome"] == "FALSIFIED"  # worse than SC


def test_no_replicates_status(tmp_path: Path) -> None:
    assert seed_replication_analysis(tmp_path / "runs", tmp_path / "seeds")["status"] == "no_replicates"


@pytest.mark.skipif(not HAVE_LOGS, reason="needs the logged seed-1 runs")
def test_triplicated_seed1_reproduces_preregistered_seed1_numbers(tmp_path: Path) -> None:
    seeds_dir = tmp_path / "runs_seeds"
    for prefix, name in CORE_RUNS:
        for k in (2, 3):
            dst = seeds_dir / f"R12_s{k}_{name}"
            dst.mkdir(parents=True)
            shutil.copy(RUNS_DIR / f"{prefix}_{name}" / "items.jsonl", dst / "items.jsonl")
    res = seed_replication_analysis(RUNS_DIR, seeds_dir)
    assert res["status"] == "complete" and res["seeds_used"] == [1, 2, 3] and res["n_items"] == 45
    # Identical replicates: no seed variability and pooled ECE equal to the seed-1 values (frozen 0.1084 vs 0.0640).
    assert all(v["item_instability"] == 0.0 and v["sd"]["accuracy"] == pytest.approx(0.0, abs=1e-12) for v in res["per_seed"].values())
    assert res["rh3"]["ece_frozen"]["ece_a"] == pytest.approx(0.10844, abs=5e-5)
    assert res["rh3"]["ece_frozen"]["ece_b"] == pytest.approx(0.06400, abs=5e-5)
    assert res["rh3"]["literal_outcome"] == "FALSIFIED" and res["rh1"]["literal_outcome"] == "FALSIFIED"
    assert res["pooled"]["gfd_full"]["accuracy"] == pytest.approx(37 / 45)
    # Per-item means of identical seeds equal seed 1, so the Brier Wilcoxon equals the seed-1 per-item Wilcoxon.
    assert res["rh1"]["tests"]["vanilla_mad"]["brier"]["wilcoxon"]["p_value"] == pytest.approx(0.0248, abs=5e-4)
    assert res["ra1"]["overrides"]["r_to_w"] == 6 and res["ra1"]["overrides"]["w_to_r"] == 0  # 3 x seed-1 (2, 0)
    assert res["rm1"]["pooled"]["gfd_full"]["any_change"] == 27 and res["rm1"]["pooled"]["vanilla_mad"]["any_change"] == 57
    assert {s: v["h1"]["literal_outcome"] for s, v in res["per_seed_literal"].items()} == {"1": "FALSIFIED", "2": "FALSIFIED", "3": "FALSIFIED"}

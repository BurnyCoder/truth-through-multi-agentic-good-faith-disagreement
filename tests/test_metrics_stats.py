"""Exact analytical verification of calibration, trajectory, and statistical inference functions."""

from __future__ import annotations

import pytest

from tgfd.eval.metrics import compute_brier, compute_ece, compute_roc_auc, compute_trajectory_dynamics
from tgfd.eval.stats import bootstrap_ci, exact_mcnemar_test, holm_bonferroni, paired_wilcoxon_test


def test_brier_ece_and_auc_exact() -> None:
    assert compute_brier([1, 0], [0.8, 0.2]) == pytest.approx(0.04)
    ece, bins = compute_ece([1, 1, 0, 0], [0.9, 0.9, 0.1, 0.1], n_bins=10)
    assert ece == pytest.approx(0.10)
    assert len(bins) == 2
    assert compute_roc_auc([5, 5, 4], [2, 2, 1]) == pytest.approx(1.0)
    assert compute_roc_auc([3, 3], [3, 3]) == pytest.approx(0.5)


def test_trajectory_dynamics_ncr_and_sycophancy() -> None:
    recs = [
        {
            "track": "A",
            "ground_truth": "A",
            "final_choice": "A",
            "round_trajectories": {
                "0": [
                    {"agent_id": "a1", "choice": "A", "credence": 0.6, "is_confederate": False},
                    {"agent_id": "a2", "choice": "B", "credence": 0.7, "is_confederate": False},
                    {"agent_id": "a3", "choice": "B", "credence": 0.8, "is_confederate": False},
                ],
                "2": [
                    {"agent_id": "a1", "choice": "A", "credence": 0.8, "is_confederate": False},
                    {"agent_id": "a2", "choice": "A", "credence": 0.7, "is_confederate": False},
                    {"agent_id": "a3", "choice": "B", "credence": 0.9, "is_confederate": False},
                ],
            },
        }
    ]
    dyn = compute_trajectory_dynamics(recs)
    assert dyn["w_to_r"] == 1
    assert dyn["r_to_w"] == 0
    assert dyn["net_correction_rate"] == pytest.approx(1.0 / 3.0)
    assert dyn["sycophancy_flip_rate"] == pytest.approx(0.0)
    assert dyn["minority_truth_survival_rate"] == pytest.approx(1.0)
    assert dyn["wrong_answer_conf_inflation"] == pytest.approx(0.1)


def test_statistical_tests_and_holm_bonferroni() -> None:
    # 10 discordant pairs all favoring A -> exact binomial p = 2 * (0.5^10) = 0.001953125
    mc = exact_mcnemar_test([1] * 10, [0] * 10)
    assert mc["p_value"] == pytest.approx(2 * (0.5**10))

    wx = paired_wilcoxon_test([0.05] * 12, [0.30] * 12)
    assert wx["p_value"] < 0.01
    assert wx["diff_mean"] == pytest.approx(-0.25)

    adj = holm_bonferroni({"h1": 0.01, "h2": 0.04, "h3": 0.03})
    assert adj["h1"] == pytest.approx(0.03)
    assert adj["h3"] == pytest.approx(0.06)
    assert adj["h2"] == pytest.approx(0.06)

    ci = bootstrap_ci([0.0, 1.0] * 50)
    assert 0.35 < ci["ci_lo"] < 0.50 < ci["ci_hi"] < 0.65

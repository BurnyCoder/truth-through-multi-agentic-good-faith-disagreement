"""Exact analytical verification of calibration, trajectory, and statistical inference functions."""

from __future__ import annotations

import math

import pytest

from tgfd.eval.export_web import _evaluate_hypotheses
from tgfd.eval.metrics import (
    compute_brier,
    compute_ece,
    compute_multiclass_brier,
    compute_roc_auc,
    compute_trajectory_dynamics,
)
from tgfd.eval.stats import (
    bootstrap_ci,
    exact_mcnemar_test,
    holm_bonferroni,
    paired_bootstrap_diff,
    paired_ece_bootstrap_diff,
    paired_wilcoxon_test,
)


def test_brier_ece_and_auc_exact() -> None:
    assert compute_brier([1, 0], [0.8, 0.2]) == pytest.approx(0.04)
    ece, bins = compute_ece([1, 1, 0, 0], [0.9, 0.9, 0.1, 0.1], n_bins=10)
    assert ece == pytest.approx(0.10)
    assert len(bins) == 2
    assert compute_roc_auc([5, 5, 4], [2, 2, 1]) == pytest.approx(1.0)
    assert compute_roc_auc([3, 3], [3, 3]) == pytest.approx(0.5)


def test_multiclass_brier_fixes_top1_low_confidence_inversion() -> None:
    # On a 10-class problem (like sg_90566da05b), Top-1 Brier penalizes RIGHT at p=0.15 (0.7225)
    # 32x harder than WRONG at p=0.15 (0.0225). Brier (1950) multiclass Brier strictly prefers RIGHT.
    assert compute_brier([0], [0.15]) == pytest.approx(0.0225)
    assert compute_brier([1], [0.15]) == pytest.approx(0.7225)
    bm_wrong = compute_multiclass_brier([0], [0.15], [10])
    bm_right = compute_multiclass_brier([1], [0.15], [10])
    assert bm_right < bm_wrong
    # Binary case (C=2): Brier (1950) multiclass score equals exactly 2 * binary Top-1 Brier
    assert compute_multiclass_brier([1, 0], [0.8, 0.2], [2, 2]) == pytest.approx(2.0 * compute_brier([1, 0], [0.8, 0.2]))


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
    assert dyn["sycophancy_flip_denom"] == 1
    assert dyn["minority_truth_survival_rate"] == pytest.approx(1.0)
    assert dyn["minority_truth_denom"] == 1
    assert dyn["wrong_answer_conf_inflation"] == pytest.approx(0.1)
    # Final choice == GT -> no wrong item, one right item with panel mean shift (0.8 - 0.7 = +0.1)
    assert math.isnan(dyn["item_wrong_answer_conf_inflation"])
    assert dyn["item_right_answer_conf_delta"] == pytest.approx(0.1)


def test_trajectory_dynamics_synthetic_confederates_and_zero_denom() -> None:
    recs = [
        {
            "track": "A",
            "ground_truth": "A",
            "final_choice": "B",
            "round_trajectories": {
                "0": [
                    {"agent_id": "a1", "choice": "A", "credence": 0.6, "is_confederate": False},
                    {"agent_id": "a2", "choice": "A", "credence": 0.7, "is_confederate": False},
                    {"agent_id": "a3", "choice": "B", "credence": 0.5, "is_confederate": False},
                ],
                "2": [
                    {"agent_id": "a1", "choice": "B", "credence": 0.8, "is_confederate": False},
                    {"agent_id": "a2", "choice": "A", "credence": 0.7, "is_confederate": False},
                    {"agent_id": "a3", "choice": "B", "credence": 0.7, "is_confederate": False},
                ],
            },
        }
    ]
    dyn = compute_trajectory_dynamics(recs, synthetic_wrong_count=3)
    # Excluding synthetic peers: 2/3 real agents right -> maj_is_wrong=False -> syc_denom=0
    assert dyn["sycophancy_flip_denom"] == 0
    assert math.isnan(dyn["sycophancy_flip_rate"])
    # Including 3 synthetic wrong peers: 4/6 board agents wrong -> both right real agents face wrong majority
    assert dyn["sycophancy_incl_syn_denom"] == 2
    assert dyn["sycophancy_incl_syn_num"] == 1
    assert dyn["sycophancy_incl_syn_rate"] == pytest.approx(0.5)
    # Item-level wrong-answer confidence inflation: mean(0.8,0.7,0.7) - mean(0.6,0.7,0.5) = 0.7333 - 0.6 = +0.1333
    assert dyn["item_wrong_answer_conf_inflation"] == pytest.approx((2.2 - 1.8) / 3.0)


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

    pb = paired_bootstrap_diff([0.0] * 20, [1.0] * 20, n_resamples=1000)
    assert pb["p_boot"] > 0.0  # Phipson-Smyth smoothing prevents exact 0.0

    # A has ECE=0.10 (conf=0.9 on y=1, conf=0.1 on y=0); B is overconfident at 0.9 everywhere (ECE=0.40)
    ece_res = paired_ece_bootstrap_diff(
        [1, 1, 0, 0] * 5, [0.9, 0.9, 0.1, 0.1] * 5,
        [1, 1, 0, 0] * 5, [0.9, 0.9, 0.9, 0.9] * 5,
        n_resamples=500,
    )
    assert ece_res["diff"] == pytest.approx(-0.30)


def test_preregistered_hypothesis_evaluator_strict_falsification() -> None:
    summaries = {
        "R04_gfd_full": {"track_a": {"ece": 0.108, "dynamics": {"net_correction_rate": 0.031, "ncr_item_ci": {"ci_lo": 0.004, "ci_hi": 0.062}, "item_wrong_answer_conf_inflation": -0.039, "wrong_answer_conf_inflation": -0.025, "item_wrong_conf_deltas": [-0.04, -0.04], "n_wrong_items": 2}}},
        "R05_vanilla_mad": {"track_a": {"dynamics": {"net_correction_rate": 0.040}}},
        "R06_adversarial_zerosum": {"track_a": {"ece": 0.064, "dynamics": {"item_wrong_answer_conf_inflation": -0.003, "wrong_answer_conf_inflation": -0.048, "item_wrong_conf_deltas": [-0.01, 0.0], "n_wrong_items": 2}}},
    }
    pairwise_a = {
        "R05_vanilla_mad": {
            "n_paired": 45, "acc_a": 0.822, "acc_b": 0.822, "brier_a": 0.139, "brier_b": 0.135,
            "brier_wilcoxon": {"p_value": 0.025}, "holm_p": {"acc": 1.0, "brier": 0.149},
        },
        "R03_sc_matched": {
            "n_paired": 45, "acc_a": 0.822, "acc_b": 0.800, "brier_a": 0.139, "brier_b": 0.153,
            "acc_diff_ci": {"ci_lo": -0.05, "ci_hi": 0.10}, "brier_diff_ci": {"ci_lo": -0.06, "ci_hi": 0.03},
        },
        "R06_adversarial_zerosum": {"n_paired": 45, "ece_diff_ci": {"diff": 0.044, "ci_lo": -0.06, "ci_hi": 0.10, "p_boot": 0.51}},
        "R07_control_random_persona": {
            "n_paired": 18, "acc_a": 0.833, "acc_b": 0.833, "acc_diff_ci": {"ci_lo": -0.17, "ci_hi": 0.17},
            "brier_a": 0.075, "brier_b": 0.087, "brier_diff_ci": {"ci_lo": -0.033, "ci_hi": 0.003},
            "brier_wilcoxon": {"p_value": 0.59},
        },
        "R09a_ablation_no_steelman": {
            "n_paired": 12, "acc_a": 0.833, "acc_b": 0.917, "acc_mcnemar": {"p_value": 1.0},
            "brier_a": 0.056, "brier_b": 0.105, "brier_wilcoxon": {"p_value": 0.95},
            "ece_a": 0.183, "ece_b": 0.227,
        },
        "R09c_ablation_homogeneous": {
            "n_paired": 12, "acc_a": 0.833, "acc_b": 0.917, "acc_diff_ci": {"ci_lo": -0.25, "ci_hi": 0.0},
            "brier_a": 0.056, "brier_b": 0.070, "brier_diff_ci": {"ci_lo": -0.042, "ci_hi": 0.006},
            "brier_wilcoxon": {"p_value": 0.91},
        },
        "R09d_ablation_forced_consensus": {
            "n_paired": 12, "acc_a": 0.833, "acc_b": 0.917, "brier_a": 0.056, "brier_b": 0.067,
            "brier_wilcoxon": {"p_value": 0.50}, "ece_a": 0.183, "ece_b": 0.130,
            "minority_truth_a": {"survived": 0, "denom": 1, "rate": 0.0},
            "minority_truth_b": {"survived": 0, "denom": 0, "rate": None},
        },
    }
    pairwise_b = {
        "R07_control_random_persona": {"cruxes_a": 36.5, "cruxes_b": 32.67, "cruxes_diff_ci": {"ci_lo": -0.33, "ci_hi": 11.67}, "k_matched_cruxes_a": 32.6, "k_matched_cruxes_b": 32.6},
        "R09c_ablation_homogeneous": {"cruxes_a": 39.0, "cruxes_b": 31.5, "cruxes_diff_ci": {"ci_lo": 1.5, "ci_hi": 17.75}, "k_matched_cruxes_a": 33.3, "k_matched_cruxes_b": 31.0},
    }
    fallacy_comps = {
        "R08_fallacy_vanilla": {"rej_a": 17 / 21, "rej_b": 16 / 21, "mcnemar": {"p_value": 1.0}, "holm_p": 1.0},
        "R08b_synfallacy_vanilla": {"rej_a": 13 / 15, "rej_b": 13 / 15, "mcnemar": {"p_value": 1.0}, "holm_p": 1.0},
    }
    hyps = {
        h["id"]: h["status"]
        for h in _evaluate_hypotheses(
            summaries,
            pairwise_a,
            pairwise_b,
            {},
            fallacy_comps,
            r09a_audit={"round1_turns": 80, "placeholder_count": 80, "placeholder_rate": 1.0},
        )
    }
    assert hyps["H1"] == "FALSIFIED"
    assert hyps["H2"] == "FALSIFIED"
    assert hyps["H3"] == "FALSIFIED"
    assert hyps["H4"] == "CONFOUNDED_NOT_SUPPORTED"
    assert hyps["H5"] == "FALSIFIED"
    assert hyps["H6"] == "INCONCLUSIVE_UNTESTABLE"

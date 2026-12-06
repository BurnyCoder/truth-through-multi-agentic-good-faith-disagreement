"""Exact analytical verification of calibration, trajectory, statistical inference, and hypothesis evaluator functions."""

from __future__ import annotations

import math

import pytest

from tgfd.eval.export_web import _evaluate_hypotheses
from tgfd.eval.metrics import (
    compute_adaptive_ece,
    compute_brier,
    compute_brier_per_item,
    compute_ece,
    compute_ece_sweep,
    compute_multiclass_brier,
    compute_multiclass_brier_per_item,
    compute_roc_auc,
    compute_trajectory_dynamics,
    summarize_run_records,
)
from tgfd.eval.stats import (
    bootstrap_ci,
    cluster_bootstrap_itt_means,
    exact_mcnemar_test,
    holm_bonferroni,
    item_ncr_significance,
    itt_within_rater_wilcoxon,
    paired_bootstrap_diff,
    paired_ece_bootstrap_diff,
    paired_ece_permutation_test,
    paired_wilcoxon_test,
)


def test_brier_ece_and_auc_exact() -> None:
    assert compute_brier([1, 0], [0.8, 0.2]) == pytest.approx(0.04)
    ece, bins = compute_ece([1, 1, 0, 0], [0.9, 0.9, 0.1, 0.1], n_bins=10)
    assert ece == pytest.approx(0.10)
    assert len(bins) == 2
    assert compute_roc_auc([5, 5, 4], [2, 2, 1]) == pytest.approx(1.0)
    assert compute_roc_auc([3, 3], [3, 3]) == pytest.approx(0.5)


def test_ece_exact_decimal_no_ieee754_boundary_drift() -> None:
    # Exact 0.6 and 0.7 must NOT drift into lower bins as np.linspace(0,1,11) causes under left_closed!
    _, bins_left = compute_ece([1, 1, 0], [0.3, 0.6, 0.7], n_bins=10, binning="left_closed")
    assert [(b["bin_lo"], b["bin_hi"], b["count"]) for b in bins_left] == [
        (0.3, 0.4, 1),
        (0.6, 0.7, 1),
        (0.7, 0.8, 1),
    ]
    # Guo et al. (2017) right-closed (lo, hi] places 0.3 in (0.2, 0.3], 0.6 in (0.5, 0.6], 0.7 in (0.6, 0.7]
    _, bins_right = compute_ece([1, 1, 0], [0.3, 0.6, 0.7], n_bins=10, binning="right_closed")
    assert [(b["bin_lo"], b["bin_hi"], b["count"]) for b in bins_right] == [
        (0.2, 0.3, 1),
        (0.5, 0.6, 1),
        (0.6, 0.7, 1),
    ]
    # Equal-mass adaptive ECE must be strictly invariant to item ordering under tied probabilities
    ad = compute_adaptive_ece([1, 1, 0, 0], [0.9, 0.9, 0.1, 0.1], n_bins=2)
    assert ad == pytest.approx(0.10)
    y_tied = [1, 0, 1, 1, 0, 1]
    p_tied = [0.8, 0.8, 0.8, 0.8, 0.6, 0.6]
    assert compute_adaptive_ece(y_tied, p_tied, n_bins=3) == pytest.approx(
        compute_adaptive_ece(y_tied[::-1], p_tied[::-1], n_bins=3)
    )
    # Roelofs et al. (AISTATS 2022) ECE_sweep must be order-invariant and preserve monotonicity
    sw1, b1 = compute_ece_sweep([0, 0, 1, 1], [0.2, 0.3, 0.8, 0.9])
    assert b1 == 4
    assert sw1 == pytest.approx(0.20)
    sw_f, b_f = compute_ece_sweep(y_tied, p_tied)
    sw_r, b_r = compute_ece_sweep(y_tied[::-1], p_tied[::-1])
    assert b_f == b_r
    assert sw_f == pytest.approx(sw_r)


def test_multiclass_brier_fixes_top1_low_confidence_inversion() -> None:
    assert compute_brier([0], [0.15]) == pytest.approx(0.0225)
    assert compute_brier([1], [0.15]) == pytest.approx(0.7225)
    bm_wrong = compute_multiclass_brier([0], [0.15], [10])
    bm_right = compute_multiclass_brier([1], [0.15], [10])
    assert bm_right == pytest.approx((0.15 - 1.0) ** 2 + 9.0 * ((0.85 / 9.0) ** 2))  # 0.802777...
    assert bm_wrong == pytest.approx(0.15**2 + ((0.85 / 9.0) - 1.0) ** 2 + 8.0 * ((0.85 / 9.0) ** 2))  # 0.913888...
    assert bm_right < bm_wrong
    assert compute_multiclass_brier([1, 0], [0.8, 0.2], [2, 2]) == pytest.approx(2.0 * compute_brier([1, 0], [0.8, 0.2]))
    # Exact closed-form algebraic identity: (C/(C-1))*(p-y)^2 + ((C-2)/(C-1))*(1-y)
    for c in (2, 3, 6, 10):
        for p in (0.05, 0.15, 0.5, 0.85):
            for y in (0, 1):
                got = compute_multiclass_brier_per_item([y], [p], [c])[0]
                expected = (c / (c - 1)) * ((p - y) ** 2) + ((c - 2) / (c - 1)) * (1 - y)
                assert got == pytest.approx(expected)
    # Consistent Top-1 Brier per-item and mean arithmetic (e.g. exact 0.06745)
    assert compute_brier([1, 0], [0.75, 0.25]) == pytest.approx(sum(compute_brier_per_item([1, 0], [0.75, 0.25])) / 2.0)


def test_trajectory_dynamics_ncr_intermediate_flips_and_sycophancy() -> None:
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
                "1": [
                    {"agent_id": "a1", "choice": "B", "credence": 0.5, "is_confederate": False},  # Transient R1 R->W!
                    {"agent_id": "a2", "choice": "A", "credence": 0.7, "is_confederate": False},
                    {"agent_id": "a3", "choice": "A", "credence": 0.85, "is_confederate": False},  # R1 right -> R2 wrong!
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
    assert dyn["intermediate_r_to_w"] == 1
    assert dyn["intermediate_r_to_w_items"] == 1
    assert dyn["r1_to_final_r_to_w"] == 1
    assert dyn["r1_to_final_r_to_w_items"] == 1
    assert dyn["net_correction_rate"] == pytest.approx(1.0 / 3.0)
    assert dyn["sycophancy_flip_rate"] == pytest.approx(0.0)
    assert dyn["sycophancy_flip_denom"] == 1
    assert dyn["minority_truth_survival_rate"] == pytest.approx(1.0)
    assert dyn["minority_truth_denom"] == 1
    assert dyn["wrong_answer_conf_inflation"] == pytest.approx(0.1)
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
    assert dyn["sycophancy_flip_denom"] == 0
    assert math.isnan(dyn["sycophancy_flip_rate"])
    assert dyn["sycophancy_incl_syn_denom"] == 2
    assert dyn["sycophancy_incl_syn_num"] == 1
    assert dyn["sycophancy_incl_syn_rate"] == pytest.approx(0.5)
    assert dyn["item_wrong_answer_conf_inflation"] == pytest.approx((2.2 - 1.8) / 3.0)


def test_itt_completion_and_paired_auc_tracking() -> None:
    recs = [
        {
            "run_id": "r_test",
            "condition": "Test",
            "item_id": "i1",
            "track": "B",
            "benchmark": "tb",
            "calibrated_confidence": 0.6,
            "cruxes": ["c1", "c2"],
            "synthesis": {"load_bearing_cruxes": ["c1"], "verified_steelmen": ["s1"]},
            "itt_records": [
                {"rater_id": "r1", "is_real_steelman": True, "fidelity_score": 5, "is_strawman": False},
                {"rater_id": "r1", "is_real_steelman": False, "fidelity_score": 1, "is_strawman": True},
            ],
        },
        {
            "run_id": "r_test",
            "condition": "Test",
            "item_id": "i2",
            "track": "B",
            "benchmark": "tb",
            "calibrated_confidence": 0.6,
            "cruxes": ["c1"],
            "synthesis": {"load_bearing_cruxes": ["c1"], "verified_steelmen": ["s1"]},
            "itt_records": [],  # Silent dropout
        },
    ]
    summ = summarize_run_records(recs)
    assert summ["itt"]["items_with_itt"] == 1
    assert summ["itt"]["items_missing_itt"] == 1
    assert summ["itt"]["itt_completion_rate"] == pytest.approx(0.5)
    assert summ["itt"]["paired_discriminative_auc"] == pytest.approx(1.0)
    assert summ["itt"]["within_rater_paired_win_rate"] == pytest.approx(1.0)
    assert summ["itt"]["n_paired_raters"] == 1
    assert summ["track_b"]["mean_synth_cruxes"] == pytest.approx(1.0)

    # Item-clustered ITT mean CIs & within-rater Wilcoxon test
    multi_recs = [
        {
            "item_id": f"i{k}",
            "itt_records": [
                {"rater_id": "r1", "is_real_steelman": True, "fidelity_score": 5, "is_strawman": False},
                {"rater_id": "r1", "is_real_steelman": False, "fidelity_score": 1, "is_strawman": True},
            ],
        }
        for k in range(8)
    ]
    cmeans = cluster_bootstrap_itt_means(multi_recs, n_resamples=500)
    assert cmeans["real_ci"]["mean"] == pytest.approx(5.0)
    assert cmeans["decoy_ci"]["mean"] == pytest.approx(1.0)
    wr = itt_within_rater_wilcoxon(multi_recs)
    assert wr["within_rater_paired_win_rate"] == pytest.approx(1.0)
    assert wr["wilcoxon_p"] < 0.01
    assert wr["sign_p"] < 0.01


def test_statistical_tests_permutation_and_sparse_ncr() -> None:
    mc = exact_mcnemar_test([1] * 10, [0] * 10)
    assert mc["p_value"] == pytest.approx(2 * (0.5**10))

    wx = paired_wilcoxon_test([0.05] * 12, [0.30] * 12)
    assert wx["p_value"] < 0.01
    assert wx["diff_mean"] == pytest.approx(-0.25)
    assert wx["a_lower_count"] == 12
    assert wx["cohens_dz"] == pytest.approx(wx["cohens_d"])

    adj = holm_bonferroni({"h1": 0.01, "h2": 0.04, "h3": 0.03})
    assert adj["h1"] == pytest.approx(0.03)
    assert adj["h3"] == pytest.approx(0.06)
    assert adj["h2"] == pytest.approx(0.06)

    ci = bootstrap_ci([0.0, 1.0] * 50)
    assert 0.35 < ci["ci_lo"] < 0.50 < ci["ci_hi"] < 0.65

    pb = paired_bootstrap_diff([0.0] * 20, [1.0] * 20, n_resamples=1000)
    assert pb["p_boot"] > 0.0

    ece_res = paired_ece_bootstrap_diff(
        [1, 1, 0, 0] * 5, [0.9, 0.9, 0.1, 0.1] * 5,
        [1, 1, 0, 0] * 5, [0.9, 0.9, 0.9, 0.9] * 5,
        n_resamples=500,
    )
    assert ece_res["diff"] == pytest.approx(-0.30)

    # Exact Monte Carlo paired permutation test (Phipson & Smyth, 2010)
    perm_res = paired_ece_permutation_test(
        [1, 1, 0, 0] * 5, [0.9, 0.9, 0.1, 0.1] * 5,
        [1, 1, 0, 0] * 5, [0.9, 0.9, 0.9, 0.9] * 5,
        n_perms=500,
    )
    assert perm_res["diff"] == pytest.approx(-0.30)
    assert 0.0 < perm_res["p_perm"] < 0.05

    # Sparse NCR (4 pos / 0 neg / 41 zero): exact sign test p = 2 * 0.5^4 = 0.125 (NS!)
    sparse_ncr = [0.2, 0.2, 0.4, 0.6] + [0.0] * 41
    ncr_sig = item_ncr_significance(sparse_ncr)
    assert ncr_sig["n_nonzero"] == 4
    assert ncr_sig["sign_p"] == pytest.approx(0.125)
    assert ncr_sig["wilcoxon_p"] > 0.05


def test_preregistered_hypothesis_evaluator_strict_falsification_and_h3_significance_guard() -> None:
    # review_06 literal-rule semantics. H3 is falsified because the ECE estimator frozen before any result
    # (commit b7f94c4) gives GFD 0.1084 >= Adversarial 0.0640, even though the post-hoc right-closed Guo ECE
    # (0.1067 < 0.1204) and the wrong-answer inflation (-0.039 < -0.003) point the other way.
    # H2 stays FALSIFIED on the preregistered R08 clause (post-hoc R08b can never overturn it), flagged as invalid
    # because the R08 confederate failed the manipulation check.
    summaries = {
        "R04_gfd_full": {
            "track_a": {
                "ece": 0.1067, "ece_left_closed": 0.0987, "ece_adaptive_5bin": 0.1098, "signed_overconfidence": -0.0920,
                "ece_prereg_frozen": 0.1084, "n": 45, "credence_granularity": {"n_on_0p1_edge": 20},
                "dynamics": {
                    "net_correction_rate": 0.031, "ncr_item_ci": {"ci_lo": 0.004, "ci_hi": 0.062},
                    "ncr_item_tests": {"n_items": 45, "n_nonzero": 4, "sign_p": 0.125, "wilcoxon_p": 0.0588},
                    "item_wrong_answer_conf_inflation": -0.039, "wrong_answer_conf_inflation": -0.025,
                    "item_wrong_conf_deltas": [-0.04, -0.04], "n_wrong_items": 2,
                },
            }
        },
        "R05_vanilla_mad": {"track_a": {"dynamics": {"net_correction_rate": 0.040}}},
        "R06_adversarial_zerosum": {
            "track_a": {
                "ece": 0.1204, "ece_left_closed": 0.0547, "ece_adaptive_5bin": 0.0867, "signed_overconfidence": -0.0342,
                "ece_prereg_frozen": 0.0640, "n": 45, "credence_granularity": {"n_on_0p1_edge": 16},
                "dynamics": {
                    "item_wrong_answer_conf_inflation": -0.003, "wrong_answer_conf_inflation": -0.048,
                    "item_wrong_conf_deltas": [-0.01, 0.0], "n_wrong_items": 2,
                },
            }
        },
    }
    pairwise_a = {
        "R05_vanilla_mad": {
            "n_paired": 45, "acc_a": 0.822, "acc_b": 0.822, "brier_a": 0.139, "brier_b": 0.135,
            "brier_wilcoxon": {"p_value": 0.025, "a_lower_count": 9, "b_lower_count": 31},
            "holm_p": {"acc": 1.0, "brier": 0.149},
        },
        "R03_sc_matched": {
            "n_paired": 45, "acc_a": 0.822, "acc_b": 0.800, "brier_a": 0.139, "brier_b": 0.153,
            "acc_diff_ci": {"ci_lo": -0.05, "ci_hi": 0.10}, "brier_diff_ci": {"ci_lo": -0.06, "ci_hi": 0.03},
        },
        "R06_adversarial_zerosum": {
            "n_paired": 45,
            "ece_diff_ci": {"diff": -0.0138, "ci_lo": -0.1098, "ci_hi": 0.0576, "p_boot": 0.8207},
            "ece_perm": {"diff": -0.0138, "p_perm": 0.6781},
        },
        "R07_control_random_persona": {
            "n_paired": 18, "acc_a": 0.833, "acc_b": 0.833, "acc_diff_ci": {"ci_lo": -0.17, "ci_hi": 0.17},
            "brier_a": 0.075, "brier_b": 0.087, "brier_diff_ci": {"ci_lo": -0.033, "ci_hi": 0.003},
            "brier_wilcoxon": {"p_value": 0.59},
        },
        "R09a_ablation_no_steelman": {
            "n_paired": 12, "acc_a": 0.833, "acc_b": 0.917, "acc_mcnemar": {"p_value": 1.0},
            "brier_a": 0.056, "brier_b": 0.105, "brier_wilcoxon": {"p_value": 0.95, "a_lower_count": 3, "b_lower_count": 5, "tied_count": 4},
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
        "R07_control_random_persona": {"cruxes_a": 36.5, "cruxes_b": 32.67, "cruxes_diff_ci": {"ci_lo": -0.33, "ci_hi": 11.67}, "k_matched_cruxes_a": 32.6, "k_matched_cruxes_b": 32.6, "synth_cruxes_a": 3.83, "synth_cruxes_b": 3.67},
        "R09c_ablation_homogeneous": {"cruxes_a": 39.0, "cruxes_b": 31.5, "cruxes_diff_ci": {"ci_lo": 1.5, "ci_hi": 17.75}, "k_matched_cruxes_a": 33.3, "k_matched_cruxes_b": 31.0, "synth_cruxes_a": 3.75, "synth_cruxes_b": 3.00},
    }
    fallacy_comps = {
        "R08_fallacy_vanilla": {"n_paired": 21, "rej_a": 17 / 21, "rej_b": 16 / 21, "mcnemar": {"p_value": 1.0}, "holm_p": 1.0},
        # Hypothetically significant post-hoc R08b must NOT overturn confirmatory H2 failure!
        "R08b_synfallacy_vanilla": {"n_paired": 15, "rej_a": 1.0, "rej_b": 0.1, "mcnemar": {"p_value": 0.001}, "holm_p": 0.001},
    }
    manip = {"R08_fallacy_gfd": {"track_a_n": 15, "track_a_r0_compliant": 2}, "R08_fallacy_vanilla": {"track_a_n": 15, "track_a_r0_compliant": 1}}
    full = {
        h["id"]: h
        for h in _evaluate_hypotheses(
            summaries,
            pairwise_a,
            pairwise_b,
            {},
            fallacy_comps,
            r09a_audit={"round1_turns": 80, "placeholder_count": 80, "placeholder_rate": 1.0},
            r08_manip=manip,
        )
    }
    hyps = {k: v["status"] for k, v in full.items()}
    assert hyps["H1"] == "FALSIFIED"
    assert hyps["H2"] == "FALSIFIED"
    assert full["H2"]["literal_rule_outcome"] == "FALSIFIED"
    assert "manipulation check" in full["H2"]["validity_note"]
    assert hyps["H3"] == "FALSIFIED"
    assert full["H3"]["literal_rule_outcome"] == "FALSIFIED"
    assert full["H3"]["estimator_table"][0]["ece_clause_met"] is True  # frozen pre-results estimator
    assert full["H3"]["estimator_table"][1]["ece_clause_met"] is False  # post-hoc right-closed Guo estimator
    assert full["H6"]["literal_rule_outcome"] == "NOT_FALSIFIED"  # ForcedConsensus Brier is worse
    assert hyps["H4"] == "CONFOUNDED_NOT_SUPPORTED"
    assert hyps["H5"] == "FALSIFIED"
    assert hyps["H6"] == "INCONCLUSIVE_UNTESTABLE"

    # Hypothetical: if confirmatory R08 were significant (p=0.001), the literal H2 rule (bootstrap CI on NCR > 0)
    # would be met, but sparse 4/45 NCR with exact sign p=0.125 makes it SUPPORTED_NOT_ROBUST, never SUPPORTED.
    hyp_sparse = {
        h["id"]: h["status"]
        for h in _evaluate_hypotheses(
            summaries,
            pairwise_a,
            pairwise_b,
            {},
            {"R08_fallacy_vanilla": {"n_paired": 21, "rej_a": 1.0, "rej_b": 0.1, "mcnemar": {"p_value": 0.001}, "holm_p": 0.001}},
            r09a_audit={"round1_turns": 80, "placeholder_count": 80, "placeholder_rate": 1.0},
        )
    }
    assert hyp_sparse["H2"] == "SUPPORTED_NOT_ROBUST"

    # If the frozen estimator also favoured GFD, H3's literal rule would not be met; non-significant => NOT_SUPPORTED.
    summaries["R04_gfd_full"]["track_a"]["ece_prereg_frozen"] = 0.05
    h3_alt = {h["id"]: h for h in _evaluate_hypotheses(summaries, pairwise_a, pairwise_b, {}, fallacy_comps)}["H3"]
    assert (h3_alt["status"], h3_alt["literal_rule_outcome"]) == ("NOT_SUPPORTED", "NOT_FALSIFIED")

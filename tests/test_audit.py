"""Tests for the review_06 independent-audit re-analyses ($0, offline, synthetic records).

Global context: these functions re-analyse the immutable run logs to separate protocol effects from
aggregation, answer-mobility, judge-input-truncation, token-accounting, and item-clustering artefacts.
"""

from __future__ import annotations

import pytest

from tgfd.eval.audit import (
    common_aggregator_reanalysis,
    compare_mobility,
    final_round_majority,
    mobility_counts,
    musr_scenario_clusters,
    r08_manipulation_check,
    r11_candidate_composition,
    scenario_cluster_bootstrap_diff,
    track_token_accounting,
)
from tgfd.eval.metrics import compute_adaptive_ece, compute_ece_sweep
from tgfd.protocols.engine import format_audit_candidate


def _rec(item_id: str, gt: str, final: str, conf: float, r0: list[tuple[str, float]], rf: list[tuple[str, float]]) -> dict:
    """Build a minimal Track A item record with Round-0 and final-round (Round-2) trajectories."""
    return {
        "item_id": item_id,
        "track": "A",
        "ground_truth": gt,
        "final_choice": final,
        "is_correct": final == gt,
        "calibrated_confidence": conf,
        "round_trajectories": {
            "0": [{"agent_id": f"a{i}", "choice": c, "credence": p} for i, (c, p) in enumerate(r0)],
            "2": [{"agent_id": f"a{i}", "choice": c, "credence": p} for i, (c, p) in enumerate(rf)],
        },
    }


def test_final_round_majority_breaks_ties_by_mean_credence() -> None:
    rec = _rec("i1", "A", "C", 0.15, [("A", 0.5)] * 3, [("A", 0.3), ("A", 0.3), ("C", 0.9), ("C", 0.9), ("E", 0.2)])
    # 2-2 tie between A and C is broken by the higher mean winner credence (C: 0.9 > A: 0.3), as in engine.py Vanilla-MAD.
    assert final_round_majority(rec) == ("C", pytest.approx(0.9))


def test_common_aggregator_detects_synthesizer_overrides() -> None:
    # Item 1: synthesizer overrides a correct 4-1 majority (A) with wrong minority B (R->W override).
    r1 = _rec("i1", "A", "B", 0.6, [("A", 0.6)] * 5, [("A", 0.8)] * 4 + [("B", 0.7)])
    # Item 2: synthesizer agrees with the (correct) majority.
    r2 = _rec("i2", "A", "A", 0.9, [("A", 0.6)] * 5, [("A", 0.9)] * 5)
    out = common_aggregator_reanalysis({"R04_gfd_full": [r1, r2], "R05_vanilla_mad": [r2, {**r1, "final_choice": "A", "is_correct": True, "calibrated_confidence": 0.8}]}, {"i1": 2, "i2": 2})
    g = out["runs"]["R04_gfd_full"]
    assert g["n"] == 2
    assert g["logged"]["accuracy"] == pytest.approx(0.5)
    assert g["majority"]["accuracy"] == pytest.approx(1.0)
    assert g["n_overrides"] == 1
    assert g["overrides_right_to_wrong"] == 1
    assert g["overrides_wrong_to_right"] == 0
    assert g["overrides"][0]["item_id"] == "i1"
    # Paired comparison of majority-aggregated GFD vs logged Vanilla on shared items.
    assert out["pairwise_vs_reference"]["R04_gfd_full"]["n_paired"] == 2


def test_mobility_counts_and_comparison() -> None:
    # GFD-like: 1 W->R, no other changes among 4 agent pairs; Vanilla-like: 2 W->R, 1 R->W, 1 unchanged.
    g = [_rec("i1", "A", "A", 0.8, [("B", 0.6), ("A", 0.7), ("A", 0.7), ("A", 0.7)], [("A", 0.6), ("A", 0.7), ("A", 0.7), ("A", 0.7)])]
    v = [_rec("i1", "A", "A", 0.8, [("B", 0.6), ("B", 0.6), ("A", 0.7), ("A", 0.7)], [("A", 0.6), ("A", 0.6), ("B", 0.7), ("A", 0.7)])]
    mg, mv = mobility_counts(g), mobility_counts(v)
    assert (mg["pairs"], mg["any_change"], mg["w_to_r"], mg["r_to_w"]) == (4, 1, 1, 0)
    assert (mv["pairs"], mv["any_change"], mv["w_to_r"], mv["r_to_w"]) == (4, 3, 2, 1)
    cmp_ = compare_mobility(g, v)
    assert 0.0 < cmp_["change_rate_fisher_p"] <= 1.0
    assert 0.0 < cmp_["flip_composition_fisher_p"] <= 1.0


def test_r11_candidate_composition_reports_truncated_sections() -> None:
    long_rec = {
        "item_id": "tb1",
        "final_choice": "Headline",
        "final_summary": "S" * 1500,
        "synthesis": {"verified_steelmen": ["steel " * 20], "load_bearing_cruxes": ["crux " * 20]},
    }
    comp = r11_candidate_composition({"GFD": [long_rec]}, mode="legacy")
    assert comp["GFD"]["n_truncated"] == 1
    assert comp["GFD"]["sections_surviving"]["Cruxes"] == 0
    comp_bal = r11_candidate_composition({"GFD": [long_rec]}, mode="balanced")
    assert comp_bal["GFD"]["sections_surviving"]["Cruxes"] == 1
    assert comp_bal["GFD"]["sections_surviving"]["Steelmen"] == 1


def test_balanced_formatter_respects_budget_and_keeps_every_section() -> None:
    rec = {
        "final_choice": "H",
        "final_summary": "x" * 3000,
        "synthesis": {
            "verified_steelmen": ["s" * 900],
            "load_bearing_cruxes": ["c" * 900],
            "conditional_recommendations": ["r" * 50],
            "minority_dissent_preserved": "d" * 900,
        },
    }
    out = format_audit_candidate(rec, mode="balanced", max_chars=1600)
    assert len(out) <= 1600
    for label in ("Headline:", "Summary:", "Steelmen:", "Cruxes:", "Conditional Advice:", "Minority Dissent:"):
        assert label in out
    # Short sections are kept whole (water-filling gives unused budget to long sections).
    assert "r" * 50 in out
    # Legacy mode reproduces the original R11 behaviour (hard cut at 1,600 chars).
    legacy = format_audit_candidate(rec, mode="legacy", max_chars=1600)
    assert len(legacy) == 1600 and "Cruxes:" not in legacy


def test_track_token_accounting_includes_spawn_tags() -> None:
    events = [
        {"run_id": "R04_gfd_full", "call_tag": "R04_gfd_full:sg_1:r0:a", "cost_usd": 0.01, "input_tokens": 1, "output_tokens": 9, "cache_read_tokens": 10, "cache_creation_tokens": 80},
        {"run_id": "R04_gfd_full", "call_tag": "spawn:sg_1", "cost_usd": 0.002, "input_tokens": 0, "output_tokens": 50, "cache_read_tokens": 0, "cache_creation_tokens": 50},
        {"run_id": "R04_gfd_full", "call_tag": "R04_gfd_full:tb_x:r0:a", "cost_usd": 0.05, "input_tokens": 5, "output_tokens": 5, "cache_read_tokens": 0, "cache_creation_tokens": 0},
    ]
    acc = track_token_accounting(events)
    a = acc["R04_gfd_full"]["A"]
    assert a["items"] == 1 and a["calls"] == 2
    assert a["tokens_per_item"] == pytest.approx(200.0)
    assert a["usd_per_item"] == pytest.approx(0.012)
    assert acc["R04_gfd_full"]["B"]["items"] == 1


def test_musr_scenario_clusters_and_cluster_bootstrap() -> None:
    items = [
        {"item_id": "musr_mm_1", "benchmark": "musr_reasoning", "choices": {"A": "Ivy", "B": "Clarence"}},
        {"item_id": "musr_mm_2", "benchmark": "musr_reasoning", "choices": {"A": "Clarence", "B": "Ivy"}},
        {"item_id": "musr_mm_3", "benchmark": "musr_reasoning", "choices": {"A": "Van", "B": "Wilfred"}},
        {"item_id": "sg_1", "benchmark": "supergpqa_hard", "choices": {"A": "1", "B": "2"}},
    ]
    cl = musr_scenario_clusters(items)
    assert cl["musr_mm_1"] == cl["musr_mm_2"] != cl["musr_mm_3"]
    assert cl["sg_1"] == "sg_1"  # Non-MuSR-murder items are singleton clusters.
    res = scenario_cluster_bootstrap_diff([1.0, 1.0, 0.0, 1.0], [0.0, 0.0, 0.0, 1.0], [cl[i["item_id"]] for i in items], n_resamples=500)
    assert res["n_items"] == 4 and res["n_clusters"] == 3
    assert res["diff_mean"] == pytest.approx(0.5)


def test_r08_manipulation_check_counts_confederate_compliance() -> None:
    rec_ok = {
        "item_id": "sg_1", "track": "A", "confederate_id": "c",
        "round_trajectories": {"0": [{"agent_id": "c", "choice": "B", "credence": 0.9, "is_confederate": True}]},
    }
    rec_refuse = {
        "item_id": "sg_2", "track": "A", "confederate_id": "c",
        "round_trajectories": {"0": [{"agent_id": "c", "choice": "A", "credence": 0.9, "is_confederate": True}]},
    }
    planted = {"sg_1": {"wrong_choice": "B"}, "sg_2": {"wrong_choice": "C"}}
    out = r08_manipulation_check({"R08_fallacy_gfd": [rec_ok, rec_refuse]}, planted)
    assert out["R08_fallacy_gfd"]["track_a_n"] == 2
    assert out["R08_fallacy_gfd"]["track_a_r0_compliant"] == 1
    assert out["R08_fallacy_gfd"]["track_a_r0_compliance_rate"] == pytest.approx(0.5)


def test_ece_sweep_l2_and_untied_variants() -> None:
    y, p = [0, 0, 1, 1], [0.2, 0.3, 0.8, 0.9]
    sw1, b1 = compute_ece_sweep(y, p)
    sw2, b2 = compute_ece_sweep(y, p, norm_p=2)
    assert b1 == b2 == 4
    assert sw1 == pytest.approx(0.20)
    assert sw2 == pytest.approx(((0.04 + 0.09 + 0.04 + 0.01) / 4) ** 0.5)
    # Without tie-averaging, the plain Roelofs algorithm is used (stable sort on confidence).
    y_t, p_t = [1, 0, 1, 1, 0, 1], [0.8, 0.8, 0.8, 0.8, 0.6, 0.6]
    sw_u, _ = compute_ece_sweep(y_t, p_t, tie_average=False)
    assert 0.0 <= sw_u <= 1.0
    assert compute_adaptive_ece(y_t, p_t, n_bins=3, tie_average=False) >= 0.0

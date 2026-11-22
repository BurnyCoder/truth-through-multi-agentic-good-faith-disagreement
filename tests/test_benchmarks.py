"""Data hygiene, anti-leakage option shuffling, and Track B completeness tests."""

from __future__ import annotations

from collections import Counter

from tgfd.data.benchmarks import (
    _shuffle_choices_deterministically,
    build_track_b_items,
    select_stratified,
)
from tgfd.data.track_b_items import AI_ARCHITECTURE_PANEL, CONSCIOUSNESS_SHOWCASE_PANEL


def test_deterministic_choice_shuffling_removes_index0_leakage() -> None:
    # Verify across 40 synthetic items where correct_index=0 that ground_truth is spread across A/B/C/D!
    gt_letters = []
    for i in range(40):
        choices, gt = _shuffle_choices_deterministically(f"item_{i}", ["Right", "W1", "W2", "W3"], 0)
        assert choices[gt] == "Right"
        gt_letters.append(gt)
    counts = Counter(gt_letters)
    assert len(counts) == 4  # All 4 positions A, B, C, D used!
    # Verify determinism
    c1, g1 = _shuffle_choices_deterministically("item_7", ["Right", "W1", "W2", "W3"], 0)
    c2, g2 = _shuffle_choices_deterministically("item_7", ["Right", "W1", "W2", "W3"], 0)
    assert c1 == c2 and g1 == g2


def test_track_b_catalog_and_showcase_panels() -> None:
    items = build_track_b_items()
    assert len(items) == 24
    domains = Counter(it.domain for it in items)
    assert all(v == 6 for v in domains.values())
    assert len(CONSCIOUSNESS_SHOWCASE_PANEL) == 9
    assert len(AI_ARCHITECTURE_PANEL) == 5

    fallacy_items = [it for it in items if it.planted_fallacy is not None]
    assert len(fallacy_items) == 10

    strat = select_stratified(items, 8)
    assert len(strat) == 8
    assert all(v == 2 for v in Counter(it.domain for it in strat).values())

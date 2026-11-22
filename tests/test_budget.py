"""Unit tests for atomic three-layer budget enforcement ($0 API cost)."""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from tgfd.config import ABSOLUTE_MAX_BUDGET_USD
from tgfd.runtime.budget import BudgetExceededError, BudgetLedger


def test_cannot_exceed_immutable_ceiling(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        BudgetLedger(tmp_path / "l.json", tmp_path / "e.jsonl", hard_limit_usd=ABSOLUTE_MAX_BUDGET_USD + 0.01)


async def test_reserve_commit_and_restart_persistence(tmp_path: Path) -> None:
    lp, ep = tmp_path / "ledger.json", tmp_path / "events.jsonl"
    ledger = BudgetLedger(lp, ep, hard_limit_usd=1.00)

    r1 = await ledger.reserve(0.40)
    await ledger.commit(
        reserved_usd=r1,
        actual_usd=0.35,
        run_id="R01",
        call_tag="t1",
        model="claude-haiku-5-5",
        input_tokens=1000,
        output_tokens=500,
    )
    snap = ledger.snapshot()
    assert snap.spent_usd == pytest.approx(0.35)
    assert snap.reserved_usd == pytest.approx(0.0)
    assert snap.total_calls == 1

    # Simulated crash/restart: reload from disk
    reloaded = BudgetLedger(lp, ep, hard_limit_usd=1.00)
    assert reloaded.snapshot().spent_usd == pytest.approx(0.35)

    # Next reservation exceeding cap MUST abort immediately
    with pytest.raises(BudgetExceededError):
        await reloaded.reserve(0.70)

    # Release-on-failure restores reservation room cleanly
    r2 = await reloaded.reserve(0.50)
    await reloaded.release(r2)
    assert reloaded.snapshot().reserved_usd == pytest.approx(0.0)


async def test_concurrent_reservations_respect_cap(tmp_path: Path) -> None:
    ledger = BudgetLedger(tmp_path / "l.json", tmp_path / "e.jsonl", hard_limit_usd=0.50)

    async def _try() -> bool:
        try:
            await ledger.reserve(0.20)
            return True
        except BudgetExceededError:
            return False

    results = await asyncio.gather(*[_try() for _ in range(5)])
    assert sum(results) == 2  # 2 * 0.20 = 0.40 <= 0.50, 3rd would be 0.60 > 0.50

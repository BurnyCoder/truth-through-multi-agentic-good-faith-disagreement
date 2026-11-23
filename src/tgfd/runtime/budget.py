"""Atomic three-layer API budget guard enforcing the strict <= $10.00 ceiling."""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from tgfd.config import ABSOLUTE_MAX_BUDGET_USD


class BudgetExceededError(RuntimeError):
    """Raised immediately before launching any API call that would breach the hard spend cap."""


@dataclass
class BudgetSnapshot:
    spent_usd: float
    reserved_usd: float
    hard_limit_usd: float
    total_calls: int
    total_input_tokens: int
    total_output_tokens: int
    by_run_usd: dict[str, float]
    total_cache_read_tokens: int = 0
    total_cache_creation_tokens: int = 0

    @property
    def total_input_tokens_incl_cache(self) -> int:
        return self.total_input_tokens + self.total_cache_read_tokens + self.total_cache_creation_tokens

    @property
    def remaining_usd(self) -> float:
        return max(0.0, self.hard_limit_usd - self.spent_usd - self.reserved_usd)


class BudgetLedger:
    """Async-safe, disk-persisted spend tracker with pre-call reservation & atomic updates."""

    def __init__(
        self,
        ledger_path: Path,
        events_path: Path,
        hard_limit_usd: float = ABSOLUTE_MAX_BUDGET_USD,
    ) -> None:
        if hard_limit_usd > ABSOLUTE_MAX_BUDGET_USD:
            raise ValueError(
                f"hard_limit_usd ({hard_limit_usd:.2f}) exceeds immutable ceiling ({ABSOLUTE_MAX_BUDGET_USD:.2f})"
            )
        self.ledger_path = Path(ledger_path)
        self.events_path = Path(events_path)
        self.hard_limit_usd = float(hard_limit_usd)
        self._lock = asyncio.Lock()
        self._reserved_usd: float = 0.0
        self._state: dict[str, Any] = self._load_or_init()

    def _load_or_init(self) -> dict[str, Any]:
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self.events_path.parent.mkdir(parents=True, exist_ok=True)
        if self.ledger_path.exists():
            data = json.loads(self.ledger_path.read_text(encoding="utf-8"))
            data.setdefault("spent_usd", 0.0)
            data.setdefault("total_calls", 0)
            data.setdefault("total_input_tokens", 0)
            data.setdefault("total_cache_read_tokens", 0)
            data.setdefault("total_cache_creation_tokens", 0)
            data.setdefault("total_output_tokens", 0)
            data.setdefault("by_run_usd", {})
            return data
        state = {
            "spent_usd": 0.0,
            "hard_limit_usd": self.hard_limit_usd,
            "total_calls": 0,
            "total_input_tokens": 0,
            "total_cache_read_tokens": 0,
            "total_cache_creation_tokens": 0,
            "total_output_tokens": 0,
            "by_run_usd": {},
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        self._write_atomic(state)
        return state

    def _write_atomic(self, state: dict[str, Any]) -> None:
        state["hard_limit_usd"] = self.hard_limit_usd
        state["updated_at"] = datetime.now(timezone.utc).isoformat()
        tmp = self.ledger_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, indent=2), encoding="utf-8")
        tmp.replace(self.ledger_path)

    def snapshot(self) -> BudgetSnapshot:
        return BudgetSnapshot(
            spent_usd=float(self._state["spent_usd"]),
            reserved_usd=float(self._reserved_usd),
            hard_limit_usd=self.hard_limit_usd,
            total_calls=int(self._state["total_calls"]),
            total_input_tokens=int(self._state["total_input_tokens"]),
            total_output_tokens=int(self._state["total_output_tokens"]),
            by_run_usd=dict(self._state["by_run_usd"]),
            total_cache_read_tokens=int(self._state.get("total_cache_read_tokens", 0)),
            total_cache_creation_tokens=int(self._state.get("total_cache_creation_tokens", 0)),
        )

    async def reserve(self, estimated_usd: float) -> float:
        """Atomically reserve estimated spend prior to launching a subprocess call."""
        est = max(0.0, float(estimated_usd))
        async with self._lock:
            projected = float(self._state["spent_usd"]) + self._reserved_usd + est
            if projected > self.hard_limit_usd:
                raise BudgetExceededError(
                    f"Budget guard abort: spent=${self._state['spent_usd']:.4f} + "
                    f"reserved=${self._reserved_usd:.4f} + est=${est:.4f} = "
                    f"${projected:.4f} > hard_limit=${self.hard_limit_usd:.2f}"
                )
            self._reserved_usd += est
            return est

    async def release(self, reserved_usd: float) -> None:
        """Release a reservation if a call fails before incurring API cost."""
        async with self._lock:
            self._reserved_usd = max(0.0, self._reserved_usd - float(reserved_usd))

    async def commit(
        self,
        *,
        reserved_usd: float,
        actual_usd: float,
        run_id: str,
        call_tag: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        cache_read_tokens: int = 0,
        cache_creation_tokens: int = 0,
    ) -> BudgetSnapshot:
        """Commit actual call cost and append an immutable audit event."""
        cost = max(0.0, float(actual_usd))
        async with self._lock:
            self._reserved_usd = max(0.0, self._reserved_usd - float(reserved_usd))
            self._state["spent_usd"] = round(float(self._state["spent_usd"]) + cost, 8)
            self._state["total_calls"] = int(self._state["total_calls"]) + 1
            self._state["total_input_tokens"] = int(self._state["total_input_tokens"]) + int(input_tokens)
            self._state["total_cache_read_tokens"] = int(self._state.get("total_cache_read_tokens", 0)) + int(cache_read_tokens)
            self._state["total_cache_creation_tokens"] = int(self._state.get("total_cache_creation_tokens", 0)) + int(cache_creation_tokens)
            self._state["total_output_tokens"] = int(self._state["total_output_tokens"]) + int(output_tokens)
            by_run = self._state["by_run_usd"]
            by_run[run_id] = round(float(by_run.get(run_id, 0.0)) + cost, 8)
            self._write_atomic(self._state)

            event = {
                "ts": datetime.now(timezone.utc).isoformat(),
                "run_id": run_id,
                "call_tag": call_tag,
                "model": model,
                "cost_usd": cost,
                "cumulative_usd": self._state["spent_usd"],
                "input_tokens": int(input_tokens),
                "output_tokens": int(output_tokens),
                "cache_read_tokens": int(cache_read_tokens),
                "cache_creation_tokens": int(cache_creation_tokens),
            }
            with self.events_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(event) + "\n")
            return self.snapshot()

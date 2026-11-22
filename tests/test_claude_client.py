"""Unit tests for isolated Claude Code CLI adapter & schema inliner ($0 API cost)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from tgfd.config import RuntimeConfig
from tgfd.runtime.budget import BudgetExceededError, BudgetLedger
from tgfd.runtime.claude_client import ClaudeCodeClient
from tgfd.schemas import DirectAnswer, GoodFaithTurn, inline_json_schema


def test_inline_json_schema_removes_defs_and_refs() -> None:
    schema = inline_json_schema(GoodFaithTurn)
    dumped = json.dumps(schema)
    assert "$defs" not in dumped
    assert "$ref" not in dumped
    assert schema["type"] == "object"
    assert "steelman_of_opponent" in schema["properties"]


def test_build_command_enforces_bare_isolation_and_no_tools(tmp_path: Path) -> None:
    cfg = RuntimeConfig(ledger_path=tmp_path / "l.json", events_path=tmp_path / "e.jsonl")
    ledger = BudgetLedger(cfg.ledger_path, cfg.events_path, hard_limit_usd=5.0)
    client = ClaudeCodeClient(cfg, ledger, env={"ANTHROPIC_API_KEY": "sk-ant-test"})
    cmd = client.build_command(
        system_prompt="test sys",
        schema={"type": "object"},
        model="claude-haiku-5-5",
        effort="low",
    )
    assert "-p" in cmd
    assert "--bare" in cmd
    assert "--no-session-persistence" in cmd
    assert "--tools" in cmd and cmd[cmd.index("--tools") + 1] == ""
    assert "--output-format" in cmd and cmd[cmd.index("--output-format") + 1] == "json"
    assert "--max-budget-usd" in cmd


async def test_mocked_subprocess_parses_structured_output_and_cost(tmp_path: Path) -> None:
    cfg = RuntimeConfig(ledger_path=tmp_path / "l.json", events_path=tmp_path / "e.jsonl", max_retries=0)
    ledger = BudgetLedger(cfg.ledger_path, cfg.events_path, hard_limit_usd=1.0)
    client = ClaudeCodeClient(cfg, ledger, env={"ANTHROPIC_API_KEY": "sk-ant-test"})

    fake_envelope = {
        "is_error": False,
        "total_cost_usd": 0.00042,
        "duration_ms": 320,
        "session_id": "sess-123",
        "usage": {"input_tokens": 800, "output_tokens": 200},
        "structured_output": {
            "key_arguments": "2+2=4",
            "choice": "B",
            "answer_summary": "The answer is 4.",
            "credence": 0.99,
            "falsification_conditions": ["Arithmetic axioms redefined"],
        },
        "result": "",
    }

    fake_proc = AsyncMock()
    fake_proc.returncode = 0
    fake_proc.communicate = AsyncMock(return_value=(json.dumps(fake_envelope).encode(), b""))

    with patch("asyncio.create_subprocess_exec", return_value=fake_proc):
        res = await client.invoke_structured(
            system_prompt="sys",
            user_prompt="2+2?",
            response_model=DirectAnswer,
            run_id="R00_test",
            call_tag="test_1",
        )

    assert isinstance(res.parsed, DirectAnswer)
    assert res.parsed.choice == "B"
    assert res.cost_usd == pytest.approx(0.00042)
    assert ledger.snapshot().spent_usd == pytest.approx(0.00042)


async def test_budget_exceeded_aborts_without_retry(tmp_path: Path) -> None:
    cfg = RuntimeConfig(ledger_path=tmp_path / "l.json", events_path=tmp_path / "e.jsonl", max_retries=3)
    ledger = BudgetLedger(cfg.ledger_path, cfg.events_path, hard_limit_usd=0.0001)
    client = ClaudeCodeClient(cfg, ledger, env={"ANTHROPIC_API_KEY": "sk-ant-test"})

    with pytest.raises(BudgetExceededError):
        await client.invoke_structured(
            system_prompt="sys",
            user_prompt="hi",
            response_model=DirectAnswer,
            run_id="R00",
            call_tag="abort_test",
        )

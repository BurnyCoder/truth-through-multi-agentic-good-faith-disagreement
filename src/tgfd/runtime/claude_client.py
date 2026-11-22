"""Isolated Claude Code CLI (`claude -p --bare`) async runtime with structured JSON output."""

from __future__ import annotations

import asyncio
import json
import time
from dataclasses import dataclass
from typing import Any, Protocol, TypeVar

from pydantic import BaseModel

from tgfd.config import RuntimeConfig, estimate_cost_usd, load_api_env
from tgfd.runtime.budget import BudgetLedger
from tgfd.schemas import inline_json_schema

T = TypeVar("T", bound=BaseModel)


@dataclass
class LLMCallResult:
    """Standardized telemetry + parsed structured output returned by every agent turn."""

    parsed: BaseModel
    raw_text: str
    cost_usd: float
    input_tokens: int
    output_tokens: int
    cache_read_tokens: int
    cache_creation_tokens: int
    duration_ms: int
    model: str
    effort: str
    session_id: str | None = None


class BaseLLMClient(Protocol):
    """Minimal protocol implemented by both ClaudeCodeClient and offline MockLLMClient."""

    model: str
    effort: str

    async def invoke_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
        run_id: str,
        call_tag: str,
        model_override: str | None = None,
        effort_override: str | None = None,
    ) -> LLMCallResult: ...


def _extract_json_fallback(text: str) -> dict[str, Any]:
    """Robustly extract a JSON object if CLI returns JSON text inside `result`."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return json.loads(cleaned[start : end + 1])
    return json.loads(cleaned)


class ClaudeCodeClient:
    """Executes each isolated agent call via `claude -p --bare` using ANTHROPIC_API_KEY."""

    def __init__(
        self,
        config: RuntimeConfig,
        budget: BudgetLedger,
        *,
        env: dict[str, str] | None = None,
    ) -> None:
        self.config = config
        self.budget = budget
        self.model = config.model
        self.effort = config.effort
        self._env = env if env is not None else load_api_env()
        self._semaphore = asyncio.Semaphore(config.max_concurrency)

    def build_command(
        self,
        *,
        system_prompt: str,
        schema: dict[str, Any],
        model: str,
        effort: str,
    ) -> list[str]:
        """Construct the exact isolated `claude -p --bare` command line."""
        return [
            self.config.claude_bin,
            "-p",
            "--bare",
            "--model",
            model,
            "--effort",
            effort,
            "--tools",
            "",
            "--disable-slash-commands",
            "--no-session-persistence",
            "--permission-prompts",
            "none",
            "--output-format",
            "json",
            "--max-budget-usd",
            f"{self.config.per_call_cap_usd:.4f}",
            "--system-prompt",
            system_prompt,
            "--json-schema",
            json.dumps(schema, separators=(",", ":")),
        ]

    async def invoke_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
        run_id: str,
        call_tag: str,
        model_override: str | None = None,
        effort_override: str | None = None,
    ) -> LLMCallResult:
        model = model_override or self.config.model
        effort = effort_override or self.config.effort
        schema = inline_json_schema(response_model)
        cmd = self.build_command(
            system_prompt=system_prompt,
            schema=schema,
            model=model,
            effort=effort,
        )

        # Conservative pre-call reservation based on character length estimate.
        est_in = max(300, (len(system_prompt) + len(user_prompt)) // 3)
        est_out = 1000
        est_cost = max(0.0005, estimate_cost_usd(model, est_in, est_out) * 1.5)

        last_err: Exception | None = None
        for attempt in range(self.config.max_retries + 1):
            reserved = await self.budget.reserve(est_cost)
            committed = False
            t0 = time.perf_counter()
            try:
                async with self._semaphore:
                    proc = await asyncio.create_subprocess_exec(
                        *cmd,
                        stdin=asyncio.subprocess.PIPE,
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE,
                        env=self._env,
                    )
                    try:
                        stdout_b, stderr_b = await asyncio.wait_for(
                            proc.communicate(input=user_prompt.encode("utf-8")),
                            timeout=self.config.timeout_seconds,
                        )
                    except asyncio.TimeoutError:
                        try:
                            proc.kill()
                            await asyncio.wait_for(proc.wait(), timeout=5.0)
                        except Exception:
                            pass
                        raise TimeoutError(f"Claude Code timed out after {self.config.timeout_seconds}s ({call_tag})")

                duration_ms = int((time.perf_counter() - t0) * 1000)
                stdout_str = stdout_b.decode("utf-8", errors="replace").strip()
                stderr_str = stderr_b.decode("utf-8", errors="replace").strip()

                if proc.returncode != 0:
                    detail = stderr_str[:500]
                    if not detail and stdout_str:
                        try:
                            err_env = json.loads(stdout_str)
                            detail = str(err_env.get("result") or stdout_str[:500])
                        except Exception:
                            detail = stdout_str[:500]
                    raise RuntimeError(f"Claude Code exited {proc.returncode} ({call_tag}): {detail}")

                envelope = json.loads(stdout_str)
                if envelope.get("is_error"):
                    raise RuntimeError(f"Claude Code API error ({call_tag}): {envelope.get('result', stdout_str[:400])}")

                usage = envelope.get("usage") or {}
                in_tok = int(usage.get("input_tokens", 0))
                out_tok = int(usage.get("output_tokens", 0))
                cache_read = int(usage.get("cache_read_input_tokens", 0))
                cache_create = int(usage.get("cache_creation_input_tokens", 0))

                raw_cost = envelope.get("total_cost_usd")
                if raw_cost is not None and float(raw_cost) >= 0.0:
                    cost_usd = float(raw_cost)
                else:
                    cost_usd = estimate_cost_usd(model, in_tok + cache_create, out_tok)

                await self.budget.commit(
                    reserved_usd=reserved,
                    actual_usd=cost_usd,
                    run_id=run_id,
                    call_tag=call_tag,
                    model=model,
                    input_tokens=in_tok,
                    output_tokens=out_tok,
                    cache_read_tokens=cache_read,
                    cache_creation_tokens=cache_create,
                )
                committed = True

                payload = envelope.get("structured_output")
                if payload is None:
                    result_field = envelope.get("result", "")
                    if isinstance(result_field, dict):
                        payload = result_field
                    else:
                        payload = _extract_json_fallback(str(result_field))

                parsed = response_model.model_validate(payload)
                return LLMCallResult(
                    parsed=parsed,
                    raw_text=str(envelope.get("result", "")),
                    cost_usd=cost_usd,
                    input_tokens=in_tok,
                    output_tokens=out_tok,
                    cache_read_tokens=cache_read,
                    cache_creation_tokens=cache_create,
                    duration_ms=int(envelope.get("duration_ms") or duration_ms),
                    model=model,
                    effort=effort,
                    session_id=envelope.get("session_id"),
                )
            except Exception as exc:
                if not committed:
                    await self.budget.release(reserved)
                if exc.__class__.__name__ == "BudgetExceededError":
                    raise
                last_err = exc
                if attempt < self.config.max_retries:
                    await asyncio.sleep(min(2.0 * (2**attempt), 15.0))
                else:
                    raise RuntimeError(f"ClaudeCodeClient failed after {attempt + 1} attempts ({call_tag}): {last_err}") from exc

        raise RuntimeError(f"Unreachable retry exit ({call_tag}): {last_err}")

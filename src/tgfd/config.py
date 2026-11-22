"""Centralized experiment configuration and immutable safety ceilings."""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
SPLITS_DIR = DATA_DIR / "splits"
RESULTS_DIR = PROJECT_ROOT / "results"
RUNS_DIR = RESULTS_DIR / "runs"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
DOCS_DIR = PROJECT_ROOT / "docs"
WEB_DATA_DIR = DOCS_DIR / "data"

# Immutable spending ceiling: user instructed strictly <= $10.00 across all runs.
ABSOLUTE_MAX_BUDGET_USD: float = 9.50
DEFAULT_SOFT_BUDGET_USD: float = 8.50
DEFAULT_PER_CALL_CAP_USD: float = 0.05

# Reference pricing (USD per 1M tokens) for conservative fallback estimation when CLI telemetry omits cost.
# Grounded in Anthropic official pricing (Oct-Nov 2026):
# - claude-haiku-5-5: $0.10/M input, $0.50/M output (<=100K prompt)
# - claude-haiku-4-5: $1.00/M input, $5.00/M output
MODEL_PRICING_PER_M: dict[str, tuple[float, float]] = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-haiku-4-5": (1.00, 5.00),
    "claude-haiku-4-5-20251001": (1.00, 5.00),
    "claude-3-5-haiku-20241022": (0.80, 4.00),
    "haiku": (0.10, 0.50),
}

SPLIT_SEED: str = "tgfd_20261122"


class RuntimeConfig(BaseModel):
    """Runtime settings for Claude Code CLI execution and budget enforcement."""

    model: str = Field(default="claude-haiku-5-5")
    effort: str = Field(default="low")
    claude_bin: str = Field(default_factory=lambda: shutil.which("claude") or "claude")
    hard_budget_usd: float = Field(default=ABSOLUTE_MAX_BUDGET_USD, le=ABSOLUTE_MAX_BUDGET_USD)
    per_call_cap_usd: float = Field(default=DEFAULT_PER_CALL_CAP_USD, le=0.25)
    max_concurrency: int = Field(default=4, ge=1, le=12)
    timeout_seconds: int = Field(default=120, ge=15, le=600)
    max_retries: int = Field(default=3, ge=0, le=6)
    ledger_path: Path = Field(default=RESULTS_DIR / "budget_ledger.json")
    events_path: Path = Field(default=RESULTS_DIR / "budget_events.jsonl")


def load_api_env(env_path: Path | None = None) -> dict[str, str]:
    """Load ANTHROPIC_API_KEY (+ optional workspace ID) from .env without ever logging secrets."""
    target = env_path or (PROJECT_ROOT / ".env")
    if target.exists():
        load_dotenv(dotenv_path=target, override=False)

    env = os.environ.copy()
    api_key = env.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY not found in environment or .env. "
            "Configure .env locally (never commit it) before running live API experiments."
        )
    env["ANTHROPIC_API_KEY"] = api_key
    ws_id = env.get("ANTHROPIC_WORKSPACE_ID", "").strip()
    if ws_id:
        existing_hdrs = env.get("ANTHROPIC_CUSTOM_HEADERS", "").strip()
        if "anthropic-workspace-id" not in existing_hdrs.lower():
            hdr_line = f"anthropic-workspace-id: {ws_id}"
            env["ANTHROPIC_CUSTOM_HEADERS"] = f"{existing_hdrs}\n{hdr_line}".strip() if existing_hdrs else hdr_line
    return env


def estimate_cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """Conservative fallback cost estimator from token counts."""
    in_rate, out_rate = MODEL_PRICING_PER_M.get(model, (1.00, 5.00))
    return (input_tokens * in_rate + output_tokens * out_rate) / 1_000_000.0

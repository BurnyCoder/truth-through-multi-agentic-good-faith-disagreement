# Technical Architecture Documentation (`tgfd`)

## Overview

`tgfd` is a modular, crash-resumable multi-agent deliberation research harness built directly on **Claude Code CLI (`claude -p --bare`)** and **Claude Haiku (`claude-haiku-5-5`)** via Anthropic API billing.

### Module Hierarchy

| Layer | File | Responsibility |
| :--- | :--- | :--- |
| Entrypoint | `src/tgfd/cli.py` | Thin readable CLI delegating to modular subphases (`smoke`, `prepare-data`, `pilot`, `run`, `analyze`, `dashboard`, `ask`) |
| Configuration | `src/tgfd/config.py` | Immutable budget ceiling (`$9.50` stop / `$10.00` hard cap), model pricing fallbacks, `.env` API key loader |
| Schemas | `src/tgfd/schemas.py` | Pydantic v2 constrained-decoding JSON schemas + `$defs` inliner for `--json-schema` |
| Budget Guard | `src/tgfd/runtime/budget.py` | Atomic disk-persisted spend ledger (`results/budget_ledger.json`) + append-only event log + async reservation lock |
| Claude Runtime | `src/tgfd/runtime/claude_client.py` | Isolated `claude -p --bare --tools "" --no-session-persistence --output-format json --json-schema ...` async runner feeding prompts via `stdin` |
| Data & Splits | `src/tgfd/data/benchmarks.py`, `track_b_items.py` | Deterministic SHA-256 dev/test splitters (zero overlap assertion), option-shuffling anti-leakage, 24 curated Track B questions, Planted-Fallacy confederate specs |
| Spawner & Prompts | `src/tgfd/protocols/spawner.py`, `prompts.py` | Dynamic belief-persona spawning, canonical showcase panels, irrelevant random-persona controls, versioned SHA-256-hashed templates |
| Deliberation Engine | `src/tgfd/protocols/engine.py` | Resumable JSONL-checkpointed execution of `Single-Direct`, `Single-SelfSteelman`, `SC-Matched`, `GFD-Full`, `Vanilla-MAD`, `Adversarial-ZeroSum`, 4 ablations, causal interventions, sensitivity sweeps, and AB/BA swap-controlled Track B audits |
| Eval & Statistics | `src/tgfd/eval/metrics.py`, `stats.py`, `plots.py`, `export_web.py` | Brier, ECE, NCR, Sycophancy Flip Rate, ITT Decoy ROC-AUC, Paired Bootstrap 95% CIs, McNemar, Wilcoxon, Holm-Bonferroni, publication plots, GitHub Pages JSON bundler |
| Live Monitor | `src/tgfd/dashboard/server.py` | Real-time FastAPI monitoring UI (`localhost:8765`) |
| Interactive Explorer | `docs/index.html`, `app.js`, `styles.css` | Zero-backend static site deployed on GitHub Pages |

## Security & Budget Guarantees

1. **No Subscription Mixing:** `--bare` enforces strict `ANTHROPIC_API_KEY` authentication (`CLAUDE_CODE_SIMPLE=1`), skipping OAuth/keychain, hooks, plugins, and `CLAUDE.md`.
2. **No Tool Side Effects:** `--tools ""` + `--disable-slash-commands` + `--permission-prompts none` guarantees debate agents perform pure epistemic reasoning and cannot mutate local files.
3. **Three-Layer Budget Safety:**
   - Pre-call async spend reservation checked against `hard_limit_usd = 9.50` (`BudgetExceededError` aborts immediately without retry).
   - Post-call atomic reconciliation against Claude Code's reported `total_cost_usd` (with conservative token pricing fallback).
   - Per-call CLI flag `--max-budget-usd 0.05`.
4. **Secret Hygiene:** `.env` is strictly in `.gitignore` and never printed to stdout, logs, transcripts, or git commits.

# Technical Architecture Documentation (`tgfd`)

## Overview

`tgfd` is a modular, crash-resumable multi-agent deliberation research harness built directly on **Claude Code CLI (`claude -p --bare`)** and **Claude Haiku (`claude-haiku-5-5`)** via Anthropic API billing.

### Module Hierarchy

| Layer | File | Responsibility |
| :--- | :--- | :--- |
| Entrypoint | `src/tgfd/cli.py` | Thin readable CLI delegating to modular subphases (`smoke`, `prepare-data`, `pilot`, `run`, `analyze`, `dashboard`, `ask`) |
| Configuration | `src/tgfd/config.py` | Budget ceiling enforced by the ledger (`$17.00` hard stop since the owner-approved R12 raise; `$9.50` for R00–R11b), `CORE_RUNS` registry and `SEED_RUNS_DIR`, model pricing fallbacks, `.env` API key loader |
| Schemas | `src/tgfd/schemas.py` | Pydantic v2 constrained-decoding JSON schemas + `$defs` inliner for `--json-schema` |
| Budget Guard | `src/tgfd/runtime/budget.py` | Atomic disk-persisted spend ledger (`results/budget_ledger.json`, tracking cache-read/creation tokens alongside uncached tokens) + append-only event log (`results/budget_events.jsonl`, tracking all API calls including crash-resume retries and `custom_ask` CLI spend) + async reservation lock |
| Claude Runtime | `src/tgfd/runtime/claude_client.py` | Isolated `claude -p --bare --tools "" --no-session-persistence --output-format json --json-schema ...` async runner feeding prompts via `stdin` |
| Data & Splits | `src/tgfd/data/benchmarks.py`, `track_b_items.py` | Deterministic LF-canonical SHA-256 dev/test splitters (zero overlap assertion), option-shuffling anti-leakage, 24 curated Track B questions, Planted-Fallacy confederate specs |
| Spawner & Prompts | `src/tgfd/protocols/spawner.py`, `prompts.py` | Dynamic belief-persona spawning, canonical showcase panels, irrelevant random-persona controls, versioned SHA-256-hashed templates |
| Deliberation Engine | `src/tgfd/protocols/engine.py` | Resumable JSONL-checkpointed execution of `Single-Direct`, `Single-SelfSteelman`, `SC-Matched`, `GFD-Full`, `Vanilla-MAD`, `Adversarial-ZeroSum`, 4 ablations, causal interventions, sensitivity sweeps, and AB/BA swap-controlled Track B audits (`format_mode="legacy"` hard 1,600-char cut as in R11, or `"balanced"` per-section budget as in R11b, with exact judge inputs logged; with decoy-strawman transcript logging and forced-consensus confidence alignment for future replications) |
| Eval & Statistics | `src/tgfd/eval/metrics.py`, `stats.py`, `plots.py`, `export_web.py` | Top-1 Binary Brier (`[0,1]`), Imputed Uniform-Residual Multiclass Brier (`[0,2]`, Brier 1950), Frozen pre-results ECE (commit `b7f94c4`, named by the H3 rule), Exact Decimal Guo (2017) right-closed & `[lo, hi)` ECE, top-label 5-bin equal-mass $\text{ECE}^{\text{EM}}_{\text{BIN}}$ and monotonic equal-mass sweep ECE (`ECE_sweep`, $L_1$ and $\ell_2$; Roelofs et al. AISTATS 2022; not Nixon et al.'s classwise ACE), credence granularity, Signed Bias, Paired Label-Swap ECE Permutation Test under Conditional Exchangeability (Phipson & Smyth 2010; Chung & Romano 2013), Collider-Free Unconditional & Shared-Wrong-Item Credence Shifts, Sparse-NCR Exact Sign/Wilcoxon Tests (Hesterberg 2015), Intermediate `R1→R2` & `R0→R1` Flip Tracking, Unique-Item ($N=45$) R→W Inference, Sycophancy Flip Rate (excl./incl. synthetic peers), Blind ITT Missingness Audit + Item-Clustered Bootstrap ROC-AUC & Mean CIs + Within-Rater Paired Wilcoxon Tests, Confidence-Aggregator Sensitivity, Track B Synth-Only Cruxes, Paired Cohen's $d_z$ (Lakens 2013), Exact McNemar, Paired Wilcoxon, Mann-Whitney U, Holm-Bonferroni, publication plots, GitHub Pages JSON bundler |
| Seed Replication | `src/tgfd/eval/seeds.py`, `src/tgfd/cli.py --stage seeds` | R12 (preregistration §11): `core_config` rebuilds the exact seed-1 R01–R06 configs; analysis pools 3 seeds per condition (per-item-mean Wilcoxon + Holm m=6, item-cluster and MuSR scenario-cluster bootstraps, exact vectorized ECE bootstrap via `metrics.ece_bin_index`, literal H1/H3 rules pooled and per seed, overrides, mobility, seed variability); runs in `results/runs_seeds/` |
| Audit Re-analyses | `src/tgfd/eval/audit.py` | review_06 post-hoc analyses: common-aggregator re-analysis (Vanilla-MAD majority rule applied to every debate), answer mobility + Fisher tests, R11 judge-input composition, Track-A token accounting from `budget_events.jsonl`, MuSR scenario clusters + cluster bootstrap, R08 manipulation check |
| Literal Verdicts | `src/tgfd/eval/export_web.py::_evaluate_hypotheses` | Status + exact preregistered §2 rule outcome (`literal_rule_outcome`) + `validity_note` per hypothesis |
| Generated Tables | `src/tgfd/eval/tables.py` | Renders every results table from the bundle to `reports/generated/*.md` and `tables.typ`, and splices the Markdown between `<!-- BEGIN:name -->` markers in README.md / reports/summary.md (guarded by `tests/test_claims.py`) |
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

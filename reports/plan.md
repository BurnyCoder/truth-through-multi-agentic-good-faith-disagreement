# Master Project Plan: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian  
**Created:** 2026-11-22  
**Last Updated:** 2026-11-23  
**Status:** Complete & Independently Audited (`review_03_independent_audit.md`)

---

## 1. Objective

Build, preregister, execute, analyze, and independently audit an open-science empirical study testing **Truth Through Good-Faith Disagreement (TGFD)**—a multi-agent deliberation protocol where dynamically spawned belief-diverse agents (e.g., 9 perspectives for *"Is AI conscious?"*; 5 ML paradigms for *"Which AI should I use here?"*) disagree in good faith via Rapoport Steelmanning, blind Ideological Turing Test verification, Double Crux isolation, anti-sycophancy belief updates, and consensus-free epistemic synthesis.

All LLM calls executed through **Claude Code (`claude -p --bare`)** using **Claude Haiku 5.5 (`claude-haiku-5-5`) via Anthropic API (`ANTHROPIC_API_KEY`)** under an ironclad **\$10.00 USD total cap** (enforced at **\$9.50 USD** runtime kill-switch; actual total ledger spend **\$9.1980** across **7,991** calls).

---

## 2. Architecture & Component Breakdown

1. **Runtime & Budget Guard (`src/tgfd/runtime/`):**
   - `budget.py`: Atomic JSON/JSONL cumulative spend ledger with async reservation locks and hard abort at \$9.50.
   - `claude_client.py`: Isolated async subprocess adapter invoking `claude -p --bare --model claude-haiku-5-5 --tools "" --no-session-persistence --output-format json --json-schema ...`, passing user prompts via `stdin` and loading `.env` keys safely without ever logging secrets.
2. **Protocol & Spawner Engine (`src/tgfd/protocols/`):**
   - `schemas.py`: Constrained-decoding Pydantic v2 JSON schemas (`PanelSpec`, `DirectAnswer`, `SelfSteelmanAnswer`, `GoodFaithTurn`, `VanillaMadTurn`, `AdversarialTurn`, `DecoyStrawman`, `EpistemicSynthesis`, `PairwiseAuditVerdict`).
   - `spawner.py`: Dynamic question-to-panel belief/lens generator + canonical showcase panels + irrelevant random-persona control + adversarial personas.
   - `engine.py`: Unified resumable checkpointed runner for `Single-Direct`, `Single-SelfSteelman`, `SC-Matched`, `GFD-Full`, `Vanilla-MAD`, `Adversarial-ZeroSum`, `Control-RandomPersona`, 4 ablations, `R08`/`R08b` fallacy interventions, `R10` sensitivity sweeps, and `R11` AB/BA swap-controlled Track B audits.
3. **Benchmarks (`src/tgfd/data/`):**
   - `benchmarks.py`: Deterministic SHA-256 dev/test splitter (zero dev/test overlap assertion, canonical LF serialization) for Track A (`SuperGPQA-Hard` `len<900` 6–10 options, `MuSR` `murder_mysteries+team_allocation`, and `BBH` `formal_fallacies+causal_judgement` — replacing ceiling-saturated Dev `TruthfulQA-MC1` and gated `GPQA`/`FOLIO`) and curated 24-question Track B (`track_b_items.py`, 16 evaluated across 4 domains).
4. **Statistical Analysis & Plotting (`src/tgfd/eval/`):**
   - `metrics.py`: Accuracy, Top-1 Binary Correctness Brier `[0,1]`, **Brier (1950) Proper Multiclass Brier `[0,2]`**, 10-bin ECE, Log Loss, Net Correction Rate (NCR + per-item array), Sycophancy Flip Rate (both excluding & including synthetic peers, with exact denominators), preregistered item-level & secondary agent-level Wrong-Answer Credence Delta, Minority-Truth Survival Rate, Blind ITT Approval & Decoy ROC-AUC, and Track-A-only cost metrics.
   - `stats.py`: Paired bootstrap 95% CIs (10,000 resamples, Phipson–Smyth smoothing), paired ECE bootstrap, exact McNemar's test, paired Wilcoxon signed-rank test, Mann-Whitney U test, Holm-Bonferroni correction, strictly paired Track B / ITT comparisons, and true unique-item ($N=45$) `R->W` analysis (eliminating pseudoreplication).
   - `plots.py`: Six audited, graph-crime-free publication figures (strictly aligned $N$, 95% CIs, colorblind-safe Okabe-Ito palette, zero label collisions or legend occlusions).
5. **Live Monitoring Dashboard & GitHub Pages Explorer (`src/tgfd/dashboard/`, `docs/`):**
   - Local real-time FastAPI monitoring UI (`http://localhost:8765`) and zero-backend GitHub Pages explorer (`docs/`).
6. **Scientific Documentation & Audits (`reports/`, `README.md`):**
   - Web-verified Literature & SoTA reviews, time-stamped Preregistration (+ post-execution audit disclosures), Planned Run Matrix, per-experiment logs & learnings, Independent Scientific Audit (`reports/reviews/review_03_independent_audit.md`), and Typst-compiled `reports/paper.pdf`.

---

## 3. Staged Milestone Tracker

- [x] **Stages 1–2:** Literature review, SoTA review, time-stamped Preregistration (`2ce78b9`), Planned Run Matrix.
- [x] **Stage 3:** Modular `src/tgfd/` package, offline \$0 unit tests, frozen SHA-256 splits, live dashboard, static GitHub Pages explorer (`b7f94c4`).
- [x] **Stage 4 (`R00`):** Smoke test + Dev pilot calibration (\$0.3789), Haiku 5.5 schema compatibility fix, pre-test replacement of saturated TruthfulQA-MC1 (`47f9cce`).
- [x] **Stages 5–9 (`R01`–`R11` + `R08b`):** Main `GFD-Full`, baselines, controls, LLM & synthetic confederate interventions, ablations, sensitivity sweeps, and AB/BA Track B swap audits (7,973 experimental calls, \$9.1761 + 18 `custom_ask` calls, \$0.0219 = \$9.1980 total ledger).
- [x] **Stage 10 (Original Release):** Initial analysis, figures, `paper.pdf`, GitHub Pages & HuggingFace release.
- [x] **Stage 11 (Independent Scientific Audit & Full Remediation — 2026-11-23):** Independent code/data/web/visual audit ([review_03_independent_audit.md](reviews/review_03_independent_audit.md)) fixing Top-1 vs. Multiclass Brier scoring, strict preregistered H1–H6 evaluation, pseudoreplication, ablation/audit confounds, literature misrepresentations, misattributed quotes, telemetry discrepancies, all 6 figures, `paper.typ`/`paper.pdf`, `README.md`, experiment logs, and `docs/` explorer (17/17 tests passing at \$0.00 spend).

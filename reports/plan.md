# Master Project Plan: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian  
**Created:** 2026-11-22  
**Last Updated:** 2026-12-06  
**Status:** Complete; independently re-audited ([`review_06`](reviews/review_06_independent_audit.md))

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
   - `metrics.py`: Accuracy, Top-1 Binary Correctness Brier `[0,1]`, **Imputed Uniform-Residual Multiclass Brier `[0,2]` (Brier, 1950)** + coherence check (`p >= 1/C`), exact Decimal **Guo (2017)** right-closed & `[lo, hi)` 10-bin ECE, frozen pre-results ECE (named by the H3 rule), top-label 5-bin equal-mass $\text{ECE}^{\text{EM}}_{\text{BIN}}$ and monotonic equal-mass sweep ECE (`ECE_sweep`, $L_1$/$\ell_2$, **Roelofs et al., AISTATS 2022**; not Nixon et al.'s classwise ACE), signed calibration bias, Log Loss, Net Correction Rate (NCR + per-item array), intermediate `R0→R1` & `R1→R2` flip tracking, Sycophancy Flip Rate (both excluding & including synthetic peers, with exact denominators), preregistered item-level, secondary agent-level, and collider-free unconditional credence shifts, Minority-Truth Survival Rate, Blind ITT completion/within-rater paired win rate/ROC-AUC, Track B synthesizer-only cruxes, cache-inclusive token accounting, and Track-A-only cost metrics.
   - `stats.py`: Paired bootstrap 95% CIs (10,000 resamples), Monte Carlo paired label-swap ECE permutation tests under conditional exchangeability (Phipson & Smyth, 2010; Chung & Romano, 2013), sparse-NCR exact sign & Wilcoxon tests (Hesterberg, 2015), item-clustered bootstrap ITT AUC & fidelity-mean 95% CIs + within-rater paired Wilcoxon tests, paired Cohen's $d_z$ (Lakens, 2013), exact McNemar's test, paired Wilcoxon signed-rank test, Mann-Whitney U test, Holm-Bonferroni correction, strictly paired Track B / ITT comparisons, and true unique-item ($N=45$) `R->W` analysis (eliminating pseudoreplication).
   - `audit.py` (review_06): common-aggregator, mobility, R11 composition, token accounting, scenario clusters, R08 manipulation check. `tables.py`: generated Markdown/Typst tables spliced into README/summary/paper.
   - `plots.py`: Seven audited (Figure 7 added in review_06), graph-crime-free publication figures (strictly aligned $N$, 95% CIs, unoccluded legends, true proportional marker areas, dual axes where scales differ, colorblind-safe Okabe-Ito palette, zero label collisions or trajectory overplotting).
5. **Live Monitoring Dashboard & GitHub Pages Explorer (`src/tgfd/dashboard/`, `docs/`):**
   - Local real-time FastAPI monitoring UI (`http://localhost:8765`, displaying cache-inclusive input tokens) and zero-backend GitHub Pages explorer (`docs/`).
6. **Scientific Documentation & Audits (`reports/`, `README.md`):**
   - Web-verified Literature & SoTA reviews, time-stamped Preregistration (+ post-execution audit disclosures §§7–9), Planned Run Matrix, per-experiment logs & learnings, Independent Scientific Audit (`reports/reviews/review_05_independent_audit.md`), and Typst-compiled `reports/paper.pdf`.

---

## 3. Staged Milestone Tracker

- [x] **Stages 1–2:** Literature review, SoTA review, time-stamped Preregistration (`2ce78b9`), Planned Run Matrix.
- [x] **Stage 3:** Modular `src/tgfd/` package, offline \$0 unit tests, frozen SHA-256 splits, live dashboard, static GitHub Pages explorer (`b7f94c4`).
- [x] **Stage 4 (`R00`):** Smoke test + Dev pilot calibration (\$0.3789), Haiku 5.5 schema compatibility fix, pre-test replacement of saturated TruthfulQA-MC1 (`47f9cce`).
- [x] **Stages 5–9 (`R01`–`R11` + `R08b`):** Main `GFD-Full`, baselines, controls, LLM & synthetic confederate interventions, ablations, sensitivity sweeps, and AB/BA Track B swap audits (7,973 experimental calls, \$9.1761 + 18 `custom_ask` calls, \$0.0219 = \$9.1980 total ledger; 46.69M cache-inclusive tokens).
- [x] **Stage 10 (Original Release):** Initial analysis, figures, `paper.pdf`, GitHub Pages & HuggingFace release.
- [x] **Stage 11 (Independent Ground-Up Scientific Audit & Full Remediation — 2026-11-23):** Independent raw-log, statistical, code, visual, and web-citation audit ([review_05_independent_audit.md](reviews/review_05_independent_audit.md)) correcting blind ITT missingness attribution (100% Round-2 empty-list schema omissions, not unanimous-item skips; `27/39` unanimous `R04` items rated), disclosing 170 unlogged historical decoy calls & hardening `engine.py` for future runs, adding true Roelofs `ECE_sweep` (`GFD 0.0920` vs `Adv 0.0458`/`Van 0.0438`), Nixon et al. (2019), Chung & Romano (2013) label-swap permutation null precision, exact closed-form Imputed Multiclass Brier identity + coherence check (`0` incoherent outputs), genuine item-clustered ITT bar CIs & within-rater paired Wilcoxon tests, collider-free unconditional & shared-wrong H3 shifts, sparse-NCR H2 guard, `fig2` unoccluded legend & proportional marker areas, `fig4`/`fig5`/`docs/app.js` fixes, `planned-runs.md` on-disk manifest schema, `README.md:119` quote restoration, and **20/20** passing offline tests at \$0.00 spend.
- [x] **Stage 12 (independent audit review_06, 2026-12-06, $0.0235):**
  - Literal §2 verdicts with validity notes (H3 evaluated with the frozen estimator).
  - `audit_06` post-hoc re-analyses.
  - Balanced R11b re-judging (GFD vs Vanilla-MAD 14–0 again; vs Adversarial n.s.).
  - Generated tables and claims tests; Figure 7.
  - Citation fixes; paper header and AI statement.
  - Ledger: $9.2215 / 8,055 calls.
- [x] **Stage 13 (R12 seed replication, 2026-12-06/07, \$6.4316, 5,946 calls):** seeds 2 and 3 of the six core conditions (R01–R06) on the 45 Track A items, so each condition has 3 runs ([exp07_seeds](experiments/exp07_seeds/experiment.md), audit [review_07](reviews/review_07_seed_replication_audit.md)).
  - Preregistered in [preregistration §11](preregistration.md) and merged (PR #2) before any R12 call; execution addendum in §12.
  - All 12 cells complete (45/45 items); prompt hashes identical to seed 1; the \$17.00 hard stop was not reached.
  - Results: H1 falsified pooled and in every seed; H3 falsified under all six estimators (not significant); seed-to-seed variation as large as protocol differences.
- [ ] **Next (needs new spend):**
  - Scale the core comparison to N ≥ 150 items (R12 shows that 45 items cannot resolve differences below ≈ 9 pp in accuracy).
  - A common-aggregator design.
  - A cross-family or human Track B judge.
  - Clean single-flag ablations at N ≥ 100.

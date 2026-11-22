# Master Project Plan: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian  
**Created:** 2026-11-22  
**Last Updated:** 2026-11-22  
**Status:** Stage 2 (Preregistration & Pre-Results Push)

---

## 1. Objective

Build, preregister, execute, analyze, and publish an open-science empirical study testing **Truth Through Good-Faith Disagreement (TGFD)**—a multi-agent deliberation protocol where dynamically spawned belief-diverse agents (e.g., Believer, Skeptic, Agnostic, Philosopher, Scientist, Engineer, Neuroscientist, AI Researcher, AI Engineer for *"Is AI conscious?"*; Connectionist, Neurosymbolic, Probabilistic/Bayesian, Classical ML, Systems Pragmatist for *"Which AI should I use here?"*) disagree in good faith via Rapoport Steelmanning, blind Ideological Turing Test verification, Double Crux isolation, anti-sycophancy belief updates, and consensus-free epistemic synthesis.

All LLM calls execute through **Claude Code (`claude -p --bare`)** using **Claude Haiku (`claude-haiku-5-5`) via Anthropic API (`ANTHROPIC_API_KEY`)** under an ironclad **\$10.00 USD total cap** (enforced at **\$9.50 USD** runtime kill-switch).

---

## 2. Architecture & Component Breakdown

1. **Runtime & Budget Guard (`src/tgfd/runtime/`):**
   - `budget.py`: Atomic JSON/JSONL cumulative spend ledger with async reservation locks and hard abort at \$9.50.
   - `claude_client.py`: Isolated async subprocess adapter invoking `claude -p --bare --model claude-haiku-5-5 --tools "" --no-session-persistence --output-format json --json-schema ...`, passing user prompts via `stdin` and loading `.env` keys safely without ever logging secrets.
2. **Protocol & Spawner Engine (`src/tgfd/protocols/`):**
   - `schemas.py`: Constrained-decoding Pydantic v2 JSON schemas for PanelSpec, Round0Prior, GoodFaithTurn, SteelmanVerification, and EpistemicSynthesis.
   - `spawner.py`: Dynamic Question-to-Panel belief/lens generator + canonical panels for flagship examples + irrelevant random-persona control + persuasive planted-fallacy confederate injector.
   - `engine.py`: Unified resumable checkpointed runner for `Single-Direct`, `Single-SelfSteelman`, `SC-Matched`, `GFD-Full`, `Vanilla-MAD`, `Adversarial-ZeroSum`, `Control-RandomPersona`, and all 4 causal ablations (`NoSteelman`, `NoCrux`, `Homogeneous`, `ForcedConsensus`) + `Persona-Swap`.
3. **Benchmarks (`src/tgfd/data/`):**
   - `benchmarks.py`: Deterministic SHA-256 dev/test splitter for Track A (TruthfulQA-MC1, GPQA-Diamond, FOLIO/BBH hard logic & causal judgment) and curated 24-question Track B (4 domains including flagship questions) + 30 planted-fallacy causal intervention scenarios.
4. **Statistical Analysis & Plotting (`src/tgfd/eval/`):**
   - `metrics.py`: Accuracy, Brier Score, ECE, Log Loss, Net Correction Rate (NCR), Sycophancy Flip Rate, Wrong-Answer Confidence Inflation, Minority-Truth Survival Rate, Blind ITT Approval & Decoy AUC, Distinct Testable Crux Count, Planted-Fallacy Rejection Rate, Swap-Controlled Pairwise Win Rate, and Compute-Normalized Pareto ROI.
   - `stats.py`: Paired bootstrap 95% CIs (10,000 resamples), exact McNemar's test, paired Wilcoxon signed-rank test, Holm-Bonferroni correction, Cohen's $d$, Cliff's $\delta$.
   - `plots.py`: Graph-crime-free publication figures (error bars, colorblind-safe Okabe-Ito/Viridis palettes, clear sample sizes $N$).
5. **Live Monitoring Dashboard & GitHub Pages Explorer (`src/tgfd/dashboard/`, `docs/`):**
   - Local real-time FastAPI monitoring UI (`http://localhost:8765`) streaming live accuracy, Brier score, spend vs. cap, and live agent steelmanning transcripts during runs.
   - Zero-backend interactive GitHub Pages web app (`docs/index.html`) exploring every positive and negative result, agent belief trajectories, steelman fidelity heatmaps, cruxes, and side-by-side method comparisons.
6. **Scientific Documentation & Paper (`reports/`, `README.md`):**
   - Literature & SoTA reviews, time-stamped Preregistration, Planned Run Matrix, per-experiment logs & learnings, NeurIPS-style adversarial self-reviews (`reports/reviews/`), and Typst-compiled `reports/paper.pdf` (Author: Libor "Burny" Burian).

---

## 3. Staged Milestone Tracker

- [x] **Stage 1:** Literature review (`reports/literature-review.md`) & SoTA review (`reports/state-of-the-art-review.md`) with verified 2018–2026 citations.
- [x] **Stage 2:** Preregistration (`reports/preregistration.md`), Run Matrix (`reports/planned-runs.md`), initial `README.md`, initialize git + public GitHub repo, push *before* any results exist.
- [x] **Stage 3:** Core modular codebase (`src/tgfd/`), offline \$0 unit tests (`tests/`), live dashboard, static GitHub Pages explorer (`docs/`), technical documentation (`docs/architecture.md`), push *before* live runs.
- [x] **Stage 4:** Live smoke test (`tgfd smoke`) + Dev pilot calibration (`R00`, \$0.3789), lock final budget-calibrated non-saturated sample sizes, push.
- [x] **Stage 5:** Run Batch 1 (`R01`–`R04`: Main `GFD-Full` + zero-train & compute-matched baselines) $\to$ evaluate $\to$ update paper/README/website $\to$ push to GitHub & HuggingFace.
- [x] **Stage 6:** Run Batch 2 (`R05`–`R07`: `Vanilla-MAD`, `Adversarial-ZeroSum`, `Control-RandomPersona`) $\to$ evaluate $\to$ update $\to$ push to GitHub & HuggingFace.
- [x] **Stage 7:** Run Batch 3 (`R08`: LLM-confederate stress test) $\to$ evaluate $\to$ Mid-term NeurIPS Adversarial Red-Team Review (`reports/reviews/review_01_midterm.md`) catching confederate refusal $\to$ push to GitHub & HuggingFace.
- [x] **Stage 8:** Run Batch 4 (`R08b` 100%-compliance synthetic-confederate stress test + `R09a`–`R09d`: 4 Systematic Ablations) $\to$ evaluate $\to$ push to GitHub & HuggingFace.
- [x] **Stage 9:** Run Batch 5 (`R10` Sensitivity/Counterfactual Sweeps + `R11` Swap-Controlled Track B Audit) $\to$ evaluate $\to$ push to GitHub & HuggingFace.
- [x] **Stage 10:** Triple fact-check, Final NeurIPS Red-Team Review (`reports/reviews/review_02_final_neurips.md`), compile final `reports/paper.pdf`, update GitHub Pages, final GitHub + HuggingFace push, and complete Walkthrough.

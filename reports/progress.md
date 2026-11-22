# Progress Report: Truth Through Good-Faith Disagreement (TGFD)

**Last Updated:** 2026-11-22 08:25 CET  
**Overall Completion:** ~35% (Stages 1, 2 & 3 complete; starting Stage 4 Smoke & Dev Pilot Calibration)  
**Cumulative API Spend:** **\$0.0000 / \$10.0000 USD** (Hard runtime stop: \$9.50)

---

## Completed
- [x] **Stage 1:** Verified Literature Review (`reports/literature-review.md`) & SoTA Review (`reports/state-of-the-art-review.md`).
- [x] **Stage 2:** Committed and pushed pre-results Preregistration (`reports/preregistration.md`), Planned Run Matrix (`reports/planned-runs.md`), Plan, and `README.md` to GitHub (`2ce78b9`).
- [x] **Stage 3:** Implemented full modular `src/tgfd/` package (`config`, `schemas`, `runtime/budget`, `runtime/claude_client`, `data/benchmarks`, `data/track_b_items`, `protocols/spawner`, `protocols/prompts`, `protocols/engine`, `eval/metrics`, `eval/stats`, `eval/plots`, `eval/export_web`, `dashboard/server`, `cli`), `docs/` interactive GitHub Pages explorer & architecture docs, froze SHA-256 Track A/B splits (`data/splits/`), and passed all **14/14 \$0 offline unit tests** in 2.65s.

## In Progress Now
- [ ] Push Stage 3 codebase + frozen splits to GitHub and enable GitHub Pages on `/docs`.
- [ ] Start real-time monitoring dashboard (`http://localhost:8765`).
- [ ] **Stage 4:** Run pre-flight `tgfd smoke` (<\$0.01) and Dev Pilot Calibration (`R00`, <\$0.25) to measure empirical `claude-haiku-5-5` cost-per-call and benchmark difficulty before running Test batches.

## Planned Remaining
- Stage 5 (Batch 1): Main `GFD-Full` + `Single-Direct`, `Single-SelfSteelman`, `SC-Matched` $\to$ Eval + GitHub/HF push.
- Stage 6 (Batch 2): `Vanilla-MAD`, `Adversarial-ZeroSum`, `Control-RandomPersona` $\to$ Eval + GitHub/HF push.
- Stage 7 (Batch 3): `Intervention-PlantedFallacy` causal confederate stress test $\to$ Eval + Mid-Term NeurIPS Review + GitHub/HF push.
- Stage 8 (Batch 4): 4 Causal Ablations (`NoSteelman`, `NoCrux`, `Homogeneous`, `ForcedConsensus`) $\to$ Eval + GitHub/HF push.
- Stage 9 (Batch 5): Counterfactual `Persona-Swap`, Seed/Panel-Size/Round/Effort Sensitivity Sweeps + Track B AB/BA Swap Audit $\to$ Eval + GitHub/HF push.
- Stage 10: Triple Fact-Check, Final NeurIPS Adversarial Review, Final Typst `reports/paper.pdf`, GitHub Pages & HuggingFace Archive.

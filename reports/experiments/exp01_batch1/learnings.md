# Learnings — Experiment 01 (Batch 1: `R01`–`R04`)

**Date:** 2026-11-22

1. **Multi-Agent Good-Faith Disagreement vs. Solitary Self-Steelmanning:**
   - A key non-trivial finding is that `Single-SelfSteelman` actually *underperformed* `Single-Direct` (75.6% vs 77.8%, Brier 0.1685 vs 0.1488), whereas multi-agent `GFD-Full` improved both (82.2%, Brier 0.1389). Simply telling one model to "consider counterarguments" appears to induce self-doubt without external error correction, whereas distinct belief agents cross-checking cruxes achieved 7 W$\to$R vs 0 R$\to$W transitions.
2. **Task-Structure Dependence (Multi-Step Evidence Integration vs. Pure Fact Recall):**
   - `GFD-Full` showed its largest gain on `musr_reasoning` (+13.3 pp over both `Single-Direct` and 15-sample `SC-Matched`: 80.0% vs 66.7%), where integrating scattered narrative clues and refuting red herrings benefits from adversarial-collaborative cross-examination.
   - Conversely, on `supergpqa_hard` (dense single-fact PhD recall), `SC-Matched` (86.7%, Brier 0.129) beat `GFD-Full` (80.0%, Brier 0.161) at less than half the dollar cost! This reinforces Smit et al. (2024) and Choi et al. (2025): multi-agent deliberation is NOT universally superior to ensembling on pure recall tasks—its comparative advantage concentrates on multi-clue reasoning, calibration, and contested epistemic synthesis.
3. **SC-Matched Overconfidence Trap:**
   - Notice `SC-Matched` had mean confidence **0.871** on 80.0% accuracy (overconfident by +7.1 pp, Brier 0.1526), because identical independent samples agree frequently on shared misconceptions (`vote_share` $\approx 1.0$). `GFD-Full` stayed genuinely humble (mean conf **0.730**, best Brier **0.1389**, best Log Loss **0.4251**).
4. **Operational Stability:**
   - All 2,219 live Claude Code `--bare` calls completed with zero schema crashes and \$2.598 cumulative spend, confirming our \$8.50 budget projection is tracking accurately.

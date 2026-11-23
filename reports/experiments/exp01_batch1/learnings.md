# Learnings — Experiment 01 (Batch 1: `R01`–`R04`)

**Date:** 2026-11-22

1. **Multi-Agent Good-Faith Disagreement vs. Solitary Self-Steelmanning:**
   - A key non-trivial finding is that `Single-SelfSteelman` actually *underperformed* `Single-Direct` (75.6% vs. 77.8%, Top-1 Brier `0.1685` vs. `0.1488`, proper Multiclass Brier `0.3498` vs. `0.3062`), whereas multi-agent `GFD-Full` improved both (82.2%, Top-1 Brier `0.1389`, Multiclass Brier `0.2870`). Simply telling one model to "consider counterarguments" appears to induce self-doubt without external error correction, whereas distinct belief agents cross-checking cruxes achieved `7 W->R` vs. `0 R->W` transitions.
2. **Task-Structure Dependence (Multi-Step Evidence Integration vs. Pure Fact Recall):**
   - `GFD-Full` showed its largest gain on `musr_reasoning` (+13.3 pp over both `Single-Direct` and 15-sample `SC-Matched`: 80.0% vs. 66.7%), where integrating scattered narrative clues and refuting red herrings benefits from collaborative cross-examination.
   - Conversely, on `supergpqa_hard` (dense single-fact PhD recall), `SC-Matched` (86.7%, Top-1 Brier `0.1290`, Multiclass Brier `0.2619`) beat `GFD-Full` (80.0%, Top-1 Brier `0.1614`, Multiclass Brier `0.3571`) at less than half the dollar cost! This reinforces Smit et al. (2024) and Choi et al. (2025): multi-agent deliberation is NOT universally superior to ensembling on pure recall tasks.
3. **Calibration Trade-Offs (SC Overconfidence vs. GFD Underconfidence):**
   - `SC-Matched` had mean confidence **0.871** on 80.0% accuracy (overconfident by +7.1 pp, ECE `0.1179`, Top-1 Brier `0.1526`, Multiclass Brier `0.3077`), because identical independent samples agree frequently on shared misconceptions. `GFD-Full` erred on the opposite side—mildly underconfident (mean conf **0.730** on 82.2% accuracy, ECE `0.1084`)—which led within Batch 1 (`R01`–`R04`) on Top-1 Brier (`0.1389`), Multiclass Brier (`0.2870`), and Log Loss (`0.4251`), before subsequently being edged in Batch 2 by `Vanilla-MAD` (Top-1 `0.1346`, Multiclass `0.2859`, ECE `0.0938`, Log Loss `0.4188`) and `Adversarial-ZeroSum` (Multiclass `0.2825`, ECE `0.0640`).
4. **Operational Stability:**
   - All 2,219 cumulative Claude Code `--bare` calls through Batch 1 (`R00`–`R04`) completed with zero schema crashes and \$2.5980 cumulative spend, confirming our budget projection was tracking accurately.

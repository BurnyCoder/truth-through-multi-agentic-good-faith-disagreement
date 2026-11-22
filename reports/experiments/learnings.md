# Cumulative Research & Engineering Learnings

**Author:** Libor "Burny" Burian  
**Last Updated:** 2026-11-22

---

## From Literature & State-of-the-Art Review
1. **Compute-Matched Self-Consistency Is Mandatory:** Smit et al. (2024) and Choi et al. (2025) proved vanilla MAD rarely beats compute-matched voting and acts as a martingale.
2. **Two Opposite Pathologies:** Consensus MAD degrades via sycophancy & conformity cascades (Wynn et al., 2025; Cui et al., 2025), whereas zero-sum adversarial debate causes escalating overconfidence (Prasad & Nguyen, 2025).
3. **Persona & Judge Confounders:** Naive personas inject insistence bias (Li et al., 2025) and same-family judges exhibit self-preference (Panickssery et al., 2024).

## From Experiment 00 (Smoke & Dev Pilot Calibration)
- See [exp00_pilot/learnings.md](exp00_pilot/learnings.md): `ANTHROPIC_CUSTOM_HEADERS` for org workspace keys; Claude 5.5 `reasoning_extraction` filter fix (`reasoning` $\to$ `key_arguments`); catching 100% ceiling saturation on 2022 `truthfulqa_mc1` pre-test; blind ITT decoy AUC = 0.931.

## From Experiment 01 (Batch 1: `R01`–`R04`)
- See [exp01_batch1/learnings.md](exp01_batch1/learnings.md):
  - **Multi-agent GFD outperforms solitary self-steelmanning:** `Single-SelfSteelman` dropped accuracy to 75.6% (vs 77.8% direct), while `GFD-Full` reached **82.2%** with best Brier (**0.1389**) and best Log Loss (**0.4251**).
  - **Strongest gain on multi-clue integration (`MuSR`):** `GFD-Full` jumped +13.3 pp (66.7% $\to$ **80.0%**) where even 15-sample `SC-Matched` plateaued at 66.7%.
  - **Negative/Honest nuance on pure recall (`SuperGPQA-Hard`) & Cost:** `SC-Matched` beat `GFD-Full` on `SuperGPQA-Hard` (86.7% vs 80.0%, Brier 0.129 vs 0.161) at 43% of the dollar cost; item-level Batch 1 paired gains are directionally favorable but underpowered at $N=45$ ($p > 0.05$).
  - **Significant agent-level truth asymmetry:** 7 W$\to$R vs **0 R$\to$W** across 225 agent trajectories (exact sign test $p = 0.0156$), 0% sycophancy flips, and **0.956 blind ITT ROC-AUC** ($N=45$).

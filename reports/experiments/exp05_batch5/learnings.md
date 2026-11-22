# Learnings — Experiment 05 (Batch 5: `R10` Sensitivity & `R11` Swap Audits)

**Date:** 2026-11-22

1. **Lean Good-Faith Disagreement (`K=3` or `R=1`) Captures Almost All Value at ~57% of the Cost:**
   - Going from $K=5 \to K=7$ increased cost by +44% and slightly *worsened* Brier (`0.0418` vs `0.0347`), and `--effort medium` added +16% cost with negligible change (`0.0343`). Meanwhile, $R=1$ (`0.0277`) and $K=3$ (`0.0361`) cut cost by ~42% with 100% accuracy and 0 R$\to$W flips.
2. **Swap-Control Caught Real Position Bias on Close Comparisons (`R11`):**
   - On `GFD-Full vs. Adversarial-ZeroSum`, 5–6 of 16 Track B pairs flipped winner when `[A,B]` was swapped to `[B,A]`! Without swap control, single-order LLM judging would have overstated confidence. On swap-consistent pairs, `GFD-Full` decisively beat `Single-Direct` (16–0), `Vanilla-MAD` (14–0), and `Adversarial-ZeroSum` on Steelman Fairness (9–1, $p=0.0215$).
3. **Final Budget Discipline:**
   - All 26 experimental runs (`7,973` live Claude Code calls) finished cleanly at **\$9.1761 / \$10.0000 USD** (**\$0.324 below the \$9.50 hard stop**).

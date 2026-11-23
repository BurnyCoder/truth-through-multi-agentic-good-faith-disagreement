# Learnings — Experiment 05 (Batch 5: `R10` Sensitivity & `R11` Swap Audits)

**Date:** 2026-11-22 *(Audited & Corrected: 2026-11-23)*

1. **Sensitivity Subsets Must Include Genuine Disagreement Items & Reuse Fixed Panels (`R10`):**
   - Selecting `N=6` stratified items without checking Round-0 disagreement produced 6 unanimous ceiling items (`100%` accuracy, `0 W->R / 0 R->W` across all 7 sweeps, Imputed Multiclass Brier `0.049–0.079`, `3-run Top-1 Brier sample std = 0.0044`). Additionally, `R10_persona_swap` called `_spawn_panel` fresh before rotating slots (`0/6` shared persona sets with `R04`), so future counterfactual slot-swap tests must load the exact saved panel JSON from `R04` rather than re-spawning.
2. **True Length Normalization, Position-Bias Diagnostics & Multiple-Testing Correction in LLM Judges (`R11`):**
   - Truncating to `[:1600]` characters did *not* length-normalize `Single-Direct` (mean `372.7` chars, `synthesis=None`) against `GFD-Full` (`1,600.0` chars with explicit `Steelmen:` and `Cruxes:` headers), confounding the `16–0` sweep.
   - Between length-matched debate syntheses (both `1,600` chars), auditing raw slot choices (`picks_A` vs `picks_B`) revealed strong **Response-B bias** (`10:22` overall) on `GFD vs. Adversarial` (5–6/16 flips; `9–1` Steelman Fairness fell to Holm $p=0.0859$), while `GFD-Full` retained Holm-significant wins over `Vanilla-MAD` across both $m=4$ and global $m=12$ families (`14–0` overall, Holm $m=12$ $p=0.00085$; `15–0` calibration, $m=12$ $p=0.00049$).
3. **Complete Spend & Cache-Inclusive Token Reconciliation:**
   - Experimental runs `R00`–`R11` finished at **\$9.1761** across **7,973** calls; one standalone `tgfd ask` CLI run (`custom_ask`, 18 calls, \$0.0219) brought `results/budget_ledger.json` to **\$9.1980 / \$10.0000 USD** (**7,991** total calls, **46,694,523 total tokens** incl. 33.92M cached input tokens, \$0.302 below the \$9.50 hard stop).

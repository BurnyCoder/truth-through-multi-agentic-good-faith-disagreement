# Learnings — Experiment 05 (Batch 5: `R10` Sensitivity & `R11` Swap Audits)

**Date:** 2026-11-22 *(Audited & Corrected: 2026-11-23)*

1. **Sensitivity Subsets Must Include Genuine Disagreement Items (`R10`):**
   - Selecting `N=6` stratified items without checking Round-0 disagreement produced 6 unanimous ceiling items (`100%` accuracy, `0 W->R / 0 R->W` across all 7 sweeps). While `R10` cleanly measured API cost scaling (`K=3` and `R=1` cut spend ~42%, noting `enable_itt_verify=False` saved \$0.0018), testing whether lean `K=3`/`R=1` preserves disagreement resolution requires harder non-unanimous items.
2. **True Length Normalization & Multiple-Testing Correction Are Essential in LLM-as-a-Judge Audits (`R11`):**
   - Truncating to `[:1600]` characters did *not* length-normalize `Single-Direct` (mean `372.7` chars, `synthesis=None`) against `GFD-Full` (`1,600.0` chars with explicit `Steelmen:` and `Cruxes:` headers), confounding the `16–0` sweep.
   - Between length-matched debate syntheses (both `1,600` chars), AB/BA swap control caught 5–6/16 position flips vs. `Adversarial-ZeroSum` (where `9–1` Steelman Fairness fell to Holm $p=0.0859$ after correcting across the 4 axes), while `GFD-Full` retained Holm-significant wins over `Vanilla-MAD` (`14–0` overall, Holm $p=0.00037$; `15–0` calibration).
3. **Complete Spend Reconciliation:**
   - Experimental runs `R00`–`R11` finished at **\$9.1761** across **7,973** calls; one standalone `tgfd ask` CLI run (`custom_ask`, 18 calls, \$0.0219) brought `results/budget_ledger.json` to **\$9.1980 / \$10.0000 USD** (**7,991** total calls, \$0.302 below the \$9.50 hard stop).

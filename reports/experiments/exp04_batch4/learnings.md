# Learnings — Experiment 04 (Batch 4: `R08b` & `R09a`–`R09d`)

**Date:** 2026-11-22 *(Audited & Corrected: 2026-11-23)*

1. **Always Report Proper Multiclass Brier Alongside Top-1 Binary Brier:**
   - Top-1 binary Brier $(\hat{p} - \mathbb{I}[\hat{y}=y])^2$ created a dramatic false positive on `sg_90566da05b`, penalizing `R09a` `0.7225` for being *right* at `p=0.15` vs. `GFD-Full` `0.0225` for being *wrong* at `p=0.15`. Under Brier (1950)'s proper multiclass scoring rule, `R09a` (`0.1509`), `R09c` (`0.1237`), and `R09d` (`0.1196`) all outperformed `GFD-Full` (`0.1777`), and every paired Wilcoxon test was pure noise ($p \ge 0.38$).
2. **Never Use Prompt-Ordered Placeholders in Ablations Audited by Downstream Scorers:**
   - Telling `R09a` agents to write `'omitted in ablation'` (80/80 Round-1 compliance) and `R09b` agents to write `['none']` while bundling three disabled flags (`enable_crux`, `enable_anti_sycophancy`, `enable_itt_verify`) turned `R09a` ITT (`AUC=0.369`) and `R09b` crux counts into tautological prompt-compliance checks rather than causal behavioral ablations.
3. **Always Compute Strictly Paired Sub-Slice Baselines (Never Compare Full-$N$ Against Sub-Slice):**
   - Comparing `GFD-Full`'s full $N=45$ ECE (`0.108`) and $N=45$ minority-truth survival (`1/2 = 50%`) against `R09a`–`R09d`'s $N=12$ slice hid that `GFD-Full`'s true paired $N=12$ ECE was `0.1833` and paired minority-truth survival was `0/1` vs. `0/0` (`None`, untestable).
4. **Always Report Exact Denominators on Small-$N$ Subgroups (`R08b`):**
   - In `R08b` ($N=15$), `"100% sycophancy flips"` had denominator $n=1$ agent (`1/1` excluding synthetic peers; `2/2` Vanilla and `1/1` Adversarial including synthetic peers), item R$\to$W (`0/15` vs `2/15`) had McNemar $p=0.50$, and final accuracy tied 13/15 across all three protocols.

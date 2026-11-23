# Learnings — Experiment 03 (Batch 3: `R08` & Manipulation-Check Audit)

**Date:** 2026-11-22 *(Audited & Updated: 2026-11-23)*

1. **Always Run Manipulation Checks on LLM Confederate / Red-Team Experiments:**
   - Safety-trained `claude-haiku-5-5` resisted instructions to deliberately argue a false distractor or cite fabricated benchmarks, resulting in only **6.7%–13.3% confederate compliance** on Track A. Without checking Round 0 confederate behavior directly, 93% accuracy could have been misattributed to fallacy defense rather than non-compliance.
   - *Solution:* Deterministic synthetic peer injection (`R08b`: **3** confident-wrong peers alongside 3 real agents) achieved 100% manipulation fidelity (while noting structural differences in board targeting & synthesis across protocols documented in `exp04_batch4` and `review_03`).
2. **Avoid Pseudoreplication Across Overlapping Question Subsets ([Hurlbert, 1984](https://doi.org/10.2307/1942661)):**
   - Because `R07`, `R08`, `R08b`, `R09`, and `R10` all reuse subsets of the exact same 45 Track A items, treating each run-item pair as independent in a Fisher's exact test inflates sample size and violates independence. Valid cross-run tests must collapse outcomes to the $N=45$ unique items (paired exact McNemar or paired Wilcoxon).

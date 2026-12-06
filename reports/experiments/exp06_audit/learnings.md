# Learnings: Experiment 06 (review_06 audit re-analyses and R11b)

1. **What I first got wrong.**
   - *The mistake.* My first planning pass concluded that "H3 is mislabelled FALSIFIED", because the right-closed ECE favoured GFD (0.1067 < 0.1204). I had applied the literal rule to an estimator chosen *after* results existed.
   - *The correction.* Re-reading the git history showed that the preregistration (`2ce78b9`) was followed 17 minutes later, and before any results, by the estimator commit (`b7f94c4`). That estimator gives 0.1084 ≥ 0.0640, so the literal outcome is FALSIFIED.
   - *The lesson.* Check *which* estimator a preregistered rule binds to before checking the rule.
2. **Why the estimators disagree.** GFD's synthesizer emits a few round credences: 13/45 are exactly 0.60, and 20/45 sit on 0.1 edges.
   - `np.linspace(0, 1, 11)` yields the edges 0.30000000000000004, 0.6000000000000001 and 0.7000000000000001; the edges 0.1, 0.2, 0.4, 0.5, 0.8 and 0.9 are exact.
   - The frozen `[lo, hi)` estimator is therefore a *hybrid*: values at 0.3, 0.6 and 0.7 go to the lower bin (as in right-closed bins), while values at the other edges go to the upper bin (as in left-closed bins).
   - Guo right-closed bins send every edge value to the lower bin; exact left-closed bins send every edge value to the upper bin.
   - The comparison therefore turns on where a handful of tied values land. Reporting the credence granularity (`credence_granularity`) makes this visible.
3. **Truncation is not length matching.** The legacy R11 formatter joined sections in a fixed order and cut at 1,600 characters. GFD's verbose Steelmen section consumed the budget, so Cruxes never reached the judge. Fix: (a) log the exact judge inputs, and (b) water-fill the budget across sections. R11b cost $0.0235 and settled the question: the Vanilla comparison holds and the Adversarial comparison stays null.
4. **The aggregation step is a treatment.**
   - An LLM synthesizer can override a correct majority (`musr_mm_0152`: 4–1 correct, synthesizer chose the minority answer at 0.60).
   - Re-aggregating every run with one rule is cheap ($0) and should be standard in MAD comparisons.
   - Here it showed a calibration/accuracy trade-off rather than a pure loss.
5. **Base rates.** "0 right→wrong flips" needs the number of changes of any kind. GFD agents changed answers on 9/225 agent-items vs 19/225 for Vanilla. The anti-sycophancy prompt ("NEVER change your answer ... merely because other agents disagree") explains much of it.
6. **Heredoc pitfalls on Windows Git Bash.** `\\n` inside a heredoc became a real newline in a Python patch and broke `engine.py`. Write patch scripts to files with an editor tool instead of using heredocs that contain backslashes.
7. **Generated numbers prevent audit drift.** Several wrong phrases ("length-matched", mixed-track token ratios, "Nixon adaptive ECE") had survived audits 03–05 because they lived in hand-typed prose. Generated tables and `tests/test_claims.py` now make such drift fail CI.

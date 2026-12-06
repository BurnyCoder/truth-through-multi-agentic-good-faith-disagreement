# Learnings: Experiment 07 (R12 seed replication)

1. **A single run can make a calibration result look fragile when the instability is really run-to-run noise.**
   - *Seed 1.* H3's direction flipped with the ECE bin convention, and review_06 traced this to coarse credences sitting on bin edges.
   - *Three seeds.* Pooled over three runs, all six estimators agree. Meanwhile, one condition's ECE moved from 0.064 to 0.150 between seeds.
   - *Lesson.* For 45 items with credences in steps of 0.05–0.10, run-to-run variance in ECE is at least as large as the between-protocol differences. Calibration claims need replicates before estimator choices are even worth arguing about.
2. **Write the replication plan before looking, and make the code reproduce the old numbers first.**
   - `tests/test_seeds.py` copies the seed-1 logs into fake seeds 2 and 3 and checks that the analysis reproduces the preregistered seed-1 numbers exactly, with zero seed variance.
   - This caught no bug, but it proves that the pooling, Wilcoxon and bootstrap code are consistent with the seed-1 pipeline before any new data existed.
3. **Check that "the same configuration" really is the same.**
   - The manifest equality test passed, but a field description inside a pydantic schema had been edited after seed 1 (a review_05 note).
   - Field descriptions are sent to the model through `--json-schema`, so this would have changed the prompt.
   - The fix restored the description and compared all 11 schemas byte for byte with the seed-1 commits.
4. **Early cost signals are noisy.**
   - After 27 SC-Matched items, R12 looked 24–28% more expensive per call than seed 1, enough to threaten the $17.00 hard stop.
   - The full run ended at +4% for that condition, and R12 as a whole cost $6.43 against a $6.47 estimate.
   - Lesson: project costs from completed runs, not from the first few items of one run, before asking for more budget.
5. **Replicates taken weeks apart mix noise with drift.**
   - The Claude CLI has no sampling seed, and seeds 2–3 ran two weeks after seed 1.
   - Output length rose 0.6–6.6% per item in five conditions, which is a measurable, if small, drift.
   - Logging the CLI version (now in `results/runs_seeds/environment.jsonl`) would have made this checkable for seed 1 too.
6. **Crash-resume leaves traces in cost data.** Seed 1's Adversarial-ZeroSum shows 17.1 calls per item vs 16.0 in seeds 2–3. The excess is duplicate calls from a resumed crash, not a protocol difference. Token comparisons across runs should use completed-item calls only.
7. **Replication clarifies but does not add power.** Averaging three seeds per item removes noise within each item but not variation between items. With 45 items, R12 can show that verdicts are stable, not that protocols are equivalent. The next step is more items, not more seeds.
8. **Rendering checks catch figure bugs that tests miss.**
   - Four problems with Figure 8 showed up only when looking at the rendered image or the compiled paper:
     - the legend-greying code recoloured the plotted markers themselves, because `get_legend_handles_labels` returns the live artists;
     - the rotated two-line tick labels collided;
     - with real data, a per-panel legend placed by `loc="best"` covered Adversarial-ZeroSum's pooled bar;
     - the image title said "Figure 8", while the paper numbers the same figure 7. Figure 7's title had the same mismatch.
   - Fixes: proxy `Line2D` handles; horizontal wrapped labels; one shared `fig.legend` above the panels; no figure numbers inside image titles.

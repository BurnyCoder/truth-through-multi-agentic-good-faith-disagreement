# Experiment 07: Seed Replication of the Six Core Conditions (`R12`)

**Dates:**
- Preregistered and merged 2026-12-06 (PR #2, before any R12 call).
- Runs: 2026-12-06, 16:58–21:07 UTC.
- Analysed: 2026-12-07.

**Status and type:** complete; preregistered (preregistration §11, with the execution addendum in §12).

**Spend:** $6.4316 over 5,946 calls (seed 2: $3.2060; seed 3: $3.2255), against a $6.47 estimate. The ledger ended at $15.6531 of the owner-approved $17.00 hard stop.

**Code:**
- `src/tgfd/cli.py --stage seeds` and `core_config`;
- `src/tgfd/eval/seeds.py` (analysis);
- `src/tgfd/eval/tables.py` (`seed_*` tables);
- `src/tgfd/eval/plots.py::_fig8_seeds`;
- `docs/app.js::renderSeeds`.

**Tests:**
- `tests/test_seeds.py`: manifest fidelity, bin-index conventions, the ECE bootstrap, the H1 literal rule, and the triplicated-seed-1 reproduction;
- `tests/test_claims.py`: the R12 prose numbers.

**Outputs:**
- `results/runs_seeds/R12_s{2,3}_*/` (raw items, turns, manifests);
- `results/runs_seeds/environment.jsonl`;
- `results/summary_metrics.json` → `seed_replication`;
- Figure 8;
- the generated tables `seed_verdicts`, `seed_summary`, `seed_tests`, `seed_secondary` and `seed_cost`.

## Why
Before R12, every core condition was a single stochastic run on 45 Track A items (review_06, finding F11). Run-to-run variance therefore entered no confidence interval. The only replicates (R10) covered 6 items that every agent already answered correctly. R12 asks two questions:
1. Do the seed-1 literal verdicts (H1, H3) survive when every condition is run three times?
2. How large is seed-to-seed variation compared with the differences between protocols?

## What was run
- **Conditions:** Single-Direct, Single-SelfSteelman, SC-Matched (K=15), GFD-Full (K=5, 2 rounds), Vanilla-MAD (K=5, 2 rounds) and Adversarial-ZeroSum (K=5, 2 rounds, LLM judge). Model `claude-haiku-5-5`, effort `low`.
- **Items:** the same 45 frozen Track A test items as seed 1.
- **Replicates:** seed 1 is the logged R01–R06 runs. Seeds 2 and 3 are new runs, `R12_s2_*` then `R12_s3_*`, in R01→R06 order.
- **What a "seed" is:** a replicate label only. The Claude CLI exposes no sampling seed, so a replicate re-samples the model's stochastic outputs, including the LLM-generated personas.
- **Fidelity checks** (`tests/test_seeds.py`, PR #2):
  - `core_config` equals the logged seed-1 `manifest.json` configuration, apart from `run_id` and `seed_idx`;
  - the 11 pydantic JSON schemas are byte-identical to the seed-1 commits;
  - every R12 manifest has the seed-1 prompt-bundle SHA-256.
- **Completeness:** all 12 cells finished 45/45 items, with no unparseable answer and no missing confidence.

## How it was analysed (preregistered §11)

| Analysis | Method |
|---|---|
| RH1 (confirmatory, Holm m=6) | Per-item means over 3 seeds; two-sided Wilcoxon signed-rank test (`zero_method="wilcox"`) of GFD-Full vs Vanilla-MAD, Adversarial-ZeroSum and SC-Matched on accuracy and Top-1 Brier; literal §2 H1 rule |
| Uncertainty | Item-cluster bootstrap, 10,000 resamples (each item carries its 3 seeds), seed 20261122; MuSR scenario-cluster bootstrap as a sensitivity check |
| RH3 | Pooled 135 predictions per condition; frozen ECE estimator (binding) and Δp_wrong vs Adversarial-ZeroSum; exact vectorized item-cluster ECE bootstrap; all six ECE estimators |
| RA1 | GFD synthesizer overrides of its final-round majority (exact binomial R→W vs W→R); logged vs majority Brier; majority-aggregated comparisons vs Vanilla-MAD (exploratory) |
| RM1 | Answer-change rate, GFD-Full vs Vanilla-MAD (item-cluster bootstrap and Wilcoxon on per-item rates) |
| Seed variability | Per-seed accuracy, Brier and frozen/Guo ECE; between-seed SD; share of items whose correctness changes across seeds; per-seed literal verdicts |
| Drift check (descriptive) | Track A calls, output tokens and USD per item by seed, from `budget_events.jsonl` |

**Independent check.** `reports/reviews/review_07_independent_check.py` re-derives the following with NumPy/SciPy only, and matches the pipeline exactly:
- the pooled accuracies and Brier scores;
- the six RH1 Wilcoxon p-values and their Holm adjustment;
- the pooled frozen ECE;
- the override counts.

## Results (all numbers are generated; see README "R12" and paper Section 5)
- **RH1: falsified.** It is falsified pooled over seeds and in every seed alone.
  - Pooled accuracy: GFD-Full 81.5%, Vanilla-MAD 82.2%, Adversarial-ZeroSum 79.3%, SC-Matched 80.7%.
  - No Holm-adjusted p is below 0.05.
  - The Brier comparison favours Vanilla-MAD (unadjusted p = 0.048, Holm p = 0.285).
- **RH3: falsified, and estimator-robust.**
  - Pooled frozen ECE is 0.0769 for GFD-Full vs 0.0629 for Adversarial-ZeroSum.
  - All six estimators place GFD-Full higher, so the seed-1 estimator dependence does not replicate.
  - No difference is significant.
  - Seed 3 alone would not falsify H3: Adversarial-ZeroSum's frozen ECE was 0.0640, 0.0656 and 0.1502 in seeds 1–3.
- **Seed variability.**
  - Accuracy SD across seeds ranges from 0 to 3.4 pp.
  - 1–5 of 45 items change correctness across seeds in every condition.
  - The ECE SD across seeds reaches 0.049, which is as large as the ECE differences H3 tests.
- **RA1:** 4 right→wrong and 0 wrong→right overrides in 135 item-runs (p = 0.125). The direction replicates seed 1 (2–0); the result is not significant.
- **RM1:** 28/675 vs 42/675 answer changes (Wilcoxon p = 0.173). The difference is smaller than in seed 1 and not significant. Right→wrong agent changes: GFD-Full 1, Vanilla-MAD 7, Adversarial-ZeroSum 26 (of 675 each).
- **Drift:** output tokens per item were 0.6–6.6% higher in seeds 2–3 for five conditions. Adversarial-ZeroSum shows −11.1%, because seed 1's R06 contains crash-resume duplicate calls.

## Interpretation
- **What R12 strengthens:** the seed-1 negative result on objective items. Across three runs per condition, GFD-Full never beats Vanilla-MAD.
- **What R12 changes:** the H3 picture. The seed-1 estimator dependence was a single-run artefact. Pooled over seeds, every estimator points the same way, against GFD-Full.
- **What R12 cannot do:** establish equivalence. With 45 items it has 80% power only for accuracy differences of about 9–13.5 pp (§11.4).
- **Main methodological lesson:** single-run calibration comparisons on 45 items are dominated by run-to-run noise.

## Hyperparameter choices
None were new. Every setting is the seed-1 setting, by design: the point of R12 is replication. The bootstrap uses 10,000 resamples and the seed 20261122, as in the seed-1 analysis.

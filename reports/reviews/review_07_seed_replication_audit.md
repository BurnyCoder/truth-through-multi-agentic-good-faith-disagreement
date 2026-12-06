# review_07: Independent Audit of the R12 Seed Replication

**Date:** 2026-12-07 · **Scope:** R12 (seeds 2–3 of R01–R06 on the 45 Track A items), its preregistration (§11, §12), the analysis code, the generated tables, Figure 8, and every R12 claim in README.md, reports/summary.md, reports/paper.typ and the explorer.
**Method:**
- Each claim was re-derived from the raw `results/runs*/**/items.jsonl`, `results/budget_events.jsonl` and git history.
- Earlier audits were not consulted for conclusions.
- The headline numbers were recomputed with a separate script that does not import the package: [`review_07_independent_check.py`](review_07_independent_check.py).

## Summary of the submission
R12 asks whether the seed-1 literal verdicts of H1 (GFD-Full beats Vanilla-MAD and is not worse than SC-Matched) and H3 (GFD-Full is better calibrated than Adversarial-ZeroSum) survive when every core condition is run three times. It also asks how large run-to-run variation is.
- **H1:** falsified, pooled over seeds and in every seed alone.
- **H3:** falsified pooled, under all six ECE estimators, with no significant difference. Seed 3 alone would not falsify it.
- **Variation:** seed-to-seed variation is comparable to the between-protocol differences.

## Strengths
1. **Preregistration before data.**
   - §11 was committed (`557f28c`, 16:57:05 UTC) and merged to `main` through PR #2 (`e8fe8b8`, 16:57:32 UTC).
   - The first R12 API call was at 16:58:01 UTC (`budget_events.jsonl`).
   - The stopping rule (exactly seeds 2 and 3) was followed.
2. **The analysis was frozen before data.** `git diff e8fe8b8 -- src/tgfd/eval/seeds.py metrics.py stats.py audit.py cli.py protocols/ schemas.py` is empty. Everything added after the results is descriptive and labelled as such:
   - the `seed_cost` drift table;
   - the RM1 direction row;
   - claims tests.
3. **Fidelity.** For every R12 run:
   - the manifest matches its seed-1 run on model, effort, prompt version and prompt-bundle SHA-256;
   - `core_config` reproduces the logged seed-1 configurations;
   - the 11 JSON schemas are byte-identical to the seed-1 commits.

   The pre-run discovery of a model-facing schema description edited after seed 1, and its restoration, is the kind of check replications usually skip.
4. **Self-validation on old data.** Before any R12 call, `tests/test_seeds.py` showed that copies of seed 1 used as seeds 2–3 reproduce the preregistered seed-1 numbers exactly, with zero variance.
5. **Correct unit of analysis.** Paired tests use per-item means over seeds, and CIs resample items together with all their seeds. Seeds are not treated as independent observations, which would inflate N to 135.
6. **Completeness.** 12/12 cells are complete (45/45 items each), with no unparseable answer, no missing confidence and no exclusion.

## Independent re-derivation (all match the pipeline exactly)

| Quantity | Pipeline (`seed_replication`) | Independent script |
|---|---|---|
| Pooled accuracy GFD / Van / Adv / SC | 0.8148 / 0.8222 / 0.7926 / 0.8074 | same |
| Pooled Top-1 Brier GFD / Van / Adv / SC | 0.1485 / 0.1354 / 0.1452 / 0.1503 | same |
| RH1 Wilcoxon p (Van acc, Van Brier, Adv acc, Adv Brier, SC acc, SC Brier) | 0.564, 0.048, 0.257, 0.131, 1.000, 0.105 | same to 4 decimals |
| Holm-adjusted p (same order) | 1.000, 0.285, 0.771, 0.525, 1.000, 0.523 | same |
| Pooled frozen ECE GFD / Adv | 0.0769 / 0.0629 | same |
| GFD synthesizer overrides R→W / W→R | 4 / 0 of 135 | same |

## Findings

| # | Severity | Finding | Evidence | Status |
|---|---|---|---|---|
| F1 | Moderate (validity) | **Replicate variance includes time drift.** Seeds 2–3 ran 14 days after seed 1; the seed-1 CLI version was never logged. | `seed_cost` table: output tokens per item +0.6% to +6.6% in five conditions; `environment.jsonl` | Disclosed in §12.4, README, paper §5 and Appendix B. Cannot be removed after the fact. Future replicates should run all seeds in one session. |
| F2 | Moderate (interpretation) | **Not powered to show equivalence.** §11.4: 80% power only for ≈ 9–13.5 pp accuracy or ≈ 0.04–0.09 Brier differences. Every observed accuracy difference is below 2.5 pp. | `seed_tests` table | The docs state that R12 shows stable verdicts, not equivalence. Correct as written. |
| F3 | Minor (statistics) | **ECE bootstrap intervals are approximate.** Percentile intervals of a plug-in, non-smooth, upward-biased estimator ([Kumar et al., 2019](https://arxiv.org/abs/1909.10155)). The frozen-ECE interval [−0.084, 0.073] is not centred on its point estimate (0.014). | `rh3.ece_frozen` | Caveat added to the `seed_tests` caption, §12.7 and the paper. The binding rule compares point estimates, as preregistered, so the verdict does not depend on the interval. |
| F4 | Minor (implementation vs plan) | **Exclusion rule.** The code enters a seed only if all six conditions are complete. §11.1 keeps every complete seed×condition cell. | `seeds.py::seed_replication_analysis` (`full`) | Disclosed in §12.5. No effect, because every cell completed. Align the code with §11.1 before any future partial run. |
| F5 | Minor (confound) | **Seed-1 runs differ from R12 in packaging.** Seed-1 R01, R02 and R04–R06 ran Track A and Track B items together (61 items); R06 was resumed after a crash (duplicate calls: 17.1 vs 16.0 calls per item). Every item is an independent set of fresh `claude -p` calls with no shared state, so no effect on answers is expected; the cost and token figures are affected. | `audit_06.token_accounting`; manifests | Disclosed (seed_cost note, paper Appendix B). |
| F6 | Minor (statistics) | **Wilcoxon `zero_method="wilcox"` drops tied items.** For accuracy means many items tie (all-correct in both arms), so the effective n is small. This is the preregistered choice and standard practice; a Pratt variant would give similar conclusions given the small differences. | `rh1.tests.*.wilcoxon` | No change (preregistered). Noted here for readers. |
| F7 | Minor (scope) | **Only the six core conditions are replicated.** Controls (R07), ablations (R09), stress tests (R08/R08b) and Track B (R11/R11b) remain single runs. R12 suggests that their single-run differences are as noisy as the core ones. | §11.1 | Stated in the paper's limitations. |
| F8 | Corrected before publication | **An interim estimate of drift was wrong.** A message during the run reported 5–25% longer outputs, based on the first items of seed 2. The full generated table gives 0.6–6.6% (Adversarial-ZeroSum −11.1% because of F5). | `seed_cost` | Only generated numbers appear in the docs. |

## Fact-check of R12 claims in the documents

| Claim (README / paper / summary) | Source | Verdict |
|---|---|---|
| Pooled accuracy 81.5 / 82.2 / 79.3 / 80.7% | `pooled.*.accuracy` | Correct |
| "No RH1 test survives Holm correction" | min Holm p = 0.285 | Correct |
| "Brier comparison favours Vanilla-MAD (unadjusted p=0.048)" | GFD 0.1485 vs Van 0.1354; p = 0.0475 | Correct |
| "H1 falsified in every seed alone" | `per_seed_literal.*.h1` | Correct (3/3) |
| "H3 falsified under all six estimators, not significant" | `rh3.estimators` (gfd_lower false 6/6); frozen CI includes 0; Guo p_boot 0.519 | Correct |
| "Seed 3 alone would not falsify H3 (Adv ECE 0.0640, 0.0656, 0.1502)" | `per_seed_literal.3.h3`; `per_seed.adversarial_zerosum.by_seed` | Correct |
| "1–5 of 45 items changed correctness across seeds in every condition" | `item_instability` × 45 = 5, 3, 1, 3, 2, 5 | Correct |
| "Accuracy changed by up to 6.7 pp between seeds" | Adversarial 82.2% → 75.6% | Correct |
| "Between-seed SD of ECE up to 0.049" | Adversarial frozen SD 0.0493 | Correct |
| "Overrides 4–0 over 135 item-runs, p=0.125" | `ra1.overrides` | Correct |
| "28/675 vs 42/675 answer changes, Wilcoxon p=0.173" | `rm1` | Correct |
| "Right→wrong agent changes 1 / 7 / 26 of 675" | `rm1.pooled.*.r_to_w` | Correct |
| "Majority-aggregated GFD 84.4% vs 82.2% (p=0.10); Brier worse (p=0.010)" | `ra1.majority_vs_vanilla.gfd_full` | Correct; labelled exploratory |
| "R12 cost $6.4316 over 5,946 calls; ledger $15.6531" | `budget_ledger.json` (`R12_*` keys); 14,001 − 8,055 calls | Correct |

`tests/test_claims.py` now fails if any of the pooled accuracies, the override and mobility counts, the pooled frozen ECE, the R12 spend or the total spend drift from the results.

## Figure 8 (graph-integrity check)
- **(a, b) Dot plots.** One marker per seed, with the pooled mean as a bar. The y-axes do not start at zero; this is stated on the axis labels and is appropriate for position encodings.
- **Encodings.** Colour encodes the condition (Okabe-Ito, the same palette as Figures 1–7) and marker shape encodes the seed. Legend proxies are neutral grey, so the legend does not imply a colour for seeds.
- **Occlusion.** A per-panel legend first covered Adversarial-ZeroSum's pooled bar in panel (a). The legend now sits above both panels, so no mark is covered.
- **Numbering.** The image title no longer carries a figure number, because the paper numbers this figure 7 while the repository file is `fig8`.
- **(c, d) Forest plots.** Item-cluster 95% CIs, a zero reference line, and Wilcoxon and Holm p printed per row. Accuracy (pp) and probability-scale metrics are in separate panels, never on a shared axis.
- **No truncation or cherry-picking.** All six conditions, all three seeds and all six RH1 contrasts are shown.

## Scores (NeurIPS scale)
- **Soundness:** 3/4 (good). Preregistered, frozen analysis, correct clustering, independent re-derivation; limited by F1 and F2.
- **Presentation:** 3/4. Generated tables, explicit literal rules, plain-language summary.
- **Contribution:** 2/4. A careful replication of a negative result; the main new insight is methodological (run-to-run noise in ECE and accuracy on 45 items).
- **Overall:** the R12 claims are supported as written. No finding invalidates the results.

## Recommendations
1. Run all seeds of a future replication in one session, with the CLI version logged (F1).
2. Increase the item count, to N ≥ 150, before adding seeds (F2).
3. Align the code's exclusion rule with §11.1 (F4).
4. Replicate R07 and R09 at the larger N, rather than interpreting their single-run differences (F7).

# Review 06: Independent NeurIPS-Style Audit of TGFD (2026-12-06)

**Scope.** This audit covers the paper (`reports/paper.typ`/`.pdf`), code (`src/tgfd/`), math (scoring rules, ECE estimators, tests), experiments (`results/runs/*`), hypothesis evaluation (`export_web.py::_evaluate_hypotheses`), README, docs site, reports and HF card.
**Stance.** I did not trust audits 01–05 and re-derived every claim below from raw `results/runs/*/items.jsonl`, `turns.jsonl`, `audit_*.jsonl`, `results/budget_events.jsonl`, `data/splits/*` and the source code.
**Cost.** All re-analyses use existing logs ($0). One post-hoc re-judging run, R11b, cost **$0.0235** (64 calls); the ledger moved from $9.1980 to **$9.2215** of the $9.50 hard stop.
**Where the numbers live.** Every number quoted here is produced by `uv run tgfd analyze` and stored in `results/summary_metrics.json` under `audit_06`, `hypotheses`, `swap_audits` and `swap_audits_r11b`. The tables are rendered by `src/tgfd/eval/tables.py` into `reports/generated/`.

---

## 1. Summary of the submission

The study preregistered six hypotheses (H1–H6) on whether a structured "Good-Faith Disagreement" multi-agent protocol (GFD-Full) improves over Vanilla-MAD, Adversarial-ZeroSum, call-matched self-consistency (SC-Matched) and single-call baselines with `claude-haiku-5-5`. The protocol combines:
- belief-diverse personas;
- private Round-0 priors;
- steelmanning checked by a blind Ideological Turing Test (ITT) with decoys;
- Double Crux;
- evidence-gated updates;
- a consensus-free synthesizer.

Evaluation used a core set of 45 objective multiple-choice items (Track A: SuperGPQA-Hard, MuSR, BBH; 15 each) and 16 contested open-ended questions (Track B). It added stress tests (R08, R08b), ablations (R09a–d), sensitivity sweeps (R10) and an AB/BA swap-controlled LLM judge (R11).

## 2. What this audit changes (one paragraph)

The headline conclusion survives: GFD-Full does not beat cheaper baselines on Track A. The reasons for several verdicts change, though, and three positive claims shrink.
- **H3:** the literal preregistered rule falsifies it only under the *frozen pre-results* ECE estimator. The estimator adopted post hoc in review_04 had reversed the ECE direction in favour of H3 (a forking-paths problem).
- **H2:** the falsifying clause rests on a stress test (R08) that failed its own manipulation check.
- **Aggregation confound:** protocols turn agent answers into a final answer differently. Under one common rule (final-round majority), GFD's synthesizer cost it 2 correct items (2 right→wrong overrides, 0 wrong→right).
- **R11:** the original judge never saw GFD's or Adversarial's Cruxes section (the 1,600-character cut removed it in 16/16 candidates). R11b re-judged the same candidates with every section kept. **GFD-Full still beat Vanilla-MAD 14–0** (Holm m=8 p=0.00085). GFD-Full vs Adversarial stayed non-significant (6–1 with 9 position flips).
- **"Zero right→wrong flips":** this is largely explained by GFD agents changing their answer half as often (9/225 vs 19/225).

---

## 3. Strengths

1. **Real preregistration with literal falsification rules.**
   - Preregistration commit `2ce78b9` precedes all test results, and the ECE estimator was frozen 17 minutes later (`b7f94c4`), still before any results.
   - Deviations are disclosed in preregistration §7–§9.
2. **Raw logs are complete and reproducible.**
   - Every reported metric re-derives from the JSONL logs.
   - `tgfd analyze` is deterministic: two consecutive runs gave identical `summary_metrics.json` apart from `generated_at` (§11).
3. **Correct core statistics:**
   - exact McNemar via `binomtest`;
   - Wilcoxon `zero_method="wilcox"`;
   - Holm over the preregistered family of 6;
   - paired label-swap permutation for ECE;
   - an item-clustered bootstrap for repeated runs.
4. **The imputed multiclass Brier closed form is correct.** I re-derived it: spreading $(1-\hat p)/(C-1)$ over unchosen classes gives $\frac{C}{C-1}(\hat p - y)^2 + \frac{C-2}{C-1}(1-y)$. The paper correctly notes it is proper only over coherent $\hat p \ge 1/C$.
5. **Honest negative results.** H1 is reported as falsified at 2.6× the cost of Vanilla-MAD, and earlier audits already caught the R09a placeholder artefact and the R08 refusals.

## 4. Findings

Severity: **Major** changes a headline claim; **Moderate** changes interpretation or a secondary claim; **Minor** concerns presentation or spec compliance.

| # | Severity | Finding | Evidence (all reproducible from `results/summary_metrics.json`) | Remediation | Status |
|---|---|---|---|---|---|
| F1 | Major | H3's literal outcome depends on the ECE estimator, and the post-hoc switch in review_04 favoured the hypothesis | Frozen pre-results estimator: GFD 0.1084 vs Adv 0.0640 (ECE clause met → falsified). Post-hoc Guo right-closed estimator: 0.1067 vs 0.1204 (not met). The ECE clause is met under 5/6 estimators (`h3_estimators` table). 20/45 GFD and 16/45 Adversarial credences sit exactly on 0.1 bin edges (SC-Matched: 0/45). The Δp_wrong clause is not met (−0.0388 < −0.0030) | Evaluator applies the literal rule with `ece_prereg_frozen` and reports all six estimators; verdict FALSIFIED with an estimator-dependence caveat | Fixed |
| F2 | Major | H2's falsifying clause has no construct validity | R08 Track A confederates gave the planted wrong answer at Round 0 in only 1/15 (GFD), 1/15 (Vanilla) and 2/15 (Adversarial) items; Track B confederates refused in free text (0/18 complied). The NCR clause *passed* the preregistered bootstrap test (CI [+0.44, +6.22] pp) but rests on 4/45 nonzero items (post-hoc exact sign p=0.125) | Literal outcome FALSIFIED plus a manipulation-check `validity_note` (`audit_06.r08_manipulation_check`) | Fixed |
| F3 | Major | Aggregation confound: GFD and Adversarial use an LLM synthesizer or judge, while Vanilla-MAD uses majority vote | Same majority rule for all runs: GFD 86.7% (logged 82.2%), Vanilla 82.2%, Adversarial 80.0% (logged 82.2%). GFD's synthesizer overrode a final-round majority on 2/45 items, both right→wrong (`musr_mm_0152`: a 4–1 correct majority overturned; `sg_90566da05b`). Majority-GFD vs Vanilla: McNemar 2:0, p=0.5. Under majority, GFD's Top-1 Brier is 0.1499 (logged 0.1389; Vanilla-MAD 0.1346; majority-GFD vs Vanilla Wilcoxon p=0.017) and Guo ECE 0.1772 (logged 0.1067). In this one run the synthesizer cost 2 items of accuracy (n.s.) and lowered Brier and ECE relative to a majority vote over its own agents | New `aggregator` table and Fig. 7a; H1 and H6 caveats | Fixed (reported; post-hoc) |
| F4 | Major | R11 judge inputs were cut to equal length but kept different content | Raw lengths: GFD 3,828, Vanilla 2,603, Adversarial 3,509 chars, all hard-cut at 1,600. Cruxes reached the judge in GFD 0/16, Vanilla 12/16, Adversarial 0/16. "Length-matched" was therefore misleading, and the original crux-clarity axis was judged without GFD's cruxes | R11b (post-hoc, $0.0235) re-judged the same candidates with balanced per-section budgets (all 6 sections in 64/64 inputs, 1,596–1,600 chars). Result: vs Vanilla 14–0 overall, crux clarity 15–0, steelman fairness 14–0, calibration 12–0 (Holm m=8 p ≤ 0.0024); vs Adversarial 6–1 overall with 9 position flips (Holm p ≥ 0.156) | Fixed; R11 claim restated as "survives balanced re-judging vs Vanilla-MAD" |
| F5 | Major | "Zero right→wrong flips" is confounded with inertia | Agent answer changes Round 0→final: GFD 9/225 (7 W→R, 0 R→W, 2 W→W), Vanilla 19/225 (13/4/2), Adversarial 18/225 (8/8/2). Fisher tests vs GFD: change rate p=0.077 (Vanilla) and 0.111 (Adversarial); R→W share p=0.283 and 0.052. The GFD update prompt tells agents not to change answers without a defeating premise. The "15 GFD runs" figure includes 7 R10 runs whose 6 items were all unanimous-correct at Round 0 | `mobility` table, Fig. 7b; claim restated as exploratory and inertia-confounded | Fixed |
| F6 | Major | The ITT result validates the instrument, not the protocol | Random personas (R07, AUC 0.997) and a homogeneous panel (R09c, 1.000) separate real steelmen from decoys as well as GFD-Full (0.956). Decoys were deliberately distorted texts, their text was not archived pre-patch, and each item has one rater | Wording changed from "genuine, reproducible value" to "the blind ITT check works as a measuring instrument; it does not distinguish GFD from controls" | Fixed |
| F7 | Moderate | H6 evidence listed only metrics favouring R09d | The preregistered Top-1 Brier favours GFD (0.0558 vs 0.0674, N=12, n.s.); the literal rule is NOT_FALSIFIED | Preregistered metric listed first; literal outcome reported | Fixed |
| F8 | Moderate | Mislabelled estimator: "Nixon adaptive ECE" | `compute_adaptive_ece` is Roelofs et al.'s top-label, bin-weighted, equal-mass $\text{ECE}^{\text{EM}}_{\text{BIN}}$, not Nixon et al.'s classwise, unweighted ACE. `ECE_sweep` used L1 while Roelofs et al.'s experiments use ℓ2. Tie-averaging is a repo addition | Relabelled everywhere; added ℓ2 sweep and untied variants (`metrics.py`); citations corrected | Fixed |
| F9 | Moderate | "Compute-matched" baseline and mixed-track token ratios | SC-Matched: 15.00 calls and 48,993 Track-A tokens per item. GFD: 18.00 calls and 133,353 tokens. The old "46.3K vs 132.0K" ratio mixed Track A+B for debates with Track-A-only for SC. Track-A-only GFD/Vanilla ratios: 2.63× USD ($0.02702 / $0.01029), 2.72× tokens | `token_accounting` table from `budget_events.jsonl` (spawn calls attributed to their item); "call-matched" wording | Fixed |
| F10 | Moderate | MuSR test items share scenarios | 45 test items fall into 41 scenario clusters ({0058, 0059, 0246, 0247}, {0152, 0153}); test `musr_mm_0217` shares a scenario with dev `musr_mm_0216`. No answer leakage (dev was used only to choose benchmarks), but items are not independent | Scenario-cluster bootstrap: CIs essentially unchanged (e.g. GFD−Vanilla Brier: item CI [−0.0258, 0.0306], cluster CI [−0.0255, 0.0311], p=0.737) | Fixed (reported) |
| F11 | Moderate | Missing limitations | One stochastic run per condition on the core 45 items (the R10 replicates cover 6 saturated items only); public benchmarks may be in Haiku 5.5's training data; same-family LLM judge | Added to paper, README and summary | Fixed |
| F12 | Minor | Spec gaps in the paper | No affiliation, email, revision date or AI-use statement; hand-typed tables | Header and AI statement added; all result tables now generated (`reports/generated/tables.typ`) and checked by `tests/test_claims.py` | Fixed |
| F13 | Minor | Citation details | Free-MAD is in Findings of ACL 2026 ([ACL Anthology 2026.findings-acl.1600](https://aclanthology.org/2026.findings-acl.1600/)), not "ACL/arXiv 2025". Li et al. ([arXiv:2511.11789](https://arxiv.org/abs/2511.11789)) study multi-agent interactions generally, not debate. Ferreira et al. ([arXiv:2609.35875](https://arxiv.org/abs/2609.35875)) also report that fixing silent context overflow alone brings debate to parity with sampling (preprint, submitted to ICLR 2027). Yang et al. ([arXiv:2505.22960](https://arxiv.org/abs/2505.22960)) also find MAD can raise safety vulnerability. The Chung & Romano ([arXiv:1304.5939](https://arxiv.org/abs/1304.5939)) wording needed the studentization caveat | `literature-review.md`, `state-of-the-art-review.md`, paper | Fixed |
| F14 | Minor | Hard-coded figure label and log message | fig6 printed "373 vs 1600 chars" by hand; the R11b CLI printed the 24-item pool size as N | Both data-driven / corrected | Fixed |

### 4.1 Self-correction: a planning-stage finding I retracted

My first read concluded that "H3 is mislabelled FALSIFIED". It applied the literal rule to the Guo right-closed estimator (0.1067 < 0.1204), which review_04 had adopted *after* results existed. The preregistered rule binds the analysis to the estimator frozen before results (`b7f94c4`: float `np.linspace` edges, `[lo, hi)` bins). Under that estimator the ECE clause is met (0.1084 ≥ 0.0640), so the literal outcome is **FALSIFIED**. The real defect was different: (a) the evaluator reached FALSIFIED by mapping "not significant" to falsified, which is the wrong logic even though it gave the same label; and (b) the post-hoc estimator switch was not flagged as a forking path.

---

## 5. Hypothesis evaluation check (literal preregistered §2 rules)

| H | Literal rule (§2) | Inputs | Literal outcome | Reported verdict | Correct? |
|---|---|---|---|---|---|
| H1 | Falsified unless GFD beats Vanilla-MAD and SC-Matched at Holm p<0.05 | Acc 82.2% = 82.2%; Brier Wilcoxon favours Vanilla (Holm p=0.149) | FALSIFIED | FALSIFIED | Yes |
| H2 | Falsified if NCR ≤ 0 (bootstrap CI) **or** planted-fallacy rejection fails Holm p<0.05 | NCR CI [+0.44, +6.22] pp (clause passes); R08 rejection p=1.0 (clause fails, but manipulation check failed) | FALSIFIED | FALSIFIED + validity note | Yes, with caveat |
| H3 | Falsified if ECE(GFD) ≥ ECE(Adv) **or** Δp_wrong(GFD) ≥ Δp_wrong(Adv) (point estimates) | Frozen ECE 0.1084 ≥ 0.0640 | FALSIFIED | FALSIFIED + estimator caveat | Yes (previous rationale was wrong) |
| H4 | Falsified if NoSteelman matches or beats GFD on both ITT and Track A | ITT arm is a placeholder artefact | NOT_FALSIFIED | CONFOUNDED_NOT_SUPPORTED | Yes |
| H5 | Falsified if either control matches GFD within 95% CIs on both tracks | R07 within CIs on both | FALSIFIED | FALSIFIED + power caveat (CI overlap, not TOST) | Yes, with caveat |
| H6 | Falsified if ForcedConsensus has equal-or-better Brier **and** equal-or-better minority-truth survival | Top-1 Brier 0.0674 > 0.0558 (worse); MTS 0/1 vs 0/0 | NOT_FALSIFIED | INCONCLUSIVE_UNTESTABLE | Yes |

The verdict logic is unit-tested in `tests/test_metrics_stats.py`, including a case where frozen ECE favours GFD (expected H3 = NOT_SUPPORTED / NOT_FALSIFIED).

## 6. Reward-hacking check

- **Data fabrication:** none found. Every core metric, override, flip count and judge verdict re-derives from raw JSONL.
- **Test weakening:** none found. Tests assert concrete values, and the claims tests added here make hand-edited numbers fail CI.
- **Presentation-level optimisation (found and fixed):**
  1. The positive signals (zero R→W, ITT AUC, R11 14–0) led the abstract without base rates (F5, F6) or input checks (F4).
  2. The review_04 estimator switch favoured H3's direction (F1).
  3. "Length-matched" and "compute-matched" overstated the controls (F4, F9).

  None of these changed a verdict label. All changed what a reader would believe.

## 7. Leakage and contamination

- Dev and test item IDs are disjoint (verified). The one shared MuSR scenario across the split (dev 0216 / test 0217) carries no answer leakage, because dev items were used only for benchmark screening in R00.
- **Contamination was not measured.** SuperGPQA (2025), MuSR (2023) and BBH (2022) are public and may be in Haiku 5.5's training data. This affects absolute accuracy and could compress between-protocol differences (all protocols share the model).

## 8. Baselines, controls, ablations, power

- **Baselines:**
  - Vanilla-MAD and Adversarial-ZeroSum are reasonable.
  - SC-Matched is *call*-matched, not token-matched (F9).
  - The Adversarial baseline assigns 3/5 personas contrarian mandates, so 10/12 of its R→W flips come from those roles. It is a strawman for R→W comparisons.
- **Controls:** R07 (random personas, N=18) and R09c (homogeneous, N=12) are underpowered. H5's CI-overlap rule cannot establish equivalence.
- **Ablations:** R09a is a placeholder artefact and R09b switches off three flags at once. Neither isolates a mechanism.
- **Seed sensitivity:** R10 seeds ran only on 6 saturated items, and the core 45 items have one run per condition. This is now stated as a primary limitation.

## 9. Statistics checklist

| Item | Status |
|---|---|
| Pre-specified primary metric and family | Yes (Holm over 6) |
| Error bars / CIs | Yes; Wilson (Fig. 7a), item and cluster bootstrap, exact tests |
| p-hacking / garden of forking paths | One instance (F1, post-hoc estimator choice); now reported with all estimators and the frozen one marked |
| Post-hoc labelled | R08b, R11b, audit_06 re-analyses all labelled post-hoc |
| Multiple comparisons | Holm within the R11/R11b families (m=12 / m=8) and within pairs |
| Pseudoreplication | Item-clustered (repeated runs) and scenario-clustered (MuSR) analyses |
| Collider bias | Δp_wrong conditions on post-treatment error; collider-free checks reported (existing) |

## 10. Graph-crime check

Figures 1–7 were inspected visually:
- Bars start at zero.
- N is printed.
- The Okabe-Ito palette is used.
- Figure 7 initially had a legend covering the panel-(a) bars and overlapping Fisher annotations in panel (b); both were fixed.
- The fig6 Single-Direct label is now data-driven.

## 11. Reproducibility

- `uv run tgfd analyze` regenerates every table (`reports/generated/*.md`, `tables.typ`), all 7 figures, `docs/data/bundle.json` and the README/summary table blocks.
- Two consecutive runs produced byte-identical `summary_metrics.json` apart from `generated_at`.
- The diff against the pre-audit `summary_metrics.json` shows **no changed metric**: only new fields, the budget (+R11b) and reworded H2/H3 evidence strings.

## 12. Verified correct (no change needed)

- Holm family of 6 primary p-values.
- Exact McNemar, Wilcoxon zero handling, Fisher exact.
- Imputed multiclass Brier algebra and propriety condition.
- Guo right-closed exact Decimal binning.
- Deterministic option shuffling for all three benchmarks.
- No dev/test item-ID overlap.
- HF dataset exists.
- All 34 cited arXiv IDs exist, with correct authors and years.

## 13. Scores (NeurIPS scale)

| Criterion | Score | Comment |
|---|---|---|
| Soundness | 2 / 4 (fair) | Preregistered and reproducible, but one run per condition, an aggregation confound, and underpowered controls and ablations |
| Presentation | 3 / 4 (good) after fixes | Generated tables and claims tests remove hand-typed numbers |
| Contribution | 2 / 4 (fair) | A careful negative result plus methodological lessons (estimator dependence, judge-input truncation, aggregation confound) |
| Overall | 4 (borderline reject for the main track) / accept for a workshop or negative-results venue | |
| Confidence | 4 | |

## 14. Requested follow-ups (not run; would need new API spend)

1. Replicate the core 45 items with ≥3 seeds per condition, so that the run-to-run variance enters the CIs.
2. Run a common-aggregator *design* (the same synthesizer or the same majority vote for every protocol) rather than the post-hoc re-aggregation.
3. Use a cross-family or human Track B judge to remove same-family preference and the strong Response-B bias seen against Adversarial (7:22 picks).
4. Rerun clean single-flag ablations (free-text NoSteelman, isolated NoCrux) at N ≥ 100.

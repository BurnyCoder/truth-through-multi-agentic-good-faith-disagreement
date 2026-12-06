# Progress Report: Truth Through Good-Faith Disagreement (TGFD)

**Last Updated:** 2026-12-06  
**Overall Completion:** **100%: seed-1 study complete and audited (review_06); R12 seed replication (Stage 13) complete and audited (review_07)**  
**Cumulative API Spend (`results/budget_ledger.json`):** **\$15.6531** of the \$17.00 hard stop, **14,001** calls, including R12 (\$6.4316, 5,946 calls). Before R12: \$9.2215 of the original \$9.50 hard stop (**8,055** calls, including the post-hoc R11b re-judging at \$0.0235 / 64 calls; 46,862,424 cache-inclusive tokens; \$0.2785 below the original hard stop)

---

## All Stages Completed
- [x] **Stages 1–2:** Literature Review, SoTA Review, Pre-Results Preregistration (`2ce78b9`), Planned Run Matrix.
- [x] **Stage 3:** Modular `src/tgfd/` package, \$0 offline unit tests, frozen SHA-256 splits, live FastAPI dashboard, GitHub Pages explorer (`b7f94c4`).
- [x] **Stage 4 (`R00`):** Smoke test + Dev Pilot Calibration (\$0.3789); resolved Claude 5.5 `reasoning_extraction` filter & replaced saturated TruthfulQA-MC1 pre-test (`47f9cce`).
- [x] **Stages 5–9 (`R01`–`R11` + `R08b`):** Executed all 26 experimental runs across Track A ($N=45$), Track B ($N=16$), controls, interventions, ablations, sensitivity sweeps, and AB/BA swap audits.
- [x] **Stage 11 (Independent Ground-Up Scientific, Statistical, Code, Visual & Citation Audit — 2026-11-23, \$0.00 API cost):** Conducted a fully independent ground-up audit ([review_05_independent_audit.md](reviews/review_05_independent_audit.md)) directly from immutable raw JSONL logs and source code without reading prior reviews, remediating:
  - **Blind ITT Missingness & Decoy Archive:** Refuted the erroneous "unanimous-item skip" claim (100% of items received decoy calls; `27/39` unanimous `R04` items were rated, and all `50/50` missing ITT items across 7 runs were Round-2 `incoming_steelman_ratings: []` schema omissions); disclosed `170` unlogged historical decoy calls and hardened `engine.py` (`stage="decoy_strawman"`) for future runs; added item-clustered ITT fidelity-mean CIs and true within-rater paired win rates + Wilcoxon tests (`R04`: `43/45 = 96.7%`, $p=8.8\times 10^{-9}$).
  - **Calibration, Proper Scoring & Permutation Rigor:** Added true monotonic **Roelofs et al. (AISTATS 2022) `ECE_sweep`** (`GFD 0.0920` worst among all 6 core methods vs. `Adv 0.0458`, `Van 0.0438`, `Single 0.0322`), attributed 5-bin equal-mass ECE to Nixon et al. (corrected in review_06: it is Roelofs et al.'s top-label $\text{ECE}^{\text{EM}}_{\text{BIN}}$, not Nixon's classwise ACE), clarified paired **label-swap** permutation null under conditional exchangeability (**Chung & Romano, 2013**; **Phipson & Smyth, 2010**), documented the exact closed-form **Imputed Multiclass Brier** identity + `0` incoherent final predictions (`p < 1/C`), added collider-free unconditional & shared-wrong H3 shifts, added sparse-NCR non-parametric H2 guard, and verified **20/20** passing offline unit tests.
  - **Visual, Schema & Bibliographic Hygiene:** Fixed `fig2` legend occlusion and proportional scatter areas, `fig5` 3-decimal AUCs & genuine item-clustered bar CIs, `fig4` transient-flip annotation, `docs/app.js` figure captions, `planned-runs.md` exact on-disk `manifest.json` schema, `README.md:119` verbatim quote, missing publication venues (`AAAI 2026`, `COLING 2025`, `ACL 2025`, `COLM 2024`), recompiled `reports/paper.pdf`, and synchronized all reports and explorer bundles.

- [x] **Stage 12 (independent audit [review_06](reviews/review_06_independent_audit.md), 2026-12-06, \$0.0235):** re-derived all claims from raw logs, ignoring earlier audits.
  - **Verdict logic:** literal §2 verdicts with validity notes. H3 is evaluated with the frozen pre-results estimator, and all six ECE estimators are reported.
  - **Post-hoc `audit_06` re-analyses:** common aggregator, answer mobility, R11 judge-input composition, Track-A token accounting, MuSR scenario clusters and an R08 manipulation check.
  - **Balanced R11b re-judging:** GFD vs Vanilla-MAD 14–0 again; GFD vs Adversarial-ZeroSum still n.s.
  - **Generated numbers:** script-generated Markdown/Typst tables spliced into README, summary and paper, with `tests/test_claims.py` guarding against drift; Figure 7.
  - **Corrections:** citation fixes (Free-MAD venue, Li et al. scope, Ferreira caveat, Yang safety finding, Chung & Romano wording) and the paper header and AI statement.

- [x] **Stage 13 (R12 seed replication, 2026-12-06/07, \$6.4316, 5,946 calls):** seeds 2 and 3 of the six core conditions (R01–R06) on the 45 Track A items, so each condition has 3 runs ([exp07_seeds](experiments/exp07_seeds/experiment.md), audit [review_07](reviews/review_07_seed_replication_audit.md)).
  - Preregistered in [preregistration §11](preregistration.md) and merged (PR #2) before any R12 call; execution addendum in §12.
  - All 12 cells complete (45/45 items); prompt hashes identical to seed 1; the \$17.00 hard stop was not reached.
  - Results: H1 falsified pooled and in every seed; H3 falsified under all six estimators (not significant); seed-to-seed variation as large as protocol differences.

## Final Audited Headline Summary
- **Confirmatory Verdicts:** **H1, H2, H3, and H5 are falsified** under the literal preregistered rules. Caveats (review_06): H2's falsifying clause rests on R08, which failed its manipulation check; H3 depends on the estimator (frozen 0.1084 vs 0.0640; the post-hoc Guo estimator reverses it); H5 is a low-power CI-overlap rule. **H4 was confounded and unsupported on Track A** (`80/80` `'Omitted in ablation'` ITT placeholders + `sg_90566da05b` Top-1 Brier artifact reversed by imputed multiclass Brier); **H6 was untestable** on minority survival (`0/1` vs `0/0`) and null on Track A.
- **Verified Process & Exploratory Signals:** Across completed ITT ratings (`44/61` items in `R04`, with `17/61` omitted as empty `[]` lists; `27/39` unanimous and `17/22` disagreeing items rated), blind ITT reliably separated real peer steelmans (`4.18/5`) from decoy strawmans (`1.58/5`, AUC `0.956 [0.911, 0.991]`, within-rater paired win `96.7%`, Wx $p=8.8\times 10^{-9}$; caveated by unlogged historical decoy texts); zero GFD-family agents suffered a net Round-0$\to$Final-Round Right$\to$Wrong flip across all 15 test runs (with 1 transient Round-1 reversal in `R08b` and 1 `R1→R2` reversion in `R04`; `0/45` unique items vs. `4/45` matched `Vanilla-MAD` [$p=0.125$, NS] and `8/45` `Adversarial-ZeroSum` [$p=0.0078$, 10/12 contrarian-role confounded]); and `R11` swap-controlled Track B wins over `Vanilla-MAD` (`14–0` overall). review_06 qualifies all three:
  - The ITT works equally for controls.
  - Zero R→W is mostly inertia (9/225 vs 19/225 answer changes).
  - R11 inputs were truncated, so GFD's Cruxes reached the judge in 0/16 items. The balanced R11b re-judging reproduced 14–0 (Holm $m=8$ $p=0.00085$).

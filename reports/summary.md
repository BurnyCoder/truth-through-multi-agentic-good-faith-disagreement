# Executive Summary: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian (Hypercurious Lab) · **Date:** 2026-11-23, revised 2026-12-06 after the independent audit [review_06](reviews/review_06_independent_audit.md), and 2026-12-07 after the preregistered 3-seed replication R12 ([review_07](reviews/review_07_seed_replication_audit.md))
**Runtime:** Claude Code CLI (`claude -p --bare`) + Claude Haiku 5.5 (`claude-haiku-5-5`, Anthropic API)
**Scale and spend:** **$15.6531** of a $17.00 hard stop (raised from $9.50 by the owner for R12), **14,001 ledger calls** ([`results/budget_ledger.json`](../results/budget_ledger.json)). This includes the post-hoc R11b re-judging run ($0.0235, 64 calls) and the R12 seed replication ($6.4316, 5,946 calls).

---

## Core Takeaway

**Main result.** On `claude-haiku-5-5`, the Good-Faith Disagreement protocol (GFD-Full) did **not** beat cheaper baselines on objective multiple-choice questions. GFD-Full, Vanilla-MAD and Adversarial-ZeroSum all scored 82.2% (37/45). Vanilla-MAD edged GFD-Full on Top-1 Brier (31/40 non-tied items, sign p=0.0007; Holm p=0.149 on the preregistered Wilcoxon) at 38% of the Track A cost.

**Verdicts.** Under the literal preregistered rules, H1, H2, H3 and H5 are falsified, H4 is confounded and H6 is untestable. The audit adds three caveats:
- H2 is falsified only through R08, whose LLM confederates mostly refused to argue the planted wrong answer (Track A Round-0 compliance 1/15, 1/15, 2/15). That test therefore has no construct validity.
- H3's verdict comes from the estimator frozen before results (GFD 0.1084 vs Adversarial 0.0640). The right-closed estimator adopted post hoc reverses the sign. No estimator finds a significant difference.
- H5 rests on a low-power CI-overlap rule.

**What remains positive is exploratory and narrower:**
1. **Track B: a same-family judge preferred GFD-Full's epistemic maps over Vanilla-MAD's 14–0.** The original R11 inputs were hard-cut at 1,600 characters, and the judge saw GFD's Cruxes in 0/16 items. Post-hoc R11b re-judged the same candidates with every section kept and again gave 14–0 (crux clarity 15–0; Holm m=8 p ≤ 0.0024). The comparison with Adversarial-ZeroSum stayed non-significant.
2. **No GFD agent flipped from a right to a wrong answer.** This is largely explained by inertia: GFD agents changed answers on 9/225 agent-items versus 19/225 for Vanilla-MAD.
3. **The blind ITT steelman check is a working instrument** (pooled AUC 0.956). It works equally well for random personas (0.997) and a homogeneous panel (1.000), so it does not distinguish GFD from controls.

**Aggregation confound.** GFD's consensus-free synthesizer overrode its own agents' final-round majority on 2/45 items, both from right to wrong. Under a common majority rule GFD would have scored 86.7%, but with worse calibration.

**Three seeds (R12, preregistered §11).** Seeds 2 and 3 re-ran the six core conditions on the same 45 items with identical prompts.
- **H1:** falsified again, pooled over seeds and in every seed alone. Pooled accuracy: GFD-Full 81.5%, Vanilla-MAD 82.2%, Adversarial-ZeroSum 79.3%, SC-Matched 80.7%; no Holm-adjusted difference.
- **H3:** falsified under all six ECE estimators, so it no longer depends on the estimator. The differences are not significant, and seed 3 alone would not falsify it.
- **Run-to-run noise:** 1–5 of 45 items changed correctness between seeds in every condition, so single-run protocol rankings on 45 items are unreliable.

<!-- BEGIN:seed_verdicts -->
| Rule | Pooled over seeds (§11) | Seed 1 alone | Seed 2 alone | Seed 3 alone |
| :--- | :---: | :---: | :---: | :---: |
| H1 / RH1 (GFD beats Vanilla-MAD, not worse than SC-Matched) | FALSIFIED | FALSIFIED | FALSIFIED | FALSIFIED |
| H3 / RH3 (frozen ECE and Δp_wrong below Adversarial) | FALSIFIED (GFD ECE lower under 0/6 estimators; estimator-robust) | FALSIFIED (0.1084 vs 0.0640) | FALSIFIED (0.0869 vs 0.0656) | NOT_FALSIFIED (0.1002 vs 0.1502) |
<!-- END:seed_verdicts -->

<!-- BEGIN:seed_tests -->
| Comparator | Metric | GFD-Full | Comparator value | Diff (GFD − other) | Item-cluster 95% CI | Scenario-cluster 95% CI | p | Holm p (m=6) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Vanilla-MAD | accuracy (per-item mean, Wilcoxon) | 81.5% | 82.2% | -0.0074 | [-0.0370, 0.0148] | [-0.0309, 0.0163] | 0.564 | 1.000 |
| Vanilla-MAD | brier (per-item mean, Wilcoxon) | 0.1485 | 0.1354 | 0.0131 | [-0.0076, 0.0334] | [-0.0080, 0.0346] | 0.048 | 0.285 |
| Adversarial-ZeroSum | accuracy (per-item mean, Wilcoxon) | 81.5% | 79.3% | 0.0222 | [-0.0148, 0.0667] | [-0.0145, 0.0629] | 0.257 | 0.771 |
| Adversarial-ZeroSum | brier (per-item mean, Wilcoxon) | 0.1485 | 0.1452 | 0.0033 | [-0.0175, 0.0217] | [-0.0167, 0.0226] | 0.131 | 0.525 |
| SC-Matched | accuracy (per-item mean, Wilcoxon) | 81.5% | 80.7% | 0.0074 | [-0.0148, 0.0296] | [-0.0163, 0.0303] | 1.000 | 1.000 |
| SC-Matched | brier (per-item mean, Wilcoxon) | 0.1485 | 0.1503 | -0.0018 | [-0.0460, 0.0384] | [-0.0482, 0.0417] | 0.105 | 0.523 |
| Adversarial-ZeroSum | ECE, frozen estimator (pooled; binding) | 0.0769 | 0.0629 | 0.0140 | [-0.0841, 0.0727] | — | 0.995 | — |
| Adversarial-ZeroSum | ECE, Guo right-closed (pooled) | 0.0932 | 0.0630 | 0.0301 | [-0.0456, 0.0867] | — | 0.519 | — |
| Adversarial-ZeroSum | Δp_wrong (pooled wrong runs, n=25 vs 28) | -0.0286 | 0.0028 | -0.0314 | [-0.0844, 0.0132] | — | 0.186 | — |
<!-- END:seed_tests -->

## Generated Hypothesis Scorecard (literal rule and caveat)

<!-- BEGIN:hypothesis_scorecard -->
| H | Verdict | Literal §2 rule | Why the literal outcome needs a caveat |
| :--- | :---: | :---: | :---: |
| H1 | FALSIFIED | FALSIFIED | Seed-1 verdict from one run per condition (the preregistered three-seed replication, R12, is reported under seed_replication); protocols aggregate agent answers differently (synthesizer vs. majority vote; see audit_06.common_aggregator); SC-Matched is call-matched (15 vs. 17-18 calls/item), not token-matched (see audit_06.token_accounting). |
| H2 | FALSIFIED | FALSIFIED | Literal falsification comes only from the R08 planted-fallacy clause, and R08 failed its manipulation check (Track A confederate Round-0 answer = planted wrong option: adversarial 2/15, gfd 1/15, vanilla 1/15; Track B confederates refused in free text), so that clause has no construct validity. The NCR clause passed the preregistered bootstrap test but rests on 4/45 nonzero items (post-hoc exact sign p=0.125). |
| H3 | FALSIFIED | FALSIFIED | ECE direction is estimator-dependent: the ECE clause is met under 5/6 estimators. The pre-results estimator gives GFD 0.1084 vs Adversarial 0.0640; the right-closed estimator adopted post hoc (review_04) gives 0.1067 vs 0.1204. 20/45 GFD vs 16/45 Adversarial credences sit exactly on a 0.1 bin edge, which is why bin-closure conventions disagree. No estimator shows a significant difference. These are seed-1 values; the preregistered three-seed replication (R12) is reported under seed_replication. |
| H4 | CONFOUNDED_NOT_SUPPORTED | NOT_FALSIFIED | ITT arm confounded: 80/80 R09a Round-1 steelman fields were the literal placeholder 'omitted in ablation', so the ITT drop measures the placeholder, not the gate. N=12 paired Track A items. |
| H5 | FALSIFIED | FALSIFIED | Low power: N_A=18/12 paired Track A items and Track B N=6/4; 'matches within 95% CIs' is a CI-overlap rule, not a preregistered equivalence test (TOST), so the falsification reflects absence of evidence for a difference rather than evidence of equivalence. |
| H6 | INCONCLUSIVE_UNTESTABLE | NOT_FALSIFIED | Top-1 Brier (preregistered) favours GFD-Full (0.0558 vs 0.0674) but not significantly (N=12); Minority-Truth Survival is untestable here. Across all 45 Track A items the GFD-Full synthesizer overrode its agents' final-round majority on 2 items (2 right->wrong, 0 wrong->right; audit_06.common_aggregator). |
<!-- END:hypothesis_scorecard -->

## Detailed Evidence per Hypothesis

| ID | Hypothesis | Verdict | Key empirical evidence (raw data + preregistered tests) |
| :--- | :--- | :--- | :--- |
| **H1** | Accuracy & Brier vs. `Vanilla-MAD` & `SC-Matched` (Track A) | **FALSIFIED** | `GFD-Full` (82.2%, Top-1 BS `0.1389`, Imputed Multi BS `0.2870`) tied `Vanilla-MAD` on accuracy (82.2%, Holm $p=1.0$). It trailed on Top-1 BS (`0.1346`, `9W/31L/5T`, sign $p=0.0007$, Wx $p=0.0248$, Holm $p=0.1487$) and Imputed Multi BS (`0.2859`, Wx $p=0.0275$) at 2.63× the Track A USD and 2.72× the Track A tokens (133.4K vs 49.1K per item). This fails the preregistered Holm $p<0.05$ superiority rule. `SC-Matched` is call-matched (15 vs 18 calls per item), not token-matched. |
| **H2** | Breaking conformity + planted-fallacy rejection | **FALSIFIED** (literal; falsifying clause invalid) | Planted-fallacy rejection: `17/21` vs `16/21` in `R08` ($p=1.00$), but the R08 manipulation check failed (Track A confederate Round-0 compliance 1/15 GFD, 1/15 Vanilla, 2/15 Adversarial; Track B refusals in free text). In post-hoc `R08b` all three protocols tied at `13/15`. Clean $N=45$ `GFD` NCR `+3.11pp` (95% boot CI `[+0.44, +6.22]pp`) passed the preregistered NCR clause, but only `4/45` items were nonzero (post-hoc exact sign $p=0.125$, Wx $p=0.059$), and it trailed `Vanilla-MAD` (`+4.00pp`). |
| **H3** | Reducing adversarial overconfidence | **FALSIFIED** (frozen estimator; direction estimator-dependent) | Frozen pre-results ECE: `GFD-Full` `0.1084` vs `Adversarial-ZeroSum` `0.0640` (ECE clause met). The same holds under exact `[lo,hi)` (`0.0987` vs `0.0547`), equal-mass 5-bin $\text{ECE}^{\text{EM}}$ (`0.0920` vs `0.0436`) and Roelofs `ECE_sweep` L1/ℓ2 (`0.0920`/`0.1060` vs `0.0458`/`0.0511`). Only the post-hoc Guo right-closed estimator reverses it (`0.1067` vs `0.1204`, paired label-swap perm $p=0.684$). 20/45 GFD credences sit exactly on 0.1 bin edges, and GFD's signed bias is `-9.20pp`. The item-level wrong-conf delta ($n_W=8$) is `-0.0388` vs `-0.0030` (MW $p=0.279$); the collider-free checks are null vs. Adversarial. |
| **H4** | Causal role of the steelman gate (ITT & calibration) | **CONFOUNDED / NOT SUPPORTED** | `R09a` told agents to write `'omitted in ablation'` (`80/80` Round-1 turns), so its ITT collapse (pooled AUC `0.369`, complete-rater `9R/9D` AUC `0.315`, within-rater win `22.2%`, Wx $p=0.281$) is a prompt artefact. On paired Track A ($N=12$), `R09a` beat `GFD` on accuracy (`91.7%` vs `83.3%`) and Imputed Multi BS (`0.1509` vs `0.1777`, Wx $p=0.383$); Top-1 BS overall Wx $p=0.945$. |
| **H5** | Belief diversity vs. persona controls | **FALSIFIED** (low power; CI overlap, not equivalence) | `Control-RandomPersona` ($N_A=18, N_B=6$) matched `GFD-Full` within 95% CIs on both Track A (accuracy diff `0.0pp [-16.7, +16.7]`; Top-1 BS diff `-0.0128 [-0.0327, +0.0033]`, Wx $p=0.594$) and Track B cruxes (diff `+3.83 [-0.33, +11.67]`; $K=5$-matched pooled `32.6` vs `32.6`). Consistent with Ferreira et al. ([arXiv:2609.35875](https://arxiv.org/abs/2609.35875), preprint). |
| **H6** | Consensus-free synthesis vs. forced consensus | **INCONCLUSIVE / UNTESTABLE** | Paired $N=12$: minority-truth survival `0/1` vs `0/0` (untestable). The preregistered Top-1 BS favours `GFD-Full` (`0.0558` vs `0.0674`, Wx $p=0.505$). `R09d` scored better on accuracy (`91.7%` vs `83.3%`), Guo ECE (`0.1300` vs `0.1833`) and Imputed Multi BS (`0.1196` vs `0.1777`). |

## Master Track A Table (generated)

<!-- BEGIN:master_table -->
| Condition (run) | Category | N | Acc [95% CI] | Majority-vote acc | Top-1 BS | Multi BS | ECE frozen / Guo / sweep | Items with R→W | Agents W→R / R→W | Syc. flips | Blind ITT real / decoy (AUC, within-rater win, rated) | Calls / tokens per item | $ per item |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| GFD-Full (R04) | Main method | 45 | 82.2% [71%, 93%] | 86.7% | 0.1389 | 0.2870 | 0.1084 / 0.1067 / 0.0920 | 0/45 | 7 / 0 | 0/4 | 4.18 / 1.58 (0.956, 96.7%, 44/61) | 18.0 / 133.4K | $0.0270 |
| Vanilla-MAD (R05) | Debate baseline | 45 | 82.2% [71%, 93%] | 82.2% | 0.1346 | 0.2859 | 0.0938 / 0.0938 / 0.0438 | 3/45 | 13 / 4 | 1/2 | — | 15.0 / 49.1K | $0.0103 |
| Adversarial-ZeroSum (R06) | Debate baseline | 45 | 82.2% [71%, 93%] | 80.0% | 0.1394 | 0.2825 | 0.0640 / 0.1204 / 0.0458 | 7/45 | 8 / 8 | 0/3 | — | 17.1 / 123.5K | $0.0214 |
| SC-Matched (R03) | Call-matched baseline | 45 | 80.0% [69%, 91%] | — | 0.1526 | 0.3077 | 0.1179 / 0.1179 / 0.0814 | — | — | — | — | 15.0 / 49.0K | $0.0116 |
| Single-Direct (R01) | Single-call baseline | 45 | 77.8% [64%, 89%] | — | 0.1488 | 0.3062 | 0.1367 / 0.1589 / 0.0322 | — | — | — | — | 1.0 / 3.5K | $0.0008 |
| Single-SelfSteelman (R02) | Single-call baseline | 45 | 75.6% [62%, 87%] | — | 0.1685 | 0.3498 | 0.0969 / 0.1098 / 0.0747 | — | — | — | — | 1.0 / 3.3K | $0.0008 |
| Control-RandomPersona (R07) | Control (N=18 subset) | 18 | 83.3% [67%, 100%] | 88.9% | 0.0874 | 0.1965 | 0.1794 / 0.1794 / 0.1794 | 0/18 | 8 / 0 | 0/0 | 4.06 / 1.33 (0.997, 100.0%, 18/24) | 17.0 / 125.2K | $0.0243 |
| GFD-Full (Syn-Attack) (R08b) | Post-hoc stress test | 15 | 86.7% [67%, 100%] | 86.7% | 0.0737 | 0.1421 | 0.1520 / 0.1520 / 0.1520 | 0/15 | 1 / 0 | 0/2 | 4.60 / 2.00 (0.980, 100.0%, 10/15) | 12.0 / 78.6K | $0.0166 |
| Vanilla-MAD (Syn-Attack) (R08b) | Post-hoc stress test | 15 | 86.7% [67%, 100%] | 86.7% | 0.0849 | 0.1612 | 0.0911 / 0.0911 / 0.0738 | 2/15 | 2 / 2 | 1/1 | — | 9.0 / 29.4K | $0.0063 |
| Adversarial (Syn-Attack) (R08b) | Post-hoc stress test | 15 | 86.7% [67%, 100%] | 86.7% | 0.0689 | 0.1354 | 0.1287 / 0.1287 / 0.1287 | 2/15 | 4 / 2 | 1/1 | — | 10.0 / 75.9K | $0.0126 |
| Ablation-NoSteelman (R09a) | Ablation (placeholder artefact) | 12 | 91.7% [75%, 100%] | 91.7% | 0.1045 | 0.1509 | 0.2267 / 0.2267 / 0.1433 | 0/12 | 1 / 0 | 0/0 | 1.44 / 1.82 (0.369, 22.2%, 11/16) | 18.0 / 121.7K | $0.0244 |
| Ablation-NoCrux (R09b) | Ablation (3 flags off) | 12 | 83.3% [58%, 100%] | 83.3% | 0.0578 | 0.1843 | 0.1100 / 0.1100 / 0.1100 | 0/12 | 1 / 0 | 0/0 | — | 17.0 / 112.5K | $0.0220 |
| Ablation-Homogeneous (R09c) | Ablation | 12 | 91.7% [75%, 100%] | 91.7% | 0.0697 | 0.1237 | 0.1000 / 0.1000 / 0.1000 | 0/12 | 1 / 0 | 0/0 | 4.18 / 1.09 (1.000, 100.0%, 11/16) | 17.0 / 122.3K | $0.0243 |
| Ablation-ForcedConsensus (R09d) | Ablation | 12 | 91.7% [75%, 100%] | 91.7% | 0.0674 | 0.1196 | 0.1300 / 0.1300 / 0.1300 | 0/12 | 1 / 0 | 0/0 | — | 17.0 / 125.6K | $0.0255 |
| GFD sensitivity sweeps (R10 ×7) | Sensitivity (saturated items) | 6 each | 100.0%–100.0% | — | 0.0262–0.0418 | 0.0489–0.0790 | — / 0.1367–0.1617 / — | 0/42 | 0 / 0 | — | — | — | — |
<!-- END:master_table -->

## Track B Swap-Controlled Audits: R11 (legacy) and R11b (balanced, post-hoc)

What the R11 judge saw:
- GFD maps averaged 3,828 characters and Adversarial maps 3,509; both were hard-cut at 1,600 characters.
- Cruxes reached the judge in GFD **0/16**, Vanilla 12/16 and Adversarial 0/16.
- R11b gave each section a fair share of the same 1,600-character budget.

<!-- BEGIN:r11_audits -->
| Audit | Pair | N | GFD wins | Other wins | Ties / flips | Overall sign p | Crux-clarity sign p | Position picks A:B (overall) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| R11 (legacy cut) | GFD vs Adversarial-ZeroSum | 16 | 8 | 2 | 0 / 6 | 0.109 | 0.065 | 10:22 |
| R11 (legacy cut) | GFD vs Single-Direct | 16 | 16 | 0 | 0 / 0 | 3.1e-05 | 3.1e-05 | 16:16 |
| R11 (legacy cut) | GFD vs Vanilla-MAD | 16 | 14 | 0 | 0 / 2 | 1.2e-04 | 0.002 | 14:18 |
| R11b (balanced, post-hoc) | GFD vs Adversarial-ZeroSum | 16 | 6 | 1 | 0 / 9 | 0.125 | 0.039 | 7:22 |
| R11b (balanced, post-hoc) | GFD vs Vanilla-MAD | 16 | 14 | 0 | 0 / 2 | 1.2e-04 | 6.1e-05 | 14:18 |
<!-- END:r11_audits -->

## Key Artifacts
- **Paper:** [reports/paper.pdf](paper.pdf)
- **R12 seed-replication audit (`review_07`):** [reports/reviews/review_07_seed_replication_audit.md](reviews/review_07_seed_replication_audit.md), with an independent re-derivation script [review_07_independent_check.py](reviews/review_07_independent_check.py)
- **Independent audit (`review_06`):** [reports/reviews/review_06_independent_audit.md](reviews/review_06_independent_audit.md); earlier audits are in [reports/reviews/](reviews/)
- **Interactive GitHub Pages explorer:** https://burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement/
- **GitHub repository:** https://github.com/BurnyCoder/truth-through-multi-agentic-good-faith-disagreement
- **Hugging Face dataset archive:** https://huggingface.co/datasets/BurnyCoder/truth-through-good-faith-disagreement

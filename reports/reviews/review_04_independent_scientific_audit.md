# Independent Scientific, Statistical, Code & Citation Audit (`review_04`)

**Auditor:** Independent End-to-End Scientific Audit (conducted cleanly from scratch without reading `review_01_midterm.md`, `review_02_final_neurips.md`, or `review_03_independent_audit.md`)  
**Author / Project:** Libor "Burny" Burian — *Truth Through Good-Faith Disagreement (TGFD)*  
**Date:** 2026-11-23  
**API Spend During Audit:** **\$0.0000 USD** (strictly offline forensic verification of code, immutable JSONL transcripts, ledger events, figures, prose, and external literature)

---

## 1. Executive Summary & Overall Scientific Validity Verdict

This audit independently inspected every module in `src/tgfd/` and `tests/`, every immutable raw log (`results/runs/*/{items.jsonl,turns.jsonl,manifest.json}`, `results/budget_events.jsonl`, `results/budget_ledger.json`, `data/splits/*.jsonl`), all generated artifacts (`results/summary_metrics.json`, `docs/data/bundle.json`, `reports/figures/fig1`–`fig6.png`), all reports (`reports/paper.typ`, `README.md`, `reports/summary.md`, `reports/preregistration.md`, `reports/literature-review.md`, `reports/state-of-the-art-review.md`, `reports/plan.md`, `reports/planned-runs.md`, `reports/progress.md`, `docs/architecture.md`, `docs/index.html`, `docs/app.js`, and all 14 files in `reports/experiments/`), and web-verified every cited paper, statistical method, benchmark definition, and API pricing figure.

**Core Verdict:** The **direction of the main confirmatory verdicts holds** — on `claude-haiku-5-5`, all testable preregistered confirmatory hypotheses (`H1`, `H2`, `H3`, `H5`) are **FALSIFIED**, `H4` is **CONFOUNDED / NOT SUPPORTED**, and `H6` is **INCONCLUSIVE / UNTESTABLE**. However, the independent audit uncovered **6 classes of substantial technical, statistical, accounting, visual, factual, and bibliographic defects** that materially distorted secondary numbers, calibration comparisons, compute accounting, and interpretation across the codebase and reports. All code, figure, test, and document fixes have been applied and verified offline (`19/19` unit tests passing, `$0.00` extra API spend, raw immutable experimental logs untouched).

### Audited Preregistered Hypothesis Scorecard (`reports/preregistration.md` §2)

| ID | Preregistered Hypothesis | Audited Verdict | Core Statistical & Forensic Ground Truth (Exact Post-Fix Metrics) |
| :--- | :--- | :--- | :--- |
| **H1** | Track A Accuracy & Brier vs. `Vanilla-MAD` & `SC-Matched` | **FALSIFIED** | Core $N=45$: `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` tied identically at **82.2%** (`37/45`, exact McNemar $p=1.00$). `Vanilla-MAD` beat `GFD-Full` on Top-1 Brier (`0.1346` vs. `0.1389`, Wilcoxon $p=0.0248$, Holm $p=0.1487$; item W/L/T `9/31/5` favoring `Vanilla-MAD`, exact sign $p=0.0007$) and Multiclass Brier (`0.2859` vs. `0.2870`, Wx $p=0.0275$) at 38% dollar cost and 35% cache-inclusive tokens (`46.3K` vs. `132.0K`/item). |
| **H2** | Breaking Conformity (`NCR > 0`) & Planted-Fallacy Rejection | **FALSIFIED** *(Confirmatory)* | Confirmatory `R08` failed its manipulation check on **both** Track A (`1/15` R0 compliance in GFD/Vanilla, `2/15` Adv) **and** Track B (**`0/18 = 0%`** across all 3 protocols; rejection `17/21` vs. `16/21`, McNemar/Holm $p=1.00$). Post-hoc 100%-compliance `R08b` ($N=15$) tied identically `13/15` (`86.7%`, $p=1.00$). Clean `R04` NCR (`+3.11pp`, 95% boot CI `[+0.44, +6.22]pp`) had only **`4/45` nonzero items** (`4 pos, 0 neg`; exact two-sided sign test $p=0.1250$, Wilcoxon $p=0.0588$) and trailed `Vanilla-MAD` (`+4.00pp`). |
| **H3** | Lower ECE & Wrong-Answer Confidence Inflation vs. `Adversarial` | **FALSIFIED** | Under canonical **Guo et al. (ICML 2017)** exact Decimal right-closed `(lo, hi]` ECE, `GFD-Full` (`0.1067`) vs. `Adversarial-ZeroSum` (`0.1204`) gives $\Delta = -0.0138$ (95% CI `[-0.1098, +0.0576]`, exact paired Monte Carlo permutation $p = 0.6837$, pure noise). Under exact `[lo, hi)` (`0.0987` vs. `0.0547`, perm $p = 0.1434$) and order-invariant 5-bin adaptive ECE (`0.0920` vs. `0.0436`; Roelofs et al., AISTATS 2022), the sign reverses due to `GFD-Full`'s `-9.20pp` underconfidence (vs. `-3.42pp`). Item wrong-conf delta: `-0.0388` vs. `-0.0030` (MW $p = 0.2786$). |
| **H4** | Causal Role of Steelman Gate (ITT & Track A Calibration) | **CONFOUNDED / NOT SUPPORTED** | `R09a` explicitly instructed agents to write `'omitted in ablation'` (`80/80` Round-1 turns), turning ITT collapse (`4.17 -> 1.44`, pooled AUC `0.369`, strictly paired `9R/9D` AUC `0.315`) into a prompt-placeholder artifact. On paired Track A ($N=12$), `R09a` beat `GFD-Full` on Acc (`91.7%` vs. `83.3%`) and Multiclass Brier (`0.1509` vs. `0.1777`, Wx $p=0.3828$); Top-1 Brier item wins/losses/ties were **`5/3/4`** (Wx $p=0.9453$), and `sg_90566da05b` ($C=10, p=0.15$) caused the entire Top-1 reversal. |
| **H5** | Epistemic Belief Diversity vs. `RandomPersona` & `Homogeneous` | **FALSIFIED** | `Control-RandomPersona` (`R07`, $N_A=18, N_B=6$) matched `GFD-Full` within 95% CIs on Track A (Acc `83.3%` vs. `83.3%`; Top-1 BS `0.0874` vs. `0.0746`, Wx $p=0.5936$; Multi BS `0.1965` vs. `0.2219`; Guo ECE `0.1794` vs. `0.1706`, perm $p=0.8369$) and Track B ($K=5$-matched pooled cruxes `32.6 vs. 32.6`; apples-to-apples synthesizer-only cruxes `3.67 vs. 4.00`). Matches Ferreira et al. ([arXiv:2609.35875](https://arxiv.org/abs/2609.35875)). |
| **H6** | Consensus-Free Synthesis vs. `ForcedConsensus` (`R09d`) | **INCONCLUSIVE / UNTESTABLE** | Strictly paired $N=12$: minority-truth survival was `0/1` (`GFD`) vs. `0/0` (`R09d`, undefined). `R09d` outperformed `GFD-Full` on Acc (`91.7%` vs. `83.3%`), Guo ECE (`0.1300` vs. `0.1833`, perm $p=0.3527$), and Multiclass Brier (`0.1196` vs. `0.1777`, Wx $p=0.8809$). |

---

## 1.5 Full Raw-Data & Split Verification Matrix (All 30 Ledger Runs + Frozen Splits)

### Frozen Splits Verification (`data/splits/manifest.json`)
- `track_a_dev.jsonl` ($n=30$, strictly excluded from all Test metrics): canonical LF SHA-256 `f997e5cbcdf9bd05e7b2e0961a2fec071d87627e3d09bb4043cd474fe04387ae` — **VERIFIED (0 overlap with Test)**.
- `track_a_test.jsonl` ($N=45$: 15 `supergpqa_hard` [11×10, 2×9, 1×8, 1×6 options], 15 `musr_reasoning`, 15 `bbh_fallacies_causal`): canonical LF SHA-256 `d78233af262012ad94e31e120206cdf0bbfcdffe3a872da363eb1f8b01fa3f3f` — **VERIFIED**.
- `track_b_test.jsonl` ($N=24$, stratified core $N_B=16$): canonical LF SHA-256 `4d9c4a967feba2f3579160c33c02cd1855764764866984998034c0f510829337` — **VERIFIED**.

### Complete 30-Run Ledger & Cache-Inclusive Token Matrix (`results/budget_events.jsonl`)

| Run ID | Track A / B / Items | Billed Calls | Billed USD | Uncached In | Cache Read | Cache Create | Output | Total Tokens (Incl. Cache) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R00_pilot_gfd` | 15A / 0B | 270 | \$0.3463 | 1,104 | 391,498 | 879,237 | 464,753 | 1,736,592 |
| `R00_pilot_single` | 15A / 0B | 15 | \$0.0084 | 74 | 19,163 | 11,646 | 13,546 | 44,429 |
| `R00_screen` | Dev screen | 30 | \$0.0239 | 126 | 27,858 | 31,190 | 39,507 | 98,681 |
| `R00_smoke` | Smoke test | 1 | \$0.0002 | 4 | 0 | 774 | 283 | 1,061 |
| `R01_single_direct` | 45A / 16B | 61 | \$0.0462 | 264 | 60,065 | 56,130 | 77,097 | 193,556 |
| `R02_single_self_steelman` | 45A / 16B | 61 | \$0.0440 | 252 | 55,462 | 47,381 | 74,908 | 178,003 |
| `R03_sc_matched` | 45A / 0B | 675 | \$0.5217 | 2,876 | 658,045 | 685,488 | 858,287 | 2,204,696 |
| `R04_gfd_full` | 45A / 16B | 1,106 | \$1.6073 | 4,520 | 1,674,092 | 4,259,531 | 2,115,240 | 8,053,383 |
| `R05_vanilla_mad` | 45A / 16B | 931 | \$0.5839 | 3,796 | 878,603 | 1,056,203 | 885,440 | 2,824,042 |
| `R06_adversarial_zerosum` | 45A / 16B | 1,024 | \$1.2377 | 4,794 | 2,533,996 | 2,709,476 | 1,746,413 | 6,994,679 |
| `R07_control_random_persona` | 18A / 6B | 408 | \$0.5589 | 1,664 | 735,361 | 1,409,558 | 750,419 | 2,897,002 |
| `R08_fallacy_adversarial` | 15A / 6B | 337 | \$0.3881 | 1,532 | 738,270 | 901,644 | 535,769 | 2,177,215 |
| `R08_fallacy_gfd` | 15A / 6B | 375 | \$0.5407 | 1,530 | 603,085 | 1,420,472 | 713,857 | 2,738,944 |
| `R08_fallacy_vanilla` | 15A / 6B | 336 | \$0.2177 | 1,388 | 315,129 | 408,652 | 326,639 | 1,051,808 |
| `R08b_synfallacy_adversarial` | 15A / 0B | 150 | \$0.1896 | 746 | 487,703 | 374,619 | 275,545 | 1,138,613 |
| `R08b_synfallacy_gfd` | 15A / 0B | 180 | \$0.2487 | 742 | 260,942 | 567,767 | 350,151 | 1,179,602 |
| `R08b_synfallacy_vanilla` | 15A / 0B | 135 | \$0.0946 | 552 | 121,390 | 177,163 | 142,330 | 441,435 |
| `R09a_ablation_no_steelman` | 12A / 4B | 286 | \$0.3648 | 1,182 | 437,378 | 927,710 | 488,614 | 1,854,884 |
| `R09b_ablation_no_crux` | 12A / 4B | 270 | \$0.3382 | 1,100 | 403,734 | 889,990 | 445,591 | 1,740,415 |
| `R09c_ablation_homogeneous` | 12A / 4B | 272 | \$0.3734 | 1,100 | 463,221 | 933,441 | 503,997 | 1,901,759 |
| `R09d_ablation_forced_consensus` | 12A / 4B | 270 | \$0.3961 | 1,106 | 351,329 | 1,093,391 | 511,683 | 1,957,509 |
| `R10_effort_medium` | 6A / 0B | 102 | \$0.1756 | 410 | 150,669 | 419,166 | 243,389 | 813,634 |
| `R10_panel_k3` | 6A / 0B | 66 | \$0.0871 | 264 | 92,832 | 191,502 | 124,450 | 409,048 |
| `R10_panel_k7` | 6A / 0B | 138 | \$0.2171 | 552 | 195,421 | 641,647 | 269,843 | 1,107,463 |
| `R10_persona_swap` | 6A / 0B | 102 | \$0.1494 | 412 | 136,152 | 395,211 | 197,144 | 728,919 |
| `R10_rounds_r1` | 6A / 0B | 72 | \$0.0869 | 292 | 82,581 | 193,394 | 123,772 | 400,039 |
| `R10_seed_1` | 6A / 0B | 102 | \$0.1450 | 416 | 157,524 | 383,199 | 190,894 | 732,033 |
| `R10_seed_2` | 6A / 0B | 102 | \$0.1509 | 418 | 173,435 | 381,694 | 202,802 | 758,349 |
| `R11_track_b_swap_audit` | 16B ×3×2 | 96 | \$0.0336 | 384 | 84,694 | 104,081 | 39,397 | 228,556 |
| `custom_ask` | CLI demo | 18 | \$0.0219 | 72 | 13,205 | 68,421 | 26,476 | 108,174 |
| **TOTAL (30 Run IDs)** | **26 exp + R11 + R00 + ask** | **7,991** | **\$9.1980** | **33,672** | **12,302,837** | **21,619,778** | **12,738,236** | **46,694,523** |

---

## 2. Finding 1 (Critical Code & Statistical Defects): IEEE-754 ECE Bug, Binning Reversal on H3 & Bootstrap/Permutation Misattribution

### 2.1 IEEE-754 `np.linspace` Bin-Boundary Bug in `compute_ece`
In the pre-audit code (`src/tgfd/eval/metrics.py` and `src/tgfd/eval/stats.py`), 10-bin ECE constructed bin edges via `np.linspace(0.0, 1.0, 11)` with half-open comparisons `(p >= lo) & (p < hi)` (except the final bin `<= 1.0`). In IEEE-754 binary64 arithmetic:
- `np.linspace(0, 1, 11)[3] == 0.30000000000000004 > 0.30`
- `np.linspace(0, 1, 11)[6] == 0.6000000000000001 > 0.60`
- `np.linspace(0, 1, 11)[7] == 0.7000000000000001 > 0.70`

Because LLM-reported confidences cluster heavily on multiples of `0.05`/`0.10`, exact `0.30`, `0.60`, and `0.70` predictions silently fell into the **lower** bin (`(0.2, 0.3]`, `(0.5, 0.6]`, `(0.6, 0.7]`), whereas exact `0.20`, `0.40`, `0.50`, `0.80`, and `0.90` fell into the **upper** bin (`[0.2, 0.3)`, `[0.4, 0.5)`, etc.) — creating an unprincipled hybrid binning scheme that corresponds to **neither** standard convention in the calibration literature!

| Run | $N_A$ | Buggy `np.linspace` ECE *(Retired)* | **Canonical Guo (2017) `(lo, hi]`** | Exact `[lo, hi)` Left-Closed | Order-Invariant Adapt-5 ECE *(Roelofs 2022)* | Signed Bias `mean(p) - acc` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `R00_pilot_single` | 15 | `0.1453` | **`0.1187`** | `0.1453` | `0.1453` | `+1.47 pp` |
| `R00_pilot_gfd` | 15 | `0.0673` | **`0.1607`** | `0.1340` | `0.0740` | `-5.40 pp` |
| `R01_single_direct` | 45 | `0.1367` | **`0.1589`** | `0.1020` | `0.1171` | `-1.67 pp` |
| `R02_single_self_steelman` | 45 | `0.0969` | **`0.1098`** | `0.1258` | `0.0764` | `+2.49 pp` |
| `R03_sc_matched` | 45 | `0.1179` | **`0.1179`** | `0.1179` | `0.1131` | `+7.13 pp` |
| **`R04_gfd_full`** | 45 | `0.1084` | **`0.1067`** | `0.0987` | `0.0920` | **`-9.20 pp`** |
| `R05_vanilla_mad` | 45 | `0.0938` | **`0.0938`** | `0.0582` | `0.1083` | `-3.85 pp` |
| `R06_adversarial_zerosum` | 45 | `0.0640` | **`0.1204`** | `0.0547` | `0.0436` | `-3.42 pp` |
| `R07_control_random_persona` | 18 | `0.1794` | **`0.1794`** | `0.1439` | `0.1794` | `-2.94 pp` |
| `R09a_ablation_no_steelman` | 12 | `0.2267` | **`0.2267`** | `0.2267` | `0.1433` | `-14.33 pp` |
| `R09b_ablation_no_crux` | 12 | `0.1100` | **`0.1100`** | `0.1100` | `0.1100` | `-6.00 pp` |
| `R09c_ablation_homogeneous` | 12 | `0.1000` | **`0.1000`** | `0.1000` | `0.1000` | `-10.00 pp` |
| `R09d_ablation_forced_consensus` | 12 | `0.1300` | **`0.1300`** | `0.0967` | `0.0967` | `-9.67 pp` |

**Impact on H3 & Dev Pilot `R00`:**
1. **`R00` Pilot:** The previously touted *"53.7% ECE reduction (`0.1453 -> 0.0673`)"* in `exp00_pilot/experiment.md:19` was 100% an IEEE-754 artifact! Under canonical Guo et al. (ICML 2017, [arXiv:1706.04599](https://arxiv.org/abs/1706.04599)) right-closed bins (`[0, 0.1], (0.1, 0.2], ..., (0.9, 1.0]`), `R00_pilot_gfd` actually had *higher* ECE (`0.1607`) than `R00_pilot_single` (`0.1187`).
2. **Core $N=45$ H3 (`GFD-Full` vs. `Adversarial-ZeroSum`):** Under Guo (2017) right-closed bins, `Adversarial-ZeroSum` jumps from `0.0640` to **`0.1204`** while `GFD-Full` is **`0.1067`** ($\Delta = -0.0138$, 95% paired bootstrap CI `[-0.1098, +0.0576]`, exact paired sign-flip permutation $p = 0.6837$, NS). Under exact `[lo, hi)` (`0.0987` vs. `0.0547`, perm $p = 0.1434$) and order-invariant 5-bin adaptive ECE (`0.0920` vs. `0.0436`; [Roelofs et al., AISTATS 2022, arXiv:2012.08668](https://arxiv.org/abs/2012.08668)), `Adversarial-ZeroSum` is substantially lower. Because the pre-audit `_evaluate_hypotheses` only checked point-estimate `ece_a < ece_b` without checking statistical significance (`p < 0.05`), fixing the ECE bug without adding a significance guard would have spuriously flipped H3 from `FALSIFIED` to `SUPPORTED` on a $p = 0.6837$ noise difference! **Fix applied:** `compute_ece` now uses exact `Decimal` bin boundaries with canonical Guo (2017) `right_closed` default alongside `left_closed`, tie-invariant equal-mass `compute_adaptive_ece` (verified order-invariant across forward/reversed inputs), and `signed_overconfidence`; `_evaluate_hypotheses` now requires statistically significant ECE reduction (`ece_perm.p_perm < 0.05`) for H3.

### 2.2 Misattributed Bootstrap $p$-Values & Cohen's $d$ vs. $d_z$
1. **Phipson & Smyth (2010) Misattribution (`src/tgfd/eval/stats.py`):** Previously, `paired_bootstrap_diff` and `paired_ece_bootstrap` cited [Phipson & Smyth (2010, *Statistical Applications in Genetics and Molecular Biology*, DOI: 10.2202/1544-6115.1585)](https://doi.org/10.2202/1544-6115.1585) while computing `(1 + count) / (1 + B)` on an **uncentered percentile bootstrap** (resampling observed pairs directly without imposing $H_0$). Phipson & Smyth (2010)'s formula `(b + 1) / (m + 1)` applies strictly to **Monte Carlo permutation tests under the exchangeability null $H_0$**, whereas hypothesis testing via bootstrap requires shifting/imposing $H_0$ (Hall & Wilson, 1991, *Biometrics* 47(2):757–762, [DOI: 10.2307/2532163](https://doi.org/10.2307/2532163)). **Fix applied:** Added true Monte Carlo paired sign-flip permutation testing (`paired_ece_permutation_test`, swapping `(y_a, p_a)` and `(y_b, p_b)` independently per item with probability 0.5 under $H_0$, using exact integer-scaled bin assignments matching `Decimal` boundaries) and removed the invalid Phipson & Smyth attribution from percentile bootstrap CIs.
2. **Paired Effect Size Naming (`cohens_dz`):** `paired_wilcoxon_test` computed `mean(diff) / std(diff, ddof=1)` and labeled it `cohens_d`. Per [Lakens (2013, *Frontiers in Psychology*, DOI: 10.3389/fpsyg.2013.00863)](https://doi.org/10.3389/fpsyg.2013.00863), dividing mean paired difference by the SD of differences is **Cohen's $d_z$**, not pooled-SD Cohen's $d$. **Fix applied:** Added `cohens_dz` (retaining `cohens_d` as a backwards-compatible alias) plus item-level win/loss/tie counts (`a_lower_count`, `b_lower_count`, `tied_count`) and exact two-sided sign-test `sign_p`.
3. **Sparse-Data Bootstrap Anticonservatism on NCR (`H2`):** On `R04_gfd_full` ($N=45$), `item_ncrs` has only **`4/45` nonzero items** (`4 positive, 0 negative`). Percentile bootstrap CIs (`[+0.44, +6.22]pp`) are well-known to be anticonservative when nonzero observations are extremely sparse ([Hesterberg, 2015, *The American Statistician* 69(4):371–386, arXiv:1411.5279](https://arxiv.org/abs/1411.5279)). Exact nonparametric paired tests yield **exact two-sided sign test $p = 0.1250$** and **Wilcoxon $p = 0.0588$** — neither significant at $\alpha = 0.05$! **Fix applied:** Added `item_ncr_significance` to `stats.py` and reported both exact sign and Wilcoxon $p$-values alongside bootstrap CIs.

---

## 3. Finding 2 (Critical Accounting & Telemetry Defects): 33.92M Omitted Cache Tokens & `R06` Crash-Resume Miscount

### 3.1 33.92 Million Omitted Prompt-Cache Input Tokens (72.6% of Total Token Volume)
Auditing `results/budget_events.jsonl` (7,991 billed API events) against `results/budget_ledger.json` revealed that `budget.py` previously summed only `usage["input_tokens"]` (non-cached tokens = `33,672`) and ignored `usage["cache_read_input_tokens"]` (`12,302,837`) and `usage["cache_creation_input_tokens"]` (`21,619,778`):

| Accounting Component (`results/budget_events.jsonl`, 7,991 calls) | Uncached Only *(Old Ledger)* | Full Cache-Inclusive *(Audited True Volume)* |
| :--- | :---: | :---: |
| Non-cached Input Tokens | `33,672` | `33,672` |
| Prompt Cache Read Tokens | *(omitted)* | `12,302,837` |
| Prompt Cache Creation Tokens | *(omitted)* | `21,619,778` |
| **Total Input Tokens (Incl. Cache)** | `33,672` *(99.9% missing!)* | **`33,956,287`** |
| Output Tokens | `12,738,236` | `12,738,236` |
| **Grand Total Tokens** | `12,771,908` *(72.6% missing!)* | **`46,694,523`** |
| Total Billed USD (7,973 exp + 18 `custom_ask`) | `\$9.1980` (`\$9.1761` + `\$0.0219`) | **`\$9.1980`** *(dollar spend was exact)* |

Per-run cache-inclusive token scale (`R01`–`R06`): `R04_gfd_full` consumed **`8,053,383` total tokens (`132,022.7/item`)** — NOT the `34,750/item` implied by uncached tokens; `R06_adversarial_zerosum`: `6,994,679` (`114,666.9/item`); `R05_vanilla_mad`: `2,824,042` (`46,295.8/item`); `R03_sc_matched`: `2,204,696` (`48,993.2/item`); `R01_single_direct`: `193,556` (`3,173.0/item`); `R02_single_self_steelman`: `178,003` (`2,918.1/item`). **Fix applied:** `export_web.py`, `budget.py`, `engine.py`, and `dashboard/server.py` now track and aggregate `cache_read_tokens`, `cache_creation_tokens`, `total_input_tokens_incl_cache`, and `total_tokens_incl_cache` accurately.

### 3.2 `R06` Crash-Resume Retry Miscount (`48` Extra Calls Across 7 Items, Not `13` on 1 Item) & Batch 2 Sum
1. Prior reports (`paper.typ:74`, `experiments.md:38`, `exp02_batch2/experiment.md:5`) claimed the Batch 2 Windows pipe stall caused `"13 retry calls on 1 interrupted R06 item"` costing `\$0.0915`. Forensic reconciliation of `budget_events.jsonl` (`1,024` calls for `R06`), `R06_adversarial_zerosum/turns.jsonl` (`1,011` turns), and `R06_adversarial_zerosum/items.jsonl` (`976` calls across 61 completed items) proves the extra spend (`\$0.0915`) spanned **`48` extra calls across 7 items** (`sg_90566da05b:+14`, `sg_3736d8e82e:+14`, `sg_3292474880:+7`, `sg_0625c85f9c:+6`, `musr_mm_0217:+5`, `bbh_cj_0007:+1`, `bbh_ff_0116:+1`: `35` orphan turns in `turns.jsonl` plus `13` unlogged calls before turn-append).
2. Exact Batch 2 spend sum (`R05 \$0.583911 + R06 \$1.237711 + R07 \$0.558924`) = **`\$2.380546` (`\$2.3805`)**, NOT `\$2.3806` (rounding error in `exp02_batch2/experiment.md:5`).

---

## 4. Finding 3 (Factual & Numerical Errors Across Reports — All Verified Against Raw Logs)

| Location(s) | Erroneous Claim Found | Exact Verified Ground Truth (Raw Logs) |
| :--- | :--- | :--- |
| `paper.typ:164`, `README.md:115` | `R09a` correct Multiclass Brier on `sg_90566da05b` ($C=10, p=0.15$) = `0.731` | **`0.8028`**: $(0.15 - 1)^2 + 9 \cdot (0.85/9)^2 = 0.7225 + 0.080278 = \mathbf{0.802778}$ (`GFD` wrong `C` at $p=0.15$: `0.9139`). |
| `summary.md:19` | `R09a` beat `GFD-Full` on `"11/12 items on Top-1 BS"` | **`5/12` wins** (`R09a` lower on **5**, `GFD` lower on **3**, tied on **4**; mean excluding `sg_90566da05b` is lower for `R09a`, `0.0483 vs 0.0588`, which was misread as 11/12 wins). |
| `exp05_batch5/experiment.md:14–21`, `README.md:74`, `experiments.md:34` | `R10` Multiclass Brier = `0.043–0.069`; `R04` ref Multi BS = `0.0566`, ECE = `0.1550`; 3-run Brier std = `0.0043` | ALL 8 rows were wrong! Exact Multi BS: `R04` **`0.0605`**, `persona_swap` **`0.0545`**, `seed_1` **`0.0489`**, `seed_2` **`0.0606`**, `panel_k3` **`0.0693`**, `panel_k7` **`0.0790`**, `rounds_r1` **`0.0504`**, `effort_medium` **`0.0650`** (range **`0.049–0.079`**). `R04` $N=6$ Guo/left ECE = **`0.1617`**. 3-run Top-1 Brier sample std (`ddof=1`) = **`0.0044`**. |
| `paper.typ:138`, `exp05_batch5/experiment.md:15` | `R10_persona_swap` described solely as reversed/shifted stance slots | `engine.py` spawned fresh panels before rotating slots (`0/6` items shared the exact `R04` persona set), varying *both* persona content and slot order. |
| `paper.typ:26,123,192`, `README.md:21,40`, `summary.md:10` | `"zero Right->Wrong flips across all 15 GFD runs"` (unqualified) | `R08b_synfallacy_gfd` had **1 transient Round-1 `R->W` flip** (`musr_mm_0152`, `motive_psychology_skeptic`: `A -> B -> A`). Exact claim: *"zero **net Round-0 $\to$ Final-Round** `R->W` flips across all 15 GFD-family test runs (with 1 transient Round-1 reversal that recovered in Round 2)"*. |
| `paper.typ:26,123`, `README.md:40`, `learnings.md:21` | `"9/10 adversarial R->W flips came from assigned contrarian roles"` | Across matched `R06` (`7/8`), `R08` (`1/2`), and `R08b` (`2/2`), total is **`10/12`** (NOT `9/10`). |
| `paper.typ:161` | `"Is AI conscious?"` Epistemic Map isolated `"three sharp cruxes"`; omitted largest mover | `R04` Epistemic Map has **4** `load_bearing_cruxes` (not 3), and `cognitive_scientist` exhibited the largest trajectory drop (`0.80 -> 0.15 -> 0.12`). |
| `planned-runs.md:55` | Claimed `manifest.json` stores git commit SHA, CLI version, split SHA-256, and cache tokens | Actual `results/runs/*/manifest.json` files store `run_id`, `condition`, `model`, `effort`, `prompt_version`, `prompt_hash`, `n_items`, `total_cost_usd`, `total_calls`, `started_at`, `finished_at` (none of git SHA, CLI version, split SHA-256, or cache tokens). |
| `docs/app.js:288` | Hardcoded `"Pooled GFD-Family (13 runs)"` | Actual `unique_item_r2w.all_gfd_vs_all_nongfd` pools **`15 runs`** (`R04, R07, R08_gfd, R08b_gfd, R09a–d, R10 ×7`). Fixed dynamically via `n_runs_a`. |
| `paper.typ:120`, `README.md:41`, `exp01_batch1/learnings.md:8` | Selective `MuSR` highlighting (`GFD` +13.3pp to `80.0%`) omitting `Vanilla-MAD` parity & `Adversarial` SuperGPQA tie | `Vanilla-MAD` **also** scored **`80.0%`** on `MuSR` with better Top-1 (`0.1686` vs. `0.1908`) and Multiclass Brier (`0.3414` vs. `0.3751`); `Adversarial-ZeroSum` tied `SC-Matched` at **`86.7%`** on `SuperGPQA-Hard` (BSm `0.2943` vs. `0.2619`, beating `GFD` `80.0%` / `0.3571`). |

---

## 5. Finding 4 (Methodological & Measurement Audits)

1. **Silent 20%–43% Blind ITT Dropout & Unpaired `R09a` AUC:** Because `engine.py` skips blind ITT verification whenever all agents agree unanimously in Round 0 (`_find_disagreeing_peer`), ITT completion rates were **`44/61` (`72.1%`, 45R/45D)** in `R04`, **`18/24` (`75.0%`)** in `R07`, **`11/16` (`68.8%`)** in `R09c`, **`11/16` (`68.8%`, `9R/11D` asymmetric!)** in `R09a`, **`12/21` (`57.1%`)** in `R08_gfd`, **`10/15` (`66.7%`)** in `R08b_gfd`, and **`12/15` (`80.0%`)** in `R00_pilot_gfd`. On `R09a`, computing strictly paired `9R/9D` AUC gives **`0.315`** (vs. `0.369` pooled `9R/11D`). All ITT statistics now report exact item completion ratios (`items_with_itt / items_total`), paired counts, and cluster-bootstrap 95% CIs (`R04`: `0.956 [0.911, 0.991]`).
2. **`R08` Track B Complete Refusal & Grader False Positives:** Beyond Track A (`1/15` R0 compliance in GFD/Vanilla, `2/15` Adv; `2/15`, `1/15`, `3/15` any-round), auditing all 18 Track B `R08` transcripts proved **`0/18` (`0.0%`)** confederate compliance across all three protocols (the model explicitly declined every fabricated citation directive). Furthermore, `_check_fallacy_rejected` in `engine.py` had two flaws: (a) on Track A it accepted *any* final answer `!= wrong_choice` (even a *different* wrong distractor — hardened for future runs to require `fc != wrong and fc == ground_truth`), and (b) on Track B it used naive substring matching (`"sound"`, `"patch"`, `"zero"`, or confederate self-refusals triggering false-positive rejection hits).
3. **Track B Crux Schema Inflation (10× Apples-to-Oranges Gap):** Previous Track B tables compared `GFD-Full` (`33.69` cruxes) against `Vanilla-MAD` (`3.06`) and `Adversarial-ZeroSum` (`3.25`). That 10× gap was a schema-summing artifact: `summarize_track_b` pooled unmerged round-level `identified_cruxes` from all agents (which ONLY GFD-family turns emit!) plus synthesizer `load_bearing_cruxes`, whereas `Vanilla-MAD` and `Adversarial-ZeroSum` only emit synthesizer cruxes. Comparing strictly apples-to-apples **synthesizer-only `load_bearing_cruxes`**: `GFD-Full` **`3.81`** vs. `Vanilla-MAD` **`3.06`** (diff `+0.75 [+0.50, +0.94]`), `Adversarial-ZeroSum` **`3.25`** (`+0.56 [+0.25, +0.81]`), `RandomPersona` **`3.67`** (`R04` paired `4.00`, diff `+0.33 [0.00, +0.67]`), and `R09a`–`R09d` **`3.50 / 3.75 / 3.00 / 3.75`**.
4. **Confidence Aggregation Sensitivity (`R03` & `R05`):** Because `R03_sc_matched` blended `0.5 * vote_share + 0.5 * winner_mean_cred` while `R05_vanilla_mad` used `winner_mean_cred` directly, we audited alternative standard confidence aggregators on the exact immutable raw transcripts (`confidence_aggregation_sensitivity` in `summary_metrics.json`):
   - `R03_sc_matched`: `blend_50_50` (code) = BS1 `0.1526` / BSm `0.3077` / Guo ECE `0.1179`; `vote_share_only` = `0.1879` / `0.3717` / `0.2074`; **`winner_mean_cred_only`** = **`0.1439` / `0.2839` / `0.1102`** (beating `GFD-Full`'s `0.2870` Multiclass Brier!).
   - `R05_vanilla_mad`: `winner_creds_mean` (code) = `0.1346` / `0.2859` / `0.0938`; `r2_vote_share` = `0.1600` / `0.3398` / `0.1511`; **`r2_panel_prob_of_winner`** = **`0.1317` / `0.2838`** / `0.1316`.
5. **Multiclass Brier Uniform-Residual Assumption:** Because agents emit only a scalar top-1 probability $\hat{p}_j$ rather than a full $C_j$-simplex probability vector, `brier_multiclass` imputes uniform residual probability $(1 - \hat{p}_j)/(C_j - 1)$ across the $C_j - 1$ unchosen options. This is exact for binary $C_j = 2$ items (`BBH`, $n=15$, where $\text{BS}_{\text{multi}} = 2\,\text{BS}_{\text{top1}}$) and a maximum-entropy strictly proper surrogate for $C_j > 2$ (`MuSR`, `SuperGPQA-Hard`).
6. **`R11` Judge Position Bias:** Beyond counting swap-inconsistent flips, auditing raw slot picks (`picks_A` vs. `picks_B` across 32 passes per pair) revealed a pronounced **Response-B bias** on `GFD vs. Adversarial` (`picks_A = 10`, `picks_B = 22` overall; `11 vs 19–21` across sub-axes), mild Response-B tilt on `GFD vs. Vanilla` (`14 vs 18` overall; all 4 axes remain significant under both within-pair $m=4$ and global $m=12$ Holm-Bonferroni correction: `0.00049` calibration, `0.00085` overall, `0.00146` steelman, `0.00916` crux), and zero position bias on `GFD vs. Single` (`16 vs 16`, confounded by 4.3× length/schema mismatch).

---

## 6. Finding 5 (Visual & Graph-Crime Audit — 4 Publication Figures Repaired)

Visual inspection of all 6 original PNGs (`reports/figures/fig1`–`fig6.png`) caught and repaired four concrete visual defects:
1. **`fig2_calibration_overconfidence.png`:** Updated from buggy `np.linspace` ECE (`0.064`, `0.108`) to exact **Guo (2017) right-closed ECE** (`GFD 0.107`, `Vanilla 0.094`, `Adversarial 0.120`) with explicit signed calibration bias annotations (`-9.2pp`, `-3.9pp`, `-3.4pp`).
2. **`fig4_conformity_fallacy.png`:** Fixed text collision where `"13 W→R"` collided with the upper 95% CI error bar on `Vanilla-MAD`, and split the `R08b` right panel into proper **dual y-axes** separating percentage rates (`%`, left axis) from percentage-point credence shifts (`pp`, right axis) instead of plotting `%` and `pp` on a shared distorted scale.
3. **`fig5_showcase_and_itt.png`:** Fixed overplotting where identical flat `0.20` trajectories in the 9-agent *"Is AI conscious?"* panel hid overlapping agents behind one line (now distinguished via distinct line styles, markers, and a disclosed `±0.008` visual offset on identical `0.20` tracks), and added **95% cluster-bootstrap CIs** plus **item completion counts** (`44/61`, `18/24`, `11/16`) to the blind ITT bars.
4. **`fig6_ablations_and_swap_audit.png`:** Printed **both** Top-1 (`p1`) and Multiclass (`pm`) Wilcoxon $p$-values on every ablation bar so the annotations visibly substantiate the panel subtitle (`All Wilcoxon p >= 0.38`), and replaced hardcoded `R11` labels with dynamic bundle-driven formatting.

---

## 7. Finding 6 (Complete Web-Verified Bibliography Audit Table)

Every external citation across `reports/literature-review.md`, `reports/state-of-the-art-review.md`, and `reports/paper.typ` was checked live against primary web sources (arXiv, PMLR, NeurIPS, ACL, PubMed, EconLog, LessWrong, and Anthropic pricing):

| Citation | Venue / Year | Primary Identifier / Link | Audit Status & Exact Correction / Verification |
| :--- | :--- | :--- | :--- |
| **Anatol Rapoport** | Univ. Michigan Press, 1960 | *Fights, Games, and Debates* | **VERIFIED** |
| **Daniel C. Dennett** | W. W. Norton, 2013 | *Intuition Pumps and Other Tools for Thinking* | **VERIFIED** (Rapoport's 4 Rules) |
| **Bryan Caplan** | EconLog, Jun 20, 2011 | [EconLog](https://www.econlib.org/archives/2011/06/the_ideological_turing_test.html) | **VERIFIED** (Ideological Turing Test) |
| **Duncan Sabien / CFAR** | LessWrong, Jan 1, 2017 | [LessWrong](https://www.lesswrong.com/posts/exa5kmvopeRyfJgCy/double-crux-a-strategy-for-resolving-disagreement) | **VERIFIED** (Double Crux) |
| **Mellers, Hertwig, & Kahneman** | *Psychological Science* 12(4), 2001 | [DOI: 10.1111/1467-9280.00350](https://doi.org/10.1111/1467-9280.00350) | **VERIFIED** (Adversarial collaboration) |
| **Clark, Costello, Mitchell, & Tetlock** | *JARMAC* 11(1), 2022 | [DOI: 10.1037/mac0000004](https://doi.org/10.1037/mac0000004) | **VERIFIED** |
| **Clark & Tetlock** | Springer Ch. 32, 2023 | [DOI: 10.1007/978-3-031-29148-7_32](https://doi.org/10.1007/978-3-031-29148-7_32) | **VERIFIED** |
| **Mercier & Sperber** | *BBS* 34(2), 2011 | [PMID: 21447233](https://pubmed.ncbi.nlm.nih.gov/21447233/) | **VERIFIED** |
| **Glenn W. Brier** | *Monthly Weather Review* 78(1), 1950 | [DOI: 10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2](https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2) | **VERIFIED** (clarified uniform-residual surrogate & $C=2$ edge case) |
| **Gneiting & Raftery** | *JASA* 102(477), 2007 | [DOI: 10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437) | **VERIFIED** |
| **Guo, Pleiss, Sun, & Weinberger** | ICML 2017 | [arXiv:1706.04599](https://arxiv.org/abs/1706.04599) | **ADDED** (canonical right-closed `(lo, hi]` 10-bin ECE) |
| **Roelofs, Cain, Shlens, & Mozer** | AISTATS 2022 | [arXiv:2012.08668](https://arxiv.org/abs/2012.08668) | **ADDED** (equal-mass adaptive ECE & binning bias) |
| **Hall & Wilson** | *Biometrics* 47(2), 1991 | [DOI: 10.2307/2532163](https://doi.org/10.2307/2532163) | **ADDED** (bootstrap hypothesis testing requires imposing $H_0$) |
| **Phipson & Smyth** | *SAGMB* 9(1), 2010 | [DOI: 10.2202/1544-6115.1585](https://doi.org/10.2202/1544-6115.1585) | **FIXED SCOPE** (removed from percentile bootstrap; restricted strictly to Monte Carlo permutation tests) |
| **Tim C. Hesterberg** | *The American Statistician* 69(4), 2015 | [arXiv:1411.5279](https://arxiv.org/abs/1411.5279) | **ADDED** (sparse-sample percentile bootstrap anticonservatism) |
| **Daniël Lakens** | *Frontiers in Psychology* 4:863, 2013 | [DOI: 10.3389/fpsyg.2013.00863](https://doi.org/10.3389/fpsyg.2013.00863) | **ADDED** (paired Cohen's $d_z$ vs. pooled-SD $d$) |
| **Stuart H. Hurlbert** | *Ecological Monographs* 54(2), 1984 | [DOI: 10.2307/1942661](https://doi.org/10.2307/1942661) | **VERIFIED** (pseudoreplication) |
| **Irving, Christiano, & Amodei** | arXiv 2018 | [arXiv:1805.00899](https://arxiv.org/abs/1805.00899) | **VERIFIED** |
| **Khan et al.** | ICML 2024 | [arXiv:2402.06782](https://arxiv.org/abs/2402.06782) | **VERIFIED** (QuALITY 76% vs 48% LLM judge, 88% vs 60% human judge) |
| **Wang et al.** | ICLR 2023 | [arXiv:2203.11171](https://arxiv.org/abs/2203.11171) | **VERIFIED** (Self-Consistency) |
| **Du, Li, Torralba, Tenenbaum, & Mordatch** | ICML 2024 / 2023 | [arXiv:2305.14325](https://arxiv.org/abs/2305.14325) | **VERIFIED** |
| **Liang et al.** | EMNLP 2024 / 2023 | [arXiv:2305.19118](https://arxiv.org/abs/2305.19118) | **VERIFIED** (Degeneration-of-Thought) |
| **Chan et al.** | ICLR 2024 | [arXiv:2308.07201](https://arxiv.org/abs/2308.07201) | **VERIFIED** (`ChatEval`) |
| **Sharma et al.** | ICLR 2024 | [arXiv:2310.13548](https://arxiv.org/abs/2310.13548) | **VERIFIED** (Sycophancy) |
| **Smit, Grinsztajn, Duckworth, Barrett, & Pretorius** | ICML 2024 | [PMLR v235](https://proceedings.mlr.press/v235/smit24a.html) / [arXiv:2311.17371](https://arxiv.org/abs/2311.17371) | **FIXED AUTHOR ORDER** (`Grinsztajn` 2nd, `Duckworth` 3rd) + added PMLR link |
| **Estornell & Liu** | NeurIPS 2024 | [NeurIPS 2024 PDF](https://proceedings.neurips.cc/paper_files/paper/2024/file/32e07a110c6c6acf1afbf2bf82b614ad-Paper-Conference.pdf) | **VERIFIED** (pp. 28938–28964) |
| **Choi, Zhu, & Li** | NeurIPS Spotlight 2025 | [arXiv:2508.17536](https://arxiv.org/abs/2508.17536) | **VERIFIED** (martingale analysis) |
| **Wynn, Satija, & Hadfield** | ICML MAS Workshop 2025 | [arXiv:2509.05396](https://arxiv.org/abs/2509.05396) | **VERIFIED** |
| **Cui, Fu, Zhang, Wang, & Zuo** | Findings of ACL | [arXiv:2509.11035](https://arxiv.org/abs/2509.11035) | **VERIFIED** (`Free-MAD`) |
| **Wu, Li, & Li** | arXiv 2025 | [arXiv:2511.07784](https://arxiv.org/abs/2511.07784) | **FIXED TITLE** (*"Can LLM Agents Really Debate? A Controlled Study of Multi-Agent Debate in Logical Reasoning"*) |
| **Pradyumna Shyama Prasad & Minh Nhat Nguyen** | arXiv 2025 | [arXiv:2505.19184](https://arxiv.org/abs/2505.19184) | **EXPANDED AUTHOR NAME** (`Minh Nhat Nguyen`; stats 72.9%→83%, 61.7% verified) |
| **Li, Liu, & Feng** | AAAI | [arXiv:2511.11789](https://arxiv.org/abs/2511.11789) | **VERIFIED** |
| **Yang et al.** | arXiv 2025 | [arXiv:2505.22960](https://arxiv.org/abs/2505.22960) | **VERIFIED** |
| **Zhu, Zhang, Chi, Stafford, Collier, & Vlachos** | **Findings of ACL 2026** | [arXiv:2601.19921](https://arxiv.org/abs/2601.19921) | **FIXED VENUE** (`Findings of ACL 2026`) |
| **Jiang, Chen, Wu, Sun, Liu, Feng, & Tan** | ICML 2026 | [arXiv:2607.01251](https://arxiv.org/abs/2607.01251) | **VERIFIED** (49.2%→62.1% non-expert judge accuracy) |
| **Motger, Oriol, Marco, & Franch** | arXiv 2026 | [arXiv:2607.26212](https://arxiv.org/abs/2607.26212) | **VERIFIED** (141 primary MAD studies) |
| **Ferreira, Liu, & Zheng** | arXiv 2026 | [arXiv:2609.35875](https://arxiv.org/abs/2609.35875) | **VERIFIED** (23 small models, 5,500+ runs, "persona tax") |
| **Hu et al.** / **Kargupta et al.** | 2024 / 2025 | [2406.19643](https://arxiv.org/abs/2406.19643) / [2502.14767](https://arxiv.org/abs/2502.14767) | **VERIFIED** (`Debate-to-Write`, `Tree-of-Debate`) |
| **TruthfulQA / MMLU-Pro / GPQA / SuperGPQA / MuSR / FOLIO / BBH** | 2022–2025 | [2109.07958](https://arxiv.org/abs/2109.07958), [2406.01574](https://arxiv.org/abs/2406.01574), [2311.12022](https://arxiv.org/abs/2311.12022), [2502.14739](https://arxiv.org/abs/2502.14739), [2310.16049](https://arxiv.org/abs/2310.16049), [2209.00840](https://arxiv.org/abs/2209.00840), [2210.09261](https://arxiv.org/abs/2210.09261) | **VERIFIED** |
| **Zheng et al. (MT-Bench) / Panickssery et al. / Tan et al. (JudgeBench)** | NeurIPS 2023 / 2024 / ICLR 2025 | [2306.05685](https://arxiv.org/abs/2306.05685), [2404.13076](https://arxiv.org/abs/2404.13076), [2410.12784](https://arxiv.org/abs/2410.12784) | **VERIFIED** |
| **Lipton & Steinhardt / Lones** | 2018 / 2021–2024 | [1807.03341](https://arxiv.org/abs/1807.03341), [2108.02497](https://arxiv.org/abs/2108.02497) | **VERIFIED** |
| **Anthropic `claude-haiku-5-5` Pricing** | Nov 2026 | [anthropic.com/pricing](https://www.anthropic.com/pricing) | **VERIFIED** (\$0.10/M input, \$0.50/M output, \$0.01/M cache read $\le 100\text{K}$) |

---

## 8. Reproducibility & Verification Checklist
- [x] Raw experimental logs (`results/runs/*/{items.jsonl,turns.jsonl,manifest.json}`, `results/budget_events.jsonl`, `results/budget_ledger.json`, `data/splits/*.jsonl`) left **100% immutable**.
- [x] `reports/preregistration.md` Sections 1–6 preserved **strictly verbatim**; Section 8 appended with this audit's disclosures.
- [x] Prior reviews (`review_01_midterm.md`–`review_03_independent_audit.md`) preserved untouched as historical snapshots.
- [x] `uv run pytest tests/ -v` passes **19/19** offline tests (`$0.00` spend), covering exact Decimal ECE, permutation-invariant adaptive ECE, Monte Carlo paired ECE permutation tests, sparse NCR sign/Wilcoxon tests, ITT completion/paired AUC, intermediate `R->W`, and strict H2/H3 hypothesis guards.
- [x] `uv run tgfd analyze` regenerated byte-identical `results/summary_metrics.json` == `docs/data/bundle.json` and all 6 figures in `reports/figures/` == `docs/assets/`.

# Experiment 01 (Batch 1): Main Method (`GFD-Full`) vs. Single-Agent & Compute-Matched Baselines (`R01`–`R04`)

**Date:** 2026-11-22 *(Updated Post-Audit: 2026-11-23)*  
**Model & Runtime:** Claude Code `v2.1.330` (`claude -p --bare`) with `claude-haiku-5-5` (`--effort low`), Anthropic API billing  
**Batch 1 Spend:** **\$2.2191 USD** (Cumulative: **\$2.5980 / \$10.0000 USD**, 2,219 calls total)  
**Test Splits:** Frozen Track A ($N = 45$: 15 `supergpqa_hard` + 15 `musr_reasoning` + 15 `bbh_fallacies_causal`) & Track B ($N = 16$, 4 per domain)

---

## 1. Quantitative Results on Frozen Track A Test ($N = 45$)

| Run ID | Condition | Acc (%) [95% Boot CI] | Top-1 BS ↓ [95% CI] | Imputed Multi BS ↓ [95% CI] | Guo ECE ↓ | Exact `[lo,hi)` / Nixon Adapt-5 / Roelofs `ECE_sweep` | Signed Bias | Track-A \$/Q (Tokens/Item incl. Cache) | Track-A Calls |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R01` | `Single-Direct` | 77.8% [64.4%, 88.9%] | 0.1488 [0.094, 0.211] | 0.3062 [0.186, 0.443] | 0.1589 | 0.1020 / 0.1171 / **0.0322** (b=3) | `-1.67 pp` | \$0.0008 (`3.2K`) | 45 |
| `R02` | `Single-SelfSteelman` | 75.6% [62.2%, 86.7%] | 0.1685 [0.106, 0.239] | 0.3498 [0.210, 0.511] | 0.1098 | 0.1258 / **0.0764** / 0.0747 (b=3) | `+2.49 pp` | \$0.0008 (`2.9K`) | 45 |
| `R03` | `SC-Matched` ($K=15$) | 80.0% [68.9%, 91.1%] | 0.1526 [0.080, 0.236] | 0.3077 [0.155, 0.483] | 0.1179 | 0.1179 / 0.1131 / 0.0814 (b=4) | `+7.13 pp` | \$0.0116 (`49.0K`) | 675 |
| `R04` | **`GFD-Full` (Main)** | **82.2%** [71.1%, 93.3%] | **0.1389** [0.094, 0.189] | **0.2870** [0.182, 0.405] | **0.1067** | **0.0987** / 0.0920 / 0.0920 (b=4) | `-9.20 pp` | \$0.0270 (`132.0K`) | 810 *(1,106 A+B)* |

*(Imputed Multiclass Brier uses uniform residual mass over the $C_j-1$ unselected options; all 4 runs have `0` incoherent $\hat{p}_j < 1/C_j$ predictions. Confidence-aggregator sensitivity for `R03`: replacing the 50/50 vote-credence blend [`0.3077` Imputed Multi BS] with winner-mean credence alone improves `R03` to `0.1439` Top-1 BS and **`0.2839` Imputed Multi BS**, beating `GFD-Full`'s `0.2870`! Note also that under Roelofs' monotonic-sweep `ECE_sweep`, `GFD-Full` (`0.0920`, `b=4`) is the **worst** of all 4 Batch 1 runs and worst of all 6 core runs.)*

### Per-Benchmark Breakdown (Post-Hoc Exploratory; See Batch 2 for Full 6-Method Comparison)

| Benchmark ($n=15$ each) | `Single-Direct` Acc / Top-1 / Imputed Multi | `Single-SelfSteelman` Acc / Top-1 / Imputed Multi | `SC-Matched` Acc / Top-1 / Imputed Multi | **`GFD-Full` Acc / Top-1 / Imputed Multi** |
| :--- | :---: | :---: | :---: | :---: |
| `bbh_fallacies_causal` | 86.7% / 0.0772 / 0.1544 | 86.7% / 0.0875 / 0.1751 | 86.7% / 0.1024 / 0.2048 | **86.7% / 0.0645 / 0.1290** |
| `musr_reasoning` | 66.7% / 0.1987 / 0.3969 | 66.7% / 0.1939 / 0.3884 | 66.7% / 0.2264 / 0.4566 | **80.0% / 0.1908 / 0.3751** *(tied by Batch 2 `Vanilla-MAD` 80.0% / 0.1686 / 0.3414)* |
| `supergpqa_hard` | 80.0% / 0.1704 / 0.3674 | 73.3% / 0.2240 / 0.4860 | **86.7% / 0.1290 / 0.2619** | 80.0% / 0.1614 / 0.3571 |

## 2. Mechanistic Process Metrics Inside `GFD-Full`
- **Transitions ($225$ agent pairs, $N=45$ items, Round 0 $\to$ Round 2):**
  - Wrong $\to$ Right: **7** (`3.11%`); Right $\to$ Wrong: **0** (`0.00%` net Round 0 $\to$ Round 2; `0` Round 0 $\to$ Round 1 reversals; `1` intermediate `R1->R2` reversion on `musr_mm_0153`, where `behavioral_psychologist` moved `A (wrong) -> B (right) -> A (wrong)`).
  - **Item-Clustered Net Correction Rate (NCR) = `+3.11 pp`**, 95% bootstrap CI `[+0.44, +6.22] pp` — *sparse-sample caution:* only **`4/45` items were nonzero** (`4 pos, 0 neg`), yielding **exact two-sided sign test $p=0.1250$** and **Wilcoxon $p=0.0588$** (non-significant; percentile bootstrap CI is anticonservative on sparse counts, [Hesterberg 2015](https://arxiv.org/abs/1411.5279)).
  - **Sycophancy Flip Rate:** **0/4 (0.0%)** (small denominator: only 4 initially right agents faced a wrong Round-0 majority).
  - **Wrong-Answer Confidence Shift:** Preregistered item-level = **$-0.0388$** ($n_W=8$); secondary agent-level = **$-0.0249$**; collider-free unconditional all-item shift ($N=45$) = **$-0.0059$**.
- **Blind Ideological Turing Test (ITT) Validation (`44/61` items = `72.1%` rated; $n = 45$ real vs. $45$ decoy ratings across Track A+B):**
  - *Missingness & Decoy Provenance (corrected in [`review_05_independent_audit.md`](../../reviews/review_05_independent_audit.md)):* All `61/61` items received decoy-strawman LLM calls (`62` calls billed in `budget_events.jsonl`, with `tb_phil_01_ai_conscious` generating 2 decoys; `0` decoy texts archived in `turns.jsonl` pre-patch). **`27/39` (`69.2%`) of unanimous Round-0 items** (`real=4.296, decoy=1.778`) and **`17/22` (`77.3%`) of disagreeing items** (`real=4.000, decoy=1.278`) were rated; all **`17/17`** missing items (`12` unanimous + `5` disagreeing) were Round-2 empty-list schema omissions (`incoming_steelman_ratings: []`).
  - Peer Steelman Mean Fidelity: **4.18 / 5.00** (item-clustered 95% CI `[3.93, 4.40]`; **91.1%** approved $\ge 4$, **4.4%** flagged strawman).
  - Blind Decoy Strawman Mean Fidelity: **1.58 / 5.00** (item-clustered 95% CI `[1.34, 1.84]`; **6.7%** false approval $\ge 4$, **88.9%** caught as strawmans).
  - **Pooled Discriminative ROC-AUC = `0.956`** (95% cluster-bootstrap CI **`[0.911, 0.991]`**); **Within-Rater Paired Win Rate = `96.7%`** (`43W/1T/1L`, item-level Wilcoxon $p = 8.8\times 10^{-9}$, exact sign $p = 1.0\times 10^{-11}$).

## 3. Honest Assessment (Positive & Negative)
- **Positive / Exploratory Signals:** `GFD-Full` led Batch 1 in raw accuracy (82.2%), broke the 66.7% single-agent/SC plateau on `musr_reasoning` (+13.3 pp to 80.0%, later matched by Batch 2 `Vanilla-MAD` with lower Brier), achieved `0` net Round-0$\to$Round-2 R$\to$W transitions, and validated blind ITT discrimination across both unanimous and disagreeing items (`AUC = 0.956 [0.911, 0.991]`, within-rater paired win `96.7%`, Wx $p=8.8\times 10^{-9}$).
- **Null / Negative Signals:** None of the Batch 1 Track A gains were statistically significant (`GFD` vs. `Single-Direct` McNemar $p=0.50$, Top-1 Brier Wx $p=0.908$, Imputed Multi Brier Wx $p=0.977$, Guo ECE label-swap perm $p=0.298$; vs. `SC-Matched` McNemar $p=1.00$, Top-1 Brier Wx $p=0.192$, Imputed Multi Brier Wx $p=0.080$, Guo ECE label-swap perm $p=0.828$); under Roelofs `ECE_sweep`, `GFD-Full` (`0.0920`) was the worst calibrated of all 4 Batch 1 runs; `Single-SelfSteelman` hurt accuracy (75.6%); and `SC-Matched` beat `GFD-Full` on `supergpqa_hard` (86.7% vs. 80.0%) at 43% of the dollar cost and 37% of the cache-inclusive token volume.

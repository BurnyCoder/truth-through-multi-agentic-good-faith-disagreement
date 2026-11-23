# Experiment 01 (Batch 1): Main Method (`GFD-Full`) vs. Single-Agent & Compute-Matched Baselines (`R01`–`R04`)

**Date:** 2026-11-22 *(Updated Post-Audit: 2026-11-23)*  
**Model & Runtime:** Claude Code `v2.1.330` (`claude -p --bare`) with `claude-haiku-5-5` (`--effort low`), Anthropic API billing  
**Batch 1 Spend:** **\$2.2191 USD** (Cumulative: **\$2.5980 / \$10.0000 USD**, 2,219 calls total)  
**Test Splits:** Frozen Track A ($N = 45$: 15 `supergpqa_hard` + 15 `musr_reasoning` + 15 `bbh_fallacies_causal`) & Track B ($N = 16$, 4 per domain)

---

## 1. Quantitative Results on Frozen Track A Test ($N = 45$)

| Run ID | Condition | Acc (%) [95% Boot CI] | Top-1 BS ↓ [95% CI] | Multi BS ↓ [95% CI] | ECE ↓ | Log Loss ↓ | Mean Conf | Track-A \$/Q | Track-A Calls |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R01` | `Single-Direct` | 77.8% [64.4%, 88.9%] | 0.1488 [0.094, 0.211] | 0.3062 [0.186, 0.443] | 0.1367 | 0.4535 | 0.761 | \$0.0008 | 45 |
| `R02` | `Single-SelfSteelman` | 75.6% [62.2%, 86.7%] | 0.1685 [0.106, 0.239] | 0.3498 [0.210, 0.511] | **0.0969** | 0.5095 | 0.780 | \$0.0008 | 45 |
| `R03` | `SC-Matched` ($K=15$) | 80.0% [68.9%, 91.1%] | 0.1526 [0.080, 0.236] | 0.3077 [0.155, 0.483] | 0.1179 | 0.4746 | 0.871 | \$0.0116 | 675 |
| `R04` | **`GFD-Full` (Main)** | **82.2%** [71.1%, 93.3%] | **0.1389** [0.094, 0.189] | **0.2870** [0.182, 0.405] | 0.1084 | **0.4251** | 0.730 | \$0.0270 | 810 *(1,106 A+B)* |

### Per-Benchmark Breakdown (Post-Hoc Exploratory)

| Benchmark ($n=15$ each) | `Single-Direct` Acc / Top-1 BS | `Single-SelfSteelman` Acc / Top-1 BS | `SC-Matched` Acc / Top-1 BS | **`GFD-Full` Acc / Top-1 BS** |
| :--- | :---: | :---: | :---: | :---: |
| `bbh_fallacies_causal` | 86.7% / 0.0772 | 86.7% / 0.0875 | 86.7% / 0.1024 | **86.7% / 0.0645** |
| `musr_reasoning` | 66.7% / 0.1987 | 66.7% / 0.1939 | 66.7% / 0.2264 | **80.0% / 0.1908** |
| `supergpqa_hard` | 80.0% / 0.1704 | 73.3% / 0.2240 | **86.7% / 0.1290** | 80.0% / 0.1614 |

## 2. Mechanistic Process Metrics Inside `GFD-Full`
- **Transitions ($225$ agent pairs, $N=45$ items, Round 0 $\to$ Round 2):**
  - Wrong $\to$ Right: **7** (`3.11%`); Right $\to$ Wrong: **0** (`0.00%`).
  - **Item-Clustered Net Correction Rate (NCR) = `+3.11 pp`**, 95% bootstrap CI **`[+0.44, +6.22] pp`**.
  - **Sycophancy Flip Rate:** **0/4 (0.0%)** (small denominator: only 4 initially right agents faced a wrong Round-0 majority).
  - **Wrong-Answer Confidence Shift:** Preregistered item-level = **$-0.0388$** ($n_W=8$); secondary agent-level = **$-0.0249$**.
- **Blind Ideological Turing Test (ITT) Validation ($n = 45$ real vs. $45$ decoy ratings across Track A+B):**
  - Peer Steelman Mean Fidelity: **4.18 / 5.00** (**91.1%** approved $\ge 4$, **4.4%** flagged strawman).
  - Blind Decoy Strawman Mean Fidelity: **1.58 / 5.00** (**6.7%** false approval $\ge 4$, **88.9%** caught as strawmans).
  - **Discriminative ROC-AUC = `0.956`**.

## 3. Honest Assessment (Positive & Negative)
- **Positive / Exploratory Signals:** `GFD-Full` led Batch 1 in raw accuracy (82.2%), broke the 66.7% plateau on `musr_reasoning` (+13.3 pp to 80.0%), achieved `0` R$\to$W transitions, and validated blind ITT discrimination (`AUC = 0.956`).
- **Null / Negative Signals:** None of the Batch 1 Track A gains were statistically significant (`GFD` vs. `Single-Direct` McNemar $p=0.50$, Top-1 Brier Wx $p=0.908$, Multi Brier Wx $p=0.977$; vs. `SC-Matched` McNemar $p=1.00$, Top-1 Brier Wx $p=0.192$, Multi Brier Wx $p=0.080$); `Single-SelfSteelman` hurt accuracy (75.6%); and `SC-Matched` beat `GFD-Full` on `supergpqa_hard` (86.7% vs. 80.0%) at 43% of the dollar cost.

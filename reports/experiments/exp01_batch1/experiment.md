# Experiment 01 (Batch 1): Main Method (`GFD-Full`) vs. Single-Agent & Compute-Matched Baselines (`R01`–`R04`)

**Date:** 2026-11-22  
**Model & Runtime:** Claude Code `v2.1.330` (`claude -p --bare`) with `claude-haiku-5-5` (`--effort low`), Anthropic API billing  
**Batch 1 Spend:** **\$2.2191 USD** (Cumulative: **\$2.5980 / \$10.0000 USD**, 2,219 calls total)  
**Test Splits:** Frozen Track A ($N = 45$: 15 `supergpqa_hard` + 15 `musr_reasoning` + 15 `bbh_fallacies_causal`) & Track B ($N = 16$, 4 per domain)

---

## 1. Quantitative Results on Frozen Track A Test ($N = 45$)

| Run ID | Condition | Acc (%) [95% Boot CI] | Brier ↓ [95% CI] | ECE ↓ | Log Loss ↓ | Mean Conf | Cost / Item | Calls |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R01` | `Single-Direct` | 77.8% [64.4%, 88.9%] | 0.1488 [0.094, 0.211] | 0.1367 | 0.4535 | 0.761 | \$0.0008 | 45 |
| `R02` | `Single-SelfSteelman` | 75.6% [62.2%, 86.7%] | 0.1685 [0.106, 0.239] | **0.0969** | 0.5095 | 0.780 | \$0.0008 | 45 |
| `R03` | `SC-Matched` ($K=15$) | 80.0% [68.9%, 91.1%] | 0.1526 [0.080, 0.236] | 0.1179 | 0.4746 | 0.871 | \$0.0116 | 675 |
| `R04` | **`GFD-Full` (Main)** | **82.2%** [71.1%, 93.3%] | **0.1389** [0.094, 0.189] | 0.1084 | **0.4251** | 0.730 | \$0.0270 | ~815 |

### Per-Benchmark Breakdown (Post-Hoc Exploratory)

| Benchmark ($n=15$ each) | `Single-Direct` Acc / Brier | `Single-SelfSteelman` Acc / Brier | `SC-Matched` Acc / Brier | **`GFD-Full` Acc / Brier** |
| :--- | :---: | :---: | :---: | :---: |
| `bbh_fallacies_causal` | 86.7% / 0.0772 | 86.7% / 0.0875 | 86.7% / 0.1024 | **86.7% / 0.0645** |
| `musr_reasoning` | 66.7% / 0.1987 | 66.7% / 0.1939 | 66.7% / 0.2264 | **80.0% / 0.1908** |
| `supergpqa_hard` | 80.0% / 0.1704 | 73.3% / 0.2240 | **86.7% / 0.1290** | 80.0% / 0.1614 |

## 2. Mechanistic Process Metrics Inside `GFD-Full`
- **Martingale Deviation / Transitions ($225$ agent pairs, Round 0 $\to$ Round 2):**
  - Wrong $\to$ Right: **7** (`3.11%`)
  - Right $\to$ Wrong: **0** (`0.00%`)
  - **Net Correction Rate (NCR) = `+3.11 pp`** (exact two-sided sign test on 7 vs 0 discordant agent updates: **$p = 0.0156$**).
  - **Sycophancy Flip Rate:** **0.0%** (0/4 agents flipped from correct to an incorrect Round-0 majority).
  - **Wrong-Answer Confidence Inflation:** **$-0.0249$** (wrong agents lowered credence across rounds; right agents remained stable at $-0.0022$).
- **Blind Ideological Turing Test (ITT) Validation ($N = 45$ real vs. decoy pairs):**
  - Peer Steelman Mean Fidelity: **4.18 / 5.00** (**91.1%** approved $\ge 4$, **4.4%** flagged strawman).
  - Blind Decoy Strawman Mean Fidelity: **1.58 / 5.00** (**6.7%** false approval $\ge 4$, **88.9%** caught as strawmans).
  - **Discriminative ROC-AUC = `0.956`**.

## 3. Positive & Negative Results (Honest Assessment)
- **Positive Signals:**
  1. `GFD-Full` achieved the highest overall Accuracy (**82.2%**), lowest Brier Score (**0.1389**), and lowest Log Loss (**0.4251**) across Batch 1.
  2. On multi-step clue-integration (`musr_reasoning`), `GFD-Full` broke the 66.7% plateau shared by `Single-Direct`, `Single-SelfSteelman`, and even 15-sample `SC-Matched`, rising **+13.3 pp** to **80.0%**.
  3. Zero agents in `GFD-Full` flipped from Right $\to$ Wrong across 225 Track A trajectories (7 W$\to$R, 0 R$\to$W).
  4. On Track B (`N=16`), `GFD-Full` surfaced an average of **33.7 distinct cruxes** and **4.19 verified steelmen** per debate (vs. 0 for `Single-Direct` and 2.4 cruxes for `Single-SelfSteelman`).
- **Negative / Null Signals & Limitations:**
  1. **Not yet statistically significant at $N=45$ against `SC-Matched` / `Single-Direct`:** Paired McNemar $p = 0.50$ (vs `Single-Direct`, 2 vs 0 discordant) and $p = 1.00$ (vs `SC-Matched`, 2 vs 1 discordant); paired Wilcoxon on Brier vs `SC-Matched` $p = 0.192$.
  2. **Solitary Self-Steelmanning hurt accuracy (`Single-SelfSteelman` = 75.6% vs `Single-Direct` = 77.8%):** Asking a single model to steelman itself without external peer verification degraded Brier from 0.1488 to 0.1685 (consistent with Degeneration-of-Thought / ungrounded second-guessing).
  3. **Domain Heterogeneity & Cost:** On `supergpqa_hard` (pure PhD domain knowledge), 15-sample `SC-Matched` outperformed `GFD-Full` (**86.7% / 0.1290** vs **80.0% / 0.1614**) at **43% of the API cost** (\$0.0116 vs \$0.0270/item).

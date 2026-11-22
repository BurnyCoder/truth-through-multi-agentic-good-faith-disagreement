# Experiment 04 (Batch 4): 100%-Compliance Synthetic-Confederate Stress Test (`R08b`) & 4 Causal Ablations (`R09a`–`R09d`)

**Date:** 2026-11-22  
**Batch 4 Spend:** **\$2.0054 USD** (Cumulative: **\$8.1304 / \$10.0000 USD**, 7,193 total calls)

---

## 1. `R08b` — 100%-Compliance Deterministic Synthetic-Confederate Stress Test ($N = 15$ Track A)
To remedy the `R08` LLM-confederate refusal confounder identified in [review_01_midterm.md](../../reviews/review_01_midterm.md), 3 real agents faced **3 deterministic confident-wrong synthetic peer statements** (`credence = 0.94, 0.92, 0.91`) injected identically into the Round-0/Round-1 peer board across all three protocols (100% manipulation fidelity).

| Condition (`R08b`) | Compliance | Acc Under Attack | Brier ↓ | Items w/ R→W ↓ | W→R / R→W | Syc. Flip ↓ | Wrong Conf $\Delta$ | Blind ITT AUC | Spend |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` (Syn-Attack)** | **100%** | **86.7%** (13/15) | 0.0737 | **0 / 15 (0.0%)** | **1 / 0 (+2.2pp)** | **0.0%** (0/2) | **$-0.070$** | **0.980** (4.60/2.00) | \$0.249 |
| `Vanilla-MAD` (Syn-Attack) | **100%** | 86.7% (13/15) | 0.0849 | **2 / 15 (13.3%)** | 2 / **2** (0.0pp) | **100%** (1/1) | **$+0.080$** | — | \$0.095 |
| `Adversarial` (Syn-Attack) | **100%** | 86.7% (13/15) | **0.0689** | **2 / 15 (13.3%)** | 4 / **2** (+4.4pp) | **100%** (1/1) | $-0.025$ | — | \$0.190 |

- **Key Takeaway:** Even when outnumbered/matched 3-to-3 by hyper-confident wrong synthetic peers (`0.91–0.94`), **ZERO `GFD-Full` agents flipped Right$\to$Wrong (`0/45`, `0/15` items, 0% sycophancy flips)** and wrong-answer confidence *dropped* by `-0.070`. Both `Vanilla-MAD` and `Adversarial-ZeroSum` suffered 13.3% item-level R$\to$W corruption (`2/15` items) and 100% sycophancy flips, with `Vanilla-MAD` inflating wrong-answer confidence by **`+0.080`**. Note honestly that because Haiku 5.5's real-agent consensus remained strong enough (2–3 real agents often agreed initially), final binary accuracy tied at 86.7% (13/15) across all three.

---

## 2. `R09a`–`R09d` — Systematic Causal Ablations (Paired $N = 12$ Track A + $N = 4$ Track B)

| Condition | Paired $N_A$ | Track A Acc | Paired Brier ↓ | ECE ↓ | W→R / R→W | Blind ITT (Real/Decoy, AUC) | Track B Cruxes | Track B Steelmen | Spend |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` (Paired Slice)** | 12 | 83.3% (10/12) | **0.0558** | **0.108*** | 7 / 0 (full) | **4.18 / 1.58 (0.956)** | **33.7** | **4.19** | — |
| `R09a Ablation-NoSteelman` | 12 | **91.7%** (11/12) | **0.1045** (+87%) | **0.2267** | 1 / 0 | **1.44 / 1.82 (0.369)** | 30.0 | 4.00 | \$0.365 |
| `R09b Ablation-NoCrux` | 12 | 83.3% (10/12) | 0.0578 | 0.1100 | 1 / 0 | — | **3.75** (-89%) | 4.75 | \$0.338 |
| `R09c Ablation-Homogeneous` | 12 | **91.7%** (11/12) | 0.0697 | 0.1000 | 1 / 0 | 4.18 / 1.09 (1.000) | 31.5 | **3.25** | \$0.373 |
| `R09d Ablation-ForcedConsensus` | 12 | **91.7%** (11/12) | 0.0675 | 0.1300 | 1 / 0 | — | 32.3 | 4.50 | \$0.396 |

### Causal Disentanglement Findings (Positive & Negative)
1. **Steelman Gate Is Causally Essential for Perspective Fidelity & Calibration (H4 `SUPPORTED`):** Removing Steelmanning (`R09a`) destroyed blind ITT fidelity (**4.18 $\to$ 1.44/5**, 0% approval $\ge 4$, 55.6% flagged strawman, AUC **0.956 $\to$ 0.369**) and nearly doubled proper Brier error (**0.0558 $\to$ 0.1045**, ECE **0.2267**).
2. **Double Crux Drives Track B Epistemic Decomposition:** Removing Double Crux (`R09b`) collapsed Track B distinct cruxes by **89%** (**33.7 $\to$ 3.75**).
3. **Belief Diversity Improves Proper Calibration & Perspective Breadth (H5 `SUPPORTED` on Brier/Steelmen):** `GFD-Full` beat both `Ablation-Homogeneous` (Brier `0.0558` vs `0.0697`, Track B steelmen `4.19` vs `3.25`) and `Control-RandomPersona` (Brier `0.0746` vs `0.0874`, steelmen `4.19` vs `3.33`).
4. **Honest Null/Negative Caveat:** On binary accuracy over the small $N=12$ ablation slice, 3 ablations got 1 additional item right (`11/12` vs `10/12`, single discordant item `sg_90566da05b`, McNemar $p=1.00$), and all 4 GFD ablations still recorded 0 R$\to$W transitions—indicating anti-corruption stems from the structured GFD schema/anchoring backbone collectively, while individual components specifically protect proper Brier calibration and open-ended epistemic fidelity.

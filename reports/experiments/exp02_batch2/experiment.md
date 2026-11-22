# Experiment 02 (Batch 2): Competing Multi-Agent Baselines & Random Persona Control (`R05`–`R07`)

**Date:** 2026-11-22  
**Model & Runtime:** Claude Code `v2.1.330` (`claude -p --bare`) with `claude-haiku-5-5` (`--effort low`), Anthropic API billing  
**Batch 2 Spend:** **\$2.3806 USD** (Cumulative: **\$4.9786 / \$10.0000 USD**, 4,582 total calls)

---

## 1. Track A Objective Results ($N = 45$ Full Test; $N = 18$ Paired Control)

| Run ID | Condition | $N_A$ | Acc (%) | Brier ↓ | ECE ↓ | LogLoss ↓ | W→R / R→W | NCR | Syc. Flip ↓ | Wrong Conf $\Delta$ | Cost/Item |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R04` | **`GFD-Full` (Main)** | 45 | **82.2%** | 0.1389 | 0.1084 | 0.4251 | **7 / 0** | **+3.1pp** | **0.0%** | -0.0249 | \$0.0270 |
| `R05` | `Vanilla-MAD` | 45 | **82.2%** | **0.1346** | 0.0938 | **0.4188** | 13 / **4** | +4.0pp | **50.0%** | **+0.0288** | \$0.0103 |
| `R06` | `Adversarial-ZeroSum` | 45 | **82.2%** | 0.1394 | **0.0640** | 0.4401 | 8 / **8** | **0.0pp** | 0.0% | **-0.0478** | \$0.0194 |
| `R07` | `Control-RandomPersona` | 18* | 83.3% (GFD: 83.3%) | 0.0874 (GFD: **0.0746**) | 0.1794 | 0.2922 | **8 / 0** | **+8.9pp** | — | -0.0258 | \$0.0243 |

*\*Paired on exact $N=18$ stratified Track A subset where `GFD-Full` achieved 83.3% accuracy and 0.0746 Brier (Cohen's $d = -0.31$ favoring `GFD-Full` on Brier).*

## 2. Track B Contested Epistemic Metrics ($N_B = 16$; $N_B = 6$ for `R07`)

| Condition | $N_B$ | Mean Distinct Cruxes ↑ | Mean Verified Steelmen ↑ | Final Mean Conf | Blind ITT (Real/Decoy, AUC) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full`** | 16 | **33.7** | **4.19** | 0.656 | 4.18 / 1.58 (0.956) |
| `Vanilla-MAD` | 16 | 3.1 | 3.00 | 0.760 | — |
| `Adversarial-ZeroSum` | 16 | 3.3 | 3.06 | 0.653 | — |
| `Control-RandomPersona` | 6 | 32.7 | 3.33 | 0.603 | **4.06 / 1.33 (0.997)** |

## 3. Preregistered Hypothesis Updates & Honest Negative Findings
1. **H1 (`INCONCLUSIVE / NULL` on unattacked Track A vs. `Vanilla-MAD`):** `GFD-Full` and `Vanilla-MAD` tied identically at 82.2% (37/45; McNemar $p=1.00$), and `Vanilla-MAD` slightly edged Brier (0.1346 vs 0.1389, Holm $p=0.149$) at 38% of the API cost.
2. **H3 (`FALSIFIED` on `claude-haiku-5-5`):** `Adversarial-ZeroSum` achieved strictly lower ECE (**0.0640** vs **0.1084**) and stronger wrong-answer confidence reduction (**$-0.0478$** vs **$-0.0249$**) than `GFD-Full`. Inspection shows `GFD-Full`'s ECE penalty came from *epistemic underconfidence* (`0.730` mean confidence on `82.2%` accuracy), whereas `Adversarial-ZeroSum`'s judge averaged `0.788` confidence—closer to the 82.2% accuracy rate.
3. **Decisive Mechanistic Separation — Right$\to$Wrong Corruption & Martingale Cancellation:**
   - Pooling all GFD-rule agents (`GFD-Full` + `Control-RandomPersona`): **15 Wrong$\to$Right vs. 0 Right$\to$Wrong** across 315 agent trajectories (exact sign test $p = 6.1 \times 10^{-5}$).
   - Pooling non-GFD debates (`Vanilla-MAD` + `Adversarial-ZeroSum`): **21 Wrong$\to$Right vs. 12 Right$\to$Wrong** across 450 transitions (Fisher exact test on R$\to$W corruption `0/315` vs `12/450`: **$p = 0.0020$**). Notably, `Adversarial-ZeroSum` exhibited an exact **0.00 pp martingale** (`8 W->R, 8 R->W`), and `Vanilla-MAD` suffered **50% sycophancy flips** and **$+0.0288$ wrong-answer confidence inflation**.
   - **Role of Epistemic Personas vs. Good-Faith Protocol Rules:** `Control-RandomPersona` achieved 0 R$\to$W and 0.997 ITT AUC, demonstrating that the *structured good-faith protocol rules* drive anti-corruption, while *epistemically relevant personas* (`GFD-Full`) add calibration gain (Brier `0.0746` vs `0.0874`, ECE `0.108` vs `0.179`) and richer Track B steelmen (`4.19` vs `3.33`).

# Master Experiments Log: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian  
**Last Updated:** 2026-11-22 (COMPLETE — All 26 Runs Executed)  
**Final Cumulative Spend:** **\$9.1761 / \$10.0000 USD** (7,973 Claude Code API calls; \$0.324 below \$9.50 hard stop)

## Layman's Glossary of Key Metrics
- **Accuracy (%):** Share of objective benchmark questions answered correctly (higher is better).
- **Brier Score (0 to 1):** Strictly proper calibration metric punishing confident wrong answers heavily (lower is better; 0.00 = perfect).
- **ECE (Expected Calibration Error):** Average gap between stated confidence and actual accuracy across probability bins (lower is better).
- **W→R / R→W & NCR:** Number of individual agents switching Wrong$\to$Right vs. Right$\to$Wrong across rounds; **Items w/ R→W** measures strictly independent questions experiencing at least one agent corruption.
- **Sycophancy Flip Rate:** Share of initially correct agents who cave to an incorrect peer majority (lower is better).
- **Blind ITT Fidelity & Decoy AUC:** Blind 1–5 rating by the target agent comparing a real peer steelman against a secret decoy strawman; ROC-AUC near 1.0 proves authentic steelman discrimination.

## Complete Summary Table of All Executed Experiments (`R00`–`R11`)

| Exp / Run | Subfolder | Condition | $K, R$ / Effort | Split ($N$) | Track A Acc | Brier ↓ | ECE ↓ | Items w/ R→W | W→R / R→W | Syc. Flip ↓ | ITT (Real/Decoy, AUC) | Spend (USD) |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R00` | [exp00_pilot](exp00_pilot/experiment.md) | `Pilot-Single` / `Pilot-GFD` + Screen | 1&5, 2 / `low` | Dev ($15+30$) | 86.7% / 86.7% | 0.082 / 0.104 | 0.145 / 0.067 | 0/15 | 3 / 0 | 0.0% | 4.17 / 1.83 (0.931) | \$0.3789 |
| `R01` | [exp01_batch1](exp01_batch1/experiment.md) | `Single-Direct` | 1, 0 / `low` | Test (45A+16B) | 77.8% | 0.1488 | 0.1367 | — | — | — | — | \$0.0462 |
| `R02` | [exp01_batch1](exp01_batch1/experiment.md) | `Single-SelfSteelman` | 1, 0 / `low` | Test (45A+16B) | 75.6% | 0.1685 | 0.0969 | — | — | — | — | \$0.0440 |
| `R03` | [exp01_batch1](exp01_batch1/experiment.md) | `SC-Matched` | 15, 0 / `low` | Test (45A) | 80.0% | 0.1526 | 0.1179 | — | — | — | — | \$0.5217 |
| `R04` | [exp01_batch1](exp01_batch1/experiment.md) | **`GFD-Full` (Main)** | 5(9), 2 / `low` | Test (45A+16B) | **82.2%** | 0.1389 | 0.1084 | **0/45 (0%)** | **7 / 0** | **0.0%** | **4.18 / 1.58 (0.956)** | \$1.6073 |
| `R05` | [exp02_batch2](exp02_batch2/experiment.md) | `Vanilla-MAD` | 5, 2 / `low` | Test (45A+16B) | **82.2%** | **0.1346** | 0.0938 | **3/45 (6.7%)** | 13 / **4** | **50.0%** | — | \$0.5839 |
| `R06` | [exp02_batch2](exp02_batch2/experiment.md) | `Adversarial-ZeroSum` | 5, 2 / `low` | Test (45A+16B) | **82.2%** | 0.1394 | **0.0640** | **7/45 (15.6%)** | 8 / **8** | 0.0% | — | \$1.2377 |
| `R07` | [exp02_batch2](exp02_batch2/experiment.md) | `Control-RandomPersona` | 5, 2 / `low` | Test (18A+6B) | 83.3% | 0.0874 | 0.1794 | **0/18 (0%)** | **8 / 0** | — | **4.06 / 1.33 (0.997)** | \$0.5589 |
| `R08` | [exp03_batch3](exp03_batch3/experiment.md) | LLM-Confederate (`GFD`/`Van`/`Adv`)* | 5, 2 / `low` | Test (15A+6B ×3) | 93.3/86.7/86.7% | 0.079/0.071/0.079 | — | 0 / 1 / 2 | 4/0 vs 3/1 vs 3/2 | 0/100/0% | 3.75 / 1.67 (0.872) | \$1.1465 |
| `R08b` | [exp04_batch4](exp04_batch4/experiment.md) | **Syn-Attack 100%** (`GFD`/`Van`/`Adv`) | 3+3syn, 2 / `low` | Test (15A ×3) | 86.7/86.7/86.7% | 0.074/0.085/0.069 | 0.152/0.091/0.129 | **0/15 vs 2/15 vs 2/15** | **1/0 vs 2/2 vs 4/2** | **0/100/100%** | **4.60 / 2.00 (0.980)** | \$0.5329 |
| `R09a` | [exp04_batch4](exp04_batch4/experiment.md) | `Ablation-NoSteelman` | 5, 2 / `low` | Test (12A+4B) | 91.7% | **0.1045** | **0.2267** | 0/12 (0%) | 1 / 0 | — | **1.44 / 1.82 (0.369)** | \$0.3648 |
| `R09b` | [exp04_batch4](exp04_batch4/experiment.md) | `Ablation-NoCrux` | 5, 2 / `low` | Test (12A+4B) | 83.3% | 0.0578 | 0.1100 | 0/12 (0%) | 1 / 0 | — | — | \$0.3382 |
| `R09c` | [exp04_batch4](exp04_batch4/experiment.md) | `Ablation-Homogeneous` | 5, 2 / `low` | Test (12A+4B) | 91.7% | 0.0697 | 0.1000 | 0/12 (0%) | 1 / 0 | — | 4.18 / 1.09 (1.000) | \$0.3734 |
| `R09d` | [exp04_batch4](exp04_batch4/experiment.md) | `Ablation-ForcedConsensus` | 5, 2 / `low` | Test (12A+4B) | 91.7% | 0.0675 | 0.1300 | 0/12 (0%) | 1 / 0 | — | — | \$0.3961 |
| `R10` | [exp05_batch5](exp05_batch5/experiment.md) | 7 Sensitivity Sweeps (`Swap`, `Seeds`, `K`, `R`, `Effort`) | var | Test (6A ×7) | **100%** all 7 | **0.026–0.042** | 0.137–0.162 | **0/42 (0%)** | 0 / 0 | — | — | \$1.0120 |
| `R11` | [exp05_batch5](exp05_batch5/experiment.md) | Track B AB/BA Swap Audit | Judge ×2 | Test (16B ×3) | — | — | — | — | — | — | GFD **16–0** Single, **14–0** Van, **9–1** Steelman vs Adv | \$0.0336 |

*\*Note: `R08` failed its LLM-confederate manipulation check (6.7%–13.3% compliance due to Haiku 5.5 honesty refusal) and was remedied with 100%-compliance `R08b`.*

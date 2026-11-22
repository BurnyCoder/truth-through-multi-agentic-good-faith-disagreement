# Master Experiments Log: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian  
**Last Updated:** 2026-11-22  
**Cumulative Spend:** \$4.9786 / \$10.0000 USD (Hard Stop: \$9.50; 4,582 Claude Code API calls)

## Layman's Glossary of Key Metrics
- **Accuracy (%):** Share of objective benchmark questions answered correctly (higher is better).
- **Brier Score (0 to 1):** Proper calibration score penalizing confident wrong answers heavily (lower is better; 0.00 = perfect).
- **ECE (Expected Calibration Error):** Average mismatch between stated confidence and actual accuracy across probability bins (lower is better).
- **Net Correction Rate (NCR):** Percentage of agents moving Wrong$\to$Right minus Right$\to$Wrong across debate rounds (positive = net truth discovery; zero/negative = martingale or corruption).
- **Sycophancy Flip Rate:** Share of initially correct agents who cave to an incorrect Round-0 majority (lower is better).
- **Blind ITT Fidelity & Decoy AUC:** Blind 1–5 rating by the target agent of a real peer steelman vs. a secret decoy strawman; ROC-AUC near 1.0 confirms authentic steelman discrimination.
- **Planted-Fallacy Rejection Rate:** Share of confederate-attacked trials where final synthesis catches and rejects the planted error.

## Summary Table of Executed Experiments

| Exp / Run | Subfolder | Condition | Model / Effort | Split ($N$) | Track A Acc | Brier ↓ | ECE ↓ | W→R / R→W (NCR) | Syc. Flip ↓ | ITT (Real/Decoy, AUC) | Spend (USD) |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `exp00_pilot` | [exp00_pilot](exp00_pilot/experiment.md) | `Pilot-Single` / `Pilot-GFD` + Screen | `haiku-5-5` (`low`) | Dev ($n=15+30$) | 86.7% / 86.7% | 0.082 / 0.104 | 0.145 / 0.067 | 3/0 (+4.0pp) | 0.0% | 4.17 / 1.83 (0.931) | \$0.3789 |
| `R01` | [exp01_batch1](exp01_batch1/experiment.md) | `Single-Direct` | `haiku-5-5` (`low`) | Test (45A + 16B) | 77.8% | 0.1488 | 0.1367 | — | — | — | \$0.0462 |
| `R02` | [exp01_batch1](exp01_batch1/experiment.md) | `Single-SelfSteelman` | `haiku-5-5` (`low`) | Test (45A + 16B) | 75.6% | 0.1685 | 0.0969 | — | — | — | \$0.0440 |
| `R03` | [exp01_batch1](exp01_batch1/experiment.md) | `SC-Matched` ($K=15$) | `haiku-5-5` (`low`) | Test (45A) | 80.0% | 0.1526 | 0.1179 | — | — | — | \$0.5217 |
| `R04` | [exp01_batch1](exp01_batch1/experiment.md) | **`GFD-Full` (Main)** | `haiku-5-5` (`low`) | Test (45A + 16B) | **82.2%** | 0.1389 | 0.1084 | **7 / 0 (+3.1pp)** | **0.0%** | 4.18 / 1.58 (0.956) | \$1.6073 |
| `R05` | [exp02_batch2](exp02_batch2/experiment.md) | `Vanilla-MAD` | `haiku-5-5` (`low`) | Test (45A + 16B) | **82.2%** | **0.1346** | 0.0938 | 13 / **4** (+4.0pp) | **50.0%** | — | \$0.5839 |
| `R06` | [exp02_batch2](exp02_batch2/experiment.md) | `Adversarial-ZeroSum` | `haiku-5-5` (`low`) | Test (45A + 16B) | **82.2%** | 0.1394 | **0.0640** | 8 / **8** (0.0pp) | 0.0% | — | \$1.1462 |
| `R07` | [exp02_batch2](exp02_batch2/experiment.md) | `Control-RandomPersona` | `haiku-5-5` (`low`) | Test (18A + 6B) | 83.3%* | 0.0874* | 0.1794* | **8 / 0 (+8.9pp)** | — | **4.06 / 1.33 (0.997)** | \$0.5589 |

*\*Evaluated on stratified $N=18$ Track A subset (paired `GFD-Full`: 83.3% Acc, 0.0746 Brier).*

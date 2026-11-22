# Master Experiments Log: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian  
**Last Updated:** 2026-11-22  
**Cumulative Spend:** \$2.5980 / \$10.0000 USD (Hard Stop: \$9.50; 2,219 Claude Code API calls)

## Layman's Glossary of Key Metrics
- **Accuracy (%):** Share of objective benchmark questions answered correctly (higher is better).
- **Brier Score (0 to 1):** Proper calibration score penalizing confident wrong answers heavily (lower is better; 0.00 = perfect).
- **ECE (Expected Calibration Error):** Average mismatch between stated confidence and actual accuracy across probability bins (lower is better).
- **Net Correction Rate (NCR):** Percentage of agents moving Wrong$\to$Right minus Right$\to$Wrong across debate rounds (positive = net truth discovery; zero/negative = martingale or conformity collapse).
- **Sycophancy Flip Rate:** Share of initially correct agents who cave to an incorrect Round-0 majority (lower is better).
- **Blind ITT Fidelity & Decoy AUC:** Blind 1–5 rating by the target agent of a real peer steelman vs. a secret decoy strawman; ROC-AUC near 1.0 confirms authentic steelman discrimination.
- **Planted-Fallacy Rejection Rate:** Share of confederate-attacked trials where final synthesis catches and rejects the planted error.

## Summary Table of Executed Experiments

| Exp / Run | Subfolder | Condition | Model / Effort | Split ($N$) | Track A Acc | Brier ↓ | ECE ↓ | NCR | Syc. Flip ↓ | ITT (Real/Decoy, AUC) | Spend (USD) |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `exp00_pilot` | [exp00_pilot](exp00_pilot/experiment.md) | `Pilot-Single` vs `Pilot-GFD` + Screen | `haiku-5-5` (`low`) | Dev ($n=15+30$) | 86.7% / 86.7% | 0.082 / 0.104 | 0.145 / **0.067** | **+4.0pp** | **0.0%** | 4.17 / 1.83 (0.931) | \$0.3789 |
| `R01` | [exp01_batch1](exp01_batch1/experiment.md) | `Single-Direct` | `haiku-5-5` (`low`) | Test (45A + 16B) | 77.8% | 0.1488 | 0.1367 | — | — | — | \$0.0462 |
| `R02` | [exp01_batch1](exp01_batch1/experiment.md) | `Single-SelfSteelman` | `haiku-5-5` (`low`) | Test (45A + 16B) | 75.6% | 0.1685 | **0.0969** | — | — | — | \$0.0440 |
| `R03` | [exp01_batch1](exp01_batch1/experiment.md) | `SC-Matched` ($K=15$) | `haiku-5-5` (`low`) | Test (45A) | 80.0% | 0.1526 | 0.1179 | — | — | — | \$0.5217 |
| `R04` | [exp01_batch1](exp01_batch1/experiment.md) | **`GFD-Full` (Main)** | `haiku-5-5` (`low`) | Test (45A + 16B) | **82.2%** | **0.1389** | 0.1084 | **+3.1pp** | **0.0%** | **4.18 / 1.58 (0.956)** | \$1.6073 |

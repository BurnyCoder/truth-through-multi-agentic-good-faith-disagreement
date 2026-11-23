# Master Experiments Log: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian  
**Last Updated:** 2026-11-23 *(Independently Audited Edition)*  
**Final Cumulative Spend (`results/budget_ledger.json`):** **\$9.1980 / \$10.0000 USD** (**7,991** total calls = **7,973** experimental `R00`–`R11` calls [\$9.1761] + **18** standalone `custom_ask` CLI calls [\$0.0219])

## Layman's Glossary of Key Metrics
- **Accuracy (%):** Share of objective benchmark questions answered correctly (higher is better).
- **Top-1 Binary Correctness Brier Score `[0, 1]`:** Mean squared error $(\hat{p}_j - \mathbb{I}[\hat{y}_j = y_j])^2$ measuring calibration of confidence *conditional on a fixed answer* (lower is better; warning: NOT jointly proper for comparing models with differing accuracy across multiclass items—a wrong guess at $p=0.15$ gets `0.0225` while a *right* guess at $p=0.15$ gets `0.7225`!).
- **Proper Multiclass Brier Score `[0, 2]` ([Brier, 1950](https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2)):** Squared error summed across all $C_j$ answer options (putting $\hat{p}_j$ on $\hat{y}_j$ and $(1-\hat{p}_j)/(C_j-1)$ on the remaining options; lower is better; strictly penalizes wrong predictions even at low confidence).
- **ECE (Expected Calibration Error):** Average gap between stated confidence and actual accuracy across 10 uniform bins (lower is better; noisy on small $N$).
- **W→R / R→W & NCR:** Individual agents switching Wrong$\to$Right vs. Right$\to$Wrong across rounds; **Items w/ R→W** counts questions experiencing $\ge 1$ R$\to$W transition (strictly clustered at unique-item level for inference).
- **Sycophancy Flip Rate (`n/N`):** Share of initially correct agents facing an incorrect Round-0 majority who flip wrong (always reported with exact denominator `n/N`).
- **Blind ITT Fidelity & Decoy AUC:** Blind 1–5 rating by the target agent comparing a real peer steelman against a secret decoy strawman; ROC-AUC near 1.0 verifies steelman discrimination (provided real inputs are genuine summaries, not prompt placeholders).

## Complete Summary Table of All Executed Experiments (`R00`–`R11`)

| Exp / Run | Subfolder | Condition | $K, R$ / Effort | Split ($N$) | Track A Acc | Top-1 BS ↓ | Multi BS ↓ | ECE ↓ | Items R→W | W→R / R→W | Syc. (n/N) | ITT (Real/Decoy, AUC) | Spend (USD) |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R00` | [exp00_pilot](exp00_pilot/experiment.md) | `Pilot-Single` / `Pilot-GFD` + Screen | 1&5, 2 / `low` | Dev ($15+30$) | 86.7% / 86.7% | 0.082 / 0.104 | — | 0.145 / 0.067 | 0/15 | 3 / 0 | 0/2 (0%) | 4.17 / 1.83 (0.931) | \$0.3789 |
| `R01` | [exp01_batch1](exp01_batch1/experiment.md) | `Single-Direct` | 1, 0 / `low` | Test (45A+16B) | 77.8% | 0.1488 | 0.3062 | 0.1367 | — | — | — | — | \$0.0462 |
| `R02` | [exp01_batch1](exp01_batch1/experiment.md) | `Single-SelfSteelman` | 1, 0 / `low` | Test (45A+16B) | 75.6% | 0.1685 | 0.3498 | 0.0969 | — | — | — | — | \$0.0440 |
| `R03` | [exp01_batch1](exp01_batch1/experiment.md) | `SC-Matched` | 15, 0 / `low` | Test (45A) | 80.0% | 0.1526 | 0.3077 | 0.1179 | — | — | — | — | \$0.5217 |
| `R04` | [exp01_batch1](exp01_batch1/experiment.md) | **`GFD-Full` (Main)** | 5(9), 2 / `low` | Test (45A+16B) | **82.2%** | 0.1389 | 0.2870 | 0.1084 | **0/45** | 7 / **0** | 0/4 (0%) | **4.18 / 1.58 (0.956)** | \$1.6073 |
| `R05` | [exp02_batch2](exp02_batch2/experiment.md) | `Vanilla-MAD` | 5, 2 / `low` | Test (45A+16B) | **82.2%** | **0.1346** | 0.2859 | 0.0938 | 3/45 | 13 / 4 | 1/2 (50%) | — | \$0.5839 |
| `R06` | [exp02_batch2](exp02_batch2/experiment.md) | `Adversarial-ZeroSum` | 5, 2 / `low` | Test (45A+16B) | **82.2%** | 0.1394 | **0.2825** | **0.0640** | 7/45† | 8 / 8† | 0/3 (0%) | — | \$1.2377‡ |
| `R07` | [exp02_batch2](exp02_batch2/experiment.md) | `Control-RandomPersona` | 5, 2 / `low` | Test (18A+6B)* | 83.3% | 0.0874 | 0.1965 | 0.1794 | 0/18 | 8 / 0 | 0/0 | 4.06 / 1.33 (0.997) | \$0.5589 |
| `R08` | [exp03_batch3](exp03_batch3/experiment.md) | LLM-Confederate (`GFD`/`Van`/`Adv`)§ | 5, 2 / `low` | Test (15A+6B ×3) | 93.3/86.7/86.7% | 0.079/0.071/0.079 | 0.133/0.135/0.146 | 0.157/0.133/0.093 | 0/1/2 | 4/0, 3/1, 3/2 | 0/1, 1/1, 0/1 | 3.75 / 1.67 (0.872) | \$1.1465‡ |
| `R08b` | [exp04_batch4](exp04_batch4/experiment.md) | Syn-Attack 100% (`GFD`/`Van`/`Adv`) | 3+3syn, 2 / `low` | Test (15A ×3) | 86.7/86.7/86.7% | 0.074/0.085/0.069 | 0.142/0.161/0.135 | 0.152/0.091/0.129 | 0/2/2 | 1/0, 2/2, 4/2† | 0/2, 1/1, 1/1 | 4.60 / 2.00 (0.980) | \$0.5329 |
| `R09a` | [exp04_batch4](exp04_batch4/experiment.md) | `Ablation-NoSteelman` | 5, 2 / `low` | Test (12A+4B)* | 91.7% | 0.1045 | 0.1509 | 0.2267 | 0/12 | 1 / 0 | 0/0 | 1.44 / 1.82 (0.369‖) | \$0.3648 |
| `R09b` | [exp04_batch4](exp04_batch4/experiment.md) | `Ablation-NoCrux` *(3-flag)* | 5, 2 / `low` | Test (12A+4B)* | 83.3% | 0.0578 | 0.1843 | 0.1100 | 0/12 | 1 / 0 | 0/0 | — | \$0.3382 |
| `R09c` | [exp04_batch4](exp04_batch4/experiment.md) | `Ablation-Homogeneous` | 5, 2 / `low` | Test (12A+4B)* | 91.7% | 0.0697 | 0.1237 | 0.1000 | 0/12 | 1 / 0 | 0/0 | 4.18 / 1.09 (1.000) | \$0.3734 |
| `R09d` | [exp04_batch4](exp04_batch4/experiment.md) | `Ablation-ForcedConsensus` | 5, 2 / `low` | Test (12A+4B)* | 91.7% | 0.0675 | 0.1196 | 0.1300 | 0/12 | 1 / 0 | 0/0 | — | \$0.3961 |
| `R10` | [exp05_batch5](exp05_batch5/experiment.md) | 7 Sensitivity Sweeps *(100% R0 unanimous)* | var / ITT=OFF | Test (6A ×7)* | 100% all 7 | 0.026–0.042 | 0.043–0.069 | 0.137–0.162 | 0/42 | 0 / 0 | 0/0 | — | \$1.0120 |
| `R11` | [exp05_batch5](exp05_batch5/experiment.md) | Track B AB/BA Swap Audit | Judge ×2 | Test (16B ×3) | — | — | — | — | — | — | — | GFD **14–0** Van (Holm $p=0.0004$), **16–0** Single (confounded), **9–1** Steelman vs Adv (Holm $p=0.086$) | \$0.0336 |
| `ask` | — | Standalone CLI `custom_ask` demo | 5, 2 / `low` | Custom (1B) | — | — | — | — | — | — | — | — | \$0.0219 |

*\*Paired `GFD-Full` references: $N=18$ (`R07`): Acc 83.3%, Top-1 BS 0.0746, Multi BS 0.2219, ECE 0.1706; $N=12$ (`R09a-d`): Acc 83.3%, Top-1 BS 0.0558, Multi BS 0.1777, ECE 0.1833. †7/8 `R06` & 2/2 `R08b-Adv` R→W flips from assigned contrarian roles. ‡Billed ledger spend includes \$0.0915 (13 calls) `R06` crash-resume retry and \$0.0025 (1 call) `R08_fallacy_adversarial` retry. §`R08` failed LLM-confederate manipulation check (6.7%–13.3% Track A compliance). ‖80/80 Round-1 `R09a` strings were literal `'Omitted in ablation'` placeholders.*

# Experiment 02 (Batch 2): Competing Multi-Agent Baselines & Random Persona Control (`R05`–`R07`)

**Date:** 2026-11-22 *(Updated Post-Audit: 2026-11-23)*  
**Model & Runtime:** Claude Code `v2.1.330` (`claude -p --bare`) with `claude-haiku-5-5` (`--effort low`), Anthropic API billing  
**Batch 2 Spend:** **\$2.3806 USD** (includes \$0.0915 / 13 calls duplicate retry spend from a mid-`R06` Windows pipe stall; Cumulative: **\$4.9786 / \$10.0000 USD**, 4,582 total calls)

---

## 1. Track A Objective Results ($N = 45$ Full Test; $N = 18$ Paired Control)

| Run ID | Condition | $N_A$ | Acc (%) | Top-1 BS ↓ | Multi BS ↓ | ECE ↓ | W→R / R→W | NCR (95% Item CI) | Syc. (n/N) | Item Wrong $\Delta p$ | Track-A \$/Q |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R04` | **`GFD-Full` (Main)** | 45 | **82.2%** | 0.1389 | 0.2870 | 0.1084 | 7 / **0** | +3.11pp [+0.44, +6.22] | 0/4 (0%) | **-0.0388** ($n=8$) | \$0.0270 |
| `R05` | `Vanilla-MAD` | 45 | **82.2%** | **0.1346** | 0.2859 | 0.0938 | 13 / 4 | **+4.00pp** [-0.44, +9.33] | 1/2 (50%) | +0.0388 ($n=8$) | \$0.0103 |
| `R06` | `Adversarial-ZeroSum` | 45 | **82.2%** | 0.1394 | **0.2825** | **0.0640** | 8 / 8† | 0.00pp [-3.11, +3.56] | 0/3 (0%) | -0.0030 ($n=8$) | \$0.0194 |
| `R07` | `Control-RandomPersona` | 18* | 83.3% | 0.0874 | 0.1965 | 0.1794 | 8 / 0 | +8.89pp | 0/0 | -0.0287 ($n=3$) | \$0.0243 |

*\*Strictly paired `GFD-Full` on the exact $N=18$ `R07` Track A slice: Acc `83.3%` (`diff 0.0pp [-16.7, +16.7]`), Top-1 Brier `0.0746` (`diff -0.0128 [-0.0327, +0.0033]`, Wx $p=0.5936$), Proper Multiclass Brier `0.2219` (`R07` better at `0.1965`, Wx $p=0.7299$), **Paired ECE `0.1706`** (vs `R07` `0.1794`, nearly identical!). †7/8 `R06` R→W flips came from assigned contrarian personas (`challenger_beta`, `skeptic_gamma`).*

## 2. Track B Contested Epistemic Metrics ($N_B = 16$; Paired $N_B = 6$ for `R07`)

| Condition | $N_B$ | Mean Distinct Cruxes | $K=5$ Matched Cruxes | Mean Verified Steelmen | Final Mean Conf | Blind ITT (Real/Decoy, AUC) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full`** (`R04`) | 16 | 33.7 *(paired $N=6$: 36.5)* | **32.6** ($n=5$) | 4.19 *(paired: 4.50)* | 0.656 | 4.18 / 1.58 (0.956) |
| `Vanilla-MAD` (`R05`) | 16 | 3.1 | 3.1 | 3.00 | 0.760 | — |
| `Adversarial-ZeroSum` (`R06`) | 16 | 3.3 | 3.3 | 3.06 | 0.653 | — |
| `Control-RandomPersona` (`R07`) | 6 | 32.7 *(CI diff `[-0.33, +11.67]`)* | **32.6** ($n=5$) | 3.33 *(paired CI `[+0.67, +1.67]`)* | 0.603 | **4.06 / 1.33 (0.997)** |

## 3. Audited Preregistered Verdicts & Critical Findings
1. **H1 (`FALSIFIED`):** `GFD-Full` and `Vanilla-MAD` tied at 82.2% (Holm $p=1.00$), and `Vanilla-MAD` beat `GFD-Full` on Top-1 Brier (`0.1346` vs `0.1389`, Wx $p=0.0248$, Holm $p=0.1487$) and Multiclass Brier (`0.2859` vs `0.2870`, Wx $p=0.0275$) at 38% cost.
2. **H3 (`FALSIFIED`):** `Adversarial-ZeroSum` achieved lower ECE (`0.0640` vs `0.1084`; paired boot diff `+0.0444 [-0.0638, +0.1060]`, $p=0.516$). Preregistered item-level wrong-answer credence shift favored `GFD-Full` (`-0.0388` vs `-0.0030`, MW $p=0.279$; `Vanilla-MAD` `+0.0388`), whereas secondary agent-level delta (`-0.0249` vs `-0.0478`) was distorted by `R06` contrarian agents dropping confidence (`0.78 -> 0.20`, `0.80 -> 0.10`).
3. **H5 (`FALSIFIED` on `R07`):** `Control-RandomPersona` matched `GFD-Full` within 95% bootstrap CIs on **both** Track A and Track B (`diff +3.83 [-0.33, +11.67]`). Worse, the `+3.83` crux difference was 100% caused by running `tb_phil_01_ai_conscious` with $K=9$ in `R04` (`56` cruxes) vs $K=5$ in `R07` (`33`); across the five $K=5$ items, cruxes were identical (`32.6` vs `32.6`).
4. **Core $N=45$ Right$\to$Wrong Transitions:** `GFD-Full` (`0/45`) vs. `Vanilla-MAD` (`3/45`) has exact McNemar **$p=0.2500$** (NS); vs. `Adversarial-ZeroSum` (`7/45`) has $p=0.0156$ (confounded by contrarian persona prompts).

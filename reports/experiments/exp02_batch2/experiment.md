# Experiment 02 (Batch 2): Competing Multi-Agent Baselines & Random Persona Control (`R05`–`R07`)

**Date:** 2026-11-22 *(Updated Post-Audit: 2026-11-23)*  
**Model & Runtime:** Claude Code `v2.1.330` (`claude -p --bare`) with `claude-haiku-5-5` (`--effort low`), Anthropic API billing  
**Batch 2 Spend:** **\$2.3805 USD** (`\$0.583911 + \$1.237711 + \$0.558924 = \$2.380546`; includes \$0.0915 / **48 extra calls across 7 `R06` items** [35 orphan turns + 13 unlogged calls] from a mid-`R06` Windows pipe stall; Cumulative: **\$4.9786 / \$10.0000 USD**, 4,582 total calls)

---

## 1. Track A Objective Results ($N = 45$ Full Test; $N = 18$ Paired Control)

| Run ID | Condition | $N_A$ | Acc (%) | Top-1 BS ↓ | Imputed Multi BS ↓ | Guo ECE ↓ (`[lo,hi)` / Ad5 / `ECE_sweep`) | Signed Bias | W→R / R→W | NCR (95% Item CI) | Syc. (n/N) | Item Wrong $\Delta p$ | Track-A \$/Q (Tok/Item) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R04` | **`GFD-Full` (Main)** | 45 | **82.2%** | 0.1389 | 0.2870 | 0.1067 (`0.0987` / `0.0920` / `0.0920`) | `-9.20 pp` | 7 / **0** | +3.11pp `[+0.44,+6.22]` *(sign $p=0.125$)* | 0/4 (0%) | **-0.0388** ($n=8$) | \$0.0270 (`132.0K`) |
| `R05` | `Vanilla-MAD` | 45 | **82.2%** | **0.1346** | 0.2859 | **0.0938** (`0.0582` / `0.1083` / **`0.0438`**) | `-3.85 pp` | 13 / 4 | **+4.00pp** `[-0.44,+9.33]` *(sign $p=0.219$)* | 1/2 (50%) | +0.0388 ($n=8$) | \$0.0103 (`46.3K`) |
| `R06` | `Adversarial-ZeroSum` | 45 | **82.2%** | 0.1394 | **0.2825** | 0.1204 (**`0.0547`** / **`0.0436`** / `0.0458`) | `-3.42 pp` | 8 / 8† | 0.00pp `[-3.11,+3.56]` | 0/3 (0%) | -0.0030 ($n=8$) | \$0.0194 (`114.7K`) |
| `R07` | `Control-RandomPersona` | 18* | 83.3% | 0.0874 | 0.1965 | 0.1794 (`0.1439` / `0.1794` / `0.1794`) | `-2.94 pp` | 8 / 0 | +8.89pp *(sign $p=0.500$)* | 0/0 | -0.0287 ($n=3$) | \$0.0243 (`120.7K`) |

*\*Strictly paired `GFD-Full` on the exact $N=18$ `R07` Track A slice: Acc `83.3%` (`diff 0.0pp [-16.7, +16.7]`), Top-1 Brier `0.0746` (`diff -0.0128 [-0.0327, +0.0033]`, Wx $p=0.5936$), Imputed Multiclass Brier `0.2219` (`R07` better at `0.1965`, Wx $p=0.7299$), **Paired Guo ECE `0.1706`** (vs `R07` `0.1794`, paired label-swap perm $p=0.8369$; exact `[lo,hi)` `0.0994` vs `0.1439`; Roelofs `ECE_sweep` `0.1183` vs `0.1794`). †7/8 `R06` R→W flips came from assigned contrarian personas (`challenger_beta`, `skeptic_gamma`).*

### Full Core $N=45$ Per-Benchmark Parity Check (`R04` vs. `R05` vs. `R06`)
- **`MuSR` ($n=15$):** `Vanilla-MAD` tied `GFD-Full` at **80.0%** with better Top-1 (`0.1686` vs. `0.1908`) and Imputed Multiclass Brier (`0.3414` vs. `0.3751`); `Adversarial-ZeroSum` scored `73.3%` (`0.1696` / `0.3718`).
- **`SuperGPQA-Hard` ($n=15$):** `Adversarial-ZeroSum` tied `SC-Matched` at **86.7%** (Imputed Multi BS `0.2943` vs. `0.2619`), beating both `GFD-Full` (`80.0%`, `0.3571`) and `Vanilla-MAD` (`80.0%`, `0.3425`).
- **`BBH` ($n=15$):** All six core protocols tied at **86.7%** (`GFD-Full` lowest Brier `0.0645` / `0.1290`).

## 2. Track B Contested Epistemic Metrics ($N_B = 16$; Paired $N_B = 6$ for `R07`)

| Condition | $N_B$ | Pooled Round+Synth Cruxes* | $K=5$ Matched Pooled | **Apples-to-Apples Synth-Only Cruxes** | Mean Verified Steelmen | Final Mean Conf | Blind ITT (Real/Decoy, AUC / Within-Rater, Rated) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full`** (`R04`) | 16 | 33.69 *(paired $N=6$: 36.50)* | **32.6** ($n=5$) | **3.81** *(paired: 4.00)* | 4.19 *(paired: 4.50)* | 0.656 | 4.18 / 1.58 (0.956 / 96.7%, `44/61`) |
| `Vanilla-MAD` (`R05`) | 16 | 3.06 | 3.07 | 3.06 | 3.00 | 0.760 | — |
| `Adversarial-ZeroSum` (`R06`) | 16 | 3.25 | 3.27 | 3.25 | 3.06 | 0.653 | — |
| `Control-RandomPersona` (`R07`) | 6 | 32.67 *(CI diff `[-0.33, +11.67]`)* | **32.6** ($n=5$) | **3.67** *(CI diff `[0.00, +0.67]`)* | 3.33 *(paired CI `[+0.67, +1.67]`)* | 0.603 | **4.06 / 1.33 (0.997 / 100%, `18/24`)** |

*\*Audit Note: The ~10× gap in pooled cruxes (`33.69` vs `3.06`) is a schema artifact because only GFD-family round turns emit `identified_cruxes`, whereas `Vanilla-MAD` and `Adversarial-ZeroSum` emit cruxes only at synthesis. Apples-to-apples synthesizer-only `load_bearing_cruxes` are `3.81` vs `3.06` vs `3.25`. On Blind ITT, raw-log forensics (`review_05_independent_audit.md`) verified that **100%** of items received decoy LLM calls (`62` billed in `R04`, `24` in `R07`; `0` decoy texts archived in `turns.jsonl` pre-patch), and unanimous items were **not** skipped (`27/39` unanimous rated in `R04`, `12/16` in `R07`); all `17` missing items in `R04` (`12` unan + `5` dis) and `6` missing in `R07` (`4` unan + `2` dis) were Round-2 empty-list schema omissions (`incoming_steelman_ratings: []`). Within-rater paired win rates: `R04` `96.7%` (`43W/1T/1L`, Wx $p=8.8\times 10^{-9}$), `R07` `100.0%` (`18/18`, Wx $p=0.00011$).*

## 3. Audited Preregistered Verdicts & Critical Findings
1. **H1 (`FALSIFIED`):** `GFD-Full` and `Vanilla-MAD` tied at 82.2% (Holm $p=1.00$), and `Vanilla-MAD` beat `GFD-Full` on Top-1 Brier (`0.1346` vs `0.1389`, `31/40` non-tied wins, sign $p=0.0007$, Wx $p=0.0248$, Holm $p=0.1487$) and Imputed Multiclass Brier (`0.2859` vs `0.2870`, Wx $p=0.0275$) at 38% USD and 35% cache-inclusive token cost. (Alternative `R05` aggregator `r2_panel_prob_of_winner` reaches `0.1317` Top-1 / `0.2838` Imputed Multi BS.)
2. **H3 (`FALSIFIED`):** Under canonical Guo (2017) right-closed ECE, `GFD-Full` (`0.1067`) vs. `Adversarial-ZeroSum` (`0.1204`) is pure noise ($\Delta = -0.0138$ `[-0.1098, +0.0576]`, paired label-swap permutation **$p=0.6837$**, exact under sharp conditional exchangeability $H_0^{\text{exch}}$, [Chung & Romano 2013](https://arxiv.org/abs/1304.5939)), reversing sign under exact `[lo, hi)` (`0.0987` vs `0.0547`, perm $p=0.1434$), Nixon 5-bin adaptive ECE (`0.0920` vs `0.0436`), and true Roelofs `ECE_sweep` (`0.0920 [b=4]` vs `0.0458 [b=3]`; `Vanilla-MAD` `0.0438 [b=4]`) because `GFD-Full` was systematically underconfident (`-9.20 pp` vs `-3.42 pp`). Preregistered item-level wrong-answer credence shift favored `GFD-Full` (`-0.0388` vs `-0.0030`, MW $p=0.279$; `Vanilla-MAD` `+0.0388`), while collider-free checks confirm null vs. Adversarial (unconditional all-$N=45$ shift `-0.0059` vs `+0.0215`, Wx $p=0.0587$; shared wrong $n=7$ `-0.0294` vs `-0.0029`, Wx $p=0.4688$; vs. `Vanilla-MAD` `+0.0434` all-$N$ Wx $p=3.7\times 10^{-6}$, `+0.0414` shared-wrong $n=8$ Wx $p=0.0156$).
3. **H5 (`FALSIFIED` on `R07`):** `Control-RandomPersona` matched `GFD-Full` within 95% bootstrap CIs on **both** Track A and Track B (`diff +3.83 [-0.33, +11.67]`). Worse, the `+3.83` pooled crux gap came 100% from running `tb_phil_01_ai_conscious` with $K=9$ in `R04` (`56` cruxes) vs $K=5$ in `R07` (`33`); across the five $K=5$ items, pooled cruxes were identical (`32.6` vs `32.6`), and synth-only cruxes were `4.00` vs `3.67`.
4. **Core $N=45$ Right$\to$Wrong Transitions:** `GFD-Full` (`0/45`) vs. `Vanilla-MAD` (`3/45`) has exact McNemar **$p=0.2500$** (NS); vs. `Adversarial-ZeroSum` (`7/45`) has $p=0.0156$ (confounded by contrarian persona prompts).

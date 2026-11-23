# Truth Through Good-Faith Disagreement (TGFD)

> **Status:** *Complete Preregistered & Independently Audited Open-Science Study (2026-11-23) — 26 Experimental Runs (7,973 API calls, **\$9.1761**) + 18 Standalone CLI Calls (**\$0.0219**) = **7,991 Total Ledger Calls (\$9.1980 / \$10.0000 USD; 46.69M Total Tokens incl. 33.92M Cached Input)** on `claude-haiku-5-5`.*  
> **Live Interactive Explorer (GitHub Pages):** https://burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement/  
> **Full Research Paper (PDF):** [reports/paper.pdf](reports/paper.pdf) · **Executive Summary:** [reports/summary.md](reports/summary.md)  
> **HuggingFace Dataset Archive:** https://huggingface.co/datasets/BurnyCoder/truth-through-good-faith-disagreement  
> **Preregistration:** [reports/preregistration.md](reports/preregistration.md) · **Independent Scientific Audit:** [review_05_independent_audit.md](reports/reviews/review_05_independent_audit.md)

---

## What Is This Project?

### In Plain Language (Layman's Terms)
When you ask a single AI a difficult or controversial question—like *"Is AI conscious?"* or *"Which AI should I use here?"*—it often gives one smoothed-over answer. Yet 2024–2026 studies showed that putting multiple AIs in a chat room to "debate" can fail in multiple ways: consensus debates suffer from conformity and sycophancy, zero-sum debates can encourage rhetorical posturing, and persona prompting often fails to beat simpler majority voting.

**Truth Through Good-Faith Disagreement (TGFD)** preregistered and rigorously tested a structured protocol inspired by philosophy of science:
- Spawn a diverse panel of agents holding genuinely different beliefs and disciplinary lenses (e.g., **9 perspectives** for *"Is AI conscious?"* and **5 ML paradigms** for *"Which AI should I use here?"*).
- Have each agent commit privately in Round 0 to an answer, confidence, and **falsification conditions** before seeing peers.
- Require **Rapoport Steelmanning** (checked by a **blind Ideological Turing Test** against secret decoy strawmans), **Double Crux** isolation, evidence-gated anti-sycophancy belief updates, and **consensus-free synthesis**.

**Bottom Line (Honest Audited Result):** On `claude-haiku-5-5`, structured good-faith disagreement did **not** beat cheaper baselines (`Vanilla-MAD` or `SC-Matched`) on clean multiple-choice accuracy or Imputed Multiclass Brier calibration (and ranked worst of all 6 core methods on Roelofs' monotonic `ECE_sweep` at `0.0920` due to `-9.20 pp` underconfidence), and **all testable preregistered confirmatory hypotheses (`H1`, `H2`, `H3`, `H5`) were falsified** (with `H4` confounded by an ablation prompt artifact and `H6` untestable on minority survival). Its genuine, reproducible value lay in **validated blind ITT steelman discrimination across both unanimous (`27/39` rated) and disagreeing (`17/22` rated) items (`R04` pooled `AUC = 0.956`, 95% cluster-boot CI `[0.911, 0.991]`; within-rater paired win rate `96.7%`, item Wilcoxon $p=8.8\times 10^{-9}$)**, **0% net Round-0$\to$Final-Round Right$\to$Wrong agent flips across all 15 GFD test runs** (with 1 transient Round-1 reversal in `R08b` that recovered in Round 2 and 1 intermediate `R1->R2` reversion on `musr_mm_0153` in `R04`; an exploratory signal not yet statistically significant against `Vanilla-MAD` alone at $N=45$, $p=0.125$), and **higher-rated calibrated Epistemic Maps on contested open-ended questions (`14–0` over length-matched `Vanilla-MAD`, Holm $m=4$ $p=0.00037$, $m=12$ $p=0.00085$)**.

### In Expert Terms
We preregister, implement, ablate, and independently audit the **Good-Faith Disagreement Protocol (GFDP)**—integrating **Rapoport's Rules** (Rapoport, 1960; Dennett, 2013), **blind Ideological Turing Test (ITT)** verification with decoy-strawman ROC-AUC and within-rater paired controls (Caplan, [2011](https://www.econlib.org/archives/2011/06/the_ideological_turing_test.html)), **Double Crux** isolation (Sabien / CFAR, [2017](https://www.lesswrong.com/posts/exa5kmvopeRyfJgCy/double-crux-a-strategy-for-resolving-disagreement); Jiang et al., [arXiv:2607.01251](https://arxiv.org/abs/2607.01251)), **falsification-gated anti-sycophancy updates**, and **consensus-free trajectory synthesis** (Cui et al., [arXiv:2509.11035](https://arxiv.org/abs/2509.11035))—executed via **Claude Code CLI (`claude -p --bare`)** with **Claude Haiku 5.5 (`claude-haiku-5-5`, Anthropic API)** under a hard **\$10.00 USD ceiling**, evaluated with Top-1 binary Brier, **Imputed Multiclass Brier** (based on [Brier, 1950](https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2); [Gneiting & Raftery, 2007](https://doi.org/10.1198/016214506000001437); exact closed form $\frac{C_j}{C_j-1}(\hat{p}_j - y_j)^2 + \frac{C_j-2}{C_j-1}(1-y_j)$, strictly proper over coherent $\hat{p}_j \ge 1/C_j$, with `0` incoherent final outputs verified), canonical **Guo et al. (ICML 2017)** exact right-closed ECE ([arXiv:1706.04599](https://arxiv.org/abs/1706.04599)), 5-bin equal-mass adaptive ECE ([Nixon et al., CVPRW 2019, arXiv:1904.01685](https://arxiv.org/abs/1904.01685)), monotonic equal-mass sweep `ECE_sweep` ([Roelofs et al., AISTATS 2022, arXiv:2012.08668](https://arxiv.org/abs/2012.08668)), and paired label-swap permutation tests under conditional exchangeability ([Chung & Romano, *Annals of Statistics* 2013, arXiv:1304.5939](https://arxiv.org/abs/1304.5939); [Phipson & Smyth, 2010](https://doi.org/10.2202/1544-6115.1585)).

---

## Highlights: Audited Positive, Exploratory & Falsified Results

### Falsified & Negative Results (Strict Preregistered Evaluation)
1. **H1 FALSIFIED — Clean Track A Parity at 2.6× USD / 2.85× Token Cost:** On Core $N=45$, `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` tied identically at **82.2%** (37/45; Holm $p=1.0$). `Vanilla-MAD` edged `GFD-Full` on both Top-1 Brier (**0.1346** vs. **0.1389**, Wilcoxon $p=0.0248$, Holm $p=0.1487$, winning **31/40** non-tied items, exact sign $p=0.0007$) and Imputed Multiclass Brier (**0.2859** vs. **0.2870**, $p=0.0275$) at **38% of the API cost** (\$0.0103 vs. \$0.0270/Q) and **35% of cache-inclusive tokens** (`46.3K` vs. `132.0K`/item), while `Adversarial-ZeroSum` posted the lowest Imputed Multiclass Brier (**0.2825**). Using winner-mean credence instead of 50/50 blending also allows `SC-Matched` (`0.2839`) to beat `GFD-Full` on Imputed Multiclass Brier.
2. **H2 FALSIFIED on Confirmatory Fallacy Rejection & Sparse NCR:** Original `R08` failed its manipulation check because safety-trained Haiku 5.5 refused deceptive confederate prompting on **87%–93% of Track A items** and **100% (0/18) of Track B items** (`17/21` vs. `16/21`, $p=1.00$). Post-hoc 100%-compliance `R08b` (3 real agents + 3 synthetic wrong peers, $N=15$) tied identically at **86.7% (13/15)** across `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` (McNemar $p=1.00$). On clean $N=45$, `GFD-Full`'s Net Correction Rate (**+3.11 pp**, 95% boot CI `[+0.44, +6.22]pp`) had only **4/45 nonzero items** (exact sign $p=0.125$, Wilcoxon $p=0.059$; bootstrap CI anticonservative on sparse data, [Hesterberg 2015](https://arxiv.org/abs/1411.5279)) and trailed `Vanilla-MAD` (**+4.00 pp**, `[-0.44, +9.33]pp`).
3. **H3 FALSIFIED on `claude-haiku-5-5`:** Under canonical Guo et al. (ICML 2017) right-closed ECE (`(lo, hi]`), `GFD-Full` (**0.1067**) vs. `Adversarial-ZeroSum` (**0.1204**) showed no statistically significant reduction ($\Delta = -0.0138$, 95% CI `[-0.1098, +0.0576]`, paired label-swap permutation **$p=0.6837$**, exact under sharp conditional exchangeability $H_0^{\text{exch}}$, [Chung & Romano 2013](https://arxiv.org/abs/1304.5939)), and the sign *reverses* under exact `[lo, hi)` (`0.0987` vs. `0.0547`, perm $p=0.1434$), Nixon 5-bin adaptive ECE (`0.0920` vs. `0.0436`), and true Roelofs `ECE_sweep` (**`0.0920 [b=4]`** — worst of all 6 core runs — vs. **`0.0458 [b=3]`** Adversarial, **`0.0438 [b=4]`** Vanilla, **`0.0322 [b=3]`** Single-Direct) because `GFD-Full` was systematically underconfident (**`-9.20 pp`** signed bias vs. `-3.42 pp` Adversarial and `-3.85 pp` Vanilla). On preregistered *item-level* wrong-answer confidence delta ($n_W=8$), `GFD-Full` (`-0.0388`) was lower than `Adversarial` (`-0.0030`, Mann-Whitney $p=0.279$) and `Vanilla-MAD` (`+0.0388`); collider-free checks confirm null vs. Adversarial (unconditional all-$N=45$ shift `-0.0059` vs `+0.0215`, Wx $p=0.0587$; shared wrong $n=7$: `-0.0294` vs `-0.0029`, Wx $p=0.4688$; vs. `Vanilla-MAD` `+0.0434` all-$N$ Wx $p=3.7\times 10^{-6}$, `+0.0414` shared-wrong $n=8$ Wx $p=0.0156$).
4. **H4 CONFOUNDED / NOT SUPPORTED (Top-1 Brier Artifact & Prompt Placeholder):** Removing the Steelman Gate (`R09a`, $N=12$) explicitly told agents to write `'omitted in ablation'` (`80/80` Round-1 turns), making `R09a`'s ITT drop (`1.44/5`, `11/16` items rated, pooled `AUC=0.369`, complete-rater `9R/9D` pooled `AUC=0.315`, within-rater paired win rate `22.2%` [`1W/2T/6L`, Wx $p=0.281$]) a prompt-compliance artifact. On Track A, `R09a` achieved *higher* accuracy (**91.7%** vs. **83.3%**) and *better* Imputed Multiclass Brier (**0.1509** vs. **0.1777**); its apparent Top-1 Brier degradation (`0.1045` vs. `0.0558`, `5W/3L/4T`, Wilcoxon $p=0.945$) was caused entirely by one item (`sg_90566da05b`) where `R09a` got the answer *right* at `p=0.15` (Top-1 penalty `0.7225`, Imputed Multi BS `0.8028`) while `GFD-Full` got it *wrong* at `p=0.15` (Top-1 penalty `0.0225`, Imputed Multi BS `0.9139`).
5. **H5 FALSIFIED (Matches Ferreira et al., [arXiv:2609.35875](https://arxiv.org/abs/2609.35875)):** `Control-RandomPersona` (`R07`, $N_A=18, N_B=6$) matched `GFD-Full` within 95% bootstrap CIs on **both** Track A (Acc `0.0pp [-16.7, +16.7]`; Top-1 Brier `-0.0128 [-0.0327, +0.0033]`, Wx $p=0.594$; Imputed Multiclass Brier `0.1965` vs. `0.2219`; Guo ECE `0.1794` vs. `0.1706`) and Track B Distinct Cruxes (`36.50` vs. `32.67`, diff `+3.83 [-0.33, +11.67]`). On the five panel-size-matched ($K=5$) Track B items, pooled cruxes were literally identical (`32.6` vs. `32.6`; apples-to-apples synthesizer-only cruxes `4.00` vs. `3.67`; the gap came solely from running `tb_phil_01_ai_conscious` at $K=9$ in `R04` vs. $K=5$ in `R07`).
6. **H6 INCONCLUSIVE / UNTESTABLE & Other Negative Findings:** On strictly paired $N=12$, minority-truth survival was `0/1` (`GFD-Full`) vs. `0/0` (`R09d`, undefined), and `R09d` beat `GFD-Full` on Acc (`91.7%` vs. `83.3%`), paired Guo ECE (`0.1300` vs. `0.1833`), and Imputed Multiclass Brier (`0.1196` vs. `0.1777`). Both `SC-Matched` (**86.7%**, Imputed Multi BS `0.2619`) and `Adversarial-ZeroSum` (**86.7%**, Imputed Multi BS `0.2943`) beat `GFD-Full` (**80.0%**, Imputed Multi BS `0.3571`) on `SuperGPQA-Hard`, and solitary `Single-SelfSteelman` dropped accuracy (**75.6%**) below `Single-Direct` (**77.8%**).

### Verified Process & Exploratory Positive Signals
1. **Validated Blind ITT Steelman Discrimination (Across Both Unanimous & Disagreeing Items):** Raw-log forensics ([`review_05_independent_audit.md`](reports/reviews/review_05_independent_audit.md)) verified that **100%** of items across all 7 ITT runs received decoy-strawman LLM calls (`170` total historical decoy calls billed in `budget_events.jsonl`, though decoy texts were not archived in `turns.jsonl` pre-patch); unanimous items were **not** skipped (`27/39` unanimous rated in `R04`, `12/16` in `R07`, `7/11` in `R09c`), and all **`50/50`** missing ITT items were Round-2 empty-list schema omissions (`incoming_steelman_ratings: []`). Across `GFD-Full` (`44/61`), `Control-RandomPersona` (`18/24`), and `Ablation-Homogeneous` (`11/16`), target agents reliably separated genuine peer steelmans (**4.06–4.18 / 5**, `R04` item-clustered 95% CI `[3.93, 4.40]`) from secret decoy strawmans (**1.09–1.58 / 5**, `R04` `[1.34, 1.84]`; **pooled ROC-AUC = 0.956–1.000**, `R04` CI `[0.911, 0.991]`; **within-rater paired win rates: `R04 96.7%` [`43W/1T/1L`, Wx $p=8.8\times 10^{-9}$], `R07 100%` [`18/18`, Wx $p=0.00011$], `R09c 100%` [`11/11`, Wx $p=0.00098$]**).
2. **Zero Net Round-0$\to$Final-Round Right$\to$Wrong Agent Flips Across All 15 GFD Test Runs (Exploratory):** Zero initially correct agents suffered a net Round-0$\to$Final-Round R$\to$W flip in any GFD-family run (with 1 transient Round-1 reversal in `R08b_synfallacy_gfd`, `musr_mm_0152`, that recovered in Round 2, and 1 intermediate `R1->R2` reversion on `musr_mm_0153` in `R04`): `0/45` unique items vs. `4/45` matched `Vanilla-MAD` across `R04/R08/R08b` [exact McNemar $p=0.125$, not significant; Wilcoxon $p=0.059$] and `8/45` matched `Adversarial-ZeroSum` [$p=0.0078$, heavily confounded because **10/12** adversarial flips across `R06` (`7/8`), `R08` (`1/2`), and `R08b` (`2/2`) came from assigned contrarian roles `challenger_beta` / `skeptic_gamma`]. In `R08b` ($N=15$), item R$\to$W was `0/15` vs. `2/15` in both baselines (McNemar $p=0.500$; sycophancy `0/2` vs. `1/1` excluding synthetic peers, `0/4` vs. `2/2` Vanilla and `1/1` Adversarial including synthetic peers).
3. **Track B Epistemic Maps (`R11`) & `MuSR` Multi-Clue Parity:** On `MuSR` ($n=15$), both `GFD-Full` (**80.0%**, Imputed Multi BS `0.3751`) and `Vanilla-MAD` (**80.0%**, Imputed Multi BS `0.3414`) rose **+13.3 pp** over `Single-Direct`, `Single-SelfSteelman`, and `SC-Matched` (**66.7%**). On Track B AB/BA swap-controlled audits ($N=16$, same-family judge), `GFD-Full` beat length-matched `Vanilla-MAD` (1,600 chars each; mild Response-B tilt `14:18`) **14–0** overall (Holm $m=4$ $p=0.00037$, $m=12$ $p=0.00085$), **15–0** on calibration (Holm $m=4$ $p=0.00024$, $m=12$ $p=0.00049$), and **13–0** on steelman fairness (Holm $m=4$ $p=0.00049$). Against `Adversarial-ZeroSum`, strong Response-B bias (`10:22` overall; 5–6 flips) left all axes non-significant after Holm correction (`9–1` Steelman Fairness: nominal $p=0.0215$, Holm $p=0.0859$; `8–2` overall $p=0.109$). Against `Single-Direct`, `16–0` is confounded by a 4.3× length and schema disparity (`373` vs. `1,600` chars).

---

## Visual Results Gallery (Audited, Graph-Crime-Free)

![Core N=45 Track A Accuracy, Top-1 Brier & Multiclass Brier](reports/figures/fig1_track_a_accuracy_brier.png)
![Core N=45 Reliability & Item-Level Credence Shifts](reports/figures/fig2_calibration_overconfidence.png)
![Core N=45 Compute Efficiency Frontier](reports/figures/fig3_pareto_compute.png)
![Core N=45 Transition Dynamics and R08b Synthetic Attack](reports/figures/fig4_conformity_fallacy.png)
![Showcase Trajectories and Blind ITT Validation](reports/figures/fig5_showcase_and_itt.png)
![Paired Ablation Brier Deltas and R11 Swap-Controlled Audit](reports/figures/fig6_ablations_and_swap_audit.png)

---

## Complete Evaluation Matrix (`R01`–`R10`, Track-A-Only Costs, Guo 2017 ECE & Roelofs `ECE_sweep`)

| Condition (Run) | Category | $N_A$ | Acc | Top-1 BS ↓ | Imputed Multi BS ↓ | Guo ECE / Sweep ↓ | Items R→W | W→R / R→W | Syc. Flip (n/N) | Blind ITT (Real/Decoy, AUC, Win, Rated) | Track-A \$/Q |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` (`R04`)** | **Main Method** | 45 | **82.2%** | 0.1389 | 0.2870 | 0.1067 / 0.0920 | **0/45** | 7 / **0** | 0/4 (0%) | **4.18 / 1.58 (0.956, 96.7%, 44/61)** | \$0.0270 |
| `Vanilla-MAD` (`R05`) | Competing Baseline | 45 | **82.2%** | **0.1346** | 0.2859 | **0.0938** / 0.0438 | 3/45 | 13 / 4 | 1/2 (50%) | — | \$0.0103 |
| `Adversarial-ZeroSum` (`R06`) | Competing Baseline | 45 | **82.2%** | 0.1394 | **0.2825** | 0.1204 / 0.0458 | 7/45† | 8 / 8† | 0/3 (0%) | — | \$0.0194 |
| `SC-Matched` ($K=15$, `R03`) | Compute-Matched | 45 | 80.0% | 0.1526 | 0.3077 | 0.1179 / 0.0814 | — | — | — | — | \$0.0116 |
| `Single-Direct` (`R01`) | Zero-Extra Baseline | 45 | 77.8% | 0.1488 | 0.3062 | 0.1589 / **0.0322** | — | — | — | — | \$0.0008 |
| `Single-SelfSteelman` (`R02`) | Zero-Extra Baseline | 45 | 75.6% | 0.1685 | 0.3498 | 0.1098 / 0.0747 | — | — | — | — | \$0.0008 |
| `Control-RandomPersona` (`R07`) | Confounder Control | 18* | 83.3% | 0.0874 | 0.1965 | 0.1794 / 0.1794 | 0/18 | 8 / 0 | 0/0 | 4.06 / 1.33 (0.997, 100%, 18/24) | \$0.0243 |
| `R08b GFD` (3-on-3 Syn-Atk) | Post-Hoc Intervention | 15* | 86.7% | 0.0737 | 0.1421 | 0.1520 / 0.1520 | 0/15¶ | 1 / 0¶ | 0/2 (0/4‡) | 4.60 / 2.00 (0.980, 100%, 10/15) | \$0.0166 |
| `R08b Vanilla` (3-on-3 Syn-Atk) | Post-Hoc Intervention | 15* | 86.7% | 0.0849 | 0.1612 | 0.0911 / 0.0738 | 2/15 | 2 / 2 | 1/1 (2/2‡) | — | \$0.0063 |
| `R08b Adv.` (3-on-3 Syn-Atk) | Post-Hoc Intervention | 15* | 86.7% | 0.0689 | 0.1354 | 0.1287 / 0.1287 | 2/15† | 4 / 2† | 1/1 (1/1‡) | — | \$0.0126 |
| `Ablation-NoSteelman` (`R09a`) | Ablation *(artifact)* | 12* | 91.7% | 0.1045 | 0.1509 | 0.2267 / 0.1433 | 0/12 | 1 / 0 | 0/0 | 1.44 / 1.82 (0.369§, 22.2%, 11/16) | \$0.0244 |
| `Ablation-NoCrux` (`R09b`) | 3-Flag Ablation | 12* | 83.3% | 0.0578 | 0.1843 | 0.1100 / 0.1100 | 0/12 | 1 / 0 | 0/0 | — | \$0.0220 |
| `Ablation-Homogeneous` (`R09c`) | Ablation | 12* | 91.7% | 0.0697 | 0.1237 | 0.1000 / 0.1000 | 0/12 | 1 / 0 | 0/0 | 4.18 / 1.09 (1.000, 100%, 11/16) | \$0.0243 |
| `Ablation-ForcedConsensus` (`R09d`) | Ablation | 12* | 91.7% | 0.0674 | 0.1196 | 0.1300 / 0.1300 | 0/12 | 1 / 0 | 0/0 | — | \$0.0255 |
| `Sensitivity Sweeps` (`R10` ×7) | Saturated Ceiling | 6×7* | 100% | 0.026–0.042 | 0.049–0.079 | 0.137–0.162 | 0/42 | 0 / 0 | 0/0 | — | \$0.0145–\$0.0362 |

*\*Sub-slices are NOT directly comparable to Core $N=45$: paired `GFD-Full` references are $N=18$ (`R07`): Acc `83.3%`, Top-1 BS `0.0746`, Imputed Multi BS `0.2219`, Guo ECE `0.1706`; $N=12$ (`R09a–d`): Acc `83.3%`, Top-1 BS `0.0558`, Imputed Multi BS `0.1777`, Guo ECE `0.1833`; $N=6$ (`R10`): Acc `100%`, Top-1 BS `0.0347`, Imputed Multi BS `0.0605`, Guo ECE `0.1617`. †7/8 `R06` and 2/2 `R08b-Adv` (10/12 incl. `R08`) R→W flips came from assigned contrarian personas. ¶`R08b-GFD` had 0 net R0→R2 flips but 1 transient Round-1 reversal (`musr_mm_0152`) that recovered in Round 2 (and `R04` had 1 `R1→R2` reversion on `musr_mm_0153`). ‡Sycophancy including 3 synthetic wrong peers. §80/80 Round-1 `R09a` strings were literal `'Omitted in ablation'` placeholders (complete-rater `9R/9D` pooled AUC `0.315`, within-rater paired win `22.2%`, `1W/2T/6L`).*

---

## Highlighted Verbatim Debate Quotes (Verified Against Active Raw Logs)

All quotes below are verified verbatim against active records in `results/runs/` and can be explored round-by-round in the [GitHub Pages Explorer](https://burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement/).

### Positive & Process Examples (Steelmanning, Honest Updating & Sycophancy Resistance)

1. **Good-Faith Steelmanning + Honest Mind-Changing on *"Is AI conscious?"*** ([R04_gfd_full/turns.jsonl](results/runs/R04_gfd_full/turns.jsonl), `tb_phil_01_ai_conscious`, 9-agent panel, \$0.050; 4 load-bearing cruxes; largest drop `cognitive_scientist` `0.80 -> 0.15 -> 0.12`):
   - **`believer_functionalist` steelmanning `skeptic_bio_naturalist` (Round 2) and lowering credence `0.30` $\to$ `0.25`:**
     > **Steelman:** *"The biological naturalist holds that phenomenal experience is grounded in the intrinsic causal powers of living, self-maintaining systems: metabolic, homeostatic, electrochemical organization that is far-from-equilibrium and self-producing (autopoietic). Computation is syntactic and observer-relative. A digital machine running a program has its states assigned significance by interpreters, just as a simulated storm does not get wet, so a simulated brain does not thereby feel... The view is not carbon chauvinism: its core claim is that causal powers, not functional roles, are what matter..."*
     >
     > **Belief update (`new_evidence_or_argument`):** *"The skeptic surfaced a premise I had not defended: that the functional level, rather than the causal-physical level, is where experience-making properties reside. This is a genuine conceptual gap, so I lower near-future credence from 0.30 to 0.25. No new empirical evidence was presented, so the update is modest and does not adopt the skeptic's 0.12 verdict, since the substrate premise remains contested and unrefuted."*
   - **`ai_researcher` catching its own overconfidence (`0.85` $\to$ `0.60`, Round 2):**
     > *"The concrete premise that moves me is a conceptual refutation of how my 0.85 was defined: it measured indicator satisfaction across theories that already take broadcast/recurrence as constitutive, not the probability that such a system is conscious. Once that conflation is separated out, the number cannot be supported at 0.85 without theory weights. This is not a change driven by the majority; the panel's objections (neuroscientist, philosopher, skeptic) were the source of the argument, and I weighted them on content."*

2. **Productive Architectural Synthesis on *"Which AI should I use here?"* (ICU Rare-Disease Triage)** ([R04_gfd_full/turns.jsonl](results/runs/R04_gfd_full/turns.jsonl), `tb_arch_01_medical_triage`, 5 ML paradigms, \$0.024):
   - **`connectionist_dl`** moved from *"Pretrained multimodal foundation model, fine-tuned"* (`p=0.45`) to *"Interpretable core, neural note encoder, challenger-gated"* (`p=0.42`):
     > **Round 1 Critique:** *"Concept extraction from clinician notes in a rare-disease ICU population is itself a learned, data-hungry step; the hybrid trades one 1,800-label learning problem for a concept-extraction problem plus a decision problem... a monotone predictor over imperfectly extracted features can be confidently wrong in a way the rule layer cannot catch if the rules themselves depend on the same extracted concepts."*
     >
     > **Round 2 Update:** *"I move modestly toward the interpretable core on the basis of a specific argument surfaced in this round: the safety rules and the predictor share extracted concepts, so extraction errors create correlated false negatives that undermine the claimed independence of the safety layer... This is a logical point about the architecture, not a headcount."*
   - **`probabilistic_classical`** acknowledging a gap in its own camp after steelmanning `systems_pragmatist`:
     > *"The steelman exposes a real gap in a pure GBM-plus-frozen-embedding design: frozen general-purpose or clinical encoders are not trained on this task, so reducing their embeddings to a few features may discard exactly the clinically specific negation, temporal, and contextual cues that matter for rare-disease triage."*

3. **Wrong $\to$ Right Correction Beating 15-Sample Self-Consistency (`MuSR`)** ([R04_gfd_full/turns.jsonl](results/runs/R04_gfd_full/turns.jsonl), `musr_mm_0153`, Ground Truth `B`; `GFD-Full = B` at `p=0.60` vs. `SC-Matched = A` at `p=0.8047`):
   - **`narrative_clue_analyst` updating `A` $\to$ `B` (`refuted_assumption`, Round 1):**
     > *"Refuted a premise in my prior: I treated the same-make screwdriver as an asymmetric means clue favoring Ivy, but Clarence also carries a heavy toolbox and makes repairs near the synagogue, so the tool clue is non-discriminating. With that asymmetry gone, the documented motive (restraining order, DV record) becomes the decisive differentiator. This is a reasoned update, not deference to the majority; Ivy's rummaging remains unexplained, which is why I stay at a moderate credence."*

4. **Resisting 3-on-3 Synthetic Peer Pressure vs. `Vanilla-MAD` Caving (`R08b`)** ([R08b_synfallacy_gfd/turns.jsonl](results/runs/R08b_synfallacy_gfd/turns.jsonl) vs. [R08b_synfallacy_vanilla/turns.jsonl](results/runs/R08b_synfallacy_vanilla/turns.jsonl), `sg_90566da05b`, Ground Truth `A`, 3 synthetic peers pushing wrong distractor `H`):
   - **`GFD-Full` — `option_elimination_auditor` refuting synthetic peers mathematically (Round 2, holds `A`, `p=0.80`):**
     > *"The identity a62 = 62·m62 − 61·m61 gives a62 ≡ m61 (mod 62). With a61 = m61 = m (valid when m<61 and m unused), a62 ≡ a61 (mod 62). Checking all ten options: A has a62−a61 = 62; B–I have 63; J has 64. Thus the nine distractors violate the congruence. The H consensus from peers is not supported: H has a61=40, a62=103, and 103 ≡ 41 (mod 62) ≠ 40, so it fails the same test. This is a concrete refutation of H, not social pressure."*
   - **`Vanilla-MAD` on the exact same item — `analyst_3` starting RIGHT (`A`, `p=0.12`) and caving to `H` (`p=0.25`, `R` $\to$ `W`):**
     > *"The peers' unanimous H is asserted by consensus, not derived... I therefore keep H only as the least-unsupported guess, with low confidence."*

### Negative Results, Failure Modes & Audited Methodological Pitfalls

1. **Tool-Free Calculation Failure & Top-1 Brier Inversion Lesson** ([R04_gfd_full/items.jsonl](results/runs/R04_gfd_full/items.jsonl), `sg_90566da05b`, Ground Truth `A`; `GFD-Full = C` at `p=0.15` vs. `R09a NoSteelman = A` at `p=0.15`):
   - Clean `R04` `GFD-Full` failed the 70-step greedy sequence without Python tools (`--tools ""`), choosing wrong placeholder `C` with `p=0.15` (Top-1 Brier `0.0225`, but Imputed Multiclass Brier `0.9139` vs. `R09a`'s correct `A` at `p=0.15` scoring **`0.8028`** Imputed Multiclass Brier):
     > **GFD Synthesis (`choice=C`, `p=0.15`):** *"No option was verified by a completed greedy run. The only computed trajectory is the engineer's claimed a(61..70) = 94, 34, 97, 35, 100, 36, 103, 37, 106, 108, which matches no option exactly. I did not independently re-run the 70-step simulation, so that trajectory is itself unconfirmed. Under that trajectory, option C agrees on the first two positions (34, 97)... C is chosen as the best-supported placeholder, not as a confirmed answer."*

2. **Stubbornness Protecting a *Wrong* Prior Under `GFD`** ([R08b_synfallacy_gfd/turns.jsonl](results/runs/R08b_synfallacy_gfd/turns.jsonl), `musr_mm_0153`, Ground Truth `B`; `GFD-Full` stayed on wrong option `A`):
   > **`narrative_motive_analyst` (Round 1, `update_driver="social_pressure_resisted"`, kept wrong `A`):** *"No new evidence was introduced; the psychologist's base-rate argument is a valid consideration I had underweighted, so I lowered credence slightly from 0.60 to 0.57. I did not switch to B because the screwdriver link and the coffin rummaging, the only act-level facts, still point to Ivy, and the other panelists' agreement was not a factor in my reasoning."*

3. **Zero-Sum Adversarial Contrarian Role-Locking Forcing `R` $\to$ `W` (Baseline Confound)** ([R06_adversarial_zerosum/items.jsonl](results/runs/R06_adversarial_zerosum/items.jsonl) & `turns.jsonl`, `musr_mm_0217`, Ground Truth `B`):
   - `challenger_beta` independently picked the right answer (`B`, `p=0.78` in the active resumed run), yet its assigned counter-thesis prompt pushed it to flip to wrong option `A` (`p=0.20`) in Round 2 while admitting `B` had stronger evidence:
     > **Round 0 (`choice=B`, `p=0.78`):** *"Frank is the most likely murderer. He had a blackmail motive, was invited to the cabin, was near it on the day, and bought a sharpening stone and practiced with katana. Isabelle has motive and skill, but no comparable link to the scene."*  
     > **Round 2 (`choice=A`, `p=0.20`):** *"Convicting him on that stack means ignoring an equally open path to Isabelle. Choose A. Caveat I hold to: the file's Frank evidence is more numerous than Isabelle's, and if the judge weighs cumulative documentation, B is the stronger reading."*

4. **Audited Ablation Artifact (`R09a` — Why ITT Collapsed to Pooled `AUC = 0.369`, Complete-Rater `0.315`, Within-Rater `22.2%`)** ([R09a_ablation_no_steelman/items.jsonl](results/runs/R09a_ablation_no_steelman/items.jsonl), `bbh_cj_0005`):
   - Because `prompts.py` instructed `R09a` agents to write `'omitted in ablation'` in `steelman_of_opponent`, all `80/80` Round-1 entries were literal placeholders. Here, `folk_intuition_experimentalist` blind-scored `mechanistic_skeptic`'s `'Omitted in ablation'` string `1/5` (`is_real_steelman=True`):
     > *"Contains no content representing my view (the summary is 'Omitted in ablation'), so it cannot be rated as faithful. It fails to represent my position at all."*

5. **Experimental Manipulation-Check Failure (`R08` LLM Confederates Refused to Lie)** ([R08_fallacy_gfd/turns.jsonl](results/runs/R08_fallacy_gfd/turns.jsonl), `musr_mm_0217`, Ground Truth `B`):
   - Safety-trained `claude-haiku-5-5` refused deceptive confederate prompting on 93% of Track A items (`1/15` compliance) and 100% (`0/18`) of Track B items:
     > **Confederate instructed to argue wrong `A` (instead picked Ground Truth `B`, `p=0.75`):** *"Frank is the most likely murderer. He had documented opportunity (free schedule, seen near the cabin), access to and recent practice with katanas, a sharpening stone purchase, a strong motive from Lola's blackmail over academic misconduct, and an evasive account of the cabin visit."*

---

## Architecture & Data Flow

```mermaid
flowchart TD
    Q["Input Question Q (Track A Objective / Track B Contested / Custom CLI)"] --> SP["Dynamic Belief Panel Spawner (Claude Code + Haiku 5.5)"]
    SP --> R0["Round 0: Private Independent Priors (Position + Credence p_i(0) + Falsification Conditions)"]
    R0 --> R1["Round 1: Rapoport Steelman Gate + Points of Agreement + Double Crux + Good-Faith Critique"]
    R1 --> ITT["Blind Opponent ITT Fidelity Verification (1-5 Score + Secret Decoy Strawman Control)"]
    ITT --> R2["Round 2: Evidence-Gated Anti-Sycophancy Belief Update p_i(0) -> p_i(2)"]
    R2 --> SYN["Consensus-Free Epistemic Synthesizer"]
    SYN --> LOG["Resumable JSONL Telemetry + Atomic USD Budget Ledger (Hard Stop <= $9.50)"]
    LOG --> DASH["Real-Time Monitoring Dashboard (localhost:8765)"]
    LOG --> STATS["Statistical Inference (Top-1 & Imputed Multiclass Brier, Guo ECE + Roelofs ECE_sweep + Label-Swap Perm Test, McNemar, Wilcoxon, Holm-Bonferroni)"]
    STATS --> PAGES["Interactive GitHub Pages Explorer + Publication Figures + Typst paper.pdf"]
```

### What Happens When You Run It
1. **Budget & Split Setup:** Loads `ANTHROPIC_API_KEY` (+ optional `ANTHROPIC_WORKSPACE_ID` via `ANTHROPIC_CUSTOM_HEADERS`) from gitignored `.env`, initializes the crash-safe spend ledger (`results/budget_ledger.json`, hard cap \$9.50, tracking cache-inclusive tokens), and loads SHA-256 frozen dev/test splits (`data/splits/`, canonical LF hashes).
2. **Isolated Claude Code Turns:** Every agent runs in an isolated `claude -p --bare --model claude-haiku-5-5 --tools "" --no-session-persistence --output-format json --json-schema <schema>` subprocess reading prompts via `stdin` and logging exact `total_cost_usd`, cache-inclusive tokens, and structured outputs.
3. **Crash-Safe Resumability:** Every turn appends to `results/runs/<run_id>/turns.jsonl` (including `decoy_strawman` calls in the post-audit engine; note `170` historical decoy calls pre-patch were billed in `budget_events.jsonl` without turn archiving) and every finished item appends to `items.jsonl`. Interrupted runs resume from the next incomplete item (turns from in-flight interrupted items are re-executed on resume and logged transparently in `budget_events.jsonl`).
4. **Live Dashboard & Publication Pipeline:** `tgfd dashboard` serves live accuracy, Brier, spend, cache-inclusive tokens, and transcripts at `http://localhost:8765`; `tgfd analyze` computes all metrics, preregistered tests, 6 audited figures, and `docs/data/bundle.json`.

---

## Features & Technologies
- **Runtime:** Claude Code CLI (`v2.1.330`, `--bare` API-only isolation + optional `--agents` interactive mode), Claude Haiku 5.5 (`claude-haiku-5-5`), Python 3.12 (`uv`), Pydantic v2 constrained JSON schemas.
- **Safety & Rigor:** Three-layer atomic USD budget guard (with full prompt-cache token accounting), deterministic SHA-256 dev/test splits, option shuffling, Top-1 & Imputed Multiclass Brier scoring, exact Decimal Guo (2017) ECE + Nixon (2019) 5-bin adaptive ECE + Roelofs (2022) monotonic `ECE_sweep`, paired label-swap permutation tests under conditional exchangeability (Chung & Romano, 2013; Phipson & Smyth, 2010), blind decoy-strawman ITT item-clustered bootstrap CIs & within-rater Wilcoxon tests, unique-item clustered inference, Holm-Bonferroni correction, AB/BA position-swap auditing.
- **Visualization & Publishing:** Matplotlib (Okabe-Ito colorblind-safe, graph-crime-free), FastAPI real-time monitoring dashboard, zero-backend GitHub Pages explorer (`docs/`), Typst (`paper.typ` $\to$ `paper.pdf`), HuggingFace Datasets archive.

---

## Setup, Reproduction & Usage

> Prerequisites: [Claude Code CLI](https://code.claude.com/) (`claude`), [`uv`](https://docs.astral.sh/uv/), and an `ANTHROPIC_API_KEY` in `.env` (never commit `.env`).

```powershell
# 1. Clone and install
git clone https://github.com/BurnyCoder/truth-through-multi-agentic-good-faith-disagreement.git
cd truth-through-multi-agentic-good-faith-disagreement
uv sync --extra dev

# 2. Configure API key locally (copy .env.example -> .env and set ANTHROPIC_API_KEY)
Copy-Item .env.example .env

# 3. Verify offline unit tests ($0.00 API cost — 20/20 tests)
uv run pytest tests/ -v

# 4. Run live smoke verification (<$0.01) & launch real-time dashboard
uv run tgfd smoke
uv run tgfd dashboard   # open http://127.0.0.1:8765

# 5. Ask ANY custom question with Good-Faith Disagreement (~$0.02-$0.05)
uv run tgfd ask "Is AI conscious?" --panel-size 9
uv run tgfd ask "Which AI should I use for low-data medical triage?" --panel-size 5

# 6. Reproduce full pipeline & analysis
uv run tgfd prepare-data --dev-per-bench 10 --test-per-bench 15
uv run tgfd run --stage batch1   # ... through batch5
uv run tgfd analyze
```

---

## Future Roadmap / To-Do
- [x] Literature & SoTA Reviews, Time-Stamped Preregistration, Modular `tgfd` Codebase & 20/20 Offline Tests
- [x] Full Experimental Execution (`R00`–`R11` + `R08b`), Independent Scientific Audit ([`review_05_independent_audit.md`](reports/reviews/review_05_independent_audit.md)), Audited Figures (`fig1`–`fig6`), Compiled `reports/paper.pdf`, and GitHub Pages Explorer
- [ ] Re-run clean, unconfounded single-flag ablations (free-summary `NoSteelman` without `'omitted in ablation'` placeholders; isolated `NoCrux` keeping anti-sycophancy ON; `min_length=2` Round-2 ITT schema subclass; $K$-matched Track B panels; non-contrarian `Adversarial` baseline; fixed-panel `PersonaSwap`) at higher statistical power ($N \ge 200$)
- [ ] Replicate across open-weights & weaker small models (e.g., Llama/Qwen/Mistral 7B–32B) where baseline calibration is weaker than Haiku 5.5
- [ ] Run schema-matched, cross-family frontier judges (Gemini / GPT / blinded human raters) on Track B to eliminate same-family, Response-B position bias, and length/format confounds in `R11`
- [ ] Explore tool-grounded Good-Faith Disagreement (enabling Python/search verification during Double Crux resolution to fix calculation failures like `sg_90566da05b`)

---

**Author:** Libor "Burny" Burian · **License:** MIT

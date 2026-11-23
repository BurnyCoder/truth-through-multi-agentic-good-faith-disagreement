# Executive Summary: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian · **Date:** 2026-11-23 *(Independently Audited Edition)*  
**Runtime:** Claude Code CLI (`v2.1.330`, `claude -p --bare`) + Claude Haiku 5.5 (`claude-haiku-5-5`, Anthropic API)  
**Total Empirical Scale:** 26 experimental runs (**7,973** calls, **\$9.1761**) + 18 standalone `custom_ask` CLI calls (**\$0.0219**) = **7,991 ledger calls · \$9.1980 / \$10.0000 USD**

---

## Core Takeaway
Evaluated strictly against the pre-committed falsification rules in [preregistration.md](preregistration.md) and both Top-1 binary Brier and **Brier (1950) proper multiclass Brier scoring**, **all testable confirmatory hypotheses (`H1`, `H2`, `H3`, `H5`) were falsified on `claude-haiku-5-5`**, `H4` was **confounded by an ablation prompt-placeholder artifact and null on Track A**, and `H6` was **untestable on minority-truth survival (`0/1` vs `0/0`) and null on Track A**. On clean unattacked objective benchmarks ($N=45$), `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` tied identically at **82.2%** accuracy, with `Vanilla-MAD` slightly edging `GFD-Full` on both Top-1 and Multiclass Brier at 38% of the API cost. Genuine positive value concentrated in three narrower areas: (1) **blind ITT verification strongly separated real steelmans (`4.18/5`) from secret decoy strawmans (`1.58/5`, ROC-AUC `0.956`)**, (2) **zero GFD-family agents flipped Right$\to$Wrong across all 15 test runs** (an exploratory signal: `0/45` vs `4/45` unique items for matched `Vanilla-MAD`, exact McNemar $p=0.125$, not significant; vs `8/45` `Adversarial-ZeroSum`, $p=0.0078$, confounded by assigned contrarian personas), and (3) **on contested Track B questions, `GFD-Full` beat length-matched `Vanilla-MAD` 14–0 overall (Holm $p=0.0004$) and 15–0 on calibration** in secondary same-family AB/BA swap audits.

## Audited Preregistered Hypothesis Scorecard (H1–H6)

| ID | Hypothesis | Audited Verdict | Key Empirical Evidence (Raw Data + Preregistered Tests) |
| :--- | :--- | :--- | :--- |
| **H1** | Accuracy & Brier vs. `Vanilla-MAD` & `SC-Matched` (Track A) | **FALSIFIED** | `GFD-Full` (82.2%, Top-1 BS `0.1389`, Multi BS `0.2870`) tied `Vanilla-MAD` on Acc (82.2%, Holm $p=1.0$) and trailed on Top-1 BS (`0.1346`, Wx $p=0.0248$, Holm $p=0.1487$) and Multi BS (`0.2859`, Wx $p=0.0275$) at 2.6× cost. Fails preregistered Holm $p<0.05$ superiority rule. |
| **H2** | Breaking Conformity & Martingale Collapse + Fallacy Rejection | **FALSIFIED** *(Confirmatory)* | Planted-Fallacy Rejection failed in both `R08` (`17/21` vs `16/21`, $p=1.00$; 93% confederate refusal) and post-hoc 100%-compliance `R08b` (`13/15` vs `13/15`, $p=1.00$). Clean $N=45$ `GFD` NCR (`+3.11pp`, 95% CI `[+0.44, +6.22]pp`) was lower than `Vanilla-MAD` (`+4.00pp`, `[-0.44, +9.33]pp`). Exploratory unique-item R$\to$W: `0/45` vs `4/45` matched `Vanilla-MAD` ($p=0.125$, NS); `R08b` `0/15` vs `2/15` ($p=0.500$). |
| **H3** | Reducing Adversarial Overconfidence | **FALSIFIED** | `Adversarial-ZeroSum` beat `GFD-Full` on ECE (`0.0640` vs `0.1084`; paired boot diff `+0.0444`, $p=0.516$) due to `GFD-Full` underconfidence (`0.730` conf on `82.2%` acc). Preregistered item-level wrong-conf delta ($n_W=8$): `GFD` `-0.0388` vs `Adv` `-0.0030` (MW $p=0.279$) and `Vanilla` `+0.0388`. |
| **H4** | Causal Role of Steelman Gate (ITT & Calibration) | **CONFOUNDED / NOT SUPPORTED** | `R09a` explicitly instructed agents to write `'omitted in ablation'` (`80/80` R1 turns), making ITT collapse (`4.17 -> 1.44`, AUC `0.369`) a prompt artifact. On paired Track A ($N=12$), `R09a` beat `GFD` on Acc (`91.7%` vs `83.3%`), Multi BS (`0.1509` vs `0.1777`), and 11/12 items on Top-1 BS (overall Wx $p=0.945$; `+87%` Top-1 BS penalty was a single-item artifact on `sg_90566da05b`). |
| **H5** | Epistemic Belief Diversity vs. Persona Controls | **FALSIFIED** | `Control-RandomPersona` ($N_A=18, N_B=6$) matched `GFD-Full` within 95% CIs on **both** Track A (Acc `0.0pp [-16.7, +16.7]`; Top-1 BS `-0.0128 [-0.0327, +0.0033]`, Wx $p=0.594$; Multi BS `0.1965` vs `0.2219`) and Track B Cruxes (`36.50` vs `32.67`, diff `+3.83 [-0.33, +11.67]`; $K=5$ matched identical `32.6` vs `32.6`). Matches Ferreira et al. ([arXiv:2609.35875](https://arxiv.org/abs/2609.35875)). |
| **H6** | Consensus-Free Synthesis vs. Forced Consensus | **INCONCLUSIVE / UNTESTABLE** | Strictly paired $N=12$: minority-truth survival was `0/1` (`GFD`) vs `0/0` (`R09d`, undefined — untestable). `R09d` beat `GFD-Full` on Acc (`91.7%` vs `83.3%`), paired ECE (`0.1300` vs `0.1833`), and Multi BS (`0.1196` vs `0.1777`); Top-1 BS Wx $p=0.505$. |

## Secondary Track B Swap-Controlled Audit (`R11`, $N=16$, Same-Family Judge)
- **`GFD-Full` vs. `Vanilla-MAD` (matched 1,600 chars):** **14–0** overall (Holm $p=0.00037$), **15–0** calibration (Holm $p=0.00024$), **13–0** steelman fairness (Holm $p=0.00049$), **13–1** crux clarity (Holm $p=0.00183$).
- **`GFD-Full` vs. `Adversarial-ZeroSum` (matched 1,600 chars):** **8–2** overall ($p=0.109$, Holm $p=0.196$; 6 flips), **9–1** steelman fairness (nominal $p=0.0215$, **Holm $p=0.0859$**, not significant after multiple-testing adjustment), **9–2** crux clarity & calibration (Holm $p=0.196$).
- **`GFD-Full` vs. `Single-Direct` (confounded 1,600 vs. 373 chars, `synthesis=None`):** **16–0** on all 4 axes ($p=3.1\times 10^{-5}$; severe length/schema confound).

## Key Artifacts
- **Full Research Paper:** [reports/paper.pdf](paper.pdf)
- **Independent Audit Report:** [reports/reviews/review_03_independent_audit.md](reviews/review_03_independent_audit.md)
- **Interactive GitHub Pages Explorer:** https://burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement/
- **GitHub Repository:** https://github.com/BurnyCoder/truth-through-multi-agentic-good-faith-disagreement
- **HuggingFace Dataset Archive:** https://huggingface.co/datasets/BurnyCoder/truth-through-good-faith-disagreement

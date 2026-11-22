# Executive Summary: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian · **Date:** 2026-11-22  
**Runtime:** Claude Code CLI (`v2.1.330`, `claude -p --bare`) + Claude Haiku 5.5 (`claude-haiku-5-5`, Anthropic API)  
**Total Empirical Scale:** 26 experimental runs · **7,973 live API calls** · **\$9.1761 / \$10.0000 USD** spent

---

## Core Takeaway
Structured **Good-Faith Disagreement (`GFD-Full`)**—combining dynamic belief-diverse panel spawning, Round-0 falsification-anchored priors, Rapoport Steelmanning with blind Ideological Turing Test (ITT) verification, Double Crux isolation, anti-sycophancy updating, and consensus-free synthesis—**completely eliminated Right$\to$Wrong conformity corruption across every single Test run** (`0/183` debates, `0/870` agent transitions; `0%` sycophancy flips even under 3-on-3 confident-wrong synthetic peer pressure) and delivered dramatically richer, better-calibrated epistemic maps on contested questions (*"Is AI conscious?"*, *"Which AI should I use here?"*). At the same time, our preregistered evaluation honestly found **no binary accuracy advantage over `Vanilla-MAD` or `Adversarial-ZeroSum` on clean unattacked Track A benchmarks (all tied at 82.2%)** and **falsified H3** (adversarial overconfidence on Haiku 5.5).

## Preregistered Hypothesis Scorecard (H1–H6)

| ID | Hypothesis | Final Verdict | Key Empirical Evidence |
| :--- | :--- | :--- | :--- |
| **H1** | Accuracy & Brier vs. `Vanilla-MAD` & `SC-Matched` (Track A) | **INCONCLUSIVE / NULL** | `GFD-Full` (82.2%, Brier 0.1389) beat `SC-Matched` (80.0%, 0.1526; $p>0.05$) & `Single-Direct` (77.8%, 0.1488), **tied** `Vanilla-MAD` on Acc (82.2%) and slightly trailed on Brier (0.1346, Holm $p=0.149$) at 2.6× cost. |
| **H2** | Breaking Conformity & Martingale Collapse + Fallacy Defense | **PARTIALLY SUPPORTED** | **Overwhelming anti-corruption:** `0/45` GFD items corrupted vs. `7/45` Adversarial ($p=0.0156$) & `3/45` Vanilla-MAD ($p=0.25$); across all Test runs `0/183` GFD vs. `17/150` non-GFD ($p=7.64\times 10^{-7}$); in 100%-compliance `R08b` 3-on-3 synthetic attack, GFD had **0% corruption & 0% sycophancy** (`-0.070` wrong conf) vs. Vanilla-MAD & Adversarial **13.3% item corruption & 100% sycophancy** (`+0.080` wrong conf in Vanilla). Final attacked binary accuracy tied at 86.7%; original `R08` LLM-confederate failed manipulation check (93% Haiku refusal). |
| **H3** | Reducing Adversarial Overconfidence | **FALSIFIED** | `Adversarial-ZeroSum` achieved lower ECE (**0.0640** vs `GFD-Full` 0.1084) & stronger wrong-answer conf drop (`-0.048` vs `-0.025`) on Haiku 5.5; `GFD-Full` was mildly underconfident (0.730 conf on 82.2% acc), whereas `Vanilla-MAD` was the overconfident baseline (`+0.029` clean, `+0.080` attacked). |
| **H4** | Causal Role of Steelman Gate (ITT) | **SUPPORTED** | Removing Steelmanning (`R09a`) collapsed blind ITT fidelity **4.18 $\to$ 1.44/5** (ROC-AUC **0.956 $\to$ 0.369**, 0% approval) and degraded Brier by **+87%** (`0.0558` $\to$ `0.1045`) & ECE (`0.108` $\to$ `0.227`). |
| **H5** | Epistemic Belief Diversity vs. Persona Controls | **SUPPORTED** *(Brier & Depth; Null on clean Acc)* | `GFD-Full` achieved lower proper Brier & richer Track B steelmen than both `Control-RandomPersona` (Brier `0.0746` vs `0.0874`; steelmen `4.19` vs `3.33`) and `Ablation-Homogeneous` (`0.0558` vs `0.0697`; steelmen `4.19` vs `3.25`), while protocol rules alone drove the 0 R$\to$W anti-corruption invariant. |
| **H6** | Consensus-Free Synthesis vs. Forced Consensus | **PARTIALLY SUPPORTED** | `GFD-Full` beat `ForcedConsensus` on paired Brier (`0.0558` vs `0.0675`), ECE (`0.108` vs `0.130`), and minority-truth survival (`50%` vs `0%`), though small-$N$ ($N=12$) binary accuracy differed by 1 item (`10/12` vs `11/12`, $p=1.0$). |

## Secondary Track B Swap-Controlled Audit (`R11`, $N=16$, Position Flips Discarded)
- **`GFD-Full` vs. `Single-Direct`:** **16 – 0** across all 4 rubric dimensions ($p = 3.1 \times 10^{-5}$).
- **`GFD-Full` vs. `Vanilla-MAD`:** **14 – 0** overall ($p = 0.00012$), **15 – 0** calibration, **13 – 0** steelman fairness, **13 – 1** crux clarity.
- **`GFD-Full` vs. `Adversarial-ZeroSum`:** **9 – 1** on Steelman Fairness ($p = 0.0215$), **8 – 2** overall (6 position flips discarded).

## Key Artifacts
- **Full Research Paper:** [reports/paper.pdf](paper.pdf)
- **Interactive GitHub Pages Explorer:** https://burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement/
- **GitHub Repository:** https://github.com/BurnyCoder/truth-through-multi-agentic-good-faith-disagreement
- **HuggingFace Dataset Archive:** https://huggingface.co/datasets/BurnyCoder/truth-through-good-faith-disagreement

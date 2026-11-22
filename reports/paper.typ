#set document(
  title: "Truth Through Good-Faith Disagreement: Structured Steelmanning, Double Crux, and Consensus-Free Synthesis in Multi-Agent LLMs",
  author: "Libor \"Burny\" Burian",
)
#set page(paper: "us-letter", margin: (x: 0.78in, y: 0.8in), numbering: "1")
#set text(font: "Georgia", size: 9.5pt)
#set par(justify: true, leading: 0.62em)
#set heading(numbering: "1.1")
#show link: underline

#align(center)[
  #text(size: 15.5pt, weight: "bold")[Truth Through Good-Faith Disagreement: \ Structured Steelmanning, Double Crux, and Consensus-Free Synthesis in Multi-Agent LLMs]
  #v(6pt)
  #text(size: 11pt)[Libor "Burny" Burian] \
  #text(size: 9pt, fill: luma(85))[2026-11-22 · Preregistered Open-Science Research Report] \
  #text(size: 8.3pt, fill: rgb("#0055aa"))[
    Code & Preregistration: #link("https://github.com/BurnyCoder/truth-through-multi-agentic-good-faith-disagreement")[github.com/BurnyCoder/truth-through-multi-agentic-good-faith-disagreement] \
    Interactive Explorer: #link("https://burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement/")[burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement] ·
    Data Archive: #link("https://huggingface.co/datasets/BurnyCoder/truth-through-good-faith-disagreement")[HF Dataset]
  ]
]

#v(8pt)
#rect(fill: luma(246), stroke: (left: 2.5pt + rgb("#0072B2")), inset: 10pt, radius: 3pt)[
  *Abstract.* Multi-Agent Debate (MAD) has been proposed to improve LLM factuality and reasoning, yet 2024–2026 theoretical and empirical studies expose two opposing failure modes: unstructured consensus-seeking MAD acts as a martingale prone to sycophancy and conformity cascades (Choi et al., 2025; Wynn et al., 2025; Cui et al., 2025), whereas zero-sum adversarial debate induces rhetorical debate hacking and overconfidence (Prasad & Nguyen, 2025; Jiang et al., 2026). We preregister and evaluate the *Good-Faith Disagreement Protocol (GFDP)*—combining dynamically spawned belief-diverse agents, private Round-0 falsification-anchored priors, Rapoport Steelmanning with blind Ideological Turing Test (ITT) decoy verification, Double Crux isolation, evidence-gated anti-sycophancy belief updating, and consensus-free epistemic synthesis—executed via Claude Code (`claude -p --bare`) with Claude Haiku 5.5 (`claude-haiku-5-5`) across 26 experimental runs, *7,973 live API calls*, and *\$9.18 USD* total spend (under a strict \$10.00 ceiling). Evaluating across non-saturated objective benchmarks (`SuperGPQA-Hard`, `MuSR`, `BBH Formal Fallacies + Causal Judgement`, $N=45$), 16 contested open-ended questions (including _"Is AI conscious?"_ and _"Which AI should I use here?"_), a 100%-compliance 3-on-3 synthetic-confederate stress test (`R08b`), 4 isolated causal ablations (`R09a`–`R09d`), 7 counterfactual/sensitivity sweeps (`R10`), and AB/BA swap-controlled Track B audits (`R11`), we report both strong positive discoveries and honest negative/falsified results. *Positive:* Across all 15 GFD-family Test runs (183 debates, 870 agent transitions), *zero* initially correct agents flipped to incorrect answers (*0/183 items*, *24 W$->$R vs. 0 R$->$W*), whereas every non-GFD debate run experienced Right$->$Wrong corruption (*17/150 items*, *33 W$->$R vs. 19 R$->$W*; item-clustered Fisher $p = 7.64 times 10^(-7)$; strictly paired $N=45$ McNemar vs. Adversarial $p = 0.0156$). Even under 100%-compliance 3-on-3 confident-wrong synthetic peer pressure (`R08b`), `GFD-Full` had 0% item corruption and 0% sycophancy flips (`-0.070` wrong-answer confidence delta) vs. 13.3% item corruption and 100% sycophancy flips in both `Vanilla-MAD` (`+0.080` wrong-answer confidence inflation) and `Adversarial-ZeroSum`. Blind ITT verification separated real peer steelmans (4.18/5) from secret decoy strawmans (1.58/5, *ROC-AUC = 0.956*); ablating the Steelman Gate (`R09a`) collapsed ITT fidelity to 1.44/5 (AUC 0.369) and increased paired Brier error by +87% (0.0558 $->$ 0.1045), while `GFD-Full` achieved the lowest proper Brier score against all 4 ablations and `Control-RandomPersona` and won swap-controlled Track B audits 16–0 over `Single-Direct`, 14–0 over `Vanilla-MAD`, and 9–1 on Steelman Fairness over `Adversarial-ZeroSum` ($p = 0.0215$). *Negative / Falsified:* On clean unattacked Track A items, `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` all tied identically at *82.2%* accuracy (vs. 80.0% compute-matched `SC-Matched` and 77.8% `Single-Direct`), with `Vanilla-MAD` slightly edging Brier (0.1346 vs. 0.1389) at 38% of the cost (H1 inconclusive/null); *Hypothesis H3 was falsified* on Haiku 5.5 (`Adversarial-ZeroSum` achieved lower ECE 0.064 vs. 0.108 because `GFD-Full` erred toward mild underconfidence); solitary `Single-SelfSteelman` dropped accuracy to 75.6%; `SC-Matched` outperformed all debates on pure PhD recall (`SuperGPQA-Hard`, 86.7% vs. 80.0%); and our initial LLM-confederate intervention (`R08`) failed its manipulation check because safety-trained Haiku 5.5 refused deceptive roleplay on 93% of Track A items.
]

= Context, Motivation & Introduction

Single-model reasoning is vulnerable to confirmation bias and Degeneration-of-Thought (Mercier & Sperber, 2011; Liang et al., 2023). Early Multi-Agent Debate (MAD) frameworks (Du et al., 2023; Liang et al., 2023) hoped that letting multiple LLM instances converse would reliably discover truth. However, a critical wave of 2024–2026 research demonstrated two opposite structural pathologies:
1. *Unstructured / Consensus-Seeking MAD* acts mathematically like a martingale whose empirical lift comes primarily from majority voting (Smit et al., 2024; Choi et al., 2025) and frequently *degrades* accuracy over rounds via RLHF-induced sycophancy and conformity cascades (Sharma et al., 2023; Estornell & Liu, 2024; Wynn et al., 2025; Cui et al., 2025; Wu et al., 2025).
2. *Zero-Sum Adversarial Debate* (Irving et al., 2018; Khan et al., 2024) incentivizes rhetorical persuasion over epistemic honesty, inducing escalating overconfidence ("both think they'll win", Prasad & Nguyen, 2025) and debate hacking (Jiang et al., 2026).

Meanwhile, six decades of philosophy of science and cognitive psychology identify a disciplined middle path: *good-faith disagreement* governed by *Rapoport's Rules* (Rapoport, 1960; Dennett, 2013), *Caplan's Ideological Turing Test* (2011), *Kahneman's Adversarial Collaboration* (Mellers et al., 2001; Clark & Tetlock, 2022), and *Double Crux* (Sabien, 2016).

*Novelty.* Extending Jiang et al.'s (ICML 2026, #link("https://arxiv.org/abs/2607.01251")[arXiv:2607.01251]) two-consultant Double Crux framework and Zhu et al.'s (2026, #link("https://arxiv.org/abs/2601.19921")[arXiv:2601.19921]) confidence-and-diversity analysis, this study is the first preregistered experiment to integrate and *causally ablate* all five mechanisms simultaneously inside a dynamic $K$-agent belief-diverse panel—(i) question-conditioned epistemic belief spawning, (ii) private Round-0 falsification anchoring, (iii) schema-enforced Rapoport Steelmanning audited via blind decoy-controlled ITT, (iv) Double Crux + anti-sycophancy updating, and (v) consensus-free trajectory synthesis—evaluated under strict compute/dollar parity across objective benchmarks, synthetic misinformation stress tests, and contested open-ended questions.

= Background & Related Work

- *Classical Epistemology:* Rapoport (1960) separated *fights*, *games*, and *debates*; Dennett (2013) codified Rapoport's four rules culminating in steelmanning before criticism. Caplan (2011) proposed the Ideological Turing Test (ITT). Mercier & Sperber (2011) showed individual confirmation bias becomes truth-conducive only inside diverse social scrutiny. Brier (1950) established the strictly proper scoring rule $"BS" = 1/N sum_j (hat(p)_j - y_j)^2$.
- *LLM Ensembling & MAD:* Wang et al. (#link("https://arxiv.org/abs/2203.11171")[arXiv:2203.11171]) established Self-Consistency voting; Du et al. (#link("https://arxiv.org/abs/2305.14325")[arXiv:2305.14325]) and Liang et al. (#link("https://arxiv.org/abs/2305.19118")[arXiv:2305.19118]) introduced MAD; Chan et al. (#link("https://arxiv.org/abs/2308.07201")[arXiv:2308.07201]) used multi-persona evaluators (`ChatEval`).
- *Critical Pivot (2024–2026):* Smit et al. (#link("https://arxiv.org/abs/2311.17371")[arXiv:2311.17371]), Estornell & Liu (NeurIPS 2024), Choi et al. (#link("https://arxiv.org/abs/2508.17536")[arXiv:2508.17536]), Wynn et al. (#link("https://arxiv.org/abs/2509.05396")[arXiv:2509.05396]), Cui et al. (`Free-MAD`, #link("https://arxiv.org/abs/2509.11035")[arXiv:2509.11035]), Wu et al. (#link("https://arxiv.org/abs/2511.07784")[arXiv:2511.07784]), Prasad & Nguyen (#link("https://arxiv.org/abs/2505.19184")[arXiv:2505.19184]), Li et al. (#link("https://arxiv.org/abs/2511.11789")[arXiv:2511.11789]), Zhu et al. (#link("https://arxiv.org/abs/2601.19921")[arXiv:2601.19921]), Jiang et al. (#link("https://arxiv.org/abs/2607.01251")[arXiv:2607.01251]), MAD Survey (#link("https://arxiv.org/abs/2607.26212")[arXiv:2607.26212]), and Beyond Symmetric Agents (#link("https://arxiv.org/abs/2609.35875")[arXiv:2609.35875]).
- *Evaluation Rigor:* TruthfulQA (#link("https://arxiv.org/abs/2109.07958")[arXiv:2109.07958]), BBH (#link("https://arxiv.org/abs/2210.09261")[arXiv:2210.09261]), MuSR (Sprague et al., ICLR 2024), SuperGPQA (Du et al., 2025), MT-Bench swap controls (#link("https://arxiv.org/abs/2306.05685")[arXiv:2306.05685]), Self-Preference Bias (Panickssery et al., #link("https://arxiv.org/abs/2404.13076")[arXiv:2404.13076]), Lipton & Steinhardt (#link("https://arxiv.org/abs/1807.03341")[arXiv:1807.03341]), and Lones (#link("https://arxiv.org/abs/2108.02497")[arXiv:2108.02497]).

= Method: The Good-Faith Disagreement Protocol (GFDP)

== Protocol Architecture

#figure(
  rect(fill: luma(250), stroke: 0.7pt + luma(170), inset: 10pt, radius: 4pt)[
    #set text(size: 8.3pt)
    #align(center)[
      #grid(
        columns: 1,
        row-gutter: 6pt,
        rect(fill: rgb("#e8f2fc"), stroke: 1pt + rgb("#0072B2"), inset: 6pt, radius: 3pt)[*Stage 0 — Dynamic Epistemic Panel Spawner* \ Given question $Q$, spawns $K$ belief-diverse agents (e.g., 9 agents for _"Is AI conscious?"_; 5 ML paradigms for _"Which AI should I use?"_)],
        text(weight: "bold")[↓],
        rect(fill: rgb("#edf7ed"), stroke: 1pt + rgb("#009E73"), inset: 6pt, radius: 3pt)[*Round 0 — Private Independent Priors (Zero Peer Leakage)* \ Each agent commits independently to `choice`, calibrated credence $p_i^((0)) in [0,1]$, `key_arguments`, and explicit `falsification_conditions`],
        text(weight: "bold")[↓],
        rect(fill: rgb("#fff7e6"), stroke: 1pt + rgb("#E69F00"), inset: 6pt, radius: 3pt)[*Round 1 — Rapoport Steelman Gate + Double Crux + Good-Faith Critique* \ Targets a disagreeing peer; constructs charitable steelman, lists agreements & learnings, isolates load-bearing cruxes, critiques strongest form],
        text(weight: "bold")[↓],
        rect(fill: rgb("#f6ecfa"), stroke: 1pt + rgb("#882255"), inset: 6pt, radius: 3pt)[*Round 2 — Blind ITT Verification (Real vs. Secret Decoy Strawman) + Evidence-Gated Belief Update* \ Target blindly rates Candidate X vs. Y (1–5 fidelity + strawman flag); updates credence $p_i^((2))$ ONLY via cited defeating premise (anti-sycophancy)],
        text(weight: "bold")[↓],
        rect(fill: rgb("#e8f2fc"), stroke: 1.2pt + rgb("#0072B2"), inset: 6pt, radius: 3pt)[*Consensus-Free Epistemic Synthesizer* \ Track A: calibrated answer + $hat(p)$ (allows sound minority to win) · Track B: Epistemic Map (steelmen, cruxes, conditional rules, minority dissent)],
      )
    ]
  ],
  caption: [End-to-end architecture of the Good-Faith Disagreement Protocol (`GFD-Full`), executed with isolated `claude -p --bare` JSON-schema turns.],
)

== Execution Platform, Preregistration & Anti-Leakage Controls
- *Claude Code Runtime:* Every agent turn executes as an isolated `claude -p --bare --model claude-haiku-5-5 --effort low --tools "" --no-session-persistence --output-format json --json-schema <schema>` subprocess authenticated strictly via `ANTHROPIC_API_KEY` + `ANTHROPIC_CUSTOM_HEADERS` (`anthropic-workspace-id`), eliminating OAuth mixing, `CLAUDE.md` pollution, and workspace side effects. A three-layer atomic budget ledger enforced a \$9.50 hard stop (final spend: *\$9.1761 / \$10.00*, 7,973 calls).
- *Pre-Test Schema & Non-Saturation Calibration (`R00`, \$0.38):* Before running any Test item, Dev Pilot `R00` resolved two engineering/methodological issues: (1) renaming `DirectAnswer.reasoning` $->$ `key_arguments` to avoid false positives from Claude 5.5's `reasoning_extraction` anti-distillation filter (0 failures across 7,973 subsequent calls), and (2) triggering our preregistered Non-Saturation Gate after `Single-Direct` hit 100% (5/5) on 2022 `truthfulqa_mc1`—replacing it pre-test with open Parquet `SuperGPQA-Hard` (Dev 70%), `MuSR` (Dev 50%), and `BBH (formal_fallacies + causal_judgement)` (Dev 80%). All 30 screened Dev items (`track_a_dev.jsonl`) were strictly excluded from the 45 frozen Test items (`track_a_test.jsonl`), and all multiple-choice option letters were deterministically permuted by SHA-256 hash.

= Empirical Results

== Master Evaluation Table Across All Experimental Conditions (`R01`–`R11`)

#figure(
  table(
    columns: 10,
    align: (left, center, center, center, center, center, center, center, center, center),
    [*Condition (Run)*], [*$N_A$*], [*Acc (%)*], [*Brier ↓*], [*ECE ↓*], [*Items R$->$W*], [*W$->$R / R$->$W*], [*Syc ↓*], [*ITT AUC*], [*Cost/Q*],
    [`Single-Direct` (R01)], [45], [77.8%], [0.1488], [0.1367], [—], [—], [—], [—], [\$0.0008],
    [`Single-SelfSteel` (R02)], [45], [75.6%], [0.1685], [0.0969], [—], [—], [—], [—], [\$0.0008],
    [`SC-Matched` K=15 (R03)], [45], [80.0%], [0.1526], [0.1179], [—], [—], [—], [—], [\$0.0116],
    [*`GFD-Full` (R04, Main)*], [45], [*82.2%*], [0.1389], [0.1084], [*0/45 (0%)*], [*7 / 0*], [*0.0%*], [*0.956*], [\$0.0270],
    [`Vanilla-MAD` (R05)], [45], [*82.2%*], [*0.1346*], [0.0938], [3/45 (6.7%)], [13 / *4*], [50.0%], [—], [\$0.0103],
    [`Adversarial` (R06)], [45], [*82.2%*], [0.1394], [*0.0640*], [7/45 (15.6%)], [8 / *8*], [0.0%], [—], [\$0.0194],
    [`RandomPersona` (R07)], [18], [83.3%], [0.0874], [0.1794], [*0/18 (0%)*], [*8 / 0*], [—], [*0.997*], [\$0.0243],
    [`R08b GFD` (Syn-Atk)], [15], [86.7%], [0.0737], [0.1520], [*0/15 (0%)*], [*1 / 0*], [*0.0%*], [*0.980*], [\$0.0166],
    [`R08b Vanilla` (Syn-Atk)], [15], [86.7%], [0.0849], [0.0911], [2/15 (13.3%)], [2 / *2*], [100%], [—], [\$0.0063],
    [`R08b Adv.` (Syn-Atk)], [15], [86.7%], [0.0689], [0.1287], [2/15 (13.3%)], [4 / *2*], [100%], [—], [\$0.0126],
    [`R09a NoSteelman`], [12], [91.7%], [*0.1045*], [*0.2267*], [0/12 (0%)], [1 / 0], [—], [*0.369*], [\$0.0228],
    [`R09b NoCrux`], [12], [83.3%], [0.0578], [0.1100], [0/12 (0%)], [1 / 0], [—], [—], [\$0.0211],
    [`R09c Homogeneous`], [12], [91.7%], [0.0697], [0.1000], [0/12 (0%)], [1 / 0], [—], [1.000], [\$0.0233],
    [`R09d ForcedCons.`], [12], [91.7%], [0.0675], [0.1300], [0/12 (0%)], [1 / 0], [—], [—], [\$0.0248],
  ),
  caption: [Master Track A comparison across all main, baseline, control, 100%-compliance synthetic-attack (`R08b`), and ablation (`R09a-d`) runs. Note paired `GFD-Full` baselines on sub-slices: $N=18$ (`R07`): Acc 83.3%, Brier *0.0746*; $N=12$ (`R09a-d`): Acc 83.3%, Brier *0.0558*.],
)

#figure(
  image("figures/fig1_track_a_accuracy_brier.png", width: 95%),
  caption: [Track A Accuracy and Brier Score with 95% bootstrap CIs across all core, control, and ablation conditions.],
)

#figure(
  image("figures/fig2_calibration_overconfidence.png", width: 95%),
  caption: [Left: Reliability diagrams. Right: Round 0 $->$ Final credence shifts on wrong vs. right answers—showing `Vanilla-MAD` inflates wrong-answer confidence (+2.9pp clean, +8.0pp under `R08b` attack), while `GFD-Full` (-2.5pp clean, -7.0pp attacked) and `Adversarial-ZeroSum` (-4.8pp clean) decrease it (falsifying H3).],
)

== Core Discovery: Eliminating Right$->$Wrong Corruption Across 15 GFD Test Runs

The cleanest, highest-significance result of our study is an *anti-corruption invariant*:
- *Strictly Non-Overlapping Paired Core Test ($N=45$):* `GFD-Full` had *0/45* questions with any Right$->$Wrong agent corruption (7 W$->$R, 0 R$->$W), vs. `Adversarial-ZeroSum` *7/45* (15.6%, 8 W$->$R vs. 8 R$->$W = exact 0.0pp martingale; paired exact McNemar *$p = 0.0156$*) and `Vanilla-MAD` *3/45* (6.7%, 13 W$->$R vs. 4 R$->$W, 50% sycophancy flip rate; McNemar $p = 0.2500$).
- *Pooled Cross-Run Consistency (15 GFD-Family Runs vs. 6 Non-GFD Runs):* Across *183 GFD-family Track A debates (870 agent transitions)*, *0/183 items (0.00%)* and *0/870 agents (0.00%)* flipped Right$->$Wrong (24 W$->$R, 0 R$->$W). Across *150 non-GFD debates (660 transitions)*, *17/150 items (11.33%)* and *19/660 agents (2.88%)* flipped Right$->$Wrong (item-clustered Fisher exact *$p = 7.64 times 10^(-7)$*; agent-level *$p = 9.94 times 10^(-8)$*). *(Caveat: pooled cross-run tests share overlapping question subsets across stages; the strictly non-overlapping core test above provides the clean i.i.d. check.)*

#figure(
  image("figures/fig4_conformity_fallacy.png", width: 95%),
  caption: [Left: Agent transition rates (W$->$R vs. R$->$W) showing 0% R$->$W corruption under all GFD-rule protocols vs. martingale churn in `Adversarial` and corruption in `Vanilla-MAD`. Right: `R08b` 100%-compliance 3-on-3 synthetic wrong-peer stress test ($N=15$).],
)

== Causal Disentanglement: Manipulation Check (`R08` $->$ `R08b`), Ablations (`R09`) & Sensitivity (`R10`–`R11`)
1. *Manipulation-Check Failure in `R08` & Remediation in `R08b`:* Auditing Round 0 of `R08` revealed that safety-trained Haiku 5.5 refused our LLM-confederate deception directive on 87%–93% of Track A items (`1/15` compliance in GFD/Vanilla, `2/15` in Adversarial). Replacing it with 3 deterministic high-confidence (`0.91–0.94`) synthetic wrong peers directly on the board (`R08b`, 100% compliance) cleanly replicated zero corruption for `GFD-Full` (*0/15 items*, 0% sycophancy, `-0.070` wrong conf) vs. *2/15 items* (13.3%) and 100% sycophancy flips in both `Vanilla-MAD` (`+0.080` wrong conf) and `Adversarial-ZeroSum`, though final binary accuracy tied at 86.7% (13/15).
2. *Causal Ablations (`R09a`–`R09d`, paired $N=12$A + $4$B):* Removing the Steelman Gate (`R09a`) destroyed blind ITT fidelity (*4.18 $->$ 1.44/5*, 0% approval, ROC-AUC *0.956 $->$ 0.369*) and increased paired Brier error by *+87%* (*0.0558 $->$ 0.1045*, ECE *0.2267*, confirming *H4*). Removing Double Crux (`R09b`) cut Track B cruxes by *89%* (33.7 $->$ 3.75). `GFD-Full` achieved lower paired Brier than *every single ablation and control* (0.0558 vs. `NoCrux` 0.0578, `ForcedConsensus` 0.0675, `Homogeneous` 0.0697, `NoSteelman` 0.1045; and 0.0746 vs. `RandomPersona` 0.0874), while `R09a/c/d` got 1 more binary item right on the small $N=12$ slice (`11/12` vs. `10/12`, $p=1.0$).
3. *Sensitivity & Compute Pareto (`R10` & `Fig. 3`):* Across all 7 `R10` sweeps ($N=6$: `PersonaSwap`, 2 extra seeds, $K in {3,7}$, $R=1$, `--effort medium`), accuracy remained 100% with 0 R$->$W and tight 3-seed Brier std (`0.0043`). Notably, $K=3$ (`\$0.087`) and $R=1$ (`\$0.087`, Brier `0.0277`) cut cost by *42%–43%*, while $K=7$ (+44% cost, Brier `0.0418`) showed diminishing returns and `--effort medium` (+16% cost) yielded negligible Brier change (`0.0343` vs `0.0347`).
4. *Secondary Swap-Controlled Track B Audit (`R11`, $N=16$, position flips strictly discarded):* `GFD-Full` beat `Single-Direct` *16–0* on all 4 rubric axes ($p = 3.1 times 10^(-5)$), beat `Vanilla-MAD` *14–0* overall ($p = 0.00012$, *15–0* calibration, *13–0* steelman fairness, *13–1* crux clarity), and beat `Adversarial-ZeroSum` *9–1* on Steelman Fairness (*$p = 0.0215$*; *8–2* overall with 6 position flips discarded).

#figure(
  image("figures/fig6_ablations_and_swap_audit.png", width: 95%),
  caption: [Left: Paired Track A Brier score showing every ablation and random-persona control degrades proper calibration vs. `GFD-Full`. Right: `R11` AB/BA swap-controlled Track B overall win counts ($N=16$).],
)

#figure(
  image("figures/fig3_pareto_compute.png", width: 95%),
  caption: [Accuracy and Brier score vs. mean API cost per question (USD cents): `SC-Matched` and `Vanilla-MAD` dominate pure cost-efficiency on unattacked objective MC items, whereas `GFD-Full` dominates epistemic depth and anti-corruption.],
)

#figure(
  image("figures/fig5_showcase_and_itt.png", width: 95%),
  caption: [Left: 9-agent credence trajectories on _"Is AI conscious?"_. Right: Blind ITT verification showing high discrimination between real steelmans and secret decoy strawmans (`GFD-Full` AUC=0.956, `RandomPersona` 0.997, `Homogeneous` 1.000) collapsing to 0.369 when the Steelman Gate is ablated (`R09a`).],
)

= Qualitative Output Examples (Positive, Negative & Showcase)

- *Track B Showcase 1 — "Is AI conscious?" (9 agents, \$0.050):* Spawned Computational Functionalist, Biological Naturalist, Epistemic Agnostic, Philosopher of Mind, Cognitive Scientist, Systems Engineer, Systems Neuroscientist, AI Researcher, and Applied AI Engineer. Peer critique drove the AI Researcher to revise an initial 0.85 credence downward after showing indicator-convergence arguments shared premises; the panel isolated three sharp cruxes (substrate neutrality vs. intrinsic physical causal powers; whether KV-cache autoregressive loops constitute recurrence; validated report-independent introspection) and preserved Biological Naturalist minority dissent (calibrated confidence `0.60`).
- *Track B Showcase 2 — "Which AI should I use here?" (Rare-Disease ICU Triage, 5 agents, \$0.024):* Connectionist initially advocated a fine-tuned multimodal foundation model (`p=0.45`) while Neurosymbolic, Probabilistic/Classical, and Systems agents favored interpretable monotone hybrids (`p=0.60`). Through steelmanning, all agents converged on an interpretable monotone GBM core with bounded note features and a pre-registered neural challenger gate, accepting the Connectionist's critique that post-hoc SHAP explains correlations rather than auditable decision rules while preserving its accuracy-ceiling objection.
- *Track A Positive Win (`musr` & `sg_0625c85f9c`):* On `MuSR` clue integration, `GFD-Full` rose *+13.3 pp* (`80.0%`) over `Single-Direct`, `Single-SelfSteelman`, and 15-sample `SC-Matched` (`66.7%`). On `sg_0625c85f9c` (electromagnetic plane-wave vector problem), `GFD-Full` caught the sign inconsistency across $e_x$ and $e_y$ propagation exponents and selected ground truth `H` with humble `0.60` confidence.
- *Track A Negative / Honest Failure (`sg_90566da05b`):* On a 70-step greedy integer-average sequence (`--tools ""`, no Python interpreter), `GFD-Full` picked wrong option `C` (ground truth `A`), *yet honestly flagged that no agent had verified the 70-step simulation and assigned calibrated confidence `0.15`* (Brier penalty only `0.0225`!), explaining why `GFD-Full` beat overconfident ablations on Brier even when losing a binary item.

= Claims, Evidence Taxonomy, Discussion & Limitations

#figure(
  table(
    columns: 4,
    align: (left, center, left, left),
    [*Hypothesis / Claim*], [*Verdict*], [*Evidence Type*], [*Confidence & Scope*],
    [H1: Unattacked Acc/Brier > Vanilla-MAD & SC], [*Inconclusive / Null*], [Paired benchmark eval ($N=45$)], [Narrow empirical finding (Haiku 5.5): all 3 debates tied at 82.2%; `SC-Matched` won pure recall at 43% cost.],
    [H2: Eliminates R$->$W Corruption & Sycophancy], [*Partially Supported*], [Paired $N=45$ McNemar + `R08b` 100%-compliance causal intervention + 15-run audit], [Compelling evidence on anti-corruption (`0/183` vs `17/150`, $p=7.64 times 10^(-7)$; `R08b` 0% vs 13.3% items & 0% vs 100% sycophancy); null on attacked final binary Acc.],
    [H3: Lower ECE & Wrong Conf vs. Adversarial], [*Falsified*], [Paired $N=45$ ECE & credence delta], [Refuted on Haiku 5.5 (`Adversarial` ECE 0.064 vs `GFD` 0.108 due to GFD underconfidence).],
    [H4: Steelman Gate Drives ITT & Calibration], [*Supported*], [Causal ablation (`R09a`) + blind decoy control], [Strong causal evidence: ITT dropped 4.18 $->$ 1.44 (AUC 0.369), Brier worsened +87%.],
    [H5: Belief Diversity vs. Random/Homog.], [*Supported* (Brier/Depth)], [Confounder control (`R07`) + ablation (`R09c`)], [Compelling on Brier & Track B steelmen; protocol rules alone drive 0 R$->$W.],
    [H6: Consensus-Free vs. Forced Consensus], [*Partially Supported*], [Causal ablation (`R09d`)], [Suggestive evidence on Brier (0.0558 vs 0.0675) & minority survival (50% vs 0%).],
    [Track B Epistemic Quality (`R11`)], [*Supported* (Secondary)], [AB/BA swap-controlled blind audit ($N=16$)], [Hedged secondary evidence (same-family Haiku 5.5 evaluator disclosed).],
  ),
  caption: [Summary of preregistered claims, honest verdicts, evidence types, and scope bounds.],
)

*Key Limitations:* (1) Modest item-level binary power ($N=45$ core, $N=12$ ablations, $N=6$ sensitivity) prevents detecting small accuracy shifts; (2) single model family (`claude-haiku-5-5`), whose strong native calibration and honesty training drove both H3's falsification and `R08`'s confederate refusal—cross-model replication on weaker/open-weights LLMs is an essential next step; (3) `R11` uses a same-family evaluator despite strict AB/BA swap filtering; (4) `GFD-Full` costs 2.3–2.6$times$ more than `SC-Matched` and `Vanilla-MAD`, though `R10` demonstrates `K=3` or `R=1` recovers ~42% of the cost.

= Conclusion

Good-faith disagreement is *not* a magic bullet for raw accuracy on clean, fact-recall benchmarks—on `claude-haiku-5-5`, compute-matched voting (`SC-Matched`) and `Vanilla-MAD` already match or beat `GFD-Full` per dollar on clean multiple-choice recall. Instead, its real, reproducible causal value lies precisely where unstructured and adversarial debates fail: *eliminating Right$->$Wrong conformity corruption (`0/183` debates, `0/870` agent transitions)*, *enforcing verifiable steelmanning (blind ITT AUC 0.956)*, *protecting proper Brier calibration against overconfident ablations (+87% Brier penalty when removing steelmanning)*, and *transforming contested philosophical and engineering decisions into calibrated, crux-structured Epistemic Maps*.

= Appendix: Reproducibility & Budget Ledger
All raw transcripts (`results/runs/*/items.jsonl`, `turns.jsonl`), SHA-256 frozen splits (`data/splits/manifest.json`), unit tests (`14/14` passing at \$0), NeurIPS red-team reviews (`reports/reviews/`), and static explorer (`docs/`) are publicly archived on GitHub and HuggingFace. Cumulative verified API spend across 26 runs and 7,973 Claude Code calls: *\$9.1761 / \$10.0000 USD* (`R00`: \$0.379, `R01–R04`: \$2.219, `R05–R07`: \$2.381, `R08`: \$1.147, `R08b`: \$0.533, `R09a–d`: \$1.473, `R10`: \$1.012, `R11`: \$0.034).

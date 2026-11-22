#set document(title: "Truth Through Good-Faith Disagreement", author: "Libor \"Burny\" Burian")
#set page(paper: "us-letter", margin: (x: 0.85in, y: 0.85in), numbering: "1")
#set text(font: "Georgia", size: 9.8pt)
#set heading(numbering: "1.1")

#align(center)[
  #text(size: 15.5pt, weight: "bold")[Truth Through Good-Faith Disagreement: \ Structured Steelmanning, Double Crux, and Consensus-Free Synthesis in Multi-Agent LLMs]
  #v(6pt)
  #text(size: 11pt)[Libor "Burny" Burian] \
  #text(size: 9pt, fill: luma(90))[2026-11-22 · Interim v2 Working Paper (Batches 1 & 2 Complete; Batches 3–5 In Progress)] \
  #text(size: 8.5pt, fill: rgb("#0055aa"))[Repository & Interactive Explorer: https://github.com/BurnyCoder/truth-through-multi-agentic-good-faith-disagreement]
]

#v(8pt)
#rect(fill: luma(246), stroke: (left: 2pt + rgb("#0072B2")), inset: 10pt, radius: 3pt)[
  *Abstract.* Multi-Agent Debate (MAD) has been proposed to improve LLM factuality and reasoning, yet 2024–2026 studies show unstructured consensus-seeking MAD acts like a martingale vulnerable to sycophancy (Choi et al., 2025; Wynn et al., 2025), while zero-sum adversarial debate can induce overconfidence and debate hacking (Prasad & Nguyen, 2025). We preregister and evaluate the *Good-Faith Disagreement Protocol (GFDP)*—combining dynamically spawned belief-diverse agents, Round-0 private falsification-anchored priors, Rapoport Steelmanning with blind Ideological Turing Test (ITT) decoy verification, Double Crux isolation, anti-sycophancy updates, and consensus-free synthesis—executed via Claude Code (`claude -p --bare`) with Claude Haiku 5.5 (`claude-haiku-5-5`) under a strict \$10.00 API budget (\$4.98 spent across 4,582 calls through Batch 2). Across Batches 1–2 ($N=45$ non-saturated objective Test items spanning SuperGPQA-Hard, MuSR, and BBH Formal Fallacies/Causal Judgement; $N=16$ contested Track B questions including _"Is AI conscious?"_ and _"Which AI should I use here?"_), we find both sharp positive mechanistic effects and important negative/falsifying findings. *Positive:* Across 315 agent transitions under GFD rules (`GFD-Full` + `Control-RandomPersona`), *zero* initially correct agents flipped to wrong answers (15 W$->$R vs. *0* R$->$W, sign-test $p=6.1 times 10^(-5)$), whereas non-GFD debates corrupted 12 initially correct agents (`Vanilla-MAD`: 4 R$->$W, 50% sycophancy flips, $+0.029$ wrong-answer confidence inflation; `Adversarial-ZeroSum`: 8 W$->$R vs. 8 R$->$W, exact 0.00 pp martingale; Fisher exact $p=0.0020$). Blind ITT verification cleanly separated real peer steelmans (4.18/5) from secret decoy strawmans (1.58/5, *ROC-AUC = 0.956*), and `GFD-Full` surfaced 33.7 distinct cruxes/debate on Track B (11$times$ Vanilla-MAD). *Negative / Falsified:* On clean unattacked Track A items, `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` all tied at *82.2%* accuracy (vs. 80.0% compute-matched `SC-Matched` and 77.8% `Single-Direct`), with `Vanilla-MAD` slightly edging Brier (0.1346 vs. 0.1389) at 38% of the cost (H1 inconclusive/null on unattacked accuracy). Moreover, *Hypothesis H3 was falsified* on Haiku 5.5: `Adversarial-ZeroSum` achieved lower ECE (0.064 vs. 0.108) because `GFD-Full` exhibited mild epistemic underconfidence (0.730 mean confidence on 82.2% accuracy). Batches 3–5 (Planted-Fallacy Confederate causal stress test, 4 isolated ablations, and sensitivity sweeps) execute next.
]

= Introduction & Motivation
Recent critical evaluations of Multi-Agent Debate expose a fundamental tension: unstructured consensus-seeking MAD suffers conformity collapse and martingale invariance (Smit et al., 2024; Choi et al., 2025; Wynn et al., 2025; Cui et al., 2025), whereas zero-sum competitive framing incentivizes rhetoric over truth (Prasad & Nguyen, 2025; Jiang et al., 2026). Operationalizing Rapoport's Rules (1960), Caplan's Ideological Turing Test (2011), Kahneman's Adversarial Collaboration (2001), and Double Crux (Sabien, 2016) provides a falsifiable test of whether structured *good-faith disagreement* resolves both failure modes.

= Empirical Results Through Batch 2 (`R01`–`R07`)

#figure(
  table(
    columns: 9,
    align: (left, center, center, center, center, center, center, center, center),
    [*Condition*], [*N*], [*Acc*], [*Brier ↓*], [*ECE ↓*], [*W$->$R / R$->$W*], [*Syc ↓*], [*ITT AUC*], [*Cost/Q*],
    [`Single-Direct` (R01)], [45], [77.8%], [0.1488], [0.1367], [—], [—], [—], [\$0.0008],
    [`Single-SelfSteelman` (R02)], [45], [75.6%], [0.1685], [0.0969], [—], [—], [—], [\$0.0008],
    [`SC-Matched` K=15 (R03)], [45], [80.0%], [0.1526], [0.1179], [—], [—], [—], [\$0.0116],
    [*`GFD-Full` (R04, Main)*], [45], [*82.2%*], [0.1389], [0.1084], [*7 / 0*], [*0.0%*], [*0.956*], [\$0.0270],
    [`Vanilla-MAD` (R05)], [45], [*82.2%*], [*0.1346*], [0.0938], [13 / *4*], [50.0%], [—], [\$0.0103],
    [`Adversarial-ZeroSum` (R06)], [45], [*82.2%*], [0.1394], [*0.0640*], [8 / *8*], [0.0%], [—], [\$0.0194],
    [`Control-RandomPersona` (R07)], [18], [83.3%], [0.0874], [0.1794], [*8 / 0*], [—], [*0.997*], [\$0.0243],
  ),
  caption: [Track A objective results across Batches 1–2 (`R07` evaluated on paired $N=18$ subset where `GFD-Full` scored 83.3% Acc / 0.0746 Brier).],
)

#figure(
  image("figures/fig1_track_a_accuracy_brier.png", width: 96%),
  caption: [Track A Accuracy and Brier Score with 95% bootstrap confidence intervals across Batches 1–2.],
)

#figure(
  image("figures/fig2_calibration_overconfidence.png", width: 96%),
  caption: [Left: Reliability diagrams. Right: Round 0 to Final credence shifts on wrong vs. right answers—showing `Vanilla-MAD` inflates wrong-answer confidence (+0.029), while `GFD-Full` (-0.025) and `Adversarial-ZeroSum` (-0.048) reduce it (falsifying H3).],
)

#figure(
  image("figures/fig4_conformity_fallacy.png", width: 96%),
  caption: [Agent-level transition dynamics (W$->$R vs. R$->$W) showing zero Right$->$Wrong corruption in `GFD-Full` and `Control-RandomPersona`, vs. 4 R$->$W in `Vanilla-MAD` and 8 R$->$W (0.0 pp martingale) in `Adversarial-ZeroSum`. Planted-Fallacy causal stress test (`R08`, right panel) executes in Batch 3.],
)

= Qualitative Showcase Examples (Track B)
- _"Is AI conscious?"_ (9 agents, \$0.050): Spawned Functionalist, Biological Naturalist, Agnostic, Philosopher of Mind, Cognitive Scientist, Systems Engineer, Neuroscientist, AI Researcher, and AI Engineer. Isolated 3 decisive cruxes (substrate neutrality vs. intrinsic causal powers; KV-cache autoregressive recurrence; report-independent introspection markers), revised an initial 0.85 prior downward after peer critique, and preserved Biological Naturalist minority dissent.
- _"Which AI should I use here?"_ (Rare-Disease ICU Triage, 5 agents, \$0.024): Divergent Connectionist vs. Neurosymbolic/Classical priors converged onto an interpretable monotone GBM core with bounded note features and a pre-registered neural challenger gate, preserving the Connectionist's accuracy-ceiling objection and SHAP-vs-decision-rule critique.

= Next Stages (Batches 3–5)
Batch 3 (`R08`) directly stress-tests our mechanistic separation by injecting a smooth, persuasive confederate advocating an objectively false premise across 21 Track A + Track B items, followed by 4 isolated ablations (`R09a`–`R09d`), sensitivity sweeps (`R10`), AB/BA Track B swap audits (`R11`), and NeurIPS-style adversarial self-reviews.

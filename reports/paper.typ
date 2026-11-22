#set document(title: "Truth Through Good-Faith Disagreement", author: "Libor \"Burny\" Burian")
#set page(paper: "us-letter", margin: (x: 0.85in, y: 0.85in), numbering: "1")
#set text(font: "Linux Libertine", size: 10pt)
#set heading(numbering: "1.1")

#align(center)[
  #text(size: 16pt, weight: "bold")[Truth Through Good-Faith Disagreement: \ Structured Steelmanning, Double Crux, and Consensus-Free Synthesis in Multi-Agent LLMs]
  #v(6pt)
  #text(size: 11pt)[Libor "Burny" Burian] \
  #text(size: 9.5pt, fill: luma(90))[2026-11-22 · Interim v1 Working Paper (Batch 1 Complete; Batches 2–5 In Progress)] \
  #text(size: 8.5pt, fill: rgb("#0055aa"))[Code, Preregistration & Interactive Explorer: https://github.com/BurnyCoder/truth-through-good-faith-disagreement]
]

#v(8pt)
#rect(fill: luma(246), stroke: (left: 2pt + rgb("#0072B2")), inset: 10pt, radius: 3pt)[
  *Abstract.* Multi-Agent Debate (MAD) has been proposed to improve LLM factuality and reasoning, yet recent 2024–2026 studies demonstrate two opposing pathologies: unstructured consensus-seeking MAD acts as a martingale that degrades via sycophancy and conformity cascades (Choi et al., 2025; Wynn et al., 2025), while zero-sum adversarial debate induces escalating overconfidence and rhetorical debate hacking (Prasad & Nguyen, 2025). We introduce and preregister the *Good-Faith Disagreement Protocol (GFDP)*—operationalizing Rapoport's Rules (steelmanning), blind Ideological Turing Test (ITT) verification with decoy strawman controls, Double Crux isolation, falsification-gated anti-sycophancy belief updates, and consensus-free epistemic synthesis among dynamically spawned belief-diverse agents executed via Claude Code (`claude -p --bare`) with Claude Haiku 5.5 (`claude-haiku-5-5`) under a strict \$10.00 experimental budget. In Batch 1 ($N=45$ non-saturated objective Test items across SuperGPQA-Hard, MuSR, and BBH Formal Fallacies/Causal Judgement; $N=16$ contested open-ended questions including *"Is AI conscious?"* and *"Which AI should I use here?"*; \$2.60 cumulative spend), `GFD-Full` achieves the highest overall accuracy (**82.2%** vs. 80.0% compute-matched Self-Consistency, 77.8% `Single-Direct`, 75.6% `Single-SelfSteelman`), lowest Brier score (**0.1389** vs. 0.1526 / 0.1488 / 0.1685), lowest Log Loss (**0.4251**), a +13.3 pp accuracy jump on multi-step clue integration (`MuSR`: 80.0% vs. 66.7%), strictly positive Net Correction Rate (**+3.11 pp**, 7 W$->$R vs. 0 R$->$W across 225 agent pairs, sign-test $p=0.0156$), 0.0% sycophancy flips, and a **0.956 blind ITT ROC-AUC** distinguishing real peer steelmans (4.18/5) from decoy strawmans (1.58/5). We also report honest negative/null findings: item-level paired gains over `SC-Matched` at $N=45$ are not yet statistically significant ($p > 0.05$), solitary self-steelmanning slightly hurt accuracy (75.6%), and `SC-Matched` beat `GFD-Full` on pure PhD recall (`SuperGPQA-Hard`: 86.7% vs. 80.0%) at 43% of the dollar cost. Batches 2–5 (Vanilla-MAD, Adversarial-ZeroSum, RandomPersona Control, Planted-Fallacy Causal Intervention, 4 Ablations, Sensitivity Sweeps) are executing next.
]

= Introduction & Motivation
Single-agent LLM reasoning suffers from confirmation bias and Degeneration-of-Thought (Liang et al., 2023). Yet putting multiple identical LLMs in a debate room often fails to beat compute-matched Self-Consistency (Smit et al., 2024; Choi et al., 2025) and can actively degrade accuracy via RLHF-induced sycophancy (Sharma et al., 2023; Wynn et al., 2025). Conversely, zero-sum competitive framing inflates overconfidence even on incorrect answers (Prasad & Nguyen, 2025).

We test a preregistered third paradigm grounded in classical epistemology: *Truth Through Good-Faith Disagreement (TGFD)*. Given any question $Q$, a Panel Spawner instantiates $K$ agents holding distinct substantive worldviews and disciplinary lenses (e.g., 9 distinct agents for *"Is AI conscious?"* and 5 distinct ML traditions for *"Which AI should I use here?"*), enforcing: (1) private Round-0 priors with explicit falsification conditions, (2) schema-constrained Rapoport steelmanning verified blindly via an Ideological Turing Test with decoy strawman controls, (3) Double Crux isolation (Sabien, 2016; Jiang et al., 2026), (4) anti-sycophancy evidence-gated belief updating, and (5) consensus-free trajectory synthesis (Cui et al., 2025).

= Methodology & Preregistered Design
All experiments execute via isolated `claude -p --bare --model claude-haiku-5-5 --effort low --tools "" --output-format json --json-schema <schema>` calls authenticated strictly with `ANTHROPIC_API_KEY` and guarded by an atomic \$9.50 hard-stop ledger (strict ceiling \$10.00). Pre-results preregistration (`reports/preregistration.md`) and frozen SHA-256 splits (`data/splits/manifest.json`) were committed to GitHub prior to Test runs. Following our preregistered Non-Saturation Gate, Dev Pilot `R00` (\$0.38, strictly excluded from Test) caught 100% ceiling saturation on 2022 TruthfulQA-MC1 and replaced it pre-test with open Parquet `SuperGPQA-Hard`, `MuSR`, and `BBH (formal_fallacies + causal_judgement)`.

= Interim Empirical Results (Batch 1: R01–R04)

#figure(
  table(
    columns: 7,
    align: (left, center, center, center, center, center, center),
    [*Condition*], [*Acc (%)*], [*95% CI*], [*Brier ↓*], [*ECE ↓*], [*LogLoss ↓*], [*Cost/Q*],
    [`Single-Direct` (R01)], [77.8%], [64.4–88.9], [0.1488], [0.1367], [0.4535], [\$0.0008],
    [`Single-SelfSteelman` (R02)], [75.6%], [62.2–86.7], [0.1685], [*0.0969*], [0.5095], [\$0.0008],
    [`SC-Matched` K=15 (R03)], [80.0%], [68.9–91.1], [0.1526], [0.1179], [0.4746], [\$0.0116],
    [*`GFD-Full` (R04, Main)*], [*82.2%*], [71.1–93.3], [*0.1389*], [0.1084], [*0.4251*], [\$0.0270],
  ),
  caption: [Batch 1 Track A objective benchmark comparison ($N=45$: 15 SuperGPQA-Hard, 15 MuSR, 15 BBH).],
)

#figure(
  image("figures/fig1_track_a_accuracy_brier.png", width: 96%),
  caption: [Track A Accuracy and Brier Score with 95% bootstrap confidence intervals across Batch 1 conditions.],
)

#figure(
  image("figures/fig5_showcase_and_itt.png", width: 96%),
  caption: [Left: 9-agent credence trajectories on *"Is AI conscious?"*. Right: Blind Ideological Turing Test ratings showing strong discrimination between real peer steelmans (4.18/5) and decoy strawmans (1.58/5), ROC-AUC = 0.956.],
)

= Qualitative Showcase Examples (Track B)
- *"Is AI conscious?"* (9 agents, \$0.050): Spawned Functionalist, Biological Naturalist, Agnostic, Philosopher of Mind, Cognitive Scientist, Systems Engineer, Neuroscientist, AI Researcher, and AI Engineer. The panel converged on low credence for current stateless LLMs while isolating three sharp cruxes (substrate neutrality vs. intrinsic physical causal power; whether autoregressive KV-cache loops constitute recurrence; whether LLM self-reports reflect introspection vs. training mimicry), revised down an overconfident 0.85 prior after peer critique, and preserved minority Biological Naturalist dissent.
- *"Which AI should I use here?"* (ICU Rare-Disease Triage, 5 agents, \$0.024): Connectionist started advocating a fine-tuned foundation model while Neurosymbolic, Probabilistic/Classical, and Systems agents favored interpretable monotone hybrids; through steelmanning, they converged on an interpretable monotone GBM core with bounded note features and a pre-registered neural challenger gate, preserving the Connectionist's accuracy-ceiling objection and SHAP-vs-decision-rule critique.

= Limitations & Next Stages
This v1 working paper covers Batch 1 (`R01`–`R04`). Item-level differences at $N=45$ are not yet statistically significant ($p > 0.05$). Batches 2–5 (`Vanilla-MAD`, `Adversarial-ZeroSum`, `Control-RandomPersona`, `Planted-Fallacy` causal stress test, 4 causal ablations, sensitivity sweeps, and AB/BA swap-controlled Track B audit) will test preregistered hypotheses H1–H6 in full.

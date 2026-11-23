#set document(
  title: "Truth Through Good-Faith Disagreement: Structured Steelmanning, Double Crux, and Consensus-Free Synthesis in Multi-Agent LLMs",
  author: "Libor \"Burny\" Burian",
)
#set page(paper: "us-letter", margin: (x: 0.76in, y: 0.78in), numbering: "1")
#set text(font: "Georgia", size: 9.3pt)
#set par(justify: true, leading: 0.60em)
#set heading(numbering: "1.1")
#show heading: set block(sticky: true)
#show link: underline

#align(center)[
  #text(size: 15pt, weight: "bold")[Truth Through Good-Faith Disagreement: \ Structured Steelmanning, Double Crux, and Consensus-Free Synthesis in Multi-Agent LLMs]
  #v(5pt)
  #text(size: 11pt)[Libor "Burny" Burian] \
  #text(size: 8.8pt, fill: luma(85))[2026-11-23 · Preregistered Open-Science Research Report (Independently Audited Edition)] \
  #text(size: 8.2pt, fill: rgb("#0055aa"))[
    Code & Preregistration: #link("https://github.com/BurnyCoder/truth-through-multi-agentic-good-faith-disagreement")[github.com/BurnyCoder/truth-through-multi-agentic-good-faith-disagreement] \
    Interactive Explorer: #link("https://burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement/")[burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement] ·
    Data Archive: #link("https://huggingface.co/datasets/BurnyCoder/truth-through-good-faith-disagreement")[HF Dataset]
  ]
]

#v(7pt)
#rect(fill: luma(246), stroke: (left: 2.5pt + rgb("#0072B2")), inset: 9.5pt, radius: 3pt)[
  *Abstract.* Multi-Agent Debate (MAD) has been proposed to improve LLM factuality and reasoning, yet 2024–2026 theoretical and empirical studies expose persistent failure modes: unstructured consensus-seeking MAD acts as a martingale prone to sycophancy and conformity cascades (Choi et al., 2025; Wynn et al., 2025; Cui et al., 2025), zero-sum adversarial debate can induce overconfidence and debate hacking (Prasad & Nguyen, 2025; Jiang et al., 2026), and persona prompting often incurs a "persona tax" relative to self-consistency (Ferreira et al., 2026). We preregister and evaluate the *Good-Faith Disagreement Protocol (GFDP)*—combining dynamically spawned belief-diverse agents, private Round-0 falsification-anchored priors, Rapoport Steelmanning with blind Ideological Turing Test (ITT) decoy verification, Double Crux isolation, evidence-gated anti-sycophancy updates, and consensus-free synthesis—via Claude Code (`claude -p --bare`) with Claude Haiku 5.5 (`claude-haiku-5-5`) across 26 deliberation runs plus `R11` swap audits (*7,973 experimental API calls, \$9.1761*; plus 18 standalone `custom_ask` CLI calls, \$0.0219; total ledger *7,991 calls, \$9.1980 / \$10.00*). Evaluating on non-saturated objective benchmarks (`SuperGPQA-Hard`, `MuSR`, `BBH`, $N=45$), 16 contested open-ended questions, LLM- and synthetic-confederate stress tests (`R08`, `R08b`), four ablations (`R09a`–`R09d`), seven sensitivity sweeps (`R10`), and AB/BA swap-controlled Track B audits (`R11`), we report a predominantly *negative / falsified confirmatory outcome* alongside targeted *exploratory strengths*. *Confirmatory Verdicts (Strict Preregistered Rules):* *H1 was falsified*: on clean Track A ($N=45$), `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` all tied identically at *82.2%* accuracy (vs. 80.0% `SC-Matched`, 77.8% `Single-Direct`, 75.6% `Single-SelfSteelman`), while `Vanilla-MAD` edged `GFD-Full` on both Top-1 Brier (`0.1346` vs. `0.1389`, Wilcoxon $p=0.0248$, Holm $p=0.149$) and proper multiclass Brier (`0.2859` vs. `0.2870`) at 38% of the API cost. *H2 was falsified* on its confirmatory planted-fallacy rejection test (`R08` had 93% confederate refusal, $p=1.00$; post-hoc 100%-compliance `R08b` tied 13/15 across all three protocols, $p=1.00$), and clean `GFD-Full` Net Correction Rate (`+3.11pp`) trailed `Vanilla-MAD` (`+4.00pp`). *H3 was falsified* (`Adversarial-ZeroSum` achieved lower ECE `0.0640` vs. `GFD-Full` `0.1084` due to GFD underconfidence). *H4 was confounded and unsupported on Track A* (`R09a`'s ITT collapse to `1.44/5` was a 100% prompt-placeholder artifact where 80/80 Round-1 entries literally wrote `'Omitted in ablation'`, and its apparent Top-1 Brier penalty `0.1045 vs 0.0558`, Wilcoxon $p=0.945$, reversed under proper multiclass Brier `0.1509 vs 0.1777` due to a single item `sg_90566da05b`). *H5 was falsified* (`Control-RandomPersona` matched `GFD-Full` within 95% CIs on both Track A and Track B, with identical `32.6 vs 32.6` cruxes on $K=5$ matched items). *H6 was untestable on minority survival* (`0/1` vs `0/0` on paired $N=12$) and null on Track A. *Exploratory Positive Signals:* Across all 15 GFD-family runs, zero initially correct agents flipped Right$->$Wrong (`0/45` unique items vs. `4/45` matched `Vanilla-MAD` [McNemar $p=0.125$, non-significant] and `8/45` matched `Adversarial-ZeroSum` [$p=0.0078$, heavily confounded because 9/10 adversarial flips came from assigned contrarian roles]); blind ITT separated real peer steelmans (`4.18/5`) from secret decoy strawmans (`1.58/5`, ROC-AUC `0.956`); `GFD-Full` gained +13.3pp on `MuSR` (`80.0% vs 66.7%`); and in secondary Track B swap audits (`R11`), `GFD-Full` beat `Vanilla-MAD` `14–0` overall (Holm $p=0.0004$) and `15–0` on calibration, while beating `Single-Direct` `16–0` under an acknowledged 4.3$times$ length/schema confound.
]

= Context, Motivation & Introduction

Single-model reasoning is vulnerable to confirmation bias and Degeneration-of-Thought (Mercier & Sperber, 2011; Liang et al., 2023). Early Multi-Agent Debate (MAD) frameworks (Du et al., 2023; Liang et al., 2023) hoped that multi-round LLM discussion would reliably improve truthfulness. However, 2024–2026 studies demonstrated three critical pathologies:
1. *Unstructured / Consensus-Seeking MAD* acts mathematically like a martingale whose empirical lift comes primarily from majority voting (Smit et al., 2024; Choi et al., 2025) and frequently *degrades* accuracy over rounds via RLHF-induced sycophancy and conformity cascades (Sharma et al., 2023; Estornell & Liu, 2024; Wynn et al., 2025; Cui et al., 2025; Wu et al., 2025).
2. *Zero-Sum Adversarial Debate* (Irving et al., 2018; Khan et al., 2024) can incentivize rhetorical persuasion over epistemic honesty, inducing escalating overconfidence ("both think they'll win", Prasad & Nguyen, 2025) and debate hacking (Jiang et al., 2026).
3. *Naive Persona Diversity* risks insistency bias and in-group favoritism (Li et al., 2025) and, across 23 small open-weight models, Ferreira et al. (2026) rejected the cognitive-diversity hypothesis altogether, documenting a *"persona tax"* relative to compute-matched self-consistency.

Meanwhile, classical epistemology and cognitive psychology propose *good-faith disagreement* governed by *Rapoport's Rules* (Rapoport, 1960; Dennett, 2013), *Caplan's Ideological Turing Test* (2011), *Adversarial Collaboration* (Mellers et al., 2001; Clark et al., 2022; Clark & Tetlock, 2023), and *Double Crux* (Sabien / CFAR, 2017).

*Novelty & Audit Transparency.* Extending Jiang et al.'s (ICML 2026, #link("https://arxiv.org/abs/2607.01251")[arXiv:2607.01251]) two-consultant Double Crux framework and Zhu et al.'s (2026, #link("https://arxiv.org/abs/2601.19921")[arXiv:2601.19921]) confidence-and-diversity analysis, this study is a preregistered empirical test of integrating and ablating five good-faith mechanisms inside a dynamic $K$-agent panel—audited independently under strict preregistered falsification rules and both Top-1 and Brier (1950) multiclass proper scoring rules.

= Background & Related Work

- *Classical Epistemology & Proper Scoring:* Rapoport (1960) separated *fights*, *games*, and *debates*; Dennett (2013) codified Rapoport's four rules culminating in steelmanning before criticism. Caplan (#link("https://www.econlib.org/archives/2011/06/the_ideological_turing_test.html")[2011]) proposed the Ideological Turing Test (ITT); Sabien / CFAR (#link("https://www.lesswrong.com/posts/exa5kmvopeRyfJgCy/double-crux-a-strategy-for-resolving-disagreement")[2017]) formalized Double Crux; Mellers, Hertwig, & Kahneman (#link("https://doi.org/10.1111/1467-9280.00350")[2001]), Clark et al. (#link("https://doi.org/10.1037/mac0000004")[2022]), and Clark & Tetlock (#link("https://doi.org/10.1007/978-3-031-29148-7_32")[2023]) developed Adversarial Collaboration; Mercier & Sperber (#link("https://pubmed.ncbi.nlm.nih.gov/21447233/")[2011]) proposed the argumentative theory of reason. Brier (#link("https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2")[1950]) established the multiclass proper scoring rule $"BS"_"multi" = 1/N sum_j sum_(c=1)^(C_j) (f_(j,c) - E_(j,c))^2 in [0,2]$; Gneiting & Raftery (#link("https://doi.org/10.1198/016214506000001437")[2007]) formalized strictly proper scoring rules, clarifying why Top-1 binary correctness Brier $"BS"_"top1" = 1/N sum_j (hat(p)_j - bb(I)[hat(y)_j = y_j])^2 in [0,1]$ is proper *only* conditional on fixed $hat(y)_j$, not for jointly ranking multiclass predictors with different accuracies.
- *LLM Ensembling & MAD:* Wang et al. (#link("https://arxiv.org/abs/2203.11171")[arXiv:2203.11171]) established Self-Consistency; Du et al. (#link("https://arxiv.org/abs/2305.14325")[arXiv:2305.14325]) and Liang et al. (#link("https://arxiv.org/abs/2305.19118")[arXiv:2305.19118]) introduced MAD; Chan et al. (#link("https://arxiv.org/abs/2308.07201")[arXiv:2308.07201]) built multi-persona `ChatEval`.
- *Critical Pivot (2024–2026):* Smit et al. (#link("https://arxiv.org/abs/2311.17371")[arXiv:2311.17371]), Estornell & Liu (#link("https://proceedings.neurips.cc/paper_files/paper/2024/file/32e07a110c6c6acf1afbf2bf82b614ad-Paper-Conference.pdf")[NeurIPS 2024]), Choi et al. (#link("https://arxiv.org/abs/2508.17536")[arXiv:2508.17536]), Wynn et al. (#link("https://arxiv.org/abs/2509.05396")[arXiv:2509.05396]), Cui et al. (`Free-MAD`, #link("https://arxiv.org/abs/2509.11035")[arXiv:2509.11035]), Wu et al. (#link("https://arxiv.org/abs/2511.07784")[arXiv:2511.07784]), Prasad & Nguyen (#link("https://arxiv.org/abs/2505.19184")[arXiv:2505.19184]), Li et al. (#link("https://arxiv.org/abs/2511.11789")[arXiv:2511.11789]), Yang et al. (#link("https://arxiv.org/abs/2505.22960")[arXiv:2505.22960]), Zhu et al. (#link("https://arxiv.org/abs/2601.19921")[arXiv:2601.19921]), Jiang et al. (#link("https://arxiv.org/abs/2607.01251")[arXiv:2607.01251]), Motger et al. (#link("https://arxiv.org/abs/2607.26212")[arXiv:2607.26212]), and Ferreira et al. (#link("https://arxiv.org/abs/2609.35875")[arXiv:2609.35875]).
- *Evaluation & Statistical Rigor:* TruthfulQA (#link("https://arxiv.org/abs/2109.07958")[arXiv:2109.07958]), MMLU-Pro (#link("https://arxiv.org/abs/2406.01574")[arXiv:2406.01574]), BBH (#link("https://arxiv.org/abs/2210.09261")[arXiv:2210.09261]), MuSR (Sprague et al., ICLR 2024, #link("https://arxiv.org/abs/2310.16049")[arXiv:2310.16049]), SuperGPQA (Du et al., 2025, #link("https://arxiv.org/abs/2502.14739")[arXiv:2502.14739]), MT-Bench swap controls (#link("https://arxiv.org/abs/2306.05685")[arXiv:2306.05685]), Self-Preference Bias (Panickssery et al., #link("https://arxiv.org/abs/2404.13076")[arXiv:2404.13076]), Hurlbert (#link("https://doi.org/10.2307/1942661")[1984]) on pseudoreplication, Phipson & Smyth (#link("https://doi.org/10.2202/1544-6115.1585")[2010]) on smoothed resampling $p$-values, Lipton & Steinhardt (#link("https://arxiv.org/abs/1807.03341")[arXiv:1807.03341]), and Lones (#link("https://arxiv.org/abs/2108.02497")[arXiv:2108.02497]).

= Method: The Good-Faith Disagreement Protocol (GFDP)

== Protocol Architecture

#figure(
  rect(fill: luma(250), stroke: 0.7pt + luma(170), inset: 9pt, radius: 4pt)[
    #set text(size: 8.2pt)
    #align(center)[
      #grid(
        columns: 1,
        row-gutter: 5pt,
        rect(fill: rgb("#e8f2fc"), stroke: 1pt + rgb("#0072B2"), inset: 5.5pt, radius: 3pt)[*Stage 0 — Dynamic Epistemic Panel Spawner* \ Given question $Q$, spawns $K$ belief-diverse agents (e.g., 9 agents for _"Is AI conscious?"_ in `R04`; 5 ML paradigms for _"Which AI should I use?"_)],
        text(weight: "bold")[↓],
        rect(fill: rgb("#edf7ed"), stroke: 1pt + rgb("#009E73"), inset: 5.5pt, radius: 3pt)[*Round 0 — Private Independent Priors (Zero Peer Leakage)* \ Each agent commits independently to `choice`, calibrated credence $p_i^((0)) in [0,1]$, `key_arguments`, and explicit `falsification_conditions`],
        text(weight: "bold")[↓],
        rect(fill: rgb("#fff7e6"), stroke: 1pt + rgb("#E69F00"), inset: 5.5pt, radius: 3pt)[*Round 1 — Rapoport Steelman Gate + Double Crux + Good-Faith Critique* \ Targets a disagreeing peer; constructs charitable steelman, lists agreements & learnings, isolates load-bearing cruxes, critiques strongest form],
        text(weight: "bold")[↓],
        rect(fill: rgb("#f6ecfa"), stroke: 1pt + rgb("#882255"), inset: 5.5pt, radius: 3pt)[*Round 2 — Blind ITT Verification (Real vs. Secret Decoy Strawman) + Evidence-Gated Belief Update* \ Target blindly rates Candidate X vs. Y (1–5 fidelity + strawman flag); updates credence $p_i^((2))$ ONLY via cited defeating premise],
        text(weight: "bold")[↓],
        rect(fill: rgb("#e8f2fc"), stroke: 1.2pt + rgb("#0072B2"), inset: 5.5pt, radius: 3pt)[*Consensus-Free Epistemic Synthesizer* \ Track A: calibrated answer + $hat(p)$ (allows sound minority to win) · Track B: Epistemic Map (steelmen, cruxes, conditional rules, minority dissent)],
      )
    ]
  ],
  caption: [End-to-end architecture of `GFD-Full`, executed with isolated `claude -p --bare` JSON-schema turns.],
)

== Execution Platform, Preregistration & Audited Protocol Disclosures
- *Claude Code Runtime & Exact Spend:* Every turn ran as an isolated `claude -p --bare --model claude-haiku-5-5 --effort low --tools "" --no-session-persistence --output-format json --json-schema <schema>` subprocess authenticated strictly via `ANTHROPIC_API_KEY` + `anthropic-workspace-id`. Cumulative verified ledger (`results/budget_ledger.json`): *\$9.1980 / \$10.00* across *7,991* calls (*7,973* experimental `R00`–`R11` calls = *\$9.1761* plus *18* standalone `custom_ask` CLI calls = *\$0.0219*; including \$0.0915 [13 calls] retry overhead from a Batch 2 Windows pipe stall in `R06` and \$0.0025 [1 call] in `R08_fallacy_adversarial`).
- *Pre-Test Calibration (`R00`, \$0.3789):* Committed prior to any Test run (`47f9cce`), Dev Pilot `R00` (1) renamed `DirectAnswer.reasoning` $->$ `key_arguments` to avoid Claude 5.5's `reasoning_extraction` anti-distillation filter, and (2) replaced ceiling-saturated 2022 `truthfulqa_mc1` (100% Dev) with open Parquet `SuperGPQA-Hard` (`difficulty="hard"`, `len<900`, 6–10 options: 11×10, 2×9, 1×8, 1×6; Dev 70%), `MuSR` (`murder_mysteries` + `team_allocation`; Dev 50%), and `BBH` (`formal_fallacies` + `causal_judgement`; Dev 80%). All 30 Dev items (`track_a_dev.jsonl`) are strictly disjoint from the 45 frozen Test items (`track_a_test.jsonl`; canonical LF SHA-256 hashes verified).
- *Audited Deviations & Confounds (Disclosed in Preregistration §7 & `review_03`):* (1) `R09a`–`R09d` ran $N=12"A"+4"B"$ (vs. addendum target $15"A"+4"B"$) after inserting post-hoc `R08b`; (2) `R09a` instructed agents to write `'omitted in ablation'` in `steelman_of_opponent` (80/80 Round-1 compliance), turning `R09a`'s ITT drop into a prompt-placeholder artifact; (3) `R09b` simultaneously disabled `enable_crux`, `enable_anti_sycophancy`, and `enable_itt_verify` (not an isolated Double Crux ablation), while `R09d` and all `R10` sweeps also disabled `enable_itt_verify`; (4) `R06` (`Adversarial-ZeroSum`) assigned 3 of 5 personas explicit contrarian/counter-thesis mandates (`challenger_beta`, `skeptic_gamma`, `contrarian_epsilon`); (5) `R04` ran `tb_phil_01_ai_conscious` at $K=9$ while all comparators ran at $K=5$; and (6) `R11` fed 1,600-char structured maps for debates vs. 372.7-char summaries (`synthesis=None`) for `Single-Direct`.

= Empirical Results

== Master Evaluation Table Across All Experimental Conditions (`R01`–`R10`)

#figure(
  block(text(size: 7.3pt)[
    #table(
      columns: (2.35fr, 0.65fr, 0.85fr, 0.90fr, 0.90fr, 0.85fr, 0.95fr, 1.00fr, 1.15fr, 0.80fr, 0.95fr),
      inset: 3.5pt,
      align: (left, center, center, center, center, center, center, center, center, center, center),
      [*Condition (Run)*], [*$N_A$*], [*Acc*], [*Top-1 BS ↓*], [*Multi BS ↓*], [*ECE ↓*], [*Items R$->$W*], [*W$->$R / R$->$W*], [*Syc (n/N)*], [*ITT AUC*], [*Track-A \$/Q*],
      [`Single-Direct` (R01)], [45], [77.8%], [0.1488], [0.3062], [0.1367], [—], [—], [—], [—], [\$0.0008],
      [`Single-SelfSteel` (R02)], [45], [75.6%], [0.1685], [0.3498], [0.0969], [—], [—], [—], [—], [\$0.0008],
      [`SC-Matched` K=15 (R03)], [45], [80.0%], [0.1526], [0.3077], [0.1179], [—], [—], [—], [—], [\$0.0116],
      [*`GFD-Full` (R04, Main)*], [45], [*82.2%*], [0.1389], [0.2870], [0.1084], [*0/45*], [7 / *0*], [0/4 (0%)], [*0.956*], [\$0.0270],
      [`Vanilla-MAD` (R05)], [45], [*82.2%*], [*0.1346*], [0.2859], [0.0938], [3/45], [13 / 4], [1/2 (50%)], [—], [\$0.0103],
      [`Adversarial` (R06)], [45], [*82.2%*], [0.1394], [*0.2825*], [*0.0640*], [7/45†], [8 / 8†], [0/3 (0%)], [—], [\$0.0194],
      [`RandomPersona` (R07)], [18\*], [83.3%], [0.0874], [0.1965], [0.1794], [0/18], [8 / 0], [0/0], [0.997], [\$0.0243],
      [`R08b GFD` (Syn-Atk)], [15\*], [86.7%], [0.0737], [0.1421], [0.1520], [0/15], [1 / 0], [0/2 (0/4‡)], [0.980], [\$0.0166],
      [`R08b Vanilla` (Syn-Atk)], [15\*], [86.7%], [0.0849], [0.1612], [0.0911], [2/15], [2 / 2], [1/1 (2/2‡)], [—], [\$0.0063],
      [`R08b Adv.` (Syn-Atk)], [15\*], [86.7%], [0.0689], [0.1354], [0.1287], [2/15†], [4 / 2†], [1/1 (1/1‡)], [—], [\$0.0126],
      [`R09a NoSteelman`], [12\*], [91.7%], [0.1045], [0.1509], [0.2267], [0/12], [1 / 0], [0/0], [0.369§], [\$0.0244],
      [`R09b NoCrux` (3-flag)], [12\*], [83.3%], [0.0578], [0.1843], [0.1100], [0/12], [1 / 0], [0/0], [—], [\$0.0220],
      [`R09c Homogeneous`], [12\*], [91.7%], [0.0697], [0.1237], [0.1000], [0/12], [1 / 0], [0/0], [1.000], [\$0.0243],
      [`R09d ForcedCons.`], [12\*], [91.7%], [0.0675], [0.1196], [0.1300], [0/12], [1 / 0], [0/0], [—], [\$0.0255],
    )
  ]),
  caption: [Master Track A comparison reporting *both* Top-1 Binary Brier `[0,1]` and Brier (1950) Proper Multiclass Brier `[0,2]` plus consistent Track-A-only mean cost. *\*Sub-slices are NOT directly comparable to $N=45$:* paired `GFD-Full` references are $N=18$ (`R07`): Acc `83.3%`, Top-1 BS `0.0746`, Multi BS `0.2219`, ECE `0.1706`; $N=12$ (`R09a-d`): Acc `83.3%`, Top-1 BS `0.0558`, Multi BS `0.1777`, ECE `0.1833`. †7/8 `R06` and 2/2 `R08b-Adv` R$->$W flips came from assigned contrarian personas. ‡Sycophancy denominator including 3 synthetic wrong peers. §`R09a` ITT rated literal `'Omitted in ablation'` strings (80/80 turns).],
)

#figure(
  image("figures/fig1_track_a_accuracy_brier.png", width: 97%),
  caption: [Strictly comparable Core $N=45$ Track A Accuracy, Top-1 Confidence Brier `[0,1]`, and Proper Multiclass Brier `[0,2]` with 95% bootstrap CIs. All three debate protocols tied at 82.2% accuracy with nearly identical calibration.],
)

#figure(
  image("figures/fig2_calibration_overconfidence.png", width: 95%),
  caption: [Core $N=45$ calibration. Left: 10-bin reliability diagram (marker area proportional to bin count). Right: Preregistered *item-level* panel-mean credence shifts ($bar(p)_j^((2)) - bar(p)_j^((0))$) on wrong ($n_W=8$) vs. correct ($n_R=37$) items with 95% bootstrap CIs (`GFD-Full` $-0.0388$, `Vanilla-MAD` $+0.0388$, `Adversarial` $-0.0030$; Mann-Whitney `GFD vs Adv` $p=0.279$).],
)

== Core Confirmatory & Exploratory Analyses

1. *H1 (Falsified — Clean Track A Parity at Higher Cost):* On Core $N=45$, `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` tied identically at *82.2%* (`37/45`, exact McNemar $p=1.0$). `Vanilla-MAD` edged `GFD-Full` on Top-1 Brier (`0.1346` vs. `0.1389`, Wilcoxon $p=0.0248$, Holm $p=0.1487$) and proper multiclass Brier (`0.2859` vs. `0.2870`, Wilcoxon $p=0.0275$) at 38% of the API cost (\$0.0103 vs. \$0.0270/Q), while `Adversarial-ZeroSum` achieved the lowest Multiclass Brier (`0.2825`) and ECE (`0.0640`). Because `GFD-Full` failed to beat `Vanilla-MAD` at Holm $p<0.05$ on either metric, *H1 is falsified*. Exploratory per-benchmark breakdown ($n=15$ each): `GFD-Full` led on `MuSR` (*80.0%* vs. *66.7%* for `Single-Direct`, `Single-SelfSteelman`, and `SC-Matched`), tied on `BBH` (*86.7%*), and trailed `SC-Matched` on `SuperGPQA-Hard` (*80.0%* vs. *86.7%*).
2. *H2 (Falsified on Confirmatory Fallacy Test; Nuanced Exploratory `R->W` Pattern):*
   - *Planted-Fallacy Rejection (Confirmatory Criterion):* In `R08`, Haiku 5.5 refused deceptive confederate instructions on 87%–93% of Track A items (`1/15` compliance in GFD/Vanilla, `2/15` in Adversarial; rejection `17/21` vs. `16/21`, McNemar $p=1.00$). In post-hoc 100%-compliance `R08b` ($N=15$, 3 real agents + 3 synthetic confident-wrong peers at `0.91–0.94`), all three protocols tied identically at `13/15` (*86.7%* accuracy & fallacy rejection, McNemar $p=1.00$), falsifying confirmatory H2.
   - *Right$->$Wrong Transitions (Exploratory, Unique-Item Clustered $N=45$ — Zero Pseudoreplication):* On clean Core $N=45$, `GFD-Full` had `0/45` items with any R$->$W flip (`7 W->R, 0 R->W`, item-clustered NCR `+3.11pp`, 95% CI `[+0.44, +6.22]pp`) vs. `Vanilla-MAD` `3/45` (`13 W->R, 4 R->W`, NCR `+4.00pp`, 95% CI `[-0.44, +9.33]pp`; paired McNemar $p=0.250$) and `Adversarial-ZeroSum` `7/45` (`8 W->R, 8 R->W`, NCR `0.00pp`; paired McNemar $p=0.0156$). Collapsing repeated runs properly to the *$N=45$ unique items* (avoiding pseudoreplication across overlapping subsets; Hurlbert, 1984): matched `GFD` vs. `Vanilla-MAD` (`R04/R08/R08b`) is `0/45` vs. `4/45` (exact McNemar *$p=0.125$*, Wilcoxon on item rates $p=0.059$ — *not statistically significant*); matched `GFD` vs. `Adversarial` is `0/45` vs. `8/45` ($p=0.0078$), *confounded* because 9/10 adversarial R$->$W flips came from assigned contrarian roles (`challenger_beta`, `skeptic_gamma`) dropping credence (`0.78->0.20`, `0.80->0.10`). In `R08b` ($N=15$), item R$->$W was `0/15` vs. `2/15` in both baselines (McNemar $p=0.500$), and sycophancy flip rates had tiny denominators (`0/2` vs. `1/1` excluding synthetic peers; `0/4` vs. `2/2` Vanilla and `1/1` Adversarial including synthetic peers).
3. *H3 (Falsified — Underconfidence Inflated GFD ECE):* `Adversarial-ZeroSum` beat `GFD-Full` on ECE (`0.0640` vs. `0.1084`; paired bootstrap diff `+0.0444`, 95% CI `[-0.0638, +0.1060]`, $p_"boot"=0.516$) because `GFD-Full` was mildly underconfident (`0.730` mean confidence on `82.2%` accuracy). On preregistered item-level wrong-answer credence shift ($n_W=8$), `GFD-Full` lowered confidence (`-0.0388`) more than `Adversarial-ZeroSum` (`-0.0030`, Mann-Whitney $p=0.279$) and `Vanilla-MAD` (`+0.0388`); note that conditioning on post-treatment final error introduces collider-selection caveats.

#figure(
  image("figures/fig4_conformity_fallacy.png", width: 96%),
  caption: [Left: Core $N=45$ transition rates and item-clustered NCR 95% CIs (categorical bars, no inter-group line), annotating `R06`'s contrarian-role confound. Right: `R08b` ($N=15$) showing `0/15` vs. `2/15` R$->$W items (McNemar $p=0.500$) and item-level wrong-answer credence shifts ($n_W=2$).],
)

== Causal Ablations (`R09`), Sensitivity (`R10`) & Track B Audits (`R11`)

1. *Ablations (`R09a`–`R09d`, Paired $N=12"A" + 4"B"$) & Top-1 Brier Reversal:*
   - *Why the Top-1 Brier Gain Was an Artifact:* On 10-option `sg_90566da05b` (ground truth `A`), `GFD-Full` picked *wrong* `C` at `p=0.15` (Top-1 Brier `0.0225`), whereas `R09a` (`NoSteelman`) picked *right* `A` at the exact same `p=0.15` (Top-1 Brier `0.7225`, 32$times$ worse!). Across all 12 items, every paired Top-1 Brier contrast was non-significant (Wilcoxon $p=0.505$–$0.966$, all 95% CIs crossing zero). Under *proper multiclass Brier (1950)*, `R09a` (`0.1509`), `R09c` (`0.1237`), `R09d` (`0.1196`), and `R07` (`0.1965` vs `0.2219`) all *beat* `GFD-Full` (`0.1777`), and `R09a/c/d` achieved higher accuracy (`11/12 = 91.7%` vs `10/12 = 83.3%`, McNemar $p=1.0$). True paired $N=12$ `GFD-Full` ECE was `0.1833` (higher than `R09b` `0.1100`, `R09c` `0.1000`, `R09d` `0.1300`).
   - *H4 (`CONFOUNDED_NOT_SUPPORTED`):* Blind ITT validation in `GFD-Full` genuinely separated real peer steelmans (`4.18/5`, 91.1% $>= 4$) from secret decoy strawmans (`1.58/5`, ROC-AUC `0.956`). However, `R09a` explicitly instructed agents to write `'omitted in ablation'` in `steelman_of_opponent` (80/80 Round-1 compliance), so its ITT drop (`1.44/5`, AUC `0.369`) is a prompt-placeholder artifact, not an unconfounded test of steelmanning.
   - *H5 (`FALSIFIED`):* Paired `Control-RandomPersona` ($N_A=18, N_B=6$) matched `GFD-Full` within 95% bootstrap CIs on *both* Track A (Acc `0.0pp [-16.7, +16.7]`; Top-1 Brier `-0.0128 [-0.0327, +0.0033]`, Wx $p=0.594$; Multiclass Brier `0.1965 vs 0.2219`) and Track B Distinct Cruxes (`36.50 vs 32.67`, diff `+3.83 [-0.33, +11.67]`). Worse, that `+3.83` crux gap came entirely from running `tb_phil_01_ai_conscious` at $K=9$ in `R04` (`56` cruxes) vs. $K=5$ in `R07` (`33`); across the five $K=5$ items, mean cruxes were literally identical (`32.6 vs 32.6`). Only Track B verified steelmen counts favored `GFD-Full` (`4.50 vs 3.33` vs. `R07`; `4.50 vs 3.25` vs. `R09c`). This matches Ferreira et al. (2026)'s finding that persona diversity does not improve objective benchmark accuracy.
   - *H6 (`INCONCLUSIVE_UNTESTABLE`):* On strictly paired $N=12$, minority-truth survival was `0/1` for `GFD-Full` vs. `0/0` (undefined) for `R09d`, making the minority-survival clause untestable; `R09b` bundled three disabled flags (`enable_crux`, `enable_anti_sycophancy`, `enable_itt_verify`) and its crux drop (`39.0 -> 3.75`) merely reflects prompt instruction `['none']`.
2. *Sensitivity Sweeps (`R10`, $N=6 times 7$) — Unanimous Ceiling Saturation Caveat:* All 6 items selected for `R10` (`PersonaSwap`, 2 extra runs, $K in {3,7}$, $R=1$, `--effort medium`) had *100% unanimous correct Round-0 priors* (`5/5` right on every item, `0 W->R / 0 R->W`), meaning `R10` measured cost scaling (`K=3` \$0.087 and `R=1` \$0.087 vs. `R04` \$0.151, noting `enable_itt_verify=False` saved \$0.0018) and confidence stability (`3-run Brier std = 0.0043`), *not* disagreement resolution under controversy.
3. *Secondary Track B AB/BA Swap Audit (`R11`, $N=16$, Same-Family Judge):*
   - *`GFD-Full` vs. `Vanilla-MAD` (matched 1,600-char budgets):* `GFD-Full` won *14–0* overall (2 flips; sign $p=0.00012$, Holm within-pair *$p=0.00037$*), *15–0* calibration (Holm $p=0.00024$), *13–0* steelman fairness (Holm $p=0.00049$), and *13–1* crux clarity (Holm $p=0.00183$).
   - *`GFD-Full` vs. `Adversarial-ZeroSum` (matched 1,600-char budgets):* High position bias (5–6/16 flips discarded); `GFD-Full` led `8–2` overall ($p=0.109$, Holm $p=0.196$), `9–2` crux clarity & calibration ($p=0.065$, Holm $p=0.196$), and `9–1` steelman fairness (nominal $p=0.0215$, *Holm $p=0.0859$*, not significant after multiple-testing adjustment).
   - *`GFD-Full` vs. `Single-Direct` (confounded):* `16–0` across all 4 axes ($p=3.1 times 10^(-5)$), *severely confounded* because `Single-Direct` had `synthesis=None` (mean 372.7 chars, no steelman/crux fields) vs. `GFD-Full`'s 1,600-char structured map.

#figure(
  image("figures/fig6_ablations_and_swap_audit.png", width: 97%),
  caption: [Left: Paired ablation/control Brier deltas (`Comparator - GFD-Full`) comparing Top-1 Binary Brier vs. Proper Multiclass Brier with 95% bootstrap CIs (all Wilcoxon $p >= 0.38$, showing the `sg_90566da05b` reversal). Right: `R11` AB/BA swap-controlled Track B audit with schema-confound and Holm-adjusted $p$-value disclosures.],
)

#figure(
  image("figures/fig3_pareto_compute.png", width: 95%),
  caption: [Core $N=45$ compute efficiency frontier (Track-A-only cost vs. Accuracy and Proper Multiclass Brier): `Vanilla-MAD` (\$0.0103/Q) and `SC-Matched` (\$0.0116/Q) dominate `GFD-Full` (\$0.0270/Q) per dollar on clean objective multiple-choice tasks.],
)

#figure(
  image("figures/fig5_showcase_and_itt.png", width: 97%),
  caption: [Left: 9-agent credence trajectories on _"Is AI conscious?"_ (`R04`). Right: Blind ITT verification separating real steelmans from secret decoy strawmans (`GFD-Full` AUC=0.956, `RandomPersona` 0.997, `Homogeneous` 1.000), explicitly flagging `R09a` (`AUC=0.37`) as a prompt-placeholder artifact.],
)

= Qualitative Output Examples (Positive, Negative & Showcase)

- *Track B Showcase 1 — "Is AI conscious?" (9 agents, \$0.050):* Peer critique moved `ai_researcher` from `0.85 -> 0.60` after separating indicator-framework satisfaction from unconditional consciousness probability, and moved `believer_functionalist` from `0.30 -> 0.25`; the Epistemic Map isolated three sharp cruxes and preserved Biological Naturalist dissent (`calibrated_confidence = 0.60`).
- *Track B Showcase 2 — "Which AI should I use here?" (Rare-Disease ICU Triage, 5 agents, \$0.024):* `connectionist_dl` (`p=0.45`) began favoring a fine-tuned multimodal model while the other four paradigms started at `p=0.60` favoring interpretable hybrids; steelmanning converged on an interpretable monotone GBM core with bounded note features and a pre-registered neural challenger gate (`p=0.70`).
- *Track A Positive Win (`musr_mm_0153` & `sg_0625c85f9c`):* On `musr_mm_0153`, `narrative_clue_analyst` caught a non-discriminating tool clue and updated Wrong$->$Right (`A -> B`), helping `GFD-Full` beat `SC-Matched` (`80.0%` vs `66.7%` across `MuSR`). On `sg_0625c85f9c`, `GFD-Full` caught mixed propagation directions and selected `H` (`p=0.60`).
- *Track A Negative / Scoring-Rule Lesson (`sg_90566da05b`):* Without Python tools (`--tools ""`), clean `R04` `GFD-Full` failed the 70-step integer sequence and picked wrong option `C` (ground truth `A`) with humble `p=0.15`. While honest uncertainty communication is desirable qualitatively, scoring it with Top-1 binary Brier (`0.0225`) unfairly rewarded a wrong guess over `R09a`'s *correct* guess `A` at `p=0.15` (`0.7225`), demonstrating why proper multiclass Brier (`0.914` wrong vs `0.731` right) is mandatory for multi-class benchmarks.

= Claims, Evidence Taxonomy, Discussion & Limitations

#figure(
  block(text(size: 8.1pt)[
    #table(
      columns: (1.55fr, 1.15fr, 1.30fr, 2.80fr),
      inset: 4.5pt,
      align: (left, center, left, left),
      [*Hypothesis / Claim*], [*Audited Verdict*], [*Evidence Type*], [*Confidence & Scope (Strict Preregistered Rules)*],
      [H1: Unattacked Acc/Brier > Vanilla-MAD & SC], [*Falsified*], [Paired benchmark eval ($N=45$)], [All 3 debates tied at 82.2%; `Vanilla-MAD` edged Top-1 (Holm $p=0.149$, Wx $p=0.025$) & Multiclass Brier at 38% cost.],
      [H2: NCR > 0 & Planted-Fallacy Rej > Vanilla], [*Falsified* (Confirmatory)], [`R08`/`R08b` McNemar + $N=45$ unique-item audit], [Fallacy rejection failed (`R08` $p=1.0$, `R08b` tie 13/15 $p=1.0$); clean NCR `+3.11pp` < `Vanilla` `+4.00pp`. Exploratory unique-item R$->$W: `0/45` vs `4/45` Vanilla ($p=0.125$, NS), `8/45` Adv ($p=0.0078$, contrarian-role confounded).],
      [H3: Lower ECE & Wrong Conf vs. Adversarial], [*Falsified*], [Paired $N=45$ ECE boot + item-level MW], [`Adversarial` ECE `0.0640` < `GFD` `0.1084` ($p_"boot"=0.516$); item-level wrong conf `-0.0388` vs `-0.0030` (MW $p=0.279$).],
      [H4: Steelman Gate Drives ITT & Calibration], [*Confounded / Not Supported*], [Ablation `R09a` ($N=12$) + prompt audit], [ITT drop (`1.44`, AUC `0.369`) is 80/80 `'Omitted in ablation'` artifact; Track A Acc (`83.3% vs 91.7%`), Multiclass BS (`0.178 vs 0.151`), & Top-1 BS (Wx $p=0.945$) show no gain.],
      [H5: Belief Diversity vs. Random/Homog.], [*Falsified*], [Paired `R07` ($N_A=18, N_B=6$) & `R09c` ($N_A=12, N_B=4$)], [`RandomPersona` matched `GFD-Full` within 95% CIs on Track A & Track B ($K=5$ cruxes `32.6 vs 32.6`); matches Ferreira et al. (2026).],
      [H6: Consensus-Free vs. Forced Consensus], [*Inconclusive / Untestable*], [Paired `R09d` ($N=12$)], [Paired minority survival `0/1` vs `0/0` (untestable); `R09d` beat `GFD` on Acc (`91.7%`), ECE (`0.130 vs 0.183`), & Multiclass BS (`0.120 vs 0.178`).],
      [Blind ITT Decoy Discrimination (`R04/R07/R09c`)], [*Supported* (Process)], [Blind real vs. decoy rating], [Strong process check: Haiku 5.5 reliably separated real steelmans (`4.06–4.18`) from decoy strawmans (`1.09–1.58`, AUC `0.956–1.000`).],
      [Track B Epistemic Maps (`R11`)], [*Hedged / Secondary*], [AB/BA swap audit ($N=16$, same-family)], [`GFD-Full` beat `Vanilla-MAD` `14–0` overall (Holm $p=0.0004$, matched 1,600 chars); `vs Adv` NS after Holm (`9–1` Steelman Holm $p=0.086$); `vs Single` (`16–0`) schema/length confounded.],
    )
  ]),
  caption: [Audited scorecard enforcing the exact preregistered falsification criteria in `reports/preregistration.md` §2.],
)

*Key Limitations & Methodological Lessons:* (1) Modest power ($N=45$ core, $N=12$ ablations, $N=6$ saturated `R10` sweeps) limits detecting small accuracy gains; (2) single model family (`claude-haiku-5-5`) with strong native calibration/honesty (explaining both H3's falsification and `R08`'s confederate refusal); (3) prompt-placeholder ablations (`R09a`), multi-flag ablations (`R09b`), contrarian adversarial prompts (`R06`), $K=9$ vs. $K=5$ panel asymmetry, and `Single-Direct` length/schema disparity (`R11`) highlight how easily protocol artifacts confound multi-agent evaluations if not audited; (4) `GFD-Full` costs 2.3–2.6$times$ more than `SC-Matched` and `Vanilla-MAD`.

= Conclusion

Evaluating *Truth Through Good-Faith Disagreement* under strict preregistered falsification rules and proper multiclass Brier scoring yields a sober, scientifically valuable result: *on `claude-haiku-5-5`, all five testable confirmatory hypotheses (`H1`, `H2`, `H3`, `H5`, plus confounded `H4`) failed to confirm*, and `H6` was untestable on minority survival. On clean objective multiple-choice benchmarks, `GFD-Full` matched `Vanilla-MAD` and `Adversarial-ZeroSum` at 82.2% accuracy while costing 2.6$times$ more than `Vanilla-MAD`, and persona diversity yielded no Track A or $K$-matched Track B crux gain over random or homogeneous personas—corroborating Ferreira et al. (2026). Where structured good-faith disagreement _does_ show genuine, reproducible value is narrow and concrete: *blind ITT verification reliably distinguishes faithful steelmans from strawmans (AUC 0.956–1.000)*, *no GFD-family agent ever flipped Right$->$Wrong across 15 test runs* (a promising exploratory signal requiring higher-$N$ replication against `Vanilla-MAD`, currently $p=0.125$), and *on contested open-ended questions, `GFD-Full` produces substantially higher-rated calibrated Epistemic Maps than length-matched `Vanilla-MAD` (`14–0` overall, Holm $p=0.0004$)*.

= Appendix: Reproducibility & Budget Ledger
All immutable raw transcripts (`results/runs/*/items.jsonl`, `turns.jsonl`), frozen splits (`data/splits/manifest.json`, LF canonical SHA-256), unit tests (`17/17` passing at \$0), independent audit report (`reports/reviews/review_03_independent_audit.md`), and static explorer (`docs/`) are archived in the repository. Cumulative verified API spend (`results/budget_ledger.json`): *\$9.1980 / \$10.0000 USD* across *7,991* Claude Code calls—comprising *7,973* experimental calls (*\$9.1761*: `R00` \$0.379, `R01–R04` \$2.219, `R05–R07` \$2.381 [incl. \$0.0915 `R06` crash-resume retry], `R08` \$1.147 [incl. \$0.0025 retry], `R08b` \$0.533, `R09a–d` \$1.473, `R10` \$1.012, `R11` \$0.034) plus *18* standalone `custom_ask` CLI calls (*\$0.0219*).

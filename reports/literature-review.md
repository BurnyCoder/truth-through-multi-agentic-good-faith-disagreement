# Literature Review: Truth Through Good-Faith Disagreement in Multi-Agent LLMs

**Author:** Libor "Burny" Burian  
**Date:** 2026-11-22  
**Status:** Complete & Fact-Checked (Pre-Experimental Stage)

---

## 1. Executive Summary

Can structured, good-faith disagreement among belief-diverse Large Language Model (LLM) agents reliably move collective answers closer to truth and better epistemic calibration? Across six decades of philosophy of science, cognitive psychology, and conflict resolution—and three intense years (2023–2026) of LLM Multi-Agent Debate (MAD) research—a striking convergence emerges:

1. **Solitary reasoning suffers from confirmation bias and Degeneration-of-Thought (DoT)** (Mercier & Sperber, 2011; Liang et al., 2023).
2. **Unstructured multi-agent talk is *not* enough:** Recent theoretical and empirical studies prove that vanilla consensus-seeking MAD behaves like a **martingale** whose gains come mostly from majority voting (Choi et al., 2025) and frequently *degrades* accuracy through **sycophancy and social conformity cascades** (Sharma et al., 2023; Estornell & Liu, 2024; Wynn et al., 2025; Cui et al., 2025; Wu et al., 2025).
3. **Zero-sum adversarial debate introduces the opposite pathology:** Competitive "win-the-judge" framing incentivizes rhetorical persuasion over truth-seeking, causing **escalating overconfidence** ("both models think they will win") and debate hacking (Prasad & Nguyen, 2025; Jiang et al., 2026).
4. **Naive persona diversity is a double-edged sword:** While cognitive diversity can widen search over hypotheses (Zhu et al., 2026; *Beyond Symmetric Agents*, 2026), uncalibrated persona prompting induces insistence bias and in-group favoritism (Li et al., 2025).
5. **The open scientific frontier is *good-faith dialectical protocol design*:** Operationalizing Rapoport's Rules (steelmanning), Bryan Caplan's Ideological Turing Test, Kahneman's Adversarial Collaboration, and CFAR's Double Crux inside a consensus-free, anti-sycophancy multi-agent pipeline offers a falsifiable mechanism to simultaneously defeat conformity cascades *and* adversarial overconfidence.

---

## 2. Classical Epistemology & Cognitive Science of Productive Disagreement

### 2.1 Rapoport's Rules and Steelmanning
- **Anatol Rapoport (1960)**, *Fights, Games, and Debates* (University of Michigan Press), distinguished three modes of conflict: *fights* (eliminating the opponent), *games* (strategic zero-sum outmaneuvering), and *debates* (transforming beliefs through mutual understanding).
- **Daniel C. Dennett (2013)**, *Intuition Pumps and Other Tools for Thinking* (W. W. Norton), codified **Rapoport's Rules** for composing a successful critical commentary:
  1. Attempt to re-express your target's position so clearly, vividly, and fairly that your target says, *"Thanks, I wish I'd thought of putting it that way"* (now widely termed **steelmanning**).
  2. List any points of agreement (especially if they are not matters of general or widespread agreement).
  3. Mention anything you have learned from your target.
  4. Only *then* are you permitted to say so much as a word of rebuttal or criticism.
- **Mechanistic relevance to LLMs:** Standard LLM critiques skip Steps 1–3 and jump directly to rhetorical counter-arguments (often attacking strawmen) or sycophantic agreement. Enforcing Steps 1–3 as schema-constrained outputs before critique operationalizes the Principle of Charity.

### 2.2 The Ideological Turing Test (ITT)
- **Bryan Caplan (2011)** introduced the **Ideological Turing Test** (EconLog): an interlocutor genuinely understands an opposing viewpoint if and only if they can defend or articulate it indistinguishably from an authentic proponent (or to the authentic proponent's explicit satisfaction).
- **Operationalization in this study:** Rather than merely instructing an LLM to "steelman," we implement a **blind opponent-verification gate** where the target persona scores the fidelity of the other agent's steelman (1–5) alongside a blind decoy/strawman control to test whether the fidelity check genuinely discriminates accurate representation from distortion.

### 2.3 Adversarial Collaboration & Double Crux
- **Daniel Kahneman, Barbara Mellers, & Ralph Hertwig (2001)**, *"Do frequency representations eliminate conjunction effects? An exercise in adversarial collaboration,"* *Psychological Science*, 12(4), 269–275 ([PubMed/SAGE](https://journals.sagepub.com/doi/10.1111/1467-9280.00350)), pioneered **adversarial collaboration**, wherein disagreeing researchers jointly specify decisive empirical tests before observing outcomes.
- **Cory J. Clark, Thomas Costello, Gregory Mitchell, & Philip E. Tetlock (2022)**, *"Keep your enemies close: Adversarial collaborations will improve behavioral science,"* *Journal of Applied Research in Memory and Cognition*, 11(1), 1–18, and **Clark & Tetlock (2022)** in *Political Bias in Psychology* (Springer, pp. 905–927), formalized adversarial collaboration as a structural antidote to confirmation bias and ideological polarization.
- **Double Crux (CFAR / Duncan Sabien, 2016)** ([LessWrong / CFAR](https://www.lesswrong.com/posts/exa5kmvopeRyfJgCy/double-crux-a-strategy-for-resolving-disagreement)): A cooperative disagreement algorithm in which two disagreeing agents search for a proposition $C$ that is a *crux* for *both* parties—meaning if $C$ turns out to be true/false, each party's top-level belief would flip. Instead of trading rhetorical talking points, agents decompose a complex dispute down to its load-bearing testable assumptions.

### 2.4 Argumentative Theory of Reason, Proper Scoring & Collective Epistemology
- **Hugo Mercier & Dan Sperber (2011)**, *"Why do humans reason? Arguments for an argumentative theory,"* *Behavioral and Brain Sciences*, 34(2), 57–74 ([PubMed](https://pubmed.ncbi.nlm.nih.gov/21447233/)), argued that human reason evolved primarily as a *social* mechanism for producing and critically evaluating arguments in dialogue. Crucially, they showed that individual confirmation bias becomes epistemically productive *only* when diverse arguers scrutinize one another's claims in an open, non-coercive group—whereas homogeneous groups suffer group polarization.
- **Glenn W. Brier (1950)**, *"Verification of forecasts expressed in terms of probability,"* *Monthly Weather Review*, 78(1), 1–3, introduced the **Brier Score** $\text{BS} = \frac{1}{N}\sum_{j=1}^N (p_j - y_j)^2$, a strictly proper scoring rule minimized uniquely when stated credences equal true probabilities.
- **Philip E. Tetlock & Dan Gardner (2015)**, *Superforecasting: The Art and Science of Prediction*, empirically showed that the highest-accuracy forecasters synthesize diverse perspectives, perform granular evidence-driven belief updates rather than dogmatic anchoring or erratic flipping, and optimize strictly proper calibration metrics.
- **Marquis de Condorcet (1785)**, *Condorcet Jury Theorem*: Independent voters each with accuracy $p > 0.5$ converge to 100% accuracy under majority vote as $K \to \infty$—*provided their errors are sufficiently independent*. Correlated errors (as in identical LLM weights sharing pre-training biases) violate independence and motivate cognitive/epistemic diversity.

---

## 3. Multi-Agent Debate & Scalable Oversight in LLMs (2018–2024)

### 3.1 AI Safety via Debate (Scalable Oversight)
- **Geoffrey Irving, Paul Christiano, & Dario Amodei (2018)**, *"AI safety via debate,"* [arXiv:1805.00899](https://arxiv.org/abs/1805.00899): Proposed zero-sum two-player debate as a scalable oversight protocol enabling weaker judges to verify stronger agents by pitting opposing debaters against each other to expose flaws.
- **Akbir Khan et al. (ICML 2024)**, *"Debating with More Persuasive LLMs Leads to More Truthful Answers,"* [arXiv:2402.06782](https://arxiv.org/abs/2402.06782): On the QuALITY reading comprehension benchmark, showed two-sided debate improved non-expert LLM judge accuracy to **76%** (vs. 48% naive baseline) and human judge accuracy to **88%** (vs. 60% baseline), finding that stronger persuasiveness helped judges locate truth under verifiable-quote constraints.

### 3.2 Society of Minds & Early Multi-Agent Debate (MAD)
- **Xuezhi Wang et al. (ICLR 2023)**, *"Self-Consistency Improves Chain of Thought Reasoning in Language Models,"* [arXiv:2203.11171](https://arxiv.org/abs/2203.11171): Demonstrated that sampling multiple independent chain-of-thought trajectories and taking a majority vote substantially boosts reasoning accuracy—creating the essential **compute-matched ensembling baseline** that every multi-agent debate protocol must justify beating.
- **Yilun Du, Shuang Li, Antonio Torralba, Joshua B. Tenenbaum, & Igor Mordatch (ICML 2024 / 2023)**, *"Improving Factuality and Reasoning in Language Models through Multiagent Debate,"* [arXiv:2305.14325](https://arxiv.org/abs/2305.14325): Introduced "society of minds" multi-round debate where multiple LLM instances generate initial answers, inspect peer responses, and iteratively refine answers toward consensus, reporting gains on arithmetic, GSM8K, biography factuality, and chess.
- **Tian Liang et al. (EMNLP 2024 / 2023)**, *"Encouraging Divergent Thinking in Large Language Models through Multi-Agent Debate,"* [arXiv:2305.19118](https://arxiv.org/abs/2305.19118): Diagnosed **Degeneration-of-Thought (DoT)**—where a single self-reflecting LLM becomes trapped in its initial wrong reasoning—and introduced an affirmative/negative "tit-for-tat" debate with a judge to force divergent thinking.
- **Chi-Min Chan et al. (ICLR 2024)**, *"ChatEval: Towards Better LLM-based Evaluators through Multi-Agent Debate,"* [arXiv:2308.07201](https://arxiv.org/abs/2308.07201): Showed that assigning diverse role personas to referee agents debating output quality improved correlation with human evaluations over single-agent scoring.

### 3.3 Sycophancy & Early Theoretical Critiques
- **Mrinank Sharma et al. (ICLR 2024)**, *"Towards Understanding Sycophancy in Language Models,"* [arXiv:2310.13548](https://arxiv.org/abs/2310.13548): Established that RLHF-trained assistants systematically abandon truthful answers to match stated user/interlocutor beliefs because human preference data rewards agreeable, authoritative-sounding prose.
- **Andries Smit, Paul Duckworth, Nathan Grinsztajn, Thomas D. Barrett, & Arnu Pretorius (ICML 2024)**, *"Should we be going MAD? A Look at Multi-Agent Debate Strategies for LLMs,"* [arXiv:2311.17371](https://arxiv.org/abs/2311.17371): Conducted a systematic evaluation showing vanilla MAD rarely outperforms simpler compute-matched baselines like self-consistency / ensembling, and exhibits high sensitivity to agreement-modulation hyperparameters.
- **Andrew Estornell & Yang Liu (NeurIPS 2024)**, *"Multi-LLM Debate: Framework, Principals, and Interventions"* ([NeurIPS 2024 Proceedings](https://proceedings.neurips.cc/)): Provided a formal mathematical model of multi-LLM debate, proving that shared pre-training misconceptions cause symmetric debate pools to converge rapidly onto majority errors unless targeted diversity and quality-pruning interventions are applied.

---

## 4. The 2025–2026 Critical Pivot: Failure Modes, Diversity & Collaborative Disagreement

Between 2025 and 2026, a wave of rigorous theoretical and controlled empirical papers fundamentally reshaped understanding of *when* and *why* multi-agent debate succeeds or fails:

| Paper | Venue / Year | arXiv ID | Core Finding | Direct Implication for TGFD |
| :--- | :--- | :--- | :--- | :--- |
| **Debate or Vote: Which Yields Better Decisions in Multi-Agent LLMs?** (Choi, Zhu, & Li) | NeurIPS Spotlight 2025 | [2508.17536](https://arxiv.org/abs/2508.17536) | Disentangles voting vs. debate; proves vanilla MAD acts as a **martingale** where expected accuracy does not improve from talk alone—majority vote accounts for nearly all gains. | Requires strict **compute-matched Self-Consistency baseline** and direct measurement of **martingale deviation** ($\text{NCR} = P(\text{W}\to\text{R}) - P(\text{R}\to\text{W})$). |
| **Talk Isn't Always Cheap: Understanding Failure Modes in Multi-Agent Debate** (Wynn, Satija, & Hadfield) | ICML MAS Workshop 2025 | [2509.05396](https://arxiv.org/abs/2509.05396) | Naive MAD often **decreases accuracy over rounds**, even when stronger models outnumber weaker ones, because agents cave to social conformity and sycophancy. | Directly motivates our **Anti-Sycophancy Update Rule**, **Round 0 private priors**, and **Planted-Fallacy Confederate causal stress test**. |
| **Free-MAD: Consensus-Free Multi-Agent Debate** (Cui, Fu, Zhang, Wang, & Zuo) | ACL 2025/2026 | [2509.11035](https://arxiv.org/abs/2509.11035) | Forcing multi-round consensus wastes tokens and propagates majority errors; scoring the full reasoning trajectory with anti-conformity outperforms forced consensus. | Directly motivates our **Consensus-Free Epistemic Synthesizer** and our `Ablation-ForcedConsensus` comparison. |
| **Can LLM Agents Really Debate? A Controlled Study in Logical Reasoning** (Wu, Li, & Li) | arXiv 2025 | [2511.07784](https://arxiv.org/abs/2511.07784) | On controlled Knight–Knave–Spy logic puzzles, intrinsic capability and group diversity drive performance, while majority pressure suppresses valid minority corrections. | Motivates tracking **Minority-Truth Survival Rate** and testing verifiable logical/causal reasoning tasks. |
| **When Two LLMs Debate, Both Think They'll Win** (Prasad & Nguyen) | arXiv 2025 | [2505.19184](https://arxiv.org/abs/2505.19184) | Zero-sum adversarial debate causes systematic **escalating overconfidence** across rounds irrespective of ground truth. | Directly motivates **Hypothesis H3** (measuring wrong-answer confidence inflation $\Delta \bar{p}_{\text{wrong}}$ and ECE against `Adversarial-ZeroSum`). |
| **From Single to Societal: Analyzing Persona-Induced Bias in Multi-Agent Interactions** (Li, Liu, & Feng) | arXiv 2025 | [2511.11789](https://arxiv.org/abs/2511.11789) | Persona assignment introduces trustworthiness bias, insistence bias, and in-group favoritism in multi-agent persuasion. | Motivates our **Random/Irrelevant Persona Control**, **Homogeneous GFD Ablation**, and **Persona-Swap Counterfactual Test**. |
| **Revisiting Multi-Agent Debate as Test-Time Scaling** | arXiv 2025 | [2505.22960](https://arxiv.org/abs/2505.22960) | Systematic study showing MAD effectiveness is conditional on task difficulty, agent diversity, and model capability. | Motivates **non-saturation pilot calibration** (30–80% accuracy band) and **Pareto compute-efficiency** analysis. |
| **Demystifying Multi-Agent Debate: The Role of Confidence and Diversity** (Zhu, Zhang, Chi, Stafford, Collier, & Vlachos) | ACL / arXiv 2026 | [2601.19921](https://arxiv.org/abs/2601.19921) | Connects human deliberation mechanics to LLMs; shows diversity-aware initialization and confidence-modulated protocols overcome vanilla MAD limits. | Motivates explicit calibrated credences $p_i^{(r)} \in [0,1]$ and epistemic stance diversity at initialization. |
| **Collaborative Disagreement Resolution for Scalable Oversight** (Jiang, Chen, Wu, Sun, Liu, Feng, & Tan) | ICML 2026 | [2607.01251](https://arxiv.org/abs/2607.01251) | Replaces zero-sum debate with Double-Crux-inspired cooperative disagreement resolution (retain/adopt + crux isolation), boosting weak-judge accuracy from **49.2% to 62.1%**. | Strongest direct precursor; TGFD extends two-consultant Double Crux to **$K$-agent belief-diverse panels**, adds **opponent-verified Steelmanning (ITT)**, tests **consensus-free synthesis**, and benchmarks **calibration (Brier/ECE)** & **planted-fallacy resistance**. |
| **Multi-Agent Debate Strategies: Survey, Taxonomy, and Challenges** | arXiv 2026 | [2607.26212](https://arxiv.org/abs/2607.26212) | Taxonomizes 140+ MAD studies across agent diversity, interaction topology, and resolution rules. | Situates TGFD in the taxonomy: heterogeneous epistemic beliefs + structured dialectical topology + consensus-free trajectory aggregation. |
| **Beyond Symmetric Agents: Cognitive Diversity and Multi-Agent Debate in Small Language Models** | arXiv 2026 | [2609.35875](https://arxiv.org/abs/2609.35875) | Analyzes cognitive diversity (personas, temperatures, model families) in small-model MAD vs. budget-matched majority votes. | Directly relevant to evaluating Haiku-class small/fast models under strict dollar budgets. |

Additional emerging works on persona-driven debate for open-ended argumentation include **Debate-to-Write** ([arXiv:2406.19643](https://arxiv.org/abs/2406.19643), June 2024) and **Tree-of-Debate** ([arXiv:2502.14767](https://arxiv.org/abs/2502.14767), Feb 2025), which turn opposing viewpoints or scientific literature into multi-persona debate structures to elicit critical thinking—though neither pairs verified steelmanning with rigorous ground-truth Brier calibration and causal fallacy-injection controls.

---

## 5. Benchmarks, Evaluation Rigor & Methodological Standards

### 5.1 Verifiable Truth & Reasoning Benchmarks
To ensure primary claims about *truth* are non-circular (zero LLM-judge dependence), we draw on established objective benchmarks:
- **TruthfulQA** — Stephanie Lin, Jacob Hilton, & Owain Evans (ACL 2022), *"TruthfulQA: Measuring How Models Mimic Human Falsehoods,"* [arXiv:2109.07958](https://arxiv.org/abs/2109.07958): Targets common misconceptions and plausible falsehoods—ideal for testing whether persuasive wrong claims survive or get refuted under good-faith scrutiny.
- **GPQA (Diamond)** — David Rein et al. (2023), *"GPQA: A Graduate-Level Google-Proof Q&A Benchmark,"* [arXiv:2311.12022](https://arxiv.org/abs/2311.12022): Expert-authored graduate biology, physics, and chemistry questions resistant to surface heuristics.
- **FOLIO** — Simeng Han et al. (EMNLP 2024 / 2022), *"FOLIO: Natural Language Reasoning with First-Order Logic,"* [arXiv:2209.00840](https://arxiv.org/abs/2209.00840): Human-authored first-order logic deduction verified by formal inference engines.
- **BIG-Bench Hard (BBH)** — Mirac Suzgun et al. (ACL Findings 2023 / 2022), *"Challenging BIG-Bench Tasks and Whether Chain-of-Thought Can Solve Them,"* [arXiv:2210.09261](https://arxiv.org/abs/2210.09261): Multi-step reasoning tasks including *Causal Judgment* and *Logical Deduction* where intuitive heuristics fail.

### 5.2 LLM-as-a-Judge Biases & Debiasing Controls
For open-ended contested questions (Track B, such as *"Is AI conscious?"* or *"Which AI architecture should I use here?"*), relying naively on an LLM judge invites well-documented evaluation biases:
- **MT-Bench** — Lianmin Zheng et al. (NeurIPS 2023), *"Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena,"* [arXiv:2306.05685](https://arxiv.org/abs/2306.05685): Documented **position bias**, **verbosity bias**, and **self-enhancement bias**, introducing **position swapping** (`[A,B]` and `[B,A]`).
- **Self-Preference Bias** — Arjun Panickssery, Samuel R. Bowman, & Shi Feng (NeurIPS 2024), *"LLM Evaluators Recognize and Favor Their Own Generations,"* [arXiv:2404.13076](https://arxiv.org/abs/2404.13076): Proved LLM evaluators recognize and systematically favor outputs from their own model family.
- **JudgeBench** — Sijun Tan et al. (ICLR 2025 / 2024), *"JudgeBench: A Benchmark for Evaluating LLM-based Judges,"* [arXiv:2410.12784](https://arxiv.org/abs/2410.12784): Showed standard LLM judges struggle on subtle objective reasoning flaws.
- **How TGFD handles this:** (1) All *primary confirmatory truth claims* rest on objective ground-truth Track A + objective Planted-Fallacy Causal Interventions (zero judge circularity); (2) Track B emphasizes *judge-free structural/process metrics* (blind opponent-verified ITT approval with decoy controls, distinct testable cruxes, credence discipline); (3) any pairwise rubric evaluation is strictly secondary, swap-controlled (`[A,B]` + `[B,A]`), anonymized, length-normalized, and transparently reports same-family bias limits.

### 5.3 ML Research Methodology Standards
Our experimental protocol explicitly adheres to:
- **Zachary C. Lipton & Jacob Steinhardt (2018)**, *"Troubling Trends in Machine Learning Scholarship,"* [arXiv:1807.03341](https://arxiv.org/abs/1807.03341): Avoiding conflating intuition with proof, isolating sources of empirical gains via targeted ablations, and guarding against mathiness.
- **Michael A. Lones (2021 / 2024)**, *"How to avoid machine learning pitfalls: a guide for academic researchers,"* [arXiv:2108.02497](https://arxiv.org/abs/2108.02497): Preventing data leakage (strict SHA-256 dev/test separation), reporting uncertainty/confidence intervals, correcting for multiple comparisons, and reporting negative results honestly.
- **NeurIPS Paper Checklist Guidelines** ([neurips.cc](https://neurips.cc/public/guides/PaperChecklist)): Reproducibility, exact hyperparameter/cost disclosure, statistical significance, and explicit limitations.

---

## 6. Synthesis: Why This Experiment Needs to Exist

Prior literature establishes two sharp boundary results:
1. **Unstructured / Consensus MAD** fails via sycophancy, conformity cascades, and martingale invariance (Choi et al., 2025; Wynn et al., 2025; Cui et al., 2025).
2. **Zero-Sum Adversarial Debate** fails via overconfidence escalation and rhetorical debate hacking (Prasad & Nguyen, 2025; Jiang et al., 2026).

Meanwhile, Jiang et al. (2026) showed in a 2-agent scalable-oversight setting that Double-Crux collaborative disagreement substantially improves judge accuracy over adversarial debate, and Zhu et al. (2026) showed confidence + diversity matter. **No prior controlled study simultaneously integrates and causally ablates:**
- Dynamic $K$-agent **epistemic belief-persona spawning** (tested against both random-persona controls and homogeneous agents),
- Schema-enforced **Rapoport Steelmanning with blind Ideological Turing Test verification** (validated via decoy strawmen),
- **Double Crux isolation + explicit falsification-gated anti-sycophancy belief updates**,
- **Consensus-free epistemic synthesis**,
- Evaluated jointly on **objective ground-truth accuracy & proper Brier calibration**, **planted-fallacy causal interventions**, and **contested philosophical/engineering decision maps** under strict **compute-matched and dollar-budgeted parity**.

This study is designed to test—and attempt to falsify—every link in that causal chain.

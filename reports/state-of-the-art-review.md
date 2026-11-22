# State-of-the-Art Review: Multi-Agent Deliberation, Epistemic Calibration & Claude Code Runtime

**Author:** Libor "Burny" Burian  
**Date:** 2026-11-22  
**Status:** Complete & Fact-Checked (Pre-Experimental Stage)

---

## 1. Taxonomy of State-of-the-Art Multi-Agent Reasoning Protocols (2023–2026)

Drawing on the taxonomy of [arXiv:2607.26212](https://arxiv.org/abs/2607.26212) and primary empirical evaluations from 2023–2026, existing test-time multi-agent deliberation methods fall into six archetypes:

| Protocol Family | Representative Works | Agent Diversity | Interaction Topology | Stopping / Aggregation Rule | Documented Strengths | Documented Failure Modes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Self-Consistency / Ensembling** | Wang et al. ([2203.11171](https://arxiv.org/abs/2203.11171)) | Stochastic sampling only (identical prompt) | None (fully independent) | Majority vote / marginal probability | Strongest simple compute-matched baseline; zero conformity error; embarrassingly parallel | Cannot surface arguments outside the modal prior; fails when majority of samples share a misconception (Condorcet correlation failure) |
| **2. Vanilla Consensus MAD** | Du et al. ([2305.14325](https://arxiv.org/abs/2305.14325)), Smit et al. ([2311.17371](https://arxiv.org/abs/2311.17371)) | Homogeneous identical agents | All-to-all multi-round peer reading | Multi-round convergence / final vote | Occasionally corrects isolated arithmetic slips | Martingale invariance (Choi et al., [2508.17536](https://arxiv.org/abs/2508.17536)); sycophancy & conformity cascades degrade accuracy (Wynn et al., [2509.05396](https://arxiv.org/abs/2509.05396)) |
| **3. Zero-Sum Adversarial Debate** | Irving et al. ([1805.00899](https://arxiv.org/abs/1805.00899)), Liang et al. ([2305.19118](https://arxiv.org/abs/2305.19118)), Khan et al. ([2402.06782](https://arxiv.org/abs/2402.06782)) | Forced opposing stances (Affirmative vs. Negative) | Alternating adversarial rebuttal | External judge picks winner | Breaks Degeneration-of-Thought; strong when claims can be verified against quotes | Escalating overconfidence ("both think they'll win", Prasad & Nguyen, [2505.19184](https://arxiv.org/abs/2505.19184)); debate hacking & strawmanning |
| **4. Consensus-Free / Anti-Conformity MAD** | Free-MAD (Cui et al., [2509.11035](https://arxiv.org/abs/2509.11035)) | Homogeneous or mildly varied prompts | Anti-conformity critique | Trajectory-wide score aggregation (no forced consensus) | Prevents late-round majority collapse; lower token cost than long convergence loops | Does not explicitly spawn domain belief frameworks, enforce steelmanning, or isolate cruxes |
| **5. Confidence & Diversity Modulated MAD** | Zhu et al. ([2601.19921](https://arxiv.org/abs/2601.19921)), *Beyond Symmetric Agents* ([2609.35875](https://arxiv.org/abs/2609.35875)) | Heterogeneous personas / temperatures / models | Confidence-weighted exchange | Weighted vote / judge | Improves diversity of initial hypotheses; mitigates blind deference | Persona prompts alone risk insistence bias & in-group favoritism (Li et al., [2511.11789](https://arxiv.org/abs/2511.11789)) |
| **6. Collaborative Disagreement Resolution (CDR)** | Jiang et al. (ICML 2026, [2607.01251](https://arxiv.org/abs/2607.01251)) | 2 consultants with retain/adopt flexibility | Mediation-style crux isolation | Consensus or crux-focused judge | Raised weak-judge accuracy from 49.2% to 62.1% over adversarial debate | Limited to 2 consultants; no explicit verified steelman gate (ITT); no multi-belief $K$-agent open-ended epistemic mapping or Brier calibration analysis |
| **7. Good-Faith Disagreement Protocol (GFDP — Ours)** | *This Work* | Dynamic $K$-agent belief & disciplinary panel | R0 private priors $\to$ Verified Steelman (ITT) + Double Crux $\to$ Evidence-gated anti-sycophancy update | Consensus-free trajectory synthesis + calibrated credence / Epistemic Map | Explicitly targets *both* conformity collapse and adversarial overconfidence; falsifiable across objective + causal + contested tracks | Higher prompt complexity & per-question latency than single-shot or SC; requires empirical verification of compute-normalized ROI |

---

## 2. Mathematical Diagnosis of the State of the Art

### 2.1 The Martingale Problem in Vanilla MAD (Choi et al., 2025)
Let $X_i^{(r)} \in \{0, 1\}$ denote whether agent $i \in \{1, \dots, K\}$ holds the correct answer at round $r$, and let $\bar{X}^{(r)} = \frac{1}{K}\sum_{i=1}^K X_i^{(r)}$ be the fraction of correct agents. In symmetric consensus-seeking MAD where agents update toward the observed peer distribution without an asymmetric verification signal:

$$\mathbb{E}\left[\bar{X}^{(r+1)} \mid \mathcal{F}_r\right] \approx \bar{X}^{(r)}$$

Whenever wrong arguments are *more persuasive* (e.g., matching common RLHF misconceptions or charismatic confident prose), the process becomes a **submartingale for falsehood** (accuracy *drops* over rounds—precisely the degradation observed by Wynn et al., 2025):

$$\text{Net Correction Rate (NCR)} = P\left(X_i^{(R)} = 1 \mid X_i^{(0)} = 0\right) \cdot P\left(X_i^{(0)} = 0\right) - P\left(X_i^{(R)} = 0 \mid X_i^{(0)} = 1\right) \cdot P\left(X_i^{(0)} = 1\right) \le 0.$$

**How GFDP aims to break martingale symmetry:**
To achieve $\text{NCR} > 0$, the update dynamics must create an **epistemic asymmetry favoring verifiable/sound arguments over shallow consensus or rhetoric**:
1. **Private Round-0 Priors + Falsification Conditions:** Prevents premature anchoring and makes each agent state *in advance* what evidence would refute its stance.
2. **Steelman Gate + Blind ITT Verification:** Forces an agent to reconstruct the opponent's strongest premise rather than dismissing a strawman—surfacing valid minority arguments that otherwise get ignored.
3. **Double Crux Isolation:** Concentrates attention on load-bearing factual/logical pivot premises where asymmetric truth verification is sharpest (just as Jiang et al., 2026 showed in 2-agent oversight).
4. **Anti-Sycophancy Evidence Gate:** Suppresses the negative term $P(X_i^{(R)}=0 \mid X_i^{(0)}=1)$ by forbidding updates justified merely by peer headcount.
5. **Consensus-Free Epistemic Synthesizer:** Preserves surviving minority arguments with explicit evidentiary weight instead of collapsing to the majority vote.

### 2.2 Proper Calibration & Overconfidence Metrics
Following Brier (1950) and Prasad & Nguyen (2025), accuracy alone hides catastrophic calibration errors. We evaluate:
- **Brier Score** (lower is better; strictly proper):
  $$\text{BS} = \frac{1}{N}\sum_{j=1}^N \left(\hat{p}_j - y_j\right)^2, \quad y_j \in \{0, 1\}, \; \hat{p}_j \in [0, 1].$$
- **Expected Calibration Error (ECE)** across $M = 10$ uniform probability bins $B_m$:
  $$\text{ECE} = \sum_{m=1}^{M} \frac{|B_m|}{N} \left|\text{acc}(B_m) - \text{conf}(B_m)\right|.$$
- **Wrong-Answer Confidence Inflation** (measuring the *When Two LLMs Debate, Both Think They'll Win* failure mode):
  $$\Delta \bar{p}_{\text{wrong}} = \frac{1}{|W|} \sum_{j \in W} \left(\bar{p}_j^{(R)} - \bar{p}_j^{(0)}\right),$$
  where $W$ is the set of items where the agent's final answer is incorrect. Ideal truth-seeking deliberation reduces confidence when encountering strong counter-evidence ($\Delta \bar{p}_{\text{wrong}} \le 0$), whereas zero-sum adversarial debate tends to inflate it ($\Delta \bar{p}_{\text{wrong}} > 0$).

---

## 3. Execution Platform SoTA: Claude Code CLI (`v2.1.330`) & Claude Haiku 5.5

A core engineering requirement of this project is executing all experiments via **Claude Code with Claude Haiku using API billing** under a **strict \$10.00 ceiling**.

### 3.1 Verified Claude Code CLI Headless Capabilities (Local `v2.1.330`)
Inspected directly from `claude --help` on this machine (`C:\Users\Happy\.local\bin\claude.exe`):
- `-p, --print`: Non-interactive execution returning stdout and exiting cleanly.
- `--bare`: Minimal isolated execution mode. Skips hooks, LSP, plugins, auto-memory, background prefetches, keychain reads, and `CLAUDE.md` discovery (`CLAUDE_CODE_SIMPLE=1`). **Guarantees authentication strictly via `ANTHROPIC_API_KEY`**—never accidentally falling back to a web/OAuth subscription.
- `--model claude-haiku-5-5`: Explicitly pins the exact Haiku model generation.
- `--effort <low|medium|high|xhigh|max>`: Controls adaptive thinking budget on Claude Haiku 5.5.
- `--tools ""` + `--disable-slash-commands` + `--permission-prompts none`: Disables file/shell tools during pure epistemic reasoning turns so debate agents cannot mutate the workspace or waste extra tool-use turns.
- `--no-session-persistence`: Prevents disk accumulation across thousands of isolated experimental turns.
- `--output-format json` + `--json-schema <schema>`: Enforces constrained structured JSON decoding and returns a rich telemetry envelope (`structured_output`, `result`, `total_cost_usd`, `usage`, `duration_ms`).
- `--max-budget-usd <amount>`: Built-in per-call spend guard, which we combine with our global atomic spend ledger (`hard_limit_usd = 9.50 < 10.00`).

### 3.2 Claude Haiku Pricing & Token Economics (Verified Nov 2026)
From Anthropic's official documentation (Oct–Nov 2026):
- **Claude Haiku 5.5 (`claude-haiku-5-5`)** — Current fast tier:
  - Context window: 1M tokens; max output: 128K tokens; supports adaptive thinking (`effort`).
  - Pricing ($\le$ 100K input tokens): **\$0.10 / 1M input tokens**, **\$0.50 / 1M output tokens** (updated tokenizer produces ~30% more tokens per string than Haiku 4.5, still ~75% cheaper overall).
  - *Implication for \$10 budget:* \$8.50 buys roughly **8,000–12,000 structured multi-agent turns** (assuming ~1,500–2,500 input and ~600–1,000 output tokens per call)—enough for a well-powered statistical experiment across 3 objective benchmarks, 24 contested questions, a planted-fallacy causal intervention, 4 systematic ablations, and sensitivity sweeps!
- **Claude Haiku 4.5 (`claude-haiku-4-5`)** — Legacy fallback:
  - Pricing: **\$1.00 / 1M input**, **\$5.00 / 1M output** (10x higher).
  - *Risk mitigation:* Our `R00` smoke test (~<\$0.05) measures real `total_cost_usd` per call before launching main experiments; if fallback to Haiku 4.5 is ever needed, the budget planner scales $N$ automatically before preregistration lock.

---

## 4. Key Gaps & Design Commitments Derived from SoTA

1. **No Free Lunch Over Voting Without Evidence:** Because Choi et al. (2025) and Smit et al. (2024) proved vanilla MAD often loses to compute-matched Self-Consistency, our primary bar is **compute-matched** (`SC-Matched`, matching call count and tracking exact USD/tokens). If `GFD-Full` does *not* beat `SC-Matched` on accuracy, we will report that negative/null result honestly while checking whether it succeeds on calibration (Brier/ECE), planted-fallacy resistance, or open-ended epistemic map quality!
2. **Causal Isolation via Ablations + Interventions:** Following Lipton & Steinhardt (2018) and Li et al. (2025), we never credit "good-faith disagreement" as a monolithic black box—we separately ablate Steelmanning, Double Crux, Belief Diversity (vs. Homogeneous and Random Persona controls), and Consensus-Free Synthesis, and run an explicit **Planted-Fallacy Confederate** causal intervention.
3. **Resumable, Deterministic Telemetry:** Every turn writes atomically to append-only JSONL with prompt hash, persona spec, raw envelope, token counts, and `total_cost_usd`, enabling instant crash/OS-restart recovery and bit-exact statistical recomputation.

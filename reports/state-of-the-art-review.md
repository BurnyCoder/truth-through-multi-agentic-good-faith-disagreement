# State-of-the-Art Review: Multi-Agent Deliberation, Epistemic Calibration & Claude Code Runtime

**Author:** Libor "Burny" Burian  
**Date:** 2026-11-22 *(Fact-Checked & Updated Post-Audit: 2026-11-23)*  
**Status:** Complete & Independently Web-Verified

---

## 1. Taxonomy of State-of-the-Art Multi-Agent Reasoning Protocols (2023–2026)

Drawing on the taxonomy of Motger, Oriol, Marco, & Franch ([arXiv:2607.26212](https://arxiv.org/abs/2607.26212), classifying 141 primary studies) and primary empirical evaluations from 2023–2026, existing test-time multi-agent deliberation methods fall into six archetypes:

| Protocol Family | Representative Works | Agent Diversity | Interaction Topology | Stopping / Aggregation Rule | Documented Strengths | Documented Failure Modes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Self-Consistency / Ensembling** | Wang et al. ([2203.11171](https://arxiv.org/abs/2203.11171)) | Stochastic sampling only (identical prompt) | None (fully independent) | Majority vote / marginal probability | Strongest simple compute-matched baseline; zero conformity error; embarrassingly parallel | Cannot surface arguments outside the modal prior; fails when majority of samples share a misconception (Condorcet correlation failure) |
| **2. Vanilla Consensus MAD** | Du et al. ([2305.14325](https://arxiv.org/abs/2305.14325)), Smit, Grinsztajn, Duckworth, Barrett, & Pretorius (ICML 2024, [PMLR v235](https://proceedings.mlr.press/v235/smit24a.html), [2311.17371](https://arxiv.org/abs/2311.17371)) | Homogeneous identical agents | All-to-all multi-round peer reading | Multi-round convergence / final vote | Occasionally corrects isolated arithmetic slips | Martingale invariance (Choi et al., [2508.17536](https://arxiv.org/abs/2508.17536)); sycophancy & conformity cascades degrade accuracy (Wynn et al., [2509.05396](https://arxiv.org/abs/2509.05396)) |
| **3. Zero-Sum Adversarial Debate** | Irving et al. ([1805.00899](https://arxiv.org/abs/1805.00899)), Liang et al. ([2305.19118](https://arxiv.org/abs/2305.19118)), Khan et al. ([2402.06782](https://arxiv.org/abs/2402.06782)) | Forced opposing stances (Affirmative vs. Negative) | Alternating adversarial rebuttal | External judge picks winner | Breaks Degeneration-of-Thought; strong when claims can be verified against quotes | Escalating overconfidence ("both think they'll win", Prasad & Nguyen, [2505.19184](https://arxiv.org/abs/2505.19184)); debate hacking & strawmanning |
| **4. Consensus-Free / Anti-Conformity MAD** | Free-MAD (Cui et al., Findings of ACL 2026, [2509.11035](https://arxiv.org/abs/2509.11035)) | Homogeneous or mildly varied prompts | Anti-conformity critique | Trajectory-wide score aggregation (no forced consensus) | Prevents late-round majority collapse; lower token cost than long convergence loops | Does not explicitly spawn domain belief frameworks, enforce steelmanning, or isolate cruxes |
| **5. Confidence & Diversity Modulated MAD** | Zhu et al. (Findings of ACL 2026, [2601.19921](https://arxiv.org/abs/2601.19921)); skeptical counter-evidence: Ferreira et al. ([2609.35875](https://arxiv.org/abs/2609.35875)), Li et al. (AAAI 2026, [2511.11789](https://arxiv.org/abs/2511.11789)) | Heterogeneous personas / temperatures / models | Confidence-weighted exchange | Weighted vote / judge | Confidence-modulated updates + diverse initialization beat vanilla MAD & voting on 6 QA benchmarks (Zhu et al., 2026) | Persona prompting induces bias in multi-agent interactions generally (Li et al., AAAI 2026); Ferreira et al. (2026, preprint) **rejected** cognitive diversity across 23 small models, finding a **"persona tax"** where personas hurt accuracy vs. budget-matched self-consistency, but also that fixing silent context overflow alone brings debate to parity with sampling |
| **6. Collaborative Disagreement Resolution (CDR)** | Jiang et al. (ICML 2026, [2607.01251](https://arxiv.org/abs/2607.01251)) | 2 consultants with retain/adopt flexibility | Mediation-style crux isolation | Consensus or crux-focused judge | Raised non-expert judge accuracy from 49.2% to 62.1% over adversarial debate | Limited to 2 consultants; no explicit verified steelman gate (ITT); no multi-belief $K$-agent open-ended epistemic mapping or multiclass Brier analysis |
| **7. Good-Faith Disagreement Protocol (GFDP — Ours)** | *This Work* | Dynamic $K$-agent belief & disciplinary panel | R0 private priors $\to$ Verified Steelman (ITT) + Double Crux $\to$ Evidence-gated anti-sycophancy update | Consensus-free trajectory synthesis + calibrated credence / Epistemic Map | Explicitly targets *both* conformity collapse and adversarial overconfidence; falsifiable across objective + causal + contested tracks | Higher prompt complexity & 2.3–2.6× API cost than SC/Vanilla-MAD; empirically did **not** beat Vanilla-MAD or SC-Matched on clean Track A accuracy or Imputed Multiclass Brier (and ranked worst of all 6 core runs on Roelofs `ECE_sweep`) |

---

## 2. Mathematical Diagnosis of the State of the Art

### 2.1 The Martingale Problem in Vanilla MAD (Choi et al., 2025)
Let $X_i^{(r)} \in \{0, 1\}$ denote whether agent $i \in \{1, \dots, K\}$ holds the correct answer at round $r$, and let $\bar{X}^{(r)} = \frac{1}{K}\sum_{i=1}^K X_i^{(r)}$ be the fraction of correct agents. In symmetric consensus-seeking MAD where agents update toward the observed peer distribution without an asymmetric verification signal:

$$\mathbb{E}\left[\bar{X}^{(r+1)} \mid \mathcal{F}_r\right] \approx \bar{X}^{(r)}$$

Whenever wrong arguments are *more persuasive* (e.g., matching common RLHF misconceptions or charismatic confident prose), correctness $\bar{X}^{(r)}$ becomes a supermartingale (equivalently, falsehood $1 - \bar{X}^{(r)}$ becomes a submartingale, so accuracy drops over rounds—as observed by Wynn et al., [arXiv:2509.05396](https://arxiv.org/abs/2509.05396)):

$$\text{Net Correction Rate (NCR)} = P\left(X_i^{(R)} = 1 \mid X_i^{(0)} = 0\right) \cdot P\left(X_i^{(0)} = 0\right) - P\left(X_i^{(R)} = 0 \mid X_i^{(0)} = 1\right) \cdot P\left(X_i^{(0)} = 1\right) = \mathbb{E}\left[X_i^{(R)} - X_i^{(0)}\right].$$

**How GFDP aims to break martingale symmetry:**
To achieve $\text{NCR} > 0$, update dynamics must create an **epistemic asymmetry favoring verifiable/sound arguments over shallow consensus or rhetoric**:
1. **Private Round-0 Priors + Falsification Conditions:** Prevents premature anchoring and makes each agent state *in advance* what evidence would refute its stance.
2. **Steelman Gate + Blind ITT Verification:** Forces an agent to reconstruct the opponent's strongest premise rather than dismissing a strawman—surfacing valid minority arguments that otherwise get ignored.
3. **Double Crux Isolation:** Concentrates attention on load-bearing factual/logical pivot premises where asymmetric truth verification is sharpest (Jiang et al., 2026).
4. **Anti-Sycophancy Evidence Gate:** Suppresses the negative term $P(X_i^{(R)}=0 \mid X_i^{(0)}=1)$ by forbidding updates justified merely by peer headcount.
5. **Consensus-Free Epistemic Synthesizer:** Preserves surviving minority arguments with explicit evidentiary weight instead of collapsing to the majority vote.

### 2.2 Proper Scoring Rules, Calibration & Overconfidence Metrics
Following Brier ([1950](https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2)), Gneiting & Raftery ([2007](https://doi.org/10.1198/016214506000001437)), and Prasad & Nguyen ([2025](https://arxiv.org/abs/2505.19184)), accuracy alone hides calibration errors, **but scoring rule choice is mathematically critical**:
- **Top-1 Binary Correctness Brier Score** (range $[0,1]$, lower is better):
  $$\text{BS}_{\text{top1}} = \frac{1}{N}\sum_{j=1}^N \left(\hat{p}_j - \mathbb{I}[\hat{y}_j = y_j]\right)^2, \quad \hat{p}_j \in [0, 1].$$
  *Scope warning:* Strictly proper **only** for estimating the conditional probability $P(\hat{y}_j = y_j)$ given a fixed chosen label $\hat{y}_j$. It is **not** jointly proper for ranking multi-class models with different accuracies because a wrong answer at $\hat{p}_j \to 0$ achieves penalty $\to 0$, strictly beating a correct answer at $\hat{p}_j < 1$.
- **Imputed (Uniform-Residual) Multiclass Brier Score** (based on Brier, [1950](https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2), range $[0,2]$, lower is better):
  $$\text{BS}_{\text{multi-imp}} = \frac{1}{N}\sum_{j=1}^N \sum_{c=1}^{C_j} \left(f_{j,c} - \mathbb{I}[y_j = c]\right)^2 = \frac{1}{N}\sum_{j=1}^N \left[\frac{C_j}{C_j - 1}\left(\hat{p}_j - \mathbb{I}[\hat{y}_j = y_j]\right)^2 + \frac{C_j - 2}{C_j - 1}\mathbb{I}[\hat{y}_j \ne y_j]\right],$$
  evaluated with $f_{j,\hat{y}_j} = \hat{p}_j$ and uniform maximum-entropy residual mass $q_j = (1 - \hat{p}_j)/(C_j - 1)$ on all $C_j - 1$ unchosen options. For binary items ($C_j=2$, `BBH`), $\text{BS}_{\text{multi-imp}} = 2\,\text{BS}_{\text{top1}}$ exactly (offset $0$); for $C_j > 2$ (`MuSR`, `SuperGPQA-Hard`), it is strictly proper for eliciting $(\arg\max_c q_c, \max_c q_c)$ over **coherent** predictions ($\hat{p}_j \ge 1/C_j$; verified `0` incoherent final predictions across all core and ablation runs) and adds the exact closed-form wrong-answer offset $(C_j-2)/(C_j-1)$ (`0.50` for $C_j=3$, `8/9 = 0.8889` for $C_j=10$), while remaining an imputed surrogate rather than a full $C_j$-class vector elicitation.
- **Expected Calibration Error (ECE)** across $M = 10$ exact Decimal right-closed probability bins $B_m$ (`[0, 0.1], (0.1, 0.2], ..., (0.9, 1.0]`, per [Guo et al., ICML 2017, arXiv:1706.04599](https://arxiv.org/abs/1706.04599)):
  $$\text{ECE} = \sum_{m=1}^{M} \frac{|B_m|}{N} \left|\text{acc}(B_m) - \text{conf}(B_m)\right|.$$
  *(Note: Avoid IEEE-754 `np.linspace` boundary drift on rounded LLM probabilities! With small $N \le 45$, fixed 10-bin ECE has high finite-sample variance and boundary sensitivity; we therefore report the frozen pre-results estimator (float `np.linspace` edges, `[lo, hi)` bins; commit `b7f94c4`), Guo right-closed ECE, exact `[lo, hi)` left-closed ECE, top-label equal-mass 5-bin $\text{ECE}^{\text{EM}}_{\text{BIN}}$ and monotonic equal-mass sweep ECE $\text{ECE}_{\text{sweep}}$ in $L_1$ and $\ell_2$ [[Roelofs et al., AISTATS 2022, arXiv:2012.08668](https://arxiv.org/abs/2012.08668)] (not the classwise ACE of [Nixon et al., CVPRW 2019, arXiv:1904.01685](https://arxiv.org/abs/1904.01685)), signed overconfidence $\mathbb{E}[\hat{p}] - \text{Acc}$, and Monte Carlo paired label-swap permutation $p$-values under conditional exchangeability [[Phipson & Smyth, 2010](https://doi.org/10.2202/1544-6115.1585); [Chung & Romano, 2013, arXiv:1304.5939](https://arxiv.org/abs/1304.5939)].)*
- **Wrong-Answer Confidence Inflation** (preregistered item-level formulation):
  $$\Delta \bar{p}_{\text{wrong}} = \frac{1}{|W|} \sum_{j \in W} \left(\bar{p}_j^{(R)} - \bar{p}_j^{(0)}\right), \quad W = \{j : \hat{y}_j \ne y_j\}.$$
  *(Causal-inference caveat: Conditioning on post-treatment final error $W$ compares potentially different item/agent subsets across protocols—a collider-conditioning bias that must be disclosed alongside unconditional metrics.)*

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
- `--max-budget-usd <amount>`: Built-in per-call spend guard, combined with our global atomic spend ledger (`hard_limit_usd = 9.50 < 10.00`).

### 3.2 Claude Haiku Pricing & Token Economics (Verified Nov 2026)
From Anthropic's official Claude API pricing documentation ([anthropic.com / claude.com pricing](https://www.anthropic.com/pricing), verified Nov 2026):
- **Claude Haiku 5.5 (`claude-haiku-5-5`):**
  - Standard API pricing ($\le$ 100K input tokens): **\$0.10 / 1M input tokens**, **\$0.50 / 1M output tokens** (prompts $>100\text{K}$: \$0.50/M input, \$2.50/M output; cache reads \$0.01/M $\le 100\text{K}$).
  - *Empirical realized scale in this study:* **\$9.1761** across **7,973** experimental calls (`R00`–`R11`) plus **\$0.0219** across **18** standalone `custom_ask` CLI demo calls (**\$9.1980 / \$10.0000** total ledger across **7,991** calls and **46,694,523 total tokens** incl. 12.30M cache-read and 21.62M cache-creation input tokens).
- **Claude Haiku 4.5 (`claude-haiku-4-5`)** — Legacy fallback: **\$1.00 / 1M input**, **\$5.00 / 1M output** (10× higher; not needed because `claude-haiku-5-5` succeeded on all 7,991 calls).

---

## 4. Key Gaps & Design Commitments Derived from SoTA

1. **No Free Lunch Over Voting Without Evidence:** Because Smit et al. (2024), Choi et al. (2025), and Ferreira et al. (2026) showed vanilla and persona-diverse MAD frequently tie or trail compute-matched Self-Consistency, our primary bar is **compute-matched** (`SC-Matched`) with exact USD/token tracking and Imputed Multiclass Brier scoring.
2. **Causal Isolation via Clean Ablations + Interventions:** Following Lipton & Steinhardt (2018) and Li et al. (2025), individual protocol components must be ablated *one at a time* without prompt-placeholder artifacts or multi-flag bundling, and repeated runs on overlapping items must be evaluated at the unique-item level (Hurlbert, 1984).
3. **Resumable, Deterministic Telemetry:** Every turn writes atomically to append-only JSONL with prompt hash, persona spec, token counts, and `total_cost_usd` (noting honestly that mid-item crashes before `items.jsonl` commit can incur small per-item retry spend recorded in `budget_events.jsonl`, and that `170` pre-patch decoy-strawman generation calls were billed without turn archiving—patched in `engine.py` for future replications).

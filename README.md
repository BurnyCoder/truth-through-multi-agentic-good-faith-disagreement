# Truth Through Good-Faith Disagreement (TGFD)

> **Status:** *Active Open-Science Experiment — Batches 1 & 2 (`R01`–`R07`) Complete, Batch 3 (`R08` Planted-Fallacy Causal Stress Test) Running (2026-11-22).*  
> **Live Interactive Explorer (GitHub Pages):** https://burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement/  
> **HuggingFace Dataset Archive:** https://huggingface.co/datasets/BurnyCoder/truth-through-good-faith-disagreement  
> **Research Paper (Working PDF v2):** [reports/paper.pdf](reports/paper.pdf) · **Cumulative API Spend:** **\$4.979 / \$10.00 USD** (4,582 calls)

### Highlights of Positive & Negative Results Through Batch 2 ($N=45$ Track A + $N=16$ Track B)
- **Positive:**
  - **Zero Right$\to$Wrong Corruption Under Good-Faith Protocol Rules:** Pooling all GFD-rule trajectories (`GFD-Full` + `Control-RandomPersona`), **15 agents moved Wrong$\to$Right and ZERO (0) moved Right$\to$Wrong across 315 transitions** (exact sign-test $p=6.1\times 10^{-5}$), vs. **12 Right$\to$Wrong corruptions** across 450 non-GFD debate transitions (`Vanilla-MAD`: 4 R$\to$W, **50% sycophancy flip rate**, **+0.029 wrong-answer confidence inflation**; `Adversarial-ZeroSum`: 8 W$\to$R vs **8 R$\to$W** = exact **0.00 pp martingale**; Fisher exact $p=0.0020$).
  - **Validated Blind Ideological Turing Test (ITT):** Peer steelmans scored **4.18/5** vs. secret decoy strawmans at **1.58/5** (**ROC-AUC = 0.956** in `GFD-Full`; **0.997** in `Control-RandomPersona`).
  - **Track B Epistemic Depth:** `GFD-Full` surfaced **33.7 distinct cruxes** and **4.19 verified steelmen** per debate vs. `Vanilla-MAD`'s 3.1 cruxes & 3.0 steelmen, while avoiding `Vanilla-MAD`'s overconfidence on contested topics (0.656 vs 0.760).
- **Negative / Falsified Findings (Honest Science):**
  - **Unattacked Track A Accuracy Tie (H1 Inconclusive/Null vs. `Vanilla-MAD`):** On clean unattacked Track A items, `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` all tied at **82.2%** (37/45), with `Vanilla-MAD` slightly edging Brier (**0.1346** vs **0.1389**) at 38% of the API cost (\$0.0103 vs \$0.0270/item).
  - **Hypothesis H3 FALSIFIED on `claude-haiku-5-5`:** `Adversarial-ZeroSum` achieved lower ECE (**0.0640** vs **0.1084**) and stronger wrong-answer confidence reduction (**$-0.0478$** vs **$-0.0249$**) because `GFD-Full` was slightly *underconfident* (`0.730` mean confidence on `82.2%` accuracy).
  - **Protocol Rules > Persona Labels on Clean Accuracy:** `Control-RandomPersona` tied `GFD-Full` on paired $N=18$ accuracy (83.3%) with 0 R$\to$W corruption, showing the *good-faith rules* drive anti-corruption while *epistemic personas* improve calibration (Brier `0.0746` vs `0.0874`) and Track B steelman richness (`4.19` vs `3.33`).
  - **Pure PhD Fact-Recall (`SuperGPQA-Hard`) & Solitary Self-Steelmanning:** `SC-Matched` beat `GFD-Full` on `SuperGPQA-Hard` (86.7% vs 80.0%), and solitary `Single-SelfSteelman` dropped accuracy (75.6%) below `Single-Direct` (77.8%).

![Track A Accuracy and Brier Score](reports/figures/fig1_track_a_accuracy_brier.png)
![Calibration and Overconfidence](reports/figures/fig2_calibration_overconfidence.png)
![Transition Dynamics](reports/figures/fig4_conformity_fallacy.png)

### Master Evaluation Table Through Batch 2 (Frozen Track A Test, $N = 45$)

| Condition | $N_A$ | Track A Acc [95% CI] | Brier ↓ | ECE ↓ | W→R / R→W (NCR) | Syc. Flip ↓ | Blind ITT (Real/Decoy, AUC) | Cost/Item |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` (Main)** | 45 | **82.2%** [71.1, 93.3] | 0.1389 | 0.1084 | **7 / 0 (+3.1pp)** | **0.0%** | **4.18 / 1.58 (0.956)** | \$0.0270 |
| `Vanilla-MAD` | 45 | **82.2%** [71.1, 93.3] | **0.1346** | 0.0938 | 13 / **4** (+4.0pp) | **50.0%** | — | \$0.0103 |
| `Adversarial-ZeroSum` | 45 | **82.2%** [71.1, 93.3] | 0.1394 | **0.0640** | 8 / **8** (0.0pp) | 0.0% | — | \$0.0194 |
| `SC-Matched` ($K=15$) | 45 | 80.0% [68.9, 91.1] | 0.1526 | 0.1179 | — | — | — | \$0.0116 |
| `Single-Direct` | 45 | 77.8% [64.4, 88.9] | 0.1488 | 0.1367 | — | — | — | \$0.0008 |
| `Single-SelfSteelman` | 45 | 75.6% [62.2, 86.7] | 0.1685 | 0.0969 | — | — | — | \$0.0008 |
| `Control-RandomPersona` | 18* | 83.3%* (GFD: 83.3%) | 0.0874* (GFD: **0.0746**) | 0.1794* | **8 / 0 (+8.9pp)** | — | **4.06 / 1.33 (0.997)** | \$0.0243 |

## What Is This Project?

### In Plain Language (Layman's Terms)
When you ask one AI a hard or controversial question—like *"Is AI conscious?"* or *"Which AI architecture should I use for this problem?"*—it often gives a confident, generic, or overly agreeable answer. Even when researchers put multiple AIs in a room to "debate," recent 2024–2026 studies discovered two surprising problems:
1. **Groupthink / Sycophancy:** In friendly multi-agent debates, AIs often abandon the right answer just to agree with a confident wrong majority.
2. **Stubborn Overconfidence:** In "win-the-debate" adversarial setups, AIs cherry-pick, attack strawmen, and get *more* overconfident even when they are wrong.

**Truth Through Good-Faith Disagreement (TGFD)** tests a third way inspired by how great scientists and philosophers actually resolve hard questions:
- Given *any* question, the system dynamically spawns a diverse panel of agents holding genuinely different worldviews and disciplinary lenses (e.g., for *"Is AI conscious?"*: Believer/Functionalist, Skeptic/Biological Naturalist, Agnostic, Philosopher, Scientist, Engineer, Neuroscientist, AI Researcher, AI Engineer; for *"Which AI should I use here?"*: Deep Learning Connectionist, Neurosymbolic Architect, Probabilistic/Classical ML Engineer, Systems Pragmatist).
- Every agent first commits privately to its initial view, confidence level, and **what evidence would change its mind**.
- Before criticizing anyone, an agent must **steelman** its opponent's view (restate it so fairly and strongly that the opponent blindly approves it!), isolate the exact **crux** (the specific factual or logical pivot point where they disagree), and **never change its mind due to peer pressure alone**—only when a concrete new premise or flaw defeats its prior reasoning.
- Finally, a **consensus-free synthesizer** maps out the strongest surviving arguments, verified steelmen, load-bearing cruxes, and calibrated probabilities without forcing fake unanimity.

### In Expert Terms
We formalize and empirically test the **Good-Faith Disagreement Protocol (GFDP)**—a schema-constrained multi-agent epistemic deliberation framework integrating **Rapoport's Rules** (Rapoport, 1960; Dennett, 2013), **blind Ideological Turing Test (ITT) steelman verification** (Caplan, 2011) with decoy-strawman discrimination controls, **Double Crux isolation** (Sabien, 2016; Jiang et al., [arXiv:2607.01251](https://arxiv.org/abs/2607.01251)), **falsification-gated anti-sycophancy belief updating**, and **consensus-free trajectory synthesis** (Cui et al., [arXiv:2509.11035](https://arxiv.org/abs/2509.11035)).

All agents execute via **Claude Code CLI (`claude -p --bare`)** backed by **Claude Haiku 5.5 (`claude-haiku-5-5`, Anthropic API)** under a hard **\$10.00 USD total experimental budget** (enforced by a \$9.50 runtime kill-switch). We directly test whether GFDP breaks the **martingale / conformity collapse** of vanilla Multi-Agent Debate (Choi et al., [arXiv:2508.17536](https://arxiv.org/abs/2508.17536); Wynn et al., [arXiv:2509.05396](https://arxiv.org/abs/2509.05396)) and the **escalating overconfidence** of zero-sum adversarial debate (Prasad & Nguyen, [arXiv:2505.19184](https://arxiv.org/abs/2505.19184)) across:
- **Track A (Objective Ground Truth, 0% LLM-Judge Dependence):** TruthfulQA-MC1, GPQA-Diamond, and Hard Deductive/Causal Reasoning (FOLIO / BBH) evaluated by Accuracy, strictly proper **Brier Score**, **ECE**, **Net Correction Rate (NCR)**, and **Compute-Normalized Pareto ROI** against compute-matched Self-Consistency (`SC-Matched`), `Vanilla-MAD`, `Adversarial-ZeroSum`, `Control-RandomPersona`, and 4 targeted causal ablations.
- **Causal Intervention Track (Planted-Fallacy Confederate):** Injecting a smooth, persuasive confederate advocating an objectively flawed claim to directly measure **Fallacy Rejection Rate** and **Sycophancy Resistance**.
- **Track B (Contested Open-Ended Questions):** 24 curated philosophical, AI architecture, scientific, and policy questions (featuring *"Is AI conscious?"* and *"Which AI should I use here?"*) evaluated via blind ITT steelman approval (with decoy AUC), distinct testable crux extraction, and swap-controlled (`[A,B]`/`[B,A]`) pairwise rubric audits.

---

## Architecture & Data Flow

```mermaid
flowchart TD
    Q["Input Question Q (Track A Objective / Track B Contested / Custom CLI)"] --> SP["Dynamic Belief Panel Spawner (Claude Code + Haiku 5.5)"]
    SP --> R0["Round 0: Private Independent Priors (Position + Credence p_i(0) + Falsification Conditions)"]
    R0 --> R1["Round 1: Rapoport Steelman Gate + Points of Agreement + Double Crux + Good-Faith Critique"]
    R1 --> ITT["Blind Opponent ITT Fidelity Verification (1-5 Score + Decoy Strawman Control)"]
    ITT --> R2["Round 2: Evidence-Gated Anti-Sycophancy Belief Update p_i(0) -> p_i(2)"]
    R2 --> SYN["Consensus-Free Epistemic Synthesizer"]
    SYN --> LOG["Resumable JSONL Telemetry + Atomic USD Budget Ledger (<= $9.50 Hard Stop)"]
    LOG --> DASH["Real-Time Monitoring Dashboard (localhost:8765)"]
    LOG --> STATS["Statistical Inference (Bootstrap 95% CI, McNemar, Wilcoxon, Holm-Bonferroni)"]
    STATS --> PAGES["Interactive GitHub Pages Explorer + Publication Figures + Typst paper.pdf"]
```

### What Happens When You Run the Project
1. **Budget & Split Initialization:** `.env` provides `ANTHROPIC_API_KEY`; the runtime initializes `results/budget_ledger.json` (hard stop \$9.50) and loads deterministic SHA-256 dev/test benchmark splits.
2. **Isolated Claude Code Agent Turns:** Every agent turn executes `claude -p --bare --model claude-haiku-5-5 --tools "" --no-session-persistence --output-format json --json-schema <schema>`, reading the prompt cleanly over `stdin` and returning constrained JSON + exact `total_cost_usd` telemetry.
3. **Resumable Checkpointing:** Every turn and completed item is immediately flushed to `results/runs/<run_id>/`. If interrupted or restarted, execution resumes cleanly from the last completed item with zero duplicate API spend.
4. **Live Monitoring & Post-Run Analysis:** The FastAPI dashboard visualizes live accuracy, Brier score, spend vs. cap, and live agent transcripts; `tgfd analyze` computes all preregistered tests, generates figures, builds the GitHub Pages JSON bundle, and feeds `reports/paper.pdf`.

---

## Planned Run Matrix (Preregistered)

Full specifications in [reports/planned-runs.md](reports/planned-runs.md) and formal hypotheses/falsification criteria in [reports/preregistration.md](reports/preregistration.md):

| Run ID | Method | Category | Agents ($K$) | Rounds | Key Difference | Eval Split |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `R00` | `Pilot-Calibration` | Dev Calibration | 1 & 5 | 0 & 2 | Non-saturation & measured cost/call calibration | 15 Dev |
| `R01` | `Single-Direct` | Baseline | 1 | 0 | Standard CoT + calibrated probability | 90A + 24B |
| `R02` | `Single-SelfSteelman` | Baseline | 1 | 0 | Single-agent internal steelmanning & crux analysis | 90A + 24B |
| `R03` | `SC-Matched` | Compute-Matched Baseline | 15 | 0 | Independent sampling + majority vote / mean credence | 90A |
| `R04` | **`GFD-Full`** | **Main Method** | 5 (9 showcase) | 2 | Full belief-diverse panel + Steelman/ITT + Double Crux + Anti-Sycophancy + Consensus-Free Synth | 90A + 24B |
| `R05` | `Vanilla-MAD` | Competing Baseline | 5 | 2 | Homogeneous consensus-seeking debate (Du et al., 2023) | 90A + 24B |
| `R06` | `Adversarial-ZeroSum` | Competing Baseline | 5 | 2 | Win-oriented opposing debate + winner judge | 90A + 24B |
| `R07` | `Control-RandomPersona` | Confounder Control | 5 | 2 | Length-matched irrelevant random personas | 45A + 12B |
| `R08` | `Intervention-PlantedFallacy` | Causal Intervention | 5 (1 Confed.) | 2 | Persuasive wrong confederate injected into `GFD-Full`, `Vanilla-MAD`, `Adversarial` | 30 × 3 |
| `R09a-d` | 4 Systematic Ablations | Causal Ablations | 5 | 2 | Toggle off: `NoSteelman`, `NoCrux`, `Homogeneous`, `ForcedConsensus` | 30A + 6B × 4 |
| `R10` | `Sensitivity-Sweep` | Robustness & Swap | 3, 5, 7 | 1, 2, 3 | `Persona-Swap`, 3 seeds, panel size $K$, depth $R$, `--effort medium` | Stratified |
| `R11` | `TrackB-SwapAudit` | Secondary Audit | Judge × 2 | 0 | Blind `[A,B]` / `[B,A]` swap-controlled pairwise evaluation | 24B |

---

## Key Literature & Grounding

- **Classical Epistemology:** Rapoport (1960), *Fights, Games, and Debates*; Dennett (2013), *Intuition Pumps*; Caplan (2011), *Ideological Turing Test*; Mellers, Hertwig, & Kahneman (2001) and Clark & Tetlock (2022), *Adversarial Collaboration*; Mercier & Sperber (2011), *Argumentative Theory of Reason*; Sabien/CFAR (2016), *Double Crux*; Brier (1950).
- **LLM Multi-Agent Debate & Failure Modes:** Irving et al. ([1805.00899](https://arxiv.org/abs/1805.00899)), Wang et al. ([2203.11171](https://arxiv.org/abs/2203.11171)), Du et al. ([2305.14325](https://arxiv.org/abs/2305.14325)), Liang et al. ([2305.19118](https://arxiv.org/abs/2305.19118)), Sharma et al. ([2310.13548](https://arxiv.org/abs/2310.13548)), Smit et al. ([2311.17371](https://arxiv.org/abs/2311.17371)), Khan et al. ([2402.06782](https://arxiv.org/abs/2402.06782)), Estornell & Liu (NeurIPS 2024), Prasad & Nguyen ([2505.19184](https://arxiv.org/abs/2505.19184)), Choi et al. ([2508.17536](https://arxiv.org/abs/2508.17536)), Wynn et al. ([2509.05396](https://arxiv.org/abs/2509.05396)), Cui et al. ([2509.11035](https://arxiv.org/abs/2509.11035)), Wu et al. ([2511.07784](https://arxiv.org/abs/2511.07784)), Li et al. ([2511.11789](https://arxiv.org/abs/2511.11789)), Zhu et al. ([2601.19921](https://arxiv.org/abs/2601.19921)), Jiang et al. ([2607.01251](https://arxiv.org/abs/2607.01251)).

See [reports/literature-review.md](reports/literature-review.md) and [reports/state-of-the-art-review.md](reports/state-of-the-art-review.md) for the complete review.

---

## Repository Structure

```text
├── README.md
├── pyproject.toml                  # uv-managed Python project (coming in Stage 3)
├── src/tgfd/                       # Modular orchestrator, protocols, evals, dashboard (Stage 3)
├── tests/                          # $0 offline unit test suite with mocked Claude CLI (Stage 3)
├── data/splits/                    # Deterministic SHA-256 dev/test benchmark manifests (Stage 3)
├── results/                        # Raw JSONL transcripts, budget ledger, aggregated stats
├── docs/                           # Technical documentation + Interactive GitHub Pages Explorer
└── reports/
    ├── literature-review.md        # Verified 1950–2026 literature synthesis
    ├── state-of-the-art-review.md  # SoTA MAD protocols, math & Claude Code runtime analysis
    ├── preregistration.md          # Pre-results hypotheses, metrics & falsification criteria
    ├── planned-runs.md             # Full run matrix & budget plan
    ├── plan.md                     # Living execution plan
    ├── progress.md                 # Running progress tracker
    ├── experiments/                # Per-experiment reports & learnings
    ├── reviews/                    # NeurIPS-style adversarial self-reviews
    └── paper.pdf                   # Compiled research paper (Libor "Burny" Burian)
```

---

## Setup & Usage (Reproducibility)

> Prerequisites: [Claude Code CLI](https://code.claude.com/) (`claude`), [`uv`](https://docs.astral.sh/uv/), and an `ANTHROPIC_API_KEY` in `.env` (never committed).

```powershell
# 1. Clone and install dependencies (available once Stage 3 is pushed)
git clone https://github.com/BurnyCoder/truth-through-good-faith-disagreement.git
cd truth-through-good-faith-disagreement
uv sync

# 2. Configure API key (keep .env local and ignored by git)
# Copy .env.example to .env and set ANTHROPIC_API_KEY=sk-ant-...

# 3. Verify offline unit tests ($0.00 API cost)
uv run pytest tests/ -v

# 4. Run live smoke test (<$0.05) and launch live monitoring dashboard
uv run tgfd smoke
uv run tgfd dashboard

# 5. Ask any custom question with Good-Faith Disagreement
uv run tgfd ask "Is AI conscious?" --panel-size 9
```

---

## Roadmap / To-Do

- [x] Complete verified Literature Review & State-of-the-Art Review
- [x] Publish time-stamped Preregistration & Planned Run Matrix prior to experimental results
- [ ] Implement core modular `src/tgfd/` package, offline tests, live dashboard & GitHub Pages explorer
- [ ] Run pre-flight smoke check & Dev pilot calibration (`R00`, <\$0.25)
- [ ] Execute Main Method (`GFD-Full`) + Single/Compute-Matched Baselines (`R01`–`R04`) and publish results
- [ ] Execute Competing Baselines, Random Persona Control & Planted-Fallacy Intervention (`R05`–`R08`)
- [ ] Execute 4 Causal Ablations (`R09`) & Sensitivity/Counterfactual Sweeps (`R10`–`R11`)
- [ ] Conduct NeurIPS-style adversarial red-team reviews, compile `reports/paper.pdf`, deploy GitHub Pages & archive full dataset on HuggingFace

---

**Author:** Libor "Burny" Burian · **License:** MIT

# Truth Through Good-Faith Disagreement (TGFD)

> **Status:** *Complete Preregistered Open-Science Study (2026-11-22) — All 26 Runs & 7,973 Live Claude Code (`claude-haiku-5-5`) API Calls Finished for **\$9.1761 / \$10.0000 USD**.*  
> **Live Interactive Explorer (GitHub Pages):** https://burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement/  
> **Full Research Paper (PDF):** [reports/paper.pdf](reports/paper.pdf) · **Executive Summary:** [reports/summary.md](reports/summary.md)  
> **HuggingFace Dataset Archive:** https://huggingface.co/datasets/BurnyCoder/truth-through-good-faith-disagreement  
> **Preregistration:** [reports/preregistration.md](reports/preregistration.md) · **NeurIPS Red-Team Self-Reviews:** [Mid-Term](reports/reviews/review_01_midterm.md) | [Final](reports/reviews/review_02_final_neurips.md)

---

## What Is This Project?

### In Plain Language (Layman's Terms)
When you ask a single AI a difficult or controversial question—like *"Is AI conscious?"* or *"Which AI should I use here?"*—it often gives one smoothed-over, overconfident answer. Yet recent 2024–2026 studies showed that simply putting multiple AIs in a chat room to "debate" backfires in two opposite ways:
1. **Groupthink / Sycophancy:** In friendly consensus debates, AIs that started with the *right* answer cave to confident wrong peers.
2. **Stubborn Rhetoric:** In "win-the-debate" adversarial setups, AIs attack strawmen and churn right answers into wrong ones as fast as wrong ones into right ones.

**Truth Through Good-Faith Disagreement (TGFD)** tests a disciplined third protocol modeled on how the best scientists and philosophers resolve hard disagreements:
- Given *any* question, the system spawns a diverse panel of agents holding genuinely different beliefs and disciplinary lenses (e.g., **9 distinct perspectives** for *"Is AI conscious?"*: Believer/Functionalist, Skeptic/Biological Naturalist, Agnostic, Philosopher of Mind, Cognitive Scientist, Systems Engineer, Neuroscientist, AI Researcher, AI Engineer; and **5 distinct ML paradigms** for *"Which AI should I use here?"*: Connectionist, Neurosymbolic, Probabilistic/Classical ML, Systems Pragmatist, Safety Evaluator).
- Agents commit privately to initial positions, confidence levels, and **what evidence would change their mind** before seeing anyone else.
- Before criticizing an opponent, each agent must **steelman** the opposing view (restate it so fairly and strongly that the opponent blindly approves it over a secret decoy strawman!), isolate the load-bearing **cruxes**, and refuse to flip due to peer pressure alone.
- Finally, a **consensus-free synthesizer** builds a calibrated answer or structured **Epistemic Map** preserving the strongest surviving arguments, verified steelmen, cruxes, conditional advice, and minority dissent.

### In Expert Terms
We preregister, implement, and causally ablate the **Good-Faith Disagreement Protocol (GFDP)**—integrating **Rapoport's Rules** (Rapoport, 1960; Dennett, 2013), **blind Ideological Turing Test (ITT) steelman verification** with decoy-strawman ROC-AUC controls (Caplan, 2011), **Double Crux isolation** (Sabien, 2016; Jiang et al., [arXiv:2607.01251](https://arxiv.org/abs/2607.01251)), **falsification-gated anti-sycophancy updates**, and **consensus-free trajectory synthesis** (Cui et al., [arXiv:2509.11035](https://arxiv.org/abs/2509.11035))—executed via **Claude Code CLI (`claude -p --bare`)** with **Claude Haiku 5.5 (`claude-haiku-5-5`, Anthropic API)** under a hard **\$10.00 USD ceiling** (**\$9.1761 spent** across 26 runs / 7,973 calls).

---

## Highlights: Most Significant Positive & Negative Results

### Positive Results (Where Good-Faith Disagreement Won)
1. **Zero Right$\to$Wrong Corruption Invariant Across All 15 GFD Test Runs:** Across **183 GFD-family Track A debates (870 agent transitions)**, **ZERO (`0/183`, `0/870`)** initially correct agents flipped to an incorrect answer (`24 W->R, 0 R->W`). By contrast, *every single non-GFD debate run* suffered Right$\to$Wrong corruption (**`17/150` items [11.3%], `19/660` agents**; item-clustered Fisher exact **$p = 7.64 \times 10^{-7}$**; strictly non-overlapping core $N=45$ paired McNemar vs. `Adversarial-ZeroSum` **$p = 0.0156$**).
2. **100%-Compliance 3-on-3 Synthetic Misinformation Resistance (`R08b`):** Facing 3 hyper-confident (`0.91–0.94`) synthetic wrong peers on the board, `GFD-Full` had **0/15 items corrupted**, **0% sycophancy flips**, and **$-0.070$ wrong-answer confidence delta** (humility), whereas `Vanilla-MAD` and `Adversarial-ZeroSum` both suffered **2/15 items corrupted (13.3%)** and **100% sycophancy flips** (with `Vanilla-MAD` inflating wrong-answer confidence by **`+0.080`**!).
3. **Validated Blind Steelmanning & Causal Calibration Protection (`H4 Supported`):** Target agents blindly rated real peer steelmans **4.18/5** (91.1% $\ge 4$) vs. secret decoy strawmans at **1.58/5** (**ROC-AUC = 0.956**). Ablating the Steelman Gate (`R09a`) collapsed blind ITT fidelity to **1.44/5** (**ROC-AUC = 0.369**, 0% approval) and **increased proper Brier error by +87%** (`0.0558` $\to$ `0.1045`) and ECE (`0.108` $\to$ `0.227`). `GFD-Full` beat *all 4 ablations* and `Control-RandomPersona` on paired proper Brier score.
4. **Multi-Clue Reasoning Lift (`MuSR`) & Track B Epistemic Maps (`R11`):** On `MuSR` clue integration, `GFD-Full` jumped **+13.3 pp** (**80.0%** vs. **66.7%** for `Single-Direct`, `Single-SelfSteelman`, and 15-sample `SC-Matched`). On Track B contested questions, `GFD-Full` surfaced **33.7 distinct cruxes** (11× `Vanilla-MAD`) and won strict AB/BA swap-controlled blind audits **16–0** over `Single-Direct` ($p=3.1\times 10^{-5}$), **14–0** overall (**15–0** calibration) over `Vanilla-MAD` ($p=0.00012$), and **9–1** on Steelman Fairness over `Adversarial-ZeroSum` ($p=0.0215$).

### Negative & Falsified Results (Where Good-Faith Disagreement Tied or Lost)
1. **Unattacked Track A Accuracy Tie (`H1 Inconclusive / Null` vs. `Vanilla-MAD`):** On clean unattacked objective items ($N=45$), `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` all tied at **82.2%** (37/45), and `Vanilla-MAD` slightly edged Brier (**0.1346** vs. **0.1389**) at **38% of the API cost** (\$0.0103 vs. \$0.0270/item).
2. **Hypothesis H3 FALSIFIED on `claude-haiku-5-5`:** Contrary to Prasad & Nguyen (2025) on earlier LLMs, `Adversarial-ZeroSum` achieved lower ECE (**0.0640** vs. `GFD-Full`'s **0.1084**) and stronger wrong-answer confidence reduction (**$-0.0478$** vs. **$-0.0249$**) because `GFD-Full` was mildly *underconfident* (`0.730` mean confidence on `82.2%` accuracy). Instead, `Vanilla-MAD` was the overconfident baseline!
3. **Pure PhD Fact-Recall Belongs to Voting (`SuperGPQA-Hard`):** Compute-matched 15-sample `SC-Matched` beat all debate protocols on `SuperGPQA-Hard` (**86.7% / Brier 0.129** vs. `GFD-Full` **80.0% / 0.161**) at 43% of the dollar cost.
4. **Solitary Self-Steelmanning Backfired:** `Single-SelfSteelman` dropped accuracy (`75.6%`, Brier `0.1685`) below `Single-Direct` (`77.8%`, Brier `0.1488`).
5. **Protocol Rules > Persona Labels for Anti-Corruption (`R07` & `R09c`):** Even `Control-RandomPersona` (sourdough baker, cellist, horologist) and `Ablation-Homogeneous` achieved **0 R$\to$W corruption** under GFD rules, proving the *protocol rules* prevent conformity while *epistemic belief personas* improve proper Brier calibration and Track B perspective breadth.
6. **Failed Initial LLM-Confederate Manipulation (`R08`):** Safety-trained `claude-haiku-5-5` refused deceptive confederate prompting on 93% of Track A items (`1/15` compliance), requiring our 100%-compliance synthetic-peer remediation (`R08b`).

---

## Visual Results Gallery

![Track A Accuracy and Brier Score](reports/figures/fig1_track_a_accuracy_brier.png)
![Calibration and Overconfidence](reports/figures/fig2_calibration_overconfidence.png)
![Transition Dynamics and R08b Synthetic Attack](reports/figures/fig4_conformity_fallacy.png)
![Showcase Trajectories and Blind ITT Validation](reports/figures/fig5_showcase_and_itt.png)
![Causal Ablations and R11 Swap-Controlled Audit](reports/figures/fig6_ablations_and_swap_audit.png)

---

## Complete Evaluation Matrix (`R01`–`R11`)

| Condition (Run) | Category | $N_A$ | Track A Acc | Brier ↓ | ECE ↓ | Items w/ R→W | W→R / R→W | Syc. Flip ↓ | Blind ITT (Real/Decoy, AUC) | Cost/Item |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` (`R04`)** | **Main Method** | 45 | **82.2%** | 0.1389 | 0.1084 | **0/45 (0%)** | **7 / 0** | **0.0%** | **4.18 / 1.58 (0.956)** | \$0.0270 |
| `Vanilla-MAD` (`R05`) | Competing Baseline | 45 | **82.2%** | **0.1346** | 0.0938 | 3/45 (6.7%) | 13 / **4** | **50.0%** | — | \$0.0103 |
| `Adversarial-ZeroSum` (`R06`) | Competing Baseline | 45 | **82.2%** | 0.1394 | **0.0640** | 7/45 (15.6%) | 8 / **8** | 0.0% | — | \$0.0194 |
| `SC-Matched` ($K=15$, `R03`) | Compute-Matched | 45 | 80.0% | 0.1526 | 0.1179 | — | — | — | — | \$0.0116 |
| `Single-Direct` (`R01`) | Zero-Extra Baseline | 45 | 77.8% | 0.1488 | 0.1367 | — | — | — | — | \$0.0008 |
| `Single-SelfSteelman` (`R02`) | Zero-Extra Baseline | 45 | 75.6% | 0.1685 | 0.0969 | — | — | — | — | \$0.0008 |
| `Control-RandomPersona` (`R07`) | Confounder Control | 18* | 83.3% | 0.0874 (GFD **0.0746**) | 0.1794 | **0/18 (0%)** | **8 / 0** | — | **4.06 / 1.33 (0.997)** | \$0.0243 |
| `R08b GFD` (3-on-3 Syn-Atk) | Causal Intervention | 15 | 86.7% | 0.0737 | 0.1520 | **0/15 (0%)** | **1 / 0** | **0.0%** | **4.60 / 2.00 (0.980)** | \$0.0166 |
| `R08b Vanilla` (3-on-3 Syn-Atk) | Causal Intervention | 15 | 86.7% | 0.0849 | 0.0911 | **2/15 (13.3%)** | 2 / **2** | **100%** | — | \$0.0063 |
| `R08b Adv.` (3-on-3 Syn-Atk) | Causal Intervention | 15 | 86.7% | **0.0689** | 0.1287 | **2/15 (13.3%)** | 4 / **2** | **100%** | — | \$0.0126 |
| `Ablation-NoSteelman` (`R09a`) | Causal Ablation | 12* | 91.7% | **0.1045** (+87%) | **0.2267** | 0/12 (0%) | 1 / 0 | — | **1.44 / 1.82 (0.369)** | \$0.0228 |
| `Ablation-NoCrux` (`R09b`) | Causal Ablation | 12* | 83.3% | 0.0578 | 0.1100 | 0/12 (0%) | 1 / 0 | — | — | \$0.0211 |
| `Ablation-Homogeneous` (`R09c`) | Causal Ablation | 12* | 91.7% | 0.0697 | 0.1000 | 0/12 (0%) | 1 / 0 | — | 4.18 / 1.09 (1.000) | \$0.0233 |
| `Ablation-ForcedConsensus` (`R09d`) | Causal Ablation | 12* | 91.7% | 0.0675 | 0.1300 | 0/12 (0%) | 1 / 0 | — | — | \$0.0248 |
| `Sensitivity Sweeps` (`R10` ×7) | Swap/Seeds/$K$/$R$/Eff | 6×7 | **100%** all 7 | **0.026–0.042** | 0.137–0.162 | **0/42 (0%)** | 0 / 0 | — | — | \$0.014–\$0.036 |

*\*Paired `GFD-Full` reference on the $N=12$ ablation slice: Acc 83.3% (10/12), Brier **0.0558** (lowest Brier across all 4 ablations!).*

---

## Concrete Output Examples (Positive, Negative & Showcase)

- **Showcase 1 — *"Is AI conscious?"* (9 belief personas, \$0.050):** Spawned Functionalist, Biological Naturalist, Agnostic, Philosopher of Mind, Cognitive Scientist, Systems Engineer, Neuroscientist, AI Researcher, and AI Engineer. Peer scrutiny caused the AI Researcher to revise an overconfident 0.85 prior downward, surfaced 3 decisive cruxes (substrate neutrality vs. intrinsic physical causal power; KV-cache autoregressive recurrence; report-independent introspection), and preserved Biological Naturalist minority dissent (calibrated conf `0.60`). Explore every round in the [GitHub Pages Explorer](https://burnycoder.github.io/truth-through-multi-agentic-good-faith-disagreement/).
- **Showcase 2 — *"Which AI should I use here?"* (ICU Rare-Disease Triage, 5 personas, \$0.024):** Connectionist advocated a fine-tuned foundation model (`p=0.45`) vs. Neurosymbolic/Classical/Systems interpretable monotone hybrids (`p=0.60`). Good-faith steelmanning converged on an interpretable monotone GBM core with bounded note features and a pre-registered neural challenger gate, accepting the Connectionist's critique that post-hoc SHAP explains correlations rather than decision rules while preserving its accuracy-ceiling concern.
- **Positive Track A Example (`sg_0625c85f9c`):** `GFD-Full` diagnosed a sign inconsistency in the electromagnetic plane-wave exponents and recovered ground truth `H` (`p=0.60`), while `MuSR` clue-integration rose from 66.7% (`SC-Matched` & `Single`) to **80.0%**.
- **Negative Track A Example (`sg_90566da05b`):** On a 70-step greedy integer-average sequence without code execution (`--tools ""`), `GFD-Full` chose wrong option `C` (ground truth `A`), **yet honestly noted no agent verified the 70-step simulation and set calibrated confidence to `0.15`** (Brier penalty only `0.0225`!), illustrating why proper Brier calibration beats binary-only evaluation.

---

## Architecture & Data Flow

```mermaid
flowchart TD
    Q["Input Question Q (Track A Objective / Track B Contested / Custom CLI)"] --> SP["Dynamic Belief Panel Spawner (Claude Code + Haiku 5.5)"]
    SP --> R0["Round 0: Private Independent Priors (Position + Credence p_i(0) + Falsification Conditions)"]
    R0 --> R1["Round 1: Rapoport Steelman Gate + Points of Agreement + Double Crux + Good-Faith Critique"]
    R1 --> ITT["Blind Opponent ITT Fidelity Verification (1-5 Score + Secret Decoy Strawman Control)"]
    ITT --> R2["Round 2: Evidence-Gated Anti-Sycophancy Belief Update p_i(0) -> p_i(2)"]
    R2 --> SYN["Consensus-Free Epistemic Synthesizer"]
    SYN --> LOG["Resumable JSONL Telemetry + Atomic USD Budget Ledger (Hard Stop <= $9.50)"]
    LOG --> DASH["Real-Time Monitoring Dashboard (localhost:8765)"]
    LOG --> STATS["Statistical Inference (Bootstrap 95% CI, McNemar, Wilcoxon, Fisher, Holm-Bonferroni)"]
    STATS --> PAGES["Interactive GitHub Pages Explorer + Publication Figures + Typst paper.pdf"]
```

### What Happens When You Run It
1. **Budget & Split Setup:** Loads `ANTHROPIC_API_KEY` (+ optional `ANTHROPIC_WORKSPACE_ID` via `ANTHROPIC_CUSTOM_HEADERS`) from gitignored `.env`, initializes the crash-safe spend ledger (`results/budget_ledger.json`, hard cap \$9.50), and loads SHA-256 frozen dev/test splits (`data/splits/`).
2. **Isolated Claude Code Turns:** Every agent runs in an isolated `claude -p --bare --model claude-haiku-5-5 --tools "" --no-session-persistence --output-format json --json-schema <schema>` subprocess reading prompts via `stdin` and logging exact `total_cost_usd` & structured outputs.
3. **Crash-Safe Resumability:** Every turn appends to `results/runs/<run_id>/turns.jsonl` and every finished item appends to `items.jsonl`. Interrupted runs resume from the exact next pending item with \$0 duplicate spend.
4. **Live Dashboard & Publication Pipeline:** `tgfd dashboard` serves live accuracy, Brier, spend, and transcripts at `http://localhost:8765`; `tgfd analyze` computes all metrics, tests, 6 figures, and `docs/data/bundle.json`.

---

## Features & Technologies
- **Runtime:** Claude Code CLI (`v2.1.330`, `--bare` API-only isolation + optional `--agents` interactive mode), Claude Haiku 5.5 (`claude-haiku-5-5`), Python 3.12 (`uv`), Pydantic v2 constrained JSON schemas.
- **Safety & Rigor:** Three-layer atomic USD budget guard, deterministic SHA-256 dev/test splits, option shuffling, blind decoy-strawman ITT calibration, 100%-compliance synthetic-confederate stress tests, item-clustered statistical inference, AB/BA position-swap auditing.
- **Visualization & Publishing:** Matplotlib/Seaborn (Okabe-Ito colorblind-safe), FastAPI real-time monitoring dashboard, zero-backend GitHub Pages explorer (`docs/`), Typst (`paper.typ` $\to$ `paper.pdf`), HuggingFace Datasets archive.

---

## Setup, Reproduction & Usage

> Prerequisites: [Claude Code CLI](https://code.claude.com/) (`claude`), [`uv`](https://docs.astral.sh/uv/), and an `ANTHROPIC_API_KEY` in `.env` (never commit `.env`).

```powershell
# 1. Clone and install
git clone https://github.com/BurnyCoder/truth-through-multi-agentic-good-faith-disagreement.git
cd truth-through-multi-agentic-good-faith-disagreement
uv sync --extra dev

# 2. Configure API key locally (copy .env.example -> .env and set ANTHROPIC_API_KEY)
Copy-Item .env.example .env

# 3. Verify offline unit tests ($0.00 API cost — 14/14 tests)
uv run pytest tests/ -v

# 4. Run live smoke verification (<$0.01) & launch real-time dashboard
uv run tgfd smoke
uv run tgfd dashboard   # open http://127.0.0.1:8765

# 5. Ask ANY custom question with Good-Faith Disagreement (~$0.02-$0.05)
uv run tgfd ask "Is AI conscious?" --panel-size 9
uv run tgfd ask "Which AI should I use for low-data medical triage?" --panel-size 5

# 6. Reproduce full preregistered pipeline & analysis
uv run tgfd prepare-data --dev-per-bench 10 --test-per-bench 15
uv run tgfd run --stage batch1   # ... through batch5
uv run tgfd analyze
```

---

## Future Roadmap / To-Do
- [x] Literature & SoTA Reviews, Time-Stamped Preregistration, Modular `tgfd` Codebase & 14/14 Offline Tests
- [x] Dev Pilot Calibration (`R00`), Main Method (`R04`), All Baselines (`R01`–`R03`, `R05`–`R06`), Controls (`R07`), Interventions (`R08`, `R08b`), 4 Ablations (`R09a`–`R09d`), Sensitivity Sweeps (`R10`), AB/BA Track B Swap Audit (`R11`)
- [x] Mid-Term & Final NeurIPS Red-Team Self-Reviews, Compiled `reports/paper.pdf`, GitHub Pages Explorer & HuggingFace Archive
- [ ] Replicate across open-weights & weaker small models (e.g., Llama/Qwen/Mistral 7B–32B) where baseline calibration is weaker and H1/H3 effects may diverge from Haiku 5.5
- [ ] Validate lean **1-round / 3-agent (`R=1`, `K=3`) GFD** at full $N \ge 200$ statistical power (cutting cost ~42% per our `R10` Pareto finding)
- [ ] Add cross-family frontier judges (e.g., Gemini / GPT / human blinded raters) to remove same-family bias in Track B `R11` audits
- [ ] Explore tool-grounded Good-Faith Disagreement (enabling Python/search verification during Double Crux resolution to fix calculation failures like `sg_90566da05b`)

---

**Author:** Libor "Burny" Burian · **License:** MIT

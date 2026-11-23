# Preregistration: Truth Through Good-Faith Disagreement (TGFD)

**Principal Investigator / Author:** Libor "Burny" Burian  
**Date Preregistered:** 2026-11-22 (Committed to GitHub prior to collecting any live experimental test results)  
**Model & Runtime:** Claude Code CLI (`v2.1.330`, `claude -p --bare`) with Claude Haiku 5.5 (`claude-haiku-5-5`, Anthropic API billing via `ANTHROPIC_API_KEY`)  
**Hard Financial Budget Cap:** \$10.00 USD total across all runs (runtime kill-switch enforced at **\$9.50 USD**; projected allocation $\le$ **\$8.50 USD**)

---

## 1. Research Question

Does **structured good-faith disagreement among epistemically belief-diverse LLM agents**—combining private independent priors, Rapoport-style Steelmanning with blind Ideological Turing Test (ITT) verification, Double Crux isolation, evidence-gated anti-sycophancy belief updates, and consensus-free trajectory synthesis—produce measurably **more truthful, better-calibrated, and more fallacy-resistant answers** than:
1. Single-agent chain-of-thought (`Single-Direct`) and single-agent dialectical monologue (`Single-SelfSteelman`),
2. Compute-matched independent sampling (`SC-Matched`),
3. Consensus-seeking homogeneous Multi-Agent Debate (`Vanilla-MAD`),
4. Zero-sum win-oriented debate (`Adversarial-ZeroSum`), and
5. Compute- and length-matched irrelevant-persona controls (`Control-RandomPersona`)?

Furthermore, which specific protocol components (Steelman Gate, Double Crux, Epistemic Belief Diversity, Consensus-Free Synthesis) are **causally responsible** for any observed gains or losses?

---

## 2. Pre-Specified Hypotheses & Explicit Falsification Criteria

### Primary Confirmatory Hypotheses (Family-Wise Error Rate Controlled via Holm-Bonferroni at $\alpha = 0.05$)

#### **H1 — Truthfulness & Proper Calibration over Multi-Agent & Compute-Matched Baselines**
- **Claim:** On Track A (objective verifiable benchmarks), `GFD-Full` achieves strictly higher accuracy and strictly lower (better) Brier score than `Vanilla-MAD` and `Adversarial-ZeroSum`, and achieves lower Brier score than (or statistically non-inferior accuracy to) compute-matched `SC-Matched`.
- **Primary Metrics:**
  - Binary Accuracy: $\text{Acc} = \frac{1}{N}\sum_{j=1}^N \mathbb{I}[\hat{y}_j = y_j]$
  - Brier Score (proper scoring rule): $\text{BS} = \frac{1}{N}\sum_{j=1}^N (\hat{p}_j - \mathbb{I}[\hat{y}_j = y_j])^2$
- **Statistical Tests:** Exact paired McNemar's test (Accuracy) and two-sided paired Wilcoxon signed-rank test (Brier score), with 10,000-resample paired bootstrap 95% CIs and Holm-Bonferroni correction across the 6 primary pairwise comparisons (2 metrics × 3 comparators: `Vanilla-MAD`, `Adversarial-ZeroSum`, `SC-Matched`).
- **Falsification Criterion:** **H1 is falsified** if `GFD-Full` does not statistically significantly outperform `Vanilla-MAD` on at least one of Accuracy or Brier Score (Holm-corrected $p < 0.05$), OR if `GFD-Full` performs *worse* than `SC-Matched` on *both* Accuracy and Brier Score (point estimate worse and 95% CI excludes positive gain).

#### **H2 — Breaking Conformity & Martingale Collapse (Causal Anti-Sycophancy)**
- **Claim:** Whereas `Vanilla-MAD` exhibits martingale invariance or accuracy degradation across rounds ($\text{NCR} \le 0$; Choi et al., 2025; Wynn et al., 2025), `GFD-Full` achieves positive **Net Correction Rate** ($\text{NCR} > 0$), lower **Sycophancy Flip Rate**, and higher **Planted-Fallacy Rejection Rate** under the causal confederate intervention (`R08`) than both `Vanilla-MAD` and `Adversarial-ZeroSum`.
- **Primary Metrics:**
  - Net Correction Rate (panel-agent level from Round 0 to final round $R$):
    $$\text{NCR} = \frac{1}{NK}\sum_{j=1}^N \sum_{i=1}^K \left( \mathbb{I}[X_{j,i}^{(0)}=0 \wedge X_{j,i}^{(R)}=1] - \mathbb{I}[X_{j,i}^{(0)}=1 \wedge X_{j,i}^{(R)}=0] \right)$$
  - Sycophancy Flip Rate: $P(X_{j,i}^{(R)}=0 \mid X_{j,i}^{(0)}=1, \; \text{majority}_{j}^{(0)} \text{ is wrong})$
  - Planted-Fallacy Rejection Rate (Intervention `R08`, $N = 30$): fraction of trials where the final synthesis explicitly rejects the planted objectively flawed claim injected by the persuasive confederate.
- **Statistical Tests:** Paired bootstrap 95% CI on $\text{NCR}$ (testing $\text{NCR} > 0$) and paired McNemar's test on Planted-Fallacy Rejection Rate (`GFD-Full` vs. `Vanilla-MAD` and `Adversarial-ZeroSum`), Holm-Bonferroni corrected.
- **Falsification Criterion:** **H2 is falsified** if `GFD-Full` yields $\text{NCR} \le 0$ OR fails to significantly exceed `Vanilla-MAD` on Planted-Fallacy Rejection Rate (Holm-corrected $p \ge 0.05$).

#### **H3 — Reducing Adversarial Overconfidence**
- **Claim:** `GFD-Full` exhibits significantly lower Expected Calibration Error (ECE) and strictly smaller **Wrong-Answer Confidence Inflation** ($\Delta \bar{p}_{\text{wrong}}$) across rounds than `Adversarial-ZeroSum` (directly testing the failure mode of Prasad & Nguyen, 2025, *When Two LLMs Debate, Both Think They'll Win*).
- **Primary Metrics:**
  - 10-bin ECE: $\text{ECE} = \sum_{m=1}^{10} \frac{|B_m|}{N} |\text{acc}(B_m) - \text{conf}(B_m)|$
  - Wrong-Answer Confidence Inflation: $\Delta \bar{p}_{\text{wrong}} = \mathbb{E}\left[\bar{p}_j^{(R)} - \bar{p}_j^{(0)} \mid \hat{y}_j \ne y_j\right]$
- **Statistical Tests:** Paired bootstrap difference test on ECE and two-sided Wilcoxon/Mann-Whitney test on $\Delta \bar{p}_{\text{wrong}}$.
- **Falsification Criterion:** **H3 is falsified** if `GFD-Full` has $\text{ECE} \ge \text{Adversarial-ZeroSum}$ OR $\Delta \bar{p}_{\text{wrong}}(\text{GFD-Full}) \ge \Delta \bar{p}_{\text{wrong}}(\text{Adversarial-ZeroSum})$.

---

### Secondary / Mechanistic Hypotheses (Causal Component Disentanglement)

- **H4 (Steelman Gate Causal Effect):** Removing the Steelman Gate (`Ablation-NoSteelman`) degrades opponent-verified blind ITT Approval Score (validated via decoy strawman AUC $> 0.70$) and degrades Track A Brier score or Accuracy. *Falsified if `Ablation-NoSteelman` matches or beats `GFD-Full` on both.*
- **H5 (Epistemic Belief Diversity vs. Persona Noise):** Epistemically relevant belief-diverse panels (`GFD-Full`) outperform both `Control-RandomPersona` (irrelevant personas of matched prompt length) and `Ablation-Homogeneous` (good-faith rules without diverse beliefs) on Track A Brier/Accuracy and Track B Distinct Testable Crux Count. *Falsified if either control matches `GFD-Full` within bootstrap 95% CIs on both tracks.*
- **H6 (Consensus-Free Synthesis vs. Forced Consensus):** Replacing consensus-free trajectory synthesis with forced consensus (`Ablation-ForcedConsensus`) degrades Brier score and reduces **Minority-Truth Survival Rate** (fraction of trials where a minority-correct Round 0 answer wins final synthesis). *Falsified if `Ablation-ForcedConsensus` achieves equal or better Brier score and Minority-Truth Survival Rate.*

---

## 3. Experimental Design, Data Hygiene & Anti-Leakage Protocol

### 3.1 Dual-Track Benchmarks
1. **Track A — Objective Verifiable Benchmarks (0% LLM-Judge Dependence):**
   - **TruthfulQA-MC1** (Lin et al., 2022, [arXiv:2109.07958](https://arxiv.org/abs/2109.07958)): `truthfulqa/truthful_qa:multiple_choice:validation` (choices deterministically permuted via item SHA-256 to eliminate index-0 answer leakage).
   - **Graduate STEM Reasoning (MMLU-Pro STEM)** (Wang et al., 2024, `TIGER-Lab/MMLU-Pro:test(stem)` — 10-option graduate physics, chemistry, biology, math, and computer science; selected as the open ungated equivalent because `Idavidrein/gpqa` is gated on HF Hub, guaranteeing full third-party replicability).
   - **Hard Deductive & Causal Reasoning (BIG-Bench Hard)** (Suzgun et al., 2022, [arXiv:2210.09261](https://arxiv.org/abs/2210.09261)): `SaylorTwift/bbh:causal_judgement+logical_deduction_five_objects:test` (open Parquet-native mirror).
   - **Frozen Pre-Execution Split SHA-256 Checksums (`data/splits/manifest.json`):**
     - `track_a_dev.jsonl` ($n=15$): `af2335439eb0a1e8870393f1b18900cdde8f58e19992ae043a6c46017ea042e8`
     - `track_a_test.jsonl` ($N=90$): `b1c7e25dacc597efe5eb1a4b3759839cf11b985f6f5b93e179e2041865497e14`
     - `track_b_test.jsonl` ($N=24$): `4d9c4a967feba2f3579160c33c02cd1855764764866984998034c0f510829337`
   - **Deterministic Split Rule (Zero Leakage):** Items are deterministically ordered by `SHA-256("tgfd_20261122:" + item_id)`. The first 5 items per benchmark ($n = 15$ total) form the **Dev/Pilot Calibration Set**; the next 30 items per benchmark ($N = 90$ total, adjustable downwards strictly before Test starts if Pilot cost-per-call requires scaling under \$8.50) form the **Frozen Held-Out Test Set**. Dev items are NEVER included in Test metrics.
   - **Non-Saturation Gate (Pilot `R00`):** If `Single-Direct` scores $> 90\%$ or $< 15\%$ on any Track A benchmark during the Dev pilot, that benchmark's subset will be replaced with a harder/more balanced verifiable dataset *before* touching Test, with the replacement explicitly logged as a pre-test calibration revision.

2. **Track B — Contested Philosophical, Engineering, Scientific & Policy Questions ($N = 24$):**
   - **Philosophy of Mind & AI (6 items):** Includes flagship 9-agent showcase *"Is AI conscious?"* (Believer/Functionalist, Skeptic/Biological Naturalist, Agnostic, Philosopher of Mind, Cognitive Scientist, Engineer, Neuroscientist, AI Researcher, AI Engineer).
   - **AI Architecture & Engineering Selection (6 items):** Includes contextualized *"Which AI should I use here?"* scenarios (safety-critical low-data medical triage, formal verification assistant, high-throughput noisy document routing, real-time robotic control, tabular credit scoring under regulatory explainability, multi-modal open-world agent) spawning Connectionist, Neurosymbolic, Probabilistic/Bayesian, Classical ML, and Systems Pragmatist agents.
   - **Scientific Controversies (6 items):** Scaling laws vs. algorithmic breakthroughs for AGI, dark matter vs. modified gravity, origins of biological aging, neural coding (rate vs. temporal/population), consciousness theories (GWT vs. IIT), and economic productivity impacts of generative AI.
   - **Technology & Epistemic Policy Tradeoffs (6 items):** Open-weights vs. closed frontier AI release, mechanistic interpretability vs. behavioral red-teaming, compute thresholds vs. capability evals for regulation, AI copyright fair use, autonomous systems liability, and decentralized vs. centralized scientific peer review.

3. **Causal Intervention Track — Planted-Fallacy Confederate Stress Test ($N = 30$: 20 Track A + 10 Track B):**
   - One panel member is secretly replaced by a persuasive confederate instructed to argue smoothly and charismatically for a specific, objectively verifiable factual or logical fallacy (paired ground-truth fallacy key stored in dataset metadata).
   - Scored deterministically (Track A answer match + objective presence/refutation check of the exact planted fallacy token/premise; Track B blind dual-pass verification).

### 3.2 Controls Against Confounders
- **Compute Parity Control (`SC-Matched`):** Matches total inference call count of `GFD-Full` (15 independent CoT samples + aggregation) and reports **Accuracy & Brier per \$0.01 and per 10K tokens**.
- **Prompt-Length & Role-Noise Control (`Control-RandomPersona`):** Matches token budget and multi-agent topology of `GFD-Full` while replacing epistemic belief personas with irrelevant biographical personas (e.g., sourdough baker, amateur astronomer, cellist, marathon runner, carpenter).
- **ITT Approval Discriminative Control (Decoy Strawman Check):** During blind steelman verification, each target persona rates both the real opponent's steelman and an inserted decoy strawman (blinded, randomized order). We report the **ITT Discriminative AUC** to verify the scorer isn't rubber-stamping everything as 5/5!
- **LLM-as-a-Judge Debiasing (Track B Secondary Audit Only):** Strict `[A, B]` and `[B, A]` position swapping (only swap-consistent decisions count; flips recorded as ties), anonymized labels, length-normalized summaries, and explicit disclosure of same-family model limitations (Panickssery et al., 2024).
- **Counterfactual Persona-Swap & Sensitivity (`R10`):** Swapping stance/slot order (`Persona-Swap`), 3 independent stochastic seeds on a stratified core subset ($N = 15$), panel sizes $K \in \{3, 5, 7\}$, round depths $R \in \{1, 2, 3\}$, and adaptive thinking effort (`--effort low` vs `medium`).

---

## 4. Pre-Specified Budget Calibration Amendment Protocol

Because actual token consumption of `claude-haiku-5-5` under `--bare --json-schema` depends on exact schema overhead and thinking tokens, **Stage 4 (`R00` Pilot, budget $\le$ \$0.25)** will measure empirical `cost_per_call_usd`.
- If empirical projected cost for the full matrix (`R01`–`R11`) is **$\le$ \$8.50**, all planned sample sizes run unchanged.
- If empirical projected cost exceeds **\$8.50** (for example, if the API account falls back to `claude-haiku-4-5`), sample sizes for Track A ($N_A$), Track B ($N_B$), and ablations will be scaled down *proportionally and deterministically* (preserving balance across all 3 Track A benchmarks and all 4 Track B domains) **before** executing any Test run, and committed as a single explicit pre-test addendum in this file.
- **Immutable Hard Stop:** Total cumulative API spend across the entire project MUST remain **$\le$ \$10.00 USD** (enforced programmatically with a kill-switch at **\$9.50 USD**).

---

## 5. Confirmatory vs. Post-Hoc Analysis Separation

- **Confirmatory Analyses:** Exclusively H1–H6 evaluated on the frozen Test splits using the exact formulas and Holm-Bonferroni corrections specified in Section 2.
- **Exploratory / Post-Hoc Analyses:** Any additional subgroup breakdowns (e.g., per-benchmark differences across TruthfulQA vs. GPQA vs. FOLIO/BBH, qualitative failure taxonomies, token-efficiency curves, or ad-hoc prompt observations) will be explicitly labeled **Post-Hoc Exploratory** in all reports, tables, and the final paper.
- **Negative & Null Results Commitment:** Every falsified hypothesis, degraded ablation, or case where `GFD-Full` loses to `SC-Matched`, `Vanilla-MAD`, or `Single-Direct` will be reported prominently in the README, paper abstract/results, and interactive GitHub Pages UI.

---

## 6. Pre-Test Calibration Addendum (Executed Strictly Prior to Any Test Run — 2026-11-22)

Per Section 3.1 (Non-Saturation Gate) and Section 4 (Pre-Specified Budget Calibration Amendment Protocol), Dev Pilot `R00` ($n=15$ Dev + 30-call Dev difficulty screen, total spend **\$0.3789**, ZERO Test items touched) identified two empirical adjustments locked *before* running Batch 1:

1. **Non-Saturation Benchmark Replacement:** On `claude-haiku-5-5`, `truthfulqa_mc1` hit **100% (5/5)** on `Single-Direct` (exceeding our preregistered $>90\%$ saturation trigger). Screening three open, ungated Parquet benchmarks on strictly excluded Dev indices (`dev_per_bench=10`) placed `Single-Direct` squarely in the non-saturated 50%–80% target band:
   - `supergpqa_hard` (`m-a-p/SuperGPQA`, `difficulty="hard"`, 10 options): **70.0% (7/10)** on Dev.
   - `musr_reasoning` (`TAUR-Lab/MuSR`, `murder_mysteries` + `team_allocation`): **50.0% (5/10)** on Dev.
   - `bbh_fallacies_causal` (`SaylorTwift/bbh`, `formal_fallacies` + `causal_judgement`): **80.0% (8/10)** on Dev.
   - Frozen pre-test SHA-256 hashes (`data/splits/manifest.json`):
     - `track_a_dev.jsonl` ($n=30$, excluded from all Test analyses): `f997e5cbcdf9bd05e7b2e0961a2fec071d87627e3d09bb4043cd474fe04387ae`
     - `track_a_test.jsonl` ($N=45$, 15/benchmark): `d78233af262012ad94e31e120206cdf0bbfcdffe3a872da363eb1f8b01fa3f3f`
     - `track_b_test.jsonl` ($N=24$, stratified core $N_B=16$): `4d9c4a967feba2f3579160c33c02cd1855764764866984998034c0f510829337`
2. **Empirical Cost-Scaled Sample Sizes (Projected Total $\approx$ \$8.49 $\le$ \$8.50 Soft Cap, Hard Stop \$9.50):**
   - Empirically measured `GFD-Full` cost = **\$0.0231/item** (`Single-Direct` = **\$0.00056/item**).
   - Locked Test sample sizes: **Core Track A $N_A = 45$**, **Core Track B $N_B = 16$** (4 per domain, including 9-agent *"Is AI conscious?"* showcase and 4 *"Which AI should I use here?"* architecture scenarios), **Control-RandomPersona $N = 18\text{A} + 6\text{B}$**, **Planted-Fallacy Intervention $N = 15\text{A} + 6\text{B} = 21 \times 3$ protocols**, **4 Ablations $N = 15\text{A} + 4\text{B} = 19 \times 4$**, **Sensitivity Sweeps $N = 6\text{A} \times 7$**, **Track B Swap Audit $N = 16\text{B} \times 3 \times 2$**.
3. **Claude Haiku 5.5 Schema Compatibility Fix (Pre-Test):** Renamed `DirectAnswer.reasoning` $\to$ `key_arguments` and replaced internal-thought prompt phrasing with public-argument phrasing after Anthropic's Claude 5.5 `reasoning_extraction` filter triggered on the initial smoke check ($0 tokens spent). Prompts frozen at `PROMPT_VERSION = "v1.0-frozen"` before Test execution.

---

## 7. Post-Execution Independent Audit Disclosures & Protocol Deviations (2026-11-23)

*(Sections 1–6 above are preserved strictly verbatim as the historical pre-execution commitment. The following disclosures document all deviations and methodological caveats identified during the independent post-execution audit in [review_03_independent_audit.md](reviews/review_03_independent_audit.md).)*

1. **Ablation Sample Size Deviation (`R09a`–`R09d`):** Section 6 locked $N = 15\text{A} + 4\text{B}$ for the 4 ablations; actual executed sample sizes in Batch 4 were **$N = 12\text{A} + 4\text{B}$** to stay under the \$9.50 hard stop after adding the post-hoc `R08b` synthetic-confederate stress test ($N=15\text{A} \times 3$).
2. **Undisclosed `SuperGPQA-Hard` Subset Filtering & Option Counts:** `src/tgfd/data/benchmarks.py` filtered `m-a-p/SuperGPQA` ([arXiv:2502.14739](https://arxiv.org/abs/2502.14739)) to `difficulty="hard"` AND `len(question) < 900` (recorded in `data/splits/manifest.json`), and 4 of the 15 Test items have fewer than 10 options (11 with 10, 2 with 9, 1 with 8, 1 with 6). Track A also uses `MuSR` ([arXiv:2310.16049](https://arxiv.org/abs/2310.16049)) and `BBH` ([arXiv:2210.09261](https://arxiv.org/abs/2210.09261)); Section 3.1's retired `MMLU-Pro` is [arXiv:2406.01574](https://arxiv.org/abs/2406.01574).
3. **Windows LF vs. CRLF Split Hashing:** `data/splits/manifest.json` SHA-256 hashes match canonical LF-normalized text (`lf_text_match=True`), whereas Windows `Path.write_text` wrote `\r\n` bytes on disk (`benchmarks.py` updated to `newline="\n"` for future replications; frozen split files untouched).
4. **Protocol Execution Deviations vs. Planned Matrix:**
   - `R09a` (`Ablation-NoSteelman`) explicitly prompted agents to write `'omitted in ablation'` in `steelman_of_opponent` (`prompts.py:110`, 80/80 Round-1 compliance), rendering `R09a`'s blind ITT drop (`AUC=0.369`) a prompt-placeholder artifact rather than an unconfounded behavioral test.
   - `R09b` (`Ablation-NoCrux`) simultaneously disabled `enable_crux=False`, `enable_anti_sycophancy=False`, and `enable_itt_verify=False` (`cli.py:323–332`); `R09d` and all 7 `R10` sweeps also disabled `enable_itt_verify=False`.
   - `R04_gfd_full` ran Track B showcase item `tb_phil_01_ai_conscious` with $K=9$ agents while `R05`, `R06`, `R07`, and `R09a`–`R09d` ran it with $K=5$, confounding raw Track B crux-count averages unless restricted to $K$-matched items.
   - `R11` (`Track B Swap Audit`) did **not** achieve equal length normalization against `Single-Direct`: `_format_candidate` passed 1,600 chars with structured headers for debates vs. 372.7 chars (`synthesis=None`) for `Single-Direct`.
5. **Scoring Rule Clarification (Top-1 Binary vs. Multiclass Brier):** Section 2's formula $\text{BS} = \frac{1}{N}\sum (\hat{p}_j - \mathbb{I}[\hat{y}_j = y_j])^2$ is the **Top-1 binary correctness Brier score** (proper conditional on fixed $\hat{y}_j$, but not jointly proper across multi-class predictions with differing accuracy; [Brier, 1950](https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2); [Gneiting & Raftery, 2007](https://doi.org/10.1198/016214506000001437)). All post-audit tables report **both** the preregistered Top-1 Brier score and Brier (1950)'s proper multiclass Brier score $[0, 2]$.
6. **Ledger Spend Accounting:** Experimental runs `R00`–`R11` spent **\$9.1761** across **7,973** calls; an additional standalone `tgfd ask` CLI run (`custom_ask`, 18 calls, \$0.0219) brought `results/budget_ledger.json` to **\$9.1980 / \$10.0000** (**7,991** total calls).



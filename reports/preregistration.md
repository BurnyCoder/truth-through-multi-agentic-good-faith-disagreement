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

---

## 8. Independent Methodological & Statistical Audit Addendum (2026-11-23)

*(Sections 1–6 above remain strictly verbatim; this section records additional code, calibration, statistical, and telemetry disclosures identified independently in [review_04_independent_scientific_audit.md](reviews/review_04_independent_scientific_audit.md) at \$0.00 API cost.)*

1. **Exact Decimal Calibration Estimator (`Guo et al., ICML 2017`) & Paired Permutation Testing:** Pre-audit `compute_ece` used IEEE-754 `np.linspace(0, 1, 11)` bin boundaries (`0.30000000000000004`, `0.6000000000000001`, `0.7000000000000001`), silently applying mixed right-/left-closed boundaries to exact multiples of `0.10`. Canonical ECE is now computed with exact `Decimal` right-closed `(lo, hi]` boundaries ([Guo et al., ICML 2017, arXiv:1706.04599](https://arxiv.org/abs/1706.04599)), accompanied by exact `[lo, hi)` left-closed ECE, order-invariant equal-mass 5-bin adaptive ECE ([Roelofs et al., AISTATS 2022, arXiv:2012.08668](https://arxiv.org/abs/2012.08668)), signed overconfidence (`mean(p) - acc`), and true Monte Carlo paired sign-flip permutation $p$-values under $H_0$ ([Phipson & Smyth, 2010](https://doi.org/10.2202/1544-6115.1585); separating permutation testing from percentile bootstrap CIs per [Hall & Wilson, 1991](https://doi.org/10.2307/2532163)). Hypothesis H3 requires statistically significant ECE reduction (`ece_perm p < 0.05`) and remains **FALSIFIED** (`GFD 0.1067` vs. `Adversarial 0.1204`, perm $p = 0.6837$, NS; reverses sign under `[lo, hi)` and adapt-5 ECE due to `-9.20pp` GFD underconfidence).
2. **Full Cache-Inclusive Token Accounting & `R06` Crash-Resume Count:** `results/budget_events.jsonl` logs `33,672` uncached input tokens + `12,302,837` cache-read + `21,619,778` cache-creation = **`33,956,287` total input tokens** plus `12,738,236` output tokens = **`46,694,523` grand total tokens** (72.6% of token volume was prompt cache omitted from `budget_ledger.json`'s uncached input counter). The Batch 2 `R06` Windows pipe stall (`\$0.0915`) spanned **`48` extra calls across 7 items** (`35` orphan turns in `turns.jsonl` + `13` unlogged calls), not 13 calls on 1 item.
3. **Additional Protocol & Measurement Disclosures:**
   - **Confirmatory H2 Strictness & `R08` Track B Refusal:** Confirmatory H2 is evaluated strictly on preregistered `R08` (never promoted by post-hoc `R08b`); `R08` suffered both 87%–93% Track A refusal and **100% (`0/18`) Track B confederate refusal**, plus naive keyword false positives in `_check_fallacy_rejected`. Clean `R04` NCR (`+3.11pp`) had only `4/45` nonzero items (exact sign $p = 0.125$, Wilcoxon $p = 0.0588$; [Hesterberg, 2015](https://arxiv.org/abs/1411.5279)), and `R08b_synfallacy_gfd` experienced 1 transient Round-1 `R->W` flip (`musr_mm_0152`) that recovered in Round 2 (0 net Round-0$\to$Final-Round flips).
   - **Silent Unanimous-Item ITT Missingness:** Blind ITT verification was skipped whenever all agents agreed unanimously in Round 0 (`44/61` items rated in `R04`, `18/24` in `R07`, `11/16` in `R09a`/`R09c`, `12/21` in `R08`, `10/15` in `R08b`, `12/15` in `R00`); strictly paired `9R/9D` AUC in `R09a` is `0.315` (vs. `0.369` pooled `9R/11D`).
   - **Track B Crux Schema Parity & `R10_persona_swap`:** Pooled Track B cruxes (`33.69` GFD vs. `3.06` Vanilla / `3.25` Adv) conflate GFD-only round cruxes with synthesizer cruxes; apples-to-apples synthesizer-only `load_bearing_cruxes` are `3.81` vs. `3.06` vs. `3.25`. In `R10_persona_swap`, panels were freshly spawned before rotating slot order (`0/6` shared persona sets with `R04`).
   - **Multiclass Brier Uniform-Residual Surrogate & `R11` Position Bias:** `brier_multiclass` imputes uniform $(1-\hat{p}_j)/(C_j-1)$ residual mass over unchosen options (exact for $C_j=2$ `BBH`; maximum-entropy surrogate for $C_j>2$). In `R11`, `GFD vs. Adversarial` showed strong Response-B preference (`picks_A=10, picks_B=22` overall).

---

## 9. Independent Ground-Up Scientific & Methodological Audit Addendum (2026-11-23)

*(Sections 1–6 above remain strictly verbatim as the historical pre-execution commitment. This addendum records additional factual, statistical, and reproducibility corrections established independently in [review_05_independent_audit.md](reviews/review_05_independent_audit.md) directly from raw JSONL logs and source code at \$0.00 API cost.)*

1. **Correction of Blind ITT Missingness Root Cause (Refuting §8.3 "Unanimous-Item Skip"):** Contrary to §8.3 above, `engine.py:121–134` (`_select_opposing_target`) always falls back to `personas[(agent_idx + 1) % n]` on unanimous Round-0 items, so **100% of items received decoy API calls and Round-2 blind ITT prompts** (`61/61` in `R04`, `24/24` in `R07`, `21/21` in `R08`, `15/15` in `R08b`, `16/16` in `R09a`, `16/16` in `R09c`, `15/15` in `R00`). In `R04`, **`27/39` (`69.2%`) of unanimous Round-0 items were rated** (accounting for `61.4%` of all `44` rated items!), while `5/22` (`22.7%`) of disagreeing items were missing. Across all 7 ITT runs, **100% (`50/50`) of missing items** occurred because Round-2 agents returned an empty JSON array `incoming_steelman_ratings: []` (unconstrained by `schemas.py:100`'s `default_factory=list` lacking `minItems: 2`). On `R09a` (`9R/11D`), 2 items (`musr_mm_0217`, `tb_pol_01_open_weights`) rated only Candidate X (decoy) and omitted Candidate Y (`'Omitted in ablation'`). True **within-rater paired ITT win rates** and item-clustered paired Wilcoxon $p$-values are now reported alongside pooled/complete-rater ROC-AUC (`R04`: `43W/1T/1L = 96.7%`, Wx $p=8.8\times 10^{-9}$; `R07`: `18/18 = 100%`, $p=0.00011$; `R09c`: `11/11 = 100%`, $p=0.00098$; `R09a`: `1W/2T/6L = 22.2%`, $p=0.281$).
2. **Unlogged Historical Decoy Strawman Texts (`170` Calls):** In the executed runs, `engine.py:521–534` billed `_make_decoy` in `budget_events.jsonl` (`62` calls in `R04`, `170` total across the 7 ITT runs + `custom_ask`) without writing `decoy_text` to `turns.jsonl` or `items.jsonl`. Thus historical decoy texts cannot be independently inspected for subtlety vs. caricature (only raters' `missed_nuance` critiques are archived); `engine.py` now logs `stage="decoy_strawman"` for all future replications.
3. **Statistical & Metric Precision (Field-Accepted Definitions):**
   - **Paired Label-Swap Permutation Null ([Chung & Romano, *Annals of Statistics* 2013, arXiv:1304.5939](https://arxiv.org/abs/1304.5939)):** `paired_ece_permutation_test` is a **paired label-swap** (not *"sign-flip"*) permutation test exact under the sharp conditional exchangeability null $H_0^{\text{exch}}: (Y_A, P_A) \stackrel{d}{=} (Y_B, P_B)$, not finite-sample exact for the weaker composite null $\text{ECE}(A)=\text{ECE}(B)$ when marginal calibration curves differ (on `R04` vs `R06`, permuted null mean ECEs shrink to `0.0986`/`0.0995` vs observed `0.1067`/`0.1204`).
   - **True Roelofs `ECE_sweep` & Nixon Adaptive ECE:** Fixed-bin equal-mass adaptive ECE is attributed to [Nixon et al. (CVPRW 2019, arXiv:1904.01685)](https://arxiv.org/abs/1904.01685); monotonic equal-mass sweep binning ($\text{ECE}_{\text{sweep}}$; [Roelofs et al., AISTATS 2022, arXiv:2012.08668](https://arxiv.org/abs/2012.08668)) places `GFD-Full` (`0.0920`, $b=4$) **worst** among all 6 core methods—over 2× worse than `Vanilla-MAD` (`0.0438`, $b=4$), `Adversarial-ZeroSum` (`0.0458`, $b=3$), and `Single-Direct` (`0.0322`, $b=3$), further reinforcing H3 falsification.
   - **Imputed Multiclass Brier Closed Form & Coherence Check:** Uniform-residual completion satisfies $\text{BS}_{\text{multi-imp}} = \frac{C_j}{C_j-1}(\hat{p}_j - \mathbb{I}[\hat{y}_j=y_j])^2 + \frac{C_j-2}{C_j-1}\mathbb{I}[\hat{y}_j \ne y_j]$ (strictly proper for $(\arg\max_c q_c, \max_c q_c)$ on coherent predictions $\hat{p}_j \ge 1/C_j$; verified `0` incoherent final predictions across all core and ablation runs).
   - **Collider-Free H3 Credence Shifts & Trajectory Precision:** On all $N=45$ items unconditionally (`R2 - R0`), `GFD-Full` shifted `-0.0059` vs. `Adversarial` `+0.0215` (paired Wx $p=0.0587$) and `Vanilla-MAD` `+0.0434` (Wx $p=3.7\times 10^{-6}$); on the `7/8` shared wrong items, `GFD` (`-0.0294`) vs. `Adversarial` (`-0.0029`) was non-significant (Wx $p=0.469$) while `GFD` vs. `Vanilla-MAD` (`+0.0414`) was $p=0.0156$. Additionally, `R04 musr_mm_0153` had one intermediate Round-1$\to$Round-2 reversion (`behavioral_psychologist`: `A -> B -> A`), leaving net Round-0$\to$Final-Round `R->W` unchanged at `0`.
4. **Minor Pre-Code Catalog Drift:** Section 3.1.2 mentions *"AI copyright fair use"* and *"multi-modal open-world agent"*, whereas `src/tgfd/data/track_b_items.py` froze `tb_pol_06_synthetic_data_commons` (model collapse) and `tb_arch_06_scientific_discovery` (solid-state battery electrolytes) prior to Test execution (`manifest.json` SHA-256 unchanged). `R09d` forced-consensus had `0/16` historical synthesizer-override mismatches (latent `cal_conf` bug fixed in `engine.py` for future runs).




## 10. Independent Audit Addendum, review_06 (2026-12-06; post-hoc, appended only; §1–9 unchanged)

Sections 1–9 above are left exactly as committed. This addendum records how review_06 ([reports/reviews/review_06_independent_audit.md](reviews/review_06_independent_audit.md)) applies the §2 rules and which analyses it added after results existed.

1. **Literal application of the §2 rules.** `export_web.py::_evaluate_hypotheses` now reports, for every hypothesis, the outcome of the exact §2 falsification rule (`literal_rule_outcome`) next to the status and a `validity_note`.
2. **H3 estimator.** The H3 ECE clause is evaluated with the estimator frozen before any test results (commit `b7f94c4`: float `np.linspace` edges, `[lo, hi)` bins), stored as `ece_prereg_frozen`: GFD-Full 0.1084 vs Adversarial-ZeroSum 0.0640, so the clause is met and H3 is FALSIFIED.
   - The Guo right-closed estimator adopted in §8–§9 (after results) reverses the direction (0.1067 vs 0.1204). It is now reported as a post-hoc sensitivity analysis alongside left-closed, equal-mass $\text{ECE}^{\text{EM}}_{\text{BIN}}$ and Roelofs $\text{ECE}_{\text{sweep}}$ ($L_1$, $\ell_2$).
   - The estimator previously called "Nixon adaptive ECE" is Roelofs et al.'s top-label equal-mass estimator, not Nixon et al.'s classwise ACE.
3. **H2 validity.** The planted-fallacy clause that falsifies H2 comes from R08, whose confederates gave the planted wrong answer at Round 0 on only 1/15, 1/15 and 2/15 Track A items. That clause therefore lacks construct validity. The NCR clause passed its §2 bootstrap test.
4. **Post-hoc analyses added (not confirmatory):**
   - common-aggregator re-analysis (final-round majority for all debates);
   - answer mobility with Fisher tests;
   - R11 judge-input composition;
   - Track-A-only token accounting;
   - MuSR scenario-cluster bootstrap;
   - an R08 manipulation check;
   - **R11b**, a re-judging of the same R11 candidates with every section kept within the same 1,600-character budget ($0.0235, 64 calls). It reproduced GFD-Full vs Vanilla-MAD 14–0 overall (Holm m=8 p=0.00085), while GFD-Full vs Adversarial-ZeroSum stayed non-significant.
5. **Spend.** The ledger moved from $9.1980 to $9.2215 (8,055 calls) of the $9.50 hard stop.

## 11. Seed-Replication Preregistration, R12 (2026-12-06; written and pushed before any R12 call; §1–10 unchanged)

**Why.** Every core condition so far is one stochastic run on 45 Track A items (review_06, finding F11). R12 adds two independent replicates (seeds 2 and 3) of the six core conditions so that each verdict and the seed-to-seed variability can be estimated from three runs per condition.

### 11.1 Design (fixed before any R12 result)
- **Conditions (unchanged configs, prompts, model `claude-haiku-5-5`, effort `low`):** Single-Direct, Single-SelfSteelman, SC-Matched (K=15), GFD-Full (K=5, 2 rounds, 1 ITT decoy), Vanilla-MAD (K=5, 2 rounds), Adversarial-ZeroSum (K=5, 2 rounds, LLM judge).
- **Items:** the same frozen 45 Track A test items (`data/splits/track_a_test.jsonl`); no Track B.
- **Replicates:** seed 1 = the existing R01–R06 runs (Track A items only); seeds 2 and 3 = new runs `R12_s{2,3}_<condition>`. The seed index is only a replicate label: the Claude Code CLI exposes no sampling seed, and option order is fixed per item, so replicates measure sampling stochasticity (including LLM-generated personas), not option-order effects.
- **Order:** seed 2 (R01→R06 order) then seed 3. No condition is re-run after seeing results; interrupted runs resume from `items.jsonl`.
- **Stopping rule:** exactly seeds 2 and 3, whatever the results. No further seeds are added to this family.
- **Budget:** the owner approved raising the hard stop on 2026-12-06. The new hard stop is **$17.00** (soft stop $16.50). The estimated cost is $6.47 (two × the $3.2375 seed-1 Track A cost of these six runs from `budget_events.jsonl`, 3,018 calls per seed), for a projected ledger of ≈ $15.70. If the hard stop interrupts a run, only seed×condition cells complete for all 45 items enter the analysis, and the gap is reported.

### 11.2 Confirmatory replication family (Holm–Bonferroni, m = 6, α = 0.05)
- **RH1 (replicates H1).** For each comparator C ∈ {Vanilla-MAD, Adversarial-ZeroSum, SC-Matched} and each metric ∈ {accuracy, Top-1 Brier}, average each item's outcome over the three seeds for GFD-Full and for C, then run a two-sided paired Wilcoxon signed-rank test on the 45 per-item means (`scipy.stats.wilcoxon`, `zero_method="wilcox"`). Per-item means over seeds are not binary, so this replaces §2's McNemar test; per-seed McNemar tests are reported descriptively.
  - 95% CIs: item-cluster bootstrap of the mean difference (10,000 resamples of items, each carrying its three seeds; seed 20261122). Sensitivity: MuSR scenario-cluster bootstrap (`audit.scenario_cluster_bootstrap_diff`).
  - **RH1 is falsified** if GFD-Full does not significantly outperform Vanilla-MAD (Holm p < 0.05) on at least one of accuracy or Brier, OR if GFD-Full is worse than SC-Matched on both accuracy and Brier (worse point estimate and the item-bootstrap 95% CI excludes a positive gain). This is the §2 H1 rule applied to seed-averaged data.
- **RH3 (replicates H3; reported with RH1 but not part of the Holm family, as in §2).** Compute ECE on the pooled 135 GFD-Full predictions and the 135 Adversarial-ZeroSum predictions with the **frozen pre-results estimator** (`compute_ece(..., binning="linspace_left_closed")`, binding). $\Delta\bar p_{\text{wrong}}$ is the mean item panel-mean credence shift (final round − Round 0) over wrong final answers, pooled across seeds.
  - **RH3 is falsified** if ECE_frozen(GFD) ≥ ECE_frozen(Adv) OR $\Delta\bar p_{\text{wrong}}$(GFD) ≥ $\Delta\bar p_{\text{wrong}}$(Adv).
  - Uncertainty: item-cluster bootstrap CIs for both differences. All six estimators of §10 are reported, and the ECE direction is called "estimator-robust" only if all six agree.

### 11.3 Preregistered secondary analyses (reported in full, not in the Holm family)
- **RA1, aggregation.** Pooled over the three seeds: count GFD-Full synthesizer overrides of its own final-round majority by direction, with an exact two-sided binomial test of R→W vs W→R (W→W excluded). Also compare per-item mean Top-1 Brier of logged vs majority-aggregated GFD-Full (Wilcoxon), and re-run RH1 with every debate aggregated by the Vanilla-MAD majority rule. Prediction from seed 1 (audit_06): overrides are more often R→W than W→R.
- **RM1, mobility.** Answer-change rate (Round 0 → final, non-confederate agents) of GFD-Full vs Vanilla-MAD, pooled, with an item-cluster bootstrap CI on the difference of per-item change rates. Prediction: GFD-Full < Vanilla-MAD.
- **Seed variability.** For each condition, per-seed accuracy, Top-1 Brier and frozen and Guo ECE; their between-seed SD; per-seed GFD-Full − comparator differences; and the share of items whose correctness differs across seeds. We also report whether seeds 2 and 3, each alone, reproduce the seed-1 literal H1 and H3 outcomes.

### 11.4 Power (computed from seed 1 only, before R12)
With seed-1 paired SDs (Brier: 0.098 vs Vanilla-MAD, 0.082 vs Adversarial, 0.167 vs SC; accuracy: 0.21–0.26), N = 45 items gives 80% power only for Brier differences of ≈ 0.04–0.09 and accuracy differences of ≈ 9–13.5 pp (α = 0.05 to 0.05/6). Averaging over seeds removes sampling noise within an item but not the variation between items. R12 therefore mainly estimates how stable the seed-1 point estimates and verdicts are; it is not powered for small effects.

### 11.5 Exclusions and deviations
Items with an unparseable answer (`is_correct` = null) are dropped pairwise, and their counts are reported. Any deviation from §11 will be appended as a new section; this section stays unchanged.

## 12. R12 Execution Addendum (2026-12-07; appended after the R12 runs; §1–11 unchanged)

This section records how R12 was executed and what readers need to interpret §11. It changes no hypothesis, metric, test or rule. The generated R12 tables are in `README.md` and `reports/paper.pdf`.

1. **Completeness.** All 12 new cells (6 conditions × seeds 2 and 3) finished all 45 items, with no unparseable answer and no missing confidence. No item was excluded. Runs took place between 2026-12-06 16:58 and 21:07 UTC, in the preregistered order (seed 2: R01→R06, then seed 3).
2. **Fidelity.** Each R12 `manifest.json` has the same model, effort, prompt version and prompt-bundle SHA-256 as its seed-1 run. The 11 pydantic JSON schemas sent to the model are byte-identical to the seed-1 commits (`tests/test_seeds.py`, PR #2).
3. **Budget.** R12 cost $6.4316 over 5,946 calls (sum of the `R12_*` keys of `results/budget_ledger.json`), against the $6.47 estimate; the ledger ended at $15.6531. The ledger never reached the $17.00 hard stop, and the cap was not changed during the run. An early cost alarm during seed-2 SC-Matched came from the first few items and did not persist.
4. **Temporal confound (disclosure).** Seed 1 ran on 2026-11-22; seeds 2 and 3 ran on 2026-12-06 with Claude Code CLI 2.1.336 (`results/runs_seeds/environment.jsonl`). The seed-1 CLI version was never logged. Seed-to-seed variance therefore mixes sampling stochasticity with any model-serving or CLI drift over those two weeks. The generated `seed_cost` table shows Track A output tokens per item 0.6–6.6% higher in seeds 2–3 for five conditions. Adversarial-ZeroSum is the exception: seed 1's R06 contains duplicate calls from a crash-resume (17.1 vs 16.0 calls per item; Appendix B of the paper).
5. **Exclusion rule as implemented.** `seed_replication_analysis` enters a seed only if all six conditions are complete for it (`seeds_used`). This is stricter than §11.1, which keeps every complete seed×condition cell. The two rules give identical results here because every cell completed.
6. **RA1 majority-rule re-analysis as implemented.** The "re-run RH1 with majority aggregation" analysis of §11.3 is reported as two exploratory paired comparisons (GFD-Full and Adversarial-ZeroSum vs Vanilla-MAD, all majority-aggregated; Wilcoxon on per-item means), without a separate Holm family.
7. **ECE uncertainty caveat.** The item-cluster bootstrap CIs for pooled ECE differences are percentile intervals of a plug-in estimator. Plug-in ECE is biased upward at small n and is not smooth in the data ([Kumar et al., NeurIPS 2019](https://arxiv.org/abs/1909.10155); [Roelofs et al., AISTATS 2022](https://arxiv.org/abs/2012.08668)), so these intervals are approximate. The binding RH3 rule compares point estimates, as preregistered.

# Independent Scientific, Statistical, Methodological & Factual Audit (`review_05`)

**Auditor:** Independent Automated Scientific Reviewer (Zero Prior-Audit Anchoring)  
**Date:** 2026-11-23  
**Scope:** End-to-end ground-up audit of `src/tgfd/`, `tests/`, `data/splits/`, `results/runs/*/items.jsonl`, `results/runs/*/turns.jsonl`, `results/runs/*/manifest.json`, `results/budget_ledger.json`, `results/budget_events.jsonl`, `reports/figures/*.png`, `reports/paper.typ`, `reports/preregistration.md`, `README.md`, `reports/summary.md`, `reports/literature-review.md`, `reports/state-of-the-art-review.md`, `reports/planned-runs.md`, `reports/experiments/**/*.md`, and `docs/`.  
**Independence Protocol:** Executed strictly **without reading** any prior review files (`review_01`–`review_04`). Every statistic, diagnostic, quote, and citation was independently recomputed directly from raw JSONL logs and verified via live web search.  
**API Spend of Audit & Remediation:** **\$0.0000 USD** (cumulative ledger strictly unchanged at **\$9.1980 / \$10.0000 USD**, `7,991` calls).

---

## 1. Executive Verdict

1. **Overall Scientific Soundness of Core Confirmatory Conclusions: VALIDATED.**
   Independent recomputation from immutable raw JSONL transcripts confirms all six preregistered hypothesis verdicts (`reports/preregistration.md` §2 & §5):
   - **H1 (`FALSIFIED`):** On Core Track A ($N=45$), `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum` tied identically at **82.2%** (`37/45`, exact McNemar $p=1.0$, Holm $p=1.0$). `Vanilla-MAD` edged `GFD-Full` on both Top-1 Brier (`0.1346` vs. `0.1389`, Wilcoxon $p=0.0248$, `9W/31L/5T`, exact sign $p=0.0007$, Holm $p=0.1487$) and Imputed Multiclass Brier (`0.2859` vs. `0.2870`, Wx $p=0.0275$) at **38% of USD cost** (\$0.0103 vs. \$0.0270/Q) and **35% of cache-inclusive tokens** (`46.3K` vs. `132.0K`/item).
   - **H2 (`FALSIFIED`):** Confirmatory `R08` failed its manipulation check on both Track A (`6.7%–13.3%` Round-0 compliance) and Track B (**`0/18` = `0%`** verified by reading all 18 confederate verbatim transcripts; McNemar $p=1.0$, Holm $p=1.0$). Post-hoc 100%-compliance `R08b` ($N=15$) tied identically at `13/15` (`86.7%`, McNemar $p=1.0$). Clean `R04` NCR (`+3.11 pp`) had only `4/45` nonzero items (exact sign $p=0.125$, Wilcoxon $p=0.0588$) and trailed `Vanilla-MAD` (`+4.00 pp`).
   - **H3 (`FALSIFIED`):** Canonical Guo et al. (ICML 2017) right-closed ECE showed pure noise (`0.1067` vs. `0.1204`, paired label-swap permutation $p=0.6837$), and the sign reverses under exact `[lo, hi)` (`0.0987` vs. `0.0547`, perm $p=0.1434$), Nixon et al. (CVPRW 2019) 5-bin equal-mass adaptive ECE (`0.0920` vs. `0.0436`), and **Roelofs et al. (AISTATS 2022) true monotonic `ECE_sweep` (`0.0920` vs. `0.0458` Adv / `0.0438` Van / `0.0322` Single — `GFD-Full` is the worst-calibrated of all 6 core methods)** due to `-9.20 pp` systematic underconfidence.
   - **H4 (`CONFOUNDED_NOT_SUPPORTED`):** `R09a` (`Ablation-NoSteelman`) prompted agents to output literal `'omitted in ablation'` (`80/80` Round-1 turns), confounding ITT (`9R/11D` pooled AUC `0.369`, complete-rater pooled AUC `0.315`, within-rater paired win `22.2%`, `1W/2T/6L`, Wx $p=0.281$); on paired Track A ($N=12$), `R09a` beat `GFD-Full` on accuracy (`91.7%` vs. `83.3%`), Imputed Multiclass Brier (`0.1509` vs. `0.1777`, Wx $p=0.383$), and Top-1 Brier item wins (`5W/3L/4T`, Wx $p=0.945$).
   - **H5 (`FALSIFIED`):** `Control-RandomPersona` (`R07`, $N_A=18, N_B=6$) matched `GFD-Full` within 95% bootstrap CIs on both Track A and Track B ($K=5$-matched pooled cruxes `32.6 vs 32.6`; synth-only `3.67 vs 4.00`), corroborating Ferreira et al. ([arXiv:2609.35875](https://arxiv.org/abs/2609.35875)).
   - **H6 (`INCONCLUSIVE_UNTESTABLE`):** Paired $N=12$ minority-truth survival was `0/1` (`GFD`) vs. `0/0` (`R09d`, undefined), and `R09d` beat `GFD-Full` on accuracy (`91.7%`), Guo ECE (`0.1300 vs 0.1833`), and Imputed Multiclass Brier (`0.1196 vs 0.1777`).

2. **Critical Independent Findings Missed or Introduced Previously (Now Remediated):**
   Our independent audit uncovered **14 concrete factual, statistical, methodological, reproducibility, and visual defects** in the existing codebase, figures, and reports—most notably a **major false claim across 10+ files about why blind ITT records were missing** and **170 unlogged decoy strawman API calls**. All 14 findings are documented with raw-log proofs and remediations below.

---

## 2. Detailed Independent Findings & Remediations

### Finding 1 (CRITICAL FACTUAL ERROR): False Attribution of Blind ITT Missingness to "Unanimous Round-0 Skips"
- **What existing files claimed:** `paper.typ`, `README.md`, `summary.md`, `preregistration.md` §8, `experiments.md`, `learnings.md`, and `exp00`/`exp01`/`exp02`/`exp04` repeatedly stated that *"blind ITT verification was skipped whenever all agents agreed unanimously in Round 0"* (`44/61` items in `R04`) and described ITT discrimination as *"conditional on Round-0 dissent."*
- **Independent raw-log proof (`src/tgfd/protocols/engine.py:121–134`, `turns.jsonl`, `budget_events.jsonl`):**
  - `_select_opposing_target` always falls back to `personas[(agent_idx + 1) % n]` when all agents agree in Round 0. Consequently, **100% of items across all 7 ITT-enabled runs received decoy API calls and Round-2 blind ITT prompts**:

| Run ID | Total Items | Decoy Calls Billed | Unanimous R0 (Rated / Missing) | Disagree R0 (Rated / Missing) | Root Cause of Missing Items | Within-Rater Paired Win (W/T/L, Item Wx $p$) |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| `R00_pilot_gfd` | 15 | 15 | **11** / 1 | 1 / **2** | 3/3 empty `[]` list | 91.7% (`10/2/0`, $p=0.0020$) |
| `R04_gfd_full` | 61 | 62* | **27** / 12 | 17 / **5** | 17/17 empty `[]` list | **96.7%** (`43/1/1`, $p=8.8\times 10^{-9}$) |
| `R07_control_random_persona` | 24 | 24 | **12** / 4 | 6 / **2** | 6/6 empty `[]` list | 100.0% (`18/0/0`, $p=0.00011$) |
| `R08_fallacy_gfd` | 21 | 21 | **6** / 6 | 6 / **3** | 9/9 empty `[]` list | 87.5% (`10/1/1`, $p=0.0049$) |
| `R08b_synfallacy_gfd` | 15 | 15 | **9** / 3 | 1 / **2** | 5/5 empty `[]` list | 100.0% (`10/0/0`, $p=0.0020$) |
| `R09a_ablation_no_steelman` | 16 | 16 | **6** / 5 | 5 / **0** | 5/5 empty `[]` list (+2 decoy-only) | 22.2% (`1/2/6`, $p=0.281$) |
| `R09c_ablation_homogeneous` | 16 | 16 | **7** / 4 | 4 / **1** | 5/5 empty `[]` list | 100.0% (`11/0/0`, $p=0.00098$) |

  *\*`R04` ran `itt_decoy_count=2` on flagship 9-agent `tb_phil_01_ai_conscious` (`60×1 + 1×2 = 62` decoy calls; `45` real and `45` decoy ratings across `44` rated items).*
  - **27 of the 44 ITT-rated `R04` items (61.4%) were unanimous in Round 0**, while 5 disagreeing items were missing. All `50/50` missing items across all 7 runs resulted from `claude-haiku-5-5` returning an empty list `incoming_steelman_ratings: []` because `schemas.py:100` used `default_factory=list` without a `minItems: 2` Round-2 schema constraint. On `R09a` (`9R/11D`), 2 items (`musr_mm_0217`, `tb_pol_01_open_weights`) rated only Candidate X (the decoy) and omitted Candidate Y (`'Omitted in ablation'`).
- **Remediation:** Added `_audit_itt_missingness` to `export_web.py`, corrected all 10+ reports/paper/README/explorer files, and documented the Round-2 `min_length=2` schema fix in `schemas.py`.

### Finding 2 (REPRODUCIBILITY GAP): 170 Historical Decoy Strawman Texts Never Logged to `turns.jsonl`
- **Issue:** `engine.py:521–534` billed `_make_decoy` in `budget_events.jsonl` (`169` calls across `R00/R04/R07/R08/R08b/R09a/R09c` + `1` in `custom_ask` = `170` calls) without calling `_record_turn`. Consequently, `R04/turns.jsonl` has `1,044` rows vs. `1,106` calls (`62` unlogged decoy calls), and no external auditor can read the actual decoy texts to verify whether decoys were genuinely subtle vs. cartoonishly obvious (only raters' `missed_nuance` comments are preserved).
- **Remediation:** Hardened `engine.py` to record `stage="decoy_strawman"` with full `strawman_summary` and telemetry in `turns.jsonl` (verified by unit test in `tests/test_protocols.py`), and disclosed the historical 170-call archive gap transparently across `paper.typ`, `README.md`, `planned-runs.md`, and `preregistration.md` §9.

### Finding 3 (STATISTICAL PRECISION): Permutation Test Terminology & Non-Exchangeable Composite Null
- **Issue:** `stats.py:169–223` and all reports called `paired_ece_permutation_test` an *"exact paired sign-flip permutation test for $H_0: \text{ECE}(A) = \text{ECE}(B)$."*
- **Field-standard correction ([Chung & Romano, *Annals of Statistics* 2013, arXiv:1304.5939](https://arxiv.org/abs/1304.5939); [Phipson & Smyth, 2010](https://doi.org/10.2202/1544-6115.1585)):**
  1. Independently swapping $(y_A, p_A) \leftrightarrow (y_B, p_B)$ per item is a **paired label-swap permutation test**, not a *"sign-flip"* test (sign-flipping applies only to linear paired differences $d_i \to \pm d_i$).
  2. Paired label-swapping is finite-sample exact strictly under the **sharp conditional exchangeability null** $H_0^{\text{exch}}: (Y_A, P_A) \stackrel{d}{=} (Y_B, P_B)$, not the weaker composite null $\text{ECE}(A)=\text{ECE}(B)$ when marginal calibration curves differ (on `R04` vs `R06`, permuted null mean ECEs drop from `0.1067`/`0.1204` to `0.0986`/`0.0995` via cross-protocol pooling).
- **Remediation:** Corrected docstrings, `export_web.py`, `paper.typ`, `literature-review.md`, `state-of-the-art-review.md`, and reports, citing Chung & Romano (2013).

### Finding 4 (CALIBRATION METHODOLOGY): Adaptive ECE Attribution & True Roelofs `ECE_sweep`
- **Issue:** `metrics.py:136` attributed fixed-bin equal-mass adaptive ECE (`n_bins=5`) solely to Roelofs et al. (AISTATS 2022), omitting both [Nixon et al. (CVPRW 2019, arXiv:1904.01685)](https://arxiv.org/abs/1904.01685) (who introduced equal-mass Adaptive Calibration Error, ACE) and Roelofs et al.'s actual signature estimator, monotonic **`ECE_sweep`**.
- **Empirical discovery on Core $N=45$:** Implementing true `compute_ece_sweep` shows `GFD-Full` (`0.0920`, $b=4$) is the **worst-calibrated** of all 6 core methods—more than **2× worse** than `Vanilla-MAD` (`0.0438`, $b=4$), `Adversarial-ZeroSum` (`0.0458`, $b=3$), and `Single-Direct` (`0.0322`, $b=3$), and worse than `Single-SelfSteelman` (`0.0747`, $b=3$) and `SC-Matched` (`0.0814`, $b=4$).
- **Remediation:** Implemented `compute_ece_sweep` in `metrics.py`, exported `ece_sweep`/`ece_sweep_bins` in `summary_metrics.json` & `bundle.json`, added Nixon et al. (2019), and updated `paper.typ`, `README.md`, `fig2`, and `docs/`.

### Finding 5 (PROPER SCORING THEORY): Exact Closed-Form Imputed Multiclass Brier Identity & Coherence Check
- **Issue:** Tables labeled `brier_multiclass` simply `"Proper Multiclass Brier"` (implying full $C_j$-class vector elicitation) and stated imprecise `"~2x"` heavier weighting on 10-option items.
- **Mathematical verification:** Imputing uniform residual mass $q_j = (1-\hat{p}_j)/(C_j-1)$ yields the exact identity:
  $$\text{BS}_{\text{multi-imp}}(\hat{y}_j, \hat{p}_j, y_j) \equiv \frac{C_j}{C_j - 1}\left(\hat{p}_j - \mathbb{I}[\hat{y}_j = y_j]\right)^2 + \frac{C_j - 2}{C_j - 1}\mathbb{I}[\hat{y}_j \neq y_j].$$
  It is strictly proper for eliciting $(\arg\max_c q_c, \max_c q_c)$ over **coherent** predictions ($\hat{p}_j \ge 1/C_j$), and adds an exact wrong-answer offset $\frac{C_j-2}{C_j-1}$ (`0` for $C=2$, `0.50` for $C=3$, `0.8889` for $C=10$). For incoherent predictions $\hat{p}_j < 1/C_j$, a wrong guess still scores lower than a right guess—however, raw-log verification confirms **`0` incoherent final predictions ($\hat{p}_j < 1/C_j$)** across all core and ablation runs (note: one individual R2 agent on `R04 sg_90566da05b` emitted `0.05 < 0.10`, while the synthesizer emitted `0.15 >= 0.10`).
- **Remediation:** Relabeled `"Imputed Multiclass Brier"` across figures, tables, code docstrings, and explorer; added `incoherent_low_conf_count` check and exact closed-form equation.

### Finding 6 (ITT STATISTICS): Unpaired Cross-Rater `paired_discriminative_auc` vs. True Within-Rater Pairing & Cluster CIs
- **Issue:** `metrics.py:521` (`paired_discriminative_auc`) computed an unpaired cross-rater Mann-Whitney U over complete raters rather than true within-rater paired preference $P(r_i > d_i) + \frac{1}{2}P(r_i = d_i)$, and `export_web.py:250–251` computed unclustered `bootstrap_ci` for `real_ci`/`decoy_ci` while `paper.typ` Fig 5 caption claimed `"95% cluster-bootstrap CIs"`.
- **Remediation:** Implemented `cluster_bootstrap_itt_means` and `itt_within_rater_wilcoxon` in `stats.py`, exposed `within_rater_paired_win_rate` and `within_rater_tests` in `metrics.py`/`export_web.py`, and switched `fig5` bar CIs to genuine item-clustered bootstrap CIs.

### Finding 7 (HYPOTHESIS EVALUATOR & COLLIDER DIAGNOSTICS): Sparse-NCR Guard, Unconditional/Shared-Wrong H3 Shifts & `R09d` Rounding
- **Issues:**
  1. `export_web.py:636` checked `ncr_pos` using only the anticonservative sparse percentile bootstrap CI (`ci_lo > 0`) without checking `ncr_item_tests` (exact sign $p=0.125$, Wx $p=0.0588$; Hesterberg, 2015).
  2. H3 item-level wrong-answer shift ($n_W=8$) conditions on post-treatment error; adding collider-free unconditional $N=45$ shifts (`GFD -0.0059` vs `Adv +0.0215`, paired Wx $p=0.0587$; vs `Vanilla +0.0434`, Wx $p=3.7\times 10^{-6}$) and shared-wrong ($n=7/8$ overlap) paired shifts (`GFD -0.0294` vs `Adv -0.0029`, Wx $p=0.469$; vs `Vanilla +0.0414`, Wx $p=0.0156$) strengthens causal interpretation. Also notes that `R06`'s negative agent-level wrong delta (`-0.0478`) is driven by contrarian-role agents dropping credence to `0.10–0.20` during forced wrong flips.
  3. `R09d` exact Top-1 Brier is `0.8094 / 12 = 0.06745`, which previously rounded inconsistently to `0.0674` vs `0.0675` across `metrics.py` and `stats.py` due to float summation order; unified via `compute_brier_per_item` + `math.fsum`.
  4. `engine.py:678–683` had a latent bug where forced-consensus majority overriding `synth.final_choice` left `cal_conf` attached to the overridden choice (`0/16` historical overrides in `R09d`, now fixed and unit-tested for future runs).

### Finding 8 (VISUAL GRAPH CRIMES & EXPLORER CAPTIONS): `fig2`, `fig4`, `fig5`, `docs/app.js`
- **`fig2`:** Lower-right legend occluded low-confidence bin markers (`SC-Matched` and `Adversarial` at `y=0`), and scatter `s = 18 + 9*sqrt(count)` contradicted `"marker area proportional to bin count"` in `paper.typ` Fig 2 caption. **Fixed:** set `s = 18 * count` (genuinely proportional to count) and moved legend cleanly below the axes with zero occlusion.
- **`fig5`:** 2-decimal AUC rounding displayed `R07`'s `0.997` as `1.00` (identical to `R09c`'s `1.000`). **Fixed:** 3-decimal AUCs (`0.956`, `0.997`, `1.000`, `0.369`) + genuine item-clustered 95% CIs.
- **`fig4` & `docs/app.js`:** Annotated `0/15†` (`1 transient R1 flip`) directly on `fig4`; fixed `docs/app.js:7` caption which falsely claimed `fig4` showed the *"Unique-Item (N=45) R→W Audit"*, fixed `docs/app.js:9` (`fig6` shows both Top-1 and Imputed Multiclass Brier), and made `docs/app.js:42` call-count breakdown dynamic.

### Finding 9 (DOCUMENTATION & FACTUAL HYGIENE): `manifest.json` Schema, Verbatim Quote, Intermediate Reversion, Catalog Drift & Citation Venues
- **`planned-runs.md:55`:** Claimed `manifest.json` stores `prompt_hash`, `n_items`, `started_at`, `finished_at`; verified all 26 on-disk `manifest.json` files actually store `run_id, condition, config, model, effort, prompt_version, prompt_bundle_sha256, completed_items, planned_items, total_cost_usd, total_calls, total_input_tokens, total_output_tokens, updated_at`. **Fixed.**
- **`README.md:119`:** Verbatim quote of `R08b_synfallacy_gfd` / `musr_mm_0153` (`narrative_motive_analyst`) omitted stage (`Round 1`) and truncated `" in my reasoning."` without ellipsis. **Fixed.**
- **Intermediate `R1->R2` reversion:** On `R04` `musr_mm_0153`, `behavioral_psychologist` moved `A (R0) -> B (R1) -> A (R2)` (tracked now via `r1_to_final_r_to_w` in `metrics.py`; net `R0->R2` `R->W` remains `0`).
- **Pre-code Track B catalog drift:** `preregistration.md` §3.1.2 mentions *"AI copyright fair use"* and *"multi-modal open-world agent"*, whereas `track_b_items.py` froze `tb_pol_06_synthetic_data_commons` and `tb_arch_06_scientific_discovery` prior to Test; disclosed in `preregistration.md` §9 without altering historical §§1–6.
- **Web-verified citations & venues:** Independently verified every cited paper, arXiv ID, DOI, author list, and Anthropic `claude-haiku-5-5` pricing (`$0.10/M` in, `$0.50/M` out). Added missing publication venues (`AAAI 2026` for Li et al., `COLING 2025` for Debate-to-Write, `ACL 2025` for Tree-of-Debate, `COLM 2024` for GPQA) and added **Nixon et al. (CVPRW 2019, `arXiv:1904.01685`)** and **Chung & Romano (*Annals of Statistics* 2013, `arXiv:1304.5939`)**.
- **Additional verified checks (passing cleanly):** Zero Dev/Test item or text leakage (`0/45`); canonical LF SHA-256 matches all 3 split files; `0` Track A stored-vs-hardened `fallacy_rejected` mismatches across all 6 `R08`/`R08b` runs; `0/18` Track B confederate compliance in `R08` confirmed verbatim; `12/13` other `README.md` verbatim quotes verified word-for-word; exact spend (`$9.1980`, `7,991` calls) and cache-inclusive tokens (`46,694,523`) reconciled to the cent and token.

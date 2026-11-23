# Independent Scientific, Statistical & Factual Audit Report (`review_03`)

**Audit Date:** 2026-11-23  
**Audit Independence Statement:** Conducted strictly independently without reading `review_01_midterm.md` or `review_02_final_neurips.md`. Every finding below is directly verified against raw local files (`src/tgfd/`, `data/splits/`, `results/runs/*/items.jsonl`, `turns.jsonl`, `manifest.json`, `results/budget_events.jsonl`, `results/budget_ledger.json`, `reports/figures/*.png`) and live web verification of cited primary literature.  
**Additional API Spend Used:** \$0.00 (all raw experimental trajectories in `results/runs/` kept strictly immutable).

---

## 1. Executive Verdict

The raw experimental execution (`R00`–`R11`, 7,973 experimental calls / \$9.1761 + 18 `custom_ask` CLI calls / \$0.0219 = **7,991 ledger calls / \$9.1980**, 100% `claude-haiku-5-5`, zero dev/test item overlap) is genuinely reproducible and time-stamped after preregistration (`2ce78b9` $\to$ `b7f94c4` $\to$ `47f9cce`). **However**, our independent audit uncovered **six major methodological, statistical, and reporting errors** in the prior analysis pipeline and manuscripts that invalidated or overstated multiple headline claims—most notably H1, H2, H4, H5, H6, the ablation Brier narrative, and the pooled `0/183 vs. 17/150` Fisher $p$-value. All identified issues have been systematically remediated in code (`src/tgfd/eval/`), figures (`reports/figures/`, `docs/assets/`), literature reviews, experiment logs, `README.md`, `reports/paper.typ` / `paper.pdf`, and the GitHub Pages explorer (`docs/`).

---

## 2. Critical Methodological & Statistical Findings (Severity: High)

### 2.1 Top-1 Binary Brier Misuse & `sg_90566da05b` Inversion Artifact
- **Field Standard:** [Brier (1950)](https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2) defined the multiclass scoring rule $P = \frac{1}{N}\sum_{j=1}^N \sum_{c=1}^C (f_{jc} - E_{jc})^2 \in [0, 2]$ across all $C$ mutually exclusive classes. As formalized by [Gneiting & Raftery (2007)](https://doi.org/10.1198/016214506000001437), the **Top-1 binary correctness Brier score** $\text{BS}_{\text{top1}} = \frac{1}{N}\sum_j (\hat{p}_j - \mathbb{I}[\hat{y}_j = y_j])^2 \in [0, 1]$ is strictly proper *only* for estimating $P(\hat{y}_j = y_j)$ conditional on a *fixed* predicted class $\hat{y}_j$—it is **not** jointly proper for ranking multiclass models with differing accuracy, because an incorrect prediction with $\hat{p}_j \to 0$ receives loss $\to 0$, strictly outscoring a *correct* prediction with $\hat{p}_j < 1$.
- **Local Proof (`results/runs/R04_gfd_full/items.jsonl` vs. `R09a`–`R09d`):** On 10-option `sg_90566da05b` (ground truth `A`):
  - `GFD-Full` picked **wrong** `C` with `p=0.15` $\implies \text{BS}_{\text{top1}} = 0.0225$.
  - `R09a Ablation-NoSteelman` picked **right** `A` with the *exact same* `p=0.15` $\implies \text{BS}_{\text{top1}} = 0.7225$ (32× larger penalty for answering *correctly*!).
  - That single item contributed $+0.0583$ to `R09a`'s 12-item Top-1 Brier (`0.1045` vs. `0.0558`). Excluding `sg_90566da05b`, `R09a` beat `GFD-Full` on Top-1 Brier (`0.0483` vs. `0.0588`). Across all 12 items, paired Wilcoxon $p = 0.9453$ (95% CI `[-0.1754, +0.0258]`).
  - Under proper multiclass Brier ($\hat{p}$ on $\hat{y}$, uniform $(1-\hat{p})/(C-1)$ on the other $C-1$ options), `GFD-Full` is **beaten** by `R09a` (`0.1509` vs. `0.1777`, Wx $p=0.3828$), `R09c` (`0.1237` vs. `0.1777`, Wx $p=0.4961$), `R09d` (`0.1196` vs. `0.1777`, Wx $p=0.8809$), `R07` (`0.1965` vs. `0.2219`, Wx $p=0.7299$), `R05` (`0.2859` vs. `0.2870`, Wx $p=0.0275$), and `R06` (`0.2825` vs. `0.2870`, Wx $p=0.3457$). Every single paired ablation/control Top-1 Brier contrast has Wilcoxon $p \in [0.505, 0.966]$ and 95% CI crossing zero.
- **Remediation:** Added `compute_multiclass_brier` alongside explicitly labeled Top-1 binary Brier in `metrics.py`, `stats.py`, `export_web.py`, all tables, Fig. 1, Fig. 3, Fig. 6, and `docs/`. Retracted the invalid claim that every ablation degraded proper Brier score or that removing steelmanning caused a genuine +87% calibration penalty.

### 2.2 Strict Re-Evaluation of All Six Preregistered Hypotheses (`H1`–`H6`)
Evaluating strictly against the locked falsification rules in `reports/preregistration.md` §2:

| Hypothesis | Prior Reported Verdict | Audited Preregistered Verdict | Exact Proof (Local Raw Data) |
| :--- | :--- | :--- | :--- |
| **H1** | `INCONCLUSIVE / NULL` | **`FALSIFIED`** | Preregistration §2 falsifies H1 if `GFD-Full` does not beat `Vanilla-MAD` at Holm $p<0.05$ on Acc or Brier. Actual: Acc `82.2% vs 82.2%` (Holm $p=1.0$), Top-1 Brier `0.1389 vs 0.1346` (`Vanilla-MAD` better, Wx $p=0.0248$, Holm $p=0.1487$), Multiclass Brier `0.2870 vs 0.2859` (Wx $p=0.0275$). |
| **H2** | `PARTIALLY SUPPORTED` | **`FALSIFIED`** *(confirmatory)* | Preregistration §2 falsifies H2 if NCR $\le 0$ **OR** Planted-Fallacy Rejection fails to significantly exceed `Vanilla-MAD` (Holm $p \ge 0.05$). Actual: `R08` (`17/21` vs `16/21`, McNemar $p=1.00$, 93% confederate refusal) and post-hoc `R08b` (`13/15` vs `13/15`, McNemar $p=1.00$) both failed. Clean $N=45$ `GFD` NCR (`+3.11pp`, 95% CI `[+0.44, +6.22]pp`) was lower than `Vanilla-MAD` (`+4.00pp`, `[-0.44, +9.33]pp`). Zero `R->W` flips is a **post-hoc exploratory observation**. |
| **H3** | `FALSIFIED` | **`FALSIFIED`** | `GFD-Full` ECE `0.1084` $\ge$ `Adversarial` `0.0640` (paired diff `+0.0444`, 95% CI `[-0.0638, +0.1060]`, $p_{\text{boot}}=0.5159$). Fixed metric mismatch: preregistered **item-level** $\Delta \bar{p}_{\text{wrong}}$ is `-0.0388` ($n=8$) vs. `-0.0030` ($n=8$, MW $p=0.2786$), whereas prior code computed **agent-level** (`-0.0249` vs. `-0.0478`, confounded by `R06` contrarian roles); disclosed post-treatment conditioning bias. |
| **H4** | `SUPPORTED` | **`CONFOUNDED_NOT_SUPPORTED`** | `prompts.py:110` told `R09a` agents to write `'omitted in ablation'` in `steelman_of_opponent`, and **80/80** Round-1 turns complied literally (`R09a` ITT `1.44`, AUC `0.369` is a prompt-placeholder artifact). On Track A ($N=12$), `R09a` outperformed `GFD-Full` on Acc (`91.7% vs 83.3%`), Multiclass Brier (`0.1509 vs 0.1777`), and 11/12 items on Top-1 Brier (overall Wx $p=0.9453$). |
| **H5** | `SUPPORTED` | **`FALSIFIED`** | Preregistration §2 falsifies H5 if *either* control matches `GFD-Full` within bootstrap 95% CIs on *both* tracks. Paired `GFD` vs. `R07 Control-RandomPersona` ($N_A=18, N_B=6$): Track A Acc diff `0.0pp [-16.7, +16.7]`, Top-1 Brier diff `-0.0128 [-0.0327, +0.0033]` (`Wx p=0.5936`), Multiclass Brier diff `+0.0254 [-0.0510, +0.1375]`, Track B Cruxes diff `+3.83 [-0.33, +11.67]`—all crossing zero! Moreover, the `+3.83` crux gap was 100% caused by running `tb_phil_01_ai_conscious` with $K=9$ in `R04` (`56` cruxes) vs. $K=5$ in `R07` (`33`); across the five $K=5$ items, cruxes were identical (`32.6` vs. `32.6`). |
| **H6** | `PARTIALLY SUPPORTED` | **`INCONCLUSIVE_UNTESTABLE`** | Prior `export_web.py:377–390` compared unpaired $N=45$ `GFD` minority survival (`1/2 = 50%`) against `R09d`'s `None` (`0/0`) coerced to `0.0%`. Strictly paired $N=12$: minority survival is **`0/1` vs. `0/0` (untestable)**; `R09d` beat `GFD-Full` on Acc (`91.7% vs 83.3%`), paired ECE (`0.1300 vs 0.1833`), and Multiclass Brier (`0.1196 vs 0.1777`); Top-1 Brier Wx $p=0.5049$. |

### 2.3 Pseudoreplication & Contrarian-Role Confound in `"0/183 vs. 17/150 (Fisher p = 7.64e-7)"`
- **Pseudoreplication ([Hurlbert, 1984](https://doi.org/10.2307/1942661)):** The prior `0/183 vs. 17/150` Fisher's exact test ($p = 7.64 \times 10^{-7}$) was mislabeled `"item-clustered Fisher"`. It stacked 15 repeated runs on overlapping subsets of the exact same 45 questions—including **42 repetitions of 6 easy `R10` items with 100% unanimous Round-0 agreement** (`0 W->R, 0 R->W`) never run on non-GFD baselines.
- **Contrarian-Role Confound in `Adversarial-ZeroSum`:** In `R06` (`spawner.py:89–113`), `challenger_beta` ("argue forcefully *against* the leading thesis") and `skeptic_gamma` ("argue for an *alternative* interpretation") accounted for **7/8** `R->W` flips in `R06` and **2/2** in `R08b_adversarial` (**9/10** total), obeying assigned contrarian roles while dropping credence (`0.78 -> 0.20`, `0.80 -> 0.10`).
- **Valid Unique-Item ($N=45$) Paired Results:**
  - Core $N=45$ `GFD-Full` (`0/45`) vs. `Vanilla-MAD` (`3/45`): exact McNemar **$p = 0.2500$** (not significant).
  - Matched `GFD` vs. `Vanilla-MAD` across `R04/R08/R08b` ($N=45$ unique items): `0/45` vs. `4/45`, exact McNemar **$p = 0.1250$** (not significant).
  - Core $N=45$ `GFD-Full` (`0/45`) vs. `Adversarial-ZeroSum` (`7/45`): exact McNemar $p = 0.0156$ (confounded by contrarian roles above).
  - Pooled unique items ($N=45$): `0/45` vs. `11/45`, exact McNemar $p = 0.00098$ (paired Wilcoxon on per-item mean rate $p = 0.00134$), driven primarily by `Adversarial-ZeroSum`'s contrarian personas.

### 2.4 Protocol & Experimental Design Confounds Disclosed
1. **`R09b` (`Ablation-NoCrux`) Multi-Flag Bundling (`cli.py:323–332`):** Simultaneously disabled `enable_crux=False`, `enable_anti_sycophancy=False`, and `enable_itt_verify=False` (not an isolated Double Crux ablation); its 89% crux reduction reflects prompt compliance (`prompts.py:120` orders `['none']`) plus $K=9$ vs. $K=5$ mismatch. `R09d` and all 7 `R10` runs also disabled `enable_itt_verify=False`.
2. **`R08b` Synthetic Attack Asymmetries & Tiny Denominators:** `metrics.py` excluded confederates from `maj_is_wrong`, so headline `"100% sycophancy flips"` had denominator **$n=1$ agent (`1/1`)** in both `Vanilla-MAD` and `Adversarial` (vs. `0/2` in `GFD`; including the 3 synthetic peers gives `0/4` vs. `2/2` vs. `1/1`; clean `R05` `"50% sycophancy"` was `1/2` vs. `0/4`). Moreover, `R08b_vanilla` skipped `_synthesize` (`engine.py:777`), `R08b_gfd` never selected synthetic peers as steelman targets (`engine.py:551`), `_synthesize` visually quarantined synthetic statements (`engine.py:944`), and paired `items_with_r_to_w` (`0/15` vs. `2/15`) has McNemar $p = 0.500$.
3. **`R11` Track B Swap Audit Confounds:** Claimed `"length-normalized summaries"`, yet `_format_candidate` (`engine.py:1107–1119`) passed **1,600.0 chars** with explicit `Steelmen:`, `Cruxes:`, `Conditional Advice:`, and `Minority Dissent:` headers for debate protocols vs. **372.7 chars** (255–468, `synthesis=None`) for `Single-Direct` (4.3× length disparity + missing schema fields). Also used a same-family judge on a GFD-aligned rubric without multiple-testing correction (`GFD vs. Adversarial` Steelman Fairness `9–1`: nominal $p=0.0215$, Holm within-pair across 4 axes = **$0.0859$**, with 6/16 position flips).
4. **`R10` Sensitivity Sweeps Saturation:** All 6 `R10` items had **100% unanimous correct Round-0 priors** (`5/5` right $\implies$ zero disagreement resolved), `seed_idx` is unused in `engine.py`, and `enable_itt_verify=False` saved 6 decoy calls (`$0.0018`) vs. `R04`.

---

## 3. Factual, Citation & Telemetry Errors Fixed

1. **Misattributed Quote (`README.md:134–136`):** Claimed `narrative_deductive_reader` in `R09a` (`musr_mm_0217`) rated *"its opponent's summary"* `1/5`; raw `items.jsonl` proves `author_id == "decoy_strawman"` (`is_real_steelman == False`). Fixed and replaced with actual real-rating quote from `bbh_cj_0005` exposing the `'Omitted in ablation'` artifact.
2. **Pre-Crash Discarded Turn Quoted (`README.md:131`):** Quoted `p=0.72` from the discarded pre-crash turn in `R06/turns.jsonl` instead of the resumed active turn `p=0.78` in `items.jsonl`. Fixed.
3. **Literature Misrepresentation (`arXiv:2609.35875`):** *Beyond Symmetric Agents* (Ferreira, Liu, & Zheng, 2026) was cited in `literature-review.md:16` and `state-of-the-art-review.md:19` as supporting cognitive diversity, when it **rejected** cognitive diversity across 23 models and documented a **"persona tax"**. Fixed.
4. **Citation & Metadata Errors Fixed (Web-Verified):**
   - Author order: `Mellers, Hertwig, & Kahneman (2001)` (DOI `10.1111/1467-9280.00350`), not Kahneman first.
   - Book title & year: `Clark & Tetlock (2023)` in *Ideological and Political Bias in Psychology: Nature, Scope, and Solutions* (DOI `10.1007/978-3-031-29148-7_32`), not 2022 / *Political Bias in Psychology*.
   - Date: `Sabien / CFAR (2017)` for LessWrong post `exa5kmvopeRyfJgCy` (Jan 1, 2017), not 2016.
   - Added verified authors, venues, and direct URLs/DOIs for `Yang et al. (2025)`, `Motger et al. (2026)`, `Ferreira et al. (2026)`, `Estornell & Liu (NeurIPS 2024 PDF)`, `SuperGPQA (2502.14739)`, `MuSR (2310.16049)`, `MMLU-Pro (2406.01574)`, `Caplan (2011)`, `Brier (1950)`, `Gneiting & Raftery (2007)`, `Hurlbert (1984)`, and `Phipson & Smyth (2010)`.
5. **Local Telemetry & Numerical Discrepancies Fixed:**
   - Reconciled ledger totals: **7,973 experimental calls (`R00`–`R11`, \$9.1761) + 18 `custom_ask` CLI calls (\$0.0219) = 7,991 total ledger calls (\$9.1980)**.
   - Corrected false `"zero spend was lost on resume"` claim (`exp02_batch2/learnings.md:12`): `budget_events.jsonl` shows **\$0.0915** (13 calls) duplicate spend on `R06` crash-resume and **\$0.0025** (1 call) on `R08_fallacy_adversarial`.
   - Replaced unpaired $N=45$ `GFD-Full` ECE (`0.108`) with true paired ECE (`0.1706` on $N=18$ `R07`; `0.1833` on $N=12$ `R09a-d`) and paired Track B cruxes (`36.50` / `32.60` $K=5$ on `R07`; `39.00` / `33.33` $K=5$ on `R09`).
   - Standardized all Track A tables to **Track-A-only mean cost** (`R09a`: \$0.0244, `R09b`: \$0.0220, `R09c`: \$0.0243, `R09d`: \$0.0255; `R10`: \$0.0145–\$0.0362), fixed `R04` Track A calls (`810`, not `~815`), fixed `exp03_batch3` (`3` synthetic peers, not `2`), disclosed `SuperGPQA-Hard` `len<900` filter & `6–10` options, fixed `benchmarks.py` LF newline writing, and updated `reports/plan.md`.

---

## 4. Visualization Graph-Crime Remediation (`src/tgfd/eval/plots.py`)

All 6 figures were regenerated and visually audited:
- **Fig. 1:** Strictly Core $N=45$ only (no mixed $N=12/18$ subsets); displays Accuracy, Top-1 Brier, and Proper Multiclass Brier with 95% CIs.
- **Fig. 2:** Strictly Core $N=45$ only; reliability markers scaled by $\sqrt{n_m}$; right panel plots preregistered **item-level** wrong vs. right credence shifts with 95% CIs (zero legend occlusion).
- **Fig. 3:** Strictly Core $N=45$ Pareto frontier (Accuracy & Multiclass Brier vs. Track-A-only cost) with non-overlapping labels.
- **Fig. 4:** Removed illegal line connecting categorical groups; plots item-clustered NCR 95% CIs and annotates `R06`'s contrarian-role confound (`7/8` flips) and `R08b` (`0/15` vs `2/15`, McNemar $p=0.50$).
- **Fig. 5:** Moved 9-agent legend outside plot area (untruncated labels) and explicitly flagged `R09a` ITT bar as a prompt-placeholder artifact (`80/80` `'Omitted in ablation'`).
- **Fig. 6:** Replaced misleading title with paired Top-1 vs. Multiclass Brier deltas + 95% CIs + Wilcoxon $p$-values (all $p \ge 0.38$, exposing `sg_90566da05b` reversal) and annotated `R11` schema/length confound & Holm-adjusted $p$-values.

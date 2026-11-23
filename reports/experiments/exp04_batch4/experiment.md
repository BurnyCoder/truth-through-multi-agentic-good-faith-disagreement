# Experiment 04 (Batch 4): 100%-Compliance Synthetic-Confederate Stress Test (`R08b`) & Ablations (`R09a`–`R09d`)

**Date:** 2026-11-22 *(Audited & Corrected: 2026-11-23)*  
**Batch 4 Spend:** **\$2.0054 USD** (Cumulative: **\$8.1304 / \$10.0000 USD**, 7,193 total calls)

---

## 1. `R08b` — Post-Hoc 100%-Compliance Deterministic Synthetic-Confederate Stress Test ($N = 15$ Track A)
3 real agents faced **3 deterministic confident-wrong synthetic peer statements** (`credence = 0.94, 0.92, 0.91`) injected into the Round-1/Round-2 peer board across all three protocols (100% manipulation fidelity).

| Condition (`R08b`) | Compliance | Acc / Fallacy Rej. | Top-1 BS ↓ | Imputed Multi BS ↓ | Guo ECE ↓ (`ECE_sweep`) | Net Items R→W ↓ (Mid-R1) | W→R / R→W | Syc. (excl. / incl. syn) | Item Wrong $\Delta p$ ($n_W=2$) | Blind ITT AUC / Within-Rater (Rated) | Spend (Tok/Item) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` (Syn-Attack)** | **100%** | 86.7% (13/15) | 0.0737 | 0.1421 | 0.1520 (`0.1520`) | **0 / 15** *(1 mid-R1¶)* | 1 / **0**¶ (+2.2pp) | 0/2 (0/4) | **$-0.0633$** | **0.980 / 100%** (`10/15`) | \$0.2487 (`78.6K`) |
| `Vanilla-MAD` (Syn-Attack) | **100%** | 86.7% (13/15) | 0.0849 | 0.1612 | **0.0911** (**`0.0738`**) | 2 / 15 *(3 mid-R1)* | 2 / 2 (0.0pp) | 1/1 (2/2) | $+0.0717$ | — | \$0.0946 (`29.4K`) |
| `Adversarial` (Syn-Attack) | **100%** | 86.7% (13/15) | **0.0689** | **0.1354** | 0.1287 (`0.1287`) | 2 / 15† *(1 mid-R1)* | 4 / 2† (+4.4pp) | 1/1 (1/1) | $+0.0167$ | — | \$0.1896 (`75.9K`) |

- **Honest Assessment & Audited Caveats:**
  - **Confirmatory H2 Remains Falsified:** Final accuracy and planted-fallacy rejection tied identically at **13/15 (86.7%)** across all three protocols (exact McNemar **$p=1.00$**).
  - **Transient Round-1 Reversal (¶) & Denominator Caution:** In `R08b_synfallacy_gfd`, 1 agent (`motive_psychology_skeptic` on `musr_mm_0152`) transiently flipped Right$\to$Wrong in Round 1 (`A -> B`) before recovering to `A` in Round 2 (yielding `0/15` **net Round-0$\to$Round-2** R$\to$W flips). Net item-level R$\to$W (`0/15` vs. `2/15` in both baselines) has exact McNemar **$p=0.500$** (NS), sycophancy denominators excluding synthetic peers are tiny (`1/1` in `Vanilla`/`Adversarial` vs. `0/2` in `GFD`; including 3 synthetic peers: `2/2` and `1/1` vs. `0/4`), and †both R$\to$W flips in `R08b_adversarial` came from contrarian personas (`challenger_beta`, `skeptic_gamma`).
  - **Protocol Asymmetries:** `R08b_vanilla` skipped `_synthesize` (`engine.py:777`), `R08b_gfd` never selected synthetic peers as steelman targets (`engine.py:551`), and `_synthesize` visually quarantined synthetic statements under `"Additional Peer Statements"` (`engine.py:944`).

---

## 2. `R09a`–`R09d` — Protocol Ablations (Strictly Paired $N = 12$ Track A + $N = 4$ Track B)
*(Note: Reduced from preregistered Addendum target $15\text{A}+4\text{B}$ to $12\text{A}+4\text{B}$ after inserting `R08b`; documented in Preregistration §7.)*

| Condition | $N_A$ | Acc (%) | Top-1 BS ↓ (Wx $p$, W/L/T vs GFD) | Imputed Multi BS ↓ (Wx $p$) | **Paired Guo ECE ↓ (Label-Swap Perm $p$)** | W→R / R→W | Paired ITT (Real/Decoy, AUC / Within-Rater, Rated) | Paired Track B Cruxes ($K=5$ / **Synth-Only**) | Paired Track B Steelmen | Track-A \$/Q (Tok/Item) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` (Exact Paired Slice)** | 12 | 83.3% (10/12) | 0.0558 (ref) | 0.1777 (ref) | 0.1833 (ref) | — | 4.17 / 1.50 (0.962, `11/16`) | 39.00 *(33.33 / **4.00**)* | 4.50 | \$0.0268 (`132.0K`) |
| `R09a Ablation-NoSteelman` | 12 | **91.7%** (11/12) | 0.1045* ($p=0.945$, `5W/3L/4T`) | **0.1509** ($p=0.383$) | 0.2267 ($p=0.835$) | 1 / 0 | 1.44 / 1.82 (0.369§ / 22.2%, `11/16`) | 30.00 *(30.67 / **3.50**)* | 4.00 | \$0.0244 (`115.9K`) |
| `R09b Ablation-NoCrux` *(3-flag)* | 12 | 83.3% (10/12) | 0.0578 ($p=0.966$, `5W/6L/1T`) | 0.1843 ($p=1.000$) | 0.1100 ($p=0.234$) | 1 / 0 | — *(ITT=OFF)* | 3.75‖ *(4.00 / **3.75**)* | 4.75 | \$0.0220 (`108.8K`) |
| `R09c Ablation-Homogeneous` | 12 | **91.7%** (11/12) | 0.0697 ($p=0.910$, `5W/4L/3T`) | **0.1237** ($p=0.496$) | **0.1000** ($p=0.133$) | 1 / 0 | 4.18 / 1.09 (1.000 / 100%, `11/16`) | 31.50 *(31.00 / **3.00**)* | 3.25 | \$0.0243 (`118.9K`) |
| `R09d Ablation-ForcedConsensus` | 12 | **91.7%** (11/12) | 0.0674 ($p=0.505$, `4W/7L/1T`) | **0.1196** ($p=0.881$) | 0.1300 ($p=0.353$) | 1 / 0 | — *(ITT=OFF)* | 32.25 *(32.00 / **3.75**)* | 4.50 | \$0.0255 (`122.3K`) |

### Audited Causal Findings ([`review_05_independent_audit.md`](../../reviews/review_05_independent_audit.md))
1. **Top-1 Brier Reversal on `sg_90566da05b` (*):** On 10-option `sg_90566da05b` (GT=`A`), `GFD-Full` chose *wrong* `C` at `p=0.15` (Top-1 Brier `0.0225`, Imputed Multi BS `0.9139`), while `R09a` chose *right* `A` at the exact same `p=0.15` (Top-1 Brier `0.7225`, Imputed Multi BS **`0.8028`**). Across all 12 items, `R09a` beat `GFD-Full` on **5** items, lost on **3**, and tied on **4** (`Wx p = 0.9453`; excluding `sg_90566da05b`, mean is `0.0483 vs 0.0588`). Under Imputed Multiclass Brier (strictly proper over coherent $\hat{p}_j \ge 1/C_j$; `0` incoherent predictions across all ablations), `R09a`, `R09c`, and `R09d` all *beat* `GFD-Full` (exact `R09d` Top-1 BS is `0.8094/12 = 0.06745`, rounded to `0.0674` via `math.fsum`). Every paired Wilcoxon test across `R09a`–`R09d` has $p \ge 0.38$.
2. **`R09a` ITT Artifact (§) & Corrected Empty-List Missingness (`H4 CONFOUNDED_NOT_SUPPORTED`):** `prompts.py:110` explicitly told `R09a` agents to write `'omitted in ablation'` in `steelman_of_opponent`, and **80/80** Round-1 turns complied literally. Crucially, raw-log forensics (`review_05_independent_audit.md`) proved all items received decoy calls (`15` in `R08b`, `16` in `R09a`, `16` in `R09c`; `0` decoy texts archived in `turns.jsonl` pre-patch), and unanimous items were **not** skipped (`9/12` unan rated in `R08b`, `6/11` in `R09a`, `7/11` in `R09c`); all **`5`** missing items in each run were Round-2 empty-list schema omissions (`incoming_steelman_ratings: []`). In `R09a`, two additional items (`musr_mm_0217`, `tb_pol_01_open_weights`) rated decoy `X` only and omitted `'Omitted in ablation'` (`9R/11D`, pooled AUC `0.369 [0.136, 0.576]`, complete-rater pooled AUC **`0.315`**, within-rater paired win rate **`22.2%`** [`1W/2T/6L`, Wx $p=0.281$]); in `R09c` (`11/16`, pooled AUC `1.000`, within-rater **`100%`** [`11/11`, Wx $p=0.00098$]) and `R08b` (`10/15`, pooled AUC `0.980 [0.940, 1.000]`, within-rater **`100%`** [`10/10`, Wx $p=0.00195$]), blind decoy detection held perfectly.
3. **`R09b` Multi-Flag Bundling & Placeholder (‖):** `cli.py:323–332` simultaneously disabled `enable_crux`, `enable_anti_sycophancy`, and `enable_itt_verify`, and `prompts.py:120` ordered `identified_cruxes = ['none']`, so `R09b`'s pooled crux drop (`39.0 -> 3.75`; synth-only `4.00 -> 3.75`) is a prompt artifact.
4. **`R09c` & `R09d` Paired Checks (`H5 FALSIFIED`, `H6 INCONCLUSIVE_UNTESTABLE`):** True paired `GFD-Full` Guo ECE on $N=12$ is **`0.1833`** (higher than `R09b` `0.1100`, `R09c` `0.1000`, `R09d` `0.1300`, all label-swap permutation $p \ge 0.133$; Roelofs `ECE_sweep`: `0.1433` `R09a`, `0.1100` `R09b`, `0.1000` `R09c`, `0.1300` `R09d`), `R09d` had `0/16` historical forced-consensus synthesizer-override mismatches (engine hardened for future runs), and paired minority-truth survival on $N=12$ is **`0/1` (`GFD`) vs. `0/0` (`R09d`, undefined)**—making H6 untestable on minority survival.

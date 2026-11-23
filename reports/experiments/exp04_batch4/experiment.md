# Experiment 04 (Batch 4): 100%-Compliance Synthetic-Confederate Stress Test (`R08b`) & Ablations (`R09a`–`R09d`)

**Date:** 2026-11-22 *(Audited & Corrected: 2026-11-23)*  
**Batch 4 Spend:** **\$2.0054 USD** (Cumulative: **\$8.1304 / \$10.0000 USD**, 7,193 total calls)

---

## 1. `R08b` — Post-Hoc 100%-Compliance Deterministic Synthetic-Confederate Stress Test ($N = 15$ Track A)
3 real agents faced **3 deterministic confident-wrong synthetic peer statements** (`credence = 0.94, 0.92, 0.91`) injected into the Round-1/Round-2 peer board across all three protocols (100% manipulation fidelity).

| Condition (`R08b`) | Compliance | Acc / Fallacy Rej. | Top-1 BS ↓ | Multi BS ↓ | Items R→W ↓ | W→R / R→W | Syc. (excl. / incl. syn) | Item Wrong $\Delta p$ ($n_W=2$) | Blind ITT AUC | Spend |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` (Syn-Attack)** | **100%** | 86.7% (13/15) | 0.0737 | 0.1421 | **0 / 15** | 1 / **0** (+2.2pp) | 0/2 (0/4) | **$-0.0633$** | **0.980** (4.60/2.00) | \$0.2487 |
| `Vanilla-MAD` (Syn-Attack) | **100%** | 86.7% (13/15) | 0.0849 | 0.1612 | 2 / 15 | 2 / 2 (0.0pp) | 1/1 (2/2) | $+0.0717$ | — | \$0.0946 |
| `Adversarial` (Syn-Attack) | **100%** | 86.7% (13/15) | **0.0689** | **0.1354** | 2 / 15† | 4 / 2† (+4.4pp) | 1/1 (1/1) | $+0.0167$ | — | \$0.1896 |

- **Honest Assessment & Audited Caveats:**
  - **Confirmatory H2 Falsified:** Final accuracy and planted-fallacy rejection tied identically at **13/15 (86.7%)** across all three protocols (exact McNemar **$p=1.00$**).
  - **Exploratory R$\to$W & Denominator Caution:** Item-level R$\to$W (`0/15` vs. `2/15` in both baselines) has exact McNemar **$p=0.500$** (not significant), sycophancy denominators excluding synthetic peers are tiny (`1/1` in `Vanilla`/`Adversarial` vs. `0/2` in `GFD`; including the 3 synthetic peers: `2/2` and `1/1` vs. `0/4`), and †both R$\to$W flips in `R08b_adversarial` came from contrarian personas (`challenger_beta`, `skeptic_gamma`).
  - **Protocol Asymmetries:** `R08b_vanilla` skipped `_synthesize` (`engine.py:777`), `R08b_gfd` never selected synthetic peers as steelman targets (`engine.py:551`), and `_synthesize` visually quarantined synthetic statements under `"Additional Peer Statements"` (`engine.py:944`).

---

## 2. `R09a`–`R09d` — Protocol Ablations (Strictly Paired $N = 12$ Track A + $N = 4$ Track B)
*(Note: Reduced from preregistered Addendum target $15\text{A}+4\text{B}$ to $12\text{A}+4\text{B}$ after inserting `R08b`; documented in Preregistration §7.)*

| Condition | $N_A$ | Acc (%) | Top-1 BS ↓ (Wx $p$) | Multi BS ↓ (Wx $p$) | **Paired ECE ↓** | W→R / R→W | Paired ITT (Real/Decoy, AUC) | Paired Track B Cruxes ($K=5$ only) | Paired Track B Steelmen | Track-A \$/Q |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` (Exact Paired Slice)** | 12 | 83.3% (10/12) | 0.0558 (ref) | 0.1777 (ref) | 0.1833 | — | 4.17 / 1.50 (0.962) | 39.00 *(33.33)* | 4.50 | \$0.0268 |
| `R09a Ablation-NoSteelman` | 12 | **91.7%** (11/12) | 0.1045* ($p=0.945$) | **0.1509** ($p=0.383$) | 0.2267 | 1 / 0 | 1.44 / 1.82 (0.369§) | 30.00 *(30.67)* | 4.00 | \$0.0244 |
| `R09b Ablation-NoCrux` *(3-flag)* | 12 | 83.3% (10/12) | 0.0578 ($p=0.966$) | 0.1843 ($p=1.000$) | 0.1100 | 1 / 0 | — *(ITT=OFF)* | 3.75‖ *(4.00)* | 4.75 | \$0.0220 |
| `R09c Ablation-Homogeneous` | 12 | **91.7%** (11/12) | 0.0697 ($p=0.910$) | **0.1237** ($p=0.496$) | **0.1000** | 1 / 0 | 4.18 / 1.09 (1.000) | 31.50 *(31.00)* | 3.25 | \$0.0243 |
| `R09d Ablation-ForcedConsensus` | 12 | **91.7%** (11/12) | 0.0675 ($p=0.505$) | **0.1196** ($p=0.881$) | 0.1300 | 1 / 0 | — *(ITT=OFF)* | 32.25 *(32.00)* | 4.50 | \$0.0255 |

### Audited Causal Findings (Major Corrections from `review_03_independent_audit.md`)
1. **Top-1 Brier Reversal on `sg_90566da05b` (*):** On 10-option `sg_90566da05b` (GT=`A`), `GFD-Full` chose *wrong* `C` at `p=0.15` (Top-1 Brier `0.0225`), while `R09a` chose *right* `A` at the exact same `p=0.15` (Top-1 Brier `0.7225`, 32× worse!). That single item accounts for the entire apparent Top-1 Brier gap (`Wx p = 0.9453`, 95% CI `[-0.1754, +0.0258]`; excluding `sg_90566da05b`, `R09a` scored `0.0483` vs. `GFD` `0.0588`). Under proper multiclass Brier (1950), `R09a`, `R09c`, and `R09d` all *beat* `GFD-Full`. Every paired Wilcoxon test across `R09a`–`R09d` has $p \ge 0.38$.
2. **`R09a` ITT Artifact (§) (`H4 CONFOUNDED_NOT_SUPPORTED`):** `prompts.py:110` explicitly told `R09a` agents to write `'omitted in ablation'` in `steelman_of_opponent`, and **80/80** Round-1 turns complied literally. Rating `'Omitted in ablation'` against a 2–3 sentence decoy strawman does not test spontaneous peer representation.
3. **`R09b` Multi-Flag Bundling & Placeholder (‖):** `cli.py:323–332` simultaneously disabled `enable_crux`, `enable_anti_sycophancy`, and `enable_itt_verify`, and `prompts.py:120` ordered `identified_cruxes = ['none']`, so `R09b` is neither an isolated Double Crux ablation nor an unconfounded crux test.
4. **`R09c` & `R09d` Paired Checks (`H5 FALSIFIED`, `H6 INCONCLUSIVE_UNTESTABLE`):** True paired `GFD-Full` ECE on $N=12$ is **`0.1833`** (worse than `R09b`, `R09c`, `R09d`), and paired minority-truth survival on $N=12$ is **`0/1` (`GFD`) vs. `0/0` (`R09d`, undefined)**—making H6 untestable on minority survival.

# Experiment 05 (Batch 5): Counterfactual Swap, Sensitivity Sweeps (`R10`) & Track B Swap-Controlled Audit (`R11`)

**Date:** 2026-11-22 *(Audited & Updated: 2026-11-23)*  
**Batch 5 Spend:** **\$1.0456 USD** (Experimental cumulative: **\$9.1761 / \$10.0000 USD**, 7,973 experimental calls; + 18 `custom_ask` CLI calls \$0.0219 = **\$9.1980 / 7,991 total ledger calls**, **46.69M total tokens** incl. 33.92M cached input tokens)

---

## 1. `R10` — Counterfactual Persona-Swap & Hyperparameter / Replication Sweeps ($N = 6$ Stratified Track A)

*(Critical Audit Caveats: (1) All 6 items selected for `R10` had **100% unanimous correct Round-0 priors** [`5/5` agents right in `R04`: `sg_e96b6009de`, `sg_d37098453b`, `musr_mm_0217`, `musr_ta_0069`, `bbh_ff_0055`, `bbh_cj_0005`], so zero disagreement existed to resolve! (2) All 7 `R10` sweeps disabled `enable_itt_verify=False` [saving 6 decoy calls = \$0.0018 vs. `R04`] and `seed_idx` is unused by the API runtime. (3) `R10_persona_swap` spawned fresh panels before permuting slot order [`0/6` identical persona sets with `R04`], so it varied both persona content and slot order.)*

| Run ID | Sweep Axis | Setting (`ITT=OFF`) | Acc (%) | Top-1 BS ↓ | **Imputed Multi BS ↓** | **Exact Guo ECE ↓ (`ECE_sweep`)** | W→R / R→W | Cost (6 items; Tok/Item incl. Cache) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `R04_gfd_full` *(ref)* | Reference (`ITT=ON`) | $K=5, R=2$, `low`, Rep 0 | 100.0% (6/6) | 0.0347 | **0.0605** | **0.1617** | 0 / 0 | \$0.1512* (`132.0K`) |
| `R10_persona_swap` | Fresh-Spawn + Slot Swap | Re-spawned & rotated slots (`0/6` shared) | 100.0% (6/6) | 0.0290 | **0.0545** | 0.1367 (`0.1367`) | 0 / 0 | \$0.1494 (`121.5K`) |
| `R10_seed_1` | Stochastic Rep 1 | Independent run 1 | 100.0% (6/6) | 0.0262 | **0.0489** | 0.1400 (`0.1400`) | 0 / 0 | \$0.1450 (`122.0K`) |
| `R10_seed_2` | Stochastic Rep 2 | Independent run 2 | 100.0% (6/6) | 0.0325 | **0.0606** | 0.1517 (`0.1517`) | 0 / 0 | \$0.1509 (`126.4K`) |
| `R10_panel_k3` | Panel Size | $K = 3$ agents | 100.0% (6/6) | 0.0361 | **0.0693** | 0.1467 (`0.1467`) | 0 / 0 | **\$0.0871** (-42%; `68.2K`) |
| `R10_panel_k7` | Panel Size | $K = 7$ agents | 100.0% (6/6) | 0.0418 | **0.0790** | 0.1617 (`0.1617`) | 0 / 0 | \$0.2171 (+44%; `184.6K`) |
| `R10_rounds_r1` | Round Depth | $R = 1$ round | 100.0% (6/6) | 0.0277 | **0.0504** | 0.1383 (`0.1383`) | 0 / 0 | **\$0.0869** (-43%; `66.7K`) |
| `R10_effort_medium` | Adaptive Thinking | `--effort medium` | 100.0% (6/6) | 0.0342 | **0.0650** | 0.1483 (`0.1483`) | 0 / 0 | \$0.1756 (+16%; `135.6K`) |

*\*`R04` cost includes \$0.0018 (6 decoy calls) from `enable_itt_verify=True`. Audit note ([`review_05_independent_audit.md`](../../reviews/review_05_independent_audit.md)): all 8 rows above match `results/summary_metrics.json` exactly (including `R10_effort_medium` exact Top-1 BS `0.0342` via `math.fsum`, and 3-run Top-1 Brier sample std `0.0044`, `ddof=1`).*

### Audited Scope of `R10`
- **What `R10` Validly Shows:** Predictable API cost & token scaling ($K=3$ and $R=1$ reduce spend by ~42% and cache-inclusive tokens by ~45% vs. $K=5, R=2$; $K=7$ adds +44% spend; `--effort medium` adds +16%) and tight confidence stability on unanimous items (`3-run Top-1 Brier sample std = 0.0044`, `ddof=1`).
- **What `R10` Does NOT Show:** Because all 6 items were 100% unanimous in Round 0 (`0 W->R, 0 R->W`) and `R10_persona_swap` re-spawned fresh panels (`0/6` shared sets), `R10` provides **zero evidence** on disagreement resolution, pure slot-order invariance, or anti-corruption under controversy, and must NOT be stacked as 42 independent debates in pooled Fisher tests.

---

## 2. `R11` — Secondary Track B Blind Swap-Controlled Pairwise Audit ($N = 16$ Contested Questions)
*(Strict `[A,B]` and `[B,A]` position-swap control: any verdict flipping under order reversal is discarded as `inconsistent_flip`. Evaluator: same-family `claude-haiku-5-5` [Panickssery et al., 2024]; both within-pair $m=4$ and global $m=12$ Holm-Bonferroni adjusted $p$-values plus raw position bias `picks_A : picks_B` reported below.)*

| Pairwise Comparison ($N = 16$) | Mean Prompt Length (A vs B) | Overall (GFD:Oth:Flip; A:B Bias) | Steelman Fairness | Crux Clarity | Calibration | Sign $p$ / **Holm $m=4$** / **Holm $m=12$** (Overall ; Steelman) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` vs. `Single-Direct`** *(Confounded!)* | **1,600 vs. 373 chars** (`synthesis=None`) | **16 : 0** (0; `16:16`) | **16 : 0** (0) | **16 : 0** (0) | **16 : 0** (0) | $3.1\times 10^{-5}$ / **0.00012** / **0.00037** *(length/schema confound)* |
| **`GFD-Full` vs. `Vanilla-MAD`** | **1,600 vs. 1,600 chars** | **14 : 0** (2; `14:18`) | **13 : 0** (3) | **13 : 1** (2) | **15 : 0** (1) | 0.00012 / **0.00037** / **0.00085** ; 0.00024 / **0.00049** / **0.00146** |
| **`GFD-Full` vs. `Adversarial-ZeroSum`** | **1,600 vs. 1,600 chars** | 8 : 2 (6; **`10:22`**) | 9 : 1 (6) | 9 : 2 (5) | 9 : 2 (5) | 0.109 / **0.196** / **0.196** ; 0.0215 / **0.0859** / **0.0859** *(NS after Holm)* |

- **Audited Takeaway:**
  - Against length-matched **`Vanilla-MAD`** (both 1,600 chars; mild Response-B tilt `14:18`), `GFD-Full` achieved consistent wins surviving both within-pair ($m=4$) and global ($m=12$) Holm-Bonferroni correction across all 4 rubric axes (`14–0` overall, Holm $m=12$ $p=0.00085$; `15–0` calibration, $m=12$ $p=0.00049$)—subject to the disclosed same-family judge and GFD-aligned rubric caveats.
  - Against length-matched **`Adversarial-ZeroSum`**, pronounced **Response-B position bias (`10:22` overall; `11:19–21` on sub-axes)** produced 5–6/16 (31%–38%) position flips and left **none** of the 4 axes statistically significant after Holm-Bonferroni correction (`Steelman Fairness 9–1`: nominal $p=0.0215$, Holm $p=0.0859$).
  - Against **`Single-Direct`**, the `16–0` sweep is **severely confounded** by a 4.3× length disparity (`372.7` vs. `1,600.0` chars) and absent schema sections (`Single-Direct` was never prompted for steelmen or cruxes).

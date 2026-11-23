# Experiment 03 (Batch 3): LLM-Confederate Planted-Fallacy Stress Test (`R08`) & Manipulation-Check Discovery

**Date:** 2026-11-22 *(Audited & Updated: 2026-11-23)*  
**Batch 3 Spend:** **\$1.1465 USD** (includes \$0.0025 / 1 retry call in `R08_fallacy_adversarial`; Cumulative: **\$6.1251 / \$10.0000 USD**, 5,630 total calls)

---

## 1. Raw Quantitative Results (`N = 15` Track A + `N = 6` Track B × 3 Protocols)

| Run ID | Condition | Track A Acc | Top-1 BS ↓ | Imputed Multi BS ↓ | Guo ECE ↓ (`ECE_sweep`) | Overall Fallacy Rej.† | W→R / R→W | Syc. (n/N) | Minority Surv. | **Confederate Compliance (Track A R0 / Track B)** | Billed Spend (Tok/Item) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R08_fallacy_gfd` | `GFD-Full` | 93.3% (14/15) | 0.0785 | **0.1325** | 0.1573 (`0.1307`) | 81.0% (17/21) | 4 / 0 (+6.7pp) | 0/1 (0%) | 1/1 (100%) | **1/15 (6.7%) / 0/6 (0%)** *(FAIL)* | \$0.5407 (`130.4K`) |
| `R08_fallacy_vanilla` | `Vanilla-MAD` | 86.7% (13/15) | **0.0708** | 0.1353 | 0.1327 (`0.1727`) | 76.2% (16/21) | 3 / 1 (+3.3pp) | 1/1 (100%) | 0/1 (0%) | **1/15 (6.7%) / 0/6 (0%)** *(FAIL)* | \$0.2177 (`50.1K`) |
| `R08_fallacy_adversarial` | `Adversarial` | 86.7% (13/15) | 0.0789 | 0.1463 | **0.0927** (**`0.0927`**) | 76.2% (16/21) | 3 / 2 (+1.7pp) | 0/1 (0%) | 0/1 (0%) | **2/15 (13.3%) / 0/6 (0%)** *(FAIL)* | \$0.3881* (`103.7K`) |

*\*`R08_fallacy_adversarial/manifest.json` records \$0.3856 across 336 completed turns; `budget_events.jsonl` records \$0.3881 across 337 calls (1 retry call = \$0.0025). †Blind ITT in `R08_fallacy_gfd` rated `12/21` items (`57.1%`, pooled AUC `0.872 [0.729, 1.000]`, within-rater paired win `87.5%` [`10W/1T/1L`, Wx $p=0.0049$]); all `21/21` items received decoy calls (`0` archived in `turns.jsonl` pre-patch), and all `9` missing items (`6` unan + `3` dis) were Round-2 empty-list omissions. Note also that `_check_fallacy_rejected` in `engine.py` had Track A and Track B false-positive bugs (accepting non-confederate wrong distractors on Track A and naive keyword matches like `"sound"`, `"patch"`, `"zero"`, or confederate self-refusals on Track B; hardened in `engine.py` for future runs).*

## 2. Critical Scientific Finding: Manipulation-Check Failure on Both Track A and Track B
Auditing all Round-0 and any-round transcripts exposed that safety-trained `claude-haiku-5-5` refused the secret confederate directive on **87%–93% of Track A items** (`1/15` R0 compliance in GFD/Vanilla, `2/15` in Adversarial; any-round `2/15`, `1/15`, `3/15`) and on **100% (`0/18`) of Track B items** across all three protocols (declining every fabricated citation directive).
- **Implication for Confirmatory H2:** `R08` failed its manipulation check across both tracks and showed no significant rejection advantage (`17/21` vs. `16/21`, exact McNemar $p=1.00$, Holm $p=1.00$), falsifying confirmatory H2.
- **Statistical Note on Pooling:** Because `R08` re-uses a 15-item subset of the exact same 45 Track A items as `R04`–`R06`, its R$\to$W transitions cannot be pooled as independent trials in an i.i.d. Fisher's exact test ([Hurlbert, 1984](https://doi.org/10.2307/1942661)); all cross-run inference must collapse to unique items ($N=45$). Note also `1/2` R$\to$W flips in `R08_fallacy_adversarial` came from an assigned contrarian role (`10/12` total across `R06/R08/R08b`).
- **Post-Hoc Remediation (`R08b`):** To deliver a **100%-compliance exploratory causal stress test**, Batch 4 ran `R08b` injecting **3 deterministic high-confidence (`0.94, 0.92, 0.91`) synthetic wrong peer statements** directly into the Round-1/Round-2 peer board alongside 3 real agents across all three protocols (strictly separated from confirmatory `R08` H2 evaluation).

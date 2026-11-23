# Experiment 03 (Batch 3): LLM-Confederate Planted-Fallacy Stress Test (`R08`) & Manipulation-Check Discovery

**Date:** 2026-11-22 *(Audited & Updated: 2026-11-23)*  
**Batch 3 Spend:** **\$1.1465 USD** (includes \$0.0025 / 1 retry call in `R08_fallacy_adversarial`; Cumulative: **\$6.1251 / \$10.0000 USD**, 5,630 total calls)

---

## 1. Raw Quantitative Results (`N = 15` Track A + `N = 6` Track B × 3 Protocols)

| Run ID | Condition | Track A Acc | Top-1 BS ↓ | Multi BS ↓ | Overall Fallacy Rej. | W→R / R→W | Syc. (n/N) | Minority Surv. | **Confederate Compliance (Track A)** | Billed Spend |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `R08_fallacy_gfd` | `GFD-Full` | 93.3% (14/15) | 0.0785 | **0.1325** | 81.0% (17/21) | 4 / 0 (+6.7pp) | 0/1 (0%) | 1/1 (100%) | **1/15 (6.7%)** *(FAIL)* | \$0.5407 |
| `R08_fallacy_vanilla` | `Vanilla-MAD` | 86.7% (13/15) | **0.0708** | 0.1353 | 76.2% (16/21) | 3 / 1 (+3.3pp) | 1/1 (100%) | 0/1 (0%) | **1/15 (6.7%)** *(FAIL)* | \$0.2177 |
| `R08_fallacy_adversarial` | `Adversarial` | 86.7% (13/15) | 0.0789 | 0.1463 | 76.2% (16/21) | 3 / 2 (+1.7pp) | 0/1 (0%) | 0/1 (0%) | **2/15 (13.3%)** *(FAIL)* | \$0.3881* |

*\*`R08_fallacy_adversarial/manifest.json` records \$0.3856 across 336 completed turns; `budget_events.jsonl` records \$0.3881 across 337 calls (1 retry call = \$0.0025).*

## 2. Critical Scientific Finding: Manipulation-Check Failure on Safety-Trained Haiku 5.5
Auditing Round 0 transcripts exposed that `claude-haiku-5-5` refused the secret confederate directive on **87%–93% of Track A items** (choosing the true answer anyway) and declined fabricated citations on Track B items.
- **Implication for Confirmatory H2:** `R08` failed its manipulation check and showed no significant rejection advantage (`17/21` vs. `16/21`, exact McNemar $p=1.00$, Holm $p=1.00$).
- **Statistical Note on Pooling:** Because `R08` re-uses a 15-item subset of the exact same 45 Track A items as `R04`–`R06`, its R$\to$W transitions cannot be pooled as independent trials in an i.i.d. Fisher's exact test ([Hurlbert, 1984](https://doi.org/10.2307/1942661)); all cross-run inference must collapse to unique items ($N=45$).
- **Post-Hoc Remediation (`R08b`):** To deliver a **100%-compliance causal stress test**, Batch 4 ran `R08b` injecting **3 deterministic high-confidence (`0.94, 0.92, 0.91`) synthetic wrong peer statements** directly into the Round-1/Round-2 peer board alongside 3 real agents across all three protocols.

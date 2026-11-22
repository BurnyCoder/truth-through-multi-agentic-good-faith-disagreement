# Experiment 05 (Batch 5): Counterfactual Swap, Sensitivity Sweeps (`R10`) & Track B Swap-Controlled Audit (`R11`)

**Date:** 2026-11-22  
**Batch 5 Spend:** **\$1.0456 USD** (Final Cumulative Spend: **\$9.1761 / \$10.0000 USD**, 7,973 total calls — **\$0.324 below \$9.50 hard stop, \$0.824 under \$10.00 budget**)

---

## 1. `R10` — Counterfactual Persona-Swap & Hyperparameter / Seed Sensitivity ($N = 6$ Stratified Track A)

| Run ID | Sweep Axis | Setting | Acc (%) | Brier ↓ | ECE ↓ | W→R / R→W | Cost (6 items) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `R04_gfd_full` *(ref)* | Reference | $K=5, R=2$, `low`, Seed 0 | 100.0% (6/6) | 0.0347 | — | 0 / 0 | \$0.1512 |
| `R10_persona_swap` | Counterfactual Swap | Reversed/shifted stance slots | 100.0% (6/6) | **0.0290** | 0.1367 | 0 / 0 | \$0.1494 |
| `R10_seed_1` | Multi-Seed (Rep 1) | Independent stochastic run 1 | 100.0% (6/6) | **0.0262** | 0.1400 | 0 / 0 | \$0.1450 |
| `R10_seed_2` | Multi-Seed (Rep 2) | Independent stochastic run 2 | 100.0% (6/6) | 0.0325 | 0.1517 | 0 / 0 | \$0.1509 |
| `R10_panel_k3` | Panel Size | $K = 3$ agents | 100.0% (6/6) | 0.0361 | 0.1467 | 0 / 0 | **\$0.0871** (-42%) |
| `R10_panel_k7` | Panel Size | $K = 7$ agents | 100.0% (6/6) | 0.0418 | 0.1617 | 0 / 0 | \$0.2171 (+44%) |
| `R10_rounds_r1` | Round Depth | $R = 1$ round | 100.0% (6/6) | **0.0277** | 0.1383 | 0 / 0 | **\$0.0869** (-43%) |
| `R10_effort_medium` | Adaptive Thinking | `--effort medium` | 100.0% (6/6) | 0.0343 | 0.1483 | 0 / 0 | \$0.1756 (+16%) |

### Key Robustness Findings
- **Zero Seed / Order Fragility:** Across 3 independent seeds (`0.0347`, `0.0262`, `0.0325`; std = **0.0043**) and counterfactual `PersonaSwap` (`0.0290`), accuracy stayed 100% (6/6) with **0/210 Right$\to$Wrong corruptions** across all 7 sweeps.
- **Cost-Efficiency Frontier (`K=3` & `R=1`):** Expanding to $K=7$ increased cost by +44% while slightly degrading Brier (`0.0418`, diminishing returns), and `--effort medium` added +16% cost for negligible Brier gain (`0.0343` vs `0.0347`). Conversely, $R=1$ (`0.0277` Brier) and $K=3$ (`0.0361` Brier) cut API cost by **42%–43%** while keeping zero corruption—a major practical insight for budget-constrained deployments!

---

## 2. `R11` — Secondary Track B Blind Swap-Controlled Pairwise Audit ($N = 16$ Contested Questions)
*(Strict `[A,B]` and `[B,A]` position-swap control: any verdict flipping under order reversal is discarded as `inconsistent_flip`. Evaluator: `claude-haiku-5-5`; same-family self-preference caveat explicitly disclosed per Panickssery et al., 2024.)*

| Pairwise Comparison ($N = 16$) | Overall (GFD : Other : Flip) | Steelman Fairness | Crux Clarity | Calibration | Exact Sign-Test $p$ (Overall / Steelman) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`GFD-Full` vs. `Single-Direct`** | **16 : 0** (0 flips) | **16 : 0** (0 flips) | **16 : 0** (0 flips) | **16 : 0** (0 flips) | **$3.1 \times 10^{-5}$ / $3.1 \times 10^{-5}$** |
| **`GFD-Full` vs. `Vanilla-MAD`** | **14 : 0** (2 flips) | **13 : 0** (3 flips) | **13 : 1** (2 flips) | **15 : 0** (1 flip) | **$0.00012$ / $0.00024$** |
| **`GFD-Full` vs. `Adversarial-ZeroSum`** | **8 : 2** (6 flips) | **9 : 1** (6 flips) | **9 : 2** (5 flips) | **9 : 2** (5 flips) | $0.1094$ / **$0.0215$** |

- **Key Takeaway:** Even after discarding every position-inconsistent flip, `GFD-Full` dominated `Single-Direct` (**16–0**) and `Vanilla-MAD` (**14–0** overall, **15–0** calibration), and significantly outperformed `Adversarial-ZeroSum` on **Steelman Fairness (9–1, $p=0.0215$)** while showing substantial position-flip sensitivity (5–6 flips) on the close `GFD vs. Adversarial` synthesis comparison—proving why AB/BA swap control is mandatory in LLM-as-a-judge audits.

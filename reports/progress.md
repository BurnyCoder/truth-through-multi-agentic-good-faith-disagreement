# Progress Report: Truth Through Good-Faith Disagreement (TGFD)

**Last Updated:** 2026-11-22 09:32 CET  
**Overall Completion:** ~55% (Stages 1–5 / Batch 1 complete; launching Batch 2 now)  
**Cumulative API Spend:** **\$2.5980 / \$10.0000 USD** (Hard runtime stop: \$9.50; \$6.902 remaining)

---

## Completed
- [x] **Stages 1–3:** Lit Review, SoTA Review, Preregistration, Run Matrix, modular `src/tgfd/`, 14/14 offline tests, GitHub Pages live.
- [x] **Stage 4 (`R00`):** Smoke test + Dev Pilot Calibration (\$0.3789); caught 100% ceiling saturation on TruthfulQA-MC1 and replaced pre-test with open Parquet `SuperGPQA-Hard`, `MuSR`, and `BBH (formal_fallacies + causal_judgement)`.
- [x] **Stage 5 (Batch 1: `R01`–`R04`):** Completed `Single-Direct`, `Single-SelfSteelman`, `SC-Matched` ($K=15$), and **`GFD-Full`** across 45 Track A + 16 Track B items (2,219 total calls). Compiled `reports/paper.pdf` v1, updated `README.md`, `docs/data/bundle.json`, figures `fig1`–`fig5`, and pushed to GitHub & HuggingFace.

## Key Results So Far
- **Positive:** `GFD-Full` leads Batch 1 on Track A Acc (**82.2%** vs 80.0% SC / 77.8% Direct / 75.6% Self-Steelman), Brier (**0.1389**), Log Loss (**0.4251**), `MuSR` (+13.3pp: 80.0% vs 66.7%), NCR (**+3.11pp**, 7 W→R vs 0 R→W, $p=0.0156$), 0% sycophancy flips, and **0.956 blind ITT ROC-AUC**.
- **Negative / Caveats:** Item-level Batch 1 paired gains at $N=45$ are not yet individually statistically significant ($p>0.05$); `Single-SelfSteelman` dropped accuracy vs direct; `SC-Matched` beat `GFD-Full` on pure recall `SuperGPQA-Hard` (86.7% vs 80.0%) at 43% of the cost.

## Running Now
- [ ] **Stage 6 (Batch 2):** `R05 Vanilla-MAD` (61 items), `R06 Adversarial-ZeroSum` (61 items), `R07 Control-RandomPersona` (24 items) — projected ~\$2.49 (~20–30 min).

## Remaining
- Stage 7 (Batch 3): `R08` Planted-Fallacy Causal Intervention (21 items × 3 protocols) + Mid-Term NeurIPS Review.
- Stage 8 (Batch 4): `R09a`–`R09d` 4 Causal Ablations.
- Stage 9 (Batch 5): `R10` Sensitivity/Swap Sweeps + `R11` Track B Swap-Controlled Audit.
- Stage 10: Triple Fact-Check, Final NeurIPS Red-Team Review, Final `paper.pdf`, GitHub Pages & HF Release.

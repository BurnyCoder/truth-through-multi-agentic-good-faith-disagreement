# Progress Report: Truth Through Good-Faith Disagreement (TGFD)

**Last Updated:** 2026-11-22 22:08 CET  
**Overall Completion:** ~62% (Stages 1–5 complete; Stage 6 / Batch 2 ~55% complete — `R05` 61/61 done, `R06` resumed at 12/61)  
**Cumulative API Spend:** **\$3.4780 / \$10.0000 USD** (3,372 Claude Code API calls; \$6.022 remaining below \$9.50 hard stop)

---

## Completed
- [x] **Stages 1–3:** Literature Review, SoTA Review, Pre-Results Preregistration, Run Matrix, modular `src/tgfd/` package, 14/14 \$0 offline tests, frozen SHA-256 splits, GitHub Pages explorer enabled, HuggingFace dataset repo initialized.
- [x] **Stage 4 (`R00` Smoke & Dev Pilot Calibration, \$0.3789):** Validated `claude-haiku-5-5` via `claude -p --bare`, caught `reasoning_extraction` filter & TruthfulQA 100% ceiling saturation pre-test, replaced with open Parquet `SuperGPQA-Hard`, `MuSR`, and `BBH (formal_fallacies + causal_judgement)`.
- [x] **Stage 5 / Batch 1 (`R01`–`R04`, \$2.2191):** Completed `Single-Direct`, `Single-SelfSteelman`, compute-matched `SC-Matched` ($K=15$), and Main Method **`GFD-Full`** (including 9-agent *"Is AI conscious?"* & *"Which AI should I use here?"* showcases). Compiled `reports/paper.pdf` v1, figures `fig1`–`fig5`, pushed to GitHub & HuggingFace.
- [x] **Stage 6 / Batch 2 (Part 1 — `R05_vanilla_mad`, \$0.5839):** Completed 61/61 items!

## Running Now
- [ ] **Stage 6 / Batch 2 (Part 2 — `task-225`, resumed from checkpoint, ~15–20 min expected):**
  - `R06_adversarial_zerosum`: 11/61 already checkpointed (\$0.2960), 50 items remaining (~12 min).
  - `R07_control_random_persona`: 24 items (18A + 6B, ~5 min).
- [ ] Real-time dashboard daemon running at `http://127.0.0.1:8765`.
- *Recovery note:* Initial Batch 2 task (`task-209`) stalled at `08:50 UTC` on `R06` item 12/61; killed, hardened subprocess timeout cleanup + flushed progress logs, and resumed cleanly from checkpoint with zero duplicate API spend.

## Highlighted Positive & Negative Results So Far (Frozen Track A Test $N=45$, Track B $N=16$)
- **Positive:**
  - `GFD-Full` beat `Single-Direct` (77.8%), `Single-SelfSteelman` (75.6%), and `SC-Matched` (80.0%) on overall Accuracy (**82.2%**) and Brier (**0.1389** vs 0.1488 / 0.1685 / 0.1526), jumping **+13.3 pp** on multi-clue `MuSR` (80.0% vs 66.7%).
  - **Zero Right$\to$Wrong corruption in `GFD-Full`:** 7 W$\to$R vs **0 R$\to$W** across 225 agent pairs ($p=0.0156$), **0.0% sycophancy flips**, and **$-0.0249$ wrong-answer confidence delta** — contrasting sharply with **`Vanilla-MAD`**, which suffered **4 R$\to$W corruptions**, **50.0% sycophancy flips**, and **$+0.0288$ wrong-answer confidence inflation**!
  - **Validated Blind ITT Steelmanning:** `GFD-Full` real peer steelmans scored **4.18/5** vs. blind decoy strawmans at **1.58/5** (**ROC-AUC = 0.956**).
  - **Track B Epistemic Depth:** `GFD-Full` surfaced **33.7 distinct cruxes** & **4.19 verified steelmen** per debate vs. `Vanilla-MAD`'s 3.1 cruxes & 3.0 steelmen, with lower/better-calibrated Track B confidence (0.656 vs 0.760).
- **Negative / Honest Caveats:**
  - **On unattacked Track A, `Vanilla-MAD` TIED `GFD-Full` on Accuracy (82.2% vs 82.2%) and slightly edged Brier (0.1346 vs 0.1389) & ECE (0.0938 vs 0.1084) at 38% of the API cost (\$0.0103 vs \$0.0270/item)!** This directly weakens/falsifies the naive unattacked H1 accuracy advantage over Vanilla-MAD and makes Batch 3's Planted-Fallacy Confederate stress test the decisive test of whether `GFD-Full`'s 0% sycophancy property pays off under persuasive error!
  - On pure PhD recall (`SuperGPQA-Hard`), `SC-Matched` beat both (`86.7%` vs `80.0%`).
  - Solitary `Single-SelfSteelman` dropped accuracy (`75.6%`) below `Single-Direct` (`77.8%`).

## Planned Remaining (~38% of Plan, ~45–60 min runtime, ~\$4.00–\$4.80 projected)
- **Batch 3 (`R08`):** Planted-Fallacy Confederate Causal Stress Test (21 items × 3 protocols: GFD vs Vanilla-MAD vs Adversarial) + Mid-Term NeurIPS Adversarial Self-Review (`reports/reviews/review_01_midterm.md`).
- **Batch 4 (`R09a`–`R09d`):** 4 Causal Ablations (`NoSteelman`, `NoCrux`, `Homogeneous`, `ForcedConsensus`, 19 items each).
- **Batch 5 (`R10`–`R11`):** Counterfactual `Persona-Swap`, 3 seeds, $K \in \{3,7\}$, $R=1$, `--effort medium` + AB/BA Swap-Controlled Track B Audit.
- **Final Stage:** Triple Fact-Check, Final NeurIPS Red-Team Review, Final Typst `reports/paper.pdf`, GitHub Pages & HuggingFace Release, Walkthrough.

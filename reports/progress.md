# Progress Report: Truth Through Good-Faith Disagreement (TGFD)

**Last Updated:** 2026-11-23 00:18 CET  
**Overall Completion:** **100% COMPLETE** (All 10 Stages & 26 Experimental Runs Finished!)  
**Final Cumulative API Spend:** **\$9.1761 / \$10.0000 USD** (7,973 Claude Code API calls; **\$0.324 below \$9.50 hard stop, \$0.824 under \$10.00 cap**)

---

## All Stages Completed
- [x] **Stages 1–2:** Fact-checked Literature Review, SoTA Review, Pre-Results Preregistration (`2ce78b9`), Planned Run Matrix.
- [x] **Stage 3:** Modular `src/tgfd/` package, 14/14 \$0 offline tests, frozen SHA-256 splits, live FastAPI dashboard, GitHub Pages explorer (`b7f94c4`).
- [x] **Stage 4 (`R00`):** Smoke test + Dev Pilot Calibration (\$0.3789); resolved Claude 5.5 `reasoning_extraction` filter & replaced saturated TruthfulQA-MC1 pre-test (`47f9cce`).
- [x] **Stage 5 (Batch 1 `R01`–`R04`):** Main `GFD-Full` + `Single-Direct`, `Single-SelfSteelman`, `SC-Matched` (`7e12232`).
- [x] **Stage 6 (Batch 2 `R05`–`R07`):** `Vanilla-MAD`, `Adversarial-ZeroSum`, `Control-RandomPersona` (`f53fb37`).
- [x] **Stage 7 (Batch 3 `R08` + Mid-Term NeurIPS Review):** Caught Haiku 5.5 LLM-confederate refusal (6.7%–13.3% compliance), logged [review_01_midterm.md](reviews/review_01_midterm.md), implemented 100%-compliance `R08b` (`9a1d9a9`).
- [x] **Stage 8 (Batch 4 `R08b` + `R09a`–`R09d`):** 100%-compliance 3-on-3 synthetic-confederate stress test + all 4 causal ablations (`5945ffe`).
- [x] **Stage 9 (Batch 5 `R10` + `R11`):** 7 counterfactual/sensitivity sweeps (`PersonaSwap`, 3 seeds, $K \in \{3,7\}$, $R=1$, `--effort medium`) + AB/BA swap-controlled Track B audit.
- [x] **Stage 10 (Final Release):** Triple fact-check, Final NeurIPS Red-Team Review ([review_02_final_neurips.md](reviews/review_02_final_neurips.md)), 6 publication figures (`fig1`–`fig6`), final compiled [paper.pdf](paper.pdf), [summary.md](summary.md), updated [README.md](../README.md), GitHub Pages & HuggingFace release.

## Final Positive & Negative Headline Summary
- **Positive:** `0/183` GFD-family Track A debates (`0/870` agent transitions) suffered Right$\to$Wrong corruption vs. `17/150` (`19/660`) in non-GFD debates (item-clustered Fisher $p=7.64 \times 10^{-7}$; paired $N=45$ McNemar vs Adversarial $p=0.0156$); blind ITT decoy ROC-AUC = `0.956` (collapsing to `0.369` with +87% Brier error when Steelman Gate is ablated in `R09a`); `GFD-Full` won paired Brier against all 4 ablations and `RandomPersona`, won `MuSR` by +13.3 pp, and won `R11` swap-controlled Track B audits `16–0` (Single), `14–0` (Vanilla-MAD), and `9–1` Steelman Fairness (Adversarial, $p=0.0215$).
- **Negative / Falsified:** On clean unattacked Track A, all 3 debates tied at `82.2%` (`Vanilla-MAD` edged Brier `0.1346` vs `0.1389` at 38% cost -> H1 null/inconclusive); **H3 falsified** on Haiku 5.5 (`Adversarial` ECE `0.064` vs `GFD` `0.108` due to GFD mild underconfidence); `SC-Matched` won pure PhD recall (`SuperGPQA-Hard` 86.7% vs 80.0%); `Single-SelfSteelman` dropped accuracy (`75.6%`); initial `R08` LLM-confederate failed manipulation check.

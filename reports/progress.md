# Progress Report: Truth Through Good-Faith Disagreement (TGFD)

**Last Updated:** 2026-11-23  
**Overall Completion:** **100% COMPLETE + INDEPENDENTLY AUDITED & REMEDIATED**  
**Final Cumulative API Spend (`results/budget_ledger.json`):** **\$9.1980 / \$10.0000 USD** (**7,991** total Claude Code calls = **7,973** experimental `R00`–`R11` calls [\$9.1761] + **18** standalone `custom_ask` CLI calls [\$0.0219]; **\$0.302 below \$9.50 hard stop**)

---

## All Stages Completed
- [x] **Stages 1–2:** Literature Review, SoTA Review, Pre-Results Preregistration (`2ce78b9`), Planned Run Matrix.
- [x] **Stage 3:** Modular `src/tgfd/` package, \$0 offline unit tests, frozen SHA-256 splits, live FastAPI dashboard, GitHub Pages explorer (`b7f94c4`).
- [x] **Stage 4 (`R00`):** Smoke test + Dev Pilot Calibration (\$0.3789); resolved Claude 5.5 `reasoning_extraction` filter & replaced saturated TruthfulQA-MC1 pre-test (`47f9cce`).
- [x] **Stages 5–9 (`R01`–`R11` + `R08b`):** Executed all 26 experimental runs across Track A ($N=45$), Track B ($N=16$), controls, interventions, ablations, sensitivity sweeps, and AB/BA swap audits.
- [x] **Stage 11 (Independent Scientific Audit & Full Remediation — 2026-11-23, \$0.00 API cost):** Conducted a fully independent audit ([review_03_independent_audit.md](reviews/review_03_independent_audit.md)) without relying on earlier reviews, fixing:
  - Proper Brier (1950) multiclass Brier scoring alongside Top-1 binary Brier (`metrics.py`, `stats.py`, `export_web.py`, 17/17 tests).
  - Strict preregistered H1–H6 evaluation (`H1`, `H2`, `H3`, `H5` **FALSIFIED**; `H4` **CONFOUNDED / NOT SUPPORTED**; `H6` **INCONCLUSIVE / UNTESTABLE**).
  - Elimination of pseudoreplicated `0/183 vs 17/150` Fisher test in favor of unique-item ($N=45$) paired McNemar & Wilcoxon tests, with full disclosure of `R06` contrarian-role, `R09a` placeholder, `R09b` 3-flag, `R10` ceiling-saturation, and `R11` length/schema confounds.
  - Web-verified citation fixes (`Ferreira et al. 2026`, `Mellers et al. 2001`, `Clark & Tetlock 2023`, `Sabien 2017`, `Brier 1950`, `Gneiting & Raftery 2007`, `Hurlbert 1984`, `SuperGPQA`, `MuSR`, `MMLU-Pro`).
  - Rebuilt all 6 graph-crime-free figures, recompiled `paper.pdf`, and synchronized `README.md`, `summary.md`, `experiments/`, and `docs/`.

## Final Audited Headline Summary
- **Confirmatory Verdicts:** **H1, H2, H3, and H5 were falsified** under strict preregistered rules; **H4 was confounded and unsupported on Track A** (`80/80` `'Omitted in ablation'` ITT placeholders + `sg_90566da05b` Top-1 Brier artifact reversed by multiclass Brier); **H6 was untestable** on minority survival (`0/1` vs `0/0`) and null on Track A.
- **Verified Process & Exploratory Signals:** Blind ITT reliably separated real peer steelmans (`4.18/5`) from decoy strawmans (`1.58/5`, AUC `0.956`); zero GFD-family agents flipped Right$\to$Wrong across all 15 runs (`0/45` unique items vs. `4/45` matched `Vanilla-MAD` [$p=0.125$, NS] and `8/45` `Adversarial-ZeroSum` [$p=0.0078$, contrarian-role confounded]); exploratory `MuSR` lift (+13.3 pp); and `R11` swap-controlled Track B wins over length-matched `Vanilla-MAD` (`14–0` overall, Holm $p=0.0004$; `15–0` calibration).

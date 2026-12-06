# Experiment 06: Independent Audit Re-analyses (`audit_06`) and Balanced Re-judging (`R11b`)

**Date:** 2026-12-06 · **Status:** complete · **Spend:** $0.0235 (R11b only; every other analysis reuses existing logs) · **Type:** post-hoc, not preregistered
**Code:**
- `src/tgfd/eval/audit.py` (re-analyses);
- `src/tgfd/protocols/engine.py::format_audit_candidate` (balanced formatter);
- `src/tgfd/cli.py --stage r11b`;
- `src/tgfd/eval/tables.py` (generated tables).

**Tests:** `tests/test_audit.py`, `tests/test_tables.py`, `tests/test_claims.py`, `tests/test_metrics_stats.py`.
**Outputs:**
- `results/summary_metrics.json` → `audit_06`, `swap_audits_r11b`, `hypotheses[*].literal_rule_outcome` / `validity_note`;
- `results/runs/R11b_track_b_balanced_audit/`;
- `reports/generated/`;
- Figure 7.

## Why
An independent audit ([review_06](../../reviews/review_06_independent_audit.md)) re-derived every claim from raw logs and found four places where a headline claim rested on an untested assumption:
1. the protocols use different aggregation rules;
2. the R11 judge inputs were "length-matched" by truncation;
3. "zero right→wrong flips" had no base rate;
4. the H2/H3 verdicts had not been checked against the literal preregistered rules and the frozen estimator.

## What was run

| Analysis | Method | Data |
|---|---|---|
| Literal §2 verdicts | Exact preregistered rule per hypothesis; H3 uses `ece_prereg_frozen` (commit `b7f94c4` estimator) | Existing bundle metrics |
| ECE estimator table | Frozen, Guo right-closed, exact left-closed, $\text{ECE}^{\text{EM}}_{\text{BIN}}$, $\text{ECE}_{\text{sweep}}$ ($L_1$, $\ell_2$), plus untied variants and credence granularity | `items.jsonl` |
| Common aggregator | Vanilla-MAD rule (final-round plurality, ties by mean credence; confidence = mean winner credence) applied to every multi-round run; exact McNemar and Wilcoxon vs Vanilla-MAD on the same 45 items | `round_trajectories` |
| Answer mobility | Round 0 → final answer changes per (item, non-confederate agent); Fisher exact on change rate and R→W share | `round_trajectories` |
| R11 composition | Raw candidate length; which of Headline / Summary / Steelmen / Cruxes / Conditional Advice / Minority Dissent survive a 1,600-character cut vs the balanced formatter | Track B `items.jsonl` |
| **R11b** | Same AB/BA swap-controlled Haiku 5.5 judge and same candidates as R11. `format_mode="balanced"` water-fills one 1,600-character budget across sections (max-min fair), so every section survives. GFD vs Vanilla-MAD and GFD vs Adversarial-ZeroSum, N=16 each | New: 64 judge calls |
| Token accounting | Track A only, from `budget_events.jsonl`; spawn calls attributed to their item | Ledger events |
| Scenario clusters | MuSR items grouped by sorted answer choices (= scenario); cluster bootstrap (10,000 resamples) for the H1 contrasts | Test split |
| R08 manipulation check | Confederate's Round-0 answer equals the planted wrong option? | R08 `items.jsonl` |

## Results
All numbers are generated (README "Audit-06" section, `reports/generated/*.md`).

- **H3:** frozen ECE GFD 0.1084 vs Adversarial 0.0640, so the literal rule gives FALSIFIED. Five of six estimators agree; Guo right-closed (0.1067 vs 0.1204) is the exception. 20/45 GFD credences sit on 0.1 bin edges.
- **H2:** the R08 confederates complied at Round 0 on 1/15 (GFD), 1/15 (Vanilla) and 2/15 (Adversarial) Track A items. The falsifying clause therefore lacks construct validity, while the NCR clause passed its bootstrap test.
- **Aggregation:**
  - GFD logged 82.2%; under the majority rule it would score 86.7%. Its 2 overrides were both right→wrong (`musr_mm_0152`, `sg_90566da05b`).
  - Majority-GFD vs Vanilla-MAD: McNemar 2:0, p=0.5. Top-1 Brier is worse under the majority rule (Wilcoxon p=0.017).
  - Adversarial: 82.2% → 80.0% (3 overrides: 1 R→W, 2 W→R).
- **Mobility:**
  - GFD 9/225 changed (7 W→R, 0 R→W); Vanilla 19/225 (13/4); Adversarial 18/225 (8/8).
  - Fisher tests vs GFD: change rate p=0.077 (Vanilla) and 0.111 (Adversarial); R→W share p=0.283 and 0.052.
- **R11 composition:**
  - Raw lengths: GFD 3,828, Vanilla 2,603, Adversarial 3,509 characters.
  - Cruxes reached the judge in GFD 0/16, Vanilla 12/16, Adversarial 0/16.
  - With the balanced formatter, every section survives in 16/16 for each protocol (inputs of 1,596–1,600 characters, verified on the logged `judge_input_a/b`).
- **R11b:**
  - GFD vs Vanilla: 14–0 overall, 14–0 steelman fairness, 15–0 crux clarity, 12–0 calibration (Holm m=8 p ≤ 0.0024).
  - GFD vs Adversarial: 6–1 overall with 9 position flips (Holm p ≥ 0.156; picks A:B 7:22).
- **Tokens (Track A, per item):** GFD 18.0 calls / 133,353 tokens / $0.02702; Vanilla 15.0 / 49,054 / $0.01029; SC-Matched 15.0 / 48,993 / $0.01159. GFD/Vanilla ratios: 2.63× USD, 2.72× tokens.
- **Clusters:** 45 items fall into 41 clusters, and the cluster CIs are essentially equal to the item CIs.
- **Regression and determinism:**
  - No previously reported metric changed: the diff against the pre-audit `summary_metrics.json` shows only additions, the budget and the H2/H3 evidence text.
  - Two consecutive `tgfd analyze` runs are identical apart from `generated_at`.

## Interpretation
- The Track A negative result is robust.
- The Track B preference for GFD over Vanilla-MAD survives the input repair, but it is still a single same-family judge on 16 questions.
- The process signals ("zero R→W", ITT) do not distinguish GFD from controls or from inertia.

## Hyperparameters and choices
- **R11b budget.** It kept the 1,600-character budget so that only *composition*, not length, changed relative to R11.
- **Per-section caps.** Max 4 steelmen, 4 cruxes and 3 advice items, mirroring the legacy section order.
- **Water-filling.** Water-filling is used so short sections keep everything and long sections share the remainder equally.
- **Cluster bootstrap.** 10,000 resamples with seed 0, the same as the existing item bootstrap.

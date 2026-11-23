# Learnings — Experiment 02 (Batch 2: `R05`–`R07`)

**Date:** 2026-11-22 *(Audited & Corrected: 2026-11-23)*

1. **Irrelevant Personas Matched Epistemic Personas Within 95% CIs (Falsifying H5):**
   - `Control-RandomPersona` (sourdough baker, cellist, horologist) following GFD rules posted **0 Right$\to$Wrong flips** (`8 W->R, 0 R->W`), **0.997 ITT AUC**, identical Track A accuracy (`83.3%`), nearly identical paired ECE (`0.1794` vs `0.1706`), better proper multiclass Brier (`0.1965` vs `0.2219`), and identical $K=5$ Track B cruxes (`32.6` vs `32.6`). Only Track B verified steelmen count (`4.50` vs `3.33`) separated them. This directly corroborates Ferreira et al. ([arXiv:2609.35875](https://arxiv.org/abs/2609.35875)).
2. **Why Hypothesis H3 Was Falsified on Haiku 5.5:**
   - `Adversarial-ZeroSum` achieved lower ECE (`0.0640` vs `0.1084`) because `GFD-Full` was mildly underconfident (`0.730` mean confidence on `82.2%` accuracy). On preregistered item-level wrong-answer credence shift, `Vanilla-MAD` (`+0.0388`)—not `Adversarial-ZeroSum` (`-0.0030`)—inflated confidence on wrong items, while `GFD-Full` reduced it (`-0.0388`).
3. **Contrarian Role Confound in `Adversarial-ZeroSum`:**
   - Inspecting the 8 R$\to$W flips in `R06` revealed that **7/8** came from `challenger_beta` and `skeptic_gamma` obeying assigned counter-thesis system prompts while lowering credence (`0.78 -> 0.20`, `0.80 -> 0.10`). Thus `R06`'s R$\to$W churn cannot be cleanly attributed to generic adversarial persuasion alone.
4. **Engineering Learning — Windows Async Subprocess Pipe Recovery & Exact Retry Cost:**
   - During Batch 2 execution, a Windows `claude.exe` pipe stalled after `R05` (61/61) and `R06` (11/61). Completed items in `items.jsonl` were preserved cleanly, while the interrupted in-flight `R06` item had already billed **\$0.0915 (13 calls)** to `budget_events.jsonl` (`\$1.2377` billed vs. `\$1.1462` in completed `R06/items.jsonl`) and left duplicate pre-crash turns in `R06/turns.jsonl`. Guarding `proc.wait()` with `asyncio.wait_for(..., timeout=5.0)` resolved subsequent stalls.

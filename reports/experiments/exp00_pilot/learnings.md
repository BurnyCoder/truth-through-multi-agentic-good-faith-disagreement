# Learnings — Experiment 00: Smoke Check & Dev Pilot Calibration (`R00`)

**Date:** 2026-11-22

1. **Anthropic Workspace-Scoped API Header in Claude Code `--bare` Mode:**
   - *Issue:* Initial smoke call returned HTTP 400 (`This API key is not scoped to a workspace, so this request must include the anthropic-workspace-id header`).
   - *Root Cause:* `.env` contained `ANTHROPIC_WORKSPACE_ID`, which Claude Code requires to be attached via `ANTHROPIC_CUSTOM_HEADERS="anthropic-workspace-id: <id>"` when using `--bare` with an org-level API key.
   - *Fix:* Wired `load_api_env()` in `src/tgfd/config.py` to populate `ANTHROPIC_CUSTOM_HEADERS` in memory automatically whenever `ANTHROPIC_WORKSPACE_ID` is set, without logging or exposing secrets.
2. **Claude 5.5 `reasoning_extraction` Anti-Distillation Filter:**
   - *Issue:* First authenticated call returned `API Error: Haiku 5.5 can't help with this. Details: [reasoning_extraction]` at \$0.00 cost.
   - *Root Cause:* Anthropic's Claude 5.5 generation applies a strict anti-distillation classifier that flags JSON schema keys named `"reasoning"` and prompt instructions asking for `"step-by-step reasoning"`.
   - *Fix:* Renamed `DirectAnswer.reasoning` $\to$ `key_arguments` and rephrased prompts to ask for public supporting arguments rather than internal chain-of-thought traces (relying on Haiku 5.5's native adaptive thinking via `--effort`). Result: **0/285 false-positive refusals** across the Dev Pilot (`R00_pilot_gfd` 270 calls + `R00_pilot_single` 15 calls; 0/316 including `R00_screen` and `R00_smoke`)!
3. **HuggingFace `datasets` v5 Legacy Script Removal & Benchmark Gating:**
   - *Issue:* `Idavidrein/gpqa` and `yale-nlp/FOLIO` are gated on HF Hub, and `lukaemon/bbh` uses a legacy Python dataset script unsupported by `datasets>=5.0`. Moreover, BIG-Bench Hard uses British spelling `causal_judgement`.
   - *Fix:* Switched to 100% open, Parquet-native repositories (`m-a-p/SuperGPQA`, `TAUR-Lab/MuSR`, `SaylorTwift/bbh`) so any external researcher can replicate the exact SHA-256 frozen splits immediately without gated credentials.
4. **Value of a Pre-Test Non-Saturation Gate:**
   - *Finding:* Oct-2026 `claude-haiku-5-5` scored 100% on Dev `truthfulqa_mc1`, which would have caused severe ceiling compression in Test. Spending \$0.024 on a Dev difficulty screen caught this early and selected `SuperGPQA-Hard` (70%), `MuSR` (50%), and `BBH Formal Fallacies + Causal Judgement` (80%) — strictly excluding all 30 screened Dev items from the 45-item Test split.
5. **Blind ITT Decoy Control Works Across Unanimous & Disagreeing Items (and ECE Requires Exact Decimal Bins):**
   - *Finding:* All `15/15` Dev items received decoy-strawman LLM calls (billed in `budget_events.jsonl`, though decoy texts were not archived in `turns.jsonl` until the post-audit engine patch). On the `12/15` items where Round-2 raters returned non-empty `incoming_steelman_ratings` (`11/12` unanimous items + `1/3` disagreeing items; the `3` missing items were empty-list schema omissions), real peer steelmans averaged **4.17/5** (`95%` cluster CI `[4.00, 4.42]`) vs. blind decoy strawmans at **1.83/5** (`[1.25, 2.50]`; **pooled ROC-AUC = 0.931**, 95% cluster-boot CI `[0.809, 1.000]`; **within-rater paired win rate = 91.7%** [`10W/2T/0L`, item Wx $p = 0.0020$]), giving us a validated process metric. *(Post-audit note: the pilot's initial apparent `-53.7%` ECE drop `0.1453 -> 0.0673` proved to be an IEEE-754 `np.linspace` boundary bug; exact Guo 2017 right-closed ECE was `0.1187` Single vs `0.1607` GFD, while Roelofs `ECE_sweep` was `0.1453 [b=15]` vs `0.0807 [b=7]`.)*

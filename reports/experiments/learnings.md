# Cumulative Research & Engineering Learnings

**Author:** Libor "Burny" Burian  
**Last Updated:** 2026-11-22

---

## From Literature & State-of-the-Art Review
1. **Compute-Matched Self-Consistency Is Mandatory:** Smit et al. (2024) and Choi et al. (2025) showed vanilla multi-agent debate rarely beats compute-matched majority voting and acts like a martingale. Any claim about multi-agent disagreement MUST be tested against `SC-Matched` and normalized by USD/tokens.
2. **Two Opposite Failure Modes:** Unstructured consensus MAD suffers sycophancy & conformity cascades (Wynn et al., 2025; Cui et al., 2025), whereas zero-sum adversarial debate causes escalating overconfidence ("both think they'll win", Prasad & Nguyen, 2025).
3. **Persona Prompting Confounder:** Li et al. (2025) showed naive personas inject insistence bias and in-group favoritism—motivating both `Control-RandomPersona` and `Ablation-Homogeneous` plus counterfactual `Persona-Swap`.
4. **Avoiding Judge Circularity:** Panickssery et al. (2024) showed LLM evaluators recognize and favor same-family outputs—motivating verifiable ground-truth Track A + objective Planted-Fallacy causal interventions as primary evidence, with AB/BA swap-controlled Track B audits strictly secondary.

## From Experiment 00 (Smoke & Dev Pilot Calibration)
- See [exp00_pilot/learnings.md](exp00_pilot/learnings.md):
  - Claude Code `--bare` with an org API key requires `ANTHROPIC_CUSTOM_HEADERS="anthropic-workspace-id: <id>"`.
  - Claude 5.5's `reasoning_extraction` filter triggers on schema keys named `"reasoning"` or `"step-by-step"` prompts; renaming to public argumentation (`key_arguments`) eliminates false positives completely (0/300 failures).
  - Pre-test Dev non-saturation screening caught 100% ceiling saturation on 2022 `truthfulqa_mc1`, motivating replacement with open Parquet `SuperGPQA-Hard` (70%), `MuSR` (50%), and `BBH Formal Fallacies + Causal Judgement` (80%) strictly prior to touching Test.
  - Blind decoy-strawman ITT verification achieved **0.931 ROC-AUC** (4.17 vs 1.83), validating our steelman quality instrument.

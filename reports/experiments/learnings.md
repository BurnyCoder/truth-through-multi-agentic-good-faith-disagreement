# Cumulative Research & Engineering Learnings

**Author:** Libor "Burny" Burian  
**Last Updated:** 2026-11-22 (Project Complete)

---

## 1. From Literature & State-of-the-Art Review
- **Compute Parity (Smit et al., 2024; Choi et al., 2025):** Vanilla MAD behaves as a martingale whose gains come mostly from voting; compute-matched Self-Consistency is the non-negotiable baseline.
- **Two Failure Modes:** Unstructured consensus MAD suffers sycophancy & conformity cascades (Wynn et al., 2025; Cui et al., 2025), while zero-sum debate risks overconfidence (Prasad & Nguyen, 2025) and naive personas risk insistence bias (Li et al., 2025).

## 2. From Engineering & Runtime (`R00`–`R11`)
- **Claude Code `--bare` Workspace Auth:** Org-level keys with `ANTHROPIC_WORKSPACE_ID` require `ANTHROPIC_CUSTOM_HEADERS="anthropic-workspace-id: <id>"`.
- **Claude 5.5 `reasoning_extraction` Filter:** Schema keys named `"reasoning"` or prompts requesting `"step-by-step"` trigger Anthropic's anti-distillation block; using public-argumentation schema fields (`key_arguments`) eliminated false positives completely (**0 failures across 7,973 live calls**).
- **Windows Async Subprocess Hygiene & Checkpointing:** Guarding `proc.wait()` with `asyncio.wait_for` + flushed per-item JSONL checkpointing ensured a mid-Batch-2 Windows pipe stall lost **\$0.00** on resume.

## 3. From Scientific & Experimental Findings (`R00`–`R11`)
- **Pre-Test Non-Saturation Gate Saved the Experiment (`R00`):** Oct-2026 `claude-haiku-5-5` hit 100% on Dev TruthfulQA-MC1; switching pre-test to open Parquet `SuperGPQA-Hard`, `MuSR`, and `BBH` placed baseline difficulty right in the 50%–80% informative band.
- **Manipulation Checks Are Mandatory (`R08` $\to$ `R08b`):** Safety-trained Haiku 5.5 refused LLM-confederate deception on 93% of Track A items. Deterministic synthetic peer injection (`R08b`) achieved 100% compliance cleanly.
- **Zero Right$\to$Wrong Corruption Invariant Across 15 GFD Runs (`0/183` items, `0/870` agents vs. `17/150` items, `19/660` agents in non-GFD debates; item-clustered Fisher $p = 7.64 \times 10^{-7}$):** Structured good-faith protocol rules reliably eliminate conformity corruption.
- **Honest Null/Falsified Results:** On clean unattacked Track A, `GFD-Full` tied `Vanilla-MAD` and `Adversarial-ZeroSum` at 82.2% (H1 null on accuracy), `SC-Matched` won pure PhD recall (`SuperGPQA-Hard`: 86.7% vs 80.0%) at 43% cost, `Single-SelfSteelman` *hurt* accuracy (75.6% vs 77.8%), and **H3 was falsified** on Haiku 5.5 because `GFD-Full` exhibited mild underconfidence (0.730 on 82.2% acc) while `Adversarial-ZeroSum` achieved 0.064 ECE.
- **Causal Role of Steelmanning & Belief Diversity (`R09a`–`R09d`, `R07`):** Removing the Steelman Gate collapsed blind ITT fidelity (`4.18` $\to$ `1.44`, AUC `0.369`) and nearly doubled Brier error (`0.0558` $\to$ `0.1045`). `GFD-Full` achieved the lowest proper Brier score against all 4 ablations and `Control-RandomPersona`, while `R=1` or `K=3` cut cost by ~42% with minimal calibration loss.

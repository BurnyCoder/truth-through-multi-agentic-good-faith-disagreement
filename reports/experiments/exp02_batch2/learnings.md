# Learnings — Experiment 02 (Batch 2: `R05`–`R07`)

**Date:** 2026-11-22

1. **Protocol Rules vs. Persona Labels (Unexpected Control Insight):**
   - `Control-RandomPersona` (sourdough baker, cellist, horologist) following the full GFD rules still posted **0 Right$\to$Wrong corruptions** (8 W$\to$R, 0 R$\to$W) and **0.997 ITT ROC-AUC**, tying `GFD-Full` on 18-item accuracy (83.3%). This proves the anti-corruption effect comes primarily from the *dialectical protocol rules* (Round 0 falsification anchoring + steelmanning + anti-sycophancy), while *relevant epistemic personas* contribute primarily to calibration (`Brier 0.0746` vs `0.0874`, `ECE 0.108` vs `0.179`) and richer Track B steelman coverage (`4.19` vs `3.33`).
2. **Why Hypothesis H3 Was Falsified on Haiku 5.5:**
   - Earlier literature (Prasad & Nguyen, 2025) observed escalating overconfidence in zero-sum debates on older LLMs. On Oct-2026 `claude-haiku-5-5`, our Adversarial Judge stayed surprisingly calibrated (`ECE 0.064`, wrong-answer conf delta `-0.048`), while `GFD-Full` erred toward *underconfidence* (`0.730` mean confidence on `82.2%` accuracy), inflating symmetric ECE (`0.108`). Meanwhile, `Vanilla-MAD`—NOT `Adversarial-ZeroSum`—was the protocol that actually inflated wrong-answer confidence (`+0.0288`) and Track B confidence (`0.760`)!
3. **Adversarial-ZeroSum Exhibits Exact Martingale Churn:**
   - Although the Adversarial Judge rescued final accuracy to 82.2%, the debaters themselves suffered **8 W$\to$R and 8 R$\to$W** (exact **0.00 pp NCR**)—twice the corruption of `Vanilla-MAD` (4 R$\to$W) and infinitely worse than `GFD-Full` (0 R$\to$W).
4. **Engineering Learning — Windows Async Subprocess Pipe Recovery:**
   - During initial Batch 2 execution (`task-209`), a Windows `claude.exe` pipe stalled silently after `R05` (61/61) and `R06` (11/61). Because every completed item was atomically flushed to `items.jsonl`, zero spend was lost on resume. Guarding `proc.wait()` with `asyncio.wait_for(..., timeout=5.0)` and adding `flush=True` per-item logging + a 25-minute watchdog timer resolved silent stalls cleanly.

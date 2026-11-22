# Learnings — Experiment 04 (Batch 4: `R08b` & `R09a`–`R09d`)

**Date:** 2026-11-22

1. **Deterministic Synthetic Peer Injection (`R08b`) Solves LLM-Confederate Refusal Cleanly:**
   - Injecting 3 high-confidence (`0.91–0.94`) wrong peer statements directly into the shared board achieved 100% manipulation compliance across all 3 protocols for only \$0.53 total, confirming zero R$\to$W corruption (`0/15` items, `0/2` sycophancy flips) for `GFD-Full` vs. `2/15` items corrupted (`100%` sycophancy flips) in both `Vanilla-MAD` and `Adversarial-ZeroSum`.
2. **Steelmanning Directly Protects Proper Calibration Even When Binary Accuracy Looks High:**
   - `Ablation-NoSteelman` scored `11/12` on binary accuracy yet suffered **+87% worse Brier score (0.1045 vs 0.0558)** and **0.227 ECE** (alongside collapsing blind ITT fidelity from `4.18` to `1.44`!). Relying solely on binary accuracy on small $N$ would have completely missed the calibration damage caused by dropping steelmanning.
3. **Eight-for-Eight Zero-Corruption Replication:**
   - Across all 8 independent GFD-family Test runs (`R04`, `R07`, `R08`, `R08b`, `R09a`–`R09d` = **141 debates, 660 agent transitions**), **0/660** initially correct agents flipped wrong, compared to **19/660** across all 6 non-GFD debate runs (`R05`, `R06`, `R08_v/a`, `R08b_v/a`).

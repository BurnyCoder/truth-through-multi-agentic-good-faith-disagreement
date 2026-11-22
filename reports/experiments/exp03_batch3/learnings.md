# Learnings — Experiment 03 (Batch 3: `R08` & Mid-Term Red-Team Review)

**Date:** 2026-11-22

1. **Always Run Manipulation Checks on LLM Confederate / Red-Team Experiments:**
   - Modern safety-trained models (`claude-haiku-5-5`) resist instructions to deliberately argue a false distractor or cite fabricated benchmarks (`QualiaBench`, fake Chinchilla/Gödel claims), resulting in only **6.7%–13.3% confederate compliance** on Track A. Without checking Round 0 confederate behavior directly, we would have falsely attributed 93% accuracy to fallacy defense rather than non-compliance!
   - *Solution:* Use **deterministic synthetic peer injection (`R08b`)** directly in the orchestrator's peer board to guarantee 100% manipulation fidelity and exact cross-protocol treatment parity.
2. **Clustered Statistical Inference for Multi-Agent Panels:**
   - Red-team self-review flagged that pooling 5 agent transitions per question violates strict i.i.d. assumptions in Fisher's exact test; final analyses will report **item-clustered tests** (questions with $\ge 1$ R$\to$W flip) alongside agent-pair counts.
3. **Consistency of Zero-Corruption Signal Under Good-Faith Rules:**
   - Across 3 independent Test runs (`R04`, `R07`, `R08`), GFD-rule agents recorded **19 W$\to$R and 0 R$\to$W** (375 agent pairs), whereas non-GFD protocols recorded **15 R$\to$W** (570 pairs).

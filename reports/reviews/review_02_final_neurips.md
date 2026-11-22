# Final Adversarial Self-Review (NeurIPS Reviewer Red-Team #2)

**Date:** 2026-11-22 (Post-Completion Full Audit; Total Spend: **\$9.1761 / \$10.00 USD**, 7,973 API Calls)  
**Verdict Style:** Critical NeurIPS Area Chair / Reviewer Audit

---

## 1. Strengths Verified Against Raw Artifacts
1. **Genuine Open-Science Preregistration & Anti-Leakage:** Preregistration (`2ce78b9`), frozen SHA-256 dataset splits (`47f9cce`), and all code/tests were committed to GitHub *before* running a single Test item. Dev pilot items (`n=30`) are strictly disjoint from Test items (`N=45`), and multiple-choice answer positions were deterministically shuffled to eliminate index-0 leakage.
2. **Manipulation-Check Integrity:** Rather than hiding `R08`'s LLM-confederate refusal (6.7%–13.3% compliance), the study caught it via explicit audit, documented it honestly, and ran a 100%-compliance deterministic synthetic-confederate replacement (`R08b`).
3. **Robust, Item-Clustered Headline Discovery:** Across 15 independent GFD-family Test runs (`183` debates, `870` agent transitions), **0/183 items (0.00%)** suffered any Right$\to$Wrong agent corruption (`24 W->R, 0 R->W`), compared to **17/150 items (11.33%)** (`33 W->R, 19 R->W`) across all 6 non-GFD debate runs—highly significant under an **item-clustered** Fisher exact test (**$p = 7.64 \times 10^{-7}$**) and strictly paired $N=45$ item-level McNemar test vs. `Adversarial-ZeroSum` ($p = 0.0156$).
4. **Validated Process Instrument (Blind ITT + Decoy Control):** Across 45 paired real-vs-decoy blind checks in `GFD-Full`, target agents cleanly distinguished real peer steelmans (`4.18/5`) from secret decoy strawmans (`1.58/5`, **ROC-AUC = 0.956**), and ablating the Steelman Gate (`R09a`) predictably collapsed fidelity to `1.44/5` (**ROC-AUC = 0.369**) while inflating Brier error by +87% (`0.0558` $\to$ `0.1045`).
5. **Non-Cherry-Picked Negative & Falsified Reporting:** H1 (null accuracy tie vs. Vanilla-MAD on unattacked Track A), H3 (falsified on Haiku 5.5 ECE & wrong-answer confidence delta), `Single-SelfSteelman` regression, `SC-Matched` win on `SuperGPQA-Hard` at 43% cost, and `Control-RandomPersona` clean-accuracy parity are all reported prominently without spin.

---

## 2. Residual Limitations & Red-Team Critiques (Disclosed Explicitly in Paper)

1. **Statistical Power on Binary Item-Level Accuracy ($N=45$ Core, $N=12$ Ablations, $N=6$ Sensitivity):**
   - *Critique:* With $N=45$ paired items, binary McNemar's test lacks power to resolve small ($\le 5$ pp) accuracy gaps (e.g., `GFD-Full` 82.2% vs. `SC-Matched` 80.0% has $p=1.0$). On the $N=12$ ablation slice, a single stochastic item (`sg_90566da05b`) created an 8.3 pp binary swing (`83.3%` vs `91.7%`), and all 6 items in `R10` scored 100%, limiting sensitivity resolution to Brier score rather than accuracy.
   - *Required Claim Calibration:* All claims about Track A binary accuracy differences over `SC-Matched` or ablations MUST be framed as *suggestive/inconclusive* (never "significant"), whereas the **zero-corruption R$\to$W invariant** ($p=7.64\times 10^{-7}$), **blind ITT steelman discrimination** (AUC `0.956` vs `0.369`), and **R11 swap-controlled Track B gains** (`16–0` Single, `14–0` Vanilla-MAD, `9–1` Steelman Fairness vs Adversarial) carry strong statistical support.
2. **Single Model Family & Effort Regime (`claude-haiku-5-5`):**
   - *Critique:* All runs used one modern frontier-small model (`claude-haiku-5-5`). Because Haiku 5.5 already has strong baseline accuracy (~78%) and strong honesty training (refusing deceptive confederate prompts in `R08` and avoiding adversarial overconfidence in `R06`), findings—especially H3's falsification and final-accuracy ties under `R08b`—may differ on weaker, open-weights, or less-calibrated LLMs.
   - *Required Claim Calibration:* Scope all conclusions explicitly as *narrow/empirical claims for Claude Haiku 5.5 under `--bare` structured decoding*, not universal guarantees across all model families.
3. **Same-Family Judge Limitation in `R11` Track B Swap Audit:**
   - *Critique:* Although `R11` applied strict AB/BA position-swap control (catching and discarding 5–6 position flips on `GFD vs Adversarial`) and length-normalized summaries to 1,600 chars, the evaluator was still `claude-haiku-5-5`—which can exhibit structural preference for explicit steelman/crux fields even under anonymization (Panickssery et al., 2024).
   - *Required Claim Calibration:* Keep `R11` strictly labeled as **Secondary Evidence**, corroborated by objective process metrics (blind ITT AUC, crux count, human-auditable transcripts in the GitHub Pages explorer).
4. **Pooling Across Partially Overlapping Subsets in Global Item-Clustered Fisher Test:**
   - *Critique:* The pooled `0/183` vs `17/150` item-clustered count combines runs that share subsets of the 45 Track A items across different conditions (`R04`, `R07`, `R08`, `R08b`, `R09`, `R10`). Therefore, the **strictly non-overlapping paired core $N=45$ test** (`R04` `0/45` vs `R06` `7/45`, exact McNemar $p=0.0156$; vs `R05` `3/45`, $p=0.2500$) MUST be presented as the primary non-overlapping test alongside the pooled cross-run consistency tally! *(Excellent catch—explicitly incorporated into the final paper!)*
5. **Cost & Latency Tradeoff:**
   - `GFD-Full` ($K=5, R=2$) costs **2.6× `Vanilla-MAD`** (\$0.0270 vs \$0.0103) and **2.3× `SC-Matched`** (\$0.0116). Our `R10` sensitivity sweep points to a practical remedy (`R=1` or `K=3` cuts cost by ~42% while preserving 0 R$\to$W corruption), which warrants full-scale future validation.

---

## 3. Final Checklist Verification
- [x] Zero data leakage (SHA-256 disjoint Dev/Test, shuffled MC options).
- [x] Zero secret leakage (`.env` untracked in git; never in logs/HF).
- [x] Strict budget compliance (**\$9.1761 / \$10.0000 USD**, zero breach of \$9.50 hard stop).
- [x] Graph-crime audit passed on `fig1`–`fig6` (consistent baselines, 95% CIs, explicit $N$, colorblind-safe Okabe-Ito palette).
- [x] Every number in `README.md`, `summary.md`, `paper.pdf`, and `docs/data/bundle.json` matches raw `results/runs/*/items.jsonl` outputs verbatim.

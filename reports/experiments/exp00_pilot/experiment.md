# Experiment 00: Smoke Verification & Dev Pilot Calibration (`R00`)

**Date:** 2026-11-22  
**Model & Runtime:** Claude Code `v2.1.330` (`claude -p --bare --tools "" --output-format json --json-schema ...`) with `claude-haiku-5-5` (`--effort low`), Anthropic API billing  
**Total API Spend:** **\$0.3789 USD** (3.8% of \$10.00 ceiling; \$9.121 remaining below \$9.50 hard stop)  
**Split:** Strictly held-out Dev items only (0 Test items touched)

---

## 1. Objective
Validate live `claude-haiku-5-5` API integration, measure exact empirical cost per call/item via `total_cost_usd`, verify blind Ideological Turing Test (ITT) decoy discrimination works, and verify non-saturation (30%–80% baseline accuracy) across Track A benchmarks before touching the frozen Test split.

## 2. Quantitative Pilot Results (Dev Set, $n = 15$)

| Metric | `Pilot-Single-Direct` ($n=15$) | `Pilot-GFD-Full` ($n=15$) | Observation |
| :--- | :---: | :---: | :--- |
| Accuracy | 86.7% (13/15) | 86.7% (13/15) | Tied on saturated Dev slice (`truthfulqa_mc1` = 100%) |
| Brier Score ↓ | **0.0815** | 0.1039 | Lower on `mmlu_pro_stem` (0.067 vs 0.105), higher on `bbh` (0.209 vs 0.133) |
| ECE (10-bin) ↓ | 0.1453 | **0.0673** | **53.7% reduction in Expected Calibration Error** |
| Net Correction Rate (NCR) | — | **+4.0 pp** (3 W→R, 0 R→W) | Zero agents flipped from right to wrong across 75 agent pairs |
| Sycophancy Flip Rate ↓ | — | **0.0%** (0/2) | Resisted wrong majority pressure cleanly |
| Minority-Truth Survival ↑ | — | **100.0%** (1/1) | Minority correct prior won final synthesis |
| Wrong-Answer Conf Inflation ↓ | — | **-0.029** | Credence decreased slightly on wrong answers |
| Blind ITT Fidelity (Real / Decoy) | — | **4.17 / 1.83** (1–5) | Real 100% $\ge 4$ (0% strawman); Decoy 75% flagged strawman |
| Blind ITT Decoy ROC-AUC ↑ | — | **0.931** | Strong verification that Haiku 5.5 genuinely distinguishes steelmans from strawmans |
| Mean Cost / Item (USD) | \$0.000562 | \$0.023087 | ~18 calls/item including spawner, decoy, synthesizer |

## 3. Non-Saturation Screen on Harder Ungated Dev Benchmarks ($n = 30$ calls, \$0.024)
Because `truthfulqa_mc1` hit **100% (5/5)** on `Pilot-Single-Direct`, triggering our preregistered Non-Saturation Gate (`>90%`), we screened three open, ungated Parquet benchmarks on strictly excluded Dev indices (`dev_per_bench=10`):

| Candidate Benchmark | Source (Ungated Parquet) | Dev `Single-Direct` Accuracy | Status |
| :--- | :--- | :---: | :--- |
| `supergpqa_hard` | `m-a-p/SuperGPQA` (`difficulty="hard"`, `len<900`, 6–10 options; [arXiv:2502.14739](https://arxiv.org/abs/2502.14739)) | **70.0%** (7/10) | **Selected (Non-saturated)** |
| `musr_reasoning` | `TAUR-Lab/MuSR` (`murder_mysteries` + `team_allocation`; [arXiv:2310.16049](https://arxiv.org/abs/2310.16049)) | **50.0%** (5/10) | **Selected (Non-saturated)** |
| `bbh_fallacies_causal` | `SaylorTwift/bbh` (`formal_fallacies` + `causal_judgement`; [arXiv:2210.09261](https://arxiv.org/abs/2210.09261)) | **80.0%** (8/10) | **Selected (Non-saturated)** |
| `truthfulqa_mc1` *(retired)* | `truthfulqa/truthful_qa` | **100.0%** (5/5) | **Retired (Ceiling saturated for Haiku 5.5)** |

## 4. Conclusion
The pipeline executed 270+ live Claude Code multi-agent calls with zero crashes, confirmed high-fidelity blind ITT discrimination (AUC = 0.931), caught ceiling saturation on 2022 TruthfulQA *before* touching Test, and established exact empirical pricing to fit all runs `R01`–`R11` cleanly under **\$8.50** (hard stop **\$9.50**).

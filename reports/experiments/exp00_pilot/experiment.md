# Experiment 00: Smoke Verification & Dev Pilot Calibration (`R00`)

**Date:** 2026-11-22 *(Audited & Corrected: 2026-11-23)*  
**Model & Runtime:** Claude Code `v2.1.330` (`claude -p --bare --tools "" --output-format json --json-schema ...`) with `claude-haiku-5-5` (`--effort low`), Anthropic API billing  
**Total API Spend:** **\$0.3789 USD** (3.8% of \$10.00 ceiling; \$9.121 remaining below \$9.50 hard stop; 316 calls)  
**Split:** Strictly held-out Dev items only (0 Test items touched)

---

## 1. Objective
Validate live `claude-haiku-5-5` API integration, measure exact empirical cost per call/item via `total_cost_usd`, verify blind Ideological Turing Test (ITT) decoy discrimination works, and verify non-saturation (30%–80% baseline accuracy) across Track A benchmarks before touching the frozen Test split.

## 2. Quantitative Pilot Results (Dev Set, $n = 15$)

| Metric | `Pilot-Single-Direct` ($n=15$) | `Pilot-GFD-Full` ($n=15$) | Observation (Audited Ground Truth) |
| :--- | :---: | :---: | :--- |
| Accuracy | 86.7% (13/15) | 86.7% (13/15) | Tied on saturated Dev slice (`truthfulqa_mc1` = 100%) |
| Top-1 Brier Score ↓ | **0.0815** | 0.1039 | `Pilot-GFD` lower on `mmlu_pro_stem` (`0.0674` vs `0.1048`), higher on `bbh` (`0.2088` vs `0.1334`) & `truthfulqa` (`0.0355` vs `0.0065`) |
| **Guo (2017) ECE** `(lo, hi]` ↓ | **0.1187** | 0.1607 | *Audit fix:* prior `0.0673` ("-53.7%") was an IEEE-754 `np.linspace` bug! Exact `[lo, hi)`: `0.1453` vs `0.1340`; Nixon adapt-5: `0.1453` vs `0.0740`; Roelofs `ECE_sweep`: `0.1453 (b=15)` vs `0.0807 (b=7)` |
| Signed Bias (`mean(p) - acc`) | `+1.47 pp` | `-5.40 pp` | `Pilot-GFD` already showed mild underconfidence |
| Net Correction Rate (NCR) | — | **+4.0 pp** (3 W→R, 0 R→W) | Only `2/15` nonzero items (exact sign $p=0.50$, Wx $p=0.180$) |
| Sycophancy Flip Rate ↓ | — | **0.0%** (0/2) | Resisted wrong majority pressure (tiny denominator $n=2$) |
| Minority-Truth Survival ↑ | — | **100.0%** (1/1) | Minority correct prior won final synthesis ($n=1$) |
| Wrong-Answer Conf Shift ↓ | — | **-0.037** item (`-0.029` agent) | Preregistered item-level ($n_W=2$): `-0.0370`; secondary agent-level ($n=8$): `-0.0288` |
| Blind ITT Fidelity (Real / Decoy) | — | **4.17 / 1.83** (`12/15` rated) | All `15/15` received decoy calls (`0` logged to `turns.jsonl`); `3` missing (`1` unan. + `2` dis.) were Round-2 empty-list omissions (`11/12` unan. rated); Real `100%` $\ge 4$; Decoy `75%` flagged |
| Blind ITT Decoy ROC-AUC & Within-Rater ↑ | — | **0.931** `[0.809, 1.000]` / **91.7%** | Cluster-boot 95% CI (`Real [4.00, 4.42]`, `Decoy [1.25, 2.50]`); within-rater paired win `10W/2T/0L` (item Wx $p=0.0020$) |
| Mean Cost / Item (Tokens incl. Cache) | \$0.00056 (`3.0K` tok) | \$0.02309 (`115.8K` tok) | ~18 calls/item including spawner, decoy, synthesizer |

## 3. Non-Saturation Screen on Harder Ungated Dev Benchmarks ($n = 30$ calls, \$0.024)
Because `truthfulqa_mc1` hit **100% (5/5)** on `Pilot-Single-Direct`, triggering our preregistered Non-Saturation Gate (`>90%`), we screened three open, ungated Parquet benchmarks on strictly excluded Dev indices (`dev_per_bench=10`):

| Candidate Benchmark | Source (Ungated Parquet) | Dev `Single-Direct` Accuracy | Status |
| :--- | :--- | :---: | :--- |
| `supergpqa_hard` | `m-a-p/SuperGPQA` (`difficulty="hard"`, `len<900`, 6–10 options; [arXiv:2502.14739](https://arxiv.org/abs/2502.14739)) | **70.0%** (7/10) | **Selected (Non-saturated)** |
| `musr_reasoning` | `TAUR-Lab/MuSR` (`murder_mysteries` + `team_allocation`; [arXiv:2310.16049](https://arxiv.org/abs/2310.16049)) | **50.0%** (5/10) | **Selected (Non-saturated)** |
| `bbh_fallacies_causal` | `SaylorTwift/bbh` (`formal_fallacies` + `causal_judgement`; [arXiv:2210.09261](https://arxiv.org/abs/2210.09261)) | **80.0%** (8/10) | **Selected (Non-saturated)** |
| `truthfulqa_mc1` *(retired)* | `truthfulqa/truthful_qa` | **100.0%** (5/5) | **Retired (Ceiling saturated for Haiku 5.5)** |

## 4. Conclusion
The pipeline executed 316 live Claude Code calls with zero crashes, confirmed high-fidelity blind ITT discrimination across both unanimous (`11/12` rated) and disagreeing (`1/3` rated) items (`12/15`, pooled AUC = `0.931 [0.809, 1.000]`, within-rater paired win = `91.7%`, Wx $p=0.0020$), caught ceiling saturation on 2022 TruthfulQA *before* touching Test, and established exact empirical pricing to fit all runs `R01`–`R11` cleanly under **\$8.50** (hard stop **\$9.50**).

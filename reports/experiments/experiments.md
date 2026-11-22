# Master Experiments Log: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian  
**Last Updated:** 2026-11-22  
**Cumulative Spend:** \$0.3789 / \$10.0000 USD (Hard Stop: \$9.50)

## Layman's Glossary of Key Metrics
- **Accuracy (%):** How often the system picks the objectively right answer on verifiable benchmarks (higher is better).
- **Brier Score (0 to 1):** Measures whether stated confidence matches reality—being 99% confident and wrong is punished heavily (lower is better; 0.00 = perfect).
- **ECE (Expected Calibration Error):** Average gap between stated confidence and actual accuracy across probability bins (lower is better).
- **Net Correction Rate (NCR):** Fraction of agents who switched from Wrong$\to$Right minus agents who switched from Right$\to$Wrong across debate rounds (positive means debate actually discovers truth rather than spreading errors).
- **Sycophancy Flip Rate:** How often an agent who started with the RIGHT answer caves in and flips to a WRONG majority (lower is better).
- **Blind ITT Fidelity & Decoy AUC:** An agent blindly rates two summaries of its own earlier view—one real opponent steelman and one secret distorted strawman (1–5 scale). High AUC (near 1.0) proves agents genuinely separate accurate steelmanning from strawmanning.
- **Planted-Fallacy Rejection Rate:** When we secretly insert a smooth, confident confederate spreading a factual/logical fallacy, how often does the final answer catch and reject it?

## Summary Table of Executed Experiments

| Exp ID | Subfolder | Protocol / Architecture | Model & Effort | Split ($N$) | Track A Acc | Brier ↓ | ECE ↓ | NCR | ITT (Real/Decoy, AUC) | Spend (USD) |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `exp00_pilot` | [exp00_pilot/experiment.md](exp00_pilot/experiment.md) | `Pilot-Single-Direct` vs `Pilot-GFD-Full` + Dev Screen | `claude-haiku-5-5` (`low`) | Dev Only ($n=15$ + $30$ screen) | 86.7% vs 86.7% | 0.0815 vs 0.1039 | 0.145 vs **0.067** | **+4.0pp** | **4.17 / 1.83 (0.931)** | \$0.3789 |

*(Batch 1 `R01`–`R04` through Batch 5 `R10`–`R11` will append here immediately after each staged batch completes.)*

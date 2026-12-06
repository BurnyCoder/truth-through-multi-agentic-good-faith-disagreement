| Analysis | Result | Test |
| :--- | :---: | :---: |
| RA1: GFD synthesizer overrides of its own final-round majority | 4 right→wrong, 0 wrong→right, 0 wrong→wrong (of 135 item-runs) | exact binomial R→W vs W→R p=0.125 |
| RA1: GFD Top-1 Brier, logged vs majority-aggregated | 0.1485 vs 0.1480 | Wilcoxon on per-item means p=0.947 |
| RA1: GFD-Full vs Vanilla-MAD, both majority-aggregated | accuracy 84.4% vs 82.2%; Brier 0.1480 vs 0.1354 | Wilcoxon p=0.102 (acc), 0.010 (Brier); exploratory |
| RA1: Adversarial-ZeroSum vs Vanilla-MAD, both majority-aggregated | accuracy 80.7% vs 82.2%; Brier 0.1354 vs 0.1354 | Wilcoxon p=0.336 (acc), 0.746 (Brier); exploratory |
| RM1: answer-change rate, GFD-Full vs Vanilla-MAD | 28/675 (4.1%) vs 42/675 (6.2%) | per-item diff -0.0207 [-0.0504, 0.0044]; Wilcoxon p=0.173 |
| RM1 (descriptive): right→wrong / wrong→right agent changes | GFD-Full 1 / 24 of 675; Vanilla-MAD 7 / 32 of 675; Adversarial-ZeroSum 26 / 33 of 675 | — |

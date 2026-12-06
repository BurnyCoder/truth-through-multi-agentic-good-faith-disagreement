| Comparator | Metric | GFD-Full | Comparator value | Diff (GFD − other) | Item-cluster 95% CI | Scenario-cluster 95% CI | p | Holm p (m=6) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Vanilla-MAD | accuracy (per-item mean, Wilcoxon) | 81.5% | 82.2% | -0.0074 | [-0.0370, 0.0148] | [-0.0309, 0.0163] | 0.564 | 1.000 |
| Vanilla-MAD | brier (per-item mean, Wilcoxon) | 0.1485 | 0.1354 | 0.0131 | [-0.0076, 0.0334] | [-0.0080, 0.0346] | 0.048 | 0.285 |
| Adversarial-ZeroSum | accuracy (per-item mean, Wilcoxon) | 81.5% | 79.3% | 0.0222 | [-0.0148, 0.0667] | [-0.0145, 0.0629] | 0.257 | 0.771 |
| Adversarial-ZeroSum | brier (per-item mean, Wilcoxon) | 0.1485 | 0.1452 | 0.0033 | [-0.0175, 0.0217] | [-0.0167, 0.0226] | 0.131 | 0.525 |
| SC-Matched | accuracy (per-item mean, Wilcoxon) | 81.5% | 80.7% | 0.0074 | [-0.0148, 0.0296] | [-0.0163, 0.0303] | 1.000 | 1.000 |
| SC-Matched | brier (per-item mean, Wilcoxon) | 0.1485 | 0.1503 | -0.0018 | [-0.0460, 0.0384] | [-0.0482, 0.0417] | 0.105 | 0.523 |
| Adversarial-ZeroSum | ECE, frozen estimator (pooled; binding) | 0.0769 | 0.0629 | 0.0140 | [-0.0841, 0.0727] | — | 0.995 | — |
| Adversarial-ZeroSum | ECE, Guo right-closed (pooled) | 0.0932 | 0.0630 | 0.0301 | [-0.0456, 0.0867] | — | 0.519 | — |
| Adversarial-ZeroSum | Δp_wrong (pooled wrong runs, n=25 vs 28) | -0.0286 | 0.0028 | -0.0314 | [-0.0844, 0.0132] | — | 0.186 | — |

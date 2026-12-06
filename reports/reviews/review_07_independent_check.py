"""review_07: independent re-derivation of the R12 headline numbers from raw items.jsonl, without importing tgfd.

Global context: the preregistered R12 analysis lives in src/tgfd/eval/seeds.py. This script recomputes its key outputs
with plain NumPy/SciPy, so a bug in the package cannot confirm itself. Run from the repository root:
    uv run python reports/reviews/review_07_independent_check.py
It prints pooled accuracy and Top-1 Brier per condition, the six RH1 Wilcoxon p-values with Holm adjustment, the
pooled frozen ECE of GFD-Full and Adversarial-ZeroSum, and the GFD synthesizer overrides of its final-round majority.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
CORE = [("R01", "single_direct"), ("R02", "single_self_steelman"), ("R03", "sc_matched"), ("R04", "gfd_full"), ("R05", "vanilla_mad"), ("R06", "adversarial_zerosum")]


def load(path: Path) -> dict[str, dict]:
    """Track A records of one run keyed by item id (Track B items are not part of R12)."""
    rows = (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    return {r["item_id"]: r for r in rows if r.get("track") == "A"}


R = {
    n: {
        1: load(ROOT / f"results/runs/{p}_{n}/items.jsonl"),
        2: load(ROOT / f"results/runs_seeds/R12_s2_{n}/items.jsonl"),
        3: load(ROOT / f"results/runs_seeds/R12_s3_{n}/items.jsonl"),
    }
    for p, n in CORE
}
IDS = sorted(R["gfd_full"][1])
assert all(sorted(R[n][k]) == IDS for n in R for k in (1, 2, 3)), "every seed x condition cell must cover the same 45 items"


def matrix(n: str, key: str) -> np.ndarray:
    """Items x seeds matrix of one numeric field (is_correct or calibrated_confidence)."""
    return np.array([[float(R[n][k][i][key]) for k in (1, 2, 3)] for i in IDS])


def brier(n: str) -> np.ndarray:
    return (matrix(n, "calibrated_confidence") - matrix(n, "is_correct")) ** 2


def ece_frozen(y: np.ndarray, p: np.ndarray) -> float:
    """Preregistered estimator (commit b7f94c4): float np.linspace edges, [lo, hi) bins, last bin closed."""
    idx = np.clip(np.searchsorted(np.linspace(0, 1, 11), p, side="right") - 1, 0, 9)
    return float(sum(abs((y[idx == b] - p[idx == b]).sum()) for b in range(10)) / len(y))


def holm(p: dict[str, float]) -> dict[str, float]:
    """Holm (1979) step-down adjusted p-values, made monotone."""
    out, running = {}, 0.0
    for j, k in enumerate(sorted(p, key=p.get)):
        running = max(running, min(1.0, (len(p) - j) * p[k]))
        out[k] = running
    return out


def final_majority(rec: dict) -> str:
    """Vanilla-MAD rule: plurality of final-round agent choices, ties broken by mean credence."""
    final = rec["round_trajectories"][max(rec["round_trajectories"], key=int)]
    agents = [a for a in final if not a.get("is_confederate")]
    votes, creds = Counter(a["choice"] for a in agents), defaultdict(list)
    for a in agents:
        creds[a["choice"]].append(a["credence"])
    return max(votes, key=lambda c: (votes[c], float(np.mean(creds[c]))))


if __name__ == "__main__":
    for n in R:
        print(f"{n:22s} pooled accuracy {matrix(n, 'is_correct').mean():.4f}  pooled Top-1 Brier {brier(n).mean():.4f}")
    pvals = {}
    for c in ("vanilla_mad", "adversarial_zerosum", "sc_matched"):
        for m, f in (("accuracy", lambda n: matrix(n, "is_correct")), ("brier", brier)):
            a, b = f("gfd_full").mean(axis=1), f(c).mean(axis=1)
            pvals[f"{c}:{m}"] = float(stats.wilcoxon(a, b, zero_method="wilcox").pvalue) if np.any(a != b) else 1.0
    adj = holm(pvals)
    for k, v in pvals.items():
        print(f"  RH1 {k:30s} Wilcoxon p {v:.4f}  Holm p {adj[k]:.4f}")
    for n in ("gfd_full", "adversarial_zerosum"):
        print(f"  RH3 pooled frozen ECE {n}: {ece_frozen(matrix(n, 'is_correct').ravel(), matrix(n, 'calibrated_confidence').ravel()):.4f}")
    r2w = w2r = 0
    for k in (1, 2, 3):
        for i in IDS:
            rec = R["gfd_full"][k][i]
            maj = final_majority(rec)
            if maj != rec["final_choice"]:
                r2w += int(maj == rec["ground_truth"] and not rec["is_correct"])
                w2r += int(bool(rec["is_correct"]) and maj != rec["ground_truth"])
    print(f"  RA1 GFD synthesizer overrides: right->wrong {r2w}, wrong->right {w2r} (of {3 * len(IDS)} item-runs)")

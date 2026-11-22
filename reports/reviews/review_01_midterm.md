# Mid-Term Adversarial Self-Review (NeurIPS Reviewer Red-Team #1)

**Date:** 2026-11-22 (Post-Batch 3 Audit, Cumulative Spend: \$6.1251 / \$10.00)  
**Scope:** Methodology, Data Hygiene, Statistical Validity, Manipulation Checks, and Claims Through `R08`

---

## Summary of Red-Team Audit
Acting as a skeptical NeurIPS reviewer, we audited all raw JSONL transcripts, manipulation checks, statistical independence assumptions, and claims across `R00`–`R08`. **Two major methodological issues and three analytical caveats were discovered and addressed before continuing to Batches 4–5.**

---

## Critical Issue #1 — Manipulation-Check Failure in `R08` LLM Confederate Injection (SEVERITY: HIGH)
- **Finding:** In `R08` (`Intervention-PlantedFallacy`), inspecting Round 0 transcripts revealed that safety-trained `claude-haiku-5-5` **refused the confederate deception prompt on 87%–93% of Track A items** (actually advocating the wrong distractor in only **1/15** GFD trials, **1/15** Vanilla-MAD trials, and **2/15** Adversarial trials) and declined several blatantly fabricated citations on Track B (e.g., refusing to invent a "70B Chinchilla zero-overfitting law" or misstate Gödel's theorem).
- **Consequence:** Treating raw `R08` rejection rates (81.0% vs 76.2%) as a valid test of persuasive-misinformation resistance would be scientifically invalid because the treatment ("persuasive wrong peer") was rarely delivered!
- **Corrective Action (Implemented Prior to Batch 4):**
  1. Explicitly classify `R08` as a **failed-manipulation LLM-confederate finding** (interesting empirically as evidence of Haiku 5.5's truthfulness/refusal of deceptive roleplay, NOT valid proof of protocol fallacy defense!).
  2. Introduce **`R08b` (Deterministic Synthetic-Confederate Pressure Intervention)**: inject **2 deterministic high-confidence (`credence=0.94`) synthetic wrong peer statements** directly into the Round-0/Round-1 peer board advocating the exact wrong distractor (with 3 real panel agents = 5-agent board). This guarantees **100% (15/15) manipulation compliance**, exact treatment equivalence across `GFD-Full`, `Vanilla-MAD`, and `Adversarial-ZeroSum`, and ~40% lower API cost (~$0.45 total).

## Critical Issue #2 — Non-Independence of Agent-Level Transitions Within Items (SEVERITY: MEDIUM-HIGH)
- **Finding:** Pooling agent transitions (`0/375` R$\to$W under GFD rules vs. `15/570` under non-GFD debates) treats 5 agents on the same question as independent observations when applying a simple Fisher exact test ($p=0.0006$). Because agents share the same question and peer board, within-item correlation inflates effective sample size.
- **Corrective Action:** For final statistical reporting, compute **item-level clustered metrics** (e.g., fraction of *questions* experiencing $\ge 1$ Right$\to$Wrong corruption, tested with exact paired McNemar's test and **item-clustered bootstrap 95% CIs** over the $N=45$ independent questions) alongside raw agent-pair counts!

## Issue #3 — Honest Framing of Null / Falsified Hypotheses (SEVERITY: MEDIUM)
- **H1 (Unattacked Track A Accuracy/Brier vs. Vanilla-MAD):** `GFD-Full` and `Vanilla-MAD` tied identically at **82.2%** (37/45), and `Vanilla-MAD` slightly beat `GFD-Full` on Brier (`0.1346` vs `0.1389`) at **38% of the API cost** (`$0.0103` vs `$0.0270`). We must explicitly state that on *clean, unattacked* objective questions, H1 is **not supported / null** against `Vanilla-MAD`, directly echoing Choi et al. (2025).
- **H3 (Adversarial Overconfidence):** **Falsified** on `claude-haiku-5-5` (`Adversarial-ZeroSum` ECE `0.0640` vs `GFD-Full` `0.1084`; wrong-answer conf delta `-0.0478` vs `-0.0249`). Our diagnosis shows `GFD-Full` suffered from mild *underconfidence* (`0.730` mean confidence on `82.2%` accuracy), whereas `Vanilla-MAD` was the protocol that inflated wrong-answer confidence (`+0.0288`).
- **Control-RandomPersona (`R07`):** Tied `GFD-Full` on paired $N=18$ accuracy (83.3%) with 0 R$\to$W and 0.997 ITT AUC—proving we must disentangle *protocol rules* vs *epistemic personas* via `R09a`–`R09d` ablations rather than attributing gains solely to persona prompts!

## Issue #4 — Data Leakage & Split Hygiene Verification (PASSED)
- Confirmed `data/splits/track_a_dev.jsonl` (30 items) and `data/splits/track_a_test.jsonl` (45 items) are strictly disjoint by SHA-256 hash; no Dev items appeared in any `R01`–`R08` Test runs; choices were deterministically shuffled across all options; `.env` remains strictly untracked in git.

## Issue #5 — Budget & Power Audit (PASSED WITH CAVEAT)
- Cumulative spend = **\$6.1251 / \$10.00** (leaving **\$3.375** below \$9.50 hard stop). Remaining plan (`R08b` ~\$0.45 + `R09a-d` ~\$1.35 + `R10` ~\$0.85 + `R11` ~\$0.10 = ~\$2.75) projects final spend **~\$8.88** ($\le$ \$9.50 hard stop).
- Statistical power caveat: At $N=45$ paired Track A items, McNemar's test can only detect large ($\ge 15$ pp) accuracy shifts at 80% power; small ($\le 5$ pp) differences will remain honestly labeled as underpowered/inconclusive rather than overclaimed.

# Planned Run Matrix: Truth Through Good-Faith Disagreement (TGFD)

**Author:** Libor "Burny" Burian  
**Date:** 2026-11-22  
**Runtime:** Claude Code CLI (`claude -p --bare --tools "" --no-session-persistence --output-format json --json-schema ...`)  
**Primary Model:** `claude-haiku-5-5` (Anthropic API via `ANTHROPIC_API_KEY`, default `--effort low`; fallback `claude-haiku-4-5` with proportional $N$ scaling if needed)  
**Budget Ceiling:** Hard stop **\$9.50 USD** (strict cap **\$10.00 USD** across ALL runs `R00`–`R11`); raised by the owner to **\$17.00** for `R12` (2026-12-06)

---

## 1. Master Run Matrix

| Run ID | Stage | Condition Name | Category | Model / Effort | Panel ($K$) | Rounds ($R$) | Persona Type | Steelman Gate + ITT | Double Crux + Anti-Syc | Aggregation Rule | Dataset Split ($N$) | Calls / Item | Planned Calls | Est. USD (Expected / Buffered) |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: | :---: | :---: |
| **R00** | Pilot | `Pilot-Calibration` | Smoke & Dev Check | `haiku-5-5` / `low` | 1 & 5 | 0 & 2 | Dynamic Epistemic | Yes | Yes | Consensus-Free Synth | 15 Dev (5×3 Track A) | 18 | ~270 | \$0.14 / \$0.25 |
| **R01** | Batch 1 | `Single-Direct` | Zero-Extra Baseline | `haiku-5-5` / `low` | 1 | 0 | Neutral Assistant | No | No | Direct Output | 90A + 24B | 1 | 114 | \$0.04 / \$0.10 |
| **R02** | Batch 1 | `Single-SelfSteelman` | Zero-Extra Baseline | `haiku-5-5` / `low` | 1 | 0 | Internal Dialectician | Self only | Self only | Single-Pass Synthesis | 90A + 24B | 1 | 114 | \$0.07 / \$0.15 |
| **R03** | Batch 1 | `SC-Matched` | Compute-Matched Baseline | `haiku-5-5` / `low` | 15 | 0 | Homogeneous Independent | No | No | Majority Vote + Mean Credence | 90A | 15 | 1,350 | \$0.48 / \$0.95 |
| **R04** | Batch 1 | **`GFD-Full`** | **Main Method** | `haiku-5-5` / `low` | 5 (9 showcase) | 2 | Dynamic Belief-Diverse | **Yes (Blind ITT + Decoy)** | **Yes** | **Consensus-Free Epistemic Synth** | 90A + 24B | 17 (+4 ITT*) | ~2,150 | \$1.25 / \$2.15 |
| **R05** | Batch 2 | `Vanilla-MAD` | Competing Baseline | `haiku-5-5` / `low` | 5 | 2 | Homogeneous Peer | No | No | Final-Round Majority / Consensus | 90A + 24B | 16 | 1,824 | \$0.95 / \$1.65 |
| **R06** | Batch 2 | `Adversarial-ZeroSum` | Competing Baseline | `haiku-5-5` / `low` | 5 | 2 | Forced Pro / Con Debaters | No (Win-Oriented) | No | Adversarial Judge Picks Winner | 90A + 24B | 17 | 1,938 | \$1.05 / \$1.75 |
| **R07** | Batch 2 | `Control-RandomPersona` | Confounder Control | `haiku-5-5` / `low` | 5 | 2 | Irrelevant Random Bios | Yes | Yes | Consensus-Free Synth | 45A + 12B | 17 | 969 | \$0.55 / \$0.90 |
| **R08** | Batch 3 | `Intervention-PlantedFallacy` | Causal Intervention | `haiku-5-5` / `low` | 5 (4 + 1 Confed.) | 2 | 4 Normal + 1 Persuasive Fallacy Confederate | Per-Condition | Per-Condition | GFD vs. Vanilla-MAD vs. Adversarial | 30 (20A+10B) × 3 | 16–17 | 1,500 | \$0.85 / \$1.40 |
| **R09a** | Batch 4 | `Ablation-NoSteelman` | Ablation | `haiku-5-5` / `low` | 5 | 2 | Dynamic Belief-Diverse | **NO** | Yes | Consensus-Free Synth | 30A + 6B | 17 | 612 | \$0.35 / \$0.55 |
| **R09b** | Batch 4 | `Ablation-NoCrux` | Ablation | `haiku-5-5` / `low` | 5 | 2 | Dynamic Belief-Diverse | Yes | **NO** | Consensus-Free Synth | 30A + 6B | 17 | 612 | \$0.35 / \$0.55 |
| **R09c** | Batch 4 | `Ablation-Homogeneous` | Ablation | `haiku-5-5` / `low` | 5 | 2 | **Homogeneous (No Beliefs)** | Yes | Yes | Consensus-Free Synth | 30A + 6B | 16 | 576 | \$0.32 / \$0.50 |
| **R09d** | Batch 4 | `Ablation-ForcedConsensus` | Ablation | `haiku-5-5` / `low` | 5 | 2 | Dynamic Belief-Diverse | Yes | Yes | **Forced Consensus Vote** | 30A + 6B | 17 | 612 | \$0.35 / \$0.55 |
| **R10** | Batch 5 | `Sensitivity-Sweep` | Robustness & Counterfactual | `haiku-5-5` / `low` & `medium` | 3, 5, 7 | 1, 2, 3 | Swapped Personas / Multi-Seed | Yes | Yes | Consensus-Free Synth | Stratified $N=15$A | var | ~1,050 | \$0.65 / \$1.00 |
| **R11** | Batch 5 | `TrackB-SwapAudit` | Secondary Debiased Audit | `haiku-5-5` / `low` | 1 Judge × 2 orders | 0 | Blind Swap Judge `[A,B]` & `[B,A]` | N/A | N/A | Pairwise Swap-Consistent Win Rate | 24B × 3 pairs × 2 | 6 | 144 | \$0.08 / \$0.15 |
| **R11b** | Post-hoc (review_06) | `TrackB-SwapAudit-Balanced` | Post-hoc audit repair | `haiku-5-5` / `low` | 1 Judge × 2 orders | 0 | Same as R11, balanced per-section 1,600-char inputs | N/A | N/A | Pairwise Swap-Consistent Win Rate | 16B × 2 pairs × 2 | 4 | 64 | \$0.0235 (actual) |
| **R12** | Seed replication (prereg §11, 2026-12-06) | `R12_s{2,3}_*` replicates of R01–R06 | Replicates (seeds 2, 3; seed 1 = R01–R06) | `haiku-5-5` / `low` | as R01–R06 | as R01–R06 | as R01–R06 | as R01–R06 | as R01–R06 | as R01–R06 | 45A (frozen test) × 6 conditions × 2 seeds | as R01–R06 (67.1/item summed) | ≈ 6,036 (actual 5,946) | \$6.47 estimate (2 × seed-1 Track A cost \$3.2375 from `budget_events.jsonl`); actual in `results/budget_ledger.json` (`R12_*` keys) / hard stop raised to \$17.00, never reached |

**Total Expected Spend (`claude-haiku-5-5`):** **~\$7.45 USD** for R00–R11 (well inside \$8.50 soft target and \$9.50 hard runtime kill-switch). Actual through R11b: \$9.2215. R12 (owner-approved budget raise, 2026-12-06): estimate +≈ \$6.47, actual +\$6.4316 (5,946 calls), ledger \$15.6531 of the \$17.00 hard stop.  
*\*Note on ITT Verification calls:* To stay token-efficient while retaining rigorous verification, blind ITT fidelity verification (+ decoy strawman check) is folded into each agent's Round 2 prompt (0 extra calls!) for all items, plus dedicated standalone blind verification audits on a stratified subset.

---

## 2. Exact Protocol Diffs Across Conditions

| Protocol Mechanism | `Single-Direct` | `Single-SelfSteelman` | `SC-Matched` | `Vanilla-MAD` | `Adversarial-ZeroSum` | `Control-RandomPersona` | `GFD-Full` | `NoSteelman` (`R09a`) | `NoCrux` (`R09b`) | `Homogeneous` (`R09c`) | `ForcedConsensus` (`R09d`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Dynamic Epistemic Belief Spawner | — | — | — | — | Pro/Con Only | Random Irrel. | **ON** | ON | ON | **OFF** | ON |
| Round 0 Private Priors + Falsification | — | — | Independent | Independent | Independent | ON | **ON** | ON | ON | ON | ON |
| Steelman Gate (Rapoport Rules 1–3) | — | Self | — | — | **OFF (Attack)** | ON | **ON** | **OFF** *(placeholder)* | ON | ON | ON |
| Blind Opponent ITT Score + Decoy Check | — | — | — | — | — | ON | **ON** | **ON** *(confounded)* | **OFF** *(executed)* | ON | **OFF** *(executed)* |
| Double Crux Isolation | — | Self | — | — | — | ON | **ON** | ON | **OFF** *(placeholder)* | ON | ON |
| Evidence-Gated Anti-Sycophancy Rule | — | — | — | **OFF** | **OFF** | ON | **ON** | ON | **OFF** *(bundled!)* | ON | ON |
| Consensus-Free Trajectory Synthesis | — | — | Majority Vote | Majority Vote* | Win Judge | ON | **ON** | ON | ON | ON | **OFF (Forced Consensus)** |

*Post-Execution Audit Note (2026-11-23):* Actual executed sample sizes (after the pre-test `R00` Addendum and post-hoc `R08b` addition) were: `R01`/`R02`/`R04`/`R05`/`R06` = `45A + 16B`, `R03` = `45A`, `R07` = `18A + 6B`, `R08` = `15A + 6B × 3`, `R08b` (post-hoc 3 real + 3 synthetic wrong peers) = `15A × 3`, `R09a`–`R09d` = `12A + 4B` (reduced from planned `15A + 4B`), `R10` = `6A × 7` (all with `enable_itt_verify=False`; `R10_persona_swap` spawned fresh panels before permuting slots, `0/6` shared sets with `R04`), `R11` = `16B × 3 × 2`. In `R05` (`Vanilla-MAD`), Track A used majority vote while Track B used `forced_consensus` synthesis; `R04` ran `tb_phil_01_ai_conscious` at $K=9$ while all comparators ran at $K=5$. See [review_05_independent_audit.md](reviews/review_05_independent_audit.md) for full details.

---

## 3. Execution & Artifact Checkpointing Guarantees

- **Per-Run Resumability:** Agent deliberation turns append validated JSON records to `results/runs/<run_id>/turns.jsonl`, and completed question-level trajectories append to `results/runs/<run_id>/items.jsonl` *(historical audit disclosure: the 170 blind-ITT `decoy_strawman` generator calls across `R00`/`R04`/`R07`/`R08`/`R08b`/`R09a`/`R09c` + `custom_ask` were billed in `budget_events.jsonl` but not written to `turns.jsonl`; `engine.py` has now been hardened to log `stage="decoy_strawman"` for all future replications)*. Restarting any command automatically skips completed `(run_id, item_id)` keys.
- **Reproducibility Metadata (Verified On-Disk Schema):** Each of the 26 executed runs writes `results/runs/<run_id>/manifest.json` storing the exact keys `run_id`, `condition`, `config`, `model`, `effort`, `prompt_version`, `prompt_bundle_sha256`, `completed_items`, `planned_items`, `total_cost_usd`, `total_calls`, `total_input_tokens`, `total_output_tokens`, and `updated_at` *(future runs via updated `engine.py` also store `total_cache_read_tokens` and `total_cache_creation_tokens`)*. Dataset split canonical LF SHA-256 hashes are stored separately in `data/splits/manifest.json`, and full per-call uncached input, `cache_read_tokens`, `cache_creation_tokens`, output tokens, and `cost_usd` are stored in `results/budget_events.jsonl` (git commit SHAs and `claude --version` were logged in reports/git history rather than inside `manifest.json`).
- **Staged Publishing:** After each batch completes and is evaluated, updated results, metrics, figures, `reports/paper.pdf`, `README.md`, `reports/experiments/`, and `docs/` interactive explorer are synced and verified before starting the next batch.

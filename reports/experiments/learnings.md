# Cumulative Research & Engineering Learnings

**Author:** Libor "Burny" Burian  
**Last Updated:** 2026-11-23 *(Updated Following Independent Scientific Audit `review_03`)*

---

## 1. From Literature & State-of-the-Art Review
- **Compute Parity & Persona Tax:** Smit et al. (2024), Choi et al. (2025), and Ferreira et al. ([arXiv:2609.35875](https://arxiv.org/abs/2609.35875)) show that vanilla and persona-diverse MAD rarely beat compute-matched Self-Consistency on objective benchmarks; Ferreira et al. explicitly rejected the cognitive-diversity hypothesis across 23 small models and documented a "persona tax."
- **Proper Scoring Rules ([Brier, 1950](https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2); [Gneiting & Raftery, 2007](https://doi.org/10.1198/016214506000001437)):** Top-1 binary correctness Brier $(\hat{p}_j - \mathbb{I}[\hat{y}_j = y_j])^2$ is NOT jointly proper across multiclass benchmarks with differing accuracy; full multiclass Brier scoring must always be reported alongside it.

## 2. From Engineering & Runtime (`R00`–`R11`)
- **Claude Code `--bare` Workspace Auth:** Org-level keys with `ANTHROPIC_WORKSPACE_ID` require `ANTHROPIC_CUSTOM_HEADERS="anthropic-workspace-id: <id>"`.
- **Claude 5.5 `reasoning_extraction` Filter:** Using public-argumentation schema keys (`key_arguments`) eliminated false-positive filter triggers across all 7,991 live calls.
- **Windows Resumability & Line Endings:** Per-item JSONL checkpointing recovered cleanly from a Batch 2 pipe stall, though in-flight interrupted items incurred \$0.0915 (13 calls) in `R06` and \$0.0025 (1 call) in `R08_fallacy_adversarial` retry spend (tracked accurately in `budget_events.jsonl`). Always write split JSONLs with `newline="\n"` so SHA-256 hashes match across Windows and POSIX.

## 3. From Scientific Findings & Independent Audit (`review_03_independent_audit.md`)
- **Strict Preregistered Evaluation:** All testable confirmatory hypotheses (`H1`, `H2`, `H3`, `H5`) were **falsified** on `claude-haiku-5-5`, `H4` was **confounded by prompt placeholders & unsupported on Track A**, and `H6` was **untestable** on minority survival (`0/1` vs `0/0`).
- **Pitfall 1 — Top-1 Brier Reversal (`sg_90566da05b`):** Top-1 binary Brier penalized `R09a` (`0.7225`) 32× harder for answering *correctly* at `p=0.15` than `GFD-Full` (`0.0225`) for answering *wrong* at `p=0.15`, creating a spurious "+87% Brier penalty" (`Wilcoxon p = 0.945`) that reversed completely under proper multiclass Brier (`0.1509` vs `0.1777`).
- **Pitfall 2 — Prompt-Placeholder & Bundled Ablations:** Instructing `R09a` to write `'omitted in ablation'` (80/80 turns) and `R09b` to write `['none']` while bundling 3 disabled flags turned ablation metrics into tautological prompt-compliance artifacts. Future ablations must remove constraints without ordering literal placeholders and ablate one flag at a time.
- **Pitfall 3 — Pseudoreplication & Contrarian Confounds:** Pooling 15 overlapping runs on the same 45 items (including 42 saturated 100%-unanimous `R10` repeats) in a naive Fisher's exact test violated independence ([Hurlbert, 1984](https://doi.org/10.2307/1942661)). On unique items ($N=45$), `GFD` (`0/45`) vs. matched `Vanilla-MAD` (`4/45`) has McNemar $p=0.125$ (not significant), while `Adversarial-ZeroSum` (`8/45`, $p=0.0078$) was heavily confounded by assigned contrarian personas (`challenger_beta`, `skeptic_gamma`: 9/10 R$\to$W flips).
- **Pitfall 4 — Panel-Size & Schema Confounds on Track B:** Running `tb_phil_01_ai_conscious` at $K=9$ only in `R04` inflated raw crux averages (`36.50 vs 32.67`; $K=5$ matched was identical `32.6 vs 32.6`), and `R11` fed 1,600-char structured maps vs. 373-char `Single-Direct` summaries (`synthesis=None`).
- **What Genuinely Survived Audit:** Blind ITT decoy discrimination (`AUC = 0.956–1.000`), `0` R$\to$W flips across all GFD runs (promising exploratory signal needing higher-$N$ testing), `MuSR` exploratory lift (+13.3 pp), and length-matched `R11` wins over `Vanilla-MAD` (`14–0` overall, Holm $p=0.0004$).

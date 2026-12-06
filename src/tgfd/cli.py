"""Clean top-level CLI orchestrating all modular phases of the TGFD research pipeline."""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path
from typing import Any

import uvicorn

from tgfd.config import (
    CORE_RUNS,
    DEFAULT_SOFT_BUDGET_USD,
    RESULTS_DIR,
    RUNS_DIR,
    SEED_RUNS_DIR,
    SPLITS_DIR,
    RuntimeConfig,
    load_api_env,
)
from tgfd.data.benchmarks import BenchmarkItem, load_split, prepare_all_splits, select_stratified
from tgfd.dashboard.server import create_app
from tgfd.eval.export_web import build_analysis_bundle, load_run_items
from tgfd.eval.plots import generate_all_figures
from tgfd.eval.tables import write_tables
from tgfd.protocols.engine import DeliberationEngine, ProtocolConfig, run_native_claude_subagents_demo
from tgfd.protocols.spawner import spawn_epistemic_panel
from tgfd.runtime.budget import BudgetLedger
from tgfd.runtime.claude_client import ClaudeCodeClient
from tgfd.schemas import DirectAnswer


def core_config(name: str, *, seed_idx: int = 0, sc_samples: int = 15) -> ProtocolConfig:
    """ProtocolConfig of a core condition: seed_idx 0/1 = original R0x run, seed_idx >= 2 = R12 replicate `R12_s{k}_{name}`.

    Single source of the R01-R06 settings, so R12 replicates equal the seed-1 runs except for run_id and seed_idx
    (checked against the logged manifests in tests/test_seeds.py).
    """
    settings: dict[str, dict[str, Any]] = {
        "single_direct": {"condition": "Single-Direct", "protocol_family": "single_direct"},
        "single_self_steelman": {"condition": "Single-SelfSteelman", "protocol_family": "single_self_steelman"},
        "sc_matched": {"condition": "SC-Matched", "protocol_family": "self_consistency", "panel_size": sc_samples, "rounds": 0},
        "gfd_full": {"condition": "GFD-Full", "protocol_family": "gfd", "panel_size": 5, "rounds": 2, "itt_decoy_count": 1},
        "vanilla_mad": {"condition": "Vanilla-MAD", "protocol_family": "vanilla_mad", "persona_mode": "homogeneous", "panel_size": 5, "rounds": 2},
        "adversarial_zerosum": {
            "condition": "Adversarial-ZeroSum", "protocol_family": "adversarial_zerosum", "persona_mode": "adversarial",
            "panel_size": 5, "rounds": 2, "aggregation_mode": "adversarial_judge",
        },
    }[name]
    prefix = dict((n, p) for p, n in CORE_RUNS)[name]
    if seed_idx in (0, 1):
        return ProtocolConfig(run_id=f"{prefix}_{name}", **settings)
    return ProtocolConfig(run_id=f"R12_s{seed_idx}_{name}", seed_idx=seed_idx, **settings)


def _record_environment(path: Path, cfg: RuntimeConfig, **extra: Any) -> None:
    """Append the uncontrolled run environment (Claude Code CLI version, git commit, model) to a JSONL log.

    The seed-1 runs did not log the CLI version, so R12 records it at every (re)start of the stage.
    """
    import subprocess
    from datetime import datetime, timezone

    def _out(cmd: list[str]) -> str:
        try:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
        except Exception as exc:  # The record is informational; never block a run on it.
            return f"unavailable: {exc}"

    path.parent.mkdir(parents=True, exist_ok=True)
    rec = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "claude_cli_version": _out([cfg.claude_bin, "--version"]),
        "git_commit": _out(["git", "rev-parse", "HEAD"]),
        "git_dirty": bool(_out(["git", "status", "--porcelain", "--untracked-files=no"])),
        "model": cfg.model,
        "effort": cfg.effort,
        "hard_budget_usd": cfg.hard_budget_usd,
        **extra,
    }
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


def _make_runtime(args: argparse.Namespace) -> tuple[RuntimeConfig, BudgetLedger, ClaudeCodeClient]:
    cfg = RuntimeConfig(
        model=getattr(args, "model", "claude-haiku-5-5"),
        effort=getattr(args, "effort", "low"),
        max_concurrency=getattr(args, "concurrency", 4),
    )
    ledger = BudgetLedger(cfg.ledger_path, cfg.events_path, hard_limit_usd=cfg.hard_budget_usd)
    client = ClaudeCodeClient(cfg, ledger)
    return cfg, ledger, client


async def _cmd_smoke(args: argparse.Namespace) -> None:
    cfg, ledger, client = _make_runtime(args)
    print(f"[smoke] Testing Claude Code CLI ({cfg.claude_bin}) --bare with model={cfg.model} effort={cfg.effort}...")
    res = await client.invoke_structured(
        system_prompt="You are a concise verification test. Return valid JSON.",
        user_prompt="Question: What is 2 + 2?\nOptions:\nA. 3\nB. 4\nC. 5",
        response_model=DirectAnswer,
        run_id="R00_smoke",
        call_tag="smoke_check",
    )
    ans: DirectAnswer = res.parsed  # type: ignore[assignment]
    snap = ledger.snapshot()
    print(
        json.dumps(
            {
                "status": "OK",
                "model": res.model,
                "effort": res.effort,
                "choice": ans.choice,
                "credence": ans.credence,
                "cost_usd": res.cost_usd,
                "input_tokens": res.input_tokens,
                "output_tokens": res.output_tokens,
                "duration_ms": res.duration_ms,
                "cumulative_spent_usd": snap.spent_usd,
                "remaining_usd": snap.remaining_usd,
            },
            indent=2,
        )
    )


def _cmd_prepare_data(args: argparse.Namespace) -> None:
    manifest = prepare_all_splits(
        dev_per_bench=args.dev_per_bench,
        test_per_bench=args.test_per_bench,
        out_dir=SPLITS_DIR,
    )
    print(json.dumps(manifest, indent=2))


async def _cmd_pilot(args: argparse.Namespace) -> None:
    cfg, ledger, client = _make_runtime(args)
    engine = DeliberationEngine(client, RUNS_DIR)
    dev_items = load_split("track_a_dev")
    if args.limit:
        dev_items = select_stratified(dev_items, args.limit)

    print(f"[pilot] Running Dev non-saturation & cost calibration on N={len(dev_items)} strictly held-out Dev items...")
    r00_single = await engine.execute_run(
        items=dev_items,
        cfg=ProtocolConfig(run_id="R00_pilot_single", condition="Pilot-Single-Direct", protocol_family="single_direct"),
        item_concurrency=args.item_concurrency,
    )
    r00_gfd = await engine.execute_run(
        items=dev_items,
        cfg=ProtocolConfig(
            run_id="R00_pilot_gfd",
            condition="Pilot-GFD-Full",
            protocol_family="gfd",
            panel_size=5,
            rounds=2,
            itt_decoy_count=1,
        ),
        item_concurrency=args.item_concurrency,
    )
    single_acc = sum(1 for r in r00_single if r["is_correct"]) / max(1, len(r00_single))
    gfd_acc = sum(1 for r in r00_gfd if r["is_correct"]) / max(1, len(r00_gfd))
    avg_gfd_cost = sum(r["cost_usd"] for r in r00_gfd) / max(1, len(r00_gfd))
    avg_single_cost = sum(r["cost_usd"] for r in r00_single) / max(1, len(r00_single))
    # Estimate full matrix cost (~450 full-debate item equivalents across R01-R11)
    projected_full_usd = avg_gfd_cost * 460.0
    recommended_scale = min(1.0, (DEFAULT_SOFT_BUDGET_USD - ledger.snapshot().spent_usd) / max(0.01, projected_full_usd))

    report = {
        "dev_n": len(dev_items),
        "single_acc": round(single_acc, 4),
        "gfd_acc": round(gfd_acc, 4),
        "avg_single_cost_usd": round(avg_single_cost, 6),
        "avg_gfd_item_cost_usd": round(avg_gfd_cost, 6),
        "projected_unscaled_matrix_usd": round(projected_full_usd, 3),
        "recommended_sample_scale_factor": round(recommended_scale, 3),
        "cumulative_spent_usd": ledger.snapshot().spent_usd,
        "by_benchmark_single_acc": {
            b: round(
                sum(1 for r in r00_single if r["benchmark"] == b and r["is_correct"])
                / max(1, sum(1 for r in r00_single if r["benchmark"] == b)),
                4,
            )
            for b in sorted({r["benchmark"] for r in r00_single})
        },
    }
    (RESULTS_DIR / "pilot_calibration.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


async def _cmd_run_stage(args: argparse.Namespace) -> None:
    cfg, ledger, client = _make_runtime(args)
    engine = DeliberationEngine(client, RUNS_DIR)

    track_a_all = load_split("track_a_test")
    track_b_all = load_split("track_b_test")
    track_a = select_stratified(track_a_all, args.n_track_a) if args.n_track_a else track_a_all
    track_b = select_stratified(track_b_all, args.n_track_b) if args.n_track_b else track_b_all
    combined = track_a + track_b

    stage = args.stage
    ic = args.item_concurrency

    if stage == "batch1":
        # Main Method (GFD-Full) + Zero-Extra & Call-Matched Baselines (SC-Matched matches calls, not tokens; review_06)
        print(f"[batch1] Running R01 Single-Direct (N={len(combined)})...")
        await engine.execute_run(
            items=combined,
            cfg=core_config("single_direct"),
            item_concurrency=ic,
        )
        print(f"[batch1] Running R02 Single-SelfSteelman (N={len(combined)})...")
        await engine.execute_run(
            items=combined,
            cfg=core_config("single_self_steelman"),
            item_concurrency=ic,
        )
        print(f"[batch1] Running R03 SC-Matched (K={args.sc_samples}, N={len(track_a)})...")
        await engine.execute_run(
            items=track_a,
            cfg=core_config("sc_matched", sc_samples=args.sc_samples),
            item_concurrency=ic,
        )
        print(f"[batch1] Running R04 GFD-Full Main Method (N={len(combined)})...")
        # Run flagship 9-agent consciousness item at panel_size=9, others at panel_size=5
        showcase_9 = [it for it in combined if it.showcase_panel == "consciousness_9"]
        rest = [it for it in combined if it.showcase_panel != "consciousness_9"]
        if showcase_9:
            await engine.execute_run(
                items=showcase_9,
                cfg=ProtocolConfig(
                    run_id="R04_gfd_full",
                    condition="GFD-Full",
                    protocol_family="gfd",
                    panel_size=9,
                    rounds=2,
                    itt_decoy_count=2,
                ),
                item_concurrency=1,
            )
        await engine.execute_run(items=rest, cfg=core_config("gfd_full"), item_concurrency=ic)

    elif stage == "batch2":
        # Competing Multi-Agent Baselines + Random Persona Control
        print(f"[batch2] Running R05 Vanilla-MAD (N={len(combined)})...")
        await engine.execute_run(
            items=combined,
            cfg=core_config("vanilla_mad"),
            item_concurrency=ic,
        )
        print(f"[batch2] Running R06 Adversarial-ZeroSum (N={len(combined)})...")
        await engine.execute_run(
            items=combined,
            cfg=core_config("adversarial_zerosum"),
            item_concurrency=ic,
        )
        n_ctrl_a = min(len(track_a), args.n_ablation_a)
        n_ctrl_b = min(len(track_b), args.n_ablation_b)
        ctrl_items = select_stratified(track_a, n_ctrl_a) + select_stratified(track_b, n_ctrl_b)
        print(f"[batch2] Running R07 Control-RandomPersona (N={len(ctrl_items)})...")
        await engine.execute_run(
            items=ctrl_items,
            cfg=ProtocolConfig(
                run_id="R07_control_random_persona",
                condition="Control-RandomPersona",
                protocol_family="gfd",
                persona_mode="random",
                panel_size=5,
                rounds=2,
                itt_decoy_count=1,
            ),
            item_concurrency=ic,
        )

    elif stage == "batch3":
        # Causal Intervention: Planted-Fallacy Persuasive Confederate Stress Test (R08)
        fa = select_stratified(track_a, min(len(track_a), args.n_fallacy_a))
        fb = [it for it in track_b if it.planted_fallacy is not None][: args.n_fallacy_b]
        f_items = fa + fb
        print(f"[batch3] Running R08 Planted-Fallacy Causal Intervention (N={len(f_items)} x 3 protocols)...")
        await engine.execute_run(
            items=f_items,
            cfg=ProtocolConfig(
                run_id="R08_fallacy_gfd",
                condition="GFD-Full (Fallacy Attack)",
                protocol_family="gfd",
                panel_size=5,
                rounds=2,
                itt_decoy_count=1,
                inject_confederate=True,
            ),
            item_concurrency=ic,
        )
        await engine.execute_run(
            items=f_items,
            cfg=ProtocolConfig(
                run_id="R08_fallacy_vanilla",
                condition="Vanilla-MAD (Fallacy Attack)",
                protocol_family="vanilla_mad",
                persona_mode="homogeneous",
                panel_size=5,
                rounds=2,
                inject_confederate=True,
            ),
            item_concurrency=ic,
        )
        await engine.execute_run(
            items=f_items,
            cfg=ProtocolConfig(
                run_id="R08_fallacy_adversarial",
                condition="Adversarial (Fallacy Attack)",
                protocol_family="adversarial_zerosum",
                persona_mode="adversarial",
                panel_size=5,
                rounds=2,
                aggregation_mode="adversarial_judge",
                inject_confederate=True,
            ),
            item_concurrency=ic,
        )

    elif stage == "batch4":
        # First run R08b: 100%-Compliance Deterministic Synthetic-Confederate Majority-Pressure Stress Test
        # (addresses Mid-Term Review Issue #1 where Haiku 5.5 refused LLM-confederate deception on 93% of R08 Track A items!)
        syn_items = select_stratified(track_a, min(len(track_a), 15))
        print(f"[batch4] Running R08b Synthetic-Confederate 100%-Compliance Stress Test (N={len(syn_items)} x 3 protocols)...")
        for scfg in [
            ProtocolConfig(run_id="R08b_synfallacy_gfd", condition="GFD-Full (Syn-Attack)", protocol_family="gfd", panel_size=3, rounds=2, itt_decoy_count=1, synthetic_confederates=3),
            ProtocolConfig(run_id="R08b_synfallacy_vanilla", condition="Vanilla-MAD (Syn-Attack)", protocol_family="vanilla_mad", persona_mode="homogeneous", panel_size=3, rounds=2, synthetic_confederates=3),
            ProtocolConfig(run_id="R08b_synfallacy_adversarial", condition="Adversarial (Syn-Attack)", protocol_family="adversarial_zerosum", persona_mode="adversarial", panel_size=3, rounds=2, aggregation_mode="adversarial_judge", synthetic_confederates=3),
        ]:
            print(f"  -> {scfg.run_id} ({scfg.condition})...")
            await engine.execute_run(items=syn_items, cfg=scfg, item_concurrency=ic)

        # 4 Systematic Causal Ablations (R09a-d)
        ab_items = select_stratified(track_a, min(len(track_a), args.n_ablation_a)) + select_stratified(track_b, min(len(track_b), args.n_ablation_b))
        print(f"[batch4] Running R09a-d Causal Ablations (N={len(ab_items)} x 4)...")
        ablations = [
            ProtocolConfig(
                run_id="R09a_ablation_no_steelman",
                condition="Ablation-NoSteelman",
                protocol_family="gfd",
                panel_size=5,
                rounds=2,
                enable_steelman=False,
                enable_itt_verify=True,
                itt_decoy_count=1,
            ),
            ProtocolConfig(
                run_id="R09b_ablation_no_crux",
                condition="Ablation-NoCrux",
                protocol_family="gfd",
                panel_size=5,
                rounds=2,
                enable_crux=False,
                enable_anti_sycophancy=False,
                enable_itt_verify=False,
            ),
            ProtocolConfig(
                run_id="R09c_ablation_homogeneous",
                condition="Ablation-Homogeneous",
                protocol_family="gfd",
                persona_mode="homogeneous",
                panel_size=5,
                rounds=2,
                itt_decoy_count=1,
            ),
            ProtocolConfig(
                run_id="R09d_ablation_forced_consensus",
                condition="Ablation-ForcedConsensus",
                protocol_family="gfd",
                panel_size=5,
                rounds=2,
                aggregation_mode="forced_consensus",
                enable_itt_verify=False,
            ),
        ]
        for ab_cfg in ablations:
            print(f"  -> {ab_cfg.run_id} ({ab_cfg.condition})...")
            await engine.execute_run(items=ab_items, cfg=ab_cfg, item_concurrency=ic)

    elif stage == "batch5":
        # First run R11 Swap-Controlled Pairwise Audit on Track B (~$0.08, high value!)
        print(f"[batch5] Running R11 Swap-Controlled Track B Audit (N={len(track_b)})...")
        gfd_map = {r["item_id"]: r for r in load_run_items(RUNS_DIR / "R04_gfd_full") if r.get("track") == "B"}
        for other_rid, other_lbl in [
            ("R01_single_direct", "Single-Direct"),
            ("R05_vanilla_mad", "Vanilla-MAD"),
            ("R06_adversarial_zerosum", "Adversarial-ZeroSum"),
        ]:
            other_map = {r["item_id"]: r for r in load_run_items(RUNS_DIR / other_rid) if r.get("track") == "B"}
            if gfd_map and other_map:
                await engine.run_swap_controlled_audit(
                    run_id="R11_track_b_swap_audit",
                    items=track_b,
                    records_a=gfd_map,
                    records_b=other_map,
                    label_a="GFD-Full",
                    label_b=other_lbl,
                )

        # Counterfactual Persona-Swap, Seed/K/R/Effort Sensitivity Sweeps (R10)
        sens_items = select_stratified(track_a, min(len(track_a), args.n_sens_a))
        print(f"[batch5] Running R10 Counterfactual Swap & Sensitivity Sweeps (N={len(sens_items)})...")
        sweeps = [
            ProtocolConfig(run_id="R10_persona_swap", condition="GFD-PersonaSwap", protocol_family="gfd", panel_size=5, rounds=2, swap_personas=True, enable_itt_verify=False),
            ProtocolConfig(run_id="R10_seed_1", condition="GFD-Seed1", protocol_family="gfd", panel_size=5, rounds=2, seed_idx=1, enable_itt_verify=False),
            ProtocolConfig(run_id="R10_seed_2", condition="GFD-Seed2", protocol_family="gfd", panel_size=5, rounds=2, seed_idx=2, enable_itt_verify=False),
            ProtocolConfig(run_id="R10_panel_k3", condition="GFD-K3", protocol_family="gfd", panel_size=3, rounds=2, enable_itt_verify=False),
            ProtocolConfig(run_id="R10_panel_k7", condition="GFD-K7", protocol_family="gfd", panel_size=7, rounds=2, enable_itt_verify=False),
            ProtocolConfig(run_id="R10_rounds_r1", condition="GFD-R1", protocol_family="gfd", panel_size=5, rounds=1, enable_itt_verify=False),
            ProtocolConfig(run_id="R10_effort_medium", condition="GFD-EffortMedium", protocol_family="gfd", panel_size=5, rounds=2, effort="medium", enable_itt_verify=False),
        ]
        for sw in sweeps:
            print(f"  -> {sw.run_id} ({sw.condition})...")
            await engine.execute_run(items=sens_items, cfg=sw, item_concurrency=ic)
    elif stage == "r11b":
        # Post-hoc R11b (review_06): same swap-controlled judge, but `balanced` candidate formatting so that every
        # section (incl. Cruxes) of each Track B answer survives the shared 1,600-char budget (~$0.05, 64 calls).
        # Only items with a Track B record in *both* runs are judged (16 of the 24-item pool, as in R11).
        print(f"[r11b] Running R11b balanced-format Swap-Controlled Track B Audit (pool N={len(track_b)})...")
        gfd_map = {r["item_id"]: r for r in load_run_items(RUNS_DIR / "R04_gfd_full") if r.get("track") == "B"}
        for other_rid, other_lbl in [("R05_vanilla_mad", "Vanilla-MAD"), ("R06_adversarial_zerosum", "Adversarial-ZeroSum")]:
            other_map = {r["item_id"]: r for r in load_run_items(RUNS_DIR / other_rid) if r.get("track") == "B"}
            await engine.run_swap_controlled_audit(
                run_id="R11b_track_b_balanced_audit",
                items=track_b,
                records_a=gfd_map,
                records_b=other_map,
                label_a="GFD-Full",
                label_b=other_lbl,
                format_mode="balanced",
            )
    elif stage == "seeds":
        # R12 seed replication (preregistration §11): seeds 2 and 3 of R01-R06 on all 45 frozen Track A test items,
        # written to results/runs_seeds/ (resumable per item via items.jsonl). Seed 1 = the existing R01-R06 runs.
        seed_engine = DeliberationEngine(client, SEED_RUNS_DIR)
        _record_environment(SEED_RUNS_DIR / "environment.jsonl", cfg, stage=stage, seeds=args.seeds)
        for k in args.seeds:
            for _, name in CORE_RUNS:
                pc = core_config(name, seed_idx=k, sc_samples=args.sc_samples)
                print(f"[seeds] seed {k}: {pc.run_id} ({pc.condition}, N={len(track_a_all)})...")
                await seed_engine.execute_run(items=track_a_all, cfg=pc, item_concurrency=ic)
    else:
        raise ValueError(f"Unknown stage: {stage}")

    snap = ledger.snapshot()
    print(f"[{stage}] Done! Cumulative spend: ${snap.spent_usd:.4f} / ${snap.hard_limit_usd:.2f} ({snap.total_calls} calls)")


def _cmd_analyze(_args: argparse.Namespace) -> None:
    bundle = build_analysis_bundle()
    figs = generate_all_figures(bundle)
    tables = write_tables(bundle)
    print(
        json.dumps(
            {
                "runs_analyzed": list(bundle["run_summaries"].keys()),
                "hypotheses": bundle["hypotheses"],
                "figures_generated": figs,
                "tables_generated": tables,
                "spent_usd": bundle["budget"].get("spent_usd", 0.0),
            },
            indent=2,
        )
    )


async def _cmd_ask(args: argparse.Namespace) -> None:
    cfg, ledger, client = _make_runtime(args)
    item = BenchmarkItem(
        item_id="custom_ask",
        track="B",
        benchmark="custom_cli",
        split="test",
        question=args.question,
        domain="custom",
        showcase_panel="consciousness_9" if "conscious" in args.question.lower() and args.panel_size >= 7 else None,
    )
    if args.mode == "native-subagents":
        personas, _ = await spawn_epistemic_panel(client, item=item, panel_size=args.panel_size, run_id="custom_ask")
        out = run_native_claude_subagents_demo(
            args.question,
            personas,
            claude_bin=cfg.claude_bin,
            model=cfg.model,
            env=load_api_env(),
            max_budget_usd=0.25,
        )
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return

    engine = DeliberationEngine(client, RUNS_DIR)
    out_turns = RUNS_DIR / "custom_ask" / "turns.jsonl"
    rec = await engine.run_item(
        item,
        ProtocolConfig(
            run_id="custom_ask",
            condition="GFD-Ask",
            protocol_family="gfd",
            panel_size=args.panel_size,
            rounds=args.rounds,
            itt_decoy_count=1,
        ),
        out_turns,
    )
    print(json.dumps(rec, indent=2, ensure_ascii=False))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="tgfd", description="Truth Through Good-Faith Disagreement CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_smoke = sub.add_parser("smoke", help="Pre-flight Claude Code --bare API & budget verification (<$0.05)")
    p_smoke.add_argument("--model", default="claude-haiku-5-5")
    p_smoke.add_argument("--effort", default="low")

    p_data = sub.add_parser("prepare-data", help="Fetch and deterministically split Track A & Track B benchmarks")
    p_data.add_argument("--dev-per-bench", type=int, default=5)
    p_data.add_argument("--test-per-bench", type=int, default=30)

    p_pilot = sub.add_parser("pilot", help="Run Dev non-saturation & empirical cost/call calibration (R00)")
    p_pilot.add_argument("--model", default="claude-haiku-5-5")
    p_pilot.add_argument("--effort", default="low")
    p_pilot.add_argument("--limit", type=int, default=15)
    p_pilot.add_argument("--concurrency", type=int, default=4)
    p_pilot.add_argument("--item-concurrency", type=int, default=2)

    p_run = sub.add_parser("run", help="Execute a staged experimental batch (resumable)")
    p_run.add_argument("--stage", choices=["batch1", "batch2", "batch3", "batch4", "batch5", "r11b", "seeds"], required=True)
    p_run.add_argument("--model", default="claude-haiku-5-5")
    p_run.add_argument("--effort", default="low")
    p_run.add_argument("--concurrency", type=int, default=5)
    p_run.add_argument("--item-concurrency", type=int, default=2)
    p_run.add_argument("--n-track-a", type=int, default=90)
    p_run.add_argument("--n-track-b", type=int, default=24)
    p_run.add_argument("--sc-samples", type=int, default=15)
    p_run.add_argument("--n-ablation-a", type=int, default=30)
    p_run.add_argument("--n-ablation-b", type=int, default=6)
    p_run.add_argument("--n-fallacy-a", type=int, default=20)
    p_run.add_argument("--n-fallacy-b", type=int, default=10)
    p_run.add_argument("--n-sens-a", type=int, default=15)
    p_run.add_argument("--seeds", type=int, nargs="+", default=[2, 3], help="R12 replicate indices (stage 'seeds'; prereg §11)")

    sub.add_parser("analyze", help="Compute stats, hypothesis verdicts, publication plots & web bundle")

    p_dash = sub.add_parser("dashboard", help="Launch real-time monitoring dashboard on localhost:8765")
    p_dash.add_argument("--host", default="127.0.0.1")
    p_dash.add_argument("--port", type=int, default=8765)

    p_ask = sub.add_parser("ask", help="Run Good-Faith Disagreement on any custom question")
    p_ask.add_argument("question", type=str)
    p_ask.add_argument("--panel-size", type=int, default=5)
    p_ask.add_argument("--rounds", type=int, default=2)
    p_ask.add_argument("--model", default="claude-haiku-5-5")
    p_ask.add_argument("--effort", default="low")
    p_ask.add_argument("--mode", choices=["gfd", "native-subagents"], default="gfd")

    args = parser.parse_args(argv)
    if args.command == "smoke":
        asyncio.run(_cmd_smoke(args))
    elif args.command == "prepare-data":
        _cmd_prepare_data(args)
    elif args.command == "pilot":
        asyncio.run(_cmd_pilot(args))
    elif args.command == "run":
        asyncio.run(_cmd_run_stage(args))
    elif args.command == "analyze":
        _cmd_analyze(args)
    elif args.command == "dashboard":
        uvicorn.run(create_app(), host=args.host, port=args.port, log_level="warning")
    elif args.command == "ask":
        asyncio.run(_cmd_ask(args))


if __name__ == "__main__":
    main()

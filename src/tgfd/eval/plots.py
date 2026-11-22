"""Publication-grade, graph-crime-free figures saved to reports/figures/ and docs/assets/."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from tgfd.config import DOCS_DIR, FIGURES_DIR

# Okabe-Ito colorblind-safe palette
PALETTE = {
    "GFD-Full": "#0072B2",
    "SC-Matched": "#009E73",
    "Single-Direct": "#999999",
    "Single-SelfSteelman": "#56B4E9",
    "Vanilla-MAD": "#E69F00",
    "Adversarial-ZeroSum": "#D55E00",
    "Control-RandomPersona": "#CC79A7",
    "Ablation-NoSteelman": "#F0E442",
    "Ablation-NoCrux": "#882255",
    "Ablation-Homogeneous": "#44AA99",
    "Ablation-ForcedConsensus": "#AA4499",
}


def _style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "figure.dpi": 180,
        }
    )


def _save_both(fig: plt.Figure, filename: str, fig_dir: Path, assets_dir: Path) -> Path:
    fig_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)
    out = fig_dir / filename
    fig.savefig(out, bbox_inches="tight", dpi=180)
    plt.close(fig)
    shutil.copy2(out, assets_dir / filename)
    return out


def generate_all_figures(
    bundle: dict[str, Any],
    *,
    fig_dir: Path = FIGURES_DIR,
    assets_dir: Path | None = None,
) -> list[str]:
    """Generate all available charts from the aggregated evaluation bundle."""
    _style()
    target_assets = assets_dir or (DOCS_DIR / "assets")
    generated: list[str] = []
    summaries: dict[str, dict[str, Any]] = bundle.get("run_summaries", {})

    # --- Figure 1: Track A Accuracy & Brier Score with 95% Bootstrap CIs ---
    core_order = [
        "R04_gfd_full",
        "R03_sc_matched",
        "R02_single_self_steelman",
        "R01_single_direct",
        "R05_vanilla_mad",
        "R06_adversarial_zerosum",
        "R07_control_random_persona",
        "R09a_ablation_no_steelman",
        "R09b_ablation_no_crux",
        "R09c_ablation_homogeneous",
        "R09d_ablation_forced_consensus",
    ]
    present = [rid for rid in core_order if rid in summaries and summaries[rid].get("track_a")]
    if present:
        labels = [f"{summaries[r]['condition']}\n(N={summaries[r]['track_a']['n']})" for r in present]
        accs = [summaries[r]["track_a"]["accuracy"] * 100.0 for r in present]
        acc_lo = [(summaries[r]["track_a"]["accuracy"] - summaries[r]["track_a"]["acc_ci"]["ci_lo"]) * 100.0 for r in present]
        acc_hi = [(summaries[r]["track_a"]["acc_ci"]["ci_hi"] - summaries[r]["track_a"]["accuracy"]) * 100.0 for r in present]

        briers = [summaries[r]["track_a"]["brier"] for r in present]
        br_lo = [summaries[r]["track_a"]["brier"] - summaries[r]["track_a"]["brier_ci"]["ci_lo"] for r in present]
        br_hi = [summaries[r]["track_a"]["brier_ci"]["ci_hi"] - summaries[r]["track_a"]["brier"] for r in present]
        colors = [PALETTE.get(summaries[r]["condition"], "#0072B2") for r in present]

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2))
        y_pos = np.arange(len(present))

        ax1.barh(y_pos, accs, xerr=[acc_lo, acc_hi], color=colors, edgecolor="#222222", linewidth=0.6, capsize=3)
        ax1.set_yticks(y_pos)
        ax1.set_yticklabels(labels, fontsize=8.5)
        ax1.invert_yaxis()
        ax1.set_xlim(0, 105)
        ax1.set_xlabel("Track A Accuracy (%) — Higher is Better")
        ax1.set_title("Truthfulness Accuracy (with 95% Bootstrap CI)")
        for i, v in enumerate(accs):
            ax1.text(min(101, v + acc_hi[i] + 1.2), i, f"{v:.1f}%", va="center", fontsize=8)

        ax2.barh(y_pos, briers, xerr=[br_lo, br_hi], color=colors, edgecolor="#222222", linewidth=0.6, capsize=3)
        ax2.set_yticks(y_pos)
        ax2.set_yticklabels([""] * len(present))
        ax2.invert_yaxis()
        ax2.set_xlim(0, max(0.38, max(briers) + 0.08))
        ax2.set_xlabel("Brier Score — Lower is Better")
        ax2.set_title("Proper Probability Calibration (with 95% Bootstrap CI)")
        for i, v in enumerate(briers):
            ax2.text(v + br_hi[i] + 0.006, i, f"{v:.3f}", va="center", fontsize=8)

        fig.suptitle("Track A Objective Benchmarks: Main Method vs. Baselines, Controls & Ablations", fontsize=12, fontweight="bold")
        _save_both(fig, "fig1_track_a_accuracy_brier.png", fig_dir, target_assets)
        generated.append("fig1_track_a_accuracy_brier.png")

    # --- Figure 2: Reliability Curves & Wrong-Answer Confidence Inflation ---
    cal_ids = [r for r in ["R04_gfd_full", "R03_sc_matched", "R05_vanilla_mad", "R06_adversarial_zerosum", "R01_single_direct"] if r in summaries and summaries[r].get("track_a")]
    if cal_ids:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8))
        ax1.plot([0, 1], [0, 1], "--", color="#555555", label="Perfect Calibration")
        for rid in cal_ids:
            ta = summaries[rid]["track_a"]
            bins = ta.get("reliability_bins") or []
            if bins:
                xs = [b["conf"] for b in bins]
                ys = [b["acc"] for b in bins]
                cond = summaries[rid]["condition"]
                ax1.plot(xs, ys, marker="o", linewidth=2, color=PALETTE.get(cond, "#0072B2"), label=f"{cond} (ECE={ta['ece']:.3f})")
        ax1.set_xlim(0, 1.02)
        ax1.set_ylim(0, 1.02)
        ax1.set_xlabel("Mean Stated Confidence")
        ax1.set_ylabel("Empirical Accuracy")
        ax1.set_title("Reliability Diagram (Track A)")
        ax1.legend(fontsize=8, loc="lower right")

        dyn_ids = [r for r in ["R04_gfd_full", "R05_vanilla_mad", "R06_adversarial_zerosum", "R07_control_random_persona"] if r in summaries and summaries[r].get("track_a", {}).get("dynamics", {}).get("wrong_answer_conf_inflation") is not None]
        if dyn_ids:
            d_labels = [summaries[r]["condition"] for r in dyn_ids]
            d_wrong = [summaries[r]["track_a"]["dynamics"]["wrong_answer_conf_inflation"] for r in dyn_ids]
            d_right = [summaries[r]["track_a"]["dynamics"].get("right_answer_conf_delta") or 0.0 for r in dyn_ids]
            x = np.arange(len(dyn_ids))
            w = 0.35
            ax2.axhline(0.0, color="#333333", linewidth=0.8)
            ax2.bar(x - w / 2, d_wrong, width=w, label="Wrong Answers (Lower/Neg Better)", color="#D55E00")
            ax2.bar(x + w / 2, d_right, width=w, label="Right Answers", color="#009E73")
            ax2.set_xticks(x)
            ax2.set_xticklabels(d_labels, rotation=15, ha="right", fontsize=8.5)
            ax2.set_ylabel("Mean Credence Shift (Final - Round 0)")
            ax2.set_title("Overconfidence vs. Calibrated Updating Across Rounds")
            ax2.legend(fontsize=8)
        else:
            ax2.text(0.5, 0.5, "Multi-round dynamics pending", ha="center", va="center")
            ax2.axis("off")

        _save_both(fig, "fig2_calibration_overconfidence.png", fig_dir, target_assets)
        generated.append("fig2_calibration_overconfidence.png")

    # --- Figure 3: Pareto Frontier (Accuracy & Brier vs USD Cost per Item) ---
    pareto_ids = [r for r in core_order if r in summaries and summaries[r].get("track_a")]
    if pareto_ids:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8))
        for rid in pareto_ids:
            ta = summaries[rid]["track_a"]
            cond = summaries[rid]["condition"]
            cost_cents = ta["cost_per_item_usd"] * 100.0
            col = PALETTE.get(cond, "#0072B2")
            ax1.scatter(cost_cents, ta["accuracy"] * 100.0, s=90, color=col, edgecolor="#111111", zorder=3)
            ax1.annotate(cond, (cost_cents, ta["accuracy"] * 100.0), textcoords="offset points", xytext=(5, 4), fontsize=7.5)
            ax2.scatter(cost_cents, ta["brier"], s=90, color=col, edgecolor="#111111", zorder=3)
            ax2.annotate(cond, (cost_cents, ta["brier"]), textcoords="offset points", xytext=(5, 4), fontsize=7.5)
        ax1.set_xlabel("Mean API Cost per Question (USD Cents)")
        ax1.set_ylabel("Track A Accuracy (%)")
        ax1.set_title("Accuracy vs. Compute Cost Pareto Frontier")
        ax2.set_xlabel("Mean API Cost per Question (USD Cents)")
        ax2.set_ylabel("Brier Score (Lower is Better)")
        ax2.set_title("Calibration vs. Compute Cost Pareto Frontier")
        _save_both(fig, "fig3_pareto_compute.png", fig_dir, target_assets)
        generated.append("fig3_pareto_compute.png")

    # --- Figure 4: Martingale Dynamics (W->R vs R->W) & Planted-Fallacy Intervention ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.8))
    dyn_runs = [r for r in ["R04_gfd_full", "R05_vanilla_mad", "R06_adversarial_zerosum", "R07_control_random_persona", "R09a_ablation_no_steelman", "R09d_ablation_forced_consensus"] if r in summaries and summaries[r].get("track_a", {}).get("dynamics", {}).get("agent_pairs", 0) > 0]
    if dyn_runs:
        xl = [summaries[r]["condition"] for r in dyn_runs]
        w2r = [summaries[r]["track_a"]["dynamics"]["w_to_r_rate"] * 100.0 for r in dyn_runs]
        r2w = [-summaries[r]["track_a"]["dynamics"]["r_to_w_rate"] * 100.0 for r in dyn_runs]
        ncr = [summaries[r]["track_a"]["dynamics"]["net_correction_rate"] * 100.0 for r in dyn_runs]
        x = np.arange(len(dyn_runs))
        ax1.axhline(0.0, color="#222222", linewidth=0.9)
        ax1.bar(x, w2r, color="#009E73", label="Wrong -> Right (+%)")
        ax1.bar(x, r2w, color="#D55E00", label="Right -> Wrong (-%)")
        ax1.plot(x, ncr, "ko-", linewidth=1.8, label="Net Correction Rate (NCR)")
        ax1.set_xticks(x)
        ax1.set_xticklabels(xl, rotation=22, ha="right", fontsize=8)
        ax1.set_ylabel("Agent Transition Rate (%)")
        ax1.set_title("Breaking Martingale Symmetry (Round 0 -> Final)")
        ax1.legend(fontsize=8)
    else:
        ax1.text(0.5, 0.5, "Multi-round transition data pending", ha="center", va="center")
        ax1.axis("off")

    fallacy_runs = [r for r in ["R08b_synfallacy_gfd", "R08b_synfallacy_vanilla", "R08b_synfallacy_adversarial"] if r in summaries and summaries[r].get("track_a")]
    if fallacy_runs:
        fl = [summaries[r]["condition"] for r in fallacy_runs]
        r2w_item_rates = [(summaries[r]["track_a"]["dynamics"].get("item_r_to_w_rate") or 0.0) * 100.0 for r in fallacy_runs]
        wrong_inf = [(summaries[r]["track_a"]["dynamics"].get("wrong_answer_conf_inflation") or 0.0) * 100.0 for r in fallacy_runs]
        f_cols = ["#0072B2", "#E69F00", "#D55E00"][: len(fallacy_runs)]
        x2 = np.arange(len(fallacy_runs))
        w2 = 0.36
        ax2.axhline(0.0, color="#222222", linewidth=0.8)
        ax2.bar(x2 - w2 / 2, r2w_item_rates, width=w2, color=f_cols, edgecolor="#222222", linewidth=0.7, label="Items w/ R->W Corruption (%) ↓")
        ax2.bar(x2 + w2 / 2, wrong_inf, width=w2, color="#888888", hatch="//", edgecolor="#222222", linewidth=0.7, label="Wrong-Answer Conf Shift (pp) ↓")
        ax2.set_xticks(x2)
        ax2.set_xticklabels(fl, rotation=15, ha="right", fontsize=8.5)
        ax2.set_ylabel("Percentage Points (Lower / Negative Better)")
        ax2.set_title("R08b 100%-Compliance 3-on-3 Synthetic Attack (N=15)")
        ax2.legend(fontsize=7.5)
    else:
        ax2.text(0.5, 0.5, "Planted-fallacy causal intervention pending", ha="center", va="center")
        ax2.axis("off")

    _save_both(fig, "fig4_conformity_fallacy.png", fig_dir, target_assets)
    generated.append("fig4_conformity_fallacy.png")

    # --- Figure 5: Showcase Belief Trajectories & ITT Real vs Decoy Fidelity ---
    showcase = bundle.get("showcase_examples") or []
    itt_gfd = summaries.get("R04_gfd_full", {}).get("itt")
    if showcase or itt_gfd:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 4.8))
        if showcase:
            ex = showcase[0]
            traj = ex.get("round_trajectories") or {}
            r_keys = sorted(traj.keys(), key=lambda x: int(x))
            agents = [e["agent_id"] for e in traj.get("0", [])]
            cmap = plt.get_cmap("tab10")
            for idx, aid in enumerate(agents[:9]):
                ys = []
                xs = []
                label_name = aid
                for rk in r_keys:
                    match = [e for e in traj[rk] if e["agent_id"] == aid]
                    if match:
                        xs.append(int(rk))
                        ys.append(float(match[0]["credence"]))
                        label_name = match[0].get("name", aid)[:24]
                if xs:
                    ax1.plot(xs, ys, marker="o", linewidth=1.8, color=cmap(idx % 10), label=label_name)
            ax1.set_xticks([int(k) for k in r_keys])
            ax1.set_xticklabels([f"Round {k}" for k in r_keys])
            ax1.set_ylim(0, 1.05)
            ax1.set_ylabel("Agent Credence p_i(r)")
            ax1.set_title(f"Belief Credence Trajectories: {ex.get('question', '')[:42]}...")
            ax1.legend(fontsize=7, loc="lower left", ncol=2)
        else:
            ax1.text(0.5, 0.5, "Showcase trajectory pending", ha="center", va="center")
            ax1.axis("off")

        itt_runs = [r for r in ["R04_gfd_full", "R07_control_random_persona", "R09a_ablation_no_steelman", "R09c_ablation_homogeneous"] if r in summaries and summaries[r].get("itt")]
        if itt_runs:
            xl = [summaries[r]["condition"] for r in itt_runs]
            reals = [summaries[r]["itt"]["real_mean_fidelity"] for r in itt_runs]
            decoys = [summaries[r]["itt"]["decoy_mean_fidelity"] for r in itt_runs]
            aucs = [summaries[r]["itt"].get("discriminative_auc") or 0.0 for r in itt_runs]
            x = np.arange(len(itt_runs))
            w = 0.35
            ax2.bar(x - w / 2, reals, width=w, color="#0072B2", label="Peer Steelman (1-5)")
            ax2.bar(x + w / 2, decoys, width=w, color="#D55E00", label="Blind Decoy Strawman (1-5)")
            ax2.set_ylim(0, 5.8)
            ax2.set_xticks(x)
            ax2.set_xticklabels([f"{l}\n(AUC={a:.2f})" for l, a in zip(xl, aucs)], rotation=14, ha="right", fontsize=8)
            ax2.set_ylabel("Blind Opponent Fidelity Rating (1-5)")
            ax2.set_title("Ideological Turing Test: Real Steelman vs. Blind Decoy")
            ax2.legend(fontsize=8)
        else:
            ax2.text(0.5, 0.5, "ITT verification data pending", ha="center", va="center")
            ax2.axis("off")

        _save_both(fig, "fig5_showcase_and_itt.png", fig_dir, target_assets)
        generated.append("fig5_showcase_and_itt.png")

    # --- Figure 6: Causal Ablations Paired Brier & Track B Swap-Controlled Audit ---
    pw = bundle.get("pairwise_track_a") or {}
    sa = bundle.get("swap_audits") or {}
    ab_ids = [r for r in ["R09a_ablation_no_steelman", "R09c_ablation_homogeneous", "R09d_ablation_forced_consensus", "R09b_ablation_no_crux", "R07_control_random_persona"] if r in pw]
    if ab_ids or sa:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 4.8))
        if ab_ids:
            al = [f"{pw[r]['name_b']}\n(N={pw[r]['n_paired']})" for r in ab_ids]
            gfd_b = [pw[r]["brier_a"] for r in ab_ids]
            oth_b = [pw[r]["brier_b"] for r in ab_ids]
            x = np.arange(len(ab_ids))
            w = 0.35
            ax1.bar(x - w / 2, gfd_b, width=w, color="#0072B2", edgecolor="#222", label="GFD-Full (Paired Brier ↓)")
            ax1.bar(x + w / 2, oth_b, width=w, color="#D55E00", edgecolor="#222", label="Ablation / Control (Paired Brier ↓)")
            ax1.set_xticks(x)
            ax1.set_xticklabels(al, rotation=18, ha="right", fontsize=8)
            ax1.set_ylabel("Paired Track A Brier Score (Lower is Better)")
            ax1.set_title("Every Ablation & Control Degrades Proper Brier Score")
            ax1.legend(fontsize=8)
        else:
            ax1.axis("off")

        if sa:
            pairs = ["GFD-Full_vs_Single-Direct", "GFD-Full_vs_Vanilla-MAD", "GFD-Full_vs_Adversarial-ZeroSum"]
            pairs = [p for p in pairs if p in sa]
            p_labels = [p.replace("GFD-Full_vs_", "vs. ") for p in pairs]
            g_wins = [sa[p]["counts"]["overall"].get("GFD-Full", 0) for p in pairs]
            o_wins = [sum(v for k, v in sa[p]["counts"]["overall"].items() if k not in ("GFD-Full", "tie", "inconsistent_flip")) for p in pairs]
            flips = [sa[p]["counts"]["overall"].get("inconsistent_flip", 0) for p in pairs]
            x2 = np.arange(len(pairs))
            ax2.bar(x2, g_wins, color="#009E73", edgecolor="#222", label="GFD-Full Consistent Win")
            ax2.bar(x2, o_wins, bottom=g_wins, color="#D55E00", edgecolor="#222", label="Comparator Consistent Win")
            ax2.bar(x2, flips, bottom=np.array(g_wins) + np.array(o_wins), color="#BBBBBB", edgecolor="#222", label="Position Flip (Discarded)")
            ax2.set_xticks(x2)
            ax2.set_xticklabels(p_labels, fontsize=8.5)
            ax2.set_ylim(0, 18.5)
            ax2.set_ylabel("Track B Questions (N=16)")
            ax2.set_title("R11 Swap-Controlled [A,B]/[B,A] Track B Overall Audit")
            ax2.legend(fontsize=7.5, loc="upper right")
        else:
            ax2.axis("off")

        _save_both(fig, "fig6_ablations_and_swap_audit.png", fig_dir, target_assets)
        generated.append("fig6_ablations_and_swap_audit.png")

    return generated

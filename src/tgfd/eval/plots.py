"""Publication-grade, graph-crime-free figures saved to reports/figures/ and docs/assets/."""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from tgfd.config import DOCS_DIR, FIGURES_DIR
from tgfd.eval.stats import bootstrap_ci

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
            "font.size": 9.5,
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
    """Generate all 8 audited, graph-crime-free figures from the aggregated evaluation bundle."""
    _style()
    target_assets = assets_dir or (DOCS_DIR / "assets")
    generated: list[str] = []
    summaries: dict[str, dict[str, Any]] = bundle.get("run_summaries", {})

    # --- Figure 1: Core N=45 Track A Accuracy, Top-1 Brier & Imputed Multiclass Brier (ZERO mixed-N!) ---
    core_n45 = [
        "R04_gfd_full",
        "R05_vanilla_mad",
        "R06_adversarial_zerosum",
        "R03_sc_matched",
        "R01_single_direct",
        "R02_single_self_steelman",
    ]
    present_core = [rid for rid in core_n45 if rid in summaries and summaries[rid].get("track_a")]
    if present_core:
        labels = [f"{summaries[r]['condition']}\n(N={summaries[r]['track_a']['n']})" for r in present_core]
        accs = [summaries[r]["track_a"]["accuracy"] * 100.0 for r in present_core]
        acc_lo = [max(0.0, (summaries[r]["track_a"]["accuracy"] - summaries[r]["track_a"]["acc_ci"]["ci_lo"]) * 100.0) for r in present_core]
        acc_hi = [max(0.0, (summaries[r]["track_a"]["acc_ci"]["ci_hi"] - summaries[r]["track_a"]["accuracy"]) * 100.0) for r in present_core]

        b1 = [summaries[r]["track_a"]["brier"] for r in present_core]
        b1_lo = [max(0.0, summaries[r]["track_a"]["brier"] - summaries[r]["track_a"]["brier_ci"]["ci_lo"]) for r in present_core]
        b1_hi = [max(0.0, summaries[r]["track_a"]["brier_ci"]["ci_hi"] - summaries[r]["track_a"]["brier"]) for r in present_core]

        has_bm = all(summaries[r]["track_a"].get("brier_multiclass") is not None for r in present_core)
        colors = [PALETTE.get(summaries[r]["condition"], "#0072B2") for r in present_core]

        ncols = 3 if has_bm else 2
        fig, axes = plt.subplots(1, ncols, figsize=(15.2 if has_bm else 12.0, 4.4))
        y_pos = np.arange(len(present_core))

        ax1 = axes[0]
        ax1.barh(y_pos, accs, xerr=[acc_lo, acc_hi], color=colors, edgecolor="#222222", linewidth=0.6, capsize=3)
        ax1.set_yticks(y_pos)
        ax1.set_yticklabels(labels, fontsize=8.5)
        ax1.invert_yaxis()
        ax1.set_xlim(0, 114)
        ax1.set_xlabel("Track A Accuracy (%) ↑")
        ax1.set_title("Accuracy (95% Boot CI)")
        for i, v in enumerate(accs):
            ax1.text(v + acc_hi[i] + 1.5, i, f"{v:.1f}%", va="center", fontsize=8)

        ax2 = axes[1]
        ax2.barh(y_pos, b1, xerr=[b1_lo, b1_hi], color=colors, edgecolor="#222222", linewidth=0.6, capsize=3)
        ax2.set_yticks(y_pos)
        ax2.set_yticklabels([""] * len(present_core))
        ax2.invert_yaxis()
        ax2.set_xlim(0, max(0.30, max(b1[i] + b1_hi[i] for i in range(len(b1))) + 0.055))
        ax2.set_xlabel("Top-1 Binary Brier [0,1] ↓")
        ax2.set_title("Top-1 Confidence Brier (95% CI)")
        for i, v in enumerate(b1):
            ax2.text(v + b1_hi[i] + 0.006, i, f"{v:.3f}", va="center", fontsize=8)

        if has_bm:
            bm = [summaries[r]["track_a"]["brier_multiclass"] for r in present_core]
            bm_lo = [max(0.0, summaries[r]["track_a"]["brier_multiclass"] - summaries[r]["track_a"]["brier_multiclass_ci"]["ci_lo"]) for r in present_core]
            bm_hi = [max(0.0, summaries[r]["track_a"]["brier_multiclass_ci"]["ci_hi"] - summaries[r]["track_a"]["brier_multiclass"]) for r in present_core]
            ax3 = axes[2]
            ax3.barh(y_pos, bm, xerr=[bm_lo, bm_hi], color=colors, edgecolor="#222222", linewidth=0.6, capsize=3)
            ax3.set_yticks(y_pos)
            ax3.set_yticklabels([""] * len(present_core))
            ax3.invert_yaxis()
            ax3.set_xlim(0, max(0.55, max(bm[i] + bm_hi[i] for i in range(len(bm))) + 0.09))
            ax3.set_xlabel("Imputed Multiclass Brier [0,2] ↓")
            ax3.set_title("Imputed Multiclass Brier (95% CI)")
            for i, v in enumerate(bm):
                ax3.text(v + bm_hi[i] + 0.012, i, f"{v:.3f}", va="center", fontsize=8)

        fig.suptitle(
            "Core Track A Benchmarks (Strictly Comparable N=45 Test Set; Paired Ablations Shown Separately in Fig. 6)",
            fontsize=11.2,
            fontweight="bold",
            y=1.02,
        )
        fig.tight_layout()
        _save_both(fig, "fig1_track_a_accuracy_brier.png", fig_dir, target_assets)
        generated.append("fig1_track_a_accuracy_brier.png")

    # --- Figure 2: Core N=45 Reliability Diagram (Exact Guo 2017 Right-Closed Bins) & Item Credence Shifts ---
    cal_ids = [r for r in ["R04_gfd_full", "R05_vanilla_mad", "R06_adversarial_zerosum", "R03_sc_matched", "R01_single_direct"] if r in summaries and summaries[r].get("track_a")]
    if cal_ids:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 5.6))
        ax1.plot([0, 1], [0, 1], "--", color="#555555", linewidth=1.2, label="Perfect Calibration")
        for rid in cal_ids:
            ta = summaries[rid]["track_a"]
            bins = ta.get("reliability_bins") or []
            if bins:
                xs = [b["conf"] for b in bins]
                ys = [b["acc"] for b in bins]
                # Scatter `s` is area in points^2: strictly proportional to bin count
                sz = [18.0 * b["count"] for b in bins]
                cond = summaries[rid]["condition"]
                col = PALETTE.get(cond, "#0072B2")
                bias_pp = (ta.get("signed_overconfidence") or 0.0) * 100.0
                ax1.plot(
                    xs, ys, linewidth=1.6, alpha=0.85, color=col,
                    # "Frozen" = the pre-results estimator named by the preregistered H3 rule (review_06).
                    label=f"{cond} (Frozen={ta.get('ece_prereg_frozen', ta['ece']):.3f}, Guo={ta['ece']:.3f}, Sweep={ta.get('ece_sweep', ta['ece']):.3f}, bias={bias_pp:+.1f}pp)",
                )
                ax1.scatter(xs, ys, s=sz, color=col, edgecolor="#111111", linewidth=0.5, zorder=4)
        ax1.set_xlim(0, 1.03)
        ax1.set_ylim(-0.04, 1.06)
        ax1.set_xlabel("Mean Stated Confidence (Marker Area ∝ Bin Count)")
        ax1.set_ylabel("Empirical Accuracy")
        ax1.set_title("Core N=45 Reliability (10 Exact Guo Right-Closed Bins)")
        # Place legend below plot so ZERO low-confidence bin points or lines are occluded
        ax1.legend(fontsize=7.2, loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=True)

        dyn_ids = [
            r for r in ["R04_gfd_full", "R05_vanilla_mad", "R06_adversarial_zerosum"]
            if r in summaries and (summaries[r].get("track_a", {}).get("dynamics") or {}).get("item_wrong_answer_conf_inflation") is not None
        ]
        if dyn_ids:
            d_labels = [
                f"{summaries[r]['condition']}\n(n_W={summaries[r]['track_a']['dynamics'].get('n_wrong_items', 0)}, "
                f"n_R={summaries[r]['track_a']['dynamics'].get('n_right_items', 0)})"
                for r in dyn_ids
            ]
            d_w, w_lo, w_hi = [], [], []
            d_r, r_lo, r_hi = [], [], []
            for r in dyn_ids:
                dyn = summaries[r]["track_a"]["dynamics"]
                w_arr = dyn.get("item_wrong_conf_deltas") or []
                r_arr = dyn.get("item_right_conf_deltas") or []
                cw = bootstrap_ci(w_arr) if w_arr else {"mean": 0.0, "ci_lo": 0.0, "ci_hi": 0.0}
                cr = bootstrap_ci(r_arr) if r_arr else {"mean": 0.0, "ci_lo": 0.0, "ci_hi": 0.0}
                mw = float(cw["mean"] or 0.0)
                mr = float(cr["mean"] or 0.0)
                d_w.append(mw)
                w_lo.append(max(0.0, mw - float(cw["ci_lo"] if cw["ci_lo"] is not None else mw)))
                w_hi.append(max(0.0, float(cw["ci_hi"] if cw["ci_hi"] is not None else mw) - mw))
                d_r.append(mr)
                r_lo.append(max(0.0, mr - float(cr["ci_lo"] if cr["ci_lo"] is not None else mr)))
                r_hi.append(max(0.0, float(cr["ci_hi"] if cr["ci_hi"] is not None else mr) - mr))

            x = np.arange(len(dyn_ids))
            w = 0.34
            ax2.axhline(0.0, color="#333333", linewidth=0.9)
            ax2.bar(x - w / 2, d_w, width=w, yerr=[w_lo, w_hi], capsize=3, label="Wrong Final Synthesis Items (Lower/Neg Better)", color="#D55E00", edgecolor="#222", linewidth=0.6)
            ax2.bar(x + w / 2, d_r, width=w, yerr=[r_lo, r_hi], capsize=3, label="Correct Final Synthesis Items", color="#009E73", edgecolor="#222", linewidth=0.6)
            y_min = min(d_w[i] - w_lo[i] for i in range(len(d_w))) - 0.025
            y_max = max(max(d_r[i] + r_hi[i] for i in range(len(d_r))), max(d_w[i] + w_hi[i] for i in range(len(d_w)))) + 0.045
            ax2.set_ylim(min(-0.08, y_min), max(0.11, y_max))
            ax2.set_xticks(x)
            ax2.set_xticklabels(d_labels, fontsize=8.3)
            ax2.set_ylabel("Item Panel-Mean Credence Shift (R2 − R0)")
            ax2.set_title("Core N=45 Item-Level Credence Shifts (95% Boot CI)")
            ax2.legend(fontsize=7.8, loc="upper left", framealpha=0.92)
        else:
            ax2.axis("off")

        fig.tight_layout()
        _save_both(fig, "fig2_calibration_overconfidence.png", fig_dir, target_assets)
        generated.append("fig2_calibration_overconfidence.png")

    # --- Figure 3: Compute Pareto Frontier Strictly Over Comparable Core N=45 Conditions ---
    pareto_ids = [r for r in core_n45 if r in summaries and summaries[r].get("track_a")]
    if pareto_ids:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.8))
        offsets_acc = {
            "Single-Direct": (8, 5),
            "Single-SelfSteelman": (8, -4),
            "Vanilla-MAD": (-6, 9),
            "SC-Matched": (8, -6),
            "Adversarial-ZeroSum": (-38, 10),
            "GFD-Full": (-52, -14),
        }
        offsets_bm = {
            "Single-Direct": (8, 5),
            "Single-SelfSteelman": (8, -4),
            "Vanilla-MAD": (-18, -15),
            "SC-Matched": (8, 5),
            "Adversarial-ZeroSum": (-52, -14),
            "GFD-Full": (-50, 9),
        }
        xs_c = [summaries[r]["track_a"]["cost_per_item_usd"] * 100.0 for r in pareto_ids]
        for rid in pareto_ids:
            ta = summaries[rid]["track_a"]
            cond = summaries[rid]["condition"]
            cost_cents = ta["cost_per_item_usd"] * 100.0
            col = PALETTE.get(cond, "#0072B2")
            ax1.scatter(cost_cents, ta["accuracy"] * 100.0, s=100, color=col, edgecolor="#111111", zorder=4)
            ax1.annotate(
                cond,
                (cost_cents, ta["accuracy"] * 100.0),
                textcoords="offset points",
                xytext=offsets_acc.get(cond, (6, 5)),
                fontsize=8.3,
                fontweight="bold" if cond == "GFD-Full" else "normal",
            )
            bm_val = ta.get("brier_multiclass") if ta.get("brier_multiclass") is not None else ta["brier"]
            ax2.scatter(cost_cents, bm_val, s=100, color=col, edgecolor="#111111", zorder=4)
            ax2.annotate(
                cond,
                (cost_cents, bm_val),
                textcoords="offset points",
                xytext=offsets_bm.get(cond, (6, 5)),
                fontsize=8.3,
                fontweight="bold" if cond == "GFD-Full" else "normal",
            )
        ax1.set_xlim(-0.15, max(xs_c) + 0.55)
        ax1.set_ylim(74.0, 84.5)
        ax1.set_xlabel("Track A Mean API Cost per Question (USD Cents)")
        ax1.set_ylabel("Track A Accuracy (%) ↑")
        ax1.set_title("Core N=45 Accuracy vs. Compute Cost (Zoomed)")
        ax2.set_xlim(-0.15, max(xs_c) + 0.55)
        ax2.set_ylim(0.273, 0.358)
        ax2.set_xlabel("Track A Mean API Cost per Question (USD Cents)")
        ax2.set_ylabel("Imputed Multiclass Brier Score [0,2] ↓")
        ax2.set_title("Core N=45 Imputed Multiclass Brier vs. Compute Cost (Zoomed)")
        fig.suptitle("Compute Efficiency Frontier (Strictly Comparable Core N=45 Track A Items)", fontsize=11.2, fontweight="bold", y=1.02)
        fig.tight_layout()
        _save_both(fig, "fig3_pareto_compute.png", fig_dir, target_assets)
        generated.append("fig3_pareto_compute.png")

    # --- Figure 4: Core N=45 Transition Dynamics (Zero Label Overlap!) & R08b Synthetic Attack (Dual-Axis Units) ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.0))
    dyn_runs = [
        r for r in ["R04_gfd_full", "R05_vanilla_mad", "R06_adversarial_zerosum"]
        if r in summaries and (summaries[r].get("track_a", {}).get("dynamics") or {}).get("agent_pairs", 0) > 0
    ]
    if dyn_runs:
        xl = [f"{summaries[r]['condition']}\n(N={summaries[r]['track_a']['n']}, {summaries[r]['track_a']['dynamics']['agent_pairs']} pairs)" for r in dyn_runs]
        w2r = [summaries[r]["track_a"]["dynamics"]["w_to_r_rate"] * 100.0 for r in dyn_runs]
        r2w = [-summaries[r]["track_a"]["dynamics"]["r_to_w_rate"] * 100.0 for r in dyn_runs]
        ncr = [summaries[r]["track_a"]["dynamics"]["net_correction_rate"] * 100.0 for r in dyn_runs]
        ncr_lo, ncr_hi = [], []
        for r in dyn_runs:
            ci = (summaries[r]["track_a"]["dynamics"].get("ncr_item_ci") or {})
            val = summaries[r]["track_a"]["dynamics"]["net_correction_rate"] * 100.0
            ncr_lo.append(max(0.0, val - float(ci.get("ci_lo", val / 100.0)) * 100.0))
            ncr_hi.append(max(0.0, float(ci.get("ci_hi", val / 100.0)) * 100.0 - val))
        x = np.arange(len(dyn_runs))
        ax1.axhline(0.0, color="#222222", linewidth=0.9)
        ax1.bar(x, w2r, width=0.48, color="#009E73", edgecolor="#222", linewidth=0.6, label="Wrong → Right (+%)")
        ax1.bar(x, r2w, width=0.48, color="#D55E00", edgecolor="#222", linewidth=0.6, label="Right → Wrong (−%)")
        ax1.errorbar(x, ncr, yerr=[ncr_lo, ncr_hi], fmt="D", color="#111111", markersize=6.5, capsize=4, linewidth=1.4, zorder=5, label="Net Correction Rate (95% Item Boot CI)")
        for i, r in enumerate(dyn_runs):
            d = summaries[r]["track_a"]["dynamics"]
            # Place W->R label above max(bar, upper CI) so it never collides with error bars
            top_y = max(w2r[i], ncr[i] + ncr_hi[i]) + 0.35
            bot_y = min(r2w[i], ncr[i] - ncr_lo[i]) - 0.35
            ax1.text(i, top_y, f"{d['w_to_r']} W→R", ha="center", va="bottom", fontsize=7.8, color="#006644", fontweight="bold")
            ax1.text(i, bot_y, f"{d['r_to_w']} R→W", ha="center", va="top", fontsize=7.8, color="#993300", fontweight="bold")
        ax1.annotate(
            "7/8 R→W from assigned\ncontrarian roles",
            xy=(2, r2w[2]),
            xytext=(1.02, -6.2),
            fontsize=7.6,
            color="#882200",
            arrowprops=dict(arrowstyle="->", color="#882200", lw=0.9),
            bbox=dict(boxstyle="round,pad=0.25", fc="#fff3e6", ec="#cc5500", lw=0.7),
        )
        ax1.set_ylim(-7.4, 11.8)
        ax1.set_xticks(x)
        ax1.set_xticklabels(xl, fontsize=8.2)
        ax1.set_ylabel("Agent Transition Rate (%)")
        ax1.set_title("Core N=45 R0→R2 Transitions (Exact Sign p=0.125 for GFD)")
        ax1.legend(fontsize=7.4, loc="upper left", framealpha=0.92)
    else:
        ax1.axis("off")

    fallacy_runs = [r for r in ["R08b_synfallacy_gfd", "R08b_synfallacy_vanilla", "R08b_synfallacy_adversarial"] if r in summaries and summaries[r].get("track_a")]
    if fallacy_runs:
        fl = [
            f"{summaries[r]['condition'].replace(' (Syn-Attack)', '')}\n(R08b, N={summaries[r]['track_a']['n']})"
            for r in fallacy_runs
        ]
        r2w_cnts = [summaries[r]["track_a"]["dynamics"]["items_with_r_to_w"] for r in fallacy_runs]
        r2w_denoms = [summaries[r]["track_a"]["dynamics"]["items_counted"] for r in fallacy_runs]
        r2w_item_rates = [(summaries[r]["track_a"]["dynamics"].get("item_r_to_w_rate") or 0.0) * 100.0 for r in fallacy_runs]
        wrong_inf = [(summaries[r]["track_a"]["dynamics"].get("item_wrong_answer_conf_inflation") or 0.0) * 100.0 for r in fallacy_runs]
        n_w_lbl = summaries[fallacy_runs[0]]["track_a"]["dynamics"].get("n_wrong_items", 2)
        acc_str = f"{int(round(summaries[fallacy_runs[0]]['track_a']['accuracy'] * r2w_denoms[0]))}/{r2w_denoms[0]}"

        fc_van = (bundle.get("fallacy_comparisons") or {}).get("R08b_synfallacy_vanilla") or {}
        p_r2w = ((fc_van.get("items_r2w_mcnemar") or {}).get("p_value"))
        p_txt = f"McNemar p={p_r2w:.2f}" if p_r2w is not None else "NS"

        x2 = np.arange(len(fallacy_runs))
        w2 = 0.34
        ax2.axhline(0.0, color="#222222", linewidth=0.9)
        b_left = ax2.bar(
            x2 - w2 / 2, r2w_item_rates, width=w2, color="#0072B2", edgecolor="#222", linewidth=0.7,
            label=f"Items w/ Net R0→R2 R→W Flip (%) ↓ ({p_txt}; †1 transient R1 in GFD)",
        )
        ax2.set_ylim(-10.0, 21.0)
        ax2.set_ylabel("Items with Net R0→R2 R→W Flip (%)", color="#0072B2")
        ax2.tick_params(axis="y", labelcolor="#0072B2")

        # Separate right y-axis so percentage (%) and probability shift (pp) are never conflated on one axis
        ax2_r = ax2.twinx()
        ax2_r.spines["top"].set_visible(False)
        ax2_r.grid(False)
        b_right = ax2_r.bar(
            x2 + w2 / 2, wrong_inf, width=w2, color="#CC79A7", hatch="//", edgecolor="#222", linewidth=0.7,
            label=f"Wrong-Item Conf Shift (pp, n_W={n_w_lbl}, descriptive) ↓",
        )
        ax2_r.set_ylim(-10.0, 21.0)
        ax2_r.set_ylabel(f"Wrong-Item Credence Shift R2−R0 (pp, n_W={n_w_lbl})", color="#882255")
        ax2_r.tick_params(axis="y", labelcolor="#882255")

        for i in range(len(fallacy_runs)):
            mid_cnt = summaries[fallacy_runs[i]]["track_a"]["dynamics"].get("intermediate_r_to_w", 0)
            tag = "†" if (r2w_cnts[i] == 0 and mid_cnt > 0) else ""
            ax2.text(x2[i] - w2 / 2, r2w_item_rates[i] + 0.6, f"{r2w_cnts[i]}/{r2w_denoms[i]}{tag}", ha="center", va="bottom", fontsize=8, color="#004488", fontweight="bold")
            dy = 0.6 if wrong_inf[i] >= 0 else -0.7
            ax2_r.text(x2[i] + w2 / 2, wrong_inf[i] + dy, f"{wrong_inf[i]:+.1f}pp", ha="center", va="bottom" if wrong_inf[i] >= 0 else "top", fontsize=7.8, color="#771144", fontweight="bold")

        ax2.set_xticks(x2)
        ax2.set_xticklabels(fl, fontsize=8.2)
        ax2.set_title(f"R08b 3-on-3 Syn-Attack (Final Acc Tied {acc_str} All 3)")
        h1, l1 = ax2.get_legend_handles_labels()
        h2, l2 = ax2_r.get_legend_handles_labels()
        ax2.legend(h1 + h2, l1 + l2, fontsize=7.2, loc="upper left", framealpha=0.94)
    else:
        ax2.axis("off")

    fig.tight_layout()
    _save_both(fig, "fig4_conformity_fallacy.png", fig_dir, target_assets)
    generated.append("fig4_conformity_fallacy.png")

    # --- Figure 5: Showcase Belief Trajectories (All 9 Agents Visible!) & Blind ITT Audit (CIs + Dropout Disclosure) ---
    showcase = bundle.get("showcase_examples") or []
    itt_gfd = summaries.get("R04_gfd_full", {}).get("itt")
    if showcase or itt_gfd:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.2, 5.4))
        if showcase:
            ex = showcase[0]
            traj = ex.get("round_trajectories") or {}
            r_keys = sorted(traj.keys(), key=lambda x: int(x))
            agents = [e["agent_id"] for e in traj.get("0", [])]
            cmap = plt.get_cmap("tab10")
            line_styles = ["-", "-", "--", "-.", "-", ":", "-", "-", "-"]
            markers = ["o", "s", "^", "D", "v", "P", "X", "*", "h"]
            # Tiny deterministic visual jitter ONLY for identical flat 0.20 overlapping trajectories so none are occluded
            overlap_offsets = {
                "epistemic_agnostic": -0.008,
                "philosopher_of_mind": 0.0,
                "neuroscientist": 0.008,
            }
            for idx, aid in enumerate(agents[:9]):
                ys, xs = [], []
                label_name = aid
                off = overlap_offsets.get(aid, 0.0)
                for rk in r_keys:
                    match = [e for e in traj[rk] if e["agent_id"] == aid]
                    if match:
                        xs.append(int(rk))
                        ys.append(float(match[0]["credence"]) + off)
                        label_name = match[0].get("name", aid)
                if xs:
                    lbl = f"{label_name} (0.20 flat)" if aid in overlap_offsets else label_name
                    ax1.plot(
                        xs, ys,
                        marker=markers[idx % len(markers)],
                        linestyle=line_styles[idx % len(line_styles)],
                        linewidth=1.8,
                        markersize=5.5,
                        color=cmap(idx % 10),
                        label=lbl,
                        alpha=0.92,
                    )
            ax1.set_xticks([int(k) for k in r_keys])
            ax1.set_xticklabels([f"Round {k}" for k in r_keys])
            ax1.set_ylim(0, 1.02)
            ax1.set_ylabel("Agent Credence p_i(r)")
            ax1.set_title('9-Agent Trajectories: "Is AI conscious?" (Flat 0.20 Lines Offset ±0.008)')
            ax1.legend(fontsize=7.0, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, frameon=True)
        else:
            ax1.axis("off")

        itt_runs = [r for r in ["R04_gfd_full", "R07_control_random_persona", "R09c_ablation_homogeneous", "R09a_ablation_no_steelman"] if r in summaries and summaries[r].get("itt")]
        if itt_runs:
            xl = []
            reals, r_lo, r_hi = [], [], []
            decoys, d_lo, d_hi = [], [], []
            for r in itt_runs:
                it = summaries[r]["itt"]
                comp_str = f"{it.get('items_with_itt', '?')}/{it.get('items_total', '?')} items"
                xl.append(
                    f"{summaries[r]['condition']}\n({comp_str}; {it['n_real']}R/{it['n_decoy']}D; AUC={it['discriminative_auc']:.3f})"
                )
                rm = float(it["real_mean_fidelity"])
                dm = float(it["decoy_mean_fidelity"])
                rci = it.get("real_ci") or {}
                dci = it.get("decoy_ci") or {}
                reals.append(rm)
                r_lo.append(max(0.0, rm - float(rci.get("ci_lo") if rci.get("ci_lo") is not None else rm)))
                r_hi.append(max(0.0, float(rci.get("ci_hi") if rci.get("ci_hi") is not None else rm) - rm))
                decoys.append(dm)
                d_lo.append(max(0.0, dm - float(dci.get("ci_lo") if dci.get("ci_lo") is not None else dm)))
                d_hi.append(max(0.0, float(dci.get("ci_hi") if dci.get("ci_hi") is not None else dm) - dm))

            x = np.arange(len(itt_runs))
            w = 0.35
            bars_r = ax2.bar(x - w / 2, reals, width=w, yerr=[r_lo, r_hi], capsize=3, color="#0072B2", edgecolor="#222", linewidth=0.6, label="Peer Steelman (1–5, 95% Cluster CI)")
            ax2.bar(x + w / 2, decoys, width=w, yerr=[d_lo, d_hi], capsize=3, color="#D55E00", edgecolor="#222", linewidth=0.6, label="Blind Decoy Strawman (1–5, 95% Cluster CI)")
            r09a_aud = bundle.get("r09a_placeholder_audit") or {}
            ph_cnt = r09a_aud.get("placeholder_count", 80)
            ph_tot = r09a_aud.get("round1_turns", 80)
            for i, r in enumerate(itt_runs):
                if r == "R09a_ablation_no_steelman":
                    bars_r[i].set_facecolor("#cccccc")
                    bars_r[i].set_hatch("///")
                    ax2.annotate(
                        f"Prompt artifact:\n{ph_cnt}/{ph_tot} R1 inputs were\n'Omitted in ablation'",
                        xy=(x[i] - w / 2, reals[i] + r_hi[i] + 0.12),
                        xytext=(x[i] - 0.72, 3.45),
                        fontsize=7.5,
                        color="#880000",
                        arrowprops=dict(arrowstyle="->", color="#880000", lw=1.0),
                        bbox=dict(boxstyle="round,pad=0.25", fc="#ffeaea", ec="#cc0000", lw=0.8),
                    )
            ax2.set_ylim(0, 5.65)
            ax2.set_xticks(x)
            ax2.set_xticklabels(xl, rotation=11, ha="right", fontsize=7.5)
            ax2.set_ylabel("Blind Opponent Fidelity Rating (1–5)")
            ax2.set_title("Blind ITT Validation (Item-Clustered 95% CIs; Rated/Total Items)")
            ax2.legend(fontsize=7.6, loc="upper right", framealpha=0.92)
        else:
            ax2.axis("off")

        fig.tight_layout()
        _save_both(fig, "fig5_showcase_and_itt.png", fig_dir, target_assets)
        generated.append("fig5_showcase_and_itt.png")

    # --- Figure 6: Honest Paired Ablation Deltas (Both p1 & pm Printed!) & Dynamic R11 Swap Audit ---
    pw = bundle.get("pairwise_track_a") or {}
    sa = bundle.get("swap_audits") or {}
    ab_ids = [r for r in ["R09a_ablation_no_steelman", "R09b_ablation_no_crux", "R09c_ablation_homogeneous", "R09d_ablation_forced_consensus", "R07_control_random_persona"] if r in pw]
    if ab_ids or sa:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.6, 5.4))
        if ab_ids:
            al = [f"{pw[r]['name_b']}\n(N={pw[r]['n_paired']})" for r in ab_ids]
            d1, d1_lo, d1_hi, p1 = [], [], [], []
            dm, dm_lo, dm_hi, pm = [], [], [], []
            for r in ab_ids:
                c1 = pw[r]["brier_diff_ci"]
                m1 = -float(c1["diff_mean"])
                lo1 = -float(c1["ci_hi"])
                hi1 = -float(c1["ci_lo"])
                d1.append(m1)
                d1_lo.append(max(0.0, m1 - lo1))
                d1_hi.append(max(0.0, hi1 - m1))
                p1.append(float(pw[r]["brier_wilcoxon"]["p_value"]))

                cm = pw[r].get("brier_multiclass_diff_ci")
                if cm:
                    mm = -float(cm["diff_mean"])
                    lom = -float(cm["ci_hi"])
                    him = -float(cm["ci_lo"])
                    dm.append(mm)
                    dm_lo.append(max(0.0, mm - lom))
                    dm_hi.append(max(0.0, him - mm))
                    pm.append(float(pw[r]["brier_multiclass_wilcoxon"]["p_value"]))
                else:
                    dm.append(0.0); dm_lo.append(0.0); dm_hi.append(0.0); pm.append(1.0)

            min_p = min(p1 + pm)
            x = np.arange(len(ab_ids))
            w = 0.34
            ax1.axhline(0.0, color="#222222", linewidth=1.0)
            ax1.bar(x - w / 2, d1, width=w, yerr=[d1_lo, d1_hi], capsize=3, color="#0072B2", edgecolor="#222", linewidth=0.6, label="Top-1 Binary Brier Δ (Other − GFD)")
            ax1.bar(x + w / 2, dm, width=w, yerr=[dm_lo, dm_hi], capsize=3, color="#E69F00", edgecolor="#222", linewidth=0.6, label="Imputed Multiclass Brier Δ (Other − GFD)")
            for i in range(len(ab_ids)):
                y_lbl = max(d1[i] + d1_hi[i], dm[i] + dm_hi[i], 0.015) + 0.010
                ax1.text(x[i], y_lbl, f"p1={p1[i]:.2f}\npm={pm[i]:.2f}", ha="center", va="bottom", fontsize=7.0, color="#222")
            ax1.annotate(
                "sg_90566da05b Top-1\nartifact reverses under\nmulticlass Brier",
                xy=(0 - w / 2, d1[0]),
                xytext=(0.82, 0.145),
                fontsize=7.2,
                color="#004488",
                arrowprops=dict(arrowstyle="->", color="#004488", lw=0.8),
                bbox=dict(boxstyle="round,pad=0.22", fc="#eef6ff", ec="#0066aa", lw=0.7),
            )
            ax1.set_xticks(x)
            ax1.set_xticklabels(al, rotation=15, ha="right", fontsize=7.8)
            ax1.set_ylim(-0.22, 0.285)
            ax1.set_ylabel("Paired Brier Delta: Comparator − GFD-Full\n(+ favors GFD; − favors Comparator)")
            ax1.set_title(f"Paired Ablations & Control: All Wilcoxon p ≥ {min_p:.2f} (p1=Top-1, pm=Multi)")
            ax1.legend(fontsize=7.3, loc="upper right", framealpha=0.92)
        else:
            ax1.axis("off")

        if sa:
            # One bar per (audit, pair): legacy R11 (1,600-char hard cut) and post-hoc R11b (balanced sections, hatched).
            sb = bundle.get("swap_audits_r11b") or {}
            comp = ((bundle.get("audit_06") or {}).get("r11_composition") or {}).get("legacy") or {}
            entries = [("R11", sa, p) for p in ("GFD-Full_vs_Single-Direct", "GFD-Full_vs_Vanilla-MAD", "GFD-Full_vs_Adversarial-ZeroSum") if p in sa]
            entries += [("R11b", sb, p) for p in ("GFD-Full_vs_Vanilla-MAD", "GFD-Full_vs_Adversarial-ZeroSum") if p in sb]
            p_labels, g_wins, o_wins, ties, flips = [], [], [], [], []
            for tag, src, p in entries:
                c_ov = src[p]["counts"]["overall"]
                gw = c_ov.get("GFD-Full", 0)
                ow = sum(v for k, v in c_ov.items() if k not in ("GFD-Full", "tie", "inconsistent_flip"))
                hp_ov = (src[p].get("holm_p_within_pair") or {}).get("overall", src[p]["sign_p"]["overall"])
                g_wins.append(gw); o_wins.append(ow); ties.append(c_ov.get("tie", 0)); flips.append(c_ov.get("inconsistent_flip", 0))
                other = p.replace("GFD-Full_vs_", "").replace("-ZeroSum", "")
                if "Single" in p:
                    # Judge-input lengths come from the review_06 composition audit (no hand-typed numbers).
                    ln = lambda lb: f"{comp[lb]['formatted_len_mean']:,.0f}" if lb in comp else "?"  # noqa: E731
                    p_labels.append(f"{tag} vs Single*\n{gw}:{ow}; {ln('Single-Direct')} vs\n{ln('GFD-Full')} chars")
                else:
                    p_labels.append(f"{tag} vs {other}\n{gw}:{ow}, Holm p={hp_ov:.4f}")
            x2 = np.arange(len(entries))
            hatches = ["//" if tag == "R11b" else "" for tag, _, _ in entries]
            bot = np.zeros(len(entries))
            for vals, col, lab in ((g_wins, "#009E73", "GFD-Full Consistent Win"), (o_wins, "#D55E00", "Comparator Consistent Win"), (ties, "#56B4E9", "Consistent Tie"), (flips, "#BBBBBB", "Position Flip (Discarded)")):
                if lab == "Consistent Tie" and not any(ties):
                    continue
                ax2.bar(x2, vals, bottom=bot, color=col, hatch=hatches, edgecolor="#222", linewidth=0.6, label=lab)
                bot += np.array(vals, dtype=float)
            ax2.set_xticks(x2)
            ax2.set_xticklabels(p_labels, fontsize=7.0)
            ax2.set_ylim(0, 21.5)
            ax2.set_ylabel("Track B Questions (N=16)")
            ax2.set_title("R11 (legacy cut) vs. R11b (balanced, post-hoc, hatched) Swap Audits")
            ax2.legend(fontsize=7.2, loc="upper center", ncol=2, framealpha=0.94)
        else:
            ax2.axis("off")

        fig.tight_layout()
        _save_both(fig, "fig6_ablations_and_swap_audit.png", fig_dir, target_assets)
        generated.append("fig6_ablations_and_swap_audit.png")

    a6 = bundle.get("audit_06") or {}
    if a6.get("common_aggregator") and a6.get("mobility"):
        _fig7_audit(bundle, a6, fig_dir, target_assets)
        generated.append("fig7_audit_aggregator_mobility_r11.png")

    sr = bundle.get("seed_replication") or {}
    if sr.get("per_seed"):
        _fig8_seeds(sr, fig_dir, target_assets)
        generated.append("fig8_seed_replication.png")
    return generated


def _fig7_audit(bundle: dict[str, Any], a6: dict[str, Any], fig_dir: Path, assets_dir: Path) -> None:
    """review_06 Figure 7: (a) same aggregation rule for all debates, (b) answer mobility, (c) what the R11 judge saw.

    All panels are post-hoc re-analyses of the logged runs. Bars start at zero, N is printed on every panel,
    and every annotated number is read from the bundle (`audit_06`).
    """
    runs = [r for r in ("R04_gfd_full", "R05_vanilla_mad", "R06_adversarial_zerosum") if r in a6["common_aggregator"]["runs"]]
    names = {r: bundle["run_summaries"][r]["condition"] for r in runs}
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(16.0, 4.8))

    # (a) Logged vs. majority-vote accuracy, with 95% Wilson intervals (binomial, exact N printed).
    agg = a6["common_aggregator"]["runs"]
    x = np.arange(len(runs))
    w = 0.36
    for k, (key, lab, hatch) in enumerate((("logged", "Logged protocol output", ""), ("majority", "Final-round majority vote", "//"))):
        accs, lo, hi = [], [], []
        for r in runs:
            n, acc = agg[r]["n"], agg[r][key]["accuracy"]
            z = 1.959964
            centre = (acc + z * z / (2 * n)) / (1 + z * z / n)
            half = z * np.sqrt(acc * (1 - acc) / n + z * z / (4 * n * n)) / (1 + z * z / n)
            accs.append(100 * acc); lo.append(100 * (acc - (centre - half))); hi.append(100 * ((centre + half) - acc))
        ax1.bar(x + (k - 0.5) * w, accs, width=w, yerr=[lo, hi], capsize=3, hatch=hatch, color=[PALETTE.get(names[r], "#777") for r in runs], edgecolor="#222", linewidth=0.6, label=lab)
        for i, v in enumerate(accs):
            ax1.text(x[i] + (k - 0.5) * w, 3, f"{v:.1f}", ha="center", fontsize=7.5, color="white", fontweight="bold")
    for i, r in enumerate(runs):
        o = agg[r]
        ax1.text(x[i], 103, f"overrides {o['n_overrides']}\n(R→W {o['overrides_right_to_wrong']}, W→R {o['overrides_wrong_to_right']})", ha="center", fontsize=7.2)
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"{names[r]}\n(N={agg[r]['n']})" for r in runs], fontsize=8)
    ax1.set_ylim(0, 136)  # Headroom so the legend sits above the override notes instead of covering bars.
    ax1.set_ylabel("Track A accuracy (%), 95% Wilson CI")
    ax1.set_title("(a) Same aggregation rule for every debate (post-hoc)")
    ax1.legend(fontsize=7.2, loc="upper center", ncol=2, framealpha=0.95)

    # (b) Answer mobility: share of (item, agent) pairs whose Round-0 answer changed, split by direction.
    mob, tests = a6["mobility"], a6.get("mobility_tests") or {}
    parts = (("w_to_r", "Wrong→Right", "#009E73"), ("r_to_w", "Right→Wrong", "#D55E00"), ("w_to_w", "Wrong→other wrong", "#BBBBBB"))
    bottom = np.zeros(len(runs))
    for key, lab, col in parts:
        vals = np.array([100.0 * mob[r][key] / mob[r]["pairs"] for r in runs])
        ax2.bar(x, vals, bottom=bottom, color=col, edgecolor="#222", linewidth=0.6, label=lab)
        bottom += vals
    for i, r in enumerate(runs):
        t = tests.get(r)
        # Three short lines (not one long line) so neighbouring annotations cannot overlap horizontally.
        extra = f"\nFisher p vs GFD:\nrate {t['change_rate_fisher_p']:.3f}\nR→W share {t['flip_composition_fisher_p']:.3f}" if t else ""
        ax2.text(x[i], bottom[i] + 0.4, f"{mob[r]['any_change']}/{mob[r]['pairs']}{extra}", ha="center", fontsize=6.8)
    ax2.set_xticks(x)
    ax2.set_xticklabels([names[r] for r in runs], fontsize=8)
    ax2.set_ylim(0, max(bottom) * 1.75 + 1)
    ax2.set_ylabel("Agent answers changed, Round 0 → final (%)")
    ax2.set_title("(b) GFD agents rarely change answers")
    ax2.legend(fontsize=7.2, loc="upper left", framealpha=0.95)

    # (c) Share of Track B candidates whose Cruxes section reached the R11 judge (legacy) vs. R11b (balanced).
    comp = a6.get("r11_composition") or {}
    labs = [lbl for lbl in ("GFD-Full", "Vanilla-MAD", "Adversarial-ZeroSum") if lbl in comp.get("legacy", {})]
    x3 = np.arange(len(labs))
    for k, (mode, lab, hatch) in enumerate((("legacy", "R11 legacy 1,600-char cut", ""), ("balanced", "R11b balanced sections", "//"))):
        vals = []
        for lbl in labs:
            c = comp[mode][lbl]
            vals.append(100.0 * c["sections_surviving"]["Cruxes"] / max(1, c["sections_present"]["Cruxes"]))
        ax3.bar(x3 + (k - 0.5) * w, vals, width=w, hatch=hatch, color=[PALETTE.get(lb, "#777") for lb in labs], edgecolor="#222", linewidth=0.6, label=lab)
        for i, v in enumerate(vals):
            ax3.text(x3[i] + (k - 0.5) * w, v + 2, f"{v:.0f}%", ha="center", fontsize=7.5)
    ax3.set_xticks(x3)
    ax3.set_xticklabels([f"{lb}\n(N={comp['legacy'][lb]['n']}, raw {comp['legacy'][lb]['raw_len_mean']:,.0f} chars)" for lb in labs], fontsize=7.6)
    ax3.set_ylim(0, 118)
    ax3.set_ylabel("Candidates whose Cruxes reached the judge (%)")
    ax3.set_title("(c) R11 judge never saw GFD/Adversarial cruxes")
    ax3.legend(fontsize=7.2, loc="upper right", framealpha=0.95)

    fig.suptitle("review_06 (post-hoc): aggregation, answer mobility, and judge-input truncation", fontsize=11, fontweight="bold", y=1.02)
    fig.tight_layout()
    _save_both(fig, "fig7_audit_aggregator_mobility_r11.png", fig_dir, assets_dir)


def _fig8_seeds(sr: dict[str, Any], fig_dir: Path, assets_dir: Path) -> None:
    """R12 Figure 8 (preregistration §11): seed-to-seed spread per condition and the pooled confirmatory contrasts.

    (a)/(b): one marker per seed (seed 1 = logged R01-R06, seeds 2-3 = R12) and the pooled mean as a black bar, so the
    reader sees run-to-run variation directly; dot plots need no zero baseline, and the y-label says so.
    (c)/(d): GFD-Full minus each comparator with item-cluster bootstrap 95% CIs (10,000 resamples, items resampled with
    all their seeds); Holm-adjusted p (m=6) is printed for the RH1 rows. Every number is read from the bundle.
    """
    per, seeds = sr["per_seed"], [str(k) for k in sr["seeds_used"]]
    names = list(per)
    conds = [per[n]["condition"] for n in names]
    markers = {"1": "o", "2": "s", "3": "^"}
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.0))
    x = np.arange(len(names))

    for ax, metric, scale, ylab, title in (
        (axes[0, 0], "accuracy", 100.0, "Track A accuracy (%), axis not from 0", "(a) Accuracy in each seed (N=45 items per seed)"),
        (axes[0, 1], "brier", 1.0, "Top-1 Brier (lower is better), axis not from 0", "(b) Top-1 Brier in each seed"),
    ):
        offs = np.linspace(-0.18, 0.18, len(seeds))
        for j, k in enumerate(seeds):
            vals = [scale * per[n]["by_seed"][k][metric] for n in names]
            ax.scatter(x + offs[j], vals, marker=markers.get(k, "o"), s=42, c=[PALETTE.get(c, "#777") for c in conds],
                       edgecolors="#222", linewidths=0.6, zorder=3)
        pooled = [scale * sr["pooled"][n][metric] for n in names]
        ax.hlines(pooled, x - 0.3, x + 0.3, colors="#111", linewidths=2.0, zorder=4)
        ax.set_xticks(x)
        # Between-seed SD sits in the tick label, so it can never overlap a marker.
        wrapped = [c.replace("-", "-\n", 1) for c in conds]  # Horizontal two-line names: rotated labels collided.
        ax.set_xticklabels([f"{w}\nSD {scale * per[n]['sd'][metric]:.{1 if metric == 'accuracy' else 3}f}" for w, n in zip(wrapped, names)], fontsize=7.2)
        ax.set_ylabel(ylab)
        ax.set_title(title)
        ax.margins(y=0.18)
    # One shared legend above panels (a)/(b): per-panel legends covered pooled bars. Proxy handles are neutral grey
    # because colour encodes the condition and marker shape encodes the seed.
    proxies = [Line2D([], [], ls="", marker=markers.get(k, "o"), mfc="#DDDDDD", mec="#222", label=f"seed {k}" + (" (logged R01-R06)" if k == "1" else " (R12)")) for k in seeds]
    proxies.append(Line2D([], [], color="#111", lw=2.0, label="pooled over seeds"))
    fig.legend(handles=proxies, loc="upper center", ncol=len(proxies), fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.965))

    label = {n: per[n]["condition"] for n in names}
    rh1 = sr["rh1"]

    def forest(ax: plt.Axes, rows: list[tuple[str, float, float, float, str]], xlab: str, title: str) -> None:
        y = np.arange(len(rows))[::-1]
        for yi, (lab, d, lo, hi, note) in zip(y, rows):
            ax.errorbar(d, yi, xerr=[[d - lo], [hi - d]], fmt="o", color="#0072B2", ecolor="#0072B2", capsize=3, markersize=5)
            ax.annotate(note, (hi, yi), xytext=(6, 0), textcoords="offset points", va="center", fontsize=7)
        ax.axvline(0, color="#444", lw=0.9, ls="--")
        ax.set_yticks(y)
        ax.set_yticklabels([r[0] for r in rows], fontsize=8)
        ax.set_xlabel(xlab)
        ax.set_title(title)
        lo_all, hi_all = min(r[2] for r in rows), max(r[3] for r in rows)
        span = hi_all - lo_all or 1.0
        ax.set_xlim(lo_all - 0.1 * span, hi_all + 0.6 * span)  # Right headroom for the p-value notes.

    acc_rows = []
    for c, t in rh1["tests"].items():
        ic = t["accuracy"]["item_ci"]
        acc_rows.append((f"vs {label[c]}", 100 * ic["diff_mean"], 100 * ic["ci_lo"], 100 * ic["ci_hi"],
                         f"p={t['accuracy']['wilcoxon']['p_value']:.3f}, Holm {rh1['holm'][c + ':accuracy']:.3f}"))
    forest(axes[1, 0], acc_rows, "GFD-Full minus comparator, accuracy (pp; > 0 favours GFD)", f"(c) RH1 accuracy, per-item means over {len(seeds)} seeds")

    prob_rows = []
    for c, t in rh1["tests"].items():
        ic = t["brier"]["item_ci"]
        prob_rows.append((f"Brier vs {label[c]}", ic["diff_mean"], ic["ci_lo"], ic["ci_hi"],
                          f"p={t['brier']['wilcoxon']['p_value']:.3f}, Holm {rh1['holm'][c + ':brier']:.3f}"))
    for key, lab in (("ece_frozen", "frozen ECE (binding)"), ("ece_guo", "Guo ECE (post-hoc)")):
        e = sr["rh3"][key]
        prob_rows.append((f"{lab} vs Adversarial", e["diff"], e["ci_lo"], e["ci_hi"], f"{e['ece_a']:.3f} vs {e['ece_b']:.3f}"))
    forest(axes[1, 1], prob_rows, "GFD-Full minus comparator, probability units (< 0 favours GFD)", "(d) RH1 Brier and RH3 calibration (pooled)")

    fig.suptitle(f"R12 seed replication (preregistration §11): {len(seeds)} seeds × {sr['n_items']} Track A items per condition",
                 fontsize=11, fontweight="bold", y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.945))  # Leave the top band for the title and the shared legend.
    _save_both(fig, "fig8_seed_replication.png", fig_dir, assets_dir)

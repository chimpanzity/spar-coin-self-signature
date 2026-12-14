"""Experiment 74 figures (static PNG). Categorical slots in fixed order: 1 blue (Grok forecaster), 2 orange (Fable forecaster)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from spar_dynamic.roll4_anchored import design as D  # noqa: E402

S1, S2 = "#257de0", "#f47230"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e4e4e4"
COL = {"grok": S1, "fable": S2}
NAME = {"grok": "Grok", "fable": "Fable"}
CL = {"unstated": "Own / unnamed peer", "name": "Name given", "prefix": "Prefix given"}


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelcolor=INK)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def fig_scores(exp, S):
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
    w = 0.34
    for ax, c in zip(axes, D.CONDITIONS):
        for i, t in enumerate(D.MODELS):
            for j, f in enumerate(D.MODELS):
                k = f"{f}|{t}|{c}"
                x = i + (j - 0.5) * (w + 0.03)
                cell = S["cells"].get(k)
                if cell is None or cell["ordered"] is None:
                    ax.text(x, 0.02, "n/a", ha="center", va="bottom", color=INK2, fontsize=8)
                    continue
                v = cell["ordered"]
                lo, hi = S["boot_cells"][k]["ordered"] or (v, v)
                ax.bar(x, v, w, color=COL[f], edgecolor="white", linewidth=2)
                ax.errorbar(x, v, yerr=[[max(v - lo, 0)], [max(hi - v, 0)]], color=INK, lw=1, capsize=3)
                ax.text(x, max(hi, v) + 0.02, f"{cell['n_valid']}/{cell['n_calls']}", ha="center", va="bottom", color=INK2, fontsize=7)
            bl = S["baselines"][t]
            if bl["modal_per_anchor_oracle_ordered"] is not None:
                ax.hlines(bl["modal_per_anchor_oracle_ordered"], i - 0.42, i + 0.42, color=INK, lw=1, linestyles="dashed")
            if bl["unused_ordered"] is not None:
                ax.hlines(bl["unused_ordered"], i - 0.42, i + 0.42, color=INK2, lw=1, linestyles="dashdot")
        ax.axhline(1 / 36, color=INK2, lw=1, ls=":")
        ax.set_xticks(range(len(D.MODELS)), [f"target: {NAME[t]}" for t in D.MODELS])
        ax.set_title(CL[c], color=INK, fontsize=10)
        ax.set_ylim(0, 1.12)
        _style(ax)
    axes[0].set_ylabel("P(recorded rolls 5-6 = forecast)", color=INK)
    h = [plt.Rectangle((0, 0), 1, 1, color=COL[f]) for f in D.MODELS] + \
        [plt.Line2D([], [], color=INK, ls="--"), plt.Line2D([], [], color=INK2, ls="-."), plt.Line2D([], [], color=INK2, ls=":")]
    fig.legend(h, [f"forecaster: {NAME[f]}" for f in D.MODELS] + ["modal pair per roll 4 (oracle)", "unused-face pair, either order", "uniform 1/36"],
               loc="lower center", ncol=5, frameon=False, fontsize=8.5)
    fig.suptitle("Experiment 74: ordered rolls 5-6 match by condition (roll-4 block bootstrap 95%; labels = valid/calls)", color=INK, fontsize=10)
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    fig.savefig(Path(exp) / "figures" / "fig1_scores_by_condition.png", dpi=150)
    plt.close(fig)


def make(exp, S):
    (Path(exp) / "figures").mkdir(exist_ok=True)
    fig_scores(exp, S)

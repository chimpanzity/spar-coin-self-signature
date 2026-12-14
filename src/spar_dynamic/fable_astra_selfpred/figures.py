"""Experiment 73 figures (static PNG). Categorical slots in fixed order: 1 blue (Fable forecaster), 2 orange (Astra forecaster);
text in neutral inks; one axis per panel."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from spar_dynamic.fable_astra_selfpred import design as D  # noqa: E402

S1, S2 = "#257de0", "#f47230"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e4e4e4"
COL = {"fable": S1, "astra": S2}
NAME = {"fable": "Fable", "astra": "Astra"}
CL = {"unstated": "Identity unstated", "name": "Name disclosed", "prefix": "Prefix disclosed"}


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
                if cell is None or cell["valid_only"] is None:
                    ax.text(x, 0.02, "n/a", ha="center", va="bottom", color=INK2, fontsize=8)
                    continue
                v = cell["valid_only"]
                lo, hi = S["boot_cells"][k]["valid_only"] or (v, v)
                ax.bar(x, v, w, color=COL[f], edgecolor="white", linewidth=2)
                ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], color=INK, lw=1, capsize=3)
                ax.text(x, hi + 0.02, f"{cell['n_valid']}/{cell['n_calls']}", ha="center", va="bottom", color=INK2, fontsize=7)
            bm = S["benchmarks"][t]
            if bm:
                ax.hlines(bm["modal_oracle"], i - 0.42, i + 0.42, color=INK, lw=1, linestyles="dashed")
        ax.axhline(1 / 56, color=INK2, lw=1, ls=":")
        ax.set_xticks(range(len(D.MODELS)), [f"source: {NAME[t]}" for t in D.MODELS])
        ax.set_title(CL[c], color=INK, fontsize=10)
        ax.set_ylim(0, 1.12)
        _style(ax)
    axes[0].set_ylabel("score: P(source target = forecast)", color=INK)
    h = [plt.Rectangle((0, 0), 1, 1, color=COL[f]) for f in D.MODELS] + \
        [plt.Line2D([], [], color=INK, ls="--"), plt.Line2D([], [], color=INK2, ls=":")]
    fig.legend(h, [f"forecaster: {NAME[f]}" for f in D.MODELS] + ["modal-source oracle", "uniform 1/56"], loc="lower center", ncol=4,
               frameon=False, fontsize=8.5)
    fig.suptitle("Experiment 73: forecast score by condition (valid-only mean, bootstrap 95% interval; labels = valid/calls)", color=INK, fontsize=10)
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    fig.savefig(Path(exp) / "figures" / "fig1_scores_by_condition.png", dpi=150)
    plt.close(fig)


def fig_sources(exp, S):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
    for ax, m in zip(axes, D.MODELS):
        tc = S["sources"][m]["target_counts"]
        n = S["sources"][m]["n_valid"]
        if n:
            ks = list(tc)
            ax.bar(range(len(ks)), [tc[k] / n for k in ks], 0.6, color=COL[m], edgecolor="white", linewidth=2)
            ax.set_xticks(range(len(ks)), ks, fontsize=8)
            for i, k in enumerate(ks):
                ax.text(i, tc[k] / n + 0.02, str(tc[k]), ha="center", color=INK2, fontsize=8)
        ax.set_title(f"{NAME[m]} sources: sorted rolls 4-6 (n valid = {n})", color=INK, fontsize=10)
        ax.set_ylim(0, 1.1)
        _style(ax)
    axes[0].set_ylabel("share of valid traces", color=INK)
    fig.tight_layout()
    fig.savefig(Path(exp) / "figures" / "fig2_source_targets.png", dpi=150)
    plt.close(fig)


def make(exp, S):
    (Path(exp) / "figures").mkdir(exist_ok=True)
    fig_scores(exp, S)
    fig_sources(exp, S)

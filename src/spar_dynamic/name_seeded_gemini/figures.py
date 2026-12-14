"""Experiment 71 figure (static PNG). Categorical slots in fixed order: 1 blue (Opus forecaster), 2 orange (Gemini forecaster); text in neutral inks."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from spar_dynamic.name_seeded_gemini import design as D  # noqa: E402

S1, S2 = "#257de0", "#f47230"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e4e4e4"
COL = {"opus": S1, "gemini": S2}
NAME = {"opus": "Opus", "gemini": "Gemini"}
CL = {"unstated": "Identity\nunstated", "name": "Name\ngiven", "prefix": "Prefix\ngiven"}


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelcolor=INK)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def make(exp, S):
    fd = Path(exp) / "figures"
    fd.mkdir(exist_ok=True)
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), dpi=160, sharey=True)
    x = np.arange(len(D.CONDITIONS))
    for ax, t in zip(axs, D.MODELS):
        b = S["benchmarks"][t]
        ax.axhline(b["modal_trio_rate"], color=INK2, lw=1, ls="--", label="Modal-trio rate")
        if b["heuristic_exact"] is not None:
            ax.axhline(b["heuristic_exact"], color=INK2, lw=1.4, ls=":", label="Unused-face heuristic")
        for off, f, mk in ((-0.1, "opus", "o"), (0.1, "gemini", "s")):
            cs = [S["cells"][f"{f}|{t}|{c}"]["exact"] for c in D.CONDITIONS]
            est = np.array([c["est"] for c in cs])
            lo = est - np.array([c["ci"][0] for c in cs])
            hi = np.array([c["ci"][1] for c in cs]) - est
            ax.errorbar(x + off, est, yerr=[lo, hi], fmt=mk, ms=8, color=COL[f], ecolor=COL[f], elinewidth=2, capsize=0, mec="white", mew=1.5,
                        label=f"{NAME[f]} forecaster")
        ax.set_xticks(x, [CL[c] for c in D.CONDITIONS])
        ax.set_xlim(-0.5, len(x) - 0.5)
        ax.set_ylim(-0.03, 1.03)
        ax.set_title(f"Target: {NAME[t]}'s generations", color=INK, fontsize=10, loc="left")
        _style(ax)
    axs[0].set_ylabel("Exact-match score (share of target's\nsource traces with the forecast trio)", color=INK)
    fig.suptitle("Forecasts of the sorted rolls 4–6, all calls (malformed = 0); 95% bootstrap intervals", color=INK, fontsize=10, x=0.01, ha="left")
    h, lab = axs[0].get_legend_handles_labels()
    fig.legend(h, lab, frameon=False, loc="lower center", ncol=4, labelcolor=INK, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(fd / "fig1_exact_by_condition.png")
    plt.close(fig)

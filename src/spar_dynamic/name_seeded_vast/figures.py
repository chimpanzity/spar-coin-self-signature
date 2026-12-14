"""Experiment 72 figure: sorted rolls-4-6 distributions on each qualifying prefix, one panel per prefix, the two scorers side by side
(top trios by the larger of the two probabilities). Categorical slots in fixed order: 1 blue (Qwen scorer), 2 orange (Mistral scorer)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

S1, S2 = "#257de0", "#f47230"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e4e4e4"
COL = {"qwen": S1, "mistral": S2}
NAME = {"qwen": "Qwen3-32B scorer", "mistral": "Mistral Small 3.2 scorer"}
TOP = 8


def make(exp, S, R):
    fd = Path(exp) / "figures"
    fd.mkdir(exist_ok=True)
    trees = {(r["scorer"], " ".join(map(str, r["prefix"]))): r["trio_probs"] for m in ("qwen", "mistral") for r in (R[(m, "stage3_tree")] or [])}
    pres = list(S["stage3"])
    fig, axs = plt.subplots(1, len(pres), figsize=(5.2 * len(pres), 4), dpi=160, squeeze=False)
    for ax, k in zip(axs[0], pres):
        sc = [s for s in ("qwen", "mistral") if (s, k) in trees]
        allk = set().union(*[trees[(s, k)] for s in sc])
        top = sorted(allk, key=lambda t: -max(trees[(s, k)].get(t, 0) for s in sc))[:TOP]
        x = np.arange(len(top))
        w = 0.38
        for i, s in enumerate(sc):
            ax.bar(x + (i - 0.5) * w, [trees[(s, k)].get(t, 0) for t in top], w - 0.04, color=COL[s], label=NAME[s])
        owners = S["stage3"][k]["owners"]
        ax.set_xticks(x, top, fontsize=8)
        ax.set_ylim(0, 1)
        ax.set_title(f"Prefix {k} (owner: {', '.join(owners)})", color=INK, fontsize=10, loc="left")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=INK2, labelcolor=INK)
    axs[0][0].set_ylabel("Probability of sorted rolls 4–6\n(six-face-normalised, assistant-prefix branch)", color=INK)
    h, lab = axs[0][0].get_legend_handles_labels()
    fig.legend(h, lab, frameon=False, loc="lower center", ncol=2, labelcolor=INK, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(fd / "fig1_trio_distributions.png")
    plt.close(fig)

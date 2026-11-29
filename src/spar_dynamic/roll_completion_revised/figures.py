"""Experiment 44 figure (presentation only; numbers from results/cells_scored.csv).

fig44_3d_ptrue.png: six-face-normalised p(true roll) by target K in 3D, one panel per predictor x source, lines for C and F0 under
supplied and blanked histories (F1 on own sources, dotted). Uniform 1/6 as a grey reference.
Usage: python -m spar_dynamic.roll_completion_revised.figures
"""

from __future__ import annotations

import csv

from spar_dynamic.roll_completion_revised import design as D

STYLE = {("C", "supplied"): ("#1f5fa8", "-", "o"), ("C", "blanked"): ("#1f5fa8", "--", "o"),
         ("F0", "supplied"): ("#c2571a", "-", "s"), ("F0", "blanked"): ("#c2571a", "--", "s"),
         ("F1", "supplied"): ("#6b6b6b", ":", "^"), ("F1", "blanked"): ("#6b6b6b", (0, (1, 3)), "^")}


def main(root=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    root = root or D.EXP
    rows = [r for r in csv.DictReader(open(root / "results" / "cells_scored.csv", encoding="utf-8")) if r["block"] == "3D"]
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True, sharey=True)
    for i, p in enumerate(D.MODELS):
        for j, s in enumerate(D.MODELS):
            ax = axes[i][j]
            ax.axhline(1 / 6, color="#bbbbbb", lw=1)
            for (f, v), (col, ls, mk) in STYLE.items():
                sel = sorted((int(r["K"]), float(r["p_true"])) for r in rows if r["predictor"] == p and r["source"] == s
                             and r["framing"] == f and r["version"] == v)
                if sel:
                    ax.plot([k for k, _ in sel], [y for _, y in sel], color=col, ls=ls, marker=mk, ms=4, lw=1.6, label=f"{f} {v}")
            ax.set_title(f"{p} predicting {s}'s G0" + (" (own)" if p == s else ""), fontsize=10)
            ax.set_ylim(0, 1.02)
            ax.set_xticks(range(3, 11))
            ax.spines[["top", "right"]].set_visible(False)
            if j == 0:
                ax.set_ylabel("p(true roll), six-face normalised")
            if i == 1:
                ax.set_xlabel("target roll K")
    axes[0][0].legend(fontsize=8, frameon=False, loc="upper left")
    fig.suptitle("Experiment 44, 3D: native continuation (C) vs explicit forecast (F0, F1), supplied vs blanked history", fontsize=11)
    fig.tight_layout()
    (root / "figures").mkdir(exist_ok=True)
    fig.savefig(root / "figures" / "fig44_3d_ptrue.png", dpi=150)


if __name__ == "__main__":
    main()

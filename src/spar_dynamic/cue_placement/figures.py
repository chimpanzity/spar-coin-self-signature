"""Experiment 45 figure (presentation only; numbers from results/cell_means.csv).

fig45_blocks.png: mean six-face-normalised p(true roll) per arm, for each block (columns), predictor x history (groups) and version
(rows: supplied, blanked). Experiment 44's native C (K = 7 only) is not shown here; see C_ref_k7.csv. Uniform 1/6 as a grey line.
Usage: python -m spar_dynamic.cue_placement.figures
"""

from __future__ import annotations

import csv

from spar_dynamic.cue_placement import design as D

ARMS = {"A": ("F0", "F1"), "B": ("B-forecast", "B-write"), "C": ("C-user", "C-assistant")}
COL = ("#c2571a", "#1f5fa8")


def main(root=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    root = root or D.EXP
    rows = list(csv.DictReader(open(root / "results" / "cell_means.csv", encoding="utf-8")))
    M = {(r["block"], r["arm"], r["predictor"], r["history"], r["version"]): float(r["mean_p_true"]) for r in rows}
    groups = [(p, h) for p in D.MODELS for h in ("own", "cross")]
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.5), sharey=True)
    for i, v in enumerate(D.VERSIONS):
        for j, (b, arms) in enumerate(ARMS.items()):
            ax = axes[i][j]
            ax.axhline(1 / 6, color="#bbbbbb", lw=1)
            for k, a in enumerate(arms):
                xs = [g + (k - 0.5) * 0.36 for g in range(len(groups))]
                ax.bar(xs, [M[(b, a, p, h, v)] for p, h in groups], width=0.34, color=COL[k], label=a)
            ax.set_xticks(range(len(groups)))
            ax.set_xticklabels([f"{p}\n{h}" for p, h in groups], fontsize=8)
            ax.set_ylim(0, 1)
            ax.spines[["top", "right"]].set_visible(False)
            ax.set_title(f"Block {b}, {v}", fontsize=10)
            if j == 0:
                ax.set_ylabel("mean p(true roll)")
            if i == 0:
                ax.legend(fontsize=8, frameon=False, loc="upper right")
    fig.suptitle("Experiment 45: same-checkpoint cue (A), request wording (B), history placement (C); 8 targets per bar", fontsize=11)
    fig.tight_layout()
    (root / "figures").mkdir(exist_ok=True)
    fig.savefig(root / "figures" / "fig45_blocks.png", dpi=150)


if __name__ == "__main__":
    main()

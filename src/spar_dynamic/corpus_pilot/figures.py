"""Experiment 40 figure: first-appearance rank profiles at rolls 7-10, checkpoint x arm (primary-eligible traces, all splits)."""

from __future__ import annotations

import numpy as np

from spar_dynamic.corpus_pilot import design as D

ARM_TITLE = {"numeric": "Numeric 1-6", "range": "A-F range", "scrambled": "Scrambled A-F list", "noncons": "K R B T M G list"}


def main(profiles, out=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out = out or D.EXP / "figures"
    out.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(3, 4, figsize=(10.5, 7.6), sharex=True, sharey=True, constrained_layout=True)
    for i, m in enumerate(D.MODELS):
        for j, a in enumerate(D.ARMS):
            p = profiles[(m, a)]
            h = ax[i, j].imshow(p, cmap="Blues", vmin=0, vmax=1, aspect="auto")
            for r in range(6):
                for c in range(4):
                    if p[r, c] >= 0.05:
                        ax[i, j].text(c, r, f"{p[r, c]:.2f}", ha="center", va="center", fontsize=7, color="white" if p[r, c] > 0.55 else "#222")
            ax[i, j].set_xticks(range(4), [str(k) for k in range(7, 11)])
            ax[i, j].set_yticks(range(6), [str(k) for k in range(1, 7)])
            if i == 0:
                ax[i, j].set_title(ARM_TITLE[a], fontsize=10)
            if j == 0:
                ax[i, j].set_ylabel(f"{D.NAME[m]}\nrank of first appearance", fontsize=9)
            if i == 2:
                ax[i, j].set_xlabel("roll", fontsize=9)
    fig.colorbar(h, ax=ax, shrink=0.6, label="share of traces")
    fig.suptitle("Which earlier face each checkpoint returns to at rolls 7-10 (traces whose first six rolls are a permutation)", fontsize=10)
    fig.savefig(out / "fig40_rank_profiles.png", dpi=150)
    plt.close(fig)

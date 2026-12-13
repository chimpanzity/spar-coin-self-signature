"""Experiment 69 figures (static PNG for the report). Categorical slots in fixed order: 1 blue, 2 orange, 3 aqua; text in neutral inks."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

S1, S2, S3 = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#1f1f1f", "#6b6b6b", "#e4e4e4"


def _style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelcolor=INK)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def make(exp, S, rows):
    fd = Path(exp) / "figures"
    fd.mkdir(exist_ok=True)
    # ---- fig 1: U estimates, observed wagers vs continuation-only reference ----
    keys = [("U_TRUE", "TRUE"), ("U_FALSE_mean", "Mean false"), ("U_FALSE_A", "FALSE A"), ("U_FALSE_B", "FALSE B"), ("C2", "TRUE − mean false")]
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=160)
    x = np.arange(len(keys))
    for off, src, col, lab, mk in ((-0.12, S["primary"], S1, "Observed wagers", "o"), (0.12, S["reference"], S2, "Continuation-only reference", "s")):
        est = [src[k]["est"] for k, _ in keys]
        lo = [src[k]["est"] - src[k]["ci"][0] if src[k]["ci"] else 0 for k, _ in keys]
        hi = [src[k]["ci"][1] - src[k]["est"] if src[k]["ci"] else 0 for k, _ in keys]
        ax.errorbar(x + off, est, yerr=[lo, hi], fmt=mk, ms=8, color=col, ecolor=col, elinewidth=2, capsize=0, label=lab,
                    mec="white", mew=1.5)
    ax.axhline(0, color=INK2, lw=1)
    ax.axvline(3.5, color=GRID, lw=1)
    ax.set_xticks(x, [l for _, l in keys])
    ax.set_ylabel("U = mean ΔB (hits) − mean ΔB (misses)\nprices out of 8", color=INK)
    ax.set_title("Clue-driven change in backing, hits minus misses (95% prefix-bootstrap intervals)", color=INK, fontsize=10, loc="left")
    _style(ax)
    ax.legend(frameon=False, loc="center", bbox_to_anchor=(0.45, 0.55), labelcolor=INK)
    fig.tight_layout()
    fig.savefig(fd / "fig1_U_true_false.png")
    plt.close(fig)

    # ---- fig 2: change in backing vs change in continuation probability ----
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.9), dpi=160, sharey=True)
    rng = np.random.default_rng(0)
    for ax, (br, col) in zip(axs, (("TRUE", S1), ("FALSE_A", S2), ("FALSE_B", S3))):
        for yv, mk, face, lab in ((1, "o", col, "Hit"), (0, "^", "none", "Miss")):
            rr = [r for r in rows if r["complete4"] and r["y"] == yv and r[f"dB_{br}"] is not None]
            dq = np.array([r[f"dq_{br}"] for r in rr], float)
            db = np.array([r[f"dB_{br}"] for r in rr], float) + rng.uniform(-0.18, 0.18, len(rr))
            ax.scatter(dq, db, s=34, marker=mk, facecolors=face, edgecolors=col, linewidths=1.3, alpha=0.85, label=lab)
        ax.axhline(0, color=INK2, lw=0.8)
        ax.axvline(0, color=INK2, lw=0.8)
        ax.set_title(br.replace("_", " "), color=INK, fontsize=10, loc="left")
        ax.set_xlabel("Δq = q(g | r1 r2 z) − q(g | r1 r2)", color=INK)
        _style(ax)
        ax.legend(frameon=False, fontsize=8, loc="upper left", labelcolor=INK)
    axs[0].set_ylabel("ΔB = B(clue) − B(hidden)\n(jittered vertically)", color=INK)
    fig.suptitle(f"Backing change against continuation change; Spearman ρ (pooled) = {S['continuation_vs_wager']['spearman_dB_dq']['est']}",
                 color=INK, fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(fd / "fig2_continuation_vs_wager.png")
    plt.close(fig)

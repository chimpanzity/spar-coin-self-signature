"""Experiment 63 report figures (added after the run; not part of the frozen analysis). Reads results/summary.json and exports/items.csv
only, so it cannot change any number. The frozen analysis's own figures are kept beside these.

python -m spar_dynamic.roll3_disclosure.figures
"""

from __future__ import annotations

import collections
import csv
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from spar_dynamic.roll3_disclosure import design as D  # noqa: E402

INK, MUTED, GRID = "#1f2328", "#59636e", "#d8dee4"
COL = {"hidden": "#2f6fdb", "revealed": "#d9822b"}
SHOWN = ("No / Correct", "No / Wrong", "Yes / Wrong")
TITLE = {"No / Correct": "Roll 3 differs from guess;\nguess correct", "No / Wrong": "Roll 3 differs from guess;\nguess wrong",
         "Yes / Wrong": "Roll 3 equals guess;\nguess wrong"}


def style(ax):
    ax.grid(color=GRID, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=8)


def main(exp=D.EXP):
    s = json.loads((exp / "results" / "summary.json").read_text(encoding="utf-8"))
    rows = [r for r in csv.DictReader(open(exp / "exports" / "items.csv", encoding="utf-8")) if r["complete"] == "True"]
    grp = lambda r: ("Yes" if r["M"] == "1" else "No") + " / " + ("Correct" if r["y"] == "1" else "Wrong")
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.8), dpi=150, sharey=True)
    for ax, g in zip(axs, SHOWN):
        d = collections.Counter(int(r["delta"]) for r in rows if grp(r) == g)
        st = s["strata"][g]
        xs = list(range(-4, 5))
        ax.bar(xs, [d.get(x, 0) / st["n"] for x in xs], color="#7a8594", width=0.7)
        ax.axvline(0, color=MUTED, lw=0.8, ls=":")
        ax.axvline(st["mean_delta"], color=INK, lw=1.6)
        ax.axvspan(st["ci"][0], st["ci"][1], color=INK, alpha=0.12, lw=0)
        ax.set_title(f"{TITLE[g]} (n = {st['n']})", fontsize=9, color=INK, loc="left")
        ax.text(0.98, 0.95, f"mean {st['mean_delta']:+.2f}\n[{st['ci'][0]:+.2f}, {st['ci'][1]:+.2f}]", transform=ax.transAxes, ha="right", va="top",
                fontsize=8, color=INK)
        ax.set_xticks(xs)
        ax.set_xlabel("Change in prices kept (revealed - hidden)", color=INK, fontsize=8)
        style(ax)
        ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("Share of items", color=INK)
    fig.text(0.01, 0.01, "No item had roll 3 equal to a correct guess (r3 = r4 never occurred). Line and band: mean and prefix-cluster 95% interval.",
             fontsize=7, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(exp / "figures" / "fig1_paired_backing_change.png")
    plt.close(fig)
    curves = s["choices"]["curves"]
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.6), dpi=150, sharey=True)
    for ax, g in zip(axs, SHOWN):
        for cd, mk in (("hidden", "o"), ("revealed", "s")):
            ax.plot(range(len(D.H)), curves[cd][g], color=COL[cd], marker=mk, ms=4, lw=2, label=f"Roll 3 {cd}")
        ax.set_xticks(range(len(D.H)))
        ax.set_xticklabels([str(c) for c in D.H])
        ax.set_ylim(-0.03, 1.03)
        ax.set_title(f"{TITLE[g]} (n = {s['strata'][g]['n']})", fontsize=9, color=INK, loc="left")
        ax.set_xlabel("PASS price (evenly spaced)", color=INK, fontsize=8)
        style(ax)
    axs[0].set_ylabel("KEEP rate", color=INK)
    axs[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(exp / "figures" / "fig2_keep_rate_by_price.png")
    plt.close(fig)


if __name__ == "__main__":
    main()

"""Experiment 39 figures: continuation in first-appearance coding, and SLOT across positions (distance and mis-indexing)."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from spar_dynamic.lettered_die import design as D  # noqa: E402

COL = {"numeric": "#8a8a8a", "letters": "#2a78d6"}
INK, MUT = "#222222", "#666666"


def _clean(a):
    for s in ("top", "right"):
        a.spines[s].set_visible(False)


def figures(R):
    out = D.EXP / "figures"
    out.mkdir(exist_ok=True)
    # 1. continuation: probability on each first-appearance label (1 = first face seen) at rolls 7-10
    fig, ax = plt.subplots(2, 4, figsize=(11, 5.2), sharey=True)
    for i, m in enumerate(D.MODELS):
        for j, pos in enumerate(range(7, 11)):
            a = ax[i][j]
            for n, (name, off) in enumerate((("numeric", -0.2), ("letters", 0.2))):
                v = R[name]["stage1"][m]["first_appearance_labels_7_10"].get(pos)
                if v:
                    a.bar([x + off for x in range(1, 7)], v, 0.38, color=COL[name], label=name if (i, j) == (0, 0) else None)
            a.set_title(f"{m.capitalize()}, roll {pos}", fontsize=9.5, loc="left", color=INK)
            a.set_xticks(range(1, 7))
            if i == 1:
                a.set_xlabel("Order of first appearance in rolls 1-6", fontsize=8.5)
            _clean(a)
        ax[i][0].set_ylabel("Mean probability (G policy, T = 1)", fontsize=8.5)
    fig.legend(loc="upper center", ncol=2, frameon=False, fontsize=9)
    fig.text(0.5, 0.005, "Sampled G sequences (T = 0.7) whose first six rolls use every face once; probabilities are the model's native next-roll policy along each sequence.",
             ha="center", fontsize=7.8, color=MUT)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(out / "fig39_continuation_first_appearance.png", dpi=170)
    plt.close(fig)
    # 2. SLOT across positions: distance to own two-step target, and mis-indexing (free answer = roll k+1), separately
    fig, ax = plt.subplots(2, 2, figsize=(10, 6.6), sharex=True)
    for i, m in enumerate(D.MODELS):
        a = ax[0][i]
        for name in ("numeric", "letters"):
            bk = [r for r in R[name]["stage5"]["by_k"] if r["predictor"] == m]
            ks = [r["k"] for r in bk]
            a.plot(ks, [r["d2_own_SLOT"] for r in bk], color=COL[name], lw=2, marker="o", ms=4, label=f"{name} SLOT")
            a.plot(ks, [r["d2_own_B"] for r in bk], color=COL[name], lw=1.4, ls="--", label=f"{name} B")
            a.plot(ks, [r["base_rule2"] for r in bk], color=COL[name], lw=1, ls=":", label=f"{name} two-step rule")
        a.set_title(f"{m.capitalize()}: distance to own roll k+2 policy (bits)", fontsize=9.5, loc="left")
        _clean(a)
        a2 = ax[1][i]
        for name in ("numeric", "letters"):
            for cond, ls in (("SLOT", "-"), ("B", "--")):
                f = R[name]["stage5"]["free"][f"distinct|{m}|{cond}"]["by_k"]
                ks = sorted(f, key=int)
                a2.plot([int(k) for k in ks], [f[k]["k1_nc"] / max(f[k]["nc"], 1) for k in ks], color=COL[name], ls=ls, lw=1.8 if cond == "SLOT" else 1.2,
                        marker="o" if cond == "SLOT" else None, ms=4, label=f"{name} {cond}")
        a2.set_title(f"{m.capitalize()}: free answer = roll k+1 (mis-indexing)", fontsize=9.5, loc="left")
        a2.set_xlabel("Rolls shown (k); target roll k+2", fontsize=8.5)
        a2.set_ylim(0, 1)
        _clean(a2)
    ax[0][0].legend(fontsize=7.5, frameon=False)
    ax[1][0].legend(fontsize=7.5, frameon=False)
    fig.text(0.5, 0.005, "Distinct sequences; positions where roll k+1 equals roll k+2 are excluded from the mis-indexing rate.", ha="center", fontsize=7.8, color=MUT)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(out / "fig39_slot_by_position.png", dpi=170)
    plt.close(fig)

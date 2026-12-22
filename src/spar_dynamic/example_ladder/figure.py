"""Figure 5-style plot for Experiment 98: two panels (no examples | ten examples), KEEP count by PASS cost for rolls 8 and 9, identical
axes, colours and denominators (sources with all 32 decisions valid). Reads results/figure5_keep_by_price.csv only:

    python -m spar_dynamic.example_ladder.figure <figure5_keep_by_price.csv> [out.svg]
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

COL = {8: "#257de0", 9: "#f47230"}                  # rolls 8 and 9 keep their Exp96/97 colours
PANELS = (("none", "No examples (fresh rerun)"), ("ten", "Ten examples"))


def _marker(roll, a, b, tip):
    if roll == 8:
        return f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.5" fill="{COL[8]}" stroke="#ffffff" stroke-width="2"><title>{tip}</title></circle>'
    return f'<rect x="{a - 4.5:.1f}" y="{b - 4.5:.1f}" width="9" height="9" fill="{COL[9]}" stroke="#ffffff" stroke-width="2"><title>{tip}</title></rect>'


def svg_from_csv(path):
    rows = list(csv.DictReader(Path(path).open(encoding="utf-8")))
    prices = sorted({int(r["price"]) for r in rows})
    be = {int(r["price"]): float(r["break_even"]) for r in rows}
    n = max((int(r["n_complete"]) for r in rows), default=0)
    W, H, T, B, L0, PW, GAP = 900, 380, 70, 66, 56, 360, 64
    ph = H - T - B
    y = lambda k: T + ph * (1 - (k / n if n else 0))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<title>KEEP count by PASS cost, rolls 8 and 9, without and with ten example sequences (n = {n} complete sources per point)</title>',
         f'<text x="{L0}" y="18" fill="#191919">Sources choosing KEEP, of n = {n} with all 32 decisions valid</text>']
    for i, (x0, lx) in enumerate(((L0 + 22 + 18, 0), (L0 + 22 + 18 + 92, 1))):
        roll = 8 + i
        s.append(f'<line x1="{x0}" x2="{x0 + 22}" y1="38" y2="38" stroke="{COL[roll]}" stroke-width="2"/>' + _marker(roll, x0 + 11, 38, f"roll {roll}"))
        s.append(f'<text x="{x0 + 28}" y="42" fill="#191919">roll {roll}</text>')
    for pi, (cond, title) in enumerate(PANELS):
        L = L0 + pi * (PW + GAP)
        xs = {c: L + PW * i / (len(prices) - 1) for i, c in enumerate(prices)}
        s.append(f'<text x="{L}" y="{T - 8}" fill="#191919" font-weight="600">{title}</text>')
        for frac in (0, 0.25, 0.5, 0.75, 1):
            yy = T + ph * (1 - frac)
            s.append(f'<line x1="{L}" x2="{L + PW}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="#e5e5e5" stroke-width="1"/>')
            s.append(f'<text x="{L - 8}" y="{yy + 4:.1f}" text-anchor="end" fill="#666666">{round(frac * n)}</text>')
        for c, x in xs.items():
            s.append(f'<text x="{x:.1f}" y="{T + ph + 18}" text-anchor="middle" fill="#191919">{c}</text>')
            s.append(f'<text x="{x:.1f}" y="{T + ph + 33}" text-anchor="middle" fill="#666666">{int(round(be[c] * 100))}%</text>')
        s.append(f'<text x="{L + PW / 2:.1f}" y="{H - 8}" text-anchor="middle" fill="#666666">PASS cost (top) and break-even match probability (bottom)</text>')
        for roll in (9, 8):
            pts = sorted(((int(r["price"]), int(r["keep_complete"]), int(r["n_complete"])) for r in rows
                          if r["condition"] == cond and int(r["roll"]) == roll), key=lambda t: t[0])
            if not pts or not n:
                continue
            s.append(f'<polyline fill="none" stroke="{COL[roll]}" stroke-width="2" points="' +
                     " ".join(f"{xs[c]:.1f},{y(k):.1f}" for c, k, _ in pts) + '"/>')
            for c, k, d in pts:
                s.append(_marker(roll, xs[c], y(k), f"{title}, roll {roll}, PASS {c}: KEEP {k}/{d}"))
        s.append(f'<line x1="{L}" x2="{L + PW}" y1="{T + ph:.1f}" y2="{T + ph:.1f}" stroke="#666666" stroke-width="1"/>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix(".svg")
    out.write_text(svg_from_csv(src), encoding="utf-8", newline="\n")
    print(out)

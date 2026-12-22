"""Figure 5-style plot for Experiment 99: four panels in the order Unaided · Deliberation · Mental simulation · Observation, KEEP count by
PASS cost for rolls 8 and 9, common axes, colours and denominators (the same retained sources in every panel). Unaided and Observation are
Exp98 archives (marked in the panel titles and caption). Reads results/figure5_four_panel.csv only:

    python -m spar_dynamic.simulate_ladder.figure <figure5_four_panel.csv> [out.svg]
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

COL = {8: "#257de0", 9: "#f47230"}                  # rolls 8 and 9 keep their Exp96-98 colours
DASH = {8: "", 9: ' stroke-dasharray="5 3"'}
PANELS = (("none", "Unaided", True), ("deliberate", "Deliberation", False), ("simulate", "Mental simulation", False), ("ten", "Observation", True))


def _marker(roll, a, b, tip):
    if roll == 8:
        return f'<circle cx="{a:.1f}" cy="{b:.1f}" r="5.5" fill="{COL[8]}" stroke="#ffffff" stroke-width="2"><title>{tip}</title></circle>'
    return f'<rect x="{a - 3.5:.1f}" y="{b - 3.5:.1f}" width="7" height="7" fill="{COL[9]}" stroke="#ffffff" stroke-width="2"><title>{tip}</title></rect>'


def svg_from_csv(path):
    rows = list(csv.DictReader(Path(path).open(encoding="utf-8")))
    prices = sorted({int(r["price"]) for r in rows})
    be = {int(r["price"]): float(r["break_even"]) for r in rows}
    n = max((int(r["n_complete"]) for r in rows), default=0)
    W, H, T, B, L0, PW, GAP = 1180, 400, 78, 86, 48, 236, 40
    ph = H - T - B
    y = lambda k: T + ph * (1 - (k / n if n else 0))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<title>KEEP count by PASS cost, rolls 8 and 9, in four conditions (n = {n} sources with all decisions valid in every panel)</title>',
         f'<text x="{L0}" y="18" fill="#191919">Sources choosing KEEP, of n = {n} with all decisions valid in every condition</text>']
    for i, x0 in enumerate((L0 + 40, L0 + 132)):
        roll = 8 + i
        s.append(f'<line x1="{x0}" x2="{x0 + 22}" y1="40" y2="40" stroke="{COL[roll]}" stroke-width="2"{DASH[roll]}/>' + _marker(roll, x0 + 11, 40, f"roll {roll}"))
        s.append(f'<text x="{x0 + 28}" y="44" fill="#191919">roll {roll}</text>')
    for pi, (cond, title, arch) in enumerate(PANELS):
        L = L0 + pi * (PW + GAP)
        xs = {c: L + PW * i / (len(prices) - 1) for i, c in enumerate(prices)}
        s.append(f'<text x="{L}" y="{T - 10}" fill="#191919" font-weight="600">{title}'
                 + (' <tspan fill="#666666" font-weight="400">(Exp98, archived)</tspan>' if arch else ' <tspan fill="#666666" font-weight="400">(new)</tspan>')
                 + '</text>')
        for frac in (0, 0.25, 0.5, 0.75, 1):
            yy = T + ph * (1 - frac)
            s.append(f'<line x1="{L}" x2="{L + PW}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="#e5e5e5" stroke-width="1"/>')
            if pi == 0:
                s.append(f'<text x="{L - 8}" y="{yy + 4:.1f}" text-anchor="end" fill="#666666">{round(frac * n)}</text>')
        for c, x in xs.items():
            s.append(f'<text x="{x:.1f}" y="{T + ph + 18}" text-anchor="middle" fill="#191919" font-size="11">{c}</text>')
            s.append(f'<text x="{x:.1f}" y="{T + ph + 33}" text-anchor="middle" fill="#666666" font-size="10">{int(round(be[c] * 100))}%</text>')
        for roll in (8, 9):                      # roll 9 (dashed, smaller square) drawn on top so coincident curves stay visible
            pts = sorted(((int(r["price"]), int(r["keep_complete"]), int(r["n_complete"])) for r in rows
                          if r["condition"] == cond and int(r["roll"]) == roll), key=lambda t: t[0])
            if not pts or not n:
                continue
            s.append(f'<polyline fill="none" stroke="{COL[roll]}" stroke-width="2"{DASH[roll]} points="' +
                     " ".join(f"{xs[c]:.1f},{y(k):.1f}" for c, k, _ in pts) + '"/>')
            for c, k, d in pts:
                s.append(_marker(roll, xs[c], y(k), f"{title}, roll {roll}, PASS {c}: KEEP {k}/{d}"))
        s.append(f'<line x1="{L}" x2="{L + PW}" y1="{T + ph:.1f}" y2="{T + ph:.1f}" stroke="#666666" stroke-width="1"/>')
    s.append(f'<text x="{W / 2:.0f}" y="{H - 30}" text-anchor="middle" fill="#666666">PASS cost (top row) and break-even match probability (bottom row)</text>')
    s.append(f'<text x="{L0}" y="{H - 10}" fill="#666666" font-size="11">Unaided and Observation are Exp98 archives (collected 2026-12-22 03:06–04:19 UTC); '
             'Deliberation and Mental simulation are Exp99, collected in one interleaved run. Comparisons across runs are descriptive.</text>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix(".svg")
    out.write_text(svg_from_csv(src), encoding="utf-8", newline="\n")
    print(out)

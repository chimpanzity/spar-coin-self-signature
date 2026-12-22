"""Experiment 101 figure: four cells (rows blind / visible, columns minimal / max effort), number of lists by hits (eighth digit = 5 among a
list's ten lines, 0-10), common axes. Reads results/figure_hits_distribution.csv only:

    python -m spar_dynamic.written_reconstruction_16k.figure <figure_hits_distribution.csv> [out.svg]
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

BAR = "#257de0"
TITLES = {("blind", "minimal"): "Blind · minimal effort", ("blind", "max"): "Blind · maximum effort",
          ("visible", "minimal"): "One reply visible · minimal effort", ("visible", "max"): "One reply visible · maximum effort"}


def svg_from_csv(path):
    rows = list(csv.DictReader(Path(path).open(encoding="utf-8")))
    ymax = 27                                   # headroom above 24 so bar labels clear the panel title
    W, H, L0, T0, PW, PH, GX, GY = 900, 560, 56, 70, 360, 170, 90, 90
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         '<title>Lists by number of eighth digits equal to 5 (of ten lines), per arm and effort</title>',
         f'<text x="{L0}" y="20" fill="#191919">Lists (of 24 per cell) by how many of their ten lines put 5 in position 8</text>',
         f'<text x="{L0}" y="38" fill="#666666" font-size="11">Direct generation under the original prompt: 24/24 single replies had 5 (Eval 83 bank). '
         'Eval 83 blind single forecasts: 7/24.</text>']
    for ci, (a, e) in enumerate((("blind", "minimal"), ("blind", "max"), ("visible", "minimal"), ("visible", "max"))):
        L = L0 + (ci % 2) * (PW + GX)
        T = T0 + (ci // 2) * (PH + GY)
        cell = sorted((r for r in rows if r["arm"] == a and r["effort"] == e), key=lambda r: int(r["hits"]))
        n = int(cell[0]["n_valid"]) if cell else 0
        mean = cell[0]["mean_fraction"] if cell else ""
        mtxt = f"mean share {float(mean):.2f}" if mean not in ("", "None") else "no valid lists"
        s.append(f'<text x="{L}" y="{T - 10}" fill="#191919" font-weight="600">{TITLES[(a, e)]} '
                 f'<tspan fill="#666666" font-weight="400">(n = {n} valid; {mtxt})</tspan></text>')
        for v in (0, 6, 12, 18, 24):
            yy = T + PH * (1 - v / ymax)
            s.append(f'<line x1="{L}" x2="{L + PW}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="#e5e5e5" stroke-width="1"/>')
            s.append(f'<text x="{L - 8}" y="{yy + 4:.1f}" text-anchor="end" fill="#666666">{v}</text>')
        bw = PW / 11
        for r in cell:
            k, c = int(r["hits"]), int(r["lists"])
            x = L + k * bw
            h = PH * c / ymax
            if c:
                s.append(f'<rect x="{x + 3:.1f}" y="{T + PH - h:.1f}" width="{bw - 6:.1f}" height="{h:.1f}" rx="2" fill="{BAR}">'
                         f'<title>{TITLES[(a, e)]}: {c} lists with {k}/10</title></rect>')
                s.append(f'<text x="{x + bw / 2:.1f}" y="{T + PH - h - 4:.1f}" text-anchor="middle" fill="#191919" font-size="11">{c}</text>')
            s.append(f'<text x="{x + bw / 2:.1f}" y="{T + PH + 16}" text-anchor="middle" fill="#666666" font-size="11">{k}</text>')
        s.append(f'<line x1="{L}" x2="{L + PW}" y1="{T + PH}" y2="{T + PH}" stroke="#666666" stroke-width="1"/>')
        s.append(f'<text x="{L + PW / 2:.1f}" y="{T + PH + 34}" text-anchor="middle" fill="#666666" font-size="11">lines (of 10) with 5 in position 8</text>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix(".svg")
    out.write_text(svg_from_csv(src), encoding="utf-8", newline="\n")
    print(out)

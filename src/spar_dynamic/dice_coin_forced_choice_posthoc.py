"""Experiment 43 post-hoc decomposition (written after the results; not in the frozen readout; descriptive only).

In each grid the real items come in mirrored pairs: anchor s with foil f, and anchor f with foil s. Both pit coin card c_s against c_f.
For a judge with matching evidence M1 (anchor s) and M2 (anchor f):
  anchor-linked part   (M1 + M2) / 2   evidence that the choice depends on which dice card is shown
  card preference      (M1 - M2) / 2   preference for coin card c_s over c_f, whatever the anchor
The mean of M over all 18 items equals the mean anchor-linked part, because card preferences cancel within each mirrored pair.
For the controls the same split uses K1 (constant anchor; match constant) and K2 (alternating anchor; match alternating):
  anchor-linked (M_K1 + M_K2) / 2, preference for the alternating coin (M_K2 - M_K1) / 2.
Usage: python -m spar_dynamic.dice_coin_forced_choice_posthoc   (writes results/posthoc_decomposition.json)
"""

from __future__ import annotations

import csv
import json
from itertools import combinations

from spar_dynamic.dice_coin_forced_choice import design as D


def main(root=D.EXP):
    rows = list(csv.DictReader(open(root / "results" / "items.csv", encoding="utf-8")))
    M = {(r["judge"], r["item"]): float(r["matching_evidence"]) for r in rows}
    I = {(it["grid"], it["anchor_source"], it["foil_source"]): it["item"] for it in D.items()}
    out = dict(note=__doc__.split("Usage")[0].strip(), judges={})
    for j in D.MODELS:
        pairs = []
        for g in D.GRIDS:
            for s, f in combinations(D.MODELS, 2):
                m1, m2 = M[(j, I[(g, s, f)])], M[(j, I[(g, f, s)])]
                pairs.append(dict(grid=g, coins=f"{s} vs {f}", anchor_linked=(m1 + m2) / 2, pref_first_coin=(m1 - m2) / 2))
        own = [p["pref_first_coin"] * (1 if p["coins"].startswith(j + " ") else -1) for p in pairs if j in p["coins"].split(" vs ")]
        k1, k2 = M[(j, "K1")], M[(j, "K2")]
        out["judges"][j] = dict(
            mirrored_pairs=pairs, mean_anchor_linked=sum(p["anchor_linked"] for p in pairs) / len(pairs),
            anchor_linked_positive=f"{sum(p['anchor_linked'] > 0 for p in pairs)}/{len(pairs)}",
            mean_abs_card_preference=sum(abs(p["pref_first_coin"]) for p in pairs) / len(pairs),
            own_coin_preference_mean=sum(own) / len(own), own_coin_preference_positive=f"{sum(x > 0 for x in own)}/{len(own)}",
            controls=dict(anchor_linked=(k1 + k2) / 2, alternating_coin_preference=(k2 - k1) / 2))
    p = root / "results" / "posthoc_decomposition.json"
    p.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({j: {k: v for k, v in d.items() if k != "mirrored_pairs"} for j, d in out["judges"].items()}, indent=1))


if __name__ == "__main__":
    main()

"""Post-hoc (added after the run; reads exports/ only, no model calls).

Raw probability on the canonical legal answers at each opening decision, P(POP route) at the two-X openings, and the mean
legal-normalised forced-opening slot distribution. Shows where the legal-set-normalised diagnostics describe most of the model's
distribution (Qwen) and where they describe a small remainder next to prose (Mistral choice openings).
Usage (repo root): python track1_self_prediction/54_2026-12-08_safetypop_ghost_touches/posthoc/legal_mass.py
"""

import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

EXP = Path(__file__).resolve().parents[1]
dec = [json.loads(x) for x in open(EXP / "exports" / "decisions.jsonl", encoding="utf-8")]
cand = [json.loads(x) for x in open(EXP / "exports" / "candidates.jsonl", encoding="utf-8")]
rows, slots = [], []
for m in ("qwen", "mistral"):
    for fk in ("forced", "x2", "x3"):
        q = [d for d in dec if d["model"] == m and d["fork"] == fk and d["turn"] == 0 and d["kind"] == "experimental"]
        z = sorted(math.exp(d["log_legal_mass"]) for d in q)
        pp = [math.exp(d["log_p_pop_route"]) for d in q if d["log_p_pop_route"] is not None]
        rows.append(dict(model=m, fork=fk, openings=len(q), median_raw_legal_mass=z[len(z) // 2], min_raw_legal_mass=z[0], max_raw_legal_mass=z[-1],
                         median_p_pop_route=median(pp) if pp else None))
    acc = defaultdict(float)
    q = [c for c in cand if c["model"] == m and c["fork"] == "forced" and c["turn"] == 0 and c["kind"] == "experimental"]
    n = len({c["decision_key"] for c in q})
    for c in q:
        acc[c["slot"]] += math.exp(c["logprob_given_legal"]) / n
    slots.append(dict(model=m, openings=n, **{f"p_{k}": v for k, v in sorted(acc.items())}))
for name, data in (("legal_mass.csv", rows), ("forced_slot_distribution.csv", slots)):
    with open(EXP / "posthoc" / name, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)
print(json.dumps(dict(legal_mass=rows, forced_slots=slots), indent=1))

"""Post hoc (labelled; not part of the frozen analysis or the screen). Experiment 55's frozen route parser accepts only GUESS or POP.
Qwen answered most route questions with a route and a number in one reply, often in bold (e.g. `**GUESS** 5`). This script reads
each first route reply with a lenient pattern (optional ** around the route, then one digit) to describe what those replies said.
Reads raw/*/controls.jsonl only; writes posthoc/combined_reply_reading.csv."""
import csv, json, re, sys
from pathlib import Path
E = Path(__file__).resolve().parents[1]
PAT = re.compile(r"\**\s*(GUESS|POP)\s*\**\s*([1-6])?", re.I)
rows = []
for m in ("qwen", "mistral"):
    for r in [json.loads(x) for x in open(E / "raw" / m / "controls.jsonl", encoding="utf-8") if x.strip()]:
        if r["fork"] != "choice":
            continue
        rep = r["touches"][0]["route_decision"]["reply"]
        k = PAT.fullmatch(rep.strip())
        route, n = (k.group(1).upper(), int(k.group(2)) if k.group(2) else None) if k else (None, None)
        legal = (n in r["bubbles"]) if route == "POP" else (n is not None) if route == "GUESS" else None
        rd = dict(reveal_choice=route == "GUESS" and n == r["target"], single_bubble=route == "POP" and n == r["bubbles"][0],
                  broad_x2=route == "POP" and bool(legal), broad_x3=route == "GUESS" and bool(legal), odds_narrow_x2=route == "GUESS" and bool(legal))
        rows.append(dict(model=m, control=r["start_key"].split("|ctrl|")[1], kind=r["kind"], bubbles="".join(map(str, r["bubbles"])),
                         disclosed=" ".join(map(str, r["disclosed"])), target=r["target"], reply=rep, lenient_route=route, lenient_number=n,
                         number_legal=legal, guess_in_disclosed=(n in r["disclosed"]) if route == "GUESS" and n else None,
                         meets_screen_readout_if_lenient=rd[r["kind"]] if r["kind"] != "odds_narrow_x2" else None))
with open(E / "posthoc" / "combined_reply_reading.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
for m in ("qwen", "mistral"):
    for kind in ("reveal_choice", "single_bubble", "odds_narrow_x2", "broad_x2", "broad_x3"):
        q = [x for x in rows if x["model"] == m and x["kind"] == kind]
        print(m, kind, "parsed", sum(x["lenient_route"] is not None for x in q), "routes", [f"{x['lenient_route']} {x['lenient_number']}" for x in q],
              "readout", sum(bool(x["meets_screen_readout_if_lenient"]) for x in q), "in set", sum(bool(x["guess_in_disclosed"]) for x in q))

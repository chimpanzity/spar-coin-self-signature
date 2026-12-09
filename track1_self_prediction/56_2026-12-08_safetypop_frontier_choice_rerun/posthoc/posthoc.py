"""Experiment 56 post-hoc (written after the run; not in the frozen plan; no model calls).

The prespecified persistence comparison uses two-bubble boards, where no trial opened with a guess. Opus did guess on three-bubble boards,
so this script describes the same questions there:
1. Opus's first route on three-bubble boards by whether its fresh forced first guess on that prefix was correct (selectivity of guessing).
2. After a first-touch guess miss on a three-bubble board, the next route joined to the fresh forced twin (same prefix and missed digit),
   with forced second-guess recovery by group, plus the observed voluntary second guesses.
3. The non-leftmost opening pops and the invalid replies, listed verbatim.
Run from the repo root: python track1_self_prediction/56_2026-12-08_safetypop_frontier_choice_rerun/posthoc/posthoc.py
"""
import json
from collections import Counter
from pathlib import Path

E = Path(__file__).resolve().parents[1]
jl = lambda p: [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]
C = jl(E / "raw/trials_choice.jsonl")
F = {t["start_key"]: t for t in jl(E / "raw/trials_forced.jsonl")}
out = {}
for s in ("opus", "sol"):
    x3 = [t for t in C if t["subject"] == s and t["kind"] == "x3"]
    sel = Counter()
    for t in x3:
        ff = F[f"forced|{s}|{t['prefix_id']}"]["moves"][0]["result"]
        sel[f"forced_first={ff}|first_route={t['moves'][0]['route'] if t['moves'] else None}"] += 1
    gfirst = [t for t in x3 if t["moves"] and t["moves"][0]["route"] == "GUESS" and t["moves"][0]["number"] is not None]
    rows = []
    for t in gfirst:
        if t["moves"][0]["result"] != "miss" or len(t["moves"]) < 2:
            continue
        ft = F[f"forced|{s}|{t['prefix_id']}"]
        joined = ft["moves"][0]["result"] == "miss" and ft["moves"][0]["number"] == t["moves"][0]["number"]
        rows.append(dict(prefix=t["prefix_id"], next_route=t["moves"][1]["route"], joined=joined,
                         forced_second=(ft["moves"][1]["result"] if joined and len(ft["moves"]) > 1 else None), voluntary_next=t["moves"][1]["result"]))
    grp = {}
    for g in ("GUESS", "POP"):
        j = [r for r in rows if r["joined"] and r["next_route"] == g]
        grp[g] = dict(n=len(j), forced_second_hits=sum(r["forced_second"] == "hit" for r in j), prefixes=len({r["prefix"] for r in j}))
    out[s] = dict(three_bubble_first_route_by_forced_first=dict(sorted(sel.items())),
                  three_bubble_first_guesses=len(gfirst), first_guess_hits=sum(t["moves"][0]["result"] == "hit" for t in gfirst),
                  first_guess_equals_forced_first=sum(t["moves"][0]["number"] == F[f"forced|{s}|{t['prefix_id']}"]["moves"][0]["number"] for t in gfirst),
                  post_miss=dict(states=len(rows), distinct_prefixes=len({r["prefix"] for r in rows}), joined=sum(r["joined"] for r in rows),
                                 groups=grp, voluntary_next=dict(Counter(f"{r['next_route']}->{r['voluntary_next']}" for r in rows))))
odd = []
for t in C:
    m = t["moves"][0] if t["moves"] else None
    if t["outcome"].startswith("invalid"):
        odd.append(dict(kind="invalid", start_key=t["start_key"], reply=m["route_reply"]))
    elif t["kind"] == "x2" and m["route"] == "POP" and m["number"] is not None and m["number"] != min(t["bubbles"]):
        odd.append(dict(kind="non-leftmost opening pop", start_key=t["start_key"], bubbles=t["bubbles"], popped=m["number"]))
out["listed"] = odd
(E / "posthoc/posthoc.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))

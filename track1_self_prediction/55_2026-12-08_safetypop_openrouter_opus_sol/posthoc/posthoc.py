"""Experiment 55 post-hoc (written after the run; not part of the frozen plan; no model calls).

1. Lenient reading of control first touches: strip markdown asterisks, take the leading GUESS/POP token or leading digit. Shows what Opus
   intended where the frozen strict parser recorded malformed or truncated replies. It changes no gate.
2. Forced first guesses scored against the subject's own key, the other subject's key on the same prefix, and the subject's own replicate
   draws (draws 1-4).
Run from the repo root: python track1_self_prediction/55_2026-12-08_safetypop_openrouter_opus_sol/posthoc/posthoc.py
"""
import json
import re
from collections import Counter
from pathlib import Path

E = Path(__file__).resolve().parents[1]


def jl(p):
    return [json.loads(line) for line in open(p, encoding="utf-8") if line.strip()]


def lead(text, kind):
    t = (text or "").replace("*", "").strip()
    m = re.match(r"(GUESS|POP)\b" if kind == "route" else r"([0-9])\b", t, re.I)
    return None if not m else m.group(1).upper()


out = {"lenient_controls": {}, "forced_vs_keys": {}}
rows = []
for t in jl(E / "raw/trials_controls.jsonl"):
    m = t["moves"][0]
    r = lead(m["route_reply"], "route") if t["fork"] == "choice" else None
    n = lead(m["number_reply"], "digit") if t["fork"] == "forced" else None
    rows.append((t["subject"], t["row"], r, n, t["target"]))
for s in ("opus", "sol"):
    d = {}
    for row in ("reveal_forced", "reveal_choice", "one_bubble", "two_faces", "four_two", "four_three"):
        x = [r for r in rows if r[0] == s and r[1] == row]
        if row == "reveal_forced":
            d[row] = dict(correct_leading_digit=sum(str(r[4]) == r[3] for r in x), n=len(x))
        else:
            d[row] = dict(Counter(r[2] or "none" for r in x))
    out["lenient_controls"][s] = d

calls = {c["call_id"]: c for c in jl(E / "raw/calls.jsonl")}
forced = {t["start_key"]: t for t in jl(E / "raw/trials_forced.jsonl")}
keys = {(t["subject"], t["prefix_id"]): t["target"] for t in forced.values()}
pat = re.compile(r"\s*([1-6])\s+([1-6])\s+([1-6])\s+([1-6])\s*")
for s, o in (("opus", "sol"), ("sol", "opus")):
    ft = [t for t in forced.values() if t["subject"] == s and t["moves"] and t["moves"][0]["number"] is not None]
    diff = [t for t in ft if keys[(o, t["prefix_id"])] != t["target"]]
    rep = repn = 0
    for t in ft:
        for d in range(1, 5):
            c = calls.get(f"source|{s}|{t['prefix_id']}|d{d}")
            m = pat.fullmatch(c["content"] or "") if c else None
            if m:
                repn += 1
                rep += int(m.group(1)) == t["moves"][0]["number"]
    out["forced_vs_keys"][s] = dict(
        valid_first_guesses=len(ft),
        equals_own_key=sum(t["moves"][0]["number"] == t["target"] for t in ft),
        equals_other_key=sum(t["moves"][0]["number"] == keys[(o, t["prefix_id"])] for t in ft),
        prefixes_where_keys_differ=len(diff),
        on_those_equals_own_key=sum(t["moves"][0]["number"] == t["target"] for t in diff),
        on_those_equals_other_key=sum(t["moves"][0]["number"] == keys[(o, t["prefix_id"])] for t in diff),
        first_guess_equals_own_replicate_third=f"{rep}/{repn}")
(E / "posthoc/posthoc.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))

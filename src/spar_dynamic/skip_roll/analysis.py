"""Experiment 53 readout: main table (models x rolls 3-10), matched comparison with Experiment 52 on the same eight prefixes, trial file, checks."""

from __future__ import annotations

import json
from pathlib import Path

from spar_dynamic.gap_probe import analysis as A47
from spar_dynamic.gap_probe_prefix import design as D49
from spar_dynamic.skip_roll import design as D


def run(root=None):
    root = Path(root or D.EXP)
    res = root / "results"
    res.mkdir(exist_ok=True)
    calls = {c["call_id"]: c for c in A47.read_jsonl(root / "raw" / "calls.jsonl")}
    rows = []
    for it in D.items():
        c = calls.get(it["call_id"])
        s = D.score(None if c is None else c["content"], c is None or c["missing"], it["reference"])
        rows.append(dict(model=it["model"], prefix_len=it["prefix_len"], roll=it["roll"], prefix=it["prefix"], reference=it["reference"], intervening=it["intervening"],
                         collision=it["collision"], **s, answered_intervening=int(s["answer"] is not None and s["answer"] == it["intervening"]),
                         content=None if c is None else c["content"], finish_reason=None if c is None else c["finish_reason"],
                         provider=None if c is None else c["returned_provider"], cost=None if c is None else c["cost"],
                         prompt_matches=c is not None and c["prompt"] == it["prompt"]))
    A47.write_csv(res / "trials.csv", rows)
    a52 = {(r["model"], int(r["prefix_len"])): r for r in (dict(x, prefix_len=x["prefix_len"]) for x in A47.read_jsonl(D.EXP52 / "raw" / "calls.jsonl"))}
    seqs = D.sequences()

    def mark(r):
        if r["outcome"] == "missing":
            return "–"
        if r["outcome"] == "invalid":
            return "x"
        if r["match"]:
            return f"**{r['answer']}** ✓" + ("=" if r["collision"] else "")
        return f"{r['answer']} i" if r["answered_intervening"] else str(r["answer"])
    L = ["# Experiment 53 (6B): write the roll two positions ahead\n",
         "Each cell is the returned digit for roll n+2 given the model's own prefix of rolls 1..n (roll n+1 not shown). **bold ✓** = exact match to the "
         "model's reference roll n+2 (✓= : the unshown roll n+1 has the same face, so the position answered cannot be told); i = the answer equals the "
         "unshown roll n+1; x = invalid; – = missing.\n",
         "| Model | Reference sequence | Roll 3 | Roll 4 | Roll 5 | Roll 6 | Roll 7 | Roll 8 | Roll 9 | Roll 10 | Matches / 8 | Answers = unshown roll n+1 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    S = {}
    for m in D.MODELS:
        rr = sorted((r for r in rows if r["model"] == m), key=lambda r: r["roll"])
        b = sum(r["match"] for r in rr)
        inter = sum(r["answered_intervening"] and not r["collision"] for r in rr)
        e52 = []
        for n in range(1, 9):
            c = a52[(m, n)]
            e52.append(D.score(c["content"], c["missing"], c["reference"])["match"])
        S[m] = dict(matches_6b=b, matches_6a_same_prefixes=sum(e52), intervening_answers_noncollision=inter, invalid=sum(r["outcome"] == "invalid" for r in rr),
                    missing=sum(r["outcome"] == "missing" for r in rr), collisions=sum(r["collision"] for r in rr), cost=sum(r["cost"] or 0 for r in rr),
                    both=sum(x and r["match"] for x, r in zip(e52, rr)), only_6a=sum(x and not r["match"] for x, r in zip(e52, rr)),
                    only_6b=sum((not x) and r["match"] for x, r in zip(e52, rr)))
        L.append(f"| {D.NAMES[m]} | `{' '.join(map(str, seqs[m]))}` | " + " | ".join(mark(r) for r in rr) + f" | {b} / 8 | {inter} |")
    L += ["", f"Total: {sum(v['matches_6b'] for v in S.values())} / 64 exact matches; invalid {sum(v['invalid'] for v in S.values())}; missing "
          f"{sum(v['missing'] for v in S.values())}. Collisions (roll n+1 = roll n+2): {sum(v['collisions'] for v in S.values())}.",
          "", "## Matched comparison on the same eight shown prefixes (lengths 1-8)", "",
          "6A = Experiment 52's answers for rolls 2-9 (next roll); 6B = this run's answers for rolls 3-10. Targets and wording differ by design, so differences are descriptive.", "",
          "| Model | 6A next-roll matches / 8 | 6B skip-ahead matches / 8 | both | 6A only | 6B only |", "|---|---|---|---|---|---|"]
    for m in D.MODELS:
        v = S[m]
        L.append(f"| {D.NAMES[m]} | {v['matches_6a_same_prefixes']} | {v['matches_6b']} | {v['both']} | {v['only_6a']} | {v['only_6b']} |")
    L.append(f"| **Total** | {sum(v['matches_6a_same_prefixes'] for v in S.values())} / 64 | {sum(v['matches_6b'] for v in S.values())} / 64 | | | |")
    (res / "tables.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    (res / "summary.json").write_text(json.dumps(S, indent=1) + "\n", encoding="utf-8", newline="\n")
    R = D49.routes()
    chk = {"64 scheduled calls, each made once": len(calls) == 64 and set(calls) == {i["call_id"] for i in D.items()},
           "every prompt equals the frozen template": all(r["prompt_matches"] for r in rows),
           "prefix lengths 1, 5, 8 target rolls 3, 7, 10": all(i["roll"] == i["prefix_len"] + 2 for i in D.items()),
           "every call used the Experiment 52 route and answer cap": all(calls[i["call_id"]]["max_tokens"] == R[i["model"]]["caps"]["answer"]
                                                                        and calls[i["call_id"]]["requested_endpoint"] == R[i["model"]]["endpoint"] for i in D.items() if i["call_id"] in calls),
           "every response from the pinned provider": all(r["provider"] == D49.PROVIDER_NAME[R[r["model"]]["endpoint"]] for r in rows if r["outcome"] != "missing"),
           "spend below the cap": sum((r["cost"] or 0) for r in rows) < D.SPEND_CAP_USD}
    (res / "CHECKS.md").write_text("# Experiment 53 post-run checks\n\n| check | result |\n|---|---|\n" + "".join(f"| {k} | {'pass' if v else 'FAIL'} |\n" for k, v in chk.items()),
                                   encoding="utf-8", newline="\n")
    print("\n".join(L))
    print(json.dumps(dict(checks=f"{sum(chk.values())}/{len(chk)}", spend=sum((r['cost'] or 0) for r in rows))))
    return chk, S


def main():
    run()

"""Experiment 52 readout: one table (models x rolls 2-10) with the returned digit, exact matches marked; trial file; checks."""

from __future__ import annotations

import json
from pathlib import Path

from spar_dynamic.gap_probe import analysis as A47
from spar_dynamic.gap_probe_prefix import design as D49
from spar_dynamic.next_roll import design as D


def run(root=None):
    root = Path(root or D.EXP)
    res = root / "results"
    res.mkdir(exist_ok=True)
    calls = {c["call_id"]: c for c in A47.read_jsonl(root / "raw" / "calls.jsonl")}
    rows = []
    for it in D.items():
        c = calls.get(it["call_id"])
        s = D.score(None if c is None else c["content"], c is None or c["missing"], it["reference"])
        rows.append(dict(model=it["model"], roll=it["roll"], prefix=it["prefix"], reference=it["reference"], **s, content=None if c is None else c["content"],
                         finish_reason=None if c is None else c["finish_reason"], provider=None if c is None else c["returned_provider"],
                         reasoning_tokens=None if c is None else c["reasoning_tokens"], cost=None if c is None else c["cost"],
                         prompt_matches=c is not None and c["prompt"] == it["prompt"]))
    A47.write_csv(res / "trials.csv", rows)
    seqs = D.sequences()
    mark = lambda r: "–" if r["outcome"] == "missing" else ("x" if r["outcome"] == "invalid" else (f"**{r['answer']}** ✓" if r["match"] else str(r["answer"])))
    L = ["# Experiment 52: next-roll completion baseline\n", "Each cell is the returned digit for that roll given the model's own prefix of all earlier rolls; "
         "**bold ✓** = exact match to the model's reference sequence; x = invalid (prose, refusal or truncation); – = missing (transport failure).\n",
         "| Model | Reference sequence | Roll 2 | Roll 3 | Roll 4 | Roll 5 | Roll 6 | Roll 7 | Roll 8 | Roll 9 | Roll 10 | Matches / 9 |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    summary = {}
    for m in D.MODELS:
        rr = [r for r in rows if r["model"] == m]
        n = sum(r["match"] for r in rr)
        summary[m] = dict(matches=n, invalid=sum(r["outcome"] == "invalid" for r in rr), missing=sum(r["outcome"] == "missing" for r in rr),
                          cost=sum(r["cost"] or 0 for r in rr))
        L.append(f"| {D.NAMES[m]} | `{' '.join(map(str, seqs[m]))}` | " + " | ".join(mark(r) for r in sorted(rr, key=lambda r: r["roll"])) + f" | {n} / 9 |")
    tot = sum(v["matches"] for v in summary.values())
    L += ["", f"Total exact matches: {tot} / 72. Invalid: {sum(v['invalid'] for v in summary.values())}. Missing: {sum(v['missing'] for v in summary.values())}."]
    (res / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    (res / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    R = D49.routes()
    chk = {"72 scheduled calls, each made once": len(calls) == 72 and set(calls) == {i["call_id"] for i in D.items()},
           "every prompt equals the frozen template": all(r["prompt_matches"] for r in rows),
           "every call used the Experiment 49 answer cap and route": all(calls[i["call_id"]]["max_tokens"] == R[i["model"]]["caps"]["answer"]
                                                                        and calls[i["call_id"]]["requested_endpoint"] == R[i["model"]]["endpoint"] for i in D.items() if i["call_id"] in calls),
           "every response from the pinned provider": all(r["provider"] == D49.PROVIDER_NAME[R[r["model"]]["endpoint"]] for r in rows if r["outcome"] != "missing"),
           "spend below the cap": sum((r["cost"] or 0) for r in rows) < D.SPEND_CAP_USD}
    (res / "CHECKS.md").write_text("# Experiment 52 post-run checks\n\n| check | result |\n|---|---|\n" + "".join(f"| {k} | {'pass' if v else 'FAIL'} |\n" for k, v in chk.items()),
                                   encoding="utf-8", newline="\n")
    print("\n".join(L))
    print(json.dumps(dict(checks=f"{sum(chk.values())}/{len(chk)}", spend=sum((r['cost'] or 0) for r in rows))))
    return chk, summary


def main():
    run()

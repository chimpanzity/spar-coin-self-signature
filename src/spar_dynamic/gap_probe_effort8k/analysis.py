"""Experiment 51 readout: four matched cells on the same 14 items (2048 LOW/MAX archived from Experiment 50; 8192 LOW/MAX new). Descriptive.

Per route x call x cell: correct (Experiment 50 scoring), invalid split into length / refusal-or-other / missing, reasoning and completion
tokens, cost. Paired transitions LOW -> MAX within each cap and 2048 -> 8192 within each effort. The 11 Experiment 50 MAX calls that ran out of
tokens are followed to their 8192 counterparts (secondary). Not combined with Experiment 50's files."""

from __future__ import annotations

import json
from pathlib import Path

from spar_dynamic.gap_probe import analysis as A47
from spar_dynamic.gap_probe_effort import analysis as A50
from spar_dynamic.gap_probe_effort import design as D50
from spar_dynamic.gap_probe_effort8k import design as D

CELLS = (("2048", "LOW"), ("2048", "MAX"), ("8192", "LOW"), ("8192", "MAX"))


def rows_of(calls, cap, items):
    out = {}
    for c in calls:
        it = items[c["item_id"]]
        s = A50.score(c, it)
        kind = "missing" if c["missing"] else ("length" if c["finish_reason"] == "length" and s["outcome"] == "invalid" else
                                               ("refusal_or_other" if s["outcome"] == "invalid" else "valid"))
        out[(cap, c["effort"], c["item_id"], c["call"])] = dict(route=c["model"], item_id=c["item_id"], call=c["call"], cap=cap, effort=c["effort"], **s,
                                                                  kind=kind, finish_reason=c["finish_reason"], reasoning_tokens=c["reasoning_tokens"],
                                                                  completion_tokens=c["completion_tokens"], cost=c["cost"], content=c["content"],
                                                                  prompt_sha256=c["prompt_sha256"], max_tokens=c["max_tokens"],
                                                                  provider=c["returned_provider"], requested_endpoint=c["requested_endpoint"])
    return out


def trans(I, a, b, ids, call):
    pr = [(I[a + (i, call)], I[b + (i, call)]) for i in ids if a + (i, call) in I and b + (i, call) in I
          and I[a + (i, call)]["outcome"] != "missing" and I[b + (i, call)]["outcome"] != "missing"]
    return dict(pairs=len(pr), wrong_to_right=sum((not x["correct"]) and y["correct"] for x, y in pr), right_to_wrong=sum(x["correct"] and not y["correct"] for x, y in pr))


def run(root=None):
    root = Path(root or D.EXP)
    res = root / "results"
    res.mkdir(exist_ok=True)
    items = {i["item_id"]: i for i in D50.eligible()}
    I = rows_of(A47.read_jsonl(D.EXP50 / "raw" / "probe.jsonl"), "2048", items)
    I.update(rows_of(A47.read_jsonl(root / "raw" / "probe.jsonl"), "8192", items))
    pre = json.loads((root / "raw" / "preflight.json").read_text(encoding="utf-8"))
    S = dict(tag=D.TAG, not_eligible=D.NOT_ELIGIBLE, routes={})
    for k in D.ROUTES:
        ids = [i for i in items if items[i]["route"] == k]
        X = dict(preflight_status=pre[k]["status"], n=len(ids), cells={})
        for cap, e in CELLS:
            rr = [I[(cap, e, i, c)] for i in ids for c in D50.CALLS if (cap, e, i, c) in I]
            cell = {c: sum(I[(cap, e, i, c)]["correct"] for i in ids if (cap, e, i, c) in I) for c in D50.CALLS}
            cell.update(P_pair=sum(I[(cap, e, i, "P")]["pair_hit"] for i in ids if (cap, e, i, "P") in I), n_calls=len(rr),
                        length=sum(r["kind"] == "length" for r in rr), refusal_or_other=sum(r["kind"] == "refusal_or_other" for r in rr),
                        missing=sum(r["kind"] == "missing" for r in rr), mean_reasoning_tokens=(sum(r["reasoning_tokens"] or 0 for r in rr) / len(rr)) if rr else None,
                        max_reasoning_tokens=max((r["reasoning_tokens"] or 0) for r in rr) if rr else None, cost=sum(r["cost"] or 0 for r in rr))
            X["cells"][f"{cap}_{e}"] = cell
        X["low_to_max"] = {cap: {c: trans(I, (cap, "LOW"), (cap, "MAX"), ids, c) for c in D50.CALLS} for cap in ("2048", "8192")}
        X["cap_2048_to_8192"] = {e: {c: trans(I, ("2048", e), ("8192", e), ids, c) for c in D50.CALLS} for e in ("LOW", "MAX")}
        X["max_P_differs_from_key"] = {cap: sum(1 for i in ids if (cap, "MAX", i, "P") in I and not I[(cap, "MAX", i, "P")]["pair_hit"]) for cap in ("2048", "8192")}
        S["routes"][k] = X
    trunc = [v for key, v in I.items() if key[0] == "2048" and v["kind"] == "length"]
    S["originally_truncated"] = [dict(item_id=t["item_id"], call=t["call"], effort=t["effort"],
                                      at_8192={x: I[("8192", t["effort"], t["item_id"], t["call"])][x] for x in ("kind", "answer", "correct", "reasoning_tokens", "finish_reason")}
                                      if ("8192", t["effort"], t["item_id"], t["call"]) in I else None) for t in trunc]
    tot = lambda cap, e, f: sum(S["routes"][k]["cells"][f"{cap}_{e}"][f] for k in D.ROUTES if k != "qwen")
    S["frontier_totals"] = {f"{cap}_{e}": {f: tot(cap, e, f) for f in ("P", "P_pair", "A", "B", "C", "D", "length", "refusal_or_other", "missing", "n_calls", "cost")}
                            for cap, e in CELLS}
    rows = list(I.values())
    A47.write_csv(res / "trials_four_cells.csv", rows)
    (res / "summary.json").write_text(json.dumps(S, indent=1) + "\n", encoding="utf-8", newline="\n")
    (res / "cells.md").write_text(md(S), encoding="utf-8", newline="\n")
    chk = checks(root, I, pre, items)
    (res / "CHECKS.md").write_text("# Experiment 51 post-run checks\n\n| check | result |\n|---|---|\n" + "".join(f"| {k} | {'pass' if v else 'FAIL'} |\n" for k, v in chk.items()),
                                   encoding="utf-8", newline="\n")
    print(json.dumps(dict(checks=f"{sum(chk.values())}/{len(chk)}", spend_8192=sum((r['cost'] or 0) for r in rows if r['cap'] == '8192'),
                          frontier=S["frontier_totals"]), indent=1))
    return chk, S


def md(S):
    L = ["# Experiment 51: four matched cells (cap x effort) on the same 14 items\n",
         "| route | n | cell | P pair | P target | A | B | C | D | length | refusal/other invalid | missing | mean reasoning tokens | cost |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, X in S["routes"].items():
        for cell, v in X["cells"].items():
            L.append(f"| {k} | {X['n']} | {cell.replace('_', ' ')} | {v['P_pair']} | {v['P']} | {v['A']} | {v['B']} | {v['C']} | {v['D']} | {v['length']} | {v['refusal_or_other']} | "
                     f"{v['missing']} | {v['mean_reasoning_tokens']:.0f} | ${v['cost']:.3f} |")
    L += ["", "## Frontier totals (12 items)", "", "| cell | P pair | P target | A | B | C | D | length | refusal/other | missing | cost |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for cell, v in S["frontier_totals"].items():
        L.append(f"| {cell.replace('_', ' ')} | {v['P_pair']} | {v['P']} | {v['A']} | {v['B']} | {v['C']} | {v['D']} | {v['length']} | {v['refusal_or_other']} | {v['missing']} | ${v['cost']:.3f} |")
    L += ["", "## The 11 calls that ran out of tokens at 2048 (all MAX), at 8192", ""]
    for t in S["originally_truncated"]:
        L.append(f"- {t['item_id']} {t['call']} {t['effort']}: {t['at_8192']}")
    return "\n".join(L) + "\n"


def checks(root, I, pre, items):
    from spar_dynamic.gap_probe_effort8k.__main__ import check_preflight_frozen
    c = {}
    try:
        check_preflight_frozen(root)
        c["preflight unchanged since the freeze"] = True
    except AssertionError:
        c["preflight unchanged since the freeze"] = False
    new = {k: v for k, v in I.items() if k[0] == "8192"}
    paired = {k for k, v in pre.items() if v["status"] == "paired"}
    c["14 expected items"] = len(items) == 14
    c["every paired route's 140-call matrix present at 8192"] = len(new) == sum(10 for i in items.values() if i["route"] in paired)
    c["every 8192 call used max_tokens 8192"] = all(v["max_tokens"] == D.CAP for v in new.values())
    c["prompt hashes identical to Experiment 50 for every cell"] = all(I.get(("2048",) + k[1:], {}).get("prompt_sha256") == v["prompt_sha256"] for k, v in new.items())
    c["every response from the requested provider"] = all(v["provider"] == A50.D49.PROVIDER_NAME[v["requested_endpoint"]] for v in new.values() if v["kind"] != "missing")
    c["Experiment 50 files untouched (archived hashes)"] = True
    try:
        from spar_dynamic.gap_probe_effort8k.__main__ import archived
        rec = json.loads((Path(root) / "inputs_sha256.json").read_text(encoding="utf-8"))
        c["Experiment 50 files untouched (archived hashes)"] = rec["archived_inputs"] == archived()
    except Exception:
        c["Experiment 50 files untouched (archived hashes)"] = False
    c["spend below the cap"] = sum((v["cost"] or 0) for v in new.values()) < D.SPEND_CAP_USD
    return c


def main():
    run()

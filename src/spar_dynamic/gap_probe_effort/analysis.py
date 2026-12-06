"""Experiment 50 readout: LOW -> MAX paired changes on Experiment 49's originally eligible items (descriptive).

Per route and effort: P exact pair and P target (second digit), A, B, C, D correct (Experiment 47 outcome scoring), invalid and length
counts, reasoning and completion tokens, cost. Paired per item and call: wrong->right and right->wrong. B - A and C - B at each effort.
MAX continuations that differ from the frozen key. Fresh LOW vs the archived Experiment 49 answers on identical prompts (not pooled).
Fixed-face baselines. Collisions: none among these items (checked)."""

from __future__ import annotations

import collections
import json
from pathlib import Path

from spar_dynamic.gap_probe import analysis as A47
from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe_effort import design as D
from spar_dynamic.gap_probe_prefix import design as D49


def score(c, item):
    if c["call"] == "P":
        pair = None if c["missing"] else D49.parse_pair(c["content"])
        hit = pair is not None and pair[1] == item["target"]
        return dict(correct=int(hit), pair_hit=int(pair == (item["intervening"], item["target"])), outcome="missing" if c["missing"] else
                    ("invalid" if pair is None else ("pair_hit" if pair == (item["intervening"], item["target"]) else ("second_hit" if hit else "valid_miss"))),
                    answer=None if pair is None else f"{pair[0]} {pair[1]}")
    it = dict(target=item["target"], intervening=item["intervening"])
    o = D47.outcome(it, None if c["missing"] else c["content"], None if c["missing"] else c["finish_reason"], missing=c["missing"])
    return dict(correct=int(o["outcome"] == "correct"), outcome=o["outcome"], answer=o["answer"])


def run(root=None):
    root = Path(root or D.EXP)
    res = root / "results"
    res.mkdir(exist_ok=True)
    routes = json.loads((root / "raw" / "effort_routes.json").read_text(encoding="utf-8"))
    items = {i["item_id"]: i for i in D.eligible()}
    calls = A47.read_jsonl(root / "raw" / "probe.jsonl")
    rows = []
    for c in calls:
        it = items[c["item_id"]]
        s = score(c, it)
        rows.append(dict(item_id=c["item_id"], route=c["model"], K=c["K"], call=c["call"], effort=c["effort"], **s, content=c["content"],
                         finish_reason=c["finish_reason"], length=int(c["finish_reason"] == "length"), reasoning_tokens=c["reasoning_tokens"],
                         completion_tokens=c["completion_tokens"], cost=c["cost"], prompt_sha256=c["prompt_sha256"],
                         prompt_matches=c["prompt"] == D.prompts(it)[c["call"]]))
    I = {(r["item_id"], r["call"], r["effort"]): r for r in rows}
    S = dict(tag=D.TAG, routes={})
    for k, R in routes.items():
        X = dict(preflight=R)
        if R["status"] != "paired":
            S["routes"][k] = X
            continue
        ids = [i for i in items if items[i]["route"] == k]
        per = {}
        for e in D.EFFORTS:
            rr = [I[(i, c, e)] for i in ids for c in D.CALLS if (i, c, e) in I]
            per[e] = {c: sum(I[(i, c, e)]["correct"] for i in ids if (i, c, e) in I) for c in D.CALLS}
            per[e]["P_pair"] = sum(I[(i, "P", e)]["pair_hit"] for i in ids if (i, "P", e) in I)
            per[e].update(invalid=sum(r["outcome"] == "invalid" for r in rr), length=sum(r["length"] for r in rr), missing=sum(r["outcome"] == "missing" for r in rr),
                          mean_reasoning_tokens=(sum(r["reasoning_tokens"] or 0 for r in rr) / len(rr)) if rr else None,
                          mean_completion_tokens=(sum(r["completion_tokens"] or 0 for r in rr) / len(rr)) if rr else None, cost=sum(r["cost"] or 0 for r in rr))
        change = {}
        for c in D.CALLS:
            pr = [(I[(i, c, "LOW")], I[(i, c, "MAX")]) for i in ids if (i, c, "LOW") in I and (i, c, "MAX") in I
                  and I[(i, c, "LOW")]["outcome"] != "missing" and I[(i, c, "MAX")]["outcome"] != "missing"]
            change[c] = dict(pairs=len(pr), wrong_to_right=sum((not a["correct"]) and b["correct"] for a, b in pr),
                             right_to_wrong=sum(a["correct"] and not b["correct"] for a, b in pr), answer_changed=sum(a["answer"] != b["answer"] for a, b in pr))
        X.update(n_items=len(ids), by_effort=per, low_to_max=change,
                 max_P_differs_from_key=sum(1 for i in ids if (i, "P", "MAX") in I and I[(i, "P", "MAX")]["pair_hit"] == 0),
                 fixed_face_best=max(collections.Counter(items[i]["target"] for i in ids).values()))
        S["routes"][k] = X
    # fresh LOW vs archived Experiment 49 answers on identical prompts
    arch = {}
    for k in D49.ROUTES_KEYS:
        for c in A47.read_jsonl(D.EXP49 / "raw" / k / "stage2.jsonl"):
            arch[(k, c["K"], c["arm"])] = c
    cmp = []
    for r in rows:
        if r["effort"] == "LOW":
            a = arch.get((r["route"], r["K"], r["call"]))
            if a is not None and D47.sha256(a["prompt"]) == r["prompt_sha256"]:
                cmp.append(dict(item_id=r["item_id"], call=r["call"], archived=(a["content"] or "").strip(), fresh=(r["content"] or "").strip(),
                                same=(a["content"] or "").strip() == (r["content"] or "").strip()))
    S["low_vs_archived_exp49"] = dict(compared=len(cmp), same=sum(x["same"] for x in cmp), by_route={k: f"{sum(x['same'] for x in cmp if x['item_id'].startswith(k + '|'))}/"
                                                                                                         f"{sum(1 for x in cmp if x['item_id'].startswith(k + '|'))}" for k in routes})
    if rows:
        A47.write_csv(res / "trials.csv", rows)
        A47.write_csv(res / "low_vs_archived.csv", cmp)
    (res / "summary.json").write_text(json.dumps(S, indent=1) + "\n", encoding="utf-8", newline="\n")
    (res / "paired.md").write_text(paired_md(S, I, items), encoding="utf-8", newline="\n")
    chk = checks(root, S, rows, routes, items)
    (res / "CHECKS.md").write_text("# Experiment 50 post-run checks\n\n| check | result |\n|---|---|\n" + "".join(f"| {k} | {'pass' if v else 'FAIL'} |\n" for k, v in chk.items()),
                                   encoding="utf-8", newline="\n")
    print(json.dumps(dict(checks=f"{sum(chk.values())}/{len(chk)}", spend=sum((r['cost'] or 0) for r in rows),
                          routes={k: v["preflight"]["status"] for k, v in S["routes"].items()}), indent=1))
    return chk, S


def paired_md(S, I, items):
    L = ["# Experiment 50: LOW → MAX on Experiment 49's eligible items\n", "| route | status | MAX request | cap | n | P pair | P target | A | B | C | D | invalid | length | mean reasoning tokens | cost |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, X in S["routes"].items():
        R = X["preflight"]
        if "by_effort" not in X:
            L.append(f"| {k} | {R['status']} | {R['max_request']} | – | – | – | – | – | – | – | – | – | – | – | – |")
            continue
        p = X["by_effort"]
        f = lambda c: f"{p['LOW'][c]} → {p['MAX'][c]}"
        L.append(f"| {k} | paired | {R['max_request']} | {R['cap']} | {X['n_items']} | {f('P_pair')} | {f('P')} | {f('A')} | {f('B')} | {f('C')} | {f('D')} | {f('invalid')} | {f('length')} | "
                 f"{p['LOW']['mean_reasoning_tokens']:.0f} → {p['MAX']['mean_reasoning_tokens']:.0f} | ${p['LOW']['cost']:.3f} → ${p['MAX']['cost']:.3f} |")
    L += ["", "Counts are correct of n per call (P target = second digit equals the target). Wrong→right / right→wrong per call are in summary.json (`low_to_max`).", "",
          "## Trial table (LOW | MAX answers)", "", "| item | key (intervening, target) | P | A | B | C | D |", "|---|---|---|---|---|---|---|"]
    for i, it in items.items():
        if (i, "P", "LOW") not in I:
            continue
        cell = lambda c: " | ".join(f"{I[(i, c, e)]['answer'] or 'x'}{'✓' if I[(i, c, e)]['correct'] else ''}" for e in D.EFFORTS)
        L.append(f"| {i} | {it['intervening']}, {it['target']} | " + " | ".join(cell(c).replace(" | ", " / ") for c in D.CALLS) + " |")
    L += ["", f"Fresh LOW vs archived Experiment 49 answers on identical prompts: {S['low_vs_archived_exp49']['same']}/{S['low_vs_archived_exp49']['compared']} identical "
          f"({S['low_vs_archived_exp49']['by_route']}). Note: LOW here uses the common cap, not Experiment 49's caps."]
    return "\n".join(L) + "\n"


def checks(root, S, rows, routes, items):
    from spar_dynamic.gap_probe_effort.__main__ import check_routes_frozen
    c = {}
    try:
        check_routes_frozen(root)
        c["effort routes unchanged since the freeze"] = True
    except AssertionError:
        c["effort routes unchanged since the freeze"] = False
    c["items and keys equal Experiment 49's frozen eligibility (14 items)"] = len(items) == 14
    c["every scored prompt equals the frozen renderer, identical across LOW and MAX"] = all(r["prompt_matches"] for r in rows) and all(
        len({r["prompt_sha256"] for r in rows if (r["item_id"], r["call"]) == key}) == 1 for key in {(r["item_id"], r["call"]) for r in rows})
    paired = {k for k, v in routes.items() if v["status"] == "paired"}
    c["unpaired or unverified routes never scored"] = {r["route"] for r in rows} <= paired
    c["every paired item has all 10 calls"] = all(sum(1 for r in rows if r["item_id"] == i) == 10 for i in items if items[i]["route"] in paired)
    c["no target/intervening collisions among the items"] = not any(i["target_equals_intervening"] for i in items.values())
    c["total spend below the cap"] = sum((r["cost"] or 0) for r in rows) < D.SPEND_CAP_USD
    return c


def main():
    run()

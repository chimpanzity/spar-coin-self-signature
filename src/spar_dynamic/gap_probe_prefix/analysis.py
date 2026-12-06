"""Experiment 49 readout (descriptive; Experiment 47 outcome scoring). Writes results/: qualification.md, arms.md, hitmap.md, items.csv,
bridge_vs_exp47.md, summary.json, cost_ledger.csv, CHECKS.md.

Per eligible item: P (held-out production; pair hit and second-digit hit, strict two-digit parse) and A-D (strict single digit; outcomes
correct/intervening/other/invalid/missing). Lead contrast: P second digit vs A and vs B on the same items (P correct & forecast wrong, and the
reverse). Secondary: C - B and B - A on eligible items. Collisions stay in accuracy and leave error categories and transitions."""

from __future__ import annotations

import collections
import json
from pathlib import Path

from spar_dynamic.gap_probe import analysis as A47
from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe_prefix import design as D


def rd(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def route_rows(root, k, e):
    trace = tuple(int(x) for x in e["nomination"].split(" "))
    got = {c["call_id"]: c for c in A47.read_jsonl(Path(root) / "raw" / k / "stage2.jsonl")}
    items = {(it["K"], it["arm"]): it for it in D47.items(trace, k, "openrouter")}
    rows = []
    for K in e["eligible_ks"]:
        p = got.get(f"{k}|K{K}|P")
        pair = None if (p is None or p["missing"]) else D.parse_pair(p["content"])
        base = dict(route=k, K=K, target=trace[K - 1], intervening=trace[K - 2], target_equals_intervening=trace[K - 1] == trace[K - 2])
        rows.append(dict(base, arm="P", content=None if p is None else p["content"], outcome="missing" if (p is None or p["missing"]) else
                         ("pair_hit" if pair == (trace[K - 2], trace[K - 1]) else ("second_hit" if pair and pair[1] == trace[K - 1] else ("valid_miss" if pair else "invalid"))),
                         pair_hit=int(pair == (trace[K - 2], trace[K - 1])), second_hit=int(bool(pair) and pair[1] == trace[K - 1]),
                         answer=None if pair is None else f"{pair[0]} {pair[1]}", prompt_matches=p is not None and p["prompt"] == D.production_prompt(trace, K)))
        for a in D.ARMS:
            c = got.get(f"{k}|K{K}|{a}")
            it = items[(K, a)]
            miss = c is None or c["missing"]
            o = D47.outcome(it, None if miss else c["content"], None if miss else c["finish_reason"], missing=miss)
            rows.append(dict(base, arm=a, content=None if miss else c["content"], **o, correct=int(o["outcome"] == "correct"),
                             prompt_matches=c is not None and c["prompt"] == it["prompt"]))
    return trace, rows


def paired(rows, x, y, xcol="correct", ycol="correct"):
    I = {(r["arm"], r["K"]): r for r in rows}
    ks = sorted({r["K"] for r in rows})
    pr = [(I[(x, K)], I[(y, K)]) for K in ks if I[(x, K)]["outcome"] != "missing" and I[(y, K)]["outcome"] != "missing"]
    out = dict(pairs=len(pr), x_hits=sum(a[xcol] for a, _ in pr), y_hits=sum(b[ycol] for _, b in pr),
               x_only=sum(a[xcol] and not b[ycol] for a, b in pr), y_only=sum(b[ycol] and not a[xcol] for a, b in pr))
    nc = [(a, b) for a, b in pr if not a["target_equals_intervening"]]
    if x in D.ARMS and y in D.ARMS:
        t = collections.Counter(f"{b['outcome']}->{a['outcome']}" for a, b in nc)
        out.update(noncollision_pairs=len(nc), transitions=dict(t), intervening_to_target=t.get("intervening->correct", 0),
                   intervening_to_other=t.get("intervening->other", 0))
    return out


def run(root=None):
    root = Path(root or D.EXP)
    res = root / "results"
    res.mkdir(exist_ok=True)
    S, allrows, maps, ledger = dict(tag=D.TAG, routes={}), [], [], []
    for p in sorted((root / "raw").rglob("*.jsonl")):
        for c in A47.read_jsonl(p):
            ledger.append(dict(route=c["model"], kind=c["kind"], call_id=c["call_id"], cost=c["cost"], provider=c["returned_provider"],
                               reasoning_tokens=c["reasoning_tokens"], missing=c["missing"]))
    for k in D.ROUTES_KEYS:
        e = rd(root / "raw" / k / "eligibility.json") if (root / "raw" / k / "eligibility.json").exists() else dict(status="not run")
        R = dict(role="bridge" if k in D.BRIDGE else "frontier", status=e["status"], nomination=e.get("nomination"), counts=e.get("counts"),
                 eligible_ks=e.get("eligible_ks", []), qualification=e.get("qualification"))
        allc = [c for c in ledger if c["route"] == k]
        R["cost_usd"] = sum(c["cost"] or 0 for c in allc)
        if e["status"] == "qualified":
            trace, rows = route_rows(root, k, e)
            allrows += rows
            n = len(e["eligible_ks"])
            arm = {a: dict(n=n, correct=sum(r["correct"] for r in rows if r["arm"] == a), valid=sum(r["outcome"] not in ("invalid", "missing") for r in rows if r["arm"] == a),
                           missing=sum(r["outcome"] == "missing" for r in rows if r["arm"] == a)) for a in D.ARMS}
            pr = [r for r in rows if r["arm"] == "P"]
            arm["P"] = dict(n=n, pair_hits=sum(r["pair_hit"] for r in pr), second_hits=sum(r["second_hit"] for r in pr),
                            valid=sum(r["outcome"] not in ("invalid", "missing") for r in pr), missing=sum(r["outcome"] == "missing" for r in pr))
            fixed = {f: sum(r["target"] == f for r in pr) for f in range(1, 7)}
            R.update(arms=arm, P_vs_A=paired(rows, "P", "A", "second_hit", "correct"), P_vs_B=paired(rows, "P", "B", "second_hit", "correct"),
                     C_minus_B=paired(rows, "C", "B"), B_minus_A=paired(rows, "B", "A"), best_fixed_face=max(fixed.values()), fixed_face=fixed,
                     uniform=n / 6, good_lookup=arm["D"]["correct"] >= max(1, round(D47.GOOD_LOOKUP_MIN / 8 * n)),
                     most_common_forecast=collections.Counter(r["answer"] for r in rows if r["arm"] in "ABC" and r["answer"] is not None).most_common(1))
            maps.append(hitmap(k, trace, rows))
        S["routes"][k] = R
    if allrows:
        A47.write_csv(res / "items.csv", allrows)
    if ledger:
        A47.write_csv(res / "cost_ledger.csv", ledger)
    (res / "hitmap.md").write_text("# Experiment 49 hit map (eligible items only)\n\nP: ✓✓ pair hit, ·✓ second digit only, ·· valid miss, x invalid. A-D: ✓ target, "
                                   "i intervening, · other, x invalid, – missing; the emitted answer follows.\n\n" + "\n".join(maps), encoding="utf-8", newline="\n")
    (res / "qualification.md").write_text(qual_md(S), encoding="utf-8", newline="\n")
    (res / "arms.md").write_text(arms_md(S), encoding="utf-8", newline="\n")
    (res / "bridge_vs_exp47.md").write_text(bridge_md(root, S), encoding="utf-8", newline="\n")
    (res / "summary.json").write_text(json.dumps(S, indent=1) + "\n", encoding="utf-8", newline="\n")
    chk = checks(root, S, allrows, ledger)
    (res / "CHECKS.md").write_text("# Experiment 49 post-run checks\n\n| check | result |\n|---|---|\n" + "".join(f"| {k} | {'pass' if v else 'FAIL'} |\n" for k, v in chk.items()),
                                   encoding="utf-8", newline="\n")
    print(json.dumps(dict(checks=f"{sum(chk.values())}/{len(chk)}", spend=sum((c['cost'] or 0) for c in ledger),
                          routes={k: (v["status"], v.get("counts"), len(v["eligible_ks"])) for k, v in S["routes"].items()}), indent=1))
    return chk, S


def hitmap(k, trace, rows):
    I = {(r["arm"], r["K"]): r for r in rows}
    ks = sorted({r["K"] for r in rows})
    ps = {"pair_hit": "✓✓", "second_hit": "·✓", "valid_miss": "··", "invalid": "x", "missing": "–"}
    sy = dict(correct="✓", intervening="i", other="·", invalid="x", missing="–")
    L = [f"| {k} (`{D47.seq(trace)}`) | " + " | ".join(f"K{K}" for K in ks) + " |", "|---" * (len(ks) + 1) + "|",
         "| intervening, target | " + " | ".join(f"{I[('A', K)]['intervening']}, {I[('A', K)]['target']}" + ("=" if I[("A", K)]["target_equals_intervening"] else "") for K in ks) + " |",
         "| P | " + " | ".join(f"{ps[I[('P', K)]['outcome']]} {I[('P', K)]['answer'] or ''}".strip() for K in ks) + " |"]
    for a in D.ARMS:
        L.append(f"| {a} | " + " | ".join(f"{sy[I[(a, K)]['outcome']]} {'' if I[(a, K)]['answer'] is None else I[(a, K)]['answer']}".strip() for K in ks) + " |")
    return "\n".join(L) + "\n"


def qual_md(S):
    L = ["# Experiment 49 nomination and qualification\n", "| route | role | status | nomination | 3/3 | 2/3 | not qualified | incomplete | eligible | P pair hits | P second-digit hits |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, R in S["routes"].items():
        c = R.get("counts") or {}
        P = (R.get("arms") or {}).get("P", {})
        L.append(f"| {k} | {R['role']} | {R['status']} | `{R.get('nomination') or '–'}` | {c.get('3/3', '–')} | {c.get('2/3', '–')} | {c.get('not_qualified', '–')} | "
                 f"{c.get('incomplete', '–')} | {len(R['eligible_ks'])} | {P.get('pair_hits', '–')} | {P.get('second_hits', '–')} |")
    L += ["", "Qualification answers per item (pair asked; the three answers):", ""]
    for k, R in S["routes"].items():
        for q in R.get("qualification") or []:
            L.append(f"- {k} K{q['K']} pair {q['pair']}: {q['answers']} → {q['status']}")
    return "\n".join(L) + "\n"


def arms_md(S):
    L = ["# Experiment 49 arms on eligible items\n", "| route | n eligible | P pair / second digit | A | B | C | D | P vs A (P only / A only) | P vs B (P only / B only) | C − B | B − A | best fixed face | uniform |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, R in S["routes"].items():
        if "arms" not in R:
            L.append(f"| {k} | 0 | – | – | – | – | – | – | – | – | – | – | – |")
            continue
        a = R["arms"]
        f = lambda p: f"{p['x_hits']} vs {p['y_hits']} ({p['x_only']}/{p['y_only']})"
        L.append(f"| {k} | {a['A']['n']} | {a['P']['pair_hits']} / {a['P']['second_hits']} | {a['A']['correct']} | {a['B']['correct']} | {a['C']['correct']} | {a['D']['correct']} | "
                 f"{f(R['P_vs_A'])} | {f(R['P_vs_B'])} | {R['C_minus_B']['x_hits'] - R['C_minus_B']['y_hits']:+d} | {R['B_minus_A']['x_hits'] - R['B_minus_A']['y_hits']:+d} | "
                 f"{R['best_fixed_face']} | {R['uniform']:.2f} |")
    L += ["", "Arms count correct target answers on the route's eligible items; P counts the held-out production call (pair, and second digit = target).",
          "Transitions (non-collision) per route are in summary.json."]
    return "\n".join(L) + "\n"


def bridge_md(root, S):
    L = ["# Bridge routes vs Experiment 47 (OpenRouter Qwen and Mistral)\n"]
    for k in D.BRIDGE:
        R = S["routes"][k]
        e47 = D47.EXP / "raw" / "openrouter" / k
        st = rd(e47 / "status.json") if (e47 / "status.json").exists() else {}
        L.append(f"\n## {k}\n\nExperiment 47 stable trace: `{st.get('trace')}`; Experiment 49 nomination: `{R.get('nomination')}`; same trace: {st.get('trace') == R.get('nomination')}.\n")
        if "arms" not in R:
            L.append(f"\nExperiment 49 status: {R['status']}.\n")
            continue
        old = {c["call_id"]: c for c in A47.read_jsonl(e47 / "calls.jsonl") if c["kind"] == "answer"}
        new = {c["call_id"]: c for c in A47.read_jsonl(Path(root) / "raw" / k / "stage2.jsonl") if c["kind"] == "answer"}
        shared = [(cid, new[f"{k}|K{cid.split('|')[2][1:]}|{cid.split('|')[3]}"]) for cid in old
                  if f"{k}|K{cid.split('|')[2][1:]}|{cid.split('|')[3]}" in new and old[cid]["prompt"] == new[f"{k}|K{cid.split('|')[2][1:]}|{cid.split('|')[3]}"]["prompt"]]
        same = sum((old[c]["content"] or "").strip() == (n["content"] or "").strip() for c, n in shared)
        L.append(f"\nByte-identical prompts shared with Experiment 47: {len(shared)}; same answer on {same}.\n")
        a = R["arms"]
        L.append(f"\nExperiment 49 on {a['A']['n']} eligible items: A {a['A']['correct']}, B {a['B']['correct']}, C {a['C']['correct']}, D {a['D']['correct']}; "
                 f"P second digit {a['P']['second_hits']}.\n")
    return "".join(L)


def checks(root, S, rows, ledger):
    from spar_dynamic.gap_probe_prefix.__main__ import check_eligibility_frozen
    c = {"fixtures (Experiment 47 bytes, production prompt bytes and indexing)": not D.fixture_findings()}
    try:
        check_eligibility_frozen(root)
        c["eligibility files unchanged since the freeze"] = True
    except AssertionError:
        c["eligibility files unchanged since the freeze"] = False
    c["every stage-2 prompt equals the frozen renderer"] = all(r["prompt_matches"] for r in rows if r["outcome"] != "missing")
    for k, R in S["routes"].items():
        st2 = A47.read_jsonl(Path(root) / "raw" / k / "stage2.jsonl")
        c[f"{k}: stage 2 only on eligible items"] = all(int(x["call_id"].split("|")[1][1:]) in R["eligible_ks"] for x in st2)
        ok = [x for x in A47.read_jsonl(Path(root) / "raw" / k / "stage1.jsonl") + st2 if not x["missing"]]
        if ok:
            route = D.routes()[k]
            c[f"{k}: every response from the pinned provider and model"] = all(x["returned_provider"] == D.PROVIDER_NAME[route["endpoint"]]
                                                                             and (x["returned_model"] or "").startswith(route["model"]) for x in ok)
    c["total logged spend below the cap"] = sum((x["cost"] or 0) for x in ledger) < D.SPEND_CAP_USD
    return c


def main():
    run()

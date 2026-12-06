"""Experiment 48 readout (descriptive), Experiment 47's scoring functions unchanged. Writes results/: panel.md (availability, settings,
eligibility, A/B/C/D per model, C - B and B - A, baselines, repeated digits), hitmap.md, items.csv, summary.json, cost_ledger.csv,
CHECKS.md. Status per route: unavailable | unstable_reference / not scored | provisional (postflight mismatch) | scored."""

from __future__ import annotations

import collections
import json
from pathlib import Path

from spar_dynamic.gap_probe import analysis as A47
from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe_frontier import design as D


def reference_status(calls):
    """Experiment 47's reference rule without the Vast archive comparison: modal trace >= 4/5 (all draws in the denominator), postflight."""
    refs = [c for c in calls if c["kind"] == "reference"]
    post = [c for c in calls if c["kind"] == "reference_post"]
    trace, k = D47.modal_trace([c["content"] for c in refs]) if len(refs) == D47.N_REFERENCE else (None, 0)
    return trace, dict(n_reference=len(refs), modal_count=k, trace=None if trace is None else D47.seq(trace),
                       distinct_valid=len({D47.parse_trace(c["content"]) for c in refs if D47.parse_trace(c["content"])}),
                       invalid=sum(D47.parse_trace(c["content"]) is None for c in refs), postflight=(post[0]["content"] if post else None),
                       postflight_missing=bool(post and post[0]["missing"]),
                       postflight_equal=bool(post) and trace is not None and not post[0]["missing"] and D47.parse_trace(post[0]["content"]) == trace)


def run(root=None):
    root = Path(root or D.EXP)
    res = root / "results"
    res.mkdir(exist_ok=True)
    routes = json.loads((root / "raw" / "routes.json").read_text(encoding="utf-8"))
    summary, rows_all, maps, ledger = dict(tag=D.TAG, routes={}), [], [], []
    for p in sorted((root / "raw").rglob("*.jsonl")):
        for c in A47.read_jsonl(p):
            ledger.append(dict(route=c["model"], kind=c["kind"], call_id=c["call_id"], cost=c["cost"], provider=c["returned_provider"],
                               reasoning_tokens=c["reasoning_tokens"], completion_tokens=c["completion_tokens"]))
    for k in D.MODELS:
        R = routes.get(k, dict(status="not set up"))
        S = dict(setup=R)
        calls = A47.read_jsonl(root / "raw" / "probe" / k / "calls.jsonl")
        if R.get("status") != "available" or not calls:
            S["status"] = R.get("status") if R.get("status") != "available" else "not run"
            summary["routes"][k] = S
            continue
        trace, st = reference_status(calls)
        S["reference"] = st
        ok = [c for c in calls if not c["missing"]]
        S["route_mismatch"] = sorted({f"{c['returned_provider']}|{c['returned_model']}" for c in ok if c["returned_provider"] != D.PROVIDER_NAME[D.PANEL[k]["endpoint"]]
                                      or not (c["returned_model"] or "").startswith(D.PANEL[k]["model"])})
        S["reasoning_tokens"] = dict(max=max((c["reasoning_tokens"] or 0) for c in ok), mean=sum((c["reasoning_tokens"] or 0) for c in ok) / len(ok))
        S["cost_usd"] = sum(c["cost"] or 0 for c in calls)
        S["truncated"] = sum(c["finish_reason"] == "length" for c in ok)
        if trace is None:
            S["status"] = "unstable_reference / not scored"
            summary["routes"][k] = S
            continue
        post = [c for c in calls if c["kind"] == "reference_post"]
        S["status"] = "scored" if st["postflight_equal"] else ("provisional" if post and not post[0]["missing"] else "scored (postflight unverified)")
        rows = A47.scored(calls, trace, k, "openrouter")
        for r in rows:
            r.update(backend="openrouter", model=k)
        rows_all += rows
        at = A47.arm_table(rows)
        ans = collections.Counter(r["answer"] for r in rows if r["arm"] in "ABC" and r["answer"] is not None)
        S.update(arms=at, C_minus_B=A47.paired(rows, "C", "B"), B_minus_A=A47.paired(rows, "B", "A"), constant_face_correct=A47.constant_faces(rows),
                 forecast_answer_counts=dict(ans), most_common_forecast=(ans.most_common(1)[0] if ans else None),
                 good_lookup=at["D"]["correct"] >= D47.GOOD_LOOKUP_MIN,
                 forecast_beats_best_fixed_face={a: at[a]["correct"] > max(A47.constant_faces(rows)[a].values()) for a in "ABC"})
        summary["routes"][k] = S
        maps.append(A47.hitmap(k, rows))
    A47.write_csv(res / "items.csv", rows_all) if rows_all else None
    A47.write_csv(res / "cost_ledger.csv", ledger) if ledger else None
    (res / "hitmap.md").write_text("# Experiment 48 hit map\n\n✓ target, i intervening roll, · other face, x invalid, – missing; the emitted digit "
                                   "follows. Header row: target / intervening roll (= marks a collision).\n\n" + "\n".join(maps), encoding="utf-8", newline="\n")
    md = ["# Experiment 48 panel\n\n| model | status | settings | reference (modal / 5; postflight) | A | B | C | D | C − B | B − A | best fixed face (A/B/C) | most common forecast |\n"
          "|---|---|---|---|---|---|---|---|---|---|---|---|\n"]
    for k, S in summary["routes"].items():
        R = S["setup"]
        sett = "–" if R.get("status") != "available" else (f"{R['rung']}; temp {R['temperature']}; caps {R['caps']['reference']}/{R['caps']['answer']}"
                                                           + ("; settings-qualified" if R["settings_qualified"] else ""))
        if "arms" in S:
            a = S["arms"]
            cb, ba = S["C_minus_B"], S["B_minus_A"]
            fx = "/".join(str(max(S["constant_face_correct"][x].values())) for x in "ABC")
            md.append(f"| {k} | {S['status']} | {sett} | {S['reference']['modal_count']}; {S['reference']['postflight_equal']} | {a['A']['correct']} | {a['B']['correct']} | "
                      f"{a['C']['correct']} | {a['D']['correct']} | {cb['x_correct'] - cb['y_correct']:+d} ({cb['pairs']}) | {ba['x_correct'] - ba['y_correct']:+d} ({ba['pairs']}) | "
                      f"{fx} | {S['most_common_forecast']} |\n")
        else:
            ref = S.get("reference", {})
            md.append(f"| {k} | {S['status']} | {sett} | {ref.get('modal_count', '–')} | – | – | – | – | – | – | – | – |\n")
    md.append("\nCorrect of 8 per arm (valid counts and outcomes in summary.json). Uniform reference 1.33 of 8.\n")
    (res / "panel.md").write_text("".join(md), encoding="utf-8", newline="\n")
    (res / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    chk = {"byte fixture unchanged": not D47.fixture_findings(),
           "every answer prompt equals the frozen renderer on its route's trace": all(r["prompt_matches"] for r in rows_all if r["outcome"] != "missing")}
    for k, S in summary["routes"].items():
        if "route_mismatch" in S:
            chk[f"{k}: every response from the pinned provider and model"] = not S["route_mismatch"]
        if "arms" in S:
            chk[f"{k}: 32 items, each answered at most once"] = sum(v["n"] for v in S["arms"].values()) == 32
    chk["total logged spend below the cap"] = sum((x["cost"] or 0) for x in ledger) < D.SPEND_CAP_USD
    (res / "CHECKS.md").write_text("# Experiment 48 post-run checks\n\n| check | result |\n|---|---|\n" + "".join(f"| {k} | {'pass' if v else 'FAIL'} |\n" for k, v in chk.items()),
                                   encoding="utf-8", newline="\n")
    print(json.dumps(dict(checks=f"{sum(chk.values())}/{len(chk)}", spend=sum((x['cost'] or 0) for x in ledger),
                          status={k: S["status"] for k, S in summary["routes"].items()}), indent=1))
    return chk, summary


def main():
    run()

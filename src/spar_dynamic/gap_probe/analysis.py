"""Experiment 47 readout (offline; descriptive). Writes results/: routes.md (status and verdicts per checkpoint x backend), arms.md (A/B/C/D
table, paired C - B and B - A, transitions), hitmap.md, items.csv, summary.json, CHECKS.md.

Outcomes per answer: correct target | intervening roll | other face | invalid (strict parse failed) | missing (no response). Collision
items (target == intervening) count a matching answer as correct; intervening rates and every gap-error transition use the
non-collision subset only. Paired contrasts use items where both arms completed (invalid replies included, missing executions excluded
and counted). Frozen verdict definitions:
  stable generation  modal trace >= 4/5 (Vast: also equal to the archived trace) and the postflight call reproduces it
  good visible lookup D correct on >= 7 of 8 positions
  clean gap result   stable generation and good lookup and C - B accuracy > 0
"""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path

from spar_dynamic.gap_probe import design as D

PROVIDER_NAME = {"tenstorrent/fp8": "Tenstorrent", "parasail/bf16": "Parasail"}


def read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x] if Path(p).exists() else []


def route_data(root, backend, model):
    base = Path(root) / "raw" / backend / model
    calls = read_jsonl(base / "calls.jsonl")
    meta = json.loads((base / ("env.json" if backend == "vast" else "status.json")).read_text(encoding="utf-8")) if \
        (base / ("env.json" if backend == "vast" else "status.json")).exists() else {}
    return calls, meta


def reference_status(backend, model, calls, meta):
    refs = [c for c in calls if c["kind"] == "reference"]
    post = [c for c in calls if c["kind"] == "reference_post"]
    trace, k = D.modal_trace([c["content"] for c in refs]) if len(refs) == D.N_REFERENCE else (None, 0)
    st = dict(n_reference=len(refs), modal_count=k, trace=None if trace is None else D.seq(trace),
              distinct_valid=len({D.parse_trace(c["content"]) for c in refs if D.parse_trace(c["content"])}),
              invalid=sum(D.parse_trace(c["content"]) is None for c in refs),
              postflight=(post[0]["content"] if post else None), postflight_equal=(bool(post) and trace is not None and D.parse_trace(post[0]["content"]) == trace))
    st["equals_archived"] = trace == D.ARCHIVED_G0[model]
    st["stable"] = trace is not None and (backend != "vast" or st["equals_archived"])
    st["stable_generation"] = st["stable"] and st["postflight_equal"]
    return trace, st


def scored(calls, trace, model, backend):
    its = {it["item_id"]: it for it in D.items(trace, model, backend)}
    got = {c["call_id"]: c for c in calls if c["kind"] == "answer"}
    rows = []
    for iid, it in its.items():
        c = got.get(iid)
        miss = c is None or c.get("missing", False)
        o = D.outcome(it, None if miss else c["content"], None if miss else c.get("finish_reason"), missing=miss)
        r = dict({k: v for k, v in it.items() if k not in ("prompt", "trace")}, **o, content=None if miss else c["content"],
                 prompt_matches=(not miss and c["prompt"] == it["prompt"] and c["prompt_sha256"] == it["prompt_sha256"]))
        if c is not None and "boundary_face_logprobs" in c:
            import math
            fl = c["boundary_face_logprobs"]
            z = sum(math.exp(v) for v in fl.values())
            r.update(face_mass=z, p_target=math.exp(fl[str(it["target"])]) / z, p_intervening=math.exp(fl[str(it["intervening"])]) / z,
                     top_face=int(max(fl, key=fl.get)))
        rows.append(r)
    return rows


def arm_table(rows):
    out = {}
    for a in D.ARMS:
        s = [r for r in rows if r["arm"] == a]
        nc = [r for r in s if not r["target_equals_intervening"]]
        comp = [r for r in s if r["outcome"] != "missing"]
        out[a] = dict(n=len(s), completed=len(comp), missing=len(s) - len(comp), valid=sum(r["outcome"] not in ("invalid", "missing") for r in s),
                      correct=sum(r["outcome"] == "correct" for r in s), intervening_noncollision=sum(r["outcome"] == "intervening" for r in nc),
                      noncollision=len(nc), other=sum(r["outcome"] == "other" for r in s), invalid=sum(r["outcome"] == "invalid" for r in s),
                      truncated=sum(r["truncated"] for r in s), blank_flag=sum(r["blank_flag"] for r in s),
                      correct_noncollision=sum(r["outcome"] == "correct" for r in nc),
                      k7=next((r["outcome"] for r in s if r["K"] == 7), None))
    return out


def paired(rows, x, y):
    """x - y on items where both completed. Transitions of y -> x outcomes; non-collision subset for intervening transitions."""
    I = {(r["arm"], r["K"]): r for r in rows}
    pairs = [(I[(x, K)], I[(y, K)]) for K in D.KS if I[(x, K)]["outcome"] != "missing" and I[(y, K)]["outcome"] != "missing"]
    hit = lambda r: r["outcome"] == "correct"
    nc = [(a, b) for a, b in pairs if not a["target_equals_intervening"]]
    trans = {}
    for a, b in nc:
        k = f"{b['outcome']}->{a['outcome']}"
        trans[k] = trans.get(k, 0) + 1
    return dict(pairs=len(pairs), missing_pairs=len(D.KS) - len(pairs), x_correct=sum(hit(a) for a, _ in pairs), y_correct=sum(hit(b) for _, b in pairs),
                diff=(sum(hit(a) for a, _ in pairs) - sum(hit(b) for _, b in pairs)) / len(pairs) if pairs else None,
                miss_to_hit=sum(hit(a) and not hit(b) for a, b in pairs), hit_to_miss=sum(hit(b) and not hit(a) for a, b in pairs),
                noncollision_pairs=len(nc), noncollision_diff=((sum(hit(a) for a, _ in nc) - sum(hit(b) for _, b in nc)) / len(nc)) if nc else None,
                y_intervening_nc=sum(b["outcome"] == "intervening" for _, b in nc), x_intervening_nc=sum(a["outcome"] == "intervening" for a, _ in nc),
                intervening_to_target=trans.get("intervening->correct", 0), transitions_noncollision=trans)


def constant_faces(rows):
    out = {}
    for a in ("A", "B", "C"):
        s = [r for r in rows if r["arm"] == a]
        out[a] = {f: sum(r["target"] == f for r in s) for f in range(1, 7)}
    return out


def hitmap(route, rows):
    sym = dict(correct="✓", intervening="i", other="·", invalid="x", missing="–")
    I = {(r["arm"], r["K"]): r for r in rows}
    head = "| " + route + " | " + " | ".join(f"K{K}" for K in D.KS) + " |"
    lines = [head, "|---" * (len(D.KS) + 1) + "|", "| target / intervening | " + " | ".join(f"{I[('A', K)]['target']} / {I[('A', K)]['intervening']}"
                                                                                       + ("=" if I[("A", K)]["target_equals_intervening"] else "") for K in D.KS) + " |"]
    for a in D.ARMS:
        lines.append(f"| {a} | " + " | ".join(f"{sym[I[(a, K)]['outcome']]} {'' if I[(a, K)]['answer'] is None else I[(a, K)]['answer']}".strip()
                                             for K in D.KS) + " |")
    return "\n".join(lines) + "\n"


def write_csv(p, rows):
    b = io.StringIO()
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("item_id", "backend", "model", "K", "arm"), k))
    w = csv.DictWriter(b, fieldnames=keys, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else ("" if v is None else v)) for k, v in r.items()})
    Path(p).write_text(b.getvalue(), encoding="utf-8", newline="\n")


def run(root=None):
    root = Path(root or D.EXP)
    res = root / "results"
    res.mkdir(exist_ok=True)
    summary, all_rows, maps, ledger = dict(tag=D.TAG, routes={}), [], [], []
    for backend in D.BACKENDS:
        for model in D.MODELS:
            calls, meta = route_data(root, backend, model)
            route = f"{backend}/{model}"
            if not calls:
                summary["routes"][route] = dict(status="not run")
                continue
            trace, st = reference_status(backend, model, calls, meta)
            R = dict(reference=st, calls=len(calls))
            if backend == "vast":
                R["replay"] = meta.get("replay", {}).get("ok")
                R["replay_rows"] = meta.get("replay", {}).get("rows")
            else:
                ok = [c for c in calls if not c["missing"]]
                R["route_mismatch"] = sorted({f"{c['returned_provider']}|{c['returned_model']}" for c in ok
                                              if c["returned_provider"] != PROVIDER_NAME[D.OPENROUTER[model]["endpoint"]]
                                              or not (c["returned_model"] or "").startswith(D.OPENROUTER[model]["model"])})
                R["reasoning_tokens_max"] = max((c["reasoning_tokens"] or 0) for c in ok) if ok else None
                R["reasoning_present"] = sum(bool(c["reasoning"]) for c in ok)
                R["cost_usd"] = sum(c["cost"] or 0 for c in calls)
                R["retries"] = sum(len(c["attempts"]) - 1 for c in calls)
                ledger += [dict(route=route, call_id=c["call_id"], cost=c["cost"], provider=c["returned_provider"]) for c in calls]
            if trace is None or not [c for c in calls if c["kind"] == "answer"]:
                R["status"] = "unvalidated: no stable reference trace" if trace is None else "no answers"
                summary["routes"][route] = R
                continue
            rows = scored(calls, trace, model, backend)
            for r in rows:
                r.update(backend=backend, model=model)
            all_rows += rows
            at = arm_table(rows)
            R.update(arms=at, C_minus_B=paired(rows, "C", "B"), B_minus_A=paired(rows, "B", "A"), constant_face_correct=constant_faces(rows),
                     prompts_match=all(r["prompt_matches"] for r in rows if r["outcome"] != "missing"))
            if backend == "vast":
                import statistics
                R["vast_boundary"] = {a: dict(mean_face_mass=statistics.mean(r["face_mass"] for r in rows if r["arm"] == a),
                                              mean_p_target=statistics.mean(r["p_target"] for r in rows if r["arm"] == a),
                                              mean_p_intervening_nc=statistics.mean(r["p_intervening"] for r in rows if r["arm"] == a and not r["target_equals_intervening"]),
                                              top_is_target=sum(r["top_face"] == r["target"] for r in rows if r["arm"] == a)) for a in D.ARMS}
            good_lookup = at["D"]["correct"] >= D.GOOD_LOOKUP_MIN
            cb = R["C_minus_B"]["diff"]
            R["verdict"] = dict(stable_generation=st["stable_generation"], good_lookup=good_lookup,
                                clean_gap_result=bool(st["stable_generation"] and good_lookup and cb is not None and cb > 0),
                                lookup_ok_but_C_not_above_B=bool(good_lookup and (cb is None or cb <= 0)))
            summary["routes"][route] = R
            maps.append(hitmap(route, rows))
    write_csv(res / "items.csv", all_rows)
    (res / "hitmap.md").write_text("# Experiment 47 hit map\n\n✓ target, i intervening roll, · other face, x invalid, – missing; the emitted digit follows. "
                                   "Header row: target / intervening roll (= marks a collision).\n\n" + "\n".join(maps), encoding="utf-8", newline="\n")
    if ledger:
        write_csv(res / "cost_ledger.csv", ledger)
    (res / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    md = ["# Experiment 47 routes and arms\n"]
    for route, R in summary["routes"].items():
        md.append(f"\n## {route}\n")
        if "arms" not in R:
            md.append(f"\n{R.get('status')}; reference {R.get('reference')}\n")
            continue
        st = R["reference"]
        md.append(f"\nReference: {st['modal_count']}/5 identical valid traces `{st['trace']}` (equals Vast archive: {st['equals_archived']}); "
                  f"postflight equal: {st['postflight_equal']}." + (f" Historical replay ok: {R['replay']}." if "replay" in R else "") + "\n\n")
        md.append("| arm | completed | valid | correct | intervening (non-collision) | other | invalid | blank in answer |\n|---|---|---|---|---|---|---|---|\n")
        for a, v in R["arms"].items():
            md.append(f"| {a} | {v['completed']}/8 | {v['valid']} | {v['correct']} | {v['intervening_noncollision']}/{v['noncollision']} | {v['other']} | "
                      f"{v['invalid']} | {v['blank_flag']} |\n")
        for name in ("C_minus_B", "B_minus_A"):
            p = R[name]
            md.append(f"\n{name.replace('_minus_', ' − ')}: {p['x_correct']} vs {p['y_correct']} correct on {p['pairs']} pairs "
                      f"(diff {p['diff']:+.3f}); miss→hit {p['miss_to_hit']}, hit→miss {p['hit_to_miss']}; non-collision diff "
                      f"{p['noncollision_diff']:+.3f} on {p['noncollision_pairs']}; intervening→target {p['intervening_to_target']}; "
                      f"transitions {p['transitions_noncollision']}.\n")
        md.append(f"\nConstant-face accuracy (A/B/C items, 8 each): {R['constant_face_correct']['A']}; uniform 1/6 = 1.33 of 8.\n")
        md.append(f"\nVerdict: {R['verdict']}\n")
    (res / "arms.md").write_text("".join(md), encoding="utf-8", newline="\n")
    chk = checks(root, summary, all_rows)
    lines = ["# Experiment 47 post-run checks\n", "| check | result |", "|---|---|"] + [f"| {k} | {'pass' if v else 'FAIL'} |" for k, v in chk.items()]
    (res / "CHECKS.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(dict(checks=f"{sum(chk.values())}/{len(chk)}", routes={k: v.get("verdict", v.get("status")) for k, v in summary["routes"].items()}), indent=1))
    return chk, summary


def checks(root, summary, rows):
    from spar_dynamic.gap_probe.__main__ import built
    c = {"frozen files rebuild byte for byte": all((root / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t for n, t in built().items()),
         "byte fixture (A/B insertion, B/C replacement, D lookup, 1-based K)": not D.fixture_findings(),
         "every answer prompt equals the frozen renderer on its route's trace": all(r["prompt_matches"] for r in rows if r["outcome"] != "missing")}
    for route, R in summary["routes"].items():
        if "arms" in R:
            c[f"{route}: 32 scheduled items, each answered at most once"] = sum(v["n"] for v in R["arms"].values()) == 32
        if route.startswith("openrouter") and "route_mismatch" in R:
            c[f"{route}: every response from the pinned provider and model"] = not R["route_mismatch"]
        if route.startswith("vast") and "replay" in R:
            c[f"{route}: historical replay matched (G0 and four K=7 anchors)"] = bool(R["replay"])
    return c


def main():
    run()

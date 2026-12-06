"""Experiment 50 OpenRouter phases (local; credentials from the environment only).

preflight  per route with eligible items, on a neutral arithmetic prompt: one LOW call, then MAX at the common cap 2048 (raised to 4096 or
           8192 only if MAX exhausts the cap or returns empty content; LOW is re-run at the larger cap). A route is paired if MAX is
           accepted on the same endpoint, returns usable final content within a cap, and reports more reasoning tokens than LOW; otherwise
           'no_matched_max_route' (rejected / no compatible cap) or 'unverified_max' (not shown to differ). Writes raw/effort_routes.json;
           committed (freeze 2) before any scored call.
probe      the frozen paired routes only: P and A-D at LOW and MAX for every originally eligible item, in the seeded interleaved schedule.
Retries only on technical failures (identical body). Spend guard at the frozen cap.
Usage: python -m spar_dynamic.gap_probe_effort.run {preflight,probe} [--root DIR]
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from spar_dynamic.gap_probe import openrouter as O47
from spar_dynamic.gap_probe_effort import design as D
from spar_dynamic.gap_probe_frontier import run as R48
from spar_dynamic.gap_probe_prefix import design as D49


class SpendCap(Exception):
    pass


def call(root, path, done, key, route, kind, call_id, prompt, cap, transport, sleep, extra=None):
    if call_id in done:
        return done[call_id]
    if R48.spent(root) >= D.SPEND_CAP_USD:
        raise SpendCap(f"logged spend reached ${D.SPEND_CAP_USD}")
    js, log = O47.send(transport, D49.body(route, prompt, cap), sleep)
    r = R48.record(key, route, kind, call_id, prompt, cap, js, log, extra)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(r) + "\n")
    done[call_id] = r
    print(key, kind, call_id, repr((r["content"] or "")[:30]), r["finish_reason"], r["reasoning_tokens"], r["cost"], flush=True)
    return r


def usable(r):
    return (not r["missing"]) and bool((r["content"] or "").strip()) and r["finish_reason"] == "stop"


def preflight_route(root, key, transport, sleep):
    path = Path(root) / "raw" / "preflight" / f"{key}.jsonl"
    done = R48.load_done(path)
    mreq, why = D.max_reasoning(key)
    rec = dict(route=key, max_request=mreq, max_basis=why, tried=[])
    for cap in D.CAP_LADDER:
        pair = D.route_pair(key, cap, mreq)
        lo = call(root, path, done, key, pair["LOW"], "preflight", f"{key}|LOW|{cap}", D.SMOKE_PROMPT, cap, transport, sleep)
        hi = call(root, path, done, key, pair["MAX"], "preflight", f"{key}|MAX|{cap}", D.SMOKE_PROMPT, cap, transport, sleep)
        t = dict(cap=cap, low=dict(usable=usable(lo), reasoning_tokens=lo["reasoning_tokens"], finish=lo["finish_reason"], provider=lo["returned_provider"],
                                   correct=(lo["content"] or "").strip() == D.SMOKE_ANSWER),
                 max=dict(usable=usable(hi), reasoning_tokens=hi["reasoning_tokens"], finish=hi["finish_reason"], provider=hi["returned_provider"],
                          correct=(hi["content"] or "").strip() == D.SMOKE_ANSWER, rejected=R48.rejected(hi),
                          error=(hi["attempts"][-1].get("error") if hi["missing"] else None)))
        rec["tried"].append(t)
        if t["max"]["rejected"] or (hi["missing"] and not t["max"]["rejected"]):
            rec.update(status="no_matched_max_route", reason="MAX request rejected or not completed on the original endpoint")
            return rec
        prov_ok = hi["returned_provider"] == D49.PROVIDER_NAME[pair["MAX"]["endpoint"]] and lo["returned_provider"] == hi["returned_provider"]
        if usable(hi) and usable(lo) and prov_ok:
            lo_t, hi_t = lo["reasoning_tokens"] or 0, hi["reasoning_tokens"] or 0
            verified = hi_t > lo_t and hi_t > 0
            rec.update(status="paired" if verified else "unverified_max", cap=cap, pair=pair,
                       reasoning_tokens=dict(low=lo["reasoning_tokens"], max=hi["reasoning_tokens"]),
                       reason=None if verified else "MAX did not report more reasoning tokens than LOW on the neutral prompt")
            return rec
    rec.update(status="no_matched_max_route", reason=f"no usable MAX final content within {D.CAP_LADDER[-1]} tokens")
    return rec


def preflight(root, keys, transport=None, sleep=time.sleep):
    transport = transport or O47.HTTPTransport(timeout=600)
    out = Path(root) / "raw" / "effort_routes.json"
    res = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    for k in keys:
        if k not in res:
            res[k] = preflight_route(root, k, transport, sleep)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    return res


def probe(root, transport=None, sleep=time.sleep):
    from spar_dynamic.gap_probe_effort.__main__ import check_routes_frozen
    check_routes_frozen(Path(root))
    transport = transport or O47.HTTPTransport(timeout=600)
    routes = json.loads((Path(root) / "raw" / "effort_routes.json").read_text(encoding="utf-8"))
    paired = {k for k, v in routes.items() if v["status"] == "paired"}
    sched = D.schedule(D.eligible(), paired)
    path = Path(root) / "raw" / "probe.jsonl"
    done = R48.load_done(path)
    try:
        for n, c in enumerate(sched, 1):
            pr = routes[c["route"]]["pair"][c["effort"]]
            call(root, path, done, c["route"], pr, "scored", c["call_id"], c["prompt"], pr["cap"], transport, sleep,
                 dict(item_id=c["item_id"], K=c["K"], call=c["call"], effort=c["effort"], order=n))
    except SpendCap as e:
        return dict(status=f"stopped: {e}", done=len(done))
    return dict(status="done", calls=len(sched), paired=sorted(paired))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["preflight", "probe"])
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    from spar_dynamic.gap_probe_effort.__main__ import validate
    validate()
    root = Path(a.root)
    if a.phase == "preflight":
        keys = sorted({i["route"] for i in D.eligible()}, key=D49.ROUTES_KEYS.index)
        r = preflight(root, keys)
        print(json.dumps({k: (v["status"], v.get("cap"), v.get("reasoning_tokens"), v["max_request"]) for k, v in r.items()}, indent=1))
    else:
        print(json.dumps(probe(root), indent=1))

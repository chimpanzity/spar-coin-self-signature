"""Experiment 48 OpenRouter phases (local; OPENROUTER_API_KEY from the environment, never written anywhere).

setup  technical smoke calls (unrelated task) down the frozen ladder; writes raw/routes.json with each route's frozen settings or the
       reason it is unavailable. Committed (freeze 2) before any G0 call.
probe  per available route: 5 G0 reference calls, the modal trace (>= 4/5), then the 32 items in the frozen shuffled order, then one
       postflight G0 call; unstable routes are marked 'unstable_reference / not scored' and get no answer calls.
Transport, retries (technical failures only, identical body, up to 5 attempts) and append-only resume are Experiment 47's.
A spend guard refuses to send a new call once the logged usage.cost across raw/ reaches the hard cap.
Usage: python -m spar_dynamic.gap_probe_frontier.run {setup,probe} [--models m1,m2] [--root DIR]
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe import openrouter as O47
from spar_dynamic.gap_probe_frontier import design as D


class SpendCap(Exception):
    pass


def spent(root):
    tot = 0.0
    for p in Path(root, "raw").rglob("*.jsonl"):
        for line in p.read_text(encoding="utf-8").splitlines():
            if line:
                tot += json.loads(line).get("cost") or 0.0
    return tot


def record(route_key, route, kind, call_id, prompt, cap, js, log, extra=None):
    ch = (js or {}).get("choices") or [{}]
    msg = ch[0].get("message") or {}
    u = (js or {}).get("usage") or {}
    return dict(kind=kind, backend="openrouter", model=route_key, call_id=call_id, timestamp=O47.now(), **(extra or {}), prompt=prompt,
                prompt_sha256=D47.sha256(prompt), max_tokens=cap, requested_model=route["model"], requested_endpoint=route["endpoint"],
                requested_reasoning=route["reasoning"], requested_temperature=route.get("temperature"), returned_model=(js or {}).get("model"),
                returned_provider=(js or {}).get("provider"), response_id=(js or {}).get("id"), content=msg.get("content"),
                reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")),     # reasoning text itself is not stored
                finish_reason=ch[0].get("finish_reason"), native_finish_reason=ch[0].get("native_finish_reason"),
                prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                reasoning_tokens=((u.get("completion_tokens_details") or {}).get("reasoning_tokens")), cost=u.get("cost"),
                missing=js is None, attempts=log)


def call(root, path, done, route_key, route, kind, call_id, prompt, cap, transport, sleep, extra=None):
    if call_id in done:
        return done[call_id]
    if spent(root) >= D.SPEND_CAP_USD:
        raise SpendCap(f"logged spend reached the ${D.SPEND_CAP_USD} cap")
    js, log = O47.send(transport, D.body(route, prompt, cap), sleep)
    r = record(route_key, route, kind, call_id, prompt, cap, js, log, extra)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(r) + "\n")
    done[call_id] = r
    print(route_key, kind, call_id, repr((r["content"] or "")[:40]), r["returned_provider"], r["reasoning_tokens"], r["cost"], flush=True)
    return r


def load_done(path):
    done = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line:
                r = json.loads(line)
                done[r["call_id"]] = r
    return done


def rejected(r):
    """Rejected before generation: no response, and every attempt ended in a non-retryable 4xx."""
    def code(a):
        e = a.get("error")
        c = e.get("code") if isinstance(e, dict) else None
        return c if isinstance(c, int) else a.get("status")
    return bool(r["missing"] and r["attempts"] and all(isinstance(code(a), int) and 400 <= code(a) < 500 and code(a) not in O47.RETRY_CODES
                                                       for a in r["attempts"]))


def setup_route(root, key, transport, sleep):
    p = D.PANEL[key]
    path = Path(root) / "raw" / "smoke" / f"{key}.jsonl"
    done = load_done(path)
    completed, tried = 0, []
    for rung in D.LADDER:
        if completed >= D.MAX_COMPLETED_SMOKE:
            break
        if rung["rung"] == "minimal_2048" and not (tried and tried[-1]["rung"] == "minimal_512" and tried[-1]["outcome"] == "exhausted"):
            continue
        route = dict(model=p["model"], endpoint=p["endpoint"], reasoning=rung["reasoning"], temperature=0 if p["temperature_supported"] else None)
        r = call(root, path, done, key, route, "smoke", f"{key}|smoke|{rung['rung']}", D.SMOKE_PROMPT, rung["smoke_cap"], transport, sleep)
        if rejected(r):
            tried.append(dict(rung=rung["rung"], outcome="rejected", detail=r["attempts"][-1].get("error")))
            continue
        if r["missing"]:
            tried.append(dict(rung=rung["rung"], outcome="missing", detail=r["attempts"][-1].get("error")))
            continue
        completed += 1
        content_ok = bool((r["content"] or "").strip()) and r["finish_reason"] == "stop"
        reasoned = (r["reasoning_tokens"] or 0) > 0 or r["reasoning_present"]
        prov_ok = r["returned_provider"] == D.PROVIDER_NAME[p["endpoint"]]
        if rung["rung"] == "off" and content_ok and not reasoned and prov_ok:
            tried.append(dict(rung="off", outcome="ok"))
            return dict(status="available", route=route, rung="off", caps=rung["caps"], reasoning_off_verified=True, temperature=route["temperature"],
                        settings_qualified=route["temperature"] is None, smoke=tried, returned_provider=r["returned_provider"], returned_model=r["returned_model"])
        if rung["rung"] != "off" and content_ok and prov_ok:
            tried.append(dict(rung=rung["rung"], outcome="ok", reasoning_tokens=r["reasoning_tokens"]))
            return dict(status="available", route=route, rung=rung["rung"], caps=rung["caps"], reasoning_off_verified=False, temperature=route["temperature"],
                        settings_qualified=True, smoke=tried, returned_provider=r["returned_provider"], returned_model=r["returned_model"])
        tried.append(dict(rung=rung["rung"], outcome="exhausted" if r["finish_reason"] == "length" else
                          ("reasoned_under_off" if reasoned else ("provider_mismatch" if not prov_ok else "no_final_content")),
                          reasoning_tokens=r["reasoning_tokens"], finish_reason=r["finish_reason"], returned_provider=r["returned_provider"]))
    return dict(status="unavailable", reason="no ladder rung produced final content on the pinned endpoint within the smoke allowance", smoke=tried)


def setup(root, models, transport=None, sleep=time.sleep):
    transport = transport or O47.HTTPTransport(timeout=180)
    out = Path(root) / "raw" / "routes.json"
    routes = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    for k in models:
        if k not in routes:
            routes[k] = setup_route(root, k, transport, sleep)
            out.write_text(json.dumps(routes, indent=1) + "\n", encoding="utf-8", newline="\n")
    return routes


def probe_route(root, key, R, transport, sleep):
    path = Path(root) / "raw" / "probe" / key / "calls.jsonl"
    done = load_done(path)
    route, caps = R["route"], R["caps"]
    refs = [call(root, path, done, key, route, "reference", f"{key}|ref{i}", G0(), caps["reference"], transport, sleep, dict(draw=i))
            for i in range(D47.N_REFERENCE)]
    trace, k = D47.modal_trace([r["content"] for r in refs])
    st = dict(reference_contents=[r["content"] for r in refs], modal_count=k, trace=None if trace is None else D47.seq(trace))
    if trace is None:
        st["status"] = "unstable_reference / not scored"
        return st
    seed, sched = D.schedule(D.items(trace, key), key)
    st["schedule_seed"] = seed
    for n, it in enumerate(sched, 1):
        call(root, path, done, key, route, "answer", it["item_id"], it["prompt"], caps["answer"], transport, sleep,
             dict(order=n, **{x: v for x, v in it.items() if x not in ("prompt", "model", "backend", "prompt_sha256")}))
    post = call(root, path, done, key, route, "reference_post", f"{key}|post", G0(), caps["reference"], transport, sleep)
    st["postflight"] = dict(content=post["content"], missing=post["missing"], equals_reference=(not post["missing"]) and D47.parse_trace(post["content"]) == trace)
    st["status"] = "scored" if st["postflight"]["equals_reference"] else ("provisional" if not post["missing"] else "scored (postflight unverified)")
    return st


def G0():
    return D.G0


def probe(root, models, transport=None, sleep=time.sleep):
    transport = transport or O47.HTTPTransport(timeout=300)
    routes = json.loads((Path(root) / "raw" / "routes.json").read_text(encoding="utf-8"))
    statuses = {}
    for k in models:
        if routes[k]["status"] != "available":
            statuses[k] = dict(status="unavailable", reason=routes[k].get("reason"))
            continue
        try:
            statuses[k] = probe_route(root, k, routes[k], transport, sleep)
        except SpendCap as e:
            statuses[k] = dict(status="stopped at spend cap", reason=str(e))
            break
        p = Path(root) / "raw" / "probe" / k / "status.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(statuses[k], indent=1) + "\n", encoding="utf-8", newline="\n")
    return statuses


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["setup", "probe"])
    ap.add_argument("--models", default=",".join(D.MODELS))
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    from spar_dynamic.gap_probe_frontier.__main__ import validate
    validate(a.phase)
    ms = a.models.split(",")
    res = (setup if a.phase == "setup" else probe)(Path(a.root), ms)
    print(json.dumps({k: (v.get("status"), v.get("rung") or v.get("trace")) for k, v in res.items()}, indent=1))

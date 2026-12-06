"""Experiment 51 OpenRouter phases (local; credentials from the environment only).

preflight  per route, the neutral arithmetic prompt once at LOW and once at MAX with max_tokens 8192, to confirm the endpoint accepts the cap and
           still returns final content at both efforts; otherwise the route is 'unpaired' (reported, not rerouted). raw/preflight.json, committed
           (freeze 2) before any scored call.
probe      the 140 scored calls in Experiment 50's schedule order with max_tokens 8192; unpaired routes skipped. No selective retries or cap
           increases; retries only on technical failures with the identical body. Spend guard at the frozen cap.
Usage: python -m spar_dynamic.gap_probe_effort8k.run {preflight,probe} [--root DIR]
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from spar_dynamic.gap_probe import openrouter as O47
from spar_dynamic.gap_probe_effort import run as R50
from spar_dynamic.gap_probe_effort8k import design as D
from spar_dynamic.gap_probe_frontier import run as R48
from spar_dynamic.gap_probe_prefix import design as D49


class SpendCap(Exception):
    pass


def call(root, path, done, key, route, kind, call_id, prompt, transport, sleep, extra=None):
    if call_id in done:
        return done[call_id]
    if R48.spent(root) >= D.SPEND_CAP_USD:
        raise SpendCap(f"logged spend reached ${D.SPEND_CAP_USD}")
    assert route["cap"] == D.CAP
    js, log = O47.send(transport, D49.body(route, prompt, D.CAP), sleep)
    r = R48.record(key, route, kind, call_id, prompt, D.CAP, js, log, extra)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(r) + "\n")
    done[call_id] = r
    print(key, kind, call_id, repr((r["content"] or "")[:30]), r["finish_reason"], r["reasoning_tokens"], r["cost"], flush=True)
    return r


def preflight(root, transport=None, sleep=time.sleep):
    transport = transport or O47.HTTPTransport(timeout=900)
    path = Path(root) / "raw" / "preflight.jsonl"
    done = R48.load_done(path)
    P = D.pairs()
    out = {}
    for k in D.ROUTES:
        rs = {e: call(root, path, done, k, P[k][e], "preflight", f"{k}|{e}|{D.CAP}", D.SMOKE_PROMPT, transport, sleep) for e in ("LOW", "MAX")}
        ok = all(R50.usable(r) and r["returned_provider"] == D49.PROVIDER_NAME[P[k][e]["endpoint"]] for e, r in rs.items())
        out[k] = dict(status="paired" if ok else "unpaired", pair=P[k], reasoning_tokens={e: r["reasoning_tokens"] for e, r in rs.items()},
                      correct={e: (r["content"] or "").strip() == D.SMOKE_ANSWER for e, r in rs.items()},
                      finish={e: r["finish_reason"] for e, r in rs.items()}, reason=None if ok else "endpoint did not accept the 8192 cap with usable final content at both efforts")
    (Path(root) / "raw" / "preflight.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


def probe(root, transport=None, sleep=time.sleep):
    from spar_dynamic.gap_probe_effort8k.__main__ import check_preflight_frozen
    check_preflight_frozen(Path(root))
    transport = transport or O47.HTTPTransport(timeout=900)
    pre = json.loads((Path(root) / "raw" / "preflight.json").read_text(encoding="utf-8"))
    path = Path(root) / "raw" / "probe.jsonl"
    done = R48.load_done(path)
    n_run = 0
    try:
        for n, c in enumerate(D.schedule(), 1):
            if pre[c["route"]]["status"] != "paired":
                continue
            pr = pre[c["route"]]["pair"][c["effort"]]
            call(root, path, done, c["route"], pr, "scored", c["call_id"], c["prompt"], transport, sleep,
                 dict(item_id=c["item_id"], K=c["K"], call=c["call"], effort=c["effort"], order=n))
            n_run += 1
    except SpendCap as e:
        return dict(status=f"stopped: {e}", done=n_run)
    return dict(status="done", calls=n_run)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["preflight", "probe"])
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    from spar_dynamic.gap_probe_effort8k.__main__ import validate
    validate()
    res = (preflight if a.phase == "preflight" else probe)(Path(a.root))
    print(json.dumps(res if a.phase == "probe" else {k: (v["status"], v["reasoning_tokens"], v["finish"]) for k, v in res.items()}, indent=1))

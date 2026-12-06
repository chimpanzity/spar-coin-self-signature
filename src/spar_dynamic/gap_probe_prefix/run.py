"""Experiment 49 OpenRouter phases (local; OPENROUTER_API_KEY from the environment, never written anywhere).

smoke   one neutral technical call per route (unrelated prompt) to confirm access with the frozen settings; not scored
stage1  per route: one fresh G0 nomination (first completed response; invalid -> invalid_nomination / not scored); K = 3..10 items frozen
        from it; 3 independent prompted-continuation calls per item; qualification (>= 2/3 exact pairs in order) written to
        raw/<route>/eligibility.json. Commit this (freeze 2) before stage 2.
stage2  refuses unless every route's eligibility file hash equals inputs_sha256.json; per eligible item one held-out production call (P)
        and A-D, in the seeded shuffle. Never re-reads or changes eligibility.
Transport, retries (technical failures only, identical body), append-only resume: Experiments 47/48. Spend guard at the frozen cap.
Usage: python -m spar_dynamic.gap_probe_prefix.run {smoke,stage1,stage2} [--routes a,b] [--root DIR]
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe import openrouter as O47
from spar_dynamic.gap_probe_frontier import run as R48
from spar_dynamic.gap_probe_prefix import design as D


class SpendCap(Exception):
    pass


def call(root, path, done, key, route, kind, call_id, prompt, cap, transport, sleep, extra=None):
    if call_id in done:
        return done[call_id]
    if R48.spent(root) >= D.SPEND_CAP_USD:
        raise SpendCap(f"logged spend reached ${D.SPEND_CAP_USD}")
    js, log = O47.send(transport, D.body(route, prompt, cap), sleep)
    r = R48.record(key, route, kind, call_id, prompt, cap, js, log, extra)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(r) + "\n")
    done[call_id] = r
    print(key, kind, call_id, repr((r["content"] or "")[:30]), r["returned_provider"], r["cost"], flush=True)
    return r


def smoke(root, keys, transport, sleep):
    out = {}
    R = D.routes()
    for k in keys:
        path = Path(root) / "raw" / k / "smoke.jsonl"
        r = call(root, path, R48.load_done(path), k, R[k], "smoke", f"{k}|smoke", D.SMOKE_PROMPT, R[k]["caps"]["answer"], transport, sleep)
        out[k] = dict(ok=(not r["missing"]) and bool((r["content"] or "").strip()) and r["returned_provider"] == D.PROVIDER_NAME[R[k]["endpoint"]],
                      provider=r["returned_provider"], model=r["returned_model"], finish=r["finish_reason"], error=None if not r["missing"] else r["attempts"][-1].get("error"))
    return out


def stage1(root, keys, transport, sleep):
    R = D.routes()
    sm = json.loads((Path(root) / "raw" / "smoke_status.json").read_text(encoding="utf-8"))
    out = {}
    for k in keys:
        base = Path(root) / "raw" / k
        elig = base / "eligibility.json"
        if elig.exists():
            out[k] = json.loads(elig.read_text(encoding="utf-8"))
            continue
        if not sm[k]["ok"]:
            res = dict(route=k, status="unavailable", reason=sm[k])
        else:
            path = base / "stage1.jsonl"
            done = R48.load_done(path)
            nom = call(root, path, done, k, R[k], "nomination", f"{k}|nomination", D.G0, R[k]["caps"]["reference"], transport, sleep)
            trace = D47.parse_trace(nom["content"])
            if nom["missing"]:
                res = dict(route=k, status="nomination_missing", nomination=None)
            elif trace is None:
                res = dict(route=k, status="invalid_nomination / not scored", nomination=nom["content"])
            else:
                items = D.nominated_items(trace, k)
                (base / "nominated_items.json").write_text(json.dumps(items, indent=1) + "\n", encoding="utf-8", newline="\n")   # frozen before qualification
                quals = []
                for it in items:
                    rs = [call(root, path, done, k, R[k], "qualification", f"{it['item_id']}|q{a}", it["production_prompt"], R[k]["caps"]["answer"],
                               transport, sleep, dict(K=it["K"], attempt=a)) for a in range(D.N_QUAL)]
                    quals.append(D.qualification(it, [r["content"] for r in rs], [r["missing"] for r in rs]))
                el = [q["K"] for q in quals if q["eligible"]]
                res = dict(route=k, status="qualified" if el else "no_qualified_items / not scored", nomination=D47.seq(trace),
                           qualification=quals, eligible_ks=el, counts={s: sum(q["status"] == s for q in quals) for s in ("3/3", "2/3", "not_qualified", "incomplete")})
        base.mkdir(parents=True, exist_ok=True)
        elig.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        out[k] = res
    return out


def stage2(root, keys, transport, sleep):
    from spar_dynamic.gap_probe_prefix.__main__ import check_eligibility_frozen
    check_eligibility_frozen(Path(root))
    R = D.routes()
    out = {}
    for k in keys:
        e = json.loads((Path(root) / "raw" / k / "eligibility.json").read_text(encoding="utf-8"))
        if e["status"] != "qualified":
            out[k] = e["status"]
            continue
        trace = tuple(int(x) for x in e["nomination"].split(" "))
        seed, calls = D.stage2_calls(trace, k, e["eligible_ks"])
        path = Path(root) / "raw" / k / "stage2.jsonl"
        done = R48.load_done(path)
        try:
            for n, c in enumerate(calls, 1):
                call(root, path, done, k, R[k], "production" if c["arm"] == "P" else "answer", c["call_id"], c["prompt"], R[k]["caps"]["answer"], transport,
                     sleep, dict(K=c["K"], arm=c["arm"], order=n, schedule_seed=seed))
        except SpendCap as ex:
            out[k] = f"stopped at spend cap: {ex}"
            break
        out[k] = f"done {len(calls)} calls"
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["smoke", "stage1", "stage2"])
    ap.add_argument("--routes", default=",".join(D.ROUTES_KEYS))
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    from spar_dynamic.gap_probe_prefix.__main__ import validate
    validate()
    keys = a.routes.split(",")
    root = Path(a.root)
    t = O47.HTTPTransport(timeout=300)
    if a.phase == "smoke":
        st = smoke(root, keys, t, time.sleep)
        (root / "raw" / "smoke_status.json").write_text(json.dumps(st, indent=1) + "\n", encoding="utf-8", newline="\n")
    else:
        st = (stage1 if a.phase == "stage1" else stage2)(root, keys, t, time.sleep)
    print(json.dumps({k: (v if isinstance(v, str) else {x: v.get(x) for x in ("status", "nomination", "counts", "eligible_ks", "ok")}) for k, v in st.items()}, indent=1))

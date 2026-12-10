"""Experiment 68 paid run: controls -> gate -> free forecasts -> recognition, one Store under <exp>/raw/.

The Store, request body, route pins, bounded transport retries (at most 5, network/408/429/5xx only), durable call ids and resume are
Experiment 66's (`spar_dynamic.heldout_forecast.runner`), imported unaltered. Each phase is shuffled with seed 6801 (judges interleaved).
Before each main phase the runner projects the remaining spend from the mean observed cost per call and stops cleanly if
spent + 1.1 x projection would pass the cap less the in-flight margin.
"""

from __future__ import annotations

import json
from pathlib import Path

from spar_dynamic.heldout_forecast import runner as R66
from spar_dynamic.roll_recognition import design as D

SpendStop, RouteMismatch, jl, now = R66.SpendStop, R66.RouteMismatch, R66.jl, R66.now


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


def make_store(exp, cap=None, **kw):
    prior = 0.0
    pf = Path(exp) / "preflight.json"
    if pf.exists():
        prior = sum(r.get("cost") or 0 for r in json.loads(pf.read_text(encoding="utf-8")).get("calls", []))
    return R66.Store(Path(exp), cap_usd=(D.SPEND_CAP_USD if cap is None else cap) - D.INFLIGHT_MARGIN_USD - prior, **kw)


def run_jobs(st, jobs):
    R66.pool(st, [(j, [dict(role="user", content=m)], cid, stage, D.ROUTES[j]["source_temperature"]) for j, m, cid, stage in jobs])


def control_gate(done):
    out = {}
    for j in D.JUDGES:
        rows = []
        for r in D.controls():
            rec = done.get(D.control_id(j, r))
            p = D.parse(rec, allowed=tuple(r["candidates"]))
            rows.append(dict(id=D.control_id(j, r), target=r["target"], candidates=r["candidates"], expected=r["expected"],
                             reply=None if rec is None else rec.get("content"), digit=p["digit"], code=p["code"], strict=p["strict"],
                             correct=p["digit"] == r["expected"]))
        by_t = {t: sum(x["correct"] for x in rows if x["target"] == t) for t in D.SOURCES}
        out[j] = dict(correct=sum(x["correct"] for x in rows), n=len(rows), by_target=by_t, strict=sum(x["strict"] for x in rows), rows=rows,
                      passed=sum(x["correct"] for x in rows) >= D.CONTROL_MIN and all(v >= D.CONTROL_MIN_TARGET for v in by_t.values()))
    return dict(judges=out, passed=all(v["passed"] for v in out.values()))


def projection(st, done_stage, jobs_left):
    """Mean observed cost per call for each judge in `done_stage`, times the calls left for that judge."""
    out = 0.0
    for j in D.JUDGES:
        cs = [r.get("cost") or 0 for r in st.done.values() if r["stage"] == done_stage and r["subject"] == j]
        left = sum(1 for x in jobs_left if x[0] == j and x[2] not in st.done)
        out += (sum(cs) / len(cs) if cs else 0.05) * left
    return out


def run(exp=None, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp or D.EXP)
    kw = dict(transport=transport, log=log)
    if sleep is not None:
        kw["sleep"] = sleep
    st = make_store(exp, cap=cap, **kw)
    status = dict(tag=D.TAG, stages=[])

    def stage(name, **x):
        status["stages"].append(dict(stage=name, at=now(), spent=round(st.spent, 6), **x))
        write(exp / "run_status.json", status)
        log(f"[{name}] spent {st.spent:.4f} {x if x else ''}")

    panel = D.build_panel()
    try:
        run_jobs(st, D.shuffled(D.control_jobs(), "control"))
        gate = control_gate(st.done)
        write(exp / "gate.json", gate)
        if not gate["passed"]:
            stage("stop", reason="control gate failed", gate={j: (v["correct"], v["by_target"]) for j, v in gate["judges"].items()})
            return status
        stage("controls_passed", gate={j: (v["correct"], v["by_target"]) for j, v in gate["judges"].items()})
        free = D.shuffled(D.free_jobs(panel), "free")
        rec = D.shuffled(D.rec_jobs(panel), "recognition")
        proj = D.PROJECTION_FACTOR * projection(st, "control", free + rec)
        if st.spent + proj > st.cap_usd:
            stage("stop", reason=f"projected spend {st.spent + proj:.3f} exceeds usable cap {st.cap_usd:.3f} before free forecasts")
            return status
        run_jobs(st, free)
        stage("free_done", n=sum(1 for r in st.done.values() if r["stage"] == "free"))
        proj = D.PROJECTION_FACTOR * projection(st, "free", rec)
        if st.spent + proj > st.cap_usd:
            stage("stop", reason=f"projected spend {st.spent + proj:.3f} exceeds usable cap {st.cap_usd:.3f} before recognition")
            return status
        run_jobs(st, rec)
        stage("done", n=sum(1 for r in st.done.values() if r["stage"] == "recognition"))
    except SpendStop as e:
        stage("stop", reason=f"spend stop: {e}")
    except RouteMismatch as e:
        stage("stop", reason=f"route mismatch: {e}")
    return status

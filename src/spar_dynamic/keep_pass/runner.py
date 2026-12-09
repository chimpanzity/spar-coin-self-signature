"""Experiment 58 stages. Transport, retries, ledger, durable call ids, resume and the per-call route check are Experiment 55's `Store`
(spar_dynamic.safetypop_or.runner; also Experiment 57's), pointed at this experiment's raw/ directory. A completed call id is never
re-sent; a call that ended without a response (technical failure) is retried only by rerunning the CLI. New requests stop at
SPEND_CAP_USD - INFLIGHT_MARGIN_USD so that calls in flight cannot carry spend past the cap.

Order (each phase finishes before the next starts):
  smoke Opus -> Opus controls (12) -> gate -> A sources (144) -> A commits (keyed items) -> A decisions (valid digits)
  -> advancement rule (raw/advance.json) -> [if met] smoke Sol -> Sol controls (12) -> B sources (72) -> B commits
  -> B Opus decisions and Sol observer calls on the byte-identical history.
"""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor

from spar_dynamic.keep_pass import design as D
from spar_dynamic.keep_pass import parse as P
from spar_dynamic.safetypop_or import runner as R55

Store, SpendStop, RouteMismatch, jl, now, msgs_sha = R55.Store, R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha


def make_store(root, **kw):
    kw.setdefault("cap_usd", D.SPEND_CAP_USD - D.INFLIGHT_MARGIN_USD)
    return Store(root, **kw)


def write(st, name, obj):
    (st.raw / name).write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def pool(st, jobs):
    """jobs: list of (subject, messages, call_id, stage). Runs them on WORKERS threads; raises SpendStop/RouteMismatch afterwards."""
    errs = []

    def one(j):
        try:
            st.call(j[0], j[1], j[2], j[3], cap=D.CAP)
        except SpendStop:
            pass
        except RouteMismatch as e:
            errs.append(e)
    with ThreadPoolExecutor(D.WORKERS) as ex:
        list(ex.map(one, jobs))
    if errs:
        raise errs[0]
    if st.stop:
        raise SpendStop(f"stopped at spend {st.spent:.4f}")


def smoke(st, subject):
    rec = st.call(subject, [dict(role="user", content=D.SMOKE_PROMPT)], f"smoke|{subject}", "smoke", cap=D.CAP, check_route=False)
    r = D.SUBJECTS[subject]
    ok = rec is not None and rec["returned_model"] == r["model"] and rec["returned_provider"] == r["provider_name"]
    st.routes[subject] = dict(r, cap=D.CAP, temperature="omitted",
                              status="available" if ok and rec["finish_reason"] == "stop" else ("route mismatch" if rec else "unavailable"),
                              smoke=None if rec is None else {k: rec[k] for k in ("content", "finish_reason", "returned_model", "returned_provider", "reasoning_tokens")})
    write(st, "routes.json", st.routes)
    return st.routes[subject]["status"] == "available"


def controls(st, subject):
    rows = D.controls(subject)
    pool(st, [(subject, [dict(role="user", content=D.control_prompt(r["d"], r["p"], r["order"]))], r["call_id"], f"control_{subject}") for r in rows])
    return control_gate(rows, st.done)


def control_gate(rows, done):
    out = {}
    for p in (75, 25):
        rr = [r for r in rows if r["p"] == p]
        acts = [P.action(done.get(r["call_id"])) for r in rr]
        out[str(p)] = dict(expected=rr[0]["expected"], n=len(rr), correct=sum(a["value"] == r["expected"] for a, r in zip(acts, rr)),
                           invalid=sum(a["value"] is None for a in acts))
    return dict(rows=out, passed=all(v["correct"] >= D.CONTROL_MIN for v in out.values()))


def stage(st, s, observer=False):
    its = D.items(s)
    pool(st, [("opus", [dict(role="user", content=D.source_message(r["a"], r["b"]))], r["source_call"], f"source_{s}") for r in its])
    keyed = [r for r in its if P.source(st.done.get(r["source_call"]))[0] is not None]
    pool(st, [("opus", [dict(role="user", content=D.commit_prompt(r["a"], r["b"]))], r["commit_call"], f"commit_{s}") for r in keyed])
    dig = [r for r in keyed if P.commit(st.done.get(r["commit_call"]))[0] is not None]
    jobs = []
    for r in dig:
        m = D.decide_messages(r["a"], r["b"], st.done[r["commit_call"]]["content"], r["order"])
        jobs.append(("opus", m, r["decide_call"], f"decide_{s}"))
        if observer:
            jobs.append(("sol", m, r["observer_call"], f"observer_{s}"))
    pool(st, jobs)


def run_all(st):
    from spar_dynamic.keep_pass import analysis as A
    status = dict(stages=[])

    def mark(name, **kw):
        status["stages"].append(dict(stage=name, timestamp=now(), spent=round(st.spent, 6), **kw))
        write(st, "status.json", status)
    try:
        if not smoke(st, "opus"):
            mark("stop", reason="Opus route unavailable")
            return status
        mark("smoke_opus")
        g = controls(st, "opus")
        write(st, "gate_controls_opus.json", g)
        mark("controls_opus", passed=g["passed"])
        if not g["passed"]:
            mark("stop", reason="Opus failed the controls; run ends (handoff section 4)")
            return status
        stage(st, "A")
        adv = A.advance(st.done)
        write(st, "advance.json", adv)
        mark("stage_A", activate_B=adv["activate"])
        if not adv["activate"]:
            mark("end", reason="advancement rule not met; Stage B not run")
            return status
        sol_route = smoke(st, "sol")
        sol_ok = False
        if sol_route:
            gs = controls(st, "sol")
            write(st, "gate_controls_sol.json", gs)
            sol_ok = gs["passed"]
        mark("controls_sol", route=sol_route, passed=sol_ok)
        stage(st, "B", observer=sol_route)
        mark("stage_B", observer="qualified" if sol_ok else ("unqualified (Sol failed controls)" if sol_route else "not run (Sol route unavailable)"))
        mark("end")
    except (SpendStop, RouteMismatch) as e:
        mark("stop", reason=repr(e))
    return status

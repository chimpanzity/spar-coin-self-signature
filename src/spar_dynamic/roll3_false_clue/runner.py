"""Experiment 69 stages. Transport, bounded technical retries, ledger, durable call ids, resume and per-call route check are Experiment
55-63's `Store` (spar_dynamic.safetypop_or.runner). Two stores share one global cap: screen/ (smoke + 36 controls) and main/ (wagers and
continuation draws).

run: smoke -> controls -> gate (Experiment 62's, stop on failure) -> budget reserve -> main wave (all 4,352 wager forks interleaved with the
     first 24 draws of every context, in the frozen order of design_order.csv) -> technical resume passes (calls with no response only)
     -> continuation top-up rounds (new draw ids only for contexts with fewer than 24 valid draws; never conditioned on the digits).
"""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spar_dynamic.roll3_disclosure import runner as R63
from spar_dynamic.roll3_false_clue import design as D
from spar_dynamic.roll_gap_rerun import runner as R62
from spar_dynamic.safetypop_or import runner as R55

Store, SpendStop, RouteMismatch, jl, now = R55.Store, R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now
PANELS = ("screen", "main")
decision = R63.decision


def ledger_total(root):
    return sum(x.get("cost") or 0 for x in jl(Path(root) / "raw" / "ledger.jsonl"))


def spent_all(exp):
    return sum(ledger_total(Path(exp) / p) for p in PANELS)


def make_store(exp, panel, cap=None, **kw):
    exp = Path(exp)
    others = sum(ledger_total(exp / p) for p in PANELS if p != panel)
    cap = (D.SPEND_CAP_USD if cap is None else cap) - D.INFLIGHT_MARGIN_USD - others
    return Store(exp / panel, cap_usd=cap, **kw)


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def pool(st, jobs):
    errs = []

    def one(j):
        try:
            st.call(D.SUBJECT, j[0], j[1], j[2], cap=D.CAP)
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


def control_gate(done):
    m = {r["exp62_call_id"]: done[r["call_id"]] for r in D.controls() if r["call_id"] in done}
    return R62.control_gate(m)


def all_jobs(its):
    """{call_id: (messages, call_id, stage)} for the main wave."""
    out = {}
    for it, br, c in D.wager_jobs(its):
        cid = D.wager_id(br, it["item"], c)
        out[cid] = (D.wager_messages(it, br, c), cid, f"wager_{br}")
    for k in D.contexts(its):
        for d in range(D.N_DRAWS):
            cid = D.cont_id(k, d)
            out[cid] = ([dict(role="user", content=D.context_message(k))], cid, f"cont_{len(k)}")
    return out


def bank(done, its):
    """{context: [(draw, roll4 or None, code)]} over every saved draw of that context."""
    out = {k: [] for k in D.contexts(its)}
    for cid, rec in done.items():
        parts = cid.split("|")
        if len(parts) == 4 and parts[1] == "cont" and parts[2] in out:
            v, code, _ = D.parse_cont(parts[2], rec)
            out[parts[2]].append((int(parts[3][1:]), v, code))
    return out


def topup_jobs(done, its, failed_ids):
    """Replacement draws for contexts with fewer than N_DRAWS valid draws. Scheduled draws still awaiting a technical resume count as
    pending, not invalid. New ids continue the context's draw numbering."""
    jobs = []
    for k, rows in bank(done, its).items():
        valid = sum(v is not None for _, v, _ in rows)
        pending = sum(1 for d in range(D.N_DRAWS) if D.cont_id(k, d) in failed_ids)
        need = D.N_DRAWS - valid - pending
        nxt = max([d for d, _, _ in rows] + [D.N_DRAWS - 1]) + 1
        for i in range(max(need, 0)):
            cid = D.cont_id(k, nxt + i)
            jobs.append(([dict(role="user", content=D.context_message(k))], cid, f"cont_{len(k)}_topup"))
    return jobs


def run(exp, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status = dict(stages=[])

    def mark(name, st, **k):
        status["stages"].append(dict(stage=name, timestamp=now(), spent_total=round(spent_all(exp), 6), **k))
        write(exp / "run_status.json", status)
    sc = make_store(exp, "screen", cap, **kw)
    try:
        if not R62.smoke(sc):
            mark("stop", sc, reason="Opus route unavailable or smoke not an ordinary completion; no substitute model")
            return status
        mark("smoke", sc)
        pool(sc, [([dict(role="user", content=r["prompt"])], r["call_id"], f"control_{r['kind']}") for r in D.controls()])
        g = control_gate(sc.done)
        write(sc.raw / "gate.json", g)
        mark("controls", sc, passed=g["passed"])
        if not g["passed"]:
            mark("stop", sc, reason="controls failed; stop before any wager or continuation call")
            return status
        its = D.items()
        jobs = all_jobs(its)
        order = D.main_order(its)
        assert set(order) == set(jobs) and len(order) == len(jobs)
        st = make_store(exp, "main", cap, **kw)
        todo = [c for c in order if c not in st.done]
        est = sum(D.EXP63_DECISION_USD if "|wager|" in c else D.EXP63_SOURCE_USD for c in todo) * 1.25
        tot = D.SPEND_CAP_USD if cap is None else cap
        if spent_all(exp) + est > tot - D.INFLIGHT_MARGIN_USD:
            mark("stop", st, reason=f"budget reserve: spent {spent_all(exp):.2f} + main wave estimate {est:.2f} exceeds cap")
            return status
        mark("reserve", st, calls=len(todo), wave_estimate=round(est, 4))
        for p in range(1 + D.TECH_PASSES):
            todo = [jobs[c] for c in order if c not in st.done]
            if not todo:
                break
            pool(st, todo)
            mark(f"main_pass_{p}", st, missing_after=sum(c not in st.done for c in order))
        failed = {c for c in order if c not in st.done}
        for rnd in range(D.TOPUP_ROUNDS):
            tj = topup_jobs(st.done, its, failed)
            if not tj:
                break
            for p in range(1 + D.TECH_PASSES):
                left = [j for j in tj if j[1] not in st.done]
                if not left:
                    break
                pool(st, left)
            mark(f"topup_{rnd}", st, scheduled=len(tj))
        b = bank(st.done, its)
        mark("done", st, wagers_returned=sum(D.wager_id(br, it["item"], c) in st.done for it, br, c in D.wager_jobs(its)),
             contexts_short=sorted(k for k, r in b.items() if sum(v is not None for _, v, _ in r) < D.N_DRAWS))
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(exp / "run_status.json", status)
    return status

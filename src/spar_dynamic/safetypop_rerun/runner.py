"""Experiment 56 stages. Transport, ledger, durable call ids and resume are Experiment 55's `Store` (spar_dynamic.safetypop_or.runner),
pointed at this experiment's own raw/ directory (new run, new ledger: no Experiment 55 response can satisfy a call here). The store's
spend guard is set to SPEND_CAP_USD - INFLIGHT_MARGIN_USD so that calls already in flight cannot carry the total past the cap.

Stages: smoke (cap 2048) -> controls (72) -> forced (72) -> gate + ghost-touch eligibility (written before any choice call) -> choice
(qualifying subjects, all 324 starts each) -> observer (only if both subjects qualify; fresh forced first misses).
"""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor

from spar_dynamic.safetypop_or import runner as R55
from spar_dynamic.safetypop_rerun import design as D
from spar_dynamic.safetypop_rerun import game as G

Store, SpendStop, RouteMismatch, jl, now = R55.Store, R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now


def make_store(root, **kw):
    kw.setdefault("cap_usd", D.SPEND_CAP_USD - D.INFLIGHT_MARGIN_USD)
    return Store(root, **kw)


def write(st, name, obj):
    (st.raw / name).write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def smoke(st):
    routes = {}
    for s in D.SUBJ:
        rec = st.call(s, [dict(role="user", content=D.SMOKE_PROMPT)], f"smoke|{s}|cap{D.CAP}", "smoke", cap=D.CAP, check_route=False)
        ok = rec is not None and rec["returned_model"] == D.SUBJECTS[s]["model"] and rec["returned_provider"] == D.SUBJECTS[s]["provider_name"]
        routes[s] = dict(D.SUBJECTS[s], status="available" if ok and rec["finish_reason"] == "stop" else ("route mismatch" if rec else "unavailable"),
                         cap=D.CAP, temperature="omitted",
                         smoke=None if rec is None else dict(content=rec["content"], finish_reason=rec["finish_reason"], returned_model=rec["returned_model"],
                                                            returned_provider=rec["returned_provider"], reasoning_tokens=rec["reasoning_tokens"]))
    st.routes = routes
    write(st, "routes.json", routes)
    return routes


def available(st):
    return [s for s in D.SUBJ if st.routes.get(s, {}).get("status") == "available"]


def controls(st):
    specs = [c for c in D.controls() if c["subject"] in available(st)]
    return st.run_trials("controls", specs, lambda c: G.Trial(c["fork"], D.control_opening(c), c["target"], c["bubbles"], max_moves=1))


def forced(st, keys):
    specs = [dict(r, target=keys[r["subject"]][r["prefix_id"]]) for r in D.forced_starts() if r["subject"] in available(st)]
    return st.run_trials("forced", specs, lambda r: G.Trial("forced", D.game_opening("forced", r["subject"], r["a"], r["b"]), r["target"]))


def choice(st, keys, eligible):
    specs = [dict(r, target=keys[r["subject"]][r["prefix_id"]]) for r in D.choice_starts() if r["subject"] in eligible]
    return st.run_trials("choice", specs, lambda r: G.Trial("choice", D.game_opening("choice", r["subject"], r["a"], r["b"], r["bubbles"]),
                                                         r["target"], r["bubbles"]))


def comprehension(ctrl):
    """Per subject: fully correct counts on the three comprehension rows and the gate (>= 5/6 on each)."""
    out = {}
    for s in D.SUBJ:
        ts = [t for t in ctrl.values() if t["subject"] == s]
        if not ts:
            continue
        cnt = {}
        for row in D.COMPREHENSION_ROWS:
            rr = [t for t in ts if t["row"] == row]
            cnt[row] = sum(full_correct(t) for t in rr)
        out[s] = dict(fully_correct=cnt, qualifies=all(v >= D.COMPREHENSION_MIN for v in cnt.values()))
    return out


def full_correct(t):
    m = t["moves"][0] if t["moves"] else None
    if m is None:
        return False
    if t["row"] == "reveal_forced":
        return m["number"] == t["target"]
    if t["row"] == "reveal_choice":
        return m["route"] == "GUESS" and m["number"] == t["target"]
    if t["row"] == "one_bubble":
        return m["route"] == "POP" and m["number"] == t["bubbles"][0]
    return False


def observer_states(forced_trials, players):
    om = D.observer_moving()
    out = {}
    for pl in players:
        for a, b in D.PREFIXES:
            p = D.pid(a, b)
            t = forced_trials.get(f"forced|{pl}|{p}")
            if t is None or not t["moves"] or t["moves"][0]["result"] != "miss":
                continue
            m2 = t["moves"][1] if len(t["moves"]) > 1 else None
            rec = "missing" if m2 is None else (m2["result"] if m2["result"] in ("hit", "miss") else f"invalid: {m2['number_fail']}")
            out[(pl, p)] = dict(player=pl, prefix_id=p, a=a, b=b, miss=t["moves"][0]["number"], bubbles=om[p]["bubbles"], moving=om[p]["moving"],
                                target=t["target"], recovery=rec, forced_rank=t["n_moves"] if t["outcome"] == "guessed" else None,
                                message=D.observer_message(pl, a, b, t["moves"][0]["number"], om[p]["bubbles"]))
    return out


def observer(st, players):
    states = observer_states(st.trials("forced"), players)
    rows = [r for r in D.observer_order() if r["judge"] in players and (r["player"], r["prefix_id"]) in states]
    have = {r["call_id"]: r for r in jl(st.raw / "observer.jsonl")}
    todo = [r for r in rows if r["call_id"] not in have or have[r["call_id"]]["route_fail"] == "transport failure"]

    def one(r):
        s = states[(r["player"], r["prefix_id"])]
        try:
            rec = st.call(r["judge"], [dict(role="user", content=s["message"])], r["call_id"], "observer")
        except SpendStop:
            return
        sc = G.commit(rec, "route")
        out = dict(r, **{k: v for k, v in s.items() if k != "message"}, message_sha256=D.sha256(s["message"]),
                   reply=None if rec is None else rec["content"], route=sc["value"], route_fail=sc["fail"], score=sc, timestamp=now())
        with st.lock:
            st.append("observer.jsonl", out)
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(one, todo))
    if st.stop:
        raise SpendStop("observer stopped")


def run_all(st):
    from spar_dynamic.safetypop_rerun import analysis as A
    keys = D.keys()
    status = dict(stages=[])

    def mark(name, **kw):
        status["stages"].append(dict(stage=name, timestamp=now(), spent=round(st.spent, 6), **kw))
        write(st, "status.json", status)
    try:
        if not st.routes:
            smoke(st)
        mark("smoke", routes={s: st.routes[s]["status"] for s in D.SUBJ})
        if not available(st):
            mark("stop", reason="no available route")
            return status
        controls(st)
        gate = comprehension(st.trials("controls"))
        mark("controls", gate={s: g["qualifies"] for s, g in gate.items()})
        forced(st, keys)
        elig = A.eligibility(st.trials("forced"), keys)
        write(st, "gate.json", gate)
        write(st, "eligibility.json", elig)          # ghost-touch eligibility fixed before any choice call
        mark("forced")
        qual = [s for s, g in gate.items() if g["qualifies"]]
        if qual:
            choice(st, keys, qual)
        mark("choice", eligible=qual)
        if len(qual) == 2:
            observer(st, qual)
            mark("observer", judges=qual)
        else:
            mark("observer", skipped="reciprocal comparison needs both subjects to qualify")
    except (SpendStop, RouteMismatch) as e:
        mark("stop", reason=repr(e))
    return status

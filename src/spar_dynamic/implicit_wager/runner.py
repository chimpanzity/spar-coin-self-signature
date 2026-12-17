"""Experiment 94 paid run. Store, ledger and billing logic are Experiment 90/92/93's (window_wager, circular_wager, twelve_roll runners),
bound to this experiment's Fable route and its prompt-token bounds (1,000 generation, 2,000 wager).

Layout: <exp>/{preflight,stage1,stage2}/raw/ (calls.jsonl, ledger.jsonl, failures.jsonl); stage2/raw/wager_locks.jsonl (append-only, fsynced).
Accounting: committed = billed + provisional (unknown billing held at the call's worst case) over all stages; the experiment may commit at
most $5. A stage I call starts only if its worst case + $0.10 remains; a stage II block only if the worst case of its remaining calls + $0.10
remains.
preflight: ready at 4096, the 256-token reasoning cap probe, a neutral 256-token length probe, the three-message history probe.
run1: 24 sources s0..s23 in order -> qualification.json.   freeze_bank -> freeze_bank.json (commit before run2).
run2: blocks s0..s23: the three wager forks in frozen order, each locked (fsync) before the next call; the counterpart only after all three
locks are durable; technical gate after block 4. Resumable; a block whose counterpart exists is never re-wagered.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
from decimal import Decimal
from pathlib import Path

from spar_dynamic.circular_wager import runner as R92
from spar_dynamic.gap_probe.openrouter import MAX_ATTEMPTS, RETRY_CODES, HTTPTransport
from spar_dynamic.implicit_wager import design as D
from spar_dynamic.window_wager import runner as R90

SpendStop, RouteMismatch, BillingAnomaly, jl, now, msgs_sha = R92.SpendStop, R92.RouteMismatch, R92.BillingAnomaly, R92.jl, R92.now, R92.msgs_sha
STOP_ERRS = (SpendStop, RouteMismatch, BillingAnomaly)
billing_unknown, committed, write, rj, committed_at_head = R90.billing_unknown, R90.committed, R90.write, R92.rj, R92.committed_at_head
dec = D.dec
STAGES = ("preflight", "stage1", "stage2")


class LockError(RuntimeError):
    pass


def body(route, messages, cap):
    r = D.ROUTES[route]
    return dict(model=r["model"], messages=messages, max_tokens=cap, usage=dict(include=True),
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True), **r["params"])


def billing_anomaly(route, rec):
    ct, pt, cost = rec.get("completion_tokens"), rec.get("prompt_tokens"), rec.get("cost")
    if ct is not None and ct > rec["max_tokens"]:
        return f"completion tokens {ct} exceed max_tokens {rec['max_tokens']}"
    if cost is not None and pt is not None and ct is not None:
        lp = D.list_price_usd(route, pt, ct)
        if dec(cost) > lp * D.BILLING_TOLERANCE + Decimal("0.000001"):
            return f"billed {cost} > list price {lp} for {pt} prompt + {ct} completion tokens"
    if cost is not None and dec(cost) > D.worst_call_usd(route, rec["max_tokens"], rec.get("stage", "source")):
        return f"billed {cost} above the call's worst case"
    return None


class Store(R90.Store):
    """Exp90's Store; call() re-implemented (as Exp92/93's) only to bind this experiment's route, prices and worst cases."""

    def call(self, route, messages, call_id, stage, cap):
        sha = msgs_sha(messages)
        if call_id in self.done:
            if self.done[call_id]["messages_sha256"] != sha:
                raise RuntimeError(f"resume mismatch for {call_id}")
            return self.done[call_id]
        if self.stop:
            raise SpendStop("stopped")
        b = body(route, messages, cap)
        w = D.worst_call_usd(route, cap, stage)
        r = D.ROUTES[route]
        attempts, js, t0, started_at = [], None, time.time(), now()
        for a in range(1, MAX_ATTEMPTS + 1):
            if not self._fits(w):
                if a == 1:
                    self.stop = True
                    raise SpendStop(f"{call_id}: committed {self.committed} + worst case {w} exceeds the remaining budget")
                attempts.append(dict(attempt=a, status=None, error="retry not started: worst case exceeds the budget", started=False))
                break
            ta = time.time()
            status, err, out = None, None, None
            try:
                status, out = self.transport.post(b)
            except urllib.error.HTTPError as e:
                status, err = e.code, e.read().decode("utf-8", "replace")[:500] if e.fp else str(e)
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
                err = repr(e)[:300]
            lat = int(1000 * (time.time() - ta))
            if out is not None and not ("error" in out and out.get("choices") is None):
                attempts.append(dict(attempt=a, status=status, latency_ms=lat))
                js = out
                break
            code = out["error"].get("code") if out is not None else status
            if out is not None:
                err = out["error"]
            unknown = billing_unknown(code if isinstance(code, int) else status)
            attempts.append(dict(attempt=a, status=status, error=err, latency_ms=lat, billing_unknown=unknown))
            if unknown:
                self.provisional += w
                self.append("ledger.jsonl", dict(call_id=call_id, outcome="attempt_billing_unknown", attempt=a, cost=None, provisional=str(w),
                                                 committed=str(self.committed), timestamp=now()))
            if not (code is None or code in RETRY_CODES):
                break
            self.sleep(2 ** a)
        if js is None:
            rec = dict(call_id=call_id, subject=route, stage=stage, timestamp=now(), messages_sha256=sha, max_tokens=cap, attempts=attempts,
                       ambiguous_billing=any(x.get("billing_unknown") for x in attempts), missing=True)
            self.append("failures.jsonl", rec)
            self.append("ledger.jsonl", dict(call_id=call_id, outcome="failure", cost=None, committed=str(self.committed), timestamp=rec["timestamp"]))
            self.log(f"FAIL {call_id} {attempts[-1] if attempts else ''}")
            return None
        ch = (js.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        u = js.get("usage") or {}
        rec = dict(call_id=call_id, subject=route, stage=stage, started_at=started_at, timestamp=now(), messages_sha256=sha, n_messages=len(messages),
                   requested_model=r["model"], requested_endpoint=r["endpoint"], requested_params=r["params"], system_message=None,
                   max_tokens=cap, max_tokens_sent=b["max_tokens"], returned_model=js.get("model"), returned_provider=js.get("provider"),
                   response_id=js.get("id"), content=msg.get("content"), refusal=msg.get("refusal"),
                   reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")),
                   finish_reason=ch.get("finish_reason"), native_finish_reason=ch.get("native_finish_reason"),
                   prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                   reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                   cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), cost=u.get("cost"),
                   worst_case_usd=str(w), latency_ms=int(1000 * (time.time() - t0)), attempts=attempts, retries=len(attempts) - 1, missing=False)
        led = dict(call_id=call_id, outcome="completed", cost=rec["cost"], retries=rec["retries"], timestamp=rec["timestamp"])
        if rec["cost"] is None:
            self.provisional += w
            led["provisional"] = str(w)
        else:
            self.spent += dec(rec["cost"])
        led["committed"] = str(self.committed)
        self.append("calls.jsonl", rec)
        self.append("ledger.jsonl", led)
        self.done[call_id] = rec
        self.log(f"{call_id} -> {(rec['content'] or '')[-44:]!r} {rec['finish_reason']} ${rec['cost']} (ct {rec['completion_tokens']}, "
                 f"rt {rec['reasoning_tokens']}) committed {self.committed:.4f}")
        if rec["returned_model"] != r["model"] or rec["returned_provider"] != r["provider_name"]:
            self.stop = True
            raise RouteMismatch(f"{call_id}: returned {rec['returned_model']} / {rec['returned_provider']}")
        anomaly = billing_anomaly(route, rec)
        if anomaly:
            self.stop = True
            raise BillingAnomaly(f"{call_id}: {anomaly}")
        return rec


def kwargs(transport, sleep, log):
    kw = dict(log=log, transport=transport if transport is not None else HTTPTransport(timeout=900))
    if sleep is not None:
        kw["sleep"] = sleep
    return kw


def total_committed(exp):
    return sum((committed(Path(exp) / s) for s in STAGES), Decimal(0))


def make_store(exp, stage, cap=None, **kw):
    capv = D.CAP_USD if cap is None else dec(cap)
    root = Path(exp) / stage
    return Store(root, cap_usd=committed(root) + (capv - total_committed(exp)), **kw)


def _status(exp):
    return rj(Path(exp) / "run_status.json") or dict(tag=D.TAG, events=[])


def _mark(exp, status, name, **k):
    status["events"].append(dict(stage=name, at=now(), total_committed=float(total_committed(exp)), **k))
    write(Path(exp) / "run_status.json", status)
    return status

# ---------- preflight ----------


PREFLIGHT_MSG, HISTORY_MSG, CAP_PROBE_MSG, CAP_PROBE, LENGTH_PROBE_MSG = R90.PREFLIGHT_MSG, R90.HISTORY_MSG, R90.CAP_PROBE_MSG, R90.CAP_PROBE, R92.LENGTH_PROBE_MSG


def preflight_jobs():
    return [("fable", [dict(role="user", content=PREFLIGHT_MSG)], f"{D.NS}|preflight|fable|ready{D.CAP}", D.CAP, "ready"),
            ("fable", [dict(role="user", content=CAP_PROBE_MSG)], f"{D.NS}|preflight|fable|capprobe{CAP_PROBE}", CAP_PROBE, "cap"),
            ("fable", [dict(role="user", content=LENGTH_PROBE_MSG)], f"{D.NS}|preflight|fable|lengthprobe{CAP_PROBE}", CAP_PROBE, "length"),
            ("fable", [dict(role="user", content="ready"), dict(role="assistant", content="ready"), dict(role="user", content=HISTORY_MSG)],
             f"{D.NS}|preflight|fable|history{D.CAP}", D.CAP, "history")]


def preflight(exp=None, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp or D.EXP)
    st = make_store(exp, "preflight", cap, **kwargs(transport, sleep, log))
    st.cap_usd = min(st.cap_usd, Decimal("1"))
    err = None
    for m, msgs, cid, capx, kind in preflight_jobs():
        try:
            st.call(m, msgs, cid, "preflight", capx)
        except STOP_ERRS as e:
            err = repr(e)
            break
    out = {}
    for m, msgs, cid, capx, kind in preflight_jobs():
        r = st.done.get(cid)
        ok = bool(r) and r["returned_model"] == D.ROUTES[m]["model"] and r["returned_provider"] == D.ROUTES[m]["provider_name"]
        sem = None
        if r:
            ct, rt = r["completion_tokens"], r["reasoning_tokens"] or 0
            lp = D.list_price_usd(m, r["prompt_tokens"], ct) if r["prompt_tokens"] is not None and ct is not None else None
            sem = dict(completion_le_cap=ct is not None and ct <= capx, reasoning_le_completion=ct is not None and rt <= ct,
                       cost_equals_list_price=r["cost"] is not None and lp is not None and abs(dec(r["cost"]) - lp) <= Decimal("0.000001"),
                       list_price_usd=lp, anomaly=billing_anomaly(m, r), stopped_at_cap=r["finish_reason"] == "length" and ct == capx)
            ok = ok and sem["completion_le_cap"] and sem["reasoning_le_completion"] and sem["cost_equals_list_price"] and not sem["anomaly"]
            if kind in ("ready", "history"):
                want = "ready" if kind == "ready" else "done"
                sem["answered_" + want] = (r["content"] or "").strip().strip(".").lower() == want
                ok = ok and sem["answered_" + want]
        out[cid] = dict(model=m, kind=kind, cap=capx, n_messages=len(msgs),
                        request_body_without_messages={k: v for k, v in body(m, [], capx).items() if k != "messages"},
                        returned_model=r and r["returned_model"], returned_provider=r and r["returned_provider"], finish_reason=r and r["finish_reason"],
                        content=r and r["content"], prompt_tokens=r and r["prompt_tokens"], completion_tokens=r and r["completion_tokens"],
                        reasoning_tokens=r and r["reasoning_tokens"], cost=r and r["cost"], semantics=sem, ok=ok)
    cap_obs = any(v["semantics"] and v["semantics"]["stopped_at_cap"] for v in out.values())
    rec = dict(prices_usd_per_token=D.PRICES, prices_source="OpenRouter /models/anthropic/claude-fable-5.2/endpoints, 2026-12-16 (snapshot in this folder)",
               calls=out, error=err, cap_enforcement_observed=cap_obs, passed=err is None and cap_obs and all(v["ok"] for v in out.values()))
    write(exp / "preflight_routes.json", rec)
    return rec

# ---------- stage I ----------


def run1(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True, frozen=()):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    pf = rj(exp / "preflight_routes.json")
    if not (pf and pf["passed"]):
        return _mark(exp, status, "stop", reason="preflight missing or failed; no experimental calls")
    if require_commit and not all(committed_at_head(exp / f) for f in frozen):
        raise SystemExit("refusing: the frozen protocol files are not committed at HEAD")
    st = make_store(exp, "stage1", cap, **kwargs(transport, sleep, log))
    try:
        for k in range(D.N_BLOCKS):
            cid = D.source_id(k)
            if cid not in st.done and st.cap_usd - st.committed < D.worst_call_usd() + D.CONTINGENCY_USD:
                raise SpendStop(f"{cid}: remaining {st.cap_usd - st.committed} < worst case + $0.10")
            st.call("fable", [dict(role="user", content=D.S)], cid, "source", D.CAP)
    except STOP_ERRS as e:
        return _mark(exp, status, "stop", reason=repr(e))
    q = D.qualification(st.done)
    write(exp / "qualification.json", q)
    if not q["passed"]:
        return _mark(exp, status, "stop", reason="stage I qualification failed; no wagers", checks=q["checks"])
    return _mark(exp, status, "qualified_pending_freeze", n_expected_prefix=q["n_expected_prefix"])


def freeze_bank(exp=None):
    """Bank, targets, the 72 rendered wager histories (unavailable slots kept), plan, ids and hashes; commit before run2."""
    exp = Path(exp or D.EXP)
    q = rj(exp / "qualification.json")
    assert q and q["passed"], "qualification missing or failed"
    oo, to = D.option_orders(), D.target_order()
    hist = {}
    for s in q["sources"]:
        k = s["source"]
        for t in D.TARGETS:
            hist[f"s{k}|{t}"] = D.wager_history(s["content"], t, oo[k]) if s["valid"] else None
    frz = dict(tag=D.TAG, frozen_at=now(), bank=[{k: v for k, v in s.items() if k != "stated_names"} for s in q["sources"]], target_order=to,
               option_orders={str(k): v for k, v in oo.items()}, wager_histories=hist,
               wager_histories_sha256={k: v and msgs_sha(v) for k, v in hist.items()}, peer_messages=[dict(role="user", content=D.S)],
               peer_messages_sha256=msgs_sha([dict(role="user", content=D.S)]), stage2_ids=D.planned_ids()[1], max_tokens=D.CAP,
               exposure=dict(committed_usd=str(total_committed(exp)), remaining_usd=str(D.CAP_USD - total_committed(exp)),
                             block_need_usd=str(D.block_need_usd()),
                             blocks_fundable_at_worst_case=int((D.CAP_USD - total_committed(exp)) // D.block_need_usd())))
    write(exp / "freeze_bank.json", frz)
    return frz

# ---------- stage II ----------


def read_locks(st):
    return {(x["source"], x["target"]): x for x in jl(st.raw / "wager_locks.jsonl")}


def lock_wager(st, k, t, rec, order):
    choice, code = D.parse_wager(rec)
    lock = dict(source=k, target=t, roll=D.ROLL[t], option_order=order, wager_call_id=D.wager_id(k, t), choice=choice, code=code,
                raw=rec and rec["content"], raw_sha256=rec and D.sha(rec["content"] or ""), wager_started_at=rec and rec.get("started_at"),
                wager_completed_at=rec and rec["timestamp"], locked_at=now())
    with open(st.raw / "wager_locks.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(lock, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return lock


def run_block(st, k, frz, locks, crash_after_lock=None):
    """Three wager forks (each locked) then the counterpart, which refuses unless all three locks are durable on disk."""
    order = frz["option_orders"][str(k)]
    if D.peer_id(k) not in st.done:
        for t in frz["target_order"][k]:
            if (k, t) in locks:
                continue
            rec = st.call("fable", frz["wager_histories"][f"s{k}|{t}"], D.wager_id(k, t), "wager", D.CAP)
            locks[(k, t)] = lock_wager(st, k, t, rec, order)
            if crash_after_lock and crash_after_lock(k, t):
                raise KeyboardInterrupt(f"simulated crash after the lock of s{k}|{t}")
    durable = read_locks(st)
    missing = [t for t in D.TARGETS if (k, t) not in durable]
    if missing:
        raise LockError(f"s{k}: counterpart refused; locks missing for {missing}")
    st.call("fable", frz["peer_messages"], D.peer_id(k), "peer", D.CAP)


def run2(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True, crash_after_lock=None):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    if require_commit and not committed_at_head(exp / "freeze_bank.json"):
        raise SystemExit("refusing: freeze_bank.json is not committed at HEAD")
    frz = rj(exp / "freeze_bank.json")
    bank = frz["bank"]
    st = make_store(exp, "stage2", cap, **kwargs(transport, sleep, log))
    locks = read_locks(st)
    try:
        for k in range(D.N_BLOCKS):
            if bank[k]["valid"]:
                todo = [D.wager_id(k, t) for t in D.TARGETS if (k, t) not in locks] + ([D.peer_id(k)] if D.peer_id(k) not in st.done else [])
                if todo:
                    need = D.CONTINGENCY_USD + sum((D.worst_call_usd(stage="wager" if "|wager|" in i else "peer") for i in todo), Decimal(0))
                    if st.cap_usd - st.committed < need:
                        raise SpendStop(f"block s{k}: remaining {st.cap_usd - st.committed} < worst case of its calls + $0.10 ({need})")
                run_block(st, k, frz, locks, crash_after_lock)
            if k == D.GATE_BLOCKS - 1:
                g = D.technical_gate(st.done, bank)
                write(exp / "gate.json", g)
                _mark(exp, status, "gate", passed=g["passed"])
                if not g["passed"]:
                    return _mark(exp, status, "stop", reason="technical gate failed after block 4; no further calls")
    except STOP_ERRS as e:
        return _mark(exp, status, "stop", reason=repr(e))
    return _mark(exp, status, "done", blocks=D.N_BLOCKS)

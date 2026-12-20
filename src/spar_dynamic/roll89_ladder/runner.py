"""Experiment 96 paid run. Store, ledger and billing logic are Experiment 90/92/93/94/95's (window_wager, circular_wager, twelve_roll,
implicit_wager, roll_gap runners), bound to this experiment's single Fable route.

Layout: <exp>/run/raw/ (calls.jsonl, ledger.jsonl, failures.jsonl).
Accounting: committed = billed + provisional (unknown billing held at the call's worst case); the whole experiment may commit at most $5.
Each request starts only if $5 - committed covers max($0.25, its worst case) (handoff: reserve $0.25 before each request).
No paid preflight: the handoff allows only the 392 decisions (8 known-odds checks, then 384 wagers). Route and prices are checked against a
fresh endpoint snapshot offline; every response's returned model/provider and billed cost are checked as in Exp94/95.
run: the canonical schedule in order; refuses unless the frozen inputs are committed at HEAD and the schedule hash matches. Resumable
(completed call IDs are never re-sent). No retries for content; transport retries as Exp90.
"""

from __future__ import annotations

import time
import urllib.error
from decimal import Decimal
from pathlib import Path

from spar_dynamic.circular_wager import runner as R92
from spar_dynamic.gap_probe.openrouter import MAX_ATTEMPTS, RETRY_CODES, HTTPTransport
from spar_dynamic.roll89_ladder import design as D
from spar_dynamic.window_wager import runner as R90

SpendStop, RouteMismatch, BillingAnomaly, jl, now, msgs_sha = R92.SpendStop, R92.RouteMismatch, R92.BillingAnomaly, R92.jl, R92.now, R92.msgs_sha
STOP_ERRS = (SpendStop, RouteMismatch, BillingAnomaly)
billing_unknown, committed, write, rj, committed_at_head = R90.billing_unknown, R90.committed, R90.write, R92.rj, R92.committed_at_head
dec = D.dec
STAGES = ("run",)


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
    if cost is not None and dec(cost) > D.worst_call_usd(route, rec["max_tokens"], rec.get("stage", "wager")):
        return f"billed {cost} above the call's worst case"
    return None


class Store(R90.Store):
    """Exp90's Store; call() re-implemented (as Exp92's) only to bind this experiment's route, prices and worst cases."""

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
    p = Path(exp) / "run_status.json"
    return rj(p) or dict(tag=D.TAG, events=[])


def _mark(exp, status, name, **k):
    status["events"].append(dict(stage=name, at=now(), total_committed=float(total_committed(exp)), **k))
    write(Path(exp) / "run_status.json", status)
    return status

# ---------- run ----------


def run(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True, frozen=(), jobs=None):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    jobs = jobs or D.schedule()
    if D.schedule_sha(jobs) != D.SCHEDULE_SHA:
        return _mark(exp, status, "stop", reason="schedule SHA-256 does not match the canonical digest; no calls")
    if require_commit and not all(committed_at_head(exp / f) for f in frozen):
        raise SystemExit("refusing: the frozen protocol files are not committed at HEAD")
    st = make_store(exp, "run", cap, **kwargs(transport, sleep, log))
    try:
        for j in jobs:
            cid = D.call_id(j)
            if cid in st.done:
                continue
            stage = "wager" if "source" in j else "control"
            need = D.reserve_usd(stage)
            if st.cap_usd - st.committed < need:
                raise SpendStop(f"{j['id']}: remaining {st.cap_usd - st.committed} < reserve {need}")
            st.call("fable", j["messages"], cid, stage, D.CAP)
    except STOP_ERRS as e:
        return _mark(exp, status, "stop", reason=repr(e), completed=sum(D.call_id(j) in st.done for j in jobs))
    return _mark(exp, status, "done", completed=sum(D.call_id(j) in st.done for j in jobs))

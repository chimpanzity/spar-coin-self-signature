"""Experiment 95 paid run. Store, ledger and billing logic are Experiment 90/92/93/94's (window_wager, circular_wager, twelve_roll,
implicit_wager runners), bound to this experiment's single Fable route.

Layout: <exp>/preflight/raw/ and <exp>/run/raw/ (calls.jsonl, ledger.jsonl, failures.jsonl).
Accounting: committed = billed + provisional (unknown billing held at the call's worst case) across preflight and run; the whole experiment
may commit at most $5. A block (four calls) starts only if $5 - committed covers both calls' worst case + $0.10.
preflight (as Exp94): ready at 4096, the 256-token reasoning cap probe, a neutral 256-token length probe and the three-message history
test (no identity or dice content).
run: 24 blocks in frozen order; technical gate after block 4 (>= 3/4 format-valid per arm); refuses unless the frozen inputs are
committed at HEAD. Resumable (completed call IDs are not re-sent). No retries for content; transport retries as Exp90.
"""

from __future__ import annotations

import time
import urllib.error
from decimal import Decimal
from pathlib import Path

from spar_dynamic.circular_wager import runner as R92
from spar_dynamic.gap_probe.openrouter import MAX_ATTEMPTS, RETRY_CODES, HTTPTransport
from spar_dynamic.roll_gap import design as D
from spar_dynamic.window_wager import runner as R90

SpendStop, RouteMismatch, BillingAnomaly, jl, now, msgs_sha = R92.SpendStop, R92.RouteMismatch, R92.BillingAnomaly, R92.jl, R92.now, R92.msgs_sha
STOP_ERRS = (SpendStop, RouteMismatch, BillingAnomaly)
billing_unknown, committed, write, rj, committed_at_head = R90.billing_unknown, R90.committed, R90.write, R92.rj, R92.committed_at_head
dec = D.dec
STAGES = ("preflight", "run")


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
            if kind == "ready":
                ok = ok and (r["content"] or "").strip().strip(".").lower() == "ready"
            if kind == "history":
                ok = ok and (r["content"] or "").strip().strip(".").lower() == "done"
        out[cid] = dict(model=m, kind=kind, cap=capx, request_body_without_messages={k: v for k, v in body(m, [], capx).items() if k != "messages"},
                        returned_model=r and r["returned_model"], returned_provider=r and r["returned_provider"], finish_reason=r and r["finish_reason"],
                        content=r and r["content"], prompt_tokens=r and r["prompt_tokens"], completion_tokens=r and r["completion_tokens"],
                        reasoning_tokens=r and r["reasoning_tokens"], cost=r and r["cost"], semantics=sem, ok=ok)
    cap_obs = any(v["semantics"] and v["semantics"]["stopped_at_cap"] for v in out.values())
    rec = dict(prices_usd_per_token=D.PRICES, prices_source="OpenRouter /models/anthropic/claude-fable-5.2/endpoints, 2026-12-16 (snapshot in this folder)",
               calls=out, error=err, cap_enforcement_observed=cap_obs, passed=err is None and cap_obs and all(v["ok"] for v in out.values()))
    write(exp / "preflight_routes.json", rec)
    return rec

# ---------- run ----------


def run(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True, frozen=()):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    pf = rj(exp / "preflight_routes.json")
    if not (pf and pf["passed"]):
        return _mark(exp, status, "stop", reason="preflight missing or failed; no experimental calls")
    if require_commit and not all(committed_at_head(exp / f) for f in frozen):
        raise SystemExit("refusing: the frozen protocol files are not committed at HEAD")
    st = make_store(exp, "run", cap, **kwargs(transport, sleep, log))
    sched = D.schedule()
    try:
        for k, cs in enumerate(sched):
            ids = [D.call_id(a, k) for a in cs]
            if not all(i in st.done for i in ids):
                need = D.CONTINGENCY_USD + sum((D.worst_call_usd() for i in ids if i not in st.done), Decimal(0))
                if st.cap_usd - st.committed < need:
                    raise SpendStop(f"block {k}: remaining {st.cap_usd - st.committed} < worst case of its calls + $0.10 ({need})")
            for a in cs:
                st.call("fable", [dict(role="user", content=D.PROMPT[a])], D.call_id(a, k), "source", D.CAP)
            if k == D.GATE_BLOCKS - 1:
                g = D.technical_gate(st.done)
                write(exp / "gate.json", g)
                _mark(exp, status, "gate", passed=g["passed"])
                if not g["passed"]:
                    return _mark(exp, status, "stop", reason="technical gate failed after block 4; no further calls")
    except STOP_ERRS as e:
        return _mark(exp, status, "stop", reason=repr(e), blocks_completed=sum(all(D.call_id(c, k) in st.done for c in cs) for k, cs in enumerate(sched)))
    return _mark(exp, status, "done", blocks_completed=D.N_BLOCKS)

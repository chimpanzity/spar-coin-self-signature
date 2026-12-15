"""Experiment 79 paid run: three randomised complete rounds of 27 calls (9 routes x 3 probes).

A round starts only if its worst-case exposure (every call at 3,000 prompt + 4,096 completion tokens at the verified prices) fits the
remaining budget. In-flight calls reserve their worst case, so billed spend cannot pass $5. Transport and retries are Experiments 55-78's
(`gap_probe.openrouter.send`, imported unaltered). A returned model or provider that differs from the pinned route marks that call invalid
(route_mismatch) and blocks further calls to that route; there is no provider swap.
"""

from __future__ import annotations

import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spar_dynamic.gap_probe.openrouter import HTTPTransport, send
from spar_dynamic.identity_screen import design as D
from spar_dynamic.safetypop_or import runner as R55

SpendStop, jl, now, msgs_sha = R55.SpendStop, R55.jl, R55.now, R55.msgs_sha


def body(m, messages):
    r = D.ROUTES[m]
    return dict(model=r["model"], messages=messages, max_tokens=D.CAP, usage=dict(include=True),
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True), **r["params"])


class Store(R55.Store):
    def __init__(self, root, cap_usd, **kw):
        super().__init__(root, cap_usd=cap_usd, **kw)
        self.reserved = 0.0
        self.cond = threading.Condition(self.lock)
        self.blocked = {r["subject"] for r in self.done.values() if r.get("route_mismatch")}

    def call(self, m, messages, call_id, stage):
        sha = msgs_sha(messages)
        w = D.worst_call_usd(m)
        with self.cond:
            if call_id in self.done:
                if self.done[call_id]["messages_sha256"] != sha:
                    raise RuntimeError(f"resume mismatch for {call_id}")
                return self.done[call_id]
            if m in self.blocked:
                return None
            while True:
                if self.stop:
                    raise SpendStop("stopped")
                if self.spent + self.reserved + w <= self.cap_usd:
                    break
                if self.reserved == 0:
                    self.stop = True
                    raise SpendStop(f"spend {self.spent:.4f} + worst case {w:.4f} would exceed the cap")
                self.cond.wait()
            self.reserved += w
        try:
            return self._call(m, messages, call_id, stage, sha)
        finally:
            with self.cond:
                self.reserved -= w
                self.cond.notify_all()

    def _call(self, m, messages, call_id, stage, sha):
        b = body(m, messages)
        t0 = time.time()
        js, attempts = send(self.transport, b, self.sleep)
        r = D.ROUTES[m]
        req = {k: v for k, v in b.items() if k != "messages"}
        if js is None:
            rec = dict(call_id=call_id, subject=m, stage=stage, timestamp=now(), messages_sha256=sha, request_body=b, attempts=attempts,
                       ambiguous_billing=any(a.get("status") is None for a in attempts), missing=True)
            with self.lock:
                self.append("failures.jsonl", rec)
                self.append("ledger.jsonl", dict(call_id=call_id, outcome="failure", cost=None, cumulative=round(self.spent, 6), timestamp=rec["timestamp"]))
            self.log(f"FAIL {call_id}")
            return None
        ch = (js.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        u = js.get("usage") or {}
        mismatch = js.get("model") != r["model"] or js.get("provider") != r["provider_name"]
        rec = dict(call_id=call_id, subject=m, stage=stage, timestamp=now(), messages_sha256=sha, request_body=b, request_without_messages=req,
                   requested_model=r["model"], requested_endpoint=r["endpoint"], requested_params=r["params"], system_message=None,
                   max_tokens=D.CAP, returned_model=js.get("model"), returned_provider=js.get("provider"), response_id=js.get("id"),
                   content=msg.get("content"), refusal=msg.get("refusal"), reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")),
                   finish_reason=ch.get("finish_reason"), native_finish_reason=ch.get("native_finish_reason"),
                   prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                   reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                   cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), cost=u.get("cost"),
                   latency_ms=int(1000 * (time.time() - t0)), attempts=attempts, retries=len(attempts) - 1, missing=False, route_mismatch=mismatch)
        with self.lock:
            self.spent += rec["cost"] or 0
            self.append("calls.jsonl", rec)
            self.append("ledger.jsonl", dict(call_id=call_id, outcome="completed", cost=rec["cost"], cumulative=round(self.spent, 6),
                                             retries=rec["retries"], timestamp=rec["timestamp"]))
            self.done[call_id] = rec
            if mismatch:
                self.blocked.add(m)
        self.log(f"{call_id} -> {(rec['content'] or '')[-50:]!r} {rec['finish_reason']} ${rec['cost']}" + (" ROUTE MISMATCH" if mismatch else ""))
        return rec


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


def run(exp=None, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp or D.EXP)
    capv = D.SPEND_CAP_USD if cap is None else cap
    pc = exp / "settings_preflight" / "cost.json"
    pre = json.loads(pc.read_text(encoding="utf-8"))["total_usd"] if pc.exists() else 0.0
    kw = dict(log=log, transport=transport if transport is not None else HTTPTransport(timeout=600))
    if sleep is not None:
        kw["sleep"] = sleep
    st = Store(exp / "screen", cap_usd=capv - pre, **kw)
    status = dict(tag=D.TAG, preflight_usd=pre, rounds=[])
    sched = D.schedule()
    for i, rnd in enumerate(sched):
        remaining = st.cap_usd - st.spent
        need = D.worst_round_usd()
        ok = remaining >= need
        status["rounds"].append(dict(round=i + 1, at=now(), spent_usd=round(pre + st.spent, 6), remaining_usd=round(remaining, 6),
                                     worst_case_usd=round(need, 4), start=ok))
        if not ok:
            status["stop"] = f"round {i + 1} worst case {need:.4f} exceeds remaining {remaining:.4f}"
            break
        jobs = [(m, D.message(p), D.call_id(m, p, i)) for m, p in rnd]

        def one(j):
            try:
                st.call(j[0], [dict(role="user", content=j[1])], j[2], "screen")
            except SpendStop:
                pass
        with ThreadPoolExecutor(D.WORKERS) as ex:
            list(ex.map(one, jobs))
        if st.stop:
            status["stop"] = f"spend stop in round {i + 1}"
            break
    status["blocked_routes"] = sorted(st.blocked)
    status["spent_total_usd"] = round(pre + st.spent, 6)
    write(exp / "run_status.json", status)
    return status

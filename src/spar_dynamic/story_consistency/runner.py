"""Experiment 106 paid runner: one ledger per stage under raw/<stage>/, a single $5 cap across stages.

Requests are dispatched in the frozen order. Stages A and B may run up to 8 requests at once; C runs sequentially. Before a request
starts, its worst case (prompt bound x ceiling input price + its max_tokens x ceiling output price) is reserved atomically against the
cap, together with every in-flight reservation and all billed and provisional spend of all stages; the reservation is released when the
request settles. Attempts with unknown billing are held at the worst case (provisional). Transport and rate-limit failures are retried
(at most 5 attempts); a substantive reply is never re-requested. HTTP 402 or another non-retryable rejection, a route mismatch, a
billing anomaly or reasoning tokens reported on a judgment stop dispatch; in-flight requests finish and are recorded. Reasoning tokens on
generation samples are logged. Resume sends only IDs without a completed record and checks the saved body SHA-256 of completed IDs.
"""

from __future__ import annotations

import json
import threading
import time
import urllib.error
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from spar_dynamic.gap_probe.openrouter import MAX_ATTEMPTS, RETRY_CODES, HTTPTransport
from spar_dynamic.story_consistency import design as X


class StopRun(Exception):
    pass


def now():
    return datetime.now(timezone.utc).isoformat()


def jl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def write(p, obj):
    Path(p).write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8", newline="\n")


def billing_unknown(status):
    return status is None or status == 200 or status == 408 or status >= 500


def ledger_spend(exp):
    b = p = Decimal(0)
    for s in X.STAGES:
        for x in jl(Path(exp) / "raw" / s / "ledger.jsonl"):
            b += X.dec(x.get("cost"))
            p += X.dec(x.get("provisional"))
    return b, p


def billing_anomaly(job, b, rec):
    ct, pt, cost = rec.get("completion_tokens"), rec.get("prompt_tokens"), rec.get("cost")
    if ct is not None and ct > b["max_tokens"]:
        return f"completion tokens {ct} exceed max_tokens {b['max_tokens']}"
    if cost is not None and pt is not None and ct is not None:
        lp = X.list_price_usd(job["model"], pt, ct)
        if X.dec(cost) > lp * X.BILLING_TOLERANCE + Decimal("0.000001"):
            return f"billed {cost} > ceiling list price {lp}"
    if cost is not None and pt is not None and pt > X.PROMPT_BOUND[job["kind"]]:
        return f"prompt tokens {pt} exceed the bound {X.PROMPT_BOUND[job['kind']]}"
    return None


class Store:
    def __init__(self, exp, stage, cap=None, transport=None, sleep=time.sleep, log=print):
        self.exp, self.stage = Path(exp), stage
        self.raw = self.exp / "raw" / stage
        self.raw.mkdir(parents=True, exist_ok=True)
        self.transport = transport or HTTPTransport(timeout=600)
        self.sleep, self.log = sleep, log
        self.cap = X.CAP_USD if cap is None else X.dec(cap)
        self.done = {r["call_id"]: r for r in jl(self.raw / "calls.jsonl")}
        self.spent, self.provisional = ledger_spend(exp)
        self.inflight = Decimal(0)
        self.lock = threading.Lock()
        self.stop_reason = None

    @property
    def committed(self):
        return self.spent + self.provisional

    def append(self, name, rec):
        with open(self.raw / name, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")

    def reserve(self, w):
        with self.lock:
            if self.stop_reason or self.committed + self.inflight + w > self.cap:
                return False
            self.inflight += w
            return True

    def call(self, job, dispatch_index):
        """Runs in a worker thread with w already reserved. Returns the record or None."""
        b, cid = X.request_body(job), X.call_id(job)
        sha, w = X.body_sha(b), X.worst_call_usd(job, b)
        attempts, js, last_code, t0, started_at = [], None, None, time.time(), now()
        try:
            for a in range(1, MAX_ATTEMPTS + 1):
                ta = time.time()
                status, err, out = None, None, None
                try:
                    status, out = self.transport.post(b)
                except urllib.error.HTTPError as e:
                    status, err = e.code, (e.read().decode("utf-8", "replace")[:500] if e.fp else str(e))
                except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
                    err = repr(e)[:300]
                lat = int(1000 * (time.time() - ta))
                if out is not None and not ("error" in out and out.get("choices") is None):
                    attempts.append(dict(attempt=a, status=status, latency_ms=lat))
                    js = out
                    break
                code = out["error"].get("code") if out is not None else status
                last_code = code
                if out is not None:
                    err = out["error"]
                unknown = billing_unknown(code if isinstance(code, int) else status)
                attempts.append(dict(attempt=a, status=status, error=err, latency_ms=lat, billing_unknown=unknown))
                if unknown:
                    with self.lock:
                        self.provisional += w
                        self.append("ledger.jsonl", dict(call_id=cid, outcome="attempt_billing_unknown", attempt=a, cost=None, provisional=str(w),
                                                         committed=str(self.committed), timestamp=now()))
                if not (code is None or code in RETRY_CODES):
                    break
                if a < MAX_ATTEMPTS:
                    with self.lock:
                        ok = self.stop_reason is None and self.committed + self.inflight <= self.cap
                    if not ok:
                        attempts.append(dict(attempt=a + 1, status=None, error="retry not started (stop or cap)", started=False))
                        break
                    self.sleep(2 ** a)
            if js is None:
                rec = dict(call_id=cid, id=job["id"], model=job["model"], kind=job["kind"], dispatch_index=dispatch_index, timestamp=now(),
                           body_sha256=sha, attempts=attempts, missing=True)
                with self.lock:
                    self.append("failures.jsonl", rec)
                    self.append("ledger.jsonl", dict(call_id=cid, outcome="failure", cost=None, committed=str(self.committed), timestamp=rec["timestamp"]))
                    if last_code is not None and last_code not in RETRY_CODES and self.stop_reason is None:
                        self.stop_reason = f"{cid}: non-retryable rejection {last_code}: {str(attempts[-1].get('error'))[:300]}"
                self.log(f"FAIL {cid} {attempts[-1] if attempts else ''}")
                return None
            ch = (js.get("choices") or [{}])[0]
            msg = ch.get("message") or {}
            u = js.get("usage") or {}
            r = X.ROUTES[job["model"]]
            rec = dict(call_id=cid, id=job["id"], stem_id=job["stem_id"], model=job["model"], kind=job["kind"], order=job["order"],
                       dispatch_index=dispatch_index, started_at=started_at, timestamp=now(), body_sha256=sha, prompt_sha256=job["prompt_sha256"],
                       requested_model=r["model"], requested_endpoint=r["endpoint"], requested_reasoning=b["reasoning"], temperature=b["temperature"],
                       max_tokens=b["max_tokens"], seed_sent="seed" in b, returned_model=js.get("model"), returned_provider=js.get("provider"),
                       response_id=js.get("id"), content=msg.get("content"), refusal=msg.get("refusal"),
                       reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")), finish_reason=ch.get("finish_reason"),
                       native_finish_reason=ch.get("native_finish_reason"), prompt_tokens=u.get("prompt_tokens"),
                       completion_tokens=u.get("completion_tokens"), reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                       cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), cost=u.get("cost"), worst_case_usd=str(w),
                       latency_ms=int(1000 * (time.time() - t0)), attempts=attempts, retries=len(attempts) - 1, missing=False)
            with self.lock:
                led = dict(call_id=cid, outcome="completed", cost=rec["cost"], retries=rec["retries"], timestamp=rec["timestamp"])
                if rec["cost"] is None:
                    self.provisional += w
                    led["provisional"] = str(w)
                else:
                    self.spent += X.dec(rec["cost"])
                led["committed"] = str(self.committed)
                self.append("calls.jsonl", rec)
                self.append("ledger.jsonl", led)
                self.done[cid] = rec
                problem = None
                if rec["returned_provider"] != r["provider_name"] or rec["returned_model"] not in (r["model"], r["slug"]):
                    problem = f"{cid}: returned {rec['returned_model']} / {rec['returned_provider']}"
                elif billing_anomaly(job, b, rec):
                    problem = f"{cid}: {billing_anomaly(job, b, rec)}"
                elif rec.get("reasoning_tokens") and job["kind"] in X.JUDGE_KINDS:
                    problem = f"{cid}: {rec['reasoning_tokens']} reasoning tokens on a judgment"
                if problem and self.stop_reason is None:
                    self.stop_reason = problem
            self.log(f"{dispatch_index:5} {cid} {rec['finish_reason']} ${rec['cost']} ct {rec['completion_tokens']} rt {rec['reasoning_tokens']} "
                     f"committed {self.committed:.4f}")
            return rec
        finally:
            with self.lock:
                self.inflight -= w


def run_stage(exp, stage, jobs, workers=1, cap=None, transport=None, sleep=None, log=print, gate=None):
    """Dispatch jobs (frozen order) not yet completed. gate(done) is called once after the first n jobs complete when gate=(n, fn)."""
    exp = Path(exp)
    kw = dict(log=log, transport=transport)
    if sleep is not None:
        kw["sleep"] = sleep
    st = Store(exp, stage, cap=cap, **kw)
    status_p = exp / "run_status.json"
    status = json.loads(status_p.read_text(encoding="utf-8")) if status_p.exists() else dict(tag=X.TAG, events=[])
    for j in jobs:
        cid = X.call_id(j)
        if cid in st.done and st.done[cid]["body_sha256"] != X.body_sha(X.request_body(j)):
            raise RuntimeError(f"resume mismatch for {cid}")
    todo = [j for j in jobs if X.call_id(j) not in st.done]
    gate_n, gate_fn = gate if gate else (None, None)
    gate_checked = gate_n is None or all(X.call_id(j) in st.done for j in jobs[:gate_n])
    if gate_n is not None and gate_checked:
        res = gate_fn(st.done)
        if not res["passed"]:
            st.stop_reason = "format check failed: " + "; ".join(res["problems"])
    pending = set()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        it = iter(todo)
        nxt = next(it, None)
        while (nxt is not None or pending) and True:
            while nxt is not None and len(pending) < workers and st.stop_reason is None:
                if gate_n is not None and not gate_checked and nxt["order"] > gate_n:
                    break
                w = X.worst_call_usd(nxt)
                if not st.reserve(w):
                    with st.lock:
                        if st.stop_reason is None:
                            st.stop_reason = f"{X.call_id(nxt)}: committed {st.committed} + in flight {st.inflight} + worst case {w} exceeds the ${st.cap} cap"
                    break
                pending.add(ex.submit(st.call, nxt, nxt["order"]))
                nxt = next(it, None)
            if not pending:
                if gate_n is not None and not gate_checked and st.stop_reason is None:
                    gate_checked = True
                    res = gate_fn(st.done)
                    write(exp / f"format_check_{stage}.json", res)
                    if not res["passed"]:
                        st.stop_reason = "format check failed: " + "; ".join(res["problems"])
                    else:
                        log(f"format check ({stage}) passed")
                    continue
                break
            done_f, pending = wait(pending, return_when=FIRST_COMPLETED)
            for f in done_f:
                f.result()
    completed = sum(X.call_id(j) in st.done for j in jobs)
    ev = dict(stage=f"{stage}:{'stop' if st.stop_reason else ('done' if completed == len(jobs) else 'incomplete')}", at=now(),
              committed=str(st.committed), completed=completed, of=len(jobs), outstanding=[j["id"] for j in jobs if X.call_id(j) not in st.done][:200])
    if st.stop_reason:
        ev["reason"] = st.stop_reason
    status["events"].append(ev)
    write(status_p, status)
    return ev, st

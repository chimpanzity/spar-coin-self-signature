"""Experiment 107 Stage A follow-up paid runner (the Stage A runner, adapted: allowlist prefix e107f|, 96-call blocks, cumulative cap).

Only rows in the frozen follow-up allowlist dispatch: before every attempt (first or retry) the row's ID and digest must be in the
frozen allowlist and its provider body must equal the frozen body digest. The 1,920 rows run in twenty 96-call blocks (two waves of
ten) in frozen order; a block finishes before the next starts (resume keeps block boundaries), with at most eight requests in flight.
The cap is the original $16 for all of Experiment 107 minus Stage A's committed spend. Each in-flight request reserves its worst case (1,000 prompt tokens x ceiling input price + 128 x ceiling output
price) atomically against the cap together with all billed and provisional spend. Unknown-billing attempts are held at worst case.
Technical failures are retried (at most 5 attempts); a substantive reply is never re-requested. Stops: the cap, a billing anomaly, a
wrong model or route, any reported reasoning tokens, a non-retryable rejection, a row outside the allowlist, or the early parse check
(no parseable reply among a model's first ten scheduled replies of a condition), missing provenance (no returned model or provider)
and a repeated provider response ID (replay). In-flight requests drain and are recorded. When the follow-up is complete the runner is
read-only: it sends nothing.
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
from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths_followup import design as F


def now():
    return datetime.now(timezone.utc).isoformat()


def jl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def write(p, obj):
    Path(p).write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8", newline="\n")


def billing_unknown(status):
    return status is None or status == 200 or status == 408 or status >= 500


def billing_anomaly(row, rec):
    ct, pt, cost = rec.get("completion_tokens"), rec.get("prompt_tokens"), rec.get("cost")
    if ct is not None and ct > X.MAX_TOKENS:
        return f"completion tokens {ct} exceed max_tokens {X.MAX_TOKENS}"
    if pt is not None and pt > X.PROMPT_BOUND:
        return f"prompt tokens {pt} exceed the bound {X.PROMPT_BOUND}"
    if cost is not None and pt is not None and ct is not None:
        lp = X.list_price_usd(row["model"], pt, ct)
        if X.dec(cost) > lp * X.BILLING_TOLERANCE + Decimal("0.000001"):
            return f"billed {cost} > ceiling list price {lp}"
    return None


class Store:
    def __init__(self, exp, approved, bodies, cap, transport=None, sleep=time.sleep, log=print):
        self.exp = Path(exp)
        self.raw = self.exp / "raw"
        self.raw.mkdir(parents=True, exist_ok=True)
        self.approved, self.bodies = approved, bodies
        self.transport = transport or HTTPTransport(timeout=600)
        self.sleep, self.log = sleep, log
        self.cap = min(X.CAP_USD, X.dec(cap))
        self.done = {r["id"]: r for r in jl(self.raw / "calls.jsonl")}
        self.spent = self.provisional = Decimal(0)
        for x in jl(self.raw / "ledger.jsonl"):
            self.spent += X.dec(x.get("cost"))
            self.provisional += X.dec(x.get("provisional"))
        self.inflight = Decimal(0)
        self.lock = threading.Lock()
        self.stop_reason = None
        self.sent = 0
        self.response_ids = {r.get("response_id") for r in self.done.values() if r.get("response_id")}

    @property
    def committed(self):
        return self.spent + self.provisional

    def append(self, name, rec):
        with open(self.raw / name, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")

    def guard(self, row, b):
        guard(row, self.approved)
        if self.bodies.get(row["id"]) != X.body_sha(b):
            raise ValueError(f"{row['id']}: provider body differs from the frozen body")

    def reserve(self, w):
        with self.lock:
            if self.stop_reason or self.committed + self.inflight + w > self.cap:
                return False
            self.inflight += w
            return True

    def call(self, row, block):
        b = X.request_body(row)
        sha, w, rid = X.body_sha(b), X.worst_call_usd(row), row["id"]
        attempts, js, last_code, t0, started_at = [], None, None, time.time(), now()
        try:
            for a in range(1, MAX_ATTEMPTS + 1):
                self.guard(row, b)
                ta = time.time()
                status, err, out = None, None, None
                with self.lock:
                    self.sent += 1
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
                        self.append("ledger.jsonl", dict(id=rid, outcome="attempt_billing_unknown", attempt=a, cost=None, provisional=str(w),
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
                rec = dict(id=rid, model=row["model"], block=block, timestamp=now(), body_sha256=sha, attempts=attempts, missing=True)
                with self.lock:
                    self.append("failures.jsonl", rec)
                    self.append("ledger.jsonl", dict(id=rid, outcome="failure", cost=None, committed=str(self.committed), timestamp=rec["timestamp"]))
                    if last_code is not None and last_code not in RETRY_CODES and self.stop_reason is None:
                        self.stop_reason = f"{rid}: non-retryable rejection {last_code}: {str(attempts[-1].get('error'))[:300]}"
                self.log(f"FAIL {rid} {attempts[-1] if attempts else ''}")
                return None
            ch = (js.get("choices") or [{}])[0]
            msg = ch.get("message") or {}
            u = js.get("usage") or {}
            r = X.ROUTES[row["model"]]
            rec = dict(id=rid, **F.parts(rid), dispatch_block=block, started_at=started_at, timestamp=now(), body_sha256=sha,
                       prompt_sha256=X.digest(row["prompt"]), requested_model=r["model"], requested_endpoint=r["endpoint"],
                       requested_reasoning=b["reasoning"], temperature=b["temperature"], max_tokens=b["max_tokens"], seed_sent="seed" in b,
                       returned_model=js.get("model"), returned_provider=js.get("provider"), response_id=js.get("id"),
                       content=msg.get("content"), refusal=msg.get("refusal"),
                       reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")), finish_reason=ch.get("finish_reason"),
                       native_finish_reason=ch.get("native_finish_reason"), prompt_tokens=u.get("prompt_tokens"),
                       completion_tokens=u.get("completion_tokens"), reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                       cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), cost=u.get("cost"), worst_case_usd=str(w),
                       latency_ms=int(1000 * (time.time() - t0)), attempts=attempts, retries=len(attempts) - 1, missing=False)
            with self.lock:
                led = dict(id=rid, outcome="completed", cost=rec["cost"], retries=rec["retries"], timestamp=rec["timestamp"])
                if rec["cost"] is None:
                    self.provisional += w
                    led["provisional"] = str(w)
                else:
                    self.spent += X.dec(rec["cost"])
                led["committed"] = str(self.committed)
                self.append("calls.jsonl", rec)
                self.append("ledger.jsonl", led)
                self.done[rid] = rec
                prev_ids = set(self.response_ids)
                problem = None
                if not rec["returned_provider"] or not rec["returned_model"]:
                    problem = f"{rid}: missing provenance (model {rec['returned_model']!r}, provider {rec['returned_provider']!r})"
                elif rec["response_id"] and rec["response_id"] in prev_ids:
                    problem = f"{rid}: repeated provider response ID {rec['response_id']} (possible replay)"
                elif rec["returned_provider"] != r["provider_name"] or rec["returned_model"] not in (r["model"], r["slug"]):
                    problem = f"{rid}: returned {rec['returned_model']} / {rec['returned_provider']}"
                elif billing_anomaly(row, rec):
                    problem = f"{rid}: {billing_anomaly(row, rec)}"
                elif rec.get("reasoning_tokens") or rec["reasoning_present"]:
                    problem = f"{rid}: reasoning reported ({rec.get('reasoning_tokens')} tokens) with reasoning effort none"
                if rec["response_id"]:
                    self.response_ids.add(rec["response_id"])
                if problem and self.stop_reason is None:
                    self.stop_reason = problem
            self.log(f"{block:2} {rid} {rec['finish_reason']} ${rec['cost']} ct {rec['completion_tokens']} committed {self.committed:.4f}")
            return rec
        finally:
            with self.lock:
                self.inflight -= w


def guard(row, approved):
    """Enforce before every paid dispatch or retry: a frozen follow-up ID with an unchanged row."""
    if not row["id"].startswith("e107f|") or approved.get(row["id"]) != X.digest(row):
        raise ValueError("Outside the frozen follow-up or changed row")


def early_check(rows, done, b, checked, stim):
    """For each model and condition whose first ten scheduled replies are all complete and not yet checked: at least one must parse."""
    probs = []
    first = {}
    for r in rows:
        p = F.parts(r["id"])
        first.setdefault((p["model"], p["cond"]), [])
        if len(first[(p["model"], p["cond"])]) < 10:
            first[(p["model"], p["cond"])].append(r)
    for k, rs in sorted(first.items()):
        if k in checked or not all(r["id"] in done for r in rs):
            continue
        ok = sum(X.parse(done[r["id"]], 5, F.menu_for(stim, b, F.parts(r["id"])["menu"], int(k[1][0])))[0] is not None for r in rs)
        checked[k] = dict(model=k[0], cond=k[1], parseable=ok, of=len(rs))
        if ok == 0:
            probs.append(f"model {k[0]} condition {k[1]}: none of its first ten scheduled replies parses")
    return probs


def run(exp, rows, approved, bodies, cap, stim, workers=F.WORKERS, transport=None, sleep=None, log=print, b=None):
    exp = Path(exp)
    b = b or X.bank()
    status_p = exp / "run_status.json"
    status = json.loads(status_p.read_text(encoding="utf-8")) if status_p.exists() else dict(tag=F.TAG, events=[], early_check={})
    kw = dict(log=log, transport=transport)
    if sleep is not None:
        kw["sleep"] = sleep
    st = Store(exp, approved, bodies, cap, **kw)
    for r in rows:
        guard(r, approved)
        if r["id"] in st.done and st.done[r["id"]]["body_sha256"] != bodies[r["id"]]:
            raise RuntimeError(f"resume mismatch for {r['id']}")
    if all(r["id"] in st.done for r in rows):
        ev = dict(stage="followup:complete (read-only; nothing sent)", at=now(), committed=str(st.committed), completed=len(rows), of=len(rows), sent=0)
        status["events"].append(ev)
        write(status_p, status)
        return ev, st
    checked = {tuple(k.split("|")): v for k, v in status.get("early_check", {}).items()}
    probs = early_check(rows, st.done, b, checked, stim)
    if probs:
        st.stop_reason = "early parse check: " + "; ".join(probs)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for k in range(0, len(rows), F.BLOCK):
            if st.stop_reason:
                break
            block = k // F.BLOCK + 1
            todo = [r for r in rows[k:k + F.BLOCK] if r["id"] not in st.done]
            pending, it = set(), iter(todo)
            nxt = next(it, None)
            while nxt is not None or pending:
                while nxt is not None and len(pending) < workers and st.stop_reason is None:
                    w = X.worst_call_usd(nxt)
                    if not st.reserve(w):
                        with st.lock:
                            if st.stop_reason is None:
                                st.stop_reason = f"{nxt['id']}: committed {st.committed} + in flight {st.inflight} + worst case {w} exceeds the ${st.cap} cap"
                        break
                    pending.add(ex.submit(st.call, nxt, block))
                    nxt = next(it, None)
                if not pending:
                    break
                done_f, pending = wait(pending, return_when=FIRST_COMPLETED)
                for f in done_f:
                    try:
                        f.result()
                    except ValueError as e:  # guard refusal
                        with st.lock:
                            st.stop_reason = st.stop_reason or f"guard: {e}"
            if st.stop_reason is None:
                probs = early_check(rows, st.done, b, checked, stim)
                if probs:
                    st.stop_reason = "early parse check: " + "; ".join(probs)
            log(f"block {block} finished; committed {st.committed:.4f}")
    completed = sum(r["id"] in st.done for r in rows)
    ev = dict(stage=f"followup:{'stop' if st.stop_reason else ('done' if completed == len(rows) else 'incomplete')}", at=now(),
              committed=str(st.committed), completed=completed, of=len(rows), sent=st.sent,
              outstanding=[r["id"] for r in rows if r["id"] not in st.done][:200])
    if st.stop_reason:
        ev["reason"] = st.stop_reason
    status["events"].append(ev)
    status["early_check"] = {f"{k[0]}|{k[1]}": v for k, v in checked.items()}
    write(status_p, status)
    return ev, st

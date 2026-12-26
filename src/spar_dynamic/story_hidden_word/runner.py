"""Experiment 105 paid run (Exp103 runner, adapted): 351 sequential single-message calls in the frozen order, with the format check after the first nine.

Accounting (as Exp90-101): committed = billed + provisional, where an attempt whose billing is unknown is held at that call's worst case
(1,000 prompt + 512 completion tokens at the endpoint's ceiling price). A call starts only if the $1 cap minus committed covers its worst
case. Transport and rate-limit failures are retried (gap_probe RETRY_CODES, at most 5 attempts); a substantive reply is never re-requested.
HTTP 402 or any other non-retryable rejection, a route mismatch, a billing anomaly or reported reasoning tokens on a forecast (generation
calls only log them) stops the run and records the outstanding IDs.
Resume skips a completed ID only if its saved body SHA-256 equals the scheduled body's; completed IDs are never re-sent.

Format check (handoff 105): the first nine calls (opening 01, all three models) must all complete on the pinned routes and finish normally,
the regenerations must be usable continuations, and each model must give at least one valid forecast. No accuracy is inspected.
"""

from __future__ import annotations

import json
import time
import urllib.error
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

from spar_dynamic.gap_probe.openrouter import MAX_ATTEMPTS, RETRY_CODES, HTTPTransport
from spar_dynamic.story_hidden_word import design as D

FORMAT_CHECK_N = 9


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
    """An attempt without a completed response may have been billed unless refused with a 4xx other than 408."""
    return status is None or status == 200 or status == 408 or status >= 500


def billing_anomaly(m, rec):
    ct, pt, cost = rec.get("completion_tokens"), rec.get("prompt_tokens"), rec.get("cost")
    if ct is not None and ct > D.MAX_TOKENS:
        return f"completion tokens {ct} exceed max_tokens {D.MAX_TOKENS}"
    if cost is not None and pt is not None and ct is not None:
        lp = D.list_price_usd(m, pt, ct)
        if D.dec(cost) > lp * D.BILLING_TOLERANCE + Decimal("0.000001"):
            return f"billed {cost} > ceiling list price {lp} for {pt} prompt + {ct} completion tokens"
    if cost is not None and D.dec(cost) > D.worst_call_usd(m):
        return f"billed {cost} above the call's worst case"
    return None


class Store:
    def __init__(self, exp, cap=None, transport=None, sleep=time.sleep, log=print):
        self.raw = Path(exp) / "raw"
        self.raw.mkdir(parents=True, exist_ok=True)
        self.transport = transport or HTTPTransport(timeout=600)
        self.sleep, self.log = sleep, log
        self.cap = D.CAP_USD if cap is None else D.dec(cap)
        self.done = {r["call_id"]: r for r in jl(self.raw / "calls.jsonl")}
        led = jl(self.raw / "ledger.jsonl")
        self.spent = sum((D.dec(x.get("cost")) for x in led), Decimal(0))
        self.provisional = sum((D.dec(x.get("provisional")) for x in led), Decimal(0))

    @property
    def committed(self):
        return self.spent + self.provisional

    def append(self, name, rec):
        with open(self.raw / name, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")

    def call(self, job):
        b, cid, m = D.body(job), D.call_id(job), job["model"]
        sha = D.body_sha(b)
        if cid in self.done:
            if self.done[cid]["body_sha256"] != sha:
                raise RuntimeError(f"resume mismatch for {cid}")
            return self.done[cid]
        w = D.worst_call_usd(m)
        attempts, js, last_code, t0, started_at = [], None, None, time.time(), now()
        for a in range(1, MAX_ATTEMPTS + 1):
            if self.committed + w > self.cap:
                if a == 1:
                    raise StopRun(f"{cid}: committed {self.committed} + worst case {w} exceeds the ${self.cap} cap")
                attempts.append(dict(attempt=a, status=None, error="retry not started: worst case exceeds the cap", started=False))
                break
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
                self.provisional += w
                self.append("ledger.jsonl", dict(call_id=cid, outcome="attempt_billing_unknown", attempt=a, cost=None, provisional=str(w),
                                                 committed=str(self.committed), timestamp=now()))
            if not (code is None or code in RETRY_CODES):
                break
            self.sleep(2 ** a)
        if js is None:
            rec = dict(call_id=cid, id=job["id"], model=m, kind=job["kind"], timestamp=now(), body_sha256=sha, attempts=attempts, missing=True)
            self.append("failures.jsonl", rec)
            self.append("ledger.jsonl", dict(call_id=cid, outcome="failure", cost=None, committed=str(self.committed), timestamp=rec["timestamp"]))
            self.log(f"FAIL {cid} {attempts[-1] if attempts else ''}")
            if last_code is not None and last_code not in RETRY_CODES:
                raise StopRun(f"{cid}: non-retryable rejection {last_code}: {str(attempts[-1].get('error'))[:300]}")
            return None
        ch = (js.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        u = js.get("usage") or {}
        r = D.MODELS[m]
        rec = dict(call_id=cid, id=job["id"], stem_id=job["stem_id"], model=m, kind=job["kind"], started_at=started_at, timestamp=now(),
                   body_sha256=sha, prompt_sha256=job["prompt_sha256"], requested_model=r["model"], requested_endpoint=r["endpoint"],
                   requested_reasoning=b["reasoning"], temperature=b["temperature"], max_tokens=b["max_tokens"],
                   returned_model=js.get("model"), returned_provider=js.get("provider"), response_id=js.get("id"),
                   content=msg.get("content"), refusal=msg.get("refusal"),
                   reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")),
                   finish_reason=ch.get("finish_reason"), native_finish_reason=ch.get("native_finish_reason"),
                   prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                   reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                   cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), cost=u.get("cost"),
                   worst_case_usd=str(w), latency_ms=int(1000 * (time.time() - t0)), attempts=attempts, retries=len(attempts) - 1, missing=False)
        led = dict(call_id=cid, outcome="completed", cost=rec["cost"], retries=rec["retries"], timestamp=rec["timestamp"])
        if rec["cost"] is None:
            self.provisional += w
            led["provisional"] = str(w)
        else:
            self.spent += D.dec(rec["cost"])
        led["committed"] = str(self.committed)
        self.append("calls.jsonl", rec)
        self.append("ledger.jsonl", led)
        self.done[cid] = rec
        self.log(f"{job['order']:3} {cid} finish {rec['finish_reason']} ${rec['cost']} (ct {rec['completion_tokens']}, rt {rec['reasoning_tokens']}) "
                 f"committed {self.committed:.4f}")
        if rec["returned_provider"] != r["provider_name"] or rec["returned_model"] not in (r["model"], r["slug"]):
            raise StopRun(f"{cid}: returned {rec['returned_model']} / {rec['returned_provider']}")
        anomaly = billing_anomaly(m, rec)
        if anomaly:
            raise StopRun(f"{cid}: {anomaly}")
        if rec.get("reasoning_tokens") and job["kind"] not in D.GENERATION_KINDS:
            raise StopRun(f"{cid}: {rec['reasoning_tokens']} reasoning tokens reported on a forecast")
        return rec


def format_check(jobs, done, bank=None):
    """Routing, completion, usable regenerations and format of the first nine calls only; no scoring."""
    bank = bank or D.D103.bank()
    first = jobs[:FORMAT_CHECK_N]
    problems = []
    for j in first:
        rec = done.get(D.call_id(j))
        if rec is None:
            problems.append(f"{j['id']}: missing")
            continue
        if rec.get("finish_reason") != "stop":
            problems.append(f"{j['id']}: finish_reason {rec.get('finish_reason')}")
        if j["kind"] == "regenerate":
            s = D.continuation_status(rec, bank[j["stem_id"]])
            if s != "ok":
                problems.append(f"{j['id']}: regeneration {s}")
    for m in D.MODELS:
        if not any(D.valid_forecast(done.get(D.call_id(j))) for j in first if j["model"] == m and j["kind"] != "regenerate"):
            problems.append(f"{m}: no valid forecast")
    return dict(passed=not problems, problems=problems,
                reasoning_tokens={j["id"]: (done.get(D.call_id(j)) or {}).get("reasoning_tokens") for j in first})


def run(exp=None, transport=None, sleep=None, log=print, cap=None, jobs=None, bank=None):
    exp = Path(exp or D.EXP)
    jobs = jobs or D.schedule()
    status_p = exp / "run_status.json"
    status = json.loads(status_p.read_text(encoding="utf-8")) if status_p.exists() else dict(tag=D.TAG, events=[])
    kw = dict(log=log, transport=transport)
    if sleep is not None:
        kw["sleep"] = sleep
    st = Store(exp, cap=cap, **kw)

    def mark(stage, **k):
        status["events"].append(dict(stage=stage, at=now(), committed=str(st.committed), **k))
        write(status_p, status)
        return status

    try:
        for j in jobs:
            st.call(j)
            if j["order"] == FORMAT_CHECK_N:
                fc = format_check(jobs, st.done, bank)
                write(exp / "format_check.json", fc)
                if not fc["passed"]:
                    raise StopRun("format check failed: " + "; ".join(fc["problems"]))
                log("format check passed")
    except StopRun as e:
        return mark("stop", reason=str(e), completed=sum(D.call_id(j) in st.done for j in jobs),
                    outstanding=[j["id"] for j in jobs if D.call_id(j) not in st.done])
    return mark("done", completed=sum(D.call_id(j) in st.done for j in jobs),
                outstanding=[j["id"] for j in jobs if D.call_id(j) not in st.done])

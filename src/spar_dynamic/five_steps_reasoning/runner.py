"""Experiment 114 paid runner (the Exp113 runner, copied in isolation and adapted for reasoning arms).

Changes from Exp113: request bodies are the archived Exp111 F_hidden bodies with only reasoning and max_tokens changed (design.body_of);
the worst-case reservation per attempt is 1,000 prompt tokens plus the row's full ceiling L at the route's ceiling prices; the HTTP timeout
is 1,800 s; reported reasoning is a hard stop only in the Off arm (manipulation-integrity error) and is expected in High; returned
reasoning text is never written to the public raw records: it goes to <exp>/private/reasoning.jsonl (gitignored), linked by row and
response ID. Smoke and main have separate folders (raw/smoke, raw/main), each with its own calls.jsonl and ledger.jsonl; the $60 cap
counts every ledger of the experiment together, plus in-flight reservations.

Kept from Exp113: only rows in the frozen allowlist dispatch, each attempt re-checked (row digest and provider body digest); another
protocol, duplicate, extra or missing jobs and foreign raw records are refused; blocks drain in frozen order with at most eight requests in
flight; technical failures are retried (at most 5 attempts) under the ledger's unknown-billing rules; a substantive reply (including a
wrong, malformed, refused or length-stopped one) is never re-requested; hard stops on the cap, a billing anomaly, a wrong model or route,
missing provenance, a repeated provider response ID or a non-retryable rejection; a stop persists as a halt in run_status.json until
cleared with a recorded reason; a complete stage is read-only. Non-accuracy quality monitoring after each block (design constants): a
model x task x arm cell with >= 20 completed rows below 90% label-tolerant valid, 3 or more length stops in a cell, or (main only) a High
cell with >= 20 completed rows of which fewer than half report reasoning tokens. Every length stop is logged as an alert. Scores are never
computed here.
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
from spar_dynamic.five_steps_reasoning import design as C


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
    if ct is not None and ct > int(row["L"]):
        return f"completion tokens {ct} exceed max_tokens {row['L']}"
    if pt is not None and pt > C.PROMPT_BOUND:
        return f"prompt tokens {pt} exceed the bound {C.PROMPT_BOUND}"
    if cost is not None and pt is not None and ct is not None:
        lp = X.list_price_usd(row["model"], pt, ct)
        if X.dec(cost) > lp * X.BILLING_TOLERANCE + Decimal("0.000001"):
            return f"billed {cost} > ceiling list price {lp}"
    return None


def committed_all(exp):
    """Settled + unknown-billing reservations across every ledger of the experiment (smoke and main)."""
    tot = Decimal(0)
    for p in sorted((Path(exp) / "raw").glob("*/ledger.jsonl")):
        for x in jl(p):
            tot += X.dec(x.get("cost")) + X.dec(x.get("provisional"))
    return tot


def reasoning_of(msg):
    """(text or None, detail types) of the provider-returned reasoning, kept separate from the final content."""
    txt = msg.get("reasoning")
    det = msg.get("reasoning_details") or []
    types = sorted({d.get("type", "?") for d in det if isinstance(d, dict)})
    if not txt and det:
        parts = [d.get("text") or d.get("summary") for d in det if isinstance(d, dict) and (d.get("text") or d.get("summary"))]
        txt = "\n".join(parts) if parts else None
    return txt, types


class Store:
    def __init__(self, exp, sub, approved, bodies, cap, transport=None, sleep=time.sleep, log=print):
        self.exp = Path(exp)
        self.raw = self.exp / "raw" / sub
        self.raw.mkdir(parents=True, exist_ok=True)
        self.private = self.exp / "private"
        self.approved, self.bodies = approved, bodies
        self.src = C.source_bodies()
        self.transport = transport or HTTPTransport(timeout=C.TIMEOUT_S)
        self.sleep, self.log = sleep, log
        self.cap = min(C.CAP_USD, X.dec(cap))  # never above the $60 approved for 114
        self.done = {r["id"]: r for r in jl(self.raw / "calls.jsonl")}
        self.base = committed_all(self.exp)
        self.spent = self.provisional = Decimal(0)
        self.inflight = Decimal(0)
        self.lock = threading.Lock()
        self.stop_reason = None
        self.alerts = []
        self.sent = 0
        self.response_ids = set()
        for p in (self.exp / "raw").glob("*/calls.jsonl"):
            self.response_ids |= {r.get("response_id") for r in jl(p) if r.get("response_id")}

    @property
    def committed(self):
        return self.base + self.spent + self.provisional

    def append(self, name, rec, folder=None):
        d = folder or self.raw
        d.mkdir(parents=True, exist_ok=True)
        with open(d / name, "a", encoding="utf-8", newline="\n") as f:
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
        b = C.body_of(row, self.src)
        sha, w, rid = X.body_sha(b), C.worst_call_usd(row), row["id"]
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
                except ValueError as e:   # deviation 1 (2026-12-30): an unparseable response body (e.g. keep-alive whitespace, then a cut
                    err = "invalid JSON body: " + repr(e)[:280]   # connection) is a transport failure: billing unknown, held, retried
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
            rtxt, rtypes = reasoning_of(msg)
            rtok = (u.get("completion_tokens_details") or {}).get("reasoning_tokens")
            rec = dict(id=rid, kind=row["kind"], task=row["task"], **{k: row.get(k) for k in ("ends", "cues", "model", "arm", "L", "temp", "block", "source_id")},
                       dispatch_block=block, started_at=started_at, timestamp=now(), body_sha256=sha, prompt_sha256=X.digest(row["prompt"]),
                       requested_model=r["model"], requested_endpoint=r["endpoint"], requested_reasoning=b["reasoning"],
                       temperature=b["temperature"], max_tokens=b["max_tokens"], seed_sent="seed" in b,
                       returned_model=js.get("model"), returned_provider=js.get("provider"), response_id=js.get("id"),
                       content=msg.get("content"), refusal=msg.get("refusal"),
                       reasoning_present=bool(rtxt or msg.get("reasoning_details")), reasoning_chars=len(rtxt) if rtxt else 0,
                       reasoning_detail_types=rtypes, finish_reason=ch.get("finish_reason"), native_finish_reason=ch.get("native_finish_reason"),
                       prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"), reasoning_tokens=rtok,
                       reasoning_tokens_reported="reasoning_tokens" in (u.get("completion_tokens_details") or {}),
                       cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), cost=u.get("cost"), worst_case_usd=str(w),
                       latency_ms=int(1000 * (time.time() - t0)), attempts=attempts, retries=len(attempts) - 1, missing=False)
            with self.lock:
                if rtxt or msg.get("reasoning_details"):
                    self.append("reasoning.jsonl", dict(id=rid, response_id=rec["response_id"], arm=row["arm"], model=row["model"], task=row["task"],
                                                        reasoning=rtxt, reasoning_details=msg.get("reasoning_details"), detail_types=rtypes,
                                                        timestamp=rec["timestamp"]), folder=self.private)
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
                elif row["arm"] == "off" and (rtok or rec["reasoning_present"]):
                    problem = f"{rid}: reasoning reported in the Off arm ({rtok} tokens, text {rec['reasoning_chars']} chars): manipulation-integrity error"
                if rec["finish_reason"] == "length":
                    self.alerts.append(f"length stop {rid} (completion {rec['completion_tokens']} of {row['L']})")
                    self.log(f"ALERT length stop {rid} completion {rec['completion_tokens']} of {row['L']}")
                if rec["response_id"]:
                    self.response_ids.add(rec["response_id"])
                if problem and self.stop_reason is None:
                    self.stop_reason = problem
            self.log(f"{block:2} {rid} {rec['finish_reason']} ${rec['cost']} ct {rec['completion_tokens']} rt {rtok} {rec['latency_ms']}ms committed {self.committed:.4f}")
            return rec
        finally:
            with self.lock:
                self.inflight -= w


def guard(row, approved):
    """Enforce before every paid dispatch or retry: a frozen 114 ID with an unchanged row."""
    if not row["id"].startswith(C.PREFIX) or approved.get(row["id"]) != X.digest(row):
        raise ValueError("Outside the frozen 114 schedule or changed row")


def groups(rows):
    out, seen = [], set()
    for r in rows:
        k = r["block"]
        if not out or out[-1][0] != k:
            if k in seen:
                raise RuntimeError(f"block {k} is not contiguous in the frozen order")
            seen.add(k)
            out.append((k, []))
        out[-1][1].append(r)
    return out


def quality_check(rows, done, main):
    """Non-accuracy monitoring over the completed rows so far (parser status, finish reason and reasoning usage only)."""
    cells = {}
    for r in rows:
        rec = done.get(r["id"])
        if rec is None:
            continue
        x = cells.setdefault(C.quality_cell(r), dict(done=0, ok=0, length=0, rt=0))
        x["done"] += 1
        x["ok"] += C.status(rec, r)["tol_status"] == "ok"
        x["length"] += rec.get("finish_reason") == "length"
        x["rt"] += bool(rec.get("reasoning_tokens"))
    probs = []
    for cell, x in sorted(cells.items()):
        name = "/".join(cell)
        if x["done"] >= C.MIN_DONE_FOR_VALID and x["ok"] / x["done"] < C.MIN_VALID:
            probs.append(f"{name}: {x['ok']}/{x['done']} label-tolerant valid (< {C.MIN_VALID:.0%})")
        if x["length"] >= C.MAX_LENGTH_STOPS:
            probs.append(f"{name}: {x['length']} length stops")
        if main and cell[2] == "high" and x["done"] >= C.MIN_DONE_FOR_VALID and x["rt"] / x["done"] < C.MIN_REASONING_SHARE:
            probs.append(f"{name}: only {x['rt']}/{x['done']} High replies report reasoning tokens")
    return probs


def preflight(rows, approved, bodies, tag):
    if tag != C.TAG:
        raise ValueError(f"manifest protocol {tag!r} is not {C.TAG}")
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate jobs in the schedule")
    if set(ids) != set(approved) or set(ids) != set(bodies):
        raise ValueError(f"schedule differs from the frozen allowlist ({len(set(ids) - set(approved))} extra, {len(set(approved) - set(ids))} missing)")
    for r in rows:
        guard(r, approved)


def run(exp, sub, rows, approved, bodies, cap, tag, known, label, workers=C.WORKERS, transport=None, sleep=None, log=print,
        clear_halt=None, main=False):
    """Send `rows` (a frozen stage or a whole-task subset of it) into raw/<sub>. known: every frozen job ID of that manifest."""
    exp = Path(exp)
    status_p = exp / "run_status.json"
    status = json.loads(status_p.read_text(encoding="utf-8")) if status_p.exists() else dict(tag=C.TAG, events=[], halt=None)
    if status.get("tag") != C.TAG:
        raise RuntimeError(f"run_status.json belongs to {status.get('tag')!r}")
    if status.get("halt"):
        if not clear_halt:
            raise RuntimeError(f"halted: {status['halt']}; clear explicitly with a recorded reason before resuming")
        status["events"].append(dict(stage=f"114:{label}:halt cleared", at=now(), halt=status["halt"], reason=clear_halt))
        status["halt"] = None
    kw = dict(log=log, transport=transport)
    if sleep is not None:
        kw["sleep"] = sleep
    preflight(rows, approved, bodies, tag)     # approved/bodies: exactly the frozen IDs of this stage or task subset
    gs = groups(rows)
    st = Store(exp, sub, approved, bodies, cap, **kw)
    extra = set(st.done) - set(known)
    if extra:
        raise RuntimeError(f"raw/{sub}/calls.jsonl holds {len(extra)} records outside the frozen manifest")
    for r in rows:
        if r["id"] in st.done and st.done[r["id"]]["body_sha256"] != bodies[r["id"]]:
            raise RuntimeError(f"resume mismatch for {r['id']}")
    if all(r["id"] in st.done for r in rows):
        ev = dict(stage=f"114:{label}:complete (read-only; nothing sent)", at=now(), committed=str(st.committed), completed=len(rows), of=len(rows), sent=0)
        status["events"].append(ev)
        write(status_p, status)
        return ev, st
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for gi, (key, block_rows) in enumerate(gs, 1):
            if st.stop_reason is None:
                probs = quality_check(rows, st.done, main)
                if probs:
                    st.stop_reason = "quality check: " + "; ".join(probs)
            if st.stop_reason:
                break
            todo = [r for r in block_rows if r["id"] not in st.done]
            pending, it = set(), iter(todo)
            nxt = next(it, None)
            while nxt is not None or pending:
                while nxt is not None and len(pending) < workers and st.stop_reason is None:
                    w = C.worst_call_usd(nxt)
                    if not st.reserve(w):
                        with st.lock:
                            if st.stop_reason is None:
                                st.stop_reason = f"{nxt['id']}: committed {st.committed} + in flight {st.inflight} + worst case {w} exceeds the ${st.cap} cap"
                        break
                    pending.add(ex.submit(st.call, nxt, key))
                    nxt = next(it, None)
                if not pending:
                    break
                done_f, pending = wait(pending, return_when=FIRST_COMPLETED)
                for f in done_f:
                    try:
                        f.result()
                    except ValueError as e:
                        with st.lock:
                            st.stop_reason = st.stop_reason or f"guard: {e}"
            log(f"{label} block {gi}/{len(gs)} ({key}) finished; committed {st.committed:.4f}")
        if st.stop_reason is None:
            probs = quality_check(rows, st.done, main)
            if probs:
                st.stop_reason = "quality check: " + "; ".join(probs)
    completed = sum(r["id"] in st.done for r in rows)
    ev = dict(stage=f"114:{label}:{'stop' if st.stop_reason else ('done' if completed == len(rows) else 'incomplete')}", at=now(),
              committed=str(st.committed), completed=completed, of=len(rows), sent=st.sent, alerts=st.alerts,
              outstanding=[r["id"] for r in rows if r["id"] not in st.done][:200])
    if st.stop_reason:
        ev["reason"] = st.stop_reason
        status["halt"] = dict(stage=label, reason=st.stop_reason, at=ev["at"])
    status["events"].append(ev)
    write(status_p, status)
    return ev, st

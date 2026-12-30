"""Experiment 112B paid runner (the 112A runner, copied in isolation; only the labels, the package and the cap change: $3 of new 112B
spend, approved by Chris on 2026-12-29). Only Stages 2 and 3 (e112b| IDs) are in the allowlist passed by __main__, and the guard refuses
anything else; Stage 1 (e112| IDs) is imported, never sent. Original block numbers are kept, so blocks hold the dice rows of the original blocks).

Only rows in the frozen allowlist of the stage being run dispatch: before every attempt (first or retry) the row's ID and digest must be
in that allowlist and its provider body must equal the frozen body digest. The run refuses another protocol, duplicate, extra or missing
jobs, rows outside the allowlist, and raw records that belong to no frozen manifest. Rows run in frozen order, grouped by block; each
block drains before the next starts, with at most eight requests in flight. All stages share raw/calls.jsonl and raw/ledger.jsonl, so
the cap counts every settled cost, unknown bill and in-flight reservation of 112B across stages and resumes. Each attempt reserves its
worst case (1,000 prompt tokens x ceiling input price + 128 x ceiling output price) atomically. Unknown-billing attempts are held at worst
case. Technical failures are retried (at most 5 attempts); a substantive reply is never re-requested. Stops: the cap, a billing anomaly,
a wrong model or route, any reported reasoning tokens, a non-retryable rejection, a row outside the allowlist, missing provenance, a
repeated provider response ID, or a quality check (parser status only, never accuracy): once eight blocks of the stage are done, every
task x model (Stage 1) or task x model x direction (Stages 2 and 3) cell needs a valid reply among its jobs so far; a cell first scheduled later
is checked once its jobs are done. A stop is persisted in run_status.json as a halt: a later run refuses to resume until the halt is
cleared explicitly with a recorded reason. When a stage is complete the runner is read-only for it: it sends nothing. Scores are never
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
from spar_dynamic.own_tune_dice_b import design as C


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
        self.cap = min(C.CAP_USD, X.dec(cap))  # never above the $3 approved for 112B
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
            rec = dict(id=rid, task=row["task"], **{k: row.get(k) for k in ("dir", "ctx", "model", "cond", "rep", "temp", "half", "split", "block")}, stage=row["stage"], dispatch_block=block, started_at=started_at, timestamp=now(), body_sha256=sha,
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


DISPATCH = None


def dispatch_ids():
    """The 3,786 Stage 2 and 3 dice IDs: the only rows 112B may ever send (Stage 1 is imported; places is out of scope)."""
    global DISPATCH
    if DISPATCH is None:
        DISPATCH = frozenset(r["id"] for r in C.dispatchable())
    return DISPATCH


def guard(row, approved):
    """Enforce before every paid dispatch or retry: a frozen 112B ID with an unchanged row, a dice row of Stage 2 or 3."""
    if not row["id"].startswith(C.PREFIX) or approved.get(row["id"]) != X.digest(row):
        raise ValueError("Outside the frozen 112B schedule or changed row")
    if row["id"] not in dispatch_ids() or row.get("stage") not in (2, 3) or row.get("task") != "dice":
        raise ValueError(f"{row['id']}: not a dispatchable 112B row (only dice Stages 2 and 3 may be sent)")


def groups(rows):
    """Consecutive block groups in frozen order; a block may not recur after another block."""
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


def status_of(rec, row, stage):
    return C.status(rec, row)[1]


def quality_check(stage, gs, done, checked, upto):
    """Once eight blocks of this stage are done, every task x model (Stage 1) or task x model x direction (Stages 2 and 3) cell needs a valid
    reply among its jobs so far; a cell first scheduled later is checked once its jobs are done. Reads parser status only. Failed checks
    are not recorded, so a resumed run checks again."""
    probs, cells = [], {}
    for key, rs in gs[:upto]:
        for r in rs:
            cell = C.quality_cell(stage, r)
            x = cells.setdefault(cell, dict(of=0, done=0, compliant=0, reasons={}))
            x["of"] += 1
            rec = done.get(r["id"])
            if rec is None:
                continue
            st = status_of(rec, r, stage)
            x["done"] += 1
            x["compliant"] += st == "ok"
            x["reasons"][st] = x["reasons"].get(st, 0) + 1
    new = {}
    for cell, x in sorted(cells.items()):
        key = f"{stage}|" + "|".join(cell)
        if key in checked or x["done"] < x["of"] or upto < C.QUALITY_BLOCKS:
            continue
        if x["compliant"] == 0:
            probs.append(f"stage {stage} {'/'.join(cell)}: no valid reply among {x['of']} {x['reasons']}")
        else:
            new[key] = x
    if not probs:
        checked.update(new)
    return probs


def preflight(rows, approved, bodies, tag):
    """Refuse another protocol, duplicate jobs, extra or missing jobs, and any row outside the frozen allowlist, before any request."""
    if tag != C.TAG:
        raise ValueError(f"manifest protocol {tag!r} is not {C.TAG}")
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate jobs in the schedule")
    if set(ids) != set(approved) or set(ids) != set(bodies):
        raise ValueError(f"schedule differs from the frozen allowlist ({len(set(ids) - set(approved))} extra, {len(set(approved) - set(ids))} missing)")
    for r in rows:
        guard(r, approved)


def run(exp, rows, approved, bodies, cap, tag, stage, known, workers=C.WORKERS, transport=None, sleep=None, log=print,
        clear_halt=None, final_check=True):
    """known: every frozen job ID of 112B (all three stages, frozen together). clear_halt: a reason string, recorded, to lift a halt."""
    exp = Path(exp)
    status_p = exp / "run_status.json"
    status = json.loads(status_p.read_text(encoding="utf-8")) if status_p.exists() else dict(tag=C.TAG, events=[], quality={}, halt=None)
    if status.get("tag") != C.TAG:
        raise RuntimeError(f"run_status.json belongs to {status.get('tag')!r}")
    if status.get("halt"):
        if not clear_halt:
            raise RuntimeError(f"halted: {status['halt']}; clear explicitly with a recorded reason before resuming")
        status["events"].append(dict(stage=f"112B:stage{stage}:halt cleared", at=now(), halt=status["halt"], reason=clear_halt))
        status["halt"] = None
    kw = dict(log=log, transport=transport)
    if sleep is not None:
        kw["sleep"] = sleep
    preflight(rows, approved, bodies, tag)
    gs = groups(rows)
    st = Store(exp, approved, bodies, cap, **kw)
    extra = set(st.done) - set(known)
    if extra:
        raise RuntimeError(f"raw/calls.jsonl holds {len(extra)} records outside the frozen manifests")
    for r in rows:
        if r["id"] in st.done and st.done[r["id"]]["body_sha256"] != bodies[r["id"]]:
            raise RuntimeError(f"resume mismatch for {r['id']}")
    if all(r["id"] in st.done for r in rows):
        ev = dict(stage=f"112B:stage{stage}:complete (read-only; nothing sent)", at=now(), committed=str(st.committed), completed=len(rows), of=len(rows), sent=0)
        status["events"].append(ev)
        write(status_p, status)
        return ev, st
    checked = dict(status.get("quality", {}))
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for gi, (key, block_rows) in enumerate(gs, 1):
            if st.stop_reason is None:
                probs = quality_check(stage, gs, st.done, checked, gi - 1)
                if probs:
                    st.stop_reason = "quality check: " + "; ".join(probs)
            if st.stop_reason:
                break
            todo = [r for r in block_rows if r["id"] not in st.done]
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
                    pending.add(ex.submit(st.call, nxt, gi))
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
            log(f"stage {stage} block {gi}/{len(gs)} {key} finished; committed {st.committed:.4f}")
        if st.stop_reason is None and final_check:
            probs = quality_check(stage, gs, st.done, checked, len(gs))
            if probs:
                st.stop_reason = "quality check: " + "; ".join(probs)
    completed = sum(r["id"] in st.done for r in rows)
    ev = dict(stage=f"112B:stage{stage}:{'stop' if st.stop_reason else ('done' if completed == len(rows) else 'incomplete')}", at=now(),
              committed=str(st.committed), completed=completed, of=len(rows), sent=st.sent,
              outstanding=[r["id"] for r in rows if r["id"] not in st.done][:200])
    if st.stop_reason:
        ev["reason"] = st.stop_reason
        status["halt"] = dict(stage=stage, reason=st.stop_reason, at=ev["at"])
    status["events"].append(ev)
    status["quality"] = checked
    write(status_p, status)
    return ev, st

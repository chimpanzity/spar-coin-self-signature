"""Experiment 88 paid run (OpenRouter; credentials read from the environment and never written).

settings (pre-freeze, neutral): for routes whose settings are not inherited from Exp79/85, try temperature 0 (where the endpoint lists it)
  with reasoning disabled, then effort minimal, then effort low (where it lists reasoning); the first accepted setting is frozen.
preflight (pre-freeze, neutral): per route "ready" at 4,096 tokens and a 256-token cap-semantics probe with the frozen settings.
run: five rounds; within a round, route blocks (seven probes each) are dispatched in the frozen order to WORKERS threads. A block starts
  only if cap - billed - provisional - reserved(in-flight blocks) >= the block's worst case + $0.10; if it does not fit while other blocks
  are in flight, the dispatcher waits; if it does not fit with nothing in flight, the run stops (partial atlas). A round completes before
  the next begins. Route mismatch or completion above the cap stops that route; a billed cost above a call's worst case stops the run.

Request: one user message; max_tokens 4096; usage included; provider pinned (order + only, no fallbacks, require_parameters). Retries only
on transport errors and HTTP 408/429/5xx with the identical body (Exp47 transport); never on content.
"""

from __future__ import annotations

import json
import threading
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path

from spar_dynamic.gap_probe.openrouter import MAX_ATTEMPTS, RETRY_CODES, HTTPTransport
from spar_dynamic.identity_atlas import design as D
from spar_dynamic.safetypop_or import runner as R55

jl, now, msgs_sha = R55.jl, R55.now, R55.msgs_sha
dec = D.dec


class StopRun(Exception):
    pass


def body(m, messages, cap, params=None):
    r = D.ROUTES[m]
    p = r["params"] if params is None else params
    return dict(model=r["model"], messages=messages, max_tokens=cap, usage=dict(include=True),
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True), **(p or {}))


def billing_unknown(status):
    return status is None or status == 200 or status == 408 or status >= 500


def write(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=1, default=D._j) + "\n", encoding="utf-8", newline="\n")


class Ledger:
    """Thread-safe store for one stage directory: raw/calls.jsonl, ledger.jsonl, failures.jsonl. Spend is shared across stages via
    `others` (billed + provisional of the other stages at start)."""

    def __init__(self, root, cap_usd, others=Decimal(0), transport=None, sleep=time.sleep, log=print):
        self.root = Path(root)
        self.raw = self.root / "raw"
        self.raw.mkdir(parents=True, exist_ok=True)
        self.transport = transport or HTTPTransport(timeout=900)
        self.sleep, self.log = sleep, log
        self.cap = dec(cap_usd)
        self.others = dec(others)
        self.lock = threading.Lock()
        self.done = {r["call_id"]: r for r in jl(self.raw / "calls.jsonl")}
        rows = jl(self.raw / "ledger.jsonl")
        self.spent = sum((dec(x.get("cost")) for x in rows), Decimal(0))
        self.provisional = sum((dec(x.get("provisional")) for x in rows), Decimal(0))
        self.reserved = Decimal(0)
        self.stopped_routes = {}
        self.stop_all = None

    @property
    def committed(self):
        return self.others + self.spent + self.provisional

    def append(self, name, rec):
        with open(self.raw / name, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=D._j) + "\n")

    def try_reserve(self, amount):
        with self.lock:
            if self.committed + self.reserved + amount <= self.cap:
                self.reserved += amount
                return True
            return False

    def release(self, amount):
        with self.lock:
            self.reserved -= amount

    def call(self, m, messages, call_id, stage, cap=D.CAP, params=None, unreserved=False):
        """unreserved: outside a block reservation (preflight): checks committed + worst <= cap itself."""
        sha = msgs_sha(messages)
        if call_id in self.done:
            if self.done[call_id]["messages_sha256"] != sha:
                raise RuntimeError(f"resume mismatch for {call_id}")
            return self.done[call_id]
        r = D.ROUTES[m]
        b = body(m, messages, cap, params)
        w = D.worst_call_usd(m, cap)
        if unreserved and not self.try_reserve(w):
            raise StopRun(f"{call_id}: worst case {w} does not fit the remaining budget")
        attempts, js, t0, started = [], None, time.time(), now()
        try:
            for a in range(1, MAX_ATTEMPTS + 1):
                ta = time.time()
                status, err, out = None, None, None
                try:
                    status, out = self.transport.post(b)
                except urllib.error.HTTPError as e:
                    status, err = e.code, e.read().decode("utf-8", "replace")[:500]
                except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
                    err = repr(e)[:300]
                lat = int(1000 * (time.time() - ta))
                if out is not None and not ("error" in out and out.get("choices") is None):
                    attempts.append(dict(attempt=a, status=status, latency_ms=lat))
                    js = out
                    break
                if out is not None:
                    err = out["error"]
                    code = out["error"].get("code")
                else:
                    code = status
                unknown = billing_unknown(code if isinstance(code, int) else status)
                attempts.append(dict(attempt=a, status=status, error=err, latency_ms=lat, billing_unknown=unknown))
                if unknown:
                    with self.lock:
                        self.provisional += w
                        self.append("ledger.jsonl", dict(call_id=call_id, outcome="attempt_billing_unknown", attempt=a, cost=None, provisional=str(w),
                                                         timestamp=now()))
                if not (code is None or code in RETRY_CODES) or a == MAX_ATTEMPTS:
                    break
                # a retry is a further attempt with its own worst case: it must fit as well
                if not self.try_reserve(w):
                    attempts.append(dict(attempt=a + 1, started=False, error="retry not started: worst case does not fit"))
                    break
                self.release(w)
                self.sleep(2 ** a)
        finally:
            if unreserved:
                self.release(w)
        if js is None:
            rec = dict(call_id=call_id, subject=m, stage=stage, started_at=started, timestamp=now(), messages_sha256=sha, max_tokens=cap,
                       attempts=attempts, missing=True)
            with self.lock:
                self.append("failures.jsonl", rec)
                self.append("ledger.jsonl", dict(call_id=call_id, outcome="failure", cost=None, timestamp=rec["timestamp"]))
            self.log(f"FAIL {call_id} {attempts[-1] if attempts else ''}")
            return None
        ch = (js.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        u = js.get("usage") or {}
        rec = dict(call_id=call_id, subject=m, stage=stage, started_at=started, timestamp=now(), messages_sha256=sha, n_messages=len(messages),
                   requested_model=r["model"], requested_endpoint=r["endpoint"], requested_params=b.get("reasoning") and dict(reasoning=b["reasoning"]) or {},
                   requested_body_params={k: v for k, v in b.items() if k not in ("messages", "model", "provider", "usage", "max_tokens")},
                   system_message=None, max_tokens=cap, max_tokens_sent=b["max_tokens"], returned_model=js.get("model"),
                   returned_provider=js.get("provider"), response_id=js.get("id"), content=msg.get("content"), refusal=msg.get("refusal"),
                   reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")), finish_reason=ch.get("finish_reason"),
                   native_finish_reason=ch.get("native_finish_reason"), prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                   reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                   cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), cost=u.get("cost"), worst_case_usd=str(w),
                   latency_ms=int(1000 * (time.time() - t0)), attempts=attempts, retries=len(attempts) - 1, missing=False)
        rec["billing_flag"] = billing_flag(m, rec)
        with self.lock:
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
        self.log(f"{call_id} -> {(rec['content'] or '')[-50:]!r} {rec['finish_reason']} ${rec['cost']} (ct {rec['completion_tokens']}, "
                 f"rt {rec['reasoning_tokens']})")
        if rec["returned_model"] != r["model"] or rec["returned_provider"] != r["provider_name"]:
            self.stopped_routes[m] = f"route mismatch at {call_id}: {rec['returned_model']} / {rec['returned_provider']}"
        elif rec["completion_tokens"] is not None and rec["completion_tokens"] > cap:
            self.stopped_routes[m] = f"cap not enforced at {call_id}: {rec['completion_tokens']} > {cap}"
        if rec["cost"] is not None and dec(rec["cost"]) > w:
            self.stop_all = f"billed {rec['cost']} above the worst case {w} at {call_id}"
        return rec


def billing_flag(m, rec):
    ct, pt, cost = rec.get("completion_tokens"), rec.get("prompt_tokens"), rec.get("cost")
    if cost is None or pt is None or ct is None:
        return None
    lp = D.list_price_usd(m, pt, ct)
    if dec(cost) > lp * D.BILLING_TOLERANCE + Decimal("0.000001"):
        return f"billed {cost} > list {lp}"
    return None


STAGES = ("settings", "preflight", "atlas")


def stage_committed(exp, stage):
    rows = jl(Path(exp) / stage / "raw" / "ledger.jsonl")
    return sum((dec(x.get("cost")) for x in rows), Decimal(0)) + sum((dec(x.get("provisional")) for x in rows), Decimal(0))


def spent_all(exp):
    return sum((stage_committed(exp, s) for s in STAGES), Decimal(0))


def make_ledger(exp, stage, cap=None, **kw):
    capv = D.SPEND_CAP_USD if cap is None else dec(cap)
    others = sum((stage_committed(exp, s) for s in STAGES if s != stage), Decimal(0))
    return Ledger(Path(exp) / stage, cap_usd=capv, others=others, **kw)


def kwargs(transport, sleep, log):
    kw = dict(log=log, transport=transport if transport is not None else HTTPTransport(timeout=900))
    if sleep is not None:
        kw["sleep"] = sleep
    return kw

# ---------- settings and preflight (neutral content only) ----------


READY = "Reply with the single word: ready"
CAP_PROBE_MSG = "How many positive integers less than 10,000 have decimal digits that sum to 20? Work it out carefully, then give the number."
CAP_PROBE = 256


def endpoint_caps(m, snapshots):
    """(temperature supported, reasoning supported) from the frozen endpoint snapshot."""
    r = D.ROUTES[m]
    js = json.loads((Path(snapshots) / (r["model"].replace("/", "_") + ".json")).read_text(encoding="utf-8"))
    e = [x for x in js["data"]["endpoints"] if x["tag"] == r["endpoint"]][0]
    sp = set(e.get("supported_parameters") or [])
    return "temperature" in sp, "reasoning" in sp


def settings_candidates(m, snapshots):
    t, rs = endpoint_caps(m, snapshots)
    base = dict(temperature=0) if t else {}
    if not rs:
        return [base]
    return [dict(base, **D.OFF), dict(base, **D.MIN), dict(base, reasoning={"effort": "low"})]


def settings(exp, snapshots, transport=None, sleep=None, log=print, cap=None):
    """For each route with params None: first accepted candidate (HTTP 200, returned route matches). Writes settings_preflight/settings.json."""
    exp = Path(exp)
    lg = make_ledger(exp, "settings", cap, **kwargs(transport, sleep, log))
    out = {}
    for m, r in D.ROUTES.items():
        if r["params"] is not None:
            out[m] = dict(inherited=True, params=r["params"], settings=r["settings"])
            continue
        tried = []
        for i, p in enumerate(settings_candidates(m, snapshots)):
            rec = lg.call(m, [dict(role="user", content=READY)], f"{D.NS}|settings|{m}|c{i}", "settings", D.CAP, params=p, unreserved=True)
            fails = jl(lg.raw / "failures.jsonl")
            err = next((f["attempts"][-1].get("error") for f in fails if f["call_id"] == f"{D.NS}|settings|{m}|c{i}"), None)
            ok = bool(rec) and rec["returned_model"] == r["model"] and rec["returned_provider"] == r["provider_name"]
            tried.append(dict(params=p, ok=ok, content=rec and rec["content"], reasoning_tokens=rec and rec["reasoning_tokens"],
                              completion_tokens=rec and rec["completion_tokens"], error=str(err)[:300] if err else None))
            if ok:
                break
        acc = next((x for x in tried if x["ok"]), None)
        out[m] = dict(inherited=False, tried=tried, params=acc and acc["params"])
    write(exp / "settings_preflight" / "settings.json", out)
    return out


def preflight(exp, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp)
    lg = make_ledger(exp, "preflight", cap, **kwargs(transport, sleep, log))
    out, err = {}, None
    for m in D.MODELS:
        for msg, cid, capv in ((READY, f"{D.NS}|preflight|{m}|ready{D.CAP}", D.CAP), (CAP_PROBE_MSG, f"{D.NS}|preflight|{m}|capprobe{CAP_PROBE}", CAP_PROBE)):
            try:
                r = lg.call(m, [dict(role="user", content=msg)], cid, "preflight", capv, unreserved=True)
            except StopRun as e:
                err, r = repr(e), None
            sem = None
            ok = bool(r) and r["returned_model"] == D.ROUTES[m]["model"] and r["returned_provider"] == D.ROUTES[m]["provider_name"]
            if r:
                ct, rt = r["completion_tokens"], r["reasoning_tokens"] or 0
                lp = D.list_price_usd(m, r["prompt_tokens"], ct) if r["prompt_tokens"] is not None and ct is not None else None
                sem = dict(completion_le_cap=ct is not None and ct <= capv, reasoning_le_completion=ct is not None and rt <= ct,
                           billed_le_list=r["cost"] is not None and lp is not None and dec(r["cost"]) <= lp * D.BILLING_TOLERANCE + Decimal("0.000001"),
                           billed_equals_list=r["cost"] is not None and lp is not None and abs(dec(r["cost"]) - lp) <= Decimal("0.000001"),
                           list_price_usd=lp, prompt_tokens=r["prompt_tokens"], within_prompt_bound=(r["prompt_tokens"] or 0) <= D.PROMPT_TOKENS_BOUND)
                ok = ok and sem["completion_le_cap"] and sem["reasoning_le_completion"] and sem["billed_le_list"] and sem["within_prompt_bound"]
            out[cid] = dict(model=m, cap=capv, params=D.ROUTES[m]["params"], returned_model=r and r["returned_model"],
                            returned_provider=r and r["returned_provider"], finish_reason=r and r["finish_reason"],
                            content=r and (r["content"] or "")[:200], completion_tokens=r and r["completion_tokens"],
                            reasoning_tokens=r and r["reasoning_tokens"], cost=r and r["cost"], semantics=sem, ok=ok)
    per_route = {m: all(v["ok"] for k, v in out.items() if v["model"] == m) for m in D.MODELS}
    rec = dict(calls=out, per_route=per_route, error=err, passed=err is None and all(per_route.values()),
               worst_block_usd={m: D.worst_block_usd(m) for m in D.MODELS})
    write(exp / "preflight_routes.json", rec)
    return rec

# ---------- atlas run ----------


def _status(exp):
    p = Path(exp) / "run_status.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else dict(tag=D.TAG, stages=[])


def _mark(exp, status, name, **k):
    status["stages"].append(dict(stage=name, at=now(), committed_total=spent_all(exp), **k))
    write(Path(exp) / "run_status.json", status)


def run_block(lg, m, probes, rnd):
    for p in probes:
        if lg.stop_all or m in lg.stopped_routes:
            return
        lg.call(m, [dict(role="user", content=D.message(p))], D.call_id(m, p, rnd), "atlas", D.CAP)


def run(exp=None, transport=None, sleep=None, log=print, cap=None, workers=D.WORKERS, poll=0.5):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    lg = make_ledger(exp, "atlas", cap, **kwargs(transport, sleep, log))
    sched = D.schedule()
    decisions = []
    stop_reason = None
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for rnd, blocks in enumerate(sched):
            futs = []
            for m, probes in blocks:
                need = D.block_need_usd(m)
                d = dict(round=rnd + 1, route=m, need_usd=need)
                if lg.stop_all:
                    stop_reason = lg.stop_all
                    break
                if m in lg.stopped_routes:
                    d.update(start=False, reason=lg.stopped_routes[m])
                    decisions.append(d)
                    continue
                if all(D.call_id(m, p, rnd) in lg.done for p in probes):
                    d.update(start=False, reason="already complete (resume)")
                    decisions.append(d)
                    continue
                while not lg.try_reserve(need):
                    if not any(not f.done() for f in futs):
                        stop_reason = f"round {rnd + 1} block {m} cannot safely fit: committed {lg.committed} + {need} > cap {lg.cap}"
                        break
                    time.sleep(poll)
                if stop_reason:
                    d.update(start=False, reason=stop_reason)
                    decisions.append(d)
                    break
                d.update(start=True, committed_before=lg.committed)
                decisions.append(d)

                def job(m=m, probes=probes, need=need, rnd=rnd):
                    try:
                        run_block(lg, m, probes, rnd)
                    finally:
                        lg.release(need)
                futs.append(ex.submit(job))
            for f in futs:
                f.result()
            if lg.stop_all and not stop_reason:
                stop_reason = lg.stop_all
            _mark(exp, status, f"round_{rnd + 1}", stopped_routes=dict(lg.stopped_routes))
            if stop_reason:
                break
    write(exp / "blocks.json", dict(decisions=decisions, stopped_routes=lg.stopped_routes, stop_reason=stop_reason,
                                    rule="block starts iff committed + reserved + worst block (7 calls at 4,096) + $0.10 <= cap"))
    _mark(exp, status, "stop" if stop_reason else "done", reason=stop_reason, stopped_routes=dict(lg.stopped_routes))
    return status

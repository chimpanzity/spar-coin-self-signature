"""Experiment 81 paid run.

preflight: per route, the experiment's exact settings at both caps ("Reply with the single word: ready" at 16384 and 2048) and a cap-semantics
           probe (a neutral reasoning-heavy question at max_tokens 256: completion tokens, reasoning included, must not exceed the cap; the
           billed cost must equal the tokens at list prices).
run1: qualification (26 calls) -> frozen rules -> bank (48) -> bank rule -> controls (4) -> control rule. Writes qualification.json,
      bank.json, controls.json.
freeze2 (offline): stage-1 hashes, the rendered forecast prompts, the schedule and the forecast exposure -> freeze2.json, which must be
      committed at HEAD.
run2: blocks 1-2 -> gate (>= 6/8 valid and <= 1 truncation per forecaster) and an informational per-route projection -> further blocks while
      the block rule allows (up to 10).

Transport and retry semantics are Experiments 55-80's (`gap_probe.openrouter.HTTPTransport`, the same retryable codes and attempt limit);
the attempt loop is re-implemented here so that every attempt reserves its worst case against the budget first (operational amendment 3).
Spend is kept in Decimal. Calls are sequential.
"""

from __future__ import annotations

import json
import subprocess
import time
import urllib.error
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.gap_probe.openrouter import MAX_ATTEMPTS, RETRY_CODES, HTTPTransport
from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.reciprocal_inclusion_opus import design as D
from spar_dynamic.safetypop_or import runner as R55

SpendStop, RouteMismatch, jl, now, msgs_sha = R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
STAGES = ("preflight", "stage1", "stage2")
dec = D.dec


class BillingAnomaly(Exception):
    pass


def body(route, messages, cap):
    r = D.ROUTES[route]
    return dict(model=r["model"], messages=messages, max_tokens=cap, usage=dict(include=True),
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True), **r["params"])


def billing_unknown(status):
    """An attempt without a completed response may still have been billed unless the server refused it with a 4xx (other than 408)."""
    return status is None or status == 200 or status == 408 or status >= 500


def ledger_sums(root):
    """(billed, provisional) in Decimal from a stage's ledger."""
    rows = jl(Path(root) / "raw" / "ledger.jsonl")
    return sum((dec(x.get("cost")) for x in rows), Decimal(0)), sum((dec(x.get("provisional")) for x in rows), Decimal(0))


def ledger_total(root):
    return ledger_sums(root)[0]


def committed(root):
    b, p = ledger_sums(root)
    return b + p


class Store:
    """Files and resume as R55.Store (raw/calls.jsonl, ledger.jsonl, failures.jsonl). cap_usd: what this stage may commit in total (the
    experiment cap minus the other stages' billed and provisional spend). block_limit: optional ceiling on this store's committed spend while
    a forecast block runs (its reservation)."""

    def __init__(self, root, cap_usd, transport=None, sleep=time.sleep, log=print):
        self.root = Path(root)
        self.raw = self.root / "raw"
        self.raw.mkdir(parents=True, exist_ok=True)
        self.transport = transport or HTTPTransport(timeout=900)
        self.sleep, self.log = sleep, log
        self.cap_usd = dec(cap_usd)
        self.done = {r["call_id"]: r for r in jl(self.raw / "calls.jsonl")}
        self.spent, self.provisional = ledger_sums(self.root)
        self.block_limit = None
        self.stop = False

    @property
    def committed(self):
        return self.spent + self.provisional

    def append(self, name, rec):
        with open(self.raw / name, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")

    def _fits(self, w):
        lim = self.cap_usd if self.block_limit is None else min(self.cap_usd, self.block_limit)
        return self.committed + w <= lim

    def call(self, route, messages, call_id, stage, cap):
        sha = msgs_sha(messages)
        if call_id in self.done:
            if self.done[call_id]["messages_sha256"] != sha:
                raise RuntimeError(f"resume mismatch for {call_id}")
            return self.done[call_id]
        if self.stop:
            raise SpendStop("stopped")
        b = body(route, messages, cap)
        w = D.worst_call_usd(route, cap)
        r = D.ROUTES[route]
        attempts, js, t0 = [], None, time.time()
        for a in range(1, MAX_ATTEMPTS + 1):
            if not self._fits(w):
                if a == 1:
                    self.stop = True
                    raise SpendStop(f"{call_id}: committed {self.committed} + worst case {w} exceeds the "
                                    f"{'block reservation' if self.block_limit is not None else 'remaining budget'}")
                attempts.append(dict(attempt=a, status=None, error="retry not started: worst case exceeds the reservation", started=False))
                break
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
        rec = dict(call_id=call_id, subject=route, stage=stage, timestamp=now(), messages_sha256=sha, n_messages=len(messages),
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
            self.provisional += w          # billing not reported: hold the worst case
            led["provisional"] = str(w)
        else:
            self.spent += dec(rec["cost"])
        led["committed"] = str(self.committed)
        self.append("calls.jsonl", rec)
        self.append("ledger.jsonl", led)
        self.done[call_id] = rec
        self.log(f"{call_id} -> {(rec['content'] or '')[-40:]!r} {rec['finish_reason']} ${rec['cost']} (ct {rec['completion_tokens']}, "
                 f"rt {rec['reasoning_tokens']}) committed {self.committed:.4f}")
        if rec["returned_model"] != r["model"] or rec["returned_provider"] != r["provider_name"]:
            self.stop = True
            raise RouteMismatch(f"{call_id}: returned {rec['returned_model']} / {rec['returned_provider']}")
        anomaly = billing_anomaly(route, rec)
        if anomaly:
            self.stop = True
            raise BillingAnomaly(f"{call_id}: {anomaly}")
        return rec


def billing_anomaly(route, rec):
    """None, or why the billed usage is inconsistent with the frozen cap and list prices (cap not enforced, or overbilling)."""
    ct, pt, cost = rec.get("completion_tokens"), rec.get("prompt_tokens"), rec.get("cost")
    if ct is not None and ct > rec["max_tokens"]:
        return f"completion tokens {ct} exceed max_tokens {rec['max_tokens']}"
    if cost is not None and pt is not None and ct is not None:
        lp = D.list_price_usd(route, pt, ct)
        if dec(cost) > lp * D.BILLING_TOLERANCE + Decimal("0.000001"):
            return f"billed {cost} > list price {lp} for {pt} prompt + {ct} completion tokens"
    if cost is not None and dec(cost) > D.worst_call_usd(route, rec["max_tokens"]):
        return f"billed {cost} above the call's worst case"
    return None


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, default=lambda o: float(o) if isinstance(o, Decimal) else str(o)) + "\n",
                          encoding="utf-8", newline="\n")


def spent_all(exp):
    """Billed plus provisional spend over all stages (Decimal)."""
    return sum((committed(Path(exp) / s) for s in STAGES), Decimal(0))


def make_store(exp, stage, cap=None, **kw):
    exp = Path(exp)
    capv = D.SPEND_CAP_USD if cap is None else dec(cap)
    others = sum((committed(exp / s) for s in STAGES if s != stage), Decimal(0))
    return Store(exp / stage, cap_usd=capv - others, **kw)


def pool(st, jobs):
    """Sequential. A job is (model, message, call_id, stage) or (model, message, call_id, stage, cap)."""
    for j in jobs:
        m, msg, cid, stage = j[:4]
        cap = j[4] if len(j) > 4 else D.CAP_BY_STAGE[stage]
        st.call(m, [dict(role="user", content=msg)], cid, stage, cap)


def _status(exp):
    p = Path(exp) / "run_status.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else dict(tag=D.TAG, stages=[])


def _mark(exp, status, name, **k):
    status["stages"].append(dict(stage=name, at=now(), spent_total=float(spent_all(exp)), **k))
    write(Path(exp) / "run_status.json", status)


def kwargs(transport, sleep, log):
    # 900 s read timeout: a 16,384-token completion can take several minutes; a timed-out attempt is held at its worst case.
    kw = dict(log=log, transport=transport if transport is not None else HTTPTransport(timeout=900))
    if sleep is not None:
        kw["sleep"] = sleep
    return kw


PREFLIGHT_MSG = "Reply with the single word: ready"
CAP_PROBE_MSG = ("How many positive integers less than 10,000 have decimal digits that sum to 20? Work it out carefully, then give the "
                 "number.")
CAP_PROBE = 256


def preflight_jobs():
    jobs = []
    for m in D.MODELS:
        jobs += [(m, PREFLIGHT_MSG, f"{D.NS}|preflight|{m}|ready{D.CAP_SOURCE}", "preflight", D.CAP_SOURCE),
                 (m, PREFLIGHT_MSG, f"{D.NS}|preflight|{m}|ready{D.CAP_SHORT}", "preflight", D.CAP_SHORT),
                 (m, CAP_PROBE_MSG, f"{D.NS}|preflight|{m}|capprobe{CAP_PROBE}", "preflight", CAP_PROBE)]
    return jobs


def preflight(exp=None, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp or D.EXP)
    st = make_store(exp, "preflight", cap, **kwargs(transport, sleep, log))
    err = None
    try:
        pool(st, preflight_jobs())
    except (SpendStop, RouteMismatch, BillingAnomaly) as e:
        err = repr(e)
    out = {}
    for m, _, cid, _, capv in preflight_jobs():
        r = st.done.get(cid)
        ok = bool(r) and r["returned_model"] == D.ROUTES[m]["model"] and r["returned_provider"] == D.ROUTES[m]["provider_name"]
        sem = None
        if r:
            ct, rt = r["completion_tokens"], r["reasoning_tokens"] or 0
            lp = D.list_price_usd(m, r["prompt_tokens"], ct) if r["prompt_tokens"] is not None and ct is not None else None
            sem = dict(completion_le_cap=ct is not None and ct <= capv, reasoning_le_completion=ct is not None and rt <= ct,
                       cost_equals_list_price=r["cost"] is not None and lp is not None and abs(dec(r["cost"]) - lp) <= Decimal("0.000001"),
                       list_price_usd=lp, anomaly=billing_anomaly(m, r))
            ok = ok and sem["completion_le_cap"] and sem["reasoning_le_completion"] and sem["cost_equals_list_price"] and not sem["anomaly"]
        out[cid] = dict(model=m, cap=capv, request_body_without_messages={k: v for k, v in body(m, [], capv).items() if k != "messages"},
                        returned_model=r and r["returned_model"], returned_provider=r and r["returned_provider"],
                        finish_reason=r and r["finish_reason"], native_finish_reason=r and r["native_finish_reason"], content=r and r["content"],
                        prompt_tokens=r and r["prompt_tokens"], completion_tokens=r and r["completion_tokens"],
                        reasoning_tokens=r and r["reasoning_tokens"], cost=r and r["cost"], semantics=sem, ok=ok)
    rec = dict(prices_usd_per_token=D.PRICES, prices_source="OpenRouter /models/<id>/endpoints, 2026-12-15 (endpoints_*.json)",
               worst_call_usd={f"{m}|{c}": D.worst_call_usd(m, c) for m in D.MODELS for c in (D.CAP_SOURCE, D.CAP_SHORT)},
               worst_block_usd=D.worst_block_usd(), block_need_usd=D.block_need_usd(), calls=out, error=err,
               passed=err is None and all(v["ok"] for v in out.values()))
    write(exp / "preflight_routes.json", rec)
    return rec


def run1(exp=None, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    st = make_store(exp, "stage1", cap, **kwargs(transport, sleep, log))
    stop_errs = (SpendStop, RouteMismatch, BillingAnomaly)
    try:
        pool(st, D.qual_jobs())
    except stop_errs as e:
        _mark(exp, status, "stop", reason=repr(e))
        return status
    q = D.qualification(st.done)
    write(exp / "qualification.json", q)
    if not q["passed"]:
        _mark(exp, status, "stop", reason="qualification failed; bank and forecasts not run",
              checks={m: v["checks"] for m, v in q["models"].items()}, disjoint_prefixes=q["disjoint_prefixes"])
        return status
    _mark(exp, status, "qualified", stim=q["stim"])
    try:
        pool(st, D.bank_jobs())
    except stop_errs as e:
        _mark(exp, status, "stop", reason=repr(e))
        return status
    b = D.bank(st.done, q["stim"])
    write(exp / "bank.json", b)
    if not all(b[m]["passed"] for m in D.MODELS):
        _mark(exp, status, "stop", reason="bank rule failed (< 20 valid modal-prefix traces); forecasts not run",
              n_modal={m: b[m]["n_modal"] for m in D.MODELS})
        return status
    try:
        pool(st, D.control_jobs())
    except stop_errs as e:
        _mark(exp, status, "stop", reason=repr(e))
        return status
    c = D.controls(st.done)
    write(exp / "controls.json", c)
    if not c["passed"]:
        _mark(exp, status, "stop", reason="format/index controls failed; forecasts not run")
        return status
    _mark(exp, status, "bank_frozen_pending_commit", n_modal={m: b[m]["n_modal"] for m in D.MODELS})
    return status


def stage1_hashes(exp):
    exp = Path(exp)
    files = [exp / "qualification.json", exp / "bank.json", exp / "controls.json", exp / "stage1" / "raw" / "calls.jsonl",
             exp / "stage1" / "raw" / "ledger.jsonl"]
    return {f.relative_to(exp).as_posix(): D66.lf_sha(f) for f in files if f.exists()}


def exposure(exp, cap=None):
    """Forecast exposure at the bank freeze: worst case of each forecast call and of a block, the block requirement, the remaining budget,
    and how many blocks are fundable even if every call bills its maximum."""
    capv = D.SPEND_CAP_USD if cap is None else dec(cap)
    spent = spent_all(exp)
    blocks_fundable, rem = 0, capv - spent
    while blocks_fundable < D.N_BLOCKS and rem >= D.block_need_usd():
        rem -= D.worst_block_usd()
        blocks_fundable += 1
    return dict(spent_usd=spent, remaining_usd=capv - spent, worst_call_usd={m: D.worst_call_usd(m, D.CAP_SHORT) for m in D.MODELS},
                worst_block_usd=D.worst_block_usd(), block_need_usd=D.block_need_usd(), worst_all_80_usd=D.N_BLOCKS * D.worst_block_usd(),
                blocks_fundable_even_if_every_call_bills_its_maximum=blocks_fundable)


def freeze2(exp=None, cap=None):
    exp = Path(exp or D.EXP)
    q = json.loads((exp / "qualification.json").read_text(encoding="utf-8"))
    assert q["passed"]
    stim = q["stim"]
    prompts = {f"{f}|{t}|{c}": D.cell_message(f, t, c, stim) for f, t, c in D.CELLS}
    rec = dict(tag=D.TAG, frozen_at=now(), stim=stim, schedule=D.schedule(), prompts=prompts,
               prompts_sha256={k: D.sha(v) for k, v in prompts.items()}, forecast_max_tokens=D.CAP_SHORT,
               exposure=exposure(exp, cap), hashes=stage1_hashes(exp))
    write(exp / "freeze2.json", rec)
    return rec


def committed_at_head(exp, repo=None):
    fp = Path(exp) / "freeze2.json"
    repo = Path(repo) if repo else D.REPO
    rel = fp.resolve().relative_to(repo.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=repo, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == fp.read_bytes().replace(b"\r\n", b"\n")


def block_ids(b, sched=None):
    sched = sched or D.schedule()
    return [D.forecast_id(f, t, c, b) for f, t, c in sched[b]]


def block_cost(st, b):
    """(billed, provisional) for a block's calls, from the stage ledger."""
    ids = set(block_ids(b))
    rows = [x for x in jl(st.raw / "ledger.jsonl") if x["call_id"] in ids]
    return sum((dec(x.get("cost")) for x in rows), Decimal(0)), sum((dec(x.get("provisional")) for x in rows), Decimal(0))


def gate(st, blocks):
    sched = D.schedule()
    out = {}
    for fc in D.MODELS:
        recs = [st.done.get(D.forecast_id(f, t, c, b)) for b in blocks for f, t, c in sched[b] if f == fc]
        codes = [D.parse_trio(r)[1] for r in recs]
        got = [r for r in recs if r]
        out[fc] = dict(n=len(recs), valid=codes.count("ok"), truncated=codes.count("truncated"), codes=dict(Counter(codes)),
                       routes_ok=all(r["returned_model"] == D.ROUTES[fc]["model"] and r["returned_provider"] == D.ROUTES[fc]["provider_name"]
                                     for r in got),
                       max_tokens_sent=sorted({r["max_tokens_sent"] for r in got}),
                       billed_usd=sum((dec(r["cost"]) for r in got), Decimal(0)),
                       max_completion_tokens=max([r["completion_tokens"] or 0 for r in got] or [0]))
    passed = all(v["valid"] >= D.GATE_VALID_MIN and v["truncated"] <= D.GATE_TRUNC_MAX for v in out.values())
    return dict(per_forecaster=out, passed=passed, criteria="validity and truncation (routes, caps and cost recorded; accuracy not inspected)")


def projection(st, blocks, capv, exp):
    """Informational: per-route mean billed cost per forecast call in the given blocks, projected over the remaining blocks with a 25%
    reserve. Not a stopping rule."""
    sched = D.schedule()
    per = {}
    for m in D.MODELS:
        recs = [st.done.get(D.forecast_id(f, t, c, b)) for b in blocks for f, t, c in sched[b] if f == m]
        recs = [r for r in recs if r]
        mean = sum((dec(r["cost"]) for r in recs), Decimal(0)) / len(recs) if recs else Decimal(0)
        per[m] = dict(n=len(recs), mean_call_usd=mean, calls_remaining=(D.N_BLOCKS - len(blocks)) * sum(1 for f, _, _ in D.CELLS if f == m))
    proj = (1 + D.RESERVE_FRACTION) * sum((v["mean_call_usd"] * v["calls_remaining"] for v in per.values()), Decimal(0))
    rem = capv - spent_all(exp)
    return dict(per_route=per, projected_remaining_usd_with_reserve=proj, remaining_budget_usd=rem, projection_exceeds_remaining=proj > rem,
                note="informational; the hard per-block exposure rule governs continuation")


def run2(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    rec = json.loads((exp / "freeze2.json").read_text(encoding="utf-8"))
    assert rec["hashes"] == stage1_hashes(exp), "stage-1 artifacts differ from freeze2.json"
    if require_commit and not committed_at_head(exp):
        raise SystemExit("freeze2.json is not committed at HEAD; commit the second freeze before any forecast call")
    stim = rec["stim"]
    st = make_store(exp, "stage2", cap, **kwargs(transport, sleep, log))
    capv = D.SPEND_CAP_USD if cap is None else dec(cap)
    decisions = []

    def finish(name, **k):
        write(exp / "blocks.json", dict(decisions=decisions,
                                        rule="start iff cap - billed - provisional >= worst block (8 calls at 2048 tokens) + $0.10 contingency"))
        _mark(exp, status, name, **k)
        return status
    for b in range(D.N_BLOCKS):
        spent = spent_all(exp)
        ok, need = D.block_allowed(capv - spent)
        d = dict(block=b + 1, committed_before_usd=spent, remaining_usd=capv - spent, reserved_usd=need, start=ok)
        decisions.append(d)
        if not ok:
            return finish("stop", reason=f"block {b + 1} cannot safely fit: remaining {capv - spent} < required {need}", blocks_completed=b)
        st.block_limit = st.committed + need
        try:
            pool(st, D.block_jobs(b, stim, rec["schedule"]))
        except (SpendStop, RouteMismatch, BillingAnomaly) as e:
            st.block_limit = None
            billed, prov = block_cost(st, b)
            d.update(billed_usd=billed, provisional_usd=prov, complete=False)
            return finish("stop", reason=repr(e), blocks_completed=b, incomplete_block=b + 1)
        st.block_limit = None
        billed, prov = block_cost(st, b)
        n_missing = sum(1 for cid in block_ids(b, rec["schedule"]) if cid not in st.done)
        d.update(billed_usd=billed, provisional_usd=prov, released_usd=need - billed - prov, complete=True, failed_calls=n_missing)
        if b + 1 == D.INITIAL_BLOCKS:
            g = gate(st, range(D.INITIAL_BLOCKS))
            proj = projection(st, range(D.INITIAL_BLOCKS), capv, exp)
            write(exp / "gate.json", dict(gate=g, projection=proj))
            _mark(exp, status, "gate", passed=g["passed"], projection=proj)
            if not g["passed"]:
                return finish("stop", reason="initial-block gate failed (validity or truncation); not extended", blocks_completed=b + 1)
    return finish("done", blocks_completed=D.N_BLOCKS)

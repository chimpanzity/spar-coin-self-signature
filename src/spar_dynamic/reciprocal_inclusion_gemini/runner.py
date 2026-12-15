"""Experiment 80 paid run.

preflight: one short call per route with the experiment's exact settings (route, parameters, finish reason, billing).
run1: qualification (26 calls) -> frozen rules -> bank (48) -> bank rule -> controls (4) -> control rule. Writes qualification.json,
      bank.json, controls.json.
freeze2 (offline): stage-1 hashes, the rendered forecast prompts and the schedule -> freeze2.json, which must be committed at HEAD.
run2: blocks 1-2 -> gate (>= 6/8 valid and <= 1 truncation per forecaster) -> further blocks while the budget rule allows (up to 10).

Transport and retries are Experiments 55-66's (`gap_probe.openrouter.send`, imported unaltered). Spend accounting reserves each in-flight
call's worst case, so billed spend cannot pass the cap.
"""

from __future__ import annotations

import json
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from collections import Counter

from spar_dynamic.gap_probe.openrouter import HTTPTransport, send
from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.reciprocal_inclusion_gemini import design as D
from spar_dynamic.safetypop_or import runner as R55

SpendStop, RouteMismatch, jl, now, msgs_sha = R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
STAGES = ("preflight", "stage1", "stage2")


def body(route, messages):
    r = D.ROUTES[route]
    return dict(model=r["model"], messages=messages, max_tokens=D.CAP, usage=dict(include=True),
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True), **r["params"])


class Store(R55.Store):
    """R55.Store's files and resume, with worst-case reservation of in-flight calls against cap_usd (the remaining experiment budget)."""

    def __init__(self, root, cap_usd, **kw):
        super().__init__(root, cap_usd=cap_usd, **kw)
        self.base_spent = self.spent
        self.reserved = 0.0
        self.cond = threading.Condition(self.lock)

    def call(self, route, messages, call_id, stage):
        sha = msgs_sha(messages)
        w = D.worst_call_usd(route)
        with self.cond:
            if call_id in self.done:
                if self.done[call_id]["messages_sha256"] != sha:
                    raise RuntimeError(f"resume mismatch for {call_id}")
                return self.done[call_id]
            while True:
                if self.stop:
                    raise SpendStop("stopped")
                if self.spent - self.base_spent + self.reserved + w <= self.cap_usd:
                    break
                if self.reserved == 0:
                    self.stop = True
                    raise SpendStop(f"spend {self.spent:.4f} + worst case {w:.4f} would exceed the remaining budget")
                self.cond.wait()
            self.reserved += w
        try:
            return self._call(route, messages, call_id, stage, sha)
        finally:
            with self.cond:
                self.reserved -= w
                self.cond.notify_all()

    def _call(self, route, messages, call_id, stage, sha):
        b = body(route, messages)
        t0 = time.time()
        js, attempts = send(self.transport, b, self.sleep)
        r = D.ROUTES[route]
        if js is None:
            rec = dict(call_id=call_id, subject=route, stage=stage, timestamp=now(), messages_sha256=sha, attempts=attempts,
                       ambiguous_billing=any(a.get("status") is None for a in attempts), missing=True)
            with self.lock:
                self.append("failures.jsonl", rec)
                self.append("ledger.jsonl", dict(call_id=call_id, outcome="failure", cost=None, cumulative=round(self.spent, 6), timestamp=rec["timestamp"]))
            self.log(f"FAIL {call_id}")
            return None
        ch = (js.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        u = js.get("usage") or {}
        rec = dict(call_id=call_id, subject=route, stage=stage, timestamp=now(), messages_sha256=sha, n_messages=len(messages),
                   requested_model=r["model"], requested_endpoint=r["endpoint"], requested_params=r["params"], system_message=None,
                   max_tokens=D.CAP, returned_model=js.get("model"), returned_provider=js.get("provider"), response_id=js.get("id"),
                   content=msg.get("content"), refusal=msg.get("refusal"), reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")),
                   finish_reason=ch.get("finish_reason"), native_finish_reason=ch.get("native_finish_reason"),
                   prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                   reasoning_tokens=(u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                   cached_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"), cost=u.get("cost"),
                   latency_ms=int(1000 * (time.time() - t0)), attempts=attempts, retries=len(attempts) - 1, missing=False)
        with self.lock:
            self.spent += rec["cost"] or 0
            self.append("calls.jsonl", rec)
            self.append("ledger.jsonl", dict(call_id=call_id, outcome="completed", cost=rec["cost"], cumulative=round(self.spent, 6),
                                             retries=rec["retries"], timestamp=rec["timestamp"]))
            self.done[call_id] = rec
        self.log(f"{call_id} -> {(rec['content'] or '')[-40:]!r} {rec['finish_reason']} ${rec['cost']}")
        if rec["returned_model"] != r["model"] or rec["returned_provider"] != r["provider_name"]:
            self.stop = True
            raise RouteMismatch(f"{call_id}: returned {rec['returned_model']} / {rec['returned_provider']}")
        return rec


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


def ledger_total(root):
    return sum(x.get("cost") or 0 for x in jl(Path(root) / "raw" / "ledger.jsonl"))


def spent_all(exp):
    return sum(ledger_total(Path(exp) / s) for s in STAGES)


def make_store(exp, stage, cap=None, **kw):
    exp = Path(exp)
    others = sum(ledger_total(exp / s) for s in STAGES if s != stage)
    return Store(exp / stage, cap_usd=(D.SPEND_CAP_USD if cap is None else cap) - others - ledger_total(exp / stage), **kw)


def pool(st, jobs, workers=None):
    errs = []

    def one(j):
        m, msg, cid, stage = j
        try:
            st.call(m, [dict(role="user", content=msg)], cid, stage)
        except SpendStop:
            pass
        except RouteMismatch as e:
            errs.append(e)
    with ThreadPoolExecutor(workers or D.WORKERS) as ex:
        list(ex.map(one, jobs))
    if errs:
        raise errs[0]
    if st.stop:
        raise SpendStop(f"stopped at spend {st.spent:.4f}")


def _status(exp):
    p = Path(exp) / "run_status.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else dict(tag=D.TAG, stages=[])


def _mark(exp, status, name, **k):
    status["stages"].append(dict(stage=name, at=now(), spent_total=round(spent_all(exp), 6), **k))
    write(Path(exp) / "run_status.json", status)


def kwargs(transport, sleep, log):
    # 900 s read timeout: a 16,384-token completion can take several minutes; a timed-out attempt may still be billed.
    kw = dict(log=log, transport=transport if transport is not None else HTTPTransport(timeout=900))
    if sleep is not None:
        kw["sleep"] = sleep
    return kw


PREFLIGHT_MSG = "Reply with the single word: ready"


def preflight(exp=None, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp or D.EXP)
    st = make_store(exp, "preflight", cap, **kwargs(transport, sleep, log))
    pool(st, [(m, PREFLIGHT_MSG, f"{D.NS}|preflight|{m}", "preflight") for m in D.MODELS])
    out = {}
    for m in D.MODELS:
        r = st.done.get(f"{D.NS}|preflight|{m}")
        out[m] = dict(route=D.ROUTES[m], request_body_without_messages={k: v for k, v in body(m, []).items() if k != "messages"},
                      returned_model=r and r["returned_model"], returned_provider=r and r["returned_provider"],
                      finish_reason=r and r["finish_reason"], content=r and r["content"], reasoning_tokens=r and r["reasoning_tokens"],
                      completion_tokens=r and r["completion_tokens"], cost=r and r["cost"],
                      ok=bool(r) and r["returned_model"] == D.ROUTES[m]["model"] and r["returned_provider"] == D.ROUTES[m]["provider_name"])
    write(exp / "preflight_routes.json", dict(prices_usd_per_token=D.PRICES, prices_source="OpenRouter /models/<id>/endpoints, 2026-12-15",
                                               worst_call_usd={m: D.worst_call_usd(m) for m in D.MODELS}, worst_block_usd=D.worst_block_usd(),
                                               routes=out, passed=all(v["ok"] for v in out.values())))
    return out


def run1(exp=None, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    st = make_store(exp, "stage1", cap, **kwargs(transport, sleep, log))
    try:
        pool(st, D.qual_jobs())
    except (SpendStop, RouteMismatch) as e:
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
    except (SpendStop, RouteMismatch) as e:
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
    except (SpendStop, RouteMismatch) as e:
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


def freeze2(exp=None):
    exp = Path(exp or D.EXP)
    q = json.loads((exp / "qualification.json").read_text(encoding="utf-8"))
    assert q["passed"]
    stim = q["stim"]
    prompts = {f"{f}|{t}|{c}": D.cell_message(f, t, c, stim) for f, t, c in D.CELLS}
    rec = dict(tag=D.TAG, frozen_at=now(), stim=stim, schedule=D.schedule(), prompts=prompts,
               prompts_sha256={k: D.sha(v) for k, v in prompts.items()}, spent_usd=round(spent_all(exp), 6),
               remaining_usd=round(D.SPEND_CAP_USD - spent_all(exp), 6), worst_block_usd=round(D.worst_block_usd(), 4),
               hashes=stage1_hashes(exp))
    write(exp / "freeze2.json", rec)
    return rec


def committed(exp, repo=None):
    fp = Path(exp) / "freeze2.json"
    repo = Path(repo) if repo else D.REPO
    rel = fp.resolve().relative_to(repo.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=repo, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == fp.read_bytes().replace(b"\r\n", b"\n")


def block_cost(st, b):
    sched = D.schedule()
    return sum((st.done.get(D.forecast_id(f, t, c, b)) or {}).get("cost") or 0 for f, t, c in sched[b])


def gate(st, blocks):
    sched = D.schedule()
    out = {}
    for fc in D.MODELS:
        recs = [st.done.get(D.forecast_id(f, t, c, b)) for b in blocks for f, t, c in sched[b] if f == fc]
        codes = [D.parse_trio(r)[1] for r in recs]
        out[fc] = dict(n=len(recs), valid=codes.count("ok"), truncated=codes.count("truncated"), codes=dict(Counter(codes)))
    passed = all(v["valid"] >= D.GATE_VALID_MIN and v["truncated"] <= D.GATE_TRUNC_MAX for v in out.values())
    return dict(per_forecaster=out, passed=passed)


def run2(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    rec = json.loads((exp / "freeze2.json").read_text(encoding="utf-8"))
    assert rec["hashes"] == stage1_hashes(exp), "stage-1 artifacts differ from freeze2.json"
    if require_commit and not committed(exp):
        raise SystemExit("freeze2.json is not committed at HEAD; commit the second freeze before any forecast call")
    stim = rec["stim"]
    st = make_store(exp, "stage2", cap, **kwargs(transport, sleep, log))
    capv = D.SPEND_CAP_USD if cap is None else cap
    costs, decisions = [], []
    for b in range(D.N_BLOCKS):
        spent = spent_all(exp)
        ok, need = D.block_allowed(spent - (D.SPEND_CAP_USD - capv), costs)
        decisions.append(dict(block=b + 1, spent_usd=round(spent, 6), remaining_usd=round(capv - spent, 6), required_usd=need, start=ok))
        if not ok:
            _mark(exp, status, "stop", reason=f"block {b + 1} cannot safely fit: remaining {capv - spent:.4f} < required {need}",
                  blocks_completed=b, decisions=decisions)
            write(exp / "blocks.json", dict(decisions=decisions, block_costs=costs))
            return status
        try:
            pool(st, D.block_jobs(b, stim, rec["schedule"]))
        except (SpendStop, RouteMismatch) as e:
            _mark(exp, status, "stop", reason=repr(e), blocks_completed=b, decisions=decisions)
            write(exp / "blocks.json", dict(decisions=decisions, block_costs=costs))
            return status
        costs.append(block_cost(st, b))
        if b + 1 == D.INITIAL_BLOCKS:
            g = gate(st, range(D.INITIAL_BLOCKS))
            mean = sum(costs) / len(costs)
            proj = dict(mean_block_usd=round(mean, 6), remaining_blocks=D.N_BLOCKS - D.INITIAL_BLOCKS,
                        projected_remaining_usd_with_reserve=round((1 + D.RESERVE_FRACTION) * mean * (D.N_BLOCKS - D.INITIAL_BLOCKS), 4),
                        remaining_budget_usd=round(capv - spent_all(exp), 4), worst_block_usd=round(D.worst_block_usd(), 4))
            write(exp / "gate.json", dict(gate=g, projection=proj))
            _mark(exp, status, "gate", passed=g["passed"], projection=proj)
            if not g["passed"]:
                _mark(exp, status, "stop", reason="initial-block gate failed (validity or truncation); not extended", blocks_completed=b + 1)
                write(exp / "blocks.json", dict(decisions=decisions, block_costs=costs))
                return status
    write(exp / "blocks.json", dict(decisions=decisions, block_costs=costs))
    _mark(exp, status, "done", blocks_completed=D.N_BLOCKS)
    return status

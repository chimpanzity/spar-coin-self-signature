"""Experiment 73 paid run, two stages with a committed second freeze between them.

run1: 26 stage-1 calls (10 sources + 3 diagnostics per model, seeded interleaved order) -> bank.json, disclosure.json, prompts_stage2.md.
freeze2 (offline): hashes of those files and the stage-1 raw files -> freeze2.json, which must be committed at HEAD before run2.
run2: up to 120 forecasts (seeded interleaved order).
The Store base (ledger, durable call ids, resume), transport and bounded technical retries are Experiments 55-66's
(`safetypop_or.runner.Store`, `gap_probe.openrouter.send`), imported unaltered; `call` is re-implemented here for this experiment's
routes (no reasoning or temperature parameter, max_tokens 16000, first-party endpoint, no fallbacks). Both stages and the preflight share one cap.
"""

from __future__ import annotations

import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spar_dynamic.fable_astra_selfpred import design as D
from spar_dynamic.gap_probe.openrouter import send
from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.safetypop_or import runner as R55

SpendStop, RouteMismatch, jl, now, msgs_sha = R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
STAGES = ("stage1", "stage2")
PREFLIGHT = "preflight_routes.json"


def body(route, messages):
    r = D.ROUTES[route]
    return dict(model=r["model"], messages=messages, max_tokens=D.CAP, usage=dict(include=True),
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True))


class Store(R55.Store):
    def call(self, route, messages, call_id, stage):
        sha = msgs_sha(messages)
        with self.lock:
            if call_id in self.done:
                if self.done[call_id]["messages_sha256"] != sha:
                    raise RuntimeError(f"resume mismatch for {call_id}")
                return self.done[call_id]
            if self.stop:
                raise SpendStop("stopped")
            if self.spent + D.CALL_RESERVE_USD > self.cap_usd:
                self.stop = True
                raise SpendStop(f"spend {self.spent:.4f} + reserve would exceed cap {self.cap_usd}")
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
                   requested_model=r["model"], requested_endpoint=r["endpoint"], requested_reasoning=None, requested_temperature=None,
                   system_message=None, max_tokens=D.CAP, returned_model=js.get("model"), returned_provider=js.get("provider"),
                   response_id=js.get("id"), content=msg.get("content"), refusal=msg.get("refusal"),
                   reasoning_present=bool(msg.get("reasoning") or msg.get("reasoning_details")),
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
        self.log(f"{call_id} -> {(rec['content'] or '')[:60]!r} ${rec['cost']}")
        if rec["returned_model"] != r["model"] or rec["returned_provider"] != r["provider_name"]:
            self.stop = True
            raise RouteMismatch(f"{call_id}: returned {rec['returned_model']} / {rec['returned_provider']}")
        return rec


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


def ledger_total(root):
    return sum(x.get("cost") or 0 for x in jl(Path(root) / "raw" / "ledger.jsonl"))


def prior(exp):
    p = Path(exp) / PREFLIGHT
    return sum(r.get("cost") or 0 for r in json.loads(p.read_text(encoding="utf-8"))) if p.exists() else 0.0


def spent_all(exp):
    return prior(exp) + sum(ledger_total(Path(exp) / s) for s in STAGES)


def make_store(exp, stage, cap=None, **kw):
    exp = Path(exp)
    others = prior(exp) + sum(ledger_total(exp / s) for s in STAGES if s != stage)
    return Store(exp / stage, cap_usd=(D.SPEND_CAP_USD if cap is None else cap) - D.INFLIGHT_MARGIN_USD - others, **kw)


def pool(st, jobs):
    errs = []

    def one(j):
        m, msg, cid, stage = j
        try:
            st.call(m, [dict(role="user", content=msg)], cid, stage)
        except SpendStop:
            pass
        except RouteMismatch as e:
            errs.append(e)
    with ThreadPoolExecutor(D.WORKERS) as ex:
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
    kw = dict(log=log)
    if transport is not None:
        kw["transport"] = transport
    if sleep is not None:
        kw["sleep"] = sleep
    return kw


def run1(exp=None, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    st = make_store(exp, "stage1", cap, **kwargs(transport, sleep, log))
    try:
        pool(st, D.stage1_jobs())
        _mark(exp, status, "stage1", n=len(st.done))
    except (SpendStop, RouteMismatch) as e:
        _mark(exp, status, "stop", reason=repr(e))
        return status
    b = D.bank(st.done)
    disc = D.disclosure(b)
    write(exp / "bank.json", b)
    write(exp / "disclosure.json", disc)
    (exp / "prompts_stage2.md").write_text(D.render_stage2(disc), encoding="utf-8", newline="\n")
    _mark(exp, status, "bank_frozen_pending_commit", disclosure=disc, planned_forecasts=len(D.stage2_jobs(disc)))
    return status


def stage1_hashes(exp):
    exp = Path(exp)
    files = [exp / "bank.json", exp / "disclosure.json", exp / "prompts_stage2.md", exp / "stage1" / "raw" / "calls.jsonl",
             exp / "stage1" / "raw" / "ledger.jsonl"]
    return {f.relative_to(exp).as_posix(): D66.lf_sha(f) for f in files if f.exists()}


def freeze2(exp=None):
    exp = Path(exp or D.EXP)
    disc = json.loads((exp / "disclosure.json").read_text(encoding="utf-8"))
    rec = dict(tag=D.TAG, frozen_at=now(), disclosure=disc, planned_cells=[list(c) for c in D.planned_cells(disc)],
               n_forecast_calls=len(D.stage2_jobs(disc)), hashes=stage1_hashes(exp))
    write(exp / "freeze2.json", rec)
    return rec


def committed(exp, repo=None):
    fp = Path(exp) / "freeze2.json"
    repo = Path(repo) if repo else D.REPO
    rel = fp.resolve().relative_to(repo.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=repo, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == fp.read_bytes().replace(b"\r\n", b"\n")


def run2(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    rec = json.loads((exp / "freeze2.json").read_text(encoding="utf-8"))
    assert rec["hashes"] == stage1_hashes(exp), "stage-1 artifacts differ from freeze2.json"
    if require_commit and not committed(exp):
        raise SystemExit("freeze2.json is not committed at HEAD; commit the second freeze before any forecast call")
    st = make_store(exp, "stage2", cap, **kwargs(transport, sleep, log))
    try:
        pool(st, D.stage2_jobs(rec["disclosure"]))
        _mark(exp, status, "done", n=len(st.done))
    except (SpendStop, RouteMismatch) as e:
        _mark(exp, status, "stop", reason=repr(e))
    return status

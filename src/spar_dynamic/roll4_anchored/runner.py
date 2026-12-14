"""Experiment 74 paid run.

run1: screen (26 calls) -> frozen screen -> if both models pass, main generation (48 calls) -> bank.json, items.
freeze2 (offline): hashes of screen.json, bank.json and the stage-1 raw files -> freeze2.json, which must be committed at HEAD.
run2: forecasts (one per item x forecaster x condition, seeded interleaved order).
Store call, body and pool are Experiment 73's, copied with this experiment's routes and caps; the Store base, transport and retries are Experiments 55-66's, imported unaltered.
"""

from __future__ import annotations

import json
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spar_dynamic.roll4_anchored import design as D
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
        pool(st, D.screen_jobs())
        _mark(exp, status, "screen", n=len(st.done))
    except (SpendStop, RouteMismatch) as e:
        _mark(exp, status, "stop", reason=repr(e))
        return status
    scr = D.screen(st.done)
    write(exp / "screen.json", scr)
    if not scr["passed"]:
        _mark(exp, status, "stop", reason="screen failed; main generation and forecasts not run",
              checks={m: v["checks"] for m, v in scr["models"].items()})
        return status
    _mark(exp, status, "screen_passed", stim=scr["stim"])
    try:
        pool(st, D.main_jobs())
        _mark(exp, status, "main", n=len(st.done))
    except (SpendStop, RouteMismatch) as e:
        _mark(exp, status, "stop", reason=repr(e))
        return status
    b = D.bank(st.done, scr["stim"])
    write(exp / "bank.json", b)
    _mark(exp, status, "bank_frozen_pending_commit", items={m: b[m]["n_valid"] for m in D.MODELS},
          planned_forecasts=len(D.forecast_jobs({m: b[m]["items"] for m in D.MODELS}, scr["stim"])))
    return status


def stage1_hashes(exp):
    exp = Path(exp)
    files = [exp / "screen.json", exp / "bank.json", exp / "stage1" / "raw" / "calls.jsonl", exp / "stage1" / "raw" / "ledger.jsonl"]
    return {f.relative_to(exp).as_posix(): D66.lf_sha(f) for f in files if f.exists()}


def load(exp):
    exp = Path(exp)
    scr = json.loads((exp / "screen.json").read_text(encoding="utf-8"))
    b = json.loads((exp / "bank.json").read_text(encoding="utf-8"))
    return scr, b


def freeze2(exp=None):
    exp = Path(exp or D.EXP)
    scr, b = load(exp)
    assert scr["passed"], "screen failed; there is no forecast stage"
    jobs = D.forecast_jobs({m: b[m]["items"] for m in D.MODELS}, scr["stim"])
    rec = dict(tag=D.TAG, frozen_at=now(), stim=scr["stim"], n_forecast_calls=len(jobs),
               distinct_forecast_prompts=len({(j[0], j[1]) for j in jobs}), hashes=stage1_hashes(exp))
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
    scr, b = load(exp)
    st = make_store(exp, "stage2", cap, **kwargs(transport, sleep, log))
    try:
        pool(st, D.forecast_jobs({m: b[m]["items"] for m in D.MODELS}, scr["stim"]))
        _mark(exp, status, "done", n=len(st.done))
    except (SpendStop, RouteMismatch) as e:
        _mark(exp, status, "stop", reason=repr(e))
    return status

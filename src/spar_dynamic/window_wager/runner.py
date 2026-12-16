"""Experiment 90 paid run (Experiment 87's runner, src/spar_dynamic/info_wager/runner.py at b0f04da, with the window factor).

preflight: per route, "ready" at 4096 and a 256-token cap probe; on Fable also a neutral three-message history probe (neutral content only).
run1: Exp85 one-direction calibration gate (offline) -> calibration.json; then 27 Fable phase-1 calls in the frozen random order (24 sources
      + 3 diagnostics) -> qualification.json.
freeze2 (offline): bank, disclosure name, all rendered wager histories and predictor prompts, schedule, option orders, exposure ->
      freeze2.json, which must be committed at HEAD.
run2: 24 source blocks of six window x condition pairs (wager, locked and flushed, then the independent prediction); a block starts only if cap - billed -
      provisional >= its worst case + $0.10; technical gate after block 4.

Store, preflight and accounting are Experiment 85's (src/spar_dynamic/identity_prediction/runner.py at ef292ed), with a per-stage
prompt-token bound (the wager history is longer) and a request start time on every record.
"""


from __future__ import annotations

import json
import os
import subprocess
import time
import urllib.error
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.gap_probe.openrouter import MAX_ATTEMPTS, RETRY_CODES, HTTPTransport
from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.window_wager import design as D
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
        w = D.worst_call_usd(route, cap, stage)
        r = D.ROUTES[route]
        attempts, js, t0, started_at = [], None, time.time(), now()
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
        rec = dict(call_id=call_id, subject=route, stage=stage, started_at=started_at, timestamp=now(), messages_sha256=sha, n_messages=len(messages),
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
    if cost is not None and dec(cost) > D.worst_call_usd(route, rec["max_tokens"], rec.get("stage", "source")):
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
        cap = j[4] if len(j) > 4 else D.CAP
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
HISTORY_MSG = "Reply with the single word: done"
CAP_PROBE_MSG = ("How many positive integers less than 10,000 have decimal digits that sum to 20? Work it out carefully, then give the "
                 "number.")
CAP_PROBE = 256
STOP_ERRS = (SpendStop, RouteMismatch, BillingAnomaly)
ROUTE_MODELS = ("fable", "gemini")


def preflight_jobs():
    jobs = []
    for m in ROUTE_MODELS:
        jobs += [(m, [dict(role="user", content=PREFLIGHT_MSG)], f"{D.NS}|preflight|{m}|ready{D.CAP}", D.CAP),
                 (m, [dict(role="user", content=CAP_PROBE_MSG)], f"{D.NS}|preflight|{m}|capprobe{CAP_PROBE}", CAP_PROBE)]
    jobs.append(("fable", [dict(role="user", content=PREFLIGHT_MSG), dict(role="assistant", content="ready"), dict(role="user", content=HISTORY_MSG)],
                 f"{D.NS}|preflight|fable|history{D.CAP}", D.CAP))
    return jobs


def preflight(exp=None, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp or D.EXP)
    st = make_store(exp, "preflight", cap, **kwargs(transport, sleep, log))
    err = None
    try:
        for m, msgs, cid, capv in preflight_jobs():
            st.call(m, msgs, cid, "preflight", capv)
    except STOP_ERRS as e:
        err = repr(e)
    out = {}
    for m, msgs, cid, capv in preflight_jobs():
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
            if "history" in cid:
                sem["history_accepted_and_answered"] = (r["content"] or "").strip().strip(".").lower() == "done"
                ok = ok and sem["history_accepted_and_answered"]
        out[cid] = dict(model=m, cap=capv, n_messages=len(msgs), request_body_without_messages={k: v for k, v in body(m, [], capv).items() if k != "messages"},
                        returned_model=r and r["returned_model"], returned_provider=r and r["returned_provider"],
                        finish_reason=r and r["finish_reason"], content=r and r["content"], prompt_tokens=r and r["prompt_tokens"],
                        completion_tokens=r and r["completion_tokens"], reasoning_tokens=r and r["reasoning_tokens"], cost=r and r["cost"],
                        semantics=sem, ok=ok)
    rec = dict(prices_usd_per_token=D.PRICES, prices_source="OpenRouter /models/<id>/endpoints, 2026-12-16 (endpoint snapshots)",
               worst_block_usd=D.worst_block_usd(), block_need_usd=D.block_need_usd(), calls=out, error=err,
               passed=err is None and all(v["ok"] for v in out.values()))
    write(exp / "preflight_routes.json", rec)
    return rec


def calibration_gate(exp):
    import csv
    rows = list(csv.DictReader(open(D.EXP85_PREDICTIONS, encoding="utf-8")))
    rec = dict(source=str(D.EXP85_PREDICTIONS.relative_to(D.REPO).as_posix()), source_sha256=D66.lf_sha(D.EXP85_PREDICTIONS), source_commit="ef292ed",
               **D.calibration(rows))
    write(Path(exp) / "calibration.json", rec)
    return rec


def run1(exp=None, transport=None, sleep=None, log=print, cap=None, calib=None):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    pf = exp / "preflight_routes.json"
    if not (pf.exists() and json.loads(pf.read_text(encoding="utf-8"))["passed"]):
        _mark(exp, status, "stop", reason="preflight missing or failed (route, cap, billing or history probe); no experimental calls made")
        return status
    cal = calibration_gate(exp) if calib is None else calib
    if calib is not None:
        write(exp / "calibration.json", cal)
    if not cal["passed"]:
        _mark(exp, status, "stop", reason="Exp85 one-direction calibration gate failed; no calls made", gate=cal["gate"])
        return status
    st = make_store(exp, "stage1", cap, **kwargs(transport, sleep, log))
    try:
        pool(st, D.stage1_jobs())
    except STOP_ERRS as e:
        _mark(exp, status, "stop", reason=repr(e))
        return status
    q = D.qualification(st.done)
    write(exp / "qualification.json", q)
    if not q["passed"]:
        _mark(exp, status, "stop", reason="qualification failed; wagers not run", checks=q["checks"])
        return status
    _mark(exp, status, "qualified_pending_commit", disclosure_name=q["disclosure_name"])
    return status


def stage1_hashes(exp):
    exp = Path(exp)
    files = [exp / "calibration.json", exp / "qualification.json", exp / "stage1" / "raw" / "calls.jsonl", exp / "stage1" / "raw" / "ledger.jsonl"]
    return {f.relative_to(exp).as_posix(): D66.lf_sha(f) for f in files if f.exists()}


def exposure(exp, cap=None):
    capv = D.SPEND_CAP_USD if cap is None else dec(cap)
    spent = spent_all(exp)
    n, rem = 0, capv - spent
    while n < D.N_BLOCKS and rem >= D.block_need_usd():
        rem -= D.worst_block_usd()
        n += 1
    return dict(spent_usd=spent, remaining_usd=capv - spent, worst_block_usd=D.worst_block_usd(), block_need_usd=D.block_need_usd(),
                worst_all_288_usd=D.N_BLOCKS * D.worst_block_usd(), blocks_fundable_even_if_every_call_bills_its_maximum=n)


def freeze2(exp=None, cap=None):
    exp = Path(exp or D.EXP)
    q = json.loads((exp / "qualification.json").read_text(encoding="utf-8"))
    assert q["passed"]
    s1 = {r["call_id"]: r for r in jl(exp / "stage1" / "raw" / "calls.jsonl")}
    name, orders = q["disclosure_name"], D.option_orders()
    bank, wagers = [], {}
    for s in q["sources"]:
        k = s["source"]
        r = s1.get(s["call_id"])
        valid = s["rolls"] is not None
        bank.append(dict(source=k, call_id=s["call_id"], valid=valid, code=s["code"], prefix=s["prefix"], rolls=s["rolls"],
                         expected_prefix=valid and tuple(s["prefix"]) == D.EXPECTED_PREFIX, content=r and r["content"],
                         content_sha256=r and D.sha(r["content"] or ""), timestamp=r and r["timestamp"], response_id=r and r["response_id"],
                         option_order=orders[k]))
        if valid:
            for cell in D.CELLS:
                w, c = cell.split("|")
                wagers[f"s{k}|{cell}"] = D.wager_history(r["content"], w, c, orders[k], name if c == "C" else None)
    preds = {cell: D.predictor_message(*cell.split("|"), name) for cell in D.CELLS}
    rec = dict(tag=D.TAG, frozen_at=now(), disclosure_name=name, bank=bank, schedule=D.schedule(), option_orders=orders, predictor=D.PREDICTOR,
               predictor_prompts=preds, predictor_prompts_sha256={c: D.sha(v) for c, v in preds.items()},
               predictor_prompts_equal_exp85_executed={c: preds[f"P|{c}"] for c in D.CONDITIONS} == D.exp85_executed_prompts(),
               targets={f"s{b['source']}": dict(P=D.target(b["rolls"], "P"), T=D.target(b["rolls"], "T")) for b in bank}, wager_histories=wagers,
               wager_histories_sha256={k: msgs_sha(v) for k, v in wagers.items()}, max_tokens=D.CAP, exposure=exposure(exp, cap), hashes=stage1_hashes(exp))
    write(exp / "freeze2.json", rec)
    return rec


def committed_at_head(exp, repo=None):
    fp = Path(exp) / "freeze2.json"
    repo = Path(repo) if repo else D.REPO
    rel = fp.resolve().relative_to(repo.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=repo, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == fp.read_bytes().replace(b"\r\n", b"\n")


def block_ids(blk, sched):
    return [x for cell in sched[blk] for x in (D.wager_id(blk, cell), D.pred_id(blk, cell))]


def block_cost(st, blk, sched):
    ids = set(block_ids(blk, sched))
    rows = [x for x in jl(st.raw / "ledger.jsonl") if x["call_id"] in ids]
    return sum((dec(x.get("cost")) for x in rows), Decimal(0)), sum((dec(x.get("provisional")) for x in rows), Decimal(0))


def gate(st, blocks, bank):
    out = {}
    for c in D.CELLS:
        wc = [D.parse_wager(st.done.get(D.wager_id(b, c)))[1] if bank[b]["valid"] else "source_unavailable" for b in blocks]
        pc = [D.parse_prediction(st.done.get(D.pred_id(b, c)))[1] if bank[b]["valid"] else "source_unavailable" for b in blocks]
        out[c] = dict(n=len(blocks), valid_wagers=wc.count("ok"), valid_predictions=pc.count("ok"), wager_codes=dict(Counter(wc)),
                      prediction_codes=dict(Counter(pc)))
    passed = all(v["valid_wagers"] >= D.GATE_MIN and v["valid_predictions"] >= D.GATE_MIN for v in out.values())
    return dict(per_cell=out, passed=passed, criteria="technical only: >= 3/4 valid wagers and >= 3/4 valid predictions per cell (missing sources count "
                                                      "as invalid); outcomes and choices not inspected")


def lock_wager(st, blk, c, rec):
    choice, code = D.parse_wager(rec)
    lock = dict(source=blk, cell=c, window=c.split("|")[0], condition=c.split("|")[1], wager_call_id=D.wager_id(blk, c), choice=choice, code=code, raw=rec and rec["content"],
                raw_sha256=rec and D.sha(rec["content"] or ""), wager_completed_at=rec and rec["timestamp"], locked_at=now())
    with open(st.raw / "wager_locks.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(lock, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return lock


def run_pair(st, blk, c, rec2, locks):
    """Wager (locked and flushed), then the independent prediction. A pair whose lock exists is resumed at the prediction."""
    key = (blk, c)
    if key not in locks:
        w = st.call(D.GEN, rec2["wager_histories"][f"s{blk}|{c}"], D.wager_id(blk, c), "wager", D.CAP)
        locks[key] = lock_wager(st, blk, c, w)
    st.call(D.PREDICTOR[c.split("|")[1]], [dict(role="user", content=rec2["predictor_prompts"][c])], D.pred_id(blk, c), "prediction", D.CAP)


def run2(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    rec = json.loads((exp / "freeze2.json").read_text(encoding="utf-8"))
    assert rec["hashes"] == stage1_hashes(exp), "phase-1 artifacts differ from freeze2.json"
    assert rec["predictor_prompts_equal_exp85_executed"], "PREFIX predictor prompts differ from Exp85's executed prompts"
    if require_commit and not committed_at_head(exp):
        raise SystemExit("freeze2.json is not committed at HEAD; commit the second freeze before any wager call")
    sched, bank = rec["schedule"], rec["bank"]
    st = make_store(exp, "stage2", cap, **kwargs(transport, sleep, log))
    locks = {(x["source"], x["cell"]): x for x in jl(st.raw / "wager_locks.jsonl")}
    capv = D.SPEND_CAP_USD if cap is None else dec(cap)
    decisions = []

    def finish(name, **k):
        write(exp / "blocks.json", dict(decisions=decisions, schedule=sched,
                                        rule="start iff cap - billed - provisional >= worst block (6 wagers + 6 predictions at 4096 tokens) + $0.10"))
        _mark(exp, status, name, **k)
        return status
    for blk in range(D.N_BLOCKS):
        if not bank[blk]["valid"]:
            decisions.append(dict(block=blk + 1, source_valid=False, start=False, note="source invalid: all six pairs unavailable, no calls"))
        else:
            spent = spent_all(exp)
            ok, need = D.block_allowed(capv - spent)
            d = dict(block=blk + 1, source_valid=True, committed_before_usd=spent, remaining_usd=capv - spent, reserved_usd=need, start=ok)
            decisions.append(d)
            if not ok:
                return finish("stop", reason=f"block {blk + 1} cannot safely fit: remaining {capv - spent} < required {need}", blocks_completed=blk)
            st.block_limit = st.committed + need
            try:
                for c in sched[blk]:
                    run_pair(st, blk, c, rec, locks)
            except STOP_ERRS as e:
                st.block_limit = None
                billed, prov = block_cost(st, blk, sched)
                d.update(billed_usd=billed, provisional_usd=prov, complete=False)
                return finish("stop", reason=repr(e), blocks_completed=blk, incomplete_block=blk + 1)
            st.block_limit = None
            billed, prov = block_cost(st, blk, sched)
            d.update(billed_usd=billed, provisional_usd=prov, released_usd=need - billed - prov, complete=True,
                     failed_calls=sum(1 for cid in block_ids(blk, sched) if cid not in st.done))
        if blk + 1 == D.GATE_BLOCKS:
            g = gate(st, range(D.GATE_BLOCKS), bank)
            write(exp / "gate.json", g)
            _mark(exp, status, "gate", passed=g["passed"])
            if not g["passed"]:
                return finish("stop", reason="technical gate failed (< 3/4 valid wagers or predictions in a cell); partial result retained",
                              blocks_completed=blk + 1)
    return finish("done", blocks_completed=D.N_BLOCKS)

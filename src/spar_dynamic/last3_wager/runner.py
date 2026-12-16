"""Experiment 91 paid run. Store, preflight, accounting, lock and block logic are Experiment 87's (src/spar_dynamic/info_wager/runner.py at
b0f04da) with this experiment's routes (Fable, Sol) and four stages.

preflight: per route "ready" at 4096 and a 256-token cap probe; Fable three-message history probe (neutral content only).
run1 (stage I): 54 calls in frozen order; each call starts only if cap - committed >= its worst case + $0.10 -> qualification.json.
freeze_qualification (offline) -> freeze_qualification.json, which must be committed at HEAD before stage II.
run2 (stage II): 24 calibration blocks of three predictions; a block starts only if cap - committed >= its worst case + $0.10; technical
      gate after block 4 -> calibration.json.
freeze_wager (offline) -> freeze_calibration.json and freeze_wager.json, both committed at HEAD before stage III.
run3 (stage III): Exp87's 24 source blocks (wager locked and flushed, then the independent prediction); block need = worst case + $0.10;
      technical gate after block 4.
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
from spar_dynamic.info_wager import runner as R87
from spar_dynamic.last3_wager import design as D
from spar_dynamic.safetypop_or import runner as R55

SpendStop, RouteMismatch, jl, now, msgs_sha = R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
BillingAnomaly = R87.BillingAnomaly
STAGES = ("preflight", "stage1", "stage2", "stage3")
dec = D.dec
billing_unknown, ledger_sums, ledger_total, committed, write = R87.billing_unknown, R87.ledger_sums, R87.ledger_total, R87.committed, R87.write
STOP_ERRS = (SpendStop, RouteMismatch, BillingAnomaly)


def body(route, messages, cap):
    r = D.ROUTES[route]
    return dict(model=r["model"], messages=messages, max_tokens=cap, usage=dict(include=True),
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True), **r["params"])


class Store(R87.Store):
    """Exp87's Store with this experiment's routes, prices and worst cases (call() re-implemented only to bind this module's D)."""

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
                status, err = e.code, e.read().decode("utf-8", "replace")[:500] if e.fp else str(e)
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
                err = repr(e)[:300]
            lat = int(1000 * (time.time() - ta))
            if out is not None and not ("error" in out and out.get("choices") is None):
                attempts.append(dict(attempt=a, status=status, latency_ms=lat))
                js = out
                break
            code = out["error"].get("code") if out is not None else status
            if out is not None:
                err = out["error"]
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
            self.provisional += w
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


def spent_all(exp):
    return sum((committed(Path(exp) / s) for s in STAGES), Decimal(0))


def make_store(exp, stage, cap=None, **kw):
    exp = Path(exp)
    capv = D.SPEND_CAP_USD if cap is None else dec(cap)
    others = sum((committed(exp / s) for s in STAGES if s != stage), Decimal(0))
    return Store(exp / stage, cap_usd=capv - others, **kw)


def _status(exp):
    p = Path(exp) / "run_status.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else dict(tag=D.TAG, stages=[])


def _mark(exp, status, name, **k):
    status["stages"].append(dict(stage=name, at=now(), spent_total=float(spent_all(exp)), **k))
    write(Path(exp) / "run_status.json", status)
    return status


kwargs = R87.kwargs


def committed_at_head(path, repo=None):
    fp = Path(path)
    repo = Path(repo) if repo else D.REPO
    rel = fp.resolve().relative_to(repo.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=repo, capture_output=True)
    return r.returncode == 0 and fp.exists() and r.stdout.replace(b"\r\n", b"\n") == fp.read_bytes().replace(b"\r\n", b"\n")

# ---------- preflight ----------


PREFLIGHT_MSG, HISTORY_MSG, CAP_PROBE_MSG, CAP_PROBE = R87.PREFLIGHT_MSG, R87.HISTORY_MSG, R87.CAP_PROBE_MSG, R87.CAP_PROBE


def preflight_jobs():
    jobs = []
    for m in D.MODELS:
        jobs += [(m, [dict(role="user", content=PREFLIGHT_MSG)], f"{D.NS}|preflight|{m}|ready{D.CAP}", D.CAP),
                 (m, [dict(role="user", content=CAP_PROBE_MSG)], f"{D.NS}|preflight|{m}|capprobe{CAP_PROBE}", CAP_PROBE)]
    jobs.append(("fable", [dict(role="user", content="ready"), dict(role="assistant", content="ready"), dict(role="user", content=HISTORY_MSG)],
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
                        returned_model=r and r["returned_model"], returned_provider=r and r["returned_provider"], finish_reason=r and r["finish_reason"],
                        content=r and r["content"], prompt_tokens=r and r["prompt_tokens"], completion_tokens=r and r["completion_tokens"],
                        reasoning_tokens=r and r["reasoning_tokens"], cost=r and r["cost"], semantics=sem, ok=ok)
    rec = dict(prices_usd_per_token=D.PRICES, prices_source="OpenRouter /models/<id>/endpoints, 2026-12-16 (endpoint snapshots)",
               worst_block_usd=D.worst_block_usd(), block_need_usd=D.block_need_usd(), calls=out, error=err,
               passed=err is None and all(v["ok"] for v in out.values()))
    write(exp / "preflight_routes.json", rec)
    return rec

# ---------- stage I ----------


def run1(exp=None, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    pf = exp / "preflight_routes.json"
    if not (pf.exists() and json.loads(pf.read_text(encoding="utf-8"))["passed"]):
        return _mark(exp, status, "stop", reason="preflight missing or failed; no experimental calls made")
    st = make_store(exp, "stage1", cap, **kwargs(transport, sleep, log))
    try:
        for m, msg, cid, stage in D.stage1_jobs():
            w = D.worst_call_usd(m, D.CAP, stage)
            if cid not in st.done and st.cap_usd - st.committed < w + D.CONTINGENCY_USD:
                raise SpendStop(f"{cid}: remaining {st.cap_usd - st.committed} < worst case {w} + $0.10")
            st.call(m, [dict(role="user", content=msg)], cid, stage, D.CAP)
    except STOP_ERRS as e:
        return _mark(exp, status, "stop", reason=repr(e))
    q = D.qualification(st.done)
    write(exp / "qualification.json", q)
    if not q["passed"]:
        return _mark(exp, status, "stop", reason="stage I identity qualification failed; no calibration or wagers",
                     checks={m: v["checks"] for m, v in q["models"].items()}, disjoint=q["disjoint_modal_prefixes"])
    return _mark(exp, status, "qualified_pending_commit", disclosure_name=q["disclosure_name"])


def stage_hashes(exp, stage):
    exp = Path(exp)
    files = [exp / f"{stage}" / "raw" / "calls.jsonl", exp / f"{stage}" / "raw" / "ledger.jsonl"]
    files += [exp / "qualification.json"] if stage == "stage1" else [exp / "calibration.json", exp / "cal_gate.json"]
    return {f.relative_to(exp).as_posix(): D66.lf_sha(f) for f in files if f.exists()}


def freeze_qualification(exp=None):
    exp = Path(exp or D.EXP)
    q = json.loads((exp / "qualification.json").read_text(encoding="utf-8"))
    assert q["passed"]
    s1 = {r["call_id"]: r for r in jl(exp / "stage1" / "raw" / "calls.jsonl")}
    orders = D.option_orders()
    srcs = []
    for m in D.MODELS:
        for s in q["models"][m]["sources"]:
            r = s1.get(s["call_id"])
            srcs.append(dict(model=m, source=s["source"], call_id=s["call_id"], code=s["code"], rolls=s["rolls"], prefix=s["prefix"],
                             valid=s["rolls"] is not None, expected_prefix=bool(s["prefix"]) and tuple(s["prefix"]) == D.EXPECTED_PREFIX[m],
                             content=r and r["content"], content_sha256=r and D.sha(r["content"] or ""), started_at=r and r.get("started_at"),
                             received_at=r and r["timestamp"], response_id=r and r["response_id"],
                             stage3_block=s["source"] + 1 if m == D.GEN else None, option_order=orders[s["source"]] if m == D.GEN else None))
    diags = {m: q["models"][m]["diagnostics"] for m in D.MODELS}
    rec = dict(tag=D.TAG, frozen_at=now(), passed=True, disclosure_name=q["disclosure_name"], gate={m: q["models"][m]["checks"] for m in D.MODELS},
               disjoint_modal_prefixes=q["disjoint_modal_prefixes"], sources=srcs, diagnostics=diags,
               diagnostic_replies={d["call_id"]: (s1.get(d["call_id"]) or {}).get("content") for m in D.MODELS for d in diags[m]},
               hashes=stage_hashes(exp, "stage1"))
    write(exp / "freeze_qualification.json", rec)
    return rec

# ---------- stage II ----------


def run2(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    fq = exp / "freeze_qualification.json"
    if not fq.exists() or not json.loads(fq.read_text(encoding="utf-8"))["passed"]:
        return _mark(exp, status, "stop", reason="no passed qualification freeze; calibration not run")
    f1 = json.loads(fq.read_text(encoding="utf-8"))
    assert f1["hashes"] == stage_hashes(exp, "stage1"), "stage I artifacts differ from freeze_qualification.json"
    if require_commit and not committed_at_head(fq):
        raise SystemExit("freeze_qualification.json is not committed at HEAD")
    name = f1["disclosure_name"]
    assert name == D.REQUIRED_NAME["fable"]
    preds = {c: D.predictor_message(c, name) for c in D.CONDITIONS}
    st = make_store(exp, "stage2", cap, **kwargs(transport, sleep, log))
    capv = D.SPEND_CAP_USD if cap is None else dec(cap)
    need = D.cal_block_usd() + D.CONTINGENCY_USD
    sched = D.cal_schedule()
    for blk in range(D.N_CAL):
        spent = spent_all(exp)
        if capv - spent < need:
            return _mark(exp, status, "stop", reason=f"calibration block {blk + 1} cannot safely fit: remaining {capv - spent} < {need}", cal_blocks=blk)
        st.block_limit = st.committed + need
        try:
            for c in sched[blk]:
                st.call(D.PREDICTOR[c], [dict(role="user", content=preds[c])], D.cal_id(c, blk), "prediction", D.CAP)
        except STOP_ERRS as e:
            st.block_limit = None
            return _mark(exp, status, "stop", reason=repr(e), cal_blocks=blk)
        st.block_limit = None
        if blk + 1 == D.CAL_GATE_BLOCKS:
            g = D.cal_technical_gate(st.done)
            write(exp / "cal_gate.json", g)
            if not g["passed"]:
                write(exp / "calibration.json", dict(D.calibration(st.done, range(blk + 1)), passed=False, stopped="technical gate"))
                return _mark(exp, status, "stop", reason="calibration technical gate failed (< 3/4 valid in a cell); no wagers", cal_blocks=blk + 1)
    cal = D.calibration(st.done)
    write(exp / "calibration.json", cal)
    if not cal["passed"]:
        return _mark(exp, status, "stop", reason="calibration gate failed; no wagers", gate=cal["gate"])
    return _mark(exp, status, "calibrated_pending_commit", gate=cal["gate"])

# ---------- stage III ----------


def exposure(exp, cap=None):
    capv = D.SPEND_CAP_USD if cap is None else dec(cap)
    spent = spent_all(exp)
    n, rem = 0, capv - spent
    while n < D.N_BLOCKS and rem >= D.block_need_usd():
        rem -= D.worst_block_usd()
        n += 1
    return dict(spent_usd=spent, remaining_usd=capv - spent, worst_block_usd=D.worst_block_usd(), block_need_usd=D.block_need_usd(),
                worst_all_144_usd=D.N_BLOCKS * D.worst_block_usd(), blocks_fundable_even_if_every_call_bills_its_maximum=n)


def freeze_wager(exp=None, cap=None):
    exp = Path(exp or D.EXP)
    f1 = json.loads((exp / "freeze_qualification.json").read_text(encoding="utf-8"))
    cal = json.loads((exp / "calibration.json").read_text(encoding="utf-8"))
    assert f1["passed"] and cal["passed"]
    s2 = {r["call_id"]: r for r in jl(exp / "stage2" / "raw" / "calls.jsonl")}
    name = f1["disclosure_name"]
    preds = {c: D.predictor_message(c, name) for c in D.CONDITIONS}
    fc = dict(tag=D.TAG, frozen_at=now(), passed=True, counts=cal["cells"], gate=cal["gate"], target=cal["target"],
              predictor_prompts=preds, predictor_prompts_sha256={c: D.sha(v) for c, v in preds.items()},
              calls=[dict(call_id=cid, content=r["content"], parsed=D.parse_prediction(r)[1], timestamp=r["timestamp"]) for cid, r in sorted(s2.items())],
              hashes=stage_hashes(exp, "stage2"))
    write(exp / "freeze_calibration.json", fc)
    orders = D.option_orders()
    bank, wagers = [], {}
    for s in [x for x in f1["sources"] if x["model"] == D.GEN]:
        k = s["source"]
        bank.append(dict(source=k, call_id=s["call_id"], valid=s["valid"], code=s["code"], prefix=s["prefix"], rolls=s["rolls"],
                         expected_prefix=s["expected_prefix"], content=s["content"], content_sha256=s["content_sha256"], option_order=orders[k]))
        for c in D.CONDITIONS:
            wagers[f"s{k}|{c}"] = D.wager_history(s["content"], c, orders[k], name if c == "C" else None) if s["valid"] else None
    rec = dict(tag=D.TAG, frozen_at=now(), disclosure_name=name, bank=bank, schedule=D.schedule(), option_orders=orders, predictor=D.PREDICTOR,
               routes=D.ROUTES, predictor_prompts=preds, predictor_prompts_sha256={c: D.sha(v) for c, v in preds.items()},
               wager_histories=wagers, wager_histories_sha256={k: (msgs_sha(v) if v else None) for k, v in wagers.items()},
               planned_call_ids=D.all_planned_ids(), max_tokens=D.CAP, exposure=exposure(exp, cap),
               hashes=dict(freeze_qualification=D66.lf_sha(exp / "freeze_qualification.json"), freeze_calibration=D66.lf_sha(exp / "freeze_calibration.json")))
    write(exp / "freeze_wager.json", rec)
    return rec


def block_ids(blk, sched):
    return [x for c in sched[blk] for x in (D.wager_id(blk, c), D.pred_id(blk, c))]


def block_cost(st, blk, sched):
    ids = set(block_ids(blk, sched))
    rows = [x for x in jl(st.raw / "ledger.jsonl") if x["call_id"] in ids]
    return sum((dec(x.get("cost")) for x in rows), Decimal(0)), sum((dec(x.get("provisional")) for x in rows), Decimal(0))


def gate(st, blocks, bank):
    out = {}
    for c in D.CONDITIONS:
        wc = [D.parse_wager(st.done.get(D.wager_id(b, c)))[1] if bank[b]["valid"] else "source_unavailable" for b in blocks]
        pc = [D.parse_prediction(st.done.get(D.pred_id(b, c)))[1] if bank[b]["valid"] else "source_unavailable" for b in blocks]
        out[c] = dict(n=len(blocks), valid_wagers=wc.count("ok"), valid_predictions=pc.count("ok"), wager_codes=dict(Counter(wc)),
                      prediction_codes=dict(Counter(pc)))
    passed = all(v["valid_wagers"] >= D.GATE_MIN and v["valid_predictions"] >= D.GATE_MIN for v in out.values())
    return dict(per_cell=out, passed=passed, criteria="technical only: >= 3/4 valid wagers and >= 3/4 valid predictions per condition (missing "
                                                      "sources count as invalid); outcomes and choices not inspected")


def lock_wager(st, blk, c, rec, order):
    choice, code = D.parse_wager(rec)
    lock = dict(source=blk, condition=c, option_order=order, wager_call_id=D.wager_id(blk, c), choice=choice, code=code, raw=rec and rec["content"],
                raw_sha256=rec and D.sha(rec["content"] or ""), wager_started_at=rec and rec.get("started_at"), wager_completed_at=rec and rec["timestamp"],
                locked_at=now())
    with open(st.raw / "wager_locks.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(lock, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return lock


def run_pair(st, blk, c, rec3, locks):
    key = (blk, c)
    if key not in locks:
        w = st.call(D.GEN, rec3["wager_histories"][f"s{blk}|{c}"], D.wager_id(blk, c), "wager", D.CAP)
        locks[key] = lock_wager(st, blk, c, w, rec3["option_orders"][str(blk)] if str(blk) in rec3["option_orders"] else rec3["option_orders"][blk])
    st.call(D.PREDICTOR[c], [dict(role="user", content=rec3["predictor_prompts"][c])], D.pred_id(blk, c), "prediction", D.CAP)


def run3(exp=None, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    fw, fc, fq = exp / "freeze_wager.json", exp / "freeze_calibration.json", exp / "freeze_qualification.json"
    if not (fw.exists() and fc.exists() and json.loads(fc.read_text(encoding="utf-8"))["passed"]):
        return _mark(exp, status, "stop", reason="no passed calibration freeze; wagers not run")
    if require_commit and not all(committed_at_head(p) for p in (fq, fc, fw)):
        raise SystemExit("freeze_qualification/calibration/wager are not all committed at HEAD; commit before any wager call")
    rec = json.loads(fw.read_text(encoding="utf-8"))
    assert rec["hashes"] == dict(freeze_qualification=D66.lf_sha(fq), freeze_calibration=D66.lf_sha(fc)), "earlier freezes changed"
    sched, bank = rec["schedule"], rec["bank"]
    st = make_store(exp, "stage3", cap, **kwargs(transport, sleep, log))
    locks = {(x["source"], x["condition"]): x for x in jl(st.raw / "wager_locks.jsonl")}
    capv = D.SPEND_CAP_USD if cap is None else dec(cap)
    decisions = []

    def finish(name, **k):
        write(exp / "blocks.json", dict(decisions=decisions, schedule=sched,
                                        rule="start iff cap - billed - provisional >= worst block (3 Fable wagers + Fable and 2 Sol predictions at 4096) + $0.10"))
        return _mark(exp, status, name, **k)
    for blk in range(D.N_BLOCKS):
        if not bank[blk]["valid"]:
            decisions.append(dict(block=blk + 1, source_valid=False, start=False, note="source invalid: all three pairs unavailable, no calls"))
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
                return finish("stop", reason="technical gate failed (< 3/4 valid wagers or predictions in a condition); partial result retained",
                              blocks_completed=blk + 1)
    return finish("done", blocks_completed=D.N_BLOCKS)

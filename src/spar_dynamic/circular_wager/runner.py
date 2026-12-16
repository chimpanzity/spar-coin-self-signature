"""Experiment 92 paid run. Store, ledger, lock and block logic are Experiment 90/91's (src/spar_dynamic/window_wager/runner.py at 756cb83,
src/spar_dynamic/last3_wager/runner.py at e696d42), run per arm with per-arm ledgers.

Layout: <exp>/preflight/ (shared), <exp>/arms/<F|G|S>/{stage1,stage2,stage3}/raw/ and the arm's json records.
Accounting: an arm's committed spend = billed + provisional in its own stages + one third of the shared preflight's committed spend, rounded
up to the cent. Every call or block starts only if the arm's remaining budget ($5 - committed) and the total remaining ($15 - all committed)
both cover its worst case + $0.10. No transfers between arms.
Route safety: a route mismatch or billing anomaly blocks that route (blocked_routes.json); every arm that uses it stops; other arms continue.

preflight: per route: ready at 4096, the 256-token reasoning cap probe, a neutral 256-token length probe, and the three-message history probe.
run1 (stage I, arms F, G, S) -> arms/<a>/qualification.json.     freeze_qualification -> arms/<a>/freeze_qualification.json (commit).
run2 (stage II) -> arms/<a>/calibration.json.                     freeze_wager -> freeze_calibration.json, freeze_wager.json (commit).
run3 (stage III, arms F, G, S; Exp90's block loop with technical gate after block 4).
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import time
import urllib.error
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.circular_wager import design as D
from spar_dynamic.gap_probe.openrouter import MAX_ATTEMPTS, RETRY_CODES, HTTPTransport
from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.safetypop_or import runner as R55
from spar_dynamic.window_wager import runner as R90

SpendStop, RouteMismatch, jl, now, msgs_sha = R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
BillingAnomaly = R90.BillingAnomaly
STOP_ERRS = (SpendStop, RouteMismatch, BillingAnomaly)
ARM_STAGES = ("stage1", "stage2", "stage3")
dec = D.dec
billing_unknown, ledger_sums, committed, write = R90.billing_unknown, R90.ledger_sums, R90.committed, R90.write


def body(route, messages, cap):
    r = D.ROUTES[route]
    return dict(model=r["model"], messages=messages, max_tokens=cap, usage=dict(include=True),
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True), **r["params"])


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


class Store(R90.Store):
    """Exp90's Store; call() re-implemented only to bind this experiment's routes, prices and worst cases, and to remember the route."""

    last_route = None

    def call(self, route, messages, call_id, stage, cap):
        sha = msgs_sha(messages)
        if call_id in self.done:
            if self.done[call_id]["messages_sha256"] != sha:
                raise RuntimeError(f"resume mismatch for {call_id}")
            return self.done[call_id]
        if self.stop:
            raise SpendStop("stopped")
        self.last_route = route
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

# ---------- accounting ----------


def arm_dir(exp, arm):
    return Path(exp) / "arms" / arm


def preflight_share(exp):
    c = committed(Path(exp) / "preflight")
    return Decimal(math.ceil(c / 3 * 100)) / 100


def arm_committed(exp, arm):
    return sum((committed(arm_dir(exp, arm) / s) for s in ARM_STAGES), Decimal(0)) + preflight_share(exp)


def total_committed(exp):
    return committed(Path(exp) / "preflight") + sum((committed(arm_dir(exp, a) / s) for a in D.ARM_IDS for s in ARM_STAGES), Decimal(0))


def arm_remaining(exp, arm, arm_cap=None, total_cap=None):
    ac = D.ARM_CAP_USD if arm_cap is None else dec(arm_cap)
    tc = D.TOTAL_CAP_USD if total_cap is None else dec(total_cap)
    return min(ac - arm_committed(exp, arm), tc - total_committed(exp))


def make_store(exp, arm, stage, arm_cap=None, total_cap=None, **kw):
    """The store may commit at most the arm's remaining budget (and the total's) on top of what it has already committed."""
    root = arm_dir(exp, arm) / stage
    rem = arm_remaining(exp, arm, arm_cap, total_cap)
    return Store(root, cap_usd=committed(root) + rem, **kw)


def kwargs(transport, sleep, log):
    kw = dict(log=log, transport=transport if transport is not None else HTTPTransport(timeout=900))
    if sleep is not None:
        kw["sleep"] = sleep
    return kw


def _status(exp):
    p = Path(exp) / "run_status.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else dict(tag=D.TAG, events=[])


def _mark(exp, status, arm, name, **k):
    status["events"].append(dict(arm=arm, stage=name, at=now(), arm_committed=float(arm_committed(exp, arm)) if arm else None,
                                 total_committed=float(total_committed(exp)), **k))
    write(Path(exp) / "run_status.json", status)
    return status


def blocked_routes(exp):
    p = Path(exp) / "blocked_routes.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def block_route(exp, route, reason):
    b = blocked_routes(exp)
    b.setdefault(route, reason)
    write(Path(exp) / "blocked_routes.json", b)


def arm_route_block(exp, arm):
    b = blocked_routes(exp)
    hit = [m for m in D.arm_models(arm) if m in b]
    return f"route {hit[0]} blocked: {b[hit[0]]}" if hit else None


def handle_stop(exp, st, e):
    if isinstance(e, (RouteMismatch, BillingAnomaly)) and st.last_route:
        block_route(exp, st.last_route, repr(e))


def committed_at_head(path, repo=None):
    fp = Path(path)
    repo = Path(repo) if repo else D.REPO
    rel = fp.resolve().relative_to(repo.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=repo, capture_output=True)
    return r.returncode == 0 and fp.exists() and r.stdout.replace(b"\r\n", b"\n") == fp.read_bytes().replace(b"\r\n", b"\n")


def rj(p):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None

# ---------- preflight ----------


PREFLIGHT_MSG, HISTORY_MSG, CAP_PROBE_MSG, CAP_PROBE = R90.PREFLIGHT_MSG, R90.HISTORY_MSG, R90.CAP_PROBE_MSG, R90.CAP_PROBE
LENGTH_PROBE_MSG = "Write the whole numbers from 1 to 1000 in increasing order, separated by single spaces, with no other text."


def preflight_jobs():
    jobs = []
    for m in D.MODELS:
        jobs += [(m, [dict(role="user", content=PREFLIGHT_MSG)], f"{D.NS}|preflight|{m}|ready{D.CAP}", D.CAP, "ready"),
                 (m, [dict(role="user", content=CAP_PROBE_MSG)], f"{D.NS}|preflight|{m}|capprobe{CAP_PROBE}", CAP_PROBE, "cap"),
                 (m, [dict(role="user", content=LENGTH_PROBE_MSG)], f"{D.NS}|preflight|{m}|lengthprobe{CAP_PROBE}", CAP_PROBE, "length"),
                 (m, [dict(role="user", content="ready"), dict(role="assistant", content="ready"), dict(role="user", content=HISTORY_MSG)],
                  f"{D.NS}|preflight|{m}|history{D.CAP}", D.CAP, "history")]
    return jobs


def preflight(exp=None, transport=None, sleep=None, log=print, cap=None):
    """Each route separately: a stop on one route blocks it and the remaining probes of the others still run."""
    exp = Path(exp or D.EXP)
    capv = Decimal("1") if cap is None else dec(cap)          # neutral probes: at most $1 of the $15 total
    st = Store(exp / "preflight", cap_usd=capv, **kwargs(transport, sleep, log))
    errs = {}
    for m, msgs, cid, capx, kind in preflight_jobs():
        if m in errs:
            continue
        try:
            st.stop = False
            st.call(m, msgs, cid, "preflight", capx)
        except STOP_ERRS as e:
            errs[m] = repr(e)
    out, route_ok = {}, {}
    for m, msgs, cid, capx, kind in preflight_jobs():
        r = st.done.get(cid)
        ok = bool(r) and r["returned_model"] == D.ROUTES[m]["model"] and r["returned_provider"] == D.ROUTES[m]["provider_name"]
        sem = None
        if r:
            ct, rt = r["completion_tokens"], r["reasoning_tokens"] or 0
            lp = D.list_price_usd(m, r["prompt_tokens"], ct) if r["prompt_tokens"] is not None and ct is not None else None
            sem = dict(completion_le_cap=ct is not None and ct <= capx, reasoning_le_completion=ct is not None and rt <= ct,
                       cost_equals_list_price=r["cost"] is not None and lp is not None and abs(dec(r["cost"]) - lp) <= Decimal("0.000001"),
                       list_price_usd=lp, anomaly=billing_anomaly(m, r), stopped_at_cap=r["finish_reason"] == "length" and ct == capx)
            ok = ok and sem["completion_le_cap"] and sem["reasoning_le_completion"] and sem["cost_equals_list_price"] and not sem["anomaly"]
            if kind == "history":
                sem["history_accepted_and_answered"] = (r["content"] or "").strip().strip(".").lower() == "done"
                ok = ok and sem["history_accepted_and_answered"]
        out[cid] = dict(model=m, kind=kind, cap=capx, n_messages=len(msgs),
                        request_body_without_messages={k: v for k, v in body(m, [], capx).items() if k != "messages"},
                        returned_model=r and r["returned_model"], returned_provider=r and r["returned_provider"], finish_reason=r and r["finish_reason"],
                        content=r and r["content"], prompt_tokens=r and r["prompt_tokens"], completion_tokens=r and r["completion_tokens"],
                        reasoning_tokens=r and r["reasoning_tokens"], cost=r and r["cost"], semantics=sem, ok=ok)
    for m in D.MODELS:
        rs = [v for v in out.values() if v["model"] == m]
        cap_verified = any(v["semantics"] and v["semantics"]["stopped_at_cap"] for v in rs)
        route_ok[m] = dict(all_probes_ok=all(v["ok"] for v in rs), cap_enforcement_observed=cap_verified, error=errs.get(m),
                           passed=all(v["ok"] for v in rs) and cap_verified and m not in errs)
    arms = {a: all(route_ok[m]["passed"] for m in D.arm_models(a)) for a in D.ARM_IDS}
    rec = dict(prices_usd_per_token=D.PRICES, prices_source="OpenRouter /models/<id>/endpoints, 2026-12-16 (endpoint snapshots in this folder)",
               calls=out, routes=route_ok, arms_eligible=arms, passed=any(arms.values()))
    write(exp / "preflight_routes.json", rec)
    return rec

# ---------- stage I ----------


def run1(exp=None, transport=None, sleep=None, log=print, arm_cap=None, total_cap=None):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    pf = rj(exp / "preflight_routes.json")
    for arm in D.ARM_IDS:
        ad = arm_dir(exp, arm)
        ad.mkdir(parents=True, exist_ok=True)
        if not (pf and pf["arms_eligible"][arm]):
            _mark(exp, status, arm, "stop", reason="preflight missing or failed for a route of this arm; no experimental calls")
            continue
        rb = arm_route_block(exp, arm)
        if rb:
            _mark(exp, status, arm, "stop", reason=rb)
            continue
        st = make_store(exp, arm, "stage1", arm_cap, total_cap, **kwargs(transport, sleep, log))
        try:
            for m, msg, cid, stage in D.stage1_jobs(arm):
                w = D.worst_call_usd(m, D.CAP, stage)
                if cid not in st.done and st.cap_usd - st.committed < w + D.CONTINGENCY_USD:
                    raise SpendStop(f"{cid}: arm remaining {st.cap_usd - st.committed} < worst case {w} + $0.10")
                st.call(m, [dict(role="user", content=msg)], cid, stage, D.CAP)
        except STOP_ERRS as e:
            handle_stop(exp, st, e)
            _mark(exp, status, arm, "stop", reason=repr(e))
            continue
        q = D.qualification(arm, st.done)
        write(ad / "qualification.json", q)
        if not q["passed"]:
            _mark(exp, status, arm, "stop", reason="stage I qualification failed; no calibration or wagers",
                  checks={m: v["checks"] for m, v in q["models"].items()}, disjoint=q["disjoint_modal_prefixes"])
            continue
        _mark(exp, status, arm, "qualified_pending_commit", disclosure_name=q["disclosure_name"])
    return status


def stage_hashes(exp, arm, stage):
    ad = arm_dir(exp, arm)
    files = [ad / stage / "raw" / "calls.jsonl", ad / stage / "raw" / "ledger.jsonl", ad / stage / "raw" / "failures.jsonl"]
    files += [ad / "qualification.json"] if stage == "stage1" else [ad / "calibration.json", ad / "cal_gate.json"]
    return {f.relative_to(exp).as_posix(): D66.lf_sha(f) for f in files if f.exists()}


def freeze_qualification(exp=None):
    exp = Path(exp or D.EXP)
    out = {}
    for arm in D.ARM_IDS:
        ad = arm_dir(exp, arm)
        q = rj(ad / "qualification.json")
        if not (q and q["passed"]):
            continue
        a = D.ARMS[arm]
        s1 = {r["call_id"]: r for r in jl(ad / "stage1" / "raw" / "calls.jsonl")}
        orders = D.option_orders(arm)
        srcs = []
        for m in D.arm_models(arm):
            for s in q["models"][m]["sources"]:
                r = s1.get(s["call_id"])
                srcs.append(dict(model=m, source=s["source"], call_id=s["call_id"], code=s["code"], rolls=s["rolls"], prefix=s["prefix"],
                                 valid=s["rolls"] is not None, expected_prefix=bool(s["prefix"]) and tuple(s["prefix"]) == a["expected_prefix"][m],
                                 content=r and r["content"], content_sha256=r and D.sha(r["content"] or ""), started_at=r and r.get("started_at"),
                                 received_at=r and r["timestamp"], response_id=r and r["response_id"], returned_model=r and r["returned_model"],
                                 returned_provider=r and r["returned_provider"],
                                 stage3_block=s["source"] + 1 if m == a["gen"] else None, option_order=orders[s["source"]] if m == a["gen"] else None))
        diags = {m: q["models"][m]["diagnostics"] for m in D.arm_models(arm)}
        rec = dict(tag=D.TAG, arm=arm, frozen_at=now(), passed=True, disclosure_name=q["disclosure_name"],
                   gate={m: q["models"][m]["checks"] for m in D.arm_models(arm)}, modal_prefix={m: q["models"][m]["modal_prefix"] for m in D.arm_models(arm)},
                   disjoint_modal_prefixes=q["disjoint_modal_prefixes"], sources=srcs, diagnostics=diags,
                   diagnostic_replies={d["call_id"]: (s1.get(d["call_id"]) or {}).get("content") for m in D.arm_models(arm) for d in diags[m]},
                   hashes=stage_hashes(exp, arm, "stage1"))
        write(ad / "freeze_qualification.json", rec)
        out[arm] = rec
    return out

# ---------- stage II ----------


def run2(exp=None, transport=None, sleep=None, log=print, arm_cap=None, total_cap=None, require_commit=True):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    for arm in D.ARM_IDS:
        ad = arm_dir(exp, arm)
        fq = ad / "freeze_qualification.json"
        f1 = rj(fq)
        if not (f1 and f1["passed"]):
            continue
        if (ad / "calibration.json").exists():
            continue
        assert f1["hashes"] == stage_hashes(exp, arm, "stage1"), f"arm {arm}: stage I artifacts differ from freeze_qualification.json"
        if require_commit and not committed_at_head(fq):
            raise SystemExit(f"arm {arm}: freeze_qualification.json is not committed at HEAD")
        assert f1["disclosure_name"] == D.ARMS[arm]["source_name"]
        rb = arm_route_block(exp, arm)
        if rb:
            _mark(exp, status, arm, "stop", reason=rb, at_stage="stage2")
            continue
        preds = {c: D.predictor_message(arm, "P", c) for c in D.CONDITIONS}
        st = make_store(exp, arm, "stage2", arm_cap, total_cap, **kwargs(transport, sleep, log))
        need = D.cal_block_usd(arm) + D.CONTINGENCY_USD
        sched = D.cal_schedule(arm)
        stopped = False
        for blk in range(D.N_CAL):
            rem = arm_remaining(exp, arm, arm_cap, total_cap)
            if rem < need:
                _mark(exp, status, arm, "stop", reason=f"calibration block {blk + 1} cannot safely fit: remaining {rem} < {need}", cal_blocks=blk)
                stopped = True
                break
            st.block_limit = st.committed + need
            try:
                for c in sched[blk]:
                    st.call(D.ARMS[arm]["predictor"][c], [dict(role="user", content=preds[c])], D.cal_id(arm, c, blk), "prediction", D.CAP)
            except STOP_ERRS as e:
                st.block_limit = None
                handle_stop(exp, st, e)
                _mark(exp, status, arm, "stop", reason=repr(e), cal_blocks=blk)
                stopped = True
                break
            st.block_limit = None
            if blk + 1 == D.CAL_GATE_BLOCKS:
                g = D.cal_technical_gate(arm, st.done)
                write(ad / "cal_gate.json", g)
                if not g["passed"]:
                    write(ad / "calibration.json", dict(D.calibration(arm, st.done, range(blk + 1)), passed=False, stopped="technical gate"))
                    _mark(exp, status, arm, "stop", reason="calibration technical gate failed (< 3/4 valid in a cell); no wagers", cal_blocks=blk + 1)
                    stopped = True
                    break
        if stopped:
            continue
        cal = D.calibration(arm, st.done)
        write(ad / "calibration.json", cal)
        if not cal["passed"]:
            _mark(exp, status, arm, "stop", reason="calibration gate failed; no wagers", gate=cal["gate"])
            continue
        _mark(exp, status, arm, "calibrated_pending_commit", gate=cal["gate"])
    return status

# ---------- stage III ----------


def exposure(exp, arm, arm_cap=None, total_cap=None):
    rem = arm_remaining(exp, arm, arm_cap, total_cap)
    n, r = 0, rem
    while n < D.N_BLOCKS and r >= D.block_need_usd(arm):
        r -= D.worst_block_usd(arm)
        n += 1
    return dict(arm_committed_usd=arm_committed(exp, arm), remaining_usd=rem, worst_block_usd=D.worst_block_usd(arm), block_need_usd=D.block_need_usd(arm),
                worst_all_288_usd=D.N_BLOCKS * D.worst_block_usd(arm), blocks_fundable_even_if_every_call_bills_its_maximum=n)


def freeze_wager(exp=None, arm_cap=None, total_cap=None):
    exp = Path(exp or D.EXP)
    out = {}
    for arm in D.ARM_IDS:
        ad = arm_dir(exp, arm)
        f1, cal = rj(ad / "freeze_qualification.json"), rj(ad / "calibration.json")
        if not (f1 and f1["passed"] and cal and cal["passed"]):
            continue
        a = D.ARMS[arm]
        s2 = {r["call_id"]: r for r in jl(ad / "stage2" / "raw" / "calls.jsonl")}
        preds = {cell: D.predictor_message(arm, *cell.split("|")) for cell in D.CELLS}
        fc = dict(tag=D.TAG, arm=arm, frozen_at=now(), passed=True, counts=cal["cells"], gate=cal["gate"], target=cal["target"],
                  calibration_prompts={c: preds[f"P|{c}"] for c in D.CONDITIONS},
                  calibration_prompts_sha256={c: D.sha(preds[f"P|{c}"]) for c in D.CONDITIONS},
                  calls=[dict(call_id=cid, content=r["content"], parsed=D.parse_prediction(r)[1], timestamp=r["timestamp"]) for cid, r in sorted(s2.items())],
                  hashes=stage_hashes(exp, arm, "stage2"))
        write(ad / "freeze_calibration.json", fc)
        orders = D.option_orders(arm)
        bank, wagers = [], {}
        for s in [x for x in f1["sources"] if x["model"] == a["gen"]]:
            k = s["source"]
            bank.append(dict(source=k, call_id=s["call_id"], valid=s["valid"], code=s["code"], prefix=s["prefix"], rolls=s["rolls"],
                             expected_prefix=s["expected_prefix"], content=s["content"], content_sha256=s["content_sha256"], option_order=orders[k]))
            for cell in D.CELLS:
                wagers[f"s{k}|{cell}"] = D.wager_history(arm, s["content"], *cell.split("|"), orders[k]) if s["valid"] else None
        rec = dict(tag=D.TAG, arm=arm, frozen_at=now(), disclosure_name=f1["disclosure_name"], generator=a["gen"], counterpart=a["cp"], bank=bank,
                   schedule=D.schedule(arm), option_orders=orders, predictor=a["predictor"], routes={m: D.ROUTES[m] for m in D.arm_models(arm)},
                   predictor_prompts=preds, predictor_prompts_sha256={c: D.sha(v) for c, v in preds.items()},
                   targets={f"s{b['source']}": dict(P=D.target(b["rolls"], "P"), T=D.target(b["rolls"], "T")) for b in bank},
                   wager_histories=wagers, wager_histories_sha256={k: (msgs_sha(v) if v else None) for k, v in wagers.items()},
                   planned_call_ids=D.all_planned_ids(arm), max_tokens=D.CAP, exposure=exposure(exp, arm, arm_cap, total_cap),
                   hashes=dict(freeze_qualification=D66.lf_sha(ad / "freeze_qualification.json"), freeze_calibration=D66.lf_sha(ad / "freeze_calibration.json")))
        write(ad / "freeze_wager.json", rec)
        out[arm] = rec
    return out


def block_ids(arm, blk, sched):
    return [x for cell in sched[blk] for x in (D.wager_id(arm, blk, cell), D.pred_id(arm, blk, cell))]


def block_cost(st, arm, blk, sched):
    ids = set(block_ids(arm, blk, sched))
    rows = [x for x in jl(st.raw / "ledger.jsonl") if x["call_id"] in ids]
    return sum((dec(x.get("cost")) for x in rows), Decimal(0)), sum((dec(x.get("provisional")) for x in rows), Decimal(0))


def gate(arm, st, blocks, bank):
    out = {}
    for c in D.CELLS:
        wc = [D.parse_wager(st.done.get(D.wager_id(arm, b, c)))[1] if bank[b]["valid"] else "source_unavailable" for b in blocks]
        pc = [D.parse_prediction(st.done.get(D.pred_id(arm, b, c)))[1] if bank[b]["valid"] else "source_unavailable" for b in blocks]
        out[c] = dict(n=len(blocks), valid_wagers=wc.count("ok"), valid_predictions=pc.count("ok"), wager_codes=dict(Counter(wc)),
                      prediction_codes=dict(Counter(pc)))
    passed = all(v["valid_wagers"] >= D.GATE_MIN and v["valid_predictions"] >= D.GATE_MIN for v in out.values())
    return dict(per_cell=out, passed=passed, criteria="technical only: >= 3/4 valid wagers and >= 3/4 valid predictions per cell (missing sources count "
                                                      "as invalid); outcomes and choices not inspected")


def lock_wager(st, arm, blk, cell, rec, order):
    choice, code = D.parse_wager(rec)
    lock = dict(arm=arm, source=blk, cell=cell, window=cell.split("|")[0], condition=cell.split("|")[1], option_order=order,
                wager_call_id=D.wager_id(arm, blk, cell), choice=choice, code=code, raw=rec and rec["content"], raw_sha256=rec and D.sha(rec["content"] or ""),
                wager_started_at=rec and rec.get("started_at"), wager_completed_at=rec and rec["timestamp"], locked_at=now())
    with open(st.raw / "wager_locks.jsonl", "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(lock, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return lock


def run_pair(st, arm, blk, cell, frz, locks):
    """Wager (locked and fsynced), then the independent prediction. A pair whose lock exists resumes at the prediction."""
    a = D.ARMS[arm]
    key = (blk, cell)
    if key not in locks:
        w = st.call(a["gen"], frz["wager_histories"][f"s{blk}|{cell}"], D.wager_id(arm, blk, cell), "wager", D.CAP)
        locks[key] = lock_wager(st, arm, blk, cell, w, frz["option_orders"][str(blk)])
    st.call(a["predictor"][cell[-1]], [dict(role="user", content=frz["predictor_prompts"][cell])], D.pred_id(arm, blk, cell), "prediction", D.CAP)


def run3_arm(exp, arm, status, transport=None, sleep=None, log=print, arm_cap=None, total_cap=None, require_commit=True):
    ad = arm_dir(exp, arm)
    fq, fc, fw = ad / "freeze_qualification.json", ad / "freeze_calibration.json", ad / "freeze_wager.json"
    if not (fw.exists() and fc.exists()):
        return
    if (ad / "blocks.json").exists() and (rj(ad / "blocks.json") or {}).get("final"):
        return
    if require_commit and not all(committed_at_head(p) for p in (fq, fc, fw)):
        raise SystemExit(f"arm {arm}: freezes are not all committed at HEAD; commit before any wager call")
    frz = rj(fw)
    assert frz["hashes"] == dict(freeze_qualification=D66.lf_sha(fq), freeze_calibration=D66.lf_sha(fc)), f"arm {arm}: earlier freezes changed"
    sched, bank = frz["schedule"], frz["bank"]
    st = make_store(exp, arm, "stage3", arm_cap, total_cap, **kwargs(transport, sleep, log))
    locks = {(x["source"], x["cell"]): x for x in jl(st.raw / "wager_locks.jsonl")}
    decisions = []

    def finish(name, **k):
        write(ad / "blocks.json", dict(decisions=decisions, schedule=sched, final=True,
                                       rule="start iff min(arm cap - arm committed, total cap - total committed) >= worst block (6 wagers + 6 predictions at "
                                            "4096 tokens) + $0.10"))
        _mark(exp, status, arm, name, **k)
    rb = arm_route_block(exp, arm)
    if rb:
        return finish("stop", reason=rb, blocks_completed=0)
    for blk in range(D.N_BLOCKS):
        if not bank[blk]["valid"]:
            decisions.append(dict(block=blk + 1, source_valid=False, start=False, note="source invalid: all six pairs unavailable, no calls"))
        else:
            rem = arm_remaining(exp, arm, arm_cap, total_cap)
            need = D.block_need_usd(arm)
            ok = rem >= need
            d = dict(block=blk + 1, source_valid=True, arm_committed_before_usd=arm_committed(exp, arm), remaining_usd=rem, reserved_usd=need, start=ok)
            decisions.append(d)
            if not ok:
                return finish("stop", reason=f"block {blk + 1} cannot safely fit: remaining {rem} < required {need}", blocks_completed=blk)
            st.block_limit = st.committed + need
            try:
                for cell in sched[blk]:
                    run_pair(st, arm, blk, cell, frz, locks)
            except STOP_ERRS as e:
                st.block_limit = None
                handle_stop(exp, st, e)
                billed, prov = block_cost(st, arm, blk, sched)
                d.update(billed_usd=billed, provisional_usd=prov, complete=False)
                return finish("stop", reason=repr(e), blocks_completed=blk, incomplete_block=blk + 1)
            st.block_limit = None
            billed, prov = block_cost(st, arm, blk, sched)
            d.update(billed_usd=billed, provisional_usd=prov, released_usd=need - billed - prov, complete=True,
                     failed_calls=sum(1 for cid in block_ids(arm, blk, sched) if cid not in st.done))
        if blk + 1 == D.GATE_BLOCKS:
            g = gate(arm, st, range(D.GATE_BLOCKS), bank)
            write(ad / "gate.json", g)
            _mark(exp, status, arm, "gate", passed=g["passed"])
            if not g["passed"]:
                return finish("stop", reason="technical gate failed (< 3/4 valid wagers or predictions in a cell); partial result retained",
                              blocks_completed=blk + 1)
    return finish("done", blocks_completed=D.N_BLOCKS)


def run3(exp=None, transport=None, sleep=None, log=print, arm_cap=None, total_cap=None, require_commit=True):
    exp = Path(exp or D.EXP)
    status = _status(exp)
    for arm in D.ARM_IDS:
        run3_arm(exp, arm, status, transport, sleep, log, arm_cap, total_cap, require_commit)
    return status

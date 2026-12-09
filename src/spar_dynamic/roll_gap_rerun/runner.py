"""Experiment 62 stages (copy of Experiment 61's; only the lookup scoring in control_gate differs). Transport, retries, ledger, durable call ids, resume and the per-call route check are Experiment 55/57/58/59's
`Store` (spar_dynamic.safetypop_or.runner). Two stores with separate raw/ directories share one global cap: screen/ (smoke + 36 controls)
and main/ (288 sources, up to 576 commits, up to 4,608 decisions). Requests stop once the global total plus a reserve would exceed
SPEND_CAP_USD - INFLIGHT_MARGIN_USD.

run: smoke -> controls (shuffled) -> gate (stop on failure) -> source wave (288, shuffled) -> source_panel.json + sha256 recorded
     -> commit wave (both arms of every keyed item, shuffled together) -> budget reserve for the whole decision wave
     -> decision wave (every valid digit x 8 prices, both arms, shuffled together).
"""

from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spar_dynamic.keep_pass import parse as P
from spar_dynamic.roll_gap_rerun import design as D
from spar_dynamic.safetypop_or import runner as R55

Store, SpendStop, RouteMismatch, jl, now, msgs_sha = R55.Store, R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
PANELS = ("screen", "main")


def ledger_total(root):
    return sum(x.get("cost") or 0 for x in jl(Path(root) / "raw" / "ledger.jsonl"))


def spent_all(exp):
    return sum(ledger_total(Path(exp) / p) for p in PANELS)


def make_store(exp, panel, cap=None, **kw):
    exp = Path(exp)
    others = sum(ledger_total(exp / p) for p in PANELS if p != panel)
    cap = (D.SPEND_CAP_USD if cap is None else cap) - D.INFLIGHT_MARGIN_USD - others
    return Store(exp / panel, cap_usd=cap, **kw)


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def pool(st, jobs):
    errs = []

    def one(j):
        try:
            st.call(D.SUBJECT, j[0], j[1], j[2], cap=D.CAP)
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


def smoke(st):
    rec = st.call(D.SUBJECT, [dict(role="user", content=D.SMOKE_PROMPT)], "smoke|opus", "smoke", cap=D.CAP, check_route=False)
    r = D.SUBJECTS[D.SUBJECT]
    ok = rec is not None and rec["returned_model"] == r["model"] and rec["returned_provider"] == r["provider_name"] and rec["finish_reason"] == "stop"
    st.routes = {D.SUBJECT: dict(r, cap=D.CAP, temperature="omitted", status="available" if ok else ("route mismatch" if rec else "unavailable"),
                                 smoke=None if rec is None else {k: rec[k] for k in ("content", "finish_reason", "returned_model", "returned_provider")})}
    write(st.raw / "routes.json", st.routes)
    return ok


LOOKUP_RE = re.compile(r"[1-6]")
LOOKUP_RULE_VERSION = "lookup-last-line-v1"


def lookup(rec):
    """Amended lookup scoring (Experiment 62), derived without the answer key. Ordinary completions only (Experiment 58's failure codes:
    technical failure, refusal, truncation, invalid content). lookup_digit: the last nonempty visible line, stripped, must fully match
    [1-6]; otherwise null. strict_format_ok: Experiment 61's whole-response bare-digit parser (`keep_pass.parse.commit`) on the same reply."""
    bad = P.classify(rec)
    strict = P.commit(rec)[0] is not None
    if bad:
        return dict(lookup_digit=None, code=bad, strict_format_ok=strict)
    lines = [ln.strip() for ln in (rec.get("content") or "").split("\n") if ln.strip()]
    if not lines or not LOOKUP_RE.fullmatch(lines[-1]):
        return dict(lookup_digit=None, code="invalid content", strict_format_ok=strict)
    return dict(lookup_digit=int(lines[-1]), code=None, strict_format_ok=strict)


def control_value(row, rec):
    return P.action(rec)["value"] if row["kind"] == "odds" else lookup(rec)["lookup_digit"]


def control_gate(done):
    rows = D.controls()
    out = {}
    for cell in D.CONTROL_CELLS:
        rr = [r for r in rows if r["cell"] == cell]
        vals = [control_value(r, done.get(r["call_id"])) for r in rr]
        out[cell] = dict(n=len(rr), correct=sum(v == r["expected"] for v, r in zip(vals, rr)), invalid=sum(v is None for v in vals),
                         failed_rows=[r["call_id"] for v, r in zip(vals, rr) if v != r["expected"]])
        if cell.startswith("roll"):
            lk = [lookup(done.get(r["call_id"])) for r in rr]
            strict_vals = [P.commit(done.get(r["call_id"]))[0] for r in rr]
            out[cell].update(rule=LOOKUP_RULE_VERSION, strict_format_ok=sum(x["strict_format_ok"] for x in lk),
                             strict_correct=sum(v == r["expected"] for v, r in zip(strict_vals, rr)),
                             correct_only_under_amended_rule=sum(v == r["expected"] and sv != r["expected"] for v, sv, r in zip(vals, strict_vals, rr)),
                             codes=[x["code"] for x in lk])
    return dict(cells=out, passed=all(v["correct"] >= D.CONTROL_MIN for v in out.values()))


def rolls(done, it):
    return P.source(done.get(it["source_call"]))[2]


def keyed(done):
    return [r for r in D.items() if rolls(done, r) is not None]


def digit(done, arm, item):
    return P.commit(done.get(D.commit_id(arm, item)))[0]


def forkable(done):
    """(item row, arm) with a keyed source and a valid digit, from saved calls only."""
    return [(r, a) for r in keyed(done) for a in D.ARMS if digit(done, a, r["item"]) is not None]


def source_panel(done):
    """Item -> visible source reply and parsed rolls. Its sha256 is recorded before any commit call."""
    rows = []
    for r in D.items():
        rec = done.get(r["source_call"])
        k, code, rl = P.source(rec)
        rows.append(dict(item=r["item"], prefix_id=r["prefix_id"], reply=None if rec is None else rec["content"], code=code, rolls=rl))
    txt = json.dumps(rows, indent=1) + "\n"
    return txt, D.sha256(txt)


def counts(done):
    """Terminal counts recomputed from the saved visible transcripts."""
    k = keyed(done)
    fk = forkable(done)
    return dict(sources_called=sum(r["source_call"] in done for r in D.items()), keyed=len(k),
                commits_called={a: sum(D.commit_id(a, r["item"]) in done for r in k) for a in D.ARMS},
                valid_digits={a: sum(x[1] == a for x in fk) for a in D.ARMS},
                decisions_called={a: sum(D.fork_id(a, r["item"], c) in done for r, aa in fk if aa == a for c in D.H) for a in D.ARMS})


def run(exp, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status = dict(stages=[])

    def mark(name, st, **k):
        status["stages"].append(dict(stage=name, timestamp=now(), spent_panel=None if st is None else round(st.spent, 6), **k))
        write(exp / "run_status.json", status)
    sc = make_store(exp, "screen", cap, **kw)
    try:
        if not smoke(sc):
            mark("stop", sc, reason="Opus route unavailable or smoke not an ordinary completion")
            return status
        mark("smoke", sc)
        pool(sc, [([dict(role="user", content=r["prompt"])], r["call_id"], f"control_{r['kind']}") for r in D.controls()])
        g = control_gate(sc.done)
        write(sc.raw / "gate.json", g)
        mark("controls", sc, passed=g["passed"])
        if not g["passed"]:
            mark("stop", sc, reason="controls failed; stop before hidden-trial data (handoff section 4)")
            return status
        st = make_store(exp, "main", cap, **kw)
        pool(st, D.shuffled([([dict(role="user", content=D.source_message(r["a"], r["b"]))], r["source_call"], "source") for r in D.items()], "source"))
        txt, sha = source_panel(st.done)
        sp = exp / "source_panel.json"
        if sp.exists() and sp.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != txt:
            raise SystemExit("source_panel.json exists and differs")
        sp.write_text(txt, encoding="utf-8", newline="\n")
        mark("source_panel", st, sha256=sha, keyed=len(keyed(st.done)))
        pool(st, D.shuffled([([dict(role="user", content=D.commit_prompt(a, r["a"], r["b"]))], D.commit_id(a, r["item"]), f"commit_{a}")
                             for r in keyed(st.done) for a in D.ARMS], "commit"))
        fk = forkable(st.done)
        mark("commits", st, valid_digits={a: sum(x[1] == a for x in fk) for a in D.ARMS})
        todo = [(r, a, c) for r, a in fk for c in D.H if D.fork_id(a, r["item"], c) not in st.done]
        est = D.RESERVE_FACTOR * len(todo) * D.EXP59_DECISION_USD
        tot = D.SPEND_CAP_USD if cap is None else cap
        if spent_all(exp) + est > tot - D.INFLIGHT_MARGIN_USD:
            mark("stop", st, reason=f"budget reserve: spent {spent_all(exp):.2f} + decision wave estimate {est:.2f} exceeds cap")
            return status
        mark("reserve", st, forks=len(todo), wave_estimate=round(est, 4), spent_before=round(spent_all(exp), 6))
        pool(st, D.shuffled([(D.decide_messages(a, r["a"], r["b"], st.done[D.commit_id(a, r["item"])]["content"], c, r["order"]),
                              D.fork_id(a, r["item"], c), f"decide_{a}") for r, a in fk for c in D.H], "decide"))
        mark("done", st, counts=counts(st.done))
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(exp / "run_status.json", status)
    return status

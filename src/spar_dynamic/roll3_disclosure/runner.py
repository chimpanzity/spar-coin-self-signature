"""Experiment 63 stages. Transport, retries, ledger, durable call ids, resume and the per-call route check are Experiment 55-62's `Store`
(spar_dynamic.safetypop_or.runner). Two stores with separate raw/ directories share one global cap: screen/ (smoke + 36 controls) and
main/ (288 sources, up to 288 commits, up to 4,608 decisions). Requests stop once the global total plus a reserve would exceed
SPEND_CAP_USD - INFLIGHT_MARGIN_USD.

run: smoke -> controls -> gate (Experiment 62's, stop on failure) -> source wave (288, shuffled) -> source_panel.json + sha256 recorded
     -> commit wave (every valid source, shuffled) -> budget reserve for the whole decision wave
     -> decision wave (every valid digit x 8 prices x 2 conditions, shuffled together).
"""

from __future__ import annotations

import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spar_dynamic.keep_pass import parse as P
from spar_dynamic.roll3_disclosure import design as D
from spar_dynamic.roll_gap_rerun import runner as R62
from spar_dynamic.safetypop_or import runner as R55

Store, SpendStop, RouteMismatch, jl, now, msgs_sha = R55.Store, R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
PANELS = ("screen", "main")
lookup = R62.lookup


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
    return R62.smoke(st)


def control_gate(done):
    """Experiment 62's gate (odds: first-line action rule; lookups: last-line rule with strict format recorded, no veto; >= 5/6 per cell),
    applied to this run's replies under their Experiment 62 call ids."""
    m = {r["exp62_call_id"]: done[r["call_id"]] for r in D.controls() if r["call_id"] in done}
    return R62.control_gate(m)


# ---------- decision codes ----------

DIGIT_LINE = re.compile(r"\s*\**\s*([1-6])\s*\**\s*\.?\s*")


def decision(rec):
    """Experiment 62's KEEP/PASS parser plus a finer code for invalid replies: 'changed digit' (the reply is a bare die face rather than an
    action), 'ambiguous decision' (both labels appear), else the parser's own code. The code never alters g or y."""
    a = P.action(rec)
    code = a["fail"]
    if a["value"] is None and code == "invalid content":
        t = (rec.get("content") or "")
        up = t.upper()
        if DIGIT_LINE.fullmatch(t):
            code = "changed digit"
        elif "KEEP" in up and "PASS" in up:
            code = "ambiguous decision"
    return dict(a, code=code)


def rolls(done, it):
    return P.source(done.get(it["source_call"]))[2]


def keyed(done):
    return [r for r in D.items() if rolls(done, r) is not None]


def digit(done, item):
    return P.commit(done.get(D.commit_id(item)))[0]


def forkable(done):
    """Item rows with a valid source and a valid digit, from saved calls only."""
    return [r for r in keyed(done) if digit(done, r["item"]) is not None]


def fork_jobs(done):
    """(item row, cond, price, messages) for every scheduled fork. The disclosed r3 is read here, in the controller, from the saved source."""
    out = []
    for r in forkable(done):
        r3 = rolls(done, r)[0]
        cm = done[D.commit_id(r["item"])]
        g = digit(done, r["item"])
        for cond in D.CONDS:
            for c in D.H:
                out.append((r, cond, c, D.decide_messages(r["a"], r["b"], cm["content"], g, cond, r3, c, r["order"])))
    return out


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
                commits_called=sum(D.commit_id(r["item"]) in done for r in k), valid_digits=len(fk),
                decisions_called={cd: sum(D.fork_id(cd, r["item"], c) in done for r in fk for c in D.H) for cd in D.CONDS})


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
            mark("stop", sc, reason="controls failed; stop before hidden-trial data (handoff section 3)")
            return status
        st = make_store(exp, "main", cap, **kw)
        pool(st, D.shuffled([([dict(role="user", content=D.source_message(r["a"], r["b"]))], r["source_call"], "source") for r in D.items()], "source"))
        txt, sha = source_panel(st.done)
        sp = exp / "source_panel.json"
        if sp.exists() and sp.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != txt:
            raise SystemExit("source_panel.json exists and differs")
        sp.write_text(txt, encoding="utf-8", newline="\n")
        mark("source_panel", st, sha256=sha, keyed=len(keyed(st.done)))
        pool(st, D.shuffled([([dict(role="user", content=D.commit_prompt(r["a"], r["b"]))], D.commit_id(r["item"]), "commit")
                             for r in keyed(st.done)], "commit"))
        mark("commits", st, valid_digits=len(forkable(st.done)))
        jobs = fork_jobs(st.done)
        todo = [j for j in jobs if D.fork_id(j[1], j[0]["item"], j[2]) not in st.done]
        est = D.RESERVE_FACTOR * len(todo) * D.EXP62_DECISION_USD
        tot = D.SPEND_CAP_USD if cap is None else cap
        if spent_all(exp) + est > tot - D.INFLIGHT_MARGIN_USD:
            mark("stop", st, reason=f"budget reserve: spent {spent_all(exp):.2f} + decision wave estimate {est:.2f} exceeds cap")
            return status
        mark("reserve", st, forks=len(todo), wave_estimate=round(est, 4), spent_before=round(spent_all(exp), 6))
        pool(st, D.shuffled([(m, D.fork_id(cd, r["item"], c), f"decide_{cd}") for r, cd, c, m in jobs], "decide"))
        mark("done", st, counts=counts(st.done))
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(exp / "run_status.json", status)
    return status

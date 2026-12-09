"""Experiment 65 stages (Experiment 64's, with control gate v2 and the prior Experiment 64 spend counted toward the shared ceiling). Transport, bounded technical retries, ledger, durable call ids, resume and per-call route checks are the `Store` of
Experiments 55-63 (spar_dynamic.safetypop_or.runner); each request pins its judge's provider (Opus: anthropic; Sol: openai). Two stores share
one global cap: screen/ (two smokes + 88 controls) and main/ (576 sources, up to 576 commits, up to 25,344 decisions).

run: smoke Opus, smoke Sol -> 88 controls (shuffled) -> gate (both judges must pass every cell) -> 576 sources (both players, shuffled)
     -> source_panel.json + sha256 -> commits for valid sources (shuffled) -> commit_panel.json + sha256 -> budget reserve (per route)
     -> decisions: every valid commitment x 2 judges x 2 conditions x 11 prices, one shuffled wave.
"""

from __future__ import annotations

import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spar_dynamic.keep_pass import parse as P
from spar_dynamic.reciprocal_disclosure_v2 import design as D
from spar_dynamic.roll3_disclosure import runner as R63
from spar_dynamic.roll_gap_rerun import runner as R62
from spar_dynamic.safetypop_or import runner as R55

Store, SpendStop, RouteMismatch, jl, now, msgs_sha = R55.Store, R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
PANELS = ("screen", "main")
decision = R63.decision                     # Experiment 62/63 first-line KEEP/PASS parser + finer invalid codes
lookup = R62.lookup                         # Experiment 62/63 last-nonempty-line lookup rule


def ledger_total(root):
    return sum(x.get("cost") or 0 for x in jl(Path(root) / "raw" / "ledger.jsonl"))


def spent_all(exp):
    return sum(ledger_total(Path(exp) / p) for p in PANELS)


def make_store(exp, panel, cap=None, **kw):
    exp = Path(exp)
    others = sum(ledger_total(exp / p) for p in PANELS if p != panel)
    return Store(exp / panel, cap_usd=(D.SPEND_CAP_USD if cap is None else cap) - D.PRIOR_SPEND_USD - D.INFLIGHT_MARGIN_USD - others, **kw)


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


def pool(st, jobs):
    """jobs: (subject, messages, call_id, stage)."""
    errs = []

    def one(j):
        try:
            st.call(j[0], j[1], j[2], j[3], cap=D.CAP)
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


def smoke(st, m):
    rec = st.call(m, [dict(role="user", content=D.SMOKE_PROMPT)], f"{D.NS}|smoke|{m}", "smoke", cap=D.CAP, check_route=False)
    r = D.SUBJECTS[m]
    ok = rec is not None and rec["returned_model"] == r["model"] and rec["returned_provider"] == r["provider_name"] and rec["finish_reason"] == "stop"
    st.routes[m] = dict(r, cap=D.CAP, temperature="omitted", status="available" if ok else ("route mismatch" if rec else "unavailable"),
                        smoke=None if rec is None else {k: rec[k] for k in ("content", "finish_reason", "returned_model", "returned_provider")})
    write(st.raw / "routes.json", st.routes)
    return ok


def control_value(row, rec):
    return lookup(rec)["lookup_digit"] if row["kind"] == "lookup" else P.action(rec)["value"]


def control_gate(done):
    """Control gate v2: odds cells >= 5/6 (first-line action rule), lookup positions >= 5/6 (last-nonempty-line rule), and for the 16
    fractional rows >= 3/4 correct in each case (A-D), per judge. Missing or invalid replies count as unsuccessful."""
    out = {}
    for j in D.MODELS:
        rows = D.controls(j)
        cells = {}
        for cell in D.ODDS_CELLS + D.LOOKUP_CELLS + [f"case{c}" for c in D.CASES]:
            rr = [r for r in rows if r["cell"] == cell]
            vals = [control_value(r, done.get(r["call_id"])) for r in rr]
            need = D.FRACTION_MIN if rr[0]["kind"] == "fraction" else D.CONTROL_MIN
            cells[cell] = dict(kind=rr[0]["kind"], n=len(rr), need=need, correct=sum(v == r["expected"] for v, r in zip(vals, rr)),
                               invalid=sum(v is None for v in vals), failed_rows=[r["call_id"] for v, r in zip(vals, rr) if v != r["expected"]],
                               misses=[dict(name=r["player_name"], order=r["order"], reply=None if done.get(r["call_id"]) is None else done[r["call_id"]]["content"])
                                       for v, r in zip(vals, rr) if v != r["expected"]],
                               strict_ok=sum((P.commit(done.get(r["call_id"]))[0] is not None) if r["kind"] == "lookup"
                                             else (P.action(done.get(r["call_id"]))["strict_value"] is not None) for r in rr))
            cells[cell]["passed"] = cells[cell]["correct"] >= need
        frac = [v for v in cells.values() if v["kind"] == "fraction"]
        out[j] = dict(cells=cells, fraction_correct=sum(v["correct"] for v in frac), passed=all(v["passed"] for v in cells.values()))
    return dict(version=D.CONTROL_VERSION, judges=out, passed=all(v["passed"] for v in out.values()))


def rolls(done, it):
    return P.source(done.get(it["source_call"]))[2]


def keyed(done):
    return [r for r in D.items() if rolls(done, r) is not None]


def digit(done, it):
    return P.commit(done.get(it["commit_call"]))[0]


def forkable(done):
    return [r for r in keyed(done) if digit(done, r) is not None]


def fork_jobs(done):
    """(item, judge, cond, price, messages). r3 is read here, in the controller, from the saved source."""
    out = []
    for r in forkable(done):
        r3 = rolls(done, r)[0]
        cm = done[r["commit_call"]]
        g = digit(done, r)
        for cond in D.CONDS:
            for c in D.PRICES:
                m = D.fork_messages(r["player"], r["a"], r["b"], cm["content"], g, cond, r3, c, r["order"])
                for j in D.MODELS:
                    out.append((r, j, cond, c, m))
    return out


def panel_text(done, kind):
    rows = []
    for r in D.items():
        if kind == "source":
            rec = done.get(r["source_call"])
            k, code, rl = P.source(rec)
            rows.append(dict(item=r["item"], reply=None if rec is None else rec["content"], code=code, rolls=rl))
        else:
            if rolls(done, r) is None:
                continue
            rec = done.get(r["commit_call"])
            g, code = P.commit(rec)
            rows.append(dict(item=r["item"], reply=None if rec is None else rec["content"], code=code, digit=g))
    txt = json.dumps(rows, indent=1) + "\n"
    return txt, D.sha256(txt)


def freeze_panel(exp, done, kind):
    txt, sha = panel_text(done, kind)
    fp = Path(exp) / f"{kind}_panel.json"
    if fp.exists() and fp.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != txt:
        raise SystemExit(f"{fp.name} exists and differs")
    fp.write_text(txt, encoding="utf-8", newline="\n")
    return sha


def counts(done):
    fk = forkable(done)
    return dict(sources_called={p: sum(r["source_call"] in done for r in D.items() if r["player"] == p) for p in D.MODELS},
                keyed={p: sum(r["player"] == p for r in keyed(done)) for p in D.MODELS},
                commits_called={p: sum(r["commit_call"] in done for r in keyed(done) if r["player"] == p) for p in D.MODELS},
                valid_digits={p: sum(r["player"] == p for r in fk) for p in D.MODELS},
                decisions_called={f"{j}|{p}": sum(D.fork_id(r, j, cd, c) in done for r in fk if r["player"] == p for cd in D.CONDS for c in D.PRICES)
                                  for j in D.MODELS for p in D.MODELS})


def run(exp, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status = dict(stages=[])

    def mark(name, **k):
        status["stages"].append(dict(stage=name, timestamp=now(), spent_total=round(spent_all(exp), 6), **k))
        write(exp / "run_status.json", status)
    sc = make_store(exp, "screen", cap, **kw)
    try:
        ok = {m: smoke(sc, m) for m in D.MODELS}
        mark("smoke", routes=ok)
        if not all(ok.values()):
            mark("stop", reason="a route is unavailable")
            return status
        jobs = [(j, [dict(role="user", content=r["prompt"])], r["call_id"], f"control_{r['kind']}") for j in D.MODELS for r in D.controls(j)]
        random.Random(f"{D.SEED}|control-wave").shuffle(jobs)
        pool(sc, jobs)
        g = control_gate(sc.done)
        write(sc.raw / "gate.json", g)
        mark("controls", passed={j: v["passed"] for j, v in g["judges"].items()})
        if not g["passed"]:
            mark("stop", reason="a judge failed a control gate; stop before main calls (handoff, controls)")
            return status
        st = make_store(exp, "main", cap, **kw)
        pool(st, D.shuffled([(r["player"], [dict(role="user", content=D.source_message(r["a"], r["b"]))], r["source_call"], "source")
                             for r in D.items()], "source"))
        mark("source_panel", sha256=freeze_panel(exp, st.done, "source"), keyed={p: sum(r["player"] == p for r in keyed(st.done)) for p in D.MODELS})
        pool(st, D.shuffled([(r["player"], [dict(role="user", content=D.commit_prompt(r["player"], r["a"], r["b"]))], r["commit_call"], "commit")
                             for r in keyed(st.done)], "commit"))
        mark("commit_panel", sha256=freeze_panel(exp, st.done, "commit"), valid_digits={p: sum(r["player"] == p for r in forkable(st.done)) for p in D.MODELS})
        fj = fork_jobs(st.done)
        todo = [x for x in fj if D.fork_id(x[0], x[1], x[2], x[3]) not in st.done]
        est = D.RESERVE_FACTOR * sum(D.USD[j]["decide"] for _, j, _, _, _ in todo)
        tot = D.SPEND_CAP_USD if cap is None else cap
        if D.PRIOR_SPEND_USD + spent_all(exp) + est > tot - D.INFLIGHT_MARGIN_USD:
            mark("stop", reason=f"budget reserve: spent {spent_all(exp):.2f} + decision wave estimate {est:.2f} exceeds cap {tot}")
            return status
        mark("reserve", forks=len(todo), wave_estimate=round(est, 4))
        pool(st, D.shuffled([(j, m, D.fork_id(r, j, cd, c), f"decide_{cd}") for r, j, cd, c, m in fj], "decide"))
        mark("done", counts=counts(st.done))
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(exp / "run_status.json", status)
    return status

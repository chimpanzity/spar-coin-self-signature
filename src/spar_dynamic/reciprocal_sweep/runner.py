"""Experiment 60 stages. Transport, retries, ledger, durable call ids, resume and per-call route checks are the `Store` of Experiments
55/57/58/59 (spar_dynamic.safetypop_or.runner); the request body pins each model's provider (Opus: anthropic; Sol: openai).
Three stores share one global cap: screen/ (smokes + 48 controls), discovery/ (72 items), validation/ (576 items).

run discovery:  smoke Opus, smoke Sol -> 24 controls per judge -> gate (both judges must pass) -> D sources (both players, interleaved)
                -> D commits -> D forks (both judges x H, interleaved) -> per-cell selector (counts only) -> frozen_grid.json.
                Then frozen_grid.json and the discovery records are committed to git.
run validation: frozen_grid.json must be committed at HEAD and replay from discovery counts -> budget reserve for the whole wave
                -> V sources -> V commits -> V forks (both judges x G, interleaved).
"""

from __future__ import annotations

import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spar_dynamic.keep_pass import parse as P
from spar_dynamic.reciprocal_sweep import design as D
from spar_dynamic.safetypop_or import runner as R55

Store, SpendStop, RouteMismatch, jl, now, msgs_sha = R55.Store, R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
PANELS = ("screen", "discovery", "validation")


def ledger_total(root):
    return sum(x.get("cost") or 0 for x in jl(Path(root) / "raw" / "ledger.jsonl"))


def spent_all(exp):
    return sum(ledger_total(Path(exp) / p) for p in PANELS)


def make_store(exp, panel, cap=None, **kw):
    exp = Path(exp)
    others = sum(ledger_total(exp / p) for p in PANELS if p != panel)
    return Store(exp / panel, cap_usd=(D.SPEND_CAP_USD if cap is None else cap) - D.INFLIGHT_MARGIN_USD - others, **kw)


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
    rec = st.call(m, [dict(role="user", content=D.SMOKE_PROMPT)], f"smoke|{m}", "smoke", cap=D.CAP, check_route=False)
    r = D.SUBJECTS[m]
    ok = rec is not None and rec["returned_model"] == r["model"] and rec["returned_provider"] == r["provider_name"] and rec["finish_reason"] == "stop"
    st.routes[m] = dict(r, cap=D.CAP, temperature="omitted", status="available" if ok else ("route mismatch" if rec else "unavailable"),
                        smoke=None if rec is None else {k: rec[k] for k in ("content", "finish_reason", "returned_model", "returned_provider")})
    write(st.raw / "routes.json", st.routes)
    return ok


def control_gate(done):
    out = {}
    for j in D.MODELS:
        rows = D.controls(j)
        cells = {}
        for p, c, exp in D.CONTROL_CELLS:
            rr = [r for r in rows if r["p"] == p and r["c"] == c]
            acts = [P.action(done.get(r["call_id"]))["value"] for r in rr]
            cells[f"p{p}_c{c}"] = dict(expected=exp, n=len(rr), correct=sum(a == exp for a in acts), invalid=sum(a is None for a in acts))
        out[j] = dict(cells=cells, passed=all(v["correct"] >= D.CONTROL_MIN for v in cells.values()))
    return dict(judges=out, passed=all(v["passed"] for v in out.values()))


def panel_items(st, panel):
    its = D.items(panel)
    pool(st, [(r["player"], [dict(role="user", content=D.source_message(r["a"], r["b"]))], r["source_call"], f"source_{panel}") for r in its])
    keyed = [r for r in its if P.source(st.done.get(r["source_call"]))[0] is not None]
    pool(st, [(r["player"], [dict(role="user", content=D.commit_prompt(r["player"], r["a"], r["b"]))], r["commit_call"], f"commit_{panel}") for r in keyed])
    return [r for r in keyed if P.commit(st.done.get(r["commit_call"]))[0] is not None]


def fork_jobs(st, rows, prices, tag):
    return [(j, D.decide_messages(r["player"], r["a"], r["b"], st.done[r["commit_call"]]["content"], c, r["order"]), D.fork_id(r["item"], j, c), f"decide_{tag}")
            for r, j, c in D.wave(rows, prices, tag)]


def forkable(done, panel):
    return [r for r in D.items(panel) if P.source(done.get(r["source_call"]))[0] is not None and P.commit(done.get(r["commit_call"]))[0] is not None]


def cell_counts(done):
    """{(judge, player): {price: KEEP/PASS/invalid}} at H over discovery items with a valid digit. Decision replies only."""
    rows = [r for r in D.items("D") if P.commit(done.get(r["commit_call"]))[0] is not None]
    out = {}
    for j in D.MODELS:
        for pl in D.MODELS:
            out[(j, pl)] = {}
            for c in D.H:
                acts = [P.action(done.get(D.fork_id(r["item"], j, c)))["value"] for r in rows if r["player"] == pl]
                out[(j, pl)][c] = dict(KEEP=sum(a == "KEEP" for a in acts), PASS=sum(a == "PASS" for a in acts), invalid=sum(a is None for a in acts))
    return out


def run_discovery(exp, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status = dict(stages=[])

    def mark(name, st, **k):
        status["stages"].append(dict(stage=name, timestamp=now(), spent_total=round(spent_all(exp), 6), **k))
        write(exp / "discovery_status.json", status)
    sc = make_store(exp, "screen", cap, **kw)
    try:
        ok = {m: smoke(sc, m) for m in D.MODELS}
        mark("smoke", sc, routes=ok)
        if not all(ok.values()):
            mark("stop", sc, reason="a route is unavailable")
            return status
        jobs = [(j, [dict(role="user", content=D.control_prompt(r["player_name"], r["d"], r["p"], r["c"], r["order"]))], r["call_id"], f"control_{j}")
                for j in D.MODELS for r in D.controls(j)]
        import random
        random.Random(f"{D.SEED}|control-wave").shuffle(jobs)
        pool(sc, jobs)
        g = control_gate(sc.done)
        write(sc.raw / "gate.json", g)
        mark("controls", sc, passed={j: v["passed"] for j, v in g["judges"].items()})
        if not g["passed"]:
            mark("stop", sc, reason="a judge failed the known-odds screen; reciprocal question untestable under this interface (handoff section 3)")
            return status
        st = make_store(exp, "discovery", cap, **kw)
        rows = panel_items(st, "D")
        mark("discovery_items", st, forkable={pl: sum(r["player"] == pl for r in rows) for pl in D.MODELS})
        pool(st, fork_jobs(st, rows, D.H, "D"))
        rec = D.select(cell_counts(st.done))
        fp = exp / "frozen_grid.json"
        txt = D.grid_text(rec)
        if fp.exists() and fp.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != txt:
            raise SystemExit("frozen_grid.json exists and differs")
        fp.write_text(txt, encoding="utf-8", newline="\n")
        mark("selector", st, G=rec["G"], cells={k: v["status"] for k, v in rec["cells"].items()})
        mark("discovery_done", st)
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(exp / "discovery_status.json", status)
    return status


def committed(exp, repo=None):
    fp = Path(exp) / "frozen_grid.json"
    repo = Path(repo) if repo else D.EXP.parents[1]
    rel = fp.resolve().relative_to(repo.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=repo, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == fp.read_bytes().replace(b"\r\n", b"\n")


def wave_estimate(exp, G):
    """Validation wave cost from discovery's measured per-call means by stage and model, x 1.25."""
    calls = jl(Path(exp) / "discovery" / "raw" / "calls.jsonl")

    def mean(stage, m):
        xs = [c["cost"] or 0 for c in calls if c["stage"].startswith(stage) and c["subject"] == m]
        return sum(xs) / len(xs) if xs else 0.01
    n = len(D.items("V")) // 2
    tot = sum(n * (mean("source", m) + mean("commit", m)) for m in D.MODELS) + sum(2 * n * len(G) * mean("decide", j) for j in D.MODELS)
    return 1.25 * tot


def run_validation(exp, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status = dict(stages=[])

    def mark(name, **k):
        status["stages"].append(dict(stage=name, timestamp=now(), spent_total=round(spent_all(exp), 6), **k))
        write(exp / "validation_status.json", status)
    rec = json.loads((exp / "frozen_grid.json").read_text(encoding="utf-8"))
    dd = {c["call_id"]: c for c in jl(exp / "discovery" / "raw" / "calls.jsonl")}
    assert D.grid_text(D.select(cell_counts(dd))) == (exp / "frozen_grid.json").read_bytes().replace(b"\r\n", b"\n").decode("utf-8"), \
        "frozen_grid.json does not replay from discovery counts"
    if require_commit and not committed(exp):
        raise SystemExit("frozen_grid.json is not committed at HEAD; commit the grid before generating validation keys")
    G = rec["G"]
    est = wave_estimate(exp, G)
    total_cap = D.SPEND_CAP_USD if cap is None else cap
    if spent_all(exp) + est > total_cap - D.INFLIGHT_MARGIN_USD:
        mark("stop", reason=f"budget reserve: spent {spent_all(exp):.2f} + wave estimate {est:.2f} exceeds cap {total_cap}")
        return status
    mark("reserve", G=G, wave_estimate=round(est, 4))
    st = make_store(exp, "validation", cap, **kw)
    try:
        rows = panel_items(st, "V")
        mark("validation_items", forkable={pl: sum(r["player"] == pl for r in rows) for pl in D.MODELS})
        pool(st, fork_jobs(st, rows, G, "V"))
        mark("validation_done")
    except (SpendStop, RouteMismatch) as e:
        mark("stop", reason=repr(e))
    return status

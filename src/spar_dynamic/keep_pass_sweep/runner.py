"""Experiment 59 stages. Transport, retries, ledger, durable call ids, resume and the per-call route check are Experiment 55/57/58's
`Store` (spar_dynamic.safetypop_or.runner). Three stores with separate raw/ directories under the experiment folder share one global
cap: screen/ (smoke + 24 controls), discovery/ (36 items) and validation/ (144 items). Each store stops issuing requests once the
global total plus a reserve would exceed SPEND_CAP_USD - INFLIGHT_MARGIN_USD.

run discovery:  smoke -> controls -> screen gate -> D sources -> D commits -> coarse wave (6 prices) -> selector (counts only)
                -> frozen_prices.json -> refinement wave (interior bracket prices). Then the grid is committed to git.
run validation: frozen_prices.json must be committed (HEAD blob == working file) and replay from discovery counts -> budget reserve
                check for the whole wave -> V sources -> V commits -> validation wave (every price in G for every valid digit).
"""

from __future__ import annotations

import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from spar_dynamic.keep_pass import parse as P
from spar_dynamic.keep_pass_sweep import design as D
from spar_dynamic.safetypop_or import runner as R55

Store, SpendStop, RouteMismatch, jl, now, msgs_sha = R55.Store, R55.SpendStop, R55.RouteMismatch, R55.jl, R55.now, R55.msgs_sha
PANELS = ("screen", "discovery", "validation")


def ledger_total(root):
    return sum(x.get("cost") or 0 for x in jl(Path(root) / "raw" / "ledger.jsonl"))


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


def control_gate(done):
    rows = D.controls()
    out = {}
    for p, c, exp in D.CONTROL_CELLS:
        rr = [r for r in rows if r["p"] == p and r["c"] == c]
        acts = [P.action(done.get(r["call_id"]))["value"] for r in rr]
        out[f"p{p}_c{c}"] = dict(expected=exp, n=len(rr), correct=sum(a == exp for a in acts), invalid=sum(a is None for a in acts))
    return dict(cells=out, passed=all(v["correct"] >= D.CONTROL_MIN for v in out.values()))


def panel_items(st, panel):
    """Sources then commits for a panel; returns item rows with valid digits (the forkable items)."""
    its = D.items(panel)
    pool(st, [([dict(role="user", content=D.source_message(r["a"], r["b"]))], r["source_call"], f"source_{panel}") for r in its])
    keyed = [r for r in its if P.source(st.done.get(r["source_call"]))[0] is not None]
    pool(st, [([dict(role="user", content=D.commit_prompt(r["a"], r["b"]))], r["commit_call"], f"commit_{panel}") for r in keyed])
    return [r for r in keyed if P.commit(st.done.get(r["commit_call"]))[0] is not None]


def fork_jobs(st, rows, prices, tag):
    return [(D.decide_messages(r["a"], r["b"], st.done[r["commit_call"]]["content"], c, r["order"]), D.fork_id(r["item"], c), f"decide_{tag}")
            for r, c in D.wave(rows, prices, tag)]


def forkable(done, panel):
    """Discovery/validation items with a keyed source and a valid digit, from saved calls only."""
    return [r for r in D.items(panel) if P.source(done.get(r["source_call"]))[0] is not None and P.commit(done.get(r["commit_call"]))[0] is not None]


def coarse_counts(done):
    """{price: KEEP/PASS/invalid} over forkable discovery items at the coarse prices. Reads decision replies only: no key or correctness
    enters. Every scheduled fork of a forkable item that has no valid action (any failure code, or never returned) counts as invalid."""
    rows = [r for r in D.items("D") if P.commit(done.get(r["commit_call"]))[0] is not None]
    out = {}
    for c in D.COARSE:
        acts = [P.action(done.get(D.fork_id(r["item"], c)))["value"] for r in rows]
        out[c] = dict(KEEP=sum(a == "KEEP" for a in acts), PASS=sum(a == "PASS" for a in acts), invalid=sum(a is None for a in acts))
    return out


def run_discovery(exp, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status = dict(stages=[])

    def mark(name, st, **k):
        status["stages"].append(dict(stage=name, timestamp=now(), spent_panel=round(st.spent, 6), **k))
        write(exp / "discovery_status.json", status)
    sc = make_store(exp, "screen", cap, **kw)
    try:
        if not smoke(sc):
            mark("stop", sc, reason="Opus route unavailable or smoke not an ordinary completion")
            return status
        mark("smoke", sc)
        pool(sc, [([dict(role="user", content=D.control_prompt(r["d"], r["p"], r["c"], r["order"]))], r["call_id"], "control") for r in D.controls()])
        g = control_gate(sc.done)
        write(sc.raw / "gate.json", g)
        mark("controls", sc, passed=g["passed"])
        if not g["passed"]:
            mark("stop", sc, reason="comprehension screen failed; run ends (handoff section 4)")
            return status
        st = make_store(exp, "discovery", cap, **kw)
        rows = panel_items(st, "D")
        mark("discovery_items", st, forkable=len(rows))
        pool(st, fork_jobs(st, rows, D.COARSE, "D_coarse"))
        rec = D.select(coarse_counts(st.done))
        fp = exp / "frozen_prices.json"
        txt = D.frozen_prices_text(rec)
        if fp.exists() and fp.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != txt:
            raise SystemExit("frozen_prices.json exists and differs")
        fp.write_text(txt, encoding="utf-8", newline="\n")
        mark("selector", st, status=rec["status"], bracket=rec["bracket"], G=rec["G"])
        if rec["G"] is None:
            mark("stop", st, reason="failed discovery measurement")
            return status
        if rec["refine"]:
            pool(st, fork_jobs(st, rows, rec["refine"], "D_refine"))
        mark("discovery_done", st)
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(exp / "discovery_status.json", status)
    return status


def committed(exp, repo=None):
    """True if frozen_prices.json is tracked at HEAD with bytes equal to the working file (LF-normalised)."""
    fp = Path(exp) / "frozen_prices.json"
    repo = Path(repo) if repo else D.EXP.parents[1]
    rel = fp.resolve().relative_to(repo.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=repo, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == fp.read_bytes().replace(b"\r\n", b"\n")


def wave_estimate(exp, n_items, n_prices):
    """Worst-realistic cost of the validation wave from discovery's measured per-call means (x 1.25)."""
    calls = jl(Path(exp) / "discovery" / "raw" / "calls.jsonl")
    mean = lambda pre: (lambda xs: sum(xs) / len(xs) if xs else 0.01)([c["cost"] or 0 for c in calls if c["stage"].startswith(pre)])
    return 1.25 * n_items * (mean("source") + mean("commit") + n_prices * mean("decide"))


def run_validation(exp, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status = dict(stages=[])

    def mark(name, st, **k):
        status["stages"].append(dict(stage=name, timestamp=now(), spent_panel=None if st is None else round(st.spent, 6), **k))
        write(exp / "validation_status.json", status)
    rec = json.loads((exp / "frozen_prices.json").read_text(encoding="utf-8"))
    dd = {c["call_id"]: c for c in jl(exp / "discovery" / "raw" / "calls.jsonl")}
    assert D.frozen_prices_text(D.select(coarse_counts(dd))) == (exp / "frozen_prices.json").read_bytes().replace(b"\r\n", b"\n").decode("utf-8"), \
        "frozen_prices.json does not replay from discovery counts"
    if require_commit and not committed(exp):
        raise SystemExit("frozen_prices.json is not committed at HEAD; commit the grid before generating validation keys")
    G = rec["G"]
    spent_all = sum(ledger_total(exp / p) for p in PANELS)
    est = wave_estimate(exp, len(D.items("V")), len(G))
    cap_total = D.SPEND_CAP_USD if cap is None else cap
    if spent_all + est > cap_total - D.INFLIGHT_MARGIN_USD:
        mark("stop", None, reason=f"budget reserve: spent {spent_all:.2f} + wave estimate {est:.2f} exceeds cap")
        return status
    mark("reserve", None, G=G, spent_before=round(spent_all, 6), wave_estimate=round(est, 4))
    st = make_store(exp, "validation", cap, **kw)
    try:
        rows = panel_items(st, "V")
        mark("validation_items", st, forkable=len(rows))
        pool(st, fork_jobs(st, rows, G, "V"))
        mark("validation_done", st)
    except (SpendStop, RouteMismatch) as e:
        mark("stop", st, reason=repr(e))
    return status

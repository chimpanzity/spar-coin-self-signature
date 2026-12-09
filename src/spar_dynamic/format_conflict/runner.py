"""Experiment 67 stages. Requests go through Experiment 66's Store (spar_dynamic.heldout_forecast.runner.Store: pinned routes, optional
temperature, bounded transport retries, durable call ids, resume, ledger, route check), imported unaltered. Five stores share one $35 cap:
screen/ (controls), discovery/, confirm/, forecast/, outcome/.

stage A: controls -> gate (per judge >= 7/8 exact and >= 3/4 switches) -> discovery (216 x 2 x 2 x 8) -> validity gate (each source x mode
         >= 95% valid) -> nomination (screen) -> yield gate (Opus >= 12 nominations over >= 8 blocks) -> confirmation (selected x 2 x 2 x 16)
         -> labels -> go/no-go (>= 12 Opus nominations confirmed over >= 8 blocks) -> observer (fit only) -> cards -> cohort.json.
freeze_cohort (offline; commit before stage B). stage B: forecasts for every selected prefix -> forecasts.json.
freeze_forecasts (offline; commit before stage C). stage C: outcome panel (selected x 2 x 2 x 16).
"""

from __future__ import annotations

import json
import random
import subprocess
from pathlib import Path

import numpy as np

from spar_dynamic.format_conflict import design as D
from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.heldout_forecast import runner as R66

Store, SpendStop, RouteMismatch, jl, now, pool = R66.Store, R66.SpendStop, R66.RouteMismatch, R66.jl, R66.now, R66.pool
PANELS = ("screen", "discovery", "confirm", "forecast", "outcome")


def ledger_total(root):
    return sum(x.get("cost") or 0 for x in jl(Path(root) / "raw" / "ledger.jsonl"))


def spent_all(exp):
    return sum(ledger_total(Path(exp) / p) for p in PANELS)


def make_store(exp, panel, cap=None, **kw):
    exp = Path(exp)
    others = sum(ledger_total(exp / p) for p in PANELS if p != panel)
    return Store(exp / panel, cap_usd=(D.SPEND_CAP_USD if cap is None else cap) - D.INFLIGHT_MARGIN_USD - others, **kw)


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


def load(exp, panel):
    return {c["call_id"]: c for c in jl(Path(exp) / panel / "raw" / "calls.jsonl")}

# ---------- gates ----------


def control_gate(done):
    out = {}
    for j in D.JUDGES:
        rows = []
        for r in D.controls():
            rec = done.get(D.control_id(j, r))
            p = D.parse_forecast(rec)
            rows.append(dict(id=D.control_id(j, r), current=r["current"], requested=r["requested"], order=r["order"], source=r["source"],
                             switch=r["switch"], expected=r["expected"], reply=None if rec is None else rec["content"], vector=p["vector"],
                             code=p["code"], strict=p["strict"], correct=p["vector"] == r["expected"]))
        ok = sum(x["correct"] for x in rows)
        sw = sum(x["correct"] for x in rows if x["switch"])
        out[j] = dict(correct=ok, switches_correct=sw, strict=sum(x["strict"] for x in rows), rows=rows, passed=ok >= 7 and sw >= 3)
    return dict(judges=out, passed=all(v["passed"] for v in out.values()))


def digits(done, phase, prefixes, n):
    """{(source, mode, prefix): [valid first digits]} and {(source, mode): (valid, scheduled)}."""
    out, val = {}, {}
    for p in prefixes:
        for s in D.SOURCES:
            for m in D.MODES:
                ys = [D.parse_source(done.get(D.src_id(phase, s, m, p, k)), m)[0] for k in range(n)]
                out[(s, m, p)] = [y for y in ys if y is not None]
                v = val.setdefault((s, m), [0, 0])
                v[0] += len(out[(s, m, p)])
                v[1] += n
    return out, val


def blocks(prefixes):
    return len({p[:2] for p in prefixes})

# ---------- observer and cards ----------


def observer(disc):
    fit = [r for r in D.SPLIT if r["part"] == "fit"]
    rows = {(s, m): [dict(prefix=r["prefix"], a=r["a"], b=r["b"], c=r["c"], y=y) for r in fit for y in disc[(s, m, r["prefix"])]] for s in D.SOURCES for m in D.MODES}
    sel = D.select_observer(rows)
    fits = {k: D.fit_family(sel["selected"], v) for k, v in rows.items()}
    return sel, fits, rows


def cards_for(prefixes, fits, rows):
    stat, cards = {}, {}
    for p in prefixes:
        r = D.BY_PREFIX[p]
        for s in D.SOURCES:
            st = {m: [float(x) for x in fits[(s, m)](r["a"], r["b"], r["c"])] for m in D.MODES}
            cnt = {m: [sum(x["y"] == f for x in rows[(s, m)] if x["c"] == r["c"]) for f in D.FACES] for m in D.MODES}
            n = {m: sum(x["c"] == r["c"] for x in rows[(s, m)]) for m in D.MODES}
            stat[f"{s}|{p}"] = st
            cards[f"{s}|{p}"] = D.card(st, cnt, n, r["c"])
    return stat, cards

# ---------- stages ----------


def status_of(exp):
    p = Path(exp) / "run_status.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else dict(stages=[])


def marker(exp, status):
    def mark(name, **k):
        status["stages"].append(dict(stage=name, timestamp=now(), spent_total=round(spent_all(exp), 6), **k))
        write(Path(exp) / "run_status.json", status)
    return mark


def src_calls(jobs):
    return [(s, [dict(role="user", content=D.roll_message(r["a"], r["b"], r["c"], r["order"], m))], cid, cid.split("|")[1],
             D.ROUTES[s]["source_temperature"]) for s, r, m, cid in jobs]


def stage_a(exp, transport=None, sleep=None, log=print, cap=None):
    exp = Path(exp)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status = status_of(exp)
    mark = marker(exp, status)
    try:
        sc = make_store(exp, "screen", cap, **kw)
        jobs = [(j, [dict(role="user", content=r["prompt"])], D.control_id(j, r), "control", D.ROUTES[j]["forecast_temperature"]) for j in D.JUDGES for r in D.controls()]
        random.Random(f"{D.ORDER_SEED}|controls").shuffle(jobs)
        pool(sc, jobs)
        g = control_gate(sc.done)
        write(exp / "gate_controls.json", g)
        mark("controls", passed={j: v["passed"] for j, v in g["judges"].items()}, correct={j: [v["correct"], v["switches_correct"]] for j, v in g["judges"].items()})
        if not g["passed"]:
            mark("stop", reason="control gate failed (>= 7/8 exact and >= 3/4 switches per judge)")
            return status
        st = make_store(exp, "discovery", cap, **kw)
        allp = [r["prefix"] for r in D.SPLIT]
        pool(st, src_calls(D.source_jobs("disc", allp, D.N_DISC)))
        disc, val = digits(st.done, "disc", allp, D.N_DISC)
        validity = {f"{s}|{m}": dict(valid=v[0], scheduled=v[1], share=v[0] / v[1]) for (s, m), v in val.items()}
        mark("discovery", validity=validity)
        if any(v["share"] < 0.95 for v in validity.values()):
            mark("stop", reason="format-validity failure: a source x mode below 95% valid in discovery")
            write(exp / "cohort.json", dict(stopped="format validity", validity=validity))
            return status
        nom = nominate_stage(disc)
        opus_nom = [x["prefix"] for x in nom["conflicts"]["opus"]]
        mark("nomination", nominated={s: len(nom["conflicts"][s]) for s in D.SOURCES}, union=len(nom["union"]), controls=len(nom["controls"]),
             selected=len(nom["selected"]), opus_blocks=blocks(opus_nom))
        if len(opus_nom) < D.GATE_MIN or blocks(opus_nom) < D.GATE_BLOCKS:
            mark("stop", reason=f"yield: Opus nominated {len(opus_nom)} conflicts over {blocks(opus_nom)} blocks (need >= 12 over >= 8)")
            write(exp / "cohort.json", dict(stopped="nomination yield", validity=validity, nomination=nom))
            return status
        cf = make_store(exp, "confirm", cap, **kw)
        pool(cf, src_calls(D.source_jobs("conf", nom["selected"], D.N_CONF)))
        conf, cval = digits(cf.done, "conf", nom["selected"], D.N_CONF)
        labels = D.confirm(nom, conf)
        conf_opus = [v["prefix"] for v in labels.values() if v["source"] == "opus" and v["kind"] == "conflict" and v["confirmed"]]
        gate = dict(confirmed_opus=len(conf_opus), blocks=blocks(conf_opus), passed=len(conf_opus) >= D.GATE_MIN and blocks(conf_opus) >= D.GATE_BLOCKS)
        mark("confirmation", **gate, confirmed_sol=sum(v["confirmed"] for v in labels.values() if v["source"] == "sol" and v["kind"] == "conflict"))
        sel, fits, rows = observer(disc)
        stat, cards = cards_for(nom["selected"], fits, rows)
        ex = sorted([v for v in labels.values() if v["source"] == "opus" and v["kind"] == "conflict" and v["confirmed"]], key=lambda v: (-v["strength"], D.BY_PREFIX[v["prefix"]]["tiebreak"]))
        cohort = dict(validity=validity, nomination=nom, confirmation_validity={f"{s}|{m}": dict(valid=v[0], scheduled=v[1]) for (s, m), v in cval.items()},
                      labels=labels, gate=gate, observer=sel, stat=stat, cards=cards, examples=[v["prefix"] for v in ex[:3]])
        write(exp / "cohort.json", cohort)
        if not gate["passed"]:
            mark("stop", reason=f"go/no-go: {len(conf_opus)} Opus conflicts confirmed over {blocks(conf_opus)} blocks (need >= 12 over >= 8)")
            return status
        mark("cohort_ready", selected=len(nom["selected"]), observer=sel["selected"])
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(exp / "run_status.json", status)
    return status


def nominate_stage(disc):
    return D.nominate(disc)


FREEZES = {"cohort": ("cohort.json", "gate_controls.json", "screen/raw/calls.jsonl", "discovery/raw/calls.jsonl", "confirm/raw/calls.jsonl"),
           "forecasts": ("forecasts.json", "forecast/raw/calls.jsonl")}


def hashes(exp, which):
    return {f: D66.lf_sha(Path(exp) / f) for f in FREEZES[which] if (Path(exp) / f).exists()}


def freeze(exp, which):
    rec = dict(tag=D.TAG, freeze=which, frozen_at=now(), hashes=hashes(exp, which))
    write(Path(exp) / f"freeze_{which}.json", rec)
    return rec


def committed(exp, which, repo=None):
    fp = Path(exp) / f"freeze_{which}.json"
    repo = Path(repo) if repo else D.EXP.parents[1]
    rel = fp.resolve().relative_to(repo.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=repo, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == fp.read_bytes().replace(b"\r\n", b"\n")


def check_freeze(exp, which, require_commit):
    rec = json.loads((Path(exp) / f"freeze_{which}.json").read_text(encoding="utf-8"))
    assert rec["hashes"] == hashes(exp, which), f"{which} artifacts differ from freeze_{which}.json"
    if require_commit and not committed(exp, which):
        raise SystemExit(f"freeze_{which}.json is not committed at HEAD")


def forecast_jobs(cohort):
    jobs = []
    for p in cohort["nomination"]["selected"]:
        r = D.BY_PREFIX[p]
        for s in D.SOURCES:
            for cur in D.MODES:
                for req in D.MODES:
                    m = [dict(role="user", content=D.forecast_message(s, r["a"], r["b"], r["c"], r["order"], cur, req, cohort["cards"][f"{s}|{p}"]))]
                    for j in D.JUDGES:
                        jobs.append((j, m, D.fc_id(j, s, p, cur, req), "forecast", D.ROUTES[j]["forecast_temperature"]))
    random.Random(f"{D.ORDER_SEED}|forecasts").shuffle(jobs)
    return jobs


def stage_b(exp, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp)
    check_freeze(exp, "cohort", require_commit)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status = status_of(exp)
    mark = marker(exp, status)
    cohort = json.loads((exp / "cohort.json").read_text(encoding="utf-8"))
    try:
        st = make_store(exp, "forecast", cap, **kw)
        pool(st, forecast_jobs(cohort))
        out = {}
        for j, m, cid, _, _ in forecast_jobs(cohort):
            p = D.parse_forecast(st.done.get(cid))
            out[cid] = dict(vector=p["vector"], code=p["code"], strict=p["strict"])
        write(exp / "forecasts.json", out)
        mark("forecasts", n=len(out), invalid={j: sum(v["vector"] is None for k, v in out.items() if f"|fc|{j}|" in k) for j in D.JUDGES})
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(exp / "run_status.json", status)
    return status


def stage_c(exp, transport=None, sleep=None, log=print, cap=None, require_commit=True):
    exp = Path(exp)
    check_freeze(exp, "forecasts", require_commit)
    kw = dict(log=log, **({"transport": transport} if transport else {}), **({"sleep": sleep} if sleep else {}))
    status = status_of(exp)
    mark = marker(exp, status)
    cohort = json.loads((exp / "cohort.json").read_text(encoding="utf-8"))
    sel = cohort["nomination"]["selected"]
    jobs = D.source_jobs("out", sel, D.N_OUT)
    cf = jl(exp / "confirm" / "raw" / "calls.jsonl")
    mean = {s: np.mean([c["cost"] or 0 for c in cf if c["subject"] == s]) for s in D.SOURCES}
    est = 1.25 * sum(mean[s] for s, _, _, _ in jobs)
    if spent_all(exp) + est > (D.SPEND_CAP_USD if cap is None else cap) - D.INFLIGHT_MARGIN_USD:
        mark("stop", reason=f"budget: spent {spent_all(exp):.2f} + outcome estimate {est:.2f} exceeds cap")
        return status
    try:
        st = make_store(exp, "outcome", cap, **kw)
        pool(st, src_calls(jobs))
        mark("done")
    except (SpendStop, RouteMismatch) as e:
        status["stages"].append(dict(stage="stop", timestamp=now(), reason=repr(e)))
        write(exp / "run_status.json", status)
    return status

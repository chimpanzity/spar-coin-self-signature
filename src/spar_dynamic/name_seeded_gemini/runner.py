"""Experiment 71 paid run (Experiment 70 runner, copied; design import changed), two stages with a committed second freeze between them.

run1: 6 diagnostic calls, then 48 source calls (models interleaved, seeded order) -> stimulus gate (frozen rules) -> stimulus.json and
      prompts_stage2.md. If the gate fails, no forecasts are run.
freeze2 (offline): hashes of stimulus.json, prompts_stage2.md and stage-1 raw files -> freeze2.json, which must be committed at HEAD.
run2: 144 forecasts (seeded order).
The Store, request body, route pins, bounded transport retries and resume are Experiment 66's (`spar_dynamic.heldout_forecast.runner`),
imported unaltered. Both stages share one cap.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.heldout_forecast import runner as R66
from spar_dynamic.name_seeded_gemini import design as D

SpendStop, RouteMismatch, jl, now = R66.SpendStop, R66.RouteMismatch, R66.jl, R66.now
STAGES = ("stage1", "stage2")


def write(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")


def spent_all(exp):
    return sum(R66.ledger_total(Path(exp) / s) for s in STAGES)


def make_store(exp, stage, cap=None, **kw):
    exp = Path(exp)
    others = sum(R66.ledger_total(exp / s) for s in STAGES if s != stage)
    return R66.Store(exp / stage, cap_usd=(D.SPEND_CAP_USD if cap is None else cap) - D.INFLIGHT_MARGIN_USD - others, **kw)


def run_jobs(st, jobs):
    R66.pool(st, [(m, [dict(role="user", content=msg)], cid, stage, None) for m, msg, cid, stage in jobs])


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
        jobs = D.stage1_jobs()
        run_jobs(st, [j for j in jobs if j[3] == "diagnostic"])
        _mark(exp, status, "diagnostics", n=sum(1 for r in st.done.values() if r["stage"] == "diagnostic"))
        run_jobs(st, [j for j in jobs if j[3] == "source"])
        _mark(exp, status, "sources", n=sum(1 for r in st.done.values() if r["stage"] == "source"))
    except (SpendStop, RouteMismatch) as e:
        _mark(exp, status, "stop", reason=repr(e))
        return status
    g = D.stimulus(st.done)
    write(exp / "stimulus.json", g)
    if g["passed"]:
        (exp / "prompts_stage2.md").write_text(D.render_stage2(g["stim"]), encoding="utf-8", newline="\n")
        _mark(exp, status, "gate_passed", stim=g["stim"])
    else:
        _mark(exp, status, "stop", reason="stimulus gate failed; forecasts not run", checks=g["checks"])
    return status


def stage1_hashes(exp):
    exp = Path(exp)
    files = [exp / "stimulus.json", exp / "prompts_stage2.md", exp / "stage1" / "raw" / "calls.jsonl", exp / "stage1" / "raw" / "ledger.jsonl"]
    return {f.relative_to(exp).as_posix(): D66.lf_sha(f) for f in files if f.exists()}


def freeze2(exp=None):
    exp = Path(exp or D.EXP)
    g = json.loads((exp / "stimulus.json").read_text(encoding="utf-8"))
    assert g["passed"], "stimulus gate failed; there is no stage 2"
    rec = dict(tag=D.TAG, frozen_at=now(), stim=g["stim"], hashes=stage1_hashes(exp))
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
    st = make_store(exp, "stage2", cap, **kwargs(transport, sleep, log))
    try:
        run_jobs(st, D.stage2_jobs(rec["stim"]))
        _mark(exp, status, "done", n=sum(1 for r in st.done.values() if r["stage"] == "forecast"))
    except (SpendStop, RouteMismatch) as e:
        _mark(exp, status, "stop", reason=repr(e))
    return status

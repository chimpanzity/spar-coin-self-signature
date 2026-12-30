"""Experiment 112B integrity checks (the 112A checks, plus two comparisons with 112A; frozen before any paid call)."""

from __future__ import annotations

import json
import subprocess
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.own_tune_dice_b import design as C
from spar_dynamic.word_paths import design as X


def first_commit_time(exp, name):
    """ISO time of the first commit adding exp/name, or None (not in git, e.g. a dry-run folder)."""
    try:
        rel = (Path(exp) / name).resolve().relative_to(C.REPO.resolve()).as_posix()
    except ValueError:
        return None
    r = subprocess.run(["git", "log", "--diff-filter=A", "--format=%cI", "--", rel], cwd=C.REPO, capture_output=True, text=True)
    lines = [x for x in r.stdout.splitlines() if x.strip()]
    return lines[-1] if lines else None


def first_call(calls, stage):
    ts = sorted(r.get("started_at") or r["timestamp"] for r in calls.values() if r.get("stage") == stage)
    return ts[0] if ts else None


def iso(x):
    from datetime import datetime
    return datetime.fromisoformat(x)


def checks_of(exp, man, rows, calls, ledger, lab, fp):
    from spar_dynamic.own_tune_dice_b import analysis as A
    exp = Path(exp)
    ck = []
    add = lambda name, ok, detail="": ck.append(dict(name=name, ok=bool(ok), detail=str(detail)[:300]))
    allrows = [r for s in (1, 2, 3) for r in rows[s]]
    add("schedule equals the frozen manifest (all three stages)", {r["id"]: X.digest(r) for r in allrows} == man["id_digest"], len(allrows))
    add("planned counts 660 (imported) / 3,600 / 186; dice only", [len(rows[s]) for s in (1, 2, 3)] == [660, 3600, 186] and {r["task"] for r in allrows} == {"dice"},
        [len(rows[s]) for s in (1, 2, 3)])
    add("every call record belongs to the manifest", set(calls) <= set(man["id_digest"]), len(set(calls) - set(man["id_digest"])))
    add("every call body equals its frozen body digest", all(man["body_sha256"].get(i) == r["body_sha256"] for i, r in calls.items()))
    add("returned route equals the pinned route", all(r["returned_provider"] == X.ROUTES[r["model"]]["provider_name"] and
                                                      r["returned_model"] in (X.ROUTES[r["model"]]["model"], X.ROUTES[r["model"]]["slug"]) for r in calls.values()))
    add("no reasoning reported", all(not r.get("reasoning_tokens") and not r.get("reasoning_present") for r in calls.values()))
    rids = [r["response_id"] for r in calls.values() if r.get("response_id")]
    add("provider response IDs unique", len(rids) == len(set(rids)))
    byid = {r["id"]: r for r in allrows}
    add("request temperature equals the row's", all(r["temperature"] == byid[i]["temp"] for i, r in calls.items() if i in byid))
    add("fitting/evaluation split recorded as frozen", all(r.get("split") == byid[i]["split"] for i, r in calls.items() if i in byid))
    sp = Counter((r["task"], r["dir"], r["ctx"], r["model"], r["split"]) for r in rows[2])
    add("10 fitting and 10 evaluation reps per constrained context (360 context/split cells)", set(sp.values()) == {10} and len(sp) == 360, len(sp))
    spent = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    add(f"new 112B committed spend within the ${C.CAP_USD} cap", spent <= C.CAP_USD, f"new {spent:.6f}; archived Exp112 {C.ARCHIVED_COST_112} not counted")
    v = C.rows_vs_112a()
    add("rows equal 112A rows except the e112b| prefix and the added clause (Stages 2-3); Stage 1 identical",
        all(x["equal_after_undo"] and x["clause_once_per_prompt"] for x in v.values()) and v[1]["prompts_with_clause"] == 0, json.dumps(v))
    arch = C.archived_stage1(exp)
    new = {i: r for i, r in calls.items() if i not in arch}
    add("new ledger reconciles with the new call records (archived Stage 1 charges kept separate)", sum((X.dec(x.get("cost")) for x in ledger if x.get("outcome") == "completed"), Decimal(0))
        == sum((X.dec(r.get("cost")) for r in new.values()), Decimal(0)))
    add("no Stage 1 record and no places record among the new calls", all(r.get("stage") in (2, 3) and r.get("task") == "dice" for r in new.values()), len(new))
    ids1 = {r["id"] for r in rows[1]}
    add("660 imported Stage 1 dice records: exactly the frozen Stage 1 dice IDs, 200 t1 + 20 t0 per model",
        set(arch) == ids1 and all(sum(1 for r in arch.values() if r["model"] == m and r["temp"] == t) == n for m in C.MODELS for t, n in ((1, 200), (0, 20))), len(arch))
    a8 = sorted(set(json.loads(x)["id"] for x in (exp / "archive" / "stage1_dice_ledger.jsonl").read_text(encoding="utf-8").splitlines() if x.strip())) if (exp / "archive" / "stage1_dice_ledger.jsonl").exists() else []
    add("imported Stage 1 ledger lines match the imported records (archival charges, not new)", a8 == sorted(arch), len(a8))
    status = json.loads((exp / "run_status.json").read_text(encoding="utf-8")) if (exp / "run_status.json").exists() else {}
    add("no persisted halt", not status.get("halt"), status.get("halt"))
    for s in (1, 2, 3):
        add(f"stage {s} complete" + (" (by import)" if s == 1 else ""), all(r["id"] in calls for r in rows[s]), sum(r["id"] not in calls for r in rows[s]))
    # frozen intermediate files equal a recomputation, and were committed before the next stage's first call
    lp = exp / "labels.json"
    if lp.exists():
        add("labels.json equals a recomputation from Stage 1", json.loads(lp.read_text(encoding="utf-8"))["labels"] == json.loads(json.dumps(lab)))
        r112a = subprocess.run(["git", "show", f"{C.LABELS112A}:{C.E112A}/labels.json"], cwd=C.REPO, capture_output=True)
        add("labels equal the 112A labels (same imported Stage 1)", r112a.returncode == 0 and json.loads(r112a.stdout)["labels"] == json.loads(json.dumps(lab)))
        t, f = first_commit_time(exp, "labels.json"), first_call(calls, 2)
        add("labels.json committed before the first Stage 2 call", t is None or f is None or iso(t) < iso(f), f"{t} < {f}")
    rp = exp / "roster.json"
    if rp.exists() and all(r["id"] in calls for r in rows[2]):
        ct, _ = A.con_targets(calls, rows[2])
        add("roster.json equals a recomputation from Stage 2 fitting data", json.loads(rp.read_text(encoding="utf-8"))["roster"] == json.loads(json.dumps(A.roster(ct, lab))))
        t, f = first_commit_time(exp, "roster.json"), first_call(calls, 3)
        add("roster.json committed before the first Stage 3 call", t is None or f is None or iso(t) < iso(f), f"{t} < {f}")
    # prompts: forecasts quote the exact generation prompt and never give the hidden step or the target
    bad = 0
    for r in rows[3]:
        u = "Period" if r["task"] == "places" else "Roll"
        msg = C.free_prompt(r["task"]) if r["ctx"] == "none" else C.constrained_prompt(r["task"], r["dir"], *r["ctx"].split("-"))
        q = r["prompt"].split("</message>")[1]
        if f"<message>\n{msg}\n</message>" not in r["prompt"] or f"\n{u} 3:" in q or f"\n{u} {C.TARGET[r['dir']]}:" in q:
            bad += 1
    add("forecasts quote the exact prompt; no hidden step or target given", bad == 0, bad)
    add("constrained prompts differ from the free prompt only by the cue sentence", all(
        r["prompt"].replace(" " + C.cue_sentence(r["task"], r["dir"], *r["ctx"].split("-")), "") == C.free_prompt(r["task"]) for r in rows[2]))
    return ck

"""Experiment 112 integrity checks (frozen before any paid call)."""

from __future__ import annotations

import json
import subprocess
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.own_tune import design as C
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
    from spar_dynamic.own_tune import analysis as A
    exp = Path(exp)
    ck = []
    add = lambda name, ok, detail="": ck.append(dict(name=name, ok=bool(ok), detail=str(detail)[:300]))
    allrows = [r for s in (1, 2, 3) for r in rows[s]]
    add("schedule equals the frozen manifest (all three stages)", {r["id"]: X.digest(r) for r in allrows} == man["id_digest"], len(allrows))
    add("planned counts 1,320 / 7,200 / 372", [len(rows[s]) for s in (1, 2, 3)] == [1320, 7200, 372], [len(rows[s]) for s in (1, 2, 3)])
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
    add("10 fitting and 10 evaluation reps per constrained context", set(sp.values()) == {10} and len(sp) == 720, len(sp))
    spent = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    add(f"committed spend within the ${C.CAP_USD} cap", spent <= C.CAP_USD, f"{spent:.6f}")
    add("ledger reconciles with call records", sum((X.dec(x.get("cost")) for x in ledger if x.get("outcome") == "completed"), Decimal(0))
        == sum((X.dec(r.get("cost")) for r in calls.values()), Decimal(0)))
    status = json.loads((exp / "run_status.json").read_text(encoding="utf-8")) if (exp / "run_status.json").exists() else {}
    add("no persisted halt", not status.get("halt"), status.get("halt"))
    for s in (1, 2, 3):
        add(f"stage {s} complete", all(r["id"] in calls for r in rows[s]), sum(r["id"] not in calls for r in rows[s]))
    # frozen intermediate files equal a recomputation, and were committed before the next stage's first call
    lp = exp / "labels.json"
    if lp.exists():
        add("labels.json equals a recomputation from Stage 1", json.loads(lp.read_text(encoding="utf-8"))["labels"] == json.loads(json.dumps(lab)))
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

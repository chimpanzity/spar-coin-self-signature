"""Experiment 114 integrity checks (frozen before any paid call)."""

from __future__ import annotations

import json
import subprocess
from decimal import Decimal
from pathlib import Path

from spar_dynamic.five_steps_reasoning import design as C
from spar_dynamic.word_paths import design as X


def jl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def gitignored(path):
    r = subprocess.run(["git", "check-ignore", "-q", str(path)], cwd=C.REPO, capture_output=True)
    return r.returncode == 0


def checks(exp, a, settings, rows, calls, res):
    exp = Path(exp)
    ck = []
    add = lambda name, ok, detail="": ck.append(dict(name=name, ok=bool(ok), detail=str(detail)[:300]))
    add("pinned Exp111 inputs match the handoff's SHA-256 values", all(a["hashes"].get(k) == v for k, v in C.EXPECTED_SHA.items()),
        {k.split("/")[-1]: a["hashes"].get(k, "")[:12] for k in C.EXPECTED_SHA})
    add("pinned Exp111 scorer bytes", a["script_sha"] == C.SCRIPT_SHA256, a["script_sha"][:12])
    src = C.source_bodies(a)
    add("771 archived forward Hidden bodies (300 dice, 471 places)", len(src) == 771 and sum(1 for s in src if "|dice|" in s) == 300, len(src))
    for t in C.TASKS:
        for nm in ("hidden", "redo"):
            h = res["historical"][f"{t}|strict"][nm]
            add(f"historical strict {t} {nm} reproduces {C.HIST_STRICT[f'{t}|{nm}']}%", h is not None and round(h[0], 1) == C.HIST_STRICT[f"{t}|{nm}"],
                None if h is None else round(h[0], 2))
    add("Kimi forward-dice archived Hidden replies rescued by the label exception: 9 (reproduced from raw)", res["hist_rescued"].get("K|dice") == 9,
        json.dumps(res["hist_rescued"]))
    sm = json.loads((exp / "manifest_smoke1.json").read_text(encoding="utf-8")) if (exp / "manifest_smoke1.json").exists() else None
    if sm:
        srows = C.smoke_rows()
        add("smoke1 schedule equals its frozen manifest (72 rows)", {r["id"]: X.digest(r) for r in srows} == sm["id_digest"] and len(srows) == 72, len(srows))
    if settings and rows:
        man = json.loads((exp / "manifest_main.json").read_text(encoding="utf-8"))
        add("main schedule equals its frozen manifest", {r["id"]: X.digest(r) for r in rows} == man["id_digest"], len(rows))
        add("main bodies equal their frozen digests", all(X.body_sha(C.body_of(r, src)) == man["body_sha256"][r["id"]] for r in rows))
        add("each main body differs from its archived source only in reasoning and max_tokens",
            all({k for k in set(C.body_of(r, src)) | set(src[r["source_id"]]) if C.body_of(r, src).get(k) != src[r["source_id"]].get(k)} <= {"reasoning", "max_tokens"} for r in rows))
        byp = {}
        for r in rows:
            byp.setdefault(r["source_id"], {})[r["arm"]] = C.body_of(r, src)
        add("within each pair, Off and High bodies differ only in reasoning (same L)",
            all(set(p) == set(C.ARMS) and {k for k in p["off"] if p["off"][k] != p["high"].get(k)} == {"reasoning"} for p in byp.values()), len(byp))
        add("no smoke ID among main records", not any(i.split("|")[1].startswith("smoke") for i in calls), len(calls))
        add("every main call record belongs to the main manifest", set(calls) <= set(man["id_digest"]), len(set(calls) - set(man["id_digest"])))
        recs = [c for c in calls.values() if not c.get("missing")]
        add("every main call body equals its frozen body digest", all(man["body_sha256"].get(c["id"]) == c["body_sha256"] for c in recs))
        add("returned route equals the pinned route", all(c["returned_provider"] == X.ROUTES[c["model"]]["provider_name"] and
                                                          c["returned_model"] in (X.ROUTES[c["model"]]["model"], X.ROUTES[c["model"]]["slug"]) for c in recs))
        add("no reasoning reported in the Off arm", all(not c.get("reasoning_tokens") and not c.get("reasoning_present") for c in recs if c["arm"] == "off"),
            sum(1 for c in recs if c["arm"] == "off" and (c.get("reasoning_tokens") or c.get("reasoning_present"))))
        hi = [c for c in recs if c["arm"] == "high"]
        add("High replies reporting reasoning tokens (share)", not hi or sum(bool(c.get("reasoning_tokens")) for c in hi) / len(hi) >= C.MIN_REASONING_SHARE,
            f"{sum(bool(c.get('reasoning_tokens')) for c in hi)}/{len(hi)}")
        rids = [c["response_id"] for c in recs if c.get("response_id")]
        add("provider response IDs unique (main)", len(rids) == len(set(rids)))
        add("no completion beyond the row's ceiling", all((c.get("completion_tokens") or 0) <= c["L"] for c in recs))
        add("public raw records hold no reasoning text", all("reasoning" not in c and "reasoning_details" not in c for c in recs))
    led = jl(exp / "raw" / "main" / "ledger.jsonl") + jl(exp / "raw" / "smoke" / "ledger.jsonl")
    spent = sum((X.dec(x.get("cost")) + X.dec(x.get("provisional")) for x in led), Decimal(0))
    add(f"total committed spend within the ${C.CAP_USD} cap (smoke + main)", spent <= C.CAP_USD, f"{spent:.6f}")
    for sub in ("smoke", "main"):
        cs = jl(exp / "raw" / sub / "calls.jsonl")
        lg = jl(exp / "raw" / sub / "ledger.jsonl")
        add(f"{sub} ledger reconciles with its call records", sum((X.dec(x.get("cost")) for x in lg if x.get("outcome") == "completed"), Decimal(0))
            == sum((X.dec(c.get("cost")) for c in cs), Decimal(0)))
    add("private reasoning folder is gitignored", gitignored(exp / "private" / "reasoning.jsonl"))
    status = json.loads((exp / "run_status.json").read_text(encoding="utf-8")) if (exp / "run_status.json").exists() else {}
    add("no persisted halt", not status.get("halt"), status.get("halt"))
    for t in C.TASKS:
        rs = [r for r in rows if r["task"] == t]
        if rs:
            add(f"main {t} complete", all(r["id"] in calls and not calls[r["id"]].get("missing") for r in rs),
                sum(r["id"] not in calls for r in rs))
    return ck

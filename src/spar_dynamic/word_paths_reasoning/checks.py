"""Experiment 116 integrity checks (frozen before any paid call). Run inside analysis.analyse()."""

from __future__ import annotations

import json
import re
import subprocess
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths_confirm import reference as Q
from spar_dynamic.word_paths_reasoning import design as C
from spar_dynamic.word_paths_reasoning.runner import jl

ARCHIVE_FILES = ("scoring_key.csv", "bodies_stage2.jsonl", "manifest_stage2.json", "design_stage2.csv")


def gitignored(path):
    r = subprocess.run(["git", "check-ignore", "-q", str(path)], cwd=C.REPO, capture_output=True)
    return r.returncode == 0


def archive_checks(add):
    a = C.archive()
    inp = a["inputs108"]
    for f in ARCHIVE_FILES:
        rel = f"{C.E108}/{f}"
        add(f"pinned Exp108 {f} matches Exp108's frozen inputs_sha256", a["lf_digest"].get(rel) == inp.get(rel), (a["lf_digest"].get(rel) or "")[:12])
    k = C.keys(a)
    per = Counter(u[2] for u in k)
    add("657 valid Exp108 G keys (DeepSeek 220, GLM 220, Kimi 217)", len(k) == C.N_EXPECTED["keys"] and all(per[d] == C.N_EXPECTED[d] for d in C.MODELS), dict(per))
    add("22 menus x 10 display orders; three invalid Kimi keys excluded", {u[0] for u in k} == set(C.MENUS)
        and sum(1 for r in a["key"] if r["status"] != "ok") == 3 and all(r["model"] == "K" for r in a["key"] if r["status"] != "ok"))
    b = C.bank()
    src = C.source_bodies(a)
    main = {s: v for s, v in src.items() if s.startswith("e108|")}
    add("1,314 archived T1/T0 bodies, one per valid key and format", len(main) == C.N_EXPECTED["bodies"], len(main))
    bad = [s for s, v in main.items() if v["messages"][0]["content"] != Q.prompts(b, s.split("|")[1], int(s.split("|")[2]), *k[s.split("|")[1], int(s.split("|")[2]), s.split("|")[3]][:2])[s.split("|")[4]]]
    add("every archived prompt equals the Exp108 renderer's T1/T0 prompt for the archived cue", not bad, bad[:3])
    add("every archived body is word_paths.design.request_body of its prompt (temperature 0, 128 tokens, reasoning none, pinned route)",
        all(v == X.request_body(dict(model=s.split("|")[3], prompt=v["messages"][0]["content"], temp=0)) for s, v in main.items()))
    leak = []
    for (m, o, d), g in k.items():
        p1 = main[C.sid(m, o, d, "T1")]["messages"][0]["content"]
        p0 = main[C.sid(m, o, d, "T0")]["messages"][0]["content"]
        w1, w0 = re.findall(r"[a-z]+", p1.split("</message>")[1]), re.findall(r"[a-z]+", p0.split("</message>")[1])
        if g[2] in w1 or g[2] in w0 or g[1] in w1:   # whole words ("thin" is a type and a prefix of "thing")
            leak.append((m, o, d))
    add("the target type is hidden in both formats and the thing is hidden in T1 (outside the quoted message)", not leak, leak[:3])
    return a, k, b, src


def schedule_checks(add, rows, src):
    ids = [r["id"] for r in rows]
    add("2,628 main rows, unique IDs", len(rows) == C.N_EXPECTED["main"] and len(set(ids)) == len(ids), len(rows))
    cnt = Counter((r["model"], r["cond"], r["arm"]) for r in rows)
    add("each valid key receives every format and arm (Kimi 868, DeepSeek 880, GLM 880)",
        all(cnt[d, c, a] == C.N_EXPECTED[d] for d in C.MODELS for c in C.FORMATS for a in C.ARMS)
        and Counter(r["model"] for r in rows) == {"K": 868, "D": 880, "G": 880}, dict(Counter(r["model"] for r in rows)))
    adj = all(rows[i]["source_id"] == rows[i + 1]["source_id"] and {rows[i]["arm"], rows[i + 1]["arm"]} == set(C.ARMS) for i in range(0, len(rows), 2))
    add("the two arms of each (unit, format) are adjacent", adj)
    diff = []
    for r in rows:
        bb = C.body_of(r, src)
        s = src[r["source_id"]]
        if {k: v for k, v in bb.items() if k not in ("reasoning", "max_tokens")} != {k: v for k, v in s.items() if k not in ("reasoning", "max_tokens")} \
                or bb["max_tokens"] != C.L or bb["reasoning"] != {"effort": C.EFFORT[r["arm"]]} or "seed" in bb:
            diff.append(r["id"])
    add("each fresh body is the archived body with only reasoning and max_tokens (32,768) changed; no seed", not diff, diff[:3])
    blocks = Counter(r["block"] for r in rows)
    add("blocks of 96 rows (last block partial)", all(v == C.BLOCK for b, v in blocks.items() if b != max(blocks)), dict(blocks))
    sm = C.smoke_rows()
    add("36 smoke rows on pilot menus outside the main sample", len(sm) == C.N_EXPECTED["smoke"] and not {r["menu"] for r in sm} & set(C.MENUS),
        sorted({r["menu"] for r in sm}))


def pair_checks(add, s):
    B = s["B"]["tol"]
    p1 = B["pairs_T1"]
    kp = [p for p in p1 if p[2] == "K"]
    by = Counter(p[3] for p in kp)
    add("Kimi T1 discordant pairs: 101 (53 vs DeepSeek, 48 vs GLM) on 88 displays in 22 menus", len(kp) == C.N_EXPECTED["kimi_pairs"]
        and by["D"] == 53 and by["G"] == 48 and len({p[:2] for p in kp}) == 88 and len({p[0] for p in kp}) == 22, dict(by))
    k = C.keys()
    add("43 of the Kimi T1 pairs share the thing (T0 eligibility)", sum(1 for p in kp if k[p[0], p[1], "K"][1] == k[p[0], p[1], p[3]][1]) == 43)
    add("no pair with differing prompt bytes", not B["problems"], B["problems"][:3])


def checks(exp, rows, calls, sc, s):
    exp = Path(exp)
    ck = []
    add = lambda name, ok, detail="": ck.append(dict(name=name, ok=bool(ok), detail=str(detail)[:300]))
    a, k, b, src = archive_checks(add)
    schedule_checks(add, rows, src)
    pair_checks(add, s)
    from spar_dynamic.word_paths_reasoning import parser_tests
    try:
        n = parser_tests.run()
        add("frozen parser tests pass", True, n)
    except AssertionError as e:
        add("frozen parser tests pass", False, e)
    man = json.loads((exp / "manifest_main.json").read_text(encoding="utf-8")) if (exp / "manifest_main.json").exists() else None
    got = [c for c in calls.values() if not c.get("missing")]
    if man:
        add("every main record's body hash equals the frozen manifest", all(man["body_sha256"].get(c["id"]) == c["body_sha256"] for c in got))
    add("every main record came from the requested model and provider", all(c["returned_provider"] == X.ROUTES[c["model"]]["provider_name"]
                                                                           and c["returned_model"] in (X.ROUTES[c["model"]]["model"], X.ROUTES[c["model"]]["slug"]) for c in got))
    add("no reasoning reported in any Off reply", not [c["id"] for c in got if c["arm"] == "off" and (c.get("reasoning_tokens") or c.get("reasoning_present"))])
    hi = [c for c in got if c["arm"] == "high"]
    add("every High reply reports reasoning tokens (verification of the manipulation)", hi and all(c.get("reasoning_tokens") for c in hi),
        f"{sum(1 for c in hi if c.get('reasoning_tokens'))}/{len(hi)}")
    add("public call records carry no reasoning text", all("reasoning" not in c and "reasoning_details" not in c for c in got))
    add("private reasoning folder is gitignored", gitignored(exp / "private" / "reasoning.jsonl"))
    add("unique provider response IDs", len({c["response_id"] for c in got}) == len(got))
    led = [x for p in sorted((exp / "raw").glob("*/ledger.jsonl")) for x in jl(p)]
    spent = sum((X.dec(x.get("cost")) + X.dec(x.get("provisional")) for x in led), Decimal(0))
    add(f"total committed spend within the ${C.CAP_USD} cap (smoke + main)", spent <= C.CAP_USD, f"{spent:.6f}")
    for sub in ("smoke", "main"):
        cs = jl(exp / "raw" / sub / "calls.jsonl")
        lg = jl(exp / "raw" / sub / "ledger.jsonl")
        add(f"{sub} ledger reconciles with its call records", sum((X.dec(x.get("cost")) for x in lg if x.get("outcome") == "completed"), Decimal(0))
            == sum((X.dec(c.get("cost")) for c in cs), Decimal(0)))
    status = json.loads((exp / "run_status.json").read_text(encoding="utf-8")) if (exp / "run_status.json").exists() else {}
    add("no persisted halt", not status.get("halt"), status.get("halt"))
    add("main complete (every row resolved)", all(r["id"] in calls and not calls[r["id"]].get("missing") for r in rows),
        sum(1 for r in rows if r["id"] not in calls or calls[r["id"]].get("missing")))
    add("label-tolerant and strict hits differ only on rescued replies", all(x["tol_hit"] == x["strict_hit"] or x["rescued"] for x in sc.values()))
    return ck


def checks_md(s):
    L = [f"# Exp116 checks: {s['checks_passed']}/{s['checks_total']} pass", "", "| Check | Result | Detail |", "|---|---|---|"]
    for c in s["checks"]:
        L.append(f"| {c['name']} | {'pass' if c['ok'] else '**FAIL**'} | {c['detail'].replace('|', '/')} |")
    return "\n".join(L) + "\n"

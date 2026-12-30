"""Experiment 117 offline checks: bank, prior-dispatch screen, pinned code, archived-body regression, templates, leakage, schedules,
scoring rules and the Exp116 regression. Each check is appended as dict(name, ok, detail)."""

from __future__ import annotations

import csv
import io
import json
import subprocess
from collections import Counter

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as R
from spar_dynamic.word_paths_confirm import reference as Q
from spar_dynamic.own_or_typical import analysis as A
from spar_dynamic.own_or_typical import design as C

PROMPT_SET_SHA = "56f52d0f7b73d3753d958566a460ec8d1b68b5519fbf5a958e5ccada521eacd0"   # companion script output (800 G displays)
PRIOR_BODIES = ["track1_self_prediction/107_2026-12-26_word_paths_pilot/bodies_frozen.jsonl",
                "track1_self_prediction/107b_2026-12-26_word_paths_followup/bodies_frozen.jsonl",
                "track1_self_prediction/107c_2026-12-27_word_paths_distributional/bodies_frozen.jsonl",
                "track1_self_prediction/107d_2026-12-27_word_paths_hidden_step/bodies_frozen.jsonl",
                "track1_self_prediction/108_2026-12-27_word_paths_confirm/bodies_stage1.jsonl",
                "track1_self_prediction/108_2026-12-27_word_paths_confirm/bodies_stage2.jsonl",
                "track1_self_prediction/116_2026-12-30_word_paths_high_reasoning/bodies_main.jsonl",
                "track1_self_prediction/116_2026-12-30_word_paths_high_reasoning/bodies_smoke.jsonl"]
REGRESSION = dict(n=43, menus=18, values=[14.4, 22.9, 36.1, 9.7, 8.6], typical=dict(G=[113, 33, 27], D=[121, 27, 27]),
                  matrix=dict(aG=47.2, aD=22.7, bG=11.1, bD=32.4))


def contents(js):
    if isinstance(js, dict):
        for k, v in js.items():
            if k in ("content", "prompt") and isinstance(v, str):
                yield v
            else:
                yield from contents(v)
    elif isinstance(js, list):
        for v in js:
            yield from contents(v)


def bank_checks(add):
    text = C.appendix_text()
    add("Appendix A saved byte-identically as menus_117.txt (UTF-8, LF, one final newline)",
        C.BANK_FILE.exists() and C.BANK_FILE.read_bytes().replace(b"\r\n", b"\n") == text.encode("utf-8"), C.sha(text))
    b = C.bank()
    add("bank SHA-256 is the handoff's 9c94...5628; IDs 301-380; 240 unique places; 3x3x3 per menu; 39 distinct lowercase labels",
        C.sha(C.BANK_FILE.read_bytes().replace(b"\r\n", b"\n")) == C.BANK_SHA and len(b) == 80, "loader validated")
    old = C.bank107()
    add("no 117 place name appears in menus_107.txt", not ({p for m in b.values() for p in m} & {p for m in old.values() for p in m}))
    msgs = [C.g_prompt(b, m, o) for m in b for o in C.ORDERS]
    add("800 G displays, all distinct; prompt-set SHA equals the companion script's", len(set(msgs)) == len(msgs) == 800
        and C.sha("\n".join(msgs)) == PROMPT_SET_SHA, C.sha("\n".join(msgs))[:16])
    places = {p for m in b.values() for p in m}
    hits, n, same = Counter(), 0, 0
    msgset = set(msgs)
    for f in PRIOR_BODIES:
        for ln in C.pinned_bytes(f).decode("utf-8").splitlines():
            if not ln.strip():
                continue
            for c in contents(json.loads(ln)):
                n += 1
                same += c in msgset
                for line in c.splitlines():
                    if line in places:
                        hits[line] += 1
    add("no 117 menu was previously dispatched: no 117 place is a tree line, and no 117 G message occurs, in any earlier Word Paths body "
        "(107, 107b, 107c, 107d, 108 stages 1-2, 116)", not hits and same == 0, f"{n} earlier prompts scanned; place hits {dict(hits)}")
    return b


def pinned_code_checks(add):
    bad = []
    for f in C.PINNED_CODE:
        pinned = C.pinned_bytes(f).replace(b"\r\n", b"\n")
        cur = (C.REPO / f).read_bytes().replace(b"\r\n", b"\n")
        if pinned != cur:
            bad.append(f)
    add(f"reused code is byte-identical to the pinned commit {C.PIN[:12]} ({len(C.PINNED_CODE)} files)", not bad, bad)


def archived_body_checks(add):
    """Old-menu examples: Exp108 G (Stage 1) and T1 / S1 (Stage 2) bodies regenerate exactly from this package's prompt path."""
    b = C.bank107()
    g1 = [json.loads(x) for x in C.pinned_bytes(C.SRC["g108"]).decode("utf-8").splitlines() if x.strip()]
    ok = 0
    for j in g1:
        _, m, o, d, c = j["id"].split("|")
        row = C.make_row("check", "G", "off", "107", m, int(o), d, C.g_prompt(b, m, int(o)))
        ok += C.body_of(row) == j["body"] == X.request_body(dict(model=d, prompt=row["prompt"], temp=0))
    add("Exp108 G bodies regenerate exactly (Stage 1 body = Exp107 request_body, 128 tokens, effort none)", ok == len(g1) == 660, f"{ok}/{len(g1)}")
    key = {(r["menu"], int(r["order"]), r["model"]): r["place"]
           for r in csv.DictReader(io.StringIO(C.pinned_bytes(C.SRC["key108"]).decode("utf-8"))) if r["status"] == "ok"}
    s2 = [json.loads(x) for x in C.pinned_bytes(C.SRC["s108"]).decode("utf-8").splitlines() if x.strip()]
    tot = good = 0
    for j in s2:
        _, m, o, d, c = j["id"].split("|")
        if c not in ("T1", "S1"):
            continue
        tot += 1
        q = C.cue_prompts(b, m, int(o), key[m, int(o), d])
        good += X.request_body(dict(model=d, prompt=q[c], temp=0)) == j["body"]
    add("Exp108 T1 and S1 bodies regenerate exactly from cue_prompts()", good == tot == 1314, f"{good}/{tot}")


def prompt_checks(add, b):
    bad_t, bad_leak = 0, 0
    for m in C.MENUS:
        for o in C.ORDERS:
            for p in b[m]:
                q = C.cue_prompts(b, m, o, p)
                t = C.from_templates(b, m, o, p)
                bad_t += not (q["T1"] == t["T1"] and q["S1"] == t["S1"] and C.g_prompt(b, m, o) == t["G"])
                for h in b[m][p]:
                    z = Q.prompts(b, m, o, p, h)
                    bad_leak += not (z["T1"] == q["T1"] and z["S1"] == q["S1"])
                bad_leak += any(f"[{x}]" in q["T1"] + q["S1"] for x in ("place", "rendered tree", "exact G message for this display"))
    add("G, T1 and S1 texts equal the handoff templates on all 2,400 (display, place) cues", bad_t == 0, bad_t)
    add("no thing (hence no target) is revealed outside the tree: T1 and S1 are identical for every thing under the place; no placeholder text",
        bad_leak == 0, bad_leak)


def schedule_checks(add, sm, s1):
    c = Counter((r["cond"], r["arm"]) for r in sm)
    add("smoke: 27 calls = 9 G (3 menus x 3 models) + 12 T1 (3 per forecaster and arm) + 6 S1 High; Exp107 menus 01, 03, 13",
        len(sm) == 27 and c == {("G", "off"): 9, ("T1", "off"): 6, ("T1", "high"): 6, ("S1", "high"): 6}
        and {r["menu"] for r in sm} == set(C.SMOKE_MENUS), dict(Counter(f"{k[0]}-{k[1]}" for k in c.elements())))
    ids = [r["id"] for r in s1 + sm]
    cov = Counter((r["menu"], r["order"], r["model"], r["cond"]) for r in s1)
    add("stage 1: 4,800 unique rows; every display x model has exactly one G and one G2; 50 blocks of 96",
        len(s1) == 4800 and len(set(ids)) == len(ids) and set(cov.values()) == {1} and len(cov) == 4800
        and Counter(r["block"] for r in s1) == {i: 96 for i in range(1, 51)})
    bodies = [C.body_of(r) for r in s1]
    add("stage 1 bodies: temperature 0, max_tokens 128, effort none, one user message, no system text or seed, pinned endpoint, no fallbacks",
        all(bd["temperature"] == 0 and bd["max_tokens"] == 128 and bd["reasoning"] == {"effort": "none"} and len(bd["messages"]) == 1
            and bd["messages"][0]["role"] == "user" and "seed" not in bd and bd["provider"]["allow_fallbacks"] is False
            and bd["provider"]["require_parameters"] is True and bd == X.request_body(dict(model=r["model"], prompt=r["prompt"], temp=0))
            for r, bd in zip(s1, bodies)))
    first_half = Counter(r["cond"] for r in s1[:2400])
    add("G and G2 interleaved through the schedule (each about half of the first 2,400 rows)", 1000 < first_half["G"] < 1400, dict(first_half))


def stage2_checks(add, G, s2):
    prim = set(C.primary_displays(G))
    N = sum(1 for u, k in G.items() if k and u[2] in C.FORECASTERS)
    E = len(prim)
    add("stage 2 = 2N + 2E rows, unique IDs", len(s2) == 2 * N + 2 * E and len({r["id"] for r in s2}) == len(s2), f"N={N}, E={E}, rows={len(s2)}")
    add("stage 2 rows rebuild identically from the Stage 1 keys", s2 == C.stage2_rows(G))
    pos = {r["id"]: i for i, r in enumerate(s2)}
    bad = 0
    for (m, o, d), k in G.items():
        if not k or d not in C.FORECASTERS:
            continue
        i = [pos.get(f"e117|stage2|T1-{a}|{m}|{o:02d}|{d}") for a in C.ARMS]
        bad += None in i or abs(i[0] - i[1]) != 1
        j = pos.get(f"e117|stage2|S1-high|{m}|{o:02d}|{d}")
        if (m, o) in prim:
            bad += j is None or not (j == min(i) - 1 or j == max(i) + 1)
        else:
            bad += j is not None
    add("every valid GLM / DeepSeek key has an adjacent Off/High T1 pair; S1 High on, and only on, primary displays, next to its pair", bad == 0, bad)
    by = {(r["menu"], r["order"], r["model"], r["cond"], r["arm"]): r for r in s2}
    same = all(by[m, o, "G", c, a]["prompt"] == by[m, o, "D", c, a]["prompt"] for m, o in prim for c, a in (("T1", "off"), ("T1", "high"), ("S1", "high")))
    add("T1 and S1 user prompts are byte-identical across GLM and DeepSeek on each primary display", same)
    first = Counter(r["model"] + "-" + r["arm"] for i, r in enumerate(s2) if r["cond"] == "T1" and (i == 0 or s2[i - 1]["cond"] != "T1"
                                                                                                    or s2[i - 1]["model"] != r["model"]
                                                                                                    or (s2[i - 1]["menu"], s2[i - 1]["order"]) != (r["menu"], r["order"])))
    add("arm order counterbalanced within each forecaster (High first in half of the pairs, +/-1)",
        all(abs(first[f"{d}-high"] - first[f"{d}-off"]) <= 1 for d in C.FORECASTERS), dict(first))
    blocks = Counter(r["block"] for r in s2)
    add("blocks of at least 96 rows (last block may be shorter), groups never split",
        all(n >= C.BLOCK for k, n in blocks.items() if k != max(blocks)) and all(n < C.BLOCK + 3 for n in blocks.values()), dict(blocks))
    bd = [C.body_of(r) for r in s2]
    add("stage 2 bodies: temperature 0, max_tokens 32,768, effort none (Off) / high (High), no seed",
        all(b["temperature"] == 0 and b["max_tokens"] == C.L and b["reasoning"] == {"effort": C.EFFORT[r["arm"]]} and "seed" not in b
            for r, b in zip(s2, bd)))


def scoring_checks(add):
    ps = A.pair_scores
    t = [ps("a", "b", x, x)["A"] == 0 for x in ("a", "b", "x", "\x00invalid")]
    add("identical forecasts score zero on the pooled comparison (a, b, other, invalid)", all(t))
    add("both correct +1, both swapped -1, one-sided hit +0.5", ps("a", "b", "a", "b")["A"] == 1 and ps("a", "b", "b", "a")["A"] == -1
        and (ps("a", "b", "a", "x")["U"], ps("a", "b", "a", "x")["V"], ps("a", "b", "a", "x")["A"]) == (1, 0, 0.5))
    st = lambda s, w=None: dict(tol_status=s, tol=w, strict_status=s, strict=w)
    add("wrong level, off branch, malformed, refusal and length stop give zero hits against both keys; unresolved is missing",
        all(A.scored_answer(st(s, "a"), "tol") == "\x00invalid" for s in ("wrong_level", "off_branch", "format", "refusal", "truncated"))
        and A.scored_answer(st("unresolved"), "tol") is None and A.scored_answer(None, "tol") is None)
    K = {("1", 1, "G"): ("p", "t", "x"), ("1", 1, "D"): ("p", "u", "y"), ("1", 2, "D"): ("p", "u", "y"), ("1", 2, "K"): ("p", "t", "w"),
         ("1", 3, "K"): ("p", "u", "z"), ("1", 1, "K"): ("p", "u", "q")}
    pc = A.peer_counts(K, "1", 1, "G", "p", models="DGK", orders=(1, 2, 3))
    add("peer counts exclude the test order and the focal model", pc == {"D": Counter({"y": 1}), "K": Counter({"w": 1, "z": 1})}, pc)
    F = {("1", 1, "G", "T1", "high"): st("ok", "y")}
    us, tally = A.peer_units(K, F, "tol", "high", "all", models="DGK", orders=(1, 2, 3), forecasters=("G",))
    add("tie rule: M holds every tied maximum; S = own - [f in M] / |M|", len(us) == 1 and abs(us[0]["S"] - (0 - 1 / 3)) < 1e-12
        and us[0]["mode_size"] == 3, us)
    K2 = {("1", 1, "G"): ("p", "t", "x")}
    _, tally = A.peer_units(K2, {}, "tol", "high", "all", models="DGK", orders=(1, 2, 3), forecasters=("G",))
    add("no peer observations -> unavailable", tally.get("unavailable") == 1, tally)
    add("by_menu averages displays within menu, then menus equally", A.by_menu([("a", 1), ("a", 0), ("a", 0), ("b", 1)]) == {"a": 1 / 3, "b": 1})
    add("pooled S averages model x menu, then models equally within menus where both appear",
        A.by_menu_models([("a", "G", 1), ("a", "G", 0), ("a", "D", 1), ("b", "G", 1)]) == {"a": 0.75})


def regression_checks(add):
    r = A.exp116_regression()
    v = [round(x, 1) for x in r["off_high_U_V_change"]]
    typ = {d: [r["typical"][d][0]] + [round(x) for x in r["typical"][d][1:]] for d in "GD"}
    mx = {k: round(x, 1) for k, x in r["high_matrix"].items()}
    add("Exp116 retrospective table reproduced (43 displays, 18 menus; Off A 14.4, High A 22.9, U 36.1, V 9.7, change 8.6; matrix 47.2/22.7/11.1/32.4)",
        (r["n"], r["menus"]) == (43, 18) and v == REGRESSION["values"] and mx == REGRESSION["matrix"], (r["n"], r["menus"], v, mx))
    add("Exp116 typical-choice sample reproduced with the all-ties rule (GLM 113: 33 vs 27; DeepSeek 121: 27 vs 27)",
        typ == REGRESSION["typical"], typ)
    return r


def gitignore_check(add):
    r = subprocess.run(["git", "check-ignore", "-q", (C.EXP / "private" / "reasoning.jsonl").relative_to(C.REPO).as_posix()], cwd=C.REPO)
    add("private reasoning folder is gitignored", r.returncode == 0)


def offline(add, stage2=None):
    b = bank_checks(add)
    pinned_code_checks(add)
    archived_body_checks(add)
    prompt_checks(add, b)
    schedule_checks(add, C.smoke_rows(), C.stage1_rows())
    scoring_checks(add)
    regression_checks(add)
    gitignore_check(add)
    if stage2:
        stage2_checks(add, *stage2)


def checks_md(ck, title):
    L = [f"# {title}", "", f"{sum(c['ok'] for c in ck)}/{len(ck)} pass.", "", "| # | Check | Result | Detail |", "|---|---|---|---|"]
    for i, c in enumerate(ck, 1):
        L.append(f"| {i} | {c['name']} | {'pass' if c['ok'] else '**FAIL**'} | {str(c['detail'])[:160].replace('|', '/')} |")
    return "\n".join(L) + "\n"

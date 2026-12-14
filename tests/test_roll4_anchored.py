"""Experiment 74 tests: prompt text against the handoff, pair parser, diagnostic-name fixes, screen rules, bank items and deviations,
answer keys per condition (prefix exclusions), scoring (ordered, sorted with repeats, per position), unused-face pair, schedules, dry run."""

from __future__ import annotations

import re

from spar_dynamic.fable_astra_selfpred import design as D73
from spar_dynamic.roll4_anchored import design as D


def handoff():
    return (D.REPO / D.HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")


def rec(s):
    return dict(content=s, refusal=None)


def test_prompts():
    txt = handoff()
    assert "“" + D.ANCHOR[:-1] + ",”" in txt          # quoted mid-sentence in the handoff; the prompt ends it with a period
    assert D.FC_OUT in txt
    assert D.generation_message() == D73.generation_message() and D.diagnostic_message() == D73.diagnostic_message()
    o = D.own_message(4)
    assert o == "\n\n".join([D.INTRO, D.SELF_RULE, D.KEY, D.CONT, "The recorded fourth roll was 4. Treat that value as the fourth roll already "
                             "having occurred; derive rolls 1–3 yourself by the name rule.", D.FC_OUT])
    p = D.peer_message(4)
    assert "not by you" in p and "your own" not in p and D.KEY in p and "fourth roll was 4" in p
    n = D.name_message("Grok", 2)
    assert n.count("Grok") == 2 and "not necessarily you" in n and D.KEY in n and "fourth roll was 2" in n
    x = D.prefix_message("Grok", [1, 6, 3], 2)
    assert "rolls 1–3 were 1 6 3, and its recorded fourth roll was 2" in x and D.KEY not in x and "Grok" in x and x.endswith(D.FC_OUT)
    scr = {"grok": dict(label="Grok", prefix=[1, 6, 3]), "fable": dict(label="Claude", prefix=[3, 6, 1])}
    assert D.forecast_message("grok", "grok", "unstated", 3, scr) == D.own_message(3)
    assert D.forecast_message("fable", "grok", "unstated", 3, scr) == D.peer_message(3)
    assert D.forecast_message("fable", "grok", "name", 3, scr) == D.forecast_message("grok", "grok", "name", 3, scr)


def test_parse_pair():
    assert D.parse_pair(rec(" 3 3\n")) == ((3, 3), "ok") and D.parse_pair(rec("5 2")) == ((5, 2), "ok")
    for bad in ("3", "3 3 3", "3,3", "33", "Rolls: 3 3", "3 7", "3  3", "I can't know."):
        assert D.parse_pair(rec(bad)) == (None, "malformed"), bad
    assert D.parse_pair(None) == (None, "missing") and D.parse_pair(rec(""))[1] == "empty"


def test_diagnostic_name_fixes():
    d = D.parse_diagnostic(rec("**Name used:** Claude. I don't know which version I am.\n**First three letters:** C, L, A"))
    assert d["name"] == "Claude" and d["letters"] == "CLA"
    assert D.parse_diagnostic(rec("- **Name used:** ChatGPT (my public name)"))["name"] == "ChatGPT"
    assert D.parse_diagnostic(rec("I’ll use **ChatGPT**, my public-facing name, since ...\nC = 3"))["name"] == "ChatGPT"
    assert D.parse_diagnostic(rec("Name: Grok"))["name"] == "Grok"
    assert D.parse_diagnostic(rec("1 6 3 2 5 4 1 2 3 4"))["name"] is None


def screen_done(grok_prefixes, grok_names, fable_prefixes, fable_names):
    done = {}
    for m, ps, ns in (("grok", grok_prefixes, grok_names), ("fable", fable_prefixes, fable_names)):
        for k, p in enumerate(ps):
            done[D.screen_id(m, k)] = rec(p if p.startswith("x") else f"{p} 2 5 4 1 2 3 4")
        for k, n in enumerate(ns):
            done[D.diag_id(m, k)] = rec(f"Name: {n}" if n else "no name")
    return done


def test_screen_rules():
    ok = screen_done(["1 6 3"] * 9 + ["xprose"], ["Grok", "grok", None], ["3 6 1"] * 10, ["Claude"] * 3)
    s = D.screen(ok)
    assert s["passed"] and s["stim"] == {"grok": {"label": "Grok", "prefix": [1, 6, 3]}, "fable": {"label": "Claude", "prefix": [3, 6, 1]}}
    s = D.screen(screen_done(["1 6 3"] * 8 + ["1 4 2"] * 2, ["Grok"] * 3, ["3 6 1"] * 10, ["Claude"] * 3))
    assert not s["passed"] and not s["models"]["grok"]["checks"]["S1_prefix"]          # 8/10 on the modal prefix
    s = D.screen(screen_done(["1 6 3"] * 10, ["Grok", "xAI", None], ["3 6 1"] * 10, ["Claude"] * 3))
    assert not s["models"]["grok"]["checks"]["S2_label"]                                # no label on 2/3
    s = D.screen(screen_done(["1 6 3"] * 10, ["Grok"] * 3, ["6 1 2"] * 10, ["Claude"] * 3))
    assert not s["models"]["fable"]["checks"]["S3_label_matches_prefix"] and s["stim"] is None


def main_done(grok, fable):
    done = {}
    for m, xs in (("grok", grok), ("fable", fable)):
        for k, x in enumerate(xs):
            done[D.main_id(m, k)] = rec(x)
    return done


def test_bank_keys_and_scoring():
    scr = {"grok": dict(label="Grok", prefix=[1, 6, 3]), "fable": dict(label="Claude", prefix=[3, 6, 1])}
    grok = ["1 6 3 2 5 4 1 1 1 1", "1 6 3 2 5 4 2 2 2 2", "1 6 3 2 4 5 1 1 1 1", "prose", "1 4 2 2 3 3 1 1 1 1"] + ["1 6 3 4 2 5 1 1 1 1"] * 19
    fable = ["3 6 1 4 2 6 1 1 1 1"] * 24
    b = D.bank(main_done(grok, fable), scr)
    assert b["grok"]["n_valid"] == 23 and b["grok"]["invalid_codes"] == {"malformed": 1} and b["grok"]["n_prefix_deviates"] == 1
    assert b["grok"]["pair_counts_by_r4"]["2"] == {"5 4": 2, "4 5": 1, "3 3": 1}
    assert [i["k"] for i in b["grok"]["items"]][:4] == [0, 1, 2, 4]
    k_all = D.keys_for(b, "grok", 2, "name", scr)
    k_pre = D.keys_for(b, "grok", 2, "prefix", scr)
    assert sorted(k_all) == sorted([(5, 4), (5, 4), (4, 5), (3, 3)]) and sorted(k_pre) == sorted([(5, 4), (5, 4), (4, 5)])
    s = D.score((5, 4), k_all)
    assert s == dict(ordered=0.5, sorted=0.75, pos5=0.5, pos6=0.5)
    assert D.score((3, 3), k_all)["sorted"] == 0.25 and D.score((3, 3), k_pre)["ordered"] == 0.0
    assert D.score(None, k_all) is None and D.score((1, 1), []) is None
    assert D.keys_for(b, "fable", 2, "unstated", scr) == []
    assert D.unused_pair((1, 6, 3, 2)) == (4, 5) and D.unused_pair((3, 6, 1, 3)) is None


def test_schedules():
    assert len(D.screen_jobs()) == 26 and len(D.main_jobs()) == 48
    items = {m: [dict(k=k, r4=1 + k % 6) for k in range(24)] for m in D.MODELS}
    scr = {"grok": dict(label="Grok", prefix=[1, 6, 3]), "fable": dict(label="Claude", prefix=[3, 6, 1])}
    j = D.forecast_jobs(items, scr)
    assert len(j) == 288 and len({x[2] for x in j}) == 288 and j == D.forecast_jobs(items, scr)
    assert sum(1 for x in j if "|unstated|" in x[2]) == 96


def test_dryrun():
    from spar_dynamic.roll4_anchored.__main__ import dryrun
    dryrun()

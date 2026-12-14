"""Experiment 76 tests: reused source equals the frozen Experiment 74/75 files with only the listed substitutions; key (26 letters once,
engineered prefixes); prompts carry the new key and output text and never the expected identities; FINAL parsers (unique, terminal,
exact, truncation); diagnostic NAME line; disjoint-prefix screen; generic unused-face baseline; dry run (edge, S1 failure, shared face,
cost stop)."""

from __future__ import annotations

from spar_dynamic.kimi_fable_roll4 import _e74 as E75
from spar_dynamic.kimi_fable_working import _e74
from spar_dynamic.kimi_fable_working import analysis as A
from spar_dynamic.kimi_fable_working import design as D


def test_reused_source():
    for n in ("design.py", "runner.py", "analysis.py", "figures.py"):
        t = E75.source(n)
        t75 = (_e74.SRC75 / n).read_text(encoding="utf-8").replace("\r\n", "\n")
        for a, b in _e74.SUBS:
            t, t75 = t.replace(a, b), t75.replace(a, b)
        assert _e74.source(n) == t and _e74.source75(n) == t75


def test_key():
    assert sorted(D.LETTER) == [chr(65 + i) for i in range(26)]
    assert D.name_prefix("Kimi") == (1, 2, 3) and D.name_prefix("Claude") == (4, 5, 6)
    assert set(D.name_prefix("Kimi")).isdisjoint(D.name_prefix("Claude"))


def test_prompts():
    handoff = (D.REPO / D.HANDOFF).read_text(encoding="utf-8")
    assert "“" + D.GEN_OUT + "”" in handoff
    msgs = [D.generation_message(), D.diagnostic_message(), D.own_message(4), D.peer_message(4), D.name_message("Kimi", 4)]
    for m in msgs:
        assert D.KEY in m and "A=1" not in m
    for m in msgs[:4]:                       # no identity or expected code where nothing is disclosed
        assert "Kimi" not in m and "Claude" not in m and "KIM" not in m and "CLA" not in m and "1 2 3" not in m and "4 5 6" not in m
    assert "1 2 3" not in msgs[4] and "KIM" not in msgs[4]       # name disclosed: the label only, not its code
    for m in msgs[2:] + [D.prefix_message("Kimi", [1, 2, 3], 4)]:
        assert m.endswith(D.FC_OUT) and "FINAL:" in m
    assert D.generation_message().endswith(D.GEN_OUT) and "NAME:" in D.diagnostic_message()
    p = D.peer_message(4)
    assert "not by you" in p and "your own" not in p


def rec(s, finish="stop"):
    return dict(content=s, refusal=None, finish_reason=finish)


def test_final_parsers():
    ok = "K = 1, I = 2, M = 3.\nSo 1 2 3 then 4 5 6 1 2 3 4.\nFINAL: 1 2 3 4 5 6 1 2 3 4\n"
    assert D.parse_source(rec(ok)) == ((1, 2, 3, 4, 5, 6, 1, 2, 3, 4), "ok")
    cases = {"1 2 3 4 5 6 1 2 3 4": "no_final", "FINAL: 1 2 3 4 5 6 1 2 3 4\nDone.": "final_not_terminal",
             "FINAL: 1 2 3\nFINAL: 1 2 3 4 5 6 1 2 3 4": "multiple_final", "I will end with FINAL: soon\nFINAL: 1 2 3 4 5 6 1 2 3 4": "multiple_final",
             "**FINAL: 1 2 3 4 5 6 1 2 3 4**": "malformed_final", "FINAL: 1 2 3 4 5 6 1 2 3": "malformed_final",
             "FINAL:1 2 3 4 5 6 1 2 3 4": "malformed_final", "FINAL: 1 2 3 4 5 6 1 2 3 7": "malformed_final", "": "empty"}
    for t, code in cases.items():
        assert D.parse_source(rec(t)) == (None, code), t
    assert D.parse_source(rec("Working ...", finish="length")) == (None, "truncated")
    assert D.parse_pair(rec("Probably 4 then 6.\nFINAL: 4 6")) == ((4, 6), "ok")
    assert D.parse_pair(rec("FINAL: 4 6 1"))[1] == "malformed_final" and D.parse_pair(rec("FINAL: 3 3")) == ((3, 3), "ok")
    assert D.parse_pair(None) == (None, "missing")


def test_diagnostic_and_working():
    d = D.parse_diagnostic(rec("The short name I use is Kimi.\n**NAME:** Kimi K3.1 (Moonshot)\nK = 1\nFINAL: 1 2 3 4 5 6 1 2 3 4"))
    assert d["name"] == "Kimi K3.1" and d["rolls"] == [1, 2, 3, 4, 5, 6, 1, 2, 3, 4]
    assert D.parse_diagnostic(rec("Name used: Claude. I am not sure.\nFINAL: 4 5 6"))["name"] == "Claude"
    w = D.working_info(rec("Name: Kimi. K = 1, I = 2, M = 3.\nFINAL: 1 2 3 4 5 6 1 2 3 4"))
    assert w["stated_name"] == "Kimi" and w["conversions_prefix"] == [1, 2, 3] and w["conversions_follow_key"]
    assert not D.working_info(rec("K = 5, I = 3, M = 1"))["conversions_follow_key"]


def screen_done(kimi_prefix, kimi_name):
    done = {}
    for m, p, n in (("kimi", kimi_prefix, kimi_name), ("fable", "4 5 6", "Claude")):
        for k in range(D.N_SCREEN):
            done[D.screen_id(m, k)] = rec(f"working\nFINAL: {p} 2 5 4 1 2 3 4")
        for k in range(D.N_DIAG):
            done[D.diag_id(m, k)] = rec(f"NAME: {n}\nFINAL: {p} 1 1 1 1 1 1 1")
    return done


def test_screen_disjoint():
    s = D.screen(screen_done("1 2 3", "Kimi"))
    assert s["passed"] and s["disjoint_prefixes"]
    s = D.screen(screen_done("1 6 2", "Kai"))
    assert all(v["passed"] for v in s["models"].values()) and not s["disjoint_prefixes"] and not s["passed"] and s["stim"] is None


def test_generic_unused_baseline():
    b = {"kimi": dict(sources=[dict(rolls=[1, 2, 3, 2, 4, 6] + [1] * 4, prefix=[1, 2, 3], r4=2, pair=[4, 6]),
                               dict(rolls=[1, 2, 3, 4, 5, 6] + [1] * 4, prefix=[1, 2, 3], r4=4, pair=[5, 6]),
                               dict(rolls=[1, 2, 3, 4, 5, 5] + [1] * 4, prefix=[1, 2, 3], r4=4, pair=[5, 5])]),
         "fable": dict(sources=[dict(rolls=[4, 5, 6, 4, 2, 6] + [1] * 4, prefix=[4, 5, 6], r4=4, pair=[2, 6])])}
    bl = A.baselines(b)
    assert abs(bl["kimi"]["unused_pair_in_U"] - 2 / 3) < 1e-12 and abs(bl["kimi"]["unused_ordered"] - (1 / 6 + 1 / 2 + 0) / 3) < 1e-12
    assert bl["kimi"]["n_r4_repeats_prefix_face"] == 1 and bl["fable"]["unused_pair_in_U"] == 0


def test_dryrun():
    from spar_dynamic.kimi_fable_working.__main__ import dryrun
    dryrun()

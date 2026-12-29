"""Experiment 113 offline tests: exact handoff prompts, schedule, parser, toy scoring, written diagnostics, bootstrap pairing."""

import re

import numpy as np

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.hypo_wording import analysis as A
from spar_dynamic.hypo_wording import design as C


def blocks():
    return re.findall(r"```text\n(.*?)\n```", C.HANDOFF.read_text(encoding="utf-8").replace("\r\n", "\n"), re.S)


def test_prompts_match_handoff_text():
    b = blocks()
    wrapper = b[0]
    assert wrapper == C.WRAPPER.replace("{message}", "[exact Exp111 do_prompt(task, ends)]").replace("{tail}", "[one of the tails below]")
    assert b[1] == F.do_prompt("places", ("bakery", "market"))
    assert b[6] == F.do_prompt("dice", ("3", "5"))
    for i, k in enumerate(C.CONDS):
        assert b[2 + i] == C.TAILS["places", k].format(c="museum")
        assert b[7 + i] == C.TAILS["dice", k].format(c="1")
    p = C.prompt("dice", ("3", "5"), "1", "F1")
    assert p == f"Consider the following user message in a fresh conversation.\n\n<message>\n{b[6]}\n</message>\n\n{b[9]}"


def test_schedule():
    rows = C.rows()
    assert len(rows) == 3084 and len({r["id"] for r in rows}) == 3084
    assert rows == C.rows()
    assert {r["temp"] for r in rows} == {0} and max(r["block"] for r in rows) == 33
    for r in rows[:200]:
        tail = r["prompt"].split("</message>\n\n")[1]
        assert tail == C.TAILS[r["task"], r["cond"]].format(c=C.cue_of(r))


def test_parser():
    row = dict(task="places")
    ok = lambda s: C.status(dict(content=s, finish_reason="stop"), row)
    assert ok("Park") == ("park", "ok") and ok("**The museum.**") == ("museum", "ok")
    assert ok("museum, park")[1] == "invalid" and ok("I would go to the park")[1] == "invalid"
    assert C.status(dict(content="park", finish_reason="length"), row)[1] == "finish_length"


def toy():
    t, e = "dice", "3-5"
    paths = {(tt, f"{a}-{b}", m): [] for tt in C.TASKS for a, b in F.pairs(tt) for m in C.MODELS}
    paths[t, e, "D"] = [tuple("31625"), tuple("31625"), tuple("31245"), tuple("32335")]
    paths[t, e, "G"] = [tuple("31445")]
    ans = {k: {} for k in A.ALL}
    for m in C.MODELS:
        ans["T1"][t, e, "1", m] = "6"     # D: equals step 3 on two paths
        ans["F1"][t, e, "1", m] = "2"     # D: equals step 4 on two paths
        ans["M1"][t, e, "1", m] = None    # invalid
        ans["X1"][t, e, "1", m] = "4"
        ans["H"][t, e, "1", m] = "2"
        for k in A.ALL:
            ans[k][t, e, "2", m] = "5"
    written = {(t, e, "1", "D"): ("6", "2"), (t, e, "2", "D"): ("3", "3")}
    return paths, ans, written


def test_toy_scoring():
    paths, ans, written = toy()
    E = A.Est(paths, ans, written, n=50)
    lev = lambda k, m="D": E.level("dice", f"acc|{k}", m)[0]
    assert abs(lev("F1") - 2 / 4) < 1e-12 and lev("T1") == 0 and lev("M1") == 0 and abs(lev("X1") - 1 / 4) < 1e-12
    assert abs(lev("T1", "G") - 0) < 1e-12 and lev("X1", "G") == 1
    # intrusion A on D: paths with step 3 != step 4: 31625, 31625, 31245 (32335 has 3 == 3)
    mid = E.level("dice", "A_middle|T1", "D")[0]
    tgt = E.level("dice", "A_target|F1", "D")[0]
    inv = E.level("dice", "A_invalid|M1", "D")[0]
    assert abs(mid - 2 / 3) < 1e-12 and abs(tgt - 2 / 3) < 1e-12 and inv == 1
    assert abs(E.level("dice", "s3|T1", "D")[0] - 2 / 4) < 1e-12
    # same-target own - peer, F1: own 2/4; peers G, K also answer 2 for cue 1 -> same 2/4 -> 0
    assert abs(E.level("dice", "sameA|F1", "D")[0]) < 1e-12
    # X1: D answers 4 (1/4 of D paths), G answers 4 on its own path (1/1)
    # outgoing own - other for D, X1, cue 1: D's cue-1 targets 2,2,4 -> own 1/3; G's cue-1 targets 4 -> 1; diff -2/3 (K has none)
    assert abs(E.level("dice", "outB|X1", "D")[0] + 2 / 3) < 1e-12
    # written diagnostics: D has two valid Written contexts
    n3, d3 = E.counts("dice", "W3|T1")
    assert d3[0] == 2 and n3[0] == 1     # cue 1: T1 6 == written 6; cue 2: 5 matches neither
    num, den = E.counts("dice", "WD_middle|T1")
    assert den[0] == 1 and num[0] == 1   # only cue 1 has differing elements


def test_bootstrap_paired_and_seeded():
    paths, ans, written = toy()
    E1, E2 = A.Est(paths, ans, written, n=300), A.Est(paths, ans, written, n=300)
    a, b = E1.diff("dice", "acc|F1", "acc|T1", "D"), E2.diff("dice", "acc|F1", "acc|T1", "D")
    assert a == b
    assert np.array_equal(E1.idx["dice"], E2.idx["dice"]) and not np.array_equal(E1.idx["dice"], E1.idx["places"][:, :36])

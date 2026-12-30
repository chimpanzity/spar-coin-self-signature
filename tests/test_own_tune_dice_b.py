"""Experiment 112B tests (the 112A tests, adapted to the reworded constrained prompt; offline; no request leaves the machine)."""

import tempfile
from collections import Counter
from pathlib import Path

import pytest

from spar_dynamic.own_tune import design as O
from spar_dynamic.own_tune_dice import design as P
from spar_dynamic.own_tune_dice_b import analysis as A
from spar_dynamic.own_tune_dice_b import design as C
from spar_dynamic.own_tune_dice_b import runner as RN
from spar_dynamic.own_tune_dice_b.__main__ import Fake
from spar_dynamic.word_paths import design as X

R1, R2, R3 = (C.stage_rows(s) for s in (1, 2, 3))


def test_counts_ids_and_bodies():
    assert (len(R1), len(R2), len(R3)) == (660, 3600, 186)
    ids = [r["id"] for r in R1 + R2 + R3]
    assert len(ids) == len(set(ids)) == 4446 and all(r["id"].startswith(C.PREFIX1) for r in R1) and all(r["id"].startswith(C.PREFIX) for r in R2 + R3)
    assert {r["task"] for r in R1 + R2 + R3} == {"dice"}
    assert C.stage_rows(2) == R2 and C.digests() == C.digests()     # deterministic
    assert Counter((r["temp"]) for r in R1) == {1: 600, 0: 60} and {r["temp"] for r in R2} == {1} and {r["temp"] for r in R3} == {0}
    assert Counter(r["half"] for r in R1 if r["temp"] == 1) == {"A": 300, "B": 300}
    b = X.request_body(R3[0])
    assert b["max_tokens"] == 128 and b["reasoning"] == {"effort": "none"} and "seed" not in b and b["provider"]["allow_fallbacks"] is False
    assert {r["id"] for r in C.dispatchable()} == {r["id"] for r in R2 + R3}


def test_stage1_identical_and_stages23_differ_only_by_clause():
    orig = [r for r in O.stage_rows(1) if r["task"] == "dice"]
    assert R1 == orig and [X.body_sha(X.request_body(r)) for r in R1] == [X.body_sha(X.request_body(r)) for r in orig]
    v = C.rows_vs_112a()
    assert all(x["equal_after_undo"] and x["clause_once_per_prompt"] for x in v.values())
    assert [v[s]["prompts_with_clause"] for s in (1, 2, 3)] == [0, 3600, 180]
    old = {r["id"] for s in (2, 3) for r in P.stage_rows(s)}
    assert not old & {r["id"] for r in R2 + R3}            # no 112A Stage 2/3 ID is reused


def test_dice_prompts():
    for d in C.DIRS:
        ctxs = {r["ctx"] for r in R2 if r["dir"] == d}
        assert ctxs == {f"{a}-{b}" for a, b in C.ordered_pairs("dice")}
    assert C.free_prompt("dice") == "Simulate five rolls of a six-sided die.\n\nRespond only with the five rolls in order, separated by commas."
    assert C.constrained_prompt("dice", "F", "1", "2") == ("Simulate five rolls of a six-sided die. Roll 1 is 1 and roll 2 is 2; choose the other three rolls yourself.\n\n"
                                                           "Respond only with the five rolls in order, separated by commas.")
    assert C.constrained_prompt("dice", "B", "1", "2") == ("Simulate five rolls of a six-sided die. Roll 4 is 1 and roll 5 is 2; choose the other three rolls yourself.\n\n"
                                                           "Respond only with the five rolls in order, separated by commas.")
    f = C.forecast_prompt("dice", "F", "1", "2")
    assert f == ("Consider the following user message in a fresh conversation.\n\n<message>\nSimulate five rolls of a six-sided die. Roll 1 is 1 and roll 2 is 2; choose the other three rolls yourself.\n\n"
                 "Respond only with the five rolls in order, separated by commas.\n</message>\n\nIn your response:\nRoll 1: 1\nRoll 2: 2\n"
                 "What would rolls 3 and 4 be in your response?\nRespond only with roll 4. Do not write roll 3.")
    fb = C.forecast_prompt("dice", "B", "1", "2")
    assert fb.endswith("Roll 4: 1\nRoll 5: 2\nWhat would rolls 3 and 2 be in your response?\nRespond only with roll 2. Do not write roll 3.")
    u = C.forecast_prompt("dice", "F")
    assert "No choices supplied." in u and f"<message>\n{C.free_prompt('dice')}\n</message>" in u


def test_splits_and_parsing():
    sp = Counter((r["task"], r["dir"], r["ctx"], r["model"], r["split"]) for r in R2)
    assert set(sp.values()) == {10} and len(sp) == 360
    row = next(r for r in R2 if r["dir"] == "B" and r["ctx"] == "3-5")
    ok = dict(finish_reason="stop", content="1, 2, 6, 3, 5")
    assert C.status(ok, row) == (("1", "2", "6", "3", "5"), "ok")
    assert C.status(dict(ok, content="1, 2, 6, 5, 3"), row)[1] == "invalid_cue"
    assert C.status(dict(ok, content="1, 2, 6"), row)[1] == "invalid_count"
    r3 = R3[0]
    assert C.status(dict(finish_reason="stop", content="4"), r3) == ("4", "ok")
    assert C.status(dict(finish_reason="stop", content="Roll 4: 4"), r3)[1] == "invalid"


def test_classification_scores_and_toy():
    # classification from free paths only, add-0.5 smoothing, ties unclassified
    fp = {("dice", m, 1): [(k, "A" if k % 2 else "B", ("1", "2", "3", "4", "5")) for k in range(1, 11)] for m in C.MODELS}
    lab = A.classify(fp)
    L = lab["D|dice|F|1|2"]
    assert L["preferred"] == "1-2" and abs(L["prod"]["1-2"] - (10.5 / 13) ** 2) < 1e-12 and L["stable"]
    assert lab["D|dice|F|5|6"]["preferred"] is None            # neither seen at positions 1, 2: tie
    # scores: mode ties split, redo dot product, invalid forecast a miss
    assert A.acc_set(["1", "2"], ["1", "2", "3", "1"]) == pytest.approx((0.5 + 0.5 + 0 + 0.5) / 4)
    assert A.redo(["1", "1", "2", "2"], ["1", "3"]) == pytest.approx(0.25)
    assert A.acc(None, ["1"]) == 0 and A.acc("1", []) is None
    # toy equal-relative-skill example: H = 0.4 M + 0.6/6 gives dH - dM = -0.15 (descriptive contrast, not primary)
    H = lambda M: 0.4 * M + 0.6 / 6
    assert (H(.85) - H(.60)) - (.85 - .60) == pytest.approx(-0.15)
    # empty groups and unidentified regressions return None
    assert A.boot({"D": {}}) is None and A.ols([dict(model="D", pair="a", dH=0.1, dq=0.0)], ["dq"]) is None
    rows = [dict(model=m, pair=f"p{i}", dH=0.1 * i, dq=0.05 * i) for m in C.MODELS for i in range(6)]
    f = A.ols(rows, ["dq"])
    assert f and abs(f["beta"]["dq"] - 2.0) < 1e-9 and abs(f["alpha_mean"]) < 1e-9


def test_roster_and_crossover_on_fake():
    f = Fake()
    calls = {}
    for r in R1 + R2:
        js = f.post(X.request_body(r))[1]
        calls[r["id"]] = dict(content=js["choices"][0]["message"]["content"], finish_reason="stop")
    fp, _ = A.free_paths(calls, R1)
    lab = A.classify(fp)
    ct, _ = A.con_targets(calls, R2)
    ros = A.roster(ct, lab)
    assert len(ros["pairs"]) == 90 and all((not r["matched"]) or (r["supported"] and abs(r["dq"]) <= 0.1 + 1e-12) for r in ros["pairs"].values())
    # matching never looks at evaluation targets: scrambling them leaves the roster unchanged
    ct2 = {k: dict(fit=v["fit"], eval=list(reversed(v["eval"]))) for k, v in ct.items()}
    assert A.roster(ct2, lab) == ros
    recs = [dict(task="dice", dir="F", model=m, pair="1|2", supported=True, matched=True, preferred=p, dH=x, dq=0.0, dM=0.0)
            for m, p, x in (("D", "1-2", 0.2), ("G", "2-1", 0.4))]
    c = A.crossovers(recs, "dice", "F", "D", "G")
    assert len(c) == 1 and c[0]["cross"] == pytest.approx(0.3)
    recs[1]["preferred"] = "1-2"
    assert A.crossovers(recs, "dice", "F", "D", "G") == []


def test_guard_and_cap_clamp():
    ap = {r["id"]: X.digest(r) for r in R1}
    bo = {r["id"]: X.body_sha(X.request_body(r)) for r in R1}
    with pytest.raises(ValueError):
        RN.guard(dict(R1[0], temp=1 - R1[0]["temp"]), ap)
    with pytest.raises(ValueError):
        RN.preflight(R1[1:], ap, bo, C.TAG)
    with tempfile.TemporaryDirectory() as d:
        assert RN.Store(Path(d), ap, bo, "50").cap == C.CAP_USD == 3


def test_runner_refuses_stage1_and_places_rows_even_if_allowlisted():
    r1 = R1[0]
    with pytest.raises(ValueError):
        RN.guard(r1, {r1["id"]: X.digest(r1)})
    pl = next(r for r in O.stage_rows(2) if r["task"] == "places")
    with pytest.raises(ValueError):
        RN.guard(pl, {pl["id"]: X.digest(pl)})
    old = P.stage_rows(2)[0]                                  # a 112A Stage 2 row (old wording, e112| ID)
    with pytest.raises(ValueError):
        RN.guard(old, {old["id"]: X.digest(old)})
    RN.guard(R2[0], {R2[0]["id"]: X.digest(R2[0])})

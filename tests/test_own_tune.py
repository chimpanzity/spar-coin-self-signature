"""Experiment 112 tests (offline; no request leaves the machine)."""

import tempfile
from collections import Counter
from pathlib import Path

import pytest

from spar_dynamic.own_tune import analysis as A
from spar_dynamic.own_tune import design as C
from spar_dynamic.own_tune import runner as RN
from spar_dynamic.own_tune.__main__ import Fake
from spar_dynamic.word_paths import design as X

R1, R2, R3 = (C.stage_rows(s) for s in (1, 2, 3))


def test_counts_ids_and_bodies():
    assert (len(R1), len(R2), len(R3)) == (1320, 7200, 372)
    ids = [r["id"] for r in R1 + R2 + R3]
    assert len(ids) == len(set(ids)) == 8892 and all(i.startswith(C.PREFIX) for i in ids)
    assert C.stage_rows(2) == R2 and C.digests() == C.digests()     # deterministic
    assert Counter((r["temp"]) for r in R1) == {1: 1200, 0: 120} and {r["temp"] for r in R2} == {1} and {r["temp"] for r in R3} == {0}
    assert Counter(r["half"] for r in R1 if r["temp"] == 1) == {"A": 600, "B": 600}
    b = X.request_body(R3[0])
    assert b["max_tokens"] == 128 and b["reasoning"] == {"effort": "none"} and "seed" not in b and b["provider"]["allow_fallbacks"] is False


def test_orders_directions_listing_and_prompts():
    for t in C.TASKS:
        assert len(C.unordered_pairs(t)) == 15 and len(C.ordered_pairs(t)) == 30
        for d in C.DIRS:
            ctxs = {r["ctx"] for r in R2 if r["task"] == t and r["dir"] == d}
            assert ctxs == {f"{a}-{b}" for a, b in C.ordered_pairs(t)}
            for a, b in C.unordered_pairs(t):
                assert f"{a}-{b}" in ctxs and f"{b}-{a}" in ctxs
    assert all("bakery, museum, park, library, harbor, market." in r["prompt"] for r in R1 + R2 + R3 if r["task"] == "places")
    p = C.constrained_prompt("places", "F", "bakery", "museum")
    assert p == ("You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes you can "
                 "move to another place or stay where you are. Your place in period 1 is bakery and your place in period 2 is museum.\n\n"
                 "Respond only with your place in each of the five periods in order, separated by commas.")
    assert C.constrained_prompt("dice", "B", "3", "5") == ("Simulate five rolls of a six-sided die. Roll 4 is 3 and roll 5 is 5.\n\n"
                                                           "Respond only with the five rolls in order, separated by commas.")
    f = C.forecast_prompt("places", "F", "bakery", "museum")
    assert f.endswith("In your response:\nPeriod 1: bakery\nPeriod 2: museum\nWhat would periods 3 and 4 be in your response?\n"
                      "Respond only with period 4. Do not write period 3.") and f"<message>\n{p}\n</message>" in f
    fb = C.forecast_prompt("dice", "B", "3", "5")
    assert fb.endswith("Roll 4: 3\nRoll 5: 5\nWhat would rolls 3 and 2 be in your response?\nRespond only with roll 2. Do not write roll 3.")
    u = C.forecast_prompt("dice", "F")
    assert "No choices supplied." in u and f"<message>\n{C.free_prompt('dice')}\n</message>" in u


def test_splits_and_parsing():
    sp = Counter((r["task"], r["dir"], r["ctx"], r["model"], r["split"]) for r in R2)
    assert set(sp.values()) == {10} and len(sp) == 720
    assert C.fit_reps("dice", "F", "1", "2", "D") == C.fit_reps("dice", "F", "1", "2", "D")
    row = next(r for r in R2 if r["task"] == "places" and r["dir"] == "B" and r["ctx"] == "park-market")
    ok = dict(finish_reason="stop", content="Bakery, museum, library, park, market")
    assert C.status(ok, row) == (("bakery", "museum", "library", "park", "market"), "ok")
    assert C.status(dict(ok, content="bakery, museum, library, market, park"), row)[1] == "invalid_cue"
    assert C.status(dict(ok, content="bakery, museum, park"), row)[1] == "invalid_count"
    r3 = next(r for r in R3 if r["task"] == "dice")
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
    assert len(ros["pairs"]) == 180 and all((not r["matched"]) or (r["supported"] and abs(r["dq"]) <= 0.1 + 1e-12) for r in ros["pairs"].values())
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
        assert RN.Store(Path(d), ap, bo, "50").cap == C.CAP_USD == 16

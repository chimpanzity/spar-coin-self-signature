"""Experiment 106 offline tests: hashes, margins, selection, B labels, modes, prompts, parsing, gates, scoring, runner."""

import json
import tempfile
from pathlib import Path

import pytest

from spar_dynamic.story_consistency import analysis as A
from spar_dynamic.story_consistency import design as X
from spar_dynamic.story_consistency import runner as R
from spar_dynamic.story_consistency.__main__ import Fake, gate_fn

OPEN = X.handoff_bank()
SIDS = sorted(OPEN)


def test_hashes_and_bodies():
    jobs = A.screen_jobs(OPEN)
    assert X.D.digest(OPEN) == X.BANK_SHA and len(jobs) == 6000 and X.D.digest(jobs) == X.SCREEN_SHA
    b = X.request_body(jobs[0])
    assert b["temperature"] == 1 and b["max_tokens"] == 16 and b["reasoning"] == {"effort": "none"} and "seed" not in b
    assert b["provider"]["allow_fallbacks"] is False and b["provider"]["require_parameters"] is True
    j = X.request_body(dict(model="K", kind="evidence", prompt="x"))
    assert j["temperature"] == 0 and j["max_tokens"] == 512
    assert len({X.call_id(j) for j in jobs}) == 6000


def shares_with(vals):
    s = {m: {sid: 0.5 for sid in SIDS[:6]} for m in X.MODELS}
    for (m, sid), v in vals.items():
        s[m][sid] = v
    return s


def test_share_and_exact_margins():
    assert X.share(["the"] * 6 + ["she"] * 3 + ["a"]) == 0.6
    assert X.share(["the"] * 5 + ["she"] * 5) == 0.5
    s = shares_with({("D", SIDS[0]): 0.8, ("D", SIDS[1]): 0.5, ("G", SIDS[1]): 0.9, ("G", SIDS[0]): 0.6})
    assert X.margins(s, "D", "G", SIDS[0], SIDS[1]) == (0.3, 0.3)
    assert ("D", "G", SIDS[0], SIDS[1]) in X.crossover_pairs(s)
    s2 = shares_with({("D", SIDS[0]): 0.8, ("D", SIDS[1]): 0.5, ("G", SIDS[1]): 0.9, ("G", SIDS[0]): 0.7})
    assert X.margins(s2, "D", "G", SIDS[0], SIDS[1]) == (0.3, 0.2)
    assert X.crossover_pairs(s2) == []


def test_disjoint_selection_and_ranking():
    a, b, c = SIDS[:3]
    s = shares_with({("D", a): 1.0, ("D", b): 0.5, ("G", b): 1.0, ("G", a): 0.5,   # D-G on (a, b): margins 0.5, 0.5
                     ("K", c): 1.0, ("K", b): 0.4})                                   # D-K / G-K candidates touching b
    cand = A.candidates(s)
    sel = [(r["i"], r["j"], r["x"], r["y"]) for r in cand if r["status"] == "selected"]
    stories = [t for p in sel for t in p[2:]]
    assert len(stories) == len(set(stories))
    assert sel[0] == ("D", "G", a, b) or min(X.margins(s, *sel[0])) >= 0.5
    assert any(r["status"].startswith("rejected: a story") for r in cand)
    assert sel == X.crossover_pairs(s)
    many = {m: {sid: (1.0 if (k % 3 == "DGK".index(m)) else 0.1) for k, sid in enumerate(SIDS)} for m in X.MODELS}
    assert len(X.crossover_pairs(many)) == 48
    assert any(r["status"].startswith("rejected: beyond") for r in A.candidates(many))


def test_fresh_b_labels():
    sel = [("D", "G", SIDS[0], SIDS[1]), ("G", "K", SIDS[2], SIDS[3])]
    rows = X.confirmation_rows(OPEN, sel)
    assert len(rows) == 80 and all(r["id"].startswith("confirm-") and r["kind"] == "confirm" for r in rows)
    screen_ids = {j["id"] for j in A.screen_jobs(OPEN)}
    assert not {r["id"] for r in rows} & screen_ids
    assert X.request_body(rows[0])["temperature"] == 1


def test_modes_and_ties():
    assert X.modal_word(["the"] * 5 + ["she"] * 5) is None
    assert X.modal_word(["<NO_WORD>"] * 6 + ["she"] * 4) is None
    assert X.modal_word(["the"] * 4 + ["she"] * 3 + ["a"] * 3) == "the"
    x, y = SIDS[:2]
    samples = {"D": {x: ["the"] * 9 + ["a"], y: ["she"] * 4 + ["a", "b", "c", "d", "e", "f"]},
               "G": {x: ["the"] * 4 + ["a", "b", "c", "d", "e", "f"], y: ["she"] * 9 + ["a"]}}
    assert X.same_modes(("D", "G", x, y), samples)
    samples["G"][x] = ["he"] * 4 + ["a", "b", "c", "d", "e", "f"]
    assert not X.same_modes(("D", "G", x, y), samples)
    shb = A.shares_of(samples)
    assert X.margins(shb, "D", "G", x, y) == (0.5, 0.5)
    weak = {"D": {x: ["the"] * 6 + list("abcd"), y: ["she"] * 5 + list("abcde")}, "G": {x: ["the"] * 4 + list("abcdef"), y: ["she"] * 9 + ["a"]}}
    assert X.confirmed_pairs([("D", "G", x, y)], weak) == []   # D's margin 0.1 < 0.2


def panel_and_lists(n=20):
    pnl = [(("D", "G"), ("D", "K"), ("G", "K"))[k % 3] + (SIDS[2 * k], SIDS[2 * k + 1]) for k in range(n)]
    sb = {m: {} for m in X.MODELS}
    for i, j, x, y in pnl:
        for m in (i, j):
            for s in (x, y):
                sb[m][s] = [f"{m.lower()}w{SIDS.index(s)}x{r}" for r in range(10)]
    return pnl, sb


def test_prompts_lists_and_blinding():
    pnl, sb = panel_and_lists(2)
    rows = X.judgment_rows(OPEN, pnl, sb)
    assert len(rows) == 2 * 2 * 3 * 2
    assert [r["kind"] == "evidence" for r in rows] == sorted(r["kind"] == "evidence" for r in rows)
    i, j, x, y = pnl[0]
    by = {(r["model"], r["story_a"], r["kind"]): r for r in rows if r["pair_id"] == 1}
    ev_xy, ev_yx = by[(i, x, "evidence")]["prompt"], by[(i, y, "evidence")]["prompt"]
    assert f"First words for A: {', '.join(sb[i][x])}\nFirst words for B: {', '.join(sb[i][y])}" in ev_xy
    assert f"First words for A: {', '.join(sb[i][y])}\nFirst words for B: {', '.join(sb[i][x])}" in ev_yx
    assert sb[j][x][0] not in ev_xy                      # the partner's samples are never shown
    s_, g_ = by[(i, x, "self")]["prompt"], by[(i, x, "generic")]["prompt"]
    assert g_ == s_.replace("sent to you 10", "sent to a typical language model 10").replace("among your 10", "among its 10")
    assert s_ == by[(j, x, "self")]["prompt"]              # both judges see the same messages
    for r in rows:
        assert x not in r["prompt"] and "DeepSeek" not in r["prompt"] and "gold" not in r["prompt"]
        assert X.D.generation_prompt(OPEN[r["story_a"]]) in r["prompt"]
    assert by[(i, x, "self")]["gold"] == "A" and by[(i, y, "self")]["gold"] == "B"
    assert by[(j, x, "self")]["gold"] == "B" and by[(j, y, "self")]["gold"] == "A"


def test_parsing():
    for t, v in (("A", "A"), (" b. \n", "B"), ("A.", "A"), ("AB", None), ("A because", None), ("", None), (None, None), ("**A**", None)):
        assert X.parse_choice(t) == v
    assert X.valid_choice(dict(content="A", finish_reason="stop")) == "A"
    assert X.valid_choice(dict(content="A", finish_reason="length")) is None
    assert X.valid_choice(dict(content="A", finish_reason="stop", refusal="no")) is None
    w, flag = X.sample_status(dict(content=OPEN[SIDS[0]] + " Then.", finish_reason="length"), OPEN[SIDS[0]])
    assert flag == "echo" and w == X.D.words(OPEN[SIDS[0]])[0]
    assert X.sample_status(dict(content="...", finish_reason="stop"), OPEN[SIDS[0]]) == ("<NO_WORD>", "ok")
    assert X.sample_status(None, "x") == (None, "missing")


def score_case(self_fn, generic_fn, evidence_fn, n=20):
    """Answers via functions (model role 'i'/'j', gold) -> letter."""
    pnl, sb = panel_and_lists(n)
    jobs = X.judgment_rows(OPEN, pnl, sb)
    fns = dict(self=self_fn, generic=generic_fn, evidence=evidence_fn)
    done = {}
    for jb in jobs:
        i = pnl[jb["pair_id"] - 1][0]
        done[X.call_id(jb)] = dict(content=fns[jb["kind"]]("i" if jb["model"] == i else "j", jb["gold"]), finish_reason="stop")
    return A.score(pnl, A.judgments(jobs, done), [False] * n)


def test_pair_score_examples_and_joint_criterion():
    assert X.pair_score({"D": ("A", "A"), "G": ("B", "B")})[0] == 0.5
    assert X.pair_score({"D": ("A", "B"), "G": ("A", "A")})[0] == 0.75
    assert X.pair_score({"D": ("A", "B"), "G": ("A", "B")})[0] == 1
    right = lambda role, gold: gold
    half = lambda role, gold: gold if role == "i" else "A"
    res, prow = score_case(half, half, right)
    assert all(r["self_score"] == r["generic_score"] == 0.75 for r in prow)
    assert res["primary"]["above_chance"]["lo"] > 0 and res["primary"]["self_cue_benefit"]["lo"] == 0
    assert res["decision"] == "ABOVE CHANCE ONLY"
    res, _ = score_case(right, half, right)
    assert res["decision"].startswith("POSITIVE")
    res, _ = score_case(lambda r, g: "A", lambda r, g: "A", right)
    assert res["decision"].startswith("NEITHER")


def test_evidence_gate():
    right = lambda role, gold: gold
    wrongish = lambda role, gold: gold if role == "i" else ("A" if gold == "B" else "B")
    res, prow = score_case(right, right, wrongish)
    assert all(g["passed"] == (g["accuracy"] >= 0.75) for g in res["gate"].values())
    assert res["n_eligible"] == 0 and res["decision"] == "INSTRUMENT FAILURE"
    assert res["subsets"]["all_pairs_before_gate"]["n_pairs"] == 20
    g = A.evidence_gate([dict(model="D", kind="evidence", correct=k < 3, valid=True) for k in range(4)])
    assert g["D"]["accuracy"] == 0.75 and g["D"]["passed"]
    g = A.evidence_gate([dict(model="D", kind="evidence", correct=k < 2, valid=True) for k in range(3)])
    assert not g["D"]["passed"]
    res, _ = score_case(right, right, right, n=15)
    assert res["n_eligible"] == 15 and res["decision"] == "INSTRUMENT FAILURE"
    assert A.boot([])["available"] is False and A.boot([dict(self_score=1, generic_score=0.5)])["above_chance"]["lo"] is None


def test_runner_resume_cap_and_stops():
    jobs = A.screen_jobs(OPEN)[:80]
    quiet = dict(sleep=lambda s: None, log=lambda s: None)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        f1 = Fake("interrupt", n=30, openings=OPEN)
        with pytest.raises(KeyboardInterrupt):
            R.run_stage(tmp, "screen", jobs, workers=8, transport=f1, **quiet)
        n_done = len(R.jl(tmp / "raw" / "screen" / "calls.jsonl"))
        assert 30 <= n_done < 80
        f2 = Fake(openings=OPEN)
        ev, st = R.run_stage(tmp, "screen", jobs, workers=8, transport=f2, gate=(24, gate_fn("screen", jobs, OPEN)), **quiet)
        recs = R.jl(tmp / "raw" / "screen" / "calls.jsonl")
        assert ev["stage"] == "screen:done" and len(recs) == 80 == len({r["call_id"] for r in recs})
        assert f2.calls == 80 - n_done
        assert st.inflight == 0
        ev, _ = R.run_stage(tmp, "screen", jobs, workers=8, transport=Fake(openings=OPEN), **quiet)
        assert ev["stage"] == "screen:done"
        for mode in ("route", "reject"):
            d = tmp / mode
            ev, st = R.run_stage(d, "screen", jobs, workers=8, transport=Fake(mode, n=5, openings=OPEN), **quiet)
            assert ev["stage"] == "screen:stop" and ev["completed"] < 80
        d = tmp / "cap"
        ev, st = R.run_stage(d, "screen", jobs, workers=8, transport=Fake(openings=OPEN), cap="0.002", **quiet)
        assert ev["stage"] == "screen:stop" and "cap" in ev["reason"] and st.committed <= X.dec("0.002")
        bad = tmp / "gate"
        ev, _ = R.run_stage(bad, "screen", jobs, workers=8, transport=Fake(openings=OPEN),
                            gate=(24, lambda done: dict(passed=False, problems=["forced"])), **quiet)
        assert ev["stage"] == "screen:stop" and ev["completed"] == 24

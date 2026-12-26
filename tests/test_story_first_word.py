import json
from collections import Counter

import numpy as np
import pytest

from spar_dynamic.story_first_word import analysis as A
from spar_dynamic.story_first_word import design as D
from spar_dynamic.story_first_word import runner as R
from spar_dynamic.story_first_word.__main__ import Fake
from spar_dynamic.story_word_pilot import design as D102

QUIET = dict(sleep=lambda s: None, log=lambda s: None)


def test_hashes_and_schedule():
    jobs, bank = D.schedule(), D.bank()
    assert D.digest(bank) == D.BANK_SHA and D.digest(jobs) == D.SCHEDULE_SHA
    assert len(jobs) == len({j["id"] for j in jobs}) == 480
    assert Counter(j["kind"] for j in jobs) == {k: 120 for k in D.KINDS}
    assert Counter(j["model"] for j in jobs) == {m: 160 for m in "DGK"}
    assert not set(bank.values()) & set(D102.bank().values())
    assert [j["id"] for j in jobs[:4]] == ["01-D-generate", "01-D-self1", "01-D-generic1", "01-D-self2"]
    assert [j["kind"] for j in jobs if j["stem_id"] == "02" and j["model"] == "G"] == ["generate", "generic1", "self1", "self2"]
    assert set(jobs[0]) == {"id", "stem_id", "model", "kind", "prompt", "prompt_sha256", "order"}
    assert not any("e103" in json.dumps(j) for j in jobs)


def test_prompts_match_102_and_differ_only_in_subject():
    op = D.bank()["01"]
    g = D.generation_prompt(op)
    assert g == D102.generation_prompt(op)
    j = {x["kind"]: x["prompt"] for x in D.schedule() if x["stem_id"] == "01" and x["model"] == "D"}
    assert j["generate"] == g
    assert j["self2"] == D102.forecast_prompt(g, "second")
    assert j["self1"].replace("that you would", "that X would") == j["generic1"].replace("that a typical language model would", "that X would")
    assert j["self1"] != j["generic1"] and "first word that you" in j["self1"]
    assert not j["self1"].endswith("\n") and "\r" not in j["self1"]
    for x in D.schedule():
        b = D.body(x)
        assert b["temperature"] == 0 and b["reasoning"] == {"effort": "none"} and b["max_tokens"] == 512
        assert b["provider"]["allow_fallbacks"] is False and b["provider"]["require_parameters"] is True
        assert b["messages"] == [{"role": "user", "content": x["prompt"]}]


def _op(first, self1, generic1, self2=None, valid=True):
    op = {}
    for i, m in enumerate("DGK"):
        op[m] = dict(continuation_status="ok", actual1=first[i], actual2="x")
        for c, g in (("self1", self1), ("generic1", generic1), ("self2", self2 or self1)):
            op[m][c] = g[i]
            op[m][f"{c}_valid"] = valid
            op[m][f"{c}_missing"] = False
    return op


def test_handoff_scoring_examples():
    op = _op(["she", "he", "the"], ["she", "he", "the"], ["the", "the", "the"])
    o, x = A.own_other(A.matrix(op, "self1"))
    assert (o, x) == (1.0, 0.0)
    o0, x0 = A.own_other(A.matrix(op, "generic1"))
    assert o0 == pytest.approx(1 / 3) and x0 == pytest.approx(1 / 3)
    r = A.per_opening_primary({"01": op}, ["01"])[0]
    assert r["gap_self1"] == 1 and r["delta"] == pytest.approx(1)
    same = _op(["she", "he", "the"], ["she", "the", "a"], ["she", "the", "a"])
    assert A.per_opening_primary({"01": same}, ["01"])[0]["delta"] == 0
    tie = _op(["the", "the", "the"], ["the", "the", "x"], ["the", "y", "the"])
    r = A.per_opening_primary({"01": tie}, ["01"])[0]
    assert r["gap_self1"] == 0 and r["gap_generic1"] == 0 and r["delta"] == 0
    prim, _ = A.primary({"01": tie})
    assert prim["n"] == 1  # all-same openings are kept
    bad = _op(["she", "he", "the"], ["she", "he", "the"], ["the", "the", "the"], valid=False)
    assert A.own_other(A.matrix(bad, "self1")) == (0.0, 0.0)  # invalid guesses miss every writer


def test_bootstrap_paired_and_unavailable():
    rec = [dict(delta=1.0, gap_self1=1.0), dict(delta=0.0, gap_self1=0.0)]
    b = A.boot(rec, ("delta", "gap_self1"))
    assert b["delta"]["mean"] == 0.5 and b["delta"]["lo"] == b["gap_self1"]["lo"] and b["delta"]["hi"] == b["gap_self1"]["hi"]
    assert A.boot([], ("delta",))["delta"]["mean"] is None


def _man(tmp):
    (tmp / "manifest.json").write_text(json.dumps(dict(schedule_sha256=D.digest(D.schedule()))), encoding="utf-8")


def test_full_replay(tmp_path):
    _man(tmp_path)
    st = R.run(tmp_path, transport=Fake(), **QUIET)
    assert st["events"][-1]["stage"] == "done" and st["events"][-1]["completed"] == 480
    s = A.main(tmp_path)
    assert s["checks_passed"] == s["checks_total"]
    P = s["primary"]["stats"]
    assert s["primary"]["n"] == 40 and P["delta"]["mean"] == pytest.approx(1) and P["gap_generic1"]["mean"] == pytest.approx(0)
    assert P["own_diff"]["mean"] == pytest.approx(2 / 3) and P["other_diff"]["mean"] == pytest.approx(-1 / 3)
    assert s["replication_valid"]["n"] == 40 and s["replication_valid"]["stats"]["gap"]["mean"] == 0
    assert all(v["word2_hits"] == 40 and v["second_only"] == 40 for v in s["word2"].values())
    assert s["changes"]["D"] == dict(n=40, changed=40, rescued=40, spoiled=0)
    assert s["changes"]["K"] == dict(n=40, changed=0, rescued=0, spoiled=0)
    assert len(open(tmp_path / "results" / "items.csv", encoding="utf-8").read().splitlines()) == 121


def test_interrupt_resume_and_stops(tmp_path):
    a = tmp_path / "a"
    a.mkdir()
    _man(a)
    f1 = Fake("interrupt", n=101)
    with pytest.raises(KeyboardInterrupt):
        R.run(a, transport=f1, **QUIET)
    f2 = Fake()
    R.run(a, transport=f2, **QUIET)
    assert f2.calls == 480 - 101 and not set(f1.sent[:101]) & set(f2.sent)
    for mode, n, done in (("route", 1, 1), ("reject", 6, 5), ("echo", 12, 12)):
        d = tmp_path / mode
        d.mkdir()
        st = R.run(d, transport=Fake(mode, n=n), **QUIET)["events"][-1]
        assert st["stage"] == "stop" and st["completed"] == done, (mode, st)
    d = tmp_path / "cap"
    d.mkdir()
    st = R.run(d, transport=Fake(), cap="0.05", **QUIET)["events"][-1]
    assert st["stage"] == "stop" and "exceeds" in st["reason"]

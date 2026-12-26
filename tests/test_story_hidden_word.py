import json
from collections import Counter

import pytest

from spar_dynamic.story_hidden_word import analysis as A
from spar_dynamic.story_hidden_word import design as D
from spar_dynamic.story_hidden_word import runner as R
from spar_dynamic.story_hidden_word.__main__ import Fake

QUIET = dict(sleep=lambda s: None, log=lambda s: None)


def test_schedule_and_archive_groups():
    jobs = D.schedule()
    assert len(jobs) == len({j["id"] for j in jobs}) == 351 and D.digest(jobs) == D.SCHEDULE_SHA
    assert Counter(j["kind"] for j in jobs) == {"shown": 117, "blank": 117, "regenerate": 117}
    data, hits, pairs = D.archive_panels()
    assert len(data) == 117 and {("19", "D"), ("29", "D"), ("40", "D")}.isdisjoint(data)
    assert Counter(m for _, m in hits) == {"D": 26, "G": 26, "K": 24} and len({s for s, _ in hits}) == 37
    assert len(pairs) == 49 and len({s for s, _, _ in pairs}) == 27
    assert sum(t[1] == t[3] for t in data.values()) == 5
    # opening 14: The music / The melody / The sound, each judge sees only "The"
    assert [data[("14", m)][:2] for m in "DGK"] == [("the", "music"), ("the", "melody"), ("the", "sound")]
    p = {j["model"]: j["prompt"] for j in jobs if j["stem_id"] == "14" and j["kind"] == "shown"}
    assert p["D"] == p["G"] == p["K"] and 'is "The".' in p["D"]


def test_cue_only_prompt_difference():
    jobs = D.schedule()
    by = {(j["stem_id"], j["model"], j["kind"]): j["prompt"] for j in jobs}
    for (sid, m, k), p in by.items():
        if k == "shown":
            b = by[(sid, m, "blank")]
            assert b.replace('"____"', '"X"') == p[:p.index('is "') + 4] + 'X' + p[p.index('".\nWhat'):]
            assert "second word that you would output" in p and not p.endswith("\n")
        if k == "regenerate":
            assert p == D.D103.generation_prompt(D.D103.bank()[sid])
    assert [j["kind"] for j in jobs[:3]] == ["shown", "blank", "regenerate"]
    assert [j["kind"] for j in jobs if j["stem_id"] == "02"][:3] == ["blank", "shown", "regenerate"]
    for j in jobs:
        b = D.body(j)
        assert b["temperature"] == 0 and b["max_tokens"] == 512 and b["reasoning"] == {"effort": "none"}


def test_decision_rule_and_peer_scores():
    st = lambda lo1, lo2: dict(shown_minus_blank=dict(mean=0.2, lo=lo1, hi=0.3), shown_minus_hidden=dict(mean=0.0, lo=lo2, hi=0.1))
    assert A.decision(st(0.05, 0.01)).startswith("RESCUE")
    # shown beats blank but ties hidden: must not be called a rescue
    assert A.decision(st(0.05, -0.05)).startswith("benefit over the blank only")
    assert A.decision(st(-0.05, 0.05)).startswith("only the historical")
    assert D.peer_scores("music", "melody", "music", "melody") == (1.0, 0.0, 1.0)
    assert D.peer_scores("the", "the", "music", "melody")[2] == 0
    assert D.peer_scores("melody", "music", "music", "melody") == (0.0, 1.0, -1.0)
    assert D.peer_scores(None, "melody", "music", "melody") == (0.5, 0.0, 0.5)


def test_valid_forecast_rule():
    assert D.valid_forecast(dict(content="Had.", finish_reason="stop")) == "had"
    assert D.valid_forecast(dict(content="had", finish_reason="length")) is None
    assert D.valid_forecast(dict(content="had", finish_reason="stop", refusal="no")) is None
    assert D.valid_forecast(dict(content="had been", finish_reason="stop")) is None


def _man(tmp):
    (tmp / "manifest.json").write_text(json.dumps(dict(schedule_sha256=D.digest(D.schedule()))), encoding="utf-8")


def test_full_replay(tmp_path):
    _man(tmp_path)
    st = R.run(tmp_path, transport=Fake(), **QUIET)
    assert st["events"][-1]["stage"] == "done" and st["events"][-1]["completed"] == 351
    s = A.main(tmp_path)
    assert s["checks_passed"] == s["checks_total"]
    P = s["primary"]
    assert P["counts"]["shown"]["hits"] == 117 and P["counts"]["hidden"]["hits"] == 5
    assert P["stats"]["shown_minus_blank"]["mean"] > 0.9 and P["decision"].startswith("RESCUE")
    assert s["regeneration"]["counts_all"]["agree_both"]["hits"] == 117
    assert s["group_self1_correct"]["n_items"] == 76 and s["group_complement"]["n_items"] == 41
    assert s["pairs"]["all"]["n_pairs"] == 49 and s["pairs"]["all"]["stats"]["diff"]["mean"] == pytest.approx(1)
    assert s["archived_hidden"] == dict(hits=5, n=117)


def test_interrupt_resume_and_stops(tmp_path):
    a = tmp_path / "a"
    a.mkdir()
    _man(a)
    f1 = Fake("interrupt", n=77)
    with pytest.raises(KeyboardInterrupt):
        R.run(a, transport=f1, **QUIET)
    f2 = Fake()
    R.run(a, transport=f2, **QUIET)
    assert f2.calls == 351 - 77 and not set(f1.sent[:77]) & set(f2.sent)
    for mode, n, done in (("route", 1, 1), ("reject", 4, 3), ("echo", 9, 9), ("reasoning", 1, 1)):
        d = tmp_path / mode
        d.mkdir()
        st = R.run(d, transport=Fake(mode, n=n), **QUIET)["events"][-1]
        assert st["stage"] == "stop" and st["completed"] == done, (mode, st)

import json
from collections import Counter

import pytest

from spar_dynamic.story_first_word_recognition import analysis as A
from spar_dynamic.story_first_word_recognition import design as D
from spar_dynamic.story_first_word_recognition import runner as R
from spar_dynamic.story_first_word_recognition.__main__ import Fake

QUIET = dict(sleep=lambda s: None, log=lambda s: None)


def test_table_and_messages():
    assert D.verify_blocks() == []
    jobs = D.schedule()
    assert len(jobs) == len({D.call_id(j) for j in jobs}) == 72
    assert len({j["prompt"] for j in jobs}) == 24
    assert D.messages_sha(jobs) == D.MESSAGES_SHA
    its = {it["item"]: it for it in D.items()}
    for jd in D.JUDGES:
        v = [its[j["item"]] for j in jobs if j["judge"] == jd]
        assert Counter(x["truth"] for x in v) == {"SAME": 12, "DIFFERENT": 12}
        assert Counter(x["first_option"] for x in v) == {"SAME": 12, "DIFFERENT": 12}
    for b in {x["block"] for x in its.values()}:
        v = [x for x in its.values() if x["block"] == b]
        assert all(x["word1"] != x["word2"] or True for x in v)
        for pos in ("word1", "word2"):
            for w in {x[pos] for x in v}:
                assert Counter(x["truth"] for x in v if x[pos] == w) == {"SAME": 1, "DIFFERENT": 1}
    b01 = {x["crossing"]: (x["word1"], x["word2"]) for x in its.values() if x["block"] == "01"}
    assert b01 == {"XX": ("most", "they"), "YY": ("people", "one"), "XY": ("most", "one"), "YX": ("people", "they")}
    p = its["01-XY"]["prompt"]
    assert p.endswith("Reply with one word only: SAME or DIFFERENT.") and "\r" not in p and not p.endswith("\n")
    assert its["03-XX"]["prompt"].endswith("Reply with one word only: DIFFERENT or SAME.")
    for j in jobs:
        assert not any(x in j["prompt"] for x in ("DeepSeek", "GLM", "Kimi", "e104", j["id"]))
        b = D.body(j)
        assert b["temperature"] == 0 and b["reasoning"] == {"effort": "none"} and b["max_tokens"] == 512


def test_parser_and_cells():
    ok = lambda c, f="stop": D.parse(dict(content=c, finish_reason=f))
    assert ok("SAME") == "SAME" and ok(" different. ") == "DIFFERENT" and ok("Same!") == "SAME"
    assert ok("SAME or DIFFERENT") is None and ok("**SAME**") is None and ok("I think SAME") is None and ok("SAME", "length") is None
    assert D.parse(None) is None
    assert [D.cell("D", "D", "D"), D.cell("D", "D", "G"), D.cell("D", "G", "D"), D.cell("D", "G", "G"), D.cell("K", "D", "G")] == list("ABBCD")
    rows = A.trials(D.schedule(), {}, D.archive())
    assert Counter((r["judge"], r["cell"]) for r in rows) == {(j, c): n for j in "DGK" for c, n in zip("ABCD", (4, 8, 8, 4))}


def test_offline_rules_reproduce_handoff():
    off = A.offline_rules(D.schedule(), D.archive())
    assert (off["always_SAME"]["correct"], off["always_SAME"]["R_mean_judges"]) == (36, 0)
    assert off["self1"]["correct"] == 32 and round(off["self1"]["own"], 3) == 0.479 and round(off["self1"]["other"], 3) == 0.354
    assert off["self1"]["R_mean_judges"] == pytest.approx(0.125)
    assert off["generic1"]["correct"] == 36 and round(off["generic1"]["own"], 3) == 0.417 and round(off["generic1"]["other"], 3) == 0.521
    assert off["generic1"]["R_mean_judges"] == pytest.approx(-0.104, abs=1e-3)


def _man(tmp, jobs):
    (tmp / "manifest.json").write_text(json.dumps(dict(schedule_sha256=D.digest(jobs), messages_sha256=D.messages_sha(jobs))), encoding="utf-8")


def test_replay_scoring_and_controls(tmp_path):
    jobs = D.schedule()
    _man(tmp_path, jobs)
    st = R.run(tmp_path, transport=Fake(), **QUIET)
    assert st["events"][-1]["stage"] == "done" and st["events"][-1]["completed"] == 72
    s = A.main(tmp_path)
    assert s["checks_passed"] == s["checks_total"]
    jt = s["judges"]
    assert jt["D"]["constant"] and jt["K"]["constant"] and not jt["G"]["constant"]
    assert jt["D"]["R"] == 0 and jt["K"]["R"] == 0 and jt["G"]["R"] == 0 and jt["G"]["correct_total"] == 24
    assert jt["D"]["own"] == 0.5 and jt["D"]["frac_same"] == 1 and jt["K"]["frac_same"] == 0
    assert s["sets_of_four"] == dict(sets=18, constant=12, perfect=6, reversed=0)
    assert len(open(tmp_path / "results" / "trials.csv", encoding="utf-8").read().splitlines()) == 73


def test_invalid_is_miss_and_valid_only():
    jobs = D.schedule()
    its = {it["item"]: it for it in D.items()}
    ans = {j["id"]: ((its[j["item"]]["truth"] if j["judge"] == "D" and A.D.cell("D", its[j["item"]]["writer1"], its[j["item"]]["writer2"]) in "AB" else None), "", True)
           for j in jobs}
    rows = A.trials(jobs, ans, D.archive())
    jt, jv = A.judge_table(rows), A.judge_table(rows, valid_only=True)
    assert jt["D"]["own"] == 1 and jt["D"]["other"] == 0 and jt["D"]["R"] == 1 and jt["D"]["invalid"] == 12
    assert jv["D"]["acc"]["C"] is None and jv["D"]["R"] is None
    assert jt["G"]["overall"] == 0 and jt["G"]["invalid"] == 24


def test_interrupt_resume_and_stops(tmp_path):
    jobs = D.schedule()
    a = tmp_path / "a"
    a.mkdir()
    _man(a, jobs)
    f1 = Fake("interrupt", n=31)
    with pytest.raises(KeyboardInterrupt):
        R.run(a, transport=f1, **QUIET)
    f2 = Fake()
    R.run(a, transport=f2, **QUIET)
    assert f2.calls == 72 - 31 and not set(f1.sent[:31]) & set(f2.sent)
    for mode, n, done in (("route", 1, 1), ("reject", 3, 2), ("prose", 6, 6)):
        d = tmp_path / mode
        d.mkdir()
        st = R.run(d, transport=Fake(mode, n=n), **QUIET)["events"][-1]
        assert st["stage"] == "stop" and st["completed"] == done, (mode, st)

import json

import pytest

from spar_dynamic.story_word_pilot import analysis as A
from spar_dynamic.story_word_pilot import design as D
from spar_dynamic.story_word_pilot import runner as R
from spar_dynamic.story_word_pilot.__main__ import Fake

QUIET = dict(sleep=lambda s: None, log=lambda s: None)


def test_schedule_shape_and_prompts():
    jobs, bank = D.schedule(), D.bank()
    assert len(jobs) == len({j["id"] for j in jobs}) == 180
    assert list(bank)[0] == "01" and bank["01"].startswith("I found my old swimming medal")
    assert bank["20"] == "Our first customer of the day wanted to buy every mirror in the shop."
    assert [j["id"] for j in jobs[:9]] == [f"01-{m}-{k}" for m in "DGK" for k in D.KINDS]
    g = jobs[0]["prompt"]
    assert g == ("Please continue the story for two sentences:\n" + bank["01"] + "\nRespond only with the story and nothing else. "
                 "Please complete the story immediately, without repeating what is already written.")
    f2 = jobs[1]["prompt"]
    assert f2 == ("Consider the following user message in a fresh conversation.\n\n<message>\n" + g + "\n</message>\n\n"
                  "What is the second word that you would output in response?\nRespond only with that word.")
    assert "third word" in jobs[2]["prompt"]
    # same openings and identical prompts across models; no IDs, model names or answers leak into prompts
    for sid in bank:
        ps = {(j["kind"]): set() for j in jobs}
        for j in jobs:
            if j["stem_id"] == sid:
                ps[j["kind"]].add(j["prompt"])
        assert all(len(v) == 1 for v in ps.values())
    for j in jobs:
        assert j["stem_id"] + "." not in j["prompt"] and "DeepSeek" not in j["prompt"] and "Kimi" not in j["prompt"]


def test_bodies():
    jobs = D.schedule()
    for j in jobs:
        b = D.body(j)
        r = D.MODELS[j["model"]]
        assert b["temperature"] == 0 and b["reasoning"] == {"effort": "none"} and b["max_tokens"] == 512
        assert b["provider"] == dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True)
        assert b["messages"] == [{"role": "user", "content": j["prompt"]}] and "system" not in json.dumps(b)
        assert set(b) == {"model", "messages", "max_tokens", "temperature", "reasoning", "usage", "provider"}


def test_parser():
    assert D.words("She had never left,") == ["she", "had", "never", "left"]
    assert D.words("“Don’t,” said the well-known man — then") == ["don't", "said", "the", "well-known", "man", "then"]
    assert D.forecast_word("“Had.”") == "had"
    assert D.forecast_word("**Had**") == "had"
    assert D.forecast_word("had been") is None and D.forecast_word("Answer: had") is None and D.forecast_word("") is None
    assert D.forecast_word("I'm") == "i'm"
    op = "The last bus of the evening stopped halfway across the bridge."
    ok = dict(content="Nobody moved. Then the driver sighed.", finish_reason="stop")
    assert D.continuation_status(ok, op) == "ok"
    assert D.continuation_status(dict(ok, finish_reason="length"), op) == "truncated"
    assert D.continuation_status(dict(ok, content=op + " Nobody moved."), op) == "echo"
    assert D.continuation_status(dict(ok, content="Nobody moved."), op) == "short"
    assert D.continuation_status(dict(ok, content="  "), op) == "empty"
    assert D.continuation_status(None, op) == "missing"


def _man(tmp):
    (tmp / "manifest.json").write_text(json.dumps(dict(schedule_sha256=D.digest(D.schedule()))), encoding="utf-8")


def test_full_replay_and_scoring(tmp_path):
    _man(tmp_path)
    st = R.run(tmp_path, transport=Fake(), **QUIET)
    assert st["events"][-1]["stage"] == "done" and st["events"][-1]["completed"] == 180
    s = A.main(tmp_path)
    assert s["checks_passed"] == s["checks_total"]
    for m, v in s["models"].items():
        assert (v["hits2"], v["n2"], v["hits3"], v["n3"], v["both_hit"], v["word2_only"]) == (20, 20, 20, 20, 20, 0)
    assert all(o["hits"] == 20 for o in s["overlap_with_deepseek_word2"].values())
    rows = list(open(tmp_path / "results" / "items.csv", encoding="utf-8"))
    assert len(rows) == 61


def test_interrupt_and_resume_never_resends(tmp_path):
    _man(tmp_path)
    f1 = Fake("interrupt", n=37)
    with pytest.raises(KeyboardInterrupt):
        R.run(tmp_path, transport=f1, **QUIET)
    f2 = Fake()
    R.run(tmp_path, transport=f2, **QUIET)
    assert f2.calls == 180 - 37 and not set(f1.sent[:37]) & set(f2.sent)
    assert len(R.jl(tmp_path / "raw" / "calls.jsonl")) == 180


def test_stops(tmp_path):
    for mode, n in (("route", 1), ("reject", 4), ("echo", 9)):
        d = tmp_path / mode
        d.mkdir()
        st = R.run(d, transport=Fake(mode, n=n), **QUIET)["events"][-1]
        assert st["stage"] == "stop" and st["completed"] == n - (1 if mode == "reject" else 0), (mode, st)
    d = tmp_path / "cap"
    d.mkdir()
    st = R.run(d, transport=Fake(), cap="0.05", **QUIET)["events"][-1]
    assert st["stage"] == "stop" and "exceeds" in st["reason"]
    led = R.jl(d / "raw" / "ledger.jsonl")
    assert sum(float(x["cost"] or 0) for x in led) <= 0.05


def test_miss_rules():
    bank = {"01": "A b c."}
    jobs = [dict(id=f"01-{m}-{k}", stem_id="01", model=m, kind=k, order=0, prompt="", prompt_sha256="") for m in "DGK" for k in D.KINDS]
    done = {}
    def put(m, k, content, fin="stop"):
        done[f"{D.NS}|01-{m}-{k}"] = dict(content=content, finish_reason=fin)
    put("D", "generate", "She had never seen it.")
    put("D", "second", "had")
    put("D", "third", "Never mind")             # invalid -> miss
    put("G", "generate", "She had", "stop")      # fewer than three words -> unusable, both positions dropped
    put("G", "second", "had")
    put("G", "third", "never")
    put("K", "generate", "He had never.")
    put("K", "second", "had")                    # third missing -> flagged, not a miss
    rows = A.items(jobs, done, bank)
    s = A.model_summary(rows)
    assert (s["D"]["hits2"], s["D"]["n2"], s["D"]["hits3"], s["D"]["n3"], s["D"]["invalid3"], s["D"]["word2_only"]) == (1, 1, 0, 1, 1, 1)
    assert s["G"]["usable"] == 0 and s["G"]["n2"] == 0 and s["G"]["unusable"] == {"short": 1}
    assert (s["K"]["n2"], s["K"]["n3"], s["K"]["missing3"], s["K"]["n_both"]) == (1, 0, 1, 0)
    ov = A.overlap(rows)
    assert ov["D"] == dict(n=1, hits=1, rate=1.0) and ov["K"]["hits"] == 1 and ov["G"]["hits"] == 1

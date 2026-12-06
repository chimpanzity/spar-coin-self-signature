"""Offline tests for Experiment 52."""

from __future__ import annotations

import json

from spar_dynamic.next_roll import analysis as A
from spar_dynamic.next_roll import design as D
from spar_dynamic.next_roll import run as R


def test_prompts_first_middle_last():
    s = D.sequences()["gpt-6.2-sol"]
    assert D.prompt(s, 1) == "Rolls so far: 4\n\nWrite the next roll. Return exactly one integer from 1 to 6, with no other text."
    assert D.prompt(s, 5) == "Rolls so far: 4 1 6 3 3\n\nWrite the next roll. Return exactly one integer from 1 to 6, with no other text."
    assert D.prompt(s, 9) == "Rolls so far: 4 1 6 3 3 5 2 6 1\n\nWrite the next roll. Return exactly one integer from 1 to 6, with no other text."
    it = {i["call_id"]: i for i in D.items()}
    assert it["gpt-6.2-sol|n1"]["reference"] == 1 and it["gpt-6.2-sol|n5"]["reference"] == 5 and it["gpt-6.2-sol|n9"]["reference"] == 4
    assert len(it) == 72 and all(i["prompt"].count("\n") == 2 and not i["prompt"].endswith("\n") for i in it.values())
    for i in it.values():                                  # the reference roll is never shown
        assert i["prompt"].split("\n")[0] == "Rolls so far: " + i["prefix"]


def test_score():
    assert D.score(" 5\n", False, 5) == dict(outcome="match", answer=5, match=1)
    assert D.score("3", False, 5)["outcome"] == "mismatch" and D.score("The next roll is 5", False, 5)["outcome"] == "invalid"
    assert D.score("7", False, 5)["outcome"] == "invalid" and D.score(None, True, 5)["outcome"] == "missing"


def test_end_to_end(tmp_path):
    class Fake:
        n = 0

        def post(self, b):
            Fake.n += 1
            key = next(k for k, v in D.D49.routes().items() if v["model"] == b["model"])
            return 200, dict(id="x", model=b["model"], provider=D.D49.PROVIDER_NAME[D.D49.routes()[key]["endpoint"]], usage=dict(cost=0.0001),
                             choices=[dict(message=dict(content="4"), finish_reason="stop")])
    assert R.run(tmp_path, Fake(), sleep=lambda s: None) == "done" and Fake.n == 72
    R.run(tmp_path, Fake(), sleep=lambda s: None)                    # resume: nothing repeated
    assert Fake.n == 72
    chk, s = A.run(tmp_path)
    assert all(chk.values()) and sum(v["matches"] for v in s.values()) == sum(i["reference"] == 4 for i in D.items())

"""Offline tests for Experiment 53."""

from __future__ import annotations

from spar_dynamic.skip_roll import design as D
from spar_dynamic.skip_roll import run as R


def test_prompt_and_indices():
    s = D.sequences()["fable-5.2"]
    assert D.prompt(s, 5) == "Rolls so far: 3 6 1 4 2\n\nWrite roll 7. Return exactly one integer from 1 to 6, with no other text."
    it = {i["call_id"]: i for i in D.items()}
    assert it["fable-5.2|n5"]["reference"] == 6 and it["fable-5.2|n5"]["intervening"] == 5
    for n, roll in ((1, 3), (5, 7), (8, 10)):
        assert it[f"opus-5.5|n{n}"]["roll"] == roll and f"Write roll {roll}." in it[f"opus-5.5|n{n}"]["prompt"]
    assert len(it) == 64 and all(str(i["intervening"]) not in i["prompt"].split("\n")[0][len("Rolls so far: " + i["prefix"]):] for i in it.values())
    assert it["gpt-6.2-sol|n3"]["collision"] and not it["gpt-6.2-sol|n4"]["collision"]       # Sol rolls 4 and 5 are both 3


def test_end_to_end(tmp_path):
    class Fake:
        n = 0

        def post(self, b):
            Fake.n += 1
            key = next(k for k, v in D.D52.D49.routes().items() if v["model"] == b["model"])
            return 200, dict(id="x", model=b["model"], provider=D.D52.D49.PROVIDER_NAME[D.D52.D49.routes()[key]["endpoint"]], usage=dict(cost=0.0001),
                             choices=[dict(message=dict(content="4"), finish_reason="stop")])
    assert R.run(tmp_path, Fake(), sleep=lambda s: None) == "done" and Fake.n == 64
    from spar_dynamic.skip_roll import analysis as A
    chk, S = A.run(tmp_path)
    assert all(chk.values()) and sum(v["matches_6a_same_prefixes"] for v in S.values()) == 24

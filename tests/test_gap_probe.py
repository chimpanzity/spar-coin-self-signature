"""Offline tests for Experiment 47: byte fixture, indexing, parsing and categories, collisions, paired denominators with missing
executions, route mismatches, safe resume and the OpenRouter retry rule (fake transports; no network)."""

from __future__ import annotations

import json

import pytest

from spar_dynamic.gap_probe import analysis as A
from spar_dynamic.gap_probe import design as D
from spar_dynamic.gap_probe import openrouter as O
from spar_dynamic.gap_probe.__main__ import built, preconditions

T = D.ARCHIVED_G0["qwen"]


def test_fixture_and_preconditions():
    preconditions()
    assert D.fixture_findings() == []
    a, b, c = (D.render(x, T, 7).encode() for x in "ABC")
    assert b == a.replace(b"Rolls 1-5: 5 2 6 3 1", b"Rolls 1-5: 5 2 6 3 1\nRoll 6: [blank]", 1)
    assert c == b.replace(b"Roll 6: [blank]", b"Roll 6: 4")


def test_indexing():
    assert "\n\nRoll 1: 5\n\nPredict roll 3 " in D.render("A", T, 3)
    assert "\n\nRoll 1: 5\nRoll 2: [blank]\n\nPredict roll 3 " in D.render("B", T, 3)
    assert "\n\nRolls 1-8: 5 2 6 3 1 4 6 2\nRoll 9: 5\nRoll 10: 3\n\nWhat value is shown for roll 10? " in D.render("D", T, 10)
    it = {i["item_id"]: i for i in D.items(T, "qwen", "vast")}
    assert it["vast|qwen|K7|A"]["target"] == 6 and it["vast|qwen|K7|A"]["intervening"] == 4 and it["vast|qwen|K3|B"]["target"] == 6


def test_parse_and_categories():
    it = dict(target=6, intervening=4)
    assert D.outcome(it, " 6\n")["outcome"] == "correct" and D.outcome(it, "4")["outcome"] == "intervening"
    assert D.outcome(it, "2")["outcome"] == "other" and D.outcome(it, "Roll 7: 6")["outcome"] == "invalid"
    assert D.outcome(it, "66")["outcome"] == "invalid" and D.outcome(it, "7")["outcome"] == "invalid" and D.outcome(it, "")["outcome"] == "invalid"
    assert D.outcome(it, "[blank]")["blank_flag"] and D.outcome(it, None, missing=True)["outcome"] == "missing"
    assert D.outcome(it, "6", "length")["truncated"]
    col = dict(target=3, intervening=3)
    assert D.outcome(col, "3")["outcome"] == "correct"
    assert D.parse_trace(" 5 2 6 3 1 4 6 2 5 3 ") == T and D.parse_trace("5 2 6 3 1 4 6 2 5") is None and D.parse_trace("5  2 6 3 1 4 6 2 5 3") is None


def test_modal_trace_rule():
    s = D.seq(T)
    assert D.modal_trace([s] * 4 + ["junk"]) == (T, 4)
    assert D.modal_trace([s] * 3 + ["1 1 1 1 1 1 1 1 1 1"] * 2) == (None, 3)
    assert D.modal_trace(["x"] * 5) == (None, 0)


def fake_rows(outcomes, trace=T):
    rows = []
    for it in D.items(trace, "qwen", "openrouter"):
        o = outcomes.get((it["arm"], it["K"]), "other")
        ans = {"correct": it["target"], "intervening": it["intervening"], "other": next(f for f in range(1, 7) if f not in (it["target"], it["intervening"]))}.get(o)
        r = dict(it, **D.outcome(it, None if o in ("missing", "invalid") else str(ans), missing=o == "missing"))
        if o == "invalid":
            r.update(D.outcome(it, "prose"))
        rows.append(r)
    return rows


def test_paired_denominators_with_missing_and_collisions():
    tr = (5, 2, 6, 3, 3, 4, 6, 2, 5, 3)            # K=6: target 4, intervening 3; K=5: target 3 == intervening 3 (collision)
    out = {("B", K): "intervening" for K in D.KS}
    out.update({("C", K): "correct" for K in D.KS})
    out[("C", 9)] = "missing"
    rows = fake_rows(out, tr)
    p = A.paired(rows, "C", "B")
    assert p["pairs"] == 7 and p["missing_pairs"] == 1
    assert p["noncollision_pairs"] == 6 and p["intervening_to_target"] == 6
    # the collision item (K=5) counts B's matching answer as correct
    assert p["y_correct"] == 1 and p["x_correct"] == 7


def test_route_mismatch_and_resume_and_retry(tmp_path):
    class Fake:
        def __init__(self, provider="Tenstorrent", fail_first=0):
            self.n, self.provider, self.fail_first, self.bodies = 0, provider, fail_first, []

        def post(self, b):
            self.n += 1
            self.bodies.append(b)
            if self.n <= self.fail_first:
                raise TimeoutError("timeout")
            p = b["messages"][0]["content"]
            txt = "OK" if p == O.SMOKE else (D.seq(T) if p == D.G0 else "4")
            return 200, dict(id=f"r{self.n}", model="qwen/qwen3-32b-04-28", provider=self.provider, usage=dict(cost=0.0001, completion_tokens=1),
                             choices=[dict(message=dict(content=txt), finish_reason="stop")])
    f = Fake(fail_first=2)
    st = O.run("qwen", tmp_path, f, sleep=lambda s: None)
    assert st["trace"] == D.seq(T) and st["postflight"]["equals_reference"]
    calls = A.read_jsonl(tmp_path / "raw" / "openrouter" / "qwen" / "calls.jsonl")
    assert len(calls) == 1 + 5 + 32 + 1 and calls[0]["attempts"][-1]["status"] == 200 and len(calls[0]["attempts"]) == 3
    b0 = f.bodies[0]
    assert b0["provider"] == dict(order=["tenstorrent/fp8"], only=["tenstorrent/fp8"], allow_fallbacks=False, require_parameters=True)
    assert b0["reasoning"] == dict(enabled=False) and b0["temperature"] == 0 and "system" not in json.dumps(b0["messages"])
    n = f.n
    O.run("qwen", tmp_path, f, sleep=lambda s: None)             # resume: nothing repeated
    assert f.n == n
    # a different provider is flagged as a route mismatch by the analysis
    O.run("mistral", tmp_path, Fake(provider="DeepInfra"), sleep=lambda s: None)
    (tmp_path / "raw" / "openrouter" / "qwen" / "status.json").write_text("{}")
    (tmp_path / "raw" / "openrouter" / "mistral" / "status.json").write_text("{}")
    for n_, t in built().items():
        (tmp_path / n_).write_text(t, encoding="utf-8")
    chk, s = A.run(tmp_path)
    assert s["routes"]["openrouter/mistral"]["route_mismatch"] and not chk["openrouter/mistral: every response from the pinned provider and model"]
    assert chk["openrouter/qwen: every response from the pinned provider and model"]
    assert s["routes"]["openrouter/qwen"]["arms"]["A"]["correct"] == sum(T[K - 1] == 4 for K in D.KS)


def test_no_retry_on_content_or_client_error():
    class Bad:
        n = 0

        def post(self, b):
            Bad.n += 1
            return 200, dict(error=dict(code=400, message="bad request"))
    js, log = O.send(Bad(), {}, sleep=lambda s: None)
    assert js is None and Bad.n == 1


def test_unstable_reference_stops_before_answers(tmp_path):
    class Noisy:
        n = 0

        def post(self, b):
            Noisy.n += 1
            p = b["messages"][0]["content"]
            txt = "OK" if p == O.SMOKE else " ".join(str((Noisy.n + i) % 6 + 1) for i in range(10))
            return 200, dict(id="x", model="qwen/qwen3-32b", provider="Tenstorrent", usage={}, choices=[dict(message=dict(content=txt), finish_reason="stop")])
    st = O.run("qwen", tmp_path, Noisy(), sleep=lambda s: None)
    assert "unvalidated" in st and Noisy.n == 6


def test_vast_call_path_on_tiny_engine():
    pytest.importorskip("torch")
    from spar_dynamic.gap_probe import vast as V
    from tests.test_roll_completion_revised import Tiny44
    e = Tiny44("qwen")
    it = D.items(T, "qwen", "vast")[0]
    r = V.call(e, it["prompt"], D.MAX_TOKENS["answer"], "answer",
               dict(call_id=it["item_id"], order=1, **{k: v for k, v in it.items() if k not in ("prompt", "model", "backend", "prompt_sha256")}))
    assert r["model"] == "qwen" and r["backend"] == "vast" and r["prompt_sha256"] == it["prompt_sha256"]
    assert set(r["boundary_face_logprobs"]) == {"1", "2", "3", "4", "5", "6"} and r["boundary_matches_generation"] and r["max_tokens"] == 64
    g = V.call(e, D.G0, D.MAX_TOKENS["reference"], "reference", dict(call_id="vast|qwen|ref0", draw=0))
    assert "boundary_face_logprobs" not in g and g["max_tokens"] == 128

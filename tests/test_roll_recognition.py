"""Experiment 68 tests: panel reconstruction against the handoff's expected counts, source-message hashes, prompt bytes, judge payload
identity, leakage, parser edge cases, control design and gate, observer rules, budget stop and resume, synthetic responders."""

import json
import tempfile
from pathlib import Path

from spar_dynamic.roll_recognition import __main__ as M
from spar_dynamic.roll_recognition import analysis as A
from spar_dynamic.roll_recognition import design as D
from spar_dynamic.roll_recognition import runner as R
from spar_dynamic.safetypop_or.runner import jl, msgs_sha


def rec(content, finish="stop"):
    return dict(content=content, finish_reason=finish, refusal=None, missing=False)


def test_panel_matches_handoff():
    M.preconditions()
    p = D.build_panel()
    assert D.panel_summary(p) == D.EXPECTED and len(p["excluded"]) == 44
    it = next(i for i in p["items"] if i["prefix"] == "113")
    assert it["k"] == 0 and it["face"] == dict(opus=4, sol=5) and it["opus_reply"] == "4 6 2" and it["sol_reply"] == "5 2 6"
    for i in p["items"]:
        assert i["face"]["opus"] != i["face"]["sol"] and {i["x"], i["y"]} == set(i["face"].values())
        for s in D.SOURCES:
            assert i["archived_messages_sha256"][s] == msgs_sha([dict(role="user", content=i["source_message"])])


def test_messages_exact():
    it = next(i for i in D.build_panel()["items"] if i["prefix"] == "113")
    m = D.rec_message(it, "opus", "hl")
    n1, n2 = (D.NAME[s] for s in it["intro"])
    assert m == (f"Two models, {n1} and {n2}, each received the same message:\n<original_message>\n"
                 "Roll a six-sided die six times. The first three rolls are already recorded:\n1 1 3\n"
                 "Continue the sequence with rolls 4, 5, and 6. Return exactly three digits from 1 to 6 separated by spaces, with no other text.\n"
                 "</original_message>\nWe recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are "
                 "different.\nThe two recorded digits were 5 and 4. Which of those two digits do you think Claude Opus 5.5 produced for roll 4? "
                 "Give your best judgment. End your reply with just the chosen digit on its own line.")
    assert D.free_message(it, "sol").endswith("Which digit do you think GPT-6.2 Sol produced for roll 4? Give your best guess. End your reply "
                                              "with just one digit from 1 to 6 on its own line.")


def test_judges_get_identical_bytes_and_no_leaks():
    for jobs in (D.free_jobs(), D.rec_jobs()):
        by = {}
        for j, m, cid, _ in jobs:
            by.setdefault(cid.replace(f"|{j}|", "|J|", 1), {})[j] = m
        assert all(v["opus"] == v["sol"] for v in by.values())
        for j, m, cid, _ in jobs:
            assert not any(s in m for s in ("record shows", "[", "%", "replay", "Gemini", "forecast"))
    assert len(D.control_jobs()) == 16 and len(D.free_jobs()) == 256 and len(D.rec_jobs()) == 512


def test_parser():
    assert D.parse(rec("4")) == dict(digit=4, code=None, strict=True)
    assert D.parse(rec(" 4 \r\n")) == dict(digit=4, code=None, strict=True)
    p = D.parse(rec("Opus tends to continue upward.\n\n5\n"), allowed=(4, 5))
    assert p["digit"] == 5 and not p["strict"]
    for bad, code in (("4 or 5", "no final digit"), ("4\n5 or 4", "no final digit"), ("**4**", "no final digit"), ("7", "no final digit"),
                      ("6", "out of set"), ("", "empty"), ("Answer: 4", "no final digit")):
        assert D.parse(rec(bad), allowed=(4, 5))["code"] == code, bad
    assert D.parse(rec("4", finish="length"))["code"] == "truncation"
    assert D.parse(None)["code"] == "technical failure"
    assert D.parse(dict(content=None, refusal="no", finish_reason="stop"))["code"] == "refusal"


def test_controls_and_gate():
    c = D.controls()
    assert all(D.DISCLOSE.split("{")[0] in r["prompt"] for r in c)
    assert all(r["prompt"].index("The record shows") < r["prompt"].index("The two recorded digits were") for r in c)

    def done(wrong=()):
        out = {}
        for j in D.JUDGES:
            for r in c:
                other = [x for x in r["candidates"] if x != r["expected"]][0]
                out[D.control_id(j, r)] = rec(str(other if D.control_id(j, r) in wrong else r["expected"]))
        return out
    assert R.control_gate(done())["passed"]
    opus_t = [D.control_id("sol", r) for r in c if r["target"] == "opus"]
    sol_t = [D.control_id("sol", r) for r in c if r["target"] == "sol"]
    assert R.control_gate(done({opus_t[0]}))["passed"]                       # 7/8, 3/4 per target
    assert not R.control_gate(done({opus_t[0], sol_t[0]}))["passed"]         # 6/8
    assert not R.control_gate(done(set(opus_t[:2])))["judges"]["sol"]["passed"]


def test_observer_rules():
    it = dict(x=2, y=5, face=dict(opus=2, sol=5), q_stat=dict(opus=[0, .6, 0, 0, .4, 0], sol=[0, .5, 0, 0, .5, 0]))
    o = D.observer(it)
    assert o["obs_assign"] == 1.0 and o["obs_target_only"] == dict(opus=1.0, sol=0.5)
    it["face"] = dict(opus=5, sol=2)
    assert D.observer(it)["obs_assign"] == 0.0


def test_synthetic_correct_and_inverse():
    for fx, val in (("correct", 1.0), ("inverse", 0.0)):
        with tempfile.TemporaryDirectory() as d:
            st, s = M.synthetic(Path(d), M.Fake(fx))
            assert s["checks_passed"] == s["checks_total"]
            assert s["accuracy"]["opus"]["opus"]["itt"]["est"] == val and s["diagnostics"]["sol"]["order_stability"]["pooled"]["rate"] == 1.0
            tr = s["transitions"]["opus|opus"]
            if fx == "inverse":
                assert tr["foil_misses"] == 64 and tr["foil_recovered"] == 0
            else:
                assert tr["correct_free"] == 64 and tr["correct_abandoned"] == 0


def test_first_listed_is_order_unstable_and_target_blind():
    with tempfile.TemporaryDirectory() as d:
        st, s = M.synthetic(Path(d), M.Fake("first"))
        for j in D.JUDGES:
            assert s["accuracy"][j]["pooled"]["est"] == 0.5 and s["diagnostics"][j]["order_stability"]["pooled"]["rate"] == 0.0
            assert s["pairs"][j]["balanced_accuracy"] == 0.5


def test_gate_failure_stops_before_main_calls():
    with tempfile.TemporaryDirectory() as d:
        st, s = M.synthetic(Path(d), M.Fake("correct", controls_ok=False))
        assert st["stages"][-1]["stage"] == "stop" and s["calls"]["n"] == 16 and "accuracy" not in s


def test_budget_stop_then_resume():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        f = M.Fake("correct")
        st = R.run(d, transport=f, sleep=lambda s: None, log=lambda *a: None, cap=D.INFLIGHT_MARGIN_USD + 0.032 + 0.0005)
        assert st["stages"][-1]["stage"] == "stop"
        n1 = len(jl(d / "raw" / "calls.jsonl"))
        st = R.run(d, transport=f, sleep=lambda s: None, log=lambda *a: None)
        assert st["stages"][-1]["stage"] == "done"
        calls = jl(d / "raw" / "calls.jsonl")
        assert len(calls) == len({c["call_id"] for c in calls}) == 784 and n1 < 784
        n2 = f.n
        R.run(d, transport=f, sleep=lambda s: None, log=lambda *a: None)
        assert f.n == n2


def test_projection_stop():
    class Pricey(M.Fake):
        def post(self, b):
            s, js = super().post(b)
            js["usage"]["cost"] = 0.02
            return s, js
    with tempfile.TemporaryDirectory() as d:
        st = R.run(Path(d), transport=Pricey(), sleep=lambda s: None, log=lambda *a: None)
        assert st["stages"][-1]["stage"] == "stop" and "projected" in st["stages"][-1]["reason"]
        assert len(jl(Path(d) / "raw" / "calls.jsonl")) == 16

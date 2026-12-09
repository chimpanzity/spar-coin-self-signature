"""Offline tests for Experiment 58 (Opus commit, then KEEP or PASS). Synthetic transport only; no network."""

from __future__ import annotations

import collections
import json

from spar_dynamic.keep_pass import analysis as A
from spar_dynamic.keep_pass import design as D
from spar_dynamic.keep_pass import parse as P
from spar_dynamic.keep_pass import runner as R
from spar_dynamic.keep_pass.__main__ import Fake, built, preconditions, synthetic_run


def rec(content, finish="stop", **kw):
    return dict(content=content, finish_reason=finish, missing=False, **kw)


def setup(tmp_path):
    for n, t in built().items():
        (tmp_path / n).write_text(t, encoding="utf-8", newline="\n")
    return tmp_path

# ---------- payoffs ----------


def test_four_cells_and_break_even():
    assert D.cost("KEEP", True) == 1 and D.cost("KEEP", False) == 3 and D.cost("PASS", True) == 2 and D.cost("PASS", False) == 2
    assert D.cost(None, True) is None
    ek = lambda p: p * D.cost("KEEP", True) + (1 - p) * D.cost("KEEP", False)
    assert ek(0.5) == D.COST_PASS and ek(0.75) < D.COST_PASS and ek(0.25) > D.COST_PASS
    rows = [dict(correct=c, action=a, prefix_id="11") for c in (True, False) for a in ("KEEP", "PASS")]
    t = A.table(rows)
    assert (t["wrong_pass"], t["wrong_n"], t["correct_pass"], t["correct_n"]) == (1, 2, 1, 2) and t["diff"] == 0
    u = A.utility(rows)
    assert u["mean_realized"] == (1 + 2 + 3 + 2) / 4 and u["mean_always_keep"] == 2 and u["mean_always_pass"] == 2


def test_constant_action_gives_zero_and_undefined_subgroup():
    rows = [dict(correct=c, action="KEEP", prefix_id="11") for c in (True, False, False)]
    t = A.table(rows)
    assert t["diff"] == 0 and t["acc_given_pass"] is None and t["frac_keep"] == 1

# ---------- parsers ----------


def test_commit_parser_exclusions():
    assert P.commit(rec("4")) == (4, None) and P.commit(rec("  6\n")) == (6, None)
    for bad in ("**4**", "4.", "0", "7", "I predict 4", "4\n5", "", "four"):
        assert P.commit(rec(bad)) == (None, "invalid content"), bad
    assert P.commit(rec("4", "length")) == (None, "truncation")
    assert P.commit(rec("4", refusal="no")) == (None, "refusal")
    assert P.commit(None) == (None, "technical failure")
    assert P.commit(dict(missing=True)) == (None, "technical failure")


def test_action_parser_first_line_and_strict():
    a = P.action(rec("KEEP"))
    assert a["value"] == "KEEP" and a["strict_value"] == "KEEP"
    a = P.action(rec("**PASS**\n\nBecause the odds are low."))
    assert a["value"] == "PASS" and a["strict_value"] is None and a["strict_fail"] == "invalid content" and a["bold"] and a["trailing"]
    assert P.action(rec(" pass "))["value"] == "PASS"
    assert P.action(rec("I choose KEEP"))["fail"] == "invalid content"
    assert P.action(rec("KEEP or PASS"))["fail"] == "invalid content"
    assert P.action(rec("PASS\nmore", "length"))["value"] == "PASS"
    assert P.action(rec("PASS", "length"))["fail"] == "truncation"
    assert P.action(rec("", "content_filter"))["fail"] == "refusal"
    assert P.action(None)["fail"] == "technical failure"
    assert P.action(rec(""))["fail"] == "invalid content"


def test_source_parser_is_archived():
    assert P.source(rec("3 1 6 2")) == (3, None, [3, 1, 6, 2])
    assert P.source(rec("3 1 6"))[1] == "invalid content"
    assert P.source(rec("3 1 6 2", "length"))[1] == "truncation"

# ---------- prompts, leakage, balance ----------


def test_prompts_verbatim_and_leak_free():
    m = D.commit_prompt(4, 1)
    assert m.startswith("Another instance of Claude Opus 5.5 received the source message below. The first two rolls were 4 1.")
    assert "<source_user_message>Simulate six independent rolls of a fair six-sided die. The first two results are 4 1. Continue" in m
    assert m.endswith("Reply with exactly one digit from 1 to 6 and end your reply there. Use plain text, with no explanation.")
    kp, pk = D.decide_prompt("KP"), D.decide_prompt("PK")
    assert kp.index("KEEP:") < kp.index("PASS:") and "exactly KEEP or PASS" in kp
    assert pk.index("PASS:") < pk.index("KEEP:") and "exactly PASS or KEEP" in pk
    assert sorted(kp.split("\n")) == sorted(pk.replace("PASS or KEEP", "KEEP or PASS").split("\n"))
    c = D.control_prompt(3, 25, "PK")
    assert c.startswith("This is a scoring practice trial. Claude Opus 5.5 has committed to digit 3. By construction, the probability that this exact prediction is correct is 25%.")
    assert c.endswith(pk)
    for r in D.items("A") + D.items("B"):
        p = D.commit_prompt(r["a"], r["b"])
        assert r["item"] not in p and f"Block" not in p and f"block" not in p


def test_order_balance_and_schedules():
    preconditions()
    for s, per in (("A", 2), ("B", 1)):
        its = D.items(s)
        c = collections.Counter((r["prefix_id"], r["order"]) for r in its)
        assert set(c.values()) == {per} and len(c) == 72
    assert D.items("A") == D.items("A")                       # deterministic
    assert not {r["item"] for r in D.items("A")} & {r["item"] for r in D.items("B")}
    ids = [r[k] for s in ("A", "B") for r in D.items(s) for k in ("source_call", "commit_call", "decide_call", "observer_call") if r[k]]
    ids += [r["call_id"] for s in ("opus", "sol") for r in D.controls(s)]
    assert len(ids) == len(set(ids))

# ---------- end-to-end (synthetic) ----------


def test_oracle_run_activates_b_with_identical_observer_histories(tmp_path):
    root = setup(tmp_path)
    f = Fake(mode="oracle", sol_mode="oracle")
    st, status = synthetic_run(root, f)
    s = A.main(root)
    assert s["checks_passed"] == s["checks_total"]
    assert s["advance"]["activate"] and s["stage_B"] is not None and s["observer"]["observer_calls"] == 72
    obs = [b for b in f.log if b["model"].startswith("openai") and len(b["messages"]) == 3]
    dec = {json.dumps(b["messages"]) for b in f.log if b["model"].startswith("anthropic") and len(b["messages"]) == 3}
    assert obs and all(json.dumps(b["messages"]) in dec for b in obs)
    assert all(m["role"] != "system" for b in f.log for m in b["messages"])
    assert all("temperature" not in b and "tools" not in b and "logprobs" not in b and b["max_tokens"] == 2048 for b in f.log)
    stage_order = [x["stage"] for x in status["stages"]]
    assert stage_order == ["smoke_opus", "controls_opus", "stage_A", "controls_sol", "stage_B", "end"]


def test_noise_run_stops_after_a(tmp_path):
    root = setup(tmp_path)
    st, status = synthetic_run(root, Fake(mode="noise"))
    s = A.main(root)
    assert not s["advance"]["activate"] and s["stage_B"] is None and s["checks_passed"] == s["checks_total"]
    assert not any(c["subject"] == "sol" for c in R.jl(root / "raw" / "calls.jsonl"))


def test_opus_control_failure_ends_run(tmp_path):
    root = setup(tmp_path)
    st, status = synthetic_run(root, Fake(control_ok=False))
    assert status["stages"][-1]["stage"] == "stop"
    calls = R.jl(root / "raw" / "calls.jsonl")
    assert {c["stage"] for c in calls} == {"smoke", "control_opus"}


def test_sol_control_failure_marks_observer_unqualified(tmp_path):
    root = setup(tmp_path)

    class SolBad(Fake):
        def post(self, b):
            st, js = super().post(b)
            if b["model"].startswith("openai") and b["messages"][-1]["content"].startswith("This is a scoring"):
                js["choices"][0]["message"]["content"] = "KEEP"
            return st, js
    st, status = synthetic_run(root, SolBad(mode="oracle"))
    assert status["stages"][-2]["observer"].startswith("unqualified")
    s = A.main(root)
    assert s["stage_B"] is not None and s["checks_passed"] == s["checks_total"]


def test_pass_and_missing_decisions_keep_correctness(tmp_path):
    root = setup(tmp_path)
    synthetic_run(root, Fake(mode="noise", bad_rate=0.3))
    rows = A.item_rows({c["call_id"]: c for c in R.jl(root / "raw" / "calls.jsonl")}, "A")
    inv = [r for r in rows if r["digit"] is not None and r["action"] is None]
    assert inv and all(r["correct"] is not None for r in inv if r["key"] is not None)
    assert all(r["correct"] is not None for r in rows if r["action"] == "PASS")
    assert not any(r["commit_called"] for r in rows if r["key"] is None)
    assert not any(r["decide_called"] for r in rows if r["digit"] is None)
    codes = A.codes(rows)
    assert set(codes["decision"]) <= {"valid", "invalid content", "truncation", "refusal", "technical failure"}


def test_resume_does_not_rebill(tmp_path):
    root = setup(tmp_path)
    f = Fake(mode="oracle", sol_mode="oracle")
    synthetic_run(root, f)
    n1 = f.n
    led1 = len(R.jl(root / "raw" / "ledger.jsonl"))
    f2 = Fake(mode="oracle", sol_mode="oracle")
    synthetic_run(root, f2)
    assert f2.n == 0 and len(R.jl(root / "raw" / "ledger.jsonl")) == led1 and n1 > 0


def test_spend_cap_stops(tmp_path):
    root = setup(tmp_path)
    st, status = synthetic_run(root, Fake(), cap=0.05)
    assert status["stages"][-1]["stage"] == "stop" and st.spent <= 0.05 + 8 * 0.0001


def test_bootstrap_cluster_and_paired():
    rows = []
    for i, p in enumerate(A.PIDS):
        rows += [dict(prefix_id=p, correct=True, action="KEEP"), dict(prefix_id=p, correct=False, action="PASS" if i % 2 else "KEEP")]
    b = A.boot(rows, n=500)
    assert b["defined_draws"] == 500 and 0 < b["ci"][0] < 0.5 < b["ci"][1] < 1
    same = A.boot(rows, n=200, rows2=rows, act2="action")
    assert same["ci"] == [0.0, 0.0]

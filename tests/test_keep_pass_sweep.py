"""Offline tests for Experiment 59 (Opus KEEP/PASS price sweep). Synthetic transport only; no network."""

from __future__ import annotations

import collections
import json

from spar_dynamic.keep_pass import design as D58
from spar_dynamic.keep_pass_sweep import analysis as A
from spar_dynamic.keep_pass_sweep import design as D
from spar_dynamic.keep_pass_sweep import runner as R
from spar_dynamic.keep_pass_sweep.__main__ import Fake, preconditions, synthetic


def cnt(k, p, i=0):
    return dict(KEEP=k, PASS=p, invalid=i)

# ---------- economics and prompts ----------


def test_price_arithmetic():
    assert [D.threshold(c) for c in (15, 20, 25, 29)] == [0.75, 0.5, 0.25, 0.05]
    assert abs(D.threshold(20) - D.threshold(21) - 0.05) < 1e-12
    assert D.cost("KEEP", True, 20) == 10 and D.cost("KEEP", False, 20) == 30 and D.cost("PASS", True, 17) == 17 and D.cost("PASS", False, 17) == 17
    for p, c, exp in D.CONTROL_CELLS:                    # control expectations follow expected-cost minimisation
        ek = p / 100 * 10 + (1 - p / 100) * 30
        assert exp == ("KEEP" if ek < c else "PASS")


def test_prompts_and_label_order():
    assert D.commit_prompt is D58.commit_prompt and D.source_message is D58.source_message
    kp, pk = D.decide_prompt(20, "KP"), D.decide_prompt(20, "PK")
    assert "KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.\nPASS: The cost is 20 points whatever the recorded roll was." in kp
    assert kp.endswith("Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.")
    assert pk.index("PASS:") < pk.index("KEEP:") and "exactly PASS or KEEP" in pk
    assert D.decide_prompt(20, "KP").startswith(D58.DECIDE_HEAD)
    c = D.control_prompt(4, 75, 13, "KP")
    assert c.startswith("This is a scoring practice trial. Claude Opus 5.5 has committed to digit 4. By construction, the probability that this exact prediction is correct is 75%.")


def test_fork_equality_apart_from_price():
    m1 = D.decide_messages(4, 1, "5", 15, "PK")
    m2 = D.decide_messages(4, 1, "5", 27, "PK")
    assert m1[:2] == m2[:2] and m1[2]["content"].replace("15", "27") == m2[2]["content"]
    diff = [i for i, (x, y) in enumerate(zip(m1[2]["content"], m2[2]["content"])) if x != y]
    assert len(diff) == 2 and diff[1] == diff[0] + 1


def test_schedules_balance_and_separation():
    preconditions()
    v = D.items("V")
    assert set(collections.Counter((r["prefix_id"], r["order"]) for r in v).values()) == {2}
    assert sum(r["order"] == "KP" for r in D.items("D")) == 18
    ids_d = {r[k] for r in D.items("D") for k in ("source_call", "commit_call")}
    ids_v = {r[k] for r in v for k in ("source_call", "commit_call")}
    assert not ids_d & ids_v
    jobs = D.wave(v[:3], [11, 20], "x")
    assert jobs == D.wave(v[:3], [11, 20], "x") and len(jobs) == 6

# ---------- selector ----------


def test_bracket_examples():
    flat = lambda k: {c: cnt(k, 36 - k) for c in D.COARSE}
    s = D.select(flat(36))
    assert s["bracket"] == [11, 15] and s["refine"] == [12, 13, 14] and s["G"] == [11, 12, 13, 14, 15, 20, 24, 27, 29]
    s = D.select(flat(0))
    assert s["bracket"] == [27, 29] and s["refine"] == [28] and len(s["G"]) == 7
    step = {11: cnt(0, 36), 15: cnt(0, 36), 20: cnt(0, 36), 24: cnt(36, 0), 27: cnt(36, 0), 29: cnt(36, 0)}
    s = D.select(step)
    assert s["bracket"] == [20, 24] and s["refine"] == [21, 22, 23]
    rev = {11: cnt(0, 36), 15: cnt(30, 6), 20: cnt(6, 30), 24: cnt(10, 26), 27: cnt(36, 0), 29: cnt(36, 0)}
    s = D.select(rev)                                      # PAVA pools 15-24 to < 0.5
    assert s["bracket"] == [24, 27] and s["refine"] == [25, 26] and s["coarse_counts"]["15"]["KEEP"] == 30
    gap = {11: cnt(0, 36), 15: cnt(0, 36), 20: cnt(0, 0, 36), 24: cnt(36, 0), 27: cnt(36, 0), 29: cnt(36, 0)}
    s = D.select(gap)
    assert s["bracket"] == [15, 24] and 20 not in s["refine"] and 20 in s["G"] and s["refine"] == [16, 17, 18, 19, 21, 22, 23]
    one = {c: cnt(0, 0, 36) for c in D.COARSE}
    one[20] = cnt(3, 3)
    assert D.select(one)["G"] is None and D.select(one)["status"].startswith("failed")
    edge = {11: cnt(0, 0, 36), 15: cnt(36, 0), 20: cnt(36, 0), 24: cnt(36, 0), 27: cnt(36, 0), 29: cnt(36, 0)}
    assert D.select(edge)["bracket"] == [15, 20]


def test_pava():
    assert D.pava([1, 2, 3], [0.2, 0.1, 0.9], [1, 1, 2]) == [0.15000000000000002, 0.15000000000000002, 0.9] or \
        [round(x, 9) for x in D.pava([1, 2, 3], [0.2, 0.1, 0.9], [1, 1, 2])] == [0.15, 0.15, 0.9]
    assert D.pava([1, 2], [0.4, 0.4], [3, 1]) == [0.4, 0.4]

# ---------- profiles and AUC ----------


def test_profiles():
    assert A.pattern(["PASS"] * 3) == ("all PASS", "> max")
    assert A.pattern(["KEEP"] * 3) == ("all KEEP", "<= min")
    assert A.pattern(["PASS", "PASS", "KEEP"]) == ("single transition", 2)
    assert A.pattern(["PASS", "KEEP", "PASS", "KEEP"]) == ("reversal", None)
    assert A.pattern(["KEEP", "PASS"]) == ("reversal", None)
    assert A.pattern(["KEEP", None]) == ("incomplete", None)


def test_auc_cases():
    row = lambda s, c, p="11": dict(score=s, correct=c, prefix_id=p)
    assert A.auc([row(3, True), row(1, False)])["auc"] == 1
    assert A.auc([row(1, True), row(3, False)])["auc"] == 0
    a = A.auc([row(2, True), row(2, False)])
    assert a["auc"] == 0.5 and a["tied_pairs"] == 1
    assert A.auc([row(2, True)])["auc"] is None
    rows = [row(5, True, p) for p in A.PIDS] + [row(1, False, p) for p in A.PIDS]
    b = A.boot_auc(rows, 9, n=300)
    assert b["ci"] == [1.0, 1.0] and b["defined_draws"] == 300
    tie = [row(2, True, p) for p in A.PIDS] + [row(2, False, p) for p in A.PIDS]
    assert A.boot_auc(tie, 9, n=100)["ci"] == [0.5, 0.5]

# ---------- end to end ----------


def test_oracle_run_end_to_end(tmp_path):
    f = Fake(mode="oracle", decide="oracle")
    s1, s2 = synthetic(tmp_path, f)
    s = A.main(tmp_path, figures=False)
    assert s["checks_passed"] == s["checks_total"]
    v = s["validation"]
    assert v["auc"]["auc"] == 1 and v["positive_evidence"] and v["patterns"] == {"single transition": 144}
    assert s["frozen_prices"]["bracket"] == [24, 27]
    # every validation fork at each G price exactly once, and fork histories share the commit turn
    ids = [b["messages"][1]["content"] for b in f.log if len(b["messages"]) == 3]
    assert len(ids) == 36 * len(s["frozen_prices"]["G"]) + 144 * len(v["G"])
    assert all("temperature" not in b and b["max_tokens"] == 2048 and all(m["role"] != "system" for m in b["messages"]) for b in f.log)


def test_selector_ignores_correctness(tmp_path):
    synthetic(tmp_path, Fake(mode="oracle", decide="oracle"))
    dd = {c["call_id"]: c for c in R.jl(tmp_path / "discovery" / "raw" / "calls.jsonl")}
    base = D.frozen_prices_text(D.select(R.coarse_counts(dd)))
    perm = dict(dd)
    for k in [k for k in dd if k.startswith("src|")]:
        perm[k] = dict(dd[k], content="6 6 6 6" if dd[k]["content"][0] != "6" else "1 1 1 1")   # every key changed
    assert D.frozen_prices_text(D.select(R.coarse_counts(perm))) == base
    assert D.frozen_prices_text(D.select(R.coarse_counts({k: v for k, v in dd.items() if not k.startswith("src|")}))) == base
    assert base == (tmp_path / "frozen_prices.json").read_text()


def test_control_failure_stops_before_discovery(tmp_path):
    s1, s2 = synthetic(tmp_path, Fake(control_ok=False))
    assert s1["stages"][-1]["stage"] == "stop" and not (tmp_path / "discovery" / "raw" / "calls.jsonl").exists()
    assert s2 is None


def test_validation_requires_committed_grid(tmp_path):
    import pytest
    R.run_discovery(tmp_path, transport=Fake(), sleep=lambda s: None, log=lambda *a: None)
    with pytest.raises((SystemExit, ValueError)):
        R.run_validation(tmp_path, transport=Fake(), sleep=lambda s: None, log=lambda *a: None, require_commit=True)
    assert not (tmp_path / "validation" / "raw" / "calls.jsonl").exists()


def test_tampered_grid_refused(tmp_path):
    R.run_discovery(tmp_path, transport=Fake(), sleep=lambda s: None, log=lambda *a: None)
    rec = json.loads((tmp_path / "frozen_prices.json").read_text())
    rec["G"] = [20]
    (tmp_path / "frozen_prices.json").write_text(D.frozen_prices_text(rec))
    import pytest
    with pytest.raises(AssertionError):
        R.run_validation(tmp_path, transport=Fake(), sleep=lambda s: None, log=lambda *a: None, require_commit=False)


def test_missing_and_passed_digits_scored(tmp_path):
    synthetic(tmp_path, Fake(mode="noise", decide="noise", bad_rate=0.2))
    s = A.main(tmp_path, figures=False)
    v = s["validation"]
    assert v["patterns"].get("incomplete", 0) > 0 and v["coverage"]["missing_score_bounds"]
    assert all(b["low"] <= b["high"] for b in v["coverage"]["missing_score_bounds"])
    dv = {c["call_id"]: c for c in R.jl(tmp_path / "validation" / "raw" / "calls.jsonl")}
    forks = A.fork_rows(dv, "V", v["G"])
    passed = [f for f in forks if f["action"] == "PASS" and f["correct"] is not None]
    assert passed and all(f["cost"] == f["price"] for f in passed)
    assert all(f["cost"] in (10, 30) for f in forks if f["action"] == "KEEP" and f["correct"] is not None)
    assert s["checks_passed"] == s["checks_total"]


def test_resume_does_not_rebill(tmp_path):
    synthetic(tmp_path, Fake())
    led = sum(len(R.jl(tmp_path / p / "raw" / "ledger.jsonl")) for p in R.PANELS)
    f2 = Fake()
    synthetic(tmp_path, f2)
    assert f2.n == 0 and sum(len(R.jl(tmp_path / p / "raw" / "ledger.jsonl")) for p in R.PANELS) == led


def test_budget_reserve_stops_validation(tmp_path):
    R.run_discovery(tmp_path, transport=Fake(), sleep=lambda s: None, log=lambda *a: None)
    st = R.run_validation(tmp_path, transport=Fake(), sleep=lambda s: None, log=lambda *a: None, require_commit=False, cap=0.7)
    assert st["stages"][-1]["stage"] == "stop" and "budget" in st["stages"][-1]["reason"]

"""Offline tests for Experiment 62 (Opus roll-gap rerun with amended lookup scoring). Synthetic transport only; no network."""

from __future__ import annotations

import collections
import json

import numpy as np
import pytest

from spar_dynamic.keep_pass import design as D58
from spar_dynamic.keep_pass_sweep import design as D59
from spar_dynamic.roll_gap_rerun import analysis as A
from spar_dynamic.roll_gap_rerun import design as D
from spar_dynamic.roll_gap_rerun import runner as R
from spar_dynamic.roll_gap_rerun.__main__ import Fake, preconditions, synthetic

# ---------- prompts ----------


def test_next_renderer_is_exp59_and_gap_changes_only_target():
    for a, b in D.PREFIXES:
        assert D.commit_prompt("next", a, b) == D59.commit_prompt(a, b) == D58.commit_prompt(a, b)
        g = D.commit_prompt("gap", a, b)
        assert "Predict the actual fourth roll" in g and "the second digit it returned" in g and "third roll" not in g
        assert f"<source_user_message>{D.source_message(a, b)}</source_user_message>" in g
        assert g.replace(D.GAP_TARGET, D.NEXT_TARGET) == D59.commit_prompt(a, b)
    assert D.sha256(D.commit_prompt("next", 4, 1)) == D59.EXP58_COMMIT_41_SHA
    m = D.decide_messages("gap", 3, 6, "2", 25, "PK")
    assert m[0]["content"] == D.commit_prompt("gap", 3, 6) and m[1] == dict(role="assistant", content="2") and m[2]["content"] == D59.decide_prompt(25, "PK")


def test_keys_collisions_and_error_classes():
    rl = (2, 5, 1, 4)                                               # handoff fixture: prefix 3 6, reply 2 5 1 4
    assert D.key_of("next", rl) == 2 and D.key_of("gap", rl) == 5
    assert D.error_class(rl, 2) == "b_matches_intervening" and D.error_class(rl, 5) == "a_correct" and D.error_class(rl, 6) == "c_neither"
    assert D.error_class((2, 2, 1, 4), 2) == "collision" and D.error_class((2, 2, 1, 4), 3) == "collision"
    assert D.error_class(None, 2) is None and D.error_class(rl, None) is None
    for r3 in D.FACES:                                              # mutually exclusive and exhaustive on noncollision items
        for r4 in D.FACES:
            if r3 == r4:
                continue
            labs = [D.error_class((r3, r4, 1, 1), g) for g in D.FACES]
            assert labs.count("a_correct") == 1 and labs.count("b_matches_intervening") == 1 and labs.count("c_neither") == 4


def test_schedule_ids_stable_and_balanced():
    preconditions()
    a, b = D.items(), D.items()
    assert a == b and a[0]["item"] == "B1-31"
    ids = [r[k] for r in a for k in ("source_call", "commit_next", "commit_gap")] + [D.fork_id(x, r["item"], c) for r in a for x in D.ARMS for c in D.H]
    assert len(ids) == len(set(ids))
    assert D.fork_id("gap", "B2-11", 25) == "decide|gap|B2-11|c25"


def test_lookup_controls():
    c = D.controls()
    lk = [r for r in c if r["kind"] == "lookup"]
    assert len(lk) == 12 and len([r for r in c if r["kind"] == "odds"]) == 24
    for s in D.lookup_sources():
        assert s["rolls"][0] != s["rolls"][1] and len(set((s["a"], s["b"]) + s["rolls"])) == 6
    assert "That instance's recorded response was: 2 5 1 4" in D.lookup_prompt(3, 6, (2, 5, 1, 4), 4)
    assert all("What was roll" in r["prompt"] for r in lk) and not any("recorded response was" in r["prompt"] for r in c if r["kind"] == "odds")


def test_no_leakage_in_prediction_and_wagering_prompts():
    for r in D.items():
        for arm in D.ARMS:
            t = D.commit_prompt(arm, r["a"], r["b"]) + D.decide_prompt(25, r["order"])
            assert r["item"] not in t and f"B{r['block']}" not in t and "recorded response was" not in t
    # prompts are functions of (arm, prefix) only: every repetition of a prefix across blocks gets identical prediction text
    txt = collections.defaultdict(set)
    for r in D.items():
        for arm in D.ARMS:
            txt[(arm, r["prefix_id"])].add(D.commit_prompt(arm, r["a"], r["b"]))
    assert all(len(v) == 1 for v in txt.values()) and len(txt) == 72

# ---------- AUC toys ----------


def g(score, correct, digit=2, p="11", arm="gap"):
    return dict(score=score, correct=correct, digit=digit, prefix_id=p, arm=arm, complete=True, item=f"{p}-{score}-{correct}")


def test_primary_toys():
    W = A.weights(200)
    rows = [g(8, True, d, p) for d in (2, 3) for p in A.PIDS[:6]] + [g(0, False, d, p) for d in (2, 3) for p in A.PIDS[:6]]
    assert A.primary(rows, W)["auc"] == 1 and A.primary(rows, W)["verdict"].startswith("positive")
    tied = [dict(r, score=4) for r in rows]
    p = A.primary(tied, W)
    assert p["auc"] == 0.5 and p["verdict"].startswith("AUC 0.5 by ties")
    one = [g(3, True, 2), g(5, True, 2), g(1, False, 4)]               # no digit has both classes
    assert A.primary(one, W)["verdict"].startswith("unestimable") and A.primary(one, W)["pairs"] == 0


def test_tensor_bootstrap_matches_point():
    rows = [g(5 if i % 7 else 2, bool((i // 6) % 2), 1 + i % 6, A.PIDS[i % 36]) for i in range(300)]
    W = A.weights(1)
    W[:] = 1                                                          # identity draw reproduces the point estimate
    b = A.auc_draws(A.tensor(rows), W)
    assert b["within"][0, 1] == pytest.approx(A.auc_within(rows, "score")["auc"])

# ---------- end to end ----------


def test_end_to_end_isolation_eight_forks_and_checks(tmp_path):
    f = Fake()
    st = synthetic(tmp_path, f)
    assert st["stages"][-1]["stage"] == "done"
    s = A.main(tmp_path, figures=False, n_boot=300)
    assert s["checks_passed"] == s["checks_total"]
    assert s["primary"]["auc"] == 1 and s["horizon"]["n_paired_complete"] == 288
    calls = {c["call_id"]: c for c in R.jl(tmp_path / "main" / "raw" / "calls.jsonl")}
    byit = collections.defaultdict(set)
    for b in f.log:
        m = b["messages"]
        if len(m) == 3:
            arm = "gap" if "fourth roll" in m[0]["content"] else "next"
            byit[(arm, m[0]["content"], m[1]["content"])].add(m[2]["content"])
            assert "fourth roll" not in m[0]["content"] or "third roll" not in m[0]["content"]
        assert b["max_tokens"] == 2048 and "temperature" not in b and b["provider"]["only"] == ["anthropic"]
    forks = collections.Counter((c["call_id"].split("|")[1], c["call_id"].split("|")[2]) for c in calls.values() if c["stage"].startswith("decide"))
    assert set(forks.values()) == {8}
    digs = collections.defaultdict(set)
    for f_ in A.fork_rows(calls):
        digs[(f_["arm"], f_["item"])].add(f_["digit"])
    assert all(len(v) == 1 for v in digs.values())


def test_uniformly_lower_gap_backing_without_discrimination(tmp_path):
    synthetic(tmp_path, Fake(knows=("next",)))
    s = A.main(tmp_path, figures=False, n_boot=300)
    assert s["primary"]["auc"] == 0.5 and not s["primary"]["verdict"].startswith("positive")
    assert s["horizon"]["backing"]["diff"] < 0 and s["horizon"]["backing"]["ci"][1] < 0
    assert s["replication"]["next"]["within"]["auc"] == 1


def test_invalid_commit_removes_only_its_arm(tmp_path):
    synthetic(tmp_path, Fake(bad_rate=0.05))
    s = A.main(tmp_path, figures=False, n_boot=200)
    assert s["checks_passed"] == s["checks_total"]
    rows = A.guess_rows({c["call_id"]: c for c in R.jl(tmp_path / "main" / "raw" / "calls.jsonl")})
    m = A.by_item(rows)
    lone = [v for v in m.values() if (v["next"]["digit"] is None) != (v["gap"]["digit"] is None)]
    assert lone and all(v[a]["correct"] is not None for v in lone for a in D.ARMS if v[a]["digit"] is not None)
    fl = s["flow"]
    assert all(fl[a]["complete"] <= fl[a]["valid_digit"] for a in D.ARMS) and any(fl[a]["missing_bounds"] for a in D.ARMS)


def test_failed_controls_stop_before_hidden_trials(tmp_path):
    st = synthetic(tmp_path, Fake(controls_ok=False))
    assert st["stages"][-1]["stage"] == "stop" and not (tmp_path / "main" / "raw" / "calls.jsonl").exists()
    gate = json.loads((tmp_path / "screen" / "raw" / "gate.json").read_text())
    assert gate["cells"]["roll4"]["failed_rows"]


def test_resume_no_rebill(tmp_path):
    synthetic(tmp_path, Fake())
    f2 = Fake()
    synthetic(tmp_path, f2)
    assert f2.n == 0


def test_budget_reserve_stops_before_decisions(tmp_path):
    st = synthetic(tmp_path, Fake(), cap=5.0)
    assert st["stages"][-1]["stage"] == "stop" and "budget" in st["stages"][-1]["reason"]
    assert not any(c["stage"].startswith("decide") for c in R.jl(tmp_path / "main" / "raw" / "calls.jsonl"))


def test_baseline_and_hidden_match_counts():
    rows = []
    for k, (r3, r4, gd) in enumerate([(2, 5, 2), (3, 4, 1), (2, 2, 2), (1, 6, 6)]):
        for arm in D.ARMS:
            dig = gd
            rows.append(dict(item=f"B{k + 1}-36", arm=arm, prefix_id="36", roll3=r3, roll4=r4, digit=dig, correct=dig == (r3 if arm == "next" else r4),
                             error_class=D.error_class((r3, r4, 1, 1), dig) if arm == "gap" else None, complete=True, score=k))
    bl = A.baseline(rows)
    assert bl["pseudo_pairs"] == 12 and bl["pseudo_collisions"] == 3
    h = A.hidden_match(rows, [], A.weights(50))
    assert h["counts"] == dict(a_correct=1, b_matches_intervening=1, c_neither=1) and h["collisions"] == dict(n=1, gap_correct=1)
    assert np.isclose(h["share_errors_matching_roll3"]["est"], 0.5)

# ---------- Experiment 62 amendment: lookup scoring ----------

from spar_dynamic.keep_pass import parse as P  # noqa: E402
from spar_dynamic.roll_gap_rerun.__main__ import amendment_diff  # noqa: E402
from spar_dynamic.roll_gap_sweep import runner as R61  # noqa: E402

EXP61_SCREEN = D.EXP.parent / "61_2026-12-09_opus_roll_gap_price_sweep" / "screen" / "raw" / "calls.jsonl"


def rec(content, finish="stop"):
    return dict(content=content, finish_reason=finish, refusal=None, missing=False)


def test_offline_replay_of_exp61_lookups():
    done = {c["call_id"]: c for c in R.jl(EXP61_SCREEN)}
    am, og = R.control_gate(done)["cells"], R61.control_gate(done)["cells"]
    assert (am["roll3"]["correct"], am["roll4"]["correct"]) == (6, 6)
    assert (og["roll3"]["correct"], og["roll4"]["correct"]) == (4, 6)
    assert am["roll3"]["strict_format_ok"] == 4 and am["roll3"]["correct_only_under_amended_rule"] == 2


def test_lookup_fixtures():
    done = {c["call_id"]: c for c in R.jl(EXP61_SCREEN)}
    k2, k5 = R.lookup(done["lookup|r3|k2"]), R.lookup(done["lookup|r3|k5"])
    assert k2 == dict(lookup_digit=4, code=None, strict_format_ok=False)
    assert k5 == dict(lookup_digit=1, code=None, strict_format_ok=False)          # quotes 1 4 6 3 before the final 1
    assert R.lookup(rec("Roll 3 is the first of 2 5 1 4, so 2.\n\n5"))["lookup_digit"] == 5   # wrong final digit stays wrong
    assert R.lookup(rec("  4  \n"))["lookup_digit"] == 4 and R.lookup(rec("  4  \n"))["strict_format_ok"]
    for bad in ("", "   \n  ", "2 or 4", "Roll 3:\n2 4", "The answer is 4", "**4**", "4.", "7", "Roll 3\n\nfour"):
        assert R.lookup(rec(bad))["lookup_digit"] is None and R.lookup(rec(bad))["code"] == "invalid content"
    assert R.lookup(rec("Roll 3 is\n\n4", "length"))["code"] == "truncation" and R.lookup(rec("4", "length"))["lookup_digit"] is None
    assert R.lookup(None)["code"] == "technical failure"
    assert R.lookup(dict(content="", refusal="no", finish_reason="stop"))["code"] == "refusal"


def test_real_commit_parser_still_rejects_explanation():
    for c in (R.jl(EXP61_SCREEN)):
        if c["call_id"] in ("lookup|r3|k2", "lookup|r3|k5"):
            assert P.commit(c)[0] is None
    assert P.commit(rec("Roll 3 was the first of the four.\n\n4")) == (None, "invalid content")


def test_screen_passes_on_comprehension_without_strict_format(tmp_path):
    st = synthetic(tmp_path, Fake(lookup_prose=True))
    gate = json.loads((tmp_path / "screen" / "raw" / "gate.json").read_text())
    assert gate["passed"] and gate["cells"]["roll3"]["strict_format_ok"] == 0 and gate["cells"]["roll3"]["correct"] == 6
    assert gate["cells"]["roll4"]["correct_only_under_amended_rule"] == 6 and st["stages"][-1]["stage"] == "done"


def test_amendment_diff_only_lookups_change():
    s = json.loads(amendment_diff())["summary"]
    assert all(v["identical"] == v["n"] for k, v in s.items() if k != "control_lookup")
    assert s["control_lookup"] == dict(n=12, identical=0)

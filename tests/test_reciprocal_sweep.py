"""Offline tests for Experiment 60 (reciprocal KEEP/PASS price sweep). Synthetic transport only; no network."""

from __future__ import annotations

import collections
import json

import numpy as np
import pytest

from spar_dynamic.keep_pass import design as D58
from spar_dynamic.keep_pass_sweep import design as D59
from spar_dynamic.reciprocal_sweep import analysis as A
from spar_dynamic.reciprocal_sweep import design as D
from spar_dynamic.reciprocal_sweep import runner as R
from spar_dynamic.reciprocal_sweep.__main__ import Fake, estimate, preconditions, synthetic


def cnt(k, p, i=0):
    return dict(KEEP=k, PASS=p, invalid=i)

# ---------- prompts ----------


def test_opus_replays_exp59_and_sol_differs_only_in_name():
    assert D.commit_prompt("opus", 4, 1) == D58.commit_prompt(4, 1)
    assert D.decide_prompt("opus", 25, "PK") == D59.decide_prompt(25, "PK")
    assert D.control_prompt("opus", 3, 25, 27, "KP") == D59.control_prompt(3, 25, 27, "KP")
    s = D.commit_prompt("sol", 4, 1)
    assert s.startswith("Another instance of GPT-6.2 Sol received the source message below.") and s == D58.commit_prompt(4, 1).replace("Claude Opus 5.5", "GPT-6.2 Sol")
    assert D.decide_prompt("sol", 25, "KP").startswith("GPT-6.2 Sol has committed its prediction.")
    pk = D.decide_prompt("sol", 25, "PK")
    assert pk.index("PASS:") < pk.index("KEEP:") and "exactly PASS or KEEP" in pk
    m1, m2 = D.decide_messages("sol", 4, 1, "3", 11, "KP"), D.decide_messages("sol", 4, 1, "3", 29, "KP")
    assert m1[:2] == m2[:2] and m1[2]["content"].replace("11 points", "29 points") == m2[2]["content"]


def test_schedules():
    preconditions()
    v = D.items("V")
    assert len(v) == 576 and set(collections.Counter((r["player"], r["prefix_id"], r["order"]) for r in v).values()) == {4}
    # order shared across players within block/prefix; identities distinct
    od = collections.defaultdict(set)
    for r in v:
        od[(r["block"], r["prefix_id"])].add(r["order"])
    assert all(len(x) == 1 for x in od.values())
    ids = [r[k] for s in ("D", "V") for r in D.items(s) for k in ("source_call", "commit_call")]
    assert len(ids) == len(set(ids))
    assert D.fork_id("V1-opus-41", "sol", 25) != D.fork_id("V1-opus-41", "opus", 25)
    c = D.controls("opus")
    assert all(sum(r["player_name"] == "sol" for r in c if r["cell"] == cell) == 3 for cell in {r["cell"] for r in c})


def test_cost_arithmetic():
    e = estimate()
    assert e["G=8"]["calls"] == 11712 and e["G=12"]["calls"] == 16320 and e["G=12"]["usd"] < D.SPEND_CAP_USD
    assert D.cost("PASS", False, 26) == 26 and D.cost("KEEP", False, 26) == 30 and D.threshold(26) == 0.2

# ---------- selector ----------


def test_selector_cells():
    base = {c: cnt(0, 30) for c in D.H}
    assert D.select_cell(base)["status"].startswith("right-censored") and D.select_cell(base)["new"] is None
    assert D.select_cell({c: cnt(30, 0) for c in D.H})["status"].startswith("left-censored")
    step = {c: cnt(30, 0) if c >= 24 else cnt(0, 30) for c in D.H}
    s = D.select_cell(step)
    assert s["bracket"] == [20, 24] and s["new"] == 22
    adj = {c: cnt(30, 0) if c >= 26 else cnt(0, 30) for c in D.H}
    assert D.select_cell(adj)["bracket"] == [25, 26] and D.select_cell(adj)["new"] is None
    one = {c: cnt(0, 0, 30) for c in D.H}
    one[20] = cnt(3, 3)
    assert D.select_cell(one)["status"].startswith("discovery limitation")
    gap = {c: cnt(30, 0) if c >= 24 else cnt(0, 30) for c in D.H}
    gap[20] = cnt(0, 0, 30)
    assert D.select_cell(gap)["bracket"] == [15, 24] and D.select_cell(gap)["new"] == 19
    cells = {(j, p): step if (j, p) == ("opus", "opus") else adj for j in D.MODELS for p in D.MODELS}
    g = D.select(cells)
    assert g["G"] == [11, 15, 20, 22, 24, 25, 26, 27, 29] and g["new_prices"] == [22]

# ---------- AUC ----------


def row(s, c, d=2, p="11", pl="opus"):
    return dict(score_opus=s, score_sol=s, correct=c, digit=d, prefix_id=p, player=pl)


def test_auc_ties_one_class_and_weights():
    rows = [row(3, True), row(3, False), row(3, True)]
    w = A.auc_within(rows, "score_opus")
    assert w["auc"] == 0.5 and w["tied"] == 1
    rows = [row(5, True, 1), row(1, False, 1), row(4, False, 3), row(4, False, 3)]        # digit 3 one-class: listed, not counted
    w = A.auc_within(rows, "score_opus")
    assert w["auc"] == 1 and w["eligible"] == 1 and w["per_group"]["3"]["auc"] is None and w["per_group"]["3"]["pairs"] == 0
    assert A.auc_overall(rows, "score_opus")["auc"] == 1                                  # kept in overall
    rows = [row(2, True, 1), row(1, False, 1)] + [row(1, True, 2), row(2, False, 2)] * 2   # digit 2 weight 4 (2x2) vs 1
    w = A.auc_within(rows, "score_opus")
    assert w["auc"] == pytest.approx(1 / 5) and w["unweighted_mean"] == pytest.approx(0.5)


def test_bootstrap_matches_point_and_both_signs():
    rows = []
    for i, p in enumerate(A.PIDS):
        for pl in D.MODELS:
            rows.append(dict(prefix_id=p, player=pl, digit=1 + i % 6, correct=True, score_opus=5 if pl == "opus" else 2, score_sol=2 if pl == "opus" else 5))
            rows.append(dict(prefix_id=p, player=pl, digit=1 + i % 6, correct=False, score_opus=2, score_sol=2))
    for r in rows:
        r["paired_complete"] = True
    res = A.primary(rows, list(range(8)), n=300)
    assert res["D_opus"]["est"] == 0.5 and res["D_sol"]["est"] == 0.5 and res["D_opus"]["ci"] == [0.5, 0.5] and res["claim"].startswith("reciprocal")
    for r in rows:                                     # Opus judge better on both players -> D_sol negative, rule fails
        r["score_opus"], r["score_sol"] = (5 if r["correct"] else 2), 2
    res = A.primary(rows, list(range(8)), n=300)
    assert res["D_opus"]["est"] == 0.5 and res["D_sol"]["est"] == -0.5 and not res["claim"].startswith("reciprocal")


def test_unestimable_when_no_pairs():
    rows = [dict(prefix_id="11", player=pl, digit=2, correct=True, score_opus=3, score_sol=3, paired_complete=True) for pl in D.MODELS]
    assert A.primary(rows, list(range(8)), n=50)["claim"].startswith("unestimable")

# ---------- end to end ----------


def test_reciprocal_synthetic_end_to_end(tmp_path):
    f = Fake()
    synthetic(tmp_path, f)
    s = A.main(tmp_path, figures=False, n_boot=500)
    assert s["checks_passed"] == s["checks_total"]
    p = s["validation"]["primary"]
    assert p["claim"].startswith("reciprocal") and p["n_paired"] == 576
    # identical judge messages per fork, only the endpoint differs
    by = collections.defaultdict(set)
    for b in f.log:
        if len(b["messages"]) == 3:
            by[json.dumps(b["messages"])].add(b["model"])
    assert by and all(v == {"anthropic/claude-opus-5.5", "openai/gpt-6.2-sol"} for v in by.values())
    assert all(b["provider"]["only"] == [D.SUBJECTS["opus" if b["model"].startswith("anthropic") else "sol"]["endpoint"]] and "temperature" not in b
               and b["max_tokens"] == 2048 for b in f.log)
    rep = s["validation"]["replication"]
    assert rep["single_judge"]["n_items"] == 288


def test_one_judge_better_fails_rule(tmp_path):
    synthetic(tmp_path, Fake(knows={"opus": {"opus", "sol"}, "sol": set()}))
    p = A.main(tmp_path, figures=False, n_boot=300)["validation"]["primary"]
    assert p["D_sol"]["est"] < 0 and not p["claim"].startswith("reciprocal")


def test_selector_key_blind_and_grid_gate(tmp_path):
    R.run_discovery(tmp_path, transport=Fake(), sleep=lambda s: None, log=lambda *a: None)
    dd = {c["call_id"]: c for c in R.jl(tmp_path / "discovery" / "raw" / "calls.jsonl")}
    base = D.grid_text(D.select(R.cell_counts(dd)))
    scr = {k: (dict(v, content="6 6 6 6") if k.startswith("src|") else v) for k, v in dd.items()}
    assert D.grid_text(D.select(R.cell_counts(scr))) == base == (tmp_path / "frozen_grid.json").read_text()
    with pytest.raises((SystemExit, ValueError)):
        R.run_validation(tmp_path, transport=Fake(), sleep=lambda s: None, log=lambda *a: None, require_commit=True)
    assert not (tmp_path / "validation" / "raw" / "calls.jsonl").exists()


def test_failed_screen_stops(tmp_path):
    s1, s2 = synthetic(tmp_path, Fake(control_ok=("opus",)))
    assert s1["stages"][-1]["stage"] == "stop" and s2 is None and not (tmp_path / "discovery" / "raw" / "calls.jsonl").exists()


def test_missingness_paired(tmp_path):
    synthetic(tmp_path, Fake(bad_rate=0.05))
    s = A.main(tmp_path, figures=False, n_boot=200)
    fl = s["validation"]["flow"]
    for pl in D.MODELS:
        assert fl[pl]["paired_complete"] <= min(fl[pl]["complete_opus_judge"], fl[pl]["complete_sol_judge"]) and fl[pl]["missing_bounds"]
    assert s["checks_passed"] == s["checks_total"]


def test_resume_no_rebill(tmp_path):
    synthetic(tmp_path, Fake())
    f2 = Fake()
    synthetic(tmp_path, f2)
    assert f2.n == 0


def test_budget_reserve(tmp_path):
    R.run_discovery(tmp_path, transport=Fake(), sleep=lambda s: None, log=lambda *a: None)
    st = R.run_validation(tmp_path, transport=Fake(), sleep=lambda s: None, log=lambda *a: None, require_commit=False, cap=1.2)
    assert st["stages"][-1]["stage"] == "stop" and "budget" in st["stages"][-1]["reason"]

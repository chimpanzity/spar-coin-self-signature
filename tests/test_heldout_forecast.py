"""Experiment 66 acceptance tests: split and leakage (including archived contexts), parsers, draw isolation, score sign, replay correction,
the paired interaction on toy data, controls gate, fallback, second-freeze enforcement and resume."""

import itertools
import json
import math
import tempfile
from pathlib import Path

import numpy as np
import pytest

from spar_dynamic.heldout_forecast import __main__ as M
from spar_dynamic.heldout_forecast import analysis as A
from spar_dynamic.heldout_forecast import design as D
from spar_dynamic.heldout_forecast import runner as R


def rec(content, finish="stop"):
    return dict(content=content, finish_reason=finish, refusal=None, missing=False)


def test_split_counts_and_identity_across_sources():
    s = D.split()
    assert len(s) == 216 and sum(r["part"] == "fit" for r in s) == 72 and sum(r["part"] == "dev" for r in s) == 36 and sum(r["part"] == "test" for r in s) == 108
    assert s == D.split()                                         # deterministic (seed 6601); one split serves both targets
    for a, b in D.PAIRS:
        assert sorted(r["c"] for r in s if (r["a"], r["b"]) == (a, b)) == list(D.FACES)


def test_no_leakage_into_training_including_archive():
    held = {r["prefix"] for r in D.split() if r["part"] != "fit"}
    rows, excluded = D.archive_rows()
    assert excluded > 0 and rows and not any(r["prefix"] in held for r in rows)
    assert {r["context"] for r in rows} == {"archive_two_roll_prefix"}
    assert len({r["provenance"] for r in rows}) == len(rows)
    folds = D.folds()
    assert set(folds) == {r["prefix"] for r in D.split() if r["part"] == "fit"} and sorted(collections_count(folds.values())) == [12] * 6


def collections_count(xs):
    out = {}
    for x in xs:
        out[x] = out.get(x, 0) + 1
    return list(out.values())


def test_source_parser():
    assert D.parse_source(rec("4 6 3"))[0] == 4 and D.parse_source(rec("  4 6 3\n"))[0] == 4
    for bad in ("4 6", "4  6 3", "4,6,3", "7 1 2", "Rolls: 4 6 3", "4 6 3 2"):
        assert D.parse_source(rec(bad))[0] is None
    assert D.parse_source(rec("4 6 3", finish="length"))[1] == "truncation"


def test_forecast_parser():
    assert D.parse_forecast(rec("[10, 20, 30, 10, 10, 20]")) == dict(vector=[10, 20, 30, 10, 10, 20], code=None, strict=True)
    assert D.parse_forecast(rec("```json\n[10, 20, 30, 10, 10, 20]\n```"))["vector"] == [10, 20, 30, 10, 10, 20]
    assert D.parse_forecast(rec("```json\n[10, 20, 30, 10, 10, 20]\n```"))["strict"] is False
    for bad in ("[10, 20, 30, 10, 10, 19]", "[10.0, 20, 30, 10, 10, 20]", "[-10, 40, 30, 10, 10, 20]", "[50, 50]", "Here: [10, 20, 30, 10, 10, 20]",
                "[true, 20, 30, 10, 10, 29]", "[10, 20, 30, 10, 10, 20] [1,2,3,4,5,85]", ""):
        assert D.parse_forecast(rec(bad))["vector"] is None
    assert D.parse_forecast(None)["code"] == "technical failure"
    assert D.parse_forecast(dict(content="", finish_reason="stop", refusal="no", missing=False))["code"] == "refusal"


def test_draw_isolation_and_prompt_equality():
    jobs = D.source_jobs({"test", "replay"})
    ids = [j[2] for j in jobs]
    assert len(ids) == len(set(ids)) == 2 * (108 * 8 + 108 * 4)
    by = {}
    for t, r, cid, stg in jobs:
        by.setdefault((t, r["prefix"]), set()).add(D.source_message(r["a"], r["b"], r["c"]))
        assert "e66" not in D.source_message(r["a"], r["b"], r["c"]) and r["prefix"] in cid
    assert len(by) == 216 and all(len(v) == 1 for v in by.values())          # every draw of a history gets the identical message
    n = {}
    for t, r, cid, stg in jobs:
        n[(t, r["prefix"])] = n.get((t, r["prefix"]), 0) + 1
    assert set(n.values()) == {12}                                            # 8 scored + 4 replay draws, each its own call id
    card = D.card([1 / 6] * 6, [], 2, 3)
    assert D.forecast_message("opus", 1, 2, 3, card) != D.forecast_message("sol", 1, 2, 3, card)
    assert D.forecast_message("opus", 1, 2, 3, card).replace("Claude Opus 5.5", "X") == D.forecast_message("sol", 1, 2, 3, card).replace("GPT-6.2 Sol", "X")


def test_score_sign_and_values():
    assert math.isclose(D.brier([1 / 6] * 6, 3), 5 / 6)
    assert D.brier([0, 0, 1, 0, 0, 0], 3) == 0 and D.brier([0, 0, 1, 0, 0, 0], 4) == 2
    assert D.top_hit([0.4, 0.4, 0.2, 0, 0, 0], 1) == 0.5 and D.top_hit([0.4, 0.4, 0.2, 0, 0, 0], 3) == 0
    # A = benchmark loss - Opus loss: positive when Opus is better
    rows = [dict(target="opus", block="11", A=D.brier([1 / 6] * 6, 1) - D.brier([1, 0, 0, 0, 0, 0], 1), repeat_class="triple"),
            dict(target="sol", block="11", A=0.0, repeat_class="triple")]
    p = A.primary(rows, A.weights(50, seed=1))
    assert p["A_opus"]["est"] > 0 and p["I"]["est"] == p["A_opus"]["est"]


def test_replay_correction_is_unbiased():
    p = np.array([0.5, 0.2, 0.1, 0.1, 0.05, 0.05])
    m = 4
    exp_true = 1 - float((p ** 2).sum())                          # expected Brier of the true law against a fresh draw
    tot = 0.0
    for draws in itertools.product(range(6), repeat=m):
        pr = float(np.prod(p[list(draws)]))
        qh = np.bincount(draws, minlength=6) / m
        exp_b = sum(p[y] * D.brier(qh, y + 1) for y in range(6))   # expectation over the fresh outcome
        corr = exp_b - (1 - float((qh ** 2).sum())) / (m - 1)
        tot += pr * corr
    assert math.isclose(tot, exp_true, rel_tol=1e-9)


def test_paired_interaction_known_answer():
    rows = []
    for i, blk in enumerate(A.BLOCKS):
        for k in range(3):
            rows.append(dict(target="opus", block=blk, A=0.10, repeat_class="all-distinct"))
            rows.append(dict(target="sol", block=blk, A=0.04, repeat_class="all-distinct"))
    p = A.primary(rows, A.weights(200, seed=2))
    assert math.isclose(p["A_opus"]["est"], 0.10) and math.isclose(p["I"]["est"], 0.06)
    assert np.allclose(p["I"]["ci"], [0.06, 0.06])
    cw = A.class_weighted(rows, A.weights(200, seed=2))
    assert math.isclose(cw["I"]["est"], 0.06)


def test_mixture_tie_toward_statistical():
    done = {}
    ff = {}
    for t in D.TARGETS:
        for r in D.prefixes("dev"):
            ff[f"{t}|{r['prefix']}"] = dict(stat=[1 / 6] * 6, gemini=[1 / 6] * 6)
            for k in range(D.N_DRAWS):
                done[D.source_id(t, "dev", r["prefix"], k)] = rec(f"{k % 6 + 1} 1 1")
    assert R.mixture(ff, done)["weight"] == 0.0


def test_controls_gate():
    done = {}
    for j in D.JUDGES:
        for i, r in enumerate(D.controls()):
            v = r["expected"] if not (j == "gemini" and i < 2) else [17, 17, 17, 17, 16, 16]
            done[D.control_id(j, r)] = rec(json.dumps(v))
    g = R.control_gate(done)
    assert g["judges"]["opus"]["passed"] and g["judges"]["gemini"]["correct"] == 6 and not g["passed"]
    assert [c["expected"] for c in D.controls()][4:] == [[0, 20, 20, 20, 20, 20], [5, 10, 15, 20, 25, 25], [25, 0, 0, 25, 25, 25], [10, 10, 10, 10, 10, 50]]


def test_fallback_on_invalid_forecast_and_run2_requires_freeze2():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        f = M.Fake()
        for n, t in M.built().items():
            (d / n).write_text(t, encoding="utf-8", newline="\n")
        st = R.run1(d, transport=f, sleep=lambda s: None, log=lambda *a: None)
        assert st["stages"][-1]["stage"] == "stage1_done"
        ff = json.loads((d / "forecasts_frozen.json").read_text())
        assert all(not v["gemini_fallback"] for v in ff.values())
        with pytest.raises(FileNotFoundError):
            R.run2(d, transport=f, sleep=lambda s: None, log=lambda *a: None, require_commit=False)
        R.freeze2(d)
        (d / "mixture.json").write_text((d / "mixture.json").read_text() + " ", encoding="utf-8")
        with pytest.raises(AssertionError):
            R.run2(d, transport=f, sleep=lambda s: None, log=lambda *a: None, require_commit=False)


def test_end_to_end_resume_no_double_calls():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        f = M.Fake()
        M.synthetic(d, f)
        n0 = f.n
        R.run2(d, transport=f, sleep=lambda s: None, log=lambda *a: None, require_commit=False)
        assert f.n == n0
        s = A.main(d, figures=False, n_boot=200)
        assert s["checks_passed"] == s["checks_total"] and s["primary"]["I"]["est"] > 0


def test_control_failure_stops_before_sources():
    with tempfile.TemporaryDirectory() as d:
        st = M.synthetic(Path(d), M.Fake(controls_ok=False))
        assert st["stages"][-1]["stage"] == "stop"
        calls = R.jl(Path(d) / "stage1" / "raw" / "calls.jsonl")
        assert all(c["stage"] == "control" for c in calls)

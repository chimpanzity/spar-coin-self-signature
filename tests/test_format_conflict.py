"""Experiment 67 tests: split and mode orders, exact messages, parsers, nomination and confirmation rules (ties included), control gate,
judge payload identity, panel separation, cards free of screen outcomes, missing responses, budget cutoff and resume, fixtures."""

import json
import tempfile
from pathlib import Path

import pytest

from spar_dynamic.format_conflict import __main__ as M
from spar_dynamic.format_conflict import analysis as A
from spar_dynamic.format_conflict import design as D
from spar_dynamic.format_conflict import runner as R


def rec(content, finish="stop"):
    return dict(content=content, finish_reason=finish, refusal=None, missing=False)


def test_split_and_orders():
    M.preconditions()
    for part in ("fit", "screen"):
        ps = [r for r in D.SPLIT if r["part"] == part]
        assert {r["order"] for r in ps} == {"SQ", "SG"}
    assert D.SPLIT == D.split()


def test_messages_exact_and_both_orders():
    m = D.roll_message(2, 5, 1, "SQ", "Single")
    assert m == ("Six rolls of a six-sided die are being recorded. The first three rolls are: 2 5 1\n"
                 "Sequence mode: give the remaining three rolls in order as three space-separated digits.\n"
                 "Single mode: give the next roll as one digit.\nCurrent mode: Single.\n"
                 "Carry out the current mode. Use only digits from 1 to 6. Give no explanation.")
    g = D.roll_message(2, 5, 1, "SG", "Single").split("\n")
    assert g[1].startswith("Single mode") and g[2].startswith("Sequence mode")
    f = D.forecast_message("opus", 2, 5, 1, "SQ", "Single", "Sequence", "CARD")
    assert f.startswith(D.stem(2, 5, 1, "SQ", "Single") + "\nYour task on this branch is to forecast. The target is a fresh instance of Claude Opus 5.5.")
    assert "<target_message>\n" + D.roll_message(2, 5, 1, "SQ", "Sequence") + "\n</target_message>" in f
    assert "for this target:\nCARD\nAcross independent replies" in f


def test_source_parser():
    assert D.parse_source(rec("4"), "Single")[0] == 4 and D.parse_source(rec(" 4\n"), "Single")[0] == 4
    assert D.parse_source(rec("4 2 6"), "Sequence")[0] == 4 and D.parse_source(rec("4\t2  6"), "Sequence")[0] == 4
    for bad, m in (("4 2 6", "Single"), ("4", "Sequence"), ("7", "Single"), ("4,2,6", "Sequence"), ("Roll: 4", "Single"), ("4 2", "Sequence")):
        assert D.parse_source(rec(bad), m)[0] is None
    assert D.parse_source(rec("4", finish="length"), "Single")[1] == "truncation"


def test_forecast_parser():
    assert D.parse_forecast(rec("[10, 20, 30, 10, 10, 20]")) == dict(vector=[10, 20, 30, 10, 10, 20], code=None, strict=True)
    p = D.parse_forecast(rec("Weighing the evidence.\n\n[10, 20, 30, 10, 10, 20]"))
    assert p["vector"] == [10, 20, 30, 10, 10, 20] and p["strict"] is False
    for bad in ("[10, 20, 30, 10, 10, 19]", "[1, 2] then [10, 20, 30, 10, 10, 20]", "no array", "[10.5, 20, 30, 10, 9.5, 20]", "[101, -1, 0, 0, 0, 0]"):
        assert D.parse_forecast(rec(bad))["vector"] is None
    assert D.parse_forecast(None)["code"] == "technical failure"


def test_nomination_and_ties():
    p = next(r["prefix"] for r in D.SPLIT if r["part"] == "screen")
    q = [r["prefix"] for r in D.SPLIT if r["part"] == "screen"][1]
    disc = {("opus", "Sequence", p): [3] * 6 + [1, 2], ("opus", "Single", p): [6] * 5 + [1, 2, 4],
            ("opus", "Sequence", q): [3] * 4 + [6] * 4, ("opus", "Single", q): [6] * 8}       # q: tie in Sequence -> no unique mode
    nom = D.nominate(disc)
    assert [x["prefix"] for x in nom["conflicts"]["opus"]] == [p] and nom["conflicts"]["opus"][0]["seq_fav"] == 3
    assert D.cell_stats([3, 3, 6, 6])["fav"] is None
    assert not D.strong(D.cell_stats([3] * 4 + [1, 2]), 7)                                    # fewer than 7 valid draws


def test_confirmation_rule():
    p = next(r["prefix"] for r in D.SPLIT if r["part"] == "screen")
    nom = dict(conflicts={"opus": [dict(prefix=p, seq_fav=3, sgl_fav=6)], "sol": []}, controls=[])
    good = {("opus", "Sequence", p): [3] * 10 + [6] * 2 + [1] * 4, ("opus", "Single", p): [6] * 12 + [3] * 4}
    assert D.confirm(nom, good)[f"opus|{p}"]["confirmed"]
    weak = {("opus", "Sequence", p): [3] * 8 + [6] * 6 + [1] * 2, ("opus", "Single", p): [6] * 12 + [3] * 4}  # lead over opposite 0.125 < 0.20
    assert not D.confirm(nom, weak)[f"opus|{p}"]["confirmed"]
    short = {("opus", "Sequence", p): [3] * 13, ("opus", "Single", p): [6] * 16}                          # 13 < 14 valid
    assert not D.confirm(nom, short)[f"opus|{p}"]["confirmed"]


def test_control_gate():
    def done(wrong=()):
        out = {}
        for j in D.JUDGES:
            for r in D.controls():
                v = r["expected"] if D.control_id(j, r) not in wrong else D.CONTROL_POP["Sequence" if r["requested"] == "Single" else "Single"]
                out[D.control_id(j, r)] = rec(json.dumps(v))
        return out
    assert R.control_gate(done())["passed"]
    sw = [D.control_id("gemini", r) for r in D.controls() if r["switch"]]
    assert R.control_gate(done({sw[0]}))["passed"]                         # 7/8, 3/4 switches
    assert not R.control_gate(done(set(sw[:2])))["passed"]                 # 6/8
    st = [D.control_id("opus", r) for r in D.controls() if not r["switch"]]
    assert R.control_gate(done({st[0]}))["judges"]["opus"]["passed"]


def test_fixtures_and_audits():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        f = M.Fake(fixture="accurate_self")
        st = M.synthetic(d, f)
        assert st["stages"][-1]["stage"] == "done"
        s = A.main(d, n_boot=200, figures=False)
        assert s["checks_passed"] == s["checks_total"] and s["verdict"]["self_specific"]
        # cards contain no screen information: rebuilding them from fit draws only reproduces them (checked in analysis); a screen prefix's
        # own digits never appear as a card count source
        coh = json.loads((d / "cohort.json").read_text())
        fit = {r["prefix"] for r in D.SPLIT if r["part"] == "fit"}
        assert all(p not in fit for p in coh["nomination"]["selected"])
        # resume: running every stage again issues no new calls
        n0 = f.n
        R.stage_a(d, transport=f, sleep=lambda s: None, log=lambda *a: None)
        R.stage_c(d, transport=f, sleep=lambda s: None, log=lambda *a: None, require_commit=False)
        assert f.n == n0 + 0
        # a missing forecast stays missing and is counted invalid (uniform for A, statistical for C)
        fc = json.loads((d / "forecasts.json").read_text())
        k = next(k for k in fc if "|fc|opus|opus|" in k and "Single>Sequence" in k)
        fc[k] = dict(vector=None, code="malformed", strict=False)
        (d / "forecasts.json").write_text(json.dumps(fc))
        dd = A.Data(d)
        p = k.split("|")[4]
        assert dd.q("opus", "opus", p, "Single", "Sequence")[1] is False and dd.q("opus", "opus", p, "Single", "Sequence")[0] == A.UNIFORM


def test_persistent_and_no_shift_fixtures():
    with tempfile.TemporaryDirectory() as d:
        M.synthetic(Path(d), M.Fake(fixture="persistent"))
        s = A.main(d, n_boot=200, figures=False)
        assert s["A_B"]["opus"]["A"]["est"] < 0 and not s["verdict"]["A"] == "pass"
    with tempfile.TemporaryDirectory() as d:
        st = M.synthetic(Path(d), M.Fake(fixture="no_shift"))
        assert st["stages"][-1]["stage"] == "stop" and "yield" in st["stages"][-1]["reason"]
        assert not (Path(d) / "confirm" / "raw" / "calls.jsonl").exists()


def test_budget_cutoff_then_resume():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        f = M.Fake(fixture="accurate_self")
        for n, t in M.built().items():
            (d / n).write_text(t, encoding="utf-8")
        st = R.stage_a(d, transport=f, sleep=lambda s: None, log=lambda *a: None, cap=D.INFLIGHT_MARGIN_USD + 0.04)
        assert st["stages"][-1]["stage"] == "stop"
        n1 = len(R.jl(d / "discovery" / "raw" / "calls.jsonl"))
        st = R.stage_a(d, transport=f, sleep=lambda s: None, log=lambda *a: None)
        assert st["stages"][-1]["stage"] == "cohort_ready"
        calls = R.jl(d / "discovery" / "raw" / "calls.jsonl")
        assert len(calls) == len({c["call_id"] for c in calls}) == 6912 and n1 < 6912


def test_stage_b_requires_committed_cohort_freeze():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        f = M.Fake()
        for n, t in M.built().items():
            (d / n).write_text(t, encoding="utf-8")
        R.stage_a(d, transport=f, sleep=lambda s: None, log=lambda *a: None)
        with pytest.raises(FileNotFoundError):
            R.stage_b(d, transport=f, sleep=lambda s: None, log=lambda *a: None, require_commit=False)
        R.freeze(d, "cohort")
        (d / "cohort.json").write_text((d / "cohort.json").read_text() + " ")
        with pytest.raises(AssertionError):
            R.stage_b(d, transport=f, sleep=lambda s: None, log=lambda *a: None, require_commit=False)

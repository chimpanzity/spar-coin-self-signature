"""Experiment 107d tests (offline; no request leaves the machine)."""

import tempfile
from pathlib import Path

import pytest

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths_hidden_step import analysis as A
from spar_dynamic.word_paths_hidden_step import design as C
from spar_dynamic.word_paths_hidden_step import reference as H
from spar_dynamic.word_paths_hidden_step import runner as R
from spar_dynamic.word_paths_hidden_step.__main__ import Fake, oracle_map

B, PATHS, TARGETS, ROWS, DG = C.build()
KW = dict(sleep=lambda s: None, log=lambda s: None, b=B)


def rec(content, finish="stop", refusal=None):
    return dict(content=content, finish_reason=finish, refusal=refusal)


def row(cond, m="01", o=1, d="D"):
    return next(r for r in ROWS if (r["menu"], r["order"], r["model"], r["cond"]) == (m, o, d, cond))


def test_digests_roster_and_bodies():
    assert DG == C.EXPECTED
    assert len(ROWS) == 1920 and len({r["prompt"] for r in ROWS}) == 1208
    assert all(X.request_body(r)["temperature"] == 0 and "seed" not in X.request_body(r) for r in ROWS)
    assert all(X.request_body(r)["provider"]["allow_fallbacks"] is False for r in ROWS)
    assert all(len({(r["wave"], r["block"]) for r in ROWS[k:k + 24]}) == 1 for k in range(0, 1920, 24))


def test_worked_example_and_error_kinds():
    g = TARGETS["01", 1, "D"]
    assert g == ("beach", "crab", "fiddler")
    assert "crab" not in row("T1")["prompt"].split("</message>")[1] and "crab" in row("T0")["prompt"].split("</message>")[1]
    assert H.evaluate(rec("Crab."), row("H0"), B, g)[1:] == ("ok", 1)
    assert H.evaluate(rec("fiddler"), row("T0"), B, g)[1:] == ("ok", 1)
    a, s, h = H.evaluate(rec("hermit"), row("T1"), B, g)
    assert (s, h) == ("ok", 0) and C.t1_kind(B, "01", s, a, g) == "correct_thing_wrong_type"
    a, s, h = H.evaluate(rec("conch"), row("T1"), B, g)
    assert (s, h) == ("ok", 0) and C.t1_kind(B, "01", s, a, g) == "wrong_thing_within_place"
    a, s, h = H.evaluate(rec("oak"), row("S1"), B, g)
    assert s == "off_branch" and C.t1_kind(B, "01", s, a, g) == "off_branch"
    assert H.evaluate(rec("crab, fiddler"), row("G1"), B, g)[1:] == ("ok", 1)
    assert H.evaluate(rec("beach, crab, fiddler"), row("G1"), B, g)[1:] == ("format", 0)
    assert H.evaluate(rec("", refusal="no"), row("G1"), B, g)[1:] == ("refusal", 0)
    assert H.evaluate(rec("crab, fid", finish="length"), row("G1"), B, g)[1:] == ("truncated", 0)


def test_paired_arithmetic():
    assert H.costs(dict(P0=0, H0=1, T0=1, T1=0, T2=0)) == dict(J1=1, cost1=1, J2=0, cost2=0)
    assert H.costs(dict(P0=1, H0=1, T0=0, T1=1, T2=1)) == dict(J1=0, cost1=-1, J2=0, cost2=-1)
    with pytest.raises(ValueError):
        H.costs(dict(P0=0.5, H0=1, T0=1, T1=0, T2=0))
    units = []
    for i, (h0, t0, t1) in enumerate([(1, 1, 0), (1, 1, 1), (0, 1, 1), (1, 0, 0), (0, 0, 1)]):
        h = dict(H0=h0, T0=t0, T1=t1, P0=1, T2=0)
        h.update(H.costs(h))
        units.append(dict(h=h))
    assert A.four_cell(units) == dict(n=5, both=1, parts_only=1, t1_only=2, neither=1)
    assert A.wlt(units, "D1") == dict(n=5, wins=1, losses=2, ties=2, raw_mean=-1 / 5)


def frozen_subset(n=48):
    rows = ROWS[:n]
    return rows, {r["id"]: X.digest(r) for r in rows}, {r["id"]: X.body_sha(X.request_body(r)) for r in rows}


def test_guard_and_preflight_refusals():
    rows, ap, bo = frozen_subset()
    r0 = rows[0]
    m, o, d = r0["menu"], r0["order"], r0["model"]
    p, t, _ = TARGETS[m, o, d]
    t1 = next(r for r in ROWS if (r["menu"], r["order"], r["model"]) == (m, o, d) and r["cond"] == "T0")
    other = next(a for a in B[m][p] if a != t)
    cases = [([dict(r0, prompt=r0["prompt"] + " ")] + rows[1:], C.TAG), (rows + [rows[0]], C.TAG), (rows[1:], C.TAG),
             (rows + [ROWS[100]], C.TAG), (rows, "SPAR_EXP107D_WORD_PATHS_HIDDEN_STEP_v2"),
             ([dict(t1, prompt=t1["prompt"].replace(f"thing is {t}.", f"thing is {other}."))] + rows[1:], C.TAG),
             ([X.schedule(B)[0]] + rows[1:], C.TAG), ([dict(r0, id=r0["id"].replace("e107dv2", "e107cv2"))] + rows[1:], C.TAG)]
    for rs, tag in cases:
        f = Fake()
        with tempfile.TemporaryDirectory() as td, pytest.raises(ValueError):
            R.run(Path(td), rs, ap, bo, "14", tag, TARGETS, transport=f, **KW)
        assert f.calls == 0


def test_runner_resume_budget_and_missing():
    rows, ap, bo = frozen_subset()
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        ev, _ = R.run(d, rows, ap, bo, "14", C.TAG, TARGETS, transport=Fake(), **KW)
        assert ev["completed"] == 48
        f = Fake()
        ev, _ = R.run(d, rows, ap, bo, "14", C.TAG, TARGETS, transport=f, **KW)
        assert f.calls == 0 and "read-only" in ev["stage"]
    with tempfile.TemporaryDirectory() as td:
        f = Fake()
        ev, _ = R.run(Path(td), rows, ap, bo, "0.0001", C.TAG, TARGETS, transport=f, **KW)
        assert ev["stage"].endswith("stop") and ev["completed"] == 0 and f.calls == 0
    with tempfile.TemporaryDirectory() as td:
        ev, _ = R.run(Path(td), rows, ap, bo, "14", C.TAG, TARGETS, transport=Fake("fail"), **KW)
        assert ev["completed"] == 47 and len(ev["outstanding"]) == 1 and len(R.jl(Path(td) / "raw" / "failures.jsonl")) == 1


def test_quality_pause_reads_status_not_hits():
    rows, ap, bo = frozen_subset(24 * 9)
    with tempfile.TemporaryDirectory() as td:
        ev, _ = R.run(Path(td), rows, ap, bo, "14", C.TAG, TARGETS, transport=Fake("prose"), **KW)
        assert ev["stage"].endswith("stop") and ev["completed"] == 192 and "compliant" in ev["reason"]
    with tempfile.TemporaryDirectory() as td:  # all-miss replies are compliant: the check must not pause on accuracy
        ev, _ = R.run(Path(td), rows, ap, bo, "14", C.TAG, TARGETS, transport=Fake("allmiss", oracle=oracle_map(ROWS, TARGETS)), **KW)
        assert ev["stage"].endswith("done") and ev["completed"] == 216

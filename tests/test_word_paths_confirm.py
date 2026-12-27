"""Experiment 108 tests (offline; no request leaves the machine)."""

import tempfile
from pathlib import Path

import pytest

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as R
from spar_dynamic.word_paths_confirm import design as C
from spar_dynamic.word_paths_confirm import reference as Q
from spar_dynamic.word_paths_confirm import runner as RN
from spar_dynamic.word_paths_confirm.__main__ import Fake

B = X.bank()
FIRST = C.stage1(B)
SYN = Q.synthetic(B)
ROWS2 = Q.stage2(B, SYN)
KW = dict(sleep=lambda s: None, log=lambda s: None, b=B)


def allow(rows):
    return {r["id"]: X.digest(r) for r in rows}, {r["id"]: X.body_sha(X.request_body(r)) for r in rows}


def test_appendix_and_menus():
    Q.offline()
    assert len(C.MENUS) == 22 and not set(C.MENUS) & set(R.PILOT)
    assert C.stage1_digests(B, FIRST) == {k: C.EXPECTED[k] for k in ("bank", "stage1", "stage1_requests")}
    assert all(X.request_body(r)["temperature"] == 0 and "seed" not in X.request_body(r) for r in FIRST + ROWS2[:500])


def test_prompt_pairs_and_scoring():
    u = ("02", 1, "D")
    p, t, x = SYN[u]
    q = Q.prompts(B, "02", 1, p, t)
    assert q["I1"].replace(Q.FIRST, "") == q["T1"] and q["IW1"].replace(Q.FIRST, "") == q["W1"]
    assert q["F1"].replace(Q.A, Q.B) == q["X1"]
    row = lambda c: next(r for r in ROWS2 if (r["menu"], r["order"], r["model"], r["cond"]) == (*u, c))
    rec = lambda s, fr="stop": dict(content=s, finish_reason=fr)
    assert Q.evaluate(rec(f"{t}, {x}"), row("IW1"), B, SYN[u])[1:] == ("ok", 1)
    assert Q.evaluate(rec(f"{p}, {t}, {x}"), row("W1"), B, SYN[u])[1:] == ("format", 0)
    assert Q.evaluate(rec(x.upper() + "."), row("I1"), B, SYN[u])[1:] == ("ok", 1)
    assert Q.evaluate(rec(x, "length"), row("X1"), B, SYN[u])[1:] == ("truncated", 0)
    assert Q.evaluate(rec(", ".join(SYN[u])), row("G2"), B, SYN[u])[1:] == ("ok", 1)


def test_key_gate():
    assert C.gate(B, SYN)[0]
    assert not C.gate(B, {u: g for u, g in SYN.items() if not (u[0] == "02" and u[2] == "D")})[0]
    few = dict(list(SYN.items())[::2])
    assert not C.gate(B, few)[0]


def test_refusals_and_halt():
    rows = FIRST[:132]
    ap, bo = allow(rows)
    r0 = rows[0]
    for rs, tag in [([dict(r0, prompt=r0["prompt"] + " ")] + rows[1:], C.TAG), (rows + [rows[0]], C.TAG), (rows[1:], C.TAG),
                    (rows, "SPAR_EXP108_WORD_PATHS_CONFIRM_v1"), ([R.schedule(B, "A")[0]] + rows[1:], C.TAG)]:
        f = Fake()
        with tempfile.TemporaryDirectory() as td, pytest.raises(ValueError):
            RN.run(Path(td), rs, ap, bo, "6", tag, 1, set(ap), transport=f, **KW)
        assert f.calls == 0
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        ev, _ = RN.run(d, rows, ap, bo, "0.01", C.TAG, 1, set(ap), transport=Fake(), **KW)
        assert ev["stage"].endswith("stop") and "cap" in ev["reason"]
        with pytest.raises(RuntimeError):
            RN.run(d, rows, ap, bo, "6", C.TAG, 1, set(ap), transport=Fake(), **KW)
        ev, _ = RN.run(d, rows, ap, bo, "6", C.TAG, 1, set(ap), transport=Fake(), clear_halt="test", **KW)
        assert ev["stage"].endswith("done") and ev["completed"] == 132
        f = Fake()
        ev, _ = RN.run(d, rows, ap, bo, "6", C.TAG, 1, set(ap), transport=f, **KW)
        assert f.calls == 0 and "read-only" in ev["stage"]


def test_cap_never_above_six():
    rows = FIRST[:10]
    ap, bo = allow(rows)
    with tempfile.TemporaryDirectory() as td:
        st = RN.Store(Path(td), ap, bo, "100", transport=Fake())
        assert st.cap == C.CAP_USD


def test_stage2_quality_pause():
    gs = RN.groups(ROWS2)
    rows = [r for _, rs in gs[:9] for r in rs]
    ap, bo = allow(rows)
    with tempfile.TemporaryDirectory() as td:
        ev, _ = RN.run(Path(td), rows, ap, bo, "6", C.TAG, 2, set(ap), targets=SYN, transport=Fake("prose"), **KW)
        assert ev["stage"].endswith("stop") and ev["completed"] == sum(len(rs) for _, rs in gs[:8]) and "quality" in ev["reason"]

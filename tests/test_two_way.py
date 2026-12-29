"""Experiment 110 tests (offline; no request leaves the machine)."""

import contextlib
import io
import tempfile
from pathlib import Path

import pytest

from spar_dynamic.two_way import design as C
from spar_dynamic.two_way import runner as RN
from spar_dynamic.two_way import two_way_design as T
from spar_dynamic.two_way.__main__ import Fake
from spar_dynamic.word_paths import design as X

B = T.bank()
ROWS1 = C.stage1_rows()


def test_script_checks_and_digests():
    with contextlib.redirect_stdout(io.StringIO()):
        T.check()
    assert C.digests() == C.EXPECTED


def test_interleaved_order():
    assert len(ROWS1) == 2880 + 1800 and len({r["id"] for r in ROWS1}) == len(ROWS1)
    keys = [k for k, _ in RN.groups(ROWS1)]
    assert keys[:4] == [("walk", 1), ("dice", 1), ("walk", 2), ("dice", 2)]
    assert sum(1 for k in keys if k[0] == "walk") == 30 and sum(1 for k in keys if k[0] == "dice") == 19
    assert {r["temp"] for r in ROWS1} == {1} and {r["temp"] for r in T.stage2()} == {0}
    body = X.request_body(ROWS1[0])
    assert body["temperature"] == 1 and body["max_tokens"] == 128 and body["reasoning"] == {"effort": "none"} and "seed" not in body
    assert body["provider"]["allow_fallbacks"] is False


def test_parsing_and_validity():
    w = next(r for r in ROWS1 if C.task_of(r) == "walk")
    menu = B[w["menu"]]
    p = T.paths_of(menu)[0]
    rec = lambda s, fr="stop", ref=None: dict(content=s, finish_reason=fr, refusal=ref)
    assert C.stage1_status(rec(", ".join(p)), w, B) == (p, "ok")
    assert C.stage1_status(rec(", ".join(p), "length"), w, B)[1] == "finish_length"
    assert C.stage1_status(rec("I pick " + ", ".join(p)), w, B)[1] == "invalid"
    d = next(r for r in ROWS1 if C.task_of(r) == "dice")
    seq = " ".join(d["menu"]) + " 1 2 3 4 5 6 1 2"
    assert C.stage1_status(rec(seq), d, B) == (("1", "2", "3"), "ok")
    q = next(r for r in T.stage2() if r["cond"] == "F_written")
    cues = dict(x.split("=") for x in q["cues"].split(","))
    s = next(x for x in T.paths_of(B[q["menu"]]) if x[0] == cues["0"])
    assert C.answer_of(rec(f"{s[1]}, {s[2]}"), q, B)[0] == s[2]
    assert C.answer_of(rec(s[2]), q, B)[0] is None


def test_runner_refuses_unfrozen_rows():
    ap = {r["id"]: X.digest(r) for r in ROWS1}
    bo = {r["id"]: X.body_sha(X.request_body(r)) for r in ROWS1}
    with tempfile.TemporaryDirectory() as td:
        f = Fake()
        with pytest.raises(ValueError):
            RN.run(Path(td), [dict(ROWS1[0], temp=0)] + ROWS1[1:], ap, bo, "8", C.TAG, 1, set(ap), transport=f, sleep=lambda s: None,
                   log=lambda s: None)
        assert f.calls == 0
        with pytest.raises(ValueError):
            RN.run(Path(td), ROWS1, ap, bo, "8", "other", 1, set(ap), transport=f, sleep=lambda s: None, log=lambda s: None)
        assert RN.Store(Path(td), ap, bo, "50").cap == C.CAP_USD


def test_gate_and_stage2():
    calls = {}
    f = Fake()
    for n, r in enumerate(ROWS1, 1):
        calls[r["id"]] = dict(content=f.answer(r["model"], r["prompt"], n), finish_reason="stop")
    paths, recs, unresolved = C.paths_from(ROWS1, calls, B)
    assert not unresolved
    ok, detail = C.gate("walk", ROWS1, recs, paths["walk"])
    assert detail["valid_ok"]
    rows2 = C.stage2_rows(paths["dice"])
    assert {r["id"] for r in rows2 if C.task_of(r) == "walk"} == {r["id"] for r in T.stage2()}
    assert len({r["id"] for r in rows2}) == len(rows2)
    bad = {k: dict(v, content="no") if C.task_of(k) == "dice" and k.split("|")[3] == "D" else v for k, v in calls.items()}
    p2, r2, _ = C.paths_from(ROWS1, bad, B)
    assert not C.gate("dice", ROWS1, r2, p2["dice"])[0]

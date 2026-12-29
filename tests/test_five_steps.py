"""Experiment 111 tests (offline; no request leaves the machine)."""

import contextlib
import hashlib
import io
import tempfile
from pathlib import Path

import pytest

from spar_dynamic.five_steps import analysis as A
from spar_dynamic.five_steps import design as C
from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.five_steps import runner as RN
from spar_dynamic.five_steps.__main__ import Fake, oracle
from spar_dynamic.word_paths import design as X

ROWS1 = C.stage1_rows()


def test_script_bytes_checks_and_digest():
    p = C.REPO / "src" / "spar_dynamic" / "five_steps" / "five_step_design.py"
    assert hashlib.sha256(p.read_bytes()).hexdigest() == C.SCRIPT_SHA256
    with contextlib.redirect_stdout(io.StringIO()):
        F.check()
    assert C.digests() == C.EXPECTED


def test_schedule_and_bodies():
    assert len(ROWS1) == 4320 and len({r["id"] for r in ROWS1}) == 4320 and all(r["id"].startswith(C.PREFIX) for r in ROWS1)
    keys = [k for k, _ in RN.groups(ROWS1)]
    assert keys == list(range(1, 46))
    assert {r["temp"] for r in ROWS1} == {1}
    body = X.request_body(ROWS1[0])
    assert body["temperature"] == 1 and body["max_tokens"] == 128 and body["reasoning"] == {"effort": "none"} and "seed" not in body
    assert body["provider"]["allow_fallbacks"] is False and body["provider"]["only"] == [X.ROUTES[ROWS1[0]["model"]]["endpoint"]]
    assert len(body["messages"]) == 1 and body["messages"][0]["role"] == "user"
    r2 = C.stage2_rows({("places", "bakery-market", "K"): [("bakery", "museum", "park", "library", "market")]})
    assert {r["temp"] for r in r2} == {0} and len(r2) == 3 * 6
    # the probe quotes the exact Stage 1 prompt
    s1 = next(r for r in ROWS1 if r["task"] == "places" and r["ends"] == "bakery-market")
    assert all(s1["prompt"] in r["prompt"] for r in r2)
    assert A.leakage(r2) == 0


def test_parsing_and_validity():
    r = next(x for x in ROWS1 if x["task"] == "places" and x["ends"] == "bakery-market")
    ok = dict(finish_reason="stop", content="Bakery, museum, park, library, market")
    assert C.stage1_status(ok, r) == (("bakery", "museum", "park", "library", "market"), "ok")
    assert C.stage1_status(dict(ok, finish_reason="length"), r)[1] == "finish_length"
    assert C.stage1_status(dict(ok, refusal="no"), r)[1] == "refusal"
    assert C.stage1_status(dict(ok, content="bakery, park, market"), r)[1] == "invalid_count_3"
    assert C.stage1_status(dict(ok, content="bakery, park, zoo, park, market"), r)[1] == "invalid_option"
    assert C.stage1_status(dict(ok, content="park, park, park, park, market"), r)[1] == "invalid_endpoints"
    assert C.stage1_status(None, r)[1] == "unresolved"
    q = dict(task="dice", cond="F_written")
    assert C.answer_of(dict(finish_reason="stop", content="6, 2"), q) == (("6", "2"), "ok")
    assert C.answer_of(dict(finish_reason="stop", content="2"), q) == (None, "invalid")


def test_gate_and_analysis_on_fake():
    calls = {}
    f = Fake()
    for r in ROWS1:
        js = f.post(X.request_body(r))[1]
        calls[r["id"]] = dict(content=js["choices"][0]["message"]["content"], finish_reason="stop")
    paths, recs, un = C.paths_from(ROWS1, calls)
    assert not un and C.gate(ROWS1, recs)[0]
    rows2 = C.stage2_rows(paths)
    assert len({(r["task"], r["ends"], r["cond"], r["cues"]) for r in rows2}) * 3 == len(rows2) <= 20736
    ans = {}
    for r in rows2:
        js = f.post(X.request_body(r))[1]
        ans[r["task"], r["ends"], r["model"], r["cond"], r["cues"]] = F.parse_answer(js["choices"][0]["message"]["content"], r["task"], r["cond"])
    sc = F.score(paths, ans)
    rc = A.recount(paths, ans)
    for x in sc:
        v = rc[x["task"], x["ends"], x["model"], x["dir"]]
        for k in ("shown", "hidden", "written", "peer_hidden", "redo", "hidden_paired"):
            assert (x[k] is None and v[k] is None) or abs(x[k] - v[k]) < 1e-12
    assert A.est(sc, "dice", "F", "redo - hidden") is not None
    assert A.model_minus_model(sc, "places", "B", "hidden", "D", "G")[3] == 36
    # validity fails if one cell drops below 90%
    bad = dict(calls)
    for r in ROWS1:
        if r["task"] == "dice" and r["model"] == "K" and r["rep"] <= 3:
            bad[r["id"]] = dict(content="I would roll", finish_reason="stop")
    assert not C.gate(ROWS1, C.paths_from(ROWS1, bad)[1])[0]
    # oracle properties used by the dry run
    o = oracle(rows2, paths, "mode")
    ans2 = {(r["task"], r["ends"], r["model"], r["cond"], r["cues"]): F.parse_answer(o[r["model"], r["prompt"]], r["task"], r["cond"]) for r in rows2}
    assert all(x["shown"] >= x["hidden"] - 1e-12 and abs(x["written"] - x["hidden"]) < 1e-12 for x in F.score(paths, ans2))


def test_guard_and_cap_clamp():
    ap = {r["id"]: X.digest(r) for r in ROWS1}
    bo = {r["id"]: X.body_sha(X.request_body(r)) for r in ROWS1}
    with pytest.raises(ValueError):
        RN.guard(dict(ROWS1[0], temp=0), ap)
    with pytest.raises(ValueError):
        RN.preflight(ROWS1[1:], ap, bo, C.TAG)
    with pytest.raises(ValueError):
        RN.preflight(ROWS1, ap, bo, "other")
    with tempfile.TemporaryDirectory() as d:
        assert RN.Store(Path(d), ap, bo, "50").cap == C.CAP_USD == 16

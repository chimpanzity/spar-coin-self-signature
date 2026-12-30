"""Experiment 114 tests (offline; no request leaves the machine)."""

import tempfile
from collections import Counter
from pathlib import Path

import pytest

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.five_steps_reasoning import analysis as A
from spar_dynamic.five_steps_reasoning import design as C
from spar_dynamic.five_steps_reasoning import runner as RN
from spar_dynamic.word_paths import design as X

ALL = dict(L={m: 32768 for m in C.MODELS}, eligible=[f"{m}|{t}" for m in C.MODELS for t in C.TASKS])


def test_handoff_parser_table():
    table = [("2", "dice", "2", "2"), ("Roll 4: 2", "dice", "2", None), ("harbor", "places", "harbor", "harbor"),
             ("Period 4: harbor", "places", "harbor", None), ("Roll 3: 2", "dice", None, None), ("Roll 4: 2 or 5", "dice", None, None),
             ("Period 3: museum; Period 4: harbor", "places", None, None)]
    for content, t, tol, st in table:
        assert C.tolerant(content, t)[0] == tol and C.strict(content, t) == st
    assert C.tolerant("  period 4 :  Harbor \n", "places") == ("harbor", True)
    assert C.tolerant("Roll 4: 7", "dice") == (None, False) and C.tolerant("Period 4: harbor", "dice") == (None, False)   # wrong task label
    assert C.tolerant("Roll 4: 2 because it fits", "dice") == (None, False) and C.tolerant("I think Roll 4: 2", "dice") == (None, False)
    assert C.tolerant("Roll 4: 2\nRoll 4: 3", "dice") == (None, False) and C.tolerant(None, "dice") == (None, False)


def test_status_separates_reasoning_and_finish():
    row = dict(task="dice")
    ok = dict(finish_reason="stop", content="Roll 4: 5", reasoning="roll 3 is 2 so roll 4 is 6")
    s = C.status(ok, row)
    assert s["tol"] == "5" and s["strict"] is None and s["rescued"]
    assert C.status(dict(finish_reason="length", content="5"), row)["tol_status"] == "finish_length"
    assert C.status(dict(finish_reason="stop", content="   "), row)["tol_status"] == "empty"
    assert C.status(dict(finish_reason="stop", content="5", refusal="no"), row)["tol_status"] == "refusal"
    assert C.status(dict(finish_reason="stop", content=""), row)["tol_status"] == "empty"
    assert C.status(None, row)["tol_status"] == "unresolved" and C.status(dict(missing=True), row)["tol_status"] == "unresolved"


def test_rows_bodies_and_pairs():
    src = C.source_bodies()
    assert len(src) == 771
    rows = C.main_rows(ALL)
    assert len(rows) == 1542 and Counter(r["task"] for r in rows) == {"dice": 600, "places": 942}
    assert all(r["task"] == "dice" for r in rows[:600])
    assert len({r["id"] for r in rows}) == 1542
    for i in range(0, len(rows), 2):
        a, b = rows[i], rows[i + 1]
        assert a["source_id"] == b["source_id"] and a["block"] == b["block"] and {a["arm"], b["arm"]} == set(C.ARMS)
        ba, bb = C.body_of(a, src), C.body_of(b, src)
        assert {k for k in ba if ba[k] != bb[k]} == {"reasoning"}
        o = src[a["source_id"]]
        assert {k for k in set(ba) | set(o) if ba.get(k) != o.get(k)} <= {"reasoning", "max_tokens"}
        assert ba["messages"] == o["messages"] and ba["temperature"] == 0 and "seed" not in ba and ba["provider"]["allow_fallbacks"] is False
    sm = C.smoke_rows()
    assert len(sm) == 72 and len({(r["task"], r["ends"]) for r in sm}) == 12 and all(r["id"].split("|")[1].startswith("smoke1") for r in sm)
    assert not {r["id"] for r in sm} & {r["id"] for r in rows}
    red = dict(L={m: 32768 for m in C.MODELS}, eligible=["D|dice", "G|dice", "K|dice", "D|places"])
    assert Counter(r["task"] for r in C.main_rows(red)) == {"dice": 600, "places": 314}


def test_historical_reproduction_and_kimi_labels():
    a = C.archive()
    paths, hist = C.ref_paths(a), C.historical(a)
    rh = A.recs_for(paths, A.hist_answers(hist, "strict"), hist, set(C.MODELS))
    assert round(100 * A.est(rh, "dice", "hidden")[0], 1) == 21.1 and round(100 * A.est(rh, "places", "hidden")[0], 1) == 28.8
    assert round(100 * A.est(rh, "dice", "redo")[0], 1) == 71.7 and round(100 * A.est(rh, "places", "redo")[0], 1) == 55.9
    resc = Counter(f"{k[3]}|{k[0]}" for k, raw in hist["H"].items() if raw is not None and C.tolerant(raw, k[0])[1])
    assert resc["K|dice"] == 9


def test_worst_case_and_cap_clamp():
    assert float(C.worst_call_usd(dict(model="K", L=32768))) == pytest.approx((1000 * 3 + 32768 * 15) / 1e6)
    with tempfile.TemporaryDirectory() as d:
        assert RN.Store(Path(d), "smoke", {}, {}, "500").cap == C.CAP_USD == 60


def test_billing_anomaly_uses_row_ceiling():
    row = dict(model="D", L=32768)
    assert RN.billing_anomaly(row, dict(completion_tokens=30000, prompt_tokens=200, cost=None)) is None
    assert "exceed max_tokens" in RN.billing_anomaly(dict(model="D", L=128), dict(completion_tokens=300, prompt_tokens=200, cost=None))


def test_guard_refuses_changed_rows():
    rows = C.main_rows(ALL)[:4]
    ap = {r["id"]: X.digest(r) for r in rows}
    with pytest.raises(ValueError):
        RN.guard(dict(rows[0], L=8192), ap)
    with pytest.raises(ValueError):
        RN.guard(dict(rows[0], arm="high" if rows[0]["arm"] == "off" else "off"), ap)
    RN.guard(rows[0], ap)


def test_trace_coder():
    assert C.code_trace("Roll 3 would be 6, then roll 4 is 2.", "dice", "2", "3", "5")[0] == "enumerated"
    assert C.code_trace("The sequence 2, 3, 6, 1, 5 looks natural so roll 4 = 1", "dice", "2", "3", "5") == ("enumerated", ["6"])
    assert C.code_trace("For roll 4 I usually pick 4.", "dice", "2", "3", "5")[0] == "jumped"
    assert C.code_trace("Roll 3 is 1 or maybe roll 3 is 6; roll 4...", "dice", "2", "3", "5")[0] == "other"
    assert C.code_trace("", "dice", "2", "3", "5")[0] == "other"
    assert C.code_trace("Period 3 would be the park, then period 4 the market.", "places", "bakery", "museum", "harbor") == ("enumerated", ["park"])


def test_unparseable_body_is_a_transport_failure_not_a_halt():
    import json as _json
    rows = C.main_rows(ALL)[:2]
    ap = {r["id"]: X.digest(r) for r in rows}
    src = C.source_bodies()
    bo = {r["id"]: X.body_sha(C.body_of(r, src)) for r in rows}

    class Bad:
        n = 0

        def post(self, b):
            Bad.n += 1
            if Bad.n == 1:
                raise _json.JSONDecodeError("Expecting value", " " * 209, 209)
            m = next(k for k, v in X.ROUTES.items() if v["model"] == b["model"])
            return 200, {"id": f"gen-{Bad.n}", "model": X.ROUTES[m]["model"], "provider": X.ROUTES[m]["provider_name"],
                         "choices": [{"message": {"content": "4", "reasoning": "x" if b["reasoning"]["effort"] == "high" else None}, "finish_reason": "stop"}],
                         "usage": {"prompt_tokens": 100, "completion_tokens": 5, "cost": 0.00001,
                                   "completion_tokens_details": {"reasoning_tokens": 4 if b["reasoning"]["effort"] == "high" else 0}}}
    with tempfile.TemporaryDirectory() as d:
        ev, st = RN.run(Path(d), "main", rows, ap, bo, "60", C.TAG, set(ap), "t", transport=Bad(), sleep=lambda s: None, log=lambda s: None, workers=1)
        assert ev["completed"] == 2 and "reason" not in ev
        led = RN.jl(Path(d) / "raw" / "main" / "ledger.jsonl")
        assert any(x["outcome"] == "attempt_billing_unknown" for x in led)

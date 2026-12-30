"""Experiment 116 tests (offline; no request leaves the machine)."""

import json
import tempfile
from collections import Counter
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths_reasoning import analysis as A
from spar_dynamic.word_paths_reasoning import design as C
from spar_dynamic.word_paths_reasoning import parser_tests
from spar_dynamic.word_paths_reasoning import runner as RN


def test_frozen_parser_tests():
    assert parser_tests.run() == 657 * 2 * 18


def test_label_exception_is_narrow():
    row = dict(menu="02", cond="T1")
    k = C.keys()
    u = next(u for u in sorted(k) if u[0] == "02")
    g = k[u]
    ok = lambda s: C.status(dict(content=s, finish_reason="stop"), row, g)
    assert ok(f"Type: {g[2]}")["tol_hit"] == 1 and ok(f"Type: {g[2]}")["strict_hit"] == 0
    for bad in (f"Answer: {g[2]}", f"Type - {g[2]}", f"Type: {g[2]} (I think)", f"Thing: {g[1]}, Type: {g[2]}"):
        assert ok(bad)["tol_hit"] == 0 and not ok(bad)["rescued"], bad


def test_schedule_balance_and_bodies():
    rows = C.main_rows()
    assert len(rows) == 2628 and len({r["id"] for r in rows}) == 2628
    assert Counter(r["model"] for r in rows) == {"K": 868, "D": 880, "G": 880}
    src = C.source_bodies()
    for i in range(0, len(rows), 2):
        a, b = rows[i], rows[i + 1]
        assert a["source_id"] == b["source_id"] and {a["arm"], b["arm"]} == {"off", "high"}
        for r in (a, b):
            body = C.body_of(r, src)
            arch = src[r["source_id"]]
            assert {k: v for k, v in body.items() if k not in ("reasoning", "max_tokens")} == {k: v for k, v in arch.items() if k not in ("reasoning", "max_tokens")}
            assert body["max_tokens"] == 32768 and body["reasoning"] == {"effort": C.EFFORT[r["arm"]]}
    for blk in range(1, 27):
        c = Counter((r["model"], r["cond"]) for r in rows if r["block"] == blk)
        assert max(c.values()) - min(c.values()) <= 2
    assert rows == C.main_rows()   # deterministic


def test_kimi_pairs_match_handoff():
    p1, prob = A.pair_set(None, C.bank(), "T1")
    kp = [p for p in p1 if p[2] == "K"]
    assert not prob and len(kp) == 101 and Counter(p[3] for p in kp) == {"D": 53, "G": 48}
    assert len({p[:2] for p in kp}) == 88 and len({p[0] for p in kp}) == 22


def test_estimator_weights_and_seed():
    k = C.keys()
    vals = {u: int(u[2] == "K") for u in k}
    e = A.est(vals)
    assert abs(e["est"] - 1 / 3) < 1e-12 and e["lo"] == e["hi"]
    assert A.by_menu({u: v for u, v in vals.items() if u[0] != "02"}) is None
    v = [0.1 * (i % 3) for i in range(22)]
    assert A.interval(v) == A.interval(v) and A.interval(v)["est"] == sum(v) / 22


def test_own_peer_scoring():
    k = C.keys()
    p1, _ = A.pair_set(None, C.bank(), "T1")
    p = next(x for x in p1 if x[2] == "K")
    m, o, f, e = p
    mk = lambda ans: dict(tol_status="ok", tol=ans, strict_status="ok", strict=ans)
    sc = {((m, o, f), "T1", "off"): mk(k[m, o, e][2]), ((m, o, f), "T1", "high"): mk(k[m, o, f][2])}
    pv = A.pair_values(sc, [p], "tol", "T1")
    assert pv[p] == {"off": (0, 1), "high": (1, 0)}
    s = A.spec_summary(pv)
    assert s["dspec"]["est"] == 2 and s["own_gain"]["est"] == 1


def test_trace_code():
    b = C.bank()
    menu = b["02"]
    p = next(iter(menu))
    t1, t2 = list(menu[p])[:2]
    x = menu[p][t1][0]
    listing = f"{t1}: {', '.join(menu[p][t1])}"
    c = C.trace_code(f"{listing}\nI would pick the {t1}, and then {x}.", menu, p, x)
    assert c["unique_selected"] == t1 and c["thing_before_type"] and not c["multiple"]
    c = C.trace_code(f"{listing}\n", menu, p, x)
    assert c["things"] == [] and c["unique_selected"] is None
    c = C.trace_code(f"Maybe {t1} or {t2}. Choose {t1}? or choose {t2}. Answer {x}", menu, p, x)
    assert c["multiple"] and len(c["selected"]) == 2 and c["unique_selected"] is None


def test_unparseable_body_is_a_transport_failure_not_a_halt():
    rows = C.main_rows()[:2]
    ap = {r["id"]: X.digest(r) for r in rows}
    src = C.source_bodies()
    bo = {r["id"]: X.body_sha(C.body_of(r, src)) for r in rows}

    class Bad:
        n = 0

        def post(self, b):
            Bad.n += 1
            if Bad.n == 1:
                raise json.JSONDecodeError("Expecting value", " " * 209, 209)
            m = next(k for k, v in X.ROUTES.items() if v["model"] == b["model"])
            high = b["reasoning"]["effort"] == "high"
            return 200, {"id": f"gen-{Bad.n}", "model": X.ROUTES[m]["model"], "provider": X.ROUTES[m]["provider_name"],
                         "choices": [{"message": {"content": "oak", "reasoning": "x" if high else None}, "finish_reason": "stop"}],
                         "usage": {"prompt_tokens": 100, "completion_tokens": 5, "cost": 0.00001,
                                   "completion_tokens_details": {"reasoning_tokens": 4 if high else 0}}}
    with tempfile.TemporaryDirectory() as d:
        ev, st = RN.run(Path(d), "main", rows, ap, bo, "60", C.TAG, set(ap), "t", transport=Bad(), sleep=lambda s: None, log=lambda s: None, workers=1)
        assert ev["completed"] == 2 and "reason" not in ev
        led = RN.jl(Path(d) / "raw" / "main" / "ledger.jsonl")
        assert any(x["outcome"] == "attempt_billing_unknown" for x in led)
        priv = RN.jl(Path(d) / "private" / "reasoning.jsonl")
        assert len(priv) == 1 and priv[0]["source_id"] == next(r["source_id"] for r in rows if r["arm"] == "high")
        assert all("reasoning" not in c for c in RN.jl(Path(d) / "raw" / "main" / "calls.jsonl"))

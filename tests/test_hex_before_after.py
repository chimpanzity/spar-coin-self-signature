"""Exp119: frozen script, rows, request bodies and the gate (no model calls)."""
from spar_dynamic.hex_before_after import design as D
from spar_dynamic.hex_before_after.__main__ import hex_check


def test_frozen_script_and_rows():
    assert D.sha_file(D.HEX_PATH) == D.HEX_SHA
    ok, out = hex_check(D.EXP)
    assert ok, out
    rows = D.run_rows()
    assert len(rows) == 3600 and len({r["id"] for r in rows}) == 3600


def test_bodies():
    for r in D.run_rows()[:300]:
        b = D.body_of(r)
        ep = D.ROUTES[r["model"]]["endpoint"]
        assert b["temperature"] == 1 and b["max_tokens"] == 32 and b["reasoning"] == {"effort": "none"} and b["usage"] == {"include": True}
        assert b["provider"] == dict(order=[ep], only=[ep], allow_fallbacks=False, require_parameters=True)
        assert b["messages"] == [{"role": "user", "content": r["prompt"]}] and "seed" not in b and "tools" not in b


def test_gate_and_parse():
    rows = D.run_rows()
    assert [r["kind"] for r in rows[:31]] == ["gate"] * 30 + ["main"] and {r["block"] for r in rows[:30]} == {1}
    r = rows[0]
    w = D.winners()[r["menu"]]
    name = D.hex_module().name
    assert D.parse(name(w[0]), r) == 0 and D.parse(f"**{name(w[1])}.**", r) == 1 and D.parse("I pick " + name(w[0]), r) is None

"""Exp120: frozen script, Stage 1 rows, request bodies (no model calls)."""
from spar_dynamic.hex_habit_first import design as D
from spar_dynamic.hex_habit_first.__main__ import marked, script


def test_script_and_rows():
    assert D.sha_file(D.HEX_PATH) == D.HEX_SHA
    rc, out, _ = script(D.EXP, "check")
    assert rc == 0 and "9/9 passed" in out and D.ROWS1_SHA in out
    rows = D.run_rows(D.EXP / "rows1.jsonl", "s1", D.ROWS1_SHA)
    assert len(rows) == 1800 and [r["kind"] for r in rows[:31]] == ["gate"] * 30 + ["stage1"]


def test_bodies_and_parse():
    rows = D.run_rows(D.EXP / "rows1.jsonl", "s1", D.ROWS1_SHA)
    for r in rows[:200]:
        b = D.body_of(r)
        ep = D.ROUTES[r["model"]]["endpoint"]
        assert b["temperature"] == 1 and b["max_tokens"] == 64 and b["reasoning"] == {"effort": "none"} and "seed" not in b
        assert b["provider"] == dict(order=[ep], only=[ep], allow_fallbacks=False, require_parameters=True)
        w = marked(r["prompt"])
        assert [D.parse(c, r) for c in w] == [0, 1] and D.parse("A9", r) is None

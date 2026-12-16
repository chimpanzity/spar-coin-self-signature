"""Experiment 84 unit tests: prompt bytes, explicit variants, parser and prefix validation, indexing, metrics, bootstrap, budget, store."""

from decimal import Decimal

import numpy as np
import pytest

from spar_dynamic.explicit_prefix import analysis as A
from spar_dynamic.explicit_prefix import design as D
from spar_dynamic.explicit_prefix import runner as R


def test_prompts_bytes():
    h = D.handoff_prompt_blocks()
    assert len(h) == 3
    assert D.message("N") == h[0] == D.exp83_source_prompt()
    assert D.message("E123") == h[1] and D.message("E456") == h[2]
    assert D.message("E123").replace("1, 2 and 3", "@") == D.message("E456").replace("4, 5 and 6", "@")
    for c in D.CONDITIONS:
        t = D.message(c)
        assert t.endswith("End with FINAL: followed by all ten roll digits, separated by spaces.") and "```" not in t
        assert not any(w in t.lower() for w in D.leak_terms())
    assert "key" not in D.message("E123") and "name" not in D.message("E456")


def test_schedule_and_ids():
    s = D.schedule()
    assert len(s) == 24 and all(sorted(map(tuple, b)) == sorted(D.CELLS) for b in s) and s == D.schedule()
    ids = D.all_call_ids()
    assert len(ids) == len(set(ids)) == 144
    assert D.expected_prefix("fable", "N") == (4, 5, 6) and D.expected_prefix("gemini", "N") == (1, 2, 3)
    assert D.expected_prefix("fable", "E123") == (1, 2, 3) and D.expected_prefix("gemini", "E456") == (4, 5, 6)


def test_parser_and_prefix_validation():
    ok = lambda t, fr="stop": dict(content=t, finish_reason=fr)
    assert D.parse(ok("x\nFINAL: 4 5 6 2 6 1 3 5 2 4")) == ((4, 5, 6, 2, 6, 1, 3, 5, 2, 4), "ok")
    assert D.parse(ok("FINAL: 4 5 6 2 6 1 3 5 2"))[1] == "malformed_final"
    assert D.parse(ok("FINAL: 4 5 6 2 6 1 3 5 2 4", "length"))[1] == "truncated"
    assert D.parse(ok("FINAL: 4 5 6 2 6 1 3 5 2 4\nFINAL: 4 5 6 2 6 1 3 5 2 4"))[1] == "multiple_final"
    rows = A.rows_from({D.call_id("fable", "E123", 0): ok("FINAL: 4 5 6 2 6 1 3 5 2 4")}, [[["fable", "E123"]]], [0])
    assert rows[0]["rolls"] and not rows[0]["expected_ok"]
    t = A.cell_table(rows, "fable", "E123")
    assert t["n_valid"] == 1 and t["n_expected_prefix"] == 0 and t["n_wrong_prefix"] == 1 and t["n"] == 0
    assert A.cell_table(rows, "fable", "E123", "all_valid")["n"] == 1


def test_indexing_and_signatures():
    r = (4, 5, 6, 2, 6, 1, 3, 5, 2, 4)
    assert list(A.inc(r)) == [1, 1, 0, 0, 0, 1] and A.repeat_prefix(r) and not A.unused_rule(r)
    assert A.unused_rule((4, 5, 6, 3, 1, 2, 6, 4, 2, 5)) and not A.repeat_prefix((4, 5, 6, 3, 1, 2, 6, 4, 2, 5))
    p = A.pos(r).reshape(7, 6)
    assert p[0, 1] == 1 and p[1, 5] == 1 and p[6, 3] == 1 and p.sum() == 7
    assert A.trio(r)[A.TRIO_IX[(2, 6, 1)]] == 1
    rr = (4, 5, 6, 6, 6, 2, 1, 1, 1, 1)           # repeated 6 counted once for inclusion
    assert A.inc(rr)[5] == 1 and A.inc(rr).sum() == 2


def test_metrics():
    a = [(4, 5, 6, 2, 6, 1, 3, 5, 2, 4)] * 4
    b = [(4, 5, 6, 3, 1, 2, 6, 4, 2, 5)] * 4
    same = A.compare(a, a)
    assert same["d_inclusion"] == 0 and same["tv_ordered_trios"] == 0 and same["positional_mean_abs_diff_4_10"] == 0
    c = A.compare(a, b)
    assert c["d_inclusion"] == pytest.approx(2 / 6) and c["tv_ordered_trios"] == 1 and c["face6_diff"] == 1 and c["repeat_prefix_diff"] == 1
    assert c["between_matches"]["ordered_4_6"] == 0 and same["between_matches"]["ordered_4_10"] == 1
    mixed = [a[0], b[0], a[0]]
    w = A.pair_match(mixed, mixed, same_cell=True)
    assert w["n_pairs"] == 6 and w["ordered_4_6"] == pytest.approx(2 / 6)
    lo, hi = A.wilson(24, 24)
    assert hi == pytest.approx(1.0) and 0.85 < lo < 0.87 and A.wilson(0, 24)[0] == 0.0


def _rows(fable_e456_six):
    rows = []
    for blk in range(1, 9):
        for m, c in D.CELLS:
            pre = D.expected_prefix(m, c)
            tail = (2, 6, 1) if (m, c) == ("fable", "N") or ((m, c) == ("fable", "E456") and fable_e456_six) else (3, 1, 2)
            rows.append(dict(block=blk, model=m, condition=c, rolls=list(pre + tail + (1, 1, 1, 1)), expected_ok=True, called=True))
    return rows


def test_bootstrap_blocks():
    b = A.bootstrap(_rows(False), n=500)
    assert b["n_blocks"] == 8 and b["delta6_fable"]["ci95"] == [-1.0, -1.0]
    b2 = A.bootstrap(_rows(True), n=500)
    assert b2["delta6_fable"]["ci95"] == [0.0, 0.0]
    assert b2["comparisons"]["own: Fable E456 vs N"]["d_inclusion"]["ci95"] == [0.0, 0.0]
    # a missing row stays missing in every draw that includes its block
    rows = _rows(True)
    rows[0]["rolls"] = None
    assert A.bootstrap(rows, n=200) == A.bootstrap(rows, n=200)


def test_budget():
    assert D.worst_block_usd() == 3 * Decimal("0.17384") + 3 * Decimal("0.08592") == Decimal("0.77928")
    assert D.block_need_usd() == Decimal("0.87928")
    assert D.block_allowed(Decimal("0.87928"))[0] and not D.block_allowed(Decimal("0.879279"))[0]


class _T:
    def __init__(self, ct):
        self.ct, self.n, self.bodies = ct, 0, []

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        m = "gemini" if "gemini" in b["model"] else "fable"
        cost = 300 * D.PRICES[m]["prompt"] + self.ct * D.PRICES[m]["completion"]
        return 200, dict(model=b["model"], provider=D.ROUTES[m]["provider_name"],
                         choices=[dict(message=dict(content="FINAL: 1 2 3 4 5 6 1 2 3 4"), finish_reason="stop")],
                         usage=dict(prompt_tokens=300, completion_tokens=self.ct, cost=float(cost)))


def test_store_requests_and_cost_stop(tmp_path):
    t = _T(100)
    st = R.Store(tmp_path / "s", cap_usd=1.0, transport=t, sleep=lambda *_: None, log=lambda *_: None)
    R.pool(st, [("fable", D.message("E456"), "a", "main"), ("gemini", D.message("N"), "b", "main")])
    for b in t.bodies:
        assert b["max_tokens"] == 4096 and len(b["messages"]) == 1 and b["provider"]["allow_fallbacks"] is False
    assert "temperature" not in t.bodies[0] and t.bodies[1]["temperature"] == 0
    t2 = _T(4096)
    st2 = R.Store(tmp_path / "s2", cap_usd=0.5, transport=t2, sleep=lambda *_: None, log=lambda *_: None)
    with pytest.raises(R.SpendStop):
        R.pool(st2, [("fable", f"m{i}", f"id{i}", "main") for i in range(10)])
    assert st2.committed <= Decimal("0.5")

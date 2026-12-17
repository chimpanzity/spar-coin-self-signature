"""Experiment 95 offline tests (no network)."""

import xml.etree.ElementTree as ET
from decimal import Decimal

from spar_dynamic.roll_gap import __main__ as M
from spar_dynamic.roll_gap import analysis as A
from spar_dynamic.roll_gap import design as D


def rec(c, fin="stop"):
    return dict(content=c, finish_reason=fin)


def test_prompt_relations_and_hashes():
    assert all(D.prompts_check().values()), D.prompts_check()
    assert D.PROMPT["R"] == D.D94.S
    assert D.PROMPT["A"].endswith("Respond only with FINAL: followed by all ten positions, separated by spaces.")
    assert "5" not in D.PROMPT["A"].split("6: A F O U")[1]          # no example digits after the key


def test_parser_target_index_not_numeric_token():
    toks, code = D.parse(rec("FINAL: 4 5 6 2 6 1 _ 5 2 4"), "B")
    assert code == "ok" and toks[D.TARGET_INDEX] == 5 and toks[6] is None
    toks, code = D.parse(rec("FINAL: 4 5 6 2 6 1 _ 4 5 4"), "B")       # the eighth numeric token is 5, output position 8 is 4
    assert code == "ok" and toks[7] == 4 and [x for x in toks if x is not None][7] == 5
    toks, code = D.parse(rec("FINAL: 4 5 6 2 6 1 3 5 _ 4"), "C")
    assert code == "ok" and toks[7] == 5 and toks[8] is None
    assert D.parse(rec("FINAL: 4 5 6 2 6 1 3 5 2 4"), "A") == ([4, 5, 6, 2, 6, 1, 3, 5, 2, 4], "ok")


def test_parser_blank_rules():
    assert D.parse(rec("FINAL: 4 5 6 2 6 _ 1 5 2 4"), "B")[1] == "blank_misplaced"
    assert D.parse(rec("FINAL: 4 5 6 2 6 1 3 5 2 4"), "B")[1] == "blank_missing"
    assert D.parse(rec("FINAL: 4 5 6 2 6 1 _ 5 _ 4"), "B")[1] == "blank_misplaced"
    assert D.parse(rec("FINAL: 4 5 6 2 6 1 _ 5 2 4"), "C")[1] == "blank_misplaced"
    assert D.parse(rec("FINAL: 4 5 6 2 6 1 _ 5 2 4"), "A")[1] == "unexpected_blank"
    assert D.parse(rec("FINAL: 4 5 6 2 6 1 _ 5 2 4"), "R")[1] == "malformed_final"


def test_parser_strictness():
    ok = "FINAL: 4 5 6 2 6 1 3 5 2 4"
    assert D.parse(rec("C -> 4\n" + ok), "A")[1] == "extra_text"              # visible working forbidden in A/B/C
    assert D.parse(rec("C -> 4\n" + ok), "R")[1] == "ok"                      # allowed in R
    assert D.parse(rec(ok + "\n" + ok), "A")[1] == "multiple_final"
    assert D.parse(rec("`" + ok + "`"), "A")[1] == "extra_text"
    assert D.parse(rec("FINAL: 4 5 6 2 6 1 3 5 2"), "A")[1] == "wrong_token_count"
    assert D.parse(rec("FINAL: 4 5 6 2 6 1 3 5 2 4 1"), "A")[1] == "wrong_token_count"
    assert D.parse(rec("FINAL: 4 5 6 2 6 1 3 5 2 7"), "A")[1] == "bad_token"
    assert D.parse(rec("FINAL:  4 5 6 2 6 1 3 5 2 4"), "A")[1] == "malformed_final"
    assert D.parse(rec(ok, "length"), "A")[1] == "truncated"
    assert D.parse(rec("  " + ok + "\n"), "A")[1] == "ok"
    assert D.parse(None, "B")[1] == "missing"
    assert D.parse(rec(""), "C")[1] == "empty"


def test_schedule_and_ids():
    s = D.schedule()
    assert len(s) == 24 and all(sorted(b) == sorted(D.ARMS) for b in s) and D.schedule() == s
    ids = D.all_ids()
    assert len(ids) == 96 == len(set(ids))


def test_budget():
    assert D.worst_call_usd() == Decimal("0.17384") and D.block_need_usd() == Decimal("0.79536")


def _rows(hits):
    """hits: arm -> list of 24 values in {1, 0, None (ineligible)}."""
    rs = []
    for k in range(24):
        for a in D.ARMS:
            h = hits[a][k]
            rs.append(dict(arm=a, block=k, eligible=h is not None, format_valid=h is not None, target_is_5=bool(h) if h is not None else None))
    return rs


def test_paired_contrast_and_mcnemar():
    hits = {a: [1] * 24 for a in D.ARMS}
    hits["B"] = [0] * 6 + [1] * 18
    hits["B"][20] = None
    c = A.contrast(_rows(hits), "A", "B")
    p = c["paired"]
    assert (p["n_blocks"], p["x_only"], p["y_only"], p["both"]) == (23, 6, 0, 17)
    assert abs(p["estimate"] - 6 / 23) < 1e-12 and abs(p["exact_mcnemar_p"] - 2 / 64) < 1e-12
    assert c["marginal"]["n_x"] == 24 and c["marginal"]["n_y"] == 23
    z = A.contrast(_rows({a: [1] * 24 for a in D.ARMS}), "A", "B")
    assert z["paired"]["exact_mcnemar_p"] == 1.0 and z["paired"]["degenerate"]
    assert A.holm([0.01, 0.04, 0.03]) == [0.03, 0.06, 0.06]


def test_dry_ok_interrupt_and_malformed():
    for fx in ("ok", "interrupt"):
        d, t, st, res, pf = M.dry(fx)
        assert st["events"][-1]["stage"] == "done" and res["complete"] and res["checks_passed"] == res["checks_total"]
        ET.fromstring((d / "results" / "roll8_by_arm.svg").read_text(encoding="utf-8"))
    d, t, st, res, pf = M.dry("malformed")
    assert not res["complete"] and res["contrasts"]["A-B"]["paired"]["n_blocks"] == 19

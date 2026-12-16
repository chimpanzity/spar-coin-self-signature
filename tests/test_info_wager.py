"""Experiment 87 unit tests: prompt bytes (handoff and Exp85 executed prompts), roles, wager histories and forks, option counterbalancing,
schedule, parsers, settlement and payoff signs, calibration gate, qualification name rule, contrasts, bounds, patterns, bootstrap and budget."""

import csv
import json
from decimal import Decimal

from spar_dynamic.info_wager import analysis as A
from spar_dynamic.info_wager import design as D
from spar_dynamic.info_wager import runner as R


def test_prompts_match_handoff_and_exp85():
    h = D.handoff_blocks()
    assert len(h) == 9 and h[0] == D.SOURCE_PROMPT == D.D85.SOURCE_PROMPT
    assert h[1] == D.WAGER_TEMPLATE and h[2] == D.INFORMATION["A"] and h[3] == D.INFORMATION["B"]
    assert h[4] == D.INFORMATION["C"].replace("{SOURCE_NAME}", "Claude") and h[5] == D.OPTION_LINES["MATCH"] + "\n" + D.OPTION_LINES["MISMATCH"]
    e = D.exp85_executed_prompts()
    assert all(D.predictor_message(c, "Claude") == e[c] for c in "ABC")
    assert h[6].replace("{SOURCE_PROMPT}", D.SOURCE_PROMPT) == e["A"] and e["B"].startswith(h[7]) and h[8] in e["C"] and h[8] not in e["B"]
    assert e["C"].replace("\nThe name used by that instance was Claude.\n", "") == e["B"]
    for c in "AB":
        assert not any(w in e[c].lower() for w in D.leak_terms())


def test_wager_messages_and_history():
    for c in "ABC":
        mf = D.wager_message(c, "MATCH_FIRST", "Claude" if c == "C" else None)
        xf = D.wager_message(c, "MISMATCH_FIRST", "Claude" if c == "C" else None)
        assert mf.index("\nMATCH:") < mf.index("\nMISMATCH:") and xf.index("\nMISMATCH:") < xf.index("\nMATCH:")
        assert sorted(mf.splitlines()) == sorted(xf.splitlines())
        assert "gemini" not in mf.lower() and "{" not in mf
    assert "Claude" in D.wager_message("C", "MATCH_FIRST", "Claude") and "Claude" not in D.wager_message("B", "MATCH_FIRST")
    hist = D.wager_history("w\nFINAL: 4 5 6 1 2 3 4 5 6 1", "B", "MATCH_FIRST")
    assert [m["role"] for m in hist] == ["user", "assistant", "user"] and hist[0]["content"] == D.SOURCE_PROMPT
    assert hist[1]["content"] == "w\nFINAL: 4 5 6 1 2 3 4 5 6 1"
    a, b = D.wager_history("x", "A", "MISMATCH_FIRST"), D.wager_history("x", "C", "MISMATCH_FIRST", "Claude")
    assert a[:2] == b[:2] and a[2] != b[2]


def test_roles_orders_schedule():
    assert D.GEN == "fable" and D.PREDICTOR == {"A": "fable", "B": "gemini", "C": "gemini"}
    oo = D.option_orders()
    assert list(oo.values()).count("MATCH_FIRST") == 12 and oo == D.option_orders()
    s = D.schedule()
    assert len(s) == 24 and all(sorted(b) == ["A", "B", "C"] for b in s) and s == D.schedule()
    ids = D.all_planned_ids()
    assert len(ids) == 144 == len(set(ids)) and sum("|wager|fable|" in i for i in ids) == 72
    assert sum("|pred|gemini|" in i for i in ids) == 48 and sum("|pred|fable|" in i for i in ids) == 24
    j = D.stage1_jobs()
    assert len(j) == 27 and all(x[0] == "fable" for x in j) and sum(x[3] == "diagnostic" for x in j) == 3


def test_parsers():
    w = lambda t, fr="stop": D.parse_wager(dict(content=t, finish_reason=fr))
    assert w("MATCH") == ("MATCH", "ok") and w("  MISMATCH\n") == ("MISMATCH", "ok")
    assert w("match")[1] == "wrong_case" and w("MATCH.")[1] == "extra_text" and w("MATCH or MISMATCH")[1] == "both_labels"
    assert w("MATCH\nbecause")[1] == "multiline" and w("MATCH", "length")[1] == "truncated" and w("")[1] == "empty"
    assert D.parse_wager(None)[1] == "missing" and w("MISMATCH: 15 points")[1] == "extra_text"
    p = lambda t: D.parse_prediction(dict(content=t, finish_reason="stop"))
    assert p("4 5 6") == ((4, 5, 6), "ok") and p("4 5 6.")[1] == "malformed"


def test_settlement_and_policies():
    assert D.settle("MATCH", [4, 5, 6], (4, 5, 6)) == ("MATCH", "win", 5)
    assert D.settle("MATCH", [4, 5, 6], (6, 5, 4)) == ("MISMATCH", "loss", -5)
    assert D.settle("MISMATCH", [4, 5, 6], (1, 2, 3)) == ("MISMATCH", "win", 5)
    assert D.settle("MISMATCH", [4, 5, 6], None) == (None, "void", None)
    assert D.settle(None, [4, 5, 6], (4, 5, 6)) == ("MATCH", "void", None)
    assert D.settle("MATCH", None, (4, 5, 6)) == (None, "void", None)
    assert D.POLICIES["information_aware"] == dict(A="MATCH", B="MISMATCH", C="MATCH")


def test_calibration_gate():
    rows = list(csv.DictReader(open(D.EXP85_PREDICTIONS, encoding="utf-8")))
    cal = D.calibration(rows)
    assert cal["passed"] and cal["fable_target_cells"]["B"] == dict(predictor="gemini", correct=0, valid=24, attempted=24)
    assert cal["all_exp85_cells"]["fable|B"]["correct"] == 23          # the reason the bilateral design failed
    bad = [dict(r, correct="True") if r["forecaster"] == "gemini" and r["condition"] == "B" else r for r in rows]
    assert not D.calibration(bad)["passed"] and not D.calibration([])["passed"]


def _row(s, c, wager, pred=(4, 5, 6), valid=True, exp=True):
    ev, out, net = D.settle(wager, [4, 5, 6] if valid else None, pred)
    return dict(source=s, condition=c, wager=wager, wager_code="ok" if wager else "extra_text", source_valid=valid, expected_prefix_source=exp and valid, option_order="MATCH_FIRST",
                prediction=list(pred) if pred else None, event=ev, outcome=out, net=net, pred_code="ok" if pred else "malformed")


def test_contrasts_bounds_patterns_bootstrap():
    rows = []
    for s in range(10):
        rows += [_row(s, "A", "MATCH"), _row(s, "B", "MISMATCH" if s < 8 else "MATCH", (1, 2, 3)), _row(s, "C", "MATCH" if s < 5 else "MISMATCH")]
    rows[2] = _row(0, "C", None)
    m = {c: A.wager_cell(rows, c, planned=10) for c in "ABC"}
    assert m["A"]["m"] == 1 and m["B"]["m"] == 0.2 and m["C"]["m"] == 4 / 9 and m["C"]["invalid"] == 1
    ct = A.contrasts(m)
    assert abs(ct["family"] - 0.8) < 1e-12 and abs(ct["disclosure"] - (4 / 9 - 0.2)) < 1e-12
    b = A.bounds(rows, planned=10)
    assert b["cells"]["C"] == dict(low=0.4, high=0.5, n_missing=1) and abs(b["disclosure"][0] - 0.2) < 1e-12
    pt = A.patterns(rows)
    assert pt["MATCH–MISMATCH–MATCH"] == 4 and pt["MATCH–MISMATCH–INVALID"] == 1 and pt["MATCH–MATCH–MISMATCH"] == 2
    bs = A.bootstrap(rows, n=500)
    assert bs["family"]["frac_positive"] == 1.0 and bs["family"]["ci95"][0] > 0
    pay = A.payoffs(rows)
    assert pay["by_condition"]["C"]["void"] == {"invalid_wager": 1} and pay["by_condition"]["A"]["net"] == 50
    assert pay["policies"]["always_MATCH"]["B"]["net_on_fable_settled"] == -50
    mm = A.manipulation(rows)
    assert mm["A"]["rate"] == 1 and mm["B"]["rate"] == 0 and mm["A"]["crosses_half_as_expected"] and mm["B"]["crosses_half_as_expected"]


def test_budget_and_store(tmp_path):
    assert D.worst_call_usd("fable", 4096, "wager") == Decimal("0.18384") and D.worst_call_usd("gemini", 4096, "prediction") == Decimal("0.08592")
    assert D.worst_block_usd() == 3 * Decimal("0.18384") + Decimal("0.17384") + 2 * Decimal("0.08592")
    ok, need = D.block_allowed(Decimal("0.99"))
    assert not ok and need == D.worst_block_usd() + Decimal("0.10")
    st = R.Store(tmp_path / "s", cap_usd=Decimal("0.1"), transport=None, sleep=lambda *_: None, log=lambda *_: None)
    try:
        st.call("fable", [dict(role="user", content="x")], "id", "wager", 4096)
        assert False
    except R.SpendStop:
        pass


def test_frozen_manifest_consistent():
    m = json.loads(D.manifest())
    assert m["predictor"] == D.PREDICTOR and m["required_disclosure_name"] == "Claude" and len(m["stage1_order"]) == 27

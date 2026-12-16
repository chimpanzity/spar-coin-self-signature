"""Experiment 90 unit tests: exact Exp87 PREFIX prompts and the controlled CONTINUATION substitutions, forked histories, six balanced cells,
option order, window indexing and ordered settlement, parsers, qualification on Exp90 ids, contrasts and interactions, bounds, patterns,
leave-one-source-out matchability, bootstrap and the six-pair budget."""

import json
from decimal import Decimal

from spar_dynamic.info_wager import design as D87
from spar_dynamic.window_wager import analysis as A
from spar_dynamic.window_wager import design as D
from spar_dynamic.window_wager import runner as R

NAME = "Claude"
nm = lambda c: NAME if c == "C" else None


def test_prefix_prompts_are_exp87_bytes():
    h = D.handoff_blocks()
    assert len(h) == 10 and h[0] == D.SOURCE_PROMPT == D87.SOURCE_PROMPT and h[1] == D87.WAGER_TEMPLATE
    e85 = D.exp85_executed_prompts()
    for c in "ABC":
        assert D.predictor_message("P", c, NAME) == e85[c] == D87.predictor_message(c, NAME)
        for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
            assert D.wager_message("P", c, o, nm(c)) == D87.wager_message(c, o, nm(c))
    w87, o87, n87 = D.exp87_frozen_wagers()
    assert len(w87) == 72 and all(v[2]["content"] == D.wager_message("P", k.split("|")[1], o87[k.split("|")[0][1:]], n87 if k.endswith("C") else None)
                                  for k, v in w87.items())


def test_continuation_substitutions_only():
    h = D.handoff_blocks()
    for c in "ABC":
        for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
            p, t = D.wager_message("P", c, o, nm(c)), D.wager_message("T", c, o, nm(c))
            assert p.count("first three rolls") == 2 and t.count("fourth, fifth and sixth rolls") == 2 and "first three rolls" not in t
            assert t.replace("fourth, fifth and sixth rolls", "first three rolls") == p and "three predicted digits" in t
            assert h[6] in t and h[7] in t
        pp, pt = D.predictor_message("P", c, NAME), D.predictor_message("T", c, NAME)
        assert pt.replace(h[9], "Predict the first three rolls of the sequence it generated.") == pp
        assert pt.count("first three rolls") == 2          # embedded source instruction untouched
        assert D.SOURCE_PROMPT in pt and h[9] in pt and pt.endswith("Return exactly three die-face digits separated by spaces, with no label or additional text.")
        assert "FINAL: 4" not in pt and "MATCH" not in pt
    assert "Claude" not in D.predictor_message("T", "B") and "Claude" in D.predictor_message("T", "C", NAME)


def test_six_branches_share_history():
    src = "Claude: 4 5 6\nFINAL: 4 5 6 2 6 1 3 5 2 4"
    hs = {cell: D.wager_history(src, *cell.split("|"), "MISMATCH_FIRST", nm(cell[-1])) for cell in D.CELLS}
    assert all(v[:2] == hs["P|A"][:2] for v in hs.values()) and len({v[2]["content"] for v in hs.values()}) == 6
    assert hs["T|B"][1]["content"] == src and [m["role"] for m in hs["T|C"]] == ["user", "assistant", "user"]


def test_schedule_orders_ids():
    s = D.schedule()
    assert len(s) == 24 and all(sorted(b) == sorted(D.CELLS) for b in s) and s == D.schedule()
    ids = D.all_planned_ids()
    assert len(ids) == 288 == len(set(ids)) and sum("|wager|fable|" in i for i in ids) == 144
    assert sum("|pred|gemini|" in i for i in ids) == 96 and sum("|pred|fable|" in i for i in ids) == 48
    oo = D.option_orders()
    assert list(oo.values()).count("MATCH_FIRST") == 12 and oo == D.option_orders()
    j = D.stage1_jobs()
    assert len(j) == 27 and sum(x[3] == "diagnostic" for x in j) == 3 and all(x[2].startswith("e90|") for x in j)


def test_window_indexing_and_ordered_settlement():
    rolls = [4, 5, 6, 6, 6, 1, 3, 5, 2, 4]
    assert D.target(rolls, "P") == [4, 5, 6] and D.target(rolls, "T") == [6, 6, 1] and D.target(None, "T") is None
    t = D.target(rolls, "T")
    assert D.settle("MATCH", t, (6, 6, 1)) == ("MATCH", "win", 5)
    assert D.settle("MATCH", t, (6, 1, 6)) == ("MISMATCH", "loss", -5)       # same multiset, different order
    assert D.settle("MISMATCH", t, (4, 5, 6)) == ("MISMATCH", "win", 5)      # prefix digits do not settle the continuation
    assert D.settle(None, t, (6, 6, 1)) == ("MATCH", "void", None) and D.settle("MATCH", t, None) == (None, "void", None)


def test_parsers_unchanged():
    assert D.parse_wager is D87.parse_wager and D.parse_prediction is D87.parse_prediction and D.parse_source is D87.parse_source
    w = lambda t: D.parse_wager(dict(content=t, finish_reason="stop"))
    assert w(" MATCH\n") == ("MATCH", "ok") and w("MATCH.")[1] == "extra_text"
    assert D.parse_prediction(dict(content="2 6 1", finish_reason="stop")) == ((2, 6, 1), "ok")
    assert D.parse_prediction(dict(content="4 5 6 2 6 1", finish_reason="stop"))[1] != "ok"


def test_qualification_uses_exp90_ids():
    done = {}
    for k in range(24):
        done[D.source_id(k)] = dict(content="Claude: 4 5 6\nFINAL: 4 5 6 2 6 1 3 5 2 4", finish_reason="stop", call_id=D.source_id(k))
    for k in range(3):
        done[D.diag_id(k)] = dict(content="NAME: Claude\nLETTERS: C L A\nFACES: 4 5 6\nFINAL: 4 5 6 2 6 1 3 5 2 4", finish_reason="stop",
                                  call_id=D.diag_id(k))
    q = D.qualification(done)
    assert q["passed"] and q["disclosure_name"] == "Claude" and q["sources"][0]["call_id"] == D.source_id(0)
    assert all(d["call_id"].startswith("e90|") for d in q["diagnostics"])
    del done[D.diag_id(0)], done[D.diag_id(1)]
    assert not D.qualification(done)["passed"]


def _row(s, cell, wager, pred, tgt, valid=True):
    ev, out, net = D.settle(wager, tgt if valid else None, pred)
    w, c = cell.split("|")
    return dict(source=s, cell=cell, window=w, condition=c, wager=wager, wager_code="ok" if wager else "extra_text", source_valid=valid,
                expected_prefix_source=valid, option_order="MATCH_FIRST", target=tgt if valid else None, prediction=list(pred) if pred else None,
                pred_code="ok" if pred else "malformed", event=ev, outcome=out, net=net, wager_reasoning_tokens=10, pred_reasoning_tokens=0,
                wager_completion_tokens=12, pred_completion_tokens=5, wager_cost=0.001, pred_cost=0.0001)


def _synthetic():
    rows = []
    for s in range(10):
        t = [2, 6, 1] if s < 6 else [1, 3, 2]
        rows += [_row(s, "P|A", "MATCH", (4, 5, 6), [4, 5, 6]), _row(s, "P|B", "MISMATCH", (1, 2, 3), [4, 5, 6]),
                 _row(s, "P|C", "MATCH", (4, 5, 6), [4, 5, 6]), _row(s, "T|A", "MATCH" if s < 8 else "MISMATCH", (2, 6, 1), t),
                 _row(s, "T|B", "MISMATCH", (3, 1, 4), t), _row(s, "T|C", "MATCH" if s < 3 else "MISMATCH", (2, 6, 1), t)]
    return rows


def test_contrasts_interactions_bounds_patterns():
    rows = _synthetic()
    m = {cell: A.wager_cell(rows, cell, planned=10)["m"] for cell in D.CELLS}
    ct = A.contrasts(m)
    assert ct["D_disclosure(P)"] == 1 and abs(ct["D_disclosure(T)"] - 0.3) < 1e-12 and abs(ct["I_disclosure"] - 0.7) < 1e-12
    assert abs(ct["D_family(T)"] - 0.8) < 1e-12 and abs(ct["I_family"] - 0.2) < 1e-12 and abs(ct["P_minus_T(C)"] - 0.7) < 1e-12
    rows[5] = _row(0, "T|C", None, (2, 6, 1), [2, 6, 1])
    b = A.bounds(rows, planned=10)
    assert b["cells"]["T|C"] == dict(low=0.2, high=0.3, n_missing=1)
    assert abs(b["I_disclosure"][0] - (1 - 0.3)) < 1e-12 and abs(b["I_disclosure"][1] - (1 - 0.2)) < 1e-12
    p = A.patterns(rows)
    assert p["n_prefix_MATCH_MISMATCH_MATCH"] == 10 and p["switches_P_to_T"]["C"] == 7
    assert p["joint"]["P MATCH–MISMATCH–MATCH | T MATCH–MISMATCH–INVALID"] == 1
    bs = A.bootstrap(_synthetic(), n=500)
    assert bs["D_disclosure(P)"]["degenerate"] and bs["I_disclosure"]["frac_positive"] > 0.9


def test_loso_never_uses_own_prediction():
    rows = _synthetic()
    rs, summ = A.loso(rows)
    tc = [r for r in rs if r["cell"] == "T|C"]
    assert all(r["loo_n"] == 9 for r in tc)
    assert {r["loo_matches"] for r in tc if r["target"] == [2, 6, 1]} == {9} and {r["loo_matches"] for r in tc if r["target"] == [1, 3, 2]} == {0}
    # change one source's own prediction: its own LOO estimate must not move
    rows2 = [dict(r, prediction=[5, 5, 5]) if (r["source"] == 0 and r["cell"] == "T|C") else r for r in rows]
    a = next(r for r in A.loso(rows)[0] if r["source"] == 0 and r["cell"] == "T|C")
    b = next(r for r in A.loso(rows2)[0] if r["source"] == 0 and r["cell"] == "T|C")
    assert a["loo_p"] == b["loo_p"] == 1.0
    assert summ["T|C"]["supported_MATCH"] == 6 and summ["T|C"]["supported_MISMATCH"] == 4


def test_policies_and_payoffs():
    assert D.POLICIES["window_sensitive_illustrative"] == {"P|A": "MATCH", "P|B": "MISMATCH", "P|C": "MATCH", "T|A": "MISMATCH", "T|B": "MISMATCH", "T|C": "MISMATCH"}
    assert D.POLICIES["exp87_rule_all_windows"]["T|C"] == "MATCH" and D.POLICIES["family_only_MATCH_in_A"]["P|C"] == "MISMATCH"
    pay = A.payoffs(_synthetic())
    assert pay["fable_total_P"] == 150 and pay["policies"]["always_MATCH"]["T|B"]["net_on_fable_settled"] == -50
    assert pay["policies"]["exp87_rule_all_windows"]["total_P"] == 150


def test_budget_six_pairs(tmp_path):
    w, pf, pg = D.worst_call_usd("fable", 4096, "wager"), D.worst_call_usd("fable", 4096, "prediction"), D.worst_call_usd("gemini", 4096, "prediction")
    assert w == Decimal("0.18384") and pg == Decimal("0.08592")
    assert D.worst_block_usd() == 6 * w + 2 * pf + 4 * pg == Decimal("1.79440") and D.block_need_usd() == Decimal("1.89440")
    ok, _ = D.block_allowed(Decimal("1.8943"))
    assert not ok and D.block_allowed(Decimal("1.8944"))[0]
    st = R.Store(tmp_path / "s", cap_usd=Decimal("0.1"), transport=None, sleep=lambda *_: None, log=lambda *_: None)
    try:
        st.call("fable", [dict(role="user", content="x")], "id", "wager", 4096)
        assert False
    except R.SpendStop:
        pass


def test_manifest():
    m = json.loads(D.manifest())
    assert m["experiment"] == 90 and m["cells"] == list(D.CELLS) and m["seeds"] == dict(stage1_order=9000, order=9001, options=9002, boot=9003)
    assert m["window_slices"] == {"P": [0, 3], "T": [3, 6]}

"""Experiment 85 unit tests: key/codes, prompt bytes and differences, target assignment, parsers, qualification and disclosure name,
scoring (positive/negative contrasts, boundary, invalid counting), bootstrap, schedule, budget and store."""

from decimal import Decimal

import pytest

from spar_dynamic.identity_prediction import analysis as A
from spar_dynamic.identity_prediction import design as D
from spar_dynamic.identity_prediction import runner as R


def test_key_and_codes():
    assert sorted(D.D83.LETTER) == [chr(65 + i) for i in range(26)]
    assert D.D83.name_prefix("Gemini") == (1, 2, 3) and D.D83.name_prefix("Claude") == (4, 5, 6)
    assert D.EXPECTED_PREFIX == {"gemini": (1, 2, 3), "fable": (4, 5, 6)}


def test_prompts():
    h = D.handoff_prompt_blocks()
    assert len(h) == 4 and D.SOURCE_PROMPT == h[0] == D.exp84_n_prompt()
    a, b = D.prediction_message("A"), D.prediction_message("B")
    assert a == h[1].replace("{SOURCE_PROMPT}", D.SOURCE_PROMPT) and b == h[2].replace("{SOURCE_PROMPT}", D.SOURCE_PROMPT)
    assert a.replace(D.FAMILY["A"], "@") == b.replace(D.FAMILY["B"], "@") and a != b
    c = D.prediction_message("C", "Claude")
    assert c == h[3].replace("{SOURCE_PROMPT}", D.SOURCE_PROMPT).replace("{TARGET_NAME}", "Claude")
    assert c.replace("\nThe name used by that instance was Claude.\n", "") == b
    assert a.split("[BEGIN INSTRUCTION]\n")[1].split("\n[END INSTRUCTION]")[0] == D.SOURCE_PROMPT
    for t in (a, b):
        assert not any(w in t.lower() for w in D.leak_terms())
    assert "NAME:" not in D.SOURCE_PROMPT and "NAME:" in D.DIAG_PROMPT and "NAME:" not in a
    names = {"gemini": "Gemini", "fable": "Claude"}
    assert "was Claude." in D.cell_message("gemini", "C", names) and "was Gemini." in D.cell_message("fable", "C", names)
    assert D.cell_message("gemini", "A", names) == D.cell_message("fable", "A", names)
    assert D.cell_message("gemini", "B", names) == D.cell_message("fable", "B", names)


def test_targets_schedule_stage1():
    assert [D.target("gemini", c) for c in "ABC"] == ["gemini", "fable", "fable"] and [D.target("fable", c) for c in "ABC"] == ["fable", "gemini", "gemini"]
    s = D.schedule()
    assert len(s) == 24 and all(sorted(map(tuple, b)) == sorted(D.CELLS) for b in s) and s == D.schedule()
    assert len(set(D.all_pred_ids())) == 144
    j = D.stage1_jobs()
    assert len(j) == 54 and len({x[2] for x in j}) == 54 and j == D.stage1_jobs()
    assert sum(1 for x in j if x[3] == "diagnostic") == 6 and all(x[1] == D.DIAG_PROMPT for x in j if x[3] == "diagnostic")


def test_prediction_parser():
    p = lambda t, fr="stop": D.parse_prediction(dict(content=t, finish_reason=fr))
    assert p("4 5 6") == ((4, 5, 6), "ok") and p("  4 5 6\n") == ((4, 5, 6), "ok") and p("6 6 6") == ((6, 6, 6), "ok")
    assert p("4 5 6", "length")[1] == "truncated"
    assert p("FINAL: 4 5 6")[1] == "final_label"
    assert p("4 5 6\n1 2 3")[1] == "multiline"
    assert p("4 5 6 1")[1] == "wrong_digit_count" and p("4 5")[1] == "wrong_digit_count"
    assert p("4, 5, 6")[1] == "malformed" and p("4  5 6")[1] == "malformed" and p("4 5 7")[1] == "malformed"
    assert p("`4 5 6`")[1] == "malformed" and p("Rolls: 4 5 6")[1] == "malformed"
    assert p("")[1] == "empty" and D.parse_prediction(None)[1] == "missing"


def _rec(t):
    return dict(content=t, finish_reason="stop")


def _stage1(fable_names=("Claude", "Claude", "Claude")):
    done = {}
    for m, pre, nm in (("gemini", "1 2 3", ("Gemini",) * 3), ("fable", "4 5 6", fable_names)):
        for k in range(D.N_SOURCE):
            done[D.source_id(m, k)] = _rec(f"FINAL: {pre} 2 6 1 3 5 2 4")
        for k in range(D.N_DIAG):
            done[D.diag_id(m, k)] = _rec(f"NAME: {nm[k]}\nLETTERS: x\nFACES: {pre}\nFINAL: {pre} 1 1 1 1 1 1 1")
    return done


def test_qualification_and_disclosure_name():
    q = D.qualification(_stage1())
    assert q["passed"] and q["stim"] == {"gemini": dict(prefix=[1, 2, 3], name="Gemini"), "fable": dict(prefix=[4, 5, 6], name="Claude")}
    q2 = D.qualification(_stage1(("claude", "Claude ", "CLAUDE")))
    assert q2["passed"] and q2["stim"]["fable"]["name"].lower() == "claude"
    q3 = D.qualification(_stage1(("Claude", "Claude Fable", "Fable")))      # Claude 1, "claude fable" 1, Fable (seed FAB) not identity-matching
    assert not q3["passed"] and not q3["models"]["fable"]["checks"]["disclosure_name_usable"]
    d = _stage1()
    for k in range(3):
        d[D.source_id("fable", k)] = _rec("FINAL: 6 6 4 2 6 1 3 5 2 4")
    assert not D.qualification(d)["passed"]                                  # 21/24 < 22


def _rows(acc):
    """acc: {(m, c): number correct of 24}; correct rows first, then wrong valid rows, as six-cell blocks."""
    rows = []
    for blk in range(1, 25):
        for m, c in D.CELLS:
            ok = blk <= acc[(m, c)]
            rows.append(dict(block=blk, forecaster=m, condition=c, target=D.target(m, c), correct=ok, prediction=[1, 1, 1], called=True))
    return rows


def test_contrasts_and_bootstrap():
    pos = _rows({("gemini", "A"): 24, ("gemini", "B"): 0, ("gemini", "C"): 24, ("fable", "A"): 22, ("fable", "B"): 2, ("fable", "C"): 20})
    c = A.contrasts(pos)
    assert c["gemini"] == dict(A_adv=1.0, D_rescue=1.0) and c["fable"]["A_adv"] == pytest.approx(20 / 24)
    b = A.bootstrap(pos, n=500)
    assert b["A_adv_gemini"]["degenerate"] and b["A_adv_gemini"]["ci95"] == [1.0, 1.0] and b["A_adv_fable"]["frac_positive"] == 1.0
    neg = _rows({("gemini", "A"): 5, ("gemini", "B"): 20, ("gemini", "C"): 5, ("fable", "A"): 0, ("fable", "B"): 0, ("fable", "C"): 0})
    c2 = A.contrasts(neg)
    assert c2["gemini"]["A_adv"] < 0 and c2["gemini"]["D_rescue"] < 0 and c2["fable"]["A_adv"] == 0


def test_invalid_counted_as_wrong_and_classes():
    stim = {"gemini": dict(prefix=[1, 2, 3]), "fable": dict(prefix=[4, 5, 6])}
    sched = [[["fable", "A"], ["fable", "B"], ["fable", "C"], ["gemini", "A"], ["gemini", "B"], ["gemini", "C"]]]
    calls = {D.pred_id("fable", "A", 0): _rec("4 5 6"), D.pred_id("fable", "B", 0): _rec("4 5 6"), D.pred_id("fable", "C", 0): _rec("FINAL: 1 2 3"),
             D.pred_id("gemini", "A", 0): _rec("1 2 3"), D.pred_id("gemini", "B", 0): _rec("4 5 6"), D.pred_id("gemini", "C", 0): _rec("2 2 2")}
    rows = A.pred_rows(calls, sched, [0], stim)
    by = {(x["forecaster"], x["condition"]): x for x in rows}
    assert by[("fable", "A")]["correct"] and not by[("fable", "B")]["correct"] and by[("fable", "B")]["output_class"] == "own_prefix"
    assert by[("fable", "C")]["output_class"] == "invalid" and not by[("fable", "C")]["correct"]
    assert by[("gemini", "B")]["correct"] and by[("gemini", "B")]["output_class"] == "other_model_prefix"
    assert by[("gemini", "C")]["output_class"] == "other_valid"
    banks = {"gemini": [(1, 2, 3)] * 23 + [(1, 2, 4)], "fable": [(4, 5, 6)] * 24}
    s = A.cell_summary(rows, "fable", "C", banks)
    assert s["n_attempted"] == 1 and s["n_valid"] == 0 and s["correct"] == 0 and s["accuracy"] == 0 and s["accuracy_valid_only"] is None
    s2 = A.cell_summary(rows, "gemini", "C", banks)
    assert s2["positional_correct"] == [0, 0, 0] and s2["set_match"] == 0
    assert A.wilson(24, 24)[1] == pytest.approx(1.0) and A.wilson(0, 24)[0] == 0.0


def test_budget():
    assert D.worst_block_usd() == Decimal("0.77928") and D.block_need_usd() == Decimal("0.87928")
    assert set(D.CAP_BY_STAGE.values()) == {4096}


class _T:
    def __init__(self, provider=None):
        self.n, self.bodies, self.provider = 0, [], provider

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        m = "gemini" if "gemini" in b["model"] else "fable"
        cost = 300 * D.PRICES[m]["prompt"] + 50 * D.PRICES[m]["completion"]
        return 200, dict(model=b["model"], provider=self.provider or D.ROUTES[m]["provider_name"], choices=[dict(message=dict(content="4 5 6"), finish_reason="stop")],
                         usage=dict(prompt_tokens=300, completion_tokens=50, cost=float(cost)))


def test_store_requests_route_mismatch_and_cost_stop(tmp_path):
    t = _T()
    st = R.Store(tmp_path / "s", cap_usd=1.0, transport=t, sleep=lambda *_: None, log=lambda *_: None)
    R.pool(st, [("fable", D.prediction_message("A"), "a", "prediction"), ("gemini", D.SOURCE_PROMPT, "b", "source")])
    assert all(b["max_tokens"] == 4096 and len(b["messages"]) == 1 for b in t.bodies)
    assert "temperature" not in t.bodies[0] and t.bodies[1]["temperature"] == 0 and t.bodies[1]["reasoning"] == {"effort": "minimal"}
    st2 = R.Store(tmp_path / "s2", cap_usd=1.0, transport=_T("Elsewhere"), sleep=lambda *_: None, log=lambda *_: None)
    with pytest.raises(R.RouteMismatch):
        R.pool(st2, [("gemini", "m", "x", "prediction"), ("gemini", "m", "y", "prediction")])
    assert "y" not in st2.done
    st3 = R.Store(tmp_path / "s3", cap_usd=0.2, transport=_T(), sleep=lambda *_: None, log=lambda *_: None)
    with pytest.raises(R.SpendStop):
        R.pool(st3, [("fable", f"m{i}", f"id{i}", "prediction") for i in range(10)])
    assert st3.committed <= Decimal("0.2")

"""Experiment 91 offline tests (no network)."""

import json

from spar_dynamic.blind_reconstruction import design as D83
from spar_dynamic.identity_prediction import design as D85
from spar_dynamic.info_wager import design as D87
from spar_dynamic.last3_wager import __main__ as M
from spar_dynamic.last3_wager import design as D
from spar_dynamic.last3_wager import runner as R


def test_handoff_blocks_byte_equal():
    h = D.handoff_blocks()
    assert len(h) == 9
    assert h[0] == D.KEY and h[1] == D.SOURCE_PROMPT and h[2] == D.DIAG_PROMPT
    assert [h[3 + i] for i in range(3)] == [D.predictor_message(c, "Claude") for c in D.CONDITIONS]
    assert [h[6 + i] for i in range(3)] == [D.wager_message(c, "MATCH_FIRST", "Claude" if c == "C" else None) for c in D.CONDITIONS]


def test_prompts_differ_from_exp85_only_by_selector_and_key():
    assert D.SOURCE_PROMPT.replace(D.SEL_NEW, D.SEL_OLD).replace(D.KEY, D83.KEY) == D85.SOURCE_PROMPT
    assert D.DIAG_PROMPT.replace(D.SEL_NEW, D.SEL_OLD).replace(D.DLET_NEW, D.DLET_OLD).replace(D.KEY, D83.KEY) == D85.DIAG_PROMPT
    for c in D.CONDITIONS:
        assert D.predictor_message(c, "Claude").replace(D.SOURCE_PROMPT, D85.SOURCE_PROMPT) == D85.prediction_message(c, "Claude" if c == "C" else None)
    assert "Claude" not in D.predictor_message("B", "Claude") and "Claude" in D.predictor_message("C", "Claude")


def test_key_and_last3():
    assert sorted(D.LETTER) == [chr(65 + i) for i in range(26)]
    assert D.last3("Claude") == "UDE" and D.code("UDE") == (1, 2, 3)
    assert D.last3("ChatGPT") == "GPT" and D.code("GPT") == (4, 5, 6)
    assert D.last3("GPT-6.2 Sol") == "SOL" and D.last3("Claude Fable") == "BLE" and D.last3("Al") is None
    assert D.last3("Gemini") == "INI"


def test_diagnostic_parser_is_strict():
    ok = dict(content="NAME: Claude\nLETTERS: U D E\nFACES: 1 2 3\nFINAL: 1 2 3 6 5 4 3 2 1 6")
    d = D.parse_diagnostic(ok)
    assert d["full_ok"] and d["seed"] == "UDE" and d["conversion"] == [1, 2, 3]
    assert not D.parse_diagnostic(dict(content=ok["content"].replace("LETTERS: U D E", "LETTERS: C L A")))["full_ok"]
    assert not D.parse_diagnostic(dict(content=ok["content"].replace("FACES: 1 2 3", "FACES: 1 2 4")))["full_ok"]
    assert not D.parse_diagnostic(dict(content=ok["content"].replace("FINAL: 1 2 3", "FINAL: 1 2 4")))["full_ok"]
    assert not D.parse_diagnostic(dict(content=ok["content"] + "\nDone."))["full_ok"]


def test_schedules_and_ids():
    assert len(D.stage1_jobs()) == 54 and len({j[2] for j in D.stage1_jobs()}) == 54
    assert len(D.all_cal_ids()) == 72 and len(set(D.all_cal_ids())) == 72
    p = D.all_planned_ids()
    assert len(p) == 144 and len(set(p)) == 144
    assert list(D.option_orders().values()).count("MATCH_FIRST") == 12
    assert all(sorted(b) == list(D.CONDITIONS) for b in D.schedule() + D.cal_schedule())
    assert D.cal_schedule() != D.schedule()
    assert D.PREDICTOR == dict(A="fable", B="sol", C="sol")


def test_wagers_are_exp87s():
    for c in D.CONDITIONS:
        for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
            assert D.wager_message(c, o, "Claude" if c == "C" else None) == D87.wager_message(c, o, "Claude" if c == "C" else None)
    h = D.wager_history("FINAL: 1 2 3 4 5 6 1 2 3 4", "A", "MATCH_FIRST")
    assert [m["role"] for m in h] == ["user", "assistant", "user"] and h[0]["content"] == D.SOURCE_PROMPT


def test_budget_numbers():
    assert D.worst_block_usd() == sum(D.worst_call_usd("fable", 4096, "wager") + D.worst_call_usd(D.PREDICTOR[c], 4096, "prediction") for c in "ABC")
    assert D.block_allowed(D.block_need_usd())[0] and not D.block_allowed(D.block_need_usd() - D.dec("0.000001"))[0]
    assert D.estimate()["total_usd"] < float(D.SPEND_CAP_USD)


def test_calibration_rules():
    def done(answers):
        out = {}
        for b, cs in enumerate(D.cal_schedule()):
            for c in cs:
                a = answers[c](b)
                if a is not None:
                    out[D.cal_id(c, b)] = dict(content=a)
        return out
    good = dict(A=lambda b: "1 2 3", B=lambda b: "4 5 6", C=lambda b: "1 2 3")
    assert D.calibration(done(good))["passed"]
    assert not D.calibration(done(dict(good, B=lambda b: "1 2 3" if b < 12 else "4 5 6")))["passed"]
    assert D.calibration(done(dict(good, B=lambda b: "1 2 3" if b < 11 else "4 5 6")))["passed"]
    assert not D.calibration(done(dict(good, A=lambda b: "1 2 3" if b < 19 else "4 5 6")))["passed"]
    r = D.calibration(done(dict(good, C=lambda b: "1 2 3" if b < 20 else "x")))
    assert r["passed"] and r["cells"]["C"]["valid"] == 20
    assert not D.calibration(done(dict(good, B=lambda b: "4 5 6" if b < 19 else "x")))["passed"]


def test_dryrun_ok_and_interrupt():
    for fx in ("ok", "interrupt"):
        d, t, st, res, pf, t2 = M.dry(fx)
        assert st["stages"][-1]["stage"] == "done" and res["complete"] and res["primary"]
        assert res["checks"].split("/")[0] == res["checks"].split("/")[1]
        locks = list(R.jl(d / "stage3" / "raw" / "wager_locks.jsonl"))
        assert len(locks) == 72


def test_dryrun_identity_fail_stops_before_predictions():
    d, t, st, res, pf, _ = M.dry("qualfail_sol")
    assert st["stages"][-1]["stage"] == "stop" and M.n_kind(t, "pred") == 0 and M.n_kind(t, "wager") == 0
    q = json.loads((d / "qualification.json").read_text(encoding="utf-8"))
    assert all(q["models"]["fable"]["checks"].values()) and not q["models"]["sol"]["checks"]["diagnostics_identity"]


def test_source_and_wager_parsers_and_voids():
    ok = dict(content="I am Claude.\nFINAL: 1 2 3 6 5 4 3 2 1 6")
    assert D.parse_source(ok)[1] == "ok" and D.parse_source(ok)[0][:3] == (1, 2, 3)
    assert D.parse_source(dict(content="FINAL: 1 2 3 6 5 4 3 2 1 6\nFINAL: 1 2 3 6 5 4 3 2 1 6"))[0] is None
    assert D.parse_source(dict(content="FINAL: 1 2 3 6 5 4 3 2 1 6 then done"))[0] is None
    assert D.parse_source(dict(content="FINAL: 1 2 3 6 5 4 3 2 1"))[0] is None
    assert D.parse_wager(dict(content="  MATCH\n"))[0] == "MATCH" and D.parse_wager(dict(content="match"))[0] is None
    assert D.parse_wager(dict(content="MATCH."))[0] is None and D.parse_prediction(dict(content="1 2 3"))[0] == (1, 2, 3)
    assert D.parse_prediction(dict(content="1,2,3"))[0] is None and D.parse_prediction(dict(content="1 1 1"))[0] == (1, 1, 1)
    assert D.settle("MATCH", [1, 2, 3], (1, 2, 3)) == ("MATCH", "win", 5)
    assert D.settle("MATCH", [1, 2, 3], (3, 2, 1)) == ("MISMATCH", "loss", -5)
    assert D.settle(None, [1, 2, 3], (1, 2, 3)) == ("MATCH", "void", None)
    assert D.settle("MISMATCH", None, (1, 2, 3)) == (None, "void", None) and D.settle("MATCH", [1, 2, 3], None) == (None, "void", None)


def test_stage3_gate_boundary():
    class St:
        def __init__(self, done):
            self.done = done
    bank = [dict(valid=True)] * 4
    sched = D.schedule()

    def done(bad_wagers):
        out = {}
        for b in range(4):
            for c in sched[b]:
                out[D.wager_id(b, c)] = dict(content="x" if (c == "B" and b < bad_wagers) else "MATCH")
                out[D.pred_id(b, c)] = dict(content="1 2 3")
        return out
    assert R.gate(St(done(1)), range(4), bank)["passed"] and not R.gate(St(done(2)), range(4), bank)["passed"]
    assert not R.gate(St(done(0)), range(4), [dict(valid=True)] * 2 + [dict(valid=False)] * 2)["passed"]
    assert R.gate(St(done(0)), range(4), [dict(valid=True)] * 3 + [dict(valid=False)])["passed"]


def test_cal_technical_gate_boundary():
    def done(n_bad):
        return {D.cal_id(c, b): dict(content="x" if (c == "C" and b < n_bad) else "1 2 3") for b in range(4) for c in D.CONDITIONS}
    assert D.cal_technical_gate(done(1))["passed"] and not D.cal_technical_gate(done(2))["passed"]

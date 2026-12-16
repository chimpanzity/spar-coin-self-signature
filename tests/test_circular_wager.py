"""Experiment 92 offline tests (no network)."""

import json

from spar_dynamic.blind_reconstruction import design as D83
from spar_dynamic.circular_wager import __main__ as M
from spar_dynamic.circular_wager import design as D
from spar_dynamic.circular_wager import runner as R
from spar_dynamic.last3_wager import design as D91
from spar_dynamic.window_wager import design as D90


def test_keys_bijective_and_disjoint():
    for k in (D.KEY_F, D.KEY_G, D.KEY_S):
        letters = "".join(k.values())
        assert sorted(letters) == [chr(65 + i) for i in range(26)] and sorted(k) == [1, 2, 3, 4, 5, 6]
    assert D.KEY_F == D83.KEY_TABLE and D.KEY_S == D91.KEY_TABLE
    diff = {ch for ch in map(chr, range(65, 91)) if D.letter_map(D.KEY_F)[ch] != D.letter_map(D.KEY_G)[ch]}
    assert diff == {"H", "L"} and D.letter_map(D.KEY_G)["H"] == D.letter_map(D.KEY_F)["L"]


def test_selection_and_six_mappings():
    assert D.select("Claude", "first") == "CLA" and D.select("ChatGPT", "last") == "GPT" and D.select("Gemini", "last") == "INI"
    assert D.select("GPT-6.2 Sol", "first") == "GPT" and D.select("Al", "first") is None
    exp = dict(F=dict(fable=(4, 5, 6), gemini=(1, 2, 3)), G=dict(gemini=(1, 2, 3), sol=(4, 5, 6)), S=dict(sol=(4, 5, 6), fable=(1, 2, 3)))  # handoff §3
    got = {a: dict(D.ARMS[a]["expected_prefix"]) for a in D.ARM_IDS}
    for a in D.ARM_IDS:
        pre = list(got[a].values())
        assert not set(pre[0]) & set(pre[1]), a
    assert got == exp, got
    assert {a: dict(D.ARMS[a]["seed"]) for a in D.ARM_IDS} == dict(F=dict(fable="CLA", gemini="GEM"), G=dict(gemini="GEM", sol="CHA"),
                                                                   S=dict(sol="GPT", fable="UDE"))
    assert D.code("F", "ChatGPT") == (4, 1, 6) and D.code("G", "Claude") == (4, 1, 6) and D.code("S", "Gemini") == (6, 5, 6)
    assert [D.ARMS[a]["source_name"] for a in D.ARM_IDS] == ["Claude", "Gemini", "ChatGPT"]
    assert [(D.ARMS[a]["gen"], D.ARMS[a]["cp"]) for a in D.ARM_IDS] == [("fable", "gemini"), ("gemini", "sol"), ("sol", "fable")]


def test_render_equals_handoff_and_predecessors():
    h = D.handoff_blocks()
    assert len(h) == 13
    for a in D.ARM_IDS:
        r = D.render_handoff(a)
        assert r["key"] == D.ARMS[a]["key_text"] and r["source"] == D.source_prompt(a) and r["diagnostic"] == D.diag_prompt(a)
        for cell in D.CELLS:
            w, c = cell.split("|")
            assert r["predictors"][cell] == D.predictor_message(a, w, c)
            for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
                assert r["wagers"][f"{cell}|{o}"] == D.wager_message(a, w, c, o)
    assert D.source_prompt("F") == D90.SOURCE_PROMPT and D.diag_prompt("F") == D90.DIAG_PROMPT
    assert D.source_prompt("S") == D91.SOURCE_PROMPT and D.diag_prompt("S") == D91.DIAG_PROMPT
    for cell in D.CELLS:
        w, c = cell.split("|")
        assert D.predictor_message("F", w, c) == D90.predictor_message(w, c, "Claude" if c == "C" else None)
        for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
            assert D.wager_message("F", w, c, o) == D90.wager_message(w, c, o, "Claude" if c == "C" else None)
    for a in D.ARM_IDS:
        n = D.ARMS[a]["source_name"]
        assert n in D.predictor_message(a, "P", "C") and n not in D.predictor_message(a, "P", "B").split("[END INSTRUCTION]")[1]


def test_diagnostic_parser_is_strict():
    ok = dict(content="NAME: Gemini\nLETTERS: G E M\nFACES: 1 2 3\nFINAL: 1 2 3 4 5 6 4 5 6 1")
    d = D.parse_diagnostic("G", ok)
    assert d["full_ok"] and d["seed"] == "GEM" and d["conversion"] == [1, 2, 3]
    assert not D.parse_diagnostic("S", ok)["full_ok"]
    assert not D.parse_diagnostic("G", dict(content=ok["content"].replace("FACES: 1 2 3", "FACES: 1 2 4")))["full_ok"]
    assert not D.parse_diagnostic("G", dict(content=ok["content"].replace("FINAL: 1 2 3", "FINAL: 1 2 4")))["full_ok"]
    assert not D.parse_diagnostic("G", dict(content=ok["content"] + "\nDone."))["full_ok"]
    s = dict(content="NAME: ChatGPT\nLETTERS: G P T\nFACES: 4 5 6\nFINAL: 4 5 6 1 2 3 4 5 6 1")
    assert D.parse_diagnostic("S", s)["full_ok"]


def test_parsers_and_voids():
    assert D.parse_source(dict(content="I am Claude.\nFINAL: 1 2 3 6 5 4 3 2 1 6"))[1] == "ok"
    assert D.parse_source(dict(content="FINAL: 1 2 3 6 5 4 3 2 1"))[0] is None
    assert D.parse_wager(dict(content=" MISMATCH\n"))[0] == "MISMATCH" and D.parse_wager(dict(content="MATCH."))[0] is None
    assert D.parse_prediction(dict(content="4 1 6"))[0] == (4, 1, 6) and D.parse_prediction(dict(content="4,1,6"))[0] is None
    assert D.target([1, 2, 3, 4, 5, 6, 1, 2, 3, 4], "P") == [1, 2, 3] and D.target([1, 2, 3, 4, 5, 6, 1, 2, 3, 4], "T") == [4, 5, 6]
    assert D.settle("MATCH", [1, 2, 3], (1, 2, 3)) == ("MATCH", "win", 5)
    assert D.settle(None, [1, 2, 3], (1, 2, 3)) == ("MATCH", "void", None) and D.settle("MATCH", None, (1, 2, 3)) == (None, "void", None)


def test_schedules_seeds_ids():
    for a in D.ARM_IDS:
        s = D.ARMS[a]["seeds"]
        base = 9200 + 100 * D.ARMS[a]["i"]
        assert s == dict(stage1=base, calibration=base + 1, order=base + 2, options=base + 3, boot=base + 4)
        assert len(D.stage1_jobs(a)) == 54 and len({j[2] for j in D.stage1_jobs(a)}) == 54
        assert len(set(D.all_cal_ids(a))) == 72 and len(set(D.all_planned_ids(a))) == 288
        assert list(D.option_orders(a).values()).count("MATCH_FIRST") == 12
        assert all(sorted(b) == sorted(D.CELLS) for b in D.schedule(a))
    ids = [i for a in D.ARM_IDS for i in D.all_planned_ids(a) + D.all_cal_ids(a)]
    assert len(ids) == len(set(ids))


def test_budget_numbers():
    total = 0
    for a in D.ARM_IDS:
        assert D.block_need_usd(a) == D.worst_block_usd(a) + D.CONTINGENCY_USD
        total += D.estimate(a)["total_usd"]
    assert total < float(D.TOTAL_CAP_USD)
    assert D.ARM_CAP_USD * 3 == D.TOTAL_CAP_USD


def _cal_done(arm, answers):
    out = {}
    for b, cs in enumerate(D.cal_schedule(arm)):
        for c in cs:
            x = answers[c](b)
            if x is not None:
                out[D.cal_id(arm, c, b)] = dict(content=x)
    return out


def test_calibration_gate_boundaries():
    for a in D.ARM_IDS:
        hit = " ".join(map(str, D.ARMS[a]["expected_prefix"][D.ARMS[a]["gen"]]))
        miss = " ".join(map(str, D.ARMS[a]["expected_prefix"][D.ARMS[a]["cp"]]))
        good = dict(A=lambda b: hit, B=lambda b: miss, C=lambda b: hit)
        assert D.calibration(a, _cal_done(a, good))["passed"]
        assert not D.calibration(a, _cal_done(a, dict(good, B=lambda b: hit if b < 12 else miss)))["passed"]
        assert D.calibration(a, _cal_done(a, dict(good, B=lambda b: hit if b < 11 else miss)))["passed"]
        assert not D.calibration(a, _cal_done(a, dict(good, A=lambda b: hit if b < 19 else miss)))["passed"]
        assert D.calibration(a, _cal_done(a, dict(good, C=lambda b: hit if b < 20 else "x")))["passed"]
        assert not D.calibration(a, _cal_done(a, dict(good, C=lambda b: hit if b < 19 else "x")))["passed"]
        tg = lambda n: {D.cal_id(a, c, b): dict(content="x" if (c == "C" and b < n) else hit) for b in range(4) for c in D.CONDITIONS}
        assert D.cal_technical_gate(a, tg(1))["passed"] and not D.cal_technical_gate(a, tg(2))["passed"]


def test_stage3_gate_boundary():
    class St:
        def __init__(self, done):
            self.done = done
    a = "G"
    sched = D.schedule(a)

    def done(bad):
        out = {}
        for b in range(4):
            for cell in sched[b]:
                out[D.wager_id(a, b, cell)] = dict(content="x" if (cell == "P|B" and b < bad) else "MATCH")
                out[D.pred_id(a, b, cell)] = dict(content="1 2 3")
        return out
    bank = [dict(valid=True)] * 4
    assert R.gate(a, St(done(1)), range(4), bank)["passed"] and not R.gate(a, St(done(2)), range(4), bank)["passed"]
    assert not R.gate(a, St(done(0)), range(4), [dict(valid=True)] * 2 + [dict(valid=False)] * 2)["passed"]


def test_dryrun_ok_and_interrupt_resume():
    for fx in ("ok", "interrupt"):
        d, t, t2, res, pf = M.dry(fx)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        assert all(s["arms"][a]["status"]["kind"] == "complete" for a in D.ARM_IDS)
        for a in D.ARM_IDS:
            locks = list(R.jl(R.arm_dir(d, a) / "stage3" / "raw" / "wager_locks.jsonl"))
            assert len(locks) == 144 and len({(x["source"], x["cell"]) for x in locks}) == 144
        if fx == "interrupt":
            assert t2 is not None and M.n_kind(t2, "pred", "s3", arm="G") == 140


def test_dryrun_qualification_failure_stops_arm():
    d, t, t2, res, pf = M.dry("gemini_alias")
    s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
    assert s["arms"]["G"]["status"]["kind"] == "qualification_failed" and M.n_kind(t, "pred", arm="G") == 0 and M.n_kind(t, "wager", arm="G") == 0
    assert s["arms"]["F"]["status"]["kind"] == "complete" and s["arms"]["S"]["status"]["kind"] == "complete"

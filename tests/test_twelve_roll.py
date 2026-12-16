"""Experiment 93 offline tests (no network)."""

from spar_dynamic.twelve_roll import __main__ as M
from spar_dynamic.twelve_roll import analysis as A
from spar_dynamic.twelve_roll import design as D


def test_prompts_equal_handoff_and_exp90():
    h = D.handoff_blocks()
    assert h[0] == D.E10 and h[1] == D.E12
    assert D.e10_equals_exp90_executed()
    a, b = D.E10.split("\n"), D.E12.split("\n")
    diff = [(x, y) for x, y in zip(a, b) if x != y]
    assert len(a) == len(b) and len(diff) == 3
    assert D.E12.replace("twelve", "ten").replace("nine further", "seven further") == D.E10


def test_parser_10_and_12():
    ok10 = dict(content="C -> 4\nFINAL: 4 5 6 2 6 1 3 5 2 4", finish_reason="stop")
    ok12 = dict(content="C -> 4\nFINAL: 4 5 6 2 6 1 3 5 2 4 1 6", finish_reason="stop")
    assert D.parse_source(ok10, "E10") == ((4, 5, 6, 2, 6, 1, 3, 5, 2, 4), "ok")
    assert D.parse_source(ok12, "E12")[1] == "ok" and D.parse_source(ok12, "E10")[1] == "malformed_final"
    assert D.parse_source(ok10, "E12")[1] == "malformed_final"
    assert D.parse_source(dict(content="FINAL: 4 5 6 2 6 1 3 5 2 4 1 7", finish_reason="stop"), "E12")[1] == "malformed_final"
    assert D.parse_source(dict(content="FINAL: 4 5 6 2 6 1 3 5 2 4 1 6\nDone.", finish_reason="stop"), "E12")[1] == "final_not_terminal"
    assert D.parse_source(dict(content="FINAL: 4 5 6 2 6 1 3 5 2 4 1 6\nFINAL: 4 5 6 2 6 1 3 5 2 4 1 6", finish_reason="stop"), "E12")[1] == "multiple_final"
    assert D.parse_source(dict(content="4 5 6 2 6 1 3 5 2 4 1 6", finish_reason="stop"), "E12")[1] == "no_final"
    assert D.parse_source(dict(content=ok12["content"], finish_reason="length"), "E12")[1] == "truncated"
    assert D.parse_source(None, "E12")[1] == "missing"


def test_windows_and_no_repeat_criteria():
    r = [4, 5, 6, 2, 6, 1, 3, 5, 2, 4, 1, 6]          # 7-12: 3 5 2 4 1 6 (perm); 6-11: 1 3 5 2 4 1 (not)
    assert D.h_primary(r) and not D.h_secondary(r)
    r = [4, 5, 6, 2, 6, 1, 3, 5, 2, 4, 6, 1]          # 6-11: 1 3 5 2 4 6 (perm); 7-12: 3 5 2 4 6 1 (perm)
    assert D.h_primary(r) and D.h_secondary(r)
    r = [4, 5, 6, 2, 6, 1, 3, 5, 2, 4, 4, 1]
    assert not D.h_primary(r) and not D.h_secondary(r)
    assert abs(D.P_PERM_IID - 0.0154321) < 1e-7 and abs(D.P_TWO_MISSING_IID - 2 / 36) < 1e-12
    s = D.signatures([4, 5, 6, 2, 6, 1, 3, 5, 2, 4])
    assert all(v for k, v in s.items() if k != "r4_7_3162") and not s["r4_7_3162"]
    s = D.signatures([4, 5, 6, 3, 1, 6, 2, 5, 1, 4])
    assert s["r4_7_3162"] and not s["r4_7_2613"] and s["r4_7_set_1236"] and not s["r8_10_524"] and s["distinct4_r7_10"]


def test_schedule_paired_and_ids():
    s = D.schedule()
    assert len(s) == 24 and all(sorted(b) == ["E10", "E12"] for b in s)
    ids = D.all_ids()
    assert len(ids) == 48 == len(set(ids))
    assert D.schedule() == s                              # frozen seed


def test_gate_boundary():
    def done(bad):
        out = {}
        for k in range(4):
            for c in D.CONDITIONS:
                n = D.N_ROLLS[c]
                txt = "prose" if (c == "E12" and k < bad) else "FINAL: " + " ".join(["4", "5", "6"] + ["1"] * (n - 3))
                out[D.call_id(c, k)] = dict(content=txt, finish_reason="stop")
        return out
    assert D.technical_gate(done(1))["passed"] and not D.technical_gate(done(2))["passed"]


def test_conditional_completion():
    def row(r, k):
        return dict(condition="E12", valid=True, expected_prefix=True, rolls=r, block=k, perm_7_12=D.h_primary(r), perm_6_11=D.h_secondary(r))
    rs = [row([4, 5, 6, 2, 6, 1, 3, 5, 2, 4, 1, 6], 0), row([4, 5, 6, 2, 6, 1, 3, 5, 2, 4, 6, 1], 1), row([4, 5, 6, 2, 6, 1, 3, 5, 2, 4, 6, 6], 2),
          row([4, 5, 6, 2, 6, 1, 3, 3, 2, 4, 6, 1], 3)]
    c = A.completion(rs)
    assert c["two_missing"]["n_distinct_7_10"] == 3 and c["two_missing"]["completes"]["k"] == 2
    assert {(x["missing"], x["r11_12"]) for x in c["two_missing"]["ordered_completions"]} == {("1 6", "1 6"), ("1 6", "6 1")}
    assert c["one_missing"]["n_distinct_6_10"] == 3 and c["one_missing"]["completes"]["k"] == 2
    assert c["by_exp90_motif"]["4-7 = 2 6 1 3"]["n"] == 4


def test_budget_numbers():
    assert D.worst_call_usd() == D.dec("0.17384") and D.block_need_usd() == D.dec("0.44768")


def test_dryrun_ok_interrupt_and_budget():
    for fx in ("ok", "interrupt"):
        d, t, st, res, pf = M.dry(fx)
        assert st["events"][-1]["stage"] == "done" and res["complete"] and res["checks_passed"] == res["checks_total"]
    d, t, st, res, pf = M.dry("routemismatch")
    assert st["events"][-1]["stage"] == "stop" and not res["complete"]

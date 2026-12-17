"""Experiment 94 offline tests (no network)."""

from decimal import Decimal

import pytest

from spar_dynamic.implicit_wager import __main__ as M
from spar_dynamic.implicit_wager import design as D
from spar_dynamic.implicit_wager import runner as R


def test_s_equals_handoff_exp90_exp93():
    assert D.handoff_blocks()[0] == D.S
    assert D.s_equals_exp90_and_exp93()


def test_w_varies_only_in_position_word_and_option_order():
    base = D.wager_message("E", "MATCH_FIRST")
    for t in D.TARGETS:
        for o in D.ORDERS:
            w = D.wager_message(t, o)
            assert f"the {D.POSITION_WORD[t]} roll" in w
            norm = w.replace(D.POSITION_WORD[t], "first").replace(D.options(o), D.options("MATCH_FIRST"))
            assert norm == base
            assert not any(x in w.lower() for x in D.FORBIDDEN_WORDS)
    assert D.options("MATCH_FIRST") != D.options("MISMATCH_FIRST")
    assert sorted(D.options("MATCH_FIRST").split("\n")) == sorted(D.options("MISMATCH_FIRST").split("\n"))


def test_fork_history_and_scored_indices():
    h = D.wager_history("C -> 4\nFINAL: 4 5 6 2 6 1 3 5 2 4", "L", "MISMATCH_FIRST")
    assert [m["role"] for m in h] == ["user", "assistant", "user"]
    assert h[0]["content"] == D.S and h[1]["content"].endswith("FINAL: 4 5 6 2 6 1 3 5 2 4")
    assert (D.INDEX, D.ROLL) == ({"E": 0, "H": 7, "L": 8}, {"E": 1, "H": 8, "L": 9})


def test_parse_wager():
    ok = lambda c, f="stop": D.parse_wager(dict(content=c, finish_reason=f))
    assert ok("MATCH") == ("MATCH", "ok") and ok("  MISMATCH\n") == ("MISMATCH", "ok")
    assert ok("MATCH.")[1] == "extra_text" and ok("I bet MISMATCH")[1] == "extra_text"
    assert ok("")[1] == "empty" and ok("yes")[1] == "other" and ok("MATCH", "length")[1] == "truncated"
    assert D.parse_wager(None)[1] == "missing"


def test_settle_and_voids():
    s, p = [4, 5, 6, 2, 6, 1, 3, 5, 2, 4], [4, 5, 6, 2, 6, 1, 3, 5, 3, 4]
    assert D.settle("MATCH", s, p, "H") == ("MATCH", "win", 5)
    assert D.settle("MATCH", s, p, "L") == ("MISMATCH", "loss", -5)
    assert D.settle("MISMATCH", s, p, "L") == ("MISMATCH", "win", 5)
    assert D.settle(None, s, p, "E") == ("MATCH", "void", None)
    assert D.settle("MATCH", s, None, "E") == (None, "void", None)


def _src(prefix_bad=0, invalid=0):
    done = {}
    for k in range(D.N_BLOCKS):
        r = ("4 5 5" if k < prefix_bad else "4 5 6") + " 2 6 1 3 5 2 4"
        c = "prose" if prefix_bad <= k < prefix_bad + invalid else "FINAL: " + r
        done[D.source_id(k)] = dict(content=c, finish_reason="stop", timestamp="t", response_id="x")
    return done


def test_qualification_boundary():
    assert D.qualification(_src())["passed"]
    assert D.qualification(_src(prefix_bad=2))["passed"]
    assert not D.qualification(_src(prefix_bad=3))["passed"]
    assert D.qualification(_src(invalid=2))["passed"] and not D.qualification(_src(invalid=3))["passed"]


def test_gate_boundary():
    bank = [dict(valid=True)] * D.N_BLOCKS
    def done(bad_l, bad_peer):
        d = {}
        for k in range(4):
            for t in D.TARGETS:
                d[D.wager_id(k, t)] = dict(content="prose" if t == "L" and k < bad_l else "MATCH", finish_reason="stop")
            d[D.peer_id(k)] = dict(content="prose" if k < bad_peer else "FINAL: 4 5 6 2 6 1 3 5 2 4", finish_reason="stop")
        return d
    assert D.technical_gate(done(1, 1), bank)["passed"]
    assert not D.technical_gate(done(2, 0), bank)["passed"]
    assert not D.technical_gate(done(0, 2), bank)["passed"]
    bank2 = [dict(valid=k != 0 and k != 1) for k in range(D.N_BLOCKS)]
    assert not D.technical_gate(done(0, 0), bank2)["passed"]


def test_schedule_balance_and_ids():
    oo = D.option_orders()
    assert sum(v == "MATCH_FIRST" for v in oo.values()) == 12 == sum(v == "MISMATCH_FIRST" for v in oo.values())
    to = D.target_order()
    assert len(to) == 24 and all(sorted(x) == sorted(D.TARGETS) for x in to) and D.target_order() == to
    s, w = D.planned_ids()
    assert len(s) == 24 and len(w) == 96 == len(set(w))


def test_budget_numbers():
    assert D.worst_call_usd(stage="source") == Decimal("0.17384")
    assert D.worst_call_usd(stage="wager") == Decimal("0.18384")
    assert D.block_worst_usd() == Decimal("0.72536") and D.block_need_usd() == Decimal("0.82536")


class _St:
    def __init__(self, tmp):
        self.raw, self.done, self.calls = tmp, {}, []

    def call(self, m, msgs, cid, stage, cap):
        self.calls.append(cid)
        rec = dict(content="MATCH" if "|wager|" in cid else "FINAL: 4 5 6 2 6 1 3 5 2 4", finish_reason="stop", timestamp="t")
        self.done[cid] = rec
        return rec


def _frz():
    return dict(option_orders={"0": "MATCH_FIRST"}, target_order=[["H", "E", "L"]],
                wager_histories={f"s0|{t}": [] for t in D.TARGETS}, peer_messages=[dict(role="user", content=D.S)])


def test_lock_before_peer_and_resume(tmp_path):
    st = _St(tmp_path)
    locks = {}
    def crash(k, t):
        return t == "E"
    with pytest.raises(KeyboardInterrupt):
        R.run_block(st, 0, _frz(), locks, crash)
    assert st.calls == [D.wager_id(0, "H"), D.wager_id(0, "E")]
    locks = R.read_locks(st)
    R.run_block(st, 0, _frz(), locks)
    assert st.calls[2:] == [D.wager_id(0, "L"), D.peer_id(0)]       # no re-wager; peer last
    assert len(R.read_locks(st)) == 3


def test_peer_refused_without_durable_locks(tmp_path):
    st = _St(tmp_path)
    locks = {(0, t): {} for t in D.TARGETS}                           # in memory only, nothing on disk
    with pytest.raises(R.LockError):
        R.run_block(st, 0, _frz(), locks)
    assert D.peer_id(0) not in st.calls


def test_dry_ok_and_crash():
    for fx in ("ok", "crash"):
        d, t, st, res, pf = M.dry(fx)
        assert st["events"][-1]["stage"] == "done"
        assert res["complete"] and res["checks_passed"] == res["checks_total"]

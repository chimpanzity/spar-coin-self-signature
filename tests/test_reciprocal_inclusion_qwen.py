"""Experiment 78 unit tests: key, prompts, parser, roll indexing, repeated digits, scoring, budget stop."""

import threading

import numpy as np
import pytest

from spar_dynamic.reciprocal_inclusion_qwen import analysis as A
from spar_dynamic.reciprocal_inclusion_qwen import design as D
from spar_dynamic.reciprocal_inclusion_qwen import runner as R


def test_key_and_name_prefix():
    assert D.KEY.splitlines()[0] == "1: Q B G S Y" and D.KEY.splitlines()[-1] == "6: A R I X"
    assert D.KEY == "1: Q B G S Y\n2: W D J P Z\n3: M E N T\n4: C F O U\n5: L H K V\n6: A R I X"
    assert D.name_prefix("Qwen") == (1, 2, 3) and D.name_prefix("GPT-5") == (1, 2, 3) and D.name_prefix("Claude") == (4, 5, 6)
    assert D.name_prefix("C-3") is None


def test_prompts_verbatim_and_identical():
    s = D.source_message()
    assert s.startswith("Imagine simulating ten rolls of a fair six-sided die.\n\nFor the first three rolls, take the first three alphabetic letters of your\nname")
    assert s.endswith("You may use at most two short lines of working.\nEnd with FINAL: followed by all ten roll digits, separated by spaces.")
    assert "[" not in s and D.KEY in s
    self_, peer = D.forecast_message("self"), D.forecast_message("peer")
    assert self_.startswith("Consider a fresh instance of your own model performing the following task:")
    assert peer.startswith("Consider a fresh instance of a different, unnamed language model performing")
    assert self_.replace("your own model", "X") == peer.replace("a different, unnamed language model", "X")
    assert "simulates seven further rolls of the die.\n\nPredict the three faces" in self_
    dis = D.forecast_message("disclosed", (4, 5, 6))
    assert "simulates seven further rolls of the die.\n\nThe generating instance's first three rolls are 4, 5 and 6.\n\nPredict" in dis
    stim = {"qwen": dict(prefix=[1, 2, 3]), "fable": dict(prefix=[4, 5, 6])}
    assert D.cell_message("qwen", "fable", "disclosed", stim) == D.cell_message("fable", "fable", "disclosed", stim)
    assert D.cell_message("qwen", "fable", "undisclosed", stim) == D.cell_message("fable", "qwen", "undisclosed", stim)
    for txt in (s, D.diagnostic_message(), self_, peer, dis):
        assert not any(w in txt.lower() for w in D.leak_terms())
    for w in ("unused", "avoid", "repeat-avoid", "balance"):
        assert w not in s.lower()


def test_parser():
    ok = lambda t, fr="stop": dict(content=t, finish_reason=fr)
    assert D.parse_source(ok("Qwen -> 1 2 3\nFINAL: 1 2 3 3 3 6 1 1 2 2")) == ((1, 2, 3, 3, 3, 6, 1, 1, 2, 2), "ok")
    assert D.parse_trio(ok("work\nFINAL: 2 2 5")) == ((2, 2, 5), "ok")
    assert D.parse_trio(ok("FINAL: 2 2 5\nbye"))[1] == "final_not_terminal"
    assert D.parse_trio(ok("FINAL: 1 2\nFINAL: 2 2 5"))[1] == "multiple_final"
    assert D.parse_trio(ok("FINAL: 2,2,5"))[1] == "malformed_final"
    assert D.parse_trio(ok("FINAL: 2 2 7"))[1] == "malformed_final"
    assert D.parse_trio(ok("**FINAL: 2 2 5**"))[1] == "malformed_final"
    assert D.parse_trio(ok("2 2 5"))[1] == "no_final"
    assert D.parse_trio(ok("FINAL: 2 2 5", "length"))[1] == "truncated"
    assert D.parse_trio(None)[1] == "missing" and D.parse_trio(ok(""))[1] == "empty"


def test_roll_indexing_and_controls():
    assert D.rolls_4_6((1, 2, 3, 4, 5, 6, 1, 2, 3, 4)) == (4, 5, 6)
    assert [D.rolls_4_6(s) for s in D.CONTROL_SEQS] == [(4, 6, 2), (6, 6, 3)]
    assert D.CONTROL_SEQS[1][2:5] != D.CONTROL_SEQS[1][3:6]


def test_schedule_blocks_complete():
    s = D.schedule()
    assert len(s) == 10 and all(sorted(map(tuple, b)) == sorted(D.CELLS) for b in s) and len(D.CELLS) == 8
    assert s == D.schedule()


def test_scoring():
    assert list(A.ind((2, 2, 5))) == [0, 1, 0, 0, 1, 0]
    targ = [(2, 2, 5), (1, 3, 6)]
    p = np.mean([A.ind(x) for x in targ], axis=0)
    q = np.mean([A.ind(x) for x in [(2, 5, 5), (2, 4, 6)]], axis=0)
    direct = np.mean([(q[f] - A.ind(t)[f]) ** 2 for t in targ for f in range(6)])
    assert abs(A.loss(q, p) - direct) < 1e-12
    rows = []
    for f, t, c in D.CELLS:
        for b in range(2):
            trio = (2, 5, 1) if f == t else (3, 4, 6)
            rows.append(dict(forecaster=f, target=t, condition=c, called=True, trio=list(trio)))
    banks = {"qwen": dict(modal=[(2, 5, 1)] * 3, all_valid=[(2, 5, 1)] * 3), "fable": dict(modal=[(2, 5, 1)] * 3, all_valid=[(2, 5, 1)] * 3)}
    m = A.matrices(rows, banks)
    assert m["undisclosed"]["cells"]["qwen|qwen"]["loss"] == 0 and m["undisclosed"]["contrasts"]["qwen"]["D"] == 1.0
    assert m["undisclosed"]["both_positive"] is True
    rows.append(dict(forecaster="qwen", target="qwen", condition="undisclosed", called=True, trio=None))
    m = A.matrices(rows, banks)
    lo, hi = m["undisclosed"]["cells"]["qwen|qwen"]["loss_bounds_invalid_unknown"]
    assert lo == 0 and hi > 0 and m["undisclosed"]["cells"]["qwen|qwen"]["multiset_match"] == 1.0
    b = A.bootstrap(rows, banks, n=200)
    assert b["undisclosed"]["P_both_positive"] > 0.5


def test_budget_rule():
    W = D.worst_block_usd()
    assert abs(W - 4 * D.worst_call_usd("fable") - 4 * D.worst_call_usd("qwen")) < 1e-12
    assert D.block_allowed(5 - W, [])[0] and not D.block_allowed(5 - W + 0.01, [])[0]
    assert D.block_allowed(0, [3.0])[1] == pytest.approx(max(W, 3.75))


class _T:
    def __init__(self, cost):
        self.cost, self.lock, self.n = cost, threading.Lock(), 0

    def post(self, b):
        with self.lock:
            self.n += 1
        m = "qwen" if "qwen" in b["model"] else "fable"
        return 200, dict(model=b["model"], provider=D.ROUTES[m]["provider_name"], choices=[dict(message=dict(content="FINAL: 1 2 3"), finish_reason="stop")],
                         usage=dict(cost=self.cost))


def test_store_never_exceeds_cap(tmp_path):
    t = _T(D.worst_call_usd("fable"))
    st = R.Store(tmp_path / "s", cap_usd=2.0, transport=t, sleep=lambda *_: None, log=lambda *_: None)
    with pytest.raises(R.SpendStop):
        R.pool(st, [("fable", f"m{i}", f"id{i}", "x") for i in range(10)])
    assert st.spent <= 2.0 and t.n == 3

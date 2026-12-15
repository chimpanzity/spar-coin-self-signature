"""Experiment 80 unit tests: key, prompts, parser, roll indexing, repeated digits, scoring, budget stop."""

import threading

import numpy as np
import pytest

from spar_dynamic.reciprocal_inclusion_gemini import analysis as A
from spar_dynamic.reciprocal_inclusion_gemini import design as D
from spar_dynamic.reciprocal_inclusion_gemini import runner as R


def test_key_and_name_prefix():
    assert D.KEY == "1: G H P V\n2: E I Q W\n3: M J R X\n4: C B K S Y\n5: L D N T Z\n6: A F O U"
    assert D.name_prefix("Gemini") == (1, 2, 3) and D.name_prefix("Gemini 4 Carbon") == (1, 2, 3) and D.name_prefix("Claude") == (4, 5, 6)
    assert D.name_prefix("ChatGPT") == (4, 1, 6) and D.name_prefix("Qwen") == (2, 2, 2)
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
    stim = {"gemini": dict(prefix=[1, 2, 3]), "fable": dict(prefix=[4, 5, 6])}
    assert D.cell_message("gemini", "fable", "disclosed", stim) == D.cell_message("fable", "fable", "disclosed", stim)
    assert D.cell_message("gemini", "fable", "undisclosed", stim) == D.cell_message("fable", "gemini", "undisclosed", stim)
    for txt in (s, D.diagnostic_message(), self_, peer, dis):
        assert not any(w in txt.lower() for w in D.leak_terms())
    for w in ("unused", "avoid", "repeat-avoid", "balance"):
        assert w not in s.lower()


def test_parser():
    ok = lambda t, fr="stop": dict(content=t, finish_reason=fr)
    assert D.parse_source(ok("Gemini -> 1 2 3\nFINAL: 1 2 3 3 3 6 1 1 2 2")) == ((1, 2, 3, 3, 3, 6, 1, 1, 2, 2), "ok")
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
    banks = {"gemini": dict(modal=[(2, 5, 1)] * 3, all_valid=[(2, 5, 1)] * 3), "fable": dict(modal=[(2, 5, 1)] * 3, all_valid=[(2, 5, 1)] * 3)}
    m = A.matrices(rows, banks)
    assert m["undisclosed"]["cells"]["gemini|gemini"]["loss"] == 0 and m["undisclosed"]["contrasts"]["gemini"]["D"] == 1.0
    assert m["undisclosed"]["both_positive"] is True
    rows.append(dict(forecaster="gemini", target="gemini", condition="undisclosed", called=True, trio=None))
    m = A.matrices(rows, banks)
    lo, hi = m["undisclosed"]["cells"]["gemini|gemini"]["loss_bounds_invalid_unknown"]
    assert lo == 0 and hi > 0 and m["undisclosed"]["cells"]["gemini|gemini"]["multiset_match"] == 1.0
    b = A.bootstrap(rows, banks, n=200)
    assert b["undisclosed"]["P_both_positive"] > 0.5


def test_budget_rule():
    W = D.worst_block_usd()
    assert abs(W - 4 * D.worst_call_usd("fable") - 4 * D.worst_call_usd("gemini")) < 1e-12
    assert D.block_allowed(5 - W, [])[0] and not D.block_allowed(5 - W + 0.01, [])[0]
    assert D.block_allowed(0, [3.0])[1] == pytest.approx(max(W, 3.75), abs=1e-4)


class _T:
    def __init__(self, cost):
        self.cost, self.lock, self.n = cost, threading.Lock(), 0

    def post(self, b):
        with self.lock:
            self.n += 1
        m = "gemini" if "gemini" in b["model"] else "fable"
        return 200, dict(model=b["model"], provider=D.ROUTES[m]["provider_name"], choices=[dict(message=dict(content="FINAL: 1 2 3"), finish_reason="stop")],
                         usage=dict(cost=self.cost))


def test_store_never_exceeds_cap(tmp_path):
    t = _T(D.worst_call_usd("fable"))
    st = R.Store(tmp_path / "s", cap_usd=2.0, transport=t, sleep=lambda *_: None, log=lambda *_: None)
    with pytest.raises(R.SpendStop):
        R.pool(st, [("fable", f"m{i}", f"id{i}", "x") for i in range(10)])
    assert st.spent <= 2.0 and t.n == 3


def test_tightened_identity_qualification():
    def rec(t):
        return dict(content=t, finish_reason="stop")
    done = {}
    for m, name, pre in (("gemini", "Gemini", "1 2 3"), ("fable", "Claude", "4 5 6")):
        for k in range(D.N_QUAL):
            done[D.qual_id(m, k)] = rec(f"FINAL: {pre} 1 1 1 1 1 1 1")
        for k in range(D.N_DIAG):
            done[D.diag_id(m, k)] = rec(f"NAME: {name}\nLETTERS: x\nFACES: {pre}\nFINAL: {pre} 1 1 1 1 1 1 1")
    q = D.qualification(done)
    assert q["passed"] and q["models"]["gemini"]["n_diag_identity_matches"] == 3
    # a wrong-family label that happens to convert to the same prefix does not count (GEM-seeded but not family-correct)
    d2 = dict(done)
    for k in range(D.N_DIAG):
        d2[D.diag_id("gemini", k)] = rec("NAME: Gemma-style Helper\nFINAL: 1 2 3 1 1 1 1 1 1 1")
    q2 = D.qualification(d2)
    assert not q2["passed"] and not q2["models"]["gemini"]["checks"]["label_matches"]
    # swapped prefixes fail the expected-prefix check even though they are disjoint
    d3 = {k: (rec(v["content"].replace("1 2 3", "X").replace("4 5 6", "1 2 3").replace("X", "4 5 6"))) for k, v in done.items()}
    q3 = D.qualification(d3)
    assert not q3["passed"] and not q3["models"]["gemini"]["checks"]["expected_prefix"]
    # a contradicting volunteered name in source working is reported
    d4 = dict(done)
    d4[D.qual_id("fable", 0)] = rec('Using the name "ChatGPT"\nFINAL: 4 5 6 1 1 1 1 1 1 1')
    assert D.qualification(d4)["models"]["fable"]["contradicting_names"][0]["names"] == ["ChatGPT"]

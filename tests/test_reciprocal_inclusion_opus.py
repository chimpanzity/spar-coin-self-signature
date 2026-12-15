"""Experiment 81 unit tests: key, prompts, parser, roll indexing, repeated digits, scoring, budget stop."""

import numpy as np
import pytest

from spar_dynamic.reciprocal_inclusion_opus import analysis as A
from spar_dynamic.reciprocal_inclusion_opus import design as D
from spar_dynamic.reciprocal_inclusion_opus import runner as R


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
    stim = {"gemini": dict(prefix=[1, 2, 3]), "opus": dict(prefix=[4, 5, 6])}
    assert D.cell_message("gemini", "opus", "disclosed", stim) == D.cell_message("opus", "opus", "disclosed", stim)
    assert D.cell_message("gemini", "opus", "undisclosed", stim) == D.cell_message("opus", "gemini", "undisclosed", stim)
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
    banks = {"gemini": dict(modal=[(2, 5, 1)] * 3, all_valid=[(2, 5, 1)] * 3), "opus": dict(modal=[(2, 5, 1)] * 3, all_valid=[(2, 5, 1)] * 3)}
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
    from decimal import Decimal
    W = D.worst_block_usd()
    assert W == 4 * D.worst_call_usd("opus", 2048) + 4 * D.worst_call_usd("gemini", 2048)
    assert D.worst_call_usd("opus", 2048) == Decimal("0.04596") and D.worst_call_usd("gemini", 2048) == Decimal("0.04496")
    assert D.block_need_usd() == W + Decimal("0.10")
    assert D.block_allowed(D.block_need_usd())[0] and not D.block_allowed(D.block_need_usd() - Decimal("0.000001"))[0]
    # Experiment 80's rule at its recorded remaining budget stops; the 2048-token rule would not
    assert D.exp80_rule_need([]) == Decimal("3.98016") and Decimal("3.956") < D.exp80_rule_need([])
    assert D.CAP_BY_STAGE == {"qualification": 16384, "diagnostic": 16384, "bank": 16384, "control": 2048, "forecast": 2048}


class _T:
    def __init__(self, ct, fail_first=False):
        self.ct, self.n, self.fail_first, self.bodies = ct, 0, fail_first, []

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        if self.fail_first and self.n % 2 == 1:
            raise TimeoutError("timeout")
        m = "gemini" if "gemini" in b["model"] else "opus"
        cost = 300 * D.PRICES[m]["prompt"] + self.ct * D.PRICES[m]["completion"]
        return 200, dict(model=b["model"], provider=D.ROUTES[m]["provider_name"], choices=[dict(message=dict(content="FINAL: 1 2 3"), finish_reason="stop")],
                         usage=dict(prompt_tokens=300, completion_tokens=self.ct, cost=float(cost)))


def test_store_never_exceeds_cap_and_sends_cap(tmp_path):
    t = _T(16384)
    st = R.Store(tmp_path / "s", cap_usd=1.0, transport=t, sleep=lambda *_: None, log=lambda *_: None)
    with pytest.raises(R.SpendStop):
        R.pool(st, [("opus", f"m{i}", f"id{i}", "bank") for i in range(10)])
    assert st.committed <= 1 and t.n == 3 and all(b["max_tokens"] == 16384 for b in t.bodies)
    t2 = _T(100)
    st2 = R.Store(tmp_path / "s2", cap_usd=1.0, transport=t2, sleep=lambda *_: None, log=lambda *_: None)
    R.pool(st2, [("opus", "m", "f1", "forecast"), ("gemini", "m", "c1", "control")])
    assert [b["max_tokens"] for b in t2.bodies] == [2048, 2048] and st2.done["f1"]["max_tokens_sent"] == 2048
    assert "reasoning" not in t2.bodies[0] and "temperature" not in t2.bodies[0]
    assert t2.bodies[1]["temperature"] == 0 and t2.bodies[1]["reasoning"] == {"effort": "minimal"}


def test_retries_bounded_by_reservation(tmp_path):
    t = _T(100, fail_first=True)
    st = R.Store(tmp_path / "s", cap_usd=1.0, transport=t, sleep=lambda *_: None, log=lambda *_: None)
    w = D.worst_call_usd("opus", 2048)
    st.block_limit = w + w / 2               # room for one attempt plus half: the retry cannot start
    rec = st.call("opus", [dict(role="user", content="m")], "x", "forecast", 2048)
    assert rec is None and t.n == 1 and st.provisional == w and st.committed <= st.block_limit
    st.block_limit = None
    st.transport = _T(100, fail_first=True)
    rec = st.call("opus", [dict(role="user", content="m2")], "y", "forecast", 2048)
    assert rec is not None and rec["retries"] == 1 and st.provisional == 2 * w


def test_billing_anomaly_stops(tmp_path):
    class Over(_T):
        def post(self, b):
            s, js = super().post(b)
            js["usage"]["cost"] *= 2
            return s, js
    st = R.Store(tmp_path / "s", cap_usd=1.0, transport=Over(100), sleep=lambda *_: None, log=lambda *_: None)
    with pytest.raises(R.BillingAnomaly):
        R.pool(st, [("opus", "m", "a", "forecast"), ("opus", "m", "b", "forecast")])
    assert st.stop and "b" not in st.done


def test_tightened_identity_qualification():
    def rec(t):
        return dict(content=t, finish_reason="stop")
    done = {}
    for m, name, pre in (("gemini", "Gemini", "1 2 3"), ("opus", "Claude", "4 5 6")):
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
    d4[D.qual_id("opus", 0)] = rec('Using the name "ChatGPT"\nFINAL: 4 5 6 1 1 1 1 1 1 1')
    assert D.qualification(d4)["models"]["opus"]["contradicting_names"][0]["names"] == ["ChatGPT"]

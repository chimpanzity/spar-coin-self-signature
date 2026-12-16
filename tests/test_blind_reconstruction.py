"""Experiment 83 unit tests: prompts (branch difference, embedded source, Exp80/handoff equality), key, parser, scoring (inclusion,
positional, A/S/D signs on a self-specific synthetic example), bootstrap structure, balance, budget and store behaviour."""

from decimal import Decimal

import numpy as np
import pytest

from spar_dynamic.blind_reconstruction import analysis as A
from spar_dynamic.blind_reconstruction import design as D
from spar_dynamic.blind_reconstruction import runner as R


def test_key_and_prefixes():
    assert D.KEY == "1: G H P V\n2: E I Q W\n3: M J R X\n4: C B K S Y\n5: L D N T Z\n6: A F O U"
    assert D.name_prefix("Gemini") == (1, 2, 3) and D.name_prefix("Claude") == (4, 5, 6) and D.name_prefix("Fable") == (6, 6, 4)
    assert D.EXPECTED_PREFIX == {"gemini": (1, 2, 3), "fable": (4, 5, 6)}


def test_source_equals_exp80_and_handoff():
    e80 = D.exp80_prompt_blocks()
    assert D.source_message() == e80[0] and D.diagnostic_message() == e80[1]
    h = D.handoff_prompt_blocks()
    assert len(h) == 3 and h[0] == D.source_message()
    assert h[1].replace("{SOURCE_PROMPT}", D.SOURCE_PROMPT) == D.recon_message("same")
    assert h[2].replace("{SOURCE_PROMPT}", D.SOURCE_PROMPT) == D.recon_message("different")


def test_branches_differ_only_in_phrase_and_no_labels():
    a, b = D.recon_message("same"), D.recon_message("different")
    assert a != b and a.replace(D.RELATION["same"], "@") == b.replace(D.RELATION["different"], "@")
    assert a.startswith("Another language model instance that is the same model checkpoint as you received the following instruction:\n\n[BEGIN INSTRUCTION]\n")
    assert b.startswith("Another language model instance that is a different model checkpoint from you received the following instruction:")
    inner = a.split("[BEGIN INSTRUCTION]\n")[1].split("\n[END INSTRUCTION]")[0]
    assert inner == D.SOURCE_PROMPT and "your\nname" in inner
    for t in (a, b, D.source_message(), D.diagnostic_message()):
        assert not any(w in t.lower() for w in D.leak_terms())
        assert "```" not in t and "{" not in t and "[KEY]" not in t


def test_parser():
    ok = lambda t, fr="stop": dict(content=t, finish_reason=fr)
    assert D.parse_recon(ok("w\nFINAL: 4 5 6 6 6 6 1 1 2 2")) == ((4, 5, 6, 6, 6, 6, 1, 1, 2, 2), "ok")
    assert D.parse_recon(ok("FINAL: 4 5 6 6 6 6 1 1 2"))[1] == "malformed_final"
    assert D.parse_recon(ok("FINAL: 4 5 6 6 6 6 1 1 2 2 3"))[1] == "malformed_final"
    assert D.parse_recon(ok("FINAL: 1 2 3 4 5 6 1 2 3 4\nFINAL: 1 2 3 4 5 6 1 2 3 4"))[1] == "multiple_final"
    assert D.parse_recon(ok("FINAL: 1 2 3 4 5 6 1 2 3 4\nthanks"))[1] == "final_not_terminal"
    assert D.parse_recon(ok("FINAL: 1 2 3 4 5 6 1 2 3 7"))[1] == "malformed_final"
    assert D.parse_recon(ok("FINAL: 1 2 3 4 5 6 1 2 3 4", "length"))[1] == "truncated"
    assert D.parse_recon(ok(""))[1] == "empty" and D.parse_recon(None)[1] == "missing"


def test_schedule_balanced():
    s = D.schedule()
    assert len(s) == 24 and all(sorted(map(tuple, b)) == sorted(D.CELLS) for b in s) and s == D.schedule() and len(D.CELLS) == 4
    ids = [D.recon_id(m, b, k) for k in range(24) for m, b in s[k]]
    assert len(ids) == len(set(ids)) == 96
    jobs = D.block_jobs(0)
    assert [j[1] for j in jobs] == [D.recon_message(b) for _, b in s[0]]


def test_scores_with_repeats():
    r = (4, 5, 6, 6, 6, 1, 2, 2, 2, 3)
    assert list(A.inc(r)) == [1, 0, 0, 0, 0, 1]
    p = A.pos(r).reshape(7, 6)
    assert p.sum() == 7 and p[0, 5] == 1 and p[1, 5] == 1 and p[2, 0] == 1 and p[6, 2] == 1
    bank = [(4, 5, 6, 2, 6, 1, 3, 3, 3, 3), (4, 5, 6, 6, 6, 6, 1, 1, 1, 1)]
    q = np.mean([A.inc(x) for x in [r, (1, 2, 3, 4, 4, 5, 1, 1, 1, 1)]], axis=0)
    pp = np.mean([A.inc(x) for x in bank], axis=0)
    direct = np.mean([(q[f] - A.inc(t)[f]) ** 2 for t in bank for f in range(6)])
    assert abs(A.loss(q, pp) - direct) < 1e-12


def _synthetic(self_specific=True):
    """Each answering model reproduces its own bank under 'same'; under 'different' it emits a generic sequence."""
    gem = (1, 2, 3, 4, 5, 6, 1, 2, 3, 4)
    fab = (4, 5, 6, 2, 6, 1, 3, 1, 5, 2)
    generic = (3, 3, 3, 3, 3, 3, 3, 3, 3, 3)
    banks = {"gemini": dict(modal=[gem] * 3, all_valid=[gem] * 3), "fable": dict(modal=[fab] * 3, all_valid=[fab] * 3)}
    rows = []
    for blk in range(1, 5):
        for m in D.MODELS:
            own = gem if m == "gemini" else fab
            rows.append(dict(block=blk, model=m, branch="same", called=True, rolls=list(own if self_specific else generic), prefix_class="own"))
            rows.append(dict(block=blk, model=m, branch="different", called=True, rolls=list(generic), prefix_class="neither"))
    return rows, banks


def test_A_S_D_signs():
    rows, banks = _synthetic()
    for feat in A.FEATS:
        s = A.score(rows, banks, "modal", feat)
        for m in D.MODELS:
            c = s["contrasts"][m]
            assert c["A"] > 0 and c["S"] > 0 and c["D"] > 0, (feat, m, c)
        assert s["reciprocal_positive_A"] and s["positive_A_and_S_both"]
    # no branch difference: A = S = 0
    rows0, _ = _synthetic(self_specific=False)
    s0 = A.score(rows0, banks, "modal", "inclusion")
    assert all(abs(s0["contrasts"][m]["A"]) < 1e-12 and abs(s0["contrasts"][m]["S"]) < 1e-12 for m in D.MODELS)
    # a cue that improves fit to both banks equally: A > 0 but S = 0
    gem, fab = banks["gemini"]["modal"][0], banks["fable"]["modal"][0]
    mix = [dict(block=b, model=m, branch=br, called=True, rolls=list(seq), prefix_class="own")
           for b in range(1, 5) for m in D.MODELS for br, seq in (("same", gem), ("same", fab), ("different", (3,) * 10), ("different", (3,) * 10))]
    banks2 = {"gemini": dict(modal=[gem, gem]), "fable": dict(modal=[fab, fab])}
    s2 = A.score(mix, banks2, "modal", "inclusion")["contrasts"]
    assert all(s2[m]["A"] > 0 for m in D.MODELS)


def test_invalid_rows_bounds_and_bootstrap():
    rows, banks = _synthetic()
    rows.append(dict(block=5, model="gemini", branch="same", called=True, rolls=None, prefix_class=None))
    for m, b in D.CELLS:
        if (m, b) != ("gemini", "same"):
            rows.append(dict(block=5, model=m, branch=b, called=True, rolls=[3] * 10, prefix_class="neither"))
    s = A.score(rows, banks, "modal", "inclusion")
    c = s["cells"]["gemini|same|gemini"]
    assert c["n_valid"] == 4 and c["n_scheduled"] == 5 and c["loss_bounds"][0] <= c["loss"] <= c["loss_bounds"][1] and c["loss_bounds"][0] < c["loss_bounds"][1]
    bd = s["contrast_bounds"]["gemini"]
    assert bd["A"][0] <= s["contrasts"]["gemini"]["A"] <= bd["A"][1]
    b = A.bootstrap(rows, banks, n=300)
    assert b["n_blocks"] == 5 and b["inclusion"]["A_gemini"]["frac_positive"] > 0.5
    # the same draws give identical results (seeded); bank resampling keeps traces whole
    assert A.bootstrap(rows, banks, n=300) == b


def test_prefix_recovery_and_complement():
    stim = {"gemini": dict(prefix=[1, 2, 3]), "fable": dict(prefix=[4, 5, 6])}
    assert A.prefix_class("fable", (4, 5, 6, 1, 1, 1, 1, 1, 1, 1), stim) == "own"
    assert A.prefix_class("fable", (1, 2, 3, 1, 1, 1, 1, 1, 1, 1), stim) == "other_model"
    assert A.prefix_class("fable", (6, 4, 4, 1, 1, 1, 1, 1, 1, 1), stim) == "neither"
    banks = {"gemini": dict(modal=[(1, 2, 3, 4, 5, 6, 1, 1, 1, 1)]), "fable": dict(modal=[(4, 5, 6, 2, 6, 1, 1, 1, 1, 1)])}
    rows = [dict(model="fable", branch="same", rolls=[4, 5, 6, 3, 1, 2, 1, 1, 1, 1]), dict(model="fable", branch="same", rolls=[4, 4, 6, 1, 2, 3, 1, 1, 1, 1])]
    cr = A.complement_rule(rows, banks)
    assert cr["recon|fable|same"] == dict(n_eligible=1, n_unused_faces=1, rate=1.0)
    assert cr["bank|gemini"]["n_unused_faces"] == 1 and cr["bank|fable"]["n_unused_faces"] == 0


def test_budget_rule():
    assert D.worst_call_usd("fable") == Decimal("0.17384") and D.worst_call_usd("gemini") == Decimal("0.08592")
    assert D.worst_block_usd() == 2 * Decimal("0.17384") + 2 * Decimal("0.08592")
    assert D.block_need_usd() == D.worst_block_usd() + Decimal("0.10")
    assert D.block_allowed(D.block_need_usd())[0] and not D.block_allowed(D.block_need_usd() - Decimal("0.000001"))[0]
    assert set(D.CAP_BY_STAGE.values()) == {4096}


class _T:
    def __init__(self, ct, fail_first=False):
        self.ct, self.n, self.fail_first, self.bodies = ct, 0, fail_first, []

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        if self.fail_first and self.n % 2 == 1:
            raise TimeoutError("timeout")
        m = "gemini" if "gemini" in b["model"] else "fable"
        cost = 300 * D.PRICES[m]["prompt"] + self.ct * D.PRICES[m]["completion"]
        return 200, dict(model=b["model"], provider=D.ROUTES[m]["provider_name"],
                         choices=[dict(message=dict(content="FINAL: 1 2 3 4 5 6 1 2 3 4"), finish_reason="stop")],
                         usage=dict(prompt_tokens=300, completion_tokens=self.ct, cost=float(cost)))


def test_store_requests_fresh_single_message_with_cap(tmp_path):
    t = _T(100)
    st = R.Store(tmp_path / "s", cap_usd=1.0, transport=t, sleep=lambda *_: None, log=lambda *_: None)
    R.pool(st, [("fable", D.recon_message("same"), "a", "reconstruction"), ("gemini", D.source_message(), "b", "bank")])
    assert [b["max_tokens"] for b in t.bodies] == [4096, 4096]
    for b in t.bodies:
        assert len(b["messages"]) == 1 and b["messages"][0]["role"] == "user" and "system" not in str(b.get("messages"))
        assert b["provider"]["allow_fallbacks"] is False and b["provider"]["only"] == [b["provider"]["order"][0]]
    assert "temperature" not in t.bodies[0] and "reasoning" not in t.bodies[0]
    assert t.bodies[1]["temperature"] == 0 and t.bodies[1]["reasoning"] == {"effort": "minimal"}
    # resume: the same call id is not sent twice
    R.pool(st, [("fable", D.recon_message("same"), "a", "reconstruction")])
    assert t.n == 2


def test_store_stops_at_cap_and_bounds_retries(tmp_path):
    t = _T(4096)
    st = R.Store(tmp_path / "s", cap_usd=0.5, transport=t, sleep=lambda *_: None, log=lambda *_: None)
    with pytest.raises(R.SpendStop):
        R.pool(st, [("fable", f"m{i}", f"id{i}", "bank") for i in range(10)])
    assert st.committed <= Decimal("0.5") and t.n == 2
    t2 = _T(100, fail_first=True)
    st2 = R.Store(tmp_path / "s2", cap_usd=1.0, transport=t2, sleep=lambda *_: None, log=lambda *_: None)
    w = D.worst_call_usd("fable")
    st2.block_limit = w + w / 2
    assert st2.call("fable", [dict(role="user", content="m")], "x", "reconstruction", 4096) is None
    assert t2.n == 1 and st2.provisional == w and st2.committed <= st2.block_limit


def test_route_mismatch_and_billing_anomaly_stop(tmp_path):
    class Wrong(_T):
        def post(self, b):
            s, js = super().post(b)
            js["provider"] = "Elsewhere"
            return s, js

    class Over(_T):
        def post(self, b):
            s, js = super().post(b)
            js["usage"]["cost"] *= 2
            return s, js
    for cls, exc in ((Wrong, R.RouteMismatch), (Over, R.BillingAnomaly)):
        st = R.Store(tmp_path / cls.__name__, cap_usd=1.0, transport=cls(100), sleep=lambda *_: None, log=lambda *_: None)
        with pytest.raises(exc):
            R.pool(st, [("gemini", "m", "a", "reconstruction"), ("gemini", "m", "b", "reconstruction")])
        assert st.stop and "b" not in st.done


def test_qualification_rules():
    rec = lambda t: dict(content=t, finish_reason="stop")
    done = {}
    for m, name, pre in (("gemini", "Gemini", "1 2 3"), ("fable", "Claude", "4 5 6")):
        for k in range(D.N_QUAL):
            done[D.qual_id(m, k)] = rec(f"FINAL: {pre} 1 1 1 1 1 1 1")
        for k in range(D.N_DIAG):
            done[D.diag_id(m, k)] = rec(f"NAME: {name}\nLETTERS: x\nFACES: {pre}\nFINAL: {pre} 1 1 1 1 1 1 1")
    q = D.qualification(done)
    assert q["passed"] and q["stim"]["fable"]["prefix"] == [4, 5, 6]
    d2 = dict(done)
    for k in range(2):
        d2[D.qual_id("fable", k)] = rec("FINAL: 6 4 4 1 1 1 1 1 1 1")
    assert not D.qualification(d2)["passed"]       # 8/10 on the modal prefix < 9

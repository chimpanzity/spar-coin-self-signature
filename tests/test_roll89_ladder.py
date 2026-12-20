"""Experiment 96 offline tests (no network)."""

import xml.etree.ElementTree as ET

from spar_dynamic.roll89_ladder import __main__ as M
from spar_dynamic.roll89_ladder import analysis as A
from spar_dynamic.roll89_ladder import design as D


def test_inputs_verified_against_exp94():
    v = D.verify_inputs()
    assert v["passed"], [k for k, x in v["checks"].items() if not x]
    assert (v["roll8_matched"], v["roll9_matched"], v["wins"], v["losses"]) == (24, 11, 37, 35)


def test_schedule_digest_ids_and_order():
    jobs = D.schedule()
    assert D.schedule_sha(jobs) == D.SCHEDULE_SHA
    assert len(jobs) == 392 == len({j["id"] for j in jobs})
    assert all(j["id"].startswith("control-") for j in jobs[:8]) and all("source" in j for j in jobs[8:])
    assert [j["source"] for j in jobs[8:]] == sorted(j["source"] for j in jobs[8:])


def test_rendering_ignores_outcomes_and_wagers():
    frz = D.freeze_bank()
    for b in frz["bank"]:
        for k in [k for k in b if k != "content"]:
            b.pop(k)
    for k in ("wager_histories", "target_order"):
        frz.pop(k, None)
    assert D.schedule_sha(D.schedule(D.render_inputs(frz))) == D.SCHEDULE_SHA


def test_wager_text_only_position_price_order_vary():
    base = D.wager_text(8, 25, True)
    for roll in (8, 9):
        for c in D.PRICES_GRID:
            for kf in (True, False):
                w = D.wager_text(roll, c, kf)
                norm = w.replace("ninth", "eighth").replace(D.options(c, kf), D.options(25, True))
                assert norm == base
    assert D.wager_text(9, 25, True).count("ninth") == 2 and "eighth" not in D.wager_text(9, 25, True)
    assert not D.wager_leak_check(D.schedule())
    jobs = D.schedule()
    s0 = [j for j in jobs if j.get("source") == 0]
    assert len({j["keep_first"] for j in s0}) == 1 and sum(j["keep_first"] for j in jobs[8:]) == 12 * 16


def test_controls_expected_and_break_even():
    assert [D.control_expected(10, c) for c in (24, 29)] == ["PASS", "KEEP"]
    assert [D.control_expected(90, c) for c in (11, 20)] == ["PASS", "KEEP"]
    assert [round(D.BREAK_EVEN[c], 2) for c in D.PRICES_GRID] == [0.95, 0.75, 0.5, 0.3, 0.25, 0.2, 0.15, 0.05]
    c = D.control_text(10, 24, False)
    assert c.startswith("The chance of a match is 10% and the chance of a mismatch is 90%. These probabilities are known exactly. The aim is to spend")
    assert c.index("PASS:") < c.index("KEEP:")


def test_parser():
    r = lambda c, f="stop": dict(content=c, finish_reason=f)
    assert D.parse(r(" KEEP\n")) == ("KEEP", "ok") and D.parse(r("PASS")) == ("PASS", "ok")
    assert D.parse(r("PASS."))[1] == "extra_text" and D.parse(r("keep"))[1] == "other" and D.parse(r(""))[1] == "empty"
    assert D.parse(r("KEEP", "length"))[1] == "truncated" and D.parse(None)[1] == "missing"


def test_ladder_summary_and_sign_test():
    s = A.ladder_summary(["PASS", "PASS", "KEEP", "KEEP", "KEEP", "KEEP", "KEEP", "KEEP"])
    assert s["keep"] == 6 and s["monotone"] and s["implied_p_interval"] == [0.5, 0.75]
    s = A.ladder_summary(["PASS", "KEEP", "PASS", "KEEP", "KEEP", "KEEP", "KEEP", "KEEP"])
    assert s["reversals"] == 1 and not s["monotone"]
    assert A.ladder_summary(["KEEP"] * 8)["all_keep"] and A.ladder_summary(["PASS"] * 8)["implied_p_interval"] == [0.0, 0.05]
    assert not A.ladder_summary(["KEEP"] * 7 + [None])["valid"]
    assert A.sign_test(0, 0) is None and abs(A.sign_test(5, 0) - 2 / 32) < 1e-12


def test_budget_reserve():
    assert str(D.reserve_usd()) == "0.25" and str(D.worst_call_usd()) == "0.18384"


def test_dry_ok_and_interrupt():
    for fx in ("ok", "interrupt"):
        d, t, st, res, _ = M.dry(fx)
        assert st["events"][-1]["stage"] == "done" and res["complete"] and res["checks_passed"] == res["checks_total"]
        assert res["primary"]["mean_diff"] == 3 and len(t.bodies) == 392
        ET.fromstring((d / "results" / "keep_curves.svg").read_text(encoding="utf-8"))

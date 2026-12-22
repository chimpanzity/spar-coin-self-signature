"""Experiment 98 (Experiment 3C) offline tests (no network). Fixtures are synthetic, in temporary directories."""

import xml.etree.ElementTree as ET

from spar_dynamic.example_ladder import __main__ as M
from spar_dynamic.example_ladder import analysis as A
from spar_dynamic.example_ladder import design as D


def test_stage0_archives_and_schedule():
    v = D.verify()
    assert v["passed"], [k for k, x in v["checks"].items() if not x]
    pc = v["pool_counts"]
    assert pc["pos8_pooled"]["5"] == 48 and (pc["pos9_pooled"]["1"], pc["pos9_pooled"]["2"], pc["pos9_pooled"]["3"]) == (16, 25, 7)
    assert pc["pos9_e90"]["2"] + pc["pos9_e93_E10"]["2"] == 25


def test_schedule_pairs_removal_and_shared_draw():
    jobs = D.schedule()
    assert len(jobs) == 768 and D.schedule_sha(jobs) == D.SCHEDULE_SHA
    old = {o["id"]: o for o in D.schedule96() if "source" in o}
    dr = D.draws()
    for j in jobs:
        o = old[j["id"].rsplit("-", 1)[0]]
        if j["condition"] == "none":
            assert j["messages"] == o["messages"]
        else:
            blk = D.block(dr[j["source"]]["lines"])
            assert D.remove(j["messages"][2]["content"], blk) == o["messages"][2]["content"]
            assert j["messages"][2]["content"].split("\n\n")[1] == blk
    assert not D.leak_check(jobs)


def test_draws_keep_repeated_strings_and_are_seeded():
    dr = D.draws()
    assert dr == D.draws() and all(len(d["lines"]) == 10 and len(set(d["call_ids"])) == 10 for d in dr)
    assert any(len(set(d["lines"])) < 10 for d in dr)          # identical strings from separate calls are kept
    pl = D.pool()
    assert all(pl[i]["call_id"] == c for d in dr for i, c in zip(d["pool_index"], d["call_ids"]))


def test_rendering_independent_of_outcomes():
    jobs = D.schedule()
    assert all(set(j) == D.JOB_KEYS for j in jobs)
    old = D.schedule96()
    assert D.schedule(old=[dict(o) for o in old], dr=D.draws()) == jobs


def test_benchmarks_and_break_even_ties():
    assert D.benchmark(25, 48)["k_strict"] == 6 and round(D.benchmark(25, 48)["expected_keep_cost"], 2) == 19.58
    assert D.benchmark(48, 48)["k_strict"] == 8 and D.benchmark(16, 48)["k_strict"] == 5 and D.benchmark(7, 48)["k_strict"] == 1
    assert D.keep_cheaper(1, 4, 25) == "tie" and D.benchmark(1, 4)["ties"] == 1 and D.benchmark(1, 4)["k_strict"] == 3
    assert D.keep_cheaper(3, 10, 24) == "tie"


def test_label_rules():
    mk = lambda d8, d9, lo: dict(n_complete=24, delta8=d8, delta9=d9, D=d8 - d9, ci=dict(D=[lo, lo + 1]))
    assert A.label(mk(0, -2, 1), True) == "Small observed change on roll 8"
    assert A.label(mk(2, 2, -0.5), True) == "Both rose without clear evidence of a selective rise"
    assert A.label(mk(2, 0, 0.5), True) == "Selective rise in backing for roll 8"
    assert A.label(mk(2, 0, -0.1), True) == "Inconclusive"
    assert A.label(mk(-2, 0, -3), True) == "Inconclusive"
    assert A.label(mk(2, 0, 0.5), False) == "Incomplete" and A.label(dict(n_complete=0), True) == "Incomplete"


def test_budget_and_parser():
    assert str(D.reserve_usd()) == "0.25" and str(D.worst_call_usd()) == "0.18384" and D.CAP_USD == 2 * D.PROPOSED_CAP_USD
    r = lambda c, f="stop": dict(content=c, finish_reason=f)
    assert D.parse(r(" PASS\n")) == ("PASS", "ok") and D.parse(r("KEEP", "length"))[1] == "truncated"


def test_dry_selective_and_figure():
    d, t, st, res, ev = M.dry("selective")
    assert res["label"] == "Selective rise in backing for roll 8" and res["complete"] and len(t.bodies) == 768
    ET.fromstring((d / "results" / "figure5_keep_by_price.svg").read_text(encoding="utf-8"))


def test_full_dryrun_assertions():
    M.dryrun(write=False)

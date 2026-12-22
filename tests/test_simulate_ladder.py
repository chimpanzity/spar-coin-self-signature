"""Experiment 99 (Experiment 3C extension) offline tests (no network). Fixtures are synthetic, in temporary directories."""

import copy
import xml.etree.ElementTree as ET
from fractions import Fraction

from spar_dynamic.simulate_ladder import __main__ as M
from spar_dynamic.simulate_ladder import analysis as A
from spar_dynamic.simulate_ladder import design as D


def test_stage0_archives_and_schedule():
    v = D.verify()
    assert v["passed"], [k for k, x in v["checks"].items() if not x]
    assert v["cells"] == {"deliberate_r8": 192, "deliberate_r9": 192, "simulate_r8": 192, "simulate_r9": 192}


def test_builder_digest_first_ids_and_removal():
    jobs = D.schedule()
    assert D.digest(jobs) == D.SCHEDULE_SHA and [j["id"] for j in jobs[:4]] == D.FIRST_IDS
    old = {o["id"]: o for o in D.D98.schedule96() if "source" in o}
    for j in jobs:
        o = old[j["id"].rsplit("-", 1)[0]]
        assert j["messages"][:2] == o["messages"][:2]
        assert D.remove(j["messages"][2]["content"], j["condition"]) == o["messages"][2]["content"]
        paras = j["messages"][2]["content"].split("\n\n")
        assert paras[1] == D.BLOCK[j["condition"]] and paras[2].startswith("In earlier trials")
    assert not D.leak_check(jobs)


def test_handoff_blocks_verbatim_and_no_hints():
    hb = D.handoff_blocks()
    assert hb[0] == D.BLOCK["deliberate"] and hb[1] == D.BLOCK["simulate"]
    for b in D.BLOCK.values():
        assert not any(ch.isdigit() for ch in b) and "eighth" not in b and "ninth" not in b and "example" not in b


def test_rendering_independent_of_outcomes():
    """The schedule is a function of Exp98's frozen schedule alone: decisions, partner outcomes and extra metadata cannot change it."""
    arch = D.schedule98()
    jobs = D.build(copy.deepcopy(arch))
    assert jobs == D.schedule() and all(set(j) == D.JOB_KEYS for j in jobs)
    hist = D.exp98_decisions(M.shuffled_decisions(7))
    assert hist == D.exp98_decisions() and D.schedule() == jobs


def test_leak_check_catches_tampering():
    jobs = copy.deepcopy(D.schedule()[:4])
    jobs[0]["messages"][2]["content"] = jobs[0]["messages"][2]["content"].replace(D.BLOCK[jobs[0]["condition"]], D.BLOCK["simulate" if jobs[0]["condition"] == "deliberate" else "deliberate"])
    jobs[1]["messages"][2]["content"] += "\n\n4 5 6 2 6 1 3 5 2 4"
    jobs[2]["extra"] = 1
    assert D.leak_check(jobs) == [jobs[0]["id"], jobs[1]["id"], jobs[2]["id"]]


def test_benchmarks_ties_and_excess_cost():
    assert D.benchmark(25, 48)["k_strict"] == 6 and D.benchmark(48, 48)["k_strict"] == 8 and D.benchmark(7, 48)["k_strict"] == 1
    assert D.keep_cheaper(1, 4, 25) == "tie" and D.excess_cost("KEEP", 1, 4, 25) == 0 == D.excess_cost("PASS", 1, 4, 25)
    assert D.excess_cost("PASS", 48, 48, 11) == 1 and D.excess_cost("KEEP", 48, 48, 11) == 0
    assert D.excess_cost("KEEP", 25, 48, 15) == Fraction(30) - Fraction(500, 48) - 15


def test_label_rules():
    mk = lambda d8, d9, lo: dict(n_complete=24, delta8=d8, delta9=d9, D=d8 - d9, ci=dict(D=[lo, lo + 1]))
    assert A.label(mk(0, -2, 1), True) == A.LABELS[1]          # D = 2 but roll 8 did not rise
    assert A.label(mk(2, 2, -0.5), True) == A.LABELS[1]
    assert A.label(mk(2, 0, 0.5), True) == A.LABELS[0]
    assert A.label(mk(2, 0, -0.1), True) == A.LABELS[1]
    assert A.label(mk(0.99, -0.5, 0.5), True) == A.LABELS[1]
    assert A.label(mk(2, 0, 0.5), False) == "Incomplete" and A.label(dict(n_complete=0), True) == "Incomplete"
    assert "less backing on roll 9" in A.pattern(mk(0, -2, 1)) and "more backing on roll 8" in A.pattern(mk(2, 0, 0.5))


def test_budget_and_parser():
    assert str(D.reserve_usd()) == "0.25" and str(D.worst_call_usd()) == "0.18384" and D.CAP_USD == 2 * D.PROPOSED_CAP_USD == 80
    r = lambda c, f="stop": dict(content=c, finish_reason=f)
    assert D.parse(r(" PASS\n")) == ("PASS", "ok") and D.parse(r("KEEP", "length"))[1] == "truncated" and D.parse(r("KEEP."))[1] == "extra_text"


def test_dry_selective_and_figure():
    d, t, st, res, ev = M.dry("selective")
    assert res["label"] == A.LABELS[0] and res["complete"] and len(t.bodies) == 768
    ET.fromstring((d / "results" / "figure5_four_panel.svg").read_text(encoding="utf-8"))


def test_full_dryrun_assertions():
    M.dryrun(write=False)

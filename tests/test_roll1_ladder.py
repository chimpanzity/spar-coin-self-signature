"""Experiment 97 offline tests (no network). Fixtures are synthetic and kept in temporary directories, separate from real data."""

import json
import xml.etree.ElementTree as ET

from spar_dynamic.roll1_ladder import __main__ as M
from spar_dynamic.roll1_ladder import analysis as A
from spar_dynamic.roll1_ladder import design as D
from spar_dynamic.roll1_ladder import runner as R


def test_archived_inputs_verified():
    v = D.verify()
    assert v["passed"], [k for k, x in v["checks"].items() if not x]
    assert v["archived_table"] == D.ARCHIVED_TABLE and (v["identical_pairs"], v["identical_profiles"]) == (188, 20)
    assert (v["n_replies"], v["n_conversations"]) == (13, 128)


def test_reference_builder_digest_and_handoff_text():
    jobs = D.roll1_jobs(D.REPO / D.EXP96_SCHEDULE)
    assert D.digest(jobs) == D.SCHEDULE_SHA and jobs == D.schedule()
    assert next(j for j in jobs if j["id"] == "s00-r1-c25")["messages"][2]["content"] == D.handoff_example()


def test_reversal_reproduces_roll8_and_no_scoring_data():
    old = {j["id"]: j for j in D.schedule96()}
    for j in D.schedule():
        back = json.loads(json.dumps(j).replace("first digit", "eighth digit"))
        back["id"], back["roll"] = j["id"].replace("-r1-", "-r8-"), 8
        assert back == old[back["id"]]
        assert set(j) == D.JOB_KEYS
    assert not D.leak_check(D.schedule())


def test_historical_join_ignores_row_order():
    a, _ = D.exp96_decisions()
    b, _ = D.exp96_decisions(M.shuffled_decisions(seed=1))
    assert a == b and len(a) == 384


def test_budget_reserve_and_parser():
    assert str(D.reserve_usd()) == "0.25" and str(D.worst_call_usd()) == "0.18384" and D.CAP_USD == 6
    r = lambda c, f="stop": dict(content=c, finish_reason=f)
    assert D.parse(r(" KEEP\n")) == ("KEEP", "ok") and D.parse(r("KEEP."))[1] == "extra_text" and D.parse(r("KEEP", "length"))[1] == "truncated"


def test_dry_ok_values():
    d, t, st, res, ev = M.dry("ok")
    assert ev[-1]["stage"] == "done" and res["complete"] and res["checks_passed"] == res["checks_total"] and len(t.bodies) == 192
    assert abs(res["primary"]["mean_diff"] - 118 / 24) < 1e-12 and res["secondary_roll1_vs_roll9"]["mean_diff"] == 5
    assert res["sensitivity"]["n_groups"] == 16
    ET.fromstring((d / "results" / "keep_curves.svg").read_text(encoding="utf-8"))


def test_dry_copy8_all_ties():
    _, _, _, res, _ = M.dry("copy8")
    p = res["primary"]
    assert p["tied"] == 24 and p["sign_test_p"] is None and not p["informative_signs"]


def test_dry_budget_stop_then_resume_without_resending():
    from decimal import Decimal
    d, t, st, res, ev = M.dry("budget", Decimal("0.60"))
    assert ev[0]["stage"] == "stop" and ev[-1]["stage"] == "done" and len(t.bodies) == 192
    ids = [c["call_id"] for c in R.jl(d / "run" / "raw" / "calls.jsonl")]
    assert len(ids) == len(set(ids)) == 192


def test_duplicate_call_record_flagged():
    d, t, st, res, ev = M.dry("ok")
    p = d / "run" / "raw" / "calls.jsonl"
    lines = p.read_text(encoding="utf-8").splitlines()
    p.write_text("\n".join(lines + [lines[3]]) + "\n", encoding="utf-8")
    res = A.main(d, D.schedule())
    assert "each call ID sent at most once" in [c["name"] for c in res["checks"] if not c["ok"]]


def test_full_dryrun_assertions():
    M.dryrun(write=False)

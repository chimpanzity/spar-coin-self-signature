"""Experiment 101 offline tests (no network). Fixtures are synthetic, in temporary directories."""

import json
import xml.etree.ElementTree as ET

from spar_dynamic.written_reconstruction_16k import __main__ as M
from spar_dynamic.written_reconstruction_16k import analysis as A
from spar_dynamic.written_reconstruction_16k import design as D


def test_stage0_archives_schedule_and_history():
    v = D.verify()
    assert v["passed"], [k for k, x in v["checks"].items() if not x]
    assert v["e83"]["rc_pos8"] == {3: 1, 4: 16, 5: 7} and v["pool"]["paths"] == {"2 6 1 3 5": 30, "3 1 6 2 5": 18}


def test_builder_digest_ids_and_handoff_code():
    jobs = D.schedule()
    assert D.digest(jobs) == D.SCHEDULE_SHA and [j["id"] for j in jobs[:4]] == D.FIRST_IDS
    hj, tpl = D.handoff_builder_jobs(D.exp96_schedule())
    assert hj == jobs and tpl == D.TEMPLATE


def test_effort_pairs_serialize_identically_except_effort():
    jobs = {j["id"]: j for j in D.schedule()}
    for i in range(24):
        for a in D.ARMS:
            lo, hi = D.body(jobs[f"b{i:02d}-{a}-minimal"]), D.body(jobs[f"b{i:02d}-{a}-max"])
            assert lo["reasoning"] == {"effort": "minimal"} and hi["reasoning"] == {"effort": "max"}
            del lo["reasoning"]["effort"], hi["reasoning"]["effort"]
            assert json.dumps(lo, sort_keys=True) == json.dumps(hi, sort_keys=True)
    b = D.body(jobs["b00-visible-max"])
    assert set(b) == D.ALLOWED_BODY_KEYS and "b00" not in json.dumps(b) and "visible" not in json.dumps({k: v for k, v in b.items() if k != "messages"})
    assert "temperature" not in b and b["max_tokens"] == 16384 and b["provider"] == dict(order=["anthropic"], only=["anthropic"], allow_fallbacks=False,
                                                                                         require_parameters=True)


def test_parser_strict():
    ok = "\n".join(["4 5 6 2 6 1 3 5 2 4"] * 10)
    r = lambda c, f="stop": dict(content=c, finish_reason=f)
    assert D.parse(r("  " + ok + "\n"))[1] == "ok" and len(D.parse(r(ok))[0]) == 10
    assert D.parse(r(ok, "length"))[1] == "truncated" and D.parse(None)[1] == "missing" and D.parse(r(""))[1] == "empty"
    assert D.parse(r("\n".join(["4 5 6 2 6 1 3 5 2 4"] * 9)))[1] == "wrong_line_count"
    assert D.parse(r(ok.replace("4 5 6 2 6 1 3 5 2 4", "4 5 6 2 6 1 3 5 2 7", 1)))[1] == "bad_line"
    assert D.parse(r(ok.replace("4 5 6 2 6 1 3 5 2 4", "4  5 6 2 6 1 3 5 2 4", 1)))[1] == "bad_line"
    assert D.parse(r(ok.replace("\n", "\n\n", 1)))[1] == "wrong_line_count"


def test_budget_and_cap():
    assert str(D.worst_call_usd()) == "0.67536" and D.reserve_usd() == D.worst_call_usd() and D.CAP_USD == 50 and D.MAX_TOKENS == 2 * 8192


def test_dry_base_and_figure():
    d, t, st, res, ev = M.dry("base")
    assert res["complete"] and abs(res["primary"]["diff"] - 0.4) < 1e-12 and all(abs(x - 0.4) < 1e-9 for x in res["primary"]["ci"])
    ET.fromstring((d / "results" / "figure_hits_distribution.svg").read_text(encoding="utf-8"))


def test_full_dryrun_assertions():
    M.dryrun(write=False)

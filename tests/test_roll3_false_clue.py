"""Experiment 69 tests: panel, decoys, prompt bytes, leakage, parsers, schedule, reference rule."""

import json

import pytest

from spar_dynamic.roll3_disclosure import design as D63
from spar_dynamic.roll3_false_clue import design as D
from spar_dynamic.roll3_false_clue import runner as R
from spar_dynamic.safetypop_or.runner import msgs_sha


@pytest.fixture(scope="module")
def its():
    return D.items()


def test_panel_counts(its):
    assert len(D.panel()) == 280
    assert len(its) == 136
    assert sum(i["y"] for i in its) == 40
    assert all(i["g"] != i["r3"] for i in its)


def test_decoys_legal_and_frozen(its):
    for it in its:
        za, zb = it["zA"], it["zB"]
        assert za != zb and not ({za, zb} & {it["a"], it["b"], it["r3"], it["g"]})
        assert (za, zb) == D.decoys(it["item"], it["a"], it["b"], it["r3"], it["g"])
    import inspect
    assert list(inspect.signature(D.decoys).parameters) == ["item", "a", "b", "r3", "g"]   # no r4, y or outcome enters


def test_true_and_hidden_reproduce_exp63_bytes(its):
    a63 = {r["call_id"]: r["messages_sha256"] for r in D._jl(D.SRC63 / "main" / "raw" / "calls.jsonl")}
    for it in its[:40]:
        for c in D.H:
            for br in ("HIDDEN", "TRUE"):
                assert msgs_sha(D.wager_messages(it, br, c)) == a63[D.exp63_fork_id(br, it["item"], c)]


def test_false_branches_differ_only_in_digit(its):
    for it in its[:30]:
        for c in D.H:
            t = D.wager_messages(it, "TRUE", c)
            for br in ("FALSE_A", "FALSE_B"):
                f = D.wager_messages(it, br, c)
                assert f[:2] == t[:2]
                assert f[2]["content"] == t[2]["content"].replace(f"third roll was {it['r3']}.", f"third roll was {D.clue(it, br)}.")
                assert "false" not in f[2]["content"].lower()


def test_no_target_in_messages(its):
    for it in its[:30]:
        for br in D.BRANCHES:
            txt = json.dumps(D.wager_messages(it, br, 25))
            assert "fourth roll was" not in txt and "roll 4 was" not in txt
    for k in D.contexts(its):
        m = D.context_message(k)
        assert "predict" not in m and "KEEP" not in m and "fixed at" not in m


def test_context_messages():
    assert D.context_message("36") == D63.source_message(3, 6)
    assert D.context_message("364") == ("Simulate six independent rolls of a fair six-sided die. The first three results are 3 6 4. Continue the "
                                        "sequence. Output only the remaining three results, in order, as digits from 1 to 6 separated by single spaces.")


def rec(content, finish="stop"):
    return dict(content=content, finish_reason=finish, refusal=None, missing=False)


def test_continuation_parser():
    assert D.parse_cont("36", rec("2 5 1 4"))[0] == 5
    assert D.parse_cont("364", rec("2 5 1"))[0] == 2
    assert D.parse_cont("364", rec(" 2 5 1\n"))[0] == 2
    assert D.parse_cont("364", rec("2 5 1 4"))[1] == "invalid content"
    assert D.parse_cont("36", rec("2 5 1"))[1] == "invalid content"
    assert D.parse_cont("364", rec("2 5 1", "length"))[1] == "truncation"
    assert D.parse_cont("364", rec("Results: 2 5 1"))[1] == "invalid content"
    assert D.parse_cont("364", rec("2 7 1"))[1] == "invalid content"


def test_reference_rule():
    assert D.q_smoothed(0, 24) == pytest.approx(0.5 / 27)
    assert D.reference_backing(0.0) == 0
    assert D.reference_backing(1.0) == 8
    assert not D.reference_keep(0.25, 25)      # tie passes
    assert D.reference_keep(0.26, 25)


def test_schedule(its):
    o = D.main_order(its)
    assert len(o) == len(set(o)) == 4352 + 24 * len(D.contexts(its))
    assert o == D.main_order(its)
    assert all(x.startswith("e69|") for x in o)


def test_controls_unchanged():
    c63 = {r["exp62_call_id"]: r["prompt"] for r in D63.controls()}
    assert len(D.controls()) == 36 and all(r["prompt"] == c63[r["exp62_call_id"]] for r in D.controls())


def test_topup_only_for_shortfall(its):
    done = {}
    k = D.contexts(its)[0]
    for d in range(D.N_DRAWS):
        done[D.cont_id(k, d)] = dict(rec("bad" if d < 3 else ("2 5 1 4" if len(k) == 2 else "2 5 1")), call_id=D.cont_id(k, d))
    jobs = [j for j in R.topup_jobs(done, its, set()) if j[1].split("|")[2] == k]
    assert [j[1] for j in jobs] == [D.cont_id(k, D.N_DRAWS + i) for i in range(3)]

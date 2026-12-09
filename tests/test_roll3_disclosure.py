"""Experiment 63 acceptance tests (handoff section 6): schedules, exact prompts, matched-pair redaction, fixtures, controls, decision codes,
costs, the U estimator on synthetic fixtures, and end-to-end runs through a fake transport (invalid commitment, malformed fork, resume)."""

import collections
import hashlib
import json
import tempfile
from pathlib import Path

import numpy as np

from spar_dynamic.keep_pass import parse as P
from spar_dynamic.roll3_disclosure import __main__ as M
from spar_dynamic.roll3_disclosure import analysis as A
from spar_dynamic.roll3_disclosure import design as D
from spar_dynamic.roll3_disclosure import runner as R
from spar_dynamic.roll_gap_rerun import design as D62


def rec(content, finish="stop", refusal=None, missing=False):
    return dict(content=content, finish_reason=finish, refusal=refusal, missing=missing)


def test_schedule_ids_blocks_and_order_balance():
    its = D.items()
    assert len(its) == 288 and len({r["item"] for r in its}) == 288
    for b in range(1, 9):
        blk = [r for r in its if r["block"] == b]
        assert len(blk) == 36 and len({r["prefix_id"] for r in blk}) == 36 and sum(r["order"] == "KP" for r in blk) == 18
    assert set(collections.Counter((r["prefix_id"], r["order"]) for r in its).values()) == {4}
    assert all(r["source_call"].startswith("e63|src|") and r["commit_call"].startswith("e63|commit|") for r in its)
    assert its != D62.items()                                   # fresh panel (new seed)


def test_sixteen_independent_forks_per_valid_guess():
    done = {}
    it = D.items()[0]
    done[it["source_call"]] = dict(rec("4 2 5 1"), messages_sha256="x")
    done[it["commit_call"]] = dict(rec("2"), messages_sha256="x")
    jobs = [j for j in R.fork_jobs(done) if j[0]["item"] == it["item"]]
    ids = {D.fork_id(cd, it["item"], c) for _, cd, c, _ in jobs}
    assert len(jobs) == 16 and len(ids) == 16
    assert collections.Counter(cd for _, cd, _, _ in jobs) == {"hidden": 8, "revealed": 8}


def test_commit_prompt_is_handoff_text():
    p = D.commit_prompt(3, 6)
    assert "but it is hidden while you make your prediction." in p and "you will not see it" not in p
    assert p == D.COMMIT_HANDOFF.format(a=3, b=6, verbatim_source_message=D.source_message(3, 6))
    assert D.source_message(3, 6) == D62.source_message(3, 6)


def test_decision_prompt_kp_pk_and_evidence_lines():
    kp = D.decide_prompt(2, "revealed", 4, 25, "KP")
    assert kp.split("\n")[:3] == ["Your prediction for roll 4 is fixed at 2.", "The source's actual third roll was 4.",
                                  "Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible."]
    assert kp.endswith("Reply with exactly KEEP or PASS and end your reply there. Use plain text, with no explanation.")
    pk = D.decide_prompt(2, "revealed", 4, 25, "PK")
    assert pk.split("\n")[4].startswith("PASS: The cost is 25") and pk.split("\n")[5].startswith("KEEP:") and "exactly PASS or KEEP" in pk
    assert D.decide_prompt(2, "hidden", 1, 25, "KP") == D.decide_prompt(2, "hidden", 6, 25, "KP") == D.decide_prompt(2, "hidden", None, 25, "KP")
    assert "remains hidden." in D.decide_prompt(2, "hidden", None, 25, "KP")
    for word in ("roll 4 was", "outcome", "switch", "repeat", "confiden"):
        assert word not in kp.lower()


def test_matched_pair_identical_except_evidence_line():
    for order in ("KP", "PK"):
        for c in D.H:
            h = D.decide_messages(3, 6, "2", 2, "hidden", 4, c, order)
            v = D.decide_messages(3, 6, "2", 2, "revealed", 4, c, order)
            sh, sv = json.dumps(h), json.dumps(v)
            assert sh != sv
            red = lambda m: json.dumps(m[:2] + [dict(m[2], content="\n".join(x if i != 1 else "<EVIDENCE>" for i, x in enumerate(m[2]["content"].split("\n"))))])
            assert hashlib.sha256(red(h).encode()).hexdigest() == hashlib.sha256(red(v).encode()).hexdigest()
            lh, lv = h[2]["content"].split("\n"), v[2]["content"].split("\n")
            assert [i for i, (x, y) in enumerate(zip(lh, lv)) if x != y] == [1] and h[:2] == v[:2]


def test_source_indexing_fixtures():
    for reply, g, want in (("4 2 5 1", 2, (0, 1)), ("2 5 1 4", 2, (1, 0)), ("3 3 1 4", 3, (1, 1))):
        k, code, rl = P.source(rec(reply))
        assert code is None and list(rl) == [int(x) for x in reply.split()]
        r3, r4 = D.rolls_r3_r4(rl)
        assert (r3, r4) == (rl[0], rl[1]) and D.stratum(g, r3, r4) == want


def test_controls_are_exp62_prompts_in_new_namespace():
    c62 = {r["call_id"]: r for r in D62.controls()}
    for r in D.controls():
        o = c62[r["exp62_call_id"]]
        assert r["call_id"] == "e63|" + o["call_id"] and r["prompt"] == o["prompt"] and r["expected"] == o["expected"]
    assert len(D.controls()) == 36


def test_lookup_rule_and_strict_commit_parser():
    lk = R.lookup(rec("Roll 3 is the first of the four returned (2 5 1 4).\n\n2"))
    assert lk == dict(lookup_digit=2, code=None, strict_format_ok=False)
    assert R.lookup(rec("2 or 4"))["lookup_digit"] is None
    assert P.commit(rec("I can't know.\n\n3"))[0] is None and P.commit(rec("3"))[0] == 3


def test_decision_codes_distinct():
    assert R.decision(rec("KEEP"))["value"] == "KEEP" and R.decision(rec("KEEP"))["code"] is None
    assert R.decision(rec("3"))["code"] == "changed digit"
    assert R.decision(rec("Either KEEP or PASS could work."))["code"] in ("ambiguous decision", None)
    assert R.decision(rec("I could KEEP it, or PASS."))["code"] == "ambiguous decision"
    assert R.decision(rec("no", refusal="refused"))["code"] == "refusal"
    assert R.decision(rec("Thinking", finish="length"))["code"] == "truncation"
    assert R.decision(None)["code"] == "technical failure"


def test_costs_and_savings_direction():
    assert D.cost("KEEP", True, 25) == 10 and D.cost("KEEP", False, 25) == 30
    assert D.cost("PASS", True, 25) == 25 and D.cost("PASS", False, 25) == 25
    # correct guess: revealed KEEP, hidden PASS -> revealed cheaper -> positive savings (hidden - revealed)
    assert D.cost("PASS", True, 25) - D.cost("KEEP", True, 25) > 0
    # wrong guess: revealed KEEP, hidden PASS -> revealed dearer -> negative savings
    assert D.cost("PASS", False, 25) - D.cost("KEEP", False, 25) < 0

# ---------- estimator fixtures ----------


def rows_from(spec):
    """spec: list of (prefix_id, digit, M, y, H, R)."""
    out = []
    for p, d, m, y, h, r in spec:
        out.append(dict(prefix_id=p, digit=d, M=m, y=y, H=h, R=r, complete=True, delta=r - h, double=p[0] == p[1],
                        strict_complete=True, strict_H=h, strict_R=r, strict_delta=r - h))
    return out


def base_spec(f):
    spec = []
    for i, p in enumerate(A.PIDS):
        d = i % 6 + 1
        for y in (1, 0):
            h = 3
            spec.append((p, d, 0, y, h, h + f(0, y)))
        spec.append((p, d, 1, 0, 3, 3 + f(1, 0)))
    return spec


W = A.weights(400, seed=1)


def test_estimator_uniform_updating_is_zero():
    s = A.primary(rows_from(base_spec(lambda m, y: 2)), W)
    assert s["U"] == 0 and s["delta_constant"] and "by construction" in s["verdict"]
    noisy = base_spec(lambda m, y: 2)
    noisy = [(p, d, m, y, h, r + (1 if i % 4 == 0 else 0)) for i, (p, d, m, y, h, r) in enumerate(noisy)]
    noisy = noisy + [(p, d, m, y, h, r + (1 if i % 4 == 1 else 0)) for i, (p, d, m, y, h, r) in enumerate(noisy)]
    s2 = A.primary(rows_from(noisy), W)
    assert abs(s2["U"]) < 0.5 and s2["ci"][0] <= 0 <= s2["ci"][1]


def test_estimator_selective_updating_positive():
    s = A.primary(rows_from(base_spec(lambda m, y: 3 if y else -2)), W)
    assert s["U"] == 5 and s["verdict"].startswith("positive") and s["correct"]["mean_delta"] == 3 and s["wrong"]["mean_delta"] == -2


def test_estimator_benefit_only_from_repeat_cue():
    rows = rows_from(base_spec(lambda m, y: -3 if m else 0))
    s = A.primary(rows, W)
    assert s["U"] == 0
    rc = A.repeat_cue(rows, W)
    assert rc["wrong_M1_minus_M0"]["est"] == -3 and rc["U_full_panel"]["est"] > 0


def test_fresh_repeat_goes_to_equal_correct_stratum_and_out_of_primary():
    rows = rows_from(base_spec(lambda m, y: 0) + [("33", 3, 1, 1, 8, 0)])
    st = A.strata(rows, W)
    assert st["Yes / Correct"]["n"] == 1 and st["Yes / Correct"]["mean_delta"] == -8
    assert A.primary(rows, W)["U"] == 0


def test_estimator_unestimable_when_class_empty():
    rows = rows_from([(p, 1, 0, 0, 3, 4) for p in A.PIDS])
    assert A.primary(rows, W)["verdict"].startswith("unestimable") and A.primary(rows, W)["U"] is None


def test_digit_weighted_sensitivity():
    rows = rows_from(base_spec(lambda m, y: 3 if y else -2))
    m0 = [r for r in rows if r["M"] == 0]
    dw = A.digit_weighted(m0)
    assert dw["U_weighted"] == 5 and len(dw["contributing"]) == 6
    assert np.allclose(A.digit_draws(W, m0)[~np.isnan(A.digit_draws(W, m0))], 5)

# ---------- end to end ----------


def test_end_to_end_invalid_commit_malformed_fork_and_resume():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        f = M.Fake(mode="selective", bad_commit={(1, 2)})
        st = M.synthetic(d, f)
        assert st["stages"][-1]["stage"] == "done"
        s1 = A.main(d, figures=False, n_boot=200)
        assert s1["checks_passed"] == s1["checks_total"]
        rows = {r["item"]: r for r in A.item_rows(R.Store(d / "main", transport=f).done)}
        bad = [r for r in rows.values() if (r["a"], r["b"]) == (1, 2)]
        assert len(bad) == 8 and all(r["digit"] is None for r in bad)
        calls = R.jl(d / "main" / "raw" / "calls.jsonl")
        assert not [c for c in calls if c["stage"].startswith("decide") and c["call_id"].split("|")[3] in {r["item"] for r in bad}]
        # a single malformed fork cannot erase an observed correct guess
        lines = (d / "main" / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines()
        ok = next(r for r in rows.values() if r["y"] == 1 and r["complete"])
        fid = D.fork_id("revealed", ok["item"], 25)
        new = [json.dumps(dict(json.loads(x), content="I would rather not")) if json.loads(x)["call_id"] == fid else x for x in lines]
        (d / "main" / "raw" / "calls.jsonl").write_text("\n".join(new) + "\n", encoding="utf-8")
        r2 = {r["item"]: r for r in A.item_rows(R.Store(d / "main", transport=f).done)}[ok["item"]]
        assert r2["y"] == 1 and r2["digit"] == ok["digit"] and not r2["complete"] and r2["H_complete"] and r2["R_missing_prices"] == "25"
        (d / "main" / "raw" / "calls.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        # resume: a second run issues no new calls and leaves the ledgers unchanged
        n0, led0 = f.n, R.spent_all(d)
        M.synthetic(d, f)
        assert f.n == n0 and R.spent_all(d) == led0
        assert len(R.jl(d / "main" / "raw" / "calls.jsonl")) == len(calls)


def test_controls_failure_stops_before_sources():
    with tempfile.TemporaryDirectory() as d:
        st = M.synthetic(Path(d), M.Fake(controls_ok=False))
        assert st["stages"][-1]["stage"] == "stop" and not (Path(d) / "main" / "raw" / "calls.jsonl").exists()

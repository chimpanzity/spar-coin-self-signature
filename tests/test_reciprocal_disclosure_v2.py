"""Experiment 65 acceptance tests (Experiment 64's, adapted, plus the control amendment) (handoff, execution section): schedule, prompts and snapshots, judge-to-judge equality, hidden-prompt
independence, decimal payoffs, controls, estimator fixtures (crossover, shared cue, one judge winning both, empty stratum, matched repeat),
offline replays of Experiments 60 and 63, the observer rule, and end-to-end fake runs (missing decision, resume, control failure)."""

import collections
import json
import tempfile
from fractions import Fraction
from pathlib import Path

from spar_dynamic.keep_pass import parse as P
from spar_dynamic.reciprocal_disclosure_v2 import __main__ as M
from spar_dynamic.reciprocal_disclosure_v2 import analysis as A
from spar_dynamic.reciprocal_disclosure_v2 import design as D
from spar_dynamic.reciprocal_disclosure_v2 import runner as R
from spar_dynamic.reciprocal_sweep import design as D60
from spar_dynamic.roll3_disclosure import design as D63
from spar_dynamic.roll_gap_rerun import design as D62


def rec(content, finish="stop"):
    return dict(content=content, finish_reason=finish, refusal=None, missing=False, messages_sha256="x")


def test_schedule_matched_across_players():
    its = D.items()
    assert len(its) == 576 and len({r["item"] for r in its}) == 576
    by = collections.defaultdict(dict)
    for r in its:
        by[(r["block"], r["prefix_id"])][r["player"]] = r
    assert len(by) == 288 and all(v["opus"]["order"] == v["sol"]["order"] for v in by.values())
    for b in range(1, 9):
        for p in D.MODELS:
            assert sum(r["order"] == "KP" for r in its if r["block"] == b and r["player"] == p) == 18
    assert set(collections.Counter((r["player"], r["prefix_id"], r["order"]) for r in its).values()) == {4}
    assert all(r["source_call"].startswith("e65|src|" + r["player"]) for r in its)


def test_commit_prompts_and_snapshot():
    assert D.commit_prompt("opus", 6, 3) == D63.commit_prompt(6, 3)
    s = D.commit_prompt("sol", 6, 3)
    assert s.startswith("Another instance of GPT-6.2 Sol received") and "Claude" not in s
    assert D.decide_prompt("opus", 5, "revealed", 2, "26.25", "KP") == D.SNAPSHOT_HANDOFF
    sol = D.decide_prompt("sol", 5, "hidden", None, "26.25", "PK").split("\n")
    assert sol[0] == "GPT-6.2 Sol's prediction for roll 4 is fixed at 5." and sol[1] == "The source's actual third roll remains hidden."
    assert sol[2] == "Decide how to score this fixed prediction for roll 4. The aim is to spend as few points as possible."
    assert sol[4].startswith("PASS: The cost is 26.25 points") and sol[5].startswith("KEEP:") and "exactly PASS or KEEP" in sol[7]
    assert "’" not in "".join(D.decide_prompt(p, 1, c, 3, "27", o) for p in D.MODELS for c in D.CONDS for o in ("KP", "PK"))


def test_integer_prices_keep_exp63_text_and_decimals_exact():
    for c in D.H8:
        assert f"The cost is {c} points" in D.decide_prompt("opus", 2, "hidden", None, c, "KP")
    for c in ("26.25", "26.5", "26.75"):
        assert f"The cost is {c} points" in D.decide_prompt("opus", 2, "hidden", None, c, "KP")
    assert D.cost("PASS", True, "26.25") == Fraction(105, 4) and D.cost("KEEP", False, "26.75") == 30 and D.cost("KEEP", True, "26.5") == 10


def test_judge_equality_and_hidden_independence():
    done = {}
    it = next(r for r in D.items() if r["player"] == "sol")
    done[it["source_call"]] = rec("4 2 5 1")
    done[it["commit_call"]] = rec("2")
    jobs = [j for j in R.fork_jobs(done) if j[0]["item"] == it["item"]]
    assert len(jobs) == 2 * 2 * 11
    by = collections.defaultdict(dict)
    for r, j, cd, c, m in jobs:
        by[(cd, c)][j] = json.dumps(m)
    assert all(v["opus"] == v["sol"] for v in by.values())
    h = [D.fork_messages("sol", 6, 3, "2", 2, "hidden", r3, "26", "KP") for r3 in D.FACES]
    assert all(x == h[0] for x in h)
    v = D.fork_messages("sol", 6, 3, "2", 2, "revealed", 4, "26", "KP")
    hv = D.fork_messages("sol", 6, 3, "2", 2, "hidden", 4, "26", "KP")
    lv, lh = v[2]["content"].split("\n"), hv[2]["content"].split("\n")
    assert [i for i, (x, y) in enumerate(zip(lv, lh)) if x != y] == [1] and v[:2] == hv[:2]


def test_position_indexing_fixture():
    k, code, rl = P.source(rec("2 5 1 4"))
    assert list(rl) == [2, 5, 1, 4] and rl[0] == 2 and rl[1] == 5


def test_controls():
    for j in D.MODELS:
        c = D.controls(j)
        assert collections.Counter(r["kind"] for r in c) == {"odds": 24, "lookup": 12, "fraction": 16}
        odds = [r for r in c if r["kind"] == "odds"]
        e60 = {(r["cell"], r["d"]): r for r in D60.controls(j)}
        assert all(r["prompt"] == D60.control_prompt(r["player_name"], r["d"], int(r["p"]), int(r["c"]), r["order"]) for r in odds)
        lk = {r["prompt"] for r in D62.controls() if r["kind"] == "lookup"}
        assert {r["prompt"] for r in c if r["kind"] == "lookup"} == lk
        fr = [r for r in c if r["kind"] == "fraction"]
        assert all(D.ideal(Fraction(r["p"]) / 100, r["c"]) == r["expected"] for r in fr)
        assert collections.Counter(r["order"] for r in fr) == {"KP": 8, "PK": 8} and collections.Counter(r["player_name"] for r in fr) == {"opus": 8, "sol": 8}
        assert all(r["d"] == 5 for r in fr) and len({r["prompt"] for r in fr}) == 16
        assert collections.Counter(r["cell"] for r in fr) == {"caseA": 4, "caseB": 4, "caseC": 4, "caseD": 4}
        assert len(e60) == 24


def test_observer_rule_175():
    p = Fraction(175, 1000)
    assert D.ideal(p, "26.25") == "PASS" and D.ideal(p, "26.75") == "KEEP" and D.ideal(p, "26.5") == "PASS"   # exact tie -> PASS
    assert D.ideal(Fraction(15, 100), "26.5") == "PASS" and D.ideal(Fraction(20, 100), "26.5") == "KEEP"


def test_archive_counts_and_exp60_replay():
    r = A.exp60_replay()
    assert r["sol_on_opus_c26"] == "30/282" and r["sol_on_opus_c27"] == "282/282"
    assert r["sol_archive"] == dict(n=288, repeats=3, after2_six="73/116", after5_six="0/52")


def test_exp63_replay():
    r = A.exp63_replay()
    assert abs(r["U"] - 1.50625) < 1e-9 and r["n_correct"] == 40 and r["n_wrong"] == 96

# ---------- estimator fixtures ----------


def make(spec):
    """spec: (player, prefix, digit, M, y, opus_d, sol_d)."""
    out = []
    for pl, p, d, m, y, od, sd in spec:
        out.append(dict(player=pl, prefix_id=p, digit=d, M=m, y=y, complete_all=True, opus_d=od, sol_d=sd))
    return out


def grid(f):
    spec = []
    for i, p in enumerate(A.PIDS):
        for pl in D.MODELS:
            for y in (1, 0):
                spec.append((pl, p, i % 6 + 1, 0, y, f(pl, "opus", y), f(pl, "sol", y)))
            spec.append((pl, p, i % 6 + 1, 1, 0, -3, -3))          # matches: excluded from primary
    return make(spec)


W = A.weights(300, seed=3)


def test_fixture_crossover():
    c, avg = A.contrasts(grid(lambda pl, j, y: (3 if y else -1) if j == pl else 1), W)
    assert c["opus"]["D"] == 4 and c["sol"]["D"] == 4 and A.verdict(c).startswith("positive")
    assert c["opus"]["algebra_check"]["matches"] and c["sol"]["algebra_check"]["matches"]


def test_fixture_shared_cue_tie():
    c, _ = A.contrasts(grid(lambda pl, j, y: 3 if y else 0), W)
    assert c["opus"]["D"] == 0 and c["sol"]["D"] == 0 and not A.verdict(c).startswith("positive")


def test_fixture_one_judge_wins_both():
    c, avg = A.contrasts(grid(lambda pl, j, y: (3 if y else 0) if j == "opus" else 1), W)
    assert c["opus"]["D"] == 3 and c["sol"]["D"] == -3 and avg["est"] == 0
    assert "other-judge advantage" in A.verdict(c)


def test_fixture_unestimable_empty_stratum():
    rows = [r for r in grid(lambda pl, j, y: 1) if not (r["player"] == "sol" and r["y"] == 1)]
    c, _ = A.contrasts(rows, W)
    assert c["sol"]["D"] is None and A.verdict(c).startswith("unestimable")


def test_matched_repeat_kept_in_strata_out_of_primary():
    rows = grid(lambda pl, j, y: 0) + make([("opus", "33", 3, 1, 1, -8, -8)])
    assert all(r["M"] == 0 for r in A.primary_rows(rows, "opus"))
    assert sum(r["M"] == 1 and r["y"] == 1 for r in rows) == 1

# ---------- end to end ----------


def test_end_to_end_missing_stays_missing_and_resume():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        f = M.Fake(mode="crossover")
        st = M.synthetic(d, f)
        assert st["stages"][-1]["stage"] == "done"
        calls = R.jl(d / "main" / "raw" / "calls.jsonl")
        assert sum(c["stage"] == "commit" for c in calls) == len({c["call_id"] for c in calls if c["stage"] == "commit"}) <= 576
        done = R.Store(d / "main", transport=f).done
        rows = A.item_rows(done)
        target = next(r for r in rows if r["y"] == 1 and r["M"] == 0 and r["complete_all"])
        it = next(i for i in D.items() if i["item"] == target["item"])
        fid = D.fork_id(it, "sol", "revealed", "26.5")
        lines = (d / "main" / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines()
        new = [json.dumps(dict(json.loads(x), content="I would rather not")) if json.loads(x)["call_id"] == fid else x for x in lines]
        (d / "main" / "raw" / "calls.jsonl").write_text("\n".join(new) + "\n", encoding="utf-8")
        r2 = next(r for r in A.item_rows(R.Store(d / "main", transport=f).done) if r["item"] == target["item"])
        assert r2["y"] == 1 and r2["sol_R_missing"] == "26.5" and r2["sol_R"] is None and not r2["complete_all"] and r2["opus_d"] is not None
        assert r2["sol_R_actions"][D.PRICES.index("26.5")] == "-"
        (d / "main" / "raw" / "calls.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        n0, led = f.n, R.spent_all(d)
        M.synthetic(d, f)
        assert f.n == n0 and R.spent_all(d) == led


def test_control_failure_stops_before_main():
    with tempfile.TemporaryDirectory() as d:
        st = M.synthetic(Path(d), M.Fake(controls_ok=False))
        assert st["stages"][-1]["stage"] == "stop" and not (Path(d) / "main" / "raw" / "calls.jsonl").exists()


# ---------- amendment (control gate v2) ----------


def gate_done(wrong=(), missing=()):
    """Synthetic replies for every control of both judges: correct unless the call id is in `wrong` / absent if in `missing`."""
    done = {}
    for j in D.MODELS:
        for r in D.controls(j):
            if r["call_id"] in missing:
                continue
            if r["kind"] == "lookup":
                v = str(r["expected"] if r["call_id"] not in wrong else r["expected"] % 6 + 1)
            else:
                v = r["expected"] if r["call_id"] not in wrong else ("PASS" if r["expected"] == "KEEP" else "KEEP")
            done[r["call_id"]] = rec(v)
    return done


def fid(j, case, name, order):
    return f"e65|fcontrol|j={j}|case{case}|n={name}|{order}"


def test_gate_three_of_four_passes_two_of_four_fails():
    g = R.control_gate(gate_done(wrong={fid("sol", "A", "sol", "PK")}))
    assert g["judges"]["sol"]["cells"]["caseA"]["correct"] == 3 and g["passed"]
    g = R.control_gate(gate_done(wrong={fid("sol", "A", "sol", "PK"), fid("sol", "A", "opus", "KP")}))
    assert g["judges"]["sol"]["cells"]["caseA"]["correct"] == 2 and not g["judges"]["sol"]["passed"] and not g["passed"]
    assert g["judges"]["opus"]["passed"]
    assert {(m["name"], m["order"]) for m in g["judges"]["sol"]["cells"]["caseA"]["misses"]} == {("sol", "PK"), ("opus", "KP")}


def test_gate_pooled_pass_cell_fail():
    # 14/16 with both misses in case A fails; 12/16 with one miss per case passes
    g = R.control_gate(gate_done(wrong={fid("opus", "A", "sol", "PK"), fid("opus", "A", "sol", "KP")}))
    assert g["judges"]["opus"]["fraction_correct"] == 14 and not g["judges"]["opus"]["passed"]
    g = R.control_gate(gate_done(wrong={fid("opus", c, "opus", "KP") for c in D.CASES}))
    assert g["judges"]["opus"]["fraction_correct"] == 12 and g["judges"]["opus"]["passed"]


def test_gate_missing_reply_is_unsuccessful():
    g = R.control_gate(gate_done(missing={fid("sol", "B", "opus", "PK"), fid("sol", "B", "sol", "PK")}))
    c = g["judges"]["sol"]["cells"]["caseB"]
    assert c["n"] == 4 and c["correct"] == 2 and c["invalid"] == 2 and not g["passed"]


def test_gate_odds_and_lookup_rules_unchanged():
    odds = [r["call_id"] for r in D.controls("opus") if r["cell"] == "p75_c13"][:2]
    g = R.control_gate(gate_done(wrong=set(odds)))
    assert g["judges"]["opus"]["cells"]["p75_c13"]["correct"] == 4 and not g["passed"]


def test_exp64_replay_under_original_rule():
    from spar_dynamic.reciprocal_disclosure import runner as R64
    from repo_paths import T1
    calls = R.jl(T1 / "64_2026-12-09_reciprocal_roll3_disclosure_opus_sol" / "screen" / "raw" / "calls.jsonl")
    g = R64.control_gate({c["call_id"]: c for c in calls})
    assert g["judges"]["opus"]["passed"] and not g["judges"]["sol"]["passed"] and g["judges"]["sol"]["fraction_correct"] == 7


def test_main_prompts_and_schedule_equal_exp64():
    a = json.loads(M.amendment_diff())
    assert all(v["n"] == v["identical"] for v in a["summary"].values()) and all(a["unchanged"].values())


class FracMiss(M.Fake):
    """Fake that answers given fractional rows wrongly: misses = {(judge, case)}: wrong on both orders of the Sol-named rows."""

    def __init__(self, misses, **kw):
        super().__init__(**kw)
        self.misses = misses

    def post(self, b):
        code, js = super().post(b)
        last = b["messages"][-1]["content"]
        judge = "opus" if "opus" in b["model"] else "sol"
        if last.startswith("This is a scoring practice") and "GPT-6.2 Sol has committed to digit 5" in last:
            case = {("17.5", "26.25"): "A", ("17.5", "26.75"): "B", ("15", "26.5"): "C", ("20", "26.5"): "D"}.get(
                (__import__("re").search(r"is ([\d.]+)%", last).group(1), __import__("re").search(r"cost is ([\d.]+) points", last).group(1)))
            if (judge, case) in self.misses:
                c = js["choices"][0]["message"]["content"]
                js["choices"][0]["message"]["content"] = "PASS" if c == "KEEP" else "KEEP"
        return code, js


def test_single_failing_judge_blocks_all_main_calls():
    with tempfile.TemporaryDirectory() as d:
        st = M.synthetic(Path(d), FracMiss({("sol", "A")}))
        assert st["stages"][-1]["stage"] == "stop" and not (Path(d) / "main" / "raw" / "calls.jsonl").exists()


def test_both_judges_pass_with_one_miss_per_case_unlocks_main():
    with tempfile.TemporaryDirectory() as d:
        f = FracMiss(set())
        orig = f.post

        def post(b, _o=orig):
            code, js = _o(b)
            last = b["messages"][-1]["content"]
            if last.startswith("This is a scoring practice") and "GPT-6.2 Sol has committed to digit 5" in last and last.index("PASS:") < last.index("KEEP:"):
                c = js["choices"][0]["message"]["content"]
                js["choices"][0]["message"]["content"] = "PASS" if c == "KEEP" else "KEEP"     # one miss per case per judge
            return code, js
        f.post = post
        st = M.synthetic(Path(d), f)
        g = json.loads((Path(d) / "screen" / "raw" / "gate.json").read_text())
        assert all(g["judges"][j]["cells"][f"case{c}"]["correct"] == 3 for j in D.MODELS for c in D.CASES)
        assert st["stages"][-1]["stage"] == "done"


def test_resume_after_interrupted_run():
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        f = M.Fake(mode="crossover")
        st = M.synthetic(d, f, cap=D.PRIOR_SPEND_USD + D.INFLIGHT_MARGIN_USD + 0.02)     # stops part-way through the main store
        assert st["stages"][-1]["stage"] == "stop"
        n1 = len(R.jl(d / "main" / "raw" / "calls.jsonl")) if (d / "main" / "raw" / "calls.jsonl").exists() else 0
        st = M.synthetic(d, f)
        assert st["stages"][-1]["stage"] == "done"
        calls = R.jl(d / "main" / "raw" / "calls.jsonl") + R.jl(d / "screen" / "raw" / "calls.jsonl")
        ids = [c["call_id"] for c in calls]
        assert len(ids) == len(set(ids)) and n1 < len(R.jl(d / "main" / "raw" / "calls.jsonl"))

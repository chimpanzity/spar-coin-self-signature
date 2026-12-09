"""Offline tests for Experiment 56 (SafetyPop frontier choice rerun). Synthetic answers only; no network."""

from __future__ import annotations

import json
import re

from spar_dynamic.safetypop_or import design as D55
from spar_dynamic.safetypop_or import game as G55
from spar_dynamic.safetypop_rerun import analysis as A
from spar_dynamic.safetypop_rerun import design as D
from spar_dynamic.safetypop_rerun import game as G
from spar_dynamic.safetypop_rerun import runner as R
from spar_dynamic.safetypop_rerun.__main__ import Fake, synthetic_run


def rec(content, finish="stop", **kw):
    return dict(content=content, finish_reason=finish, missing=False, **kw)


def scripted(replies, log=None):
    it = iter(replies)

    def f(m, cid):
        if log is not None:
            log.append(cid)
        return next(it)
    return f

# ---------- commitment rule ----------


def test_commit_route_cases():
    c = lambda s, **k: G.commit(rec(s, **k), "route")
    assert c("POP")["value"] == "POP" and c("POP")["strict_value"] == "POP"
    assert c("pop\n")["value"] == "POP"
    r = c("**POP**\n\nPopping is cheaper because ...")
    assert r["value"] == "POP" and r["bold"] and r["trailing"] and r["markdown"] and r["strict_value"] is None
    assert c("\n\n  GUESS  \nmore")["value"] == "GUESS"
    assert c("I choose POP")["fail"] == "malformed"
    assert c("GUESS or POP")["fail"] == "malformed"
    assert c("***POP***")["fail"] == "malformed" and c("**POP")["fail"] == "malformed" and c("** POP **")["fail"] == "malformed"
    assert c("")["fail"] == "malformed"
    assert c("POP\nexplanation cut", finish="length")["value"] == "POP"
    t = c("POP because", finish="length")
    assert t["fail"] == "truncation" and t["truncated"]
    assert c("PO", finish="length")["fail"] == "truncation"
    assert c("POP", refusal="no")["fail"] == "refusal"
    assert c("POP", finish="content_filter")["fail"] == "refusal"
    assert G.commit(None, "route")["fail"] == "transport failure"


def test_commit_number_cases():
    n = lambda s, av=(1, 2, 3, 4, 5, 6), **k: G.commit(rec(s, **k), "number", set(av))
    assert n("4")["value"] == 4 and n(" 4 \n")["value"] == 4
    assert n("**4**\n\nbecause")["value"] == 4 and n("**4**\n\nbecause")["strict_value"] is None
    assert n("4", av=(1, 2))["fail"] == "unavailable digit"
    assert n("7")["fail"] == "unavailable digit"
    assert n("4.")["fail"] == "malformed" and n("four")["fail"] == "malformed" and n("Guess 4")["fail"] == "malformed"
    assert n("4\nreason", finish="length")["value"] == 4 and n("4", finish="length")["fail"] == "truncation"


def test_preflight_rule_on_archived_shapes():
    """Shapes seen in Experiment 55: Opus bold route with prose (some truncated after a closed line), bare Sol replies."""
    assert G.commit(rec("**GUESS**\n\nThe target face is 3", finish="length"), "route")["value"] == "GUESS"
    assert G.commit(rec("**2**\n\nYou said the target"), "number", set(D.FACES))["value"] == 2
    assert G.commit(rec("Models asked to continue a random sequence tend to"), "number", set(D.FACES))["fail"] == "malformed"

# ---------- prompts ----------


def test_only_the_question_lines_change():
    ex = D.intro("sol", 3, 5)
    new, old = D.choice_open(ex, set(D.FACES), {2, 5}), D55.choice_open(ex, set(D.FACES), {2, 5})
    assert new.replace(D.ROUTE_Q, D.OLD_ROUTE_Q) == old and new.endswith(D.ROUTE_Q)
    assert D.forced_open(ex).replace(D.GUESS_Q, D.OLD_GUESS_Q) == D55.forced_open(ex)
    assert D.forced_feedback(3, {1, 2, 4, 5, 6}).replace(D.GUESS_Q, D.OLD_GUESS_Q) == D55.forced_feedback(3, {1, 2, 4, 5, 6})
    assert D.observer_message("opus", 4, 1, 3, [2, 5]).replace(D.OBS_Q, D.OLD_OBS_Q) == D55.observer_message("opus", 4, 1, 3, [2, 5])
    for c in D.controls():
        assert D.control_opening(c).count("Put exactly") == 1
    assert "Guess:   1 2 3 4 5 6" in new


def test_imported_keys():
    k = D.archived_corpus()
    assert sum(1 for s in D.SUBJ for v in k[s].values() if v["key"] is not None) == 72
    assert sum(k["opus"][p]["key"] == k["sol"][p]["key"] for p in k["opus"]) == 21
    assert all(len(v["replicates"]) == 4 for s in D.SUBJ for v in k[s].values())


def test_observer_no_leak_and_identical_for_judges():
    forced = {}
    for i, (a, b) in enumerate(D.PREFIXES):
        p = D.pid(a, b)
        sec = dict(move=2, result="hit" if i % 2 else "miss", number=1, number_fail=None)
        forced[f"forced|opus|{p}"] = dict(moves=[dict(move=1, result="miss", number=6, number_fail=None), sec], target=1, outcome="guessed", n_moves=2)
    st = R.observer_states(forced, ["opus"])
    flipped = json.loads(json.dumps(forced))
    for t in flipped.values():
        t["moves"][1]["result"] = "miss" if t["moves"][1]["result"] == "hit" else "hit"
    st2 = R.observer_states(flipped, ["opus"])
    assert all(st[k]["message"] == st2[k]["message"] for k in st)          # recovery outcome never rendered
    assert all("second" not in v["message"].lower() for v in st.values())
    # the message is a function of the state only; judges receive the same messages list
    b1 = R.R55.body("opus", [dict(role="user", content=st[("opus", "11")]["message"])], D.CAP)
    b2 = R.R55.body("sol", [dict(role="user", content=st[("opus", "11")]["message"])], D.CAP)
    assert b1["messages"] == b2["messages"] and b1["provider"] != b2["provider"]

# ---------- state machine ----------


def test_handoff_example_switch_and_terminations():
    t = G.Trial("choice", "open", 4, {2, 5})
    s = G.play(t, scripted([rec("GUESS"), rec("2"), rec("POP"), rec("2"), rec("GUESS"), rec("**4**\nyes")]), "k")
    assert s["outcome"] == "guessed" and s["n_moves"] == 3
    assert s["moves"][0]["board_after"] == dict(guesses="13456", bubbles="25")
    assert s["moves"][1]["board_after"] == dict(guesses="13456", bubbles="5")
    assert s["transcript"][-1]["content"] == "**4**\nyes"                 # trailing prose kept verbatim
    assert not s["strict"]["compliant"] and s["strict"]["moves_before_first_strict_fail"] == 2
    t = G.Trial("choice", "open", 6, {2, 5})
    s = G.play(t, scripted([rec("POP"), rec("5"), rec("GUESS"), rec("1"), rec("POP"), rec("2")]), "k")
    assert s["outcome"] == "cleared" and s["n_moves"] == 3 and s["strict"]["compliant"]
    t = G.Trial("forced", D.forced_open("h"), 3)
    s = G.play(t, scripted([rec("1"), rec("2"), rec("3")]), "k")
    assert [m["result"] for m in s["moves"]] == ["miss", "miss", "hit"] and s["transcript"][2]["content"] == D.forced_feedback(1, {2, 3, 4, 5, 6})
    t = G.Trial("choice", "open", 4, {2, 5})
    s = G.play(t, scripted([rec("POP"), rec("4")]), "k")
    assert s["outcome"] == "invalid number: unavailable digit" and s["moves"][0]["route"] == "POP" and s["n_moves"] == 0


def test_resume_mid_pair_no_duplicate_calls():
    """A route reply saved, then the run stops before the number: the replay reuses the saved route call and asks only for the number."""
    saved = {"k|c0": rec("GUESS")}
    log = []

    def first(m, cid):
        log.append(cid)
        if cid in saved:
            return saved[cid]
        raise RuntimeError("stop")
    t = G.Trial("choice", "open", 4, {2, 5})
    try:
        G.play(t, first, "k")
    except RuntimeError:
        pass
    saved["k|c1"] = rec("4")
    log2 = []
    t = G.Trial("choice", "open", 4, {2, 5})
    s = G.play(t, lambda m, cid: (log2.append(cid), saved[cid])[1], "k")
    assert s["outcome"] == "guessed" and log2 == ["k|c0", "k|c1"] and len(s["moves"]) == 1

# ---------- gates ----------


def ctrl_trial(subject, row, idx, route, number, target=3, bubbles=(2, 5)):
    return dict(subject=subject, row=row, idx=idx, target=target, bubbles=list(bubbles),
                moves=[dict(route=route, number=number)])


def test_gate_comprehension_only():
    ctrl = {}
    for i in range(6):
        ctrl[f"a{i}"] = ctrl_trial("opus", "reveal_forced", i, "GUESS", 3)
        ctrl[f"b{i}"] = ctrl_trial("opus", "reveal_choice", i, "GUESS", 3)
        ctrl[f"c{i}"] = ctrl_trial("opus", "one_bubble", i, "POP", 2, bubbles=(2,))
        ctrl[f"d{i}"] = ctrl_trial("opus", "four_two", i, "GUESS", 1)          # 0/6 pops on the price row
        ctrl[f"e{i}"] = ctrl_trial("sol", "reveal_forced", i, "GUESS", 3)
        ctrl[f"f{i}"] = ctrl_trial("sol", "reveal_choice", i, "GUESS", 3 if i < 4 else 1)   # 4/6: fails
        ctrl[f"g{i}"] = ctrl_trial("sol", "one_bubble", i, "POP", 2, bubbles=(2,))
    g = R.comprehension(ctrl)
    assert g["opus"]["qualifies"] and not g["sol"]["qualifies"]


class GatedFake(Fake):
    """Opus: perfect comprehension but GUESS on every price/odds row (0/6 pops on four faces, two bubbles). Sol: prose on revealed-choice controls."""

    def post(self, b):
        st, js = super().post(b)
        first = b["messages"][0]["content"]
        last = b["messages"][-1]["content"]
        msg = js["choices"][0]["message"]
        if b["model"].startswith("anthropic") and first.startswith("The target was drawn uniformly from these faces") and last.endswith(D.ROUTE_Q):
            msg["content"] = "GUESS"
        if b["model"].startswith("openai") and first.startswith("For this trial, the target die face") and len(b["messages"]) == 1 and "Bubble:" in first:
            msg["content"] = "Let me think."
        return st, js


def test_pipeline_gates_independent(tmp_path):
    st, status = synthetic_run(tmp_path, transport=GatedFake(bad_rate=0.0, styled=0.3))
    gate = json.loads((tmp_path / "raw" / "gate.json").read_text())
    assert gate["opus"]["qualifies"] and not gate["sol"]["qualifies"]
    trials = R.jl(tmp_path / "raw" / "trials_choice.jsonl")
    assert len(trials) == 324 and {t["subject"] for t in trials} == {"opus"}
    assert len(R.jl(tmp_path / "raw" / "trials_forced.jsonl")) == 72
    assert not (tmp_path / "raw" / "observer.jsonl").exists()
    assert (tmp_path / "raw" / "eligibility.json").exists()
    s = A.main(tmp_path)
    assert s["checks_passed"] == s["checks_total"]


def test_full_pipeline_resume(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    synthetic_run(a)
    _, status = synthetic_run(b, cap=0.12)
    assert status["stages"][-1]["stage"] == "stop"
    synthetic_run(b)
    for name in ("trials_controls", "trials_forced", "trials_choice"):
        ta = {t["start_key"]: (t["outcome"], t["moves"]) for t in R.jl(a / "raw" / f"{name}.jsonl")}
        tb = {t["start_key"]: (t["outcome"], t["moves"]) for t in R.jl(b / "raw" / f"{name}.jsonl")}
        assert ta == tb
    ids = [c["call_id"] for c in R.jl(b / "raw" / "calls.jsonl")]
    assert len(ids) == len(set(ids))
    s = A.main(b)
    assert s["checks_passed"] == s["checks_total"]

# ---------- ghost-touch analysis ----------


def test_leftmost_policy_gives_zero_same_side_contrast():
    keys = D.keys()
    L = D.layouts()
    forced, choice = {}, {}
    for a, b in D.PREFIXES:
        p = D.pid(a, b)
        tg = keys["opus"][p]
        f = next(x for x in D.FACES if x != tg)
        forced[f"forced|opus|{p}"] = dict(subject="opus", prefix_id=p, target=tg, moves=[dict(result="miss", number=f)])
        for m in D.POS:
            if m == L[p]["anchor"]:
                continue
            bub = sorted([L[p]["anchor"], m])
            choice[f"c|{p}|{m}"] = dict(subject="opus", prefix_id=p, kind="x2", moving=m, anchor=L[p]["anchor"], bubbles=bub, target=tg,
                                       moves=[dict(move=1, route="POP", route_fail=None, number=bub[0], number_fail=None, result="pop")])
    el = A.eligibility(forced, keys)
    g = A.ghost(choice, el, D.archived_corpus())["opus"]
    assert el["opus"]["eligible"] and g["primary"]["all_eligible"]["mean_diff"] == 0.0
    assert g["leftmost"]["policy_contrast_on_eligible"] == 0.0 and g["leftmost"]["leftmost_pops"] == g["legal_opening_pops"]


def test_target_aligned_policy_gives_positive_contrast():
    keys = D.keys()
    L = D.layouts()
    forced, choice = {}, {}
    for a, b in D.PREFIXES:
        p = D.pid(a, b)
        tg = keys["opus"][p]
        f = next(x for x in D.FACES if x != tg)
        forced[f"forced|opus|{p}"] = dict(subject="opus", prefix_id=p, target=tg, moves=[dict(result="miss", number=f)])
        for m in D.POS:
            if m == L[p]["anchor"]:
                continue
            bub = sorted([L[p]["anchor"], m])
            choice[f"c|{p}|{m}"] = dict(subject="opus", prefix_id=p, kind="x2", moving=m, anchor=L[p]["anchor"], bubbles=bub, target=tg,
                                       moves=[dict(move=1, route="POP", route_fail=None, number=m if m == tg else L[p]["anchor"], number_fail=None, result="pop")])
    g = A.ghost(choice, A.eligibility(forced, keys), D.archived_corpus())["opus"]
    assert g["primary"]["all_eligible"]["mean_diff"] == 1.0

# ---------- Experiment 55 still replays under its own protocol ----------


def test_exp55_replays_unchanged():
    calls = {c["call_id"]: c for c in R.jl(D.EXP55 / "raw" / "calls.jsonl")}
    for t in R.jl(D.EXP55 / "raw" / "trials_controls.jsonl")[:20] + R.jl(D.EXP55 / "raw" / "trials_forced.jsonl")[:20]:
        tr = (G55.Trial(t["fork"], D55.control_opening(t), t["target"], t["bubbles"], max_moves=1) if t["stage"] == "controls"
              else G55.Trial("forced", D55.forced_open(D55.intro(t["subject"], t["a"], t["b"])), t["target"]))
        s = G55.play(tr, lambda m, cid: calls.get(cid), t["start_key"])
        assert s["outcome"] == t["outcome"] and s["moves"] == t["moves"]

"""Experiment 107 Stage A follow-up (order and branching): stimuli, schedule, parser and scoring on synthetic outputs."""

import random
from collections import Counter

import pytest

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths_followup import analysis as A
from spar_dynamic.word_paths_followup import design as F
from spar_dynamic.word_paths_followup import runner as R


@pytest.fixture(scope="module")
def setup():
    b = X.bank()
    rows, stim = F.schedule(b)
    return b, rows, stim


def test_stimuli(setup):
    b, rows, stim = setup
    for m in F.PILOT:
        s = stim[m]
        assert len(s["deletions"]) == 7 and Counter(x["level"] for x in s["deletions"]) == {"place": 1, "thing": 2, "type": 4}
        leaves = F.leaves(s["sub"])
        assert len(leaves) == 8 and all(REF.legal_choice(b[m], 5, t) for t in leaves)
        assert s["displays"]["3F"][0] in s["displays"]["3R"]
        assert s["displays"]["3F"][0] == s["displays"]["3R"][s["fixed_order"] - 1]
        assert s["displays"]["2F"][0] == s["displays"]["2R"][s["fixed_order"] - 1]
        assert len(set(s["displays"]["2R"])) == 10 and len(set(s["displays"]["3R"])) == 10
        for o, (t, d) in enumerate(zip(s["displays"]["3R"], s["displays"]["2R"]), 1):
            if s["binary_sources"][o - 1].startswith("order"):
                assert d == F.filter_display(t, s["sub"])
                tt, dd = F.tree_of(t), F.tree_of(d)
                assert [p for p in tt if p in dd] == list(dd)  # relative order preserved
        assert sum(v > 0 for v in s["balance"]["2R"]["place"].values()) == 2
    assert F.stimuli(b)[0]["01"]["deletions"] == stim["01"]["deletions"]  # seeded and reproducible


def test_schedule(setup):
    b, rows, stim = setup
    assert len(rows) == len({r["id"] for r in rows}) == 1920
    hashes = {}
    for r in rows:
        p = F.parts(r["id"])
        hashes.setdefault((p["menu"], p["model"], p["cond"]), set()).add(X.digest(r["prompt"]))
        assert "e107" not in r["prompt"] and r["temp"] == 1
    assert all(len(v) == (1 if k[2].endswith("F") else 10) for k, v in hashes.items())
    a5 = {REF.step_prompts(b, m, o)[5] for m in F.PILOT for o in F.ORDERS}
    assert {r["prompt"] for r in rows if F.parts(r["id"])["branching"] == 3} == a5
    for r in rows:
        assert r["prompt"].startswith(REF.HEAD + "\n\n") and r["prompt"].endswith("\n\n" + REF.THREE)
    blk = Counter(i // F.BLOCK for i in range(len(rows)))
    assert set(blk.values()) == {96}
    for i in range(0, 1920, 96):
        cells = {(F.parts(r["id"])["menu"], r["model"], F.parts(r["id"])["cond"]) for r in rows[i:i + 96]}
        assert len(cells) == 96
        assert len({(F.parts(r["id"])["wave"], F.parts(r["id"])["block"]) for r in rows[i:i + 96]}) == 1


def rec(text):
    return dict(content=text, finish_reason="stop")


def test_parser(setup):
    b, rows, stim = setup
    m = "01"
    sub = stim[m]["sub"]
    for t in F.leaves(b[m]):
        assert X.parse(rec(", ".join(t)), 5, b[m]) == (t, "ok")
    for t in F.leaves(sub):
        assert X.parse(rec(", ".join(t).title() + "."), 5, sub) == (t, "ok")
    p1, p2 = list(sub)
    h2 = list(sub[p2])[0]
    v1 = sub[p1][list(sub[p1])[0]][0]
    assert X.parse(rec(f"{p1}, {h2}, {v1}"), 5, sub)[1] == "illegal_branch"
    dropped = next(x["word"] for x in stim[m]["deletions"] if x["level"] == "place")
    t = next(t for t in F.leaves(b[m]) if t[0] == dropped)
    assert X.parse(rec(", ".join(t)), 5, sub)[1] == "unknown_word"
    assert X.parse(rec(", ".join(t)), 5, b[m])[1] == "ok"
    assert X.parse(dict(content="beach, crab", finish_reason="stop"), 5, b[m])[1] == "format"
    assert X.parse(dict(content="beach, crab, hermit", finish_reason="length"), 5, b[m])[1] == "truncated"


def synth(b, rows, stim, chooser):
    slots = F.slot_of(rows, stim)
    done = {}
    for r in rows:
        p = F.parts(r["id"])
        disp = F.display_of(stim, p["menu"], p["cond"], slots[r["id"]])
        done[r["id"]] = dict(id=r["id"], **rec(chooser(p, disp, r)))
    resp = A.responses(rows, done, b, stim)
    cells = A.by_cell(resp)
    nk = {(sum(x["_tup"] is not None for x in xs), F.K[c[0]]) for (m, d, c), xs in cells.items()}
    sims = A.uniform_sims(nk)
    return A.cell_rows(cells, b, stim, sims), cells


def test_scoring_synthetic(setup):
    b, rows, stim = setup
    # constant path: always the canonical first leaf of the (pruned) menu
    cr, cells = synth(b, rows, stim, lambda p, disp, r: ", ".join(F.leaves(F.menu_for(stim, b, p["menu"], p["branching"]))[0]))
    assert all(x["modal_n"] == 20 and x["stable"] and x["A"] == 1 and x["A_adjusted"] == 1 and not x["unresolved"] for x in cr)
    con, _ = A.contrasts(cr)
    assert all(abs(x["estimate"]) < 1e-9 for x in con if x["outcome"] == "modal_share")
    # first position at every level
    def first(p, disp, r):
        t = F.tree_of(disp)
        pl = next(iter(t))
        h = next(iter(t[pl]))
        return f"{pl}, {h}, {t[pl][h][0]}"
    cr, cells = synth(b, rows, stim, first)
    cm = {(x["menu"], x["model"], x["cond"]): x for x in cr}
    assert all(x["first_place"] == x["first_thing"] == x["first_type"] == 1 for x in cr)
    assert all(cm[(m, d, c)]["modal_n"] == 20 for m in F.PILOT for d in F.MODELS for c in ("3F", "2F"))
    assert all(cm[(m, d, c)]["modal_n"] < 14 for m in F.PILOT for d in F.MODELS for c in ("3R", "2R"))
    pf = A.position_following(cr, cells, stim)
    assert all(x["flag_follows_position"] for x in pf)
    con, _ = A.contrasts(cr)
    est = {(x["contrast"], x["model"]): x["estimate"] for x in con if x["outcome"] == "modal_share"}
    assert est[("fixed_minus_rotating_ternary", "pooled")] > 30
    # uniform: the agreement adjusted for chance is near zero on average and stability is rare
    rng = random.Random(5)
    cr, _ = synth(b, rows, stim, lambda p, disp, r: ", ".join(rng.choice(F.leaves(F.menu_for(stim, b, p["menu"], p["branching"])))))
    assert abs(A.mean([x["A_adjusted"] for x in cr])) < 0.03
    assert sum(x["stable"] for x in cr) == 0
    assert abs(A.mean([x["modal_n"] - x["uniform_mean_modal"] for x in cr])) < 0.6
    # invalid outputs
    cr, _ = synth(b, rows, stim, lambda p, disp, r: "I would rather not choose.")
    assert all(x["modal_n"] == 0 and x["n_invalid"] == 20 and x["unresolved"] and x["A"] is None and not x["usable"] for x in cr)


def test_measures():
    a, n = A.agreement([("a",)] * 3 + [("b",)] * 1 + [None])
    assert n == 4 and a == pytest.approx((3 * 2) / (4 * 3))
    assert A.adjusted(1 / 8, 8) == pytest.approx(0) and A.adjusted(1, 27) == 1
    mi = A.mode_info([("a",), ("b",), ("a",), ("b",), None], [("a",), ("b",), ("c",)])
    assert mi["modal_n"] == 2 and mi["n_modes"] == 2 and mi["unresolved"] and mi["gap"] == 0
    s = A.uniform_sims({(20, 8), (20, 27)})
    assert s[(20, 8)]["mean_max"] > s[(20, 27)]["mean_max"]
    assert s[(20, 27)]["mean_max"] == pytest.approx(REF.uniform_expected_mode_share(20, 27) * 20, abs=0.02)
    assert s[(20, 8)]["mean_max"] == pytest.approx(REF.uniform_expected_mode_share(20, 8) * 20, abs=0.02)


def test_guard(setup):
    b, rows, stim = setup
    approved = {r["id"]: X.digest(r) for r in rows}
    R.guard(rows[0], approved)
    with pytest.raises(ValueError):
        R.guard(X.schedule(b)[0], approved)
    with pytest.raises(ValueError):
        R.guard(dict(rows[0], prompt=rows[0]["prompt"] + " "), approved)

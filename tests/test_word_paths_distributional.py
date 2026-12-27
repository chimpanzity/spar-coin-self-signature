"""Experiment 107c tests (offline; no request leaves the machine)."""

import tempfile
from pathlib import Path

import pytest

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths_distributional import design as C
from spar_dynamic.word_paths_distributional import reference as V
from spar_dynamic.word_paths_distributional import runner as R
from spar_dynamic.word_paths_distributional.__main__ import Fake

B, BASES, ROWS, CELLS, H = C.build()


def rec(content, finish="stop", refusal=None):
    return dict(content=content, finish_reason=finish, refusal=refusal)


def row(cond, m="01", o=1):
    return next(r for r in ROWS if r["menu"] == m and r["order"] == o and r["cond"] == cond)


def test_digests_and_benchmarks():
    assert C.digests(B, ROWS, H) == C.EXPECTED
    assert V.matches(CELLS) == ([193, 958], [227, 1916])
    assert V.matches(CELLS, True) == ([1122, 8622], [1841, 17244])
    assert all(r["temp"] == 0 and X.request_body(r)["temperature"] == 0 for r in ROWS)
    assert all("seed" not in X.request_body(r) and X.request_body(r)["provider"]["allow_fallbacks"] is False for r in ROWS)


def test_parser_one_word_and_path():
    menu = B["01"]
    p = next(iter(menu))
    t = next(iter(menu[p]))
    v = menu[p][t][0]
    other_t = [x for x in menu[p] if x != t][0]
    for c in ("T2", "S"):
        assert C.parse(rec(v.capitalize() + "."), row(c), B)[:2] == (v, "ok")
        assert C.parse(rec(p), row(c), B)[2] == "wrong_level:place"
        assert C.parse(rec(t), row(c), B)[2] == "wrong_level:thing"
        assert C.parse(rec(f"{p}, {t}, {v}"), row(c), B)[1] == "format"
        assert C.parse(rec("I pick " + v), row(c), B)[1] == "format"
    for c in ("W", "G"):
        assert C.parse(rec(f"{p}, {t}, {v}"), row(c), B)[:2] == (v, "ok")
        assert C.parse(rec(f"{p} {t} {v}"), row(c), B)[1] == "format"
        assert C.parse(rec(f"{p},, {t}, {v}"), row(c), B)[1] == "format"
        bad = C.parse(rec(f"{p}, {other_t}, {v}"), row(c), B)
        assert bad[0] is None and bad[1] == "illegal_branch"  # the final word of an illegal path is never salvaged
        assert C.parse(rec(f"{p}, {t}, {v}", finish="length"), row(c), B)[1] == "truncated"
        assert C.parse(rec(None, refusal="no"), row(c), B)[1] == "refusal"
        assert C.parse(rec(f"{t}, {p}, {v}"), row(c), B)[1] == "wrong_level"


def test_scores_and_cancellation():
    assert V.score(CELLS, "01", 1, "G", "oak") == (0.75, 0.125, 0.625)
    assert V.score(CELLS, "01", 1, "K", None) == (0.0, 0.0, 0.0)
    assert abs(sum(V.score(CELLS, "01", 1, d, "oak")[2] for d in C.MODELS)) < 1e-12
    q = dict(T2=0.1, W=0.4, S=0.2, G=0.3)
    c = V.contrasts(q)
    assert abs(c["interaction"] - ((q["W"] - q["G"]) - (q["T2"] - q["S"]))) < 1e-12


def test_archive_uses_rotating_ternary_only():
    # fixed ternary (3F) prompts reuse Stage A displays, but only 3R rows may enter the reference: two F records per display and model
    assert all(len(CELLS[m, o, d, "F"]) == 2 for m in C.PILOT for o in C.ORDERS for d in C.MODELS)
    import csv
    with open(C.f_csv(), encoding="utf-8") as f:
        fixed = [r for r in csv.DictReader(f) if r["cond"] == "3F"]
    assert fixed and all(r["prompt_sha256"] in BASES for r in fixed)


def frozen_subset(n=48):
    rows = ROWS[:n]
    return rows, {r["id"]: X.digest(r) for r in rows}, {r["id"]: X.body_sha(X.request_body(r)) for r in rows}


def test_guard_and_preflight_refusals():
    rows, ap, bo = frozen_subset()
    r0 = rows[0]
    cases = [([dict(r0, prompt=r0["prompt"] + " ")] + rows[1:], C.TAG),
             ([dict(r0, model="G" if r0["model"] != "G" else "D")] + rows[1:], C.TAG),
             ([dict(r0, id=r0["id"].replace(f"|{r0['model']}|{r0['cond']}", f"|{r0['cond']}|{r0['model']}"))] + rows[1:], C.TAG),
             (rows + [rows[0]], C.TAG), (rows + [ROWS[n] for n in (60,)], C.TAG), (rows, "SPAR_EXP107C_WORD_PATHS_DISTRIBUTIONAL_v1"),
             ([X.schedule(B)[0]] + rows[1:], C.TAG)]
    for rs, tag in cases:
        f = Fake()
        with tempfile.TemporaryDirectory() as td, pytest.raises(ValueError):
            R.run(Path(td), rs, ap, bo, "15", tag, transport=f, sleep=lambda s: None, log=lambda s: None, b=B)
        assert f.calls == 0


def test_runner_resume_budget_and_missing():
    rows, ap, bo = frozen_subset()
    kw = dict(sleep=lambda s: None, log=lambda s: None, b=B)
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        ev, _ = R.run(d, rows, ap, bo, "15", C.TAG, transport=Fake(), **kw)
        assert ev["completed"] == 48
        f = Fake()
        ev, _ = R.run(d, rows, ap, bo, "15", C.TAG, transport=f, **kw)
        assert f.calls == 0 and "read-only" in ev["stage"]
    with tempfile.TemporaryDirectory() as td:
        f = Fake()
        ev, _ = R.run(Path(td), rows, ap, bo, "0.0001", C.TAG, transport=f, **kw)
        assert ev["stage"].endswith("stop") and ev["completed"] == 0 and f.calls == 0
    with tempfile.TemporaryDirectory() as td:
        ev, _ = R.run(Path(td), rows, ap, bo, "15", C.TAG, transport=Fake("fail"), **kw)
        assert ev["completed"] == 47 and len(ev["outstanding"]) == 1 and len(R.jl(Path(td) / "raw" / "failures.jsonl")) == 1

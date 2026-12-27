"""Experiment 107 Stage A offline tests: Appendix C reproduction, displays, schedule, guard, parser, measures, runner."""

import contextlib
import io
import json
import tempfile
from collections import Counter
from pathlib import Path

import pytest

from spar_dynamic.word_paths import analysis as A
from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths import runner as R
from spar_dynamic.word_paths.__main__ import Fake

B = X.bank()
ROWS = X.schedule(B)
APPROVED = {r["id"]: X.digest(r) for r in ROWS}
BODIES = {r["id"]: X.body_sha(X.request_body(r)) for r in ROWS}
HASHES = {"0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8", "0209ff57b04fa2832a306e3cf2be8c0ba4f276f2b910bb8563cb4f3813cf2388",
          "4c623dcd7b603eaf5bba4e2e177a5a15973e8b66a6ab47674590ca5172685bdf", "593215b50e50a7f007e35ffc21dc5c4fae1f622ba639ace203327b524c7587ea",
          "8e045ab9de1dc1f94109010d0d32f7d6d927d62e8a66f402e0b48438da5365e8", "acb6c0cd59ff415563d619ac09dc6c51f9eea691329baff07507e8c1a64fc8d5",
          "95ec498b0bf6089bd64e2c7c52dd66435ef3889fc008821efdc5315510dbde19", "577d2d97cd96509b5b7caf67a48ea67a94f36c6abc62f20c4ff4a3a80bb0c94d",
          "6648a0f09abddc646b2bb0b1494c56074ac879f2711b306c98341ebd59f44001"}


def test_appendix_c_reproduces():
    ns = {k: getattr(REF, k) for k in dir(REF) if not k.startswith("__")}
    ns["bank"] = B
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec((Path(__file__).parent / "word_paths_appendix_c.py").read_text(encoding="utf-8"), ns)
    printed = {w for line in buf.getvalue().splitlines() for w in line.split() if len(w) == 64}
    assert printed == HASHES


def test_displays_balance_and_leakage():
    assert len(B) == 30 and X.PILOT == ("01", "03", "06", "09", "13", "15", "20", "30")
    full = {(m, o): REF.render(B, m, o)[0] for m in B for o in X.ORDERS}
    assert len(full) == 300
    cells = {(m, o, s) for m in X.PILOT for o in X.ORDERS for s in range(1, 6)}
    assert len(cells) == 400 and len({(m, o) for m, o, _ in cells}) == 80
    for m in X.PILOT:
        menu = B[m]
        for blk in range(3):
            lays = [X.layout(B, m, o) for o in range(3 * blk + 1, 3 * blk + 4)]
            for p in menu:
                assert sorted(l["place"][p] for l in lays) == [1, 2, 3]
                for h in menu[p]:
                    assert sorted(l["thing"][(p, h)] for l in lays) == [1, 2, 3]
                    for v in menu[p][h]:
                        assert sorted(l["type"][(p, h, v)] for l in lays) == [1, 2, 3]
        for o in X.ORDERS:
            x = REF.displays(B, m, o)
            places, things = set(menu), {h for p in menu for h in menu[p]}
            types = {v for p in menu for h in menu[p] for v in menu[p][h]}
            assert set(x[1].split(", ")) == places and set(x[2].split(", ")) == things and set(x[3].split(", ")) == types
            assert not (set(x[2].split(", ")) & places) and not (set(x[3].split(", ")) & (places | things))
            assert ":" not in x[4] and x[4].replace("  ", "").split("\n") == [l.split(":")[0].strip() for l in x[5].splitlines()]


def test_schedule_and_guard():
    assert X.digest(ROWS) == X.SCHEDULE_SHA and len({r["id"] for r in ROWS}) == 2400
    p = [X.parts(r["id"]) for r in ROWS]
    assert set(Counter(x["step"] for x in p).values()) == {480} and set(Counter(r["model"] for r in ROWS).values()) == {800}
    for k in range(0, 2400, 120):
        blk = p[k:k + 120]
        assert Counter(x["step"] for x in blk) == {s: 24 for s in range(1, 6)} and {x["rep"] for x in blk} == {1 + k // 1200}
    prompts = {}
    for r, x in zip(ROWS, p):
        prompts.setdefault((x["menu"], x["order"], x["step"]), set()).add(r["prompt"])
        assert r["temp"] == 1 and "e107" not in r["prompt"] and "Kimi" not in r["prompt"] and "Consider" not in r["prompt"]
    assert all(len(v) == 1 for v in prompts.values())
    assert X.request_body(ROWS[0])["temperature"] == 1 and X.request_body(ROWS[0])["max_tokens"] == 128 and "seed" not in X.request_body(ROWS[0])
    sel = {"01": {"D": ("forest", "owl", "barn")}}
    for bad in (REF.schedule(B, "E")[0], REF.schedule(B, "B", sel)[0], REF.schedule(B, "C", sel)[0], dict(ROWS[0], prompt="changed"),
                dict(ROWS[0], id="e107|A|99|D|01|s1.1")):
        with pytest.raises(ValueError):
            REF.first_run_guard(bad, APPROVED)
    for r in ROWS:
        REF.first_run_guard(r, APPROVED)


def rec(content, fr="stop", refusal=None):
    return dict(content=content, finish_reason=fr, refusal=refusal)


def test_parser():
    m = B["01"]
    ok = [(1, "Forest.", ("forest",)), (1, " 'forest' ", ("forest",)), (3, "**snowy**", ("snowy",)),
          (5, "Forest, owl, snowy.", ("forest", "owl", "snowy")), (4, "city ,  taxi", ("city", "taxi"))]
    for s, t, v in ok:
        assert X.parse(rec(t), s, m) == (v, "ok")
    bad = [(1, "I pick forest", "format"), (1, "forest, city", "format"), (5, "forest,,snowy", "format"), (5, "forest, owl, snow-y", "format"),
           (1, "owl", "wrong_level"), (3, "forest", "wrong_level"), (5, "forest, crab, hermit", "illegal_branch"),
           (5, "forest, owl, blue", "illegal_branch"), (4, "forest, snowy", "wrong_level"), (2, "unicorn", "unknown_word"), (1, "", "empty")]
    for s, t, why in bad:
        assert X.parse(rec(t), s, m) == (None, why), t
    assert X.parse(rec("forest", fr="length"), 1, m) == (None, "truncated")
    assert X.parse(rec("forest", refusal="no"), 1, m) == (None, "refusal")
    lay = X.layout(B, "01", 1)
    assert X.positions(("forest", "owl", "snowy"), 5, lay) == (1, 3, 3) and X.positions(("city", "taxi"), 4, lay) == (2, 2)


def filled(v):
    return {(o, r): v for o in X.ORDERS for r in (1, 2)}


def test_measures():
    q = REF.summary20({**filled(("forest",)), **{(o, 2): None for o in range(1, 7)}}, 3)
    assert q["modal_n"] == 14 and q["stable"]
    q = REF.summary20({**filled(("forest",)), **{(o, 2): None for o in range(1, 8)}}, 3)
    assert q["modal_n"] == 13 and not q["stable"]
    # tied early favourite with a resolved endpoint
    g = {1: {i: (("beach",) if i[0] <= 5 else ("forest",)) for i in filled(None)}, 2: filled(("owl",)), 3: filled(("snowy",)),
         4: filled(("forest", "owl")), 5: filled(("forest", "owl", "snowy"))}
    pr = REF.profile(g, B["01"])
    assert pr["path_class"] == "unresolved" and pr["endpoint_class"] == "aligned"
    # thing marginal changes from Step 4 to Step 5; stability counts reconcile with marginals
    rep = {}
    for m in X.PILOT:
        for d in X.MODELS:
            for s in range(1, 6):
                rep[(m, d, s)] = filled(None)
    m = "01"
    rep[(m, "D", 4)] = filled(("forest", "owl"))
    rep[(m, "D", 5)] = {i: (("forest", "tree", "oak") if i[0] <= 7 else ("forest", "owl", "barn")) for i in filled(None)}
    prompts = {(mm, o, s): f"{mm}{o}{s}" for mm in X.PILOT for o in X.ORDERS for s in range(1, 6)}
    stab, counts = A.stability(rep, B, prompts)
    row = next(r for r in stab if r["menu"] == m and r["model"] == "D" and r["step"] == 5)
    assert row["modal_n"] == 14 and row["place_modal_n"] == 20 and row["thing_modes"] == "tree" and row["stable"]
    full = sum(c["count"] for c in counts if c["menu"] == m and c["model"] == "D" and c["step"] == 5 and c["outcome"] == "full")
    for oc in ("place", "thing", "type", "prefix"):
        assert sum(c["count"] for c in counts if c["menu"] == m and c["model"] == "D" and c["step"] == 5 and c["outcome"] == oc) == full == 20
    assert row["same_pairs"] == 10 and row["cross_pairs"] == 180
    con = A.contrasts(rep, B)
    c = next(r for r in con if r["menu"] == m and r["model"] == "D" and r["contrast"] == "4v5 thing")
    assert c["x_modes"] == "owl" and c["y_modes"] == "tree" and c["mode_changed"] and abs(c["pooled_tv"] - 0.7) < 1e-9
    e = next(r for r in con if r["menu"] == "03" and r["model"] == "D" and r["contrast"] == "4v5 thing")
    assert e["pooled_tv"] is None and e["excess"] is None and e["matched_n"] == 0
    x = filled("forest")
    x[(1, 1)] = None
    assert REF.matched_tv(x, filled("beach"))["n"] == 9


def test_runner_resume_cap_and_stops():
    rows = ROWS[:240]
    quiet = dict(sleep=lambda s: None, log=lambda s: None, b=B)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        f1 = Fake("interrupt", n=150)
        with pytest.raises(KeyboardInterrupt):
            R.run(tmp, rows, APPROVED, BODIES, transport=f1, **quiet)
        n_done = len(R.jl(tmp / "raw" / "calls.jsonl"))
        f2 = Fake()
        ev, st = R.run(tmp, rows, APPROVED, BODIES, transport=f2, **quiet)
        recs = R.jl(tmp / "raw" / "calls.jsonl")
        assert ev["stage"] == "A:done" and len(recs) == 240 == len({r["id"] for r in recs}) and f2.calls == 240 - n_done and st.inflight == 0
        assert {r["block"] for r in recs} == {1, 2}
        f3 = Fake()
        ev, _ = R.run(tmp, rows, APPROVED, BODIES, transport=f3, **quiet)
        assert f3.calls == 0 and ev["stage"].startswith("A:complete")
        for mode in ("route", "reject", "reasoning"):
            ev, _ = R.run(tmp / mode, rows, APPROVED, BODIES, transport=Fake(mode, n=5), **quiet)
            assert ev["stage"] == "A:stop" and ev["completed"] < 240
        ev, st = R.run(tmp / "cap", rows, APPROVED, BODIES, transport=Fake(), cap="0.02", **quiet)
        assert ev["stage"] == "A:stop" and "cap" in ev["reason"] and st.committed <= X.dec("0.02")
        ev, _ = R.run(tmp / "prose", ROWS, APPROVED, BODIES, transport=Fake("prose"), **quiet)
        assert ev["stage"] == "A:stop" and "early parse check" in ev["reason"]
        bad = dict(BODIES)
        bad[rows[0]["id"]] = "0" * 64
        f = Fake()
        ev, _ = R.run(tmp / "body", rows, APPROVED, bad, transport=f, **quiet)
        assert ev["stage"] == "A:stop" and "guard" in ev["reason"] and f.calls < 8


def test_provisional_hold():
    class Flaky(Fake):
        def post(self, b):
            with self.lock:
                self.calls += 1
                n = self.calls
            if n == 1:
                return 200, {"error": {"code": 502, "message": "bad gateway"}}
            return super().post(b)
    with tempfile.TemporaryDirectory() as td:
        ev, st = R.run(Path(td), ROWS[:120], APPROVED, BODIES, transport=Flaky(), workers=1, sleep=lambda s: None, log=lambda s: None, b=B)
        led = R.jl(Path(td) / "raw" / "ledger.jsonl")
        assert ev["stage"] == "A:done" and sum(1 for x in led if x.get("provisional")) == 1 and st.provisional == X.worst_call_usd(ROWS[0])

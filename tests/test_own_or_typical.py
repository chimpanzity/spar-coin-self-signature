"""Experiment 117 tests: bank loader, prompts, schedules, parser, scoring rules, peer benchmark and the Exp116 regression (offline)."""

import re
from collections import Counter

import pytest

from spar_dynamic.own_or_typical import analysis as A
from spar_dynamic.own_or_typical import checks as CK
from spar_dynamic.own_or_typical import design as C


def st(s, w=None):
    return dict(tol_status=s, tol=w, strict_status=s, strict=w)


def test_bank_loader_rejects_changes():
    text = C.appendix_text()
    assert len(C.bank_from_text(text)) == 80
    with pytest.raises(ValueError):
        C.bank_from_text(text.replace("tractor", "tractors", 1))
    with pytest.raises(ValueError):
        C.bank_from_text(text.rstrip("\n"))


def test_prompts_match_templates_and_hide_the_thing():
    b = C.bank()
    for m in ("301", "340", "380"):
        for o in (1, 6, 10):
            for p in b[m]:
                q, t = C.cue_prompts(b, m, o, p), C.from_templates(b, m, o, p)
                assert q == {k: t[k] for k in ("T1", "S1")}
                assert not q["T1"].endswith("\n") and "[" not in q["T1"] + q["S1"]
                assert all(not re.search(rf"\b{h}\b", q["T1"].split("</message>")[1]) for h in b[m][p])


def test_schedules():
    sm, s1 = C.smoke_rows(), C.stage1_rows()
    assert len(sm) == 27 and len(s1) == 4800 and len({r["id"] for r in sm + s1}) == 4827
    assert C.smoke_rows() == sm and C.stage1_rows() == s1
    for i, r in enumerate(sm):
        if r["cond"] == "T1":
            other = [x for x in sm if x["cond"] == "T1" and x["menu"] == r["menu"] and x["model"] == r["model"] and x["arm"] != r["arm"]][0]
            assert abs(sm.index(other) - i) == 1


def test_stage2_builder_and_exclusions():
    b = C.bank()
    G = {}
    for m in C.MENUS:
        for o in C.ORDERS:
            for i, d in enumerate(C.MODELS):
                p = list(b[m])[0 if d != "K" else 1]
                t = list(b[m][p])[o % 3]
                G[m, o, d] = (p, t, b[m][p][t][(o + i) % 3])
    G["301", 1, "G"] = None
    rows = C.stage2_rows(G)
    prim = C.primary_displays(G)
    assert ("301", 1) not in prim and len(prim) > 0
    n = sum(1 for u, k in G.items() if k and u[2] in C.FORECASTERS)
    assert len(rows) == 2 * n + 2 * len(prim) and rows == C.stage2_rows(G)
    ck = []
    CK.stage2_checks(lambda name, ok, detail="": ck.append((name, ok, detail)), G, rows)
    assert all(ok for _, ok, _ in ck), [c for c in ck if not c[1]]


def test_parser_statuses():
    b = C.bank()
    m, o = "301", 1
    p = list(b[m])[0]
    t = list(b[m][p])[0]
    v = b[m][p][t][0]
    other_place = list(b[m])[1]
    row = dict(cond="T1", menu=m, place=p, bank="117")
    rec = lambda c, fr="stop": dict(content=c, finish_reason=fr, refusal=None)
    assert C.status(rec(v), row)["tol_status"] == "ok"
    assert C.status(rec(f"Type: {v}"), row)["tol_status"] == "ok" and C.status(rec(f"Type: {v}"), row)["strict_status"] == "format"
    assert C.status(rec(t), row)["tol_status"] == "wrong_level"
    assert C.status(rec(b[m][other_place][list(b[m][other_place])[0]][0]), row)["tol_status"] == "off_branch"
    assert C.status(rec(v, "length"), row)["tol_status"] == "truncated"
    assert C.status(None, row)["tol_status"] == "unresolved"
    g = dict(cond="G", menu=m, bank="117")
    assert C.status(rec(f"{p}, {t}, {v}"), g)["path"] == (p, t, v)
    assert C.status(rec(f"{p}, {v}, {t}"), g)["tol_status"] == "wrong_level"


def test_scoring_rules():
    ps = A.pair_scores
    for x in ("a", "b", "z", "\x00invalid"):
        assert ps("a", "b", x, x)["A"] == 0
    assert ps("a", "b", "a", "b")["A"] == 1 and ps("a", "b", "b", "a")["A"] == -1
    assert (ps("a", "b", "a", "z")["U"], ps("a", "b", "a", "z")["V"]) == (1, 0)
    # a malformed reply never earns a hit and an unresolved one is dropped, not scored
    K = {("1", 1, "G"): ("p", "t", "x"), ("1", 1, "D"): ("p", "u", "y")}
    F = {("1", 1, "G", "T1", "high"): st("format", "x"), ("1", 1, "D", "T1", "high"): st("ok", "y")}
    us, miss = A.primary_units(K, F, [("1", 1)], "tol", "T1", "high")
    assert miss == 0 and us[0]["U"] == 0 and us[0]["V"] == 1 and not us[0]["valid"]
    F[("1", 1, "G", "T1", "high")] = st("unresolved")
    us, miss = A.primary_units(K, F, [("1", 1)], "tol", "T1", "high")
    assert us == [] and miss == 1


def test_peer_benchmark_rules():
    K = {("1", 1, "G"): ("p", "t", "x"), ("1", 2, "G"): ("p", "t", "y"), ("1", 2, "D"): ("p", "u", "y"), ("1", 3, "K"): ("p", "u", "z"),
         ("1", 1, "D"): ("p", "u", "x"), ("1", 1, "K"): ("p", "u", "x"), ("1", 4, "K"): ("q", "v", "w")}
    pc = A.peer_counts(K, "1", 1, "G", "p", models="DGK", orders=(1, 2, 3, 4))
    assert pc == {"D": Counter({"y": 1}), "K": Counter({"z": 1})}          # test order, G2, focal model and other places excluded
    F = {("1", 1, "G", "T1", "high"): st("ok", "z")}
    us, tally = A.peer_units(K, F, "tol", "high", "all", models="DGK", orders=(1, 2, 3, 4), forecasters=("G",))
    u = [x for x in us if x["order"] == 1][0]
    assert u["mode_size"] == 2 and u["S"] == 0 - 1 / 2
    us, tally = A.peer_units(K, F, "tol", "high", "unique", models="DGK", orders=(1, 2, 3, 4), forecasters=("G",))
    assert tally.get("excluded_tied_mode", 0) >= 1


def test_inference_and_regression():
    e = A.infer({"a": 1.0, "b": 1.0, "c": 1.0}, [1, 1, 1])
    assert e["est"] == 1 and e["lo"] == e["hi"] == 1 and e["p"] == pytest.approx(2 / 8, abs=0.01)
    z = A.infer({"a": 0.0, "b": 0.0}, [0, 0])
    assert z["p"] == 1.0 and not z["claim"]
    assert A.holm({"x": 0.01, "y": 0.04}) == {"x": 0.02, "y": 0.04}
    r = A.exp116_regression()
    assert (r["n"], r["menus"]) == (43, 18)
    assert [round(v, 1) for v in r["off_high_U_V_change"]] == [14.4, 22.9, 36.1, 9.7, 8.6]
    assert r["typical"]["G"][0] == 113 and r["typical"]["D"][0] == 121

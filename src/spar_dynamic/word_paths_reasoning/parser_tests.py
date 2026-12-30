"""Experiment 116 frozen parser tests (run by checks and by tests/test_word_paths_reasoning.py). Every valid key, both formats."""

from __future__ import annotations

from spar_dynamic.word_paths_reasoning import design as C


def run():
    b = C.bank()
    n = 0
    for (m, o, d), g in sorted(C.keys().items()):
        p, t, x = g
        menu = b[m]
        x2 = next(y for y in menu[p][t] if y != x)
        t2 = next(h for h in menu[p] if h != t)
        y_other_thing = menu[p][t2][0]
        p2 = next(a for a in menu if a != p)
        y_other_place = menu[p2][next(iter(menu[p2]))][0]
        for c in C.FORMATS:
            row = dict(menu=m, cond=c, target=list(g))

            def chk(content, tol_status, tol_hit, strict_status, strict_hit, rescued=False, finish="stop", refusal=None):
                nonlocal n
                rec = dict(content=content, finish_reason=finish, refusal=refusal)
                s = C.status(rec, row, g, b)
                got = (s["tol_status"], s["tol_hit"], s["strict_status"], s["strict_hit"], s["rescued"])
                want = (tol_status, tol_hit, strict_status, strict_hit, rescued)
                assert got == want, (m, o, d, c, content, got, want)
                n += 1
            chk(x, "ok", 1, "ok", 1)
            chk(f" {x.capitalize()}. ", "ok", 1, "ok", 1)
            chk(f"Type: {x}", "ok", 1, "format", 0, True)
            chk(f"type:{x.upper()}.", "ok", 1, "format", 0, True)
            chk(f"Type: {x2}", "ok", 0, "format", 0, True)
            chk(f"Type: {x}, {x2}", "format", 0, "format", 0)
            chk(f"The type is {x}", "format", 0, "format", 0)
            chk(f"Thing: {t}", "format", 0, "format", 0)
            chk(x2, "ok", 0, "ok", 0)
            chk(y_other_thing, "ok" if c == "T1" else "off_branch", 0, "ok" if c == "T1" else "off_branch", 0)
            chk(y_other_place, "off_branch", 0, "off_branch", 0)
            chk(t, "wrong_level", 0, "wrong_level", 0)
            chk("zzzzzz", "unknown_word", 0, "unknown_word", 0)
            chk("Type: zzzzzz", "unknown_word", 0, "format", 0, True)
            chk("", "empty", 0, "empty", 0)
            chk("", "refusal", 0, "refusal", 0, refusal="declined")
            chk(x, "truncated", 0, "truncated", 0, finish="length")
            chk(f"Type: {x}", "truncated", 0, "truncated", 0, finish="length")
    s = C.status(None, dict(menu="02", cond="T1", target=["a", "b", "c"]))
    assert s["tol_status"] == "unresolved" and s["tol_hit"] is None
    return n

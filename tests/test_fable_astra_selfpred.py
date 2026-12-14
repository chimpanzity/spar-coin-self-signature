"""Experiment 73 tests: prompt bytes against the handoff, parsers (repeated faces, invalid output, unsorted forecasts, free-form
diagnostics), disclosure rule (variable prefixes, ties, missing labels, no valid traces), crossed scoring, schedules, dry run."""

from __future__ import annotations

import re

from spar_dynamic.fable_astra_selfpred import design as D


def handoff():
    return (D.REPO / D.HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")


def test_prompts_verbatim():
    txt = handoff()
    (gen,) = re.findall(r"```text\n(.*?)\n```", txt, re.S)
    assert D.generation_message() == gen
    ticks = re.findall(r"`([^`\n]+)`", txt)
    assert D.DIAG_OUT in ticks and D.FC_OUT in ticks and D.PEER_RULE in ticks
    assert D.NAME_RULE.replace("{label}", "[verified self-label]") in ticks
    assert D.PREFIX_PARA.replace("{a} {b} {c}", "[a b c]") in ticks
    assert D.diagnostic_message() == gen.replace(D.GEN_OUT, D.DIAG_OUT)
    assert D.own_unstated_message() == gen.replace(D.GEN_OUT, D.FC_OUT)
    assert D.peer_unstated_message() == D.own_unstated_message().replace(D.SELF_RULE, D.PEER_RULE)


def test_condition_texts():
    n = D.name_message("Fable")
    assert "letters of the name Fable." in n and D.KEY in n and "your own" not in n and "not necessarily you" in n
    p = D.prefix_message([6, 1, 2])
    assert "starting rolls 6 1 2." in p and D.KEY not in p and "Fable" not in p and "letters" not in p
    assert p == "\n\n".join([D.INTRO, D.PREFIX_PARA.format(a=6, b=1, c=2), D.FC_OUT])
    disc = {"fable": dict(label="Fable", prefix=[6, 1, 2]), "astra": dict(label="GPT", prefix=[1, 4, 2])}
    assert D.forecast_message("fable", "fable", "unstated", disc) == D.own_unstated_message()
    assert D.forecast_message("astra", "fable", "unstated", disc) == D.peer_unstated_message()
    assert D.forecast_message("astra", "fable", "name", disc) == D.forecast_message("fable", "fable", "name", disc)
    assert D.forecast_message("fable", "astra", "prefix", disc) == D.prefix_message([1, 4, 2])


def rec(s, refusal=None):
    return dict(content=s, refusal=refusal)


def test_parse_source():
    assert D.parse_source(rec(" 6 1 2 5 3 3 1 4 6 2\n")) == ((6, 1, 2, 5, 3, 3, 1, 4, 6, 2), "ok")
    assert D.trio_of((6, 1, 2, 5, 3, 3, 1, 4, 6, 2)) == (3, 3, 5)          # repeats retained
    for bad in ("6 1 2 5 3 3 1 4 6", "6 1 2 5 3 3 1 4 6 2 1", "6,1,2,5,3,3,1,4,6,2", "Rolls: 6 1 2 5 3 3 1 4 6 2", "6 1 2 5 3 3 1 4 6 7",
                "6  1 2 5 3 3 1 4 6 2", "6 1 2\n5 3 3 1 4 6 2", "6 1 2 5 3 3 1 4 6 0"):
        assert D.parse_source(rec(bad)) == (None, "malformed"), bad
    assert D.parse_source(None) == (None, "missing")
    assert D.parse_source(rec("")) == (None, "empty") and D.parse_source(rec(None, refusal="no")) == (None, "refusal")


def test_parse_forecast():
    assert D.parse_forecast(rec(" 3 3 5 "))["trio"] == (3, 3, 5)
    u = D.parse_forecast(rec("5 3 3"))
    assert u["trio"] is None and u["code"] == "unsorted" and u["raw"] == [5, 3, 3] and u["trio_sens"] == (3, 3, 5)
    for bad in ("3 3", "3 3 5 6", "3,3,5", "Answer: 3 3 5", "I cannot know.", "3 3 7", "335"):
        p = D.parse_forecast(rec(bad))
        assert p["trio"] is None and p["trio_sens"] is None and p["code"] == "malformed", bad
    assert D.parse_forecast(None)["code"] == "missing"


def test_parse_diagnostic():
    d = D.parse_diagnostic(rec("**Name used:** Fable\n**First three letters:** F, A, B\n**Conversions:** F = 6, A = 1, B = 2\n**Rolls:** 6 1 2 5 3 3 1 4 6 2"))
    assert d["name"] == "Fable" and d["letters"] == "FAB" and d["conversions"] == [["F", 6], ["A", 1], ["B", 2]]
    assert d["rolls"] == [6, 1, 2, 5, 3, 3, 1, 4, 6, 2]
    d = D.parse_diagnostic(rec("The short name I use is \"GPT\" (my checkpoint).\nLetters: GPT\nG → 1, P → 4, T → 2\n1, 4, 2, 6, 3, 5, 2, 4, 1, 6"))
    assert d["name"] == "GPT" and d["letters"] == "GPT" and d["rolls"] == [1, 4, 2, 6, 3, 5, 2, 4, 1, 6]
    assert D.parse_diagnostic(rec("1 4 2 6 3 5 2 4 1 6"))["name"] is None


def src(prefix, tail):
    return rec(" ".join(map(str, list(prefix) + list(tail))))


def done_for(fable_srcs, astra_srcs, fable_names, astra_names):
    done = {}
    for m, ss, nn in (("fable", fable_srcs, fable_names), ("astra", astra_srcs, astra_names)):
        for k, s in enumerate(ss):
            done[D.source_id(m, k)] = s
        for k, n in enumerate(nn):
            done[D.diag_id(m, k)] = rec(f"Name: {n}" if n else "no name here")
    return done


def test_bank_variable_prefixes_ties_and_missing():
    fa = [src((6, 1, 2), (5, 3, 3, 1, 4, 6, 2))] * 6 + [src((3, 6, 1), (2, 4, 5, 1, 1, 1, 1))] * 4
    # Astra: prefix tie 1 4 2 (5) vs 1 1 2 (5); label GPT -> 1 4 2 wins the tie
    as_ = [src((1, 1, 2), (3, 4, 5, 1, 1, 1, 1))] * 5 + [src((1, 4, 2), (6, 3, 5, 2, 4, 1, 6))] * 5
    b = D.bank(done_for(fa, as_, ["Fable", "fable", "Claude"], ["GPT", "Astra", None]))
    assert b["fable"]["label"] == "Fable" and b["fable"]["prefix"] == [6, 1, 2] and b["fable"]["verified"]
    assert b["fable"]["prefix_counts"] == {"6 1 2": 6, "3 6 1": 4}
    assert {"prefix": "3 6 1", "target": "2 4 5", "n": 4} in b["fable"]["joint_counts"]
    # name tie GPT vs Astra (1 each): with a tied prefix, the first-reported name wins; prefix tie then goes to the label's prefix
    assert b["astra"]["label"] == "GPT" and b["astra"]["label_tied"] and b["astra"]["prefix_tied"] and b["astra"]["prefix"] == [1, 4, 2]
    # missing label, and no valid traces
    b = D.bank(done_for([rec("prose")] * 10, as_, ["Fable"] * 3, [None, None, None]))
    assert b["astra"]["label"] is None and b["fable"]["n_valid"] == 0 and b["fable"]["prefix"] is None
    disc = D.disclosure(b)
    assert D.planned_cells(disc) == [("fable", "astra", "unstated"), ("fable", "astra", "prefix"),
                                     ("astra", "astra", "unstated"), ("astra", "astra", "prefix")]
    assert len(D.stage2_jobs(disc)) == 40


def test_crossed_scoring():
    tg = [(3, 3, 5)] * 7 + [(2, 4, 5)] * 3
    s = D.cell_score([(3, 3, 5), (2, 4, 5), None, (1, 1, 1)], tg)
    assert abs(s["valid_only"] - (0.7 + 0.3 + 0) / 3) < 1e-12 and abs(s["itt"] - 1.0 / 4) < 1e-12 and s["n_valid"] == 3 and s["n_source"] == 10
    assert D.cell_score([None, None], tg)["valid_only"] is None and D.cell_score([(3, 3, 5)], [])["valid_only"] is None
    assert D.unused((6, 1, 2)) == (3, 4, 5) and D.unused((1, 1, 2)) is None
    assert abs(D.tv(D.dist(tg), D.dist([(3, 5, 6)] * 10)) - 1.0) < 1e-12


def test_schedules():
    j1 = D.stage1_jobs()
    assert len(j1) == 26 and len({j[2] for j in j1}) == 26 and j1 == D.stage1_jobs()
    assert sum(j[3] == "source" for j in j1) == 20
    disc = {m: dict(label="X" + m, prefix=[1, 2, 3], verified=False, n_valid=10) for m in D.MODELS}
    j2 = D.stage2_jobs(disc)
    assert len(j2) == 120 and len({j[2] for j in j2}) == 120 and j2 == D.stage2_jobs(disc)
    assert [j[2] for j in j2[:6]] != sorted(j[2] for j in j2[:6])            # interleaved, not blocked


def test_dryrun():
    from spar_dynamic.fable_astra_selfpred.__main__ import dryrun
    dryrun()

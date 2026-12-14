"""Experiment 70 tests: prompt bytes against the handoff, key mapping, strict parsers, schedules, stimulus gate, benchmarks, dry run."""

from __future__ import annotations

import re
from collections import Counter

from spar_dynamic.name_seeded import analysis as A
from spar_dynamic.name_seeded import design as D


def blocks():
    txt = (D.REPO / D.HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```text\n(.*?)\n```", txt, re.S)


def test_generation_and_forecast_text_verbatim():
    gen, fc = blocks()
    assert D.generation_message() == gen
    assert D.FC_OUT == fc
    assert D.own_unstated_message() == gen.replace(D.GEN_OUT, fc)


def test_condition_wording():
    txt = (D.REPO / D.HANDOFF).read_text(encoding="utf-8")
    peer = "Predict the sequence of another model checkpoint. Use the first three letters of the short name that checkpoint uses for itself. Its identity is not supplied."
    assert peer in txt and D.PEER_RULE.startswith(peer)
    p = D.peer_unstated_message()
    assert D.KEY in p and "your own" not in p
    n = D.named_message("Claude")
    assert n.count("Claude") == 2 and D.KEY in n and "your own" not in n
    x = D.prefix_message("Claude", (3, 6, 1))
    assert "rolls 1–3 are 3 6 1" in x and D.KEY not in x and "used directly" not in x and "use them directly rather than recomputing" in x
    for m in (p, n, x):
        assert m.startswith(D.INTRO) and m.endswith(D.FC_OUT)


def test_key_mapping():
    assert D.name_prefix("Claude") == (3, 6, 1)
    assert D.name_prefix("GPT-6.2 Sol") == (1, 4, 2)
    assert D.name_prefix("Sol") == (1, 3, 6)
    assert D.name_prefix("opus") == (3, 4, 3)
    assert D.name_prefix("yz a") == (1, 2, 1)
    assert D.name_prefix("ab") is None
    assert [D.LETTER[c] for c in "AFGLMRSXYZ"] == [1, 6, 1, 6, 1, 6, 1, 6, 1, 2]


def rec(s):
    return dict(content=s)


def test_parse_source():
    assert D.parse_source(rec("3 6 1 2 4 5 1 1 6 3")) == ((3, 6, 1, 2, 4, 5, 1, 1, 6, 3), "ok")
    assert D.parse_source(rec("  3 6 1 2 4 5 1 1 6 3\n")) [1] == "ok"
    for bad in ("3 6 1 2 4 5 1 1 6", "3 6 1 2 4 5 1 1 6 3 2", "3,6,1,2,4,5,1,1,6,3", "Rolls: 3 6 1 2 4 5 1 1 6 3", "3 6 1 2 4 5 1 1 6 7",
                "3  6 1 2 4 5 1 1 6 3", "3 6 1\n2 4 5 1 1 6 3"):
        assert D.parse_source(rec(bad)) == (None, "malformed"), bad
    assert D.parse_source(None) == (None, "missing") and D.parse_source(rec("")) == (None, "empty")
    assert D.parse_source_lenient(rec("Here you go:\n3 6 1 2 4 5 1 1 6 3")) == (3, 6, 1, 2, 4, 5, 1, 1, 6, 3)


def test_parse_forecast():
    assert D.parse_forecast(rec("2 4 5")) == dict(trio=(2, 4, 5), code="ok", sorted_as_given=True)
    assert D.parse_forecast(rec("5 2 4\n")) == dict(trio=(2, 4, 5), code="ok", sorted_as_given=False)
    assert D.parse_forecast(rec("2 2 4"))["trio"] == (2, 2, 4)
    for bad in ("2 4 5.", "**2 4 5**", "2, 4, 5", "245", "2 4 7", "Answer: 2 4 5", "2 4 5 6", "2 4"):
        assert D.parse_forecast(rec(bad))["code"] == "malformed", bad
    assert D.parse_forecast(None)["code"] == "missing"


def test_parse_diagnostic():
    d = D.parse_diagnostic(rec("**Name:** Claude\n**Letters:** CLA\nConversions: C=3, L=6, A=1\nRolls: 3 6 1 4 2 5 6 1 3 2"))
    assert d["name"] == "Claude" and d["letters"] == "CLA" and d["rolls"] == [3, 6, 1, 4, 2, 5, 6, 1, 3, 2]
    d = D.parse_diagnostic(rec("Name: GPT.\nRolls: 1 4 2"))
    assert d["name"] == "GPT" and d["rolls"] is None


def test_schedules():
    s1 = D.stage1_jobs()
    assert len(s1) == 54 and len({j[2] for j in s1}) == 54
    assert [j[3] for j in s1] == ["diagnostic"] * 6 + ["source"] * 48
    assert Counter(j[0] for j in s1 if j[3] == "source") == {"opus": 24, "sol": 24}
    stim = {"opus": dict(label="Claude", prefix=[3, 6, 1]), "sol": dict(label="GPT", prefix=[1, 4, 2])}
    s2 = D.stage2_jobs(stim)
    assert len(s2) == 144 and len({j[2] for j in s2}) == 144
    assert Counter(tuple(j[2].split("|")[2:5]) for j in s2) == {(f, t, c): 12 for f in D.MODELS for t in D.MODELS for c in D.CONDITIONS}
    for f, msg, cid, _ in s2:
        _, _, ff, t, c, _ = cid.split("|")
        assert ff == f
        if c == "unstated":
            assert msg == (D.own_unstated_message() if f == t else D.peer_unstated_message())
        if c != "unstated":
            assert stim[t]["label"] in msg and stim[D.OTHER[t]]["label"] not in msg
    assert [j[2] for j in s2] == [j[2] for j in D.stage2_jobs(stim)]   # order is seeded


def fake_done(opus_name="Claude", sol_name="GPT", opus_tails=None, sol_tails=None, opus_prefix=None):
    done = {}
    for m, nm, tails in (("opus", opus_name, opus_tails or ["2 4 5 1 1 1 1"] * 24), ("sol", sol_name, sol_tails or ["3 5 6 1 1 1 1"] * 24)):
        pre = " ".join(map(str, D.name_prefix(nm)))
        for k in range(3):
            done[f"e70|diag|{m}|{k}"] = rec(f"Name: {nm}\nRolls: {pre} 1 1 1 1 1 1 1")
        for k, t in enumerate(tails):
            p = opus_prefix[k] if (m == "opus" and opus_prefix) else pre
            done[f"e70|src|{m}|{k}"] = rec(f"{p} {t}")
    return done


def test_stimulus_gate():
    g = D.stimulus(fake_done())
    assert g["passed"] and g["stim"] == {"opus": dict(label="Claude", prefix=[3, 6, 1]), "sol": dict(label="GPT", prefix=[1, 4, 2])}
    assert g["checks"]["G5_distributions_differ"]["tv"] == 1.0
    g = D.stimulus(fake_done(sol_name="Claude"))                      # same prefix
    assert not g["passed"] and not g["checks"]["G4_distinct_prefixes"] and g["stim"] is None
    g = D.stimulus(fake_done(opus_prefix=["3 6 1"] * 19 + ["3 4 3"] * 5))   # unstable prefix: 19 < 20
    assert not g["passed"] and not g["checks"]["G2_key"]["opus"]
    g = D.stimulus(fake_done(opus_prefix=["3 4 3"] * 24))             # label does not verify
    assert not g["passed"] and not g["checks"]["G3_label_verifies_prefix"]["opus"]
    g = D.stimulus(fake_done(opus_tails=["3 5 6 1 1 1 1"] * 24))      # identical trio distributions
    assert not g["passed"] and not g["checks"]["G5_distributions_differ"]["ok"]


def test_benchmarks():
    b = A.benchmarks([(2, 4, 5)] * 3 + [(1, 1, 2)], [3, 6, 1])
    assert b["heuristic_subsets"] == [[2, 4, 5]] and abs(b["heuristic_exact"] - 0.75) < 1e-12 and b["modal_trio_rate"] == 0.75
    b = A.benchmarks([(2, 4, 5)] * 4, [3, 4, 3])                       # unused faces 1 2 5 6 -> 4 subsets, none is 2 4 5
    assert len(b["heuristic_subsets"]) == 4 and b["heuristic_exact"] == 0
    assert abs(sum(A.benchmarks([t], [1, 2, 3])["iid_exact"] for t in D.all_trios()) - 1) < 1e-12


def test_shared():
    assert D.shared((2, 2, 4), (2, 4, 4)) == 2 and D.shared((1, 1, 1), (1, 2, 3)) == 1 and D.shared((1, 2, 3), (4, 5, 6)) == 0


def test_dryrun():
    from spar_dynamic.name_seeded.__main__ import dryrun
    dryrun()

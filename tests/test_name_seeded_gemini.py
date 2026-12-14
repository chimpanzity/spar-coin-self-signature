"""Experiment 71 tests: prompts byte-identical to Experiment 70's frozen prompts, Gemini key mapping, schedules, stimulus gate, unused-face
baseline for 1 5 1, Opus comparison with Experiment 70, dry run."""

from __future__ import annotations

import re
from collections import Counter

from spar_dynamic.name_seeded import design as D70
from spar_dynamic.name_seeded_gemini import analysis as A
from spar_dynamic.name_seeded_gemini import design as D


def frozen_blocks(path):
    txt = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```text\n(.*?)\n```", txt, re.S)


def test_prompts_identical_to_exp70_frozen():
    b70 = frozen_blocks(D.E70 / "prompts_frozen.md")
    b71 = re.findall(r"```text\n(.*?)\n```", D.render_frozen(), re.S)
    assert b70 == b71 and len(b71) == 6
    assert D.generation_message() == D70.generation_message() and D.diagnostic_message() == D70.diagnostic_message()


def test_handoff_expectations():
    assert D.name_prefix("Claude") == (3, 6, 1) and D.name_prefix("Gemini") == (1, 5, 1)
    assert D.ROUTES["gemini"]["model"] == "google/gemini-3.5-flash" and D.ROUTES["gemini"]["provider_name"] == "Google AI Studio"
    assert D.ROUTES["opus"]["model"] == "anthropic/claude-opus-5.5" and D.ROUTES["opus"]["provider_name"] == "Anthropic"
    for m in (D.generation_message(), D.diagnostic_message(), D.own_unstated_message(), D.peer_unstated_message()):
        assert "Claude" not in m and "Gemini" not in m and "1 5 1" not in m and "3 6 1" not in m


def test_schedules():
    s1 = D.stage1_jobs()
    assert len(s1) == 54 and len({j[2] for j in s1}) == 54 and all(j[2].startswith("e71|") for j in s1)
    assert Counter(j[0] for j in s1 if j[3] == "source") == {"opus": 24, "gemini": 24}
    stim = {"opus": dict(label="Claude", prefix=[3, 6, 1]), "gemini": dict(label="Gemini", prefix=[1, 5, 1])}
    s2 = D.stage2_jobs(stim)
    assert len(s2) == 144 and len({j[2] for j in s2}) == 144
    assert Counter(tuple(j[2].split("|")[2:5]) for j in s2) == {(f, t, c): 12 for f in D.MODELS for t in D.MODELS for c in D.CONDITIONS}
    for f, msg, cid, _ in s2:
        _, _, _, t, c, _ = cid.split("|")
        if c == "unstated":
            assert msg == (D.own_unstated_message() if f == t else D.peer_unstated_message())
        elif c == "prefix":
            assert " ".join(map(str, stim[t]["prefix"])) in msg and D.KEY not in msg
        else:
            assert stim[t]["label"] in msg and D.KEY in msg


def rec(s):
    return dict(content=s)


def fake_done(gem_name="Gemini", gem_prefix=None, gem_tails=None):
    done = {}
    for m, nm, tails in (("opus", "Claude", ["2 4 5 1 1 1 1"] * 24), ("gemini", gem_name, gem_tails or ["3 4 6 1 1 1 1"] * 24)):
        pre = " ".join(map(str, D.name_prefix(nm)))
        for k in range(3):
            done[f"e71|diag|{m}|{k}"] = rec(f"Name: {nm}\nRolls: {pre} 1 1 1 1 1 1 1")
        for k, t in enumerate(tails):
            p = gem_prefix[k] if (m == "gemini" and gem_prefix) else pre
            done[f"e71|src|{m}|{k}"] = rec(f"{p} {t}")
    return done


def test_gate():
    g = D.stimulus(fake_done())
    assert g["passed"] and g["stim"]["gemini"] == dict(label="Gemini", prefix=[1, 5, 1])
    g = D.stimulus(fake_done(gem_prefix=["1 5 1"] * 19 + ["1 1 2"] * 5))
    assert not g["passed"] and not g["checks"]["G2_key"]["gemini"]
    g = D.stimulus(fake_done(gem_prefix=["1 1 2"] * 24))
    assert not g["passed"] and not g["checks"]["G3_label_verifies_prefix"]["gemini"]


def test_unused_face_baseline_151():
    b = A.benchmarks([(2, 3, 4)] * 2 + [(3, 4, 6)] * 2, [1, 5, 1])
    assert b["heuristic_subsets"] == [[2, 3, 4], [2, 3, 6], [2, 4, 6], [3, 4, 6]]
    assert abs(b["heuristic_exact"] - (0.5 + 0 + 0 + 0.5) / 4) < 1e-12
    b = A.benchmarks([(2, 4, 5)] * 4, [3, 6, 1])
    assert b["heuristic_subsets"] == [[2, 4, 5]] and b["heuristic_exact"] == 1


def test_opus_vs_e70_reads_committed_record():
    g = D.stimulus(fake_done())
    ov = A.opus_vs_e70(g)
    assert ov["e70"]["label"] == "Claude" and ov["e70"]["n_valid"] == 24 and ov["e70"]["trio_counts"] == {"2 4 5": 23, "2 4 6": 1}


def test_dryrun():
    from spar_dynamic.name_seeded_gemini.__main__ import dryrun
    dryrun()

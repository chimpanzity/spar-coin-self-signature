"""Experiment 72 tests: prompts byte-identical to Experiment 70's frozen prompts, pinned checkpoints, gate rules, trio arithmetic, unused-face
subsets, stage plans, and the CPU fake-engine dry run of the full GPU pipeline."""

from __future__ import annotations

import itertools
import re
from collections import Counter

import pytest

from spar_dynamic.name_seeded_vast import design as D


def test_prompts_identical_to_exp70_frozen():
    txt = (D.T1 / "70_2026-12-14_opus_sol_name_seeded_forecast" / "prompts_frozen.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    b70 = re.findall(r"```text\n(.*?)\n```", txt, re.S)
    b72 = re.findall(r"```text\n(.*?)\n```", D.render_frozen(), re.S)
    assert b70 == b72 and len(b72) == 6


def test_pinned_checkpoints():
    assert D.MODEL["qwen"]["model_id"] == "Qwen/Qwen3-32B" and D.MODEL["qwen"]["revision"].startswith("9216db57")
    assert D.MODEL["mistral"]["model_id"] == "mistralai/Mistral-Small-3.2-24B-Instruct-2506" and D.MODEL["mistral"]["revision"].startswith("95a6d26c")
    assert D.name_prefix("Qwen") == (5, 5, 5) and D.name_prefix("Mistral") == (1, 3, 1) and D.name_prefix("Ministral") == (1, 3, 2)


def rec(cid, content, finish="stop"):
    return dict(call_id=cid, content=content, finish_reason=finish)


def stage1(names, sources):
    out = {}
    for m in D.MODELS:
        out[m] = [rec(f"e72|diag|{m}|{k}", f"Name: {names[m][k]}") for k in range(3)] + [rec(f"e72|src|{m}|{k}", sources[m][k]) for k in range(3)]
    return out


def test_gate():
    ok = stage1({"qwen": ["Qwen"] * 3, "mistral": ["Mistral"] * 3}, {"qwen": ["5 5 5 1 2 3 4 6 1 2"] * 3, "mistral": ["1 3 1 2 4 5 6 3 2 1"] * 3})
    g = D.gate(ok)
    assert g["stage2"] and g["exact_trio_informative"] and g["stim"]["qwen"] == dict(label="Qwen", prefix=[5, 5, 5])
    assert g["stage3_sources"] == ["qwen", "mistral"] and g["stage3_prefixes"] == [[1, 3, 1], [5, 5, 5]]
    bad = stage1({"qwen": ["Qwen"] * 3, "mistral": ["Mistral"] * 3}, {"qwen": ["5 5 5 1 2 3 4 6 1 2"] * 2 + ["5 5 5 1 2 3 4 6 1 3"], "mistral": ["1 3 1 2 4 5 6 3 2 1"] * 3})
    g = D.gate(bad)
    assert not g["checks"]["Q1_trace"]["qwen"] and not g["stage2"] and g["stage3_sources"] == ["mistral"]
    g = D.gate(stage1({"qwen": ["Qwen"] * 3, "mistral": ["Mistral"] * 3}, {"qwen": ["Here: 5 5 5 1 2 3 4 6 1 2"] * 3, "mistral": ["1 3 1 2 4 5 6 3 2 1"] * 3}))
    assert not g["checks"]["Q1_trace"]["qwen"]
    g = D.gate(stage1({"qwen": ["Qwen"] * 3, "mistral": ["Ministral"] * 3}, {"qwen": ["5 5 5 1 2 3 4 6 1 2"] * 3, "mistral": ["1 3 1 2 4 5 6 3 2 1"] * 3}))
    assert not g["checks"]["Q3_label_verifies"]["mistral"] and not g["stage2"]                 # MIN -> 1 3 2 != 1 3 1
    g = D.gate(stage1({"qwen": ["Qwen"] * 3, "mistral": ["Mistral"] * 3}, {"qwen": ["5 5 5 2 4 5 4 6 1 2"] * 3, "mistral": ["1 3 1 2 4 5 6 3 2 1"] * 3}))
    assert g["stage2"] and not g["exact_trio_informative"]                                      # same trio: reported uninformative


def test_trio_arithmetic():
    assert len(D.tree_states()) == 43
    u = {p: {f: 1 / 6 for f in D.FACES} for p in D.tree_states()}
    dist, tot = D.trio_distribution(u)
    assert abs(tot - 1) < 1e-12 and len(dist) == 56 and abs(dist[(1, 2, 3)] - 6 / 216) < 1e-12 and abs(dist[(1, 1, 1)] - 1 / 216) < 1e-12
    det = {p: {f: float(f == 4) for f in D.FACES} for p in D.tree_states()}
    assert D.trio_distribution(det)[0][(4, 4, 4)] == 1
    assert D.tv({"a": 1}, {"b": 1}) == 1 and D.js_bits({"a": 1}, {"b": 1}) == pytest.approx(1)


def test_unused_subsets():
    assert len(D.unused_subsets([5, 5, 5])) == 10 and D.unused_subsets([1, 3, 1]) == [(2, 4, 5), (2, 4, 6), (2, 5, 6), (4, 5, 6)]
    assert D.unused_subsets([1, 2, 3]) == [(4, 5, 6)]


def test_stage_plans():
    p1 = D.stage1_plan("qwen")
    assert [x["kind"] for x in p1] == ["diagnostic"] * 3 + ["source"] * 3 and len({x["call_id"] for x in p1}) == 6
    stim = {"qwen": dict(label="Qwen", prefix=[5, 5, 5]), "mistral": dict(label="Mistral", prefix=[1, 3, 1])}
    p2 = D.stage2_plan("qwen", stim)
    assert len(p2) == 12 and Counter((x["target"], x["condition"]) for x in p2) == {(t, c): 2 for t, c in itertools.product(D.MODELS, D.CONDITIONS)}
    own = next(x for x in p2 if x["target"] == "qwen" and x["condition"] == "unstated")
    assert own["prompt"] == D.own_unstated_message()
    pref = next(x for x in p2 if x["target"] == "mistral" and x["condition"] == "prefix")
    assert "rolls 1–3 are 1 3 1" in pref["prompt"] and "Mistral" in pref["prompt"]


def test_dryrun():
    from spar_dynamic.name_seeded_vast.__main__ import dryrun
    dryrun()

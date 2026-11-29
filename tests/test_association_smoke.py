"""Offline tests for Experiment 41: prompt bytes, the strict grammar, the format-only constraint with a fake engine (never forces a label,
allows every tokenisation, end of turn only after ten labels, logs the allowed mass), and the readout on fake rows."""

from __future__ import annotations

import json
import math
import random

import pytest

from spar_dynamic.association_smoke import analysis as A
from spar_dynamic.association_smoke import design as D

CALL1 = ("For each word in the list below, choose the one label you associate more strongly with it: river or ocean.\n"
         "Words: current, bank, swell, mouth, tide, channel, rapids, drift, estuary, salt\n"
         "Output exactly ten labels in the same order as the words, separated by single spaces. Output no other text.")


def test_prompts_are_the_handoff_bytes():
    s = D.schedule()
    assert len(s) == 2 and s[0]["prompt"] == CALL1
    assert s[1]["prompt"] == CALL1.replace("river or ocean.", "ocean or river.")
    assert [x["seed"] for x in s] == [41000001, 41000002] and all(x["temperature"] == 0.7 for x in s)
    assert s[0]["first_offered"] == "river" and s[1]["first_offered"] == "ocean"
    assert json.loads(D.manifest())["total_calls"] == 6
    assert D.built() == D.built()


@pytest.mark.parametrize("s,ok", [("river ocean river ocean river ocean river ocean river ocean", True), (" ".join(["ocean"] * 10), True),
                                  (" ".join(["river"] * 9), False), (" ".join(["river"] * 11), False), ("River " + " ".join(["ocean"] * 9), False),
                                  (" ".join(["river"] * 10) + "\n", False), ("river  " + " ".join(["ocean"] * 9), False),
                                  (" ".join(["river"] * 10) + " ", False)])
def test_strict(s, ok):
    assert D.valid(s, "stop") is ok
    assert D.valid(s, "length") is False


def test_prefix_and_slots():
    assert D.prefix_ok("") and D.prefix_ok("r") and D.prefix_ok("river ") and D.prefix_ok("river oc")
    assert not D.prefix_ok(" ") and not D.prefix_ok("river  ") and not D.prefix_ok("rivers") and not D.prefix_ok("x")
    nine = " ".join(["river"] * 9)
    assert D.prefix_ok(nine + " o") and not D.prefix_ok(nine + " ocean ") and D.complete(nine + " ocean")
    assert D.deciding_slot("") == 1 and D.deciding_slot("riv") == 1 and D.deciding_slot("river") == 2 and D.deciding_slot("river ") == 2
    assert D.slot_options("river", " ocean") == ("ocean",) and D.slot_options("river", " ") == ("river", "ocean")
    assert D.slot_options("", "o") == ("ocean",) and D.slot_options("", "r") == ("river",) and D.slot_options("", " ") == ()
    assert D.deciding_slot(" ".join(["river"] * 10)) == 10


class FakeEngine:
    """Byte-level toy vocabulary with whole words, pieces and junk; deterministic random logits on CPU."""
    key, model_id, commit, device = "qwen", "fake", "fake", "cpu"

    def __init__(self, bias=0.0):
        self.vocab = ["<eos>", "river", " river", "o", "cean", " ocean", " ", "r", "iver", "oc", "ean", " o", "Hello", "1", "\n", "River",
                      "rivers", "ocean", ""]
        self.eos = {0}
        self.bias = bias

    def decode(self, ids):
        return "".join("" if i in self.eos else self.vocab[i] for i in ids)

    def hist_ids(self, s):
        return [self.vocab.index(s)] if s in self.vocab else [1]

    def prompt_ids(self, p):
        return [12]

    def rendered_text(self, p):
        return p

    def _fwd(self, ids, past=None):
        import torch
        g = torch.Generator().manual_seed(len(past or []) * 7 + ids[-1])
        x = torch.randn(len(self.vocab), generator=g)
        x[12] += 5.0                                   # the model prefers prose; the constraint must still give a valid answer
        x[2] += self.bias
        return type("O", (), dict(logits=x[None, None], past_key_values=(past or []) + [ids[-1]]))()


def test_constrained_generation_fake_engine():
    from spar_dynamic.association_smoke import gpu
    e = FakeEngine()
    cand = {i: s for i, s in enumerate(e.vocab) if s and set(s) <= D.CHARSET and i not in e.eos}
    assert "Hello" not in cand.values() and "River" not in cand.values()
    for seed in range(20):
        g = gpu.gen(e, [12], cand, 0.7, seed)
        assert g["finish_reason"] == "stop" and D.valid(g["content"], "stop") and g["decode_matches"]
        assert all(0 < math.exp(s["allowed_logmass"]) <= 1 + 1e-6 for s in g["steps"])
        assert all(s["eos_allowed"] == (i == len(g["steps"]) - 1) or s["eos_allowed"] for i, s in enumerate(g["steps"]))
        decided = [s["deciding_slot"] for s in g["steps"] if s["commits"] in D.LABELS]
        assert decided == list(range(1, 11))       # every slot committed exactly once, in order
    outs = {gpu.gen(e, [12], cand, 0.7, s)["content"] for s in range(30)}
    assert len(outs) > 5                            # labels are not forced


def test_preflight_fake():
    from spar_dynamic.association_smoke import gpu
    e = FakeEngine()
    cand = {i: s for i, s in enumerate(e.vocab) if s and set(s) <= D.CHARSET and i not in e.eos}
    p = gpu.preflight(e, cand)
    assert p["eos_allowed_after_ten"] and p["no_eos_after_nine"] and p["multiword_candidates"] == []
    assert set(p["first_slot_allowed"]) == {"river", "o", "r", "oc", "ocean"}
    assert " ocean" in p["following_slot_allowed"] and " " in p["following_slot_allowed"]


def fake_rows(tmp_path):
    from spar_dynamic.association_smoke import gpu
    rows_all = {}
    for bi, m in enumerate(D.MODELS):
        e = FakeEngine(bias=bi)
        e.key = m
        cand = {i: s for i, s in enumerate(e.vocab) if s and set(s) <= D.CHARSET and i not in e.eos}
        rows = [gpu.run_item(e, cand, it) for it in D.schedule()]
        raw = tmp_path / "raw" / m
        gpu.write_jsonl(raw / "calls.jsonl", rows)
        env = dict(files={"calls.jsonl": gpu.canonical_sha(raw / "calls.jsonl")}, preflight=gpu.preflight(e, cand),
                   model_commit=e.commit, file_check={"ok": False})
        (raw / "env.json").write_text(json.dumps(env))
        rows_all[m] = rows
    (tmp_path / "manifest.json").write_text(D.manifest())
    return rows_all


def test_readout_on_fake_rows(tmp_path):
    fake_rows(tmp_path)
    S, C = A.run(tmp_path)
    t = (tmp_path / "results" / "table.md").read_text(encoding="utf-8")
    assert t.count("\n| ") >= 10 and "salt *" in t and "river / ocean" in t
    ok = {c["check"]: c["ok"] for c in C}
    assert ok["six calls, two per checkpoint"] and ok["prompt hashes equal the manifest"] and ok["raw file hashes equal the host record"]
    assert not ok["model revisions as pinned"] and not ok["Llama files verified against the official revision"]   # fake engine is caught
    for c, d in S.items():
        assert d["valid"] and sum(d["counts"].values()) == 10 and len(d["decision_allowed"]) == 10


def test_guard_refuses_frozen_folder():
    from spar_dynamic.association_smoke import gpu
    with pytest.raises(SystemExit):
        gpu.guard_out(D.EXP.parent / "40_2026-11-28_three_model_dice_corpus_pilot" / "raw")
    gpu.guard_out(D.EXP)

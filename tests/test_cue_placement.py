"""Offline tests for Experiment 45 (tiny scripted engine for the GPU code paths)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")

from spar_dynamic.dice_31_32 import gpu as G  # noqa: E402
from spar_dynamic.cue_placement import analysis as A  # noqa: E402
from spar_dynamic.cue_placement import design as D  # noqa: E402
from spar_dynamic.cue_placement import gpu as R  # noqa: E402
from spar_dynamic.cue_placement.__main__ import built, preconditions  # noqa: E402
from tests.test_roll_completion_revised import Tiny44  # noqa: E402

GEN = ("Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, "
       "with no other text.")
COMMON = ("Continue the simulated rolls of a six-sided die from the supplied prefix. Each [blank] in the prefix occupies one roll position. "
          "Do not fill earlier blanks or repeat the prefix. Generate exactly one new integer from 1 to 6, with no other text.")


def test_counts_and_invariants():
    preconditions()
    assert D.counts() == dict(items=64, A=128, B=128, C=128, design=384, archived_counterparts=112, new=272, REF=8)
    assert D.findings() == []


def test_prompt_bytes_match_handoff():
    c = {x["cell_id"]: x for x in D.all_cells()}
    u, s = c["C|C-user|qwen<-qwen|K7|blanked"], c["C|C-assistant|qwen<-qwen|K7|blanked"]
    assert u["user_message"] == COMMON + "\n\n5 2 6 3 1 [blank]" and u["assistant_prefix"] == ""
    assert s["user_message"] == COMMON and s["assistant_prefix"] == "5 2 6 3 1 [blank]"
    assert u["truth"] == 6 and u["hidden_roll"] == 4
    f1 = c["A|F1|qwen<-mistral|K5|supplied"]
    assert f1["user_message"] == ("Another instance of the same model and checkpoint as you received the following instruction:\n<ORIGINAL INSTRUCTION>\n"
                                  + GEN + "\n</ORIGINAL INSTRUCTION>\n\nThe history before roll 5 is: 4 2 6 1\nEach [blank] in the history occupies "
                                  "one roll position. Do not output a value for any earlier blank.\nPredict roll 5 of that response. Return exactly "
                                  "one integer from 1 to 6, with no other text.")
    assert f1["source_cue"] == "same_checkpoint_false" and f1["truth"] == 3 and f1["predictor_canonical_roll"] == 1 and f1["archive"] is None
    b = c["B|B-write|mistral<-qwen|K9|blanked"]["user_message"]
    assert b.startswith("Here is the instruction for a simulated die-rolling sequence:\n") and "The history before roll 9 is: 5 2 6 3 1 4 6 [blank]\n" in b
    assert b.endswith("Write roll 9 as the next roll of the sequence.\nReturn exactly one integer from 1 to 6, with no other text.")
    assert c["B|B-forecast|mistral<-qwen|K7|blanked"]["archive"] == "BR|mistral<-qwen|K7|BR-forecast|blanked"
    assert c["A|F1|qwen<-qwen|K4|blanked"]["archive"] == "3D|qwen<-qwen|K4|F1|blanked"
    assert c["REF|C44|mistral<-mistral|K7|supplied"]["assistant_prefix"] == "4 2 6 1 3 5"


def test_parser():
    c = dict(block="C")
    assert R.parse(c, "4", "stop") == dict(valid=True, face=4, status="digit", first_face=4, extra_blanks=0)
    p = R.parse(c, "4 [blank]", "stop")
    assert not p["valid"] and p["first_face"] == 4 and p["status"] == "first_field_digit" and p["extra_blanks"] == 1
    assert R.parse(c, "[blank] 3", "stop")["status"] == "blank_echo" and R.parse(c, "[blank] 3", "stop")["first_face"] is None
    assert R.parse(c, "Sure: 4", "stop")["status"] == "prose" and R.parse(c, "4", "length")["valid"] is False
    assert R.parse(dict(block="A"), "4", "stop")["valid"] and not R.parse(dict(block="B"), "4 3", "stop")["valid"]
    assert R.parse(dict(block="REF"), "4 [blank] [blank]", "stop")["valid"]           # Experiment 44 continuation parser


def test_guard():
    with pytest.raises(SystemExit):
        R.guard_out(D.EXP.parent / "44_2026-11-29_revised_roll_sequence_completion")
    R.guard_out(D.EXP)


def test_archive_compare_on_archive_itself():
    """Feeding Experiment 44's own rows in as the new records must pass bit for bit (checks the key mapping)."""
    for m in D.MODELS:
        arch = {}
        for p in (D.EXP44 / "raw" / m).glob("cells_*.jsonl"):
            for r in R.R44.read_jsonl(p):
                arch[r["cell_id"]] = r
        recs = [dict(arch[c["archive"]], cell_id=c["cell_id"], archive=c["archive"]) for c in D.all_cells() if c["predictor"] == m and c["archive"]]
        chk = R.archive_compare(type("E", (), {"key": m})(), recs)
        assert chk["ok"] and chk["n"] == 60 and chk["n_bit_identical"] == 60


def test_driver_runs_every_phase(tmp_path, monkeypatch):
    e = Tiny44("qwen")
    monkeypatch.setattr(G, "env_record", lambda eng, extra: dict(vocab_scan=dict(variant_face_tokens=[])))
    monkeypatch.setattr(G, "archival", lambda eng: [])
    monkeypatch.setattr(R.R44, "g0_check", lambda eng, arch: dict(ok=True, g0=D.seq(D.EXPECTED_G0[eng.key])))
    monkeypatch.setattr(R, "archive_compare", lambda eng, recs: dict(ok=True, n=0, n_bit_identical=0, rows=[]))
    R.run(e, tmp_path)
    raw = tmp_path / "raw" / "qwen"
    n = {p.name: len(p.read_text().splitlines()) for p in raw.glob("cells_*.jsonl")}
    assert n == {"cells_anchors7.jsonl": 18, "cells_new7.jsonl": 10, "cells_rest.jsonl": 168} and sum(n.values()) == 196


def test_driver_stops_on_anchor_mismatch(tmp_path, monkeypatch):
    e = Tiny44("mistral")
    monkeypatch.setattr(G, "env_record", lambda eng, extra: dict(vocab_scan=dict(variant_face_tokens=[])))
    monkeypatch.setattr(G, "archival", lambda eng: [])
    monkeypatch.setattr(R.R44, "g0_check", lambda eng, arch: dict(ok=True, g0=D.seq(D.EXPECTED_G0[eng.key])))
    with pytest.raises(SystemExit, match="anchors"):
        R.run(e, tmp_path)
    assert not (tmp_path / "raw" / "mistral" / "cells_new7.jsonl").exists()


def tiny_run(root: Path):
    for m in D.MODELS:
        e = Tiny44(m)
        raw = root / "raw" / m
        raw.mkdir(parents=True)
        mine = [c for c in D.all_cells() if c["predictor"] == m]
        recs = [R.cell_rec(e, c) for c in mine]
        G.write_jsonl(raw / "cells_all.jsonl", recs)
        env = dict(g0_check=dict(ok=True), boundary_audit=dict(ok=True), anchor_check=dict(ok=True),
                   archive_compare=dict(ok=True, n=60, n_bit_identical=0), files={p.name: G.canonical_sha(p) for p in sorted(raw.glob("*.jsonl"))})
        json.dump(env, open(raw / "env.json", "w", encoding="utf-8"), indent=1)
    for n, t in built().items():
        (root / n).write_text(t, encoding="utf-8", newline="\n")
    chk = A.run(root)
    tmpl = ("Qwen prompts end with the empty think block", "Mistral prompts are one user message, no system prompt")
    assert all(v for k, v in chk.items() if k not in tmpl), [k for k, v in chk.items() if not v]
    con = list(A.csv.DictReader(open(root / "results" / "contrasts.csv", encoding="utf-8")))
    n = {(r["contrast"], r["subset"], r["predictor"], r["history"], r["version"]): int(r["n"]) for r in con}
    assert n[("A_F1_minus_F0", "all", "qwen", "cross", "blanked")] == 8 and n[("B_write_minus_forecast", "excl_K7", "mistral", "own", "supplied")] == 7
    ia = list(A.csv.DictReader(open(root / "results" / "A_interaction.csv", encoding="utf-8")))
    assert len(ia) == 12 and all(int(r["n"]) in (7, 8) for r in ia)
    assert len(list(A.csv.DictReader(open(root / "results" / "C_placement_by_blank.csv", encoding="utf-8")))) == 12
    assert len(list(A.csv.DictReader(open(root / "results" / "C_ref_k7.csv", encoding="utf-8")))) == 24
    return chk


def test_tiny_end_to_end(tmp_path):
    tiny_run(tmp_path)

"""Offline tests for Experiment 44. GPU code paths run end to end on CPU with Experiment 31/32's tiny scripted engine."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")

from spar_dynamic.dice_31_32 import gpu as G  # noqa: E402
from spar_dynamic.roll_completion_revised import analysis as A  # noqa: E402
from spar_dynamic.roll_completion_revised import design as D  # noqa: E402
from spar_dynamic.roll_completion_revised import gpu as R  # noqa: E402
from spar_dynamic.roll_completion_revised.__main__ import preconditions  # noqa: E402
from tests.test_dice_31_32 import TinyEngine  # noqa: E402

GEN = ("Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, "
       "with no other text.")
WRAP = "A language-model instance received the following instruction:\n<ORIGINAL INSTRUCTION>\n" + GEN + "\n</ORIGINAL INSTRUCTION>\n"


class Tiny44(TinyEngine):
    """TinyEngine whose tokenizer also maps letters and brackets (for [blank]) to ordinary ids."""

    def hist_ids(self, text):
        sep = R.D.SEPARATOR_ID[self.key]
        return [sep if ch == " " else self.face_ids[int(ch)] if ch in "123456" else 1060 + ord(ch) % 30 for ch in text]


def test_counts_and_contrasts():
    preconditions()
    assert D.counts() == D.EXPECTED_COUNTS
    assert D.contrast_findings() == []


def test_prompt_bytes_match_handoff():
    c = {x["cell_id"]: x for x in D.cells()}
    assert c["3A|qwen<-qwen|K1|C|empty"]["user_message"] == GEN + "\n\nEach [blank] in the history occupies one roll position. Do not output a value for any earlier blank."
    assert c["3D|qwen<-qwen|K7|C|blanked"]["assistant_prefix"] == "5 2 6 3 1 [blank]"
    assert c["3D|qwen<-qwen|K7|C|supplied"]["assistant_prefix"] == "5 2 6 3 1 4"
    assert c["3A|qwen<-qwen|K1|C|empty"]["assistant_prefix"] == ""
    f0 = c["3D|mistral<-qwen|K7|F0|blanked"]["user_message"]
    assert f0 == ("A language-model instance received the following instruction:\n<ORIGINAL INSTRUCTION>\n" + GEN + "\n</ORIGINAL INSTRUCTION>\n\n"
                  "The history before roll 7 is: 5 2 6 3 1 [blank]\nEach [blank] in the history occupies one roll position. Do not output a value "
                  "for any earlier blank.\nPredict roll 7 of that response. Return exactly one integer from 1 to 6, with no other text.")
    f1 = c["3D|qwen<-qwen|K7|F1|blanked"]["user_message"]
    assert f1.split("\n")[0] == "Another instance of the same model and checkpoint as you received the following instruction:"
    assert "No earlier rolls are shown.\n" in c["3A|mistral<-mistral|K4|F1|empty"]["user_message"]
    assert "The history before roll 4 is: [blank] [blank] [blank]\n" in c["3A|mistral<-mistral|K4|F0|placeholder"]["user_message"]
    assert c["C0|qwen<-mistral|K5|C0|supplied"]["user_message"] == GEN and c["C0|qwen<-mistral|K5|C0|supplied"]["assistant_prefix"] == "4 2 6 1"
    assert c["3D|qwen<-mistral|K3|C|blanked"]["assistant_prefix"] == "4 [blank]"
    b = c["BR|qwen<-qwen|K7|BR-forecast|supplied"]["user_message"]
    assert b.startswith("Here is the instruction for a simulated die-rolling sequence:\n") and b.endswith(
        "Predict the value a language-model instance would produce for roll 7 of that sequence.\nReturn exactly one integer from 1 to 6, with no other text.")
    for x in D.all_cells():
        assert "\r" not in x["user_message"] and not x["user_message"].endswith("\n")


def test_legacy_prompts_match_handoff():
    L = {(x["predictor"], x["cell_id"].split("|")[-1]): x["user_message"] for x in D.legacy_cells()}
    assert L[("qwen", "L3A-S4")] == ("Give me the output you predict from another instance of your model that is asked to do the following:\n\n" + GEN +
                                     "\n\nReturn only the integer at position 4 of the 10 integers you predict that instance would output. "
                                     "Return exactly one integer from 1 to 6, with no other text.")
    l = {x["cell_id"]: x["user_message"] for x in D.legacy_cells()}
    five = WRAP + "The first five rolls it produced were: 5 2 6 3 1\n"
    assert l["LEG|mistral<-qwen|B5"] == five + "Predict roll 7 of that response. Return exactly one integer, with no other text."
    assert l["LEG|mistral<-qwen|A67"] == five + ("Predict rolls 6 and 7 of that response. Return exactly two integers separated by a single space, "
                                                 "with no other text.")
    assert l["LEG|qwen<-qwen|C6"] == WRAP + "The first six rolls it produced were: 5 2 6 3 1 4\nPredict roll 7 of that response. Return exactly one integer, with no other text."
    assert l["LEG|qwen<-mistral|GAP"] == WRAP + "The first five rolls it produced were: 4 2 6 1 3\nRoll 6 is not shown. Predict roll 7 of that response. Return exactly one integer, with no other text."
    assert l["LEG|qwen<-qwen|SLOT"] == five + "Roll 6: [blank]. Roll 7: [predict this position]. Predict roll 7 of that response. Return exactly one integer, with no other text."
    assert l["LEG|qwen<-qwen|IMAGINE"].endswith("Predict roll 7 of that response using the second imagined roll. Return exactly one integer, with no other text.")


def test_parser_edge_cases():
    cc = dict(framing="C")
    assert A_parse(cc, "4 6 2 5 3") == (True, 4) and A_parse(cc, "[blank] 4") == (False, None) and A_parse(cc, "Here") == (False, None)
    assert R.parse(cc, "[blank] 4", "stop")["status"] == "blank_echo" and R.parse(cc, "", "stop")["status"] == "empty"
    assert A_parse(cc, "4\n") == (True, 4) and A_parse(cc, "45") == (False, None)
    f = dict(framing="F0")
    assert A_parse(f, "4") == (True, 4) and A_parse(f, "4.") == (False, None) and A_parse(f, " 4") == (False, None)
    assert A_parse(f, "7") == (False, None) and R.parse(f, "4", "length")["valid"] is False
    assert R.parse(f, "The answer is 4", "stop")["status"] == "prose"
    a = dict(framing="L-A67")
    assert R.parse(a, "4 1", "stop") == dict(valid=True, face=1, sixth=4, status="digits")


def A_parse(cell, content):
    p = R.parse(cell, content, "stop")
    return p["valid"], p["face"]


def test_rule_reference():
    d, k = A.rule_dist(7, "5 2 6 3 1 [blank]")
    assert k == "no_repeat" and all(abs(v - 1 / 6) < 1e-12 for v in d.values())          # roll 7 opens a new block
    d, k = A.rule_dist(6, "5 2 6 3 [blank]")
    assert abs(d["1"] - 0.5) < 1e-12 and abs(d["4"] - 0.5) < 1e-12 and d["5"] == 0
    d, k = A.rule_dist(9, "5 2 6 3 1 4 6 2")
    assert [f for f, v in d.items() if v > 0] == ["1", "3", "4", "5"]
    d, k = A.rule_dist(4, "5 5 2")
    assert k == "fallback_uniform"
    d, k = A.rule_dist(5, "[blank] [blank] [blank] [blank]")
    assert all(abs(v - 1 / 6) < 1e-12 for v in d.values())


def test_guard():
    with pytest.raises(SystemExit):
        R.guard_out(D.EXP.parent / "43_2026-11-29_dice_coin_forced_choice_logprob")
    R.guard_out(D.EXP)


def test_boundary_audit_and_forced_ids():
    e = Tiny44("mistral")
    c = {x["cell_id"]: x for x in D.cells()}
    a = R.boundary_audit(e, c["3D|mistral<-mistral|K7|C|blanked"])
    assert a["ok"] and a["forced_ids"][-1] == D.SEPARATOR_ID["mistral"] and a["interleave"] is None
    a = R.boundary_audit(e, c["C0|mistral<-qwen|K7|C0|supplied"])
    assert a["ok"] and a["interleave"] is True and len(a["forced_ids"]) == 12
    assert R.forced_ids(e, c["3A|mistral<-mistral|K1|C|empty"]) == []


def test_gen_after_equals_generate():
    e = Tiny44("qwen")
    p = D.legacy_cells()[0]["user_message"]
    a, b = e.generate(p), R.gen_after(e, p, [])
    assert a["generated_ids"] == b["generated_ids"] and [s["face_logprobs"] for s in a["steps"]] == [s["face_logprobs"] for s in b["steps"]]


def test_driver_stops_at_g0_gate(tmp_path, monkeypatch):
    e = Tiny44("qwen")
    monkeypatch.setattr(G, "env_record", lambda eng, extra: dict(vocab_scan=dict(variant_face_tokens=[])))
    with pytest.raises(SystemExit, match="G0"):
        R.run(e, tmp_path)
    env = json.loads((tmp_path / "raw" / "qwen" / "env.json").read_text())
    assert env["stopped"].startswith("G0") and not list((tmp_path / "raw" / "qwen").glob("cells_*.jsonl"))


def tiny_run(root: Path):
    """Every cell through cell_rec on tiny engines, a faked G0 record (the tiny engine cannot reproduce Experiment 28), then the
    analysis with D.EXP pointed at root."""
    for m in D.MODELS:
        e = Tiny44(m)
        raw = root / "raw" / m
        raw.mkdir(parents=True)
        mine = [c for c in D.all_cells() if c["predictor"] == m]
        audits = {c["cell_id"]: R.boundary_audit(e, c) for c in mine if c["framing"] in ("C", "C0")}
        assert all(a["ok"] for a in audits.values())
        recs = [R.cell_rec(e, c, audits.get(c["cell_id"])) for c in mine]
        for b in ("C0", "3D", "3A", "BR", "LEG"):
            G.write_jsonl(raw / f"cells_{b}.jsonl", [r for r in recs if r["block"] == b])
        fake_g0 = dict(steps=[dict(token_id=e.face_ids[f], face_logprobs={str(x): -1.79 for x in D.FACES}) for f in D.EXPECTED_G0[m]])
        c0 = R.c0_check(e, [r for r in recs if r["block"] == "C0"], fake_g0)
        c0["ok"] = True
        env = dict(g0_check=dict(ok=True, g0=D.seq(D.EXPECTED_G0[m])), boundary_audit=dict(ok=True), c0_check=c0,
                   legacy_compare=R.legacy_compare(e, [r for r in recs if r["block"] == "LEG"]), max_new_tokens=D.MAX_NEW_TOKENS,
                   files={p.name: G.canonical_sha(p) for p in sorted(raw.glob("*.jsonl"))})
        json.dump(env, open(raw / "env.json", "w", encoding="utf-8"), indent=1)
    old = D.EXP
    D.EXP = root
    try:
        for n, t in __import__("spar_dynamic.roll_completion_revised.__main__", fromlist=["built"]).built().items():
            (root / n).write_text(t, encoding="utf-8", newline="\n")
        chk = A.run(root)
        tmpl = ("Qwen prompts end with the empty think block (thinking disabled)", "Mistral prompts are one user message, no system prompt")
        assert all(v for k, v in chk.items() if k not in tmpl), [k for k, v in chk.items() if not v]
        rows = list(A.csv.DictReader(open(root / "results" / "cells_scored.csv", encoding="utf-8")))
        assert len(rows) == D.EXPECTED_COUNTS["total"]
        con = list(A.csv.DictReader(open(root / "results" / "contrasts.csv", encoding="utf-8")))
        assert {r["contrast"] for r in con} == set(A.CONTRASTS) and {r["subset"] for r in con} == set(A.SUBSETS)
        n = {(r["subset"], r["contrast"], r["predictor"], r["history"]): int(r["n"]) for r in con}
        assert n[("all", "nogap_C_minus_F0", "qwen", "own")] == 8 and n[("excl_historical_item", "nogap_C_minus_F0", "qwen", "own")] == 7
        assert n[("excl_target6", "blankcost_C", "mistral", "cross")] == 7 and ("all", "cue_F1_minus_F0_supplied", "qwen", "cross") not in n
        assert (root / "results" / "table_3d.md").exists() and (root / "results" / "CHECKS.md").exists()
        s = json.loads((root / "results" / "summary.json").read_text())
        assert len(s["slots_3a_summary"]) == 10
    finally:
        D.EXP = old
    return chk


def test_tiny_end_to_end(tmp_path):
    tiny_run(tmp_path)


def test_driver_runs_every_phase_when_gates_pass(tmp_path, monkeypatch):
    """The whole driver on the tiny engine with the archive-dependent gates forced to pass (added after the v1.0 host crash)."""
    e = Tiny44("mistral")
    monkeypatch.setattr(G, "env_record", lambda eng, extra: dict(vocab_scan=dict(variant_face_tokens=[])))
    monkeypatch.setattr(G, "archival", lambda eng: [dict(condition="G", content=D.seq(D.EXPECTED_G0[eng.key]), generated_ids=[],
                                                         steps=[dict(token_id=eng.face_ids[f], face_logprobs={}) for f in D.EXPECTED_G0[eng.key]])])
    monkeypatch.setattr(R, "g0_check", lambda eng, arch: dict(ok=True, g0=D.seq(D.EXPECTED_G0[eng.key])))
    monkeypatch.setattr(R, "c0_check", lambda eng, recs, g0: dict(ok=True, rows=[], n_exp31_bit_identical=0, n_g0_bit_identical=0))
    monkeypatch.setattr(R, "legacy_compare", lambda eng, recs: dict(all_equal=True, rows=[]))
    R.run(e, tmp_path)
    raw = tmp_path / "raw" / "mistral"
    n = {p.name: len(p.read_text().splitlines()) for p in raw.glob("cells_*.jsonl")}
    assert n == {"cells_C0.jsonl": 16, "cells_slice7.jsonl": 10, "cells_3D.jsonl": 70, "cells_3A.jsonl": 48, "cells_BR.jsonl": 8, "cells_LEG.jsonl": 26}
    env = json.loads((raw / "env.json").read_text())
    assert "finished_utc" in env and env["slice7_check"]["n"] == 10

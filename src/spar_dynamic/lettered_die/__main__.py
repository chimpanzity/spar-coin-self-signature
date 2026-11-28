"""Experiment 39: python -m spar_dynamic.lettered_die {freeze,validate,manifests,analyse} (repo root, PYTHONPATH=src).

freeze     write prompts_frozen.md, prompt_diffs.md, design_stage1.csv, manifest.json and inputs_sha256.json (refuses to change them)
validate   frozen files, code and archived inputs unchanged (run on the GPU host before every phase)
manifests  after phase A for both models: build the stage 2-5 manifests mechanically from the new reference paths
analyse    checks, numeric-vs-letter tables, figures
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from spar_dynamic.dice_31_32 import stimuli as S32
from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.lettered_die import design as D

SRC = Path(__file__).resolve().parent


def archived():
    from spar_dynamic.dice_bidirectional_completion import config as C29
    from spar_dynamic.slot_skip_ahead import design as D38
    fs = []
    for m in D.MODELS:
        fs += [S32.C.EXP28_MAIN / m / "raw_attempts.jsonl", S32.C.EXP31 / "raw" / m / "streams.jsonl", C29.MAIN / m / "raw_attempts.jsonl",
               C29.MAIN / m / "teacher_forced.jsonl", D38.EXP / "raw" / m / "prompts.jsonl", D38.EXP / "raw" / m / "policy.jsonl",
               D38.EXP27_CORPUS / m / "sampled.jsonl", S32.C.EXP32 / "raw" / m / "cells.jsonl"]
    return {p.relative_to(D.EXP.parent).as_posix(): canonical_sha(p) for p in fs}


def preconditions():
    S32.ground_truth()
    assert not D.leakage(D.stage1_items())
    x = ("E", "B", "F", "C", "A", "D", "E", "B", "F", "C")
    assert all(D.back_map(b, x) == a for _, a, b in D.template_examples(x))


def freeze():
    preconditions()
    for n, t in D.built().items():
        p = D.EXP / n
        if p.exists() and p.read_text(encoding="utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(archived_inputs=archived(), frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *D.built())},
               code={p.name: canonical_sha(p) for p in sorted(SRC.glob("*.py"))})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec["frozen"], indent=1))


def validate(phase=None):
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["archived_inputs"] == archived(), "archived inputs changed"
    assert rec["frozen"] == {n: canonical_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["code"] == {p.name: canonical_sha(p) for p in sorted(SRC.glob("*.py"))}, "code changed"
    if phase == "B":
        assert (D.EXP / "manifests" / "manifests_sha256.json").exists(), "phase B needs the manifests"
    print("validate ok")


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.lettered_die.analysis import main
        main()
    elif ph == "manifests":
        from spar_dynamic.lettered_die.gpu import build_manifests
        print(json.dumps(build_manifests(D.EXP), indent=1))
    else:
        {"freeze": freeze, "validate": validate}[ph]()

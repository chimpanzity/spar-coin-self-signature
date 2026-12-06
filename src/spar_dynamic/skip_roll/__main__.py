"""Experiment 53: python -m spar_dynamic.skip_roll {freeze,validate,analyse}."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.skip_roll import design as D

SRC = Path(__file__).resolve().parents[1]


def built():
    return {"manifest.json": D.manifest()}


def code():
    return {f"{d}/{p.name}": canonical_sha(p) for d in ("gap_probe", "gap_probe_frontier", "gap_probe_prefix", "next_roll", "skip_roll") for p in sorted((SRC / d).glob("*.py"))
            if not (d == "skip_roll" and p.name == "analysis.py")}


def freeze():
    assert len(D.items()) == 64
    for n, t in built().items():
        (D.EXP / n).write_text(t, encoding="utf-8", newline="\n")
    rec = dict(frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *built())}, code=code(),
               archived_inputs={f"49/raw/{m}/eligibility.json": canonical_sha(D.D52.D49.EXP / "raw" / m / "eligibility.json") for m in D.MODELS} |
                               {"48/raw/routes.json": canonical_sha(D.D52.D49.EXP48 / "raw" / "routes.json"),
                                "52/raw/calls.jsonl": canonical_sha(D.EXP52 / "raw" / "calls.jsonl")})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("frozen")


def validate():
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["frozen"] == {n: canonical_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["code"] == code(), "code changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.skip_roll.analysis import main
        main()
    else:
        {"freeze": freeze, "validate": validate}[ph]()

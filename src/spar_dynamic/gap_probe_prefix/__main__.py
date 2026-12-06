"""Experiment 49: python -m spar_dynamic.gap_probe_prefix {freeze,freeze_eligibility,validate,analyse}."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.gap_probe_prefix import design as D

SRC = Path(__file__).resolve().parents[1]


def built():
    return {"manifest.json": D.manifest()}


def code():
    return {f"{d}/{p.name}": canonical_sha(p) for d in ("gap_probe", "gap_probe_frontier", "gap_probe_prefix") for p in sorted((SRC / d).glob("*.py"))
            if not (d == "gap_probe_prefix" and p.name == "analysis.py")}


def preconditions():
    assert not D.fixture_findings(), D.fixture_findings()
    assert len(D.routes()) == 10


def freeze():
    preconditions()
    for n, t in built().items():
        (D.EXP / n).write_text(t, encoding="utf-8", newline="\n")
    rec = dict(frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *built())}, code=code(),
               archived_inputs={"48/raw/routes.json": canonical_sha(D.EXP48 / "raw" / "routes.json")})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["frozen"] == {n: canonical_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["code"] == code(), "code changed"
    assert rec["archived_inputs"]["48/raw/routes.json"] == canonical_sha(D.EXP48 / "raw" / "routes.json")
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")


def freeze_eligibility():
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    rec["eligibility"] = {k: canonical_sha(D.EXP / "raw" / k / "eligibility.json") for k in D.ROUTES_KEYS}
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec["eligibility"], indent=1))


def check_eligibility_frozen(root):
    rec = json.loads((Path(root) / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert "eligibility" in rec, "eligibility not frozen"
    for k, h in rec["eligibility"].items():
        assert canonical_sha(Path(root) / "raw" / k / "eligibility.json") == h, f"{k} eligibility changed"


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.gap_probe_prefix.analysis import main
        main()
    else:
        {"freeze": freeze, "freeze_eligibility": freeze_eligibility, "validate": validate}[ph]()

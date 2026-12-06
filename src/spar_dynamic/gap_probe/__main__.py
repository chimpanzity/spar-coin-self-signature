"""Experiment 47: python -m spar_dynamic.gap_probe {freeze,validate,analyse} (repo root, PYTHONPATH=src)."""

from __future__ import annotations

import json
import sys

from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.gap_probe import design as D


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest()}


def inputs():
    fs = sorted(p for m in D.MODELS for p in (D.EXP44 / "raw" / m).glob("*.jsonl")) + [D.EXP44 / "prompts_frozen.md"]
    return {p.relative_to(D.EXP.parent).as_posix(): canonical_sha(p) for p in fs}


def preconditions():
    assert not D.fixture_findings(), D.fixture_findings()
    for m in D.MODELS:
        g = [json.loads(x) for x in (D.EXP44 / "raw" / m / "g0.jsonl").read_text(encoding="utf-8").splitlines() if x]
        assert next(r for r in g if r["condition"] == "G")["content"] == D.seq(D.ARCHIVED_G0[m])
        its = D.items(D.ARCHIVED_G0[m], m, "vast")
        assert len(its) == 32 and len({i["prompt"] for i in its}) == 32


def freeze():
    preconditions()
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_text(encoding="utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(archived_inputs=inputs(), frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *built())})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["archived_inputs"] == inputs(), "archived inputs changed"
    assert rec["frozen"] == {n: canonical_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.gap_probe.analysis import main
        main()
    else:
        {"freeze": freeze, "validate": validate}[ph]()

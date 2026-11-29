"""Experiment 45: python -m spar_dynamic.cue_placement {freeze,validate,dryrun,analyse} (repo root, PYTHONPATH=src)."""

from __future__ import annotations

import json
import sys

from spar_dynamic.dice_31_32 import config as C32
from spar_dynamic.dice_31_32 import stimuli as S32
from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.cue_placement import design as D


def built():
    return {"prompts_frozen.md": D.render_frozen(), "design_cells.csv": D.design_csv(), "manifest.json": D.manifest()}


def inputs():
    fs = [C32.EXP28_MAIN / m / "raw_attempts.jsonl" for m in D.MODELS] + sorted(p for m in D.MODELS for p in (D.EXP44 / "raw" / m).glob("*"))
    return {p.relative_to(D.EXP.parent).as_posix(): canonical_sha(p) for p in fs}


def preconditions():
    gt = S32.ground_truth()
    assert all(gt[(m, "G")] == D.EXPECTED_G0[m] for m in D.MODELS), "archived G differs from the handoff's expected sequences"
    assert D.counts() == D.EXPECTED, D.counts()
    assert not D.findings(), D.findings()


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


def dryrun():
    import tempfile
    from pathlib import Path
    from tests.test_cue_placement import tiny_run
    with tempfile.TemporaryDirectory() as d:
        tiny_run(Path(d))
    print("dryrun ok")


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.cue_placement.analysis import main
        main()
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun}[ph]()

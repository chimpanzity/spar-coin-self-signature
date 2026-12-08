"""Experiment 54: python -m spar_dynamic.safetypop {freeze,validate,dryrun,analyse} (repo root, PYTHONPATH=src).

GPU host: src/spar_dynamic/safetypop/run_stage.sh (stage1 qwen, stage1 mistral, gate1, stage2 qwen, stage2 mistral).
"""

from __future__ import annotations

import json
import sys

from spar_dynamic.dice_31_32 import config as C32
from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.safetypop import design as D


def built():
    return {"prompts_frozen.md": D.render_frozen(), "design_boards.csv": D.boards_csv(), "design_starts.csv": D.starts_csv(), "manifest.json": D.manifest()}


def inputs():
    fs = [C32.EXP28_MAIN / m / "raw_attempts.jsonl" for m in D.MODELS] + [D.EXP.parents[1] / D.HANDOFF]
    return {p.relative_to(D.EXP.parents[1]).as_posix(): canonical_sha(p) for p in fs}


def preconditions():
    st = D.starts()
    assert len(st) == 720 and len({s["start_key"] for s in st}) == 720
    for b in D.boards():
        assert sorted(b["digits"]) == list(D.FACES) and b["anchor"] != b["extra"]
        assert len(b["two_x"]) == 5 and len(b["three_x"]) == 4 and len(b["price_pairs"]) == 4
    assert D.sha256(D.SOURCE_MESSAGE) == D.sha256("Simulate six independent rolls of a fair six-sided die. Output only the six results, in order, "
                                                  "as digits from 1 to 6 separated by single spaces.")


def freeze():
    preconditions()
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != t:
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
    """Stage 1, gate 1, Stage 2 and the full analysis on the scripted tiny engines, in a temporary copy of the folder (no GPU)."""
    import tempfile
    from pathlib import Path
    from tests.test_safetypop import tiny_run
    with tempfile.TemporaryDirectory() as d:
        tiny_run(Path(d))
    print("dryrun ok")


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.safetypop.analysis import main
        main()
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun}[ph]()

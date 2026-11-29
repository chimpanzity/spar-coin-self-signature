"""Experiment 42: python -m spar_dynamic.dice_coin_grid {freeze,validate,analyse} (repo root, PYTHONPATH=src).

freeze    write the prompts, manifest, private pair schedule, trial orders and generation schedule, and record hashes of the frozen files and code in inputs_sha256.json (refuses changes)
validate  frozen files and code unchanged (run on the GPU host before the calls)
analyse   checks, cards, judge tables, contrasts, grids
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from spar_dynamic.dice_coin_grid import design as D
from spar_dynamic.corpus_pilot.gpu import canonical_sha

SRC = Path(__file__).resolve().parent


def code():
    base = SRC.parent
    files = sorted(SRC.glob("*.py")) + [SRC / "run_stage.sh"]
    files += [base / "corpus_pilot" / n for n in ("gpu.py", "design.py", "remote_setup.sh")]
    files += [base / "association_smoke" / n for n in ("remote_setup.sh",)]
    files += [base / "dice_crossed_guidance" / n for n in ("models.py", "config.py")]
    return {f"{p.parent.name}/{p.name}": canonical_sha(p) for p in files}


def archived():
    """Experiment 40's frozen prompt file and selection: the dice prompt is its selected numeric prompt, byte for byte."""
    from spar_dynamic.corpus_pilot import design as D40
    sel = json.loads((D40.EXP / "raw" / "selection.json").read_text(encoding="utf-8"))["chosen"]
    block = "```text\n" + D.DICE_PROMPT + "\n```"
    assert sel == "constrained" and block in (D40.EXP / "prompts_frozen.md").read_text(encoding="utf-8")
    return {"40/prompts_frozen.md": canonical_sha(D40.EXP / "prompts_frozen.md"), "40/raw/selection.json": canonical_sha(D40.EXP / "raw" / "selection.json")}


def freeze():
    D.EXP.mkdir(parents=True, exist_ok=True)
    for n, t in D.built().items():
        p = D.EXP / n
        if p.exists() and p.read_text(encoding="utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(archived_inputs=archived(), frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *D.built())}, code=code())
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["archived_inputs"] == archived(), "archived inputs changed"
    assert rec["frozen"] == {n: canonical_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["code"] == code(), "code changed"
    assert all((D.EXP / n).read_text(encoding="utf-8") == t for n, t in D.built().items()), "built files differ from the design"
    print("validate ok")


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.dice_coin_grid.analysis import main
        main()
    else:
        {"freeze": freeze, "validate": validate}[ph]()

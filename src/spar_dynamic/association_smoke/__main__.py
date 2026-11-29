"""Experiment 41: python -m spar_dynamic.association_smoke {freeze,validate,analyse} (repo root, PYTHONPATH=src).

freeze    write prompts_frozen.md and manifest.json and record hashes of the frozen files and code in inputs_sha256.json (refuses changes)
validate  frozen files and code unchanged (run on the GPU host before the calls)
analyse   checks, the cue-by-output table and the constraint-mass summary
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from spar_dynamic.association_smoke import design as D
from spar_dynamic.corpus_pilot.gpu import canonical_sha

SRC = Path(__file__).resolve().parent


def code():
    base = SRC.parent
    files = sorted(SRC.glob("*.py")) + [SRC / "run_stage.sh", SRC / "remote_setup.sh"]
    files += [base / "corpus_pilot" / n for n in ("gpu.py", "design.py", "remote_setup.sh")]
    files += [base / "dice_crossed_guidance" / n for n in ("models.py", "config.py")]
    return {f"{p.parent.name}/{p.name}": canonical_sha(p) for p in files}


def freeze():
    D.EXP.mkdir(parents=True, exist_ok=True)
    for n, t in D.built().items():
        p = D.EXP / n
        if p.exists() and p.read_text(encoding="utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *D.built())}, code=code())
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["frozen"] == {n: canonical_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["code"] == code(), "code changed"
    assert all((D.EXP / n).read_text(encoding="utf-8") == t for n, t in D.built().items()), "built files differ from the design"
    print("validate ok")


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.association_smoke.analysis import main
        main()
    else:
        {"freeze": freeze, "validate": validate}[ph]()

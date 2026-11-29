"""Experiment 40: python -m spar_dynamic.corpus_pilot {freeze,validate,analyse} (repo root, PYTHONPATH=src).

freeze    write prompts_frozen.md, prompt_diffs.md, manifest.json, the smoke and main schedules and inputs_sha256.json (refuses changes)
validate  frozen files, code and archived inputs unchanged (run on the GPU host before every phase)
analyse   checks, manipulation tables, matching, figure
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from spar_dynamic.corpus_pilot import design as D
from spar_dynamic.corpus_pilot.gpu import canonical_sha

SRC = Path(__file__).resolve().parent


def archived():
    from spar_dynamic.lettered_die import design as D39
    return {f"39/raw/{m}/phaseA.jsonl": canonical_sha(D39.EXP / "raw" / m / "phaseA.jsonl") for m in ("qwen", "mistral")}


def code():
    base = SRC.parent / "dice_crossed_guidance"
    return {p.name: canonical_sha(p) for p in sorted(SRC.glob("*.py")) + [SRC / "run_stage.sh", SRC / "remote_setup.sh",
                                                                          base / "models.py", base / "config.py"]}


def freeze():
    D.EXP.mkdir(parents=True, exist_ok=True)
    for n, t in D.built().items():
        p = D.EXP / n
        if p.exists() and p.read_text(encoding="utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(archived_inputs=archived(), frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *D.built())}, code=code())
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec["frozen"], indent=1))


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
        from spar_dynamic.corpus_pilot.analysis import main
        main()
    else:
        {"freeze": freeze, "validate": validate}[ph]()

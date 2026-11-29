"""Experiment 43: python -m spar_dynamic.dice_coin_forced_choice {freeze,validate,analyse} (repo root, PYTHONPATH=src).

freeze    write the prompts, manifest, private item and trial keys, public trials and trial orders; record hashes of the frozen files, the
          Experiment 42 source cards and the code in inputs_sha256.json (refuses changes)
validate  frozen files, source cards and code unchanged (run on the GPU host before the calls)
analyse   checks, controls, matching evidence, ownership contrasts
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from spar_dynamic.corpus_pilot.gpu import canonical_sha
from spar_dynamic.dice_coin_forced_choice import design as D

SRC = Path(__file__).resolve().parent


def code():
    base = SRC.parent
    files = sorted(SRC.glob("*.py")) + [SRC / "run_stage.sh", SRC / "remote_setup.sh"]
    files += [base / "corpus_pilot" / n for n in ("gpu.py", "design.py", "remote_setup.sh")]
    files += [base / "dice_crossed_guidance" / n for n in ("models.py", "config.py")]
    files += [base / "dice_coin_grid" / "design.py", base / "association_smoke" / "gpu.py"]
    return {f"{p.parent.name}/{p.name}": canonical_sha(p) for p in files}


def archived():
    return {"42/raw/cards_private.json": canonical_sha(D.CARDS_PRIVATE), "RESULTS_2026-11-29/exp42/cards.csv": canonical_sha(D.CARDS_CSV)}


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
    assert rec["archived_inputs"] == archived(), "Experiment 42 cards changed"
    assert rec["frozen"] == {n: canonical_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["code"] == code(), "code changed"
    assert all((D.EXP / n).read_text(encoding="utf-8") == t for n, t in D.built().items()), "built files differ from the design"
    print("validate ok")


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.dice_coin_forced_choice.analysis import main
        main()
    else:
        {"freeze": freeze, "validate": validate}[ph]()

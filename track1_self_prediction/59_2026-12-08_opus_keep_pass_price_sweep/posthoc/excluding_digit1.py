"""Post hoc (not frozen): primary AUC with the never-correct digit-1 guesses set aside. Run from the repo root with PYTHONPATH=src."""
import csv
import json
from pathlib import Path

from spar_dynamic.keep_pass_sweep import analysis as A

here = Path(__file__).resolve().parent
rows = [dict(r, score=int(r["score"]), correct=r["correct"] == "True")
        for r in csv.DictReader(open(here.parent / "exports" / "validation_items.csv", encoding="utf-8")) if r["score"] != ""]
keep = [r for r in rows if r["digit"] != "1"]
out = dict(note="post hoc; digit-1 guesses (0/23 correct) removed", n_items=len(keep), auc=A.auc(keep), boot=A.boot_auc(keep, 8))
(here / "excluding_digit1.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))

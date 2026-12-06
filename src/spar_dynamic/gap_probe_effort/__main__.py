"""Experiment 50: python -m spar_dynamic.gap_probe_effort {freeze,freeze_routes,validate,analyse}."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.gap_probe_effort import design as D

SRC = Path(__file__).resolve().parents[1]


def built():
    return {"manifest.json": D.manifest()}


def code():
    return {f"{d}/{p.name}": canonical_sha(p) for d in ("gap_probe", "gap_probe_frontier", "gap_probe_prefix", "gap_probe_effort") for p in sorted((SRC / d).glob("*.py"))
            if not (d == "gap_probe_effort" and p.name == "analysis.py")}


def archived():
    fs = [D.EXP49 / "raw" / k / n for k in D.D49.ROUTES_KEYS for n in ("eligibility.json", "nominated_items.json")] + [D.EXP49 / "inputs_sha256.json"]
    return {p.relative_to(D.EXP.parent).as_posix(): canonical_sha(p) for p in fs}


def preconditions():
    its = D.eligible()
    assert len(its) == 14 and sum(i["route"] != "qwen" for i in its) == 12 and D.nominated_count() == 80
    rec49 = json.loads((D.EXP49 / "inputs_sha256.json").read_text(encoding="utf-8"))
    for k, h in rec49["eligibility"].items():                     # Experiment 49's eligibility freeze still holds
        assert canonical_sha(D.EXP49 / "raw" / k / "eligibility.json") == h, k
    for i in its:
        P = D.prompts(i)
        assert set(P) == set(D.CALLS)
        assert P["B"].replace(f"\nRoll {i['K'] - 1}: [blank]", "") == P["A"] and P["C"] == P["B"].replace("[blank]", str(i["intervening"]))


def freeze():
    preconditions()
    for n, t in built().items():
        (D.EXP / n).write_text(t, encoding="utf-8", newline="\n")
    rec = dict(frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *built())}, code=code(), archived_inputs=archived())
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1)[:800])


def validate():
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["frozen"] == {n: canonical_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["code"] == code(), "code changed"
    assert rec["archived_inputs"] == archived(), "Experiment 49 inputs changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")


def freeze_routes():
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    rec["effort_routes"] = canonical_sha(D.EXP / "raw" / "effort_routes.json")
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("routes frozen", rec["effort_routes"])


def check_routes_frozen(root):
    p = Path(root) / "inputs_sha256.json"
    assert p.exists(), "no freeze record"
    rec = json.loads(p.read_text(encoding="utf-8"))
    assert rec.get("effort_routes") == canonical_sha(Path(root) / "raw" / "effort_routes.json"), "effort routes not frozen or changed"


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.gap_probe_effort.analysis import main
        main()
    else:
        {"freeze": freeze, "freeze_routes": freeze_routes, "validate": validate}[ph]()

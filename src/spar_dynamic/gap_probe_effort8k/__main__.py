"""Experiment 51: python -m spar_dynamic.gap_probe_effort8k {freeze,freeze_preflight,validate,analyse}."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.gap_probe_effort8k import design as D

SRC = Path(__file__).resolve().parents[1]


def built():
    return {"manifest.json": D.manifest()}


def code():
    return {f"{d}/{p.name}": canonical_sha(p) for d in ("gap_probe", "gap_probe_frontier", "gap_probe_prefix", "gap_probe_effort", "gap_probe_effort8k")
            for p in sorted((SRC / d).glob("*.py")) if not (d == "gap_probe_effort8k" and p.name == "analysis.py")}


def archived():
    fs = [D.EXP50 / "raw" / "effort_routes.json", D.EXP50 / "raw" / "probe.jsonl", D.EXP50 / "inputs_sha256.json"]
    return {p.relative_to(D.EXP.parent).as_posix(): canonical_sha(p) for p in fs}


def preconditions():
    from spar_dynamic.gap_probe_effort.__main__ import preconditions as p50
    p50()                                                       # Experiment 50's checks: 14 items, Exp 49 eligibility freeze intact, prompt relations
    s = D.schedule()
    assert len(s) == 140 and {c["route"] for c in s} == set(D.ROUTES)
    arch = [json.loads(x) for x in (D.EXP50 / "raw" / "probe.jsonl").read_text(encoding="utf-8").splitlines() if x]
    assert [c["call_id"] for c in sorted(arch, key=lambda c: c["order"])] == [c["call_id"] for c in s], "schedule differs from Experiment 50"
    A = {c["call_id"]: c for c in arch}
    assert all(A[c["call_id"]]["prompt_sha256"] == c["prompt_sha256"] for c in s), "prompt bytes differ from Experiment 50"
    for k, pr in D.pairs().items():
        for e in ("LOW", "MAX"):
            a = next(c for c in arch if c["model"] == k and c["effort"] == e)
            assert (a["requested_model"], a["requested_endpoint"], a["requested_reasoning"], a["requested_temperature"]) == \
                (pr[e]["model"], pr[e]["endpoint"], pr[e]["reasoning"], pr[e]["temperature"]) and a["max_tokens"] == 2048 and pr[e]["cap"] == D.CAP


def freeze():
    preconditions()
    for n, t in built().items():
        (D.EXP / n).write_text(t, encoding="utf-8", newline="\n")
    rec = dict(frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *built())}, code=code(), archived_inputs=archived())
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("frozen")


def validate():
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["frozen"] == {n: canonical_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["code"] == code(), "code changed"
    assert rec["archived_inputs"] == archived(), "Experiment 50 inputs changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")


def freeze_preflight():
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    rec["preflight"] = canonical_sha(D.EXP / "raw" / "preflight.json")
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("preflight frozen")


def check_preflight_frozen(root):
    p = Path(root) / "inputs_sha256.json"
    assert p.exists(), "no freeze record"
    assert json.loads(p.read_text(encoding="utf-8")).get("preflight") == canonical_sha(Path(root) / "raw" / "preflight.json"), "preflight not frozen or changed"


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.gap_probe_effort8k.analysis import main
        main()
    else:
        {"freeze": freeze, "freeze_preflight": freeze_preflight, "validate": validate}[ph]()

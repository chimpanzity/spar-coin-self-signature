"""Experiment 48: python -m spar_dynamic.gap_probe_frontier {freeze,freeze_routes,validate,analyse}.

freeze         code, protocol, manifest (before any smoke call)
freeze_routes  records the hash of raw/routes.json written by technical setup (committed before any G0 call)
"""

from __future__ import annotations

import json
import sys

from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe_frontier import design as D


def built():
    return {"manifest.json": D.manifest()}


def preconditions():
    assert not D47.fixture_findings(), D47.fixture_findings()
    assert D47.G0 == D.G0 and len(D.MODELS) == 8


def freeze():
    preconditions()
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_text(encoding="utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *built())},
               code={p.name: canonical_sha(p) for p in sorted((D47.EXP.parents[1] / "src" / "spar_dynamic" / "gap_probe_frontier").glob("*.py"))} |
                    {"gap_probe/" + p.name: canonical_sha(p) for p in sorted((D47.EXP.parents[1] / "src" / "spar_dynamic" / "gap_probe").glob("*.py"))})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def freeze_routes():
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    rec["routes"] = canonical_sha(D.EXP / "raw" / "routes.json")
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(json.loads((D.EXP / "raw" / "routes.json").read_text(encoding="utf-8")), indent=1)[:3000])


def validate(phase="setup"):
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["frozen"] == {n: canonical_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    root = D47.EXP.parents[1] / "src" / "spar_dynamic"
    code = {p.name: canonical_sha(p) for p in sorted((root / "gap_probe_frontier").glob("*.py"))} | \
        {"gap_probe/" + p.name: canonical_sha(p) for p in sorted((root / "gap_probe").glob("*.py"))}
    assert {k: v for k, v in code.items() if k != "analysis.py"} == {k: v for k, v in rec["code"].items() if k != "analysis.py"}, "code changed"
    if phase == "probe":
        assert rec.get("routes") == canonical_sha(D.EXP / "raw" / "routes.json"), "routes not frozen or changed"
    print("validate ok", phase)


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.gap_probe_frontier.analysis import main
        main()
    else:
        {"freeze": freeze, "freeze_routes": freeze_routes, "validate": validate}[ph]()

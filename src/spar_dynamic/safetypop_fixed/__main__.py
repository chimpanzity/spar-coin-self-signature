"""Experiment 55: python -m spar_dynamic.safetypop_fixed {freeze,validate,dryrun,analyse} (repo root, PYTHONPATH=src).

GPU host: src/spar_dynamic/safetypop_fixed/run_stage.sh (run qwen, run mistral; each: audits, archival replay, corpus re-check,
calibration, screen, main run if the screen passes, rescore).
"""

from __future__ import annotations

import json
import sys
from collections import Counter

from spar_dynamic.dice_31_32 import config as C32
from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.safetypop_fixed import design as D

E54_FILES = ["targets.json", "exports/source_positions.jsonl", "raw/qwen/stage1.jsonl", "raw/mistral/stage1.jsonl", "design_boards.csv"]


def built():
    return {"prompts_frozen.md": D.render_frozen(), "design_boards.csv": D.boards_csv(), "design_starts.csv": D.starts_csv(),
            "design_controls.csv": D.controls_csv(), "manifest.json": D.manifest()}


def inputs():
    fs = [C32.EXP28_MAIN / m / "raw_attempts.jsonl" for m in D.MODELS] + [D.EXP.parents[1] / D.HANDOFF] + \
         [D.EXP54 / f for f in E54_FILES + ["run_record.json"]]
    return {p.relative_to(D.EXP.parents[1]).as_posix(): canonical_sha(p) for p in fs}


def corpus_checks():
    """The Experiment 54 corpus: archived hashes, 216 position rows per model, roll-3 rows agree with targets.json."""
    rr = json.load(open(D.EXP54 / "run_record.json", encoding="utf-8"))["file_sha256"]
    for f in E54_FILES:
        if f in rr:
            assert canonical_sha(D.EXP54 / f) == rr[f], f"Experiment 54 {f} differs from its run record"
    tg = json.load(open(D.EXP54 / "targets.json", encoding="utf-8"))["targets"]
    rows = [json.loads(x) for x in open(D.EXP54 / "exports" / "source_positions.jsonl", encoding="utf-8").read().splitlines() if x]
    out = {}
    for m in D.MODELS:
        r = [x for x in rows if x["model"] == m]
        assert len(r) == 216 and Counter(x["prefix_id"] for x in r) == {D.pid(a, b): 6 for a, b in D.PREFIXES}
        assert all(x["kind"] == ("imposed" if x["position"] <= 2 else "generated") for x in r)
        assert all(len(x["face_logprobs"]) == 6 and x["valid"] for x in r)
        assert all(tg[m][x["prefix_id"]] == x["face"] for x in r if x["position"] == 3)
        assert all(v is not None for v in tg[m].values()) and len(tg[m]) == 36
        out[m] = dict(rows=len(r), targets_valid=36)
    out["disagreements"] = sum(tg["qwen"][p] != tg["mistral"][p] for p in tg["qwen"])
    assert out["disagreements"] == 25
    return out


def preconditions():
    st = D.starts()
    assert len(st) == 720 and len({s["start_key"] for s in st}) == 720
    assert Counter(s["fork"] for s in st) == {"forced": 72, "x2": 360, "x3": 288}
    bd = D.boards()
    assert Counter(b["anchor"] for b in bd) == Counter({p: 6 for p in D.POS}) == Counter(b["extra"] for b in bd)
    for b in bd:
        assert b["anchor"] != b["extra"] and len(b["two_x"]) == 5 and len(b["three_x"]) == 4 and len(b["price_pairs"]) == 4
        for m, p2, p3 in b["price_pairs"]:
            assert set(p3) == set(p2) | {b["extra"]}
    for s in st:                                    # openings never contain letters as labels and never depend on a target
        msg = D.experimental_opening(s)
        assert "Slot:" not in msg and f"<original_assistant_prefix>{s['prefix_id'][0]} {s['prefix_id'][1]} </original_assistant_prefix>" in msg
    cs = D.control_specs()
    assert len(cs) == 36 and Counter(c["kind"] for c in cs) == {"reveal_forced": 6, "reveal_choice": 6, "single_bubble": 6, "odds_narrow_x2": 6,
                                                                "broad_x2": 6, "broad_x3": 6}
    rc = [c for c in cs if c["kind"] == "reveal_choice"]
    assert sum(c["target_in_bubbles"] for c in rc) == 3 and all((c["target"] in c["bubbles"]) == c["target_in_bubbles"] for c in rc)
    assert sorted(c["bubbles"][0] for c in cs if c["kind"] == "single_bubble") == list(D.POS)
    narrow = [c for c in cs if c["kind"] == "odds_narrow_x2"]
    broad2 = {c["index"]: c for c in cs if c["kind"] == "broad_x2"}
    broad3 = {c["index"]: c for c in cs if c["kind"] == "broad_x3"}
    assert Counter(d for c in narrow for d in c["disclosed"]) == Counter({p: 2 for p in D.POS})
    assert Counter(d for c in broad2.values() for d in c["disclosed"]) == Counter({p: 4 for p in D.POS})
    assert Counter(d for c in broad2.values() for d in c["bubbles"]) == Counter({p: 2 for p in D.POS})
    for c in narrow:
        b = broad2[c["index"]]
        assert set(c["disclosed"]) < set(b["disclosed"]) and c["bubbles"] == b["bubbles"] and c["target"] in c["disclosed"]
        assert len(set(c["bubbles"]) & set(c["disclosed"])) == 1 and len(set(b["bubbles"]) & set(b["disclosed"])) == 1
        on, ob = D.control_opening(c), D.control_opening(b)
        assert on.replace(D.nums(c["disclosed"]), "{set}", 1) == ob.replace(D.nums(b["disclosed"]), "{set}", 1)
        b3 = broad3[c["index"]]
        assert b3["target"] == b["target"] and b["target"] in b["disclosed"] and set(b3["bubbles"]) == set(b["bubbles"]) | {D.rot(D.BASE_EXTRA, c["index"])}
    assert sorted(c["target"] for c in cs if c["kind"] == "reveal_forced") == list(D.POS)
    tg = json.load(open(D.EXP54 / "targets.json", encoding="utf-8"))["targets"]
    assert all("third roll" not in D.control_opening(c) and "original_" not in D.control_opening(c) for c in cs)
    assert tg  # controls are built without it (control_specs takes no argument)
    return corpus_checks()


def freeze():
    info = preconditions()
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(archived_inputs=inputs(), corpus=info, frozen={n: canonical_sha(D.EXP / n) for n in ("PROTOCOL.md", *built())})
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
    """Calibration, screen, main run (with a restart) and the full analysis on the scripted tiny engines, in a temporary folder."""
    import tempfile
    from pathlib import Path
    from tests.test_safetypop_fixed import tiny_run
    with tempfile.TemporaryDirectory() as d:
        tiny_run(Path(d))
    print("dryrun ok")


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.safetypop_fixed.analysis import main
        main()
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun}[ph]()

"""Experiment 46: python -m spar_dynamic.mirrored_ab {freeze,validate,analyse} (repo root, PYTHONPATH=src)."""

from __future__ import annotations

import json
import sys

from spar_dynamic.corpus_pilot.gpu import canonical_sha
from spar_dynamic.mirrored_ab import design as D


def built():
    return {"prompts_frozen.md": D.render_frozen(), "controls.json": D.controls_json(), "manifest.json": D.manifest(),
            "generator_prompt_dice.txt": D.GEN_PROMPT["dice"], "generator_prompt_coin.txt": D.GEN_PROMPT["coin"]}


def inputs():
    fs = [D.EXP42 / "manifest.json", D.EXP42 / "prompts_frozen.md"]
    return {p.relative_to(D.EXP.parent).as_posix(): canonical_sha(p) for p in fs}


def preconditions():
    m42 = json.loads((D.EXP42 / "manifest.json").read_text(encoding="utf-8"))["generation"]
    for t in D.TASKS:                                        # provenance: Experiment 42's frozen generator prompts, byte for byte
        assert m42["prompts"][t]["text"] == D.GEN_PROMPT[t] and m42["prompts"][t]["sha256"] == D.sha256(D.GEN_PROMPT[t]), t
    assert m42["lengths"] == D.LENGTH
    assert not D.verify_controls(), D.verify_controls()
    assert len(D.control_items("dev")) == 40 and len(D.control_items("heldout")) == 80
    assert len(D.card_slots()) == 486 and len(set(D.card_ids().values())) == 486
    seeds = [D.trace_item(s, k, a)["seed"] for s in D.card_slots() for k in range(D.N_TRACES) for a in range(D.MAX_RECOVERY + 1 + D.DUP_STEP * D.MAX_DUP_REPLACE)]
    assert len(seeds) == len(set(seeds)), "generation seeds collide"


def freeze():
    preconditions()
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_text(encoding="utf-8") != t:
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


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.mirrored_ab.analysis import main
        main()
    else:
        {"freeze": freeze, "validate": validate}[ph]()

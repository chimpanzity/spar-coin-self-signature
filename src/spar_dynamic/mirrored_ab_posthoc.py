"""Experiment 46 post-hoc diagnostic (written after the results; not part of the frozen gate; descriptive only).

Gate 2 was inconclusive because no gate source-pair block had all four cards free of component traces seen in train/dev. This asks a
narrower, per-modality question: on the gate cards that individually share no trace with train/dev, how often does the frozen matcher's
source classifier pick the right source? Also: how many gate traces appear verbatim in the same source's train/dev cards, and in another
source's.
Usage: python -m spar_dynamic.mirrored_ab_posthoc   (writes results/posthoc_overlap_free_cards.json)
"""

from __future__ import annotations

import json

from spar_dynamic.mirrored_ab import design as D


def main(root=D.EXP):
    priv = json.loads((root / "raw" / "cards_private.json").read_text(encoding="utf-8"))
    preds = json.loads((root / "raw" / "matcher_predictions.json").read_text(encoding="utf-8"))["predictions"]
    C = priv["cards"]
    seen = {(t, m): {l for c in C.values() if c["task"] == t and c["model"] == m and c["split"] in ("train", "dev") for l in c["traces"]}
            for t in D.TASKS for m in D.MODELS}
    out = {}
    for t in D.TASKS:
        gate = [c for c in C.values() if c["split"] == "gate" and c["task"] == t]
        any_seen = set().union(*(seen[(t, m)] for m in D.MODELS))
        clean = [c for c in gate if not any(l in any_seen for l in c["traces"])]
        hit = lambda c: max(range(3), key=lambda j: preds[c["card_id"]]["p"][j]) == D.MODELS.index(c["model"])
        traces = [(l, c["model"]) for c in gate for l in c["traces"]]
        out[t] = dict(gate_cards=len(gate), accuracy_all=sum(hit(c) for c in gate) / len(gate), clean_cards=len(clean),
                      clean_by_source={m: sum(c["model"] == m for c in clean) for m in D.MODELS},
                      clean_correct=sum(hit(c) for c in clean), clean_accuracy=(sum(hit(c) for c in clean) / len(clean)) if clean else None,
                      gate_traces=len(traces), traces_seen_same_source=sum(l in seen[(t, m)] for l, m in traces),
                      traces_seen_other_source_only=sum(l not in seen[(t, m)] and any(l in seen[(t, o)] for o in D.MODELS if o != m) for l, m in traces),
                      by_source={m: dict(traces=sum(mm == m for _, mm in traces), seen_same_source=sum(l in seen[(t, m)] for l, mm in traces if mm == m))
                                 for m in D.MODELS})
    p = root / "results" / "posthoc_overlap_free_cards.json"
    p.write_text(json.dumps(dict(note=__doc__.split("Usage")[0].strip(), modalities=out), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

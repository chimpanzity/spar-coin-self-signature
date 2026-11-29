"""Experiment 40 post-hoc analyses (added after the results; NOT part of the frozen plan). Uses the frozen analysis helpers unchanged.

1. Two-source breakdowns of the primary comparison (numeric <-> noncons, rank features) with card-bootstrap 95% intervals and
   label-permutation p values, for both matchers.
2. The primary comparison with nonconsecutive traces whose first six rolls copy the displayed list order removed (display-cue control),
   and with traces whose first six are the displayed order OR whose rolls 7-10 continue the displayed list cyclically removed.
3. Constraint mass: the unconstrained probability the model put on the tokens the constrained decoder allowed (first step, all steps).
Run from the repo root: PYTHONPATH=src python track1_self_prediction/40_2026-11-28_three_model_dice_corpus_pilot/posthoc.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from spar_dynamic.corpus_pilot import analysis as A
from spar_dynamic.corpus_pilot import design as D

HERE = Path(__file__).resolve().parent


def scores(tr, arm_b, mode):
    C = {(a, s): A.cards(A.bank(tr, a, s, "main")) for a in ("numeric", arm_b) for s in ("dev", "test")}
    for k, cs in C.items():
        for c in cs:
            for r in c["traces"]:
                r["card"] = f"{k[0]}|{k[1]}|{c['card_id']}"
    fa = A.fit_domain([r for c in C[("numeric", "dev")] for r in c["traces"]], "rank7_10")
    fb = fa if mode == "numeric_only" else A.fit_domain([r for c in C[(arm_b, "dev")] for r in c["traces"]], "rank7_10")
    full = lambda f: (lambda r: A._proba(f["clf"], A.FEATURES["rank7_10"](r)[None])[0])
    Pa, Pb = A.card_probs(C[("numeric", "test")], full(fa)), A.card_probs(C[(arm_b, "test")], full(fb))
    ya = np.array([c["y"] for c in C[("numeric", "test")]])
    yb = np.array([c["y"] for c in C[(arm_b, "test")]])
    return Pa @ Pb.T, ya, yb


def pair_stats(S, ya, yb, s, t):
    ma, mb = np.isin(ya, [s, t]), np.isin(yb, [s, t])
    S, ya, yb = S[np.ix_(ma, mb)], ya[ma], yb[mb]
    W, same = A.weights(ya, yb)
    auc = A.wauc(S, W, same)
    rng = np.random.default_rng(D.PERM_SEED)
    null = [A.wauc(S, *A.weights(rng.permutation(ya), rng.permutation(yb))) for _ in range(D.N_PERM)]
    rng = np.random.default_rng(D.BOOT_SEED)
    ia = {k: np.nonzero(ya == k)[0] for k in (s, t)}
    ib = {k: np.nonzero(yb == k)[0] for k in (s, t)}
    bs = []
    for _ in range(D.N_BOOT):
        a = np.concatenate([rng.choice(ia[k], len(ia[k])) for k in (s, t)])
        b = np.concatenate([rng.choice(ib[k], len(ib[k])) for k in (s, t)])
        bs.append(A.wauc(S[np.ix_(a, b)], *A.weights(ya[a], yb[b])))
    return dict(pair=f"{D.MODELS[s]}_vs_{D.MODELS[t]}", auroc=round(auc, 4), ci=[round(float(np.quantile(bs, q)), 4) for q in (0.025, 0.975)],
                perm_p=round(float((1 + np.sum(np.array(null) >= auc - 1e-12)) / (1 + len(null))), 4), n_cards_a=int(ma.sum()), n_cards_b=int(mb.sum()))


def copies_display(r, tail=False):
    if r["arm"] not in D.LISTED or not r["x"]:
        return False
    d = r["displayed"].split(" ")
    if tuple(r["x"][:6]) == tuple(d):
        return True
    return tail and all(d.index(r["x"][t + 1]) == (d.index(r["x"][t]) + 1) % 6 for t in range(5, 9))


def main():
    _, corpus, _, _ = A.load()
    out = dict(note="post-hoc; not in the frozen plan", breakdowns={}, display_control={})
    for mode in ("two_domain", "numeric_only"):
        S, ya, yb = scores(A.traces(corpus), "noncons", mode)
        out["breakdowns"][mode] = [pair_stats(S, ya, yb, s, t) for s, t in ((0, 1), (0, 2), (1, 2))]
    for label, tail in (("first6_is_displayed_removed", False), ("first6_displayed_or_tail_cycles_display_removed", True)):
        tr = A.traces(corpus)
        removed = {m: sum(copies_display(r, tail) for r in tr if r["model"] == m and r["arm"] == "noncons") for m in D.MODELS}
        tr = [r for r in tr if not copies_display(r, tail)]
        out["display_control"][label] = dict(removed_noncons_traces=removed, **{
            mode: {k: v for k, v in A.matching(tr, "noncons", "rank7_10", mode).items()
                   if k in ("evaluable", "auroc", "auroc_ci", "perm_p", "balanced_acc", "auroc_qwen_vs_mistral", "auroc_qwen_vs_llama",
                            "auroc_mistral_vs_llama") or k.startswith("n_cards_noncons_test")} for mode in ("two_domain", "numeric_only")})
    out["constraint_mass"] = {}
    for m in D.MODELS:
        for a in D.ARMS:
            R = [r for r in corpus if r["model"] == m and r["arm"] == a and r["phase"] in ("main", "extension")]
            first = [float(np.exp(r["steps"][0]["allowed_logmass"])) for r in R]
            allm = [float(np.exp(st["allowed_logmass"])) for r in R for st in r["steps"]]
            out["constraint_mass"][f"{m}|{a}"] = dict(first_step_median=round(float(np.median(first)), 4),
                                                      all_steps_mean=round(float(np.mean(allm)), 4), n=len(R))
    (HERE / "results" / "posthoc.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

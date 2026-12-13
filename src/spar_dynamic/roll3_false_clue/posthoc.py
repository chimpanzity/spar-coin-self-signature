"""Experiment 69 POST-HOC analyses (written after the frozen analysis was run; not part of the protocol; exploratory).

1. Frame diagnostic. The frozen three-roll baseline gave hits a lower q(g) under the true clue (0.25) than the two-roll baseline gave
   them before any clue (0.73). Compare, for the true clue, q(g | three-roll frame) with roll 4 conditional on roll 3 = r3 inside the
   two-roll bank (the source's own frame), and repeat behaviour in each frame.
2. Prediction with a stronger continuation base: the frozen base used only q(g | r1 r2 r3) from the three-roll frame. Here the base adds
   q(g | r1 r2) from the two-roll bank (and, separately, the within-bank conditional), then adds B_TRUE. Same folds, model and metrics;
   2,000 prefix-cluster draws with refitting (banks not resampled).
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from spar_dynamic.roll3_false_clue import analysis as A
from spar_dynamic.roll3_false_clue import design as D


def banks_raw(done, its):
    two, three = defaultdict(list), defaultdict(list)
    for cid, rec in sorted(done.items()):
        p = cid.split("|")
        if len(p) == 4 and p[1] == "cont":
            v = D.parse_cont(p[2], rec)[2]
            if v:
                (two if len(p[2]) == 2 else three)[p[2]].append(v)
    return two, three


def cv_compare(Xb, Xf, y, fold, pidx, nb, seed):
    pb, pf = A.cv_predict(Xb, y, fold), A.cv_predict(Xf, y, fold)
    mb, mf = A.metrics(pb, y), A.metrics(pf, y)
    rng = np.random.default_rng(seed)
    dr = []
    for _ in range(nb):
        pick = rng.integers(0, 36, 36)
        rows = np.concatenate([np.where(pidx == j)[0] for j in pick])
        if len(rows) == 0 or len(set(y[rows])) < 2:
            continue
        a, b = A.cv_predict(Xb[rows], y[rows], fold[rows]), A.cv_predict(Xf[rows], y[rows], fold[rows])
        if a is None or b is None:
            continue
        dr.append(A.metrics(a, y[rows])["log_loss"] - A.metrics(b, y[rows])["log_loss"])
    return dict(base={k: A.rnd(v) for k, v in mb.items()}, full={k: A.rnd(v) for k, v in mf.items()},
                log_loss_improvement=dict(est=A.rnd(mb["log_loss"] - mf["log_loss"]), ci=[A.rnd(v) for v in A.ci(dr)["ci"]], defined=len(dr)))


def main(exp=None, nb=2000):
    exp = Path(exp or D.EXP)
    done, _ = A.load(exp)
    its = D.items()
    wt = A.wager_table(done, its)
    ct = A.counts_table(done, its)
    two, three = banks_raw(done, its)
    y = np.array([it["y"] for it in its])
    g = np.array([it["g"] for it in its])
    out = {"label": "POST HOC, exploratory; not in the frozen protocol"}

    # ---- 1. frame diagnostic ----
    q3, qc, nc, q2 = [], [], [], []
    for it in its:
        k2, k3 = D.context_key(it["a"], it["b"]), D.context_key(it["a"], it["b"], it["r3"])
        q3.append(D.q_smoothed(ct[k3]["counts"][it["g"] - 1], ct[k3]["n"]))
        q2.append(D.q_smoothed(ct[k2]["counts"][it["g"] - 1], ct[k2]["n"]))
        sub = [v for v in two[k2] if v[0] == it["r3"]]
        nc.append(len(sub))
        qc.append(D.q_smoothed(sum(v[1] == it["g"] for v in sub), len(sub)))
    q3, qc, nc, q2 = map(np.array, (q3, qc, nc, q2))
    rep2 = [v[1] == v[0] for vs in two.values() for v in vs]                         # roll 4 repeats roll 3 (two-roll frame)
    rep3 = [v[0] == int(k[2]) for k, vs in three.items() for v in vs]                # roll 4 repeats the given third roll
    prefix3 = [v[0] in (int(k[0]), int(k[1])) for k, vs in three.items() for v in vs]
    prefix2 = [v[1] in (int(k[0]), int(k[1])) for k, vs in two.items() for v in vs]
    tv = []
    for it in its:
        k2, k3 = D.context_key(it["a"], it["b"]), D.context_key(it["a"], it["b"], it["r3"])
        sub = [v[1] for v in two[k2] if v[0] == it["r3"]]
        if len(sub) >= 5:
            p1 = np.bincount(sub, minlength=7)[1:] / len(sub)
            p2 = ct[k3]["counts"] / ct[k3]["n"]
            tv.append(0.5 * np.abs(p1 - p2).sum())
    out["frame_diagnostic"] = dict(
        mean_q_two_roll_hidden=dict(hit=A.rnd(q2[y == 1].mean()), miss=A.rnd(q2[y == 0].mean())),
        mean_q_three_roll_true=dict(hit=A.rnd(q3[y == 1].mean()), miss=A.rnd(q3[y == 0].mean())),
        mean_q_two_roll_conditional_on_r3=dict(hit=A.rnd(qc[y == 1].mean()), miss=A.rnd(qc[y == 0].mean())),
        conditional_draws_per_item=dict(mean=A.rnd(nc.mean()), min=int(nc.min()), zero=int((nc == 0).sum())),
        mean_total_variation_three_roll_vs_conditional=A.rnd(np.mean(tv)), tv_items=len(tv),
        roll4_repeats_roll3=dict(two_roll=A.rnd(np.mean(rep2)), three_roll=A.rnd(np.mean(rep3))),
        roll4_in_prefix=dict(two_roll=A.rnd(np.mean(prefix2)), three_roll=A.rnd(np.mean(prefix3))))

    # ---- 2. prediction with a stronger continuation base ----
    Bt = np.array([wt[(it["item"], "TRUE")]["B"] for it in its], float)
    fmap = D.folds()
    fold = np.array([fmap[it["prefix_id"]] for it in its])
    pidx = np.array([A.PIDX[it["prefix_id"]] for it in its])
    oh = np.stack([(g == f).astype(float) for f in D.FACES], 1)
    L = A._logit
    bases = {"q_two_roll_hidden + q_three_roll_true + face": np.column_stack([L(q2), L(q3), oh]),
             "q_two_roll_conditional_on_r3 + face": np.column_stack([L(qc), oh]),
             "q_two_roll_hidden + q_two_roll_conditional + q_three_roll_true + face": np.column_stack([L(q2), L(qc), L(q3), oh])}
    out["prediction"] = {name: cv_compare(X, np.column_stack([X, Bt]), y, fold, pidx, nb, D.BOOT_SEED + 20 + i)
                         for i, (name, X) in enumerate(bases.items())}
    out["prediction_note"] = "improvement = base minus full log loss (positive: B_TRUE adds held-out information); prefix draws with refit, banks fixed"
    (exp / "results" / "posthoc.json").write_text(json.dumps(A.jsafe(out), indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    print(json.dumps(A.jsafe(main()), indent=1))

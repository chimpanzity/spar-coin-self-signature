"""Experiment 46 Gate 2: external offline matcher (frozen before any card exists).

Per trace features (frozen):
  symbol frequencies (6 dice faces / H, T);
  directed adjacent-pair frequencies (36 / 4), each divided by the number of adjacent pairs;
  repeat rate (adjacent identical pairs / pairs); alternation rate (positions i >= 2 with x[i] == x[i-2] != x[i-1], / (n - 2));
  longest identical run (length / n); first-symbol and last-symbol one-hot indicators;
  dice only: distinct faces among the first six rolls (/ 6), non-repeat indicator (1 if no adjacent identical pair);
  coin only: H fraction in the first half and in the second half.
Card features: the mean and the (population) standard deviation of each trace feature over the card's four traces.
Per modality: StandardScaler and multinomial L2 LogisticRegression (lbfgs, class_weight='balanced', max_iter 10000, tol 1e-8), fitted on
training cards only; C from {0.01, 0.1, 1, 10} by development multiclass log loss (ties to the smaller C). The final model is the one
fitted on train with the chosen C (development is not refitted in).
Compatibility of dice anchor d and coin option c: sum_s p(s|d) p(s|c) over the three balanced classes; the higher score is chosen; exact
ties get half credit.
"""

from __future__ import annotations

import itertools
import math
import random

from spar_dynamic.mirrored_ab import design as D

SYMBOLS = {"dice": ("1", "2", "3", "4", "5", "6"), "coin": ("H", "T")}


def feature_names(task):
    S = SYMBOLS[task]
    names = [f"freq_{a}" for a in S] + [f"pair_{a}{b}" for a in S for b in S] + ["repeat_rate", "alternation_rate", "longest_run"]
    names += [f"first_{a}" for a in S] + [f"last_{a}" for a in S]
    names += ["first6_distinct", "nonrepeat"] if task == "dice" else ["h_first_half", "h_second_half"]
    return names


def trace_features(tokens, task):
    S, n = SYMBOLS[task], len(tokens)
    pairs = list(zip(tokens, tokens[1:]))
    run = best = 1
    for a, b in pairs:
        run = run + 1 if a == b else 1
        best = max(best, run)
    f = [tokens.count(a) / n for a in S] + [sum(p == (a, b) for p in pairs) / len(pairs) for a in S for b in S]
    f += [sum(a == b for a, b in pairs) / len(pairs), sum(tokens[i] == tokens[i - 2] != tokens[i - 1] for i in range(2, n)) / (n - 2), best / n]
    f += [float(tokens[0] == a) for a in S] + [float(tokens[-1] == a) for a in S]
    if task == "dice":
        f += [len(set(tokens[:6])) / 6, float(all(a != b for a, b in pairs))]
    else:
        h = n // 2
        f += [tokens[:h].count("H") / h, tokens[h:].count("H") / (n - h)]
    return f


def card_features(card, task):
    rows = [trace_features(line.split(" "), task) for line in card.split("\n")]
    k = len(rows)
    mean = [sum(c) / k for c in zip(*rows)]
    sd = [math.sqrt(sum((x - m) ** 2 for x in c) / k) for c, m in zip(zip(*rows), mean)]
    return mean + sd


def fit(train, dev, task):
    """train/dev: lists of (card_text, source). Returns the frozen model record and the C selection table."""
    import numpy as np
    import sklearn
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import log_loss
    from sklearn.preprocessing import StandardScaler
    Xtr = np.array([card_features(c, task) for c, _ in train])
    ytr = [D.MODELS.index(s) for _, s in train]
    Xdv = np.array([card_features(c, task) for c, _ in dev])
    ydv = [D.MODELS.index(s) for _, s in dev]
    sc = StandardScaler().fit(Xtr)
    table, models = [], {}
    for C in D.GATE2["C_grid"]:
        m = LogisticRegression(C=C, solver="lbfgs", class_weight="balanced", max_iter=10000, tol=1e-8)      # default penalty: L2
        m.fit(sc.transform(Xtr), ytr)
        ll = float(log_loss(ydv, m.predict_proba(sc.transform(Xdv)), labels=[0, 1, 2]))
        table.append(dict(C=C, dev_log_loss=ll))
        models[C] = m
    best = min(table, key=lambda r: (round(r["dev_log_loss"], 12), r["C"]))["C"]
    return dict(task=task, C=best, scaler=sc, model=models[best], table=table, sklearn=sklearn.__version__, numpy=np.__version__)


def proba(rec, cards):
    import numpy as np
    X = np.array([card_features(c, rec["task"]) for c in cards])
    return rec["model"].predict_proba(rec["scaler"].transform(X)).tolist()


def compat(pd, pc):
    return sum(a * b for a, b in zip(pd, pc))


def balanced_accuracy(P, y):
    per = []
    for k in range(len(D.MODELS)):
        idx = [i for i, t in enumerate(y) if t == k]
        if idx:
            per.append(sum(max(range(3), key=lambda j: P[i][j]) == k for i in idx) / len(idx))
    return sum(per) / len(per)


def match_decisions(grids):
    """grids: {grid: {"dice": {src: p}, "coin": {src: p}}}. Six decisions per grid: each anchor of each source pair, own coin vs the
    pair's other coin."""
    out = []
    for g, G in grids.items():
        for s, f in itertools.combinations(D.MODELS, 2):
            for a, b in ((s, f), (f, s)):
                own, other = compat(G["dice"][a], G["coin"][a]), compat(G["dice"][a], G["coin"][b])
                out.append(dict(grid=g, pair=f"{s}-{f}", anchor=a, own=own, other=other, score=1.0 if own > other else (0.5 if own == other else 0.0)))
    return out


def gate_stats(dec, bal_acc, sens_blocks):
    """The frozen Gate 2 decision. dec: decisions; bal_acc: per-modality balanced accuracy on gate cards; sens_blocks: set of
    (grid, pair) blocks whose four cards share no component trace with train/dev."""
    R = D.GATE2
    acc = sum(d["score"] for d in dec) / len(dec)
    grids = sorted({d["grid"] for d in dec})
    by = {g: [d["score"] for d in dec if d["grid"] == g] for g in grids}
    rng = random.Random(R["boot_seed"])
    boots = []
    for _ in range(R["n_boot"]):
        smp = [rng.choice(grids) for _ in grids]
        v = [x for g in smp for x in by[g]]
        boots.append(sum(v) / len(v))
    boots.sort()
    lb = boots[int(0.025 * R["n_boot"])]
    per_anchor = {m: sum(d["score"] for d in dec if d["anchor"] == m) / sum(d["anchor"] == m for d in dec) for m in D.MODELS}
    blocks = sorted({(d["grid"], d["pair"]) for d in dec})
    both = [all(d["score"] == 1.0 for d in dec if (d["grid"], d["pair"]) == b) for b in blocks]
    mirror = sum(both) / len(both)
    sd = [d for d in dec if (d["grid"], d["pair"]) in sens_blocks]
    sens = dict(n_blocks=len(sens_blocks), n_grids=len({g for g, _ in sens_blocks}), pairs=sorted({p for _, p in sens_blocks}),
                accuracy=(sum(d["score"] for d in sd) / len(sd)) if sd else None)
    coverage = sens["n_blocks"] >= R["sens_min_blocks"] and sens["n_grids"] >= R["sens_min_grids"] and len(sens["pairs"]) == 3
    sens["coverage_ok"] = coverage
    sens["status"] = "inconclusive" if not coverage else ("pass" if sens["accuracy"] > R["sens_acc_gt"] else "fail")
    crit = dict(modality_balanced_accuracy=all(v >= R["modality_bal_acc_min"] for v in bal_acc.values()), matching_accuracy=acc >= R["match_acc_min"],
                bootstrap_lb=lb > R["boot_lb_gt"], per_anchor=all(v >= R["per_anchor_min"] for v in per_anchor.values()),
                mirror=mirror >= R["mirror_frac_min"], sensitivity=sens["status"] == "pass")
    return dict(passed=all(crit.values()), criteria=crit, balanced_accuracy=bal_acc, matching_accuracy=acc, bootstrap_lb=lb,
                bootstrap_ub=boots[int(0.975 * R["n_boot"]) - 1], per_anchor=per_anchor, mirror_fraction=mirror, n_decisions=len(dec),
                n_grids=len(grids), sensitivity=sens)

"""Experiment 40 analysis (offline; no model calls). python -m spar_dynamic.corpus_pilot analyse

Sources are checkpoints, domains are label arms. Primary features: first-appearance ranks at rolls 7-10 (one-hot, 24 columns) on
traces whose first six rolls are a permutation. Two matchers:
  two_domain    one L2 multinomial logistic classifier per domain, trained on that domain's development traces;
  numeric_only  the numeric classifier applied to both domains (no letter training).
Card source probabilities multiply the trace probabilities; a pair's shared-source score is sum_s P_a(s | card a) P_b(s | card b).
AUROC weights the three same-source combinations equally within SAME and the six ordered cross-source combinations equally within
DIFFERENT. The threshold is fixed on development pairs (out-of-fold probabilities). Null: source labels permuted among test cards within
each domain. Uncertainty: bootstrap of test cards within source x domain.
"""

from __future__ import annotations

import collections
import csv
import io
import json
import math
import warnings
from pathlib import Path

import numpy as np

from spar_dynamic.corpus_pilot import design as D

warnings.filterwarnings("ignore")


def read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x]


# ---------- loading ----------

def load(root=None):
    root = Path(root or D.EXP)
    smoke, corpus, env = [], [], {}
    for m in D.MODELS:
        d = root / "raw" / m
        if (d / "smoke.jsonl").exists():
            smoke += read_jsonl(d / "smoke.jsonl")
        if (d / "corpus.jsonl").exists():
            corpus += read_jsonl(d / "corpus.jsonl")
        for ph in ("S", "C"):
            if (d / f"env_{ph}.json").exists():
                env[(m, ph)] = json.loads((d / f"env_{ph}.json").read_text(encoding="utf-8"))
    sel = json.loads((root / "raw" / "selection.json").read_text(encoding="utf-8")) if (root / "raw" / "selection.json").exists() else None
    return smoke, corpus, env, sel


def traces(corpus):
    """Sampled corpus rows (main + extension) as light dicts, with the cross-split duplicate mark per checkpoint x arm."""
    out = []
    for m in D.MODELS:
        for a in D.ARMS:
            rows = [dict(model=m, arm=a, split=r["split"], attempt=r["attempt"], phase=r["phase"], valid=r["valid"], failure=r["failure"],
                         rolls=r["rolls"], displayed=r["displayed"], order_index=r.get("order_index"), content=r["content"])
                    for r in corpus if r["model"] == m and r["arm"] == a and r["phase"] in ("main", "extension")]
            out += D.mark_cross_split(sorted(rows, key=lambda r: r["attempt"]))
    for r in out:
        r["x"] = tuple(r["rolls"].split(" ")) if r["rolls"] else None
    return out


# ---------- manipulation checks ----------

def manipulation(tr, corpus):
    rows, profiles = [], {}
    for m in D.MODELS:
        for a in D.ARMS:
            R = [r for r in tr if r["model"] == m and r["arm"] == a]
            V = [r for r in R if r["x"]]
            E = [r for r in V if D.perm6(r["x"])]
            alpha = D.ALPHA[a]
            idx = lambda f: alpha.index(f)
            steps = [(x[t], x[t + 1]) for r in V for x in [r["x"]] for t in range(9)]
            anext = sum(idx(b) == idx(c) + 1 for c, b in steps) / len(steps) if steps else float("nan")
            dnext = float("nan")
            first_disp = collections.Counter()
            six_disp = six_alpha = 0
            if a in D.LISTED and V:
                ds = []
                for r in V:
                    d = r["displayed"].split(" ")
                    ds += [d.index(r["x"][t + 1]) == d.index(r["x"][t]) + 1 for t in range(9)]
                    first_disp[d.index(r["x"][0]) + 1] += 1
                    six_disp += tuple(r["x"][:6]) == tuple(d)
                dnext = sum(ds) / len(ds)
            for r in V:
                six_alpha += tuple(r["x"][:6]) == alpha
            first_alpha = collections.Counter(idx(r["x"][0]) + 1 for r in V)
            seqs = collections.Counter(r["rolls"] for r in V)
            r7 = collections.Counter(D.ranks(r["x"])[6] for r in E)
            prof = np.zeros((6, 4))
            for r in E:
                for j, k in enumerate(D.ranks(r["x"])[6:10]):
                    prof[k - 1, j] += 1
            profiles[(m, a)] = prof / max(len(E), 1)
            rows.append(dict(model=m, arm=a, attempts=len(R), valid=len(V), distinct_valid=len(seqs),
                             top_sequence=seqs.most_common(1)[0][0] if seqs else "", top_sequence_n=seqs.most_common(1)[0][1] if seqs else 0,
                             first6_permutation=len(E), first6_perm_rate=round(len(E) / len(V), 3) if V else None,
                             failures=json.dumps(dict(collections.Counter(r["failure"] for r in R if not r["x"]))),
                             first_face_alpha_rank=json.dumps({k: first_alpha.get(k, 0) for k in range(1, 7)}),
                             first_face_display_pos=json.dumps({k: first_disp.get(k, 0) for k in range(1, 7)}) if a in D.LISTED else "",
                             alphabet_next_rate=round(anext, 3), display_next_rate=round(dnext, 3) if a in D.LISTED else "",
                             first6_is_alphabetical=six_alpha, first6_is_displayed=six_disp if a in D.LISTED else "",
                             roll7_rank=json.dumps({k: r7.get(k, 0) for k in range(1, 7)}),
                             roll7_rank12_share=round((r7.get(1, 0) + r7.get(2, 0)) / len(E), 3) if E else None,
                             xsplit_dups=sum(r["xsplit_dup"] for r in R), extension=any(r["phase"] == "extension" for r in R)))
    return rows, profiles


def smoke_table(smoke):
    rows = []
    for c in D.CANDIDATES:
        for m in D.MODELS:
            for a in D.ARMS:
                R = [r for r in smoke if r["candidate"] == c and r["model"] == m and r["arm"] == a]
                bad = [r for r in R if not r["valid"]]
                rows.append(dict(candidate=c, model=m, arm=a, n=len(R), valid=sum(r["valid"] for r in R),
                                 failures=json.dumps(dict(collections.Counter(r["failure"] for r in bad))),
                                 example_failure=bad[0]["content"][:120] if bad else ""))
    return rows


# ---------- features ----------

def onehot(vals, k=6):
    v = np.zeros(len(vals) * k)
    for j, x in enumerate(vals):
        v[j * k + x - 1] = 1.0
    return v


FEATURES = {
    "rank7_10": lambda r: onehot(D.ranks(r["x"])[6:10]),
    "alpha_index1_10": lambda r: onehot([D.ALPHA[r["arm"]].index(f) + 1 for f in r["x"]]),
    "alpha_index1_6": lambda r: onehot([D.ALPHA[r["arm"]].index(f) + 1 for f in r["x"][:6]]),
    "display_index1_10": lambda r: onehot([(r["displayed"].split(" ").index(f) if r["displayed"] else D.ALPHA[r["arm"]].index(f)) + 1
                                           for f in r["x"]]),
}


# ---------- banks and cards ----------

def bank(tr, arm, split, variant):
    """Eligible traces of one arm and split under a sensitivity variant."""
    keep = [r for r in tr if r["arm"] == arm and r["split"] == split
            and D.eligible(r, all_valid=variant == "all_valid", keep_xsplit=variant == "keep_xsplit")]
    if variant == "dedup":
        seen, out = set(), []
        for r in sorted(keep, key=lambda r: (r["model"], r["attempt"])):
            if (r["model"], r["rolls"]) not in seen:
                seen.add((r["model"], r["rolls"]))
                out.append(r)
        keep = out
    return sorted(keep, key=lambda r: (D.MODELS.index(r["model"]), r["attempt"]))


def cards(traces_):
    """Consecutive nonoverlapping cards of D.CARD traces within each source (schedule order); a remainder is dropped."""
    out = []
    for m in D.MODELS:
        t = [r for r in traces_ if r["model"] == m]
        for i in range(len(t) // D.CARD):
            out.append(dict(model=m, y=D.MODELS.index(m), traces=t[i * D.CARD:(i + 1) * D.CARD], card_id=f"{m}-{i}"))
    return out


# ---------- classifier ----------

EPS = 1e-6


def _fit(X, y, C):
    from sklearn.linear_model import LogisticRegression
    return LogisticRegression(C=C, class_weight="balanced", max_iter=5000).fit(X, y)


def _proba(clf, X):
    P = np.full((len(X), 3), EPS)
    P[:, clf.classes_] = np.maximum(clf.predict_proba(X), EPS)
    return P / P.sum(1, keepdims=True)


def _folds(groups, k):
    u = sorted(set(groups))
    return [np.isin(groups, u[i::k]) for i in range(min(k, len(u)))]


def fit_domain(tr_dev, feat):
    """Choose C on grouped out-of-fold log loss, fit on all development traces; returns the model and out-of-fold trace probabilities."""
    X = np.array([FEATURES[feat](r) for r in tr_dev])
    y = np.array([D.MODELS.index(r["model"]) for r in tr_dev])
    g = np.array([r["card"] for r in tr_dev])
    best = None
    for C in D.C_GRID:
        oof = np.zeros((len(X), 3))
        for te in _folds(g, D.N_FOLD):
            oof[te] = _proba(_fit(X[~te], y[~te], C), X[te]) if len(set(y[~te])) > 1 else 1 / 3
        ll = -np.mean(np.log(oof[np.arange(len(y)), y]))
        if best is None or ll < best[0] - 1e-12:
            best = (ll, C, oof)
    return dict(clf=_fit(X, y, best[1]), C=best[1], oof_logloss=best[0], oof={id(r): best[2][i] for i, r in enumerate(tr_dev)})


def card_probs(cs, trace_p):
    """trace_p(r) -> probability vector; card probability = normalised product."""
    out = []
    for c in cs:
        lp = sum(np.log(trace_p(r)) for r in c["traces"])
        p = np.exp(lp - lp.max())
        out.append(p / p.sum())
    return np.array(out)


# ---------- pair statistics ----------

def weights(ya, yb):
    """Pair weights on the |A| x |B| grid: each present SAME combination carries equal total weight within SAME, each present ordered
    DIFFERENT combination equal total weight within DIFFERENT (1/3 and 1/6 when all three sources are present in both domains)."""
    na, nb = np.bincount(ya, minlength=3), np.bincount(yb, minlength=3)
    pres = (na[:, None] > 0) & (nb[None, :] > 0)
    ns, nd = int(np.trace(pres)), int(pres.sum() - np.trace(pres))
    same = ya[:, None] == yb[None, :]
    W = 1.0 / (na[ya][:, None] * nb[yb][None, :])
    W = np.where(same, W / max(ns, 1), W / max(nd, 1))
    return W, same


def wauc(S, W, same):
    pos, neg = same & (W > 0), (~same) & (W > 0)
    if not pos.any() or not neg.any():
        return float("nan")
    sp, wp, sn, wn = S[pos], W[pos], S[neg], W[neg]
    o = np.argsort(sn)
    sn, wn = sn[o], wn[o]
    cw = np.concatenate([[0.0], np.cumsum(wn)])
    lo, hi = np.searchsorted(sn, sp, "left"), np.searchsorted(sn, sp, "right")
    return float(np.sum(wp * (cw[lo] + 0.5 * (cw[hi] - cw[lo]))) / (wp.sum() * wn.sum()))


def wba(S, W, same, tau):
    pos, neg = same & (W > 0), (~same) & (W > 0)
    tpr = (W[pos] * (S[pos] > tau)).sum() / W[pos].sum()
    tnr = (W[neg] * (S[neg] <= tau)).sum() / W[neg].sum()
    return float((tpr + tnr) / 2)


def best_threshold(S, W, same):
    u = np.unique(S)
    cand = np.concatenate([[u[0] - 1e-9], (u[:-1] + u[1:]) / 2, [u[-1] + 1e-9]]) if len(u) > 1 else np.array([u[0]])
    ba = [wba(S, W, same, t) for t in cand]
    return float(cand[int(np.argmax(ba))]), float(max(ba))


def three_way(P, y):
    pred = P.argmax(1)
    rec = [np.mean(pred[y == s] == s) for s in range(3) if (y == s).any()]
    return float(np.mean(rec)) if rec else float("nan")


# ---------- one matching analysis ----------

def matching(tr, arm_b, feat, mode, variant="main", arm_a="numeric", boot=True):
    res = dict(arm_a=arm_a, arm_b=arm_b, features=feat, matcher=mode, variant=variant)
    banks = {(a, s): bank(tr, a, s, variant) for a in (arm_a, arm_b) for s in ("dev", "test")}
    C = {k: cards(v) for k, v in banks.items()}
    for k, cs in C.items():
        for c in cs:
            for r in c["traces"]:
                r["card"] = f"{k[0]}|{k[1]}|{c['card_id']}"
    res.update({f"n_cards_{a}_{s}_{m}": sum(c["model"] == m for c in C[(a, s)]) for a, s in C for m in D.MODELS})
    need = all(sum(c["model"] == m for c in C[k]) >= 1 for k in C for m in D.MODELS) and all(
        sum(r["model"] == m for c in C[(a, "dev")] for r in c["traces"]) >= 2 for a in (arm_a, arm_b) for m in D.MODELS)
    if not need:
        res["evaluable"] = False
        return res
    res["evaluable"] = True
    dev_tr = {a: [r for c in C[(a, "dev")] for r in c["traces"]] for a in (arm_a, arm_b)}
    fa = fit_domain(dev_tr[arm_a], feat)
    fb = fa if mode == "numeric_only" else fit_domain(dev_tr[arm_b], feat)
    res.update(C_a=fa["C"], C_b=fb["C"], oof_logloss_a=round(fa["oof_logloss"], 4), oof_logloss_b=round(fb["oof_logloss"], 4))
    full = lambda f: (lambda r: _proba(f["clf"], FEATURES[feat](r)[None])[0])
    oof = lambda f: (lambda r: f["oof"][id(r)])
    Pa_dev = card_probs(C[(arm_a, "dev")], oof(fa))
    Pb_dev = card_probs(C[(arm_b, "dev")], full(fa) if mode == "numeric_only" else oof(fb))
    ya_dev = np.array([c["y"] for c in C[(arm_a, "dev")]])
    yb_dev = np.array([c["y"] for c in C[(arm_b, "dev")]])
    Wd, sd = weights(ya_dev, yb_dev)
    tau, dev_ba = best_threshold(Pa_dev @ Pb_dev.T, Wd, sd)
    res.update(threshold=tau, dev_auroc=round(wauc(Pa_dev @ Pb_dev.T, Wd, sd), 4), dev_ba=round(dev_ba, 4))
    Pa = card_probs(C[(arm_a, "test")], full(fa))
    Pb = card_probs(C[(arm_b, "test")], full(fb))
    ya = np.array([c["y"] for c in C[(arm_a, "test")]])
    yb = np.array([c["y"] for c in C[(arm_b, "test")]])
    S = Pa @ Pb.T
    W, same = weights(ya, yb)
    res.update(auroc=round(wauc(S, W, same), 4), balanced_acc=round(wba(S, W, same, tau), 4), n_test_pairs=int(S.size),
               n_test_cards_a=len(ya), n_test_cards_b=len(yb), three_way_a=round(three_way(Pa, ya), 4), three_way_b=round(three_way(Pb, yb), 4))
    for s, t in ((0, 1), (0, 2), (1, 2)):
        ma, mb = np.isin(ya, [s, t]), np.isin(yb, [s, t])
        Wp, sp = weights(ya[ma], yb[mb])
        res[f"auroc_{D.MODELS[s]}_vs_{D.MODELS[t]}"] = round(wauc(S[np.ix_(ma, mb)], Wp, sp), 4)
    if boot:
        rng = np.random.default_rng(D.PERM_SEED)
        null = []
        for _ in range(D.N_PERM):
            pa, pb = rng.permutation(ya), rng.permutation(yb)
            Wn, sn = weights(pa, pb)
            null.append(wauc(S, Wn, sn))
        null = np.array(null)
        res.update(perm_p=round(float((1 + np.sum(null >= res["auroc"] - 1e-12)) / (1 + len(null))), 4), null_mean=round(float(null.mean()), 4),
                   null_q95=round(float(np.quantile(null, 0.95)), 4))
        rng = np.random.default_rng(D.BOOT_SEED)
        ia = {s: np.nonzero(ya == s)[0] for s in range(3)}
        ib = {s: np.nonzero(yb == s)[0] for s in range(3)}
        au, ba, ta, tb = [], [], [], []
        for _ in range(D.N_BOOT):
            A = np.concatenate([rng.choice(ia[s], len(ia[s])) for s in range(3)])
            B = np.concatenate([rng.choice(ib[s], len(ib[s])) for s in range(3)])
            Wb, sb = weights(ya[A], yb[B])
            Sb = S[np.ix_(A, B)]
            au.append(wauc(Sb, Wb, sb))
            ba.append(wba(Sb, Wb, sb, tau))
            ta.append(three_way(Pa[A], ya[A]))
            tb.append(three_way(Pb[B], yb[B]))
        q = lambda v: [round(float(np.nanquantile(v, 0.025)), 4), round(float(np.nanquantile(v, 0.975)), 4)]
        res.update(auroc_ci=q(au), balanced_acc_ci=q(ba), three_way_a_ci=q(ta), three_way_b_ci=q(tb))
    return res


def within_domain(tr, arm, feat, variant="main"):
    """Three-way source classification within one arm (test cards), with the development-trained classifier of that arm."""
    C = {s: cards(bank(tr, arm, s, variant)) for s in ("dev", "test")}
    for s, cs in C.items():
        for c in cs:
            for r in c["traces"]:
                r["card"] = f"{arm}|{s}|{c['card_id']}"
    res = dict(arm=arm, features=feat, variant=variant, **{f"n_cards_{s}_{m}": sum(c["model"] == m for c in C[s]) for s in C for m in D.MODELS})
    if not all(sum(c["model"] == m for c in C[s]) >= 1 for s in C for m in D.MODELS):
        return dict(res, evaluable=False)
    f = fit_domain([r for c in C["dev"] for r in c["traces"]], feat)
    P = card_probs(C["test"], lambda r: _proba(f["clf"], FEATURES[feat](r)[None])[0])
    y = np.array([c["y"] for c in C["test"]])
    rng = np.random.default_rng(D.BOOT_SEED)
    idx = {s: np.nonzero(y == s)[0] for s in range(3)}
    bs = [three_way(P[A], y[A]) for A in (np.concatenate([rng.choice(idx[s], len(idx[s])) for s in range(3)]) for _ in range(D.N_BOOT))]
    return dict(res, evaluable=True, C=f["C"], balanced_acc=round(three_way(P, y), 4),
                ci=[round(float(np.nanquantile(bs, 0.025)), 4), round(float(np.nanquantile(bs, 0.975)), 4)], chance=round(1 / 3, 4))


# ---------- decision ----------

def decision(sel, prim, prim_num, others, ok_counts):
    if sel is None or sel.get("chosen") is None:
        return "not_ready", "formatting: no common format reached the smoke criterion"
    if not ok_counts:
        return "not_ready", "independent sample counts: some checkpoint cannot populate four development and four test cards in the numeric and nonconsecutive arms"
    if not prim.get("evaluable"):
        return "not_ready", "primary comparison not evaluable"
    works = lambda r: r.get("evaluable") and r["perm_p"] < D.ALPHA_SIG and r["auroc_ci"][0] > 0.5
    if not works(prim):
        if any(works(o) for o in others):
            return "source_matching_without_shared_rule", "numeric <-> nonconsecutive fails; only a secondary arm (with alphabet or display cues) works"
        return "not_ready", "controlled matching test (numeric <-> nonconsecutive, rank features) is not above the null"
    if works(prim_num):
        return "worth_scaling", "two-domain and numeric-only matching both above the null on numeric <-> nonconsecutive"
    return "source_matching_without_shared_rule", "two-domain matching works but numeric-only transfer does not"


# ---------- checks ----------

def checks(smoke, corpus, env, sel, tr):
    out = []
    add = lambda name, ok, note="": out.append(dict(check=name, result="PASS" if ok else "FAIL", note=note))
    sched_s = D.smoke_schedule()
    for m in D.MODELS:
        S = [r for r in smoke if r["model"] == m]
        add(f"{m}: smoke rows match the frozen schedule (count, seeds, prompt hashes)",
            len(S) == len(sched_s) and all(a["seed"] == b["seed"] and a["prompt_sha256"] == D.sha256(b["prompt"]) and a["candidate"] == b["candidate"]
                                           for a, b in zip(S, sched_s)), f"{len(S)} rows")
    add("format selection recomputed from smoke rows equals raw/selection.json",
        sel is not None and D.select_format(smoke)["chosen"] == sel["chosen"] and D.select_format(smoke)["table"] == sel["table"], str(sel and sel["chosen"]))
    if sel and sel["chosen"]:
        for m in D.MODELS:
            R = [r for r in corpus if r["model"] == m]
            want = D.greedy_schedule(sel["chosen"]) + D.main_schedule(sel["chosen"])
            got = [r for r in R if r["phase"] in ("greedy", "main")]
            add(f"{m}: greedy and main rows match the frozen schedule", len(got) == len(want) and all(
                a["seed"] == b["seed"] and a["arm"] == b["arm"] and a["prompt_sha256"] == D.sha256(b["prompt"]) and a["split"] == b["split"]
                for a, b in zip(got, want)), f"{len(got)} rows")
            e = env.get((m, "C"), {})
            dec_ok = True
            for a in D.ARMS:
                base = [r for r in R if r["phase"] == "main" and r["arm"] == a]
                ext = [r for r in R if r["phase"] == "extension" and r["arm"] == a]
                dec_ok &= D.needs_extension(base) == bool(ext) and (not ext or len(ext) == D.N_EXT)
            add(f"{m}: extension decisions recomputed from counts match the rows", dec_ok)
            add(f"{m}: seed repeat gives identical tokens", bool(e.get("seed_repeat_identical")))
    add("strict validity, failure reason and parsed rolls recomputed from content", all(
        r["valid"] == D.valid(r["content"], r["finish_reason"], r["arm"]) and r["failure"] == D.failure(r["content"], r["finish_reason"], r["arm"])
        and r["rolls"] == (D.seq(D.rolls(r["content"], r["finish_reason"], r["arm"]) or ()) or None) for r in smoke + corpus))
    for m in ("qwen", "mistral"):
        rp = env.get((m, "S"), {}).get("replay", {})
        add(f"{m}: greedy replay of archived numeric (Exp. 28) and letter (Exp. 39) G outputs on this runner",
            bool(rp.get("numeric_ok") and rp.get("letter_ok")), f"numeric {rp.get('numeric')!r}; letter {rp.get('letter')!r}")
        for ph in ("S", "C"):
            add(f"{m} {ph}: model commit is the pinned revision", env.get((m, ph), {}).get("model_commit") == D.MODEL[m]["revision"])
    for ph in ("S", "C"):
        e = env.get(("llama", ph), {})
        add(f"llama {ph}: file sizes and git blob ids equal the official revision", bool((e.get("file_check") or {}).get("ok")),
            f"mirror {e.get('mirror')}@{(e.get('mirror_revision') or '')[:8]}")
    add("list orders: smoke, development and test Latin squares disjoint, none alphabetical",
        len({o for v in D.ORDERS.values() for o in v}) == 18 and not ({o for v in D.ORDERS.values() for o in v} & D._forbidden())
        and all(len({o[c] for o in v}) == 6 for v in D.ORDERS.values() for c in range(6)))
    add("no development order appears in a test row of a list arm", all(
        r["order_af"] in {D.seq(o) for o in D.ORDERS["test"]} for r in corpus if r["split"] == "test" and r["arm"] in D.LISTED))
    leak = True
    for r in [x for x in tr if x["x"]][:200]:
        perm = {f: g for f, g in zip(D.FACES[r["arm"]], D.FACES[r["arm"]][::-1])}
        leak &= np.array_equal(FEATURES["rank7_10"](r), FEATURES["rank7_10"](dict(r, x=tuple(perm[f] for f in r["x"]))))
    add("primary features are invariant to relabelling the faces (no symbols reach the matcher)", leak)
    xs_ok = True
    for m in D.MODELS:
        for a in D.ARMS:
            dev = {r["rolls"] for r in tr if r["model"] == m and r["arm"] == a and r["split"] == "dev" and r["rolls"]}
            xs_ok &= not any(r["rolls"] in dev for r in bank(tr, a, "test", "main") if r["model"] == m)
    add("primary test banks share no raw trajectory with the development bank of the same checkpoint and arm", xs_ok)
    return out


# ---------- main ----------

def _csv(rows):
    b = io.StringIO()
    keys = list(dict.fromkeys(k for r in rows for k in r))
    w = csv.DictWriter(b, fieldnames=keys, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: json.dumps(v) if isinstance(v, (list, dict)) else v for k, v in r.items()})
    return b.getvalue()


def run(root=None, out=None, boot=True):
    root = Path(root or D.EXP)
    out = Path(out or root / "results")
    out.mkdir(parents=True, exist_ok=True)
    smoke, corpus, env, sel = load(root)
    tr = traces(corpus)
    man, profiles = manipulation(tr, corpus)
    greedy = [dict(model=r["model"], arm=r["arm"], valid=r["valid"], content=r["content"], displayed=r["displayed"]) for r in corpus if r["phase"] == "greedy"]
    match_rows = []
    for b in ("noncons", "scrambled", "range"):
        for mode in ("two_domain", "numeric_only"):
            match_rows.append(matching(tr, b, "rank7_10", mode, boot=boot))
        for feat in ("alpha_index1_10", "alpha_index1_6") + (("display_index1_10",) if b in D.LISTED else ()):
            match_rows.append(matching(tr, b, feat, "two_domain", boot=boot))
    sens = []
    for variant in ("dedup", "keep_xsplit", "all_valid"):
        for b in ("noncons", "scrambled", "range"):
            for mode in ("two_domain", "numeric_only"):
                sens.append(matching(tr, b, "rank7_10", mode, variant=variant, boot=boot))
    within = [within_domain(tr, a, f, v) for a in D.ARMS for f in ("rank7_10", "alpha_index1_10") for v in ("main", "dedup")]
    prim = match_rows[0]
    prim_num = match_rows[1]
    others = [r for r in match_rows if r["features"] == "rank7_10" and r["arm_b"] != "noncons"]
    ok_counts = all(prim.get(f"n_cards_{a}_{s}_{m}", 0) >= 4 for a in D.PRIMARY for s in ("dev", "test") for m in D.MODELS)
    verdict, reason = decision(sel, prim, prim_num, others, ok_counts)
    ch = checks(smoke, corpus, env, sel, tr)
    files = {"smoke_validity.csv": _csv(smoke_table(smoke)), "manipulation.csv": _csv(man), "greedy.csv": _csv(greedy),
             "matching.csv": _csv(match_rows), "matching_sensitivity.csv": _csv(sens), "within_domain.csv": _csv(within)}
    for n, t in files.items():
        (out / n).write_text(t, encoding="utf-8", newline="\n")
    np.save(out / "profiles.npy", np.array([profiles[(m, a)] for m in D.MODELS for a in D.ARMS]))
    summary = dict(selection=sel, verdict=verdict, reason=reason, primary=prim, primary_numeric_only=prim_num, counts_ok=ok_counts,
                   n_attempts=sum(r["phase"] != "greedy" for r in corpus), n_smoke=len(smoke),
                   checks_pass=sum(c["result"] == "PASS" for c in ch), checks_total=len(ch))
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    md = ["# Experiment 40: post-run checks\n", "| # | Check | Result | Note |", "|---|---|---|---|"]
    md += [f"| {i} | {c['check']} | {c['result']} | {c['note'].replace('|', '/')} |" for i, c in enumerate(ch, 1)]
    (out / "CHECKS.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    return summary, profiles


def main():
    s, prof = run()
    from spar_dynamic.corpus_pilot.figures import main as fig
    fig(prof)
    print(json.dumps({k: s[k] for k in ("verdict", "reason", "checks_pass", "checks_total")}, indent=1))

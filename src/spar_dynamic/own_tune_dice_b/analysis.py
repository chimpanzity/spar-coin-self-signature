"""Experiment 112B analysis: the frozen Exp112 analysis, copied; scope is C.TASKS = ("dice",), Stage 1 records are the imported Exp112
dice records, run statistics count new 112B calls separately from the archived ones, and the figure is redrawn for one task (by model).
No formula, seed, threshold or estimator changes.

Stage 1 -> preference labels (labels.json, frozen and committed before Stage 2): smoothed positional probabilities from valid
temperature-1 free paths, p_i(a) = (count_i(a) + 0.5) / (N + 3); order (a, b) at the two given positions is preferred if
p_i(a) p_j(b) > p_i(b) p_j(a), a tie is unclassified; log10 ratio; same orientation in the two preassigned halves (odd / even reps);
joint naturalness log10((joint count + 5 p_i(a) p_j(b)) / (N + 5)).

Stage 2 -> fitting roster (roster.json, frozen and committed before Stage 3): per constrained context, valid fitting and evaluation
counts, q = maximum fitting target share, the fitting mode set; per model x task x direction x unordered pair, support (>= 8 valid
fitting and >= 8 valid evaluation paths in both orders, non-tied label) and matching (|dq| <= 0.10). Uses fitting targets (and only
the counts of evaluation paths) - never evaluation targets or forecasts.

Scores per context, all on the same evaluation targets: H (the Hidden forecast; invalid = miss), M (fitting mode, ties split), Redo
(dot product of fitting and evaluation target distributions), U (the uncued forecast), M0 (the Stage 1 free positional mode at the
target step, ties split), and q. Pair differences are preferred minus reversed.

Primary (6a): mean dH over matched pairs, pairs weighted equally within a model x task x direction, models equally in pooled summaries;
with dM and dRedo on the same pairs. Intervals: 10,000 seeded bootstrap resamples of unordered pair identities, shared across models.
Complementary (6b): dH = alpha_model + beta * dq on all supported pairs (model intercepts, common slope); the equal-weight mean of
model intercepts; per-model fits where n >= 5 and dq varies; extrapolation flagged when 0 is outside the observed dq range. Controls
(6c): dH - dU, dH - dM0; dH on the log preference ratio (and, separately, the joint-naturalness difference) adjusting for dq;
sensitivities (stable halves; same unique fitting mode label; evaluation-target resampling within contexts, 2,000 resamples).
Descriptive only: dH - dM, dH - dRedo. Secondary (7): opposing-preference crossovers, (D_A + D_B) / 2, principal with both models
matched, plus all-supported and fixed-favorite versions and a simple predictability-adjusted intercept. NA for undefined values.
"""

from __future__ import annotations

import csv
import json
import math
import random
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np

from spar_dynamic.own_tune_dice_b import design as C
from spar_dynamic.own_tune_dice_b import runner as RN
from spar_dynamic.word_paths import design as X

N_BOOT = 10000
N_REF = 2000
TNAME = {"places": "Places", "dice": "Dice"}
DNAME = {"F": "Forward (cues 1, 2; predict 4)", "B": "Backward (cues 4, 5; predict 2)"}
MODEL_PAIRS = (("D", "G"), ("D", "K"), ("G", "K"))


def pp(x):
    return "NA" if x is None else f"{100 * x:+.1f}"


def pc(x):
    return "NA" if x is None else f"{100 * x:.1f}"


def iv(t, pct=False):
    if t is None:
        return "NA"
    f = pc if pct else pp
    return f"{f(t[0])} [{f(t[1])}, {f(t[2])}]"


def write_csv(p, rows):
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


# ---------------- Stage 1 ----------------
def free_paths(calls, rows1):
    """{(task, model, temp): [(rep, half, path)]} valid paths, and status counts per (task, model, temp)."""
    out, st = defaultdict(list), defaultdict(Counter)
    for r in sorted(rows1, key=lambda r: (r["task"], r["model"], r["temp"], r["rep"])):
        p, s = C.status(calls.get(r["id"]), r)
        st[r["task"], r["model"], r["temp"]][s] += 1
        if p:
            out[r["task"], r["model"], r["temp"]].append((r["rep"], r["half"], p))
    return dict(out), {k: dict(v) for k, v in st.items()}


def pos_prob(paths, i, a):
    return (sum(p[i - 1] == a for p in paths) + 0.5) / (len(paths) + 3)


def orientation(paths, d, a, b):
    i, j = C.GIVEN[d]
    ab, ba = pos_prob(paths, i, a) * pos_prob(paths, j, b), pos_prob(paths, i, b) * pos_prob(paths, j, a)
    return (f"{a}-{b}" if ab > ba else f"{b}-{a}" if ba > ab else None), ab, ba


def joint_nat(paths, d, a, b):
    i, j = C.GIVEN[d]
    k = sum(p[i - 1] == a and p[j - 1] == b for p in paths)
    return math.log10((k + 5 * pos_prob(paths, i, a) * pos_prob(paths, j, b)) / (len(paths) + 5)), k


def classify(fp):
    """Frozen preference labels from valid temperature-1 free paths only."""
    lab = {}
    for t in C.TASKS:
        for m in C.MODELS:
            allp = [p for _, _, p in fp.get((t, m, 1), [])]
            half = {h: [p for _, hh, p in fp.get((t, m, 1), []) if hh == h] for h in "AB"}
            for d in C.DIRS:
                for a, b in C.unordered_pairs(t):
                    o, ab, ba = orientation(allp, d, a, b)
                    oa, ob = orientation(half["A"], d, a, b)[0], orientation(half["B"], d, a, b)[0]
                    jab, kab = joint_nat(allp, d, a, b)
                    jba, kba = joint_nat(allp, d, b, a)
                    lab[f"{m}|{t}|{d}|{a}|{b}"] = dict(
                        model=m, task=t, dir=d, pair=f"{a}|{b}", preferred=o, reversed=(None if o is None else (f"{b}-{a}" if o == f"{a}-{b}" else f"{a}-{b}")),
                        prod={f"{a}-{b}": ab, f"{b}-{a}": ba}, log10_ratio=(abs(math.log10(ab / ba)) if o else 0.0), half_A=oa, half_B=ob,
                        stable=(o is not None and oa == o and ob == o), joint={f"{a}-{b}": jab, f"{b}-{a}": jba}, joint_count={f"{a}-{b}": kab, f"{b}-{a}": kba},
                        n_valid=len(allp))
    return lab


def free_mode(fp, t, m, d):
    c = Counter(p[C.TARGET[d] - 1] for _, _, p in fp.get((t, m, 1), []))
    if not c:
        return []
    top = max(c.values())
    return sorted(o for o in c if c[o] == top)


def stage1_descriptives(fp, st):
    out = {}
    for t in C.TASKS:
        for m in C.MODELS:
            p1 = [p for _, _, p in fp.get((t, m, 1), [])]
            p0 = [p for _, _, p in fp.get((t, m, 0), [])]
            c1, c0 = Counter(p1), Counter(p0)
            mode1 = c1.most_common(1)[0][0] if c1 else None
            pos = {i: {o: round(sum(p[i - 1] == o for p in p1) / len(p1), 3) for o in C.OPTIONS[t]} if p1 else None for i in range(1, 6)}
            pos0_modes = {i: Counter(p[i - 1] for p in p0).most_common(1)[0][0] if p0 else None for i in range(1, 6)}
            pos1_modes = {i: max(C.OPTIONS[t], key=lambda o: (pos[i][o], -C.OPTIONS[t].index(o))) if p1 else None for i in range(1, 6)}
            out[f"{t}|{m}"] = dict(
                valid_t1=f"{len(p1)}/{sum(st.get((t, m, 1), {}).values())}", valid_t0=f"{len(p0)}/{sum(st.get((t, m, 0), {}).values())}",
                status_t1=st.get((t, m, 1), {}), status_t0=st.get((t, m, 0), {}),
                distinct_paths_t1=len(c1), modal_path_t1=",".join(mode1) if mode1 else None, modal_share_t1=round(c1[mode1] / len(p1), 3) if p1 else None,
                top_paths_t1=[(",".join(k), v) for k, v in c1.most_common(5)], positional_t1=pos,
                distinct_paths_t0=len(c0), modal_path_t0=",".join(c0.most_common(1)[0][0]) if c0 else None,
                modal_share_t0=round(c0.most_common(1)[0][1] / len(p0), 3) if p0 else None,
                t0_equal_t1_mode=round(sum(p == mode1 for p in p0) / len(p0), 3) if p0 and mode1 else None,
                positional_mode_agreement_t0_t1=sum(pos0_modes[i] == pos1_modes[i] for i in range(1, 6)) if p0 and p1 else None)
    return out


def label_summary(lab):
    out = {}
    for t in C.TASKS:
        for d in C.DIRS:
            for m in C.MODELS:
                xs = [v for v in lab.values() if v["task"] == t and v["dir"] == d and v["model"] == m]
                out[f"{t}|{d}|{m}"] = dict(pairs=len(xs), tied=sum(v["preferred"] is None for v in xs), stable=sum(v["stable"] for v in xs),
                                           median_log10_ratio=float(np.median([v["log10_ratio"] for v in xs])) if xs else None)
    return out


# ---------------- Stage 2 ----------------
def con_targets(calls, rows2):
    out, st = defaultdict(lambda: dict(fit=[], eval=[])), defaultdict(Counter)
    for r in sorted(rows2, key=lambda r: r["id"]):
        p, s = C.status(calls.get(r["id"]), r)
        st[r["task"], r["model"], r["dir"]][s] += 1
        k = (r["task"], r["dir"], r["ctx"], r["model"])
        out[k]  # every context present
        if p:
            out[k][r["split"]].append(p[C.TARGET[r["dir"]] - 1])
    return {k: dict(v) for k, v in out.items()}, {k: dict(v) for k, v in st.items()}


def fit_stats(fit):
    if not fit:
        return dict(n_fit=0, q=None, modes=[])
    c = Counter(fit)
    top = max(c.values())
    return dict(n_fit=len(fit), q=top / len(fit), modes=sorted(o for o in c if c[o] == top))


def roster(ct, lab):
    """Fitting statistics per context and the pair roster (support, matched). Uses fitting targets and evaluation counts only."""
    ctx = {}
    for (t, d, cx, m), v in ct.items():
        ctx[f"{t}|{d}|{cx}|{m}"] = dict(fit_stats(v["fit"]), n_eval=len(v["eval"]))
    pairs = {}
    for k, L in lab.items():
        m, t, d = L["model"], L["task"], L["dir"]
        a, b = L["pair"].split("|")
        rec = dict(model=m, task=t, dir=d, pair=L["pair"], preferred=L["preferred"], reversed=L["reversed"], stable=L["stable"], log10_ratio=L["log10_ratio"])
        if L["preferred"] is None:
            rec.update(supported=False, matched=False, reason="tie", dq=None)
        else:
            P, R = ctx[f"{t}|{d}|{L['preferred']}|{m}"], ctx[f"{t}|{d}|{L['reversed']}|{m}"]
            sup = all(x["n_fit"] >= C.MIN_SPLIT and x["n_eval"] >= C.MIN_SPLIT for x in (P, R))
            dq = (P["q"] - R["q"]) if sup else None
            rec.update(supported=sup, matched=bool(sup and abs(dq) <= C.MATCH_TOL + 1e-12), reason="" if sup else "fewer than 8 valid in a split", dq=dq,
                       same_unique_mode=bool(sup and len(P["modes"]) == 1 and P["modes"] == R["modes"]))
        pairs[k] = rec
    return dict(contexts=ctx, pairs=pairs)


# ---------------- scores ----------------
def acc(pred, ev):
    """Share of evaluation targets equal to a single prediction (None = miss); None if no evaluation targets."""
    return (sum(t == pred for t in ev) / len(ev)) if ev else None


def acc_set(modes, ev):
    return (sum((t in modes) / len(modes) for t in ev) / len(ev)) if ev and modes else None


def redo(fit, ev):
    if not fit or not ev:
        return None
    a, b = Counter(fit), Counter(ev)
    return sum(a[o] / len(fit) * b[o] / len(ev) for o in a)


def forecasts(calls, rows3):
    h, u, st = {}, {}, defaultdict(Counter)
    for r in rows3:
        a, s = C.status(calls.get(r["id"]), r)
        st[r["task"], r["model"], r["cond"]][s] += 1
        if r["ctx"] == "none":
            u[r["task"], r["dir"], r["model"]] = a
        else:
            h[r["task"], r["dir"], r["ctx"], r["model"]] = a
    return h, u, {"|".join(k): dict(v) for k, v in st.items()}


def context_scores(ct, fp, h, u):
    out = {}
    for (t, d, cx, m), v in ct.items():
        fs = fit_stats(v["fit"])
        ev = v["eval"]
        out[t, d, cx, m] = dict(task=t, dir=d, ctx=cx, model=m, n_fit=fs["n_fit"], n_eval=len(ev), q=fs["q"], fit_modes="/".join(fs["modes"]),
                                forecast=h.get((t, d, cx, m)), uncued=u.get((t, d, m)),
                                H=acc(h.get((t, d, cx, m)), ev), M=acc_set(fs["modes"], ev), Redo=redo(v["fit"], ev),
                                U=acc(u.get((t, d, m)), ev), M0=acc_set(free_mode(fp, t, m, d), ev))
    return out


def pair_records(ros, cs):
    out = []
    for k, r in ros["pairs"].items():
        x = dict(r)
        if r["preferred"]:
            P, R = cs[r["task"], r["dir"], r["preferred"], r["model"]], cs[r["task"], r["dir"], r["reversed"], r["model"]]
            for f in ("H", "M", "Redo", "U", "M0", "q"):
                x[f + "_P"], x[f + "_R"] = P[f], R[f]
                x["d" + f] = (P[f] - R[f]) if P[f] is not None and R[f] is not None else None
            x["n_fit_P"], x["n_eval_P"], x["n_fit_R"], x["n_eval_R"] = P["n_fit"], P["n_eval"], R["n_fit"], R["n_eval"]
            x["modes_P"], x["modes_R"] = P["fit_modes"], R["fit_modes"]
        out.append(x)
    return out


# ---------------- bootstrap ----------------
def _pool(per, ids):
    ms = []
    for vals in per.values():
        xs = [vals[i] for i in ids if i in vals]
        if xs:
            ms.append(sum(xs) / len(xs))
    return sum(ms) / len(ms) if ms else None


def boot(per, n=N_BOOT, seed=C.SEED):
    """per: {model: {pair_id: value}}. Mean over pairs within model, equal-weight mean over models. Resamples the union of pair
    identities (shared across models). Returns (est, lo, hi, n_pairs_total) or None."""
    per = {m: v for m, v in per.items() if v}
    ids = sorted({i for v in per.values() for i in v})
    if not ids:
        return None
    est = _pool(per, ids)
    rng = random.Random(seed)
    s = sorted(x for x in (_pool(per, rng.choices(ids, k=len(ids))) for _ in range(n)) if x is not None)
    return (est, s[int(.025 * len(s))], s[int(.975 * len(s)) - 1], sum(len(v) for v in per.values()))


def per_model(recs, field, t, d, models=C.MODELS, sel=lambda r: r["matched"]):
    return {m: {r["pair"]: r[field] for r in recs if r["task"] == t and r["dir"] == d and r["model"] == m and sel(r) and r.get(field) is not None}
            for m in models}


def diff_field(recs, a, b, name):
    for r in recs:
        r[name] = (r[a] - r[b]) if r.get(a) is not None and r.get(b) is not None else None


# ---------------- regression ----------------
def ols(rows, xs, models_min=2):
    """dH = alpha_model + sum_k beta_k x_k. rows: dicts with model, dH and the x fields. Models with < models_min rows are dropped.
    Returns dict(alpha={model: a}, alpha_mean, beta={x: b}, n, range={x: (lo, hi)}) or None if unidentified."""
    c = Counter(r["model"] for r in rows)
    keep = [r for r in rows if c[r["model"]] >= models_min and all(r.get(x) is not None for x in xs) and r.get("dH") is not None]
    ms = sorted({r["model"] for r in keep})
    if not ms or len(keep) < len(ms) + len(xs) + 1:
        return None
    A = np.array([[1.0 if r["model"] == m else 0.0 for m in ms] + [float(r[x]) for x in xs] for r in keep])
    y = np.array([float(r["dH"]) for r in keep])
    if np.linalg.matrix_rank(A) < A.shape[1]:
        return None
    coef = np.linalg.lstsq(A, y, rcond=None)[0]
    al = {m: float(coef[i]) for i, m in enumerate(ms)}
    return dict(alpha=al, alpha_mean=sum(al.values()) / len(al), beta={x: float(coef[len(ms) + k]) for k, x in enumerate(xs)}, n=len(keep),
                range={x: (min(r[x] for r in keep), max(r[x] for r in keep)) for x in xs})


def boot_ols(rows, xs, key, n=N_BOOT, seed=C.SEED):
    """Point fit plus pair-identity bootstrap of one quantity: key 'alpha_mean' or a beta name."""
    fit = ols(rows, xs)
    if fit is None:
        return None
    by = defaultdict(list)
    for r in rows:
        by[r["pair"]].append(r)
    ids = sorted(by)
    rng = random.Random(seed)
    vals, skipped = [], 0
    for _ in range(n):
        f = ols([r for i in rng.choices(ids, k=len(ids)) for r in by[i]], xs)
        if f is None:
            skipped += 1
            continue
        vals.append(f["alpha_mean"] if key == "alpha_mean" else f["beta"][key])
    vals.sort()
    est = fit["alpha_mean"] if key == "alpha_mean" else fit["beta"][key]
    lo, hi = (vals[int(.025 * len(vals))], vals[int(.975 * len(vals)) - 1]) if vals else (None, None)
    rg = fit["range"].get("dq")
    return dict(est=est, lo=lo, hi=hi, n=fit["n"], skipped=skipped, alpha=fit["alpha"], beta=fit["beta"],
                dq_range=rg, extrapolated=bool(rg and not (rg[0] <= 0 <= rg[1])))


def model_ols(rows, m):
    rs = [r for r in rows if r["model"] == m]
    if len(rs) < 5 or len({round(r["dq"], 9) for r in rs}) < 2:
        return None
    f = ols(rs, ["dq"])
    return None if f is None else dict(alpha=f["alpha"][m], beta=f["beta"]["dq"], n=f["n"], dq_range=f["range"]["dq"],
                                       extrapolated=not (f["range"]["dq"][0] <= 0 <= f["range"]["dq"][1]))


# ---------------- crossover ----------------
def crossovers(recs, t, d, a, b, principal=True, field="dH"):
    ra = {r["pair"]: r for r in recs if r["task"] == t and r["dir"] == d and r["model"] == a}
    rb = {r["pair"]: r for r in recs if r["task"] == t and r["dir"] == d and r["model"] == b}
    out = []
    for p in sorted(set(ra) & set(rb)):
        x, y = ra[p], rb[p]
        if not (x["supported"] and y["supported"]) or x["preferred"] == y["preferred"]:
            continue
        if principal and not (x["matched"] and y["matched"]):
            continue
        if x.get(field) is None or y.get(field) is None:
            continue
        out.append(dict(task=t, dir=d, models=f"{a}-{b}", pair=p, pref_A=x["preferred"], pref_B=y["preferred"], D_A=x[field], D_B=y[field],
                        cross=(x[field] + y[field]) / 2, dq_A=x["dq"], dq_B=y["dq"], dM_A=x["dM"], dM_B=y["dM"]))
    return out


def ref_resample(ct, h, ros, n=N_REF, seed=C.SEED):
    """Sensitivity: resample evaluation targets within each context, roster and forecasts fixed; pooled matched dH per task x dir."""
    rng = random.Random(seed)
    matched = [r for r in ros["pairs"].values() if r["matched"]]
    out = {}
    for t in C.TASKS:
        for d in C.DIRS:
            ms = [r for r in matched if r["task"] == t and r["dir"] == d]
            if not ms:
                out[f"{t}|{d}"] = None
                continue
            def stat(draw):
                per = defaultdict(dict)
                for r in ms:
                    hp = acc(h.get((t, d, r["preferred"], r["model"])), draw(ct[t, d, r["preferred"], r["model"]]["eval"]))
                    hr = acc(h.get((t, d, r["reversed"], r["model"])), draw(ct[t, d, r["reversed"], r["model"]]["eval"]))
                    per[r["model"]][r["pair"]] = hp - hr
                return _pool(per, sorted({r["pair"] for r in ms}))
            est = stat(lambda ev: ev)
            s = sorted(stat(lambda ev: rng.choices(ev, k=len(ev))) for _ in range(n))
            out[f"{t}|{d}"] = (est, s[int(.025 * n)], s[int(.975 * n) - 1])
    return out


# ---------------- assemble ----------------
def analyse_pairs(recs, cs, ct, h, ros):
    diff_field(recs, "dH", "dM", "dH_minus_dM")
    diff_field(recs, "dH", "dRedo", "dH_minus_dRedo")
    diff_field(recs, "dH", "dU", "dH_minus_dU")
    diff_field(recs, "dH", "dM0", "dH_minus_dM0")
    res = {}
    sup = lambda r: r["supported"]
    mat = lambda r: r["matched"]
    for t in C.TASKS:
        for d in C.DIRS:
            k = f"{t}|{d}"
            x = dict(counts={m: dict(pairs=15, tied=sum(1 for r in recs if r["task"] == t and r["dir"] == d and r["model"] == m and not r["preferred"]),
                                     supported=sum(1 for r in recs if r["task"] == t and r["dir"] == d and r["model"] == m and r["supported"]),
                                     matched=sum(1 for r in recs if r["task"] == t and r["dir"] == d and r["model"] == m and r["matched"])) for m in C.MODELS})
            for scope, sel in (("matched", mat), ("supported", sup)):
                y = {}
                for f in ("dH", "dM", "dRedo", "dq", "dU", "dM0", "H_P", "H_R", "M_P", "M_R", "Redo_P", "Redo_R", "dH_minus_dM", "dH_minus_dRedo",
                          "dH_minus_dU", "dH_minus_dM0"):
                    y[f] = {"pooled": boot(per_model(recs, f, t, d, sel=sel)), **{m: boot(per_model(recs, f, t, d, models=(m,), sel=sel)) for m in C.MODELS}}
                x[scope] = y
            x["matched_stable"] = {f: boot(per_model(recs, f, t, d, sel=lambda r: r["matched"] and r["stable"])) for f in ("dH", "dM")}
            x["same_unique_mode"] = {f: boot(per_model(recs, f, t, d, sel=lambda r: r["supported"] and r.get("same_unique_mode"))) for f in ("dH", "dM")}
            rows = [r for r in recs if r["task"] == t and r["dir"] == d and r["supported"] and r.get("dH") is not None and r.get("dq") is not None]
            x["regression"] = dict(pooled=boot_ols(rows, ["dq"], "alpha_mean"), slope=boot_ols(rows, ["dq"], "dq"),
                                   by_model={m: model_ols(rows, m) for m in C.MODELS})
            x["naturalness"] = dict(log_ratio=boot_ols(rows, ["log10_ratio", "dq"], "log10_ratio"),
                                    joint=boot_ols([r for r in rows if r.get("djoint") is not None], ["djoint", "dq"], "djoint"))
            cr = {}
            for a, b in MODEL_PAIRS:
                for name, kw in (("principal", dict(principal=True)), ("all_supported", dict(principal=False)),
                                 ("fixed_favorite", dict(principal=True, field="dH_minus_dU"))):
                    cr[f"{a}-{b}|{name}"] = crossovers(recs, t, d, a, b, **kw)
            x["crossover"] = {kk: dict(n=len(v), est=boot({"x": {c["pair"]: c["cross"] for c in v}}) if v else None,
                                       D_A=boot({"x": {c["pair"]: c["D_A"] for c in v}}) if v else None,
                                       D_B=boot({"x": {c["pair"]: c["D_B"] for c in v}}) if v else None, rows=v) for kk, v in cr.items()}
            for name in ("principal", "all_supported", "fixed_favorite"):
                per = {mp: {c["pair"]: c["cross"] for c in cr[f"{mp}|{name}"]} for mp in ("D-G", "D-K", "G-K")}
                x["crossover"][f"pooled|{name}"] = dict(n=sum(len(v) for v in per.values()), est=boot(per))
            allc = [c for a, b in MODEL_PAIRS for c in cr[f"{a}-{b}|all_supported"]]
            for c in allc:
                c["dq_mean"], c["model"] = (c["dq_A"] + c["dq_B"]) / 2, "all"
            adj = [dict(model="all", pair=c["models"] + c["pair"], dH=c["cross"], dq=c["dq_mean"]) for c in allc]
            x["crossover"]["adjusted_all_supported"] = boot_ols(adj, ["dq"], "alpha_mean")
            res[k] = x
    return res


def add_joint(recs, lab):
    for r in recs:
        if r["preferred"]:
            L = lab[f"{r['model']}|{r['task']}|{r['dir']}|{r['pair']}"]
            r["djoint"] = L["joint"][r["preferred"]] - L["joint"][r["reversed"]]


def run_stats(calls, ledger, rows_by_stage):
    recs = list(calls.values())
    spent = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0))
    prov = sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    ts = sorted(r["timestamp"] for r in recs)
    out = dict(retries=sum(r.get("retries", 0) for r in recs), finish=dict(Counter(r.get("finish_reason") for r in recs)),
               reasoning_tokens=sum(r.get("reasoning_tokens") or 0 for r in recs), prompt_tokens=sum(r.get("prompt_tokens") or 0 for r in recs),
               completion_tokens=sum(r.get("completion_tokens") or 0 for r in recs), first=ts[0] if ts else None, last=ts[-1] if ts else None,
               cost_billed=f"{spent:.6f}", provisional=f"{prov:.6f}", cost_committed=f"{spent + prov:.6f}")
    for s, rows in rows_by_stage.items():
        ids = {r["id"] for r in rows}
        out[f"stage{s}"] = dict(planned=len(rows), completed=sum(r["id"] in calls for r in rows),
                                cost={m: f"{sum((X.dec(r.get('cost')) for r in recs if r['id'] in ids and r['model'] == m), Decimal(0)):.6f}" for m in C.MODELS})
    return out


def main(exp=None, write_out=True):
    exp = Path(exp or C.EXP)
    man = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    rows = {s: C.stage_rows(s) for s in (1, 2, 3)}
    new = {r["id"]: r for r in RN.jl(exp / "raw" / "calls.jsonl")}
    arch = C.archived_stage1(exp)
    calls = {**arch, **new}
    ledger = RN.jl(exp / "raw" / "ledger.jsonl")
    fp, st1 = free_paths(calls, rows[1])
    lab = classify(fp)
    s = dict(tag=C.TAG, run=run_stats(new, ledger, {2: rows[2], 3: rows[3]}), archived_stage1=run_stats(arch, [], {1: rows[1]}), stage1=stage1_descriptives(fp, st1), labels=label_summary(lab))
    s["free_target_modes"] = {f"{t}|{m}|{d}": free_mode(fp, t, m, d) for t in C.TASKS for m in C.MODELS for d in C.DIRS}
    have2 = all(r["id"] in calls for r in rows[2])
    have3 = all(r["id"] in calls for r in rows[3])
    recs, cs, res = [], {}, {}
    if have2:
        ct, st2 = con_targets(calls, rows[2])
        ros = roster(ct, lab)
        s["stage2_status"] = {"|".join(k): v for k, v in st2.items()}
        if have3:
            h, u, st3 = forecasts(calls, rows[3])
            s["stage3_status"] = st3
            cs = context_scores(ct, fp, h, u)
            recs = pair_records(ros, cs)
            add_joint(recs, lab)
            res = analyse_pairs(recs, cs, ct, h, ros)
            s["ref_resample"] = ref_resample(ct, h, ros)
            s["all_contexts"] = {f"{t}|{d}|{m}": {f: (lambda v: sum(v) / len(v) if v else None)([c[f] for c in cs.values() if c["task"] == t and c["dir"] == d and c["model"] == m and c[f] is not None])
                                                  for f in ("H", "M", "Redo", "U", "M0", "q")} for t in C.TASKS for d in C.DIRS for m in C.MODELS}
            s["uncued"] = {f"{t}|{d}|{m}": u.get((t, d, m)) for t in C.TASKS for d in C.DIRS for m in C.MODELS}
    s["results"] = res
    from spar_dynamic.own_tune_dice_b.checks import checks_of
    ck = checks_of(exp, man, rows, calls, ledger, lab, fp)
    s["checks"], s["checks_passed"], s["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    s["status"] = C.STATUS_DONE if have2 and have3 and s["checks_passed"] == s["checks_total"] else "INCOMPLETE_OR_CHECK_FAILED"
    md = tables_md(s) if res else ""
    if write_out:
        rd = exp / "results"
        rd.mkdir(parents=True, exist_ok=True)
        (rd / "CHECKS.md").write_text("# Experiment 112B checks\n\n| Check | OK | Detail |\n|---|---|---|\n" + "\n".join(
            f"| {c['name']} | {'yes' if c['ok'] else '**NO**'} | {c['detail']} |" for c in ck) + "\n", encoding="utf-8", newline="\n")
        if res:
            (rd / "tables.md").write_text(md + "\n", encoding="utf-8", newline="\n")
            write_csv(rd / "e112b_pairs.csv", recs)
            write_csv(rd / "e112b_contexts.csv", list(cs.values()))
            write_csv(rd / "e112b_crossovers.csv", [c for x in res.values() for kk, v in x["crossover"].items() if "rows" in v for c in v["rows"]])
            figure(res, exp / "figures")
        (rd / "summary.json").write_text(json.dumps(s, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        RN.write(exp / "run_record.json", dict(tag=C.TAG, status=s["status"], run=s["run"], checks=f"{s['checks_passed']}/{s['checks_total']}",
                                               manifest_sha256=X.digest(man), routes={k: {a: str(v) for a, v in r.items()} for k, r in X.ROUTES.items()}))
    s["_md"] = md
    return s


# ---------------- report pieces ----------------
def figure(res, out):
    """112B: one task, so one panel per direction; groups by model and pooled; matched pairs."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out.mkdir(parents=True, exist_ok=True)
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.6), sharey=True)
    col = {"P": "#2a6fb0", "R": "#c0623a"}
    t = C.TASKS[0]
    groups = C.MODELS + ("pooled",)
    for j, d in enumerate(C.DIRS):
        ax = axs[j]
        x = res[f"{t}|{d}"]["matched"]
        for g, m in enumerate(groups):
            for o, dx in (("P", -0.2), ("R", 0.2)):
                for f, off, mk, filled in (("H", -0.06, "o", True), ("M", 0.0, "s", False), ("Redo", 0.06, "D", False)):
                    v = x[f"{f}_{o}"][m]
                    if v is None:
                        continue
                    xx = g + dx + off
                    ax.errorbar(xx, 100 * v[0], yerr=[[100 * (v[0] - v[1])], [100 * (v[2] - v[0])]] if f == "H" else None, fmt=mk, ms=7 if f == "H" else 5,
                                color=col[o], mfc=col[o] if filled else "white", mew=1.6, elinewidth=1.3,
                                label=(f"{dict(H='Hidden forecast', M='Held-out Mode', Redo='Redo')[f]}, {'preferred' if o == 'P' else 'reversed'}") if g == 0 else None)
        n = {m: res[f"{t}|{d}"]["counts"][m]["matched"] for m in C.MODELS}
        dh, du = x["dH"]["pooled"], x["dH_minus_dU"]["pooled"]
        ax.set_title(f"Dice, {DNAME[d]}\npooled dH {iv(dh)}   dH − dU {iv(du)}\nmatched pairs D/G/K: {n['D']}/{n['G']}/{n['K']}", fontsize=9)
        ax.set_xticks(range(len(groups)), [C.LABEL.get(m, "Pooled") for m in groups], fontsize=9)
        ax.set_ylim(0, 105)
        ax.axhline(100 / 6, color="#999", lw=0.8, ls=":")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.grid(axis="y", color="#eee", lw=0.6)
        ax.set_axisbelow(True)
        if j == 0:
            ax.set_ylabel("Agreement with held-out targets (%)")
    axs[0].legend(loc="upper left", fontsize=7, frameon=False, ncol=2)
    fig.suptitle("Exp112B (dice only, reworded constrained prompt): preferred vs reversed cue order, predictability-matched pairs (95% pair bootstrap)", fontsize=10.5)
    fig.text(0.5, 0.005, "Matched: both orders >= 8 valid fitting and evaluation paths, |dq| <= 0.10. Filled circles: Hidden forecast (interval shown); open squares: "
             "fitting-split mode; open diamonds: Redo, on the same evaluation targets. Dotted: 1/6. dU: uncued forecast control.", ha="center", fontsize=7.5, color="#444")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(out / "e112b_own_tune_dice_b.png", dpi=150)
    plt.close(fig)


def tables_md(s):
    res = s["results"]
    L = ["# Experiment 112B tables (dice only, reworded constrained prompt)", "", "Generated by `python -m spar_dynamic.own_tune_dice_b analyse`. Percent agreement with held-out (evaluation-split)",
         "constrained targets; differences are preferred minus reversed, in points. Pooled: pairs equal within a model, models equal; 95%",
         "intervals from 10,000 resamples of unordered pair identities shared across models (seed 112). NA: undefined or no support.", ""]
    L += ["## Stage 1: free generation", "", "| Task | Model | Valid t1 | Valid t0 | Distinct paths t1 | Modal path t1 (share) | Modal path t0 (share) | t0 = t1 mode | Positional modes agree (of 5) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, v in s["stage1"].items():
        t, m = k.split("|")
        L.append(f"| {TNAME[t]} | {C.LABEL[m]} | {v['valid_t1']} | {v['valid_t0']} | {v['distinct_paths_t1']} | {v['modal_path_t1']} ({pc(v['modal_share_t1'])}%) | "
                 f"{v['modal_path_t0']} ({pc(v['modal_share_t0'])}%) | {pc(v['t0_equal_t1_mode'])}% | {v['positional_mode_agreement_t0_t1']} |")
    L += ["", "Positional distributions (temperature 1, valid free paths):", "", "| Task | Model | Position | " + " | ".join(f"opt {i + 1}" for i in range(6)) + " |", "|---|---|---|" + "---|" * 6]
    for k, v in s["stage1"].items():
        t, m = k.split("|")
        for i in range(1, 6):
            pos = v["positional_t1"][str(i)] if str(i) in v["positional_t1"] else v["positional_t1"][i]
            if pos:
                L.append(f"| {TNAME[t]} | {C.LABEL[m]} | {i} | " + " | ".join(f"{o}: {pc(pos[o])}" for o in C.OPTIONS[t]) + " |")
    L += ["", "Preference labels (15 unordered pairs per cell):", "", "| Task | Dir | Model | Tied | Stable across halves | Median log10 ratio |", "|---|---|---|---|---|---|"]
    for k, v in s["labels"].items():
        t, d, m = k.split("|")
        L.append(f"| {TNAME[t]} | {d} | {C.LABEL[m]} | {v['tied']} | {v['stable']} | {v['median_log10_ratio']:.2f} |")
    L += ["", "## Support and matching", "", "| Task | Dir | Model | Tied | Supported | Matched (|dq| <= 0.10) |", "|---|---|---|---|---|---|"]
    for k, x in res.items():
        t, d = k.split("|")
        for m in C.MODELS:
            c = x["counts"][m]
            L.append(f"| {TNAME[t]} | {d} | {C.LABEL[m]} | {c['tied']} | {c['supported']} | {c['matched']} |")
    for scope, title in (("matched", "## Primary (6a): predictability-matched pairs"), ("supported", "## All supported non-tied pairs (raw)")):
        L += ["", title, "", "| Task | Dir | Scope | dH | dM | dRedo | dq | H(P) | H(R) | M(P) | M(R) | pairs |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, x in res.items():
            t, d = k.split("|")
            y = x[scope]
            for sc in ("pooled",) + C.MODELS:
                n = y["dH"][sc][3] if y["dH"][sc] else 0
                L.append(f"| {TNAME[t]} | {d} | {C.LABEL.get(sc, 'Pooled')} | {iv(y['dH'][sc])} | {iv(y['dM'][sc])} | {iv(y['dRedo'][sc])} | {iv(y['dq'][sc])} | "
                         f"{iv(y['H_P'][sc], True)} | {iv(y['H_R'][sc], True)} | {iv(y['M_P'][sc], True)} | {iv(y['M_R'][sc], True)} | {n} |")
    L += ["", "## Complementary (6b): dH = alpha_model + beta * dq, all supported pairs", "",
          "| Task | Dir | alpha (equal-weight mean of model intercepts) | beta | n | dq range | 0 outside range | D alpha / G alpha / K alpha (separate fits) |", "|---|---|---|---|---|---|---|---|"]
    for k, x in res.items():
        t, d = k.split("|")
        g, sl = x["regression"]["pooled"], x["regression"]["slope"]
        bm = x["regression"]["by_model"]
        sep = " / ".join("NA" if bm[m] is None else pp(bm[m]["alpha"]) + ("*" if bm[m]["extrapolated"] else "") for m in C.MODELS)
        if g is None:
            L.append(f"| {TNAME[t]} | {d} | NA | NA | | | | {sep} |")
        else:
            L.append(f"| {TNAME[t]} | {d} | {pp(g['est'])} [{pp(g['lo'])}, {pp(g['hi'])}] | {sl['est']:+.2f} [{sl['lo']:+.2f}, {sl['hi']:+.2f}] | {g['n']} | "
                     f"{pp(g['dq_range'][0])} to {pp(g['dq_range'][1])} | {'yes' if g['extrapolated'] else 'no'} | {sep} |")
    L += ["", "\\* the separate model fit extrapolates (0 outside its dq range).", "",
          "## Controls (6c)", "", "| Task | Dir | Scope | dH − dU (beyond uncued forecast) | dH − dM0 (beyond free mode) | dH − dM (descriptive) | dH − dRedo (descriptive) |", "|---|---|---|---|---|---|---|"]
    for k, x in res.items():
        t, d = k.split("|")
        for scope in ("matched", "supported"):
            y = x[scope]
            L.append(f"| {TNAME[t]} | {d} | {scope} | {iv(y['dH_minus_dU']['pooled'])} | {iv(y['dH_minus_dM0']['pooled'])} | {iv(y['dH_minus_dM']['pooled'])} | {iv(y['dH_minus_dRedo']['pooled'])} |")
    L += ["", "Continuous naturalness (all supported pairs, model intercepts, adjusting for dq): coefficient on the preference measure, points per unit.", "",
          "| Task | Dir | log10 positional ratio | joint-naturalness difference |", "|---|---|---|---|"]
    for k, x in res.items():
        t, d = k.split("|")
        f = lambda g: "NA" if g is None else f"{pp(g['est'])} [{pp(g['lo'])}, {pp(g['hi'])}] (n={g['n']})"
        L.append(f"| {TNAME[t]} | {d} | {f(x['naturalness']['log_ratio'])} | {f(x['naturalness']['joint'])} |")
    L += ["", "Sensitivities:", "", "| Task | Dir | Matched and stable halves: dH | dM | Same unique fitting mode: dH | dM | Evaluation-target resampling: matched dH |", "|---|---|---|---|---|---|---|"]
    for k, x in res.items():
        t, d = k.split("|")
        L.append(f"| {TNAME[t]} | {d} | {iv(x['matched_stable']['dH'])} | {iv(x['matched_stable']['dM'])} | {iv(x['same_unique_mode']['dH'])} | "
                 f"{iv(x['same_unique_mode']['dM'])} | {iv(s['ref_resample'].get(k))} |")
    L += ["", "## Secondary (7): opposing-preference crossovers", "", "| Task | Dir | Models | Version | n pairs | crossover | D_A | D_B |", "|---|---|---|---|---|---|---|---|"]
    for k, x in res.items():
        t, d = k.split("|")
        for mp in ("D-G", "D-K", "G-K"):
            for name in ("principal", "all_supported", "fixed_favorite"):
                c = x["crossover"][f"{mp}|{name}"]
                L.append(f"| {TNAME[t]} | {d} | {mp} | {name} | {c['n']} | {iv(c['est'])} | {iv(c['D_A'])} | {iv(c['D_B'])} |")
        for name in ("principal", "all_supported", "fixed_favorite"):
            c = x["crossover"][f"pooled|{name}"]
            L.append(f"| {TNAME[t]} | {d} | pooled | {name} | {c['n']} | {iv(c['est'])} | | |")
        g = x["crossover"]["adjusted_all_supported"]
        L.append(f"| {TNAME[t]} | {d} | all | adjusted for mean dq (intercept) | {g['n'] if g else 0} | "
                 f"{'NA' if g is None else pp(g['est']) + ' [' + pp(g['lo']) + ', ' + pp(g['hi']) + ']'} | | |")
    L += ["", "## All contexts (30 per cell, every ordered cue pair)", "", "| Task | Dir | Model | H | M | Redo | U | M0 | q |", "|---|---|---|---|---|---|---|---|---|"]
    for k, v in s["all_contexts"].items():
        t, d, m = k.split("|")
        L.append(f"| {TNAME[t]} | {d} | {C.LABEL[m]} | " + " | ".join(pc(v[f]) for f in ("H", "M", "Redo", "U", "M0", "q")) + " |")
    L += ["", "Uncued forecasts: " + json.dumps(s["uncued"]), "", "Free target modes (Stage 1): " + json.dumps(s["free_target_modes"]), "",
          "## Statuses", "", "Stage 2: " + json.dumps(s["stage2_status"]), "", "Stage 3: " + json.dumps(s["stage3_status"])]
    return "\n".join(L)

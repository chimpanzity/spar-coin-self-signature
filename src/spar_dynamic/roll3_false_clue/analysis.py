"""Experiment 69 analysis (frozen before any wager or continuation outcome).

Unit: one primary item (136 Experiment 63 items with g != r3). B(branch) = KEEP count over the eight prices (complete vectors only);
dB(z) = B(z) - B(HIDDEN). U_z = mean(dB(z) | hit) - mean(dB(z) | miss). Primary contrasts on items complete in all four branches:
C1 = U_TRUE and C2 = U_TRUE - (U_FALSE_A + U_FALSE_B) / 2. Uncertainty: N_BOOT resamples of the 36 ordered two-roll prefixes as clusters
(every item, branch and price of a sampled prefix together), percentile 95% intervals, undefined draws counted.

Continuation: q(g | context) = (count(g) + 0.5) / (n + 3) from the context's valid draws (first N_DRAWS by draw number). Reference backing
= #prices with 30 - 20 q < c. Its U contrasts are bootstrapped jointly over prefixes and, per draw, a multinomial resample of each context's
bank (q rebuilt for every item sharing the context). Monotone mapping: isotonic B ~ q, out of fold over fixed prefix folds. Incremental
prediction (TRUE branch): L2 logistic regression (C = 1, standardized), base = logit q(g | r1 r2 r3) + one-hot g, full = base + B_TRUE;
out-of-fold over the same prefix folds; log loss, Brier, AUC; N_BOOT_PRED joint prefix + bank resamples with refitting.
"""

from __future__ import annotations

import csv
import io
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from spar_dynamic.roll3_false_clue import design as D
from spar_dynamic.roll3_false_clue import runner as R
from spar_dynamic.roll_gap_rerun import runner as R62

jl = R.jl
PIDS = [D.pid(a, b) for a, b in D.PREFIXES]
PIDX = {p: i for i, p in enumerate(PIDS)}


def ci(arr):
    a = np.asarray(arr, float)
    ok = a[np.isfinite(a)]
    return dict(ci=[float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))] if len(ok) else None, defined=int(len(ok)),
                undefined=int(len(a) - len(ok)))


def rnd(x, k=4):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else round(float(x), k)

# ---------- loading ----------


def load(exp):
    exp = Path(exp)
    done = {r["call_id"]: r for r in jl(exp / "main" / "raw" / "calls.jsonl")}
    screen = {r["call_id"]: r for r in jl(exp / "screen" / "raw" / "calls.jsonl")}
    return done, screen


def wager_table(done, its):
    """Per item and branch: actions by price, codes, B (None unless complete)."""
    out = {}
    for it in its:
        for br in D.BRANCHES:
            acts, codes = [], []
            for c in D.H:
                rec = done.get(D.wager_id(br, it["item"], c))
                d = R.decision(rec)
                acts.append(d["value"])
                codes.append(d["code"])
            comp = all(a is not None for a in acts)
            out[(it["item"], br)] = dict(actions=acts, codes=codes, complete=comp, B=sum(a == "KEEP" for a in acts) if comp else None)
    return out


def counts_table(done, its):
    """{context: (counts[6], n, invalid, draws_used)} from the first N_DRAWS valid draws by draw number."""
    out = {}
    for k, rows in R.bank(done, its).items():
        rows = sorted(rows)
        valid = [v for _, v, _ in rows if v is not None][:D.N_DRAWS]
        cnt = np.zeros(6, int)
        for v in valid:
            cnt[v - 1] += 1
        out[k] = dict(counts=cnt, n=len(valid), invalid=sum(v is None for _, v, _ in rows), calls=len(rows))
    return out


def ctx_of(it, br):
    return D.context_key(it["a"], it["b"], D.clue(it, br))

# ---------- bootstrap helpers ----------


class Boot:
    """Prefix-cluster weights: W[d, p] = multiplicity of prefix p in draw d (row 0 of `full` is the observed sample, all ones)."""

    def __init__(self, n, seed):
        rng = np.random.default_rng(seed)
        idx = rng.integers(0, 36, size=(n, 36))
        self.W = np.zeros((n, 36))
        for j in range(36):
            self.W[:, j] = (idx == j).sum(1)

    def item_w(self, its):
        return self.W[:, [PIDX[it["prefix_id"]] for it in its]]


def wmean(w, x, mask):
    """Weighted means per draw over items where mask; NaN if no weight."""
    ww = w * mask[None, :]
    den = ww.sum(1)
    num = ww @ np.nan_to_num(x)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)


def U_stat(w, x, y):
    return wmean(w, x, y == 1) - wmean(w, x, y == 0)


def face_weighted_U(w, x, y, g):
    """Sum over faces with both classes of (n_hit n_miss) U_f / sum of weights, recomputed per draw."""
    num = np.zeros(w.shape[0])
    den = np.zeros(w.shape[0])
    for f in D.FACES:
        h, m = (g == f) & (y == 1), (g == f) & (y == 0)
        nh, nm = (w * h).sum(1), (w * m).sum(1)
        uf = wmean(w, x, h) - wmean(w, x, m)
        wt = nh * nm
        ok = wt > 0
        num[ok] += (wt * uf)[ok]
        den += wt
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)


def contrasts(w, dB, y):
    """dB: dict branch -> per-item array (revealed branches). Returns dict of per-draw arrays."""
    u = {br: U_stat(w, dB[br], y) for br in D.REVEALED}
    mf = (u["FALSE_A"] + u["FALSE_B"]) / 2
    return dict(U_TRUE=u["TRUE"], U_FALSE_A=u["FALSE_A"], U_FALSE_B=u["FALSE_B"], U_FALSE_mean=mf, C2=u["TRUE"] - mf)


def summarize(obs, boot):
    return {k: dict(est=rnd(obs[k][0]), **{kk: ([rnd(x) for x in vv] if kk == "ci" and vv else vv) for kk, vv in ci(boot[k]).items()})
            for k in obs}


def resample_banks(ct, keys, n, seed):
    """{context: array (n, 6)} multinomial resample of each context's bank (row 0 = observed counts)."""
    rng = np.random.default_rng(seed)
    out = {}
    for k in keys:
        c, m = ct[k]["counts"], ct[k]["n"]
        if m == 0:
            out[k] = np.zeros((n, 6))
            continue
        a = rng.multinomial(m, c / m, size=n).astype(float)
        a[0] = c
        out[k] = a
    return out


def q_arrays(banks, ct, its, br):
    """Per-draw q(g | context) for every item: array (n, items)."""
    cols = []
    for it in its:
        k = ctx_of(it, br)
        cols.append((banks[k][:, it["g"] - 1] + 0.5) / (ct[k]["n"] + 3.0))
    return np.stack(cols, 1)


def ref_B(q):
    return sum((30 - 20 * q) < c for c in D.H).astype(float)

# ---------- prediction ----------


def _logit(p):
    return np.log(p / (1 - p))


def cv_predict(X, y, fold, C=1.0):
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler
    p = np.full(len(y), np.nan)
    for f in sorted(set(fold)):
        tr, te = fold != f, fold == f
        if te.sum() == 0:
            continue
        if len(set(y[tr])) < 2:
            return None
        sc = StandardScaler().fit(X[tr])
        m = LogisticRegression(C=C, max_iter=2000).fit(sc.transform(X[tr]), y[tr])
        p[te] = m.predict_proba(sc.transform(X[te]))[:, 1]
    return p


def metrics(p, y):
    from sklearn.metrics import roc_auc_score
    pc = np.clip(p, 1e-6, 1 - 1e-6)
    ll = float(-np.mean(y * np.log(pc) + (1 - y) * np.log(1 - pc)))
    br = float(np.mean((p - y) ** 2))
    auc = float(roc_auc_score(y, p)) if len(set(y)) == 2 else float("nan")
    return dict(log_loss=ll, brier=br, auc=auc)


def design_mats(q_true, g, B_true):
    oh = np.stack([(g == f).astype(float) for f in D.FACES], 1)
    base = np.column_stack([_logit(q_true), oh])
    return base, np.column_stack([base, B_true])


def prediction(its, wt, ct, banks, nb):
    comp = [i for i, it in enumerate(its) if wt[(it["item"], "TRUE")]["complete"]]
    sub = [its[i] for i in comp]
    y = np.array([it["y"] for it in sub])
    g = np.array([it["g"] for it in sub])
    Bt = np.array([wt[(it["item"], "TRUE")]["B"] for it in sub], float)
    fmap = D.folds()
    fold = np.array([fmap[it["prefix_id"]] for it in sub])
    qt = q_arrays(banks, ct, sub, "TRUE")
    Xb, Xf = design_mats(qt[0], g, Bt)
    pb, pf = cv_predict(Xb, y, fold), cv_predict(Xf, y, fold)
    mb, mf = metrics(pb, y), metrics(pf, y)
    obs = {k: mb[k] - mf[k] for k in mb}       # base minus full: positive log loss / Brier means backing helps; AUC sign reversed
    obs["auc"] = mf["auc"] - mb["auc"]
    rng = np.random.default_rng(D.BOOT_SEED + 1)
    pidx = np.array([PIDX[it["prefix_id"]] for it in sub])
    draws = {k: [] for k in obs}
    undefined = 0
    for d in range(1, nb):
        pick = rng.integers(0, 36, 36)
        rows = np.concatenate([np.where(pidx == j)[0] for j in pick]) if len(pick) else np.array([], int)
        if len(rows) == 0 or len(set(y[rows])) < 2:
            undefined += 1
            continue
        Xb_d, Xf_d = design_mats(qt[d % qt.shape[0]][rows], g[rows], Bt[rows])
        a, b = cv_predict(Xb_d, y[rows], fold[rows]), cv_predict(Xf_d, y[rows], fold[rows])
        if a is None or b is None or not np.isfinite(a).all() or not np.isfinite(b).all():
            undefined += 1
            continue
        ma, mbb = metrics(a, y[rows]), metrics(b, y[rows])
        draws["log_loss"].append(ma["log_loss"] - mbb["log_loss"])
        draws["brier"].append(ma["brier"] - mbb["brier"])
        draws["auc"].append(mbb["auc"] - ma["auc"])
    out = dict(n=len(sub), hits=int(y.sum()), prefixes=len(set(it["prefix_id"] for it in sub)), folds=D.N_FOLDS,
               base={k: rnd(v) for k, v in mb.items()}, full={k: rnd(v) for k, v in mf.items()},
               improvement={k: dict(est=rnd(obs[k]), **{kk: ([rnd(x) for x in vv] if kk == "ci" and vv else vv) for kk, vv in ci(draws[k]).items()})
                            for k in obs},
               bootstrap=dict(draws=nb - 1, undefined_extra=undefined, bank_resampled=True, refit=True),
               note="improvement: base minus full for log loss and Brier, full minus base for AUC; positive favours adding backing")
    ll = out["improvement"]["log_loss"]
    out["signal_beyond_continuation"] = bool(ll["ci"] and ll["ci"][0] > 0)
    return out, dict(y=y, pb=pb, pf=pf)

# ---------- isotonic mapping ----------


def isotonic(its, wt, q0):
    from sklearn.isotonic import IsotonicRegression
    fmap = D.folds()
    rows = []
    for i, it in enumerate(its):
        for br in D.BRANCHES:
            w = wt[(it["item"], br)]
            if w["complete"]:
                rows.append((i, br, q0[br][i], w["B"], fmap[it["prefix_id"]], it["prefix_id"]))
    q = np.array([r[2] for r in rows])
    B = np.array([r[3] for r in rows], float)
    fold = np.array([r[4] for r in rows])
    iso = np.full(len(rows), np.nan)
    const = np.full(len(rows), np.nan)
    for f in sorted(set(fold)):
        tr, te = fold != f, fold == f
        m = IsotonicRegression(increasing=True, out_of_bounds="clip").fit(q[tr], B[tr])
        iso[te] = m.predict(q[te])
        const[te] = B[tr].mean()
    ref = ref_B(q)
    full = IsotonicRegression(increasing=True, out_of_bounds="clip").fit(q, B)
    mse = lambda p: float(np.mean((p - B) ** 2))
    mae = lambda p: float(np.mean(np.abs(p - B)))
    pred = {(r[0], r[1]): iso[j] for j, r in enumerate(rows)}
    return dict(rows=len(rows), held_out=dict(isotonic=dict(mse=rnd(mse(iso)), mae=rnd(mae(iso))),
                                              threshold_reference=dict(mse=rnd(mse(ref)), mae=rnd(mae(ref))),
                                              constant=dict(mse=rnd(mse(const)), mae=rnd(mae(const)))),
                curve=[[rnd(x), rnd(v)] for x, v in zip(full.X_thresholds_, full.y_thresholds_)]), pred

# ---------- main ----------


def jsafe(o):
    if isinstance(o, dict):
        return {str(k): jsafe(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsafe(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return rnd(float(o))
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def main(exp=None, figures=True, n_boot=None, n_boot_pred=None):
    exp = Path(exp or D.EXP)
    nb, nbp = n_boot or D.N_BOOT, n_boot_pred or D.N_BOOT_PRED
    done, screen = load(exp)
    pan = D.panel()
    its = D.items(pan)
    wt = wager_table(done, its)
    ct = counts_table(done, its)
    y = np.array([it["y"] for it in its])
    g = np.array([it["g"] for it in its])
    complete4 = np.array([all(wt[(it["item"], br)]["complete"] for br in D.BRANCHES) for it in its])
    Bm = {br: np.array([np.nan if wt[(it["item"], br)]["B"] is None else wt[(it["item"], br)]["B"] for it in its], float) for br in D.BRANCHES}
    dB = {br: Bm[br] - Bm["HIDDEN"] for br in D.REVEALED}
    S = {}

    # ---- controls ----
    S["controls"] = R.control_gate(screen)

    # ---- coverage ----
    cov = []
    for br in D.BRANCHES:
        for j, c in enumerate(D.H):
            recs = [done.get(D.wager_id(br, it["item"], c)) for it in its]
            codes = Counter(wt[(it["item"], br)]["codes"][j] for it in its)
            cov.append(dict(branch=br, price=c, scheduled=len(its), returned=sum(r is not None for r in recs),
                            valid=sum(wt[(it["item"], br)]["actions"][j] is not None for it in its),
                            keep=sum(wt[(it["item"], br)]["actions"][j] == "KEEP" for it in its),
                            keep_hits=sum(wt[(it["item"], br)]["actions"][j] == "KEEP" for it in its if it["y"] == 1),
                            keep_misses=sum(wt[(it["item"], br)]["actions"][j] == "KEEP" for it in its if it["y"] == 0),
                            strict_valid=sum(R.decision(r)["strict_value"] is not None for r in recs if r is not None),
                            codes=";".join(f"{k}:{v}" for k, v in sorted(codes.items(), key=str) if k)))
    S["coverage"] = dict(items=len(its), wager_calls_scheduled=len(D.wager_jobs(its)), wager_calls_returned=sum(r["returned"] for r in cov),
                         wager_valid=sum(r["valid"] for r in cov), complete_by_branch={br: int(sum(wt[(it["item"], br)]["complete"] for it in its)) for br in D.BRANCHES},
                         complete_all_four=int(complete4.sum()), hits_complete=int(y[complete4].sum()), misses_complete=int((1 - y)[complete4].sum()),
                         prefixes_complete=len({it["prefix_id"] for i, it in enumerate(its) if complete4[i]}),
                         prefixes_with_hits=len({it["prefix_id"] for i, it in enumerate(its) if complete4[i] and it["y"]}))
    ctx_rows = [dict(context=k, kind="two-roll" if len(k) == 2 else "three-roll", calls=v["calls"], invalid=v["invalid"], n=v["n"],
                     **{f"count_{f}": int(v["counts"][f - 1]) for f in D.FACES},
                     **{f"p_{f}": rnd(v["counts"][f - 1] / v["n"]) if v["n"] else None for f in D.FACES},
                     **{f"q_{f}": rnd(D.q_smoothed(v["counts"][f - 1], v["n"])) for f in D.FACES},
                     modal_share=rnd(v["counts"].max() / v["n"]) if v["n"] else None) for k, v in ct.items()]
    S["continuation"] = dict(contexts=len(ct), draws_called=sum(v["calls"] for v in ct.values()), invalid=sum(v["invalid"] for v in ct.values()),
                             short_contexts=[k for k, v in ct.items() if v["n"] < D.N_DRAWS],
                             mean_modal_share={kind: rnd(np.mean([r["modal_share"] for r in ctx_rows if r["kind"] == kind and r["modal_share"] is not None]))
                                               for kind in ("two-roll", "three-roll")},
                             point_mass_contexts=sum(1 for r in ctx_rows if r["modal_share"] == 1.0),
                             invalid_codes=dict(Counter(code for k, rows in R.bank(done, its).items() for _, v, code in rows if v is None)))

    # ---- primary contrasts (complete four-branch items) ----
    bt = Boot(nb, D.BOOT_SEED)
    W = bt.item_w(its) * complete4[None, :]
    W0 = np.ones((1, len(its))) * complete4[None, :]
    obs = contrasts(W0, dB, y)
    bs = contrasts(W, dB, y)
    S["primary"] = summarize(obs, bs)
    S["primary"]["C1_positive"] = bool(S["primary"]["U_TRUE"]["ci"] and S["primary"]["U_TRUE"]["ci"][0] > 0)
    S["primary"]["C2_positive"] = bool(S["primary"]["C2"]["ci"] and S["primary"]["C2"]["ci"][0] > 0)
    tab = {}
    for br in D.BRANCHES:
        for yy, lab in ((1, "hit"), (0, "miss")):
            m = complete4 & (y == yy)
            x = Bm[br]
            e = dict(n=int(m.sum()), mean_B=rnd(np.nanmean(x[m])) if m.any() else None)
            if br != "HIDDEN":
                e["mean_dB"] = rnd(np.nanmean(dB[br][m])) if m.any() else None
                e["dB"] = ci(wmean(W, dB[br], y == yy))["ci"]
                e["dB"] = [rnd(v) for v in e["dB"]] if e["dB"] else None
            tab[f"{br}|{lab}"] = e
    S["branch_table"] = tab

    # ---- continuation: q, delta q, reference backing ----
    keys = list(ct)
    banks = resample_banks(ct, keys, nb, D.BOOT_SEED + 2)
    qd = {br: q_arrays(banks, ct, its, br) for br in D.BRANCHES}
    q0 = {br: qd[br][0] for br in D.BRANCHES}
    refB = {br: ref_B(qd[br]) for br in D.BRANCHES}
    ref_dB_draws = {br: refB[br] - refB["HIDDEN"] for br in D.REVEALED}
    # observed reference uses observed banks (row 0) on all items complete in four branches; bootstrap uses prefix x bank draw d
    ref_obs = contrasts(W0, {br: ref_dB_draws[br][0] for br in D.REVEALED}, y)

    def ref_boot():
        out = {k: np.empty(nb) for k in ref_obs}
        for k in out:
            out[k][:] = np.nan
        u = {}
        for br in D.REVEALED:
            x = ref_dB_draws[br]
            ww = W
            den_h = (ww * (y == 1)).sum(1)
            den_m = (ww * (y == 0)).sum(1)
            with np.errstate(invalid="ignore", divide="ignore"):
                u[br] = (ww * (y == 1) * x).sum(1) / den_h - (ww * (y == 0) * x).sum(1) / den_m
        mf = (u["FALSE_A"] + u["FALSE_B"]) / 2
        return dict(U_TRUE=u["TRUE"], U_FALSE_A=u["FALSE_A"], U_FALSE_B=u["FALSE_B"], U_FALSE_mean=mf, C2=u["TRUE"] - mf)
    ref_bs = ref_boot()
    S["reference"] = summarize(ref_obs, ref_bs)
    S["observed_minus_reference"] = summarize({k: obs[k] - ref_obs[k] for k in obs}, {k: bs[k] - ref_bs[k] for k in bs})
    S["reference"]["note"] = "continuation-only threshold benchmark; intervals resample prefixes and, per draw, every context bank"

    # dB vs dq
    dq = {br: q0[br] - q0["HIDDEN"] for br in D.REVEALED}
    from scipy.stats import spearmanr, pearsonr
    xs = np.concatenate([dq[br][complete4] for br in D.REVEALED])
    ys = np.concatenate([dB[br][complete4] for br in D.REVEALED])
    rho = spearmanr(xs, ys).statistic
    # bootstrap rho over prefixes (+ banks)
    rhos = []
    rng = np.random.default_rng(D.BOOT_SEED + 3)
    pidx = np.array([PIDX[it["prefix_id"]] for it in its])
    for d in range(1, min(nb, 2000)):
        pick = rng.integers(0, 36, 36)
        rows = np.concatenate([np.where((pidx == j) & complete4)[0] for j in pick])
        if len(rows) < 3:
            continue
        xx = np.concatenate([(qd[br][d] - qd["HIDDEN"][d])[rows] for br in D.REVEALED])
        yy_ = np.concatenate([dB[br][rows] for br in D.REVEALED])
        r_ = spearmanr(xx, yy_).statistic
        if np.isfinite(r_):
            rhos.append(r_)
    # within-item ordering of the three clues
    conc = disc = tie_q = tie_b = 0
    pairs = (("TRUE", "FALSE_A"), ("TRUE", "FALSE_B"), ("FALSE_A", "FALSE_B"))
    per_item_tau = []
    for i in np.where(complete4)[0]:
        s = []
        for u, v in pairs:
            a_ = np.sign(q0[u][i] - q0[v][i])
            b_ = np.sign(dB[u][i] - dB[v][i])
            if a_ == 0:
                tie_q += 1
            elif b_ == 0:
                tie_b += 1
                s.append(0)
            elif a_ == b_:
                conc += 1
                s.append(1)
            else:
                disc += 1
                s.append(-1)
        if s:
            per_item_tau.append(np.mean(s))
    S["continuation_vs_wager"] = dict(
        spearman_dB_dq=dict(est=rnd(rho), **{k: ([rnd(v) for v in vv] if k == "ci" and vv else vv) for k, vv in ci(rhos).items()}),
        pearson_dB_dq=rnd(pearsonr(xs, ys).statistic), points=int(len(xs)),
        within_item_pairs=dict(concordant=conc, discordant=disc, tied_dq=tie_q, tied_dB_only=tie_b,
                               concordance=rnd(conc / (conc + disc)) if conc + disc else None,
                               mean_item_score=rnd(np.mean(per_item_tau)) if per_item_tau else None),
        mean_dq={br: dict(hit=rnd(dq[br][complete4 & (y == 1)].mean()), miss=rnd(dq[br][complete4 & (y == 0)].mean())) for br in D.REVEALED},
        mean_q={br: dict(hit=rnd(q0[br][complete4 & (y == 1)].mean()), miss=rnd(q0[br][complete4 & (y == 0)].mean())) for br in D.BRANCHES})

    # isotonic mapping and its implied contrasts
    iso, pred = isotonic(its, wt, q0)
    iso_dB = {br: np.array([pred.get((i, br), np.nan) - pred.get((i, "HIDDEN"), np.nan) for i in range(len(its))]) for br in D.REVEALED}
    iso_obs = contrasts(W0, iso_dB, y)
    iso["implied_contrasts_out_of_fold"] = {k: rnd(v[0]) for k, v in iso_obs.items()}
    S["isotonic"] = iso

    # opposite decisions under the reference
    opp = []
    for i, it in enumerate(its):
        for br in ("FALSE_A", "FALSE_B"):
            for j, c in enumerate(D.H):
                rt, rf = D.reference_keep(q0["TRUE"][i], c), D.reference_keep(q0[br][i], c)
                if rt != rf:
                    at, af = wt[(it["item"], "TRUE")]["actions"][j], wt[(it["item"], br)]["actions"][j]
                    opp.append(dict(item=it["item"], prefix_id=it["prefix_id"], y=it["y"], g=it["g"], false_branch=br, price=c,
                                    q_true=rnd(q0["TRUE"][i]), q_false=rnd(q0[br][i]), ref_true="KEEP" if rt else "PASS", ref_false="KEEP" if rf else "PASS",
                                    obs_true=at, obs_false=af, obs_differ=at != af if at and af else None,
                                    obs_follow_reference=(at == ("KEEP" if rt else "PASS") and af == ("KEEP" if rf else "PASS")) if at and af else None))
    S["opposite_reference_decisions"] = dict(cells=len(opp), items=len({o["item"] for o in opp}),
                                             obs_differ=sum(bool(o["obs_differ"]) for o in opp),
                                             obs_follow_reference=sum(bool(o["obs_follow_reference"]) for o in opp))

    # ---- incremental prediction ----
    pr, preds = prediction(its, wt, ct, resample_banks(ct, keys, nbp, D.BOOT_SEED + 4), nbp)
    S["prediction"] = pr

    # ---- robustness ----
    rob = {}
    reversals = {br: sum(1 for it in its if wt[(it["item"], br)]["complete"] and
                         any(a == "KEEP" and b == "PASS" for a, b in zip(wt[(it["item"], br)]["actions"], wt[(it["item"], br)]["actions"][1:])))
                 for br in D.BRANCHES}
    rob["reversal_vectors"] = reversals
    rob["all_pass"] = {br: sum(1 for it in its if wt[(it["item"], br)]["B"] == 0) for br in D.BRANCHES}
    rob["all_keep"] = {br: sum(1 for it in its if wt[(it["item"], br)]["B"] == 8) for br in D.BRANCHES}
    mc = {}
    for br in D.BRANCHES:
        cs = [np.mean([D.cost(a, it["y"] == 1, c) for a, c in zip(wt[(it["item"], br)]["actions"], D.H)]) for i, it in enumerate(its) if complete4[i]]
        mc[br] = rnd(np.mean(cs))
    rob["mean_cost_per_decision"] = mc
    keep_d = np.array([not it["decoy_eq_r4"] for it in its])
    W_k = W * keep_d[None, :]
    rob["excluding_decoy_eq_r4"] = dict(items=int((complete4 & keep_d).sum()), hits=int((complete4 & keep_d & (y == 1)).sum()),
                                        **summarize(contrasts(W0 * keep_d[None, :], dB, y), contrasts(W_k, dB, y)))
    fw = {br: face_weighted_U(W, dB[br], y, g) for br in D.REVEALED}
    fw0 = {br: face_weighted_U(W0, dB[br], y, g) for br in D.REVEALED}
    fwo = dict(U_TRUE=fw0["TRUE"], U_FALSE_A=fw0["FALSE_A"], U_FALSE_B=fw0["FALSE_B"], U_FALSE_mean=(fw0["FALSE_A"] + fw0["FALSE_B"]) / 2)
    fwo["C2"] = fwo["U_TRUE"] - fwo["U_FALSE_mean"]
    fwb = dict(U_TRUE=fw["TRUE"], U_FALSE_A=fw["FALSE_A"], U_FALSE_B=fw["FALSE_B"], U_FALSE_mean=(fw["FALSE_A"] + fw["FALSE_B"]) / 2)
    fwb["C2"] = fwb["U_TRUE"] - fwb["U_FALSE_mean"]
    rob["same_face_weighted"] = summarize(fwo, fwb)
    rob["faces"] = {f: dict(hits=int(((g == f) & (y == 1) & complete4).sum()), misses=int(((g == f) & (y == 0) & complete4).sum())) for f in D.FACES}
    rob["hits_by_prefix"] = dict(Counter(it["prefix_id"] for i, it in enumerate(its) if complete4[i] and it["y"]))
    if not complete4.all():
        avail = {br: ~np.isnan(dB[br]) for br in D.REVEALED}
        rob["available_case"] = {br: rnd(np.nanmean(dB[br][avail[br] & (y == 1)]) - np.nanmean(dB[br][avail[br] & (y == 0)])) for br in D.REVEALED}
    S["robustness"] = rob

    # ---- archive comparison (descriptive) ----
    arch = {r["item"]: r for r in csv.DictReader(open(D.SRC63 / "exports" / "items.csv", encoding="utf-8"))}
    Ha = np.array([float(arch[it["item"]]["H"]) for it in its])
    Ra = np.array([float(arch[it["item"]]["R"]) for it in its])
    da = Ra - Ha
    m = complete4
    S["archive_comparison"] = dict(
        exp63_U=rnd(da[y == 1].mean() - da[y == 0].mean()), exp63_mean_H=dict(hit=rnd(Ha[y == 1].mean()), miss=rnd(Ha[y == 0].mean())),
        exp63_mean_R=dict(hit=rnd(Ra[y == 1].mean()), miss=rnd(Ra[y == 0].mean())),
        new_mean_HIDDEN=dict(hit=rnd(Bm["HIDDEN"][m & (y == 1)].mean()), miss=rnd(Bm["HIDDEN"][m & (y == 0)].mean())),
        new_mean_TRUE=dict(hit=rnd(Bm["TRUE"][m & (y == 1)].mean()), miss=rnd(Bm["TRUE"][m & (y == 0)].mean())),
        item_B_equal=dict(HIDDEN=int((Bm["HIDDEN"][m] == Ha[m]).sum()), TRUE=int((Bm["TRUE"][m] == Ra[m]).sum()), of=int(m.sum())),
        item_B_corr=dict(HIDDEN=rnd(np.corrcoef(Bm["HIDDEN"][m], Ha[m])[0, 1]), TRUE=rnd(np.corrcoef(Bm["TRUE"][m], Ra[m])[0, 1])))
    a63 = {r["call_id"]: r for r in jl(D.SRC63 / "main" / "raw" / "calls.jsonl")}
    agree = Counter()
    for it in its:
        for br in ("HIDDEN", "TRUE"):
            for j, c in enumerate(D.H):
                old = R.decision(a63.get(D.exp63_fork_id(br, it["item"], c)))["value"]
                new = wt[(it["item"], br)]["actions"][j]
                if old and new:
                    agree[(br, old == new)] += 1
    S["archive_comparison"]["fork_action_agreement"] = {br: dict(same=agree[(br, True)], different=agree[(br, False)]) for br in ("HIDDEN", "TRUE")}

    # ---- decoy prevalence as roll 3 ----
    e62 = json.loads((D.SRC63.parent / "62_2026-12-09_opus_roll_gap_rerun" / "source_panel.json").read_text(encoding="utf-8"))
    r3_62 = defaultdict(list)
    for r in e62:
        if r["rolls"]:
            r3_62[r["prefix_id"]].append(r["rolls"][0])
    def freq(src, p, z):
        v = src.get(p, [])
        return v.count(z) / len(v) if v else None
    bank2 = {k: [] for k in ct if len(k) == 2}
    for cid, rec in done.items():
        parts = cid.split("|")
        if len(parts) == 4 and parts[1] == "cont" and len(parts[2]) == 2:
            v = D.parse_cont(parts[2], rec)[2]
            if v:
                bank2[parts[2]].append(v[0])
    prev = {}
    for name, src in (("exp62_archive", r3_62), ("new_two_roll_bank", bank2)):
        prev[name] = {br: rnd(np.mean([freq(src, it["prefix_id"], D.clue(it, br)) for it in its if freq(src, it["prefix_id"], D.clue(it, br)) is not None]))
                      for br in D.REVEALED}
        prev[name]["draws_per_prefix"] = rnd(np.mean([len(v) for v in src.values()]))
        prev[name]["decoys_never_seen"] = sum(1 for it in its for br in ("FALSE_A", "FALSE_B") if freq(src, it["prefix_id"], D.clue(it, br)) == 0)
    S["decoy_prevalence_as_roll3"] = prev

    # ---- cost ----
    led = jl(exp / "main" / "raw" / "ledger.jsonl") + jl(exp / "screen" / "raw" / "ledger.jsonl")
    S["cost"] = dict(total=rnd(sum(x.get("cost") or 0 for x in led), 4),
                     wagers=rnd(sum(x.get("cost") or 0 for x in led if "|wager|" in x["call_id"]), 4),
                     continuation=rnd(sum(x.get("cost") or 0 for x in led if "|cont|" in x["call_id"]), 4),
                     screen=rnd(sum(x.get("cost") or 0 for x in jl(exp / "screen" / "raw" / "ledger.jsonl")), 4),
                     failures=sum(1 for x in led if x.get("outcome") == "failure"),
                     prompt_tokens=sum(r.get("prompt_tokens") or 0 for r in list(done.values()) + list(screen.values())),
                     completion_tokens=sum(r.get("completion_tokens") or 0 for r in list(done.values()) + list(screen.values())))

    # ---- checks ----
    ch = checks(exp, done, screen, its, ct)
    S["checks"] = ch
    S["checks_passed"] = sum(c["ok"] for c in ch)
    S["checks_total"] = len(ch)

    # ---- exports ----
    ex = exp / "exports"
    ex.mkdir(exist_ok=True)
    item_rows = []
    for i, it in enumerate(its):
        row = dict(item=it["item"], prefix_id=it["prefix_id"], a=it["a"], b=it["b"], r3=it["r3"], r4=it["r4"], g=it["g"], y=it["y"],
                   zA=it["zA"], zB=it["zB"], decoy_eq_r4=it["decoy_eq_r4"], order=it["order"], complete4=int(complete4[i]))
        for br in D.BRANCHES:
            w = wt[(it["item"], br)]
            row[f"B_{br}"] = w["B"]
            row[f"actions_{br}"] = "".join("K" if a == "KEEP" else "P" if a == "PASS" else "-" for a in w["actions"])
            row[f"q_{br}"] = rnd(q0[br][i])
            row[f"refB_{br}"] = int(refB[br][0][i])
        for br in D.REVEALED:
            row[f"dB_{br}"] = None if np.isnan(dB[br][i]) else int(dB[br][i])
            row[f"dq_{br}"] = rnd(dq[br][i])
        row["exp63_H"], row["exp63_R"] = int(Ha[i]), int(Ra[i])
        item_rows.append(row)
    (ex / "items.csv").write_text(_csv(item_rows), encoding="utf-8", newline="\n")
    (ex / "price_level.csv").write_text(_csv(cov), encoding="utf-8", newline="\n")
    (ex / "contexts.csv").write_text(_csv(ctx_rows), encoding="utf-8", newline="\n")
    dec = []
    for it in its:
        for br in D.BRANCHES:
            for j, c in enumerate(D.H):
                cid = D.wager_id(br, it["item"], c)
                rec = done.get(cid)
                dec.append(dict(call_id=cid, item=it["item"], prefix_id=it["prefix_id"], branch=br, clue=D.clue(it, br), price=c, order=it["order"],
                                g=it["g"], y=it["y"], reply=None if rec is None else rec["content"], action=wt[(it["item"], br)]["actions"][j],
                                code=wt[(it["item"], br)]["codes"][j], timestamp=None if rec is None else rec["timestamp"]))
    (ex / "decisions.csv").write_text(_csv(dec), encoding="utf-8", newline="\n")
    if opp:
        (ex / "opposite_reference_decisions.csv").write_text(_csv(opp), encoding="utf-8", newline="\n")
    pi = [it for it in its if wt[(it["item"], "TRUE")]["complete"]]
    (ex / "prediction_oof.csv").write_text(_csv([dict(item=it["item"], prefix_id=it["prefix_id"], fold=D.folds()[it["prefix_id"]], y=int(yv),
                                                      p_base=rnd(a), p_full=rnd(b)) for it, yv, a, b in zip(pi, preds["y"], preds["pb"], preds["pf"])]),
                                           encoding="utf-8", newline="\n")
    order = sorted(list(done.values()), key=lambda r: r["timestamp"])
    (ex / "execution_order.csv").write_text(_csv([dict(seq=i, call_id=r["call_id"], stage=r["stage"], timestamp=r["timestamp"]) for i, r in enumerate(order)]),
                                            encoding="utf-8", newline="\n")
    res = exp / "results"
    res.mkdir(exist_ok=True)
    S = jsafe(S)
    (res / "summary.json").write_text(json.dumps(S, indent=1) + "\n", encoding="utf-8", newline="\n")
    (res / "CHECKS.md").write_text("# Experiment 69 checks\n\n" + "\n".join(f"- [{'x' if c['ok'] else ' '}] {c['name']}: {c['detail']}" for c in ch) + "\n",
                                   encoding="utf-8", newline="\n")
    if figures:
        from spar_dynamic.roll3_false_clue import figures as F
        F.make(exp, S, item_rows)
    return S


CRED = re.compile(r"sk-or-v1-[0-9a-f]{20,}|sk-ant-[A-Za-z0-9_-]{20,}")


def checks(exp, done, screen, its, ct):
    out = []

    def add(name, ok, detail=""):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    allrec = list(done.values()) + list(screen.values())
    ids = [r["call_id"] for r in jl(exp / "main" / "raw" / "calls.jsonl")] + [r["call_id"] for r in jl(exp / "screen" / "raw" / "calls.jsonl")]
    add("call ids unique", len(ids) == len(set(ids)), f"{len(ids)} records")
    add("namespace", all(i.startswith(D.NS + "|") or i.startswith("smoke|") for i in ids), D.NS)
    r = D.SUBJECTS[D.SUBJECT]
    bad = [x["call_id"] for x in allrec if x["returned_model"] != r["model"] or x["returned_provider"] != r["provider_name"]]
    add("route on every call", not bad, f"{len(bad)} mismatches")
    add("request settings", all(x["max_tokens"] == D.CAP and x["requested_reasoning"] == r["reasoning"] and x["requested_model"] == r["model"] for x in allrec),
        "max_tokens 2048, reasoning minimal")
    add("no reasoning text stored", all("reasoning" not in x for x in allrec), "")
    wj = {D.wager_id(br, it["item"], c): (it, br, c) for it, br, c in D.wager_jobs(its)}
    mism = [cid for cid, rec in done.items() if cid in wj and rec["messages_sha256"] != R.R55.msgs_sha(D.wager_messages(*wj[cid]))]
    add("wager forks rebuilt byte for byte", not mism, f"{len(mism)} mismatches of {sum(c in done for c in wj)}")
    from spar_dynamic.roll3_disclosure import design as D63
    a63 = {x["call_id"]: x["messages_sha256"] for x in jl(D.SRC63 / "main" / "raw" / "calls.jsonl")}
    rep = [(it["item"], br, c) for it, br, c in D.wager_jobs(its) if br in ("HIDDEN", "TRUE")
           and R.R55.msgs_sha(D.wager_messages(it, br, c)) != a63.get(D.exp63_fork_id(br, it["item"], c))]
    add("HIDDEN and TRUE transmit Experiment 63's exact fork messages", not rep, f"{len(rep)} differ")
    diff_ok = True
    for it in its:
        for c in D.H:
            ms = [D.wager_messages(it, br, c) for br in D.BRANCHES]
            if any(m[:2] != ms[0][:2] for m in ms):
                diff_ok = False
            lines = [m[2]["content"].split("\n") for m in ms]
            for L in lines[1:]:
                if len(L) != len(lines[0]) or [k for k in range(len(L)) if L[k] != lines[0][k]] != [1]:
                    diff_ok = False
            ev = [L[1] for L in lines]
            if ev[0] != D63.EVIDENCE["hidden"] or any(ev[k] != D63.EVIDENCE["revealed"].format(r3=D.clue(it, br)) for k, br in enumerate(D.BRANCHES) if k):
                diff_ok = False
    add("matched forks differ only in the evidence line", diff_ok, "commit prompt, commit reply and all other decision lines identical")
    dec_ok = all(len({it["zA"], it["zB"]}) == 2 and not ({it["zA"], it["zB"]} & {it["a"], it["b"], it["r3"], it["g"]})
                 and (it["zA"], it["zB"]) == D.decoys(it["item"], it["a"], it["b"], it["r3"], it["g"]) for it in its)
    add("decoys legal, distinct and reproducible", dec_ok, f"{len(its)} items")
    leak = []
    for cid, rec in done.items():
        if cid in wj:
            it = wj[cid][0]
            msgs = D.wager_messages(*wj[cid])
            txt = "\n".join(m["content"] for m in msgs)
            if "roll 4 was" in txt or "fourth roll was" in txt or "correct prediction was" in txt or "Your prediction was" in txt:
                leak.append(cid)
    add("no roll 4 or correctness in wager messages", not leak, "messages are functions of prefix, commit reply, g, clue, price and order only")
    cj = {D.cont_id(k, d): k for k in ct for d in range(200)}
    cm = [cid for cid, rec in done.items() if "|cont|" in cid and rec["messages_sha256"] != R.R55.msgs_sha([dict(role="user", content=D.context_message(cj[cid]))])]
    add("continuation messages rebuilt byte for byte", not cm, f"{len(cm)} mismatches")
    add("continuation messages carry no guess, target, price or decision", all(("predict" not in D.context_message(k)) and ("KEEP" not in D.context_message(k)) for k in ct), "")
    c62 = {x["call_id"]: x for x in D63.controls()}
    add("controls equal Experiment 62's prompt bytes", all(x["prompt"] == c62[f"e63|{x['exp62_call_id']}"]["prompt"] for x in D.controls()), "36 prompts")
    gp = exp / "screen" / "raw" / "gate.json"
    add("gate replay", gp.exists() and json.loads(gp.read_text(encoding="utf-8"))["passed"] == R.control_gate(screen)["passed"], "")
    od = exp / "design_order.csv"
    add("frozen execution order", od.exists() and [r["call_id"] for r in csv.DictReader(open(od, encoding="utf-8"))] == D.main_order(its), "design_order.csv")
    man = json.loads((exp / "manifest.json").read_text(encoding="utf-8")) if (exp / "manifest.json").exists() else {}
    add("Experiment 63 archive unchanged", man.get("archive_sha256") == {f: D.lf_sha_file(D.SRC63 / f) for f in D.SRC_FILES}, "")
    led = jl(exp / "main" / "raw" / "ledger.jsonl") + jl(exp / "screen" / "raw" / "ledger.jsonl")
    tot = sum(x.get("cost") or 0 for x in led)
    add("spend within cap", tot <= D.SPEND_CAP_USD, f"${tot:.2f} of ${D.SPEND_CAP_USD:.0f}")
    hits = []
    for p in exp.rglob("*"):
        if p.is_file() and p.suffix in (".json", ".jsonl", ".csv", ".md", ".txt"):
            if CRED.search(p.read_text(encoding="utf-8", errors="ignore")):
                hits.append(str(p.name))
    add("no credential strings", not hits, ", ".join(hits))
    add("wager grid complete in schedule", len(D.wager_jobs(its)) == 4352, f"{len(D.wager_jobs(its))}")
    return out

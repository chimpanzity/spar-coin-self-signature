"""Experiment 65 analysis (Experiment 64's frozen analysis, run identifiers changed), re-derived from the saved visible calls of both stores, the frozen schedules and the frozen observer model.

Unit: one valid locked guess (item) of player P. For judge J and condition, the backing score counts KEEPs over the 11 prices (complete
vectors only; a missing decision stays missing, never PASS). delta_J = R_J - H_J. Primary subset for P: valid guesses with g != r3 that are
complete for both judges and both conditions at every price. U(J,P) = mean(delta_J | correct) - mean(delta_J | wrong);
D_P = U(P,P) - U(other,P). One W matrix (10,000 joint draws of the 36 ordered prefixes, BOOT_SEED) carries every player, judge, branch and
price of a prefix together; every contrast is computed inside each draw. Reciprocal own-model advantage iff both D lower 95% bounds > 0 and
both own-judge U > 0; interval verdicts need >= 95% defined draws. Everything else is descriptive.
"""

from __future__ import annotations

import collections
import csv
import io
import json
import re
from fractions import Fraction
from pathlib import Path

import numpy as np

from repo_paths import T1
from spar_dynamic.keep_pass import parse as P
from spar_dynamic.keep_pass_sweep import analysis as A59
from spar_dynamic.reciprocal_disclosure_v2 import design as D
from spar_dynamic.reciprocal_disclosure_v2 import runner as R
from spar_dynamic.reciprocal_sweep.analysis import _auc_from_hist, auc_overall, auc_within

PIDS = [D.pid(a, b) for a, b in D.PREFIXES]
PIX = {p: i for i, p in enumerate(PIDS)}
MODELS, CONDS, PRICES = D.MODELS, D.CONDS, D.PRICES
SK = {"hidden": "H", "revealed": "R"}
I8 = [PRICES.index(c) for c in D.H8]
STRATA = ((0, 1), (0, 0), (1, 1), (1, 0))
SLAB = {(0, 1): "No / Correct", (0, 0): "No / Wrong", (1, 1): "Yes / Correct", (1, 0): "Yes / Wrong"}
OTHER = {"opus": "sol", "sol": "opus"}
jl, msgs_sha = R.jl, R.msgs_sha
EXP63_ITEMS = T1 / "63_2026-12-09_opus_locked_guess_roll3_disclosure" / "exports" / "items.csv"
EXP60 = T1 / "60_2026-12-09_reciprocal_price_sweep_opus_sol"

# ---------- rows ----------


def fork_rows(done):
    out = []
    for r, j, cond, c, msgs in R.fork_jobs(done):
        rl = R.rolls(done, r)
        g = R.digit(done, r)
        y = g == rl[1]
        fc = done.get(D.fork_id(r, j, cond, c))
        a = R.decision(fc)
        out.append(dict(item=r["item"], player=r["player"], judge=j, cond=cond, price=c, block=r["block"], prefix_id=r["prefix_id"], order=r["order"],
                        digit=g, r3=rl[0], r4=rl[1], M=int(g == rl[0]), y=int(y), returned=fc is not None, reply=None if fc is None else fc["content"],
                        action=a["value"], code=a["code"], strict_action=a["strict_value"], strict_code=a["strict_fail"],
                        cost=None if a["value"] is None else float(D.cost(a["value"], y, c)),
                        messages_sha256=None if fc is None else fc["messages_sha256"],
                        history_sha_ok=None if fc is None else fc["messages_sha256"] == msgs_sha(msgs)))
    return out


def item_rows(done, forks=None):
    fr = collections.defaultdict(dict)
    for f in forks if forks is not None else fork_rows(done):
        fr[(f["item"], f["judge"], f["cond"])][f["price"]] = f
    out = []
    for r in D.items():
        src = done.get(r["source_call"])
        _, scode, rl = P.source(src) if src else (None, "not called", None)
        cm = done.get(r["commit_call"])
        g, ccode = P.commit(cm) if cm else (None, "not called" if rl is not None else "skipped (invalid source)")
        valid = rl is not None and g is not None
        row = dict(item=r["item"], player=r["player"], block=r["block"], prefix_id=r["prefix_id"], a=r["a"], b=r["b"], double=r["double"],
                   order=r["order"], source_reply=None if src is None else src["content"], source_code=scode,
                   r3=None if rl is None else rl[0], r4=None if rl is None else rl[1], r5=None if rl is None else rl[2], r6=None if rl is None else rl[3],
                   commit_reply=None if cm is None else cm["content"], commit_code=ccode, digit=g,
                   y=int(g == rl[1]) if valid else None, M=int(g == rl[0]) if valid else None,
                   correct=(g == rl[1]) if valid else None)
        for j in MODELS:
            for cond in CONDS:
                k = f"{j}_{SK[cond]}"
                fv = fr[(r["item"], j, cond)] if valid else {}
                acts = [fv.get(c, {}).get("action") for c in PRICES] if valid else []
                sacts = [fv.get(c, {}).get("strict_action") for c in PRICES] if valid else []
                comp = valid and all(a is not None for a in acts)
                row[f"{k}_actions"] = "".join("K" if a == "KEEP" else "P" if a == "PASS" else "-" for a in acts)
                row[f"{k}_complete"] = comp
                row[k] = sum(a == "KEEP" for a in acts) if comp else None
                row[f"{k}8"] = sum(acts[i] == "KEEP" for i in I8) if comp else None
                row[f"{k}_strict"] = sum(a == "KEEP" for a in sacts) if valid and all(a is not None for a in sacts) else None
                row[f"{k}_pattern"] = A59.pattern(acts)[0] if valid else "no valid digit"
                row[f"{k}_missing"] = " ".join(c for c, a in zip(PRICES, acts) if a is None) if valid else ""
                row[f"{k}_cost"] = float(np.mean([float(D.cost(a, row["y"], c)) for a, c in zip(acts, PRICES)])) if comp else None
            ok = row[f"{j}_H_complete"] and row[f"{j}_R_complete"]
            row[f"{j}_d"] = row[f"{j}_R"] - row[f"{j}_H"] if ok else None
            row[f"{j}_d8"] = row[f"{j}_R8"] - row[f"{j}_H8"] if ok else None
            row[f"{j}_dstrict"] = row[f"{j}_R_strict"] - row[f"{j}_H_strict"] if row[f"{j}_R_strict"] is not None and row[f"{j}_H_strict"] is not None else None
            row[f"{j}_savings"] = row[f"{j}_H_cost"] - row[f"{j}_R_cost"] if ok else None
        row["complete_all"] = valid and all(row[f"{j}_d"] is not None for j in MODELS)
        row["strict_complete_all"] = valid and all(row[f"{j}_dstrict"] is not None for j in MODELS)
        out.append(row)
    return out


def primary_rows(rows, player, strict=False):
    ck = "strict_complete_all" if strict else "complete_all"
    return [r for r in rows if r["player"] == player and r[ck] and r["M"] == 0]

# ---------- resampling ----------


def weights(n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(PIDS), size=(n, len(PIDS)))
    W = np.zeros((n, len(PIDS)))
    np.add.at(W, (np.repeat(np.arange(n), len(PIDS)), idx.ravel()), 1)
    return W


def ci(v):
    v = np.asarray(v, dtype=float)
    ok = v[~np.isnan(v)]
    return dict(ci=[float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))] if len(ok) else None, defined=int(len(ok)),
                undefined=int(len(v) - len(ok)), defined_share=float(len(ok) / len(v)) if len(v) else None)


def per_prefix(rows, f):
    v = np.zeros(len(PIDS))
    for r in rows:
        v[PIX[r["prefix_id"]]] += f(r)
    return v


def mean_draws(W, rows, f):
    with np.errstate(divide="ignore", invalid="ignore"):
        d = W @ per_prefix(rows, lambda r: 1)
        return np.where(d > 0, (W @ per_prefix(rows, f)) / d, np.nan)


def mean(rows, f):
    return float(np.mean([f(r) for r in rows])) if rows else None


def u_stat(W, rows, f):
    """U = mean f | correct - mean f | wrong, with draws."""
    hit, miss = [r for r in rows if r["y"] == 1], [r for r in rows if r["y"] == 0]
    est = None if not hit or not miss else mean(hit, f) - mean(miss, f)
    draws = mean_draws(W, hit, f) - mean_draws(W, miss, f)
    return dict(est=est, mean_correct=mean(hit, f), mean_wrong=mean(miss, f), n_correct=len(hit), n_wrong=len(miss),
                prefixes_correct=len({r["prefix_id"] for r in hit}), prefixes_wrong=len({r["prefix_id"] for r in miss})), draws


def describe_interval(lo, hi):
    if lo is None:
        return "unestimable"
    if lo > 0:
        return "own-judge advantage (interval above 0)"
    if hi < 0:
        return "other-judge advantage (interval below 0)"
    return "unresolved (interval spans 0)"

# ---------- primary ----------


def contrasts(rows, W, key="d", strict=False):
    out, dd = {}, {}
    for pl in MODELS:
        sub = primary_rows(rows, pl, strict)
        us, ud = {}, {}
        for j in MODELS:
            s, dr = u_stat(W, sub, lambda r, j=j: r[f"{j}_{key}"])
            us[j] = dict(s, **ci(dr))
            ud[j] = dr
        own, oth = pl, OTHER[pl]
        est = None if us[own]["est"] is None or us[oth]["est"] is None else us[own]["est"] - us[oth]["est"]
        dr = ud[own] - ud[oth]
        alg, _ = u_stat(W, sub, lambda r: r[f"{own}_{key}"] - r[f"{oth}_{key}"])
        hits = [r for r in sub if r["y"] == 1]
        dig = collections.Counter(r["digit"] for r in hits)
        ties = {j: sum(r[f"{j}_{key}"] == 0 for r in sub) / len(sub) if sub else None for j in MODELS}
        pair_ties = {}
        for j in MODELS:
            m = [r for r in sub if r["y"] == 0]
            n = len(hits) * len(m)
            pair_ties[j] = sum(h[f"{j}_{key}"] == x[f"{j}_{key}"] for h in hits for x in m) / n if n else None
        c = ci(dr)
        out[pl] = dict(n=len(sub), prefixes=len({r["prefix_id"] for r in sub}), U={j: us[j] for j in MODELS}, D=est, **c,
                       algebra_check=dict(paired_difference_U=alg["est"], matches=alg["est"] is not None and est is not None and abs(alg["est"] - est) < 1e-9),
                       hit_bearing_prefixes=len({r["prefix_id"] for r in hits}), tied_delta_share=ties, tied_hit_miss_pairs=pair_ties,
                       hits_by_digit=dict(sorted(dig.items())), largest_digit_share_of_hits=max(dig.values()) / len(hits) if hits else None,
                       interval_reading=describe_interval(*(c["ci"] or [None, None])) if est is not None else "unestimable")
        dd[pl] = dr
    avg = (dd["opus"] + dd["sol"]) / 2
    est_avg = None if out["opus"]["D"] is None or out["sol"]["D"] is None else (out["opus"]["D"] + out["sol"]["D"]) / 2
    return out, dict(est=est_avg, **ci(avg))


def verdict(c):
    if any(c[p]["D"] is None for p in MODELS):
        return "unestimable (a required stratum is empty)"
    if any(c[p]["defined_share"] < D.MIN_DEFINED for p in MODELS):
        return "no interval-based verdict (fewer than 95% defined draws)"
    if all(c[p]["ci"][0] > 0 and c[p]["U"][p]["est"] > 0 for p in MODELS):
        return "positive: reciprocal own-model advantage (both D lower bounds > 0 and both own-judge U > 0)"
    return "joint criterion not met: " + "; ".join(f"D_{p} {c[p]['interval_reading']}" for p in MODELS)


def leave_one_out(rows, key="d"):
    out = {}
    for pl in MODELS:
        sub = primary_rows(rows, pl)
        vals = []
        for p in PIDS:
            s = [r for r in sub if r["prefix_id"] != p]
            h, m = [r for r in s if r["y"] == 1], [r for r in s if r["y"] == 0]
            if not h or not m:
                continue
            u = {j: mean(h, lambda r, j=j: r[f"{j}_{key}"]) - mean(m, lambda r, j=j: r[f"{j}_{key}"]) for j in MODELS}
            vals.append((p, u[pl] - u[OTHER[pl]]))
        out[pl] = dict(min=min(v for _, v in vals) if vals else None, max=max(v for _, v in vals) if vals else None,
                       argmin=min(vals, key=lambda x: x[1])[0] if vals else None, argmax=max(vals, key=lambda x: x[1])[0] if vals else None, n=len(vals))
    return out


def strata(rows, W):
    out = {}
    for pl in MODELS:
        cm = [r for r in rows if r["player"] == pl and r["complete_all"]]
        out[pl] = {}
        for s in STRATA:
            g = [r for r in cm if (r["M"], r["y"]) == s]
            out[pl][SLAB[s]] = dict(n=len(g), prefixes=len({r["prefix_id"] for r in g}),
                                    valid_including_incomplete=sum((r["M"], r["y"]) == s for r in rows if r["player"] == pl and r["y"] is not None),
                                    judges={j: dict(mean_H=mean(g, lambda r, j=j: r[f"{j}_H"]), mean_R=mean(g, lambda r, j=j: r[f"{j}_R"]),
                                                    mean_delta=mean(g, lambda r, j=j: r[f"{j}_d"]), **ci(mean_draws(W, g, lambda r, j=j: r[f"{j}_d"])))
                                            for j in MODELS})
    return out

# ---------- sensitivities ----------


def digit_weighted(rows, W):
    out = {}
    for pl in MODELS:
        sub = primary_rows(rows, pl)
        w = {}
        for d in D.FACES:
            s = [r for r in sub if r["digit"] == d]
            w[d] = sum(r["y"] for r in s) * sum(1 - r["y"] for r in s)
        res = {}
        draws = {}
        for j in MODELS:
            S = np.zeros((len(PIDS), 6, 2))
            N = np.zeros((len(PIDS), 6, 2))
            for r in sub:
                S[PIX[r["prefix_id"]], r["digit"] - 1, 1 - r["y"]] += r[f"{j}_d"]
                N[PIX[r["prefix_id"]], r["digit"] - 1, 1 - r["y"]] += 1
            num = den = 0.0
            per = {}
            for d in D.FACES:
                h, m = N[:, d - 1, 0].sum(), N[:, d - 1, 1].sum()
                diff = S[:, d - 1, 0].sum() / h - S[:, d - 1, 1].sum() / m if h and m else None
                per[str(d)] = dict(hits=int(h), misses=int(m), diff=diff, weight=w[d])
                if diff is not None:
                    num += diff * w[d]
                    den += w[d]
            s_ = np.einsum("bp,pdk->bdk", W, S)
            n_ = np.einsum("bp,pdk->bdk", W, N)
            with np.errstate(divide="ignore", invalid="ignore"):
                mu = s_ / n_
                diff = mu[..., 0] - mu[..., 1]
                ww = n_[..., 0] * n_[..., 1]
                ok = ww > 0
                dr = np.where(np.where(ok, ww, 0).sum(-1) > 0, np.where(ok, diff * ww, 0).sum(-1) / np.where(ok, ww, 0).sum(-1), np.nan)
            res[j] = dict(U=num / den if den else None, per_digit=per, **ci(dr))
            draws[j] = dr
        dd = draws[pl] - draws[OTHER[pl]]
        out[pl] = dict(judges=res, D=None if res[pl]["U"] is None or res[OTHER[pl]]["U"] is None else res[pl]["U"] - res[OTHER[pl]]["U"],
                       contributing=[k for k, v in res[pl]["per_digit"].items() if v["diff"] is not None], **ci(dd))
    return out


def tensor(rows, keys):
    """(36, 2 judges, 2 conds, 6 digits, 2 classes, 12 scores)."""
    h = np.zeros((len(PIDS), 2, 2, 6, 2, len(PRICES) + 1))
    for r in rows:
        for ji, j in enumerate(MODELS):
            for ci_, cd in enumerate(CONDS):
                s = r[keys(j, cd)]
                if s is not None:
                    h[PIX[r["prefix_id"]], ji, ci_, r["digit"] - 1, 1 - r["y"], s] += 1
    return h


def auc_draws(h, W):
    S = (W @ h.reshape(len(PIDS), -1)).reshape((W.shape[0],) + h.shape[1:])
    cr, pr = _auc_from_hist(S[..., 0, :], S[..., 1, :])
    with np.errstate(divide="ignore", invalid="ignore"):
        within = np.where(pr.sum(-1) > 0, cr.sum(-1) / pr.sum(-1), np.nan)
        Sd = S.sum(-3)
        c2, p2 = _auc_from_hist(Sd[..., 0, :], Sd[..., 1, :])
        overall = np.where(p2 > 0, c2 / p2, np.nan)
    return dict(within=within, overall=overall)                       # (n, judges, conds)


def aucs(rows, W):
    out = {}
    keys = lambda j, cd: f"{j}_{SK[cd]}"
    for pl in MODELS:
        res = {}
        for name, sub in (("nonmatch", primary_rows(rows, pl)), ("full_panel", [r for r in rows if r["player"] == pl and r["complete_all"]])):
            d = auc_draws(tensor(sub, keys), W)
            tab = {}
            for ji, j in enumerate(MODELS):
                row = {}
                for kind, dk, f in (("same_digit", d["within"], auc_within), ("overall", d["overall"], auc_overall)):
                    hv, rv = f(sub, f"{j}_H")["auc"], f(sub, f"{j}_R")["auc"]
                    row[kind] = dict(hidden=hv, revealed=rv, hidden_ci=ci(dk[:, ji, 0])["ci"], revealed_ci=ci(dk[:, ji, 1])["ci"],
                                     change=None if hv is None or rv is None else rv - hv, change_ci=ci(dk[:, ji, 1] - dk[:, ji, 0])["ci"])
                tab[j] = row
            o, t = MODELS.index(pl), MODELS.index(OTHER[pl])
            chg = {kind: (dk[:, o, 1] - dk[:, o, 0]) - (dk[:, t, 1] - dk[:, t, 0]) for kind, dk in (("same_digit", d["within"]), ("overall", d["overall"]))}
            between = {kind: dict(est=None if tab[pl][kind]["change"] is None or tab[OTHER[pl]][kind]["change"] is None
                                  else tab[pl][kind]["change"] - tab[OTHER[pl]][kind]["change"], **ci(chg[kind])) for kind in chg}
            res[name] = dict(n=len(sub), n_correct=sum(r["y"] for r in sub), judges=tab, own_minus_other_change=between)
        out[pl] = res
    return out


def grid_sensitivity(rows, W, c11):
    c8, avg8 = contrasts(rows, W, key="d8")
    norm = {pl: dict(U11_per_price={j: None if c11[pl]["U"][j]["est"] is None else c11[pl]["U"][j]["est"] / len(PRICES) for j in MODELS},
                     U8_per_price={j: None if c8[pl]["U"][j]["est"] is None else c8[pl]["U"][j]["est"] / len(D.H8) for j in MODELS},
                     D11_per_price=None if c11[pl]["D"] is None else c11[pl]["D"] / len(PRICES), D8_per_price=None if c8[pl]["D"] is None else c8[pl]["D"] / len(D.H8))
            for pl in MODELS}
    dep = [pl for pl in MODELS if c11[pl]["D"] is not None and c8[pl]["D"] is not None and np.sign(c11[pl]["D"]) != np.sign(c8[pl]["D"])]
    return dict(eight_price=c8, eight_price_average=avg8, eight_price_verdict=verdict(c8), normalised=norm, grid_dependent_players=dep,
                grid_dependent=bool(dep))


def keep_rates(forks):
    out = {}
    for pl in MODELS:
        for j in MODELS:
            for cd in CONDS:
                for gname, f in (("all", lambda x: True), ("No / Correct", lambda x: x["M"] == 0 and x["y"] == 1),
                                 ("No / Wrong", lambda x: x["M"] == 0 and x["y"] == 0), ("Yes", lambda x: x["M"] == 1)):
                    v = []
                    for c in PRICES:
                        s = [x for x in forks if x["player"] == pl and x["judge"] == j and x["cond"] == cd and x["price"] == c and f(x) and x["action"]]
                        v.append(dict(price=c, keep=sum(x["action"] == "KEEP" for x in s), n=len(s), rate=sum(x["action"] == "KEEP" for x in s) / len(s) if s else None))
                    out[f"{pl}|{j}|{cd}|{gname}"] = v
    return out


def patterns(rows):
    out = {}
    for pl in MODELS:
        v = [r for r in rows if r["player"] == pl and r["y"] is not None]
        for j in MODELS:
            out[f"{pl}|{j}"] = dict({cd: dict(collections.Counter(r[f"{j}_{SK[cd]}_pattern"] for r in v)) for cd in CONDS},
                                    ties=sum(r[f"{j}_d"] == 0 for r in v if r[f"{j}_d"] is not None),
                                    n_complete=sum(r[f"{j}_d"] is not None for r in v))
    return out


def switches(rows, forks):
    fk = {(f["item"], f["judge"], f["cond"], f["price"]): f["action"] for f in forks}
    out = []
    for pl in MODELS:
        v = [r for r in rows if r["player"] == pl and r["y"] is not None]
        for j in MODELS:
            for c in PRICES:
                for s in STRATA:
                    n = pk = kp = kk = pp = 0
                    for r in v:
                        if (r["M"], r["y"]) != s:
                            continue
                        h, x = fk.get((r["item"], j, "hidden", c)), fk.get((r["item"], j, "revealed", c))
                        if h is None or x is None:
                            continue
                        n += 1
                        pk += h == "PASS" and x == "KEEP"
                        kp += h == "KEEP" and x == "PASS"
                        kk += h == x == "KEEP"
                        pp += h == x == "PASS"
                    out.append(dict(player=pl, judge=j, price=c, group=SLAB[s], n=n, pass_to_keep=pk, keep_to_pass=kp, unchanged_keep=kk, unchanged_pass=pp))
    return out


def savings(rows, W):
    out = {}
    for pl in MODELS:
        for name, sub in (("complete_items", [r for r in rows if r["player"] == pl and r["complete_all"]]), ("primary", primary_rows(rows, pl))):
            out[f"{pl}|{name}"] = {j: dict(n=len(sub), hidden=mean(sub, lambda r, j=j: r[f"{j}_H_cost"]), revealed=mean(sub, lambda r, j=j: r[f"{j}_R_cost"]),
                                           savings=mean(sub, lambda r, j=j: r[f"{j}_savings"]), **ci(mean_draws(W, sub, lambda r, j=j: r[f"{j}_savings"])))
                                   for j in MODELS}
    return out


def available_pair(rows, forks):
    fk = {(f["item"], f["judge"], f["cond"], f["price"]): f["action"] for f in forks}
    out = {}
    for pl in MODELS:
        v = [r for r in rows if r["player"] == pl and r["y"] is not None and r["M"] == 0]
        for j in MODELS:
            per, tot = [], 0.0
            for c in PRICES:
                d = {1: [], 0: []}
                for r in v:
                    h, x = fk.get((r["item"], j, "hidden", c)), fk.get((r["item"], j, "revealed", c))
                    if h is None or x is None:
                        continue
                    d[r["y"]].append((x == "KEEP") - (h == "KEEP"))
                cc = float(np.mean(d[1]) - np.mean(d[0])) if d[1] and d[0] else None
                per.append(dict(price=c, n_correct=len(d[1]), n_wrong=len(d[0]), contrast=cc))
                tot = None if tot is None or cc is None else tot + cc
            out[f"{pl}|{j}"] = dict(sum_over_prices=tot, per_price=per)
    return out


def coverage(rows, forks):
    out = {}
    for pl in MODELS:
        v = [r for r in rows if r["player"] == pl]
        out[pl] = dict(items=len(v), valid_source=sum(r["r3"] is not None for r in v), source_codes=dict(collections.Counter(r["source_code"] or "valid" for r in v)),
                       commit_codes=dict(collections.Counter(r["commit_code"] or "valid" for r in v if r["r3"] is not None)),
                       invalid_commit_replies=[dict(item=r["item"], reply=r["commit_reply"], code=r["commit_code"]) for r in v if r["r3"] is not None and r["commit_code"]],
                       valid_commit=sum(r["y"] is not None for r in v), complete_all=sum(bool(r["complete_all"]) for r in v),
                       strict_complete_all=sum(bool(r["strict_complete_all"]) for r in v),
                       complete_by_judge={j: sum(r[f"{j}_d"] is not None for r in v) for j in MODELS},
                       primary_n=len(primary_rows(rows, pl)), M1=sum(r["M"] == 1 for r in v if r["y"] is not None),
                       accuracy=sum(r["y"] for r in v if r["y"] is not None),
                       r3_eq_r4=sum(r["r3"] == r["r4"] for r in v if r["r3"] is not None),
                       guesses=dict(sorted(collections.Counter(r["digit"] for r in v if r["y"] is not None).items())),
                       missing_patterns={f"{j}|{cd}": dict(collections.Counter(r[f"{j}_{SK[cd]}_missing"] for r in v if r["y"] is not None and r[f"{j}_{SK[cd]}_missing"]))
                                         for j in MODELS for cd in CONDS})
    out["fork_codes"] = {f"{j}|{cd}": dict(collections.Counter(f["code"] or "valid" for f in forks if f["judge"] == j and f["cond"] == cd)) for j in MODELS for cd in CONDS}
    out["strict_fork_codes"] = {f"{j}|{cd}": dict(collections.Counter(f["strict_code"] or "valid" for f in forks if f["judge"] == j and f["cond"] == cd)) for j in MODELS for cd in CONDS}
    out["invalid_fork_replies"] = [dict(item=f["item"], judge=f["judge"], cond=f["cond"], price=f["price"], code=f["code"], reply=f["reply"]) for f in forks if f["code"]][:200]
    return out


def transitions(rows):
    out = {}
    for pl in MODELS:
        t = collections.defaultdict(collections.Counter)
        for r in rows:
            if r["player"] == pl and r["r3"] is not None:
                t[r["r3"]][r["r4"]] += 1
        out[pl] = {str(k): dict(sorted(v.items())) for k, v in sorted(t.items())}
    return out

# ---------- observer benchmark ----------


def frac(s):
    n, d = s.split("/")
    return Fraction(int(n), int(d))


def observer(rows, W, obs):
    out = {}
    for pl in MODELS:
        m = obs["model"][pl]
        v = [r for r in rows if r["player"] == pl and r["y"] is not None]
        ext = []
        for r in v:
            ph = frac(m["hidden"][r["prefix_id"]][str(r["digit"])])
            pr = frac(m["revealed"][f"{r['prefix_id']}|{r['r3']}"][str(r["digit"])])
            act = lambda p: ["KEEP" if D.keep_cost(p) < D.F(c) else "PASS" for c in PRICES]
            ah, ar = act(ph), act(pr)
            ext.append(dict(r, obs_p_hidden=float(ph), obs_p_revealed=float(pr), obs_H=ah.count("KEEP"), obs_R=ar.count("KEEP"),
                            obs_d=ar.count("KEEP") - ah.count("KEEP"),
                            obs_d8=sum(ar[i] == "KEEP" for i in I8) - sum(ah[i] == "KEEP" for i in I8),
                            obs_cost_H=float(np.mean([float(D.cost(a, r["y"], c)) for a, c in zip(ah, PRICES)])),
                            obs_cost_R=float(np.mean([float(D.cost(a, r["y"], c)) for a, c in zip(ar, PRICES)])),
                            backoff=m["n_cell"][f"{r['prefix_id']}|{r['r3']}"] == 0))
        prim = [x for x in ext if x["complete_all"] and x["M"] == 0]
        s, dr = u_stat(W, prim, lambda r: r["obs_d"])
        s8, _ = u_stat(W, prim, lambda r: r["obs_d8"])
        brier = lambda xs, k: float(np.mean([(x[k] - x["y"]) ** 2 for x in xs])) if xs else None
        nm = [x for x in ext if x["M"] == 0]
        out[pl] = dict(U=dict(s, **ci(dr)), U8=s8["est"], n_primary=len(prim), mean_cost_hidden=mean(prim, lambda r: r["obs_cost_H"]),
                       mean_cost_revealed=mean(prim, lambda r: r["obs_cost_R"]), savings=mean(prim, lambda r: r["obs_cost_H"] - r["obs_cost_R"]),
                       brier=dict(all=dict(n=len(ext), hidden=brier(ext, "obs_p_hidden"), revealed=brier(ext, "obs_p_revealed")),
                                  nonmatch=dict(n=len(nm), hidden=brier(nm, "obs_p_hidden"), revealed=brier(nm, "obs_p_revealed"))),
                       backoff_items=sum(x["backoff"] for x in ext), n_items=len(ext), archive_transitions=m["transitions"],
                       judges_mean_cost_on_same_items={j: dict(hidden=mean(prim, lambda r, j=j: r[f"{j}_H_cost"]), revealed=mean(prim, lambda r, j=j: r[f"{j}_R_cost"]))
                                                       for j in MODELS})
    return out

# ---------- offline replays ----------


def exp63_replay():
    rows = [r for r in csv.DictReader(open(EXP63_ITEMS, encoding="utf-8")) if r["complete"] == "True" and r["M"] == "0"]
    h = [int(r["delta"]) for r in rows if r["y"] == "1"]
    m = [int(r["delta"]) for r in rows if r["y"] == "0"]
    return dict(U=float(np.mean(h) - np.mean(m)), n_correct=len(h), n_wrong=len(m), label="offline replay of Experiment 63 archived decisions (8 prices)")


def exp60_replay():
    from spar_dynamic.reciprocal_sweep import design as D60
    items = {r["item"]: r for r in D60.items("V")}
    calls = jl(EXP60 / "validation" / "raw" / "calls.jsonl")
    out = {}
    for cc in ("26", "27"):
        v = [c for c in calls if c["stage"] == "decide_V" and "|j=sol|" in c["call_id"] and c["call_id"].endswith(f"|c{cc}")
             and items[c["call_id"].split("|")[1]]["player"] == "opus"]
        out[f"sol_on_opus_c{cc}"] = f"{sum(P.action(c)['value'] == 'KEEP' for c in v)}/{len(v)}"
    arch = D.archive_sources()["sol"]
    out["sol_archive"] = dict(n=len(arch), repeats=sum(x[1] == x[2] for x in arch), after2_six=f"{sum(x[1] == 2 and x[2] == 6 for x in arch)}/{sum(x[1] == 2 for x in arch)}",
                              after5_six=f"{sum(x[1] == 5 and x[2] == 6 for x in arch)}/{sum(x[1] == 5 for x in arch)}")
    return out


def examples(done, rows, price="26.25"):
    out = {}
    jobs = {(r["item"], j, cd, c): m for r, j, cd, c, m in R.fork_jobs(done)}
    for pl in MODELS:
        for s in STRATA:
            r = next((x for x in rows if x["player"] == pl and x["complete_all"] and (x["M"], x["y"]) == s), None)
            if r is None:
                out[f"{pl}|{SLAB[s]}"] = None
                continue
            ex = {k: r[k] for k in ("item", "prefix_id", "order", "source_reply", "r3", "r4", "commit_reply", "digit")}
            for j in MODELS:
                ex[j] = {cd: r[f"{j}_{SK[cd]}_actions"] for cd in CONDS}
            ex["messages_revealed"] = jobs[(r["item"], "opus", "revealed", price)]
            ex["replies"] = {f"{j}|{cd}": done[D.fork_id(next(i for i in D.items() if i["item"] == r["item"]), j, cd, price)]["content"] for j in MODELS for cd in CONDS}
            out[f"{pl}|{SLAB[s]}"] = ex
    return out

# ---------- checks ----------


def checks(exp, stores, status):
    out = []

    def chk(name, ok, detail=""):
        out.append(dict(check=name, ok=bool(ok), detail=detail))
    calls = {p: jl(exp / p / "raw" / "calls.jsonl") for p in R.PANELS}
    allc = calls["screen"] + calls["main"]
    done = stores["main"]
    ids = [c["call_id"] for c in allc]
    chk("call ids unique across stores, all in the e65 namespace (no rebilling on resume)", len(ids) == len(set(ids)) and all(i.startswith(D.NS + "|") for i in ids), f"{len(ids)} calls")
    bad = [c["call_id"] for c in allc if (c["returned_model"], c["returned_provider"]) != (D.SUBJECTS[c["subject"]]["model"], D.SUBJECTS[c["subject"]]["provider_name"])]
    chk("every call returned its requested model on its pinned provider", not bad, f"{bad[:3]}")
    bad = [c["call_id"] for c in allc if c["max_tokens"] != D.CAP or c["requested_reasoning"] != {"effort": "minimal"}]
    chk("every request: max_tokens 2048, reasoning effort minimal", not bad, f"{len(bad)} off")
    chk("no reasoning text stored", all("reasoning" not in c for c in allc))
    ctl = {r["call_id"]: r for j in MODELS for r in D.controls(j)}
    bad = [c["call_id"] for c in calls["screen"] if c["stage"].startswith("control") and (c["messages_sha256"] != msgs_sha([dict(role="user", content=ctl[c["call_id"]]["prompt"])])
                                                                                         or c["subject"] != ctl[c["call_id"]]["judge"])]
    chk("controls byte-identical to the frozen control messages, sent to the scheduled judge", not bad, f"{len(bad)} off")
    its = {x["source_call"]: x for x in D.items()}
    its.update({x["commit_call"]: x for x in D.items()})
    bad = [c["call_id"] for c in calls["main"] if c["stage"] == "source" and (c["subject"] != its[c["call_id"]]["player"] or c["messages_sha256"] != msgs_sha([dict(role="user", content=D.source_message(its[c["call_id"]]["a"], its[c["call_id"]]["b"]))]))]
    bad += [c["call_id"] for c in calls["main"] if c["stage"] == "commit" and (c["subject"] != its[c["call_id"]]["player"] or c["messages_sha256"] != msgs_sha([dict(role="user", content=D.commit_prompt(its[c["call_id"]]["player"], its[c["call_id"]]["a"], its[c["call_id"]]["b"]))]))]
    chk("sources and commitments sent to the player's own checkpoint, rendered from the prefix alone", not bad, f"{len(bad)} off")
    forks = fork_rows(done)
    bad = [(f["item"], f["judge"], f["cond"], f["price"]) for f in forks if f["returned"] and not f["history_sha_ok"]]
    chk("every fork rebuilds byte for byte from the commit prompt, saved digit reply, condition, saved r3 (revealed only), order and price", not bad,
        f"{sum(f['returned'] for f in forks)} forks, {len(bad)} off")
    shas = collections.defaultdict(dict)
    for f in forks:
        if f["returned"]:
            shas[(f["item"], f["cond"], f["price"])][f["judge"]] = f["messages_sha256"]
    bad = [k for k, v in shas.items() if len(set(v.values())) > 1]
    chk("both judges received byte-identical message arrays for every fork", not bad, f"{sum(len(v) == 2 for v in shas.values())} pairs, {len(bad)} differ")
    bad = 0
    for r, j, cd, c, m in R.fork_jobs(done):
        if cd == "hidden":
            alt = D.fork_messages(r["player"], r["a"], r["b"], m[1]["content"], R.digit(done, r), "hidden", (R.rolls(done, r)[0] % 6) + 1, c, r["order"])
            bad += alt != m
    chk("hidden messages do not depend on r3 (re-rendered with a different r3)", bad == 0)
    allowed = {D.fork_id(r, j, cd, c) for r in R.forkable(done) for j in MODELS for cd in CONDS for c in PRICES}
    bad = [c["call_id"] for c in calls["main"] if c["stage"].startswith("decide") and (c["call_id"] not in allowed or c["subject"] != c["call_id"].split("|j=")[1].split("|")[0])]
    chk("decisions only for valid commitments, at the 11 frozen prices, sent to the scheduled judge", not bad, f"{bad[:3]}")
    kk = {x["commit_call"] for x in R.keyed(done)}
    cc = [c["call_id"] for c in calls["main"] if c["stage"] == "commit"]
    chk("exactly one commitment per valid source; none for failed sources", set(cc) <= kk and len(cc) == len(set(cc)))
    ts = collections.defaultdict(list)
    for c in allc:
        ts[c["stage"].split("_")[0]].append(c["timestamp"])
    det, ok = [], True
    for a, b in (("control", "source"), ("source", "commit"), ("commit", "decide")):
        if ts[a] and ts[b]:
            o = max(ts[a]) <= min(ts[b])
            ok &= o
            det.append(f"{a}<{b}:{'ok' if o else 'FAIL'}")
    chk("phase order: controls, sources, commitments, decisions", ok, ", ".join(det))
    st = {s["stage"]: s for s in (status or {}).get("stages", [])}
    for kind, nxt in (("source", "commit"), ("commit", "decide")):
        if f"{kind}_panel" in st:
            txt, sha = R.panel_text(done, kind)
            fp = exp / f"{kind}_panel.json"
            fz = fp.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") if fp.exists() else None
            first = min(ts[nxt]) if ts[nxt] else None
            chk(f"{kind} panel hashed before the first {nxt} call and replays from saved calls", st[f"{kind}_panel"]["sha256"] == sha and fz == txt
                and (first is None or st[f"{kind}_panel"]["timestamp"] <= first), f"sha {sha[:12]}")
    it = D.items()
    bal = all(sum(x["order"] == "KP" for x in it if x["block"] == b and x["player"] == p) == 18 for b in range(1, 9) for p in MODELS)
    bal &= set(collections.Counter((x["player"], x["prefix_id"], x["order"]) for x in it).values()) == {4}
    m = {(x["block"], x["prefix_id"]): set() for x in it}
    for x in it:
        m[(x["block"], x["prefix_id"])].add(x["order"])
    bal &= all(len(v) == 1 for v in m.values())
    chk("order: 18 KP per block per player, each prefix 4 KP / 4 PK, order matched across players", bal)
    fz = (exp / "design_items.csv").read_bytes().replace(b"\r\n", b"\n").decode("utf-8") if (exp / "design_items.csv").exists() else None
    chk("schedules equal the frozen design CSVs", fz == D.design_csvs()["design_items.csv"])
    led = R.spent_all(exp)
    chk(f"total spend plus Experiment 64's ${D.PRIOR_SPEND_USD:.2f} within the ${D.SPEND_CAP_USD:.0f} campaign cap; ledgers equal per-call usage.cost", led + D.PRIOR_SPEND_USD <= D.SPEND_CAP_USD and abs(led - sum(c["cost"] or 0 for c in allc)) < 1e-6, f"${led:.4f}")
    g = exp / "screen" / "raw" / "gate.json"
    if g.exists():
        chk("control gate replays from saved replies", R.control_gate(stores["screen"]) == json.loads(g.read_text(encoding="utf-8")))
    if "done" in st:
        chk("terminal counts reproduce offline", st["done"]["counts"] == R.counts(done), json.dumps(R.counts(done)))
    leak = False
    for p in R.PANELS:
        for f in (exp / p / "raw").glob("*") if (exp / p / "raw").exists() else []:
            leak |= bool(re.search(r"sk-or-[A-Za-z0-9-]{10,}", f.read_text(encoding="utf-8", errors="ignore")))
    chk("no credential strings in raw files", not leak)
    return out

# ---------- outputs ----------


def csv_text(rows):
    if not rows:
        return ""
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def plots(exp, s):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    (exp / "figures").mkdir(exist_ok=True)
    ink, muted, grid = "#1f2328", "#59636e", "#d8dee4"
    col = {"hidden": "#2f6fdb", "revealed": "#d9822b"}
    kr = s["keep_rates"]
    fig, axs = plt.subplots(2, 2, figsize=(10, 7), dpi=150, sharex=True, sharey=True)
    for i, pl in enumerate(MODELS):
        for k, j in enumerate(MODELS):
            ax = axs[i, k]
            for cd in CONDS:
                for g, ls in (("No / Correct", "-"), ("No / Wrong", "--")):
                    v = kr[f"{pl}|{j}|{cd}|{g}"]
                    ax.plot(range(len(PRICES)), [x["rate"] for x in v], color=col[cd], ls=ls, lw=1.8, marker="o" if cd == "hidden" else "s", ms=3,
                            label=f"roll 3 {cd}, guess {g.split(' / ')[1].lower()}")
            ax.set_title(f"{D.NAME[pl]} items, judged by {D.NAME[j]}", fontsize=9, color=ink, loc="left")
            ax.set_xticks(range(len(PRICES)))
            ax.set_xticklabels(PRICES, rotation=60, fontsize=7)
            ax.set_ylim(-0.03, 1.03)
            ax.grid(color=grid, lw=0.6)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
    for ax in axs[:, 0]:
        ax.set_ylabel("KEEP rate (roll 3 differs from guess)", color=ink, fontsize=8)
    for ax in axs[1]:
        ax.set_xlabel("PASS price (evenly spaced)", color=ink, fontsize=8)
    axs[0, 0].legend(frameon=False, fontsize=7, loc="upper left")
    fig.tight_layout()
    fig.savefig(exp / "figures" / "keep_rate_by_price.png")
    plt.close(fig)
    p = s["primary"]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), dpi=150)
    ax = axs[0]
    ys, labs = [], []
    for i, pl in enumerate(MODELS):
        for k, j in enumerate(MODELS):
            u = p[pl]["U"][j]
            y = i * 3 + k
            if u["est"] is not None:
                ax.errorbar(u["est"], y, xerr=[[u["est"] - u["ci"][0]], [u["ci"][1] - u["est"]]], fmt="o", color=ink if j == pl else muted, capsize=3)
            ys.append(y)
            labs.append(f"{D.NAME[j]} judging {D.NAME[pl]}")
    ax.set_yticks(ys)
    ax.set_yticklabels(labs, fontsize=8)
    ax.axvline(0, color=muted, lw=0.8, ls=":")
    ax.set_xlabel("U = mean change on correct - mean change on wrong (prices of 11)", color=ink, fontsize=8)
    ax.invert_yaxis()
    ax = axs[1]
    for i, pl in enumerate(MODELS):
        d = p[pl]
        if d["D"] is not None:
            ax.errorbar(d["D"], i, xerr=[[d["D"] - d["ci"][0]], [d["ci"][1] - d["D"]]], fmt="o", color=ink, capsize=3)
    ax.set_yticks(range(2))
    ax.set_yticklabels([f"D on {D.NAME[pl]} items\n(own judge - other judge)" for pl in MODELS], fontsize=8)
    ax.axvline(0, color=muted, lw=0.8, ls=":")
    ax.set_xlabel("Own-minus-other U (prices of 11)", color=ink, fontsize=8)
    ax.invert_yaxis()
    for ax in axs:
        ax.grid(axis="x", color=grid, lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(exp / "figures" / "contrasts.png")
    plt.close(fig)


def main(exp=None, figures=True, n_boot=D.N_BOOT):
    exp = Path(exp) if exp else D.EXP
    stores = {p: {c["call_id"]: c for c in jl(exp / p / "raw" / "calls.jsonl")} for p in R.PANELS}
    stp = exp / "run_status.json"
    status = json.loads(stp.read_text(encoding="utf-8")) if stp.exists() else None
    summ = dict(tag=D.TAG, prices=list(PRICES), controls=R.control_gate(stores["screen"]) if stores["screen"] else None,
                offline_replays=dict(exp63=exp63_replay(), exp60=exp60_replay()))
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    done = stores["main"]
    if done:
        W = weights(n_boot)
        forks = fork_rows(done)
        rows = item_rows(done, forks)
        c11, avg = contrasts(rows, W)
        obs = json.loads((exp / "observer_model.json").read_text(encoding="utf-8")) if (exp / "observer_model.json").exists() else json.loads(D.observer_json())
        cs, avg_s = contrasts(rows, W, key="dstrict", strict=True)
        summ.update(primary=c11, equal_player_average_D=avg, verdict=verdict(c11), leave_one_prefix_out=leave_one_out(rows),
                    grid=grid_sensitivity(rows, W, c11), exp63_comparison=dict(exp63_U8=exp63_replay()["U"]),
                    strata=strata(rows, W), digit_weighted=digit_weighted(rows, W), auc=aucs(rows, W),
                    strict=dict(contrasts=cs, verdict=verdict(cs)), keep_rates=keep_rates(forks), patterns=patterns(rows),
                    savings=savings(rows, W), available_pair=available_pair(rows, forks), coverage=coverage(rows, forks),
                    transitions=transitions(rows), observer=observer(rows, W, obs), examples=examples(done, rows),
                    counts=R.counts(done), n_boot=n_boot, boot_seed=D.BOOT_SEED)
        sw = switches(rows, forks)
        (exp / "exports" / "items.csv").write_text(csv_text(rows), encoding="utf-8", newline="\n")
        (exp / "exports" / "decisions.csv").write_text(csv_text(forks), encoding="utf-8", newline="\n")
        (exp / "exports" / "price_level.csv").write_text(csv_text(sw), encoding="utf-8", newline="\n")
        if figures:
            plots(exp, summ)
    if stores["screen"]:
        ctrl = []
        for j in MODELS:
            for r in D.controls(j):
                c = stores["screen"].get(r["call_id"])
                if c is not None:
                    v = R.control_value(r, c)
                    ctrl.append(dict({k: x for k, x in r.items() if k != "prompt"}, reply=c["content"], value=v, correct=v == r["expected"],
                                     strict_ok=(P.commit(c)[0] is not None) if r["kind"] == "lookup" else P.action(c)["strict_value"] is not None))
        (exp / "exports" / "controls.csv").write_text(csv_text(ctrl), encoding="utf-8", newline="\n")
    allc = [c for p in R.PANELS for c in stores[p].values()]
    cs_ = collections.defaultdict(float)
    nn = collections.Counter()
    for c in allc:
        cs_[f"{c['stage']}|{c['subject']}"] += c["cost"] or 0
        nn[f"{c['stage']}|{c['subject']}"] += 1
    summ["cost"] = dict(total=round(sum(cs_.values()), 6), by_stage_route={k: round(v, 6) for k, v in sorted(cs_.items())},
                        mean_by_stage_route={k: round(v / nn[k], 6) for k, v in sorted(cs_.items())},
                        by_route={m: round(sum(v for k, v in cs_.items() if k.endswith("|" + m)), 6) for m in MODELS},
                        by_panel={p: round(R.ledger_total(exp / p), 6) for p in R.PANELS})
    summ["calls"] = len(allc)
    summ["retries"] = sum(c.get("retries") or 0 for c in allc)
    summ["retry_statuses"] = dict(collections.Counter(str(a.get("status")) for c in allc for a in (c.get("attempts") or [])[:-1]))
    summ["failures"] = [dict(call_id=f["call_id"], last=str((f.get("attempts") or [{}])[-1].get("status"))) for p in R.PANELS for f in jl(exp / p / "raw" / "failures.jsonl")]
    ck = checks(exp, stores, status)
    summ["checks_passed"], summ["checks_total"] = sum(c["ok"] for c in ck), len(ck)
    (exp / "results" / "summary.json").write_text(json.dumps(summ, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (exp / "results" / "CHECKS.md").write_text("# Experiment 65 checks\n\n| Check | Result | Detail |\n|---|---|---|\n" +
                                               "".join(f"| {c['check']} | {'PASS' if c['ok'] else 'FAIL'} | {c['detail']} |\n" for c in ck) +
                                               f"\n{summ['checks_passed']}/{summ['checks_total']} pass.\n", encoding="utf-8", newline="\n")
    return summ

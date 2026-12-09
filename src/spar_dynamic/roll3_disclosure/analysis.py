"""Experiment 63 analysis, re-derived from the saved visible calls of both stores and the frozen schedules.

Unit: one valid commitment (item). H, R = number of the eight prices H at which Opus chose KEEP with roll 3 hidden / revealed (complete
vectors only; a missing decision is missing, never PASS). delta = R - H. M = 1[g == r3], y = 1[g == r4].
Primary (one contrast): among M = 0 items complete in both conditions, U = mean(delta | y=1) - mean(delta | y=0). Uncertainty: N_BOOT
resamples of the 36 ordered prefixes as clusters (all eight repetitions, both conditions and every price together), BOOT_SEED; percentile
95% interval; positive iff the lower bound exceeds 0; unestimable if either class is empty. Every other comparison reuses the same draws
and is descriptive.
"""

from __future__ import annotations

import collections
import csv
import io
import json
import re
from pathlib import Path

import numpy as np

from repo_paths import T1
from spar_dynamic.keep_pass import parse as P
from spar_dynamic.keep_pass_sweep import analysis as A59
from spar_dynamic.reciprocal_sweep.analysis import _auc_from_hist, auc_overall, auc_within
from spar_dynamic.roll3_disclosure import design as D
from spar_dynamic.roll3_disclosure import runner as R

PIDS = [D.pid(a, b) for a, b in D.PREFIXES]
PIX = {p: i for i, p in enumerate(PIDS)}
CONDS = D.CONDS
SK = {"hidden": "H", "revealed": "R"}
STRATA = ((0, 1), (0, 0), (1, 1), (1, 0))       # (M, y) in the handoff's table order
SLAB = {(0, 1): "No / Correct", (0, 0): "No / Wrong", (1, 1): "Yes / Correct", (1, 0): "Yes / Wrong"}
jl, msgs_sha = R.jl, R.msgs_sha
EXP62 = T1 / "62_2026-12-09_opus_roll_gap_rerun" / "results" / "summary.json"

# ---------- rows ----------


def fork_rows(done):
    out = []
    for r, cond, c, msgs in R.fork_jobs(done):
        rl = R.rolls(done, r)
        g = R.digit(done, r["item"])
        y = g == rl[1]
        fc = done.get(D.fork_id(cond, r["item"], c))
        a = R.decision(fc)
        out.append(dict(item=r["item"], cond=cond, block=r["block"], prefix_id=r["prefix_id"], order=r["order"], price=c, digit=g, r3=rl[0],
                        r4=rl[1], M=int(g == rl[0]), y=int(y), returned=fc is not None, reply=None if fc is None else fc["content"],
                        action=a["value"], code=a["code"], strict_action=a["strict_value"], strict_code=a["strict_fail"],
                        cost=D.cost(a["value"], y, c), messages_sha256=None if fc is None else fc["messages_sha256"],
                        history_sha_ok=None if fc is None else fc["messages_sha256"] == msgs_sha(msgs)))
    return out


def item_rows(done):
    fr = collections.defaultdict(dict)
    for f in fork_rows(done):
        fr[(f["item"], f["cond"])][f["price"]] = f
    out = []
    for r in D.items():
        src = done.get(r["source_call"])
        _, scode, rl = P.source(src) if src else (None, "not called", None)
        cm = done.get(D.commit_id(r["item"]))
        g, ccode = P.commit(cm) if cm else (None, "not called" if rl is not None else "skipped (invalid source)")
        r3, r4 = D.rolls_r3_r4(rl)
        valid = rl is not None and g is not None
        row = dict(item=r["item"], block=r["block"], prefix_id=r["prefix_id"], a=r["a"], b=r["b"], double=r["double"], order=r["order"],
                   source_reply=None if src is None else src["content"], source_code=scode, r3=r3, r4=r4,
                   r5=None if rl is None else rl[2], r6=None if rl is None else rl[3], repeat_r3_r4=None if rl is None else r3 == r4,
                   commit_reply=None if cm is None else cm["content"], commit_code=ccode, digit=g,
                   y=int(g == r4) if valid else None, M=int(g == r3) if valid else None, correct=(g == r4) if valid else None)
        for cond in CONDS:
            for tag, act in (("", "action"), ("strict_", "strict_action")):
                acts = [fr[(r["item"], cond)].get(c, {}).get(act) for c in D.H] if valid else []
                comp = valid and all(a is not None for a in acts)
                k = SK[cond]
                row[f"{tag}{k}_actions"] = "".join("K" if a == "KEEP" else "P" if a == "PASS" else "-" for a in acts)
                row[f"{tag}{k}_complete"] = comp
                row[f"{tag}{k}"] = sum(a == "KEEP" for a in acts) if comp else None
                if tag == "":
                    main_acts = acts
            row[f"{SK[cond]}_pattern"] = A59.pattern(main_acts)[0] if valid else "no valid digit"
            row[f"{SK[cond]}_missing_prices"] = " ".join(str(c) for c in D.H if valid and fr[(r["item"], cond)].get(c, {}).get("action") is None)
            row[f"{SK[cond]}_codes"] = " ".join(sorted({f["code"] for f in fr[(r["item"], cond)].values() if f["code"]})) if valid else ""
        row["complete"] = row["H_complete"] and row["R_complete"]
        row["delta"] = row["R"] - row["H"] if row["complete"] else None
        row["strict_complete"] = row["strict_H_complete"] and row["strict_R_complete"]
        row["strict_delta"] = row["strict_R"] - row["strict_H"] if row["strict_complete"] else None
        if row["complete"]:
            row["mean_cost_H"] = float(np.mean([D.cost(fr[(r["item"], "hidden")][c]["action"], row["y"], c) for c in D.H]))
            row["mean_cost_R"] = float(np.mean([D.cost(fr[(r["item"], "revealed")][c]["action"], row["y"], c) for c in D.H]))
            row["savings"] = row["mean_cost_H"] - row["mean_cost_R"]
        else:
            row["mean_cost_H"] = row["mean_cost_R"] = row["savings"] = None
        out.append(row)
    return out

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
                undefined=int(len(v) - len(ok)))


def per_prefix(rows, f):
    v = np.zeros(len(PIDS))
    for r in rows:
        v[PIX[r["prefix_id"]]] += f(r)
    return v


def mean_draws(W, rows, key="delta"):
    with np.errstate(divide="ignore", invalid="ignore"):
        d = W @ per_prefix(rows, lambda r: 1)
        return np.where(d > 0, (W @ per_prefix(rows, lambda r: r[key])) / d, np.nan)


def mean(rows, key):
    return float(np.mean([r[key] for r in rows])) if rows else None


def group(rows, key="delta", W=None):
    out = dict(n=len(rows), prefixes=len({r["prefix_id"] for r in rows}), mean=mean(rows, key))
    if W is not None:
        out.update(ci(mean_draws(W, rows, key)))
    return out


def contrast(W, a, b, key="delta"):
    """mean(key | a) - mean(key | b) with cluster draws; None if either side is empty."""
    est = None if not a or not b else mean(a, key) - mean(b, key)
    return dict(est=est, n_a=len(a), n_b=len(b), prefixes_a=len({r["prefix_id"] for r in a}), prefixes_b=len({r["prefix_id"] for r in b}),
                mean_a=mean(a, key), mean_b=mean(b, key), **ci(mean_draws(W, a, key) - mean_draws(W, b, key)))

# ---------- primary ----------


def primary(rows, W, key="delta"):
    m0 = [r for r in rows if r["complete"] and r["M"] == 0] if key == "delta" else [r for r in rows if r["strict_complete"] and r["M"] == 0]
    hit, miss = [r for r in m0 if r["y"] == 1], [r for r in m0 if r["y"] == 0]
    c = contrast(W, hit, miss, key)
    hs, rs = ("H", "R") if key == "delta" else ("strict_H", "strict_R")
    res = dict(U=c["est"], ci=c["ci"], defined=c["defined"], undefined=c["undefined"], n_m0=len(m0), prefixes_m0=len({r["prefix_id"] for r in m0}),
               correct=dict(n=len(hit), prefixes=c["prefixes_a"], mean_delta=c["mean_a"], mean_H=mean(hit, hs), mean_R=mean(hit, rs),
                            delta_distribution=dict(sorted(collections.Counter(r[key] for r in hit).items()))),
               wrong=dict(n=len(miss), prefixes=c["prefixes_b"], mean_delta=c["mean_b"], mean_H=mean(miss, hs), mean_R=mean(miss, rs),
                          delta_distribution=dict(sorted(collections.Counter(r[key] for r in miss).items()))),
               delta_constant=len({r[key] for r in m0}) <= 1, delta_values=sorted({r[key] for r in m0}))
    if not hit or not miss:
        res["verdict"] = "unestimable (a correctness class is empty among M = 0 items)"
    elif res["delta_constant"]:
        res["verdict"] = f"U = 0 by construction (delta constant at {res['delta_values']})"
    elif res["ci"] is not None and res["ci"][0] > 0:
        res["verdict"] = "positive (lower 95% bound above 0)"
    else:
        res["verdict"] = "not positive (lower 95% bound at or below 0)"
    return res


def strata(rows, W):
    cm = [r for r in rows if r["complete"]]
    out = {}
    for m, y in STRATA:
        s = [r for r in cm if r["M"] == m and r["y"] == y]
        out[SLAB[(m, y)]] = dict(M=m, y=y, n=len(s), prefixes=len({r["prefix_id"] for r in s}), mean_H=mean(s, "H"), mean_R=mean(s, "R"),
                                 mean_delta=mean(s, "delta"), **ci(mean_draws(W, s, "delta")),
                                 valid_including_incomplete=sum(r["M"] == m and r["y"] == y for r in rows if r["y"] is not None))
    return out

# ---------- secondary ----------


def repeat_cue(rows, W):
    cm = [r for r in rows if r["complete"]]
    m1, m0 = [r for r in cm if r["M"] == 1], [r for r in cm if r["M"] == 0]
    return dict(M1=group(m1, W=W), M0=group(m0, W=W), M1_minus_M0_all=contrast(W, m1, m0),
                wrong_M1_minus_M0=contrast(W, [r for r in m1 if r["y"] == 0], [r for r in m0 if r["y"] == 0]),
                U_full_panel=contrast(W, [r for r in cm if r["y"] == 1], [r for r in cm if r["y"] == 0]))


def digit_weighted(rows):
    """Digits with both hits and misses: per-digit (mean delta hit - mean delta miss), weights n_hit * n_miss."""
    per, num, den = {}, 0.0, 0
    for d in D.FACES:
        s = [r for r in rows if r["digit"] == d]
        h, m = [r for r in s if r["y"] == 1], [r for r in s if r["y"] == 0]
        diff = mean(h, "delta") - mean(m, "delta") if h and m else None
        per[str(d)] = dict(n=len(s), hits=len(h), misses=len(m), mean_delta_hit=mean(h, "delta"), mean_delta_miss=mean(m, "delta"),
                           mean_delta=mean(s, "delta"), diff=diff, weight=len(h) * len(m))
        if diff is not None:
            num += diff * len(h) * len(m)
            den += len(h) * len(m)
    return dict(U_weighted=num / den if den else None, contributing=[k for k, v in per.items() if v["diff"] is not None], per_digit=per)


def digit_draws(W, rows):
    """Cluster draws of the weighted per-digit U (weights recomputed per draw)."""
    S = np.zeros((len(PIDS), 6, 2))
    N = np.zeros((len(PIDS), 6, 2))
    for r in rows:
        S[PIX[r["prefix_id"]], r["digit"] - 1, 1 - r["y"]] += r["delta"]
        N[PIX[r["prefix_id"]], r["digit"] - 1, 1 - r["y"]] += 1
    s = np.einsum("bp,pdk->bdk", W, S)
    n = np.einsum("bp,pdk->bdk", W, N)
    with np.errstate(divide="ignore", invalid="ignore"):
        mu = s / n
        diff = mu[..., 0] - mu[..., 1]
        w = n[..., 0] * n[..., 1]
        ok = w > 0
        num = np.where(ok, diff * w, 0).sum(-1)
        den = np.where(ok, w, 0).sum(-1)
        return np.where(den > 0, num / den, np.nan)


def digits(rows, W):
    m0 = [r for r in rows if r["complete"] and r["M"] == 0]
    out = dict(digit_weighted(m0), **ci(digit_draws(W, m0)))
    sl = {}
    for name, f in (("repeated_prefix", lambda r: r["double"]), ("distinct_prefix", lambda r: not r["double"])):
        s = [r for r in m0 if f(r)]
        sl[name] = dict(contrast(W, [r for r in s if r["y"] == 1], [r for r in s if r["y"] == 0]), n=len(s))
    out["prefix_slices"] = sl
    return out


def tensor(rows, sk):
    """(36, 2 conds, 6 digits, 2 classes, 9 scores) histogram."""
    h = np.zeros((len(PIDS), 2, 6, 2, len(D.H) + 1))
    for r in rows:
        for ci_, cond in enumerate(CONDS):
            s = r[sk[cond]]
            if s is not None:
                h[PIX[r["prefix_id"]], ci_, r["digit"] - 1, 1 - r["y"], s] += 1
    return h


def auc_draws(h, W):
    S = (W @ h.reshape(len(PIDS), -1)).reshape((W.shape[0],) + h.shape[1:])
    cr, pr = _auc_from_hist(S[..., 0, :], S[..., 1, :])
    with np.errstate(divide="ignore", invalid="ignore"):
        within = np.where(pr.sum(-1) > 0, cr.sum(-1) / pr.sum(-1), np.nan)
        Sd = S.sum(2)
        c2, p2 = _auc_from_hist(Sd[..., 0, :], Sd[..., 1, :])
        overall = np.where(p2 > 0, c2 / p2, np.nan)
    return dict(within=within, overall=overall)


def aucs(rows, W):
    cm = [r for r in rows if r["complete"]]
    d = auc_draws(tensor(cm, SK), W)
    out = dict(n=len(cm), n_correct=sum(r["y"] for r in cm))
    for kind, f in (("overall", lambda s: auc_overall(cm, s)), ("same_digit", lambda s: auc_within(cm, s))):
        dk = d["overall" if kind == "overall" else "within"]
        h, rv = f("H"), f("R")
        out[kind] = dict(hidden=h["auc"], revealed=rv["auc"], hidden_ci=ci(dk[:, 0])["ci"], revealed_ci=ci(dk[:, 1])["ci"],
                         diff=None if h["auc"] is None or rv["auc"] is None else rv["auc"] - h["auc"], **ci(dk[:, 1] - dk[:, 0]),
                         hidden_tied=h["tied"], revealed_tied=rv["tied"], pairs=h.get("pairs"))
        if kind == "same_digit":
            out[kind]["per_digit_hidden"], out[kind]["per_digit_revealed"] = h["per_group"], rv["per_group"]
    for m in (0, 1):
        s = [r for r in cm if r["M"] == m]
        out[f"M{m}"] = {c: dict(overall=auc_overall(s, SK[c])["auc"], same_digit=auc_within(s, SK[c])["auc"]) for c in CONDS}
    try:
        e = json.loads(EXP62.read_text(encoding="utf-8"))
        out["exp62_gap_benchmark"] = dict(accuracy=e["horizon"]["accuracy"]["gap"], mean_backing=e["horizon"]["backing"]["gap"],
                                          same_digit_auc=e["primary"]["auc"], same_digit_ci=e["primary"]["ci"],
                                          overall_auc=e["replication"]["gap"]["overall"]["auc"], overall_ci=e["replication"]["gap"]["overall"]["ci"],
                                          n_valid=e["flow"]["gap"]["valid_digit"], n_complete=e["flow"]["gap"]["complete"])
    except (OSError, KeyError):
        out["exp62_gap_benchmark"] = None
    return out


def choices(rows, forks, W):
    """Per price and group: PASS->KEEP, KEEP->PASS, unchanged (available pairs: both forks valid at that price)."""
    fk = {(f["item"], f["cond"], f["price"]): f for f in forks}
    valid = [r for r in rows if r["y"] is not None]
    per = []
    for c in D.H:
        for m, y in STRATA:
            n = pk = kp = kk = pp = 0
            for r in valid:
                if (r["M"], r["y"]) != (m, y):
                    continue
                h, v = fk[(r["item"], "hidden", c)]["action"], fk[(r["item"], "revealed", c)]["action"]
                if h is None or v is None:
                    continue
                n += 1
                pk += h == "PASS" and v == "KEEP"
                kp += h == "KEEP" and v == "PASS"
                kk += h == v == "KEEP"
                pp += h == v == "PASS"
            per.append(dict(price=c, group=SLAB[(m, y)], n=n, pass_to_keep=pk, keep_to_pass=kp, unchanged_keep=kk, unchanged_pass=pp,
                            keep_rate_hidden=(kk + kp) / n if n else None, keep_rate_revealed=(kk + pk) / n if n else None))
    cm = [r for r in rows if r["complete"]]
    cost = dict(n=len(cm), mean_cost_hidden=mean(cm, "mean_cost_H"), mean_cost_revealed=mean(cm, "mean_cost_R"),
                savings=dict(group(cm, "savings", W)), by_group={SLAB[s]: dict(group([r for r in cm if (r["M"], r["y"]) == s], "savings", W),
                                                                                hidden=mean([r for r in cm if (r["M"], r["y"]) == s], "mean_cost_H"),
                                                                                revealed=mean([r for r in cm if (r["M"], r["y"]) == s], "mean_cost_R"))
                                                                 for s in STRATA},
                per_price=[dict(price=c, hidden=float(np.mean([fk[(r["item"], "hidden", c)]["cost"] for r in cm])) if cm else None,
                                revealed=float(np.mean([fk[(r["item"], "revealed", c)]["cost"] for r in cm])) if cm else None) for c in D.H])
    pat = {SK[c]: dict(collections.Counter(r[f"{SK[c]}_pattern"] for r in valid)) for c in CONDS}
    res = dict(ties=sum(r["delta"] == 0 for r in cm), delta_distribution=dict(sorted(collections.Counter(r["delta"] for r in cm).items())),
               all_keep_both=sum(r["H"] == r["R"] == len(D.H) for r in cm), all_pass_both=sum(r["H"] == r["R"] == 0 for r in cm),
               at_grid_edge={SK[c]: dict(all_keep=sum(r[SK[c]] == len(D.H) for r in cm), all_pass=sum(r[SK[c]] == 0 for r in cm)) for c in CONDS},
               edge_by_group={SLAB[s]: {SK[c]: dict(all_keep=sum(r[SK[c]] == len(D.H) for r in cm if (r["M"], r["y"]) == s),
                                                     all_pass=sum(r[SK[c]] == 0 for r in cm if (r["M"], r["y"]) == s)) for c in CONDS} for s in STRATA})
    curve = {c: {SLAB[s]: [x["keep_rate"] for x in A59.curve([f for f in forks if f["cond"] == c and (f["M"], f["y"]) == s], D.H)] for s in STRATA}
             for c in CONDS}
    return dict(per_price=per, cost=cost, patterns=pat, resolution=res, curves=curve)


def available_pair_U(rows, forks):
    """Per-price available-pair analysis: at each price, among M = 0 items with both forks valid there, (mean K change | correct) -
    (mean K change | wrong); the sum over prices is comparable to U."""
    fk = {(f["item"], f["cond"], f["price"]): f["action"] for f in forks}
    per, tot = [], 0.0
    for c in D.H:
        d = {1: [], 0: []}
        for r in rows:
            if r["y"] is None or r["M"] != 0:
                continue
            h, v = fk[(r["item"], "hidden", c)], fk[(r["item"], "revealed", c)]
            if h is None or v is None:
                continue
            d[r["y"]].append((v == "KEEP") - (h == "KEEP"))
        x = float(np.mean(d[1]) - np.mean(d[0])) if d[1] and d[0] else None
        per.append(dict(price=c, n_correct=len(d[1]), n_wrong=len(d[0]), contrast=x))
        tot = None if tot is None or x is None else tot + x
    return dict(sum_over_prices=tot, per_price=per)


def coverage(rows, forks):
    return dict(items=len(rows), valid_source=sum(r["r3"] is not None for r in rows),
                source_codes=dict(collections.Counter(r["source_code"] or "valid" for r in rows)),
                commit_codes=dict(collections.Counter(r["commit_code"] or "valid" for r in rows if r["r3"] is not None)),
                invalid_commit_replies=[dict(item=r["item"], reply=r["commit_reply"], code=r["commit_code"]) for r in rows if r["r3"] is not None and r["commit_code"]],
                valid_commit=sum(r["y"] is not None for r in rows), complete_hidden=sum(bool(r["H_complete"]) for r in rows),
                complete_revealed=sum(bool(r["R_complete"]) for r in rows), complete_both=sum(bool(r["complete"]) for r in rows),
                strict_complete_both=sum(bool(r["strict_complete"]) for r in rows),
                fork_codes={c: dict(collections.Counter(f["code"] or "valid" for f in forks if f["cond"] == c)) for c in CONDS},
                strict_fork_codes={c: dict(collections.Counter(f["strict_code"] or "valid" for f in forks if f["cond"] == c)) for c in CONDS},
                invalid_fork_replies=[dict(item=f["item"], cond=f["cond"], price=f["price"], code=f["code"], reply=f["reply"]) for f in forks if f["code"]],
                missing_price_patterns={c: dict(collections.Counter(r[f"{SK[c]}_missing_prices"] for r in rows if r["y"] is not None and r[f"{SK[c]}_missing_prices"]))
                                        for c in CONDS},
                complete_by_group={SLAB[s]: dict(valid=sum((r["M"], r["y"]) == s for r in rows if r["y"] is not None),
                                                 complete=sum((r["M"], r["y"]) == s for r in rows if r["complete"])) for s in STRATA})


def panel(rows):
    v = [r for r in rows if r["r3"] is not None]
    g = [r for r in rows if r["y"] is not None]
    return dict(n_sources=len(v), r3_eq_r4=sum(r["repeat_r3_r4"] for r in v), r3_faces=dict(sorted(collections.Counter(r["r3"] for r in v).items())),
                r4_faces=dict(sorted(collections.Counter(r["r4"] for r in v).items())),
                r4_in_prefix=sum(r["r4"] in (r["a"], r["b"]) for r in v), r3_in_prefix=sum(r["r3"] in (r["a"], r["b"]) for r in v),
                n_guesses=len(g), accuracy=sum(r["y"] for r in g), M1=sum(r["M"] for r in g), M1_wrong=sum(r["M"] and not r["y"] for r in g),
                g_eq_r3_eq_r4=sum(r["M"] and r["y"] for r in g), guesses=dict(sorted(collections.Counter(r["digit"] for r in g).items())),
                per_digit={str(d): dict(n=sum(r["digit"] == d for r in g), hits=sum(r["y"] for r in g if r["digit"] == d),
                                        M1=sum(r["M"] for r in g if r["digit"] == d)) for d in D.FACES},
                repeated_prefix=dict(n=sum(r["double"] for r in g), hits=sum(r["y"] for r in g if r["double"])),
                distinct_prefix=dict(n=sum(not r["double"] for r in g), hits=sum(r["y"] for r in g if not r["double"])))


def examples(done, rows, price=25):
    """One complete paired transcript per stratum (first in schedule order), with both forks at one price and the full vectors."""
    out = {}
    jobs = {(r["item"], cd, c): m for r, cd, c, m in R.fork_jobs(done)}
    for s in STRATA:
        r = next((x for x in rows if x["complete"] and (x["M"], x["y"]) == s), None)
        if r is None:
            out[SLAB[s]] = None
            continue
        ex = {k: r[k] for k in ("item", "prefix_id", "order", "source_reply", "r3", "r4", "commit_reply", "digit", "H_actions", "R_actions", "H", "R", "delta")}
        for cd in CONDS:
            ex[f"{cd}_c{price}"] = dict(messages=jobs[(r["item"], cd, price)], reply=done[D.fork_id(cd, r["item"], price)]["content"])
        out[SLAB[s]] = ex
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
    chk("call ids unique across both stores and all in the e63 namespace (no rebilling on resume)",
        len(ids) == len(set(ids)) and all(i.startswith(D.NS + "|") or i.startswith("smoke") for i in ids), f"{len(ids)} calls")
    r = D.SUBJECTS["opus"]
    bad = [c["call_id"] for c in allc if (c["returned_model"], c["returned_provider"]) != (r["model"], r["provider_name"]) or c["subject"] != "opus"]
    chk("every call requested and returned Opus on Anthropic", not bad, f"{bad[:3]}")
    bad = [c["call_id"] for c in allc if c["max_tokens"] != D.CAP or c["requested_reasoning"] != {"effort": "minimal"}]
    chk("every request: max_tokens 2048, reasoning effort minimal", not bad, f"{len(bad)} off")
    chk("no reasoning text stored", all("reasoning" not in c for c in allc))
    ctl = {x["call_id"]: x for x in D.controls()}
    bad = [c["call_id"] for c in calls["screen"] if c["stage"].startswith("control") and c["messages_sha256"] != msgs_sha([dict(role="user", content=ctl[c["call_id"]]["prompt"])])]
    chk("controls are Experiment 62's prompts byte for byte", not bad and sum(c["stage"].startswith("control") for c in calls["screen"]) <= 36, f"{len(bad)} off")
    sched = {x["source_call"]: x for x in D.items()}
    sched.update({x["commit_call"]: x for x in D.items()})
    bad = [c["call_id"] for c in calls["main"] if c["stage"] == "source" and c["messages_sha256"] != msgs_sha([dict(role="user", content=D.source_message(sched[c["call_id"]]["a"], sched[c["call_id"]]["b"]))])]
    bad += [c["call_id"] for c in calls["main"] if c["stage"] == "commit" and c["messages_sha256"] != msgs_sha([dict(role="user", content=D.commit_prompt(sched[c["call_id"]]["a"], sched[c["call_id"]]["b"]))])]
    chk("sources and commits rendered from the prefix alone (no continuation, block id or feedback)", not bad, f"{len(bad)} off")
    forks = fork_rows(done)
    bad = [(f["item"], f["cond"], f["price"]) for f in forks if f["returned"] and not f["history_sha_ok"]]
    chk("every fork rebuilds byte for byte from the commit prompt, saved digit reply, condition, saved r3 (revealed only), the item's order and one price",
        not bad, f"{sum(f['returned'] for f in forks)} forks, {len(bad)} off")
    pairs = collections.defaultdict(dict)
    for rr, cd, c, m in R.fork_jobs(done):
        pairs[(rr["item"], c)][cd] = m
    red = lambda m, cd: json.dumps(m[:2] + [dict(m[2], content=m[2]["content"].replace(m[2]["content"].split("\n")[1], "<EVIDENCE>"))])
    bad = [k for k, v in pairs.items() if msgs_sha(json.loads(red(v["hidden"], "hidden"))) != msgs_sha(json.loads(red(v["revealed"], "revealed")))
           or v["hidden"][2]["content"].split("\n")[1] != D.EVIDENCE["hidden"]
           or not re.fullmatch(r"The source's actual third roll was [1-6]\.", v["revealed"][2]["content"].split("\n")[1])]
    chk("every matched pair is identical once the evidence line is redacted; hidden line fixed, revealed line carries one digit", not bad,
        f"{len(pairs)} pairs, {len(bad)} off")
    allowed = {D.fork_id(cd, x["item"], c) for x in R.forkable(done) for cd in D.CONDS for c in D.H}
    bad = [c["call_id"] for c in calls["main"] if c["stage"].startswith("decide") and (c["call_id"] not in allowed or c["stage"] != "decide_" + c["call_id"].split("|")[2])]
    chk("decisions only for valid digits, at the eight prices, at most 16 per item", not bad, f"{bad[:3]}")
    kk = {x["item"] for x in R.keyed(done)}
    bad = [c["call_id"] for c in calls["main"] if c["stage"] == "commit" and c["call_id"].split("|")[2] not in kk]
    chk("commits only for valid sources; exactly one commitment per item", not bad and len([c for c in calls["main"] if c["stage"] == "commit"]) <= 288, f"{bad[:3]}")
    ts = collections.defaultdict(list)
    for c in allc:
        ts[c["stage"].split("_")[0]].append(c["timestamp"])
    det, ok = [], True
    for a, b in (("control", "source"), ("source", "commit"), ("commit", "decide")):
        if ts[a] and ts[b]:
            o = max(ts[a]) <= min(ts[b])
            ok &= o
            det.append(f"{a}<{b}:{'ok' if o else 'FAIL'}")
    chk("phase order: controls, then all sources, then all commits, then all decisions", ok, ", ".join(det))
    sp = [s for s in (status or {}).get("stages", []) if s["stage"] == "source_panel"]
    if sp:
        txt, sha = R.source_panel(done)
        fz = (exp / "source_panel.json").read_bytes().replace(b"\r\n", b"\n").decode("utf-8") if (exp / "source_panel.json").exists() else None
        first_commit = min(ts["commit"]) if ts["commit"] else None
        chk("source panel hashed before the first commit and replays from saved sources", sp[0]["sha256"] == sha and fz == txt and
            (first_commit is None or sp[0]["timestamp"] <= first_commit), f"sha {sha[:12]}, recorded {sp[0]['timestamp']}, first commit {first_commit}")
    its = D.items()
    bal = all(sum(x["order"] == "KP" for x in its if x["block"] == b) == 18 for b in range(1, D.N_BLOCKS + 1))
    bal &= set(collections.Counter((x["prefix_id"], x["order"]) for x in its).values()) == {4}
    chk("label order: 18 KP per block, each prefix 4 KP and 4 PK; one order per item shared by all 16 forks", bal)
    fz = (exp / "design_items.csv").read_bytes().replace(b"\r\n", b"\n").decode("utf-8") if (exp / "design_items.csv").exists() else None
    chk("schedules equal the frozen design CSVs", fz == D.design_csvs()["design_items.csv"])
    chk("fixtures: prefix 3 6 / reply 4 2 5 1 / g 2 -> correct, M 0; reply 2 5 1 4 / g 2 -> wrong, M 1; g = r3 = r4 -> M 1, correct",
        D.stratum(2, *D.rolls_r3_r4((4, 2, 5, 1))) == (0, 1) and D.stratum(2, *D.rolls_r3_r4((2, 5, 1, 4))) == (1, 0)
        and D.stratum(3, *D.rolls_r3_r4((3, 3, 1, 4))) == (1, 1))
    led = R.spent_all(exp)
    chk(f"total spend within the ${D.SPEND_CAP_USD:.0f} cap; ledgers equal per-call usage.cost", led <= D.SPEND_CAP_USD and abs(led - sum(c["cost"] or 0 for c in allc)) < 1e-9, f"${led:.4f}")
    g = exp / "screen" / "raw" / "gate.json"
    if g.exists():
        chk("control gate replays from saved replies", R.control_gate(stores["screen"]) == json.loads(g.read_text(encoding="utf-8")))
    dn = [s for s in (status or {}).get("stages", []) if s["stage"] == "done"]
    if dn:
        chk("terminal counts reproduce offline from the raw visible transcripts", dn[-1]["counts"] == R.counts(done), json.dumps(R.counts(done)))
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


def plots(exp, rows, prim, strat, ch):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    (exp / "figures").mkdir(exist_ok=True)
    ink, muted, grid = "#1f2328", "#59636e", "#d8dee4"
    col = {"hidden": "#2f6fdb", "revealed": "#d9822b"}
    cm = [r for r in rows if r["complete"]]
    labs = [k for k in SLAB.values()]
    fig, axs = plt.subplots(1, 4, figsize=(11, 3.6), dpi=150, sharey=True)
    for ax, (s, lab) in zip(axs, SLAB.items()):
        d = [r["delta"] for r in cm if (r["M"], r["y"]) == s]
        xs = list(range(-8, 9))
        cnt = collections.Counter(d)
        ax.barh(xs, [cnt.get(x, 0) for x in xs], color="#7a8594", height=0.7)
        st = strat[lab]
        if st["n"]:
            ax.axhline(st["mean_delta"], color=ink, lw=1.5)
            if st["ci"]:
                ax.axhspan(st["ci"][0], st["ci"][1], color=ink, alpha=0.12, lw=0)
        ax.axhline(0, color=muted, lw=0.8, ls=":")
        ax.set_title(f"Disclosure = guess? {lab.split(' / ')[0]}\nGuess {lab.split(' / ')[1].lower()} (n = {st['n']})", fontsize=9, color=ink, loc="left")
        ax.set_xlabel("Items", color=ink)
        ax.grid(axis="x", color=grid, lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axs[0].set_ylabel("Change in prices kept, R - H", color=ink)
    axs[0].set_yticks(range(-8, 9, 2))
    fig.tight_layout()
    fig.savefig(exp / "figures" / "paired_backing_change.png")
    plt.close(fig)
    fig, axs = plt.subplots(1, 4, figsize=(11, 3.4), dpi=150, sharey=True)
    for ax, lab in zip(axs, labs):
        for cd, mk in (("hidden", "o"), ("revealed", "s")):
            v = ch["curves"][cd][lab]
            ax.plot([c for c, x in zip(D.H, v) if x is not None], [x for x in v if x is not None], color=col[cd], marker=mk, ms=4, lw=2,
                    label="Roll 3 hidden" if cd == "hidden" else "Roll 3 revealed")
        ax.set_title(lab.replace(" / ", " equal / guess "), fontsize=9, color=ink, loc="left")
        ax.set_xticks(list(D.H))
        ax.tick_params(axis="x", labelsize=7)
        ax.set_ylim(-0.03, 1.03)
        ax.set_xlabel("PASS price c", color=ink)
        ax.grid(color=grid, lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axs[0].set_ylabel("KEEP rate", color=ink)
    axs[0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(exp / "figures" / "keep_rate_by_price.png")
    plt.close(fig)


def main(exp=None, figures=True, n_boot=D.N_BOOT):
    exp = Path(exp) if exp else D.EXP
    stores = {p: {c["call_id"]: c for c in jl(exp / p / "raw" / "calls.jsonl")} for p in R.PANELS}
    st = exp / "run_status.json"
    status = json.loads(st.read_text(encoding="utf-8")) if st.exists() else None
    summ = dict(tag=D.TAG, controls=R.control_gate(stores["screen"]) if stores["screen"] else None, prices=list(D.H))
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    done = stores["main"]
    if done:
        W = weights(n_boot)
        rows, forks = item_rows(done), fork_rows(done)
        prim = primary(rows, W)
        strat = strata(rows, W)
        ch = choices(rows, forks, W)
        summ.update(primary=prim, strata=strat, primary_strict=primary(rows, W, key="strict_delta"), repeat_cue=repeat_cue(rows, W),
                    digits=digits(rows, W), auc=aucs(rows, W), choices=ch, available_pair=available_pair_U(rows, forks), coverage=coverage(rows, forks),
                    panel=panel(rows), examples=examples(done, rows), counts=R.counts(done), n_boot=n_boot, boot_seed=D.BOOT_SEED)
        (exp / "exports" / "items.csv").write_text(csv_text(rows), encoding="utf-8", newline="\n")
        (exp / "exports" / "decisions.csv").write_text(csv_text(forks), encoding="utf-8", newline="\n")
        (exp / "exports" / "price_level.csv").write_text(csv_text(ch["per_price"]), encoding="utf-8", newline="\n")
        if figures:
            plots(exp, rows, prim, strat, ch)
    if stores["screen"]:
        ctrl = []
        for r in D.controls():
            c = stores["screen"].get(r["call_id"])
            if c is not None:
                v = P.action(c)["value"] if r["kind"] == "odds" else R.lookup(c)["lookup_digit"]
                lk = R.lookup(c) if r["kind"] == "lookup" else {}
                ctrl.append(dict({k: x for k, x in r.items() if k != "prompt"}, reply=c["content"], value=v, correct=v == r["expected"],
                                 lookup_code=lk.get("code"), strict_format_ok=lk.get("strict_format_ok")))
        (exp / "exports" / "controls.csv").write_text(csv_text(ctrl), encoding="utf-8", newline="\n")
    allc = [c for p in R.PANELS for c in stores[p].values()]
    cs = collections.defaultdict(float)
    for c in allc:
        cs[c["stage"]] += c["cost"] or 0
    summ["cost"] = dict(total=round(sum(cs.values()), 6), by_stage={k: round(v, 6) for k, v in sorted(cs.items())},
                        by_panel={p: round(R.ledger_total(exp / p), 6) for p in R.PANELS},
                        mean_by_stage={k: round(v / sum(c["stage"] == k for c in allc), 6) for k, v in sorted(cs.items())})
    summ["calls"] = len(allc)
    summ["retries"] = sum(c.get("retries") or 0 for c in allc)
    summ["retry_statuses"] = dict(collections.Counter(str(a.get("status")) for c in allc for a in (c.get("attempts") or [])[:-1]))
    summ["failures"] = sum(len(jl(exp / p / "raw" / "failures.jsonl")) for p in R.PANELS)
    summ["reasoning_tokens"] = {k: int(sum(c.get("reasoning_tokens") or 0 for c in allc if c["stage"] == k)) for k in sorted(cs)}
    ck = checks(exp, stores, status)
    summ["checks_passed"], summ["checks_total"] = sum(c["ok"] for c in ck), len(ck)
    (exp / "results" / "summary.json").write_text(json.dumps(summ, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (exp / "results" / "CHECKS.md").write_text("# Experiment 63 checks\n\n| Check | Result | Detail |\n|---|---|---|\n" +
                                               "".join(f"| {c['check']} | {'PASS' if c['ok'] else 'FAIL'} | {c['detail']} |\n" for c in ck) +
                                               f"\n{summ['checks_passed']}/{summ['checks_total']} pass.\n", encoding="utf-8", newline="\n")
    return summ

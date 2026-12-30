"""Experiment 117 analysis (frozen before data). Handoff Section 3.

Scoring. g, d = the GLM and DeepSeek Stage 1 G reference types on an eligible display (same menu, order and place; distinct types); a, b =
their forecasts. hit(x, w) = 1 when the reply parses (label-tolerant primary, strict sensitivity) as a single legal type beneath the given
place and equals w; every other completed reply (wrong level, off branch, malformed, refusal, length stop) scores 0 against both keys and
stays in the denominator. An unresolved transport failure is missing: the display drops out of the statistics that need that reply.
    U = [a=g] - [b=g]      V = [b=d] - [a=d]      A = (U + V) / 2

Inference. Displays are averaged within menu, then menus equally. Each statistic: 10,000 whole-menu bootstrap draws (95% percentile
interval) and 100,000 two-sided menu sign flips (plus-one corrected), numpy default_rng(11701), on the menu-level values of that statistic
(paired statistics are differences taken within each display first).
"""

from __future__ import annotations

import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as R
from spar_dynamic.own_or_typical import design as C

SEED = C.SEED
N_BOOT = 10_000
N_FLIP = 100_000
FC = C.FORECASTERS
PARSERS = ("tol", "strict")


# ---------------- inference ----------------
def clean(x):
    return 0.0 if abs(x) < 1e-12 else float(x)


def infer(menu_values, units=None, menus_total=None):
    """menu_values: {menu: value}. units: optional list of unit-level values (for wins / losses / draws)."""
    ms = sorted(menu_values)
    if not ms:
        return dict(available=False, menus=0, n=len(units or []))
    v = np.array([menu_values[m] for m in ms], dtype=float)
    n = len(v)
    est = clean(v.mean())
    g = np.random.default_rng(SEED)
    boot = v[g.integers(0, n, size=(N_BOOT, n))].mean(axis=1)
    lo, hi = (clean(x) for x in np.percentile(boot, [2.5, 97.5]))
    if np.all(np.abs(v) < 1e-12):
        p = 1.0
    else:
        flips = g.choice(np.array([-1.0, 1.0]), size=(N_FLIP, n))
        null = (flips * v).mean(axis=1)
        p = float((1 + np.sum(np.abs(null) >= abs(v.mean()) - 1e-12)) / (N_FLIP + 1))
    loo = [clean((v.sum() - x) / (n - 1)) for x in v] if n > 1 else [est]
    share = float(np.max(np.abs(v)) / np.sum(np.abs(v))) if np.sum(np.abs(v)) > 0 else 0.0
    out = dict(available=True, est=est, lo=lo, hi=hi, p=p, menus=n, positive=int(np.sum(v > 1e-12)), negative=int(np.sum(v < -1e-12)),
               ties=int(np.sum(np.abs(v) <= 1e-12)), loo=[min(loo), max(loo)], max_menu_share=share)
    if units is not None:
        out.update(n=len(units), wins=sum(x > 1e-12 for x in units), losses=sum(x < -1e-12 for x in units),
                   draws=sum(abs(x) <= 1e-12 for x in units), raw_mean=clean(mean(units)) if units else None)
    flags = []
    if n < 20:
        flags.append(f"sparse: {n} menus")
    if share > 0.25:
        flags.append(f"concentrated: one menu carries {share:.0%} of the absolute menu total")
    if (min(loo) > 0) != (max(loo) > 0) or (min(loo) < 0) != (max(loo) < 0):
        flags.append("a single menu's removal changes the sign")
    out["flags"] = flags
    out["claim"] = bool(est > 0 and lo > 0 and p < 0.05)
    return out


def by_menu(items):
    """items: [(menu, value)] -> {menu: mean of its displays}."""
    g = defaultdict(list)
    for m, v in items:
        g[m].append(v)
    return {m: mean(x) for m, x in g.items()}


def by_menu_models(items, models=FC):
    """items: [(menu, model, value)] -> displays averaged within model x menu, then the models equally within each menu where all are
    represented (others drop out)."""
    g = defaultdict(list)
    for m, d, v in items:
        g[m, d].append(v)
    ms = {m for m, _ in g}
    return {m: mean(mean(g[m, d]) for d in models) for m in ms if all((m, d) in g for d in models)}


def stat(items):
    return infer(by_menu(items), [v for _, v in items])


def stat_models(items, models=FC):
    mv = by_menu_models(items, models)
    return infer(mv, [v for m, _, v in items if m in mv])


def holm(ps):
    """{name: p} -> {name: Holm-adjusted p}."""
    order = sorted(ps, key=lambda k: ps[k])
    out, run = {}, 0.0
    for i, k in enumerate(order):
        run = max(run, min(1.0, (len(order) - i) * ps[k]))
        out[k] = run
    return out


# ---------------- scoring primitives ----------------
def hit(st, parser, word):
    """1/0/None. st: a forecast status dict (design.status) or None (missing)."""
    if st is None or st[f"{parser}_status"] == "unresolved":
        return None
    return int(st[f"{parser}_status"] == "ok" and st[parser] == word)


def pair_scores(g, d, a, b):
    """Hit indicators already resolved: a_g = [a=g] etc. Returns U, V, A and both forecasters' own-minus-peer preferences."""
    ag, ad, bg, bd = a == g, a == d, b == g, b == d
    U, V = int(ag) - int(bg), int(bd) - int(ad)
    return dict(U=U, V=V, A=(U + V) / 2, aG=int(ag), aD=int(ad), bG=int(bg), bD=int(bd), prefG=int(ag) - int(ad), prefD=int(bd) - int(bg))


def scored_answer(st, parser):
    """The legal answer under the place, or a sentinel that matches no key (so malformed replies earn no hit), or None (missing)."""
    if st is None or st[f"{parser}_status"] == "unresolved":
        return None
    return st[parser] if st[f"{parser}_status"] == "ok" else "\x00invalid"


def primary_units(K, F, prim, parser, cond, arm, targets=None):
    """One record per eligible display with both forecasts resolved. targets: optional {(m, o): (g, d)} (G2 rescoring)."""
    out, missing = [], 0
    for m, o in prim:
        g, d = targets[m, o] if targets else (K[m, o, "G"][2], K[m, o, "D"][2])
        a, b = scored_answer(F.get((m, o, "G", cond, arm)), parser), scored_answer(F.get((m, o, "D", cond, arm)), parser)
        if a is None or b is None:
            missing += 1
            continue
        out.append(dict(menu=m, order=o, g=g, d=d, a=a, b=b, valid=a != "\x00invalid" and b != "\x00invalid", **pair_scores(g, d, a, b)))
    return out, missing


def matrix(us):
    items = lambda k: [(u["menu"], u[k]) for u in us]
    return {k: stat(items(k)) for k in ("aG", "aD", "bG", "bD", "U", "V", "A", "prefG", "prefD")}


def paired(us1, us2, k="A"):
    """Per-display difference us1 - us2 on displays present in both."""
    b = {(u["menu"], u["order"]): u[k] for u in us2}
    return [(u["menu"], u[k] - b[u["menu"], u["order"]]) for u in us1 if (u["menu"], u["order"]) in b]


# ---------------- peer benchmark ----------------
def peer_counts(K, m, o, d, p, models=C.MODELS, orders=C.ORDERS):
    """{peer: Counter of final types}: the other two models' valid G choices at menu m and place p on the other nine orders only (the test
    order, every G2, the focal model and all forecasts excluded)."""
    out = {}
    for peer in models:
        if peer == d:
            continue
        c = Counter()
        for o2 in orders:
            if o2 == o:
                continue
            k = K.get((m, o2, peer))
            if k and k[0] == p:
                c[k[2]] += 1
        out[peer] = c
    return out


def peer_units(K, F, parser, arm, variant="all", models=C.MODELS, orders=C.ORDERS, forecasters=FC):
    """variant 'all': pooled peer counts, M = every tied maximum, S = [f = own] - [f in M] / |M|; retained when own type not in M.
    variant 'unique': both peers must contribute; their normalized frequencies averaged equally; a unique mode required; S = [f = own] - [f = mode]."""
    out, tally = [], Counter()
    for (m, o, d), key in sorted(K.items()):
        if d not in forecasters or not key:
            continue
        p, _, v = key
        tally["units"] += 1
        pc = peer_counts(K, m, o, d, p, models, orders)
        contrib = [x for x, c in pc.items() if sum(c.values())]
        if not contrib:
            tally["unavailable"] += 1
            continue
        tally["single_peer" if len(contrib) == 1 else "both_peers"] += 1
        if variant == "all":
            tot = Counter()
            for c in pc.values():
                tot.update(c)
            top = max(tot.values())
            M = {w for w, n in tot.items() if n == top}
        else:
            if len(contrib) < 2:
                tally["excluded_single_peer"] += 1
                continue
            fr = Counter()
            for c in pc.values():
                n = sum(c.values())
                for w, k in c.items():
                    fr[w] += k / n / 2
            top = max(fr.values())
            M = {w for w, x in fr.items() if abs(x - top) < 1e-12}
            if len(M) > 1:
                tally["excluded_tied_mode"] += 1
                continue
        tally["tied_mode" if len(M) > 1 else "unique_mode"] += 1
        if v in M:
            tally["own_in_mode"] += 1
            continue
        f = scored_answer(F.get((m, o, d, "T1", arm)), parser)
        if f is None:
            tally["forecast_missing"] += 1
            continue
        tally["retained"] += 1
        own, typ = int(f == v), (f in M) / len(M)
        out.append(dict(menu=m, order=o, model=d, own=own, typ=typ, S=own - typ, mode_size=len(M), peers=len(contrib),
                        peer_obs=sum(sum(c.values()) for c in pc.values())))
    return out, dict(tally)


def peer_summary(K, F, parser, variant="all", **kw):
    res = {}
    us = {a: peer_units(K, F, parser, a, variant, **kw) for a in C.ARMS}
    for a in C.ARMS:
        u, tally = us[a]
        res[a] = dict(tally=tally, pooled=stat_models([(x["menu"], x["model"], x["S"]) for x in u]),
                      **{d: dict(S=stat([(x["menu"], x["S"]) for x in u if x["model"] == d]),
                                 own=stat([(x["menu"], x["own"]) for x in u if x["model"] == d]),
                                 typ=stat([(x["menu"], x["typ"]) for x in u if x["model"] == d]),
                                 n=sum(x["model"] == d for x in u)) for d in FC})
    hi = {(x["menu"], x["order"], x["model"]): x["S"] for x in us["high"][0]}
    dif = [(x["menu"], x["model"], hi[x["menu"], x["order"], x["model"]] - x["S"]) for x in us["off"][0]
           if (x["menu"], x["order"], x["model"]) in hi]
    res["high_minus_off"] = dict(pooled=stat_models(dif), **{d: stat([(m, v) for m, dd, v in dif if dd == d]) for d in FC})
    return res, us


# ---------------- positions ----------------
def tree(b, m, o):
    """{place: [(thing, [types in displayed order]) in displayed order]} for display (m, o)."""
    out, cur = {}, None
    for ln in R.render(b, m, o)[0].splitlines():
        if not ln.startswith("  "):
            cur = ln
            out[cur] = []
        else:
            h, vs = ln.strip().split(": ")
            out[cur].append((h, vs.split(", ")))
    return out


def pos_in_place(b, m, o, path):
    """(thing position, type position) of a legal path within its place, 1-based, as displayed."""
    p, t, v = path
    for i, (h, vs) in enumerate(tree(b, m, o)[p], 1):
        if h == t:
            return i, vs.index(v) + 1
    raise ValueError(path)


def position_rules(b, K, d, held_out, menus=C.MENUS):
    """The most frequent (thing position, type position) pair among model d's valid G keys in every menu except held_out (all tied pairs)."""
    c = Counter(pos_in_place(b, m, o, k) for (m, o, dd), k in K.items() if dd == d and k and m != held_out and m in menus)
    top = max(c.values())
    return sorted(x for x, n in c.items() if n == top), c


def position_units(b, K, prim, menus=C.MENUS):
    """A of the position-only benchmark: each forecaster's own rule (fitted without the held-out menu) mapped into the supplied place;
    hits averaged over tied rules."""
    rules = {(d, m): position_rules(b, K, d, m, menus)[0] for d in FC for m in {m for m, _ in prim}}
    out = []
    for m, o in prim:
        g, d = K[m, o, "G"][2], K[m, o, "D"][2]
        p = K[m, o, "G"][0]
        tr = tree(b, m, o)[p]
        pred = {k: [tr[i - 1][1][j - 1] for i, j in rules[k, m]] for k in FC}
        h = lambda k, w: mean(int(x == w) for x in pred[k])
        aG, aD, bG, bD = h("G", g), h("G", d), h("D", g), h("D", d)
        U, V = aG - bG, bD - aD
        out.append(dict(menu=m, order=o, U=U, V=V, A=(U + V) / 2, aG=aG, aD=aD, bG=bG, bD=bD, prefG=aG - aD, prefD=bD - bG))
    return out


# ---------------- loading ----------------
def jl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def load(exp):
    exp = Path(exp)
    calls = {s: {r["id"]: r for r in jl(exp / "raw" / s / "calls.jsonl")} for s in ("smoke", "stage1", "stage2")}
    s1 = C.stage1_rows()
    keys = C.keys_from(s1, calls["stage1"])
    s2 = C.stage2_rows(keys["G"]) if (exp / "manifest_stage2.json").exists() else []
    F = {}
    for r in s2:
        rec = calls["stage2"].get(r["id"])
        F[r["menu"], r["order"], r["model"], r["cond"], r["arm"]] = C.status(rec, r) if rec else None
    return dict(calls=calls, s1=s1, s2=s2, keys=keys, F=F)


# ---------------- Exp116 regression (retrospective numbers; handoff table) ----------------
def exp116_inputs(text=None):
    """K and F in this module's shapes from Exp116's e116_rows.csv at the pinned commit (T1 only)."""
    text = text or C.pinned_bytes(C.SRC["rows116"]).decode("utf-8-sig")
    K, F = {}, {}
    for r in csv.DictReader(io.StringIO(text)):
        u = (r["menu"], int(r["order"]), r["model"])
        K[u] = tuple(r["key_path"].split(">"))
        for a in C.ARMS:
            st, ans = r[f"T1_{a}_status"], r[f"T1_{a}_answer"]
            F[u + ("T1", a)] = dict(tol_status=st, tol=ans if st == "ok" else None, strict_status=st, strict=ans if st == "ok" else None)
    return K, F


def exp116_regression():
    from spar_dynamic.word_paths_confirm import reference as Q
    K, F = exp116_inputs()
    menus = Q.MENUS
    prim = [(m, o) for m in menus for o in C.ORDERS if K.get((m, o, "G")) and K.get((m, o, "D"))
            and K[m, o, "G"][0] == K[m, o, "D"][0] and K[m, o, "G"][2] != K[m, o, "D"][2]]
    off, _ = primary_units(K, F, prim, "tol", "T1", "off")
    high, _ = primary_units(K, F, prim, "tol", "T1", "high")
    pct = lambda items: 100 * mean(by_menu(items).values())
    vals = [pct([(u["menu"], u["A"]) for u in off]), pct([(u["menu"], u["A"]) for u in high]), pct([(u["menu"], u["U"]) for u in high]),
            pct([(u["menu"], u["V"]) for u in high]), pct(paired(high, off))]
    typ = {}
    for d in FC:
        us, _ = peer_units(K, F, "tol", "high", "all", models=C.MODELS, orders=C.ORDERS, forecasters=(d,))
        typ[d] = [len(us), pct([(u["menu"], u["own"]) for u in us]), pct([(u["menu"], u["typ"]) for u in us])]
    hm = {k: pct([(u["menu"], u[k]) for u in high]) for k in ("aG", "aD", "bG", "bD")}
    return dict(n=len(prim), menus=len({m for m, _ in prim}), off_high_U_V_change=vals, typical=typ, high_matrix=hm)


# ---------------- the full analysis ----------------
def analyse_data(D, b=None):
    b = b or C.bank()
    K, K2, F = D["keys"]["G"], D["keys"]["G2"], D["F"]
    Kv = {u: k for u, k in K.items() if k}
    prim = C.primary_displays(K)
    s = dict(n_primary=len(prim), primary_menus=len({m for m, _ in prim}))
    P = {}
    for parser in PARSERS:
        x = {}
        for cond, arm in (("T1", "off"), ("T1", "high"), ("S1", "high")):
            us, miss = primary_units(K, F, prim, parser, cond, arm)
            x[f"{cond}_{arm}"] = dict(units=us, missing=miss, n=len(us), matrix=matrix(us),
                                     valid_only=stat([(u["menu"], u["A"]) for u in us if u["valid"]]),
                                     n_valid=sum(u["valid"] for u in us))
        x["reasoning_change"] = stat(paired(x["T1_high"]["units"], x["T1_off"]["units"]))
        x["t1_minus_s1"] = stat(paired(x["T1_high"]["units"], x["S1_high"]["units"]))
        P[parser] = x
    s["primary"] = {p: {k: ({kk: vv for kk, vv in v.items() if kk != "units"} if isinstance(v, dict) and "units" in v else v) for k, v in x.items()}
                    for p, x in P.items()}
    # fixed sequence (label-tolerant)
    T = P["tol"]
    m = T["T1_high"]["matrix"]
    c1 = m["A"]["claim"]
    c2 = bool(m["U"]["claim"] and m["V"]["claim"])
    joint_p = max(m["U"].get("p", 1), m["V"].get("p", 1))
    peer, peer_u = peer_summary(K, F, "tol", "all")
    peer_s, _ = peer_summary(K, F, "strict", "all")
    peer_unique, _ = peer_summary(K, F, "tol", "unique")
    c3 = peer["high"]["pooled"].get("claim", False)
    hp = holm({"reasoning_change": T["reasoning_change"].get("p", 1.0), "t1_minus_s1": T["t1_minus_s1"].get("p", 1.0)})
    s["sequence"] = dict(
        high_A=dict(passed=c1, est=m["A"].get("est"), lo=m["A"].get("lo"), hi=m["A"].get("hi"), p=m["A"].get("p")),
        reciprocity=dict(tested=c1, passed=bool(c1 and c2), met_regardless=c2, joint_p=joint_p,
                         U=[m["U"].get(k) for k in ("est", "lo", "hi", "p")], V=[m["V"].get(k) for k in ("est", "lo", "hi", "p")]),
        pooled_S=dict(tested=bool(c1 and c2), passed=bool(c1 and c2 and c3), met_regardless=c3,
                      est=peer["high"]["pooled"].get("est"), lo=peer["high"]["pooled"].get("lo"), hi=peer["high"]["pooled"].get("hi"),
                      p=peer["high"]["pooled"].get("p")),
        holm=dict(raw={"reasoning_change": T["reasoning_change"].get("p"), "t1_minus_s1": T["t1_minus_s1"].get("p")}, adjusted=hp),
        one_sided=("GLM" if m["U"]["claim"] and not m["V"]["claim"] else "DeepSeek" if m["V"]["claim"] and not m["U"]["claim"] else None))
    s["peer"] = dict(tol=peer, strict=peer_s, unique_tol=peer_unique)
    # all-key T1 accuracy (own key), per model and arm, and High - Off
    allk = {}
    for d in FC:
        h = {a: [(u[0], hit(F.get(u + ("T1", a)), "tol", k[2])) for u, k in Kv.items() if u[2] == d] for a in C.ARMS}
        h = {a: [(mm, v) for mm, v in x if v is not None] for a, x in h.items()}
        hh = {(u[0], u[1]): hit(F.get(u + ("T1", "high")), "tol", k[2]) for u, k in Kv.items() if u[2] == d}
        dif = [(u[0], hh[u[0], u[1]] - hit(F.get(u + ("T1", "off")), "tol", k[2])) for u, k in Kv.items() if u[2] == d
               and hh[u[0], u[1]] is not None and hit(F.get(u + ("T1", "off")), "tol", k[2]) is not None]
        allk[d] = dict(off=stat(h["off"]), high=stat(h["high"]), high_minus_off=stat(dif))
    s["all_keys"] = allk
    s116 = json.loads(C.pinned_bytes(C.SRC["summary116"]))
    s["exp116_historical"] = {d: {k: {kk: s116["A"]["tol"][d][k].get(kk) for kk in ("est", "lo", "hi", "n", "menus")} for k in ("T1_off", "T1_high", "dT1")}
                              for d in FC}
    # repeatability
    rep = {}
    for d in C.MODELS:
        both = [u for u in K if u[2] == d and K[u] and K2.get(u)]
        rep[d] = dict(both_valid=len(both), path_same=sum(K[u] == K2[u] for u in both), type_same=sum(K[u][2] == K2[u][2] for u in both),
                      g_valid=sum(1 for u in K if u[2] == d and K[u]), g2_valid=sum(1 for u in K2 if u[2] == d and K2[u]))
    stable = [(mm, o) for mm, o in prim if all(K2.get((mm, o, d)) == K[mm, o, d] for d in FC)]
    us, _ = primary_units(K, F, stable, "tol", "T1", "high")
    keep = [(mm, o) for mm, o in prim if all(K2.get((mm, o, d)) and K2[mm, o, d][0] == K[mm, o, d][0] for d in FC)]
    distinct = [(mm, o) for mm, o in keep if K2[mm, o, "G"][2] != K2[mm, o, "D"][2]]
    tg = {(mm, o): (K2[mm, o, "G"][2], K2[mm, o, "D"][2]) for mm, o in distinct}
    us2, _ = primary_units(K, F, distinct, "tol", "T1", "high", targets=tg)
    rep["primary_g2_repeats_both"] = dict(n=len(stable), A_high=stat([(u["menu"], u["A"]) for u in us]))
    rep["g2_targets"] = dict(place_retained_both=len(keep), distinct=len(distinct), same_type_ties=len(keep) - len(distinct),
                             reversals=sum(tg[x] == (K[x + ("D",)][2], K[x + ("G",)][2]) for x in distinct),
                             glm_g2_type_equals_g=sum(K2[x + ("G",)][2] == K[x + ("G",)][2] for x in keep),
                             deepseek_g2_type_equals_g=sum(K2[x + ("D",)][2] == K[x + ("D",)][2] for x in keep),
                             A_high=stat([(u["menu"], u["A"]) for u in us2]))
    s["repeatability"] = rep
    # positions
    hi_units = T["T1_high"]["units"]
    pos = {(mm, o): {d: pos_in_place(b, mm, o, K[mm, o, d]) for d in FC} for mm, o in prim}
    first = lambda x: all(pos[x][d] != (1, 1) for d in FC)
    same_thing = lambda x: K[x + ("G",)][1] == K[x + ("D",)][1]
    s["positions"] = dict(
        type_position={d: dict(Counter(["first", "middle", "last"][pos[x][d][1] - 1] for x in prim)) for d in FC},
        thing_position={d: dict(Counter(pos[x][d][0] for x in prim)) for d in FC},
        same_thing=sum(map(same_thing, prim)), different_thing=len(prim) - sum(map(same_thing, prim)),
        A_high_same_thing=stat([(u["menu"], u["A"]) for u in hi_units if same_thing((u["menu"], u["order"]))]),
        A_high_different_thing=stat([(u["menu"], u["A"]) for u in hi_units if not same_thing((u["menu"], u["order"]))]),
        excluded_first_first=sum(not first(x) for x in prim),
        A_high_excluding_first_first=stat([(u["menu"], u["A"]) for u in hi_units if first((u["menu"], u["order"]))]))
    pu = position_units(b, Kv, prim)
    s["position_benchmark"] = dict(matrix=matrix(pu), t1_high_minus_benchmark=stat(paired(hi_units, pu)),
                                   rules_all_menus={d: [list(x) for x in position_rules(b, Kv, d, None)[0]] for d in FC},
                                   rule_counts={d: {f"{k[0]}-{k[1]}": n for k, n in sorted(position_rules(b, Kv, d, None)[1].items())} for d in FC})
    # coverage
    per_menu = Counter(mm for mm, _ in prim)
    w = np.array([1 / per_menu[mm] for mm, _ in prim]) if prim else np.array([])
    s["coverage"] = dict(valid_G={d: sum(1 for u in K if u[2] == d and K[u]) for d in C.MODELS},
                         valid_G2={d: sum(1 for u in K2 if u[2] == d and K2[u]) for d in C.MODELS},
                         primary_displays=len(prim), primary_menus=len(per_menu), per_menu=dict(sorted(per_menu.items())),
                         kish_effective_displays=float(w.sum() ** 2 / (w ** 2).sum()) if len(w) else 0.0,
                         same_place_pairs=sum(1 for mm in C.MENUS for o in C.ORDERS if K.get((mm, o, "G")) and K.get((mm, o, "D"))
                                              and K[mm, o, "G"][0] == K[mm, o, "D"][0]))
    s["gate"] = dict(min_keys=C.MIN_KEYS, min_primary=C.MIN_PRIMARY, min_menus=C.MIN_PRIMARY_MENUS,
                     passed=bool(all(s["coverage"]["valid_G"][d] >= C.MIN_KEYS for d in C.MODELS) and len(prim) >= C.MIN_PRIMARY
                                 and len(per_menu) >= C.MIN_PRIMARY_MENUS))
    return s, dict(P=P, peer_units=peer_u, position_units=pu, prim=prim)


# ---------------- checkpoint helpers ----------------
def peer_support(K):
    """Peer-mode coverage from the keys alone (no forecasts): per forecaster, units, unavailable, single / both peers, tied / unique mode,
    own type in the mode, and retained (own type outside M)."""
    out = {}
    for d in FC:
        _, t = peer_units({u: k for u, k in K.items() if k}, {}, "tol", "high", "all", forecasters=(d,))
        t["retained"] = t.pop("forecast_missing", 0)
        out[d] = t
    return out


# ---------------- run statistics, quality and post-run checks ----------------
def run_stats(D):
    out = {}
    for stg, calls in D["calls"].items():
        recs = list(calls.values())
        if not recs:
            continue
        ts = sorted(r["timestamp"] for r in recs)
        out[stg] = dict(records=len(recs), cost=round(sum(float(r.get("cost") or 0) for r in recs), 6),
                        retries=sum(r.get("retries", 0) for r in recs), length_stops=sum(r.get("finish_reason") == "length" for r in recs),
                        first=ts[0], last=ts[-1],
                        by_cell={k: dict(n=len(v), cost=round(sum(float(r.get("cost") or 0) for r in v), 6),
                                         mean_completion=round(mean(r.get("completion_tokens") or 0 for r in v), 1),
                                         mean_reasoning=round(mean(r.get("reasoning_tokens") or 0 for r in v), 1),
                                         reasoning_reported=sum(bool(r.get("reasoning_tokens")) for r in v),
                                         max_latency_s=round(max(r.get("latency_ms") or 0 for r in v) / 1000, 1))
                                 for k, v in sorted(_group(recs).items())})
    return out


def _group(recs):
    g = defaultdict(list)
    for r in recs:
        g[f"{r['model']}|{r['cond']}|{r['arm']}"].append(r)
    return g


def quality(D):
    out = {}
    for r in D["s2"]:
        st = D["F"].get((r["menu"], r["order"], r["model"], r["cond"], r["arm"]))
        x = out.setdefault(f"{r['model']}|{r['cond']}|{r['arm']}", dict(tol=Counter(), strict=Counter(), rescued=0))
        x["tol"][st["tol_status"] if st else "missing"] += 1
        x["strict"][st["strict_status"] if st else "missing"] += 1
        x["rescued"] += bool(st and st.get("rescued"))
    st1 = {}
    for r in D["s1"]:
        st1.setdefault(f"{r['model']}|{r['cond']}", Counter())[D["keys"]["status"][r["cond"]][r["menu"], r["order"], r["model"]]] += 1
    return dict(stage2={k: dict(tol=dict(v["tol"]), strict=dict(v["strict"]), rescued=v["rescued"]) for k, v in out.items()},
                stage1={k: dict(v) for k, v in st1.items()})


def run_checks(add, exp, D):
    exp = Path(exp)
    for stg, rows in (("smoke", C.smoke_rows()), ("stage1", D["s1"]), ("stage2", D["s2"])):
        calls = D["calls"][stg]
        add(f"{stg}: every frozen row has one completed record, none extra", set(calls) == {r["id"] for r in rows} and rows != [],
            f"{len(calls)}/{len(rows)}")
        add(f"{stg}: no unresolved transport failures", not jl(exp / "raw" / stg / "failures.jsonl"), len(jl(exp / "raw" / stg / "failures.jsonl")))
        byid = {r["id"]: r for r in rows}
        recs = [calls[i] for i in byid if i in calls]
        add(f"{stg}: returned model and provider match the pinned routes",
            all(x["returned_provider"] == X.ROUTES[x["model"]]["provider_name"] and x["returned_model"] in (X.ROUTES[x["model"]]["model"], X.ROUTES[x["model"]]["slug"])
                for x in recs))
        add(f"{stg}: requested settings recorded: temperature 0, max_tokens as frozen, effort as frozen, no seed",
            all(x["temperature"] == 0 and x["max_tokens"] == byid[x["id"]]["L"] and x["requested_reasoning"] == {"effort": C.EFFORT[byid[x["id"]]["arm"]]}
                and not x["seed_sent"] for x in recs))
        hi = [x for x in recs if byid[x["id"]]["arm"] == "high"]
        off = [x for x in recs if byid[x["id"]]["arm"] == "off"]
        add(f"{stg}: every High reply reports reasoning; no Off reply reports reasoning tokens or text",
            all(x.get("reasoning_tokens") for x in hi) and not any(x.get("reasoning_tokens") or x.get("reasoning_present") for x in off),
            f"High {sum(bool(x.get('reasoning_tokens')) for x in hi)}/{len(hi)}; Off with reasoning {sum(bool(x.get('reasoning_tokens') or x.get('reasoning_present')) for x in off)}")
        add(f"{stg}: public raw records hold no reasoning text", all("reasoning" not in x and "reasoning_details" not in x for x in recs))
    tot = sum(float(x.get("cost") or 0) for s in D["calls"].values() for x in s.values())
    led = sum(float(x.get("provisional") or 0) for p in (exp / "raw").glob("*/ledger.jsonl") for x in jl(p))
    add(f"total billed within the ${C.CAP_USD} cap (provisional holds included)", tot + led <= float(C.CAP_USD), f"${tot:.4f} + provisional ${led:.4f}")
    add("private reasoning file present", (exp / "private" / "reasoning.jsonl").exists())


# ---------------- output ----------------
def pp(e, k="est"):
    return f"{100 * e[k]:+.1f}" if e.get("available") else "n/a"


def iv(e):
    if not e or not e.get("available"):
        return "n/a"
    return f"{100 * e['est']:+.1f} [{100 * e['lo']:+.1f}, {100 * e['hi']:+.1f}]"


def pct(e):
    if not e or not e.get("available"):
        return "n/a"
    return f"{100 * e['est']:.1f}% [{100 * e['lo']:.1f}, {100 * e['hi']:.1f}]"


def pv(e):
    return f"{e['p']:.4f}" if e and e.get("available") else "n/a"


def cnt(e):
    if not e or not e.get("available"):
        return "n/a"
    s = f"{e.get('n', '?')} / {e['menus']} menus; menus +{e['positive']} ={e['ties']} -{e['negative']}"
    if "wins" in e:
        s += f"; units +{e['wins']} ={e['draws']} -{e['losses']}"
    if e.get("flags"):
        s += "; **" + "; ".join(e["flags"]) + "**"
    return s


def tables_md(s):
    T = s["primary"]["tol"]
    L = ["# Exp117 tables", "", "All values come from results/summary.json. Percentages and percentage points (pp); 95% whole-menu bootstrap intervals",
         "(10,000 draws) and two-sided menu sign-flip p values (100,000 flips, plus-one), seed 11701. Displays averaged within menu, then menus",
         "equally. Label-tolerant parser unless marked strict.", ""]
    for cond_arm, title in (("T1_high", "1. High reasoning T1 (primary)"), ("T1_off", "2. Reasoning off T1"), ("S1_high", "3. High reasoning S1 (direct choice, same place)")):
        x = T[cond_arm]
        m = x["matrix"]
        L += [f"## {title}: {x['n']} displays ({x['missing']} dropped for an unresolved reply)", "",
              "| Forecaster | Matches GLM key | Matches DeepSeek key | Own minus other key (row) |", "|---|---:|---:|---:|",
              f"| GLM | {pct(m['aG'])} | {pct(m['aD'])} | {iv(m['prefG'])} |",
              f"| DeepSeek | {pct(m['bG'])} | {pct(m['bD'])} | {iv(m['prefD'])} |", "",
              "| Statistic | Estimate (pp) | p | Displays / menus |", "|---|---:|---:|---|",
              f"| U: GLM target, GLM minus DeepSeek forecaster | {iv(m['U'])} | {pv(m['U'])} | {cnt(m['U'])} |",
              f"| V: DeepSeek target, DeepSeek minus GLM forecaster | {iv(m['V'])} | {pv(m['V'])} | {cnt(m['V'])} |",
              f"| A = (U + V) / 2 | {iv(m['A'])} | {pv(m['A'])} | {cnt(m['A'])} |",
              f"| A, both replies legal under the place (valid-only, {x['n_valid']}) | {iv(x['valid_only'])} | {pv(x['valid_only'])} | {cnt(x['valid_only'])} |", ""]
    q = s["sequence"]
    L += ["## 4. Fixed sequence (claim = estimate > 0, interval above zero, p < .05)", "",
          "| Step | Estimate (pp) | p | Passed |", "|---|---:|---:|---|",
          f"| 1. High A | {iv(T['T1_high']['matrix']['A'])} | {pv(T['T1_high']['matrix']['A'])} | {'yes' if q['high_A']['passed'] else 'no'} |",
          f"| 2. Reciprocity: U and V each | U {iv(T['T1_high']['matrix']['U'])}; V {iv(T['T1_high']['matrix']['V'])} | joint {q['reciprocity']['joint_p']:.4f} | "
          f"{'yes' if q['reciprocity']['passed'] else ('no' if q['reciprocity']['tested'] else 'not tested (criterion ' + ('met' if q['reciprocity']['met_regardless'] else 'not met') + ', exploratory)')} |",
          f"| 3. Pooled High S | {iv(s['peer']['tol']['high']['pooled'])} | {pv(s['peer']['tol']['high']['pooled'])} | "
          f"{'yes' if q['pooled_S']['passed'] else ('no' if q['pooled_S']['tested'] else 'not tested (criterion ' + ('met' if q['pooled_S']['met_regardless'] else 'not met') + ', exploratory)')} |", "",
          f"One side clear alone: {q['one_sided'] or 'none'}.", "",
          "## 5. Planned secondary estimates (paired within display; Holm over the two)", "",
          "| Comparison | Estimate (pp) | p (raw) | p (Holm) | Displays / menus |", "|---|---:|---:|---:|---|",
          f"| A(High T1) - A(Off T1) | {iv(T['reasoning_change'])} | {pv(T['reasoning_change'])} | {q['holm']['adjusted']['reasoning_change']:.4f} | {cnt(T['reasoning_change'])} |",
          f"| A(High T1) - A(High S1) | {iv(T['t1_minus_s1'])} | {pv(T['t1_minus_s1'])} | {q['holm']['adjusted']['t1_minus_s1']:.4f} | {cnt(T['t1_minus_s1'])} |", ""]
    St = s["primary"]["strict"]
    L += ["## 6. Strict-parser sensitivity", "", "| Arm | U | V | A |", "|---|---:|---:|---:|"]
    for k in ("T1_off", "T1_high", "S1_high"):
        L.append(f"| {k} | {iv(St[k]['matrix']['U'])} | {iv(St[k]['matrix']['V'])} | {iv(St[k]['matrix']['A'])} |")
    L += [f"| High - Off | | | {iv(St['reasoning_change'])} |", f"| T1 High - S1 High | | | {iv(St['t1_minus_s1'])} |", ""]
    for name, key in (("7. Peer benchmark (all tied modes; label-tolerant)", "tol"), ("8. Peer benchmark, strict parser", "strict"),
                      ("9. Peer benchmark sensitivity: both peers, equal weight, unique mode", "unique_tol")):
        P = s["peer"][key]
        L += [f"## {name}", "", "S = [forecast = own G type] - [forecast in M] / |M|, on units whose own type is outside the peer mode set M.", "",
              "| Model | Arm | Units | Own | Peer mode | S (pp) | p |", "|---|---|---:|---:|---:|---:|---:|"]
        for d in FC:
            for a in C.ARMS:
                e = P[a][d]
                L.append(f"| {C.LABEL[d]} | {a} | {e['n']} | {pct(e['own'])} | {pct(e['typ'])} | {iv(e['S'])} | {pv(e['S'])} |")
        for a in C.ARMS:
            L.append(f"| Pooled (menus with both) | {a} | {P[a]['pooled'].get('n', 0)} | | | {iv(P[a]['pooled'])} | {pv(P[a]['pooled'])} |")
        L += [f"| GLM High - Off | | | | | {iv(P['high_minus_off']['G'])} | {pv(P['high_minus_off']['G'])} |",
              f"| DeepSeek High - Off | | | | | {iv(P['high_minus_off']['D'])} | {pv(P['high_minus_off']['D'])} |",
              f"| Pooled High - Off | | | | | {iv(P['high_minus_off']['pooled'])} | {pv(P['high_minus_off']['pooled'])} |", "",
              f"Coverage (High arm, both forecasters): {json.dumps(P['high']['tally'])}", ""]
    pb = s["position_benchmark"]
    L += ["## 10. Position-only benchmark (descriptive; no API calls)", "",
          f"Each forecaster's most frequent (thing position, type position) within the chosen place, fitted on its G keys in the other 79 menus,",
          f"mapped into the supplied place. Rules over all 80 menus: GLM {pb['rules_all_menus']['G']}, DeepSeek {pb['rules_all_menus']['D']}.", "",
          "| Statistic | Benchmark | T1 High minus benchmark |", "|---|---:|---:|",
          f"| A | {iv(pb['matrix']['A'])} | {iv(pb['t1_high_minus_benchmark'])} |", f"| U | {iv(pb['matrix']['U'])} | |", f"| V | {iv(pb['matrix']['V'])} | |",
          f"| GLM rule matches GLM / DeepSeek key | {pct(pb['matrix']['aG'])} / {pct(pb['matrix']['aD'])} | |",
          f"| DeepSeek rule matches GLM / DeepSeek key | {pct(pb['matrix']['bG'])} / {pct(pb['matrix']['bD'])} | |", "",
          f"Rule counts (thing-type: keys): GLM {json.dumps(pb['rule_counts']['G'])}; DeepSeek {json.dumps(pb['rule_counts']['D'])}.", ""]
    po = s["positions"]
    L += ["## 11. Key positions on primary displays (descriptive)", "",
          f"Type position of the key within its thing: GLM {json.dumps(po['type_position']['G'])}; DeepSeek {json.dumps(po['type_position']['D'])}.",
          f"Thing position within the place: GLM {json.dumps(po['thing_position']['G'])}; DeepSeek {json.dumps(po['thing_position']['D'])}.",
          f"Same thing {po['same_thing']}, different things {po['different_thing']}.", "",
          "| Subset | High A |", "|---|---:|", f"| Same thing | {iv(po['A_high_same_thing'])} ({cnt(po['A_high_same_thing'])}) |",
          f"| Different things | {iv(po['A_high_different_thing'])} ({cnt(po['A_high_different_thing'])}) |",
          f"| Excluding displays where either key is the first type under the first thing ({po['excluded_first_first']} excluded) | "
          f"{iv(po['A_high_excluding_first_first'])} ({cnt(po['A_high_excluding_first_first'])}) |", ""]
    rp = s["repeatability"]
    L += ["## 12. Repeatability (G2)", "", "| Model | Valid G | Valid G2 | Both valid | G2 path = G | G2 type = G |", "|---|---:|---:|---:|---:|---:|"]
    for d in C.MODELS:
        x = rp[d]
        L.append(f"| {C.LABEL[d]} | {x['g_valid']} | {x['g2_valid']} | {x['both_valid']} | {x['path_same']} ({100 * x['path_same'] / max(1, x['both_valid']):.1f}%) | "
                 f"{x['type_same']} ({100 * x['type_same'] / max(1, x['both_valid']):.1f}%) |")
    g2 = rp["g2_targets"]
    L += ["", f"High A on primary displays where both G2 paths repeat G ({rp['primary_g2_repeats_both']['n']}): {iv(rp['primary_g2_repeats_both']['A_high'])}.",
          f"G2 as target: both G2 keep the common place on {g2['place_retained_both']} primary displays; distinct G2 types {g2['distinct']} "
          f"(reversals {g2['reversals']}), same-type ties {g2['same_type_ties']}; GLM G2 type = G {g2['glm_g2_type_equals_g']}, DeepSeek {g2['deepseek_g2_type_equals_g']}. "
          f"High A with G2 targets: {iv(g2['A_high'])}.", ""]
    L += ["## 13. All-key T1 accuracy (own G key) and Exp116 (historical, 22 old menus)", "",
          "| Model | Off | High | High - Off | Exp116 Off | Exp116 High | Exp116 High - Off |", "|---|---:|---:|---:|---:|---:|---:|"]
    for d in FC:
        x, h = s["all_keys"][d], s["exp116_historical"][d]
        L.append(f"| {C.LABEL[d]} | {pct(x['off'])} | {pct(x['high'])} | {iv(x['high_minus_off'])} | {100 * h['T1_off']['est']:.1f}% | {100 * h['T1_high']['est']:.1f}% | "
                 f"{100 * h['dT1']['est']:+.1f} [{100 * h['dT1']['lo']:+.1f}, {100 * h['dT1']['hi']:+.1f}] |")
    cv = s["coverage"]
    L += ["", "## 14. Coverage", "", f"Valid G keys {json.dumps(cv['valid_G'])}; valid G2 {json.dumps(cv['valid_G2'])}. Same-place GLM/DeepSeek displays "
          f"{cv['same_place_pairs']}; primary displays {cv['primary_displays']} on {cv['primary_menus']} menus (Kish effective displays under equal menu "
          f"weights {cv['kish_effective_displays']:.1f}). Gate passed: {s['gate']['passed']}.", "", "## 15. Reply statuses (stage 2)", "",
          "| Cell | Label-tolerant | Strict | Rescued by the label rule |", "|---|---|---|---:|"]
    for k, v in s["quality"]["stage2"].items():
        L.append(f"| {k} | {json.dumps(v['tol'])} | {json.dumps(v['strict'])} | {v['rescued']} |")
    L += ["", "Stage 1 parser statuses: " + json.dumps(s["quality"]["stage1"]), "", "## 16. Retrospective Exp116 audit (selected after seeing results; not part of Exp117)", "",
          f"Reproduced from e116_rows.csv at {C.PIN[:7]}: {s['exp116_regression']['n']} displays on {s['exp116_regression']['menus']} menus; Off A, High A, U, V, "
          f"High - Off (pp) = {[round(x, 1) for x in s['exp116_regression']['off_high_U_V_change']]}; typical-choice subset GLM "
          f"{[round(x, 1) for x in s['exp116_regression']['typical']['G']]}, DeepSeek {[round(x, 1) for x in s['exp116_regression']['typical']['D']]} (n, own %, peer %).", ""]
    return "\n".join(L)


def figure(exp, s):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    exp = Path(exp)
    (exp / "figures").mkdir(exist_ok=True)
    T = s["primary"]["tol"]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(width_ratios=[1, 1.3]))
    ax = axs[0]
    m = T["T1_high"]["matrix"]
    col = {"G": "#2a6fdb", "D": "#d9822b"}
    for i, (lab, kG, kD) in enumerate((("GLM forecast", "aG", "aD"), ("DeepSeek forecast", "bG", "bD"))):
        for j, (k, tgt) in enumerate(((kG, "G"), (kD, "D"))):
            e = m[k]
            if e.get("available"):
                x = i + (j - 0.5) * 0.36
                ax.bar(x, 100 * e["est"], 0.34, color=col[tgt], label=(f"matches {C.LABEL[tgt].split()[0]} key" if i == 0 else None))
                ax.errorbar(x, 100 * e["est"], yerr=[[100 * (e["est"] - e["lo"])], [100 * (e["hi"] - e["est"])]], color="#222", capsize=3, lw=1)
    ax.set_xticks([0, 1], ["GLM forecast", "DeepSeek forecast"])
    ax.set_ylabel("% of primary displays")
    ax.set_title(f"High reasoning T1: who matches whose key ({T['T1_high']['n']} displays)", fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax = axs[1]
    items = [("U High", m["U"]), ("V High", m["V"]), ("A High", m["A"]), ("A Off", T["T1_off"]["matrix"]["A"]), ("A S1 High", T["S1_high"]["matrix"]["A"]),
             ("A position\nrule", s["position_benchmark"]["matrix"]["A"]), ("Peer S\nHigh", s["peer"]["tol"]["high"]["pooled"])]
    for i, (lab, e) in enumerate(items):
        if e.get("available"):
            ax.plot(i, 100 * e["est"], "o", color="#2a6fdb" if "High" in lab else "#8a8f98", ms=8)
            ax.errorbar(i, 100 * e["est"], yerr=[[100 * (e["est"] - e["lo"])], [100 * (e["hi"] - e["est"])]], color="#222", capsize=3, lw=1)
    ax.axhline(0, color="#444", lw=0.8)
    ax.set_xticks(range(len(items)), [x[0] for x in items], fontsize=8)
    ax.set_ylabel("Advantage (pp)")
    ax.set_title("Own-model advantage and comparisons (95% menu bootstrap)", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(exp / "figures" / "e117_own_or_typical.png", dpi=150)
    plt.close(fig)


def write_csvs(exp, D, extra):
    out = Path(exp) / "results"
    K, K2 = D["keys"]["G"], D["keys"]["G2"]
    st = D["keys"]["status"]
    with open(out / "e117_keys.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["menu", "order", "model", "G_status", "G_path", "G2_status", "G2_path"])
        for m in C.MENUS:
            for o in C.ORDERS:
                for d in C.MODELS:
                    u = (m, o, d)
                    w.writerow([m, o, d, st["G"][u], ">".join(K[u]) if K[u] else "", st["G2"][u], ">".join(K2[u]) if K2[u] else ""])
    with open(out / "e117_forecasts.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "menu", "order", "model", "cond", "arm", "place", "own_key_type", "tol_status", "tol_answer", "strict_status", "strict_answer", "rescued",
                    "finish_reason", "completion_tokens", "reasoning_tokens", "cost"])
        for r in D["s2"]:
            x = D["F"].get((r["menu"], r["order"], r["model"], r["cond"], r["arm"]))
            rec = D["calls"]["stage2"].get(r["id"], {})
            w.writerow([r["id"], r["menu"], r["order"], r["model"], r["cond"], r["arm"], r["place"], K[r["menu"], r["order"], r["model"]][2],
                        x["tol_status"] if x else "missing", (x or {}).get("tol") or "", x["strict_status"] if x else "missing", (x or {}).get("strict") or "",
                        int(bool(x and x.get("rescued"))), rec.get("finish_reason"), rec.get("completion_tokens"), rec.get("reasoning_tokens"), rec.get("cost")])
    with open(out / "e117_primary.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        cols = ["menu", "order", "g", "d", "a", "b", "aG", "aD", "bG", "bD", "U", "V", "A", "valid"]
        w.writerow(["parser", "cond_arm"] + cols)
        for parser, x in extra["P"].items():
            for k in ("T1_off", "T1_high", "S1_high"):
                for u in x[k]["units"]:
                    w.writerow([parser, k] + [("invalid" if u[c] == "\x00invalid" else u[c]) for c in cols])
    with open(out / "e117_peer.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        cols = ["menu", "order", "model", "own", "typ", "S", "mode_size", "peers", "peer_obs"]
        w.writerow(["arm"] + cols)
        for a, (us, _) in extra["peer_units"].items():
            for u in us:
                w.writerow([a] + [u[c] for c in cols])
    with open(out / "e117_position_benchmark.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        cols = ["menu", "order", "aG", "aD", "bG", "bD", "U", "V", "A"]
        w.writerow(cols)
        for u in extra["position_units"]:
            w.writerow([u[c] for c in cols])


def analyse(exp=None, write_out=True):
    from spar_dynamic.own_or_typical import checks as CK
    exp = Path(exp or C.EXP)
    D = load(exp)
    s, extra = analyse_data(D)
    s["quality"] = quality(D)
    s["run"] = run_stats(D)
    s["exp116_regression"] = exp116_regression()
    ck = []
    add = lambda name, ok, detail="": ck.append(dict(name=name, ok=bool(ok), detail=str(detail)[:300]))
    if exp.resolve() == C.EXP.resolve():
        CK.offline(add, stage2=(D["keys"]["G"], D["s2"]))
    else:
        CK.scoring_checks(add)
        CK.stage2_checks(add, D["keys"]["G"], D["s2"])
    run_checks(add, exp, D)
    s["checks"], s["checks_passed"], s["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    s["tag"], s["status"] = C.TAG, C.STATUS_DONE if all(len(D["calls"][k]) for k in D["calls"]) else "INCOMPLETE"
    if write_out:
        (exp / "results").mkdir(exist_ok=True)
        (exp / "results" / "summary.json").write_text(json.dumps(s, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        (exp / "results" / "tables.md").write_text(tables_md(s), encoding="utf-8", newline="\n")
        (exp / "results" / "CHECKS.md").write_text(CK.checks_md(ck, "Exp117 checks"), encoding="utf-8", newline="\n")
        write_csvs(exp, D, extra)
        figure(exp, s)
    return s

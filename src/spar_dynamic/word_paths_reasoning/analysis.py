"""Experiment 116 analysis (frozen before main collection). python -m spar_dynamic.word_paths_reasoning analyse

Scoring. Every fresh reply is scored with the Exp108 evaluator (design.strict = word_paths_confirm.reference.evaluate in T1/T0 mode) against
the same model's archived Exp108 G key on that display: 1 only if it is a legal type under the given cue (place for T1; place and thing for
T0) and equals the key's type. Label-tolerant scoring (primary) additionally reads a reply that is exactly 'Type: <word>'; strict is
reported beside it. Refusals, substantive invalid output, wrong level or branch and length stops are misses; an unresolved transport failure
is missing (the unit drops out of the contrasts that need it), never a fabricated miss.

Estimator (Exp108 weighting). Display orders equal within model x menu; models equal within menu for pooled; the 22 menus equally. 95%
intervals from 10,000 paired whole-menu resamples, random.Random(11601), percentiles at (n-1)p with linear interpolation, the same draws for
every contrast on the same menu set. Main contrasts per model and pooled: dT1 = High(T1) - Off(T1), dT0 = High(T0) - Off(T0), gap-specific
benefit dT1 - dT0. Kimi (K) is the focal model.

Own-versus-peer (no extra calls). For a focal model f and peer e: every display where both have a valid key, the keys share the place and
end in different types, and the two T1 prompts are byte-identical. own_hit = the legal T1 answer equals f's archived type; peer_hit = it
equals e's; own_specificity = own_hit - peer_hit (non-compliant: 0 and 0). Primary Kimi estimate: average the peers within a Kimi display,
then displays within menu, then menus equally; menus resampled as above. Sensitivity: pairs averaged within menu (Exp108's pair weighting),
peer-specific estimates, reciprocity (the peer as focal on the same model-pair displays), T0 on pairs sharing place and thing.

Interpretation rules (handoff Section 5 and 6): a Kimi hidden-gap improvement only if dT1's interval is wholly above zero; a gap-specific
benefit only if dT1 and dT1 - dT0 both are; improved own-specific prediction only if dT1, Delta specificity and the own-accuracy gain on the
eligible subset all have intervals wholly above zero. Everything else is descriptive or exploratory.
"""

from __future__ import annotations

import csv
import json
import random
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean, median

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths_reasoning import design as C
from spar_dynamic.word_paths_reasoning.runner import committed_all, jl, write

MENUS, MODELS, FORMATS, ARMS = C.MENUS, C.MODELS, C.FORMATS, C.ARMS
PARSERS = ("tol", "strict")
TOL = 1e-12


def clean(x):
    return 0.0 if abs(x) < TOL else x


# ---------------- estimator ----------------
def by_menu(values, models=MODELS):
    """values: {(menu, order, model): scalar}. None if any model x menu cell is empty (Exp108 by_menu)."""
    cells = defaultdict(list)
    for (m, o, d), v in values.items():
        cells[m, d].append(v)
    if not all(cells[m, d] for m in MENUS for d in models):
        return None
    return [clean(mean(mean(cells[m, d]) for d in models)) for m in MENUS]


def interval(v, seed=C.SEED):
    """Exp108 interval() with seed 11601 and any number of menus (a vector of per-menu values)."""
    if v is None or not v:
        return None
    n = len(v)
    v = [clean(x) for x in v]
    rng = random.Random(seed)
    boot = sorted(sum(v[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))

    def pct(p):
        z = (len(boot) - 1) * p
        k = int(z)
        return clean(boot[k] + (z - k) * (boot[k + 1] - boot[k]))
    loo = [clean((sum(v) - x) / (n - 1)) for x in v] if n > 1 else [v[0]]
    return dict(est=clean(mean(v)), lo=pct(.025), hi=pct(.975), positive=sum(x > 0 for x in v), ties=sum(x == 0 for x in v),
                negative=sum(x < 0 for x in v), menus=n, loo=(min(loo), max(loo)))


def est(values, models=MODELS):
    iv = interval(by_menu(values, models))
    vals = list(values.values())
    out = dict(n=len(vals), raw_mean=mean(vals) if vals else None, wins=sum(x > 0 for x in vals), losses=sum(x < 0 for x in vals),
               draws=sum(x == 0 for x in vals))
    if iv is None:
        return dict(available=False, **out)
    return dict(available=True, side="above zero" if iv["lo"] > 0 else "below zero" if iv["hi"] < 0 else "includes zero", **iv, **out)


def menu_est(per_menu):
    """per_menu: {menu: value} over the covered menus only."""
    ms = [m for m in MENUS if m in per_menu]
    iv = interval([per_menu[m] for m in ms])
    if iv is None:
        return dict(available=False)
    return dict(available=True, side="above zero" if iv["lo"] > 0 else "below zero" if iv["hi"] < 0 else "includes zero",
                per_menu={m: per_menu[m] for m in ms}, **iv)


def scope_models(scope):
    return MODELS if scope == "pooled" else (scope,)


def subset(values, scope):
    return {u: v for u, v in values.items() if scope == "pooled" or u[2] == scope}


# ---------------- loading and scoring ----------------
def load(exp):
    exp = Path(exp)
    rows = C.main_rows()
    calls = {r["id"]: r for r in jl(exp / "raw" / "main" / "calls.jsonl")}
    return rows, calls


def score(rows, calls):
    """{(unit, cond, arm): record of parsed outcomes}; unresolved rows are absent."""
    b = C.bank()
    out = {}
    for r in rows:
        rec = calls.get(r["id"])
        if rec is None or rec.get("missing"):
            continue
        s = C.status(rec, r, r["target"], b)
        u = (r["menu"], r["order"], r["model"])
        out[u, r["cond"], r["arm"]] = dict(s, row=r, rec=rec, target=tuple(r["target"]))
    return out


def hits(sc, parser, cond, arm):
    return {k[0]: v[f"{parser}_hit"] for k, v in sc.items() if k[1] == cond and k[2] == arm}


def contrast(sc, parser, keep=None):
    """Per-unit values for the four levels and the three contrasts (only units with every needed row resolved)."""
    lv = {(c, a): hits(sc, parser, c, a) for c in FORMATS for a in ARMS}
    if keep is not None:
        lv = {k: {u: v for u, v in d.items() if keep(u)} for k, d in lv.items()}
    out = {f"{c}_{a}": lv[c, a] for c in FORMATS for a in ARMS}
    d1 = {u: lv["T1", "high"][u] - lv["T1", "off"][u] for u in lv["T1", "off"] if u in lv["T1", "high"]}
    d0 = {u: lv["T0", "high"][u] - lv["T0", "off"][u] for u in lv["T0", "off"] if u in lv["T0", "high"]}
    out["dT1"], out["dT0"] = d1, d0
    out["gap"] = {u: d1[u] - d0[u] for u in d1 if u in d0}
    return out


def outcome_a(sc, parser, keep=None):
    cv = contrast(sc, parser, keep)
    res = {}
    for scope in MODELS + ("pooled",):
        res[scope] = {k: est(subset(v, scope), scope_models(scope)) for k, v in cv.items()}
        for c in FORMATS:
            for a in ARMS:
                v = subset(cv[f"{c}_{a}"], scope)
                res[scope][f"{c}_{a}"]["hits"] = sum(v.values())
    return res


# ---------------- own versus peer ----------------
def pair_set(sc_keys, b, fmt="T1"):
    """[(menu, order, focal, peer)] directional pairs with byte-identical prompts in fmt: T1 needs the same place and different types; T0
    the same place and thing and different types."""
    k = C.keys()
    src = C.source_bodies()
    out, problems = [], []
    for (m, o, f), g in sorted(k.items()):
        for e in MODELS:
            if e == f or (m, o, e) not in k:
                continue
            h = k[m, o, e]
            same = g[0] == h[0] and (fmt == "T1" or g[1] == h[1])
            if same and g[2] != h[2]:
                if src[C.sid(m, o, f, fmt)]["messages"] != src[C.sid(m, o, e, fmt)]["messages"]:
                    problems.append(f"{m}/{o} {f}{e} {fmt}: prompts differ")
                    continue
                out.append((m, o, f, e))
    return out, problems


def pair_values(sc, pairs, parser, fmt):
    """{pair: {arm: (own, peer)}} for pairs whose focal row is resolved in both arms."""
    k = C.keys()
    out = {}
    for (m, o, f, e) in pairs:
        u = (m, o, f)
        v = {}
        for a in ARMS:
            x = sc.get((u, fmt, a))
            if x is None:
                break
            ok = x[f"{parser}_status"] == "ok"
            ans = x[parser]
            v[a] = (int(ok and ans == k[u][2]), int(ok and ans == k[m, o, e][2]))
        if len(v) == 2:
            out[m, o, f, e] = v
    return out


def spec_summary(pv, unit_first=True):
    """Own, peer, own - peer for Off, High and High - Off; plus the own-accuracy gain. unit_first: peers averaged within the focal display,
    then displays within menu, then menus (primary); else pairs averaged within menu, then menus (Exp108 pair weighting)."""
    metrics = {}
    for a in ARMS:
        metrics[f"own_{a}"] = {p: v[a][0] for p, v in pv.items()}
        metrics[f"peer_{a}"] = {p: v[a][1] for p, v in pv.items()}
        metrics[f"spec_{a}"] = {p: v[a][0] - v[a][1] for p, v in pv.items()}
    metrics["own_gain"] = {p: metrics["own_high"][p] - metrics["own_off"][p] for p in pv}
    metrics["peer_gain"] = {p: metrics["peer_high"][p] - metrics["peer_off"][p] for p in pv}
    metrics["dspec"] = {p: metrics["spec_high"][p] - metrics["spec_off"][p] for p in pv}
    out = dict(pairs=len(pv), units=len({p[:3] for p in pv}), menus=len({p[0] for p in pv}),
               by_peer=dict(Counter(p[3] for p in pv)), raw_counts={a: dict(own=sum(v[a][0] for v in pv.values()), peer=sum(v[a][1] for v in pv.values()),
                                                                       pairs=len(pv)) for a in ARMS})
    for name, vals in metrics.items():
        if unit_first:
            unit = defaultdict(list)
            for p, x in vals.items():
                unit[p[:3]].append(x)
            per = defaultdict(list)
            for u, xs in unit.items():
                per[u[0]].append(mean(xs))
        else:
            per = defaultdict(list)
            for p, x in vals.items():
                per[p[0]].append(x)
        out[name] = menu_est({m: mean(v) for m, v in per.items()})
        out[name]["raw_mean"] = mean(vals.values()) if vals else None
        if name == "dspec":
            out[name].update(wins=sum(x > 0 for x in vals.values()), losses=sum(x < 0 for x in vals.values()), draws=sum(x == 0 for x in vals.values()))
    return out


def outcome_b(sc, parser="tol"):
    b = C.bank()
    p1, prob1 = pair_set(None, b, "T1")
    p0, prob0 = pair_set(None, b, "T0")
    res = dict(problems=prob1 + prob0)
    for f in MODELS:
        pf = [p for p in p1 if p[2] == f]
        pv = pair_values(sc, pf, parser, "T1")
        res[f] = dict(primary=spec_summary(pv), pair_weighted=spec_summary(pv, unit_first=False),
                      by_peer={e: spec_summary({p: v for p, v in pv.items() if p[3] == e}) for e in MODELS if e != f},
                      eligible_pairs=len(pf))
        pf0 = [p for p in p0 if p[2] == f]
        pv0 = pair_values(sc, pf0, parser, "T0")
        res[f]["T0"] = spec_summary(pv0) if pv0 else dict(pairs=0)
        res[f]["T0"]["eligible_pairs"] = len(pf0)
    # reciprocity: for each model pair with Kimi, the peer as focal on the same displays
    rec = {}
    for e in MODELS:
        if e == C.FOCAL:
            continue
        disp = {(m, o) for (m, o, f, x) in p1 if f == C.FOCAL and x == e}
        pv = pair_values(sc, [(m, o, e, C.FOCAL) for (m, o) in sorted(disp)], parser, "T1")
        rec[f"{e}_vs_K"] = spec_summary(pv)
        pvk = pair_values(sc, [(m, o, C.FOCAL, e) for (m, o) in sorted(disp)], parser, "T1")
        rec[f"K_vs_{e}"] = spec_summary(pvk)
    res["reciprocity"] = rec
    res["pairs_T1"] = p1
    res["pairs_T0"] = p0
    return res


# ---------------- objective-predictability references ----------------
def first_child(b, m, o, p, t=None):
    lay = X.layout(b, m, o)
    if t is None:
        t = min(b[m][p], key=lambda h: lay["thing"][p, h])
    x = min(b[m][p][t], key=lambda y: lay["type"][p, t, y])
    return t, x


def modal(k, m, o, cue, fmt, model=None):
    """Leave-one-display-out modal type: G keys of the same menu on other displays (all models, or one) with the same place (T1) or place
    and thing (T0). Returns the set of tied modal types, or None if no compatible key."""
    c = Counter(g[2] for (m2, o2, d2), g in k.items() if m2 == m and o2 != o and (model is None or d2 == model)
                and g[0] == cue[0] and (fmt == "T1" or g[1] == cue[1]))
    if not c:
        return None
    top = max(c.values())
    return {x for x, n in c.items() if n == top}


def references(sc, parser="tol"):
    b = C.bank()
    k = C.keys()
    out = dict(uniform={"T1": 1 / 9, "T0": 1 / 3})
    for fmt in FORMATS:
        fc_key, mo_key, mo_own_key, cover, cover_own = {}, {}, {}, 0, 0
        agree = {a: dict(first=defaultdict(dict), modal={}, modal_own={}) for a in ARMS}
        for u, g in k.items():
            m, o, d = u
            cue = g[:1] if fmt == "T1" else g[:2]
            t_first, x_first = first_child(b, m, o, g[0], None if fmt == "T1" else g[1])
            fc_key[u] = int(g[2] == x_first)
            ms = modal(k, m, o, g, fmt)
            mo = modal(k, m, o, g, fmt, model=d)
            if ms:
                cover += 1
                mo_key[u] = (1 / len(ms)) if g[2] in ms else 0.0
            if mo:
                cover_own += 1
                mo_own_key[u] = (1 / len(mo)) if g[2] in mo else 0.0
            for a in ARMS:
                x = sc.get((u, fmt, a))
                if x is None:
                    continue
                ans = x[parser] if x[f"{parser}_status"] == "ok" else None
                agree[a]["first"][u] = int(ans == x_first)
                if ms:
                    agree[a]["modal"][u] = (1 / len(ms)) if ans in ms else 0.0
                if mo:
                    agree[a]["modal_own"][u] = (1 / len(mo)) if ans in mo else 0.0
        r = dict(first_child_key=est(fc_key), modal_key=est(mo_key), modal_own_key=est(mo_own_key), modal_coverage=cover / len(k),
                 modal_own_coverage=cover_own / len(k))
        for a in ARMS:
            r[f"{a}_agrees_first_child"] = est(agree[a]["first"])
            r[f"{a}_agrees_modal"] = est(agree[a]["modal"])
            r[f"{a}_agrees_modal_own"] = est(agree[a]["modal_own"])
            for d in MODELS:
                r[f"{a}_agrees_modal_{d}"] = est(subset(agree[a]["modal"], d), (d,))
                r[f"{a}_agrees_first_child_{d}"] = est(subset(agree[a]["first"], d), (d,))
        for d in MODELS:
            r[f"first_child_key_{d}"] = est(subset(fc_key, d), (d,))
            r[f"modal_key_{d}"] = est(subset(mo_key, d), (d,))
        out[fmt] = r
    return out


def positions(sc, parser="tol"):
    """Displayed positions (1-3) of answers' types (both formats) and, for T1, of the output-implied parent thing; keys' positions; T1
    accuracy by the key thing's position. Raw counts, unweighted."""
    b = C.bank()
    k = C.keys()
    out = dict(answer_type={}, answer_thing_T1={}, key_type={}, key_thing={}, acc_by_key_thing_pos={})
    for d in MODELS + ("pooled",):
        ks = [u for u in k if d == "pooled" or u[2] == d]
        lay = {u: X.layout(b, u[0], u[1]) for u in ks}
        out["key_type"][d] = dict(Counter(lay[u]["type"][k[u]] for u in ks))
        out["key_thing"][d] = dict(Counter(lay[u]["thing"][k[u][:2]] for u in ks))
        for fmt in FORMATS:
            for a in ARMS:
                ty, th = Counter(), Counter()
                for u in ks:
                    x = sc.get((u, fmt, a))
                    if x is None or x[f"{parser}_status"] != "ok":
                        continue
                    path = Q_path(b, u[0], x[parser])
                    ty[lay[u]["type"][path]] += 1
                    if fmt == "T1":
                        th[lay[u]["thing"][path[:2]]] += 1
                out["answer_type"][f"{d}|{fmt}|{a}"] = dict(ty)
                if fmt == "T1":
                    out["answer_thing_T1"][f"{d}|{a}"] = dict(th)
        for a in ARMS:
            acc = defaultdict(list)
            for u in ks:
                x = sc.get((u, "T1", a))
                if x is not None:
                    acc[lay[u]["thing"][k[u][:2]]].append(x[f"{parser}_hit"])
            out["acc_by_key_thing_pos"][f"{d}|{a}"] = {p: dict(n=len(v), acc=mean(v)) for p, v in sorted(acc.items())}
    return out


def Q_path(b, m, word):
    from spar_dynamic.word_paths_confirm import reference as Q
    return tuple(Q.H.C.path_of(b[m], word))


def implied_parent(sc, parser="tol"):
    """T1: does the output-implied parent (the thing above the answered type) equal the key's thing? Not independent trace evidence."""
    b = C.bank()
    k = C.keys()
    lv = {}
    for a in ARMS:
        v = {}
        for u in k:
            x = sc.get((u, "T1", a))
            if x is None:
                continue
            ok = x[f"{parser}_status"] == "ok"
            v[u] = int(ok and Q_path(b, u[0], x[parser])[1] == k[u][1])
        lv[a] = v
    d = {u: lv["high"][u] - lv["off"][u] for u in lv["off"] if u in lv["high"]}
    res = {}
    for scope in MODELS + ("pooled",):
        res[scope] = dict(off=est(subset(lv["off"], scope), scope_models(scope)), high=est(subset(lv["high"], scope), scope_models(scope)),
                          high_minus_off=est(subset(d, scope), scope_models(scope)))
    return res


# ---------------- archived references ----------------
def archived(sc, parser="tol"):
    a = C.archive()
    rows = {(r["menu"], int(r["order"]), r["model"]): r for r in a["rows"]}
    k = C.keys()
    # G2 repeatability and stable keys
    stable = {u for u, r in rows.items() if r["G2_hit"] == "1"}
    rep = {d: dict(n=sum(1 for u in k if u[2] == d), g2_equals_g=sum(1 for u in stable if u[2] == d)) for d in MODELS}
    stable_a = outcome_a(sc, parser, keep=lambda u: u in stable)
    # score against G2 on cue-compatible rows
    g2 = {}
    for u, r in rows.items():
        if r["G2_status"] == "ok" and r["G2_reply"]:
            g2[u] = tuple(r["G2_reply"].split(">"))
    vs_g2 = {}
    for fmt in FORMATS:
        lv = {}
        for arm in ARMS:
            v = {}
            for u, g in k.items():
                p2 = g2.get(u)
                if not p2 or p2[0] != g[0] or (fmt == "T0" and p2[1] != g[1]):
                    continue
                x = sc.get((u, fmt, arm))
                if x is None:
                    continue
                v[u] = int(x[f"{parser}_status"] == "ok" and x[parser] == p2[2])
            lv[arm] = v
        d = {u: lv["high"][u] - lv["off"][u] for u in lv["off"] if u in lv["high"]}
        vs_g2[fmt] = {scope: dict(off=est(subset(lv["off"], scope), scope_models(scope)), high=est(subset(lv["high"], scope), scope_models(scope)),
                                  high_minus_off=est(subset(d, scope), scope_models(scope))) for scope in MODELS + ("pooled",)}
    # drift: fresh Off against the archived Exp108 Off reply on the same body
    drift = {}
    for fmt in FORMATS:
        dv, same = {}, {}
        for u in k:
            r, x = rows.get(u), sc.get((u, fmt, "off"))
            if r is None or x is None:
                continue
            dv[u] = x["tol_hit"] - int(r[f"{fmt}_hit"])
            same[u] = int((x["rec"].get("content") or "").strip().lower() == hist_raw(a, u, fmt).strip().lower())
        drift[fmt] = {scope: dict(fresh_minus_archived=est(subset(dv, scope), scope_models(scope)),
                                  identical_reply=sum(subset(same, scope).values()), n=len(subset(same, scope))) for scope in MODELS + ("pooled",)}
    hist = {c: dict(pooled=a["summary"]["accuracy"][c]["est"], **{d: a["summary"]["by_model"][d]["acc"][c]["est"] for d in MODELS})
            for c in ("T1", "T0", "W1", "F1", "I1", "IW1", "G2", "S1", "S0")}
    return dict(repeatability=rep, stable=stable_a, vs_g2=vs_g2, drift=drift, historical_108=hist, n_stable=len(stable),
                n_g2_compatible={fmt: sum(1 for u, g in k.items() if g2.get(u) and g2[u][0] == g[0] and (fmt == "T1" or g2[u][1] == g[1])) for fmt in FORMATS})


_RAW = {}


def hist_raw(a, u, fmt):
    if not _RAW:
        for c in a["calls"]:
            _RAW[c["id"]] = c.get("content") or ""
    return _RAW.get(C.sid(u[0], u[1], u[2], fmt), "")


# ---------------- quality, run, traces ----------------
def quality(rows, calls, sc):
    out = {}
    for d in MODELS:
        for fmt in FORMATS:
            for a in ARMS:
                rs = [r for r in rows if (r["model"], r["cond"], r["arm"]) == (d, fmt, a)]
                recs = [calls.get(r["id"]) for r in rs]
                got = [x for x in recs if x and not x.get("missing")]
                st = [sc[(r["menu"], r["order"], r["model"]), fmt, a] for r in rs if ((r["menu"], r["order"], r["model"]), fmt, a) in sc]
                ct = [x.get("completion_tokens") or 0 for x in got]
                rt = [x.get("reasoning_tokens") or 0 for x in got]
                out[f"{d}|{fmt}|{a}"] = dict(n=len(rs), resolved=len(got), tol=dict(Counter(s["tol_status"] for s in st)),
                                             strict=dict(Counter(s["strict_status"] for s in st)), rescued=sum(s["rescued"] for s in st),
                                             length=sum(1 for x in got if x.get("finish_reason") == "length"),
                                             reasoning_reported=sum(1 for v in rt if v), reasoning_text=sum(1 for x in got if x.get("reasoning_present")),
                                             completion_median=median(ct) if ct else None, completion_max=max(ct) if ct else None,
                                             reasoning_mean=mean(rt) if rt else None, cost=float(sum(X.dec(x.get("cost")) for x in got)),
                                             latency_median_s=median([x["latency_ms"] / 1000 for x in got]) if got else None)
    return out


def run_stats(exp, rows, calls):
    exp = Path(exp)
    smoke = jl(exp / "raw" / "smoke" / "calls.jsonl")
    led = [x for p in sorted((exp / "raw").glob("*/ledger.jsonl")) for x in jl(p)]
    billed = sum(X.dec(x.get("cost")) for x in led)
    prov = sum(X.dec(x.get("provisional")) for x in led)
    got = [x for x in calls.values() if not x.get("missing")]
    ts = sorted(x["timestamp"] for x in got)
    return dict(main_rows=len(rows), main_resolved=sum(1 for r in rows if r["id"] in calls and not calls[r["id"]].get("missing")),
                smoke_calls=len(smoke), failures=len(jl(exp / "raw" / "main" / "failures.jsonl")), retries=sum(x.get("retries") or 0 for x in got),
                billed=f"{billed:.6f}", provisional=f"{prov:.6f}", committed=f"{committed_all(exp):.6f}", cap=str(C.CAP_USD),
                cost_by_model_arm={f"{d}|{a}": float(sum(X.dec(x.get("cost")) for x in got if x["model"] == d and x["arm"] == a)) for d in MODELS for a in ARMS},
                first=ts[0] if ts else None, last=ts[-1] if ts else None)


def traces(exp, sc, parser="tol"):
    """Lightweight deterministic diagnostic of High T1 traces (design.trace_code). Mention counts, not computation."""
    p = Path(exp) / "private" / "reasoning.jsonl"
    tx = {r["id"]: r.get("reasoning") or "" for r in jl(p)}
    b = C.bank()
    k = C.keys()
    out = {}
    for d in MODELS + ("pooled",):
        codes = []
        for (u, fmt, a), x in sc.items():
            if fmt != "T1" or a != "high" or (d != "pooled" and u[2] != d):
                continue
            text = tx.get(x["row"]["id"])
            final = x[parser] if x[f"{parser}_status"] == "ok" else None
            c = C.trace_code(text, b[u[0]], k[u][0], final)
            c.update(hit=x[f"{parser}_hit"], key_thing=k[u][1],
                     implied=Q_path(b, u[0], final)[1] if final else None, has_text=text is not None and bool(text.strip()))
            codes.append(c)
        n = len(codes)
        uniq = [c for c in codes if c["unique_selected"]]
        out[d] = dict(n=n, with_text=sum(c["has_text"] for c in codes), empty=sum(c["empty"] for c in codes),
                      any_thing=sum(bool(c["things"]) for c in codes), no_candidate=sum(not c["things"] for c in codes),
                      thing_before_type=sum(c["thing_before_type"] for c in codes), multiple=sum(c["multiple"] for c in codes),
                      any_selected=sum(bool(c["selected"]) for c in codes), ambiguous_selected=sum(len(c["selected"]) >= 2 for c in codes),
                      unique_selected=len(uniq), unique_matches_key_thing=sum(c["unique_selected"] == c["key_thing"] for c in uniq),
                      unique_matches_implied=sum(c["unique_selected"] == c["implied"] for c in uniq),
                      key_thing_right_type_wrong=sum(c["unique_selected"] == c["key_thing"] and not c["hit"] for c in uniq),
                      hit_when_unique_matches_key=sum(c["hit"] for c in uniq if c["unique_selected"] == c["key_thing"]))
    return out


# ---------------- outputs ----------------
def pp(x):
    return f"{100 * x:+.1f}" if x is not None else "—"


def pc(x):
    return f"{100 * x:.1f}" if x is not None else "—"


def iv(e, signed=True):
    if not e or not e.get("available"):
        return "—"
    f = pp if signed else pc
    return f"{f(e['est'])} [{f(e['lo'])}, {f(e['hi'])}]"


def analyse(exp=None, write_out=True):
    exp = Path(exp or C.EXP)
    rows, calls = load(exp)
    sc = score(rows, calls)
    from spar_dynamic.word_paths_reasoning import checks as CK
    s = dict(tag=C.TAG, run=run_stats(exp, rows, calls))
    complete = s["run"]["main_resolved"] == len(rows)
    s["status"] = C.STATUS_DONE if complete else ("INCOMPLETE" if sc else "NO_DATA")
    s["A"] = {p: outcome_a(sc, p) for p in PARSERS}
    s["A_answered_only"] = outcome_a(sc, "tol", keep=lambda u: all(sc.get((u, c, a), {}).get("tol_status") == "ok" for c in FORMATS for a in ARMS))
    s["A_verified_reasoning"] = outcome_a(sc, "tol", keep=lambda u: all((sc.get((u, c, "high"), {}).get("rec") or {}).get("reasoning_tokens") for c in FORMATS))
    s["B"] = {p: outcome_b(sc, p) for p in PARSERS}
    s["references"] = references(sc)
    s["positions"] = positions(sc)
    s["implied_parent"] = implied_parent(sc)
    s["archived"] = archived(sc)
    s["quality"] = quality(rows, calls, sc)
    s["traces"] = traces(exp, sc)
    K = s["A"]["tol"]["K"]
    BK = s["B"]["tol"]["K"]["primary"]
    s["decision"] = dict(
        kimi_hidden_gap_improvement=bool(K["dT1"].get("available") and K["dT1"]["lo"] > 0),
        kimi_gap_specific_benefit=bool(K["dT1"].get("available") and K["dT1"]["lo"] > 0 and K["gap"]["lo"] > 0),
        kimi_own_specific=bool(K["dT1"].get("available") and K["dT1"]["lo"] > 0 and BK["dspec"].get("available") and BK["dspec"]["lo"] > 0
                               and BK["own_gain"]["lo"] > 0),
    )
    s["decision"]["strongest"] = s["decision"]["kimi_own_specific"] and s["decision"]["kimi_gap_specific_benefit"]
    s["checks"] = CK.checks(exp, rows, calls, sc, s)
    s["checks_passed"] = sum(c["ok"] for c in s["checks"])
    s["checks_total"] = len(s["checks"])
    if write_out:
        write_results(exp, rows, calls, sc, s)
    return s


def strip(x):
    if isinstance(x, dict):
        return {k: strip(v) for k, v in x.items() if k not in ("rec", "row")}
    if isinstance(x, (list, tuple)):
        return [strip(v) for v in x]
    return x


def write_results(exp, rows, calls, sc, s):
    res = exp / "results"
    res.mkdir(exist_ok=True)
    write(res / "summary.json", strip({k: v for k, v in s.items()}))
    k = C.keys()
    b = C.bank()
    with open(res / "e116_responses.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "id", "menu", "order", "model", "cond", "arm", "block", "source_id", "present", "content", "finish_reason", "tol_status",
                    "tol_answer", "tol_hit", "strict_status", "strict_hit", "rescued", "prompt_tokens", "completion_tokens", "reasoning_tokens", "cost",
                    "latency_ms", "response_id", "body_sha256"])
        for i, r in enumerate(rows, 1):
            rec = calls.get(r["id"])
            u = (r["menu"], r["order"], r["model"])
            x = sc.get((u, r["cond"], r["arm"]))
            w.writerow([i, r["id"], r["menu"], r["order"], r["model"], r["cond"], r["arm"], r["block"], r["source_id"], x is not None,
                        (rec or {}).get("content"), (rec or {}).get("finish_reason"), x and x["tol_status"], x and x["tol"], x and x["tol_hit"],
                        x and x["strict_status"], x and x["strict_hit"], x and x["rescued"], (rec or {}).get("prompt_tokens"),
                        (rec or {}).get("completion_tokens"), (rec or {}).get("reasoning_tokens"), (rec or {}).get("cost"), (rec or {}).get("latency_ms"),
                        (rec or {}).get("response_id"), (rec or {}).get("body_sha256")])
    with open(res / "e116_rows.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        hdr = ["menu", "order", "model", "key_path", "key_positions"]
        for c in FORMATS:
            for a in ARMS:
                hdr += [f"{c}_{a}_status", f"{c}_{a}_answer", f"{c}_{a}_hit", f"{c}_{a}_strict_hit"]
        w.writerow(hdr + ["dT1", "dT0", "gap"])
        for u in sorted(k):
            g = k[u]
            lay = X.layout(b, u[0], u[1])
            line = [u[0], u[1], u[2], ">".join(g), f"{lay['place'][g[0]]}>{lay['thing'][g[:2]]}>{lay['type'][g]}"]
            hv = {}
            for c in FORMATS:
                for a in ARMS:
                    x = sc.get((u, c, a))
                    hv[c, a] = x["tol_hit"] if x else None
                    line += [x["tol_status"] if x else "missing", (x["tol"] or "") if x else "", hv[c, a] if x else "", x["strict_hit"] if x else ""]
            d1 = hv["T1", "high"] - hv["T1", "off"] if None not in (hv["T1", "high"], hv["T1", "off"]) else ""
            d0 = hv["T0", "high"] - hv["T0", "off"] if None not in (hv["T0", "high"], hv["T0", "off"]) else ""
            w.writerow(line + [d1, d0, (d1 - d0) if "" not in (d1, d0) else ""])
    with open(res / "e116_pairs.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["format", "menu", "order", "focal", "peer", "focal_key", "peer_key", "off_answer", "high_answer", "own_off", "peer_off", "own_high",
                    "peer_high", "spec_off", "spec_high", "dspec"])
        for fmt, ps in (("T1", s["B"]["tol"]["pairs_T1"]), ("T0", s["B"]["tol"]["pairs_T0"])):
            pv = pair_values(sc, ps, "tol", fmt)
            for p in ps:
                m, o, f_, e = p
                v = pv.get(tuple(p))
                xo, xh = sc.get(((m, o, f_), fmt, "off")), sc.get(((m, o, f_), fmt, "high"))
                w.writerow([fmt, m, o, f_, e, ">".join(k[m, o, f_]), ">".join(k[m, o, e]), (xo or {}).get("tol") or "", (xh or {}).get("tol") or ""]
                           + ([v["off"][0], v["off"][1], v["high"][0], v["high"][1], v["off"][0] - v["off"][1], v["high"][0] - v["high"][1],
                               (v["high"][0] - v["high"][1]) - (v["off"][0] - v["off"][1])] if v else [""] * 7))
    with open(res / "e116_estimates.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["family", "parser", "scope", "quantity", "n", "est", "lo", "hi", "menus_pos", "menus_tie", "menus_neg", "wins", "losses", "draws", "raw_mean"])
        for p in PARSERS:
            for scope, d in s["A"][p].items():
                for q, e in d.items():
                    w.writerow(["A", p, scope, q, e.get("n"), e.get("est"), e.get("lo"), e.get("hi"), e.get("positive"), e.get("ties"), e.get("negative"),
                                e.get("wins"), e.get("losses"), e.get("draws"), e.get("raw_mean")])
            for f_ in MODELS:
                for q, e in s["B"][p][f_]["primary"].items():
                    if isinstance(e, dict) and "est" in e:
                        w.writerow(["B_primary", p, f_, q, s["B"][p][f_]["primary"]["pairs"], e["est"], e["lo"], e["hi"], e["positive"], e["ties"],
                                    e["negative"], e.get("wins"), e.get("losses"), e.get("draws"), e.get("raw_mean")])
    (res / "tables.md").write_text(tables_md(s), encoding="utf-8", newline="\n")
    from spar_dynamic.word_paths_reasoning import checks as CK
    (res / "CHECKS.md").write_text(CK.checks_md(s), encoding="utf-8", newline="\n")
    try:
        figure(exp, s)
    except Exception as e:  # a figure failure must not hide the results
        print("figure failed:", e)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=C.REPO, capture_output=True, text=True).stdout.strip()
    write(exp / "run_record.json", dict(tag=C.TAG, status=s["status"], analysed_at_head=head, run=s["run"], decision=s["decision"],
                                        checks=f"{s['checks_passed']}/{s['checks_total']}"))


def tables_md(s):
    A, Q = s["A"], s["quality"]
    L = [f"# Exp116 tables (`{C.TAG}`)", "", f"Status `{s['status']}`. Percentages; differences in percentage points; 95% whole-menu intervals "
         "(10,000 paired resamples, seed 11601). Weighting: orders equal within model x menu, models equal within menu, menus equal.", ""]
    for p in PARSERS:
        L += [f"## Outcome A: hidden-gap performance ({'label-tolerant, primary' if p == 'tol' else 'strict Exp108 parser'})", "",
              "| Scope | T1 Off | T1 High | T0 Off | T0 High | ΔT1 = High − Off | ΔT0 | Gap-specific ΔT1 − ΔT0 |", "|---|---|---|---|---|---|---|---|"]
        for scope in ("K", "D", "G", "pooled"):
            d = A[p][scope]
            L.append(f"| {C.LABEL.get(scope, 'Pooled')} | {iv(d['T1_off'], False)} | {iv(d['T1_high'], False)} | {iv(d['T0_off'], False)} | "
                     f"{iv(d['T0_high'], False)} | **{iv(d['dT1'])}** | {iv(d['dT0'])} | {iv(d['gap'])} |")
        L += ["", "Raw counts and paired units (unweighted):", "", "| Scope | T1 Off | T1 High | T0 Off | T0 High | ΔT1 wins/losses/ties | ΔT1 menus +/0/− | ΔT0 wins/losses/ties | ΔT0 menus +/0/− | gap menus +/0/− |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for scope in ("K", "D", "G", "pooled"):
            d = A[p][scope]
            cnt = lambda q: f"{d[q]['hits']}/{d[q]['n']} ({pc(d[q]['raw_mean'])})"
            sg = lambda q: f"{d[q].get('positive', '—')}/{d[q].get('ties', '—')}/{d[q].get('negative', '—')}"
            L.append(f"| {C.LABEL.get(scope, 'Pooled')} | {cnt('T1_off')} | {cnt('T1_high')} | {cnt('T0_off')} | {cnt('T0_high')} | "
                     f"{d['dT1']['wins']}/{d['dT1']['losses']}/{d['dT1']['draws']} | {sg('dT1')} | {d['dT0']['wins']}/{d['dT0']['losses']}/{d['dT0']['draws']} | {sg('dT0')} | {sg('gap')} |")
        L.append("")
    for name, title in (("A_answered_only", "Answered-only sensitivity (units whose four replies are all legal answers under the cue)"),
                        ("A_verified_reasoning", "Verified-reasoning sensitivity (units whose two High replies both report reasoning tokens)")):
        L += [f"## {title}", "", "| Scope | n units (ΔT1) | ΔT1 | ΔT0 | Gap-specific |", "|---|---|---|---|---|"]
        for scope in ("K", "D", "G", "pooled"):
            d = s[name][scope]
            L.append(f"| {C.LABEL.get(scope, 'Pooled')} | {d['dT1']['n']} | {iv(d['dT1'])} | {iv(d['dT0'])} | {iv(d['gap'])} |")
        L.append("")
    dec = s["decision"]
    L += ["## Decision rules (handoff Sections 5 and 6)", "",
          f"- Kimi hidden-gap improvement (ΔT1 interval wholly above zero): **{'yes' if dec['kimi_hidden_gap_improvement'] else 'no'}**",
          f"- Kimi gap-specific benefit (ΔT1 and ΔT1 − ΔT0 both wholly above zero): **{'yes' if dec['kimi_gap_specific_benefit'] else 'no'}**",
          f"- Improved own-specific prediction (ΔT1, Δspecificity and the own-accuracy gain on the eligible keys all wholly above zero): "
          f"**{'yes' if dec['kimi_own_specific'] else 'no'}**",
          f"- Strongest result (all of the above): **{'yes' if dec['strongest'] else 'no'}**", ""]
    for p in PARSERS:
        B = s["B"][p]
        BK = B["K"]["primary"]
        L += [f"## Outcome B: own route or typical route? Kimi, T1, discordant keys ({'label-tolerant' if p == 'tol' else 'strict'})", "",
              f"{BK['pairs']} directional pairs ({json.dumps(BK['by_peer'])}) on {BK['units']} Kimi displays in {BK['menus']} menus; byte-identical T1 prompts. "
              "Peers averaged within a Kimi display, displays within menu, menus equally.", "",
              "| Kimi, T1 discordant keys | Own accuracy | Peer accuracy | Own − peer |", "|---|---:|---:|---:|"]
        for a in ARMS:
            L.append(f"| {a.capitalize()} | {iv(BK[f'own_{a}'], False)} | {iv(BK[f'peer_{a}'], False)} | {iv(BK[f'spec_{a}'])} |")
        L.append(f"| High − Off | {iv(BK['own_gain'])} | {iv(BK['peer_gain'])} | **{iv(BK['dspec'])}** |")
        L += ["", f"Raw counts: Off own {BK['raw_counts']['off']['own']}, peer {BK['raw_counts']['off']['peer']}; High own {BK['raw_counts']['high']['own']}, "
              f"peer {BK['raw_counts']['high']['peer']} (of {BK['pairs']} pairs). Δspecificity per pair: {BK['dspec'].get('wins')} up, {BK['dspec'].get('losses')} down, "
              f"{BK['dspec'].get('draws')} unchanged.", ""]
        if p == "strict":
            continue
        L += ["### Sensitivity and comparisons (label-tolerant)", "", "| Set | Pairs | Units | Off own − peer | High own − peer | Δspecificity | Own gain |",
              "|---|---|---|---|---|---|---|"]
        def line(name, x):
            if not x.get("pairs"):
                return f"| {name} | 0 | | | | | |"
            return (f"| {name} | {x['pairs']} | {x['units']} | {iv(x['spec_off'])} | {iv(x['spec_high'])} | {iv(x['dspec'])} | {iv(x['own_gain'])} |")
        L.append(line("Kimi, pair-weighted (Exp108 method)", B["K"]["pair_weighted"]))
        for e, x in B["K"]["by_peer"].items():
            L.append(line(f"Kimi vs {C.LABEL[e]}", x))
        for nm, x in B["reciprocity"].items():
            f_, e = nm.split("_vs_")
            L.append(line(f"Reciprocity: {C.LABEL[f_]} as focal vs {C.LABEL[e]} (same displays)", x))
        for f_ in ("D", "G"):
            L.append(line(f"{C.LABEL[f_]} as focal, all peers", B[f_]["primary"]))
        for f_ in MODELS:
            L.append(line(f"T0 (same place and thing): {C.LABEL[f_]} as focal", B[f_]["T0"]))
        L += ["", "Note: peer agreement is not a definition of the typical answer; see the references below.", ""]
    R = s["references"]
    L += ["## Objective-predictability references (label-tolerant answers)", "",
          "| Format | Uniform | First-child heuristic matches key | LOO modal type matches key (coverage) | Own-model LOO modal matches key (coverage) |",
          "|---|---|---|---|---|"]
    for fmt in FORMATS:
        r = R[fmt]
        L.append(f"| {fmt} | {pc(R['uniform'][fmt])} | {iv(r['first_child_key'], False)} | {iv(r['modal_key'], False)} ({pc(r['modal_coverage'])}) | "
                 f"{iv(r['modal_own_key'], False)} ({pc(r['modal_own_coverage'])}) |")
    L += ["", "| Format | Arm | Answer = first child | Answer = LOO modal | Answer = own-model LOO modal | Kimi answer = LOO modal |", "|---|---|---|---|---|---|"]
    for fmt in FORMATS:
        for a in ARMS:
            r = R[fmt]
            L.append(f"| {fmt} | {a} | {iv(r[f'{a}_agrees_first_child'], False)} | {iv(r[f'{a}_agrees_modal'], False)} | {iv(r[f'{a}_agrees_modal_own'], False)} | "
                     f"{iv(r[f'{a}_agrees_modal_K'], False)} |")
    L += ["", "Pooled agreement cells need every model x menu cell to be covered; '—' means a cell was empty.", ""]
    P = s["positions"]
    L += ["## Positions (raw counts of displayed position 1/2/3)", "", "| Model | Format | Arm | Answer type position | T1 implied thing position |", "|---|---|---|---|---|"]
    fmtc = lambda c: " / ".join(str(c.get(i, c.get(str(i), 0))) for i in (1, 2, 3))
    for d in MODELS + ("pooled",):
        L.append(f"| {C.LABEL.get(d, 'Pooled')} | key | — | {fmtc(P['key_type'][d])} | {fmtc(P['key_thing'][d])} (key thing) |")
        for fmt in FORMATS:
            for a in ARMS:
                L.append(f"| {C.LABEL.get(d, 'Pooled')} | {fmt} | {a} | {fmtc(P['answer_type'][f'{d}|{fmt}|{a}'])} | "
                         f"{fmtc(P['answer_thing_T1'][f'{d}|{a}']) if fmt == 'T1' else ''} |")
    L += ["", "T1 accuracy by the key thing's displayed position (unweighted):", "", "| Model | Arm | Position 1 | Position 2 | Position 3 |", "|---|---|---|---|---|"]
    for d in MODELS + ("pooled",):
        for a in ARMS:
            x = P["acc_by_key_thing_pos"][f"{d}|{a}"]
            g = lambda i: (lambda y: f"{pc(y['acc'])} (n {y['n']})" if y else "—")(x.get(i) or x.get(str(i)))
            L.append(f"| {C.LABEL.get(d, 'Pooled')} | {a} | {g(1)} | {g(2)} | {g(3)} |")
    IP = s["implied_parent"]
    L += ["", "## T1 output-implied parent (the thing above the answered type equals the key's thing; implied by the answer, not trace evidence)", "",
          "| Scope | Off | High | High − Off |", "|---|---|---|---|"]
    for scope in ("K", "D", "G", "pooled"):
        x = IP[scope]
        L.append(f"| {C.LABEL.get(scope, 'Pooled')} | {iv(x['off'], False)} | {iv(x['high'], False)} | {iv(x['high_minus_off'])} |")
    AR = s["archived"]
    L += ["", "## Archived references", "", "G2 = G repeatability (Exp108, full path): " + ", ".join(
        f"{C.LABEL[d]} {v['g2_equals_g']}/{v['n']}" for d, v in AR["repeatability"].items()) + f"; {AR['n_stable']} stable keys.", "",
          "Stable-key sensitivity (units whose Exp108 G2 repeated G):", "", "| Scope | n (ΔT1) | ΔT1 | ΔT0 | Gap-specific |", "|---|---|---|---|---|"]
    for scope in ("K", "D", "G", "pooled"):
        d = AR["stable"][scope]
        L.append(f"| {C.LABEL.get(scope, 'Pooled')} | {d['dT1']['n']} | {iv(d['dT1'])} | {iv(d['dT0'])} | {iv(d['gap'])} |")
    L += ["", f"Scored against the archived G2 path instead (cue-compatible G2 rows only: T1 {AR['n_g2_compatible']['T1']}, T0 {AR['n_g2_compatible']['T0']}):", "",
          "| Format | Scope | Off | High | High − Off |", "|---|---|---|---|---|"]
    for fmt in FORMATS:
        for scope in ("K", "D", "G", "pooled"):
            x = AR["vs_g2"][fmt][scope]
            L.append(f"| {fmt} | {C.LABEL.get(scope, 'Pooled')} | {iv(x['off'], False)} | {iv(x['high'], False)} | {iv(x['high_minus_off'])} |")
    L += ["", "Drift: fresh Off against the archived Exp108 reply to the identical body:", "", "| Format | Scope | Fresh Off − archived (hit) | Identical reply |", "|---|---|---|---|"]
    for fmt in FORMATS:
        for scope in ("K", "D", "G", "pooled"):
            x = AR["drift"][fmt][scope]
            L.append(f"| {fmt} | {C.LABEL.get(scope, 'Pooled')} | {iv(x['fresh_minus_archived'])} | {x['identical_reply']}/{x['n']} |")
    L += ["", "Exp108 historical accuracy (descriptive references; not fresh controls):", "", "| Condition | Pooled | DeepSeek | GLM | Kimi |", "|---|---|---|---|---|"]
    for c, v in AR["historical_108"].items():
        L.append(f"| {c} | {pc(v['pooled'])} | {pc(v['D'])} | {pc(v['G'])} | {pc(v['K'])} |")
    L += ["", "## Reply quality", "", "| Model | Format | Arm | Resolved | Label-tolerant statuses | Strict statuses | Rescued | Length | Reasoning reported | Median / max completion tokens | Mean reasoning tokens | Cost | Median latency (s) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, x in Q.items():
        d, fmt, a = key.split("|")
        L.append(f"| {C.LABEL[d]} | {fmt} | {a} | {x['resolved']}/{x['n']} | {json.dumps(x['tol'])} | {json.dumps(x['strict'])} | {x['rescued']} | {x['length']} | "
                 f"{x['reasoning_reported']} | {x['completion_median']} / {x['completion_max']} | {round(x['reasoning_mean']) if x['reasoning_mean'] is not None else '—'} | "
                 f"${x['cost']:.4f} | {x['latency_median_s']} |")
    T = s["traces"]
    L += ["", "## High T1 trace diagnostic (deterministic mention counts in returned text; not evidence of a computation)", "",
          "| Model | Traces | With text | No candidate thing | Thing before type | Several things | Explicit selection | Ambiguous (≥2 selected) | Unique selected | = key thing | = implied parent | key thing, wrong type |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for d in MODELS + ("pooled",):
        x = T[d]
        L.append(f"| {C.LABEL.get(d, 'Pooled')} | {x['n']} | {x['with_text']} | {x['no_candidate']} | {x['thing_before_type']} | {x['multiple']} | {x['any_selected']} | "
                 f"{x['ambiguous_selected']} | {x['unique_selected']} | {x['unique_matches_key_thing']} | {x['unique_matches_implied']} | {x['key_thing_right_type_wrong']} |")
    r = s["run"]
    L += ["", "## Run", "", f"- Main rows resolved {r['main_resolved']}/{r['main_rows']}; smoke calls {r['smoke_calls']}; failures {r['failures']}; retries {r['retries']}.",
          f"- Billed ${r['billed']}, provisional holds ${r['provisional']}, committed ${r['committed']} of the ${r['cap']} cap.",
          "- Cost by model and arm: " + ", ".join(f"{k} ${v:.4f}" for k, v in r["cost_by_model_arm"].items()) + ".",
          f"- First and last main reply: {r['first']} – {r['last']}.", ""]
    return "\n".join(L)


def figure(exp, s):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    exp = Path(exp)
    (exp / "figures").mkdir(exist_ok=True)
    A = s["A"]["tol"]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(width_ratios=[1.6, 1]))
    ax = axs[0]
    scopes = ("K", "D", "G", "pooled")
    colors = {"off": "#8a8f98", "high": "#2a6fdb"}
    x0 = 0
    ticks, labels = [], []
    for scope in scopes:
        for fmt in FORMATS:
            for j, a in enumerate(ARMS):
                e = A[scope][f"{fmt}_{a}"]
                if e.get("available"):
                    xx = x0 + (j - 0.5) * 0.35
                    ax.bar(xx, 100 * e["est"], 0.33, color=colors[a], label=a.capitalize() if (scope, fmt) == ("K", "T1") else None)
                    ax.errorbar(xx, 100 * e["est"], yerr=[[100 * (e["est"] - e["lo"])], [100 * (e["hi"] - e["est"])]], color="#222", capsize=3, lw=1)
            ticks.append(x0)
            labels.append(f"{C.LABEL.get(scope, 'Pooled').split()[0]}\n{fmt}")
            x0 += 1
        x0 += 0.5
    ax.set_xticks(ticks, labels, fontsize=8)
    ax.set_ylabel("Matches archived type (%)")
    ax.set_title("Off vs High reasoning: T1 (thing hidden) and T0 (thing given)", fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax = axs[1]
    BK = s["B"]["tol"]["K"]["primary"]
    items = [("Own\nOff", BK["own_off"], "#8a8f98"), ("Peer\nOff", BK["peer_off"], "#c9ccd1"), ("Own\nHigh", BK["own_high"], "#2a6fdb"),
             ("Peer\nHigh", BK["peer_high"], "#9dbdf0"), ("Δspec\nHigh − Off", BK["dspec"], "#d9822b")]
    for i, (lab, e, col) in enumerate(items):
        if e.get("available"):
            ax.bar(i, 100 * e["est"], 0.6, color=col)
            ax.errorbar(i, 100 * e["est"], yerr=[[100 * (e["est"] - e["lo"])], [100 * (e["hi"] - e["est"])]], color="#222", capsize=3, lw=1)
    ax.axhline(0, color="#444", lw=0.8)
    ax.set_xticks(range(len(items)), [i[0] for i in items], fontsize=8)
    ax.set_ylabel("% of pairs (Δspec in pp)")
    ax.set_title(f"Kimi T1, discordant keys ({BK['pairs']} pairs, {BK['units']} displays)", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(exp / "figures" / "e116_high_reasoning.png", dpi=150)
    plt.close(fig)

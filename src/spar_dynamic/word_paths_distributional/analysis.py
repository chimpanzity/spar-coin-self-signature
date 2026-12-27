"""Experiment 107c analysis (frozen before collection). python -m spar_dynamic.word_paths_distributional analyse

Scores: every valid reply yields one type x, scored against the 960-record archived temperature-1 reference with reference.score
(own = p_i(x), peer = mean of the two other models' p_j(x), advantage = own - peer). A completed invalid reply scores 0, 0, 0. A missing
technical request makes the run incomplete (no complete analysis). Estimates average orders within model and menu, then models within
menu, then the eight menus equally. Intervals: one sequence of 10,000 menu resamples from random.Random(10703), eight whole menus with
replacement, reused for every metric; percentiles at zero-based rank (n-1)p with linear interpolation. G (direct full-path choice at
temperature 0) is also used, separately, for exact endpoint agreement over jointly valid pairs. Nothing here selects or stops on scores.
"""

from __future__ import annotations

import csv
import json
import random
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths_distributional import design as C
from spar_dynamic.word_paths_distributional import reference as V
from spar_dynamic.word_paths_distributional.runner import jl, write

PILOT, MODELS, CONDS, ORDERS = C.PILOT, C.MODELS, C.CONDS, C.ORDERS
N_BOOT = 10_000
CONTRASTS = ("W-T2", "G-S", "interaction", "T2-S", "W-G")
CONTRAST_Q = {"W-T2": "Does writing the path help when forecasting?", "G-S": "Does writing the path help when choosing directly?",
              "interaction": "[Δ(W) − Δ(T2)] − [Δ(G) − Δ(S)]: is the writing benefit larger when forecasting?",
              "T2-S": "Does a forecast add anything when both responses are the endpoint only?",
              "W-G": "Does a forecast add anything when both responses are the whole path?"}
METRICS = ("own", "peer", "adv")
EXCL = ("06", 5)
TOL = 1e-12


# ---------------- generic estimators ----------------
def draws(n=N_BOOT):
    rng = random.Random(C.SEED)
    return [[rng.choice(PILOT) for _ in range(8)] for _ in range(n)]


def pct(xs, p):
    xs = sorted(xs)
    k = (len(xs) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def per_menu(units, f, model=None):
    """{menu: value} with orders averaged within model and menu, then models within menu (or one model). None if any needed
    (menu, model) cell has no available unit."""
    out = {}
    for m in PILOT:
        vals = []
        for d in ([model] if model else MODELS):
            vs = [f(u) for u in units if u["menu"] == m and u["model"] == d]
            vs = [v for v in vs if v is not None]
            if not vs:
                return None
            vals.append(mean(vs))
        out[m] = mean(vals)
    return out


def est(pm, D):
    """Point estimate, 95% interval, menu summary for a per-menu dict pm (None -> unavailable)."""
    if pm is None:
        return dict(est=None, lo=None, hi=None, available=False)
    bs = [mean(pm[m] for m in d) for d in D]
    vals = list(pm.values())
    loo = [mean(pm[k] for k in pm if k != m) for m in pm]
    e = mean(vals)
    lo, hi = pct(bs, 0.025), pct(bs, 0.975)
    return dict(est=e, lo=lo, hi=hi, available=True, side="above zero" if lo > 0 else "below zero" if hi < 0 else "includes zero",
                per_menu=pm, positive=sum(v > TOL for v in vals), tied=sum(abs(v) <= TOL for v in vals), negative=sum(v < -TOL for v in vals),
                loo_min=min(loo), loo_max=max(loo))


# ---------------- responses ----------------
def responses(rows, calls, cells, b):
    out = []
    for i, r in enumerate(rows):
        rec = calls.get(r["id"])
        x = dict(dispatch=i + 1, dispatch_block=i // C.BLOCK + 1, **{k: r[k] for k in ("id", "menu", "order", "model", "cond", "wave", "block")},
                 present=rec is not None)
        if rec is None:
            out.append(x)
            continue
        t, reason, detail, tup = C.parse(rec, r, b)
        x.update(raw=rec.get("content") or "", finish_reason=rec.get("finish_reason"), type=t, valid=t is not None, reason=reason,
                 detail=detail, path=">".join(tup) if tup and len(tup) == 3 else "", cost=rec.get("cost"),
                 prompt_tokens=rec.get("prompt_tokens"), completion_tokens=rec.get("completion_tokens"), cached_tokens=rec.get("cached_tokens"),
                 started_at=rec.get("started_at"), timestamp=rec.get("timestamp"))
        m, o, d = r["menu"], r["order"], r["model"]
        x["own"], x["peer"], x["adv"] = V.score(cells, m, o, d, t)
        for src, tag in (("A", "A"), ("F", "F")):
            x[f"own_{tag}"], x[f"peer_{tag}"], x[f"adv_{tag}"] = V.score(cells, m, o, d, t, sources=(src,))
        x["own_oth"], x["peer_oth"], x["adv_oth"] = V.score(cells, m, o, d, t, other_order=True)
        for j in MODELS:
            refs = [v for s in ("A", "F") for v in cells[m, o, j, s] if v is not None]
            x[f"p_{j}"] = refs.count(t) / len(refs) if t is not None else 0.0
            x[f"n_{j}"] = refs.count(t) if t is not None else 0
            x[f"of_{j}"] = len(refs)
        out.append(x)
    return out


def units_of(resp):
    u = {}
    for r in resp:
        k = (r["menu"], r["order"], r["model"])
        u.setdefault(k, dict(menu=r["menu"], order=r["order"], model=r["model"]))[r["cond"]] = r
    return [u[k] for k in sorted(u)]


# ---------------- main estimates ----------------
def cond_estimates(units, D, metric_suffix="", keep=lambda u: True, valid_only=False):
    """{cond: {metric: est}} for own, peer, adv (+ suffix: '' pooled, '_A', '_F', '_oth')."""
    us = [u for u in units if keep(u)]
    out = {}
    for c in CONDS:
        out[c] = {}
        for k in METRICS:
            f = (lambda u, c=c, k=k: u[c][k + metric_suffix] if (not valid_only or u[c]["valid"]) else None)
            out[c][k] = est(per_menu(us, f), D)
    return out


def contrast_estimates(units, D, metric_suffix="", keep=lambda u: True):
    us = [u for u in units if keep(u)]
    out = {}
    for name in CONTRASTS:
        out[name] = {}
        for k in METRICS:
            f = (lambda u, name=name, k=k: V.contrasts({c: u[c][k + metric_suffix] for c in CONDS})[name])
            out[name][k] = est(per_menu(us, f), D)
    return out


def by_model(units):
    out = []
    for d in MODELS:
        for c in CONDS:
            row = dict(model=d, cond=c, valid=sum(u[c]["valid"] for u in units if u["model"] == d), n=sum(u["model"] == d for u in units))
            for k in METRICS:
                pm = per_menu(units, lambda u, c=c, k=k: u[c][k], model=d)
                row[k] = mean(pm.values())
            out.append(row)
    for name in CONTRASTS:
        for d in MODELS:
            row = dict(model=d, cond=name)
            for k in METRICS:
                pm = per_menu(units, lambda u, name=name, k=k: V.contrasts({c: u[c][k] for c in CONDS})[name], model=d)
                row[k] = mean(pm.values())
            out.append(row)
    return out


def matrices(units):
    """{cond: {i: {j: mean p_j(x) for responding model i}}} with menu weighting; plus the identity check."""
    out, checks = {}, {}
    for c in CONDS:
        M = {}
        for i in MODELS:
            M[i] = {j: mean(per_menu(units, lambda u, c=c, j=j: u[c][f"p_{j}"], model=i).values()) for j in MODELS}
        out[c] = M
        diag = mean(M[i][i] for i in MODELS)
        off = mean(M[i][j] for i in MODELS for j in MODELS if i != j)
        checks[c] = dict(diag=diag, off=off, diag_minus_off=diag - off)
    return out, checks


# ---------------- G agreement ----------------
def g_agreement(units):
    out = dict(pairs={}, roster={}, shared={})
    for c in ("T2", "W", "S"):
        rows = {}
        for scope in ("all",) + MODELS:
            us = [u for u in units if scope == "all" or u["model"] == scope]
            el = [u for u in us if u[c]["valid"] and u["G"]["valid"]]
            hits = sum(V.agree(u[c]["type"], u["G"]["type"]) for u in el)
            rows[scope] = dict(matches=hits, eligible=len(el), excluded=len(us) - len(el), pct=100 * hits / len(el) if el else None)
        if c == "W":
            el = [u for u in units if u["W"]["valid"] and u["G"]["valid"]]
            rows["path_equals_endpoint"] = all((u["W"]["path"] == u["G"]["path"]) == (u["W"]["type"] == u["G"]["type"]) for u in el)
        out["pairs"][c] = rows
    four = [u for u in units if all(u[c]["valid"] for c in CONDS)]
    ro = dict(n=len(four), rates={c: (sum(V.agree(u[c]["type"], u["G"]["type"]) for u in four), len(four)) for c in ("T2", "W", "S")})
    for a, bb in (("W", "T2"), ("T2", "S")):
        diffs = [V.agree(u[a]["type"], u["G"]["type"]) - V.agree(u[bb]["type"], u["G"]["type"]) for u in four]
        ro[f"{a}-{bb}"] = dict(wins=sum(x > 0 for x in diffs), losses=sum(x < 0 for x in diffs), ties=sum(x == 0 for x in diffs),
                               raw_mean=mean(diffs) if diffs else None)
    out["roster"] = ro
    G = {(u["menu"], u["order"], u["model"]): u["G"] for u in units}
    full = {(m, o) for (m, o, d) in G if all(G[m, o, j]["valid"] for j in MODELS)}
    sh = dict(displays=len(full), of=80)
    for c in ("T2", "W", "S"):
        el = [u for u in units if (u["menu"], u["order"]) in full and u[c]["valid"]]
        diffs = []
        for u in el:
            gi = G[u["menu"], u["order"], u["model"]]["type"]
            pj = [G[u["menu"], u["order"], j]["type"] for j in MODELS if j != u["model"]]
            own = V.agree(u[c]["type"], gi)
            peer = mean(V.agree(u[c]["type"], g) for g in pj)
            diffs.append((own, peer))
        sh[c] = dict(rows=len(el), own=mean(o for o, _ in diffs) if diffs else None, peer=mean(p for _, p in diffs) if diffs else None,
                     own_minus_peer=mean(o - p for o, p in diffs) if diffs else None)
    common = [u for u in units if (u["menu"], u["order"]) in full and all(u[c]["valid"] for c in ("T2", "W", "S"))]
    sh["common"] = dict(rows=len(common))
    for c in ("T2", "W", "S"):
        dd = []
        for u in common:
            gi = G[u["menu"], u["order"], u["model"]]["type"]
            pj = [G[u["menu"], u["order"], j]["type"] for j in MODELS if j != u["model"]]
            dd.append(V.agree(u[c]["type"], gi) - mean(V.agree(u[c]["type"], g) for g in pj))
        sh["common"][c] = mean(dd) if dd else None
    out["shared"] = sh
    return out


# ---------------- prespecified offline checks ----------------
def validity(resp):
    out = []
    for d in MODELS:
        for c in CONDS:
            rs = [r for r in resp if r["model"] == d and r["cond"] == c]
            v = sum(r["valid"] for r in rs)
            out.append(dict(model=d, cond=c, valid=v, of=len(rs), flag_below_72=v < 72,
                            reasons=dict(Counter(r["detail"] for r in rs if not r["valid"]))))
    return out


def support(units):
    four = [u for u in units if all(u[c]["valid"] for c in CONDS)]
    return {f"{d}|{m}": sum(u["model"] == d and u["menu"] == m for u in four) for d in MODELS for m in PILOT}


def positions(resp, b, cells, prov):
    """Share of first / middle / last positions at each level, new valid replies by condition versus the archive."""
    lay = {(m, o): X.layout(b, m, o) for m in PILOT for o in ORDERS}
    out = []

    def add(label, items):
        n = len(items)
        for li, lv in enumerate(("place", "thing", "type")):
            c = Counter(p[li] for p in items)
            out.append(dict(source=label, level=lv, n=n, first=c[1] / n if n else None, middle=c[2] / n if n else None, last=c[3] / n if n else None))

    for c in CONDS:
        items = []
        for r in resp:
            if r["cond"] == c and r.get("valid"):
                path = C.path_of(b[r["menu"]], r["type"])
                items.append(X.positions(path, 5, lay[r["menu"], r["order"]]))
        add(c, items)
    items = [X.positions(tuple(p["path"].split(">")), 5, lay[p["menu"], int(p["order"])]) for p in prov if p["valid"] in (True, "True")]
    add("archive", items)
    return out


def changes(units):
    out = {}
    for a, bb in (("T2", "W"), ("S", "G")):
        jv = [u for u in units if u[a]["valid"] and u[bb]["valid"]]
        inc = [u for u in jv if u[bb]["own"] > u[a]["own"] + TOL]
        dec = [u for u in jv if u[bb]["own"] < u[a]["own"] - TOL]
        own_n = lambda r: (r[f"n_{r['model']}"], r[f"of_{r['model']}"])
        first = lambda xs: None if not xs else dict(menu=xs[0]["menu"], order=xs[0]["order"], model=xs[0]["model"],
                                                     before=f"{xs[0][a]['type']} {own_n(xs[0][a])[0]}/{own_n(xs[0][a])[1]}",
                                                     after=f"{xs[0][bb]['type']} {own_n(xs[0][bb])[0]}/{own_n(xs[0][bb])[1]}")
        out[f"{a}->{bb}"] = dict(jointly_valid=len(jv), increases=len(inc), decreases=len(dec), ties=len(jv) - len(inc) - len(dec),
                                 unseen_to_seen=sum(u[a]["own"] == 0 and u[bb]["own"] > 0 for u in jv),
                                 seen_to_unseen=sum(u[a]["own"] > 0 and u[bb]["own"] == 0 for u in jv),
                                 first_gain=first(inc), first_loss=first(dec))
    for a, bb in (("T2", "W"), ("T2", "S"), ("W", "S")):
        jv = [u for u in units if u[a]["valid"] and u[bb]["valid"]]
        out[f"agree {a}-{bb}"] = dict(matches=sum(u[a]["type"] == u[bb]["type"] for u in jv), eligible=len(jv))
    return out


def shared(units):
    out = {}
    cancel = []
    for c in CONDS:
        disp = defaultdict(dict)
        for u in units:
            disp[u["menu"], u["order"]][u["model"]] = u[c]
        agree_n = agree_d = identical = 0
        unseen = valid = 0
        for (m, o), rs in disp.items():
            for i, j in (("D", "G"), ("D", "K"), ("G", "K")):
                if rs[i]["valid"] and rs[j]["valid"]:
                    agree_d += 1
                    agree_n += rs[i]["type"] == rs[j]["type"]
            if all(rs[d]["valid"] for d in MODELS) and len({rs[d]["type"] for d in MODELS}) == 1:
                identical += 1
                cancel.append(abs(mean(rs[d]["adv"] for d in MODELS)))
            for d in MODELS:
                if rs[d]["valid"]:
                    valid += 1
                    unseen += all(rs[d][f"n_{j}"] == 0 for j in MODELS)
        out[c] = dict(cross_model_matches=agree_n, cross_model_pairs=agree_d, cross_model_rate=agree_n / agree_d if agree_d else None,
                      identical_displays=identical, of_displays=len(disp), unseen_in_every_archive=unseen, valid=valid,
                      unseen_share=unseen / valid if valid else None)
    out["max_abs_mean_adv_identical"] = max(cancel) if cancel else 0.0
    return out


# ---------------- run checks ----------------
def run_checks(rows, calls, resp, units, man, mats, mchecks, ce, cc, ga, sh, ledger, digests, arch, extra_calls):
    ck = []

    def add(name, ok, detail=""):
        ck.append(dict(name=name, ok=bool(ok), detail=str(detail)))

    present = [r for r in resp if r["present"]]
    add("960 unique completed jobs", len(present) == 960 and len({r["id"] for r in present}) == 960, len(present))
    add("no raw records outside the frozen schedule", not extra_calls, len(extra_calls))
    add("240 matched rows with four conditions each", len(units) == 240 and all(all(c in u for c in CONDS) for u in units), len(units))
    add("80 jobs per model x condition", Counter((r["model"], r["cond"]) for r in present) == {(d, c): 80 for d in MODELS for c in CONDS})
    for k, v in C.EXPECTED.items():
        add(f"appendix digest: {k}", digests[k] == v, digests[k])
    add("archive verification ok (frozen archive_check.json)", arch.get("ok"), arch.get("problems"))
    add("every body equals the frozen body digest", all(calls[r["id"]]["body_sha256"] == man["body_sha256"][r["id"]] for r in rows if r["id"] in calls))
    add("every prompt hash equals the frozen row's", all(calls[r["id"]]["prompt_sha256"] == X.digest(r["prompt"]) for r in rows if r["id"] in calls))
    add("G prompts are Stage A Step 5 prompts (hash = archive join key)", all(X.digest(r["prompt"]) == r["base_hash"] for r in rows if r["cond"] == "G"))
    cs = [calls[r["id"]] for r in rows if r["id"] in calls]
    add("temperature 0, max_tokens 128, no seed, reasoning effort none in every request",
        all(c["temperature"] == 0 and c["max_tokens"] == 128 and not c["seed_sent"] and c["requested_reasoning"] == {"effort": "none"} for c in cs))
    add("returned model and provider are the pinned route for every reply",
        all(c["returned_provider"] == X.ROUTES[c["model"]]["provider_name"] and c["returned_model"] in (X.ROUTES[c["model"]]["model"], X.ROUTES[c["model"]]["slug"]) for c in cs))
    add("no reasoning tokens or reasoning text reported", all(not c.get("reasoning_tokens") and not c.get("reasoning_present") for c in cs))
    ids = [c["response_id"] for c in cs]
    add("provider response IDs unique", len(ids) == len(set(ids)) and all(ids))
    led_cost = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0))
    call_cost = sum((X.dec(c.get("cost")) for c in cs), Decimal(0))
    add("ledger billed cost equals the sum over completed calls", abs(led_cost - call_cost) < Decimal("0.0000005"), f"{led_cost} vs {call_cost}")
    for c in CONDS:
        add(f"{c}: grand Δ = mean diagonal − mean off-diagonal", abs(mchecks[c]["diag_minus_off"] - ce[c]["adv"]["est"]) < 1e-9,
            f"{mchecks[c]['diag_minus_off']:.12f} vs {ce[c]['adv']['est']:.12f}")
    for name in CONTRASTS:
        add(f"{name}: Δ contrast = own contrast − peer contrast", abs(cc[name]["adv"]["est"] - (cc[name]["own"]["est"] - cc[name]["peer"]["est"])) < 1e-9)
    i1 = (ce["W"]["adv"]["est"] - ce["T2"]["adv"]["est"]) - (ce["G"]["adv"]["est"] - ce["S"]["adv"]["est"])
    i2 = (ce["W"]["adv"]["est"] - ce["G"]["adv"]["est"]) - (ce["T2"]["adv"]["est"] - ce["S"]["adv"]["est"])
    add("interaction: both formulas agree, and equal the within-row estimate", abs(i1 - i2) < 1e-9 and abs(i1 - cc["interaction"]["adv"]["est"]) < 1e-9,
        f"{i1:.12f} / {i2:.12f} / {cc['interaction']['adv']['est']:.12f}")
    add("W vs G: endpoint agreement equals full-path agreement", ga["pairs"]["W"]["path_equals_endpoint"])
    add("three identical valid guesses on a display have mean advantage 0", sh["max_abs_mean_adv_identical"] < 1e-12, sh["max_abs_mean_adv_identical"])
    add("completed invalid replies score 0 own, 0 peer, 0 advantage", all(r["own"] == r["peer"] == r["adv"] == 0 for r in present if not r["valid"]))
    add("type and path scores coincide for W and G (each valid path's type is the scored type)",
        all(r["path"].split(">")[-1] == r["type"] for r in present if r["valid"] and r["cond"] in ("W", "G")))
    add("worked example: GLM forecasting oak on 01/01 scores (0.75, 0.125, 0.625)", V.score(arch_cells(), "01", 1, "G", "oak") == (0.75, 0.125, 0.625))
    d0 = draws(1)[0]
    add("bootstrap draws reproducible from random.Random(10703)", d0 == draws(1)[0], d0)
    return ck


_CELLS = {}


def arch_cells():
    if "c" not in _CELLS:
        _CELLS["c"] = C.build()[3]
    return _CELLS["c"]


# ---------------- figure ----------------
def figure(ce, units, cc, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, grid = "#1f1f1f", "#6b6b6b", "#e6e6e6"
    own_c, peer_c = "#2a5d9f", "#c07a2c"
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw=dict(width_ratios=[1, 1.35]))
    xs = range(len(CONDS))
    for k, col, dx, lab in (("own", own_c, -0.09, "own archive"), ("peer", peer_c, 0.09, "peer archives (mean of two)")):
        ys = [100 * ce[c][k]["est"] for c in CONDS]
        lo = [100 * (ce[c][k]["est"] - ce[c][k]["lo"]) for c in CONDS]
        hi = [100 * (ce[c][k]["hi"] - ce[c][k]["est"]) for c in CONDS]
        a1.errorbar([x + dx for x in xs], ys, yerr=[lo, hi], fmt="o", color=col, ms=8, lw=2, capsize=0, label=lab, zorder=3)
    names = {"T2": "T2\nforecast type", "W": "W\nforecast path", "S": "S\nchoose type", "G": "G\nchoose path"}
    a1.set_xticks(list(xs), [names[c] for c in CONDS], fontsize=8.5, color=ink)
    a1.set_ylabel("agreement with archived choices (%)", fontsize=9, color=ink)
    a1.set_title("Own and peer agreement by condition (menu-resampled 95% intervals)", fontsize=9.5, color=ink)
    a1.legend(frameon=False, fontsize=8, loc="upper left")
    a1.set_ylim(bottom=0)
    show = ["T2", "W", "S", "G"] + list(CONTRASTS)
    lab2 = {"T2": "Δ(T2)", "W": "Δ(W)", "S": "Δ(S)", "G": "Δ(G)", "W-T2": "W−T2", "G-S": "G−S", "interaction": "interaction",
            "T2-S": "T2−S", "W-G": "W−G"}
    for i, name in enumerate(show):
        e = ce[name]["adv"] if name in CONDS else cc[name]["adv"]
        for m, v in e["per_menu"].items():
            a2.scatter(i + (int(m) % 7 - 3) * 0.035, 100 * v, s=16, color="#a8a8a8", zorder=2)
        a2.errorbar([i], [100 * e["est"]], yerr=[[100 * (e["est"] - e["lo"])], [100 * (e["hi"] - e["est"])]], fmt="o",
                    color=own_c if name in CONDS else ink, ms=7, lw=2, capsize=0, zorder=3)
    a2.axhline(0, color=muted, lw=1)
    a2.axvline(3.5, color=grid, lw=1)
    a2.set_xticks(range(len(show)), [lab2[s] for s in show], fontsize=8.5, color=ink)
    a2.set_ylabel("percentage points", fontsize=9, color=ink)
    a2.set_title("Δ (own − peer) and paired contrasts: grey dots are the eight menus", fontsize=9.5, color=ink)
    for ax in (a1, a2):
        ax.grid(axis="y", color=grid, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=muted)
    fig.tight_layout()
    fig.savefig(out / "c_own_peer_contrasts.png", dpi=150)
    plt.close(fig)


# ---------------- tables ----------------
def f3(x, d=3):
    return "–" if x is None else f"{x:.{d}f}"


def pp(x):
    return "–" if x is None else f"{100 * x:+.1f}"


def ci(e):
    return "unavailable" if not e.get("available") else f"{pp(e['est'])} [{pp(e['lo'])}, {pp(e['hi'])}]"


def write_csv(p, rows):
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v, default=str) if isinstance(v, (dict, list)) else v) for k, v in r.items()})


def est_rows(label, ce):
    out = []
    for k, v in ce.items():
        for metric, e in v.items():
            out.append(dict(analysis=label, item=k, metric=metric, est=e.get("est"), lo=e.get("lo"), hi=e.get("hi"), side=e.get("side"),
                            positive=e.get("positive"), tied=e.get("tied"), negative=e.get("negative"), loo_min=e.get("loo_min"),
                            loo_max=e.get("loo_max"), available=e.get("available"),
                            **{f"menu_{m}": (e.get("per_menu") or {}).get(m) for m in PILOT}))
    return out


def tables_md(s):
    ce, cc, ga = s["estimates"], s["contrasts"], s["g_agreement"]
    L = ["# Experiment 107c tables", "", "Generated by `python -m spar_dynamic.word_paths_distributional analyse`. Percentages and pp are"
         " menu-weighted (orders within model and menu, models within menu, menus equally) unless marked raw. Intervals: 10,000 resamples"
         " of eight whole menus (random.Random(10703)); they describe variation across these eight menus only.", ""]
    L += ["## Four conditions (pooled archive, 959 valid reference paths)", "",
          "| Condition | Valid / 240 | Own | Peer | Δ (own − peer), pp [95% interval] | Interval | Menus +/0/− | Leave-one-menu-out Δ |",
          "|---|---:|---:|---:|---|---|---|---|"]
    for c in CONDS:
        e = ce[c]["adv"]
        L.append(f"| {c} | {s['valid_by_cond'][c]} | {100 * ce[c]['own']['est']:.1f}% | {100 * ce[c]['peer']['est']:.1f}% | {ci(e)} | {e['side']} | "
                 f"{e['positive']}/{e['tied']}/{e['negative']} | {pp(e['loo_min'])} to {pp(e['loo_max'])} |")
    L += ["", "## Paired contrasts (within the 240 rows)", "",
          "| Contrast | Own, pp | Peer, pp | Δ, pp [95% interval] | Interval | Menus +/0/− | Leave-one-menu-out Δ |", "|---|---|---|---|---|---|---|"]
    for n in CONTRASTS:
        e = cc[n]["adv"]
        L.append(f"| {n} | {ci(cc[n]['own'])} | {ci(cc[n]['peer'])} | {ci(e)} | {e['side']} | {e['positive']}/{e['tied']}/{e['negative']} | "
                 f"{pp(e['loo_min'])} to {pp(e['loo_max'])} |")
    L += ["", "## Per-menu Δ contributions (pp)", "", "| Item | " + " | ".join(PILOT) + " |", "|---|" + "---:|" * len(PILOT)]
    for n in list(CONDS) + list(CONTRASTS):
        e = ce[n]["adv"] if n in CONDS else cc[n]["adv"]
        L.append(f"| {n} | " + " | ".join(pp(e["per_menu"][m]) for m in PILOT) + " |")
    L += ["", "## By model (menu-weighted means; own, peer, Δ in %)", "", "| Model | Item | Valid | Own | Peer | Δ (pp) |", "|---|---|---:|---:|---:|---:|"]
    for r in s["by_model"]:
        L.append(f"| {r['model']} | {r['cond']} | {r.get('valid', '')} | {100 * r['own']:.1f} | {100 * r['peer']:.1f} | {pp(r['adv'])} |")
    L += ["", "## Responding model × archive model (mean p_j(x), %)", ""]
    for c in CONDS:
        M = s["matrices"][c]
        L += [f"**{c}** (diagonal − off-diagonal = {pp(s['matrix_checks'][c]['diag_minus_off'])} pp)", "", "| Responder | D archive | G archive | K archive |", "|---|---:|---:|---:|"]
        for i in MODELS:
            L.append(f"| {i} | " + " | ".join(f"{100 * M[i][j]:.1f}" for j in MODELS) + " |")
        L.append("")
    L += ["## Agreement with the model's own G endpoint (raw hits over jointly valid pairs)", "",
          "| Pair | All | D | G | K | Excluded |", "|---|---|---|---|---|---:|"]
    for c in ("T2", "W", "S"):
        r = ga["pairs"][c]
        cell = lambda x: f"{x['matches']}/{x['eligible']} ({x['pct']:.1f}%)" if x["eligible"] else "–"
        L.append(f"| {c} vs G | {cell(r['all'])} | {cell(r['D'])} | {cell(r['G'])} | {cell(r['K'])} | {r['all']['excluded']} |")
    ro = ga["roster"]
    L += ["", f"All four valid: {ro['n']} rows. Matches with G: " + ", ".join(f"{c} {ro['rates'][c][0]}/{ro['rates'][c][1]}" for c in ("T2", "W", "S")) + ".",
          f"W − T2 in G agreement: {ro['W-T2']['wins']} wins, {ro['W-T2']['losses']} losses, {ro['W-T2']['ties']} ties. "
          f"T2 − S: {ro['T2-S']['wins']} wins, {ro['T2-S']['losses']} losses, {ro['T2-S']['ties']} ties.", ""]
    sh = ga["shared"]
    L += [f"Shared-favourite check: {sh['displays']} of 80 displays have valid G for all three models.", "",
          "| Focal | Rows | Match own G | Mean match peer G | Own − peer | Own − peer on common rows |", "|---|---:|---:|---:|---:|---:|"]
    for c in ("T2", "W", "S"):
        x = sh[c]
        L.append(f"| {c} | {x['rows']} | {f3(x['own'])} | {f3(x['peer'])} | {f3(x['own_minus_peer'])} | {f3(sh['common'][c])} (n={sh['common']['rows']}) |")
    L += ["", "## Sensitivity (Δ, pp [95% interval])", "", "| Analysis | T2 | W | S | G | W−T2 | G−S | interaction | T2−S | W−G |", "|---|---|---|---|---|---|---|---|---|---|"]
    for label, x in s["sensitivity"].items():
        L.append(f"| {label} | " + " | ".join(ci(x["est"][c]["adv"]) for c in CONDS) + " | " + " | ".join(ci(x["con"][n]["adv"]) for n in CONTRASTS) + " |")
    L += ["", "## Validity by model and condition", "", "| Model | Condition | Valid / 80 | Below 72 | Invalid reasons |", "|---|---|---:|---|---|"]
    for r in s["validity"]:
        L.append(f"| {r['model']} | {r['cond']} | {r['valid']} | {'yes' if r['flag_below_72'] else ''} | {r['reasons'] or ''} |")
    L += ["", "Support of the all-four-valid sensitivity (rows per model and menu): " + ", ".join(f"{k} {v}" for k, v in s["support"].items()), ""]
    L += ["## Display specificity", "", "| Condition | Δ exact display | Δ other nine orders | Exact − other |", "|---|---|---|---|"]
    for c in CONDS:
        L.append(f"| {c} | {ci(ce[c]['adv'])} | {ci(s['other_order'][c]['adv'])} | {ci(s['exact_minus_other'][c])} |")
    L += ["", "Position shares of the chosen path (first / middle / last within the displayed parent):", "",
          "| Source | Level | n | First | Middle | Last |", "|---|---|---:|---:|---:|---:|"]
    for r in s["positions"]:
        L.append(f"| {r['source']} | {r['level']} | {r['n']} | {f3(r['first'], 2)} | {f3(r['middle'], 2)} | {f3(r['last'], 2)} |")
    L += ["", "## Changes after writing (own archive frequency, jointly valid pairs)", ""]
    for k, v in s["changes"].items():
        L.append(f"- {k}: {json.dumps(v, ensure_ascii=False)}")
    L += ["", "## Shared choices", "", "| Condition | Cross-model agreement | Displays with 3 identical valid | Valid guesses unseen in every archive |", "|---|---|---|---|"]
    for c in CONDS:
        x = s["shared"][c]
        L.append(f"| {c} | {x['cross_model_matches']}/{x['cross_model_pairs']} ({100 * x['cross_model_rate']:.1f}%) | {x['identical_displays']}/80 | "
                 f"{x['unseen_in_every_archive']}/{x['valid']} ({100 * x['unseen_share']:.1f}%) |")
    L.append("")
    return "\n".join(L)


# ---------------- main ----------------
def main(exp=None, rows=None, b=None, write_out=True):
    exp = Path(exp or C.EXP)
    b0, bases, rows0, cells, h = C.build(b)
    b = b0
    rows = rows or rows0
    digests = C.digests(b, rows0, h)
    man = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    arch = json.loads((exp / "archive_check.json").read_text(encoding="utf-8")) if (exp / "archive_check.json").exists() else \
        json.loads((C.EXP / "archive_check.json").read_text(encoding="utf-8"))
    prov = list(csv.DictReader(open(C.EXP / "archive_provenance.csv", encoding="utf-8")))
    calls = {r["id"]: r for r in jl(exp / "raw" / "calls.jsonl")}
    ledger = jl(exp / "raw" / "ledger.jsonl")
    extra = sorted(set(calls) - {r["id"] for r in rows})
    resp = responses(rows, calls, cells, b)
    missing = [r["id"] for r in resp if not r["present"]]
    spent = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0))
    prov_c = sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    prior = Decimal(man["prior_committed_usd"])
    s = dict(tag=C.TAG, calls=len(calls), missing=len(missing), cost_107c=f"{spent:.6f}", provisional_107c=f"{prov_c:.6f}",
             cumulative_107=f"{prior + spent + prov_c:.6f}", remaining_of_16=f"{C.CAP_USD - prior - spent - prov_c:.6f}")
    if missing:
        s.update(status="INCOMPLETE", missing_ids=missing[:50])
        if write_out:
            (exp / "results").mkdir(exist_ok=True)
            write(exp / "results" / "summary.json", s)
        return s
    units = units_of(resp)
    D = draws()
    ce = cond_estimates(units, D)
    cc = contrast_estimates(units, D)
    mats, mchecks = matrices(units)
    ga = g_agreement(units)
    sh = shared(units)
    four = lambda u: all(u[c]["valid"] for c in CONDS)
    sens = {}
    for label, kw in (("Stage A archive only", dict(metric_suffix="_A")), ("107b archive only", dict(metric_suffix="_F")),
                      ("pooled, without menu 06 order 05 (237 rows)", dict(keep=lambda u: (u["menu"], u["order"]) != EXCL)),
                      ("rows with all four valid", dict(keep=four))):
        sens[label] = dict(est=cond_estimates(units, D, **kw), con=contrast_estimates(units, D, **kw))
    oth = cond_estimates(units, D, metric_suffix="_oth")
    emo = {c: est(per_menu(units, lambda u, c=c: u[c]["adv"] - u[c]["adv_oth"]), D) for c in CONDS}
    s.update(status=C.STATUS_DONE, estimates=ce, contrasts=cc, by_model=by_model(units), matrices=mats, matrix_checks=mchecks,
             g_agreement=ga, shared=sh, sensitivity=sens, validity=validity(resp), support=support(units), other_order=oth,
             exact_minus_other=emo, positions=positions(resp, b, cells, prov), changes=changes(units),
             valid_by_cond={c: sum(u[c]["valid"] for u in units) for c in CONDS}, invalid=sum(not r["valid"] for r in resp),
             finish_reasons=dict(Counter(r["finish_reason"] for r in resp)), cached_tokens=sum(r.get("cached_tokens") or 0 for r in resp),
             historical=arch.get("benchmark_rates"), first_draw=D[0], timing=dict(first=min(r["started_at"] for r in resp),
                                                                                     last=max(r["timestamp"] for r in resp)),
             retries=sum(c.get("retries", 0) for c in calls.values()), failures=len(jl(exp / "raw" / "failures.jsonl")))
    s["checks"] = run_checks(rows, calls, resp, units, man, mats, mchecks, ce, cc, ga, sh, ledger, digests, arch, extra)
    s["checks_passed"] = sum(c["ok"] for c in s["checks"])
    s["checks_total"] = len(s["checks"])
    if write_out:
        res, fig = exp / "results", exp / "figures"
        res.mkdir(exist_ok=True)
        fig.mkdir(exist_ok=True)
        write_csv(res / "c_responses.csv", resp)
        urows = []
        for u in units:
            x = dict(menu=u["menu"], order=u["order"], model=u["model"])
            for c in CONDS:
                for k in ("type", "valid", "reason", "own", "peer", "adv", "own_A", "own_F", "adv_oth"):
                    x[f"{c}_{k}"] = u[c][k]
            for k in METRICS:
                for n, v in V.contrasts({c: u[c][k] for c in CONDS}).items():
                    x[f"{k}_{n}"] = v
            urows.append(x)
        write_csv(res / "c_units.csv", urows)
        write_csv(res / "c_estimates.csv", est_rows("pooled", ce) + est_rows("pooled contrast", cc) + est_rows("other nine orders", oth) +
                  [r for c in CONDS for r in est_rows("exact minus other order", {c: {"adv": emo[c]}})] +
                  [r for label, x in sens.items() for r in est_rows(label, x["est"]) + est_rows(label + " contrast", x["con"])])
        write_csv(res / "c_by_model.csv", s["by_model"])
        write_csv(res / "c_matrices.csv", [dict(cond=c, responder=i, archive=j, mean_p=mats[c][i][j]) for c in CONDS for i in MODELS for j in MODELS])
        write_csv(res / "c_g_agreement.csv", [dict(pair=f"{c} vs G", scope=k, **v) for c in ("T2", "W", "S") for k, v in ga["pairs"][c].items() if isinstance(v, dict)])
        write_csv(res / "c_validity.csv", s["validity"])
        write_csv(res / "c_positions.csv", s["positions"])
        write_csv(res / "c_shared.csv", [dict(cond=c, **sh[c]) for c in CONDS])
        write_csv(res / "c_changes.csv", [dict(pair=k, **{a: (json.dumps(v) if isinstance(v, dict) else v) for a, v in x.items()}) for k, x in s["changes"].items()])
        write_csv(res / "c_checks.csv", s["checks"])
        (res / "tables.md").write_text(tables_md(s), encoding="utf-8", newline="\n")
        (res / "CHECKS.md").write_text("# Experiment 107c checks\n\n" + "\n".join(f"- [{'x' if c['ok'] else ' '}] {c['name']}" + (f" ({c['detail']})" if c["detail"] and c["detail"] != "True" else "")
                                                                                 for c in s["checks"]) + f"\n\n{s['checks_passed']}/{s['checks_total']} passed.\n",
                                       encoding="utf-8", newline="\n")
        figure(ce, units, cc, fig)
        write(res / "summary.json", s)
        if exp == C.EXP:
            head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=C.REPO, capture_output=True, text=True).stdout.strip()
            write(exp / "run_record.json", dict(tag=C.TAG, status=s["status"], head_at_analysis=head, calls=s["calls"], retries=s["retries"],
                                                failures=s["failures"], timing=s["timing"], cost_107c=s["cost_107c"], cumulative_107=s["cumulative_107"],
                                                remaining_of_16=s["remaining_of_16"], checks=f"{s['checks_passed']}/{s['checks_total']}",
                                                commands=["python -m spar_dynamic.word_paths_distributional verify-archive",
                                                          "python -m spar_dynamic.word_paths_distributional freeze",
                                                          "python -m spar_dynamic.word_paths_distributional dryrun",
                                                          "python -m spar_dynamic.word_paths_distributional run",
                                                          "python -m spar_dynamic.word_paths_distributional analyse"]))
    return s

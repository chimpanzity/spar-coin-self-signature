"""Experiment 107d analysis (frozen before collection). python -m spar_dynamic.word_paths_hidden_step analyse

Scores: every completed reply is scored with the appendix's evaluate() against the same model's original 107c G path on that display
(the scoring key). Status ok scores 1 if it matches the key at the requested level; off_branch and every parser failure score 0; a
missing technical request leaves the run incomplete (no complete analysis). 107c T2, S and W are reused as historical rows (hit = same
endpoint as G; W hit = same full path; the invalid T2 is a miss). Row-level quantities come from the appendix's costs():
J1 = H0 x T0, D1 = J1 - T1 (primary, "cost1"), J2 = P0 x H0 x T0, J2 - T2 (cross-run, "cost2"). Estimates average orders within model
and menu, then models within menu, then the eight menus equally; restricted sets use the available orders in each cell, and an empty
required cell makes the balanced estimate unavailable (raw counts are still given). Intervals: one sequence of 10,000 menu resamples
from random.Random(10704), [rng.choice(PILOT) for _ in range(8)] per draw, reused for every menu-weighted estimate; 2.5th and 97.5th
percentiles at zero-based rank (n-1)p with linear interpolation. Only D1 is compared with zero as the primary comparison.
"""

from __future__ import annotations

import csv
import json
import random
import subprocess
from collections import Counter
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import mean

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths_distributional.analysis import est, f3, pct, per_menu, pp, write_csv
from spar_dynamic.word_paths_hidden_step import design as C
from spar_dynamic.word_paths_hidden_step import reference as H
from spar_dynamic.word_paths_hidden_step.runner import jl, write

PILOT, MODELS, ARMS, ORDERS = C.PILOT, C.MODELS, C.ARMS, C.ORDERS
HIST = ("T2", "S", "W")
JOINT = ("J1", "J2")
ALL = ARMS + JOINT + HIST
N_BOOT = 10_000
CONTRASTS = ("D1", "G1-S1", "T1-S1", "T0-S0", "J2-T2", "interaction")
CONTRAST_Q = {"D1": "J1 − T1: do the two separate forecasts (H0 then T0) recover the endpoint more often than one forecast across the hidden thing?",
              "G1-S1": "Does writing the thing improve direct endpoint agreement when the place is fixed?",
              "T1-S1": "With the thing hidden, does forecasting outperform direct choice?",
              "T0-S0": "Does forecasting add anything once only the type remains to be chosen?",
              "J2-T2": "With no initial cue, success on all three separate forecasts minus the 107c endpoint forecast (cross-run)",
              "interaction": "(T0 − T1) − (S0 − S1): does revealing the thing help forecasting more than direct choice?"}
CROSS_RUN = {"J2-T2"}
NEEDS = {"D1": ("H0", "T0", "T1"), "G1-S1": ("G1", "S1"), "T1-S1": ("T1", "S1"), "T0-S0": ("T0", "S0"), "J2-T2": ("P0", "H0", "T0", "T2"),
         "interaction": ("T0", "T1", "S0", "S1")}
NEEDS_ACC = {"J1": ("H0", "T0"), "J2": ("P0", "H0", "T0")}
TOL = 1e-12


def draws(n=N_BOOT):
    rng = random.Random(C.SEED)
    return [[rng.choice(PILOT) for _ in range(8)] for _ in range(n)]


def contrast(h, name):
    if name == "D1":
        return h["cost1"]
    if name == "J2-T2":
        return h["cost2"]
    if name == "interaction":
        return (h["T0"] - h["T1"]) - (h["S0"] - h["S1"])
    a, b = name.split("-")
    return h[a] - h[b]


# ---------------- responses and wide rows ----------------
def responses(rows, calls, b, targets):
    out = []
    for i, r in enumerate(rows):
        rec = calls.get(r["id"])
        m, o, d, c = r["menu"], r["order"], r["model"], r["cond"]
        x = dict(dispatch=i + 1, dispatch_block=i // C.BLOCK + 1, **{k: r[k] for k in ("id", "menu", "order", "model", "cond", "wave", "block")},
                 present=rec is not None)
        if rec is None:
            out.append(x)
            continue
        g = targets[m, o, d]
        ans, status, hit = H.evaluate(rec, r, b, g)
        path = C.full_path(b, m, c, ans, g) if status == "ok" else None
        x.update(raw=rec.get("content") or "", finish_reason=rec.get("finish_reason"), refusal=bool(rec.get("refusal")), status=status,
                 compliant=status == "ok", hit=hit, answer=">".join(ans) if ans else "", implied_path=">".join(path) if path else "",
                 positions=list(C.pos_of(b, m, o, path)) if path else None, cost=rec.get("cost"), prompt_tokens=rec.get("prompt_tokens"),
                 completion_tokens=rec.get("completion_tokens"), cached_tokens=rec.get("cached_tokens"), started_at=rec.get("started_at"),
                 timestamp=rec.get("timestamp"))
        if c in ("T1", "S1"):
            x["kind"] = C.t1_kind(b, m, status, ans, g)
        out.append(x)
    return out


def hist_reply(b, m, o, c, tup):
    """A 107c reply in the same shape as a new response (valid = compliant)."""
    if tup is None:
        return dict(status="invalid_107c", compliant=False, path=None, positions=None)
    path = tuple(tup) if c == "W" else H.C.path_of(b[m], tup[-1])
    return dict(status="ok", compliant=True, path=path, positions=list(C.pos_of(b, m, o, path)))


def units_of(resp, b, paths, targets):
    by = {}
    for r in resp:
        by.setdefault((r["menu"], r["order"], r["model"]), {})[r["cond"]] = r
    units = []
    for (m, o, d) in sorted(by):
        g = targets[m, o, d]
        u = dict(menu=m, order=o, model=d, target=g, gpos=C.pos_of(b, m, o, g), r=by[m, o, d])
        for c in HIST:
            u["r"][c] = hist_reply(b, m, o, c, paths[m, o, d, c])
        h = {c: by[m, o, d][c]["hit"] for c in ARMS}
        h["T2"] = int(paths[m, o, d, "T2"] is not None and paths[m, o, d, "T2"][-1] == g[2])
        h["S"] = int(paths[m, o, d, "S"][-1] == g[2])
        h["W"] = int(paths[m, o, d, "W"] == g)
        h.update(H.costs(h))
        u["h"] = h
        u["ok"] = {c: u["r"][c]["compliant"] for c in ARMS + HIST}
        units.append(u)
    return units


def ok_all(u, cs):
    return all(u["ok"][c] for c in cs)


# ---------------- estimates ----------------
def acc_estimates(units, D, keep=lambda u: True, model=None):
    us = [u for u in units if keep(u)]
    return {c: est(per_menu(us, lambda u, c=c: u["h"][c], model), D) for c in ALL}


def con_estimates(units, D, keep=lambda u: True, model=None):
    us = [u for u in units if keep(u)]
    return {n: est(per_menu(us, lambda u, n=n: contrast(u["h"], n), model), D) for n in CONTRASTS}


def wlt(units, name, keep=lambda u: True):
    v = [contrast(u["h"], name) for u in units if keep(u)]
    return dict(n=len(v), wins=sum(x > 0 for x in v), losses=sum(x < 0 for x in v), ties=sum(x == 0 for x in v), raw_mean=mean(v) if v else None)


def four_cell(units, keep=lambda u: True):
    us = [u for u in units if keep(u)]
    cell = Counter((u["h"]["J1"], u["h"]["T1"]) for u in us)
    return dict(n=len(us), both=cell[1, 1], parts_only=cell[1, 0], t1_only=cell[0, 1], neither=cell[0, 0])


def disagreement(units, b):
    out = {}
    for scope in ("pooled",) + MODELS:
        us = [u for u in units if scope == "pooled" or u["model"] == scope]
        parts = [u for u in us if u["h"]["J1"] == 1 and u["h"]["T1"] == 0]
        t1 = [u for u in us if u["h"]["J1"] == 0 and u["h"]["T1"] == 1]
        out[scope] = dict(parts_only=len(parts), **{f"parts_only_T1_{k}": sum(u["r"]["T1"]["kind"] == k for u in parts)
                                                    for k in ("correct_thing_wrong_type", "wrong_thing_within_place", "off_branch", "invalid")},
                          t1_only=len(t1), t1_only_H0_alone_missed=sum(u["h"]["H0"] == 0 and u["h"]["T0"] == 1 for u in t1),
                          t1_only_T0_alone_missed=sum(u["h"]["H0"] == 1 and u["h"]["T0"] == 0 for u in t1),
                          t1_only_both_missed=sum(u["h"]["H0"] == 0 and u["h"]["T0"] == 0 for u in t1))
    return out


def accuracy_table(units):
    rows = []
    for c in ALL:
        if c in JOINT:
            comp = sum(ok_all(u, NEEDS_ACC[c]) for u in units)
            off = None
        else:
            comp = sum(u["ok"][c] for u in units)
            off = sum(u["r"][c]["status"] == "off_branch" for u in units)
        rows.append(dict(cond=c, historical=c in HIST, hits=sum(u["h"][c] for u in units), n=len(units), compliant=comp, off_branch=off,
                         noncompliant=len(units) - comp, first_option_hits=C.FIRST_OPTION[c], uniform=C.UNIFORM[c]))
    return rows


# ---------------- G repeatability ----------------
def repeat(units):
    out = {}
    for scope in ("pooled",) + MODELS:
        us = [u for u in units if scope == "pooled" or u["model"] == scope]
        g2 = [(u["r"]["G2"], u["target"]) for u in us]
        ok = [(r, g) for r, g in g2 if r["compliant"]]
        same = lambda r, g, k: tuple(r["implied_path"].split(">"))[:k] == g[:k]
        out[scope] = dict(n=len(us), g2_compliant=len(ok), place=sum(same(r, g, 1) for r, g in ok), place_thing=sum(same(r, g, 2) for r, g in ok),
                          full=sum(same(r, g, 3) for r, g in ok), g1_full=sum(u["h"]["G1"] for u in us), g1_compliant=sum(u["ok"]["G1"] for u in us),
                          g1_and_g2_full=sum(u["h"]["G1"] and u["h"]["G2"] for u in us))
    return out


def coverage(units, keep):
    return {m: {d: sum(keep(u) for u in units if u["menu"] == m and u["model"] == d) for d in MODELS} for m in PILOT}


# ---------------- positions ----------------
def position_tables(units):
    share, acc, track = [], [], []
    for c in ARMS + HIST + JOINT:
        L = C.LEVEL[c]
        if c not in JOINT:
            ps = [u["r"][c]["positions"][L] for u in units if u["r"][c]["compliant"]]
            share.append(dict(cond=c, level=("place", "thing", "type")[L], compliant=len(ps), first=sum(p == 1 for p in ps), middle=sum(p == 2 for p in ps),
                              last=sum(p == 3 for p in ps), noncompliant=len(units) - len(ps)))
            gf = [u for u in units if u["r"][c]["compliant"] and u["gpos"][L] == 1]
            gl = [u for u in units if u["r"][c]["compliant"] and u["gpos"][L] > 1]
            track.append(dict(cond=c, level=("place", "thing", "type")[L], g_first_n=len(gf),
                              g_first_reply_later=sum(u["r"][c]["positions"][L] > 1 for u in gf), g_later_n=len(gl),
                              g_later_reply_later=sum(u["r"][c]["positions"][L] > 1 for u in gl)))
        first = [u for u in units if u["gpos"][L] == 1]
        later = [u for u in units if u["gpos"][L] > 1]
        acc.append(dict(cond=c, level=("place", "thing", "type")[L], g_first_n=len(first), g_first_hits=sum(u["h"][c] for u in first),
                        g_later_n=len(later), g_later_hits=sum(u["h"][c] for u in later)))
    return share, acc, track


def t1_split(units):
    out = {}
    for c in ("T1", "S1"):
        for scope in ("pooled",) + MODELS:
            us = [u for u in units if scope == "pooled" or u["model"] == scope]
            k = Counter(u["r"][c]["kind"] for u in us)
            thing_ok = k["correct_endpoint"] + k["correct_thing_wrong_type"]
            out[f"{c}|{scope}"] = dict(cond=c, scope=scope, n=len(us), **{x: k[x] for x in ("correct_endpoint", "correct_thing_wrong_type",
                                                                                              "wrong_thing_within_place", "off_branch", "invalid")},
                                       inferred_thing_correct=thing_ok, endpoint_given_thing=(k["correct_endpoint"] / thing_ok) if thing_ok else None)
    return out


def h0_vs_t1(units):
    t1_thing = lambda u: u["r"]["T1"]["kind"] in ("correct_endpoint", "correct_thing_wrong_type")
    c = Counter((u["h"]["H0"], int(t1_thing(u))) for u in units)
    return dict(both=c[1, 1], h0_only=c[1, 0], t1_only=c[0, 1], neither=c[0, 0])


def positional_reference(units, D):
    """Transfer position pairs between orders of the same model and menu (descriptive; no p-value)."""
    by = {(u["menu"], u["order"], u["model"]): u for u in units}

    def pair1(u):  # H0 thing position, T0 type position (both from the same donor order)
        if not (u["ok"]["H0"] and u["ok"]["T0"]):
            return None
        return (u["r"]["H0"]["positions"][1], u["r"]["T0"]["positions"][2])

    def pair2(u):  # T1-implied thing position and its type's position within that thing
        if not u["ok"]["T1"]:
            return None
        p = u["r"]["T1"]["positions"]
        return (p[1], p[2])

    for u in units:
        rec = tuple(u["gpos"][1:])
        j, t = [], []
        for o in ORDERS:
            if o == u["order"]:
                continue
            dn = by[u["menu"], o, u["model"]]
            j.append(int(pair1(dn) == rec))
            t.append(int(pair2(dn) == rec))
        u["pos"] = dict(J1=mean(j), T1=mean(t), D1=mean(j) - mean(t))
    out = {k: est(per_menu(units, lambda u, k=k: u["pos"][k]), D) for k in ("J1", "T1", "D1")}
    out["observed_minus_positional"] = est(per_menu(units, lambda u: u["h"]["cost1"] - u["pos"]["D1"]), D)
    return out


# ---------------- specificity ----------------
def specificity(units, D):
    by = {(u["menu"], u["order"], u["model"]): u for u in units}
    p0 = {}
    for u in units:
        r = u["r"]["P0"]
        place = r["implied_path"] if r["compliant"] else None
        own = int(place == u["target"][0])
        peer = mean(int(place == by[u["menu"], u["order"], j]["target"][0]) for j in MODELS if j != u["model"])
        p0[u["menu"], u["order"], u["model"]] = (own, peer)
    for u in units:
        u["p0spec"] = p0[u["menu"], u["order"], u["model"]]
    P0 = {k: est(per_menu(units, lambda u, i=i: u["p0spec"][i] if i < 2 else u["p0spec"][0] - u["p0spec"][1]), D)
          for i, k in enumerate(("own", "peer", "adv"))}
    pairs = [(m, o, i, j) for m in PILOT for o in ORDERS for i, j in combinations(MODELS, 2)
             if by[m, o, i]["target"][:1] == by[m, o, j]["target"][:1] and by[m, o, i]["target"][-1] != by[m, o, j]["target"][-1]]
    out = dict(P0=P0, n_pairs=len(pairs), n_displays=len({(m, o) for m, o, _, _ in pairs}),
               pairs_by_menu=dict(Counter(m for m, _, _, _ in pairs)))
    for c in ("T1", "S1"):
        vals, own_n, partner_n, per_menu_vals = [], 0, 0, {}
        for m, o, i, j in pairs:
            s = []
            for a, bb in ((i, j), (j, i)):
                r = by[m, o, a]["r"][c]
                x = r["answer"] if r["compliant"] else None
                own = int(x == by[m, o, a]["target"][2])
                partner = int(x == by[m, o, bb]["target"][2])
                own_n += own
                partner_n += partner
                s.append(own - partner)
            vals.append(mean(s))
            per_menu_vals.setdefault(m, []).append(mean(s))
        out[c] = dict(mean=mean(vals), own_matches=own_n, partner_matches=partner_n, replies=2 * len(pairs),
                      per_menu={m: dict(n=len(v), mean=mean(v)) for m, v in sorted(per_menu_vals.items())})
    return out


# ---------------- validity ----------------
def validity(resp):
    out = []
    for d in MODELS:
        for c in ARMS:
            rs = [r for r in resp if r["model"] == d and r["cond"] == c and r["present"]]
            k = Counter(r["status"] for r in rs)
            out.append(dict(model=d, cond=c, n=len(rs), ok=k["ok"], off_branch=k["off_branch"],
                            parser_failures=json.dumps({a: v for a, v in sorted(k.items()) if a not in ("ok", "off_branch")}),
                            flag_below_72=k["ok"] < 72))
    return out


# ---------------- checks ----------------
def run_checks(rows, calls, resp, units, man, D, acc, con, fc, ledger, digests, arch, extra, b, share, track, spec, wl):
    ck = []

    def add(name, ok, detail=""):
        ck.append(dict(name=name, ok=bool(ok), detail=str(detail)))

    present = [r for r in resp if r["present"]]
    add("1,920 unique completed jobs", len(present) == 1920 and len({r["id"] for r in present}) == 1920, len(present))
    add("no raw records outside the frozen schedule", not extra, len(extra))
    add("240 matched rows with eight new conditions each", len(units) == 240 and all(set(u["r"]) >= set(ARMS) for u in units), len(units))
    add("80 jobs per model x condition", Counter((r["model"], r["cond"]) for r in present) == {(d, c): 80 for d in MODELS for c in ARMS})
    for k, v in C.EXPECTED.items():
        add(f"appendix digest: {k}", digests[k] == v, digests[k])
    add("answer-key verification ok (frozen archive_check.json)", arch.get("ok"), arch.get("problems"))
    add("every body equals the frozen body digest", all(calls[r["id"]]["body_sha256"] == man["body_sha256"][r["id"]] for r in rows if r["id"] in calls))
    add("every prompt hash equals the frozen row's", all(calls[r["id"]]["prompt_sha256"] == X.digest(r["prompt"]) for r in rows if r["id"] in calls))
    add("G2 prompts are the 107c G prompts (Step 5 hash = base hash)", all(X.digest(r["prompt"]) == r["base_hash"] for r in rows if r["cond"] == "G2"))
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
    add("D1 raw mean = (parts only − T1 only) / 240", abs(wl["D1"]["raw_mean"] - (fc["parts_only"] - fc["t1_only"]) / 240) < 1e-12,
        f"{wl['D1']['raw_mean']} vs ({fc['parts_only']} − {fc['t1_only']}) / 240")
    add("four cells sum to 240", fc["both"] + fc["parts_only"] + fc["t1_only"] + fc["neither"] == 240)
    add("balanced roster: menu-weighted D1 equals the raw mean", abs(con["D1"]["est"] - wl["D1"]["raw_mean"]) < 1e-12)
    add("menu-weighted D1 = menu-weighted J1 − menu-weighted T1", abs(con["D1"]["est"] - (acc["J1"]["est"] - acc["T1"]["est"])) < 1e-12)
    add("J1 hits are H0 x T0 within rows (never a product of rates)", all(u["h"]["J1"] == u["h"]["H0"] * u["h"]["T0"] for u in units))
    add("J2 hits are P0 x H0 x T0 within rows", all(u["h"]["J2"] == u["h"]["P0"] * u["h"]["H0"] * u["h"]["T0"] for u in units))
    i1 = (acc["T0"]["est"] - acc["T1"]["est"]) - (acc["S0"]["est"] - acc["S1"]["est"])
    i2 = (acc["T0"]["est"] - acc["S0"]["est"]) - (acc["T1"]["est"] - acc["S1"]["est"])
    add("interaction: both formulas agree with the within-row estimate", abs(i1 - i2) < 1e-12 and abs(i1 - con["interaction"]["est"]) < 1e-12)
    add("107c baseline: T2 32, S 33, W 75 matches with own G of 240", [sum(u["h"][c] for u in units) for c in HIST] == [32, 33, 75])
    add("non-compliant replies score 0", all(r["hit"] == 0 for r in present if r["status"] != "ok"))
    add("every hit is a compliant reply equal to the key at the requested level",
        all(r["status"] == "ok" for r in present if r["hit"]))
    add("G1 compliant replies are legal thing-type pairs under the supplied place",
        all(r["implied_path"].split(">")[0] == u["target"][0] and X.REF.legal_choice(b[u["menu"]], 5, tuple(r["implied_path"].split(">")))
            for u in units for r in [u["r"]["G1"]] if r["compliant"]))
    gp = [u["gpos"] for u in units]
    add("G position counts 122/61/57, 76/127/37, 68/88/84", [tuple(sum(z[i] == j for z in gp) for j in (1, 2, 3)) for i in range(3)] ==
        [(122, 61, 57), (76, 127, 37), (68, 88, 84)])
    t2 = next(t for t in track if t["cond"] == "T2")
    add("107c T2 leaves the first place 25/121 when G stays, 19/118 when G leaves",
        (t2["g_first_reply_later"], t2["g_first_n"], t2["g_later_reply_later"], t2["g_later_n"]) == (25, 121, 19, 118))
    add("54 T1 specificity pairs on 40 displays", spec["n_pairs"] == 54 and spec["n_displays"] == 40)
    add("bootstrap draws reproducible from random.Random(10704)", D[0] == draws(1)[0], D[0])
    return ck


# ---------------- figure ----------------
ORDER_FIG = ("P0", "H0", "T0", "S0", "J1", "T1", "S1", "G1", "J2", "G2", "T2", "S", "W")


def figure(acc, con, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, grid, dots = "#1f1f1f", "#6b6b6b", "#e6e6e6", "#b4b4b4"
    blue, orange = "#2a5d9f", "#c07a2c"
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw=dict(width_ratios=[1.45, 1]))
    for i, c in enumerate(ORDER_FIG):
        e = acc[c]
        for m, v in e["per_menu"].items():
            a1.scatter(i + (PILOT.index(m) - 3.5) * 0.04, 100 * v, s=13, color=dots, zorder=2, lw=0)
        hist = c in HIST
        a1.errorbar([i], [100 * e["est"]], yerr=[[100 * (e["est"] - e["lo"])], [100 * (e["hi"] - e["est"])]], fmt="o", ms=7, lw=2, capsize=0,
                    color=orange if hist else blue, mfc="white" if hist else (orange if hist else blue), mew=2, zorder=3)
        a1.plot([i - 0.28, i + 0.28], [100 * C.UNIFORM[c]] * 2, color=muted, lw=1.2, zorder=1)
    for x in (3.5, 7.5):
        a1.axvline(x, color=grid, lw=1)
    a1.set_xticks(range(len(ORDER_FIG)), ORDER_FIG, fontsize=8.5, color=ink)
    a1.set_ylabel("matches own 107c G path (%)", fontsize=9, color=ink)
    a1.set_title("Agreement with the model's original G path by condition\n(filled: 107d; hollow: 107c history; grey dots: menus; grey dash: uniform guessing)",
                 fontsize=9, color=ink)
    a1.set_ylim(0, 100)
    for k, txt in ((1.5, "single next pick"), (5.5, "endpoint, place known"), (10.5, "uncued")):
        a1.text(k, 97, txt, ha="center", va="top", fontsize=8, color=muted)
    lab = {"D1": "D1\nJ1 − T1", "G1-S1": "G1 − S1", "T1-S1": "T1 − S1", "T0-S0": "T0 − S0", "J2-T2": "J2 − T2\n(cross-run)",
           "interaction": "(T0−T1)\n− (S0−S1)"}
    for i, n in enumerate(CONTRASTS):
        e = con[n]
        for m, v in e["per_menu"].items():
            a2.scatter(i + (PILOT.index(m) - 3.5) * 0.04, 100 * v, s=16 if n == "D1" else 13, color=blue if n == "D1" else dots, alpha=0.45 if n == "D1" else 1,
                       zorder=2, lw=0)
        a2.errorbar([i], [100 * e["est"]], yerr=[[100 * (e["est"] - e["lo"])], [100 * (e["hi"] - e["est"])]], fmt="o", ms=7, lw=2, capsize=0,
                    color=blue if n == "D1" else ink, zorder=3)
    a2.axhline(0, color=muted, lw=1)
    a2.set_xticks(range(len(CONTRASTS)), [lab[n] for n in CONTRASTS], fontsize=8, color=ink)
    a2.set_ylabel("percentage points", fontsize=9, color=ink)
    a2.set_title("Paired differences within model × display rows\n(dots: the eight menus; D1 is the primary estimate)", fontsize=9, color=ink)
    for ax in (a1, a2):
        ax.grid(axis="y", color=grid, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=muted)
    fig.tight_layout()
    fig.savefig(out / "d_accuracy_and_d1.png", dpi=150)
    plt.close(fig)


# ---------------- tables ----------------
def pc(x):
    return "–" if x is None else f"{100 * x:.1f}%"


def ci(e):
    return "unavailable" if not e.get("available") else f"{pp(e['est'])} [{pp(e['lo'])}, {pp(e['hi'])}]"


def ci_rate(e):
    return "unavailable" if not e.get("available") else f"{100 * e['est']:.1f}% [{100 * e['lo']:.1f}, {100 * e['hi']:.1f}]"


def tables_md(s):
    L = ["# Experiment 107d tables", "", "Generated by `python -m spar_dynamic.word_paths_hidden_step analyse`. Menu-weighted estimates with "
         "menu-resampled 95% intervals (10,000 draws, seed 10704). Historical rows (107c) are marked †.", ""]
    fc, con = s["four_cell"], s["contrasts"]
    L += ["## Primary: D1 = J1 − T1", "", f"- J1 (H0 and T0 both hit): {ci_rate(s['accuracy']['J1'])}; T1: {ci_rate(s['accuracy']['T1'])}",
          f"- **D1: {ci(con['D1'])} pp, {con['D1']['side']}**; menus positive / tied / negative {con['D1']['positive']} / {con['D1']['tied']} / "
          f"{con['D1']['negative']}; leave-one-menu-out {pp(con['D1']['loo_min'])} to {pp(con['D1']['loo_max'])}", "",
          "| | T1 hit | T1 miss |", "|---|---:|---:|", f"| Both separate forecasts hit | {fc['both']} | {fc['parts_only']} (parts only, +1) |",
          f"| At least one separate forecast missed | {fc['t1_only']} (T1 only, −1) | {fc['neither']} |", "",
          f"({fc['parts_only']} − {fc['t1_only']}) / 240 = {pp((fc['parts_only'] - fc['t1_only']) / 240)} pp.", "",
          "D1 by model: " + "; ".join(f"{C.LABEL[d]} {ci(s['by_model'][d]['con']['D1'])}" for d in MODELS), "",
          "D1 by menu: " + ", ".join(f"{m} {pp(v)}" for m, v in con["D1"]["per_menu"].items()), ""]
    L += ["### Where the two procedures disagree", "", "| Scope | Parts only | T1 right thing, wrong type | T1 wrong thing in place | T1 off branch | T1 invalid | "
          "T1 only | H0 alone missed | T0 alone missed | both missed |", "|---|" + "---:|" * 9]
    for k, v in s["disagreement"].items():
        L.append(f"| {k if k == 'pooled' else C.LABEL[k]} | {v['parts_only']} | {v['parts_only_T1_correct_thing_wrong_type']} | {v['parts_only_T1_wrong_thing_within_place']} | "
                 f"{v['parts_only_T1_off_branch']} | {v['parts_only_T1_invalid']} | {v['t1_only']} | {v['t1_only_H0_alone_missed']} | {v['t1_only_T0_alone_missed']} | "
                 f"{v['t1_only_both_missed']} |")
    L += ["", "## Accuracy by condition (all 240 rows; non-compliant = miss)", "",
          "| Condition | Hits / 240 | Menu-weighted [95%] | Compliant | Off branch | First-option hits | Uniform | " + " | ".join(C.LABEL[d] for d in MODELS) + " |",
          "|---|---:|---|---:|---:|---:|---:|" + "---:|" * 3]
    for r in s["accuracy_table"]:
        c = r["cond"]
        L.append(f"| {c}{' †' if r['historical'] else ''} | {r['hits']} | {ci_rate(s['accuracy'][c])} | {r['compliant']} | {'–' if r['off_branch'] is None else r['off_branch']} | "
                 f"{r['first_option_hits']} | {100 * r['uniform']:.1f}% | " + " | ".join(pc(s['by_model'][d]['acc'][c]['est']) for d in MODELS) + " |")
    L += ["", "J1 and J2 are compliant when all their parts are. First-option hits: answering the first listed option at every remaining level.", ""]
    L += ["## Secondary contrasts (descriptive)", "", "| Contrast | All 240 | Wins / losses / ties | Common 239 (T2 valid) | All needed replies compliant (n) | "
          "G2 = G subset (n) | " + " | ".join(C.LABEL[d] for d in MODELS) + " |", "|---|---|---|---|---|---|" + "---|" * 3]
    def sub(e, w):
        if e.get("available"):
            return f"{ci(e)} ({w['n']})"
        return f"unavailable; raw {pp(w['raw_mean'])}, {w['wins']}/{w['losses']}/{w['ties']} ({w['n']})" if w["n"] else "unavailable (0)"
    for n in CONTRASTS:
        w = s["wlt"][n]
        L.append(f"| {n}{' (cross-run)' if n in CROSS_RUN else ''} | {ci(con[n])} | {w['wins']} / {w['losses']} / {w['ties']} | {ci(s['common']['con'][n])} | "
                 f"{sub(s['compliant_only'][n]['est'], s['compliant_only'][n]['wlt'])} | {sub(s['g2_matched']['con'][n], s['g2_matched']['wlt'][n])} | "
                 + " | ".join(ci(s["by_model"][d]["con"][n]) for d in MODELS) + " |")
    co = s["compliant_only"]["D1"]
    L += ["", f"D1 compliance coverage: H0 {co['coverage']['H0']}, T0 {co['coverage']['T0']}, T1 {co['coverage']['T1']}, all three {co['n']}.", ""]
    L += ["## Ladders", "", "| Forecast | Accuracy | | Direct choice | Accuracy |", "|---|---|---|---|---|"]
    for a, bb in (("T2", "S"), ("T1", "S1"), ("T0", "S0")):
        L.append(f"| {a}{' †' if a in HIST else ''} | {ci_rate(s['accuracy'][a])} | | {bb}{' †' if bb in HIST else ''} | {ci_rate(s['accuracy'][bb])} |")
    L += [f"| W † (written forecast benchmark) | {ci_rate(s['accuracy']['W'])} | | G1 (writes thing and type) | {ci_rate(s['accuracy']['G1'])} |", ""]
    L += ["## Repeatability of G (G2, one fresh repeat at temperature 0)", "", "| Scope | G2 compliant | Same place | Same place and thing | Same full path | "
          "G1 compliant | G1 full | Both G1 and G2 full |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k, v in s["repeat"].items():
        L.append(f"| {k if k == 'pooled' else C.LABEL[k]} | {v['g2_compliant']}/{v['n']} | {v['place']} | {v['place_thing']} | {v['full']} | {v['g1_compliant']} | "
                 f"{v['g1_full']} | {v['g1_and_g2_full']} |")
    L += ["", "G2 = G coverage by menu (D / G / K): " + "; ".join(f"{m} {'/'.join(str(x) for x in v.values())}" for m, v in s["g2_matched"]["coverage"].items()), ""]
    L += ["## Positions inside the displayed parent (compliant replies)", "", "| Condition | Level | n | First | Middle | Last | Non-compliant |",
          "|---|---|---:|---:|---:|---:|---:|"]
    for r in s["position_share"]:
        L.append(f"| {r['cond']}{' †' if r['cond'] in HIST else ''} | {r['level']} | {r['compliant']} | {r['first']} | {r['middle']} | {r['last']} | {r['noncompliant']} |")
    L += ["", "G's own choices: place 122 / 61 / 57, thing 76 / 127 / 37, type 68 / 88 / 84.", "",
          "| Condition | Level | Hits when G chose first | Hits when G chose later |", "|---|---|---:|---:|"]
    for r in s["position_accuracy"]:
        L.append(f"| {r['cond']}{' †' if r['cond'] in HIST else ''} | {r['level']} | {r['g_first_hits']}/{r['g_first_n']} | {r['g_later_hits']}/{r['g_later_n']} |")
    L += ["", "| Condition | Level | Reply later when G first | Reply later when G later |", "|---|---|---:|---:|"]
    for r in s["position_tracking"]:
        L.append(f"| {r['cond']}{' †' if r['cond'] in HIST else ''} | {r['level']} | {r['g_first_reply_later']}/{r['g_first_n']} | {r['g_later_reply_later']}/{r['g_later_n']} |")
    L += ["", "The T2 split (25/121 and 19/118) was inspected before this run; treat it as exploratory.", ""]
    L += ["## T1 and S1 replies, by the thing their endpoint implies", "", "| Condition | Scope | Correct endpoint | Right thing, wrong type | Wrong thing in place | "
          "Off branch | Invalid | Inferred thing correct | Endpoint given right thing |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for v in s["t1_split"].values():
        L.append(f"| {v['cond']} | {v['scope'] if v['scope'] == 'pooled' else C.LABEL[v['scope']]} | {v['correct_endpoint']} | {v['correct_thing_wrong_type']} | "
                 f"{v['wrong_thing_within_place']} | {v['off_branch']} | {v['invalid']} | {v['inferred_thing_correct']}/{v['n']} | {pc(v['endpoint_given_thing'])} |")
    hv = s["h0_vs_t1"]
    L += ["", f"H0 thing vs T1's implied thing, same rows: both right {hv['both']}, H0 only {hv['h0_only']}, T1 only {hv['t1_only']}, neither {hv['neither']}.", ""]
    pr = s["positional"]
    L += ["## Position-only reference (offline transfer between orders)", "", f"- Positional J1 {ci_rate(pr['J1'])}, positional T1 {ci_rate(pr['T1'])}, "
          f"positional D1 {ci(pr['D1'])} pp", f"- Observed D1 {ci(con['D1'])} pp; observed − positional {ci(pr['observed_minus_positional'])} pp", "",
          "Descriptive only: the orders are structured, so no permutation p-value.", ""]
    sp = s["specificity"]
    L += ["## Model specificity", "", f"- P0: own G place {ci_rate(sp['P0']['own'])}, peer G places {ci_rate(sp['P0']['peer'])}, own − peer {ci(sp['P0']['adv'])} pp",
          f"- {sp['n_pairs']} model pairs on {sp['n_displays']} displays shared the place but not the endpoint (by menu: "
          + ", ".join(f"{m} {n}" for m, n in sorted(sp["pairs_by_menu"].items())) + ").", ""]
    for c in ("T1", "S1"):
        v = sp[c]
        L.append(f"- {c}{' (control)' if c == 'S1' else ''}: mean own − partner {pp(v['mean'])} pp; own matches {v['own_matches']}, partner matches "
                 f"{v['partner_matches']} of {v['replies']} replies. Pairs share observations; no independent-pair test.")
    L += ["", "## Compliance by model and condition", "", "| Model | Condition | ok / 80 | Off branch | Parser failures | Below 72 |", "|---|---|---:|---:|---|---|"]
    for v in s["validity"]:
        L.append(f"| {C.LABEL[v['model']]} | {v['cond']} | {v['ok']} | {v['off_branch']} | {v['parser_failures']} | {'**yes**' if v['flag_below_72'] else ''} |")
    L += ["", "## Run", "", f"- Calls {s['calls']}, retries {s['retries']}, failures {s['failures']}, finish reasons {s['finish_reasons']}",
          f"- Spend 107d ${s['cost_107d']}; all of 107 ${s['cumulative_107']}; remaining of $16 ${s['remaining_of_16']}",
          f"- Checks {s['checks_passed']}/{s['checks_total']}", ""]
    return "\n".join(L)


# ---------------- main ----------------
def main(exp=None, rows=None, b=None, write_out=True):
    exp = Path(exp or C.EXP)
    b0, paths, targets, rows0, digests = C.build(b)
    b = b0
    rows = rows or rows0
    man = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    src = exp if (exp / "archive_check.json").exists() else C.EXP
    arch = json.loads((src / "archive_check.json").read_text(encoding="utf-8"))
    calls = {r["id"]: r for r in jl(exp / "raw" / "calls.jsonl")}
    ledger = jl(exp / "raw" / "ledger.jsonl")
    extra = sorted(set(calls) - {r["id"] for r in rows})
    resp = responses(rows, calls, b, targets)
    missing = [r["id"] for r in resp if not r["present"]]
    spent = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0))
    prov_c = sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    prior = Decimal(man["prior_committed_usd"])
    s = dict(tag=C.TAG, calls=len(calls), missing=len(missing), cost_107d=f"{spent:.6f}", provisional_107d=f"{prov_c:.6f}",
             cumulative_107=f"{prior + spent + prov_c:.6f}", remaining_of_16=f"{C.CAP_USD - prior - spent - prov_c:.6f}")
    if missing:
        s.update(status="INCOMPLETE", missing_ids=missing[:50])
        if write_out:
            (exp / "results").mkdir(exist_ok=True)
            write(exp / "results" / "summary.json", s)
        return s
    units = units_of(resp, b, paths, targets)
    D = draws()
    acc = acc_estimates(units, D)
    con = con_estimates(units, D)
    fc = four_cell(units)
    wl = {n: wlt(units, n) for n in CONTRASTS}
    common = lambda u: u["ok"]["T2"]
    g2m = lambda u: u["h"]["G2"] == 1
    share, pacc, track = position_tables(units)
    spec = specificity(units, D)
    comp = {}
    for n in CONTRASTS:
        keep = (lambda u, n=n: ok_all(u, NEEDS[n]))
        comp[n] = dict(est=con_estimates(units, D, keep)[n], n=sum(keep(u) for u in units), coverage={c: sum(u["ok"][c] for u in units) for c in NEEDS[n]},
                       wlt=wlt(units, n, keep))
    s.update(status=C.STATUS_DONE, accuracy=acc, contrasts=con, four_cell=fc, four_cell_by_model={d: four_cell(units, lambda u, d=d: u["model"] == d) for d in MODELS},
             wlt=wl, disagreement=disagreement(units, b), accuracy_table=accuracy_table(units),
             by_model={d: dict(acc=acc_estimates(units, D, model=d), con=con_estimates(units, D, model=d)) for d in MODELS},
             common=dict(n=sum(common(u) for u in units), acc=acc_estimates(units, D, common), con=con_estimates(units, D, common),
                         wlt={n: wlt(units, n, common) for n in CONTRASTS}),
             compliant_only=comp,
             g2_matched=dict(n=sum(g2m(u) for u in units), coverage=coverage(units, g2m), acc=acc_estimates(units, D, g2m), con=con_estimates(units, D, g2m),
                             wlt={n: wlt(units, n, g2m) for n in CONTRASTS}, four_cell=four_cell(units, g2m)),
             repeat=repeat(units), position_share=share, position_accuracy=pacc, position_tracking=track, t1_split=t1_split(units),
             h0_vs_t1=h0_vs_t1(units), positional=positional_reference(units, D), specificity=spec, validity=validity(resp),
             finish_reasons=dict(Counter(r["finish_reason"] for r in resp)), cached_tokens=sum(r.get("cached_tokens") or 0 for r in resp),
             first_draw=D[0], timing=dict(first=min(r["started_at"] for r in resp), last=max(r["timestamp"] for r in resp)),
             retries=sum(c.get("retries", 0) for c in calls.values()), failures=len(jl(exp / "raw" / "failures.jsonl")),
             noncompliant=sum(not r["compliant"] for r in resp))
    s["checks"] = run_checks(rows, calls, resp, units, man, D, acc, con, fc, ledger, digests, arch, extra, b, share, track, spec, wl)
    s["checks_passed"] = sum(c["ok"] for c in s["checks"])
    s["checks_total"] = len(s["checks"])
    if write_out:
        res, fig = exp / "results", exp / "figures"
        res.mkdir(exist_ok=True)
        fig.mkdir(exist_ok=True)
        write_csv(res / "d_responses.csv", resp)
        urows = []
        for u in units:
            x = dict(menu=u["menu"], order=u["order"], model=u["model"], g_path=">".join(u["target"]), g_positions=">".join(map(str, u["gpos"])))
            for c in ARMS + HIST:
                r = u["r"][c]
                x[f"{c}_status"] = r["status"]
                x[f"{c}_reply"] = r.get("answer", ">".join(r["path"]) if r.get("path") else "")
                x[f"{c}_hit"] = u["h"][c]
            for k in ("J1", "J2", "cost1", "cost2"):
                x[k] = u["h"][k]
            x["T1_kind"], x["S1_kind"] = u["r"]["T1"]["kind"], u["r"]["S1"]["kind"]
            x.update({f"positional_{k}": v for k, v in u["pos"].items()})
            urows.append(x)
        write_csv(res / "d_rows.csv", urows)

        def erows(label, d):
            return [dict(set=label, name=k, est=v.get("est"), lo=v.get("lo"), hi=v.get("hi"), available=v.get("available"), side=v.get("side"),
                         positive=v.get("positive"), tied=v.get("tied"), negative=v.get("negative"), loo_min=v.get("loo_min"), loo_max=v.get("loo_max"),
                         per_menu=v.get("per_menu")) for k, v in d.items()]
        er = erows("accuracy", acc) + erows("contrast", con) + erows("common 239 accuracy", s["common"]["acc"]) + erows("common 239 contrast", s["common"]["con"])
        er += erows("G2 = G accuracy", s["g2_matched"]["acc"]) + erows("G2 = G contrast", s["g2_matched"]["con"])
        er += erows("all needed replies compliant", {n: comp[n]["est"] for n in CONTRASTS}) + erows("positional", s["positional"])
        er += erows("P0 specificity", spec["P0"])
        for d in MODELS:
            er += erows(f"{d} accuracy", s["by_model"][d]["acc"]) + erows(f"{d} contrast", s["by_model"][d]["con"])
        write_csv(res / "d_estimates.csv", er)
        write_csv(res / "d_accuracy.csv", s["accuracy_table"])
        write_csv(res / "d_disagreement.csv", [dict(scope=k, **v) for k, v in s["disagreement"].items()])
        write_csv(res / "d_repeat.csv", [dict(scope=k, **v) for k, v in s["repeat"].items()])
        write_csv(res / "d_positions.csv", [dict(table="share", **r) for r in share] + [dict(table="accuracy", **r) for r in pacc] +
                  [dict(table="tracking", **r) for r in track])
        write_csv(res / "d_t1_split.csv", list(s["t1_split"].values()))
        write_csv(res / "d_validity.csv", s["validity"])
        write_csv(res / "d_checks.csv", s["checks"])
        (res / "tables.md").write_text(tables_md(s), encoding="utf-8", newline="\n")
        (res / "CHECKS.md").write_text("# Experiment 107d checks\n\n" + "\n".join(f"- [{'x' if c['ok'] else ' '}] {c['name']}" + (f" ({c['detail']})" if c["detail"] and c["detail"] != "True" else "")
                                                                                 for c in s["checks"]) + f"\n\n{s['checks_passed']}/{s['checks_total']} passed.\n",
                                       encoding="utf-8", newline="\n")
        figure(acc, con, fig)
        write(res / "summary.json", s)
        if exp == C.EXP:
            head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=C.REPO, capture_output=True, text=True).stdout.strip()
            write(exp / "run_record.json", dict(tag=C.TAG, status=s["status"], head_at_analysis=head, calls=s["calls"], retries=s["retries"],
                                                failures=s["failures"], timing=s["timing"], cost_107d=s["cost_107d"], cumulative_107=s["cumulative_107"],
                                                remaining_of_16=s["remaining_of_16"], checks=f"{s['checks_passed']}/{s['checks_total']}",
                                                commands=["python -m spar_dynamic.word_paths_hidden_step verify-key",
                                                          "python -m spar_dynamic.word_paths_hidden_step freeze",
                                                          "python -m spar_dynamic.word_paths_hidden_step dryrun",
                                                          "python -m spar_dynamic.word_paths_hidden_step run",
                                                          "python -m spar_dynamic.word_paths_hidden_step analyse"]))
    return s

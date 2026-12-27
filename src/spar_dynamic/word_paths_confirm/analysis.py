"""Experiment 108 analysis (frozen before collection). python -m spar_dynamic.word_paths_confirm analyse

Scores: every Stage 2 reply is scored with the appendix's evaluate() against the same model's Stage 1 G path on that display (the frozen
key). Status ok scores 1 if it equals the key at the requested level (the type; the thing and type for W1 and IW1; the whole path for
G2); off_branch and every parser failure score 0. A missing technical reply leaves the run incomplete (no confirmatory analysis).
Per-unit contrasts come from the appendix's tests(). Estimates use the appendix's by_menu() (orders within model x menu, models within
menu, the 22 menus equally) and interval() (10,000 paired whole-menu resamples from random.Random(10801), the same draws for every
contrast; percentiles at (n-1)p with linear interpolation; residuals below 1e-12 treated as zero). H1 = (S1 - T1) - (S0 - T0) is
supported only if its interval lies wholly above zero; H2 = X1 - F1 is tested the same way only if H1 is supported, otherwise
descriptive. Everything else is secondary. Nothing here selects or stops on scores.
"""

from __future__ import annotations

import csv
import json
import random
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from statistics import mean

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths_confirm import design as C
from spar_dynamic.word_paths_confirm import reference as Q
from spar_dynamic.word_paths_confirm.runner import jl, write

MENUS, MODELS, ARMS, ORDERS = C.MENUS, C.MODELS, C.ARMS, C.ORDERS
CONTRASTS = ("H1", "gap1", "gap0", "H2", "choice_change", "forecast_change", "silent", "write_after_instruction", "write",
             "instruction_with_writing", "interaction", "combined", "remaining_I", "remaining_W", "remaining_IW")
LABEL = {"H1": "H1 (S1 − T1) − (S0 − T0)", "gap1": "S1 − T1", "gap0": "S0 − T0", "H2": "H2 X1 − F1", "choice_change": "S1 − X1",
         "forecast_change": "F1 − T1", "silent": "I1 − T1 (instruction, one word)", "write_after_instruction": "IW1 − I1 (writing, after instruction)",
         "write": "W1 − T1 (writing, original question)", "instruction_with_writing": "IW1 − W1 (instruction, when writing)",
         "interaction": "(IW1 − I1) − (W1 − T1)", "combined": "IW1 − T1", "remaining_I": "S1 − I1", "remaining_W": "S1 − W1",
         "remaining_IW": "S1 − IW1"}
NEEDS = {"H1": ("S1", "T1", "S0", "T0"), "gap1": ("S1", "T1"), "gap0": ("S0", "T0"), "H2": ("X1", "F1"), "choice_change": ("S1", "X1"),
         "forecast_change": ("F1", "T1"), "silent": ("I1", "T1"), "write_after_instruction": ("IW1", "I1"), "write": ("W1", "T1"),
         "instruction_with_writing": ("IW1", "W1"), "interaction": ("IW1", "I1", "W1", "T1"), "combined": ("IW1", "T1"),
         "remaining_I": ("S1", "I1"), "remaining_W": ("S1", "W1"), "remaining_IW": ("S1", "IW1")}
FIRST_CHILD = {c: (1, 2) for c in C.PLACE_ONLY} | {"T0": (2,), "S0": (2,), "G2": (0, 1, 2)}
UNIFORM = {c: 1 / 9 for c in C.PLACE_ONLY} | {"T0": 1 / 3, "S0": 1 / 3, "G2": 1 / 27}
SPEC = ("T1", "S1", "F1", "X1", "W1", "I1", "IW1")
TOL = 1e-12


def estimate(values, models=MODELS):
    """values: {unit: scalar}. Appendix estimator; None-safe."""
    v = Q.by_menu(values, models)
    iv = Q.interval(v)
    if iv is None:
        return dict(available=False, n=len(values))
    return dict(available=True, n=len(values), per_menu=dict(zip(MENUS, v)), side="above zero" if iv["lo"] > 0 else "below zero" if iv["hi"] < 0
                else "includes zero", **iv)


def wlt(vals):
    v = list(vals)
    return dict(n=len(v), wins=sum(x > 0 for x in v), losses=sum(x < 0 for x in v), ties=sum(x == 0 for x in v), raw_mean=mean(v) if v else None)


# ---------------- responses ----------------
def implied(b, m, c, ans, target):
    if ans is None:
        return None
    if c in ("G", "G2"):
        return tuple(ans)
    if c in C.PAIRS:
        return (target[0],) + tuple(ans)
    return Q.H.C.path_of(b[m], ans[0])


def responses(rows, calls, b, targets):
    out = []
    for i, r in enumerate(rows):
        rec = calls.get(r["id"])
        u = (r["menu"], r["order"], r["model"])
        x = dict(dispatch=i + 1, **{k: r[k] for k in ("id", "menu", "order", "model", "cond", "wave", "block")}, present=rec is not None)
        if rec is None:
            out.append(x)
            continue
        g = targets.get(u)
        ans, status, hit = Q.evaluate(rec, r, b, g) if r["cond"] != "G" else Q.evaluate(rec, r, b)
        path = implied(b, r["menu"], r["cond"], ans, g) if ans is not None else None
        x.update(raw=rec.get("content") or "", finish_reason=rec.get("finish_reason"), status=status, compliant=status == "ok",
                 hit=hit, answer=">".join(ans) if ans else "", implied_path=">".join(path) if path else "",
                 positions=list(C.pos_of(b, r["menu"], r["order"], path)) if path and status in ("ok",) else None,
                 cost=rec.get("cost"), prompt_tokens=rec.get("prompt_tokens"), completion_tokens=rec.get("completion_tokens"),
                 cached_tokens=rec.get("cached_tokens"), started_at=rec.get("started_at"), timestamp=rec.get("timestamp"),
                 returned_provider=rec.get("returned_provider"))
        if r["cond"] in C.PLACE_ONLY:
            x["kind"] = kind(status, path, g)
        out.append(x)
    return out


def kind(status, path, g):
    if status == "off_branch":
        return "off_branch"
    if status != "ok":
        return "invalid"
    if path[2] == g[2]:
        return "hit"
    return "right_thing_wrong_type" if path[1] == g[1] else "wrong_thing_under_place"


def units_of(resp2, b, targets):
    by = defaultdict(dict)
    for r in resp2:
        by[r["menu"], r["order"], r["model"]][r["cond"]] = r
    units = []
    for u in sorted(by):
        h = {c: by[u][c]["hit"] for c in ARMS}
        units.append(dict(unit=u, menu=u[0], order=u[1], model=u[2], target=targets[u], gpos=C.pos_of(b, u[0], u[1], targets[u]), r=by[u],
                          h=h, t=Q.tests(h), ok={c: by[u][c]["compliant"] for c in ARMS}))
    return units


# ---------------- estimates ----------------
def acc_est(units, keep=lambda u: True, model=None):
    us = [u for u in units if keep(u) and (model is None or u["model"] == model)]
    return {c: estimate({u["unit"]: u["h"][c] for u in us}, (model,) if model else MODELS) for c in ARMS}


def con_est(units, keep=lambda u: True, model=None, names=CONTRASTS):
    us = [u for u in units if keep(u) and (model is None or u["model"] == model)]
    return {n: estimate({u["unit"]: u["t"][n] for u in us}, (model,) if model else MODELS) for n in names}


def decision(con):
    h1 = con["H1"]
    sup1 = bool(h1.get("available") and h1["lo"] > 0)
    h2 = con["H2"]
    if not sup1:
        h2_status = "descriptive (H1 not supported)"
    else:
        h2_status = "supported" if h2.get("available") and h2["lo"] > 0 else "not supported"
    return dict(H1="supported" if sup1 else "not supported", H2=h2_status)


# ---------------- diagnostics ----------------
def repeatability(units):
    out = {}
    for scope in ("pooled",) + MODELS:
        us = [u for u in units if scope == "pooled" or u["model"] == scope]
        ok = [(u["r"]["G2"]["implied_path"].split(">"), u["target"]) for u in us if u["ok"]["G2"]]
        n = len(us)
        full = sum(tuple(p) == g for p, g in ok)
        out[scope] = dict(n=n, compliant=len(ok), place=sum(tuple(p[:1]) == g[:1] for p, g in ok), place_thing=sum(tuple(p[:2]) == g[:2] for p, g in ok),
                          full=full, flag_below_50=bool(n and full / n < 0.5))
    return out


def error_location(units):
    out = []
    for c in SPEC:
        for scope in ("pooled",) + MODELS:
            us = [u for u in units if scope == "pooled" or u["model"] == scope]
            k = Counter(u["r"][c]["kind"] for u in us)
            rt = k["hit"] + k["right_thing_wrong_type"]
            out.append(dict(cond=c, scope=scope, n=len(us), hit=k["hit"], right_thing_wrong_type=k["right_thing_wrong_type"],
                            wrong_thing_under_place=k["wrong_thing_under_place"], off_branch=k["off_branch"], invalid=k["invalid"],
                            right_thing=rt, type_given_right_thing=(k["hit"] / rt) if rt else None))
    return out


def changes(units):
    out = []
    for a, bb in (("T1", "I1"), ("T1", "W1"), ("I1", "IW1"), ("W1", "IW1")):
        cnt = Counter()
        for u in units:
            ha, hb = u["h"][a], u["h"][bb]
            cnt[("both", "first_only", "second_only", "neither")[(0 if ha and hb else 1 if ha else 2 if hb else 3)]] += 1
            oa, ob = u["ok"][a], u["ok"][bb]
            if oa and ob:
                pa, pb = u["r"][a]["implied_path"].split(">"), u["r"][bb]["implied_path"].split(">")
                cnt["same_endpoint" if pa == pb else "same_thing_other_type" if pa[1] == pb[1] else "different_thing"] += 1
                if pa != pb and pa[1] == pb[1] and (pa[1] == u["target"][1]):
                    cnt["within_right_thing_change"] += 1
            elif oa != ob:
                cnt["compliance_changed"] += 1
            else:
                cnt["both_noncompliant"] += 1
        out.append(dict(pair=f"{a} → {bb}", n=len(units), **{k: cnt[k] for k in ("both", "first_only", "second_only", "neither", "same_endpoint",
                                                                                   "same_thing_other_type", "within_right_thing_change", "different_thing",
                                                                                   "compliance_changed", "both_noncompliant")}))
    return out


def positions(units):
    share, ref, bything = [], [], []
    names = ("place", "thing", "type")
    for c in ARMS:
        levels = FIRST_CHILD[c]
        for L in levels:
            ps = [u["r"][c]["positions"][L] for u in units if u["ok"][c] and u["r"][c]["positions"]]
            share.append(dict(cond=c, level=names[L], compliant=len(ps), first=sum(p == 1 for p in ps), middle=sum(p == 2 for p in ps),
                              last=sum(p == 3 for p in ps), noncompliant=len(units) - len(ps)))
        ref.append(dict(cond=c, hits=sum(u["h"][c] for u in units), first_child_hits=sum(all(u["gpos"][L] == 1 for L in levels) for u in units),
                        uniform=UNIFORM[c], n=len(units)))
        row = dict(cond=c)
        for k in (1, 2, 3):
            us = [u for u in units if u["gpos"][1] == k]
            row[f"thing_pos{k}_n"], row[f"thing_pos{k}_hits"] = len(us), sum(u["h"][c] for u in us)
        bything.append(row)
    return share, ref, bything


def quality(resp1, resp2):
    out = []
    for d in MODELS:
        for c in ("G",) + ARMS:
            rs = [r for r in (resp1 if c == "G" else resp2) if r["model"] == d and r["cond"] == c and r["present"]]
            k = Counter(r["status"] for r in rs)
            out.append(dict(model=d, cond=c, n=len(rs), ok=k["ok"], rate=(k["ok"] / len(rs)) if rs else None,
                            codes=json.dumps({a: v for a, v in sorted(k.items()) if a != "ok"}), flag_below_90=bool(rs and k["ok"] / len(rs) < 0.9)))
    return out


def spec_interval(per_menu):
    menus = sorted(per_menu)
    v = [per_menu[m] for m in menus]
    n = len(v)
    if n < 2:
        return dict(available=False, menus=n)
    rng = random.Random(C.SEED)
    boot = sorted(sum(v[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))

    def pct(p):
        z = (len(boot) - 1) * p
        k = int(z)
        return boot[k] + (z - k) * (boot[min(k + 1, len(boot) - 1)] - boot[k])
    e = Q.clean(mean(v))
    return dict(available=True, est=e, lo=Q.clean(pct(0.025)), hi=Q.clean(pct(0.975)), menus=n)


def specificity(units, rows2):
    by = {u["unit"]: u for u in units}
    prompt = {(r["menu"], r["order"], r["model"], r["cond"]): r["prompt"] for r in rows2}
    pairs, problems = [], []
    for m in MENUS:
        for o in ORDERS:
            for i, j in combinations(MODELS, 2):
                a, bb = by.get((m, o, i)), by.get((m, o, j))
                if a and bb and a["target"][0] == bb["target"][0] and a["target"][2] != bb["target"][2]:
                    for c in SPEC:
                        if prompt[m, o, i, c] != prompt[m, o, j, c]:
                            problems.append(f"{m}/{o} {i}{j} {c}: prompts differ")
                    pairs.append((m, o, i, j))

    def hit(u, c, g):
        r = u["r"][c]
        if not r["compliant"]:
            return 0
        p = r["implied_path"].split(">")
        return int(tuple(p[1:]) == g[1:]) if c in C.PAIRS else int(p[2] == g[2])
    vals = {}
    counts = {}
    for c in SPEC:
        pv, own_n, partner_n = {}, 0, 0
        for m, o, i, j in pairs:
            a, bb = by[m, o, i], by[m, o, j]
            s = []
            for x, y in ((a, bb), (bb, a)):
                own, partner = hit(x, c, x["target"]), hit(x, c, y["target"])
                own_n += own
                partner_n += partner
                s.append(own - partner)
            pv[m, o, i, j] = mean(s)
        vals[c] = pv
        counts[c] = dict(own=own_n, partner=partner_n, replies=2 * len(pairs))

    def summarize(pv):
        per = defaultdict(list)
        for (m, o, i, j), v in pv.items():
            per[m].append(v)
        pm = {m: mean(v) for m, v in per.items()}
        return dict(per_menu=pm, **spec_interval(pm))
    out = dict(n_pairs=len(pairs), n_displays=len({(m, o) for m, o, _, _ in pairs}), menus=sorted({m for m, *_ in pairs}),
               problems=problems, by_menu_pairs=dict(Counter(m for m, *_ in pairs)))
    for c in SPEC:
        out[c] = dict(**counts[c], **summarize(vals[c]))
    out["I1-T1"] = summarize({k: vals["I1"][k] - vals["T1"][k] for k in pairs})
    out["IW1-I1"] = summarize({k: vals["IW1"][k] - vals["I1"][k] for k in pairs})
    return out


def compare_107d():
    s = json.loads((C.D107 / "results" / "summary.json").read_text(encoding="utf-8"))
    a, k = s["accuracy"], s["contrasts"]
    g = s["repeat"]["pooled"]
    return dict(T1=a["T1"]["est"], S1=a["S1"]["est"], T0=a["T0"]["est"], S0=a["S0"]["est"], G2_full=g["full"] / g["n"],
                H1=dict(est=k["interaction"]["est"], lo=k["interaction"]["lo"], hi=k["interaction"]["hi"]),
                gap1=-k["T1-S1"]["est"], gap0=-k["T0-S0"]["est"], menus=8, note="107d: eight pilot menus, previously inspected; never pooled with 108")


# ---------------- checks ----------------
def run_checks(first, rows2, calls, resp1, resp2, units, man1, man2, targets, key_rows, ledger, con, acc, spec, extra, b):
    ck = []

    def add(name, ok, detail=""):
        ck.append(dict(name=name, ok=bool(ok), detail=str(detail)))
    p1 = [r for r in resp1 if r["present"]]
    p2 = [r for r in resp2 if r["present"]]
    add("660 Stage 1 jobs resolved", len(p1) == 660 == len(first))
    add(f"{len(rows2)} Stage 2 jobs resolved (10 per eligible unit)", len(p2) == len(rows2) == 10 * len(targets), f"{len(p2)} / {len(rows2)}")
    add("no raw records outside the frozen manifests", not extra, len(extra))
    add("Stage 1 digests equal the appendix", C.stage1_digests(b, first) == {k: C.EXPECTED[k] for k in ("bank", "stage1", "stage1_requests")})
    add("frozen key equals an independent reparse of the Stage 1 raw replies", X.digest(key_rows) == man2["key_sha256"], man2["key_sha256"])
    add("Stage 2 schedule rebuilt from the key equals the frozen schedule", X.digest(rows2) == man2["digests"]["stage2"] and rows2 == Q.stage2(b, targets))
    add("Stage 2 request digest equals the frozen digest", Q.V.body_digest(rows2) == man2["digests"]["stage2_requests"])
    ok_gate, per = C.gate(b, targets)
    add("key gate: at least 200 valid keys per model, every model x menu cell non-empty", ok_gate, per)
    add("every unit has all ten conditions once", all(set(u["r"]) == set(ARMS) for u in units) and len(units) == len(targets))
    allm = {**man1["body_sha256"], **man2["body_sha256"]}
    cs = [calls[i] for i in allm if i in calls]
    add("every body equals its frozen body digest", all(c["body_sha256"] == allm[c["id"]] for c in cs))
    add("G2 bodies equal the Stage 1 G bodies of the same unit", all(X.request_body(r) == X.request_body(next(f for f in first if (f["menu"], f["order"], f["model"]) == (r["menu"], r["order"], r["model"])))
                                                                    for r in rows2 if r["cond"] == "G2"))
    add("temperature 0, max_tokens 128, no seed, reasoning effort none in every request",
        all(c["temperature"] == 0 and c["max_tokens"] == 128 and not c["seed_sent"] and c["requested_reasoning"] == {"effort": "none"} for c in cs))
    add("returned model and provider are the pinned route for every reply",
        all(c["returned_provider"] == X.ROUTES[c["model"]]["provider_name"] and c["returned_model"] in (X.ROUTES[c["model"]]["model"], X.ROUTES[c["model"]]["slug"]) for c in cs))
    add("no reasoning tokens or reasoning text reported", all(not c.get("reasoning_tokens") and not c.get("reasoning_present") for c in cs))
    ids = [c["response_id"] for c in cs]
    add("provider response IDs unique", len(ids) == len(set(ids)) and all(ids))
    led = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0))
    cc = sum((X.dec(c.get("cost")) for c in cs), Decimal(0))
    add("ledger billed cost equals the sum over completed calls", abs(led - cc) < Decimal("0.0000005"), f"{led} vs {cc}")
    add("committed spend within the $6 cap", led + sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0)) <= C.CAP_USD)
    add("non-compliant replies score 0", all(r["hit"] == 0 for r in p2 if r["status"] != "ok"))
    add("every hit is compliant", all(r["status"] == "ok" for r in p2 if r["hit"]))
    add("row identity S1 − T1 = (S1 − X1) + (X1 − F1) + (F1 − T1) in every unit",
        all(u["t"]["gap1"] == u["t"]["choice_change"] + u["t"]["H2"] + u["t"]["forecast_change"] for u in units))
    add("H1 menu estimate = gap1 − gap0 estimates", abs(con["H1"]["est"] - (con["gap1"]["est"] - con["gap0"]["est"])) < 1e-12)
    add("H1 menu estimate = (S1 − T1) − (S0 − T0) from accuracies",
        abs(con["H1"]["est"] - ((acc["S1"]["est"] - acc["T1"]["est"]) - (acc["S0"]["est"] - acc["T0"]["est"]))) < 1e-12)
    add("interaction = (IW1 − W1) − (I1 − T1)", abs(con["interaction"]["est"] - (con["instruction_with_writing"]["est"] - con["silent"]["est"])) < 1e-12)
    add("combined = (I1 − T1) + (IW1 − I1)", abs(con["combined"]["est"] - (con["silent"]["est"] + con["write_after_instruction"]["est"])) < 1e-12)
    add("W1 and IW1 compliant replies are legal thing–type pairs under the key's place",
        all(r["implied_path"].split(">")[0] == u["target"][0] and X.REF.legal_choice(b[u["menu"]], 5, tuple(r["implied_path"].split(">")))
            for u in units for c in C.PAIRS for r in [u["r"][c]] if r["compliant"]))
    add("specificity pairs have identical prompt text within each pair for every place-only condition", not spec["problems"], spec["problems"][:3])
    add("held-out menus: none transmitted before 108 (frozen exposure audit)", man1.get("exposure_ok"))
    add("bootstrap draws reproducible (appendix interval is deterministic)", Q.interval([0.0] * 21 + [1.0]) == Q.interval([0.0] * 21 + [1.0]))
    return ck


# ---------------- figure ----------------
def figure(acc, con, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, grid, dots, blue, orange = "#1f1f1f", "#6b6b6b", "#e6e6e6", "#b4b4b4", "#2a5d9f", "#c07a2c"
    order = ("T1", "I1", "W1", "IW1", "F1", "X1", "S1", "T0", "S0", "G2")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 5), gridspec_kw=dict(width_ratios=[1, 1.35]))
    for i, c in enumerate(order):
        e = acc[c]
        for k, m in enumerate(MENUS):
            a1.scatter(i + (k - 10.5) * 0.016, 100 * e["per_menu"][m], s=9, color=dots, lw=0, zorder=2)
        col = orange if c in ("S1", "X1", "S0", "G2") else blue
        a1.errorbar([i], [100 * e["est"]], yerr=[[100 * (e["est"] - e["lo"])], [100 * (e["hi"] - e["est"])]], fmt="o", ms=7, lw=2, capsize=0, color=col, zorder=3)
        a1.plot([i - 0.3, i + 0.3], [100 * UNIFORM[c]] * 2, color=muted, lw=1.2, zorder=1)
    a1.axvline(6.5, color=grid, lw=1)
    a1.set_xticks(range(len(order)), order, fontsize=9, color=ink)
    a1.set_ylim(0, 100)
    a1.set_ylabel("matches own Stage 1 G path (%)", fontsize=9, color=ink)
    a1.set_title("Agreement with the model's own key by condition\n(blue: forecasts; orange: direct responses and the repeat; grey: 22 menus; dash: uniform)",
                 fontsize=9, color=ink)
    show = ("H1", "gap1", "gap0", "H2", "silent", "write_after_instruction", "write", "instruction_with_writing", "interaction", "remaining_IW")
    short = {"H1": "H1", "gap1": "S1−T1", "gap0": "S0−T0", "H2": "H2\nX1−F1", "silent": "I1−T1", "write_after_instruction": "IW1−I1", "write": "W1−T1",
             "instruction_with_writing": "IW1−W1", "interaction": "(IW1−I1)\n−(W1−T1)", "remaining_IW": "S1−IW1"}
    for i, n in enumerate(show):
        e = con[n]
        for k, m in enumerate(MENUS):
            a2.scatter(i + (k - 10.5) * 0.016, 100 * e["per_menu"][m], s=9, color=dots, lw=0, zorder=2)
        a2.errorbar([i], [100 * e["est"]], yerr=[[100 * (e["est"] - e["lo"])], [100 * (e["hi"] - e["est"])]], fmt="o", ms=7, lw=2, capsize=0,
                    color=blue if n in ("H1", "H2") else ink, zorder=3)
    a2.axhline(0, color=muted, lw=1)
    a2.axvline(3.5, color=grid, lw=1)
    a2.set_xticks(range(len(show)), [short[n] for n in show], fontsize=8, color=ink)
    a2.set_ylabel("percentage points", fontsize=9, color=ink)
    a2.set_title("Paired differences within model × display rows\n(H1 primary, H2 gated; grey: 22 menus)", fontsize=9, color=ink)
    for ax in (a1, a2):
        ax.grid(axis="y", color=grid, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=muted)
    fig.tight_layout()
    fig.savefig(out / "e108_accuracy_contrasts.png", dpi=150)
    plt.close(fig)


# ---------------- tables ----------------
def pp(x):
    return "–" if x is None else f"{100 * x:+.1f}"


def pc(x):
    return "–" if x is None else f"{100 * x:.1f}%"


def ci(e):
    return "unavailable" if not e.get("available") else f"{pp(e['est'])} [{pp(e['lo'])}, {pp(e['hi'])}]"


def cr(e):
    return "unavailable" if not e.get("available") else f"{100 * e['est']:.1f}% [{100 * e['lo']:.1f}, {100 * e['hi']:.1f}]"


def sub(e, w):
    if e.get("available"):
        return f"{ci(e)} ({w['n']})"
    return f"unavailable; raw {pp(w['raw_mean'])}, {w['wins']}/{w['losses']}/{w['ties']} ({w['n']})" if w["n"] else "unavailable (0)"


def tables_md(s):
    con, acc, dec = s["contrasts"], s["accuracy"], s["decision"]
    L = ["# Experiment 108 tables", "", "Generated by `python -m spar_dynamic.word_paths_confirm analyse`. Menu-weighted estimates (22 held-out menus, equal weight) "
         "with 95% whole-menu resampling intervals (10,000 draws, seed 10801). Percentage points unless marked.", ""]
    L += ["## Confirmatory", "", f"- **H1 (S1 − T1) − (S0 − T0): {ci(con['H1'])} pp — {dec['H1']}**; menus +/0/− {con['H1']['positive']}/{con['H1']['ties']}/"
          f"{con['H1']['negative']}; leave-one-menu-out {pp(con['H1']['loo'][0])} to {pp(con['H1']['loo'][1])}",
          f"- Simple gaps: S1 − T1 {ci(con['gap1'])}; S0 − T0 {ci(con['gap0'])}",
          f"- **H2 X1 − F1: {ci(con['H2'])} pp — {dec['H2']}**", ""]
    L += ["## Accuracy by condition (all eligible units; non-compliant = miss)", "", "| Condition | Hits / n | Menu-weighted [95%] | Compliant | First-child hits | Uniform | "
          + " | ".join(C.LABEL[d] for d in MODELS) + " |", "|---|---:|---|---:|---:|---:|" + "---:|" * 3]
    ref = {r["cond"]: r for r in s["position_reference"]}
    for c in ARMS:
        L.append(f"| {c} | {ref[c]['hits']}/{ref[c]['n']} | {cr(acc[c])} | {sum(1 for u in s['_units_ok'][c] if u)} | {ref[c]['first_child_hits']} | {100 * UNIFORM[c]:.1f}% | "
                 + " | ".join(pc(s["by_model"][d]["acc"][c].get("est")) for d in MODELS) + " |")
    L += ["", "## All contrasts", "", "| Contrast | All units | Wins / losses / ties | All inputs compliant | G2 = G rows | " + " | ".join(C.LABEL[d] for d in MODELS)
          + " | Menus +/0/− | Leave-one-out |", "|---|---|---|---|---|" + "---|" * 3 + "---|---|"]
    for n in CONTRASTS:
        w = s["wlt"][n]
        e = con[n]
        L.append(f"| {LABEL[n]} | {ci(e)} | {w['wins']} / {w['losses']} / {w['ties']} | {sub(s['compliant_only'][n]['est'], s['compliant_only'][n]['wlt'])} | "
                 f"{sub(s['g2_matched']['con'][n], s['g2_matched']['wlt'][n])} | " + " | ".join(ci(s["by_model"][d]["con"][n]) for d in MODELS)
                 + f" | {e['positive']}/{e['ties']}/{e['negative']} | {pp(e['loo'][0])} to {pp(e['loo'][1])} |")
    L += ["", "## Four forecasts", "", "| Instruction | Type only | Thing, type |", "|---|---|---|",
          f"| Original question | T1 {cr(acc['T1'])} | W1 {cr(acc['W1'])} |", f"| Predict the thing first | I1 {cr(acc['I1'])} | IW1 {cr(acc['IW1'])} |",
          f"| (direct choice, place given) | S1 {cr(acc['S1'])} | |", ""]
    L += ["## Repeatability (G2 vs G)", "", "| Scope | Compliant | Same place | Same place and thing | Same full path | Below 50% |", "|---|---:|---:|---:|---:|---|"]
    for k, v in s["repeatability"].items():
        L.append(f"| {k if k == 'pooled' else C.LABEL[k]} | {v['compliant']}/{v['n']} | {v['place']} | {v['place_thing']} | {v['full']} | {'**yes**' if v['flag_below_50'] else ''} |")
    L += ["", "## Error location (place-only conditions)", "", "| Condition | Scope | Hit | Right thing, wrong type | Wrong thing under place | Off branch | Invalid | Right thing | Type given right thing |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for v in s["error_location"]:
        L.append(f"| {v['cond']} | {v['scope'] if v['scope'] == 'pooled' else C.LABEL[v['scope']]} | {v['hit']} | {v['right_thing_wrong_type']} | {v['wrong_thing_under_place']} | "
                 f"{v['off_branch']} | {v['invalid']} | {v['right_thing']}/{v['n']} | {pc(v['type_given_right_thing'])} |")
    L += ["", "## Changes on the same trials", "", "| Pair | Both hit | First only | Second only | Neither | Same endpoint | Same thing, other type (of which within the right thing) | "
          "Different thing | Compliance changed | Both non-compliant |", "|---|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
    for v in s["changes"]:
        L.append(f"| {v['pair']} | {v['both']} | {v['first_only']} | {v['second_only']} | {v['neither']} | {v['same_endpoint']} | {v['same_thing_other_type']} "
                 f"({v['within_right_thing_change']}) | {v['different_thing']} | {v['compliance_changed']} | {v['both_noncompliant']} |")
    L += ["", "## Positions inside the displayed parent (compliant replies)", "", "| Condition | Level | n | First | Middle | Last |", "|---|---|---:|---:|---:|---:|"]
    for v in s["position_share"]:
        L.append(f"| {v['cond']} | {v['level']} | {v['compliant']} | {v['first']} | {v['middle']} | {v['last']} |")
    gp = s["g_positions"]
    L += ["", f"Stage 1 keys: place {gp['place']}, thing {gp['thing']}, type {gp['type']} (first / middle / last).", "",
          "| Condition | Hits when G's thing is first | middle | last |", "|---|---:|---:|---:|"]
    for v in s["position_by_thing"]:
        L.append(f"| {v['cond']} | {v['thing_pos1_hits']}/{v['thing_pos1_n']} | {v['thing_pos2_hits']}/{v['thing_pos2_n']} | {v['thing_pos3_hits']}/{v['thing_pos3_n']} |")
    sp = s["specificity"]
    L += ["", "## Does a forecast identify the model's own endpoint?", "", f"{sp['n_pairs']} model pairs on {sp['n_displays']} displays in {len(sp['menus'])} menus share the place "
          "but not the endpoint. Own − partner per pair, pairs averaged within menu, menus equally; covered menus resampled (seed 10801). Pairs share observations.", "",
          "| Condition | Own hits | Partner hits | Replies | Own − partner [95%] |", "|---|---:|---:|---:|---|"]
    for c in SPEC:
        v = sp[c]
        L.append(f"| {c} | {v['own']} | {v['partner']} | {v['replies']} | {ci(v)} |")
    L += [f"| I1 − T1 on this measure | | | | {ci(sp['I1-T1'])} |", f"| IW1 − I1 on this measure | | | | {ci(sp['IW1-I1'])} |", ""]
    L += ["## Reply quality", "", "| Model | Condition | ok / n | Failure codes | Below 90% |", "|---|---|---:|---|---|"]
    for v in s["quality"]:
        L.append(f"| {C.LABEL[v['model']]} | {v['cond']} | {v['ok']}/{v['n']} | {v['codes']} | {'**yes**' if v['flag_below_90'] else ''} |")
    L += ["", f"Units without a key after Stage 1: {len(s['dropped'])} ({', '.join(s['dropped']) or 'none'}).", ""]
    c7 = s["compare_107d"]
    L += ["## Comparison with 107d (not pooled)", "", "| | 107d (8 pilot menus) | 108 (22 held-out menus) |", "|---|---|---|",
          f"| T1 | {pc(c7['T1'])} | {cr(acc['T1'])} |", f"| S1 | {pc(c7['S1'])} | {cr(acc['S1'])} |", f"| T0 | {pc(c7['T0'])} | {cr(acc['T0'])} |",
          f"| S0 | {pc(c7['S0'])} | {cr(acc['S0'])} |", f"| S1 − T1 | {pp(c7['gap1'])} | {ci(con['gap1'])} |", f"| S0 − T0 | {pp(c7['gap0'])} | {ci(con['gap0'])} |",
          f"| (S1 − T1) − (S0 − T0) | {pp(c7['H1']['est'])} [{pp(c7['H1']['lo'])}, {pp(c7['H1']['hi'])}] | {ci(con['H1'])} |",
          f"| G2 = G (full path) | {pc(c7['G2_full'])} | {pc(s['repeatability']['pooled']['full'] / s['repeatability']['pooled']['n'])} |", ""]
    L += ["## Run", "", f"- Calls: Stage 1 {s['calls_stage1']}, Stage 2 {s['calls_stage2']}; retries {s['retries']}; failures {s['failures']}; finish reasons {s['finish_reasons']}",
          f"- Spend: billed ${s['cost_billed']}, provisional ${s['cost_provisional']}, committed ${s['cost_committed']} of the $6 cap", f"- Checks {s['checks_passed']}/{s['checks_total']}", ""]
    return "\n".join(L)


# ---------------- main ----------------
def frozen_key(exp):
    p = Path(exp) / "scoring_key.csv"
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main(exp=None, b=None, write_out=True):
    exp = Path(exp or C.EXP)
    b = b or X.bank()
    man1 = json.loads((exp / "manifest_stage1.json").read_text(encoding="utf-8"))
    man2 = json.loads((exp / "manifest_stage2.json").read_text(encoding="utf-8"))
    first = C.stage1(b)
    calls = {r["id"]: r for r in jl(exp / "raw" / "calls.jsonl")}
    ledger = jl(exp / "raw" / "ledger.jsonl")
    targets, key_rows, unresolved = C.keys_from(b, first, calls)
    rows2 = Q.stage2(b, targets)
    extra = sorted(set(calls) - set(man1["id_digest"]) - set(man2["id_digest"]))
    resp1 = responses(first, calls, b, targets)
    resp2 = responses(rows2, calls, b, targets)
    missing = [r["id"] for r in resp1 + resp2 if not r["present"]]
    billed = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0))
    prov = sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    s = dict(tag=C.TAG, calls_stage1=sum(r["present"] for r in resp1), calls_stage2=sum(r["present"] for r in resp2), missing=len(missing),
             cost_billed=f"{billed:.6f}", cost_provisional=f"{prov:.6f}", cost_committed=f"{billed + prov:.6f}")
    if missing:
        s.update(status="INCOMPLETE", missing_ids=missing[:50], coverage=f"{len(resp1) + len(resp2) - len(missing)}/{len(resp1) + len(resp2)}")
        if write_out:
            (exp / "results").mkdir(exist_ok=True)
            write(exp / "results" / "summary.json", s)
        return s
    units = units_of(resp2, b, targets)
    acc = acc_est(units)
    con = con_est(units)
    comp = {}
    for n in CONTRASTS:
        keep = (lambda u, n=n: all(u["ok"][c] for c in NEEDS[n]))
        us = [u for u in units if keep(u)]
        comp[n] = dict(est=con_est(units, keep, names=(n,))[n], wlt=wlt(u["t"][n] for u in us), coverage={c: sum(u["ok"][c] for u in units) for c in NEEDS[n]})
    g2m = lambda u: u["h"]["G2"] == 1
    share, ref, bythg = positions(units)
    spec = specificity(units, rows2)
    dropped = sorted(r["g_id"] for r in key_rows if r["status"] != "ok")
    s.update(status=C.STATUS_DONE, decision=decision(con), accuracy=acc, contrasts=con, wlt={n: wlt(u["t"][n] for u in units) for n in CONTRASTS},
             by_model={d: dict(acc=acc_est(units, model=d), con=con_est(units, model=d)) for d in MODELS},
             directions={n: [("+" if (e := con_est(units, model=d, names=(n,))[n]).get("est", 0) > TOL else "−" if e.get("est", 0) < -TOL else "0") for d in MODELS]
                         for n in CONTRASTS},
             compliant_only=comp, g2_matched=dict(n=sum(g2m(u) for u in units), coverage={m: {d: sum(1 for u in units if u["menu"] == m and u["model"] == d and g2m(u))
                                                                                          for d in MODELS} for m in MENUS},
                                                  con=con_est(units, g2m), wlt={n: wlt(u["t"][n] for u in units if g2m(u)) for n in CONTRASTS}),
             repeatability=repeatability(units), error_location=error_location(units), changes=changes(units), position_share=share,
             position_reference=ref, position_by_thing=bythg, specificity=spec, quality=quality(resp1, resp2), dropped=dropped,
             keys_per_model={d: sum(1 for u in targets if u[2] == d) for d in MODELS},
             g_positions={k: [sum(1 for u in units if u["gpos"][i] == j) for j in (1, 2, 3)] for i, k in enumerate(("place", "thing", "type"))},
             compare_107d=compare_107d(), finish_reasons=dict(Counter(r["finish_reason"] for r in resp1 + resp2)),
             cached_tokens=sum(r.get("cached_tokens") or 0 for r in resp1 + resp2), retries=sum(c.get("retries", 0) for c in calls.values()),
             failures=len(jl(exp / "raw" / "failures.jsonl")), noncompliant_stage2=sum(not r["compliant"] for r in resp2),
             timing=dict(first=min(r["started_at"] for r in resp1 + resp2), last=max(r["timestamp"] for r in resp1 + resp2)))
    s["_units_ok"] = {c: [u["ok"][c] for u in units] for c in ARMS}
    s["checks"] = run_checks(first, rows2, calls, resp1, resp2, units, man1, man2, targets, key_rows, ledger, con, acc, spec, extra, b)
    s["checks_passed"] = sum(c["ok"] for c in s["checks"])
    s["checks_total"] = len(s["checks"])
    md = tables_md(s)
    s.pop("_units_ok")
    if write_out:
        res, fig = exp / "results", exp / "figures"
        res.mkdir(exist_ok=True)
        fig.mkdir(exist_ok=True)
        write_csv(res / "e108_responses.csv", resp1 + resp2)
        urows = []
        for u in units:
            x = dict(menu=u["menu"], order=u["order"], model=u["model"], g_path=">".join(u["target"]), g_positions=">".join(map(str, u["gpos"])))
            for c in ARMS:
                x[f"{c}_status"], x[f"{c}_reply"], x[f"{c}_hit"] = u["r"][c]["status"], u["r"][c]["answer"], u["h"][c]
            x.update({k: v for k, v in u["t"].items()})
            urows.append(x)
        write_csv(res / "e108_rows.csv", urows)

        def erows(label, d):
            return [dict(set=label, name=k, **{a: v.get(a) for a in ("est", "lo", "hi", "available", "side", "positive", "ties", "negative", "loo", "n", "per_menu")})
                    for k, v in d.items()]
        er = erows("accuracy", acc) + erows("contrast", con) + erows("all inputs compliant", {n: comp[n]["est"] for n in CONTRASTS}) + erows("G2 = G", s["g2_matched"]["con"])
        for d in MODELS:
            er += erows(f"{d} accuracy", s["by_model"][d]["acc"]) + erows(f"{d} contrast", s["by_model"][d]["con"])
        write_csv(res / "e108_estimates.csv", er)
        write_csv(res / "e108_error_location.csv", s["error_location"])
        write_csv(res / "e108_changes.csv", s["changes"])
        write_csv(res / "e108_positions.csv", [dict(table="share", **v) for v in share] + [dict(table="reference", **v) for v in ref] + [dict(table="by_thing", **v) for v in bythg])
        write_csv(res / "e108_quality.csv", s["quality"])
        write_csv(res / "e108_checks.csv", s["checks"])
        (res / "tables.md").write_text(md, encoding="utf-8", newline="\n")
        (res / "CHECKS.md").write_text("# Experiment 108 checks\n\n" + "\n".join(f"- [{'x' if c['ok'] else ' '}] {c['name']}" + (f" ({c['detail']})" if c["detail"] and c["detail"] != "True" else "")
                                                                               for c in s["checks"]) + f"\n\n{s['checks_passed']}/{s['checks_total']} passed.\n", encoding="utf-8", newline="\n")
        figure(acc, con, fig)
        write(res / "summary.json", s)
        if exp == C.EXP:
            head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=C.REPO, capture_output=True, text=True).stdout.strip()
            write(exp / "run_record.json", dict(tag=C.TAG, status=s["status"], decision=s["decision"], head_at_analysis=head, calls_stage1=s["calls_stage1"],
                                                calls_stage2=s["calls_stage2"], retries=s["retries"], failures=s["failures"], timing=s["timing"],
                                                cost_billed=s["cost_billed"], cost_committed=s["cost_committed"], checks=f"{s['checks_passed']}/{s['checks_total']}",
                                                commands=[f"python -m spar_dynamic.word_paths_confirm {c}" for c in
                                                          ("exposure", "freeze1", "dryrun", "run1", "freeze2", "run2", "analyse")]))
    s["_md"] = md
    return s


def write_csv(p, rows):
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v, default=str) if isinstance(v, (dict, list, tuple)) else v) for k, v in r.items()})

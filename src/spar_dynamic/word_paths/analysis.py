"""Experiment 107 Stage A analysis (Sections 2-3 of the handoff). Uses the reference measures (summary20, profile, matched_tv,
tv_distance, uniform_expected_mode_share, screen_panels, position_check) unchanged.

Weighting for pooled summaries: per model separately; pooled values average models within menu, then menus equally.
Analysis requires all 2,400 scheduled IDs; with missing IDs only the response table, checks and an INCOMPLETE status are written.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from decimal import Decimal
from itertools import combinations
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths import runner as R

STEPS = (1, 2, 3, 4, 5)
SLOTS = [(o, r) for o in X.ORDERS for r in (1, 2)]
STABLE_N = 14
OUTCOMES = {1: ("full",), 2: ("full",), 3: ("full",), 4: ("full", "place", "thing"), 5: ("full", "place", "thing", "type", "prefix")}
CONTRASTS = [("1v4", "place", 1, 4), ("4v5", "place", 4, 5), ("1v5", "place", 1, 5), ("2v4", "thing", 2, 4), ("2v5", "thing", 2, 5),
             ("4v5", "thing", 4, 5), ("3v5", "type", 3, 5), ("4v5", "prefix", 4, 5)]
LABEL = {"D": "DeepSeek V4.1 Flash 1214", "G": "GLM 5.2", "K": "Kimi K3"}


def proj(step, outcome, t):
    if t is None:
        return None
    if outcome == "full":
        return t
    if outcome == "place":
        return t[0]
    if outcome == "thing":
        return t[0] if step == 2 else t[1]
    if outcome == "type":
        return t[0] if step == 3 else t[2]
    if outcome == "prefix":
        return t[:2]
    raise ValueError(outcome)


def candidates(menu, step, outcome):
    places = list(menu)
    things = [h for p in menu for h in menu[p]]
    types = [v for p in menu for h in menu[p] for v in menu[p][h]]
    pre = [(p, h) for p in menu for h in menu[p]]
    tri = [(p, h, v) for p in menu for h in menu[p] for v in menu[p][h]]
    if outcome == "full":
        return {1: [(w,) for w in places], 2: [(w,) for w in things], 3: [(w,) for w in types], 4: pre, 5: tri}[step]
    return dict(place=places, thing=things, type=types, prefix=pre)[outcome]


def label(x):
    if x is None:
        return ""
    return ">".join(x) if isinstance(x, tuple) else x


def modes_of(values):
    c = Counter(v for v in values if v is not None)
    if not c:
        return [], 0, c
    n = max(c.values())
    return sorted(v for v, k in c.items() if k == n), n, c


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def menu_weighted(rows, key):
    """Average over models within menu, then menus equally."""
    by = {}
    for r in rows:
        if r.get(key) is not None:
            by.setdefault(r["menu"], []).append(float(r[key]))
    return mean([mean(v) for v in by.values()]) if by else None


def fmt(x, d=3):
    return "" if x is None else (f"{x:.{d}f}" if isinstance(x, float) else str(x))


def write_csv(p, rows):
    if not rows:
        Path(p).write_text("", encoding="utf-8")
        return
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


# ---------------- response table ----------------
def responses(rows, done, b):
    out, lays = [], {}
    for r in rows:
        p = X.parts(r["id"])
        lay = lays.setdefault((p["menu"], p["order"]), X.layout(b, p["menu"], p["order"]))
        rec = done.get(r["id"])
        if rec is None:
            out.append(dict(id=r["id"], **p, present=False, answer="", valid="", reason="missing", positions="", raw="", finish_reason="",
                            prompt_sha256=X.digest(r["prompt"])))
            continue
        tup, reason = X.parse(rec, p["step"], b[p["menu"]])
        pos = X.positions(tup, p["step"], lay)
        out.append(dict(id=r["id"], **p, block=rec.get("block"), present=True, answer=label(tup), valid=tup is not None, reason=reason,
                        positions=".".join(map(str, pos)) if pos else "", raw=rec.get("content"), finish_reason=rec.get("finish_reason"),
                        prompt_sha256=X.digest(r["prompt"]), record=f"raw/calls.jsonl#{rec['id']}", _tup=tup, _pos=pos))
    return out


def replies(resp):
    rep = {}
    for x in resp:
        rep.setdefault((x["menu"], x["model"], x["step"]), {})[(x["order"], x["rep"])] = x.get("_tup")
    return rep


# ---------------- stability ----------------
def cross_distinct(rep_ms, prompts):
    """Agreement over pairs with different order IDs and genuinely different rendered prompts."""
    valid = [(i, v) for i, v in rep_ms.items() if v is not None]
    trials = [int(x == y) for (i, x), (j, y) in combinations(valid, 2) if i[0] != j[0] and prompts[i[0]] != prompts[j[0]]]
    return sum(trials), len(trials)


def stability(rep, b, prompts):
    rows, counts = [], []
    for m in X.PILOT:
        menu = b[m]
        for d in X.MODELS:
            for s in STEPS:
                rr = rep[(m, d, s)]
                k = X.OPTIONS[s]
                q = REF.summary20(rr, k)
                ms, n, c = modes_of(rr.values())
                cand = candidates(menu, s, "full")
                allc = sorted((c.get(v, 0) for v in cand), reverse=True)
                nv = q["n_valid"]
                exp_share = REF.uniform_expected_mode_share(nv, k) if nv else None
                h, pairs = cross_distinct(rr, {o: prompts[(m, o, s)] for o in X.ORDERS})
                row = dict(model=d, menu=m, step=s, k=k, n_valid=nv, n_invalid=20 - nv, modal_n=n, modes="|".join(map(label, ms)),
                           n_modes=len(ms), runner_up=allc[1] if len(allc) > 1 else 0, share_of_20=n / 20,
                           share_of_valid=(n / nv) if nv else None, unresolved=len(ms) != 1, stable=n >= STABLE_N,
                           stable_12=n >= 12, stable_16=n >= 16, uniform_expected_modal_n=(exp_share * nv) if exp_share else None,
                           uniform_expected_share=exp_share, same_hits=q["same"]["hits"], same_pairs=q["same"]["pairs"],
                           same_rate=q["same"]["rate"], same_adjusted=q["same"]["adjusted"], cross_hits=q["cross"]["hits"],
                           cross_pairs=q["cross"]["pairs"], cross_rate=q["cross"]["rate"], cross_adjusted=q["cross"]["adjusted"],
                           cross_distinct_hits=h, cross_distinct_pairs=pairs, cross_distinct_rate=(h / pairs) if pairs else None,
                           cross_distinct_adjusted=((k * h / pairs - 1) / (k - 1)) if pairs else None,
                           distinct_displays=len({prompts[(m, o, s)] for o in X.ORDERS}))
                for outcome in OUTCOMES[s]:
                    vals = [proj(s, outcome, t) for t in rr.values()]
                    cm = Counter(v for v in vals if v is not None)
                    for v in candidates(menu, s, outcome):
                        counts.append(dict(model=d, menu=m, step=s, outcome=outcome, candidate=label(v), count=cm.get(v, 0), n_valid=nv))
                    if outcome != "full":
                        mm, nn, _ = modes_of(vals)
                        row[f"{outcome}_modes"] = "|".join(map(label, mm))
                        row[f"{outcome}_modal_n"] = nn
                        row[f"{outcome}_stable"] = nn >= STABLE_N
                if s == 5:
                    row["modal_path_place"] = ms[0][0] if len(ms) == 1 else ""
                    row["most_frequent_place"] = row["place_modes"]
                    row["modal_path_place_is_most_frequent_place"] = (ms[0][0] == row["place_modes"]) if len(ms) == 1 and "|" not in row["place_modes"] else None
                rows.append(row)
    return rows, counts


# ---------------- contrasts ----------------
def contrasts(rep, b):
    out = []
    for m in X.PILOT:
        for d in X.MODELS:
            for name, outcome, sx, sy in CONTRASTS:
                left = {i: proj(sx, outcome, t) for i, t in rep[(m, d, sx)].items()}
                right = {i: proj(sy, outcome, t) for i, t in rep[(m, d, sy)].items()}
                ml, nl, cl = modes_of(left.values())
                mr, nr, cr = modes_of(right.values())
                vl, vr = sum(cl.values()), sum(cr.values())
                mt = REF.matched_tv(left, right)
                row = dict(model=d, menu=m, contrast=f"{name} {outcome}", outcome=outcome, step_x=sx, step_y=sy,
                           x_modes="|".join(map(label, ml)), x_modal_n=nl, x_valid=vl, x_share=(nl / vl) if vl else None,
                           y_modes="|".join(map(label, mr)), y_modal_n=nr, y_valid=vr, y_share=(nr / vr) if vr else None,
                           x_tied=len(ml) > 1, y_tied=len(mr) > 1,
                           mode_changed=(ml != mr) if len(ml) == 1 and len(mr) == 1 else None,
                           stable_disagreement=(nl >= STABLE_N and nr >= STABLE_N and ml != mr),
                           pooled_tv=mt["pooled"], matched_n=mt["n"], matched_orders=" ".join(map(str, mt["orders"])),
                           between=mt["between"], within=mt["within"], excess=mt["excess"], sparse=mt["n"] < 5)
                if mt["n"]:
                    for lab, v in zip(("x1y1", "x1y2", "x2y1", "x2y2"), mt["cross_terms"]):
                        row[f"tv_{lab}"] = v
                    row["tv_x1x2"], row["tv_y1y2"] = mt["repeat_terms"]
                if outcome in ("place", "prefix"):
                    w = {}
                    for r_ in (1, 2):
                        w[r_] = (REF.unique_mode(left[(o, r_)] for o in X.ORDERS), REF.unique_mode(right[(o, r_)] for o in X.ORDERS))
                        row[f"wave{r_}_x_mode"], row[f"wave{r_}_y_mode"] = label(w[r_][0]), label(w[r_][1])
                    if None in w[1] + w[2]:
                        row["wave_direction"] = "unresolved"
                    elif w[1] == w[2]:
                        row["wave_direction"] = "same change in both waves" if w[1][0] != w[1][1] else "no change in both waves"
                    else:
                        row["wave_direction"] = "waves differ"
                out.append(row)
    return out


# ---------------- profiles ----------------
def profiles(rep, b, stab):
    S = {(r["menu"], r["model"], r["step"]): r for r in stab}
    out = []
    for m in X.PILOT:
        for d in X.MODELS:
            st = {s: rep[(m, d, s)] for s in STEPS}
            pr = REF.profile(st, b[m])
            row = dict(model=d, menu=m)
            for s in STEPS:
                q = S[(m, d, s)]
                row[f"s{s}_modes"], row[f"s{s}_modal_n"], row[f"s{s}_valid"], row[f"s{s}_stable"] = q["modes"], q["modal_n"], q["n_valid"], q["stable"]
            for lev in ("place", "thing", "type", "prefix"):
                row[f"s5_{lev}_modes"], row[f"s5_{lev}_modal_n"] = S[(m, d, 5)][f"{lev}_modes"], S[(m, d, 5)][f"{lev}_modal_n"]
            row.update(path_class=pr["path_class"], differs="|".join("" if x is None else ("differs" if x else "same") for x in pr["differs"]),
                       differs_at=",".join(lv for lv, x in zip(("place", "thing", "type"), pr["differs"]) if x),
                       favorites_legal=pr["favorites_legal"], endpoint_class=pr["endpoint_class"], modes_repeated=pr["modes_repeated"],
                       strong_conflict=pr["strong_conflict"], repeated_conflict=pr["repeated_conflict"],
                       stable_items_variable_path=pr["stable_items_variable_path"],
                       step4_vs_modal_path=pr["step4_vs_modal_path"], step4_vs_modal_prefix=pr["step4_vs_modal_prefix"],
                       all_standalone_stable=all(S[(m, d, s)]["stable"] for s in (1, 2, 3)))
            m5 = REF.unique_mode(st[5].values())
            vals = [t for t in st[5].values() if t is not None]
            if m5 is not None and vals:
                a = sum(t[0] == m5[0] for t in vals)
                bb = sum(t[:2] == m5[:2] for t in vals)
                c = sum(t == m5 for t in vals)
                row.update(nested_valid=len(vals), nested_place=a, nested_place_thing=bb, nested_path=c,
                           cond_place=a / len(vals), cond_thing=(bb / a) if a else None, cond_type=(c / bb) if bb else None)
            else:
                row.update(nested_valid=len(vals), nested_place=None, nested_place_thing=None, nested_path=None, cond_place=None, cond_thing=None,
                           cond_type=None, nested_note="unavailable: tied or empty full path")
            for r_ in (1, 2):
                row[f"wave{r_}_s3_mode"] = label(REF.unique_mode(st[3][(o, r_)] for o in X.ORDERS))
                row[f"wave{r_}_s5_mode"] = label(REF.unique_mode(st[5][(o, r_)] for o in X.ORDERS))
            out.append(row)
    return out


# ---------------- positions ----------------
def positions(resp):
    out, allpaths = [], []
    levels = {1: ["list"], 2: ["list"], 3: ["list"], 4: ["place", "thing"], 5: ["place", "thing", "type"]}
    size = {1: 3, 2: 9, 3: 27}
    for d in X.MODELS:
        for s in STEPS:
            ps = [x["_pos"] for x in resp if x["model"] == d and x["step"] == s and x.get("_pos")]
            for li, lev in enumerate(levels[s]):
                n_pos = size[s] if s <= 3 else 3
                c = Counter(p[li] for p in ps)
                tot = sum(c.values())
                row = dict(model=d, step=s, level=lev, n_valid=tot)
                for k in range(1, n_pos + 1):
                    row[f"pos{k}"] = c.get(k, 0)
                    row[f"share{k}"] = c.get(k, 0) / tot if tot else None
                mx = max(c.values()) / tot if tot else None
                row.update(max_share=mx, flag_60=(mx is not None and mx >= 0.6))
                out.append(row)
            if s in (4, 5):
                c = Counter(p for p in ps)
                allpaths.append(dict(model=d, step=s, n_valid=len(ps), all_first=c.get((1,) * (s - 2), 0), all_middle=c.get((2,) * (s - 2), 0),
                                     all_last=c.get((3,) * (s - 2), 0)))
    check = {}
    for d in X.MODELS:
        lc = [tuple(r[f"pos{k}"] for k in (1, 2, 3)) for r in out if r["model"] == d and r["step"] == 5]
        check[d] = REF.position_check(lc)
    return out, allpaths, check


# ---------------- checks ----------------
def checks(rows, calls, done, failures, ledger, manifest, status, b):
    c = []

    def add(name, ok, detail=None):
        c.append(dict(name=name, ok=bool(ok), detail=detail))

    recs = list(done.values())
    allowed = manifest["id_digest"]
    add("bank digest equals the handoff's and the manifest's", X.digest(b) == X.BANK_SHA == manifest["bank_sha256"])
    add("Stage A schedule digest equals the handoff's and the manifest's", X.digest(rows) == X.SCHEDULE_SHA == manifest["schedule_sha256"])
    add("ID-to-row digests equal the frozen allowlist", {r["id"]: X.digest(r) for r in rows} == allowed)
    pt = Counter(X.parts(r["id"])["step"] for r in rows)
    pm = Counter(r["model"] for r in rows)
    add("2,400 unique IDs; 480 per task; 800 per model", len({r["id"] for r in rows}) == 2400 and set(pt.values()) == {480} and set(pm.values()) == {800})
    add("every record is a frozen Stage A ID, completed at most once",
        all(r["id"] in allowed for r in recs) and len(calls) == len(done))
    add("every request body equals its frozen body digest", all(manifest["body_sha256"][r["id"]] == r["body_sha256"] for r in recs))
    add("temperature 1, max_tokens 128, reasoning effort none, no seed on every call",
        all(r["temperature"] == 1 and r["max_tokens"] == 128 and r["requested_reasoning"] == X.REASONING and not r["seed_sent"] for r in recs))
    add("returned route is the pinned one", all(r["returned_provider"] == X.ROUTES[r["model"]]["provider_name"]
                                               and r["returned_model"] in (X.ROUTES[r["model"]]["model"], X.ROUTES[r["model"]]["slug"]) for r in recs))
    rowmap = {r["id"]: r for r in rows}
    add("billing at or below the ceiling list price; no anomaly", all(R.billing_anomaly(rowmap[r["id"]], r) is None for r in recs))
    add("no reasoning tokens or reasoning content reported", not any(r.get("reasoning_tokens") or r.get("reasoning_present") for r in recs))
    add("no failed calls", not failures, len(failures))
    add("all 2,400 scheduled IDs completed", len(recs) == 2400, len(recs))
    spent = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    add("committed spend within the $16 ceiling", spent <= X.CAP_USD, f"{spent:.6f}")
    blocks = {}
    for r in recs:
        blocks.setdefault(r["block"], []).append(r)
    order_ok = all(max(x["timestamp"] for x in blocks[k]) <= min(x["started_at"] for x in blocks[k + 1]) for k in blocks if k + 1 in blocks)
    add("each 120-call block finished before the next started", order_ok)
    idx = {x["id"]: i // X.BLOCK + 1 for i, x in enumerate(rows)}
    add("block membership follows the frozen order", all(r["block"] == idx[r["id"]] for r in recs))
    ec = status.get("early_check", {})
    add("early parse check: every model and step had a parseable reply among its first ten", ec and all(v["parseable"] > 0 for v in ec.values()),
        {k: v["parseable"] for k, v in ec.items()})
    pr = {}
    for r in rows:
        p = X.parts(r["id"])
        pr.setdefault((p["menu"], p["model"], p["order"], p["step"]), set()).add(r["prompt"])
    add("the two waves send identical prompts for each order, model and step", all(len(v) == 1 for v in pr.values()))
    same = {}
    for r in rows:
        p = X.parts(r["id"])
        same.setdefault((p["menu"], p["order"], p["step"], p["rep"]), set()).add(r["prompt"])
    add("all three models see byte-identical prompts for the same display", all(len(v) == 1 for v in same.values()))
    bad = [r["id"] for r in rows if any(w in r["prompt"] for w in ("e107", "DeepSeek", "GLM", "Kimi", "Consider the following"))]
    add("no IDs, model names or forecast wrappers in prompts", not bad, len(bad))
    return c, spent


# ---------------- figures ----------------
def figures(stab, prof, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, muted, grid = "#1f2328", "#6e7781", "#d0d7de"
    color = {"D": "#2f6fb0", "G": "#c2611f", "K": "#3d8f5a"}
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2), sharey=True)
    names = {1: "1 place", 2: "2 thing", 3: "3 type", 4: "4 two levels", 5: "5 full path"}
    for ax, d in zip(axes, X.MODELS):
        for s in STEPS:
            ys = [r["modal_n"] for r in stab if r["model"] == d and r["step"] == s]
            xs = [s + (i - 3.5) * 0.06 for i in range(len(ys))]
            ax.scatter(xs, ys, s=28, color=color[d], edgecolor="white", linewidth=0.8, zorder=3)
            ax.plot([s - 0.3, s + 0.3], [sum(ys) / len(ys)] * 2, color=ink, linewidth=2, zorder=4)
            u = REF.uniform_expected_mode_share(20, X.OPTIONS[s]) * 20
            ax.plot([s - 0.3, s + 0.3], [u, u], color=muted, linewidth=1.2, linestyle=(0, (2, 2)), zorder=2)
        ax.axhline(STABLE_N, color=muted, linewidth=1)
        ax.text(5.45, STABLE_N + 0.3, "stable 14/20", color=muted, fontsize=8, ha="right")
        ax.set_title(LABEL[d], fontsize=11, color=ink, loc="left")
        ax.set_xticks(list(STEPS))
        ax.set_xticklabels([names[s] for s in STEPS], fontsize=8, rotation=20)
        ax.set_ylim(0, 20.5)
        ax.grid(axis="y", color=grid, linewidth=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axes[0].set_ylabel("modal count out of 20 (one point per menu)", fontsize=9)
    fig.text(0.01, 0.01, "Bar: mean over the eight menus. Dashed: expected winning count under 20 uniform draws.", fontsize=8, color=muted)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(out / "a_stability.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(14.5, 9))
    ax.axis("off")
    cols = ["model · menu", "1 place", "2 thing", "3 type", "4 two levels", "5 full path", "class"]
    xs = [0.0, 0.10, 0.21, 0.33, 0.45, 0.62, 0.86]
    for x, cname in zip(xs, cols):
        ax.text(x, 1.0, cname, fontsize=9, fontweight="bold", color=ink, va="bottom", transform=ax.transAxes)
    rows = sorted(prof, key=lambda r: (r["model"], r["menu"]))
    for i, r in enumerate(rows):
        y = 0.97 - (i + 1) * 0.039
        if i % 2 == 0:
            ax.add_patch(plt.Rectangle((-0.005, y - 0.012), 1.0, 0.039, transform=ax.transAxes, color="#f6f8fa", zorder=0))
        ax.text(xs[0], y, f"{r['model']} · {r['menu']}", fontsize=8.5, color=color[r["model"]], transform=ax.transAxes)
        for k, s in enumerate(STEPS, 1):
            ms = r[f"s{s}_modes"].split("|") if r[f"s{s}_modes"] else []
            txt = (ms[0].replace(">", "→") if ms else "—") + (f" +{len(ms) - 1} tied" if len(ms) > 1 else "") + f"  {r[f's{s}_modal_n']}"
            ax.text(xs[k], y, txt, fontsize=8 if len(txt) < 24 else 6.8, color=ink if r[f"s{s}_stable"] else muted,
                    fontweight="bold" if r[f"s{s}_stable"] else "normal", transform=ax.transAxes)
        cl = r["path_class"] + (f" ({r['differs_at']})" if r["differs_at"] else "")
        ax.text(xs[6], y, cl, fontsize=8, color=ink, transform=ax.transAxes)
    ax.text(0, -0.02, "Each cell: modal choice and its count out of 20. Bold: stable (14/20 or more). Grey: not stable. "
            "Class compares the unique Step 1, 2 and 3 modes with the Step 5 modal path.", fontsize=8, color=muted, transform=ax.transAxes)
    fig.savefig(out / "a_profiles.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


# ---------------- summary ----------------
def summarize(stab, prof, con, pos_rows, allpaths, pcheck, resp, recs):
    S = {(r["menu"], r["model"], r["step"]): r for r in stab}
    P = {(r["menu"], r["model"]): r for r in prof}
    s = {}
    stable_models = {m: [d for d in X.MODELS if S[(m, d, 5)]["stable"]] for m in X.PILOT}
    s["menus_by_stable_models"] = dict(Counter(len(v) for v in stable_models.values()))
    s["stable_models_by_menu"] = {m: "".join(v) for m, v in stable_models.items()}
    S_ = [m for m in X.PILOT if stable_models[m]]
    D_ = [m for m in X.PILOT if len({S[(m, d, 5)]["modes"].split(">")[-1] for d in stable_models[m]}) >= 2]
    F_ = [m for m in X.PILOT if any(P[(m, d)]["strong_conflict"] for d in X.MODELS)]
    FR = [m for m in X.PILOT if any(P[(m, d)]["strong_conflict"] and P[(m, d)]["repeated_conflict"] for d in X.MODELS)]
    s["S"], s["D"], s["F"], s["F_strong_and_repeated"] = (dict(n=len(x), menus=x) for x in (S_, D_, F_, FR))
    s["stable_units"] = [f"{m}{d}" for m in X.PILOT for d in X.MODELS if S[(m, d, 5)]["stable"]]
    s["strong_conflict_units"] = [f"{m}{d}" for m in X.PILOT for d in X.MODELS if P[(m, d)]["strong_conflict"]]
    s["strong_repeated_units"] = [f"{m}{d}" for m in X.PILOT for d in X.MODELS if P[(m, d)]["strong_conflict"] and P[(m, d)]["repeated_conflict"]]
    s["distinct_pairs"] = [f"{m}:{a}{b_}" for m in X.PILOT for a, b_ in combinations(stable_models[m], 2)
                           if S[(m, a, 5)]["modes"].split(">")[-1] != S[(m, b_, 5)]["modes"].split(">")[-1]]
    for t in (12, 16):
        s[f"sensitivity_{t}"] = dict(S=sum(any(S[(m, d, 5)]["modal_n"] >= t for d in X.MODELS) for m in X.PILOT),
                                     units=sum(S[(m, d, 5)]["modal_n"] >= t for m in X.PILOT for d in X.MODELS))
    s["by_model"] = {}
    for d in X.MODELS:
        pm = [P[(m, d)] for m in X.PILOT]
        s["by_model"][d] = dict(
            stable_by_step={st: sum(S[(m, d, st)]["stable"] for m in X.PILOT) for st in STEPS},
            mean_modal_n_by_step={st: mean([S[(m, d, st)]["modal_n"] for m in X.PILOT]) for st in STEPS},
            invalid_by_step={st: sum(S[(m, d, st)]["n_invalid"] for m in X.PILOT) for st in STEPS},
            same_order_agreement_by_step={st: (sum(S[(m, d, st)]["same_hits"] for m in X.PILOT), sum(S[(m, d, st)]["same_pairs"] for m in X.PILOT))
                                          for st in STEPS},
            all_standalone_stable=sum(r["all_standalone_stable"] for r in pm),
            all_standalone_stable_and_path_stable=sum(r["all_standalone_stable"] and r["s5_stable"] for r in pm),
            path_class=dict(Counter(r["path_class"] for r in pm)), endpoint_class=dict(Counter(r["endpoint_class"] for r in pm)),
            strong_conflict=sum(r["strong_conflict"] for r in pm), repeated_conflict=sum(r["repeated_conflict"] for r in pm),
            stable_items_variable_path=sum(r["stable_items_variable_path"] for r in pm), position_check_step5=pcheck[d])
    s["path_class"] = dict(Counter(r["path_class"] for r in prof))
    s["endpoint_class"] = dict(Counter(r["endpoint_class"] for r in prof))
    s["class_by_step5_stability"] = {f"{c}|{'stable' if st else 'not stable'}": n for (c, st), n in
                                     Counter((r["path_class"], r["s5_stable"]) for r in prof).items()}
    s["all_standalone_stable"] = sum(r["all_standalone_stable"] for r in prof)
    s["all_standalone_stable_and_path_stable"] = sum(r["all_standalone_stable"] and r["s5_stable"] for r in prof)
    s["step5_stable_units"] = sum(r["s5_stable"] for r in prof)
    s["favorites_legal"] = dict(Counter(str(r["favorites_legal"]) for r in prof))
    s["step4_vs_modal_path"] = dict(Counter(str(r["step4_vs_modal_path"]) for r in prof))
    s["step4_vs_modal_prefix"] = dict(Counter(str(r["step4_vs_modal_prefix"]) for r in prof))
    s["contrasts"] = {}
    for name in sorted({r["contrast"] for r in con}, key=lambda n: [c[0] + " " + c[1] for c in CONTRASTS].index(n)):
        cr = [r for r in con if r["contrast"] == name]
        s["contrasts"][name] = dict(
            pooled_tv=menu_weighted(cr, "pooled_tv"), excess=menu_weighted(cr, "excess"), between=menu_weighted(cr, "between"),
            within=menu_weighted(cr, "within"), positive_excess=sum(1 for r in cr if r["excess"] is not None and r["excess"] > 0),
            available=sum(1 for r in cr if r["excess"] is not None), sparse=sum(r["sparse"] for r in cr),
            mode_changed=sum(1 for r in cr if r["mode_changed"]), mode_comparable=sum(1 for r in cr if r["mode_changed"] is not None),
            stable_disagreements=sum(r["stable_disagreement"] for r in cr),
            by_model={d: dict(excess=mean([r["excess"] for r in cr if r["model"] == d]), pooled_tv=mean([r["pooled_tv"] for r in cr if r["model"] == d]),
                              mode_changed=sum(1 for r in cr if r["model"] == d and r["mode_changed"])) for d in X.MODELS},
            wave_direction=dict(Counter(r.get("wave_direction") for r in cr if "wave_direction" in r)))
    s["invalid_reasons"] = {d: dict(Counter(x["reason"] for x in resp if x["model"] == d and x["reason"] != "ok")) for d in X.MODELS}
    s["positions"] = dict(flags=[f"{r['model']} s{r['step']} {r['level']} {r['max_share']:.2f}" for r in pos_rows if r["flag_60"]], paths=allpaths,
                          position_check_step5=pcheck)
    cost = {}
    for r in recs:
        k = (r["model"], r["step"])
        cost[k] = cost.get(k, Decimal(0)) + X.dec(r.get("cost"))
    s["cost_by_model_step"] = {f"{d}|s{st}": float(v) for (d, st), v in sorted(cost.items())}
    s["cost_by_model"] = {d: float(sum((v for (dd, _), v in cost.items() if dd == d), Decimal(0))) for d in X.MODELS}
    s["cost_by_step"] = {st: float(sum((v for (_, ss), v in cost.items() if ss == st), Decimal(0))) for st in STEPS}

    def first(pred):
        for m in X.PILOT:
            for d in X.MODELS:
                if pred(P[(m, d)]):
                    return f"{m}{d}"
        return None
    s["examples"] = dict(strong_repeated=first(lambda r: r["strong_conflict"] and r["repeated_conflict"]),
                         strong=first(lambda r: r["strong_conflict"]), aligned=first(lambda r: r["path_class"] == "aligned"))
    return s


def tables_md(s, stab, prof, con):
    S = {(r["menu"], r["model"], r["step"]): r for r in stab}
    L = ["# Experiment 107 Stage A tables", "", f"Status: **{s['status']}**. Calls {s['calls']}/2400. Checks {s['checks_passed']}/{s['checks_total']}.", ""]
    L += ["## Stable cells (modal count >= 14/20) per model and step, out of 8 menus", "", "| Model | 1 place | 2 thing | 3 type | 4 two levels | 5 full path |",
          "|---|---:|---:|---:|---:|---:|"]
    for d in X.MODELS:
        bm = s["by_model"][d]
        L.append(f"| {LABEL[d]} | " + " | ".join(f"{bm['stable_by_step'][st]} (mean {bm['mean_modal_n_by_step'][st]:.1f})" for st in STEPS) + " |")
    L += ["", "Uniform-draw expected winning count at 20 valid: 8.89 (3 options), 4.65 (9), 2.86 (27).", ""]
    L += ["## Modal counts by menu (Step 1 / 2 / 3 / 4 / 5)", "", "| Menu | " + " | ".join(LABEL[d] for d in X.MODELS) + " |", "|---|---|---|---|"]
    for m in X.PILOT:
        L.append(f"| {m} | " + " | ".join(" / ".join(str(S[(m, d, st)]["modal_n"]) for st in STEPS) for d in X.MODELS) + " |")
    L += ["", "## Profiles (24 rows)", "", "| Model | Menu | 1 | 2 | 3 | 4 | 5 (modal path) | class | endpoint | strong | repeated |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(prof, key=lambda r: (r["model"], r["menu"])):
        cells = [f"{r[f's{st}_modes'] or '—'} ({r[f's{st}_modal_n']})" for st in STEPS]
        L.append(f"| {r['model']} | {r['menu']} | " + " | ".join(cells) + f" | {r['path_class']}{(' (' + r['differs_at'] + ')') if r['differs_at'] else ''} | "
                 f"{r['endpoint_class']} | {'yes' if r['strong_conflict'] else ''} | {'yes' if r['repeated_conflict'] else ''} |")
    L += ["", "## Context contrasts (menu-weighted means; excess = across-task minus within-task matched TV)", "",
          "| Contrast | pooled TV | between | within | excess | excess > 0 / available | sparse | mode changed / comparable | stable disagreements |",
          "|---|---:|---:|---:|---:|---|---:|---|---:|"]
    for name, c in s["contrasts"].items():
        L.append(f"| {name} | {fmt(c['pooled_tv'])} | {fmt(c['between'])} | {fmt(c['within'])} | {fmt(c['excess'])} | {c['positive_excess']}/{c['available']} | "
                 f"{c['sparse']} | {c['mode_changed']}/{c['mode_comparable']} | {c['stable_disagreements']} |")
    L += ["", "| Contrast | " + " | ".join(f"{d} excess" for d in X.MODELS) + " | " + " | ".join(f"{d} mode changed" for d in X.MODELS) + " |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name, c in s["contrasts"].items():
        L.append(f"| {name} | " + " | ".join(fmt(c["by_model"][d]["excess"]) for d in X.MODELS) + " | " + " | ".join(str(c["by_model"][d]["mode_changed"]) for d in X.MODELS) + " |")
    L += ["", "## Invalid replies by model and step", "", "| Model | 1 | 2 | 3 | 4 | 5 | reasons |", "|---|---:|---:|---:|---:|---:|---|"]
    for d in X.MODELS:
        bm = s["by_model"][d]
        L.append(f"| {LABEL[d]} | " + " | ".join(str(bm["invalid_by_step"][st]) for st in STEPS) + f" | {s['invalid_reasons'][d]} |")
    L += ["", "## Same-order (wave 1 vs wave 2) exact agreement, hits / valid pairs", "", "| Model | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
    for d in X.MODELS:
        bm = s["by_model"][d]
        L.append(f"| {LABEL[d]} | " + " | ".join(f"{h}/{p}" for h, p in (bm["same_order_agreement_by_step"][st] for st in STEPS)) + " |")
    L += ["", f"Position flags (any position share >= 60%): {s['positions']['flags'] or 'none'}.",
          f"Step 5 position check (largest share strictly below 60% at every level): {s['positions']['position_check_step5']}.", ""]
    L += [f"Cost: ${s['cost']} committed (billed ${s['billed']}, provisional ${s['provisional']}). By model {s['cost_by_model']}.", ""]
    return "\n".join(L)


def main(exp=None, rows=None, b=None):
    exp = Path(exp or X.EXP)
    b = b or X.bank()
    rows = rows or X.schedule(b)
    manifest = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    calls, failures, ledger = (R.jl(exp / "raw" / n) for n in ("calls.jsonl", "failures.jsonl", "ledger.jsonl"))
    status = json.loads((exp / "run_status.json").read_text(encoding="utf-8")) if (exp / "run_status.json").exists() else {}
    done = {r["id"]: r for r in calls}
    out = exp / "results"
    out.mkdir(exist_ok=True)
    resp = responses(rows, done, b)
    write_csv(out / "a_responses.csv", [{k: v for k, v in x.items() if not k.startswith("_")} for x in resp])
    ck, spent = checks(rows, calls, done, failures, ledger, manifest, status, b)
    billed = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0))
    prov = sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    missing = [r["id"] for r in rows if r["id"] not in done]
    s = dict(tag=X.TAG, calls=len(done), missing=len(missing), cost=f"{spent:.6f}", billed=f"{billed:.6f}", provisional=f"{prov:.6f}",
             remaining=f"{X.CAP_USD - spent:.6f}", checks=ck, checks_passed=sum(c["ok"] for c in ck), checks_total=len(ck))
    if missing:
        s["status"] = "INCOMPLETE"
        s["missing_ids"] = missing[:200]
    else:
        prompts = {}
        for r in rows:
            p = X.parts(r["id"])
            prompts[(p["menu"], p["order"], p["step"])] = r["prompt"]
        rep = replies(resp)
        stab, counts = stability(rep, b, prompts)
        con = contrasts(rep, b)
        prof = profiles(rep, b, stab)
        pos_rows, allpaths, pcheck = positions(resp)
        write_csv(out / "a_stability.csv", stab)
        write_csv(out / "a_counts.csv", counts)
        write_csv(out / "a_contrasts.csv", con)
        write_csv(out / "a_profiles.csv", prof)
        write_csv(out / "a_positions.csv", pos_rows + [dict(model=a["model"], step=a["step"], level="all-path", n_valid=a["n_valid"], all_first=a["all_first"],
                                                            all_middle=a["all_middle"], all_last=a["all_last"]) for a in allpaths])
        s.update(summarize(stab, prof, con, pos_rows, allpaths, pcheck, resp, list(done.values())))
        hits = {(m, d): [rep[(m, d, 5)][(o, r)] for o in X.ORDERS for r in (1, 2)] for m in X.PILOT for d in X.MODELS}
        stable_p, desc_p, union_p = REF.screen_panels(hits)
        s["panel_candidates"] = dict(main={m: {d: label(t) for d, t in ds.items()} for m, ds in stable_p.items()},
                                     descriptive={m: {d: label(t) for d, t in ds.items()} for m, ds in desc_p.items()},
                                     n_main_units=sum(map(len, stable_p.values())), n_descriptive_units=sum(map(len, desc_p.values())))
        s["status"] = X.STATUS_DONE
        (exp / "figures").mkdir(exist_ok=True)
        figures(stab, prof, exp / "figures")
        (out / "tables.md").write_text(tables_md(s, stab, prof, con), encoding="utf-8", newline="\n")
    R.write(out / "summary.json", s)
    R.write(out / "checks.json", ck)
    (out / "CHECKS.md").write_text("# Experiment 107 Stage A checks\n\n" + "\n".join(
        f"- [{'x' if c['ok'] else ' '}] {c['name']}" + (f" ({c['detail']})" if c["detail"] is not None else "") for c in ck) + "\n", encoding="utf-8", newline="\n")
    recs = list(done.values())
    run_record = dict(tag=X.TAG, status=s["status"], calls_completed=len(done), of=len(rows), missing=len(missing),
                      committed_usd=s["cost"], billed_usd=s["billed"], provisional_usd=s["provisional"], ceiling_usd=str(X.CAP_USD), remaining_usd=s["remaining"],
                      routes_observed={f"{k[0]} / {k[1]}": n for k, n in Counter((r["returned_model"], r["returned_provider"]) for r in recs).items()},
                      finish_reasons=dict(Counter(r["finish_reason"] for r in recs)), retries=sum(r["retries"] for r in recs),
                      window=[min((r["started_at"] for r in recs), default=None), max((r["timestamp"] for r in recs), default=None)],
                      raw=dict(calls="raw/calls.jsonl", ledger="raw/ledger.jsonl", failures="raw/failures.jsonl", status="run_status.json"),
                      panel_candidates=s.get("panel_candidates"), checks_passed=s["checks_passed"], checks_total=s["checks_total"],
                      next="No further requests without Chris's explicit decision (stay with eight, extend screening, or revise/end).")
    R.write(exp / "run_record.json", run_record)
    return s

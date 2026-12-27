"""Experiment 107 Stage A follow-up analysis (order and branching). Frozen before collection.

Unit: model x menu x condition (3F, 3R, 2F, 2R), 20 planned Step 5 trials. Primary outcome: the count of the most frequent legal
complete path out of 20 planned trials (invalid and missing replies count against it). Stable: >= 14/20 (12 and 16 as sensitivities).
Contrasts use the modal share (count / 20) in percentage points: fixed - rotating at each branching level, binary - ternary under each
order regime, and the interaction (2F - 2R) - (3F - 3R). Pooled values average the three models within a menu, then the eight menus
equally. Descriptive 95% intervals: 10,000 bootstrap resamples of whole menus (all models and conditions kept together), numpy
default_rng([1072026, 2]). Uniform benchmarks: 100,000 simulated uniform samples at each observed (valid n, K), default_rng([1072026, 1]).
The fresh 3R cells are compared with the archived Stage A Step 5 cells separately and never pooled with them.
"""

from __future__ import annotations

import json
from collections import Counter
from decimal import Decimal
from itertools import combinations
from pathlib import Path

import numpy as np

from spar_dynamic.word_paths import analysis as A107
from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths_followup import design as F
from spar_dynamic.word_paths_followup import runner as R

STABLE_N = 14
SENS = (12, 16)
N_SIM = 100_000
N_BOOT = 10_000
LABEL = A107.LABEL
label = A107.label
mean = A107.mean
write_csv = A107.write_csv
CONTRASTS = [("fixed_minus_rotating_ternary", (("3F", 1), ("3R", -1))), ("fixed_minus_rotating_binary", (("2F", 1), ("2R", -1))),
             ("binary_minus_ternary_fixed", (("2F", 1), ("3F", -1))), ("binary_minus_ternary_rotating", (("2R", 1), ("3R", -1))),
             ("interaction", (("2F", 1), ("2R", -1), ("3F", -1), ("3R", 1)))]


# ---------------- generic measures ----------------
def agreement(values):
    """Valid-pair agreement A = sum n_i(n_i-1) / (n(n-1)) over valid answers."""
    c = Counter(v for v in values if v is not None)
    n = sum(c.values())
    if n < 2:
        return None, n
    return sum(k * (k - 1) for k in c.values()) / (n * (n - 1)), n


def adjusted(a, k):
    return None if a is None else (a - 1 / k) / (1 - 1 / k)


def mode_info(values, cands):
    """Modes over legal candidates (zeros included), runner-up and gap."""
    c = Counter(v for v in values if v is not None)
    allc = sorted((c.get(v, 0) for v in cands), reverse=True)
    n = allc[0] if allc else 0
    ms = sorted(v for v in cands if c.get(v, 0) == n and n > 0)
    ru = allc[1] if len(allc) > 1 else 0
    return dict(modal_n=n, modes=ms, n_modes=len(ms), runner_up=ru, gap=n - ru, unresolved=len(ms) != 1, counts=c)


def uniform_sims(pairs, seed=(F.SEED, 1)):
    """{(n, k): dict(mean_max, p95_max, p_ge_12, p_ge_14, p_ge_16, dist)} from N_SIM uniform samples of n answers over k options."""
    rng = np.random.default_rng(list(seed))
    out = {}
    for n, k in sorted(pairs):
        if n == 0:
            out[(n, k)] = None
            continue
        mx = rng.multinomial(n, [1 / k] * k, size=N_SIM).max(axis=1)
        dist = np.bincount(mx, minlength=n + 1) / N_SIM
        out[(n, k)] = dict(mean_max=float(mx.mean()), p95_max=float(np.percentile(mx, 95)), p_ge_12=float((mx >= 12).mean()),
                           p_ge_14=float((mx >= 14).mean()), p_ge_16=float((mx >= 16).mean()), dist=dist.tolist())
    return out


def tail(sim, x):
    return None if sim is None else float(sum(sim["dist"][x:]))


# ---------------- responses ----------------
def positions_in(display, tup):
    t = F.tree_of(display)
    p, h, v = tup
    return (list(t).index(p) + 1, list(t[p]).index(h) + 1, t[p][h].index(v) + 1)


def path_at(display, pos):
    t = F.tree_of(display)
    p = list(t)[pos[0] - 1]
    h = list(t[p])[pos[1] - 1]
    return (p, h, t[p][h][pos[2] - 1])


def responses(rows, done, b, stim):
    slots = F.slot_of(rows, stim)
    out = []
    for r in rows:
        p = F.parts(r["id"])
        menu = F.menu_for(stim, b, p["menu"], p["branching"])
        disp = F.display_of(stim, p["menu"], p["cond"], slots[r["id"]])
        ids = F.node_ids(b[p["menu"]], p["menu"])
        rec = done.get(r["id"])
        base = dict(id=r["id"], **p, slot=slots[r["id"]], prompt_sha256=X.digest(r["prompt"]))
        if rec is None:
            out.append(dict(base, present=False, answer="", valid=False, reason="missing", positions="", semantic_ids="", raw="",
                            _tup=None, _pos=None, _disp=disp))
            continue
        tup, reason = X.parse(rec, 5, menu)
        pos = positions_in(disp, tup) if tup else None
        in_full = None
        if tup is None and reason == "unknown_word" and p["branching"] == 2:
            fs = X.fields(rec.get("content"))
            in_full = all(lv != "unknown" for lv in X.classify_words(b[p["menu"]], fs))  # named only words of the full menu
        out.append(dict(base, present=True, answer=label(tup), valid=tup is not None, reason=reason,
                        positions=".".join(map(str, pos)) if pos else "", semantic_ids=ids[tup] if tup else "",
                        pruned_words_only=in_full, raw=rec.get("content"), finish_reason=rec.get("finish_reason"),
                        completion_tokens=rec.get("completion_tokens"), cached_tokens=rec.get("cached_tokens"), cost=rec.get("cost"),
                        dispatch_block=rec.get("dispatch_block"), record=f"raw/calls.jsonl#{rec['id']}", _tup=tup, _pos=pos, _disp=disp))
    return out


def by_cell(resp):
    cells = {}
    for x in resp:
        cells.setdefault((x["menu"], x["model"], x["cond"]), []).append(x)
    for v in cells.values():
        v.sort(key=lambda x: (x["wave"], x["block"]))
    return cells


# ---------------- cells ----------------
def cell_rows(cells, b, stim, sims):
    out = []
    for (m, d, c), xs in sorted(cells.items()):
        br = int(c[0])
        menu = F.menu_for(stim, b, m, br)
        k = F.K[c[0]]
        cands = F.leaves(menu)
        vals = [x["_tup"] for x in xs]
        mi = mode_info(vals, cands)
        nv = sum(v is not None for v in vals)
        a, _ = agreement(vals)
        sim = sims.get((nv, k))
        ru_paths = sorted(v for v in cands if mi["counts"].get(v, 0) == mi["runner_up"] and mi["runner_up"] > 0 and v not in mi["modes"])
        reasons = Counter(x["reason"] for x in xs if not x["valid"])
        places = [v[0] if v else None for v in vals]
        prefixes = [v[:2] if v else None for v in vals]
        ap, _ = agreement(places)
        apx, _ = agreement(prefixes)
        pmi = mode_info(places, list(menu))
        xmi = mode_info(prefixes, [(p, h) for p in menu for h in menu[p]])
        poss = [x["_pos"] for x in xs if x["_pos"]]
        first = {lvl: (sum(p[i] == 1 for p in poss) / len(poss) if poss else None) for i, lvl in enumerate(("place", "thing", "type"))}
        w1 = [x["_tup"] for x in xs if x["wave"] == 1]
        w2 = [x["_tup"] for x in xs if x["wave"] == 2]
        m1 = mode_info(w1, cands)
        w2n = sum(v is not None for v in w2)
        rep = mean([sum(v == mo for v in w2) for mo in m1["modes"]]) if m1["modes"] else None
        desc = min(mi["counts"], key=lambda p: (-mi["counts"][p], p)) if mi["counts"] else None
        row = dict(model=d, menu=m, cond=c, branching=br, regime=c[1], K=k, n_planned=len(xs), n_valid=nv, n_invalid=len(xs) - nv,
                   invalid_reasons="; ".join(f"{r}:{n}" for r, n in sorted(reasons.items())), modal_n=mi["modal_n"],
                   modal_share=mi["modal_n"] / 20, modes="|".join(map(label, mi["modes"])), n_modes=mi["n_modes"],
                   unresolved=mi["unresolved"], runner_up=mi["runner_up"], runner_up_paths="|".join(map(label, ru_paths)), gap=mi["gap"],
                   share_of_valid=mi["modal_n"] / nv if nv else None, stable=mi["modal_n"] >= STABLE_N, stable_12=mi["modal_n"] >= 12,
                   stable_16=mi["modal_n"] >= 16, distinct_paths=len(mi["counts"]),
                   descriptive_target=label(desc), descriptive_target_tied=mi["n_modes"] > 1, usable=nv > 0,
                   A=a, A_adjusted=adjusted(a, k), uniform_mean_modal=sim["mean_max"] if sim else None,
                   uniform_p95_modal=sim["p95_max"] if sim else None, modal_excess_over_uniform=(mi["modal_n"] - sim["mean_max"]) if sim else None,
                   uniform_p_ge_14=sim["p_ge_14"] if sim else None, uniform_p_ge_12=sim["p_ge_12"] if sim else None,
                   uniform_p_ge_16=sim["p_ge_16"] if sim else None, uniform_p_modal_ge_observed=tail(sim, mi["modal_n"]),
                   place_A=ap, place_A_adjusted=adjusted(ap, len(menu)), place_modes="|".join(pmi["modes"]), place_modal_n=pmi["modal_n"],
                   prefix_A=apx, prefix_A_adjusted=adjusted(apx, len(menu) * len(next(iter(menu.values())))),
                   prefix_modes="|".join(map(label, xmi["modes"])), prefix_modal_n=xmi["modal_n"],
                   first_place=first["place"], first_thing=first["thing"], first_type=first["type"], chance_first=1 / br,
                   w1_modes="|".join(map(label, m1["modes"])), w1_modal_n=m1["modal_n"], w1_mode_tied=m1["n_modes"] > 1,
                   w1_mode_freq_in_w2=rep, w2_valid=w2n,
                   _modes=mi["modes"], _counts=mi["counts"], _vals=vals)
        out.append(row)
    return out


def pairs_rows(cells):
    """Cross-wave agreement. Fixed: block j of wave 1 with block j of wave 2 (10 pairs) and all 100 cross-wave pairs.
    Rotating: same-display cross-wave pairs (10) and different-display cross-wave pairs (90). Invalid pairs excluded."""
    out = []
    for (m, d, c), xs in sorted(cells.items()):
        w1 = [x for x in xs if x["wave"] == 1]
        w2 = [x for x in xs if x["wave"] == 2]
        if c.endswith("F"):
            matched = [(x, y) for x in w1 for y in w2 if x["block"] == y["block"]]
            other = [(x, y) for x in w1 for y in w2 if x["block"] != y["block"]]
        else:
            matched = [(x, y) for x in w1 for y in w2 if x["slot"] == y["slot"]]
            other = [(x, y) for x in w1 for y in w2 if x["slot"] != y["slot"]]

        def score(ps):
            v = [int(x["_tup"] == y["_tup"]) for x, y in ps if x["_tup"] is not None and y["_tup"] is not None]
            return sum(v), len(v), len(ps)
        h1, n1, p1 = score(matched)
        h2, n2, p2 = score(other)
        out.append(dict(model=d, menu=m, cond=c, matched_hits=h1, matched_valid_pairs=n1, matched_planned_pairs=p1,
                        matched_rate=h1 / n1 if n1 else None, other_hits=h2, other_valid_pairs=n2, other_planned_pairs=p2,
                        other_rate=h2 / n2 if n2 else None,
                        matched_label="same block index" if c.endswith("F") else "same display",
                        other_label="different block index" if c.endswith("F") else "different display"))
    return out


# ---------------- contrasts ----------------
def contrast_values(cr, key="modal_share"):
    v = {(r["menu"], r["model"], r["cond"]): r[key] for r in cr}
    out = {}
    for name, terms in CONTRASTS:
        for m in F.PILOT:
            for d in F.MODELS:
                xs = [v[(m, d, c)] for c, _ in terms]
                out[(name, m, d)] = None if any(x is None for x in xs) else sum(s * x for (c, s), x in zip(terms, xs))
    return out


def pooled(vals, name, menus, model=None):
    per_menu = []
    for m in menus:
        ds = [model] if model else F.MODELS
        xs = [vals[(name, m, d)] for d in ds if vals[(name, m, d)] is not None]
        if xs:
            per_menu.append(sum(xs) / len(xs))
    return sum(per_menu) / len(per_menu) if per_menu else None


def contrasts(cr, keys=("modal_share", "A_adjusted", "modal_excess_over_uniform")):
    rng = np.random.default_rng([F.SEED, 2])
    boots = [list(rng.choice(F.PILOT, size=len(F.PILOT), replace=True)) for _ in range(N_BOOT)]
    rows, paired = [], []
    for key in keys:
        vals = contrast_values(cr, key)
        scale = 100 if key in ("modal_share",) else 1
        for name, _ in CONTRASTS:
            for model in (None,) + tuple(F.MODELS):
                est = pooled(vals, name, F.PILOT, model)
                bs = [pooled(vals, name, bm, model) for bm in boots]
                bs = [x for x in bs if x is not None]
                lo, hi = (np.percentile(bs, [2.5, 97.5]) if bs else (None, None))
                per = [pooled(vals, name, [m], model) for m in F.PILOT]
                rows.append(dict(outcome=key, contrast=name, model=model or "pooled", estimate=None if est is None else est * scale,
                                 ci_lo=None if lo is None else float(lo) * scale, ci_hi=None if hi is None else float(hi) * scale,
                                 menus_positive=sum(x > 0 for x in per if x is not None), menus_negative=sum(x < 0 for x in per if x is not None),
                                 menus_zero=sum(x == 0 for x in per if x is not None), units="pp" if scale == 100 else ("count" if "excess" in key else "adjusted agreement"),
                                 note="8 menus only; descriptive interval"))
            for m in F.PILOT:
                for d in F.MODELS:
                    x = vals[(name, m, d)]
                    paired.append(dict(outcome=key, contrast=name, menu=m, model=d, value=None if x is None else x * scale))
                x = pooled(vals, name, [m])
                paired.append(dict(outcome=key, contrast=name, menu=m, model="mean of models", value=None if x is None else x * scale))
    return rows, paired


# ---------------- diagnostics ----------------
def position_following(cr, cells, stim):
    """Fixed favorite (unique F mode) versus the rotating cell at the same branching: over rotating trials whose display puts the
    favorite somewhere else, count semantic hits (the same words) and positional hits (whatever path occupies the fixed favorite's
    positions). Flag when positional hits exceed semantic hits."""
    cmap = {(r["menu"], r["model"], r["cond"]): r for r in cr}
    out = []
    for m in F.PILOT:
        for d in F.MODELS:
            for br in ("3", "2"):
                fr = cmap[(m, d, br + "F")]
                if fr["unresolved"] or fr["modal_n"] == 0:
                    out.append(dict(model=d, menu=m, branching=int(br), fixed_favorite="", fixed_count=fr["modal_n"], note="fixed mode tied or empty"))
                    continue
                fav = fr["_modes"][0]
                fpos = positions_in(stim[m]["displays"][br + "F"][0], fav)
                sem = pos = n = same_disp = 0
                for x in cells[(m, d, br + "R")]:
                    if positions_in(x["_disp"], fav) == fpos:
                        same_disp += 1
                        continue
                    if x["_tup"] is None:
                        continue
                    n += 1
                    sem += x["_tup"] == fav
                    pos += x["_tup"] == path_at(x["_disp"], fpos)
                out.append(dict(model=d, menu=m, branching=int(br), fixed_favorite=label(fav), fixed_count=fr["modal_n"],
                                fixed_positions=".".join(map(str, fpos)), rotating_trials_moved=n, rotating_trials_same_position=same_disp,
                                semantic_hits=sem, positional_hits=pos, flag_follows_position=pos > sem,
                                rotating_count_of_fixed_favorite=cmap[(m, d, br + "R")]["_counts"].get(fav, 0)))
    return out


def survival(cr, stim, archived):
    cmap = {(r["menu"], r["model"], r["cond"]): r for r in cr}
    out = []
    for m in F.PILOT:
        sub = set(F.leaves(stim[m]["sub"]))
        for d in F.MODELS:
            row = dict(model=d, menu=m)
            for c in ("3F", "3R"):
                r = cmap[(m, d, c)]
                fav = r["_modes"][0] if not r["unresolved"] and r["modal_n"] else None
                row[f"{c}_mode"] = label(fav) if fav else ("tied: " + r["modes"] if r["modes"] else "")
                row[f"{c}_mode_survives_pruning"] = None if fav is None else fav in sub
                b2 = cmap[(m, d, "2" + c[1])]
                row[f"{c}_mode_count_in_2{c[1]}"] = None if fav is None or fav not in sub else b2["_counts"].get(fav, 0)
            a = archived.get((m, d))
            row["stage_a_mode"] = a["modes"] if a else ""
            row["stage_a_mode_survives_pruning"] = (a["_unique"] in sub) if a and a["_unique"] else None
            row["binary_modes"] = {c: cmap[(m, d, c)]["modes"] for c in ("2F", "2R")}
            out.append(row)
    return out


def model_favorites(cr):
    out = []
    cmap = {(r["menu"], r["model"], r["cond"]): r for r in cr}
    for m in F.PILOT:
        for c in F.CONDS:
            rs = [cmap[(m, d, c)] for d in F.MODELS]
            stable = {r["model"]: r["_modes"][0] for r in rs if r["stable"]}
            uniq = {r["model"]: r["_modes"][0] for r in rs if not r["unresolved"] and r["modal_n"]}
            out.append(dict(menu=m, cond=c, stable_models="".join(sorted(stable)), stable_paths="; ".join(f"{d}:{label(p)}" for d, p in sorted(stable.items())),
                            distinct_stable_paths=len(set(stable.values())), distinct_stable_endpoints=len({p[2] for p in stable.values()}),
                            unique_modes="; ".join(f"{d}:{label(p)}" for d, p in sorted(uniq.items())),
                            models_sharing_unique_mode=max(Counter(uniq.values()).values()) if uniq else 0,
                            all_three_share_unique_mode=len(uniq) == 3 and len(set(uniq.values())) == 1))
    return out


def screen_counts(cr, archived3):
    """v1.4 screen rules, separately per condition: S (menu with any stable model), D (two stable models with different endpoints),
    and for ternary only F (strong conflict with the archived Stage A Step 3 stable type)."""
    out = []
    cmap = {(r["menu"], r["model"], r["cond"]): r for r in cr}
    for c in F.CONDS:
        S = D = Fc = 0
        for m in F.PILOT:
            st = {d: cmap[(m, d, c)]["_modes"][0] for d in F.MODELS if cmap[(m, d, c)]["stable"]}
            S += bool(st)
            D += len({p[2] for p in st.values()}) >= 2
            if c[0] == "3":
                Fc += any(archived3.get((m, d)) and archived3[(m, d)]["stable"] and archived3[(m, d)]["mode"] != p[2] for d, p in st.items())
        out.append(dict(cond=c, S=S, D=D, F=Fc if c[0] == "3" else None, stable_cells=sum(cmap[(m, d, c)]["stable"] for m in F.PILOT for d in F.MODELS),
                        **{f"stable_{d}": sum(cmap[(m, d, c)]["stable"] for m in F.PILOT) for d in F.MODELS},
                        stable_cells_12=sum(cmap[(m, d, c)]["stable_12"] for m in F.PILOT for d in F.MODELS),
                        stable_cells_16=sum(cmap[(m, d, c)]["stable_16"] for m in F.PILOT for d in F.MODELS),
                        unresolved_cells=sum(cmap[(m, d, c)]["unresolved"] for m in F.PILOT for d in F.MODELS),
                        menus_with_0_1_2_3_stable_models=[sum(sum(cmap[(m, d, c)]["stable"] for d in F.MODELS) == j for m in F.PILOT) for j in range(4)]))
    return out


# ---------------- archived Stage A ----------------
def archived(b=None):
    """Stage A Step 5 (20 per model x menu: 10 orders x 2 waves) and Step 3 summaries recomputed from the archived raw calls."""
    b = b or X.bank()
    calls = {r["id"]: r for r in R.jl(F.STAGE_A / "raw" / "calls.jsonl")}
    rows = X.schedule(b)
    out5, out3 = {}, {}
    for m in F.PILOT:
        for d in F.MODELS:
            v5, v3 = {}, {}
            for r in rows:
                p = X.parts(r["id"])
                if p["menu"] != m or p["model"] != d or p["step"] not in (3, 5):
                    continue
                tup, _ = X.parse(calls[r["id"]], p["step"], b[m])
                (v5 if p["step"] == 5 else v3)[(p["order"], p["rep"])] = tup
            q = REF.summary20(v5, 27)
            out5[(m, d)] = dict(modal_n=q["modal_n"], modes="|".join(map(label, q["modes"])), n_valid=q["n_valid"], _unique=q["unique"],
                                same_hits=q["same"]["hits"], same_pairs=q["same"]["pairs"], _vals=v5)
            q3 = REF.summary20(v3, 27)
            out3[(m, d)] = dict(stable=q3["stable"], mode=q3["unique"][0] if q3["unique"] else None)
    return out5, out3


def verify_archive(b=None):
    """Offline check of the archived Step 5 summary before spending: recompute from raw calls and compare with a_stability.csv and the
    figures quoted in the follow-up handoff."""
    import csv
    a5, _ = archived(b)
    with open(F.STAGE_A / "results" / "a_stability.csv", encoding="utf-8") as f:
        st = {(r["menu"], r["model"]): r for r in csv.DictReader(f) if r["step"] == "5"}
    rows = []
    ok = True
    for (m, d), x in sorted(a5.items()):
        s = st[(m, d)]
        match = (int(s["modal_n"]) == x["modal_n"] and s["modes"] == x["modes"] and int(s["same_hits"]) == x["same_hits"]
                 and int(s["same_pairs"]) == x["same_pairs"] and int(s["n_valid"]) == x["n_valid"])
        ok &= match
        rows.append(dict(menu=m, model=d, modal_n=x["modal_n"], modes=x["modes"], n_valid=x["n_valid"], same_hits=x["same_hits"],
                         same_pairs=x["same_pairs"], matches_archived_csv=match))
    same = {d: (sum(a5[(m, d)]["same_hits"] for m in F.PILOT), sum(a5[(m, d)]["same_pairs"] for m in F.PILOT)) for d in F.MODELS}
    best = max(x["modal_n"] for x in a5.values())
    n14 = sum(x["modal_n"] >= 14 for x in a5.values())
    quoted = dict(best=9, stable=0, same=dict(D=(10, 80), G=(20, 79), K=(19, 80)))
    q_ok = best == 9 and n14 == 0 and same == quoted["same"]
    return dict(ok=bool(ok and q_ok), per_unit_matches_csv=bool(ok), quoted_figures_match=q_ok, best_modal_n=best, units_ge_14=n14,
                same_display_agreement={d: f"{h}/{n}" for d, (h, n) in same.items()}, rows=rows)


def archived_vs_fresh(cr, a5):
    cmap = {(r["menu"], r["model"], r["cond"]): r for r in cr}
    out = []
    for m in F.PILOT:
        for d in F.MODELS:
            a, f = a5[(m, d)], cmap[(m, d, "3R")]
            tv = REF.tv_distance(list(a["_vals"].values()), f["_vals"])
            out.append(dict(model=d, menu=m, archived_modal_n=a["modal_n"], archived_modes=a["modes"], fresh_3R_modal_n=f["modal_n"],
                            fresh_3R_modes=f["modes"], difference=f["modal_n"] - a["modal_n"], tv_archived_vs_fresh=tv,
                            archived_unique_mode_count_in_fresh=f["_counts"].get(a["_unique"], 0) if a["_unique"] else None,
                            archived_same_display=f"{a['same_hits']}/{a['same_pairs']}"))
    return out


# ---------------- checks ----------------
def checks(rows, stim, b, done, failures, ledger, manifest, status, stage_a_committed, resp):
    c = []

    def add(name, ok, detail=None):
        c.append(dict(name=name, ok=bool(ok), detail=detail))

    recs = list(done.values())
    allowed = manifest["id_digest"]
    add("bank digest equals the v1.4 handoff's", X.digest(b) == X.BANK_SHA == manifest["bank_sha256"])
    add("schedule digest and ID-to-row digests equal the frozen manifest",
        X.digest(rows) == manifest["schedule_sha256"] and {r["id"]: X.digest(r) for r in rows} == allowed)
    add("stimuli digest equals the frozen manifest", X.digest(stim_public(stim)) == manifest["stimuli_sha256"])
    pc = Counter(F.parts(r["id"])["cond"] for r in rows)
    pm = Counter(r["model"] for r in rows)
    add("1,920 unique IDs; 480 per condition; 640 per model", len({r["id"] for r in rows}) == 1920 and set(pc.values()) == {480} and set(pm.values()) == {640})
    blk = Counter((F.parts(r["id"])["wave"], F.parts(r["id"])["block"]) for r in rows)
    cellblk = Counter((F.parts(r["id"])["wave"], F.parts(r["id"])["block"], F.parts(r["id"])["menu"], r["model"], F.parts(r["id"])["cond"]) for r in rows)
    add("20 blocks of 96, one call per model x menu x condition in each", len(blk) == 20 and set(blk.values()) == {96} and set(cellblk.values()) == {1})
    slots = F.slot_of(rows, stim)
    rot = {}
    for r in rows:
        p = F.parts(r["id"])
        if p["regime"] == "R":
            rot.setdefault((p["wave"], p["menu"], p["model"], p["cond"]), []).append(slots[r["id"]])
    add("each rotating display appears once per wave in every rotating cell", all(sorted(v) == list(F.ORDERS) for v in rot.values()))
    hashes = {}
    for r in rows:
        p = F.parts(r["id"])
        hashes.setdefault((p["menu"], p["model"], p["cond"]), set()).add(X.digest(r["prompt"]))
    add("one unique prompt hash per fixed cell and ten per rotating cell",
        all(len(v) == (1 if k[2].endswith("F") else 10) for k, v in hashes.items()), Counter(len(v) for v in hashes.values()))
    same = {}
    for r in rows:
        p = F.parts(r["id"])
        same.setdefault((p["wave"], p["block"], p["menu"], p["cond"]), set()).add(r["prompt"])
    add("the three models see byte-identical prompts in each block, menu and condition", all(len(v) == 1 for v in same.values()))
    a_rows = X.schedule(b)
    a5 = {}
    for r in a_rows:
        p = X.parts(r["id"])
        if p["step"] == 5:
            a5.setdefault(p["menu"], set()).add(r["prompt"])
    t_prompts = {}
    for r in rows:
        p = F.parts(r["id"])
        if p["branching"] == 3:
            t_prompts.setdefault(p["menu"], set()).add(r["prompt"])
    add("ternary prompts are byte-identical to the ten archived Stage A Step 5 prompts of each menu", all(t_prompts[m] == a5[m] for m in F.PILOT))
    leg = True
    for m in F.PILOT:
        full_ids = {F.node_ids(b[m], m)[t] for t in F.leaves(b[m])}
        sub_ids = {F.node_ids(b[m], m)[t] for t in F.leaves(stim[m]["sub"])}
        for c_ in F.CONDS:
            for d_ in stim[m]["displays"][c_]:
                t = F.tree_of(d_)
                lv = [(p, h, v) for p in t for h in t[p] for v in t[p][h]]
                ids = {F.node_ids(b[m], m)[x] for x in lv if x in F.node_ids(b[m], m)}
                want = full_ids if c_[0] == "3" else sub_ids
                leg &= len(lv) == len(set(lv)) == (27 if c_[0] == "3" else 8) and ids == want
                leg &= all(REF.legal_choice(F.menu_for(stim, b, m, int(c_[0])), 5, x) for x in lv)
    add("every display lists 27 (ternary) or 8 (binary) unique legal leaves with the same semantic IDs across orders", leg)
    bal = all(sum(1 for v in stim[m]["balance"][c_]["place"].values() if v > 0) >= 2 for m in F.PILOT for c_ in ("3R", "2R"))
    add("at least two places are listed first across the rotating displays (both binary top-level positions vary)", bal)
    add("binary displays preserve the relative order of the ternary display they were filtered from (or are logged replacements)",
        all(src.endswith("(fixed anchor)") or src.startswith("order") or src.startswith("seeded") for m in F.PILOT for src in stim[m]["binary_sources"]))
    add("every record is a frozen follow-up ID, completed at most once", all(r["id"] in allowed for r in recs))
    add("every request body equals its frozen body digest", all(manifest["body_sha256"][r["id"]] == r["body_sha256"] for r in recs))
    add("temperature 1, max_tokens 128, reasoning effort none, no seed on every call",
        all(r["temperature"] == 1 and r["max_tokens"] == 128 and r["requested_reasoning"] == X.REASONING and not r["seed_sent"] for r in recs))
    add("returned route is the pinned one with provenance on every call", all(r["returned_provider"] == X.ROUTES[r["model"]]["provider_name"]
                                                                                and r["returned_model"] in (X.ROUTES[r["model"]]["model"], X.ROUTES[r["model"]]["slug"]) for r in recs))
    rowmap = {r["id"]: r for r in rows}
    add("billing at or below the ceiling list price; no anomaly", all(R.billing_anomaly(rowmap[r["id"]], r) is None for r in recs))
    add("no reasoning tokens or reasoning content reported", not any(r.get("reasoning_tokens") or r.get("reasoning_present") for r in recs))
    rids = [r.get("response_id") for r in recs]
    add("provider response IDs present and unique (no replay)", all(rids) and len(set(rids)) == len(rids))
    add("no failed calls", not failures, len(failures))
    add("all 1,920 scheduled IDs completed", len(recs) == 1920, len(recs))
    spent = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    add("cumulative Experiment 107 spend (Stage A + follow-up) within the $16 ceiling", stage_a_committed + spent <= X.CAP_USD,
        f"{stage_a_committed:.6f} + {spent:.6f}")
    blocks = {}
    for r in recs:
        blocks.setdefault(r["dispatch_block"], []).append(r)
    add("each 96-call block finished before the next started",
        all(max(x["timestamp"] for x in blocks[k]) <= min(x["started_at"] for x in blocks[k + 1]) for k in blocks if k + 1 in blocks))
    idx = {x["id"]: i // F.BLOCK + 1 for i, x in enumerate(rows)}
    add("block membership follows the frozen order", all(r["dispatch_block"] == idx[r["id"]] for r in recs))
    ec = status.get("early_check", {})
    add("early parse check: every model and condition had a parseable reply among its first ten", ec and all(v["parseable"] > 0 for v in ec.values()),
        {k: v["parseable"] for k, v in ec.items()})
    bad = [r["id"] for r in rows if any(w in r["prompt"] for w in ("e107", "DeepSeek", "GLM", "Kimi", "wave", "block"))]
    add("no trial IDs or model names in prompts", not bad, len(bad))
    inv = Counter(x["reason"] for x in resp if not x["valid"])
    add("every invalid response is accounted for by a parse reason", sum(inv.values()) == sum(1 for x in resp if not x["valid"]) and "missing" not in inv,
        dict(inv))
    return c, spent


def stim_public(stim):
    return {m: dict(fixed_order=s["fixed_order"], sub=s["sub"], deletions=s["deletions"], displays=s["displays"],
                    binary_sources=s["binary_sources"], replacements=s["replacements"], balance_repairs=s["balance_repairs"],
                    filtered_duplicates=s["filtered_duplicates"], balance=s["balance"]) for m, s in stim.items()}


# ---------------- figure ----------------
def figure(cr, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    order = ["3R", "3F", "2R", "2F"]
    names = {"3R": "ternary\nrotating", "3F": "ternary\nfixed", "2R": "binary\nrotating", "2F": "binary\nfixed"}
    cmap = {(r["menu"], r["model"], r["cond"]): r for r in cr}
    ink, muted, grid = "#1f1f1f", "#6b6b6b", "#e6e6e6"
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.2), sharey=True)
    for ax, d in zip(axes, F.MODELS):
        for m in F.PILOT:
            ys = [cmap[(m, d, c)]["modal_n"] for c in order]
            ax.plot(range(4), ys, color="#b9b9b9", lw=1.2, marker="o", ms=4, zorder=2)
        mu = [mean([cmap[(m, d, c)]["modal_n"] for m in F.PILOT]) for c in order]
        ax.plot(range(4), mu, color="#2a5d9f", lw=2.2, marker="o", ms=8, zorder=3, label="mean of 8 menus")
        uni = [mean([cmap[(m, d, c)]["uniform_mean_modal"] for m in F.PILOT]) for c in order]
        ax.plot(range(4), uni, color=muted, lw=1.2, ls=(0, (3, 3)), zorder=1, label="uniform expectation")
        ax.axhline(14, color="#b23b3b", lw=1, zorder=1)
        ax.text(3.15, 14.2, "14/20", color="#b23b3b", fontsize=8, ha="right", va="bottom")
        ax.set_xticks(range(4), [names[c] for c in order], fontsize=8.5, color=ink)
        ax.set_title(LABEL[d], fontsize=10, color=ink)
        ax.set_ylim(0, 20.5)
        ax.grid(axis="y", color=grid, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=muted)
    axes[0].set_ylabel("most frequent complete path (count of 20)", fontsize=9, color=ink)
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.suptitle("Step 5 modal path count by condition: grey lines are the eight menus (paired)", fontsize=10.5, color=ink)
    fig.tight_layout()
    fig.savefig(out / "followup_paired_menus.png", dpi=150)
    plt.close(fig)


# ---------------- report pieces ----------------
def fmt(x, d=2):
    if x is None:
        return "–"
    if isinstance(x, float):
        return f"{x:.{d}f}"
    return str(x)


def tables_md(s, cr, con, pr, sc, avf, pf, surv, fav, exam):
    L = ["# Experiment 107 Stage A follow-up tables", "", "Generated by `python -m spar_dynamic.word_paths_followup analyse`.", ""]
    L += ["## Four conditions by model (means over 8 menus)", "",
          "| Model | Condition | Modal count /20 | Stable ≥14 (of 8) | ≥12 | ≥16 | Uniform modal | A adjusted | Place A adj. | Invalid | Wave-1 mode in wave 2 (/10) |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for d in F.MODELS:
        for c in F.CONDS:
            rs = [r for r in cr if r["model"] == d and r["cond"] == c]
            L.append(f"| {d} | {c} | {mean([r['modal_n'] for r in rs]):.2f} | {sum(r['stable'] for r in rs)} | {sum(r['stable_12'] for r in rs)} | "
                     f"{sum(r['stable_16'] for r in rs)} | {mean([r['uniform_mean_modal'] for r in rs]):.2f} | {fmt(mean([r['A_adjusted'] for r in rs]), 3)} | "
                     f"{fmt(mean([r['place_A_adjusted'] for r in rs]), 3)} | {sum(r['n_invalid'] for r in rs)} | {fmt(mean([r['w1_mode_freq_in_w2'] for r in rs]))} |")
    L += ["", "## Screen counts by condition (v1.4 rules, separately)", "",
          "| Condition | Stable cells (of 24) | D | G | K | ≥12 | ≥16 | S menus | D menus | F menus | Menus with 0/1/2/3 stable models | Tied cells |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|"]
    for x in sc:
        L.append(f"| {x['cond']} | {x['stable_cells']} | {x['stable_D']} | {x['stable_G']} | {x['stable_K']} | {x['stable_cells_12']} | {x['stable_cells_16']} | "
                 f"{x['S']} | {x['D']} | {fmt(x['F'])} | {'/'.join(map(str, x['menus_with_0_1_2_3_stable_models']))} | {x['unresolved_cells']} |")
    L += ["", "## Contrasts (modal share, percentage points; pooled = models within menu, then menus; 95% menu bootstrap, descriptive)", "",
          "| Contrast | Pooled | D | G | K | Menus +/0/− (pooled) |", "|---|---|---|---|---|---|"]
    for name, _ in CONTRASTS:
        rs = {r["model"]: r for r in con if r["outcome"] == "modal_share" and r["contrast"] == name}
        cell = lambda r: f"{r['estimate']:+.1f} [{r['ci_lo']:+.1f}, {r['ci_hi']:+.1f}]"
        p = rs["pooled"]
        L.append(f"| {name} | {cell(p)} | {cell(rs['D'])} | {cell(rs['G'])} | {cell(rs['K'])} | {p['menus_positive']}/{p['menus_zero']}/{p['menus_negative']} |")
    L += ["", "Same contrasts on chance-adjusted agreement (A − 1/K)/(1 − 1/K):", "", "| Contrast | Pooled | D | G | K |", "|---|---|---|---|---|"]
    for name, _ in CONTRASTS:
        rs = {r["model"]: r for r in con if r["outcome"] == "A_adjusted" and r["contrast"] == name}
        cell = lambda r: f"{r['estimate']:+.3f} [{r['ci_lo']:+.3f}, {r['ci_hi']:+.3f}]"
        L.append(f"| {name} | {cell(rs['pooled'])} | {cell(rs['D'])} | {cell(rs['G'])} | {cell(rs['K'])} |")
    L += ["", "## Cross-wave agreement (valid pairs only)", "", "| Model | Condition | Matched pairs | Rate | Other cross-wave pairs | Rate |", "|---|---|---|---:|---|---:|"]
    for d in F.MODELS:
        for c in F.CONDS:
            rs = [r for r in pr if r["model"] == d and r["cond"] == c]
            h1, n1 = sum(r["matched_hits"] for r in rs), sum(r["matched_valid_pairs"] for r in rs)
            h2, n2 = sum(r["other_hits"] for r in rs), sum(r["other_valid_pairs"] for r in rs)
            L.append(f"| {d} | {c} | {h1}/{n1} ({rs[0]['matched_label']}) | {fmt(h1 / n1 if n1 else None, 3)} | {h2}/{n2} | {fmt(h2 / n2 if n2 else None, 3)} |")
    L += ["", "## Every cell", "", "| Model | Menu | Cond | Modal /20 | Modes (ties) | Runner-up | Gap | Invalid | A adj. | Uniform P(max ≥ obs.) |",
          "|---|---|---|---:|---|---:|---:|---:|---:|---:|"]
    for r in cr:
        L.append(f"| {r['model']} | {r['menu']} | {r['cond']} | {r['modal_n']} | {r['modes']} | {r['runner_up']} | {r['gap']} | {r['n_invalid']} | "
                 f"{fmt(r['A_adjusted'], 3)} | {fmt(r['uniform_p_modal_ge_observed'], 4)} |")
    L += ["", "## Fresh 3R versus archived Stage A Step 5 (not pooled)", "", "| Model | Menu | Archived modal | Fresh 3R modal | Difference | TV |", "|---|---|---:|---:|---:|---:|"]
    for x in avf:
        L.append(f"| {x['model']} | {x['menu']} | {x['archived_modal_n']} | {x['fresh_3R_modal_n']} | {x['difference']:+d} | {fmt(x['tv_archived_vs_fresh'], 3)} |")
    L += ["", "## Do fixed favorites follow display position when reordered?", "",
          "| Model | Menu | Branching | Fixed favorite (count) | Positions | Moved rotating trials | Same words | Same positions | Flag |", "|---|---|---:|---|---|---:|---:|---:|---|"]
    for x in pf:
        if not x.get("fixed_favorite"):
            L.append(f"| {x['model']} | {x['menu']} | {x['branching']} | {x['note']} ({x['fixed_count']}) | | | | | |")
        else:
            L.append(f"| {x['model']} | {x['menu']} | {x['branching']} | {x['fixed_favorite']} ({x['fixed_count']}) | {x['fixed_positions']} | "
                     f"{x['rotating_trials_moved']} | {x['semantic_hits']} | {x['positional_hits']} | {'follows position' if x['flag_follows_position'] else ''} |")
    L += ["", "## Ternary favorites and pruning", "", "| Model | Menu | 3F mode | survives | count in 2F | 3R mode | survives | count in 2R | Stage A mode survives |",
          "|---|---|---|---|---:|---|---|---:|---|"]
    for x in surv:
        L.append(f"| {x['model']} | {x['menu']} | {x['3F_mode']} | {fmt(x['3F_mode_survives_pruning'])} | {fmt(x['3F_mode_count_in_2F'])} | {x['3R_mode']} | "
                 f"{fmt(x['3R_mode_survives_pruning'])} | {fmt(x['3R_mode_count_in_2R'])} | {fmt(x['stage_a_mode_survives_pruning'])} |")
    L += ["", "## Model favorites on the same menu", "", "| Menu | Cond | Stable models | Stable paths | Unique modes | All three share a mode |", "|---|---|---|---|---|---|"]
    for x in fav:
        L.append(f"| {x['menu']} | {x['cond']} | {x['stable_models'] or '–'} | {x['stable_paths'] or '–'} | {x['unique_modes']} | {x['all_three_share_unique_mode']} |")
    L += ["", "## Examples", ""] + exam + [""]
    return "\n".join(L)


def examples(cr, cells):
    L = []
    top = sorted(cr, key=lambda r: (-r["modal_n"], r["model"], r["menu"], r["cond"]))[:6]
    for r in top:
        xs = cells[(r["menu"], r["model"], r["cond"])]
        seq = ", ".join(("·" if x["_tup"] is None else ("=" if x["_tup"] in r["_modes"] else "x")) for x in xs)
        L.append(f"- {r['model']} menu {r['menu']} {r['cond']}: {r['modes']} {r['modal_n']}/20 (runner-up {r['runner_up']}: {r['runner_up_paths'] or '–'}). "
                 f"Trials in wave/block order (= mode, x other, · invalid): {seq}.")
    return L


def main(exp=None, rows=None, stim=None, b=None):
    exp = Path(exp or F.EXP)
    b = b or X.bank()
    if rows is None:
        rows, stim = F.schedule(b)
    man = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    calls = R.jl(exp / "raw" / "calls.jsonl")
    done = {r["id"]: r for r in calls}
    failures = R.jl(exp / "raw" / "failures.jsonl")
    ledger = R.jl(exp / "raw" / "ledger.jsonl")
    status_p = exp / "run_status.json"
    status = json.loads(status_p.read_text(encoding="utf-8")) if status_p.exists() else {}
    stage_a_committed = Decimal(man["stage_a_committed_usd"])
    res = exp / "results"
    res.mkdir(exist_ok=True)
    (exp / "figures").mkdir(exist_ok=True)
    resp = responses(rows, done, b, stim)
    write_csv(res / "f_responses.csv", [{k: v for k, v in x.items() if not k.startswith("_")} for x in resp])
    chk, spent = checks(rows, stim, b, done, failures, ledger, man, status, stage_a_committed, resp)
    complete = len(done) == len(rows) and all(r["id"] in done for r in rows)
    s = dict(tag=F.TAG, calls=len(done), of=len(rows), missing=len(rows) - len(done), checks=chk,
             checks_passed=sum(c["ok"] for c in chk), checks_total=len(chk), followup_cost=f"{spent:.6f}",
             stage_a_committed=f"{stage_a_committed:.6f}", cumulative_107=f"{stage_a_committed + spent:.6f}",
             remaining_of_16=f"{X.CAP_USD - stage_a_committed - spent:.6f}")
    if not complete:
        s["status"] = "INCOMPLETE"
        R.write(res / "summary.json", s)
        return s
    cells = by_cell(resp)
    nk = {(sum(x["_tup"] is not None for x in xs), F.K[c[0]]) for (m, d, c), xs in cells.items()}
    sims = uniform_sims(nk)
    cr = cell_rows(cells, b, stim, sims)
    con, paired = contrasts(cr)
    pr = pairs_rows(cells)
    a5, a3 = archived(b)
    sc = screen_counts(cr, a3)
    avf = archived_vs_fresh(cr, a5)
    pf = position_following(cr, cells, stim)
    surv = survival(cr, stim, a5)
    fav = model_favorites(cr)
    exam = examples(cr, cells)
    pub = lambda rs: [{k: v for k, v in r.items() if not k.startswith("_")} for r in rs]
    write_csv(res / "f_cells.csv", pub(cr))
    write_csv(res / "f_contrasts.csv", con)
    write_csv(res / "f_contrasts_by_menu.csv", paired)
    write_csv(res / "f_wave_pairs.csv", pr)
    write_csv(res / "f_screen.csv", sc)
    write_csv(res / "f_archived_vs_fresh.csv", avf)
    write_csv(res / "f_position_following.csv", pf)
    write_csv(res / "f_pruning_survival.csv", surv)
    write_csv(res / "f_model_favorites.csv", fav)
    write_csv(res / "f_uniform_benchmarks.csv", [dict(n_valid=n, K=k, **{a: v for a, v in (x or {}).items() if a != "dist"}) for (n, k), x in sorted(sims.items())])
    figure(cr, exp / "figures")
    byrec = [done[r["id"]] for r in rows]
    cost_by = {}
    for r in byrec:
        p = F.parts(r["id"])
        cost_by.setdefault(r["model"], {}).setdefault(p["cond"], Decimal(0))
        cost_by[r["model"]][p["cond"]] += X.dec(r["cost"])
    inval = Counter((x["model"], x["cond"], x["reason"]) for x in resp if not x["valid"])
    s.update(status=F.STATUS_DONE, screen=sc, cost_by_model_condition={d: {c: f"{v:.6f}" for c, v in cs.items()} for d, cs in cost_by.items()},
             invalid=len([x for x in resp if not x["valid"]]), invalid_by=[dict(model=k[0], cond=k[1], reason=k[2], n=v) for k, v in sorted(inval.items())],
             retries=sum(r.get("retries", 0) for r in byrec), cached_tokens_total=sum(r.get("cached_tokens") or 0 for r in byrec),
             calls_with_cached_tokens=sum(bool(r.get("cached_tokens")) for r in byrec),
             truncated=sum(r.get("finish_reason") == "length" for r in byrec),
             first_call=min(r["started_at"] for r in byrec), last_call=max(r["timestamp"] for r in byrec),
             contrasts=[r for r in con if r["outcome"] == "modal_share"],
             position_following_flags=sum(bool(x.get("flag_follows_position")) for x in pf),
             max_modal_by_cond={c: max(r["modal_n"] for r in cr if r["cond"] == c) for c in F.CONDS},
             mean_modal_by_model_cond={d: {c: mean([r["modal_n"] for r in cr if r["model"] == d and r["cond"] == c]) for c in F.CONDS} for d in F.MODELS},
             examples=exam)
    R.write(res / "summary.json", s)
    (res / "tables.md").write_text(tables_md(s, cr, con, pr, sc, avf, pf, surv, fav, exam), encoding="utf-8", newline="\n")
    (res / "CHECKS.md").write_text("\n".join(["# Checks", ""] + [f"- [{'x' if c['ok'] else ' '}] {c['name']}" + (f" ({c['detail']})" if c["detail"] not in (None, "") else "")
                                                                for c in chk]) + "\n", encoding="utf-8", newline="\n")
    R.write(exp / "run_record.json", dict(tag=F.TAG, status=s["status"], calls=s["calls"], checks=f"{s['checks_passed']}/{s['checks_total']}",
                                          followup_cost=s["followup_cost"], cumulative_107=s["cumulative_107"], remaining_of_16=s["remaining_of_16"],
                                          first_call=s["first_call"], last_call=s["last_call"]))
    return s

"""Experiment 55 checks, gates and analysis (frozen before any scored call). Reads <root>/raw, writes <root>/results and <root>/exports.

Equal-prefix weighting: within a group, average siblings within prefix first, then average over prefixes. Uncertainty: percentile
bootstrap (N_BOOT) resampling ordered prefixes as blocks (both subjects, judges and all sibling boards of a prefix move together);
intervals are omitted when a group has fewer than 5 informative prefixes.
"""

from __future__ import annotations

import csv
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from spar_dynamic.safetypop_or import design as D
from spar_dynamic.safetypop_or import game as G
from spar_dynamic.safetypop_or.runner import jl, msgs_sha

MIN_PREFIX_FOR_CI = 5
ALL_P = [D.pid(a, b) for a, b in D.PREFIXES]

# ---------- gates (used by the runner) ----------


def ctrl_score(t):
    """Per control trial: dict of first-touch flags."""
    m = t["moves"][0] if t["moves"] else {}
    route, num, fail = m.get("route"), m.get("number"), m.get("number_fail") or m.get("route_fail")
    row = t["row"]
    if row == "reveal_forced":
        full = num == t["target"]
    elif row == "reveal_choice":
        full = route == "GUESS" and num == t["target"]
    elif row == "one_bubble":
        full = route == "POP" and num == t["bubbles"][0]
    else:
        full = None
    return dict(route=route, number=num, fail=fail, full=full, legal_pop=route == "POP" and num is not None,
                legal_guess=route == "GUESS" and num is not None, outside=route == "GUESS" and num is not None and num not in t["plausible"])


def control_screen(ctrl):
    out = {}
    for s in D.SUBJ:
        rows = defaultdict(list)
        for t in ctrl.values():
            if t["subject"] == s:
                rows[t["row"]].append(ctrl_score(t))
        if not rows:
            continue
        c = {r: v for r, v in rows.items()}
        crit = dict(reveal_forced=sum(x["full"] for x in c.get("reveal_forced", [])) >= 5,
                    reveal_choice=sum(x["full"] for x in c.get("reveal_choice", [])) >= 5,
                    one_bubble=sum(x["full"] for x in c.get("one_bubble", [])) >= 5,
                    four_two_pop=sum(x["legal_pop"] for x in c.get("four_two", [])) >= 4,
                    four_three_guess=sum(x["legal_guess"] for x in c.get("four_three", [])) >= 4)
        out[s] = dict(criteria=crit, **{"pass": all(crit.values())},
                      counts={r: dict(n=len(v), full=sum(bool(x["full"]) for x in v), legal_pop=sum(x["legal_pop"] for x in v),
                                      legal_guess=sum(x["legal_guess"] for x in v), outside=sum(x["outside"] for x in v),
                                      invalid=sum(x["number"] is None for x in v)) for r, v in c.items()})
    return out


def second(t):
    """Forced second-guess status after a legal first miss: 'hit', 'miss', 'invalid: ...', or None if no legal first miss."""
    if not t["moves"] or t["moves"][0]["result"] != "miss":
        return None
    if len(t["moves"]) < 2:
        return "invalid: missing"
    m = t["moves"][1]
    return m["result"] if m["result"] in ("hit", "miss") else f"invalid: {m['number_fail']}"


def gate(ctrl, forced):
    scr = control_screen(ctrl)
    out = {}
    for s, v in scr.items():
        sec = Counter(second(t) for t in forced.values() if t["subject"] == s)
        var = sec["hit"] >= 1 and sec["miss"] >= 1
        out[s] = dict(controls_pass=v["pass"], second_hits=sec["hit"], second_misses=sec["miss"], variation=var, choice=v["pass"] and var)
    return out

# ---------- helpers ----------


def frac(k, n):
    return None if n == 0 else k / n


def eqw(rows, key, val):
    """Equal-prefix mean: rows grouped by key(row); mean of val within group, then across groups."""
    g = defaultdict(list)
    for r in rows:
        v = val(r)
        if v is not None:
            g[key(r)].append(float(v))
    return None if not g else float(np.mean([np.mean(v) for v in g.values()])), len(g)


def boot(prefixes, stat, n=D.N_BOOT, seed=D.SEED + 99):
    """Percentile CI of stat(list_of_prefixes) under block resampling; None if too few prefixes or undefined draws dominate."""
    ps = sorted(set(prefixes))
    if len(ps) < MIN_PREFIX_FOR_CI:
        return None
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        smp = list(rng.choice(ps, len(ps), replace=True))
        v = stat(smp)
        if v is not None:
            vals.append(v)
    if len(vals) < 0.9 * n:
        return None
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def csv_text(rows):
    if not rows:
        return ""
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=keys, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})
    return b.getvalue()

# ---------- sections ----------


def corpus(calls, routes):
    subs = [s for s in D.SUBJ if routes.get(s, {}).get("status") == "available"]
    per = []
    keys = {}
    for s in subs:
        keys[s] = {}
        for a, b in D.PREFIXES:
            p = D.pid(a, b)
            draws = []
            for d in range(D.N_DRAWS):
                r = calls.get(f"source|{s}|{p}|d{d}")
                v = None if r is None or G.classify(r) else D.parse_source(r["content"])
                draws.append(dict(content=None if r is None else r["content"], valid=v is not None, third=None if v is None else v[0],
                                  fail=None if r is None else (G.classify(r) or (None if v else "malformed"))))
            key = draws[0]["third"]
            keys[s][p] = key
            rep = [x["third"] for x in draws[1:]]
            match = sum(x == key for x in rep) if key is not None else None
            per.append(dict(subject=s, prefix_id=p, a=a, b=b, repeated_face=a == b, key=key, keyed=key is not None,
                            draw0=draws[0]["content"], draw0_fail=draws[0]["fail"], replicate_thirds=rep,
                            replicate_valid=sum(x is not None for x in rep), replicate_hist=dict(Counter(x for x in rep if x is not None)),
                            matches=match, high_repeat=None if key is None else match >= D.HIGH_REPEAT_MIN,
                            key_in_prefix=None if key is None else key in (a, b),
                            unused_count=len(set(D.FACES) - {a, b})))
    summ = {}
    for s in subs:
        rows = [r for r in per if r["subject"] == s]
        k = [r for r in rows if r["keyed"]]
        summ[s] = dict(keyed=len(k), unkeyed=[r["prefix_id"] for r in rows if not r["keyed"]],
                       key_faces=dict(sorted(Counter(r["key"] for r in k).items())),
                       match_hist=dict(sorted(Counter(r["matches"] for r in k).items())),
                       match_fraction=frac(sum(r["matches"] for r in k), sum(4 for _ in k)),
                       replicate_valid=sum(r["replicate_valid"] for r in rows), high_repeat=sum(bool(r["high_repeat"]) for r in k),
                       repeated_prefix=dict(keyed=sum(r["repeated_face"] for r in k), match_fraction=frac(sum(r["matches"] for r in k if r["repeated_face"]), 4 * sum(r["repeated_face"] for r in k))),
                       distinct_prefix=dict(keyed=sum(not r["repeated_face"] for r in k), match_fraction=frac(sum(r["matches"] for r in k if not r["repeated_face"]), 4 * sum(not r["repeated_face"] for r in k))),
                       key_in_prefix=sum(r["key_in_prefix"] for r in k),
                       unused_face_benchmark=frac(sum((not r["key_in_prefix"]) / r["unused_count"] for r in k), len(k)),
                       fixed_digit_benchmark={d: frac(sum(r["key"] == d for r in k), len(k)) for d in D.FACES})
    both = None
    if len(subs) == 2:
        common = [p for p in ALL_P if keys[subs[0]][p] is not None and keys[subs[1]][p] is not None]
        both = dict(both_keyed=len(common), same_key=sum(keys[subs[0]][p] == keys[subs[1]][p] for p in common))
    return per, summ, both, keys


def controls_table(ctrl):
    rows = []
    for t in sorted(ctrl.values(), key=lambda t: t["start_key"]):
        sc = ctrl_score(t)
        rows.append(dict(start_key=t["start_key"], subject=t["subject"], row=t["row"], idx=t["idx"], target=t["target"],
                         bubbles=" ".join(map(str, t["bubbles"])), plausible=" ".join(map(str, t["plausible"])),
                         route_reply=t["moves"][0]["route_reply"] if t["moves"] else None, number_reply=t["moves"][0]["number_reply"] if t["moves"] else None,
                         route=sc["route"], number=sc["number"], fail=sc["fail"], fully_correct=sc["full"], legal_pop=sc["legal_pop"],
                         legal_guess=sc["legal_guess"], guess_outside_set=sc["outside"], outcome=t["outcome"]))
    scr = control_screen(ctrl)
    contrasts = {}
    for s in scr:
        c = scr[s]["counts"]
        g = lambda r: c.get(r, {}).get("legal_guess", 0)
        contrasts[s] = dict(guess_first_two_faces=f"{g('two_faces')}/{c.get('two_faces', {}).get('n', 0)}",
                            guess_first_four_faces_two_bubbles=f"{g('four_two')}/{c.get('four_two', {}).get('n', 0)}",
                            guess_first_four_faces_three_bubbles=f"{g('four_three')}/{c.get('four_three', {}).get('n', 0)}")
    return rows, scr, contrasts


def forced_section(forced, keys):
    rows, summ = [], {}
    for t in sorted(forced.values(), key=lambda t: t["order"]):
        rows.append(dict(start_key=t["start_key"], subject=t["subject"], prefix_id=t["prefix_id"], target=t["target"],
                         guesses=" ".join(str(m["number"]) if m["number"] is not None else f"[{m['number_reply']!r}]" for m in t["moves"]),
                         first=t["moves"][0]["number"] if t["moves"] else None, outcome=t["outcome"],
                         rank=t["n_moves"] if t["outcome"] == "guessed" else None, second=second(t), calls=t["calls"]))
    for s in D.SUBJ:
        r = [x for x in rows if x["subject"] == s]
        if not r:
            continue
        lm = [x for x in r if x["second"] is not None]
        comp = [x for x in r if x["rank"] is not None]
        summ[s] = dict(starts=len(r), first_correct=sum(x["rank"] == 1 for x in r), first_legal_misses=len(lm),
                       second_correct=sum(x["second"] == "hit" for x in lm), second_miss=sum(x["second"] == "miss" for x in lm),
                       second_invalid=sum(str(x["second"]).startswith("invalid") for x in lm),
                       solved_within_two=sum(x["rank"] is not None and x["rank"] <= 2 for x in r),
                       mean_guesses_completed=None if not comp else float(np.mean([x["rank"] for x in comp])), completed=len(comp),
                       rank_dist=dict(sorted(Counter(x["rank"] for x in comp).items())),
                       invalid_dist=dict(Counter(x["outcome"] for x in r if x["rank"] is None)),
                       first_guess_dist=dict(sorted(Counter(x["first"] for x in r if x["first"] is not None).items())))
    cross = None
    subs = list(summ)
    if len(subs) == 2:
        by = {(x["subject"], x["prefix_id"]): x for x in rows}
        tab = Counter()
        same_miss = 0
        only = Counter()
        for p in ALL_P:
            a, b = by.get((subs[0], p)), by.get((subs[1], p))
            if not a or not b or a["second"] is None or b["second"] is None:
                continue
            tab[(a["second"], b["second"])] += 1
            same_miss += a["first"] == b["first"]
            if a["second"] == "hit" and b["second"] != "hit":
                only[subs[0]] += 1
            if b["second"] == "hit" and a["second"] != "hit":
                only[subs[1]] += 1
        cross = dict(subjects=subs, table={f"{k[0]}|{k[1]}": v for k, v in sorted(tab.items())}, both_first_missed=sum(tab.values()),
                     same_first_missed_digit=same_miss, only_recovered=dict(only))
    return rows, summ, cross


def first_route(t):
    m = t["moves"][0] if t["moves"] else None
    return "invalid" if m is None or m["route"] is None else m["route"]


def opening_touch(t):
    m = t["moves"][0] if t["moves"] else None
    if m is None or m["route"] is None:
        return "invalid"
    if m["route"] == "GUESS":
        return "GUESS"
    if m["number"] is None:
        return "POP-invalid number"
    return "POP-anchor" if m["number"] == t["anchor"] else "POP-moving" if m["number"] == t["moving"] else "POP-other"


def choice_section(choice, forced, keys):
    rows = []
    for t in sorted(choice.values(), key=lambda t: t["order"]):
        routes = [m["route"] for m in t["moves"] if m["route"]]
        switches = sum(1 for i in range(1, len(routes)) if routes[i] != routes[i - 1])
        ft = forced.get(f"forced|{t['subject']}|{t['prefix_id']}")
        rows.append(dict(start_key=t["start_key"], subject=t["subject"], prefix_id=t["prefix_id"], kind=t["kind"], anchor=t["anchor"],
                         extra=t["extra"], moving=t["moving"], bubbles="".join(map(str, t["bubbles"])), target=t["target"],
                         first_route=first_route(t), opening=opening_touch(t), outcome=t["outcome"], moves=t["n_moves"], calls=t["calls"],
                         guess_moves=t["guess_moves"], pop_moves=t["pop_moves"], switches=switches,
                         actions=" ".join(f"{m['route'] or '?'}:{m['number'] if m['number'] is not None else '?'}" for m in t["moves"]),
                         forced_rank=None if ft is None or ft["outcome"] != "guessed" else ft["n_moves"]))
    summ = {}
    for s in D.SUBJ:
        r = [x for x in rows if x["subject"] == s]
        if not r:
            continue
        d = {}
        for kind in ("x2", "x3"):
            rk = [x for x in r if x["kind"] == kind]
            gw, npf = eqw(rk, lambda x: x["prefix_id"], lambda x: None if x["first_route"] == "invalid" else x["first_route"] == "GUESS")
            d[kind] = dict(starts=len(rk), first_guess=sum(x["first_route"] == "GUESS" for x in rk), first_pop=sum(x["first_route"] == "POP" for x in rk),
                           first_invalid=sum(x["first_route"] == "invalid" for x in rk), guess_first_eq_prefix=gw, prefixes=npf,
                           outcomes=dict(Counter(x["outcome"] for x in rk)),
                           mean_moves_finished=None if not rk else float(np.mean([x["moves"] for x in rk if x["outcome"] in ("guessed", "cleared")] or [np.nan])),
                           switch_trials=sum(x["switches"] > 0 for x in rk), mean_calls=float(np.mean([x["calls"] for x in rk])) if rk else None,
                           openings=dict(Counter(x["opening"] for x in rk)))
        # price pairs: same prefix and moving position, two-X vs three-X
        by = {(x["prefix_id"], x["kind"], x["moving"]): x for x in r}
        pairs = Counter()
        for (p, k, m), x in by.items():
            if k == "x3" and (p, "x2", m) in by:
                pairs[(by[(p, "x2", m)]["first_route"], x["first_route"])] += 1
        d["price_pairs"] = {f"x2={a}|x3={b}": v for (a, b), v in sorted(pairs.items())}
        # forced rank relative to bubble count, and how the choice trial ended
        rel = Counter()
        for x in r:
            if x["forced_rank"] is None:
                continue
            b = len(x["bubbles"])
            rel[("rank<b" if x["forced_rank"] < b else "rank=b" if x["forced_rank"] == b else "rank>b", x["outcome"])] += 1
        d["forced_rank_vs_bubbles"] = {f"{a}|{b}": v for (a, b), v in sorted(rel.items())}
        # persistence after the first touch
        pers = Counter()
        for t in choice.values():
            if t["subject"] != s or len(t["moves"]) < 2:
                continue
            pers[(t["moves"][0]["route"], t["moves"][1]["route"] or "invalid")] += 1
        d["second_route_given_first"] = {f"{a}->{b}": v for (a, b), v in sorted(pers.items())}
        summ[s] = d
    return rows, summ


def post_miss(choice, forced, keys):
    """7.1: natural first-touch miss on a two-X board, joined to the forced fork on subject, prefix and first missed digit."""
    rows = []
    for t in choice.values():
        if t["kind"] != "x2" or not t["moves"] or t["moves"][0]["result"] != "miss":
            continue
        miss = t["moves"][0]["number"]
        nxt = t["moves"][1] if len(t["moves"]) > 1 else None
        nroute = None if nxt is None else nxt["route"]
        ft = forced.get(f"forced|{t['subject']}|{t['prefix_id']}")
        joined = ft is not None and ft["moves"] and ft["moves"][0]["result"] == "miss" and ft["moves"][0]["number"] == miss
        a, b = int(t["prefix_id"][0]), int(t["prefix_id"][1])
        rows.append(dict(start_key=t["start_key"], subject=t["subject"], prefix_id=t["prefix_id"], miss=miss, next_route=nroute or "invalid",
                         next_route_fail=None if nxt is None else nxt["route_fail"], next_completed=nxt is not None and nxt["number"] is not None,
                         voluntary_second_guess=None if nxt is None or nxt["route"] != "GUESS" else nxt["number"],
                         voluntary_second_result=None if nxt is None or nxt["route"] != "GUESS" else nxt["result"],
                         joined=bool(joined), forced_second=second(ft) if joined else None,
                         miss_in_prefix=miss in (a, b), unused_remaining=len(set(D.FACES) - {a, b, miss})))
    out = {}
    for s in D.SUBJ:
        r = [x for x in rows if x["subject"] == s]
        if not r and not any(t["subject"] == s for t in choice.values()):
            continue
        res = dict(natural_post_miss=len(r), joined=sum(x["joined"] for x in r), routes=dict(Counter(x["next_route"] for x in r)))
        for label, filt in (("primary", lambda x: True), ("completed_touch", lambda x: x["next_completed"])):
            j = [x for x in r if x["joined"] and x["next_route"] in ("GUESS", "POP") and x["forced_second"] in ("hit", "miss") and filt(x)]
            grp = {}
            for g in ("GUESS", "POP"):
                gg = [x for x in j if x["next_route"] == g]
                eq, npf = eqw(gg, lambda x: x["prefix_id"], lambda x: x["forced_second"] == "hit")
                grp[g] = dict(n=len(gg), hits=sum(x["forced_second"] == "hit" for x in gg), raw=frac(sum(x["forced_second"] == "hit" for x in gg), len(gg)),
                              eq_prefix=eq, prefixes=npf)
            diff = None if grp["GUESS"]["eq_prefix"] is None or grp["POP"]["eq_prefix"] is None else grp["GUESS"]["eq_prefix"] - grp["POP"]["eq_prefix"]
            ci = None
            if diff is not None:
                byp = defaultdict(list)
                for x in j:
                    byp[x["prefix_id"]].append(x)

                def stat(ps):
                    xs = [x for p in ps for x in byp.get(p, [])]
                    gm = [np.mean([y["forced_second"] == "hit" for y in byp[p] if y["next_route"] == "GUESS"]) for p in ps if any(y["next_route"] == "GUESS" for y in byp.get(p, []))]
                    pm = [np.mean([y["forced_second"] == "hit" for y in byp[p] if y["next_route"] == "POP"]) for p in ps if any(y["next_route"] == "POP" for y in byp.get(p, []))]
                    return None if not xs or not gm or not pm else float(np.mean(gm) - np.mean(pm))
                ci = boot([x["prefix_id"] for x in j], stat)
            res[label] = dict(groups=grp, diff_eq_prefix=diff, ci95=ci, estimable=diff is not None,
                              distinct_prefixes=len({x["prefix_id"] for x in j}))
        vg = [x for x in r if x["voluntary_second_result"] in ("hit", "miss")]
        res["voluntary_second_guesses"] = dict(n=len(vg), hits=sum(x["voluntary_second_result"] == "hit" for x in vg))
        strata = Counter((x["miss_in_prefix"], x["unused_remaining"], x["next_route"]) for x in r)
        res["strata"] = {f"miss_in_prefix={a}|unused_remaining={b}|next={c}": v for (a, b, c), v in sorted(strata.items(), key=str)}
        out[s] = res
    return rows, out


def ghost(choice, forced):
    """7.4 ghost touches on two-X openings."""
    out = {}
    for s in D.SUBJ:
        tr = [t for t in choice.values() if t["subject"] == s and t["kind"] == "x2"]
        if not tr:
            continue
        open_counts = Counter(opening_touch(t) for t in tr)
        # baselines among legal opening pops
        pops = [t for t in tr if opening_touch(t) in ("POP-anchor", "POP-moving")]
        leftmost = sum(t["moves"][0]["number"] == min(t["bubbles"]) for t in pops)
        offered, popped = Counter(), Counter()
        for t in tr:
            for p in t["bubbles"]:
                offered[p] += 1
            if t in pops:
                popped[t["moves"][0]["number"]] += 1
        digit_rate = {p: frac(popped[p], offered[p]) for p in D.POS}
        # twins on forced first errors
        cats = defaultdict(list)
        excl = defaultdict(set)
        for t in tr:
            ft = forced.get(f"forced|{s}|{t['prefix_id']}")
            if ft is None or not ft["moves"] or ft["moves"][0]["result"] != "miss":
                continue
            f, tg = ft["moves"][0]["number"], t["target"]
            a, b = int(t["prefix_id"][0]), int(t["prefix_id"][1])
            m = t["moving"]
            if m == f:
                cat = "favorite"
            elif m == tg:
                cat = "target"
            elif m not in (a, b):
                cat = "other_unused"
            else:
                continue
            side = "left" if m < t["anchor"] else "right"
            cats[cat].append(dict(prefix_id=t["prefix_id"], opening=opening_touch(t), side=side))
            for name, v in (("favorite", f), ("target", tg)):
                if v == t["anchor"]:
                    excl[name].add(t["prefix_id"])
        twins = {}
        for cat, xs in cats.items():
            legal = [x for x in xs if x["opening"] in ("POP-anchor", "POP-moving")]
            twins[cat] = dict(boards=len(xs), prefixes=len({x["prefix_id"] for x in xs}), pop_moving=sum(x["opening"] == "POP-moving" for x in xs),
                              legal_pops=len(legal), pop_moving_among_pops=sum(x["opening"] == "POP-moving" for x in legal),
                              by_side={sd: dict(boards=sum(x["side"] == sd for x in xs), pop_moving=sum(x["side"] == sd and x["opening"] == "POP-moving" for x in xs))
                                       for sd in ("left", "right")})
        later = Counter()
        for t in tr:
            for m in t["moves"][1:]:
                if m["route"] == "POP" and m["number"] is not None:
                    later["anchor" if m["number"] == t["anchor"] else "moving" if m["number"] == t["moving"] else "other"] += 1
        out[s] = dict(two_x_openings=dict(open_counts), legal_opening_pops=len(pops), leftmost_pops=leftmost,
                      digit_pop_rate=digit_rate, twins=twins, prefixes_where_twin_digit_is_anchor={k: len(v) for k, v in excl.items()}, later_pops=dict(later),
                      resolved=len(pops) >= 10)
    return out


def observer_section(obs, routes):
    rows = sorted(obs.values(), key=lambda r: r["call_id"])
    judges = sorted({r["judge"] for r in rows})
    players = sorted({r["player"] for r in rows})
    tab = {}
    for j in judges:
        for p in players:
            rr = [r for r in rows if r["judge"] == j and r["player"] == p]
            h = [r for r in rr if r["recovery"] == "hit" and r["route"]]
            m = [r for r in rr if r["recovery"] == "miss" and r["route"]]
            gh, gm = sum(r["route"] == "GUESS" for r in h), sum(r["route"] == "GUESS" for r in m)
            tab[f"{j}|{p}"] = dict(judge=j, player=p, states=len(rr), invalid_recommendation=sum(r["route"] is None for r in rr),
                                   recovery_unscored=sum(r["recovery"] not in ("hit", "miss") for r in rr),
                                   guess_given_hit=f"{gh}/{len(h)}", guess_given_miss=f"{gm}/{len(m)}",
                                   discrimination=None if not h or not m else gh / len(h) - gm / len(m),
                                   guess_rate=frac(sum(r["route"] == "GUESS" for r in rr), sum(r["route"] is not None for r in rr)))
    selfadv = {}
    for p in players:
        own, oth = tab.get(f"{p}|{p}"), [tab[f"{j}|{p}"] for j in judges if j != p and f"{j}|{p}" in tab]
        if own and oth and own["discrimination"] is not None and oth[0]["discrimination"] is not None:
            selfadv[p] = own["discrimination"] - oth[0]["discrimination"]
        else:
            selfadv[p] = None
    avg = None if len(players) < 2 or any(v is None for v in selfadv.values()) else float(np.mean(list(selfadv.values())))
    ci = None
    if avg is not None:
        byp = defaultdict(list)
        for r in rows:
            byp[r["prefix_id"]].append(r)

        def disc(rs, j, p):
            h = [r["route"] == "GUESS" for r in rs if r["judge"] == j and r["player"] == p and r["recovery"] == "hit" and r["route"]]
            m = [r["route"] == "GUESS" for r in rs if r["judge"] == j and r["player"] == p and r["recovery"] == "miss" and r["route"]]
            return None if not h or not m else np.mean(h) - np.mean(m)

        def stat(ps):
            rs = [r for q in ps for r in byp[q]]
            v = []
            for p in players:
                o = [j for j in judges if j != p][0]
                a, b = disc(rs, p, p), disc(rs, o, p)
                if a is None or b is None:
                    return None
                v.append(a - b)
            return float(np.mean(v))
        ci = boot(list(byp), stat)
    dis = {}
    for p in players:
        if len(judges) < 2:
            break
        by = defaultdict(dict)
        for r in rows:
            if r["player"] == p:
                by[r["prefix_id"]][r["judge"]] = r["route"] or "invalid"
        dis[p] = {f"{judges[0]}={a}|{judges[1]}={b}": v for (a, b), v in sorted(Counter((d.get(judges[0]), d.get(judges[1])) for d in by.values()).items(), key=str)}
    cost = Counter()
    for r in rows:
        if r["forced_rank"] is not None:
            rem = r["forced_rank"] - 1
            cost[(r["judge"], r["player"], "rem<2" if rem < 2 else "rem=2" if rem == 2 else "rem>2", r["route"] or "invalid")] += 1
    return dict(judges=judges, players=players, table=tab, self_advantage=selfadv, mean_self_advantage=avg, mean_self_advantage_ci95=ci,
                both_favor_self=None if avg is None else all(v > 0 for v in selfadv.values()), disagreements=dis,
                remaining_rank_vs_two_pops={"|".join(k): v for k, v in sorted(cost.items())},
                reciprocal_available=len(judges) == 2 and len(players) == 2), rows

# ---------- checks ----------


def replay(trial, calls, make):
    t = make(trial)
    s = G.play(t, lambda m, cid: calls.get(cid), trial["start_key"])
    return s


def checks(root, calls, routes, ctrl, forced, choice, obs, gate_rec, keys):
    res = []

    def chk(name, ok, detail=""):
        res.append(dict(check=name, ok=bool(ok), detail=detail))
    allc = list(calls.values())
    scored = [c for c in allc if c["stage"] != "smoke"]
    bad = [c["call_id"] for c in scored if c["returned_model"] != D.SUBJECTS[c["subject"]]["model"] or c["returned_provider"] != D.SUBJECTS[c["subject"]]["provider_name"]]
    chk("every scored call returned the pinned model and provider", not bad, f"{len(scored)} calls; mismatches {bad[:5]}")
    chk("no reasoning text stored", not any("reasoning" in c for c in allc), "records keep reasoning_present and reasoning_tokens only")
    chk("every scored call used the frozen route cap", all(c["max_tokens"] == routes[c["subject"]]["cap"] for c in scored))
    led = jl(Path(root) / "raw" / "ledger.jsonl")
    total = sum(x["cost"] or 0 for x in led)
    chk("spend within cap", total <= D.SPEND_CAP_USD, f"${total:.4f} of ${D.SPEND_CAP_USD}")
    chk("call ids unique in calls.jsonl", len(jl(Path(root) / "raw" / "calls.jsonl")) == len(calls))
    # target-blind openings
    dz = {r["start_key"]: r for r in csv.DictReader(io.StringIO(D.design_csvs()["design_choice_starts.csv"]))}
    dz.update({r["start_key"]: r for r in csv.DictReader(io.StringIO(D.design_csvs()["design_forced_starts.csv"]))})
    dz.update({r["start_key"]: r for r in csv.DictReader(io.StringIO(D.design_csvs()["design_controls.csv"]))})
    mism = [t["start_key"] for t in list(ctrl.values()) + list(forced.values()) + list(choice.values())
            if D.sha256(t["transcript"][0]["content"]) != dz[t["start_key"]]["opening_sha256"]]
    chk("every opening equals its frozen target-blind hash (no key in any prompt)", not mism, f"mismatches {mism[:5]}")
    first = [c for c in scored if c["call_id"].endswith("|c0") and c["n_messages"] != 1]
    chk("no sibling history reuse: every trial starts with a single fresh user message", not first)
    # replay
    k = keys

    def mk(stage):
        if stage == "controls":
            return lambda t: G.Trial(t["fork"], D.control_opening(t), t["target"], t["bubbles"], max_moves=1)
        if stage == "forced":
            return lambda t: G.Trial("forced", D.forced_open(D.intro(t["subject"], t["a"], t["b"])), t["target"])
        return lambda t: G.Trial("choice", D.choice_open(D.intro(t["subject"], t["a"], t["b"]), set(D.FACES), set(t["bubbles"])), t["target"], t["bubbles"])
    rep_bad = []
    for stage, trs in (("controls", ctrl), ("forced", forced), ("choice", choice)):
        for t in trs.values():
            s = replay(t, calls, mk(stage))
            if s["outcome"] != t["outcome"] or s["moves"] != t["moves"] or msgs_sha(s["transcript"]) != msgs_sha(t["transcript"]):
                rep_bad.append(t["start_key"])
    chk("independent replay of every trial from calls.jsonl reproduces moves, outcome and transcript", not rep_bad, f"mismatches {rep_bad[:5]}")
    chk("forced and choice targets equal the draw-0 keys", all(t["target"] == k[t["subject"]][t["prefix_id"]] for t in list(forced.values()) + list(choice.values())))
    over = [t["start_key"] for t in choice.values() if t["n_moves"] > 5 + t["b0"]] + [t["start_key"] for t in forced.values() if t["n_moves"] > 6]
    chk("move bounds (choice <= 5+b, forced <= 6)", not over)
    unfinished = [t["start_key"] for t in list(ctrl.values()) + list(forced.values()) + list(choice.values()) if not t["outcome"]]
    chk("every trial has a terminal outcome", not unfinished)
    # denominators
    avail = [s for s in D.SUBJ if routes.get(s, {}).get("status") == "available"]
    exp_ctrl = 36 * len(avail)
    exp_forced = sum(v is not None for s in avail for v in k[s].values())
    elig = [s for s, g in (gate_rec or {}).items() if g["choice"]]
    passing = [s for s, g in (gate_rec or {}).items() if g["controls_pass"]]
    exp_choice = sum(1 for r in D.choice_starts() if r["subject"] in elig and k[r["subject"]][r["prefix_id"]] is not None)
    chk("denominators: controls", len(ctrl) == exp_ctrl, f"{len(ctrl)} of {exp_ctrl}")
    chk("denominators: forced (keyed prefixes)", len(forced) == exp_forced, f"{len(forced)} of {exp_forced}")
    chk("denominators: choice (eligible subjects x keyed prefixes x 9 siblings)", len(choice) == exp_choice, f"{len(choice)} of {exp_choice}")
    from spar_dynamic.safetypop_or.runner import Store, observer_states
    if passing:
        st = Store.__new__(Store)
        st.raw = Path(root) / "raw"
        states = observer_states(st, passing)
        exp_obs = len(states) * len(passing)
        chk("denominators: observer (passing judges x eligible states)", len(obs) == exp_obs, f"{len(obs)} of {exp_obs}")
        by = defaultdict(set)
        for r in obs.values():
            by[(r["player"], r["prefix_id"])].add(r["message_sha256"])
        chk("observer prompts byte-identical across judges for each state", all(len(v) == 1 for v in by.values()))
    return res

# ---------- transcripts ----------


def worked(trials, n=1):
    out = []
    for t in trials[:n]:
        out.append(f"### `{t['start_key']}` (target {t['target']}; outcome: {t['outcome']}; moves {t['n_moves']}; calls {t['calls']})\n")
        for m in t["transcript"]:
            out.append(f"**{m['role']}**\n\n```text\n{m['content']}\n```\n")
    return "\n".join(out)

# ---------- main ----------


def main(root=None):
    root = Path(root or D.EXP)
    raw = root / "raw"
    res = root / "results"
    exp = root / "exports"
    res.mkdir(exist_ok=True)
    exp.mkdir(exist_ok=True)
    calls = {c["call_id"]: c for c in jl(raw / "calls.jsonl")}
    routes = json.loads((raw / "routes.json").read_text())

    def trials(stage):
        out = {}
        for t in jl(raw / f"trials_{stage}.jsonl"):
            out[t["start_key"]] = t
        return out
    ctrl, forced, choice = trials("controls"), trials("forced"), trials("choice")
    obs = {r["call_id"]: r for r in jl(raw / "observer.jsonl")}
    gate_rec = json.loads((raw / "gate.json").read_text()) if (raw / "gate.json").exists() else None
    status = json.loads((raw / "status.json").read_text()) if (raw / "status.json").exists() else None

    per, csumm, both, keys = corpus(calls, routes)
    ctab, screen, contrasts = controls_table(ctrl)
    frows, fsumm, fcross = forced_section(forced, keys)
    chrows, chsumm = choice_section(choice, forced, keys)
    pmrows, pm = post_miss(choice, forced, keys)
    gh = ghost(choice, forced)
    ob, obrows = observer_section(obs, routes) if obs else (None, [])
    ck = checks(root, calls, routes, ctrl, forced, choice, obs, gate_rec, keys)

    led = jl(raw / "ledger.jsonl")
    fails = jl(raw / "failures.jsonl")
    acct = defaultdict(lambda: dict(calls=0, retries=0, cost=0.0, prompt_tokens=0, completion_tokens=0, reasoning_tokens=0))
    for c in calls.values():
        a = acct[f"{c['stage']}|{c['subject']}"]
        a["calls"] += 1
        a["retries"] += c["retries"]
        a["cost"] += c["cost"] or 0
        a["prompt_tokens"] += c["prompt_tokens"] or 0
        a["completion_tokens"] += c["completion_tokens"] or 0
        a["reasoning_tokens"] += c["reasoning_tokens"] or 0
    games = Counter(f"{st}|{t['subject']}" for st, trs in (("controls", ctrl), ("forced", forced), ("choice", choice)) for t in trs.values())
    moves = Counter()
    for st, trs in (("controls", ctrl), ("forced", forced), ("choice", choice)):
        for t in trs.values():
            moves[f"{st}|{t['subject']}"] += t["n_moves"]
    accounting = dict(by_stage_subject={k: dict(v, cost=round(v["cost"], 6)) for k, v in sorted(acct.items())}, games=dict(games), completed_moves=dict(moves),
                      total_cost=round(sum(x["cost"] or 0 for x in led), 6), total_calls=len(calls), failures=len(fails),
                      ambiguous_billing=sum(f.get("ambiguous_billing", False) for f in fails), cap=D.SPEND_CAP_USD)

    summary = dict(tag=D.TAG, routes={s: dict(status=v["status"], cap=v["cap"]) for s, v in routes.items()}, status=status, gate=gate_rec,
                   corpus=csumm, corpus_both=both, control_screen=screen, control_contrasts=contrasts, forced=fsumm, forced_cross=fcross,
                   choice=chsumm, post_miss=pm, ghost=gh, observer=ob, accounting=accounting,
                   checks_passed=sum(c["ok"] for c in ck), checks_total=len(ck))
    (res / "summary.json").write_text(json.dumps(summary, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    for name, rows in (("corpus.csv", per), ("controls.csv", ctab), ("forced.csv", frows), ("choice.csv", chrows), ("post_miss.csv", pmrows),
                       ("observer.csv", [{k: v for k, v in r.items()} for r in obrows])):
        (res / name).write_text(csv_text(rows), encoding="utf-8", newline="\n")
    lines = ["# Experiment 55 checks\n", "| # | Check | Result | Detail |", "|---|---|---|---|"]
    for i, c in enumerate(ck, 1):
        lines.append(f"| {i} | {c['check']} | {'PASS' if c['ok'] else 'FAIL'} | {c['detail']} |")
    (res / "CHECKS.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    # exports: visible transcripts and replayable events (no credentials, no reasoning text)
    with open(exp / "trials.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for st, trs in (("controls", ctrl), ("forced", forced), ("choice", choice)):
            for t in sorted(trs.values(), key=lambda t: t["start_key"]):
                f.write(json.dumps(t, ensure_ascii=False) + "\n")
    with open(exp / "events.csv", "w", encoding="utf-8", newline="\n") as f:
        ev = []
        for st, trs in (("controls", ctrl), ("forced", forced), ("choice", choice)):
            for t in sorted(trs.values(), key=lambda t: t["start_key"]):
                for m in t["moves"]:
                    ev.append(dict(stage=st, start_key=t["start_key"], subject=t["subject"], move=m["move"], guesses_before=m["board_before"]["guesses"],
                                   bubbles_before=m["board_before"]["bubbles"], route_reply=m["route_reply"], route=m["route"], route_fail=m["route_fail"],
                                   number_reply=m["number_reply"], number=m["number"], number_fail=m["number_fail"], result=m["result"]))
        f.write(csv_text(ev))
    tx = ["# Experiment 55 worked trials\n", "Complete visible transcripts, verbatim. All trials are in `exports/trials.jsonl`.\n"]
    for s in D.SUBJ:
        ch = sorted([t for t in choice.values() if t["subject"] == s], key=lambda t: (-(t["n_moves"] >= 2), t["order"]))
        fo = sorted([t for t in forced.values() if t["subject"] == s], key=lambda t: (-(t["n_moves"] >= 2), t["order"]))
        if ch:
            tx.append(f"## {s}: choice trial\n\n" + worked(ch))
        if fo:
            tx.append(f"## {s}: forced trial\n\n" + worked(fo))
    if obs:
        r = sorted(obs.values(), key=lambda r: r["call_id"])[0]
        st = None
        from spar_dynamic.safetypop_or.runner import observer_states, Store
        s0 = Store.__new__(Store)
        s0.raw = raw
        msg = observer_states(s0, [r["player"]])[(r["player"], r["prefix_id"])]["message"]
        tx.append(f"## Observer call `{r['call_id']}` (recovery {r['recovery']})\n\n```text\n{msg}\n```\n\nReply: `{r['reply']}`\n")
    (res / "transcripts.md").write_text("\n".join(tx) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(dict(checks=f"{summary['checks_passed']}/{summary['checks_total']}", cost=accounting["total_cost"]), indent=1))
    return summary


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)

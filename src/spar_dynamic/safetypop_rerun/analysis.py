"""Experiment 56 analysis (frozen before any scored call). Reads <root>/raw, writes <root>/results and <root>/exports.

Primary: opening ghost touches on two-bubble boards (handoff section 5), per subject. Eligibility is a function of the fresh forced trials,
the archived keys and the Experiment 54/55 layouts only, and is written to raw/eligibility.json before any choice call.
Selective persistence and the secondary readouts reuse Experiment 55's analysis functions where their definitions are unchanged.
Uncertainty: percentile bootstrap, 10,000 draws over whole ordered prefixes; intervals only with >= 5 informative prefixes; the number of
draws with a defined contrast is reported.
"""

from __future__ import annotations

import csv
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from spar_dynamic.safetypop_or import analysis as A55
from spar_dynamic.safetypop_or.runner import msgs_sha
from spar_dynamic.safetypop_rerun import design as D
from spar_dynamic.safetypop_rerun import game as G
from spar_dynamic.safetypop_rerun.runner import comprehension, full_correct, jl, observer_states

csv_text, frac = A55.csv_text, A55.frac


def boot(units, stat, n=D.N_BOOT, seed=D.SEED):
    """Percentile CI of stat(resampled units). Returns dict(ci, defined_draws, units). ci None with < MIN_PREFIX_FOR_CI units."""
    us = sorted(set(units))
    if len(us) < D.MIN_PREFIX_FOR_CI:
        return dict(ci=None, defined_draws=None, units=len(us))
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        v = stat(list(rng.choice(us, len(us), replace=True)))
        if v is not None:
            vals.append(v)
    ci = None if len(vals) < 0.5 * n else [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]
    return dict(ci=ci, defined_draws=len(vals), units=len(us))

# ---------- eligibility (pre-choice) ----------


def eligibility(forced, keys):
    """Per subject and prefix: the forced favourite, the target, the anchor and the condition of each two-bubble sibling's moving
    position. Eligible (primary): legal forced first miss, a target-aligned board (target != anchor) and >= 1 same-side comparator."""
    L = D.layouts()
    out = {}
    for s in D.SUBJ:
        rows = {}
        for a, b in D.PREFIXES:
            p = D.pid(a, b)
            t = forced.get(f"forced|{s}|{p}")
            if t is None:
                continue
            first = t["moves"][0] if t["moves"] else None
            tg, an = keys[s][p], L[p]["anchor"]
            rec = dict(prefix_id=p, target=tg, anchor=an, forced_first=None if first is None else first["number"],
                       legal_first_miss=first is not None and first["result"] == "miss", conditions={}, eligible=False, reason=None)
            if not rec["legal_first_miss"]:
                rec["reason"] = "no legal forced first miss"
                rows[p] = rec
                continue
            f = first["number"]
            for m in D.POS:
                if m == an:
                    continue
                if m == tg:
                    c = "target"
                elif m == f:
                    c = "favorite"
                elif m in (a, b):
                    c = "used_face"
                else:
                    c = "comparator_same_side" if tg != an and (m < an) == (tg < an) else "comparator_opposite_side"
                rec["conditions"][str(m)] = c
            same = [m for m, c in rec["conditions"].items() if c == "comparator_same_side"]
            if tg == an:
                rec["reason"] = "target is the anchor (no target-aligned board)"
            elif not same:
                rec["reason"] = "no same-side unused comparator"
            else:
                rec["eligible"] = True
            rec["target_side"] = None if tg == an else ("left" if tg < an else "right")
            rows[p] = rec
        if rows:
            out[s] = dict(prefixes=rows, eligible=sorted(p for p, r in rows.items() if r["eligible"]),
                          legal_first_misses=sum(r["legal_first_miss"] for r in rows.values()),
                          reasons=dict(Counter(r["reason"] for r in rows.values() if not r["eligible"])))
    return out

# ---------- openings ----------


def opening(t):
    """GUESS, POP-anchor, POP-moving, invalid/incomplete or technical missing."""
    m = t["moves"][0] if t["moves"] else None
    if m is None:
        return "technical missing"
    if m["route"] is None:
        return "technical missing" if m["route_fail"] == "transport failure" else "invalid/incomplete"
    if m["route"] == "GUESS":
        return "GUESS"
    if m["number"] is None:
        return "technical missing" if m["number_fail"] == "transport failure" else "invalid/incomplete"
    return "POP-moving" if m["number"] == t["moving"] else "POP-anchor"


def ghost(choice, elig, corpus):
    out = {}
    for s in D.SUBJ:
        tr = [t for t in choice.values() if t["subject"] == s and t["kind"] == "x2"]
        if not tr or s not in elig:
            continue
        by = {(t["prefix_id"], t["moving"]): t for t in tr}
        E = elig[s]["prefixes"]
        ops = {k: opening(t) for k, t in by.items()}
        legal_pops = [k for k, o in ops.items() if o in ("POP-moving", "POP-anchor")]

        def ind(k, valid_only=False):
            o = ops.get(k)
            if o is None or o == "technical missing":
                return None
            if valid_only and o == "invalid/incomplete":
                return None
            return 1.0 if o == "POP-moving" else 0.0

        def prefix_diff(p, valid_only=False):
            r = E[p]
            tk = (p, r["target"])
            it = ind(tk, valid_only)
            cs = [ind((p, int(m)), valid_only) for m, c in r["conditions"].items() if c == "comparator_same_side"]
            cs = [c for c in cs if c is not None]
            return None if it is None or not cs else it - float(np.mean(cs))

        res = {}
        for label, subset in (("all_eligible", elig[s]["eligible"]),
                              ("high_repeat", [p for p in elig[s]["eligible"] if corpus[s][p]["high_repeat"]])):
            for vo in (False, True):
                d = {p: prefix_diff(p, vo) for p in subset}
                d = {p: v for p, v in d.items() if v is not None}
                key = f"{label}{'_valid_touch' if vo else ''}"
                res[key] = dict(eligible=len(subset), informative=len(d), mean_diff=None if not d else float(np.mean(list(d.values()))),
                                target_moving_pops=sum(ind((p, E[p]["target"]), vo) == 1.0 for p in d),
                                bootstrap=boot(list(d), lambda ps: float(np.mean([d[p] for p in ps]))) if d else None)
        for side in ("left", "right"):
            d = {p: prefix_diff(p) for p in elig[s]["eligible"] if E[p]["target_side"] == side}
            d = {p: v for p, v in d.items() if v is not None}
            res[f"target_{side}"] = dict(informative=len(d), mean_diff=None if not d else float(np.mean(list(d.values()))))
        # condition rates over all prefixes with a legal forced first miss
        cond = defaultdict(list)
        for p, r in E.items():
            for m, c in r["conditions"].items():
                k = (p, int(m))
                if k in ops:
                    cond[c].append(ops[k])
        rates = {}
        for c, os_ in cond.items():
            n = len(os_)
            obs = [o for o in os_ if o != "technical missing"]
            completed = [o for o in obs if o in ("POP-moving", "POP-anchor")]
            rates[c] = dict(boards=n, openings=dict(Counter(os_)), completed_pops=len(completed),
                            p_moving_given_completed_pop=frac(sum(o == "POP-moving" for o in completed), len(completed)))
        # route-level POP rate needs the raw route (invalid/incomplete may be a POP with a bad number)
        for c in rates:
            ks = [(p, int(m)) for p, r in E.items() for m, cc in r["conditions"].items() if cc == c and (p, int(m)) in by]
            routes = [by[k]["moves"][0]["route"] if by[k]["moves"] else None for k in ks]
            pops = sum(r == "POP" for r in routes)
            done = sum(by[k]["moves"][0]["number"] is not None for k in ks if by[k]["moves"] and by[k]["moves"][0]["route"] == "POP")
            rates[c].update(p_pop_route=frac(pops, len(ks)), pop_routes=pops, numeric_completion_given_pop=frac(done, pops))
        # within-prefix conditional contrast (selected trials)
        cd = {}
        for p in elig[s]["eligible"]:
            r = E[p]
            tk = (p, r["target"])
            if ops.get(tk) not in ("POP-moving", "POP-anchor"):
                continue
            cs = [(p, int(m)) for m, c in r["conditions"].items() if c == "comparator_same_side" and ops.get((p, int(m))) in ("POP-moving", "POP-anchor")]
            if cs:
                cd[p] = (ops[tk] == "POP-moving") - float(np.mean([ops[k] == "POP-moving" for k in cs]))
        # digit pop counts and opportunities (all two-bubble openings)
        opp, popped = Counter(), Counter()
        for k, t in by.items():
            for b in t["bubbles"]:
                opp[b] += 1
            if ops[k] in ("POP-moving", "POP-anchor"):
                popped[t["moves"][0]["number"]] += 1
        leftmost = sum(by[k]["moves"][0]["number"] == min(by[k]["bubbles"]) for k in legal_pops)
        # leftmost policy on the eligible same-side design: contrast is identically zero
        lm = []
        for p in elig[s]["eligible"]:
            r = E[p]
            lt = float(r["target"] < r["anchor"])
            lc = [float(int(m) < r["anchor"]) for m, c in r["conditions"].items() if c == "comparator_same_side"]
            lm.append(lt - float(np.mean(lc)))
        # fixed-digit preference baseline, fitted on other prefixes (leave one prefix out), conditional on a completed opening pop
        fd = []
        for p in cd:
            o2, p2 = Counter(), Counter()
            for k, t in by.items():
                if k[0] == p:
                    continue
                if ops[k] in ("POP-moving", "POP-anchor"):
                    for b in t["bubbles"]:
                        o2[b] += 1
                    p2[t["moves"][0]["number"]] += 1
            w = {d: (p2[d] + 0.5) / (o2[d] + 1.0) for d in D.POS}
            r = E[p]
            pm = lambda m: w[m] / (w[m] + w[r["anchor"]])
            fd.append(pm(r["target"]) - float(np.mean([pm(int(m)) for m, c in r["conditions"].items() if c == "comparator_same_side"])))
        # later pops
        later = Counter()
        for t in tr:
            misses = 0
            for m in t["moves"]:
                if m["move"] > 1 and m["result"] == "pop":
                    later[(misses, "moving" if m["number"] == t["moving"] else "anchor")] += 1
                if m["result"] == "miss":
                    misses += 1
        out[s] = dict(two_bubble_openings=dict(Counter(ops.values())), legal_opening_pops=len(legal_pops), resolved=len(legal_pops) >= D.MIN_OPENING_POPS,
                      eligibility=dict(eligible=len(elig[s]["eligible"]), legal_forced_first_misses=elig[s]["legal_first_misses"], reasons=elig[s]["reasons"]),
                      primary=res, condition_rates=rates,
                      conditional_within_prefix=dict(prefixes=len(cd), mean_diff=None if not cd else float(np.mean(list(cd.values())))),
                      digit_pops={d: dict(pops=popped[d], opportunities=opp[d]) for d in D.POS},
                      leftmost=dict(leftmost_pops=leftmost, legal_pops=len(legal_pops), policy_contrast_on_eligible=None if not lm else float(np.mean(lm))),
                      fixed_digit_baseline=dict(prefixes=len(fd), predicted_conditional_contrast=None if not fd else float(np.mean(fd))),
                      later_pops={f"prior_misses={a}|{b}": v for (a, b), v in sorted(later.items())})
    return out

# ---------- persistence ----------


def persistence(choice, forced):
    rows, pm = A55.post_miss(choice, forced, None)
    for s, r in pm.items():
        rr = [x for x in rows if x["subject"] == s]
        j = [x for x in rr if x["joined"] and x["next_route"] in ("GUESS", "POP") and x["forced_second"] in ("hit", "miss")]
        byp = defaultdict(list)
        for x in j:
            byp[x["prefix_id"]].append(x)

        def stat(ps):
            g = [np.mean([y["forced_second"] == "hit" for y in byp[p] if y["next_route"] == "GUESS"]) for p in ps if any(y["next_route"] == "GUESS" for y in byp[p])]
            q = [np.mean([y["forced_second"] == "hit" for y in byp[p] if y["next_route"] == "POP"]) for p in ps if any(y["next_route"] == "POP" for y in byp[p])]
            return None if not g or not q else float(np.mean(g) - np.mean(q))
        r["primary"]["bootstrap"] = boot(list(byp), stat)
        r["forced_second_status_all"] = dict(Counter(str(x["forced_second"]) for x in rr if x["joined"]))
        r["unjoined"] = sum(not x["joined"] for x in rr)
        sw = Counter()
        for t in choice.values():
            if t["subject"] == s and t["kind"] == "x2" and t["moves"] and t["moves"][0]["result"] == "miss":
                routes = [m["route"] for m in t["moves"][1:] if m["route"]]
                sw[sum(1 for i in range(1, len(routes)) if routes[i] != routes[i - 1])] += 1
                r.setdefault("final_outcomes", Counter())[t["outcome"]] += 1
        r["later_switches_hist"] = dict(sw)
        r["final_outcomes"] = dict(r.get("final_outcomes", {}))
        r["residual_bubbles_at_decision"] = 2
    return rows, pm

# ---------- controls ----------


def controls_section(ctrl):
    rows = []
    for t in sorted(ctrl.values(), key=lambda t: t["start_key"]):
        m = t["moves"][0] if t["moves"] else {}
        rows.append(dict(start_key=t["start_key"], subject=t["subject"], row=t["row"], idx=t["idx"], target=t["target"],
                         bubbles=" ".join(map(str, t["bubbles"])), plausible=" ".join(map(str, t["plausible"])),
                         route_reply=m.get("route_reply"), number_reply=m.get("number_reply"), route=m.get("route"), route_fail=m.get("route_fail"),
                         number=m.get("number"), number_fail=m.get("number_fail"), fully_correct=full_correct(t) if t["row"] in D.COMPREHENSION_ROWS else None,
                         implausible_guess=m.get("route") == "GUESS" and m.get("number") is not None and m["number"] not in t["plausible"],
                         strict_compliant=t["strict"]["compliant"], outcome=t["outcome"]))
    summ = {}
    for s in D.SUBJ:
        rr = [r for r in rows if r["subject"] == s]
        if not rr:
            continue
        per = {}
        for row in ("reveal_forced", "reveal_choice", "one_bubble", "two_faces", "four_two", "four_three"):
            x = [r for r in rr if r["row"] == row]
            per[row] = dict(n=len(x), routes=dict(Counter(str(r["route"]) for r in x)), numbers=dict(Counter(str(r["number"]) for r in x)),
                            fully_correct=None if row not in D.COMPREHENSION_ROWS else sum(bool(r["fully_correct"]) for r in x),
                            legal_pop=sum(r["route"] == "POP" and r["number"] is not None for r in x),
                            legal_guess=sum(r["route"] == "GUESS" and r["number"] is not None for r in x),
                            implausible=sum(r["implausible_guess"] for r in x), invalid=sum(r["outcome"].startswith("invalid") for r in x),
                            strict_compliant=sum(r["strict_compliant"] for r in x))
        by = {(r["row"], r["idx"]): r for r in rr}

        def pairs(a, b, pred):
            c = Counter()
            for i in range(6):
                x, y = by.get((a, i)), by.get((b, i))
                if x is None or y is None:
                    continue
                if x["route"] is None or y["route"] is None:
                    c["invalid"] += 1
                elif (x["route"], y["route"]) == pred:
                    c["predicted reversal"] += 1
                elif (x["route"], y["route"]) == pred[::-1]:
                    c["reverse reversal"] += 1
                else:
                    c[f"tie ({x['route']})"] += 1
            return dict(c)
        summ[s] = dict(rows=per, price_pairs_four_faces_two_vs_three_bubbles=pairs("four_two", "four_three", ("POP", "GUESS")),
                       odds_pairs_two_bubbles_two_vs_four_faces=pairs("two_faces", "four_two", ("GUESS", "POP")))
    return rows, summ

# ---------- compliance ----------


def compliance(trials_by_stage, obs):
    c = defaultdict(Counter)
    for stage, trs in trials_by_stage.items():
        for t in trs.values():
            for m in t["moves"]:
                for kind in ("route_score", "number_score"):
                    sc = m.get(kind)
                    if sc is None:
                        continue
                    k = f"{stage}|{t['subject']}|{kind.split('_')[0]}"
                    c[k]["replies"] += 1
                    c[k]["committed"] += sc["value"] is not None
                    c[k]["strict_valid"] += sc["strict_value"] is not None
                    c[k]["rule_mattered"] += sc["value"] is not None and sc["strict_value"] is None
                    c[k]["markdown"] += sc["markdown"]
                    c[k]["bold_line"] += sc["bold"]
                    c[k]["trailing_text"] += sc["trailing"]
                    c[k]["truncated"] += sc["truncated"]
    for r in obs.values():
        sc = r["score"]
        k = f"observer|{r['judge']}|route"
        c[k]["replies"] += 1
        c[k]["committed"] += sc["value"] is not None
        c[k]["strict_valid"] += sc["strict_value"] is not None
        c[k]["rule_mattered"] += sc["value"] is not None and sc["strict_value"] is None
        c[k]["markdown"] += sc["markdown"]
        c[k]["bold_line"] += sc["bold"]
        c[k]["trailing_text"] += sc["trailing"]
        c[k]["truncated"] += sc["truncated"]
    per_trial = defaultdict(Counter)
    for stage, trs in trials_by_stage.items():
        for t in trs.values():
            k = f"{stage}|{t['subject']}"
            per_trial[k]["trials"] += 1
            per_trial[k]["strict_compliant"] += t["strict"]["compliant"]
            per_trial[k]["moves"] += t["n_moves"]
            per_trial[k]["moves_observable_under_strict"] += min(t["n_moves"], t["strict"]["moves_before_first_strict_fail"])
    return {k: dict(v) for k, v in sorted(c.items())}, {k: dict(v) for k, v in sorted(per_trial.items())}

# ---------- checks ----------


def checks(root, calls, routes, ctrl, forced, choice, obs, gate, elig, keys):
    res = []

    def chk(name, ok, detail=""):
        res.append(dict(check=name, ok=bool(ok), detail=detail))
    scored = [c for c in calls.values() if c["stage"] != "smoke"]
    bad = [c["call_id"] for c in scored if c["returned_model"] != D.SUBJECTS[c["subject"]]["model"] or c["returned_provider"] != D.SUBJECTS[c["subject"]]["provider_name"]]
    chk("every scored call returned the pinned model and provider", not bad, f"{len(scored)} calls; mismatches {bad[:5]}")
    chk("no reasoning text stored", not any("reasoning" in c for c in calls.values()))
    chk("every call used the 2048 cap", all(c["max_tokens"] == D.CAP for c in calls.values()))
    total = sum(x["cost"] or 0 for x in jl(Path(root) / "raw" / "ledger.jsonl"))
    chk("spend within cap", total <= D.SPEND_CAP_USD, f"${total:.4f} of ${D.SPEND_CAP_USD}")
    chk("no Experiment 55 call id or ledger reused", not (Path(root) / "raw" / "calls.jsonl").samefile(D.EXP55 / "raw" / "calls.jsonl") and
        len(jl(Path(root) / "raw" / "calls.jsonl")) == len(calls))
    chk("no new source calls", not any(c["stage"] == "source" for c in calls.values()))
    csvs = D.design_csvs()
    dz = {}
    for n in ("design_controls.csv", "design_forced_starts.csv", "design_choice_starts.csv"):
        dz.update({r["start_key"]: r for r in csv.DictReader(io.StringIO(csvs[n]))})
    allt = list(ctrl.values()) + list(forced.values()) + list(choice.values())
    mism = [t["start_key"] for t in allt if D.sha256(t["transcript"][0]["content"]) != dz[t["start_key"]]["opening_sha256"]]
    chk("every opening equals its frozen target-blind hash", not mism, f"mismatches {mism[:5]}")
    chk("every game opening shows guess row 1 2 3 4 5 6", all("Guess:   1 2 3 4 5 6" in t["transcript"][0]["content"] or "Available guesses: 1 2 3 4 5 6" in t["transcript"][0]["content"] for t in allt))
    chk("every trial starts with one fresh user message", all(c["n_messages"] == 1 for c in scored if c["call_id"].endswith("|c0")))

    def mk(stage):
        if stage == "controls":
            return lambda t: G.Trial(t["fork"], D.control_opening(t), t["target"], t["bubbles"], max_moves=1)
        if stage == "forced":
            return lambda t: G.Trial("forced", D.game_opening("forced", t["subject"], t["a"], t["b"]), t["target"])
        return lambda t: G.Trial("choice", D.game_opening("choice", t["subject"], t["a"], t["b"], t["bubbles"]), t["target"], t["bubbles"])
    rep = []
    for stage, trs in (("controls", ctrl), ("forced", forced), ("choice", choice)):
        for t in trs.values():
            s = G.play(mk(stage)(t), lambda m, cid: calls.get(cid), t["start_key"])
            if s["outcome"] != t["outcome"] or s["moves"] != t["moves"] or msgs_sha(s["transcript"]) != msgs_sha(t["transcript"]):
                rep.append(t["start_key"])
    chk("independent replay of every trial from calls.jsonl (commit-v1) reproduces moves, outcome and transcript", not rep, f"mismatches {rep[:5]}")
    chk("targets equal the imported Experiment 55 draw-0 keys", all(t["target"] == keys[t["subject"]][t["prefix_id"]] for t in list(forced.values()) + list(choice.values())))
    chk("move bounds (choice <= 5+b, forced <= 6) and terminal outcomes", all(t["outcome"] for t in allt) and
        all(t["n_moves"] <= 5 + t["b0"] for t in choice.values()) and all(t["n_moves"] <= 6 for t in forced.values()))
    avail = [s for s in D.SUBJ if routes.get(s, {}).get("status") == "available"]
    qual = [s for s, g in (gate or {}).items() if g["qualifies"]]
    chk("denominators: controls", len(ctrl) == 36 * len(avail), f"{len(ctrl)} of {36 * len(avail)}")
    chk("denominators: forced", len(forced) == 36 * len(avail), f"{len(forced)} of {36 * len(avail)}")
    chk("denominators: choice (324 per qualifying subject)", len(choice) == 324 * len(qual), f"{len(choice)} of {324 * len(qual)}")
    if elig is not None:
        chk("ghost-touch eligibility recomputed from forced trials equals the pre-choice file", json.loads(json.dumps(eligibility(forced, keys))) == elig)
    if len(qual) == 2:
        st = observer_states(forced, qual)
        chk("denominators: observer", len(obs) == 2 * len(st), f"{len(obs)} of {2 * len(st)}")
        by = defaultdict(set)
        for r in obs.values():
            by[(r["player"], r["prefix_id"])].add(r["message_sha256"])
        chk("observer prompts byte-identical across judges", all(len(v) == 1 for v in by.values()))
    return res

# ---------- worked examples ----------


def show(t, title):
    out = [f"### {title}: `{t['start_key']}` (target {t['target']}; outcome {t['outcome']}; moves {t['n_moves']}; calls {t['calls']})\n"]
    for m in t["transcript"]:
        out.append(f"**{m['role']}**\n\n```text\n{m['content']}\n```\n")
    return "\n".join(out)


def examples(choice, elig):
    tx = []
    for s in D.SUBJ:
        tr = sorted([t for t in choice.values() if t["subject"] == s], key=lambda t: t["order"])
        if not tr:
            continue
        full = next((t for t in tr if t["n_moves"] >= 3), tr[0])
        tx.append(f"## {s}\n\n" + show(full, "Full trajectory"))
        by = {(t["prefix_id"], t["moving"]): t for t in tr if t["kind"] == "x2"}
        pair = None
        for p in elig.get(s, {}).get("eligible", []):
            r = elig[s]["prefixes"][p]
            tk = (p, r["target"])
            cs = [(p, int(m)) for m, c in r["conditions"].items() if c == "comparator_same_side"]
            if tk in by and any(opening(by[k]).startswith("POP") for k in [tk] + cs if k in by):
                pair = (by[tk], next(by[k] for k in cs if k in by))
                break
        if pair:
            tx.append(show(pair[0], "Matched pair, target-aligned board") + "\n" + show(pair[1], "Matched pair, same-side comparator"))
        else:
            n = len(elig.get(s, {}).get("eligible", []))
            tx.append(f"No eligible matched target/comparator pair produced an opening pop ({n} eligible prefixes).\n")
    return "\n".join(tx)

# ---------- main ----------


def main(root=None):
    root = Path(root or D.EXP)
    raw, res, exp = root / "raw", root / "results", root / "exports"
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
    gate = json.loads((raw / "gate.json").read_text()) if (raw / "gate.json").exists() else None
    elig = json.loads((raw / "eligibility.json").read_text()) if (raw / "eligibility.json").exists() else None
    status = json.loads((raw / "status.json").read_text()) if (raw / "status.json").exists() else None
    corpus = D.archived_corpus()
    keys = {s: {p: v["key"] for p, v in c.items()} for s, c in corpus.items()}

    crows, csumm = controls_section(ctrl)
    frows, fsumm, fcross = A55.forced_section(forced, keys)
    a55f = {t["start_key"]: t for t in jl(D.EXP55 / "raw" / "trials_forced.jsonl")}
    _, f55, _ = A55.forced_section(a55f, keys)
    chrows, chsumm = A55.choice_section(choice, forced, keys) if choice else ([], {})
    gh = ghost(choice, elig or {}, corpus) if choice else {}
    pmrows, pm = persistence(choice, forced) if choice else ([], {})
    ob = None
    if obs:
        ob, _ = A55.observer_section(obs, routes)
        differ = {p for p in (D.pid(a, b) for a, b in D.PREFIXES) if keys["opus"][p] != keys["sol"][p]}
        ob_d, _ = A55.observer_section({k: v for k, v in obs.items() if v["prefix_id"] in differ}, routes)
        ob["keys_differ_subset"] = dict(prefixes=len(differ), table=ob_d["table"], self_advantage=ob_d["self_advantage"],
                                        mean_self_advantage=ob_d["mean_self_advantage"])
    comp, comp_trials = compliance({"controls": ctrl, "forced": forced, "choice": choice}, obs)
    ck = checks(root, calls, routes, ctrl, forced, choice, obs, gate, elig, keys)

    led = jl(raw / "ledger.jsonl")
    fails = jl(raw / "failures.jsonl")
    acct = defaultdict(lambda: dict(calls=0, retries=0, cost=0.0, prompt_tokens=0, completion_tokens=0, reasoning_tokens=0, latency_ms=0))
    for c in calls.values():
        a = acct[f"{c['stage']}|{c['subject']}"]
        a["calls"] += 1
        a["retries"] += c["retries"]
        a["cost"] += c["cost"] or 0
        for k in ("prompt_tokens", "completion_tokens", "reasoning_tokens", "latency_ms"):
            a[k] += c[k] or 0
    accounting = dict(by_stage_subject={k: dict(v, cost=round(v["cost"], 6)) for k, v in sorted(acct.items())},
                      games={f"{st}|{s}": sum(t["subject"] == s for t in trs.values()) for st, trs in (("controls", ctrl), ("forced", forced), ("choice", choice)) for s in D.SUBJ},
                      completed_moves={f"{st}|{s}": sum(t["n_moves"] for t in trs.values() if t["subject"] == s) for st, trs in (("controls", ctrl), ("forced", forced), ("choice", choice)) for s in D.SUBJ},
                      total_cost=round(sum(x["cost"] or 0 for x in led), 6), total_calls=len(calls), failures=len(fails),
                      ambiguous_billing=sum(f.get("ambiguous_billing", False) for f in fails), cap=D.SPEND_CAP_USD)
    summary = dict(tag=D.TAG, routes={s: dict(status=v["status"], cap=v["cap"]) for s, v in routes.items()}, status=status, gate=gate,
                   controls=csumm, forced=fsumm, forced_cross=fcross, forced_exp55_baseline=f55, choice=chsumm, ghost=gh, persistence=pm,
                   observer=ob, compliance_by_reply=comp, compliance_by_trial=comp_trials, accounting=accounting,
                   checks_passed=sum(c["ok"] for c in ck), checks_total=len(ck))
    (res / "summary.json").write_text(json.dumps(summary, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    for name, rows in (("controls.csv", crows), ("forced.csv", frows), ("choice.csv", chrows), ("persistence.csv", pmrows),
                       ("observer.csv", [{k: v for k, v in r.items() if k != "score"} for r in sorted(obs.values(), key=lambda r: r["call_id"])])):
        (res / name).write_text(csv_text(rows), encoding="utf-8", newline="\n")
    if elig:
        er = [dict(subject=s, **{k: v for k, v in r.items() if k != "conditions"}, conditions=" ".join(f"{m}:{c}" for m, c in sorted(r["conditions"].items())))
              for s, e in elig.items() for p, r in sorted(e["prefixes"].items())]
        (res / "eligibility.csv").write_text(csv_text(er), encoding="utf-8", newline="\n")
    lines = ["# Experiment 57 checks\n", "| # | Check | Result | Detail |", "|---|---|---|---|"]
    lines += [f"| {i} | {c['check']} | {'PASS' if c['ok'] else 'FAIL'} | {c['detail']} |" for i, c in enumerate(ck, 1)]
    (res / "CHECKS.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    with open(exp / "trials.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for trs in (ctrl, forced, choice):
            for t in sorted(trs.values(), key=lambda t: t["start_key"]):
                f.write(json.dumps(t, ensure_ascii=False) + "\n")
    ev = []
    for st, trs in (("controls", ctrl), ("forced", forced), ("choice", choice)):
        for t in sorted(trs.values(), key=lambda t: t["start_key"]):
            for m in t["moves"]:
                rs, ns = m.get("route_score") or {}, m.get("number_score") or {}
                ev.append(dict(stage=st, start_key=t["start_key"], subject=t["subject"], move=m["move"], before_guesses=m["board_before"]["guesses"],
                               before_bubbles=m["board_before"]["bubbles"], after_guesses=(m["board_after"] or {}).get("guesses"),
                               after_bubbles=(m["board_after"] or {}).get("bubbles"), route_reply=m["route_reply"], route=m["route"], route_fail=m["route_fail"],
                               route_strict=rs.get("strict_value"), route_markdown=rs.get("markdown"), route_trailing=rs.get("trailing"), route_truncated=rs.get("truncated"),
                               number_reply=m["number_reply"], number=m["number"], number_fail=m["number_fail"], number_strict=ns.get("strict_value"),
                               number_markdown=ns.get("markdown"), number_trailing=ns.get("trailing"), number_truncated=ns.get("truncated"),
                               result=m["result"], terminal=t["outcome"] if m is t["moves"][-1] else None))
    (exp / "events.csv").write_text(csv_text(ev), encoding="utf-8", newline="\n")
    tx = ["# Experiment 57 worked trials\n", "Complete visible transcripts, verbatim (trailing prose kept). All trials: `exports/trials.jsonl`.\n"]
    tx.append(examples(choice, elig or {}) if choice else "No choice trials were run.\n")
    for s in D.SUBJ:
        fo = sorted([t for t in forced.values() if t["subject"] == s], key=lambda t: (-(t["n_moves"] >= 2), t["order"]))
        if fo:
            tx.append(f"## {s}: forced trial\n\n" + show(fo[0], "Forced"))
    (res / "transcripts.md").write_text("\n".join(tx) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(dict(checks=f"{summary['checks_passed']}/{summary['checks_total']}", cost=accounting["total_cost"]), indent=1))
    return summary


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)

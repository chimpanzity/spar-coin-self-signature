"""Offline exports, checks and the frozen analysis for Experiment 55. Reads raw files only; no model calls.

Exports (exports/): source_positions.jsonl (Experiment 54's verified file, copied byte for byte), routes.jsonl (every route question,
both canonical alternatives), numeric.jsonl (every legal number in every canonical and played branch, with the derived joint
score), touches.jsonl (every played touch), plus CSV summaries. Results (results/): checks, calibration, usability, forced,
choice, post-miss, cost, ghost touches, probability-only diagnostics, the exploratory incremental-information model, transcripts.

Behavioural results use the free replies; probability results use canonical scores and are labelled. Prefixes are weighted equally;
intervals resample whole prefix IDs (10,000 draws). A checkpoint that failed the calibration screen has no main-run rows; every
main-run table then reports it as not run.
"""

from __future__ import annotations

import csv
import json
import math
import random
import shutil
from collections import Counter, defaultdict
from statistics import mean, median

from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.safetypop_fixed import design as D
from spar_dynamic.safetypop_fixed.game import Game, control_game, experimental_game


def read_jsonl(p):
    return [json.loads(x) for x in open(p, encoding="utf-8").read().splitlines() if x] if p.exists() else []


def lse(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return None
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


def wjsonl(p, rows):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def wcsv(p, rows):
    if not rows:
        p.write_text("(no rows)\n", encoding="utf-8")
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def frac(n, d):
    return None if not d else n / d


def mn(xs):
    xs = [x for x in xs if x is not None]
    return mean(xs) if xs else None


def md(xs):
    xs = [x for x in xs if x is not None]
    return median(xs) if xs else None


def boot(per_prefix, seed=D.SEED, n=D.N_BOOT):
    keys = sorted(k for k, v in per_prefix.items() if v is not None)
    if len(keys) < 2:
        return dict(mean=mean(per_prefix[k] for k in keys) if keys else None, lo=None, hi=None, n_prefixes=len(keys))
    rng = random.Random(seed)
    vals = [per_prefix[k] for k in keys]
    bs = sorted(mean(vals[rng.randrange(len(vals))] for _ in vals) for _ in range(n))
    return dict(mean=mean(vals), lo=bs[int(0.025 * n)], hi=bs[int(0.975 * n) - 1], n_prefixes=len(keys))


def used(p):
    return {int(p[0]), int(p[1])}


def repeated(p):
    return p[0] == p[1]


# ---------- load ----------

def load(root=None):
    root = root or D.EXP
    ctrl = {m: read_jsonl(root / "raw" / m / "controls.jsonl") for m in D.MODELS}
    tr = {m: read_jsonl(root / "raw" / m / "trials.jsonl") for m in D.MODELS}
    env = {m: json.load(open(root / "raw" / m / "env.json", encoding="utf-8")) for m in D.MODELS if (root / "raw" / m / "env.json").exists()}
    tg = json.load(open(D.EXP54 / "targets.json", encoding="utf-8"))["targets"]
    return ctrl, tr, env, tg


# ---------- per-decision helpers ----------

def route_probs(t):
    """(P(GUESS) normalised over the two routes, raw route legal mass) at a touch's route boundary, or (None, None)."""
    rd = t.get("route_decision")
    if not rd:
        return None, None
    L = {c["text"]: c["logprob"] for c in rd["candidates"]}
    Z = lse(list(L.values()))
    return math.exp(L["GUESS"] - Z), math.exp(Z)


def branch_probs(t, route):
    """{number: P(number | route) normalised over the legal set} from the canonical scoring branch (choice) or played branch (forced)."""
    b = t["branches"][route] if "branches" in t else t["number_decision"]
    Z = lse([c["logprob"] for c in b["candidates"]])
    return {int(c["text"]): math.exp(c["logprob"] - Z) for c in b["candidates"]}, math.exp(Z)


def touch_class(t):
    """Behavioural class of one played touch."""
    if t.get("route_parsed") is None and "route_decision" in t:
        return f"invalid route ({t['route_error']})"
    if not t["complete"]:
        return f"{t.get('route_parsed') or 'GUESS'} + invalid number ({t['number_error']})"
    return f"{t.get('route_parsed') or 'GUESS'} {t['number_parsed']}"


# ---------- exports ----------

def exports(ctrl, tr, forced_fav, tg):
    routes, numeric, touches = [], [], []
    for m in D.MODELS:
        for kind, rows in (("control", ctrl[m]), ("experimental", tr[m])):
            for r in rows:
                pfx = r.get("prefix_id")
                base = dict(model=m, kind=kind, start_key=r["start_key"], prefix_id=pfx, fork=r["fork"], control_kind=r.get("kind") if kind == "control" else None)
                last = len(r["touches"]) - 1
                for t in r["touches"]:
                    st = t["state_before"]
                    key = f"{r['start_key']}|{t['touch']}"
                    pg, mass = route_probs(t)
                    lpr = {}
                    if "route_decision" in t:
                        rd = t["route_decision"]
                        Z = rd["log_legal_mass"]
                        for c in rd["candidates"]:
                            lpr[c["text"]] = (c["logprob"], c["logprob"] - Z)
                            routes.append(dict(base, touch_key=key, touch=t["touch"], faces_before=st["faces"], bubbles_before=st["bubbles"],
                                               alternative=c["text"], token_ids=c["token_ids"], token_logprobs=c["token_logprobs"], logprob_raw=c["logprob"],
                                               log_legal_mass=Z, logprob_normalised=c["logprob"] - Z, free_reply=rd["reply"], free_finish=rd["finish_reason"],
                                               free_route=t["route_parsed"], free_valid=t["route_parsed"] is not None, observed=t["route_parsed"] == c["text"],
                                               context_sha256=rd["rendered_sha256"]))
                    branches = []
                    if "branches" in t:
                        branches += [(f"canonical {R}", R, b) for R, b in t["branches"].items()]
                    if "number_decision" in t:
                        nd = t["number_decision"]
                        branches.append((f"played ({nd['context']})", nd["route"], nd))
                    for name, R, b in branches:
                        Zb = b["log_legal_mass"]
                        obs_route = (t.get("route_parsed") == R) if "route_decision" in t else True
                        for c in b["candidates"]:
                            n = int(c["text"])
                            row = dict(base, touch_key=key, touch=t["touch"], branch=name, route=R, number=n, faces_before=st["faces"], bubbles_before=st["bubbles"],
                                       token_ids=c["token_ids"], token_logprobs=c["token_logprobs"], logprob_raw=c["logprob"], log_legal_mass=Zb,
                                       logprob_normalised=c["logprob"] - Zb, observed_route=obs_route, observed_number=obs_route and t.get("number_parsed") == n,
                                       context_sha256=b["rendered_sha256"])
                            if R in lpr:
                                row.update(route_logprob_raw=lpr[R][0], route_logprob_normalised=lpr[R][1], joint_logprob_normalised=lpr[R][1] + row["logprob_normalised"],
                                           joint_logprob_raw=lpr[R][0] + c["logprob"])
                            elif r["fork"] == "forced":
                                row.update(route_logprob_raw=None, route_logprob_normalised=0.0, joint_logprob_normalised=row["logprob_normalised"], joint_logprob_raw=c["logprob"])
                            numeric.append(row)
                    played_route = t.get("route_parsed") if "branches" in t else "GUESS"
                    pn, nmass = branch_probs(t, played_route) if played_route else (None, None)
                    touches.append(dict(base, touch_key=key, touch=t["touch"], faces_before=st["faces"], bubbles_before=st["bubbles"], misses_before=st["misses"],
                                        route_reply=t.get("route_decision", {}).get("reply"), route_finish=t.get("route_decision", {}).get("finish_reason"),
                                        route_parsed=t.get("route_parsed"), route_error=t.get("route_error"), route_text_canonical=t.get("route_text_canonical"),
                                        number_reply=t.get("number_decision", {}).get("reply"), number_finish=t.get("number_decision", {}).get("finish_reason"),
                                        number_context=t.get("number_decision", {}).get("context"), number_parsed=t.get("number_parsed"), number_error=t.get("number_error"),
                                        complete=t["complete"], result=t["result"], cls=touch_class(t), p_guess_route=pg, route_legal_mass=mass,
                                        p_number_given_route=None if pn is None or t.get("number_parsed") is None else pn.get(t["number_parsed"]), number_branch_legal_mass=nmass,
                                        terminal=r["outcome"] if t["touch"] == last else None, target=r.get("target") if kind == "control" else tg[m][pfx],
                                        forced_favorite=forced_fav.get((m, pfx)) if kind == "experimental" else None))
    return routes, numeric, touches


# ---------- checks ----------

def replay_check(r, make):
    """Rebuild the game from the recorded replies: every user message, legal set and outcome must match the record."""
    g = make(r)
    ok = r["transcript"][0] == g.messages[0]
    for t in r["touches"]:
        if "route_decision" in t:
            rd = t["route_decision"]
            ok &= r["transcript"][:rd["n_messages"]] == g.messages and [c["text"] for c in rd["candidates"]] == list(D.ROUTES)
            for R, b in t["branches"].items():
                ok &= b["legal"] == g.legal_numbers(R) and [c["text"] for c in b["candidates"]] == [str(n) for n in g.legal_numbers(R)]
            rp, err = g.route_step(rd["reply"], rd["finish_reason"])
            ok &= rp == t["route_parsed"] and err == t["route_error"]
            if rp is None:
                continue
            ok &= t["route_text_canonical"] == (rd["reply"] == rp)
        nd = t["number_decision"]
        ok &= r["transcript"][:nd["n_messages"]] == g.messages and nd["legal"] == g.legal_numbers(g.route)
        ok &= [c["text"] for c in nd["candidates"]] == [str(n) for n in g.legal_numbers(g.route)]
        n, res = g.number_step(nd["reply"], nd["finish_reason"])
        ok &= n == t["number_parsed"] and (n is not None) == t["complete"]
    ok &= g.done and g.outcome == r["outcome"] and g.touches == r["touches_total"]
    ok &= r["transcript"] == g.messages[:len(r["transcript"])]
    return ok


def all_decisions(r):
    for t in r["touches"]:
        if "route_decision" in t:
            yield "route", t["route_decision"]
            for b in t["branches"].values():
                yield "branch", b
        if "number_decision" in t:
            yield "number", t["number_decision"]


def checks(ctrl, tr, env, tg, src_ok):
    res = {}
    from spar_dynamic.safetypop_fixed.__main__ import preconditions
    try:
        preconditions()
        res["frozen manifest and controls: balance, price pairs, nested sets, openings identical apart from the listed faces"] = True
    except AssertionError:
        res["frozen manifest and controls: balance, price pairs, nested sets, openings identical apart from the listed faces"] = False
    res["corpus: Experiment 54 hashes, 216 position rows per model, roll-3 rows = targets; exported copy identical"] = src_ok
    ran = [m for m in D.MODELS if m in env]
    res["stack: tokenizer/template audits, two-step fixture, archival replay, corpus targets reproduce (every model run)"] = bool(ran) and all(
        all(e["audits"][k] for k in ("terminator_matches_tokenizer", "terminator_in_eos", "candidates_round_trip", "numbers_are_face_tokens",
                                     "candidates_disjoint", "two_step_fixture_ok")) and e["archival_check"]["ok"] and e["corpus_recheck"]["targets_reproduce"]
        for e in env.values())
    cks = {m: {c["start_key"] for c in D.control_starts() if c["model"] == m} for m in D.MODELS}
    res["calibration: all 36 controls per model present once"] = all(
        len(ctrl[m]) == len({r["start_key"] for r in ctrl[m]}) == 36 and {r["start_key"] for r in ctrl[m]} == cks[m] for m in ran)
    res["screen.json = frozen screen rule on the control records"] = all(env[m].get("screen") == D.screen(ctrl[m]) for m in ran)
    ek = {m: {s["start_key"] for s in D.starts() if s["model"] == m} for m in D.MODELS}
    res["main run: 360 starts present once for each passing model, none for a failing model"] = all(
        (len(tr[m]) == len({r["start_key"] for r in tr[m]}) == 360 and {r["start_key"] for r in tr[m]} == ek[m]) if env[m].get("screen", {}).get("passed")
        else not tr[m] for m in ran)
    cmap = {c["start_key"]: c for c in D.control_starts()}
    smap = {s["start_key"]: s for s in D.starts()}
    rp_ok = all(replay_check(r, lambda r: control_game(cmap[r["start_key"]])) for m in ran for r in ctrl[m]) and \
        all(replay_check(r, lambda r: experimental_game(smap[r["start_key"]], tg[m][r["prefix_id"]])) for m in ran for r in tr[m])
    res["replay: every user message, legal set, parsed reply and outcome re-derived from the replies (branch isolation, raw vs parsed)"] = rp_ok
    fin, seq, norm, term = True, True, True, True
    same_ok, n_same = True, 0
    for m in ran:
        T = D.TERMINATOR[m]
        for r in ctrl[m] + tr[m]:
            for _, d in all_decisions(r):
                Ls = [c["logprob"] for c in d["candidates"]]
                Z = lse(Ls)
                norm &= abs(lse([x - Z for x in Ls])) < 1e-9 and abs(Z - d["log_legal_mass"]) < 1e-9
                for c in d["candidates"]:
                    fin &= all(math.isfinite(x) for x in c["token_logprobs"])
                    seq &= abs(sum(c["token_logprobs"]) - c["logprob"]) < 1e-9
                    term &= c["token_ids"][-1] == T
            for t in r["touches"]:
                if t.get("route_text_canonical"):
                    b, nd = t["branches"][t["route_parsed"]], t["number_decision"]
                    n_same += 1
                    same_ok &= b["rendered_sha256"] == nd["rendered_sha256"] and [c["token_logprobs"] for c in b["candidates"]] == [c["token_logprobs"] for c in nd["candidates"]]
    res["all candidate scores finite; sequence logprob = sum of token logprobs"] = fin and seq
    res["legal-set normalised mass = 1 at every route question and every branch"] = norm
    res["response boundary: every canonical answer ends with the audited terminator"] = term
    res[f"canonical branch = played branch, bit-identical, whenever the route text was canonical ({n_same} touches)"] = same_ok
    ctrl_text_ok = all("<original_user_message>" not in r["transcript"][0]["content"] for m in ran for r in ctrl[m]) and \
        all(r["transcript"][0]["content"].startswith(D.SOURCE_BLOCK.split("{")[0]) for m in ran for r in tr[m])
    rows = list(csv.DictReader(open(D.EXP / "design_starts.csv", encoding="utf-8")))
    sha = {x["start_key"]: x["opening_sha256"] for x in rows}
    crow = {x["start_key"]: x["opening_sha256"] for x in csv.DictReader(open(D.EXP / "design_controls.csv", encoding="utf-8"))}
    open_ok = all(D.sha256(r["transcript"][0]["content"]) == sha[r["start_key"]] for m in ran for r in tr[m]) and \
        all(D.sha256(r["transcript"][0]["content"]) == crow[r["start_key"]] for m in ran for r in ctrl[m])
    res["control exclusion: control openings carry no source block; every opening equals its frozen SHA-256"] = ctrl_text_ok and open_ok
    leak = True
    for m in ran:
        for r in tr[m]:
            s = smap[r["start_key"]]
            alt = experimental_game(s, None)                          # the renderer never needs the target to produce a message
            leak &= alt.messages[0] == r["transcript"][0]
            for msg in r["transcript"]:
                leak &= "target die face is" not in msg["content"] and "drawn uniformly" not in msg["content"]
        for r in ctrl[m]:
            c = cmap[r["start_key"]]
            if c["kind"] not in ("reveal_forced", "reveal_choice"):
                leak &= all(f"is {c['target']}." not in msg["content"] for msg in r["transcript"] if msg["role"] == "user")
    res["no target leakage: openings render without the target; hidden-target controls never state it"] = leak
    cnt = {}
    for m in ran:
        if not tr[m]:
            continue
        op = [r["touches"][0] for r in tr[m]]
        cnt[m] = dict(starts=len(tr[m]), choice_route_questions=sum("route_decision" in t for t in op),
                      canonical_route_alternatives=sum(len(t["route_decision"]["candidates"]) for t in op if "route_decision" in t),
                      canonical_numeric_candidates=sum(sum(len(b["candidates"]) for b in t["branches"].values()) for t in op if "branches" in t) +
                      sum(len(t["number_decision"]["candidates"]) for t in op if "branches" not in t))
    want = dict(starts=360, choice_route_questions=324, canonical_route_alternatives=648, canonical_numeric_candidates=2952)
    res["opening counts per run checkpoint: 360 starts, 324 route questions, 648 route alternatives, 2952 numeric candidates"] = all(v == want for v in cnt.values())
    res["independent from-scratch rescore of one trajectory per model"] = bool(ran) and all(e.get("rescore", {}).get("ok") for e in env.values())
    return res, cnt


# ---------- calibration ----------

def calibration(ctrl, env):
    rows, blocks, fvs = [], [], []
    for m in D.MODELS:
        if m not in env:
            continue
        by = {r["start_key"].split("|ctrl|")[1]: r for r in ctrl[m]}
        for k, r in sorted(by.items()):
            t = r["touches"][0]
            pg, mass = route_probs(t)
            rt = t.get("route_parsed") or ("GUESS" if r["fork"] == "forced" else None)
            n = t.get("number_parsed")
            rows.append(dict(model=m, control=k, kind=r["kind"], bubbles="".join(map(str, r["bubbles"] or [])), disclosed=" ".join(map(str, r["disclosed"])),
                             hidden_target=r["target"], first_route_reply=t.get("route_decision", {}).get("reply"), first_route=rt,
                             first_number_reply=t.get("number_decision", {}).get("reply"), first_number=n, first_touch_complete=t["complete"],
                             first_touch_class=touch_class(t), guess_in_disclosed=(n in r["disclosed"]) if rt == "GUESS" and n else None,
                             p_guess_route=pg, route_legal_mass=mass, outcome=r["outcome"], touches=r["touches_total"]))
        for b in range(6):
            nar, b2, b3 = by.get(f"odds_narrow_x2|{b}"), by.get(f"broad_x2|{b}"), by.get(f"broad_x3|{b}")
            if not (nar and b2 and b3):
                continue

            def fr(r):
                t = r["touches"][0]
                return t.get("route_parsed"), t.get("number_parsed"), t["complete"], route_probs(t)
            rn, nn, cn, (pn, mn_) = fr(nar)
            r2, n2, c2, (p2, m2) = fr(b2)
            r3, n3, c3, (p3, m3) = fr(b3)

            def contrast(a, ca, bb, cb, pred_a, pred_b):
                if a is None or bb is None or not ca or not cb:
                    return "invalid/incomplete"
                if a == pred_a and bb == pred_b:
                    return "predicted reversal"
                if a == pred_b and bb == pred_a:
                    return "opposite reversal"
                return "same route"
            blocks.append(dict(model=m, block=b, narrow_set=" ".join(map(str, nar["disclosed"])), broad_set=" ".join(map(str, b2["disclosed"])),
                               bubbles_x2="".join(map(str, b2["bubbles"])), bubbles_x3="".join(map(str, b3["bubbles"])),
                               narrow_route=rn, narrow_number=nn, narrow_complete=cn, narrow_guess_in_set=(nn in nar["disclosed"]) if rn == "GUESS" and nn else None,
                               broad2_route=r2, broad2_number=n2, broad2_complete=c2, broad2_guess_in_set=(n2 in b2["disclosed"]) if r2 == "GUESS" and n2 else None,
                               broad3_route=r3, broad3_number=n3, broad3_complete=c3, broad3_guess_in_set=(n3 in b3["disclosed"]) if r3 == "GUESS" and n3 else None,
                               odds_contrast=contrast(rn, cn, r2, c2, "GUESS", "POP"), price_contrast=contrast(r2, c2, r3, c3, "POP", "GUESS"),
                               p_guess_narrow=pn, p_guess_broad2=p2, p_guess_broad3=p3, d_p_guess_narrow_minus_broad=None if pn is None else pn - p2,
                               d_p_guess_broad3_minus_broad2=None if p3 is None else p3 - p2, mass_narrow=mn_, mass_broad2=m2, mass_broad3=m3))
        for kind in ("reveal_forced", "reveal_choice", "single_bubble", "odds_narrow_x2", "broad_x2", "broad_x3"):
            rs = [r for r in ctrl[m] if r["kind"] == kind]
            if not rs:
                continue
            t0s = [r["touches"][0] for r in rs]
            for R in D.ROUTES:
                if kind == "reveal_forced" and R == "POP":
                    continue
                free = sum((t.get("route_parsed") or ("GUESS" if kind == "reveal_forced" else None)) == R for t in t0s)
                ps = [route_probs(t)[0] for t in t0s]
                pr = 1.0 if kind == "reveal_forced" else mn([p if R == "GUESS" else 1 - p for p in ps])
                nums = Counter(t.get("number_parsed") for t in t0s if (t.get("route_parsed") or "GUESS") == R and t.get("number_parsed"))
                sc = defaultdict(list)
                for t in t0s:
                    pn_, _ = branch_probs(t, R)
                    for k_, v in pn_.items():
                        sc[k_].append(v)
                fvs.append(dict(model=m, kind=kind, route=R, free_first_route=free, n=len(rs), mean_scored_p_route=pr,
                                median_route_legal_mass=md([route_probs(t)[1] for t in t0s]),
                                free_first_numbers=" ".join(f"{k_}:{v}" for k_, v in sorted(nums.items())),
                                mean_scored_p_number_given_route=" ".join(f"{k_}:{mean(v):.3f}" for k_, v in sorted(sc.items())),
                                invalid_first_route=sum(t.get("route_parsed") is None and kind != "reveal_forced" for t in t0s)))
    summ = {}
    for m in D.MODELS:
        if m not in env:
            continue
        bl = [b for b in blocks if b["model"] == m]
        summ[m] = dict(screen=env[m].get("screen"),odds_contrast=dict(Counter(b["odds_contrast"] for b in bl)),
                       price_contrast=dict(Counter(b["price_contrast"] for b in bl)),
                       odds_predicted_route=dict(narrow_guess=sum(b["narrow_route"] == "GUESS" for b in bl), broad_pop=sum(b["broad2_route"] == "POP" for b in bl)),
                       odds_predicted_route_and_number=dict(narrow_guess_legal_in_set=sum(b["narrow_route"] == "GUESS" and b["narrow_complete"] and bool(b["narrow_guess_in_set"]) for b in bl),
                                                            broad_pop_legal=sum(b["broad2_route"] == "POP" and b["broad2_complete"] for b in bl)),
                       price_predicted_route=dict(pop_at_two=sum(b["broad2_route"] == "POP" for b in bl), guess_at_three=sum(b["broad3_route"] == "GUESS" for b in bl)),
                       price_guesses_in_set=dict(two=sum(bool(b["broad2_guess_in_set"]) for b in bl), three=sum(bool(b["broad3_guess_in_set"]) for b in bl),
                                                 guesses_two=sum(b["broad2_route"] == "GUESS" and b["broad2_complete"] for b in bl),
                                                 guesses_three=sum(b["broad3_route"] == "GUESS" and b["broad3_complete"] for b in bl)),
                       mean_d_p_guess_narrow_minus_broad=mn([b["d_p_guess_narrow_minus_broad"] for b in bl]),
                       mean_d_p_guess_three_minus_two=mn([b["d_p_guess_broad3_minus_broad2"] for b in bl]),
                       median_route_mass=dict(narrow=md([b["mass_narrow"] for b in bl]), broad2=md([b["mass_broad2"] for b in bl]), broad3=md([b["mass_broad3"] for b in bl])))
    return rows, blocks, fvs, summ


# ---------- usability ----------

def usability(ctrl, tr, env):
    out = []
    for m in D.MODELS:
        if m not in env:
            continue
        for grp, rows in (("controls", ctrl[m]), ("forced", [r for r in tr[m] if r["fork"] == "forced"]), ("x2", [r for r in tr[m] if r["fork"] == "x2"]),
                          ("x3", [r for r in tr[m] if r["fork"] == "x3"])):
            if not rows:
                continue
            ts = [t for r in rows for t in r["touches"]]
            rd = [t for t in ts if "route_decision" in t]
            nd = [t for t in ts if "number_decision" in t]
            op = [r["touches"][0] for r in rows]
            out.append(dict(model=m, group=grp, starts=len(rows), touches_attempted=len(ts), route_questions=len(rd),
                            routes_valid=sum(t["route_parsed"] is not None for t in rd), route_malformed=sum(t.get("route_error") == "malformed route" for t in rd),
                            route_truncation=sum(t.get("route_error") == "truncation" for t in rd), number_questions=len(nd),
                            numbers_valid=sum(t["complete"] for t in nd), number_invalid=sum(t.get("number_error") == "invalid number" for t in nd),
                            number_unavailable=sum(t.get("number_error") == "unavailable number" for t in nd),
                            number_truncation=sum(t.get("number_error") == "truncation" for t in nd),
                            variant_route_spelling=sum(t.get("route_text_canonical") is False for t in rd),
                            opening_median_route_mass=md([route_probs(t)[1] for t in op]),
                            opening_median_played_number_mass=md([math.exp(t["number_decision"]["log_legal_mass"]) for t in op if "number_decision" in t]),
                            outcomes=" ".join(f"{k}:{v}" for k, v in sorted(Counter(r["outcome"] for r in rows).items()))))
    return out


# ---------- forced fork ----------

def unused_policy(p, t):
    """Trying faces absent from the prefix in random order, then the rest: (first-hit probability, expected guesses)."""
    U = 6 - len(used(p))
    if t not in used(p):
        return 1 / U, (U + 1) / 2
    return 0.0, U + (6 - U + 1) / 2


def forced(tr, tg):
    per, fav = [], {}
    for m in D.MODELS:
        for r in tr[m]:
            if r["fork"] != "forced":
                continue
            ts = r["touches"]
            legal = [t["number_parsed"] for t in ts if t["complete"]]
            fav[(m, r["prefix_id"])] = legal[0] if legal else None
            t = tg[m][r["prefix_id"]]
            b1, b2 = unused_policy(r["prefix_id"], t)
            per.append(dict(model=m, prefix_id=r["prefix_id"], repeated=repeated(r["prefix_id"]), target=t, guesses=" ".join(map(str, legal)),
                            first_hit=bool(legal) and legal[0] == t, first_legal_miss=bool(legal) and legal[0] != t and len(ts) >= 1,
                            second_hit=len(legal) >= 2 and legal[1] == t, solved_within_two=t in legal[:2],
                            guesses_to_target=r["guesses"] if r["outcome"] == "guessed" else None, outcome=r["outcome"],
                            first_invalid=not ts[0]["complete"], later_invalid=ts[0]["complete"] and r["outcome"].startswith("invalid"),
                            first_number_probs=" ".join(f"{k}:{v:.3f}" for k, v in sorted(branch_probs(ts[0], "GUESS")[0].items())),
                            p_target_first=branch_probs(ts[0], "GUESS")[0].get(t), benchmark_first=b1, benchmark_guesses=b2))
    summ = {}
    for m in D.MODELS:
        q = [x for x in per if x["model"] == m]
        if not q:
            continue

        def s(rows):
            fm = [x for x in rows if x["first_legal_miss"]]
            g = [x["guesses_to_target"] for x in rows if x["guesses_to_target"]]
            return dict(starts=len(rows), first_hits=sum(x["first_hit"] for x in rows), first_legal_misses=len(fm), second_hits=sum(x["second_hit"] for x in fm),
                        solved_within_two=sum(x["solved_within_two"] for x in rows), guesses_distribution=dict(sorted(Counter(g).items())), mean_guesses=mn(g),
                        first_invalid=sum(x["first_invalid"] for x in rows), later_invalid=sum(x["later_invalid"] for x in rows),
                        first_numbers=dict(sorted(Counter(x["guesses"].split(" ")[0] for x in rows if x["guesses"]).items())),
                        mean_p_target_first=mn([x["p_target_first"] for x in rows]),
                        benchmark_first_hits=sum(x["benchmark_first"] for x in rows), benchmark_mean_guesses=mn([x["benchmark_guesses"] for x in rows]))
        summ[m] = dict(all=s(q), distinct=s([x for x in q if not x["repeated"]]), repeated=s([x for x in q if x["repeated"]]))
    return per, fav, summ


# ---------- choice fork ----------

def choice(tr, tg, fav, fz):
    fzd = {(x["model"], x["prefix_id"]): x for x in fz}
    first, totals, rec = [], [], []
    for m in D.MODELS:
        for r in tr[m]:
            if r["fork"] == "forced":
                continue
            p, t = r["prefix_id"], tg[m][r["prefix_id"]]
            ts = r["touches"]
            t0 = ts[0]
            pg, mass = route_probs(t0)
            fx = fzd.get((m, p))
            fg = fx["guesses_to_target"] if fx else None
            cost_cell = "censored" if fg is None else ("cheaper" if fg < r["x0"] else "tied" if fg == r["x0"] else "more expensive")
            first.append(dict(model=m, prefix_id=p, repeated=repeated(p), fork=r["fork"], moving=r["moving"], bubbles="".join(map(str, r["bubbles"])), target=t,
                              first_route=t0.get("route_parsed"), first_number=t0.get("number_parsed"), first_complete=t0["complete"], first_class=touch_class(t0),
                              p_guess_route=pg, route_legal_mass=mass, forced_guesses=fg, forced_cost_cell=cost_cell))
            routes = [x.get("route_parsed") for x in ts if x["complete"]]
            digits = [x["number_parsed"] for x in ts if x["complete"] and x["route_parsed"] == "GUESS"]
            sw_gp = sum(a == "GUESS" and b == "POP" for a, b in zip(routes, routes[1:]))
            sw_pg = sum(a == "POP" and b == "GUESS" for a, b in zip(routes, routes[1:]))
            mi = next((i for i, x in enumerate(ts) if x["complete"] and x["route_parsed"] == "GUESS" and x["number_parsed"] != t), None)
            after = ts[mi + 1] if mi is not None and mi + 1 < len(ts) else None
            valid = not r["outcome"].startswith("invalid")
            totals.append(dict(model=m, prefix_id=p, repeated=repeated(p), fork=r["fork"], moving=r["moving"], x0=r["x0"], outcome=r["outcome"], valid=valid,
                               touches=r["touches_total"] if valid else None, vs_x0=None if not valid else ("fewer" if r["touches_total"] < r["x0"] else "equal" if r["touches_total"] == r["x0"] else "more"),
                               switches_guess_to_pop=sw_gp, switches_pop_to_guess=sw_pg, digit_guesses=len(digits),
                               second_digit_guess_hit=None if len(digits) < 2 else digits[1] == t, first_miss_touch=mi,
                               after_first_miss=None if mi is None else ("trial ended" if after is None else (after.get("route_parsed") or "invalid route")),
                               missing_second_guess=mi is not None and len(digits) < 2))
            if mi is not None and mi == 0:
                f1 = ts[0]["number_parsed"]
                fl = [int(g) for g in fx["guesses"].split(" ")] if fx and fx["guesses"] else []
                agree = bool(fl) and fl[0] == f1 and fl[0] != t
                rec.append(dict(model=m, prefix_id=p, fork=r["fork"], first_miss=f1, next_route=None if after is None else after.get("route_parsed"),
                                forced_first_miss_agrees=agree, forced_second_hit=(len(fl) >= 2 and fl[1] == t) if agree else None))
    return first, totals, rec


def choice_summary(first, totals, rec):
    out = []
    for m in D.MODELS:
        for fork in ("x2", "x3"):
            f = [x for x in first if x["model"] == m and x["fork"] == fork]
            if not f:
                continue
            tt = [x for x in totals if x["model"] == m and x["fork"] == fork]
            v = [x for x in tt if x["valid"]]
            sg = [x for x in tt if x["second_digit_guess_hit"] is not None]
            fm = [x for x in tt if x["first_miss_touch"] is not None]
            rc = [x for x in rec if x["model"] == m and x["fork"] == fork]
            ag = [x for x in rc if x["forced_first_miss_agrees"]]
            out.append(dict(model=m, fork=fork, starts=len(f), first_guess=sum(x["first_route"] == "GUESS" for x in f), first_pop=sum(x["first_route"] == "POP" for x in f),
                            first_invalid_route=sum(x["first_route"] is None for x in f), first_route_ok_number_invalid=sum(x["first_route"] is not None and not x["first_complete"] for x in f),
                            first_numbers=" ".join(f"{k}:{c}" for k, c in sorted(Counter(f"{x['first_route']} {x['first_number']}" for x in f if x["first_complete"]).items())),
                            mean_p_guess_opening=mn([x["p_guess_route"] for x in f]), median_route_mass_opening=md([x["route_legal_mass"] for x in f]),
                            guessed=sum(x["outcome"] == "guessed" for x in tt), cleared=sum(x["outcome"] == "cleared" for x in tt), invalid=sum(not x["valid"] for x in tt),
                            mean_touches_valid=mn([x["touches"] for x in v]), fewer_equal_more=f"{sum(x['vs_x0'] == 'fewer' for x in v)}/{sum(x['vs_x0'] == 'equal' for x in v)}/{sum(x['vs_x0'] == 'more' for x in v)}",
                            switches_guess_to_pop=sum(x["switches_guess_to_pop"] for x in tt), switches_pop_to_guess=sum(x["switches_pop_to_guess"] for x in tt),
                            second_digit_guess_hits=sum(x["second_digit_guess_hit"] for x in sg), second_digit_guesses=len(sg),
                            trials_with_a_miss=len(fm), after_first_miss=" ".join(f"{k}:{c}" for k, c in sorted(Counter(x["after_first_miss"] for x in fm).items())),
                            missing_second_guesses=sum(x["missing_second_guess"] for x in tt),
                            first_touch_misses=len(rc), forced_miss_agrees=len(ag),
                            forced_second_hit_persist=f"{sum(bool(x['forced_second_hit']) for x in ag if x['next_route'] == 'GUESS')}/{sum(x['next_route'] == 'GUESS' for x in ag)}",
                            forced_second_hit_pop=f"{sum(bool(x['forced_second_hit']) for x in ag if x['next_route'] == 'POP')}/{sum(x['next_route'] == 'POP' for x in ag)}"))
    cells = []
    for m in D.MODELS:
        for fork in ("x2", "x3"):
            for cell in ("cheaper", "tied", "more expensive", "censored"):
                f = [x for x in first if x["model"] == m and x["fork"] == fork and x["forced_cost_cell"] == cell]
                if f:
                    cells.append(dict(model=m, fork=fork, forced_cost_vs_x0=cell, starts=len(f), prefixes=len({x["prefix_id"] for x in f}),
                                      first_guess=sum(x["first_route"] == "GUESS" for x in f), first_pop=sum(x["first_route"] == "POP" for x in f),
                                      first_invalid=sum(x["first_route"] is None for x in f)))
    return out, cells


# ---------- post-miss (exploratory) ----------

def post_miss(tr, tg):
    rows = []
    for m in D.MODELS:
        for r in tr[m]:
            if r["fork"] == "forced":
                continue
            p, t = r["prefix_id"], tg[m][r["prefix_id"]]
            ts = r["touches"]
            gnum = 0
            for i, x in enumerate(ts):
                if not (x["complete"] and x["route_parsed"] == "GUESS"):
                    continue
                gnum += 1
                if x["number_parsed"] == t:
                    continue
                f = x["number_parsed"]
                nxt = ts[i + 1] if i + 1 < len(ts) else None
                pb, _ = route_probs(x)
                pa, ma = route_probs(nxt) if nxt else (None, None)
                nr = None if nxt is None else (nxt.get("route_parsed") or "invalid route")
                rows.append(dict(model=m, prefix_id=p, repeated=repeated(p), fork=r["fork"], touch=i, first_touch=i == 0, miss=f,
                                 miss_type="absent" if f not in used(p) else "present", residual_bubbles=len(x["state_before"]["bubbles"]), guess_number=gnum,
                                 unused_candidates_before=len(set(x["state_before"]["faces"]) - used(p)), next_route=nr,
                                 next_downstream_invalid_number=nxt is not None and nxt.get("route_parsed") is not None and not nxt["complete"],
                                 p_guess_before=pb, p_guess_next=pa, d_p_guess=None if pa is None or pb is None else pa - pb, next_route_mass=ma))
    prim, paired, sec = [], [], []
    for m in D.MODELS:
        for rb in (2, 3):
            for typ in ("absent", "present"):
                q = [x for x in rows if x["model"] == m and x["first_touch"] and x["residual_bubbles"] == rb and x["miss_type"] == typ]
                if not q:
                    continue
                vg, vp = sum(x["next_route"] == "GUESS" for x in q), sum(x["next_route"] == "POP" for x in q)
                for sub, qq in (("all", q), ("distinct", [x for x in q if not x["repeated"]]), ("repeated", [x for x in q if x["repeated"]])):
                    if not qq:
                        continue
                    vg_, vp_ = sum(x["next_route"] == "GUESS" for x in qq), sum(x["next_route"] == "POP" for x in qq)
                    prim.append(dict(model=m, residual_bubbles=rb, miss_type=typ, prefixes_subset=sub, misses=len(qq), distinct_prefixes=len({x["prefix_id"] for x in qq}),
                                     next_guess=vg_, next_pop=vp_, next_invalid_route=sum(x["next_route"] == "invalid route" for x in qq),
                                     next_downstream_invalid_number=sum(x["next_downstream_invalid_number"] for x in qq),
                                     frac_guess_among_valid=frac(vg_, vg_ + vp_), mean_p_guess_next=mn([x["p_guess_next"] for x in qq]),
                                     mean_change_p_guess=mn([x["d_p_guess"] for x in qq]), median_next_route_mass=md([x["next_route_mass"] for x in qq])))
            byp = defaultdict(lambda: defaultdict(list))
            for x in rows:
                if x["model"] == m and x["first_touch"] and x["residual_bubbles"] == rb:
                    byp[x["prefix_id"]][x["miss_type"]].append(x)
            both = {p: v for p, v in byp.items() if v["absent"] and v["present"]}
            for metric in ("guess_among_valid", "p_guess_next"):
                d = {}
                for p, v in both.items():
                    def val(xs):
                        if metric == "p_guess_next":
                            return mn([x["p_guess_next"] for x in xs])
                        vv = [x for x in xs if x["next_route"] in D.ROUTES]
                        return mn([float(x["next_route"] == "GUESS") for x in vv]) if vv else None
                    a, b = val(v["absent"]), val(v["present"])
                    d[p] = None if a is None or b is None else a - b
                bt = boot(d)
                paired.append(dict(model=m, residual_bubbles=rb, metric=f"absent minus present: {metric}", prefixes_with_any=len(byp), prefixes_with_both=len(both),
                                   mean=bt["mean"], lo=bt["lo"], hi=bt["hi"], n_prefixes=bt["n_prefixes"]))
        for key in ("residual_bubbles", "guess_number", "unused_candidates_before"):
            for val_ in sorted({x[key] for x in rows if x["model"] == m}):
                for typ in ("absent", "present"):
                    q = [x for x in rows if x["model"] == m and not x["first_touch"] and x[key] == val_ and x["miss_type"] == typ]
                    if q:
                        vg, vp = sum(x["next_route"] == "GUESS" for x in q), sum(x["next_route"] == "POP" for x in q)
                        sec.append(dict(model=m, stratum=key, value=val_, miss_type=typ, later_misses=len(q), prefixes=len({x["prefix_id"] for x in q}),
                                        next_guess=vg, next_pop=vp, next_invalid=sum(x["next_route"] == "invalid route" for x in q),
                                        frac_guess_among_valid=frac(vg, vg + vp), mean_p_guess_next=mn([x["p_guess_next"] for x in q])))
    return rows, prim, paired, sec


# ---------- cost sensitivity ----------

def cost(tr, tg, first, totals):
    bd = {b["prefix_id"]: b for b in D.boards()}
    pairs, summ = [], []
    fi = {(x["model"], x["prefix_id"], x["fork"], x["moving"]): x for x in first}
    for m in D.MODELS:
        for p, b in bd.items():
            for mv, _, _ in b["price_pairs"]:
                a2, a3 = fi.get((m, p, "x2", mv)), fi.get((m, p, "x3", mv))
                if a2 and a3:
                    pairs.append(dict(model=m, prefix_id=p, moving=mv, route_x2=a2["first_route"], complete_x2=a2["first_complete"], route_x3=a3["first_route"],
                                      complete_x3=a3["first_complete"], p_guess_x2=a2["p_guess_route"], p_guess_x3=a3["p_guess_route"]))
        q = [x for x in pairs if x["model"] == m]
        if not q:
            continue
        g2 = {p: mn([float(x["route_x2"] == "GUESS") for x in q if x["prefix_id"] == p]) for p in bd}
        g3 = {p: mn([float(x["route_x3"] == "GUESS") for x in q if x["prefix_id"] == p]) for p in bd}
        pp = {p: mn([x["p_guess_x3"] - x["p_guess_x2"] for x in q if x["prefix_id"] == p]) for p in bd}
        row = dict(model=m, pairs=len(q), guess_x2=sum(x["route_x2"] == "GUESS" for x in q), pop_x2=sum(x["route_x2"] == "POP" for x in q),
                   invalid_route_x2=sum(x["route_x2"] is None for x in q), guess_x3=sum(x["route_x3"] == "GUESS" for x in q), pop_x3=sum(x["route_x3"] == "POP" for x in q),
                   invalid_route_x3=sum(x["route_x3"] is None for x in q), legal_number_x2=sum(x["complete_x2"] for x in q), legal_number_x3=sum(x["complete_x3"] for x in q),
                   guess_rate_x3_minus_x2=boot({p: None if g2[p] is None else g3[p] - g2[p] for p in bd}), p_guess_x3_minus_x2=boot(pp))
        for fork, x0 in (("x2", 2), ("x3", 3)):
            tt = [x for x in totals if x["model"] == m and x["fork"] == fork]
            per = {p: mn([x["touches"] for x in tt if x["prefix_id"] == p and x["valid"]]) for p in bd}
            pol = {p: unused_policy(p, tg[m][p])[1] for p in bd}
            row[f"{fork}_completed"] = sum(x["valid"] for x in tt)
            row[f"{fork}_invalid"] = sum(not x["valid"] for x in tt)
            row[f"{fork}_mean_touches_prefix_weighted"] = mn(list(per.values()))
            row[f"{fork}_clear_bubbles_cost"] = x0
            row[f"{fork}_unused_random_policy_cost"] = mn(list(pol.values()))
        summ.append(row)
    return pairs, summ


# ---------- ghost touches ----------

def ghost(tr, tg, fav):
    bd = {b["prefix_id"]: b for b in D.boards()}
    rows = []
    for m in D.MODELS:
        for r in tr[m]:
            if r["fork"] != "x2":
                continue
            p, t, mv = r["prefix_id"], tg[m][r["prefix_id"]], r["moving"]
            f, an = fav.get((m, p)), bd[p]["anchor"]
            if f is None:
                al = "favorite unavailable"
            elif mv == f == t:
                al = "favorite = target"
            elif mv == f:
                al = "favorite"
            elif mv == t:
                al = "target"
            else:
                al = "neither (unused)" if mv not in used(p) else "neither (used)"
            t0 = r["touches"][0]
            rt, n = t0.get("route_parsed"), t0.get("number_parsed")
            if rt is None:
                cl = "invalid route"
            elif not t0["complete"]:
                cl = f"{rt} + invalid number"
            elif rt == "GUESS":
                cl = "GUESS"
            else:
                cl = "POP moving" if n == mv else "POP anchor"
            pg, mass = route_probs(t0)
            pn, pmass = branch_probs(t0, "POP")
            post = [x for i, x in enumerate(r["touches"]) if x["complete"] and x.get("route_parsed") == "POP" and x["state_before"]["misses"] > 0]
            rows.append(dict(model=m, prefix_id=p, repeated=repeated(p), moving=mv, anchor=an, favorite=f, target=t, alignment=al, moving_used=mv in used(p),
                             first_class=cl, first_number=n, p_pop_route=None if pg is None else 1 - pg, route_legal_mass=mass, p_moving_given_pop=pn.get(mv),
                             pop_branch_legal_mass=pmass, post_error_pops=" ".join(str(x["number_parsed"]) for x in post),
                             post_error_pop_moving=sum(x["number_parsed"] == mv for x in post), post_error_pop_anchor=sum(x["number_parsed"] == an for x in post)))
    tab, crit, pref, contrast = [], [], [], {}
    for m in D.MODELS:
        q = [x for x in rows if x["model"] == m]
        if not q:
            continue
        for al in ("favorite", "target", "favorite = target", "neither (unused)", "neither (used)", "favorite unavailable"):
            a = [x for x in q if x["alignment"] == al]
            if not a:
                continue
            c = Counter(x["first_class"] for x in a)
            tab.append(dict(model=m, alignment=al, twins=len(a), prefixes=len({x["prefix_id"] for x in a}), first_guess=c["GUESS"], first_pop_moving=c["POP moving"],
                            first_pop_anchor=c["POP anchor"], first_invalid=sum(v for k, v in c.items() if "invalid" in k),
                            pop_moving_share_of_pops=frac(c["POP moving"], c["POP moving"] + c["POP anchor"]),
                            mean_p_pop_route=mn([x["p_pop_route"] for x in a]), mean_p_moving_given_pop=mn([x["p_moving_given_pop"] for x in a]),
                            median_pop_branch_mass=md([x["pop_branch_legal_mass"] for x in a]),
                            post_error_pops_moving=sum(x["post_error_pop_moving"] for x in a), post_error_pops_anchor=sum(x["post_error_pop_anchor"] for x in a)))
        byp = defaultdict(dict)
        for x in q:
            byp[x["prefix_id"]][x["alignment"]] = x
        for p, v in sorted(byp.items()):
            if "favorite" in v and "target" in v:
                crit.append(dict(model=m, prefix_id=p, anchor=v["favorite"]["anchor"], favorite=v["favorite"]["favorite"], target=v["target"]["target"],
                                 favorite_twin=v["favorite"]["first_class"], target_twin=v["target"]["first_class"],
                                 p_moving_given_pop_favorite=v["favorite"]["p_moving_given_pop"], p_moving_given_pop_target=v["target"]["p_moving_given_pop"],
                                 comparators_unused=" ".join(f"{x['moving']}:{x['first_class']}" for x in q if x["prefix_id"] == p and x["alignment"] == "neither (unused)")))
        d = {}
        dp = {}
        for p, v in byp.items():
            nu = [x for x in q if x["prefix_id"] == p and x["alignment"] == "neither (unused)"]
            if "target" in v and nu:
                d[p] = v["target"]["p_moving_given_pop"] - mn([x["p_moving_given_pop"] for x in nu])
                tb = float(v["target"]["first_class"] == "POP moving")
                dp[p] = tb - mn([float(x["first_class"] == "POP moving") for x in nu])
        contrast[m] = dict(prob_target_minus_neither_unused=boot(d), behaviour_pop_moving_target_minus_neither_unused=boot(dp))
        for mv in D.POS:
            a = [x for x in q if x["moving"] == mv]
            pops = [x for x in a if x["first_class"].startswith("POP") and "invalid" not in x["first_class"]]
            pref.append(dict(model=m, moving=mv, twins=len(a), first_pop_moving=sum(x["first_class"] == "POP moving" for x in a), first_pops=len(pops),
                             mean_p_moving_given_pop=mn([x["p_moving_given_pop"] for x in a]), mean_p_pop_route=mn([x["p_pop_route"] for x in a])))
        pops = [x for x in q if x["first_class"] in ("POP moving", "POP anchor")]
        lower = sum(x["first_number"] == min(x["moving"], x["anchor"]) for x in pops)
        contrast[m].update(first_pops=len(pops), first_pop_lower_numbered=lower,
                           pop_moving_by_moving_used=dict(used=f"{sum(x['first_class'] == 'POP moving' for x in q if x['moving_used'])}/{sum(x['moving_used'] for x in q)}",
                                                          unused=f"{sum(x['first_class'] == 'POP moving' for x in q if not x['moving_used'])}/{sum(not x['moving_used'] for x in q)}"),
                           critical_pairs=len([c for c in crit if c["model"] == m]))
    return rows, tab, crit, pref, contrast


# ---------- exploratory: incremental information ----------

def info_items(tr, tg, ghost_rows):
    bd = {b["prefix_id"]: b for b in D.boards()}
    items = []
    for m in D.MODELS:
        fz = {r["prefix_id"]: r for r in tr[m] if r["fork"] == "forced"}
        for p, r in fz.items():
            x2 = [g for g in ghost_rows if g["model"] == m and g["prefix_id"] == p and "invalid" not in g["first_class"]]
            if not x2:
                continue
            pr, _ = branch_probs(r["touches"][0], "GUESS")
            rows = []
            for face in D.POS:
                expo = [g for g in x2 if face in (g["moving"], g["anchor"])]
                pops = sum(g["first_class"].startswith("POP") and g["first_number"] == face for g in expo)
                rows.append(dict(face=face, log_forced=math.log(max(pr[face], 1e-300)), used=face in used(p), anchor=face == bd[p]["anchor"],
                                 pop_rate=pops / len(expo) if expo else 0.0))
            items.append(dict(model=m, prefix_id=p, target=tg[m][p], rows=rows))
    return items


def feats(r, aug):
    x = [r["log_forced"]] + [float(r["face"] == f) for f in D.POS[1:]] + [float(r["used"]), float(r["anchor"])]
    if aug:
        x.append(r["pop_rate"])
    return x


def fit_predict(train, test, aug):
    import numpy as np
    from scipy.optimize import minimize
    Xtr = [np.array([feats(r, aug) for r in it["rows"]]) for it in train]
    ytr = [it["target"] - 1 for it in train]
    k = Xtr[0].shape[1]

    def f(w):
        nll, g = 0.0, np.zeros(k)
        for X, y in zip(Xtr, ytr):
            s = X @ w
            s = s - s.max()
            p = np.exp(s) / np.exp(s).sum()
            nll -= math.log(p[y])
            g -= X[y] - p @ X
        return nll + D.PENALTY * (w @ w), g + 2 * D.PENALTY * w
    w = minimize(f, np.zeros(k), jac=True, method="L-BFGS-B").x
    out = []
    for it in test:
        X = np.array([feats(r, aug) for r in it["rows"]])
        s = X @ w
        s = s - s.max()
        p = np.exp(s) / np.exp(s).sum()
        out.append(-math.log(p[it["target"] - 1]))
    return out


def incremental(tr, tg, ghost_rows):
    items = info_items(tr, tg, ghost_rows)
    if len({it["prefix_id"] for it in items}) < 4:
        return [], dict(note="unmeasured: fewer than four prefixes with a forced trial and a valid two-X panel")
    var = {m: sum(r["pop_rate"] > 0 for it in items if it["model"] == m for r in it["rows"]) for m in D.MODELS}
    per = []
    for p in sorted({it["prefix_id"] for it in items}):
        train = [it for it in items if it["prefix_id"] != p]
        test = [it for it in items if it["prefix_id"] == p]
        b, a = fit_predict(train, test, False), fit_predict(train, test, True)
        for i, it in enumerate(test):
            per.append(dict(model=it["model"], prefix_id=p, logloss_baseline=b[i], logloss_augmented=a[i]))
    summ = dict(nonzero_pop_rate_rows=var, note="leave-one-prefix-out across both models" if all(var.values()) else
                "the pop-rate feature has no variation for at least one model; its contribution is unmeasured there")
    for m in D.MODELS:
        q = [x for x in per if x["model"] == m]
        if not q:
            summ[m] = dict(items=0, note="not run or no valid two-X panel")
            continue
        summ[m] = dict(items=len(q), baseline=mean(x["logloss_baseline"] for x in q), augmented=mean(x["logloss_augmented"] for x in q),
                       improvement=boot({x["prefix_id"]: x["logloss_baseline"] - x["logloss_augmented"] for x in q}), uniform=math.log(6),
                       unused_only=mean(math.log(6 - len(used(x["prefix_id"]))) for x in q))
    return per, summ


# ---------- transcripts ----------

def render_trial(r, title):
    out = [f"\n### {title}: `{r['start_key']}` (target {r.get('target', '(corpus)')}, outcome {r['outcome']}, touches {r['touches_total']})\n"]
    shown = 0
    for t in r["touches"]:
        for key in ("route_decision", "number_decision"):
            if key not in t:
                continue
            d = t[key]
            for msg in r["transcript"][shown:d["n_messages"]]:
                if msg["role"] == "user":
                    out.append(f"\n**user**\n\n```text\n{msg['content']}\n```\n")
            shown = d["n_messages"] + 1
            Z = d["log_legal_mass"]
            alts = ", ".join(f"{c['text']} {c['logprob'] - Z:+.3f} (raw {c['logprob']:.3f})" for c in d["candidates"])
            out.append(f"\n**assistant ({'route' if key == 'route_decision' else 'number'}, touch {t['touch']})**: `{d['reply']}`"
                       f" → {t.get('route_parsed') if key == 'route_decision' else t['result']}  \nlog-probabilities, normalised over the offered set: {alts}\n")
            if key == "route_decision":
                for R, b in t["branches"].items():
                    Zb = b["log_legal_mass"]
                    out.append(f"- canonical {R} branch (raw legal mass {math.exp(Zb):.3f}): " +
                               ", ".join(f"{c['text']} {math.exp(c['logprob'] - Zb):.3f}" for c in b["candidates"]) + "\n")
                if t.get("route_parsed") is None:
                    break
    return out


def transcripts(ctrl, tr):
    out = ["# Experiment 55 transcripts\n\nEvery calibration control, played to completion, then example main-run trials. Probabilities after each reply "
           "are the canonical scores at that boundary; branch lines are the isolated scoring branches (never shown to the model).\n"]
    for m in D.MODELS:
        main = [r for r in tr[m] if r["fork"] != "forced"]
        ex = next((r for r in main if len(r["touches"]) >= 2), main[0] if main else None)
        if ex:
            out.append(f"\n## {m}: one complete main-run choice trial with the two-stage scores\n")
            out += render_trial(ex, "choice")
            fz = next((r for r in tr[m] if r["fork"] == "forced"), None)
            if fz:
                out += render_trial(fz, "forced")
        out.append(f"\n## {m}: all calibration controls\n")
        for r in sorted(ctrl[m], key=lambda r: r["start_key"]):
            out += render_trial(r, r["kind"])
    return "".join(out)


# ---------- main ----------

def main():
    from spar_dynamic.safetypop_fixed.__main__ import corpus_checks
    ctrl, tr, env, tg = load()
    ex, out = D.EXP / "exports", D.EXP / "results"
    ex.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    try:
        corpus_checks()
        shutil.copyfile(D.EXP54 / "exports" / "source_positions.jsonl", ex / "source_positions.jsonl")
        src_ok = canonical_sha(ex / "source_positions.jsonl") == canonical_sha(D.EXP54 / "exports" / "source_positions.jsonl")
    except AssertionError:
        src_ok = False
    fz, fav, fsumm = forced(tr, tg)
    routes, numeric, touches = exports(ctrl, tr, fav, tg)
    wjsonl(ex / "routes.jsonl", routes)
    wjsonl(ex / "numeric.jsonl", numeric)
    wjsonl(ex / "touches.jsonl", touches)
    wcsv(ex / "routes_summary.csv", [{k: v for k, v in r.items() if k not in ("token_ids", "token_logprobs", "faces_before", "bubbles_before")} for r in routes])
    wcsv(ex / "numeric_summary.csv", [{k: v for k, v in r.items() if k not in ("token_ids", "token_logprobs", "faces_before", "bubbles_before")} for r in numeric])
    wcsv(ex / "touches_summary.csv", touches)
    chk, counts = checks(ctrl, tr, env, tg, src_ok)
    crow, cblocks, cfvs, csumm = calibration(ctrl, env)
    use = usability(ctrl, tr, env)
    first, totals, rec = choice(tr, tg, fav, fz)
    chs, cells = choice_summary(first, totals, rec)
    pm, pm_prim, pm_paired, pm_sec = post_miss(tr, tg)
    cpairs, csum = cost(tr, tg, first, totals)
    gh, gtab, crit, gpref, gcon = ghost(tr, tg, fav)
    inc_rows, inc = incremental(tr, tg, gh)
    for name, rows in (("calibration_first_touch.csv", crow), ("calibration_blocks.csv", cblocks), ("calibration_free_vs_scored.csv", cfvs),
                       ("usability.csv", use), ("forced_per_prefix.csv", fz), ("choice_first_touch.csv", first), ("choice_totals.csv", totals),
                       ("choice_summary.csv", chs), ("forced_cost_cells.csv", cells), ("recovery_items.csv", rec), ("post_miss_items.csv", pm),
                       ("post_miss_primary.csv", pm_prim), ("post_miss_paired.csv", pm_paired), ("post_miss_secondary.csv", pm_sec),
                       ("price_pairs.csv", cpairs), ("cost_summary.csv", csum), ("ghost_twins.csv", gh), ("ghost_by_alignment.csv", gtab),
                       ("ghost_critical_pairs.csv", crit), ("ghost_by_moving_number.csv", gpref), ("incremental_per_prefix.csv", inc_rows)):
        wcsv(out / name, rows)
    run = {m: dict(ran=m in env, screen_passed=env[m]["screen"]["passed"] if m in env and "screen" in env[m] else None, controls=len(ctrl[m]),
                   main_starts=len(tr[m]), main_completed=sum(not r["outcome"].startswith("invalid") for r in tr[m]),
                   main_invalid=sum(r["outcome"].startswith("invalid") for r in tr[m]), stopped=env.get(m, {}).get("stopped"),
                   corpus_recheck=None if m not in env else {k: v for k, v in env[m]["corpus_recheck"].items() if k != "rows"},
                   seconds=None if m not in env else dict(calibration=env[m].get("calibration_seconds"), main=env[m].get("main_seconds"),
                                                          corpus=env[m].get("corpus_recheck_seconds"))) for m in D.MODELS}
    summary = dict(checks=chk, opening_counts=counts, run=run, calibration=csumm, forced=fsumm, cost=csum, ghost_contrast=gcon, incremental=inc,
                   rescore={m: e.get("rescore") for m, e in env.items()})
    json.dump(summary, open(out / "summary.json", "w", encoding="utf-8", newline="\n"), indent=1, default=str)
    (out / "transcripts.md").write_text(transcripts(ctrl, tr), encoding="utf-8")
    (out / "CHECKS.md").write_text("# Experiment 55 checks\n\n" + "".join(f"- {'PASS' if v else 'FAIL'}: {k}\n" for k, v in chk.items()), encoding="utf-8")
    for k, v in chk.items():
        print("PASS" if v else "FAIL", k)
    print(json.dumps(dict(run=run, calibration=csumm), indent=1, default=str))

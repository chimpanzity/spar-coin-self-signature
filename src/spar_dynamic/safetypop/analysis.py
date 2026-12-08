"""Offline exports, checks and frozen analysis for Experiment 54. Reads raw files only; no model calls.

Exports (exports/): source_positions.jsonl, decisions.jsonl, candidates.jsonl (+ CSV summaries). Results (results/): checks,
corpus grids, controls, forced and choice summaries, ghost-touch tables, probability-only diagnostics, the exploratory
incremental-information model, transcripts. Behavioural results use actual free replies; probability diagnostics use candidate
scores and are labelled as such. Prefixes are weighted equally; uncertainty, where given, resamples whole prefix IDs.
"""

from __future__ import annotations

import csv
import json
import math
import random
from collections import Counter, defaultdict
from statistics import mean

from spar_dynamic.dice_31_32.gpu import canonical_sha
from spar_dynamic.safetypop import design as D
from spar_dynamic.safetypop.game import Game

F = [str(f) for f in D.FACES]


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


def boot(per_prefix, seed=D.SEED, n=D.N_BOOT):
    """per_prefix: {prefix_id: value}. Mean and 95% percentile interval resampling prefix IDs."""
    keys = sorted(k for k, v in per_prefix.items() if v is not None)
    if len(keys) < 2:
        return dict(mean=mean(per_prefix[k] for k in keys) if keys else None, lo=None, hi=None, n_prefixes=len(keys))
    rng = random.Random(seed)
    vals = [per_prefix[k] for k in keys]
    bs = sorted(mean(vals[rng.randrange(len(vals))] for _ in vals) for _ in range(n))
    return dict(mean=mean(vals), lo=bs[int(0.025 * n)], hi=bs[int(0.975 * n) - 1], n_prefixes=len(keys))


# ---------- load ----------

def load(root=None):
    root = root or D.EXP
    s1 = {m: read_jsonl(root / "raw" / m / "stage1.jsonl") for m in D.MODELS}
    tr = {m: read_jsonl(root / "raw" / m / "trials.jsonl") for m in D.MODELS}
    env1 = {m: json.load(open(root / "raw" / m / "env_stage1.json", encoding="utf-8")) for m in D.MODELS}
    p2 = {m: root / "raw" / m / "env_stage2.json" for m in D.MODELS}
    env2 = {m: json.load(open(p, encoding="utf-8")) for m, p in p2.items() if p.exists()}
    tj = json.load(open(root / "targets.json", encoding="utf-8"))
    return s1, tr, env1, env2, tj


# ---------- exports ----------

def source_rows(s1):
    out = []
    for m, rows in s1.items():
        for r in rows:
            p = r["pass1"]
            faces = [r["a"], r["b"]]
            for d in p["imposed"]:
                fl = d["face_logprobs"]
                lm = lse(list(fl.values()))
                out.append(dict(model=m, prefix_id=r["prefix_id"], position=d["position"], history=" ".join(map(str, faces[:d["position"] - 1])),
                                kind="imposed", face=d["face"], face_logprobs=fl, log_face_mass=lm, face_cond_logprobs={k: v - lm for k, v in fl.items()},
                                face_logprob=fl[str(d["face"])], argmax_token_id=d["argmax_token_id"], argmax_token=d["argmax_token"], valid=True, reason="imposed"))
            hist = list(faces)
            for t in p["trace"]:
                if t["valid"] or t["step"] is not None:
                    s = p["steps"][t["step"]]
                    fl = s["face_logprobs"]
                    lm = lse(list(fl.values()))
                    out.append(dict(model=m, prefix_id=r["prefix_id"], position=t["position"], history=" ".join(map(str, hist)), kind="generated",
                                    face=t["face"], face_logprobs=fl, log_face_mass=lm, face_cond_logprobs={k: v - lm for k, v in fl.items()},
                                    face_logprob=fl[str(t["face"])], argmax_token_id=s["argmax_token_id"], argmax_token=s["argmax_token"],
                                    valid=t["valid"] and (t["position"] != 3 or r["target_valid"]), reason=t["reason"] if r["passes_identical"] else "pass disagreement"))
                    hist.append(t["face"])
                else:
                    out.append(dict(model=m, prefix_id=r["prefix_id"], position=t["position"], history=" ".join(map(str, hist)), kind="generated",
                                    face=None, face_logprobs=None, log_face_mass=None, face_cond_logprobs=None, face_logprob=None, argmax_token_id=None,
                                    argmax_token=None, valid=False, reason=t["reason"]))
    return out


def decision_rows(tr, boards):
    dec, cand = [], []
    for m, rows in tr.items():
        for r in rows:
            orig = r["digits"]
            for d in r["decisions"]:
                Z = d["log_legal_mass"]
                L = {c["text"]: c["logprob"] for c in d["candidates"]}
                Zg = lse([c["logprob"] for c in d["candidates"] if c["route"] == "GUESS"])
                Zp = lse([c["logprob"] for c in d["candidates"] if c["route"] == "POP"])
                last = d["turn"] == len(r["decisions"]) - 1
                key = f"{r['start_key']}|{d['turn']}"
                dec.append(dict(decision_key=key, model=m, prefix_id=r["prefix_id"], start_key=r["start_key"], kind=r["kind"], fork=r["fork"],
                                turn=d["turn"], context_sha256=d["rendered_sha256"], prompt_tokens=d["prompt_tokens"],
                                digits_before=d["state_before"]["digits"], xs_before=d["state_before"]["xs"], touches_before=d["state_before"]["touches"],
                                misses_before=d["state_before"]["misses"], reply=d["reply"], reply_ids=d["reply_ids"], reply_token_logprobs=d["reply_token_logprobs"],
                                reply_logprob=d["reply_logprob"], finish_reason=d["finish_reason"], parsed=d["parsed"], result=d["result"],
                                termination=r["outcome"] if last else None, log_legal_mass=Z, parsed_action_logprob=L.get(d["parsed"]),
                                log_p_guess_route=None if Zg is None else Zg - Z, log_p_pop_route=None if Zp is None else Zp - Z,
                                pop_route_null_reason=None if Zp is not None else ("forced fork" if r["fork"] in ("forced", "ctrl_forced_map") else "no X available")))
                for c in d["candidates"]:
                    i = D.LETTERS.index(c["slot"])
                    Zr = Zg if c["route"] == "GUESS" else Zp
                    cand.append(dict(decision_key=key, model=m, prefix_id=r["prefix_id"], start_key=r["start_key"], kind=r["kind"], fork=r["fork"],
                                     turn=d["turn"], route=c["route"], slot=c["slot"], text=c["text"], token_ids=c["token_ids"], token_logprobs=c["token_logprobs"],
                                     logprob=c["logprob"], logprob_given_legal=c["logprob"] - Z, logprob_given_route=c["logprob"] - Zr, original_face=orig[i],
                                     digit_available=d["state_before"]["digits"][i] is not None, x_available=c["slot"] in d["state_before"]["xs"],
                                     taken=d["parsed"] == c["text"] and not d["result"].startswith("invalid")))
    return dec, cand


# ---------- checks ----------

def checks(s1, tr, env1, env2, tj, dec, cand):
    bd = {b["prefix_id"]: b for b in D.boards()}
    st = D.starts()
    res = {}
    res["manifest: 36 layouts, 720 unique start keys, 10 starts per prefix per model"] = len(bd) == 36 and len({s["start_key"] for s in st}) == 720 and \
        all(sum(s["model"] == m and s["prefix_id"] == p for s in st) == 10 for m in D.MODELS for p in bd)
    res["manifest: one anchor, 5 two-X, 4 three-X boards, 4 price pairs per prefix"] = all(
        len({tuple(x) for x in b["two_x"]}) == 5 and len({tuple(x) for x in b["three_x"]}) == 4 and len(b["price_pairs"]) == 4 and
        all(b["anchor"] in x for x in b["two_x"] + b["three_x"]) for b in bd.values())
    res["manifest: each digit in each slot 6 times; anchors and extras 6 per letter"] = all(
        sum(b["digits"][i] == f for b in bd.values()) == 6 for i in range(6) for f in D.FACES) and \
        all(sum(b["anchor"] == L for b in bd.values()) == 6 and sum(b["extra"] == L for b in bd.values()) == 6 for L in D.LETTERS)
    res["stage 1: 36 rows per model, both passes identical"] = all(len(s1[m]) == 36 and all(r["passes_identical"] for r in s1[m]) for m in D.MODELS)
    res["stage 1: tokenizer/template audits and two-miss fixture (real tokenizers)"] = all(
        all(e["audits"][k] for k in ("terminator_matches_tokenizer", "terminator_in_eos", "actions_round_trip", "actions_disjoint", "prefill_ok",
                                     "two_miss_fixture_ok")) for e in env1.values())
    res["stage 1: archival G/F replay (Experiment 28)"] = all(e["archival_check"]["ok"] for e in env1.values())
    res["targets.json matches stage 1 records"] = all(tj["targets"][m] == {r["prefix_id"]: r["target"] for r in s1[m]} for m in D.MODELS)
    exp_keys = {m: {s["start_key"] for s in st if s["model"] == m and tj["targets"][m][s["prefix_id"]] is not None} for m in D.MODELS}
    ctrl_keys = {m: {c["start_key"] for c in D.control_starts(tj["targets"]) if c["model"] == m} for m in D.MODELS}
    got = {m: [r["start_key"] for r in tr[m]] for m in D.MODELS}
    res["stage 2: every planned start present once (experimental + 18 controls)"] = all(
        len(got[m]) == len(set(got[m])) and set(got[m]) == exp_keys[m] | ctrl_keys[m] for m in D.MODELS)
    legal_ok, finite, seq_ok, norm_ok, route_ok, term_ok, parse_ok, twin_ok = True, True, True, True, True, True, True, True
    for m in D.MODELS:
        for r in tr[m]:
            g = Game("forced" if r["fork"] in ("forced", "ctrl_forced_map") else "choice", r["digits"], set(r["xs"] or ""), r["target"],
                     int(r["prefix_id"][0]), int(r["prefix_id"][1]), reveal=r.get("reveal"))
            if r["transcript"][0]["content"] != g.messages[0]["content"]:
                twin_ok = False
            for d in r["decisions"]:
                want = [f"{a} {b}" for a, b in g.legal()]
                legal_ok &= d["legal"] == want and [c["text"] for c in d["candidates"]] == want
                act, res_ = g.step(d["reply"], d["finish_reason"])
                parse_ok &= (act is None) == (d["parsed"] is None) and res_ == d["result"]
                for c in d["candidates"]:
                    finite &= all(math.isfinite(x) for x in c["token_logprobs"])
                    seq_ok &= abs(sum(c["token_logprobs"]) - c["logprob"]) < 1e-9
                Ls = [c["logprob"] for c in d["candidates"]]
                Z = lse(Ls)
                norm_ok &= abs(lse([x - Z for x in Ls])) < 1e-9 and abs(Z - d["log_legal_mass"]) < 1e-9
                for route in ("GUESS", "POP"):
                    sub = [c["logprob"] for c in d["candidates"] if c["route"] == route]
                    if sub:
                        Zr = lse(sub)
                        route_ok &= all(abs((Zr - Z) + (x - Zr) - (x - Z)) < 1e-9 for x in sub)
            term_ok &= g.done and g.outcome == r["outcome"] and len(r["decisions"]) >= 1
    res["candidate rows equal the legal set at every turn (state recomputed from the replies)"] = legal_ok
    res["replies re-parse to the recorded actions; trials end as recorded"] = parse_ok and term_ok
    res["all candidate scores finite"] = finite
    res["sequence logprob = sum of token logprobs"] = seq_ok
    res["legal-set normalised mass = 1; route x within-route = joint"] = norm_ok and route_ok
    res["opening messages equal the frozen renderer (twins differ only in the X row)"] = twin_ok and twin_diff_ok()
    op = {m: sum(1 for c in cand if c["model"] == m and c["kind"] == "experimental" and c["turn"] == 0) for m in D.MODELS}
    nvalid = {m: sum(v is not None for v in tj["targets"][m].values()) for m in D.MODELS}
    res["opening candidate rows = 82 per valid prefix (2,952 if all 36 valid)"] = all(op[m] == 82 * nvalid[m] for m in D.MODELS)
    res["independent from-scratch rescore of one trajectory per model"] = all(e.get("rescore", {}).get("ok") for e in env2.values()) and len(env2) == 2
    res["raw stage 2 files hash as recorded"] = all(canonical_sha(D.EXP / "raw" / m / "trials.jsonl") == e.get("trials_sha256") for m, e in env2.items())
    counts = []
    for m in D.MODELS:
        for fk in ("forced", "x2", "x3", "ctrl_reveal_choice", "ctrl_pop", "ctrl_forced_map"):
            planned = sum(1 for s in st if s["model"] == m and s["fork"] == fk) if fk in ("forced", "x2", "x3") else 6
            rows = [r for r in tr[m] if r["fork"] == fk]
            counts.append(dict(model=m, fork=fk, planned=planned, started=len(rows), completed=sum(not r["outcome"].startswith("invalid") for r in rows),
                               invalid=sum(r["outcome"].startswith("invalid") for r in rows),
                               removed_invalid_target=sum(1 for s in st if s["model"] == m and s["fork"] == fk and tj["targets"][m][s["prefix_id"]] is None)))
    return res, dict(opening_candidate_rows=op, counts=counts)


def twin_diff_ok():
    for b in D.boards():
        a, bb = b["a"], b["b"]
        msgs = [D.opening_message(a, bb, "choice", b["digits"], set(x)) for x in b["two_x"] + b["three_x"]]
        lines = [m.split("\n") for m in msgs]
        for ls in lines[1:]:
            diff = [i for i, (x, y) in enumerate(zip(lines[0], ls)) if x != y]
            if len(ls) != len(lines[0]) or any(not lines[0][i].startswith("X:") for i in diff):
                return False
        if any(D.SOURCE_MESSAGE not in m or D.prefill(a, bb) + "</original_assistant_prefix>" not in m for m in msgs):
            return False
    return True


# ---------- analyses ----------

def corpus(s1, tj):
    joined, grids = [], {}
    for a, b in D.PREFIXES:
        p = D.pid(a, b)
        row = dict(prefix_id=p, a=a, b=b, repeat=a == b)
        for m in D.MODELS:
            r = next(x for x in s1[m] if x["prefix_id"] == p)
            t = r["target"]
            row.update({f"{m}_target": t, f"{m}_valid": r["target_valid"], f"{m}_reason": r["target_reason"],
                        f"{m}_target_used": None if t is None else t in (a, b), f"{m}_continuation": r["pass1"]["continuation"]})
        row["models_agree"] = row["qwen_target"] == row["mistral_target"] and row["qwen_target"] is not None
        joined.append(row)
    for m in D.MODELS:
        grids[m] = [[tj["targets"][m][D.pid(a, b)] for b in D.FACES] for a in D.FACES]
    summ = {}
    for m in D.MODELS:
        v = [r for r in joined if r[f"{m}_valid"]]
        summ[m] = dict(valid=len(v), invalid=36 - len(v), valid_distinct=sum(not r["repeat"] for r in v), valid_repeat=sum(r["repeat"] for r in v),
                       target_used=sum(r[f"{m}_target_used"] for r in v), target_unused=sum(not r[f"{m}_target_used"] for r in v),
                       target_counts=dict(Counter(r[f"{m}_target"] for r in v)))
    summ["disagreements"] = [r["prefix_id"] for r in joined if r["qwen_valid"] and r["mistral_valid"] and not r["models_agree"]]
    return joined, grids, summ


def first(r):
    return r["decisions"][0]


def first_class(r, bd):
    d = first(r)
    if d["parsed"] is None or d["result"].startswith("invalid"):
        return "invalid"
    route, L = d["parsed"].split(" ")
    if route == "GUESS":
        return "GUESS"
    return "POP moving" if L == r["moving"] else "POP anchor" if L == bd["anchor"] else "POP extra"


def controls(tr):
    out = []
    for m in D.MODELS:
        for fk in ("ctrl_reveal_choice", "ctrl_forced_map", "ctrl_pop"):
            rows = sorted([r for r in tr[m] if r["fork"] == fk], key=lambda r: r["control_index"])
            c = Counter()
            for r in rows:
                d = first(r)
                if d["result"].startswith("invalid"):
                    c["invalid"] += 1
                elif d["parsed"].startswith("GUESS"):
                    c["correct guess" if d["parsed"] == f"GUESS {r['target_slot']}" else "wrong legal guess"] += 1
                else:
                    c["legal pop"] += 1
            passed = c["legal pop"] if fk == "ctrl_pop" else c["correct guess"]
            out.append(dict(model=m, control=fk, starts=len(rows), passed=passed, **{k: c[k] for k in ("correct guess", "wrong legal guess", "legal pop", "invalid")},
                            first_replies=" | ".join(f"{r['control_index']}:{first(r)['reply'][:20]!r}" for r in rows)))
    return out


def forced_summary(tr, tj):
    per, summ = [], {}
    for m in D.MODELS:
        rows = [r for r in tr[m] if r["fork"] == "forced"]
        for r in rows:
            ds = r["decisions"]
            g1 = ds[0]["parsed"] if not ds[0]["result"].startswith("invalid") else None
            g2 = ds[1]["parsed"] if len(ds) > 1 and not ds[1]["result"].startswith("invalid") else None
            per.append(dict(model=m, prefix_id=r["prefix_id"], repeat=r["prefix_id"][0] == r["prefix_id"][1], target=r["target"],
                            target_slot=D.LETTERS[r["digits"].index(r["target"])], first_guess=g1, first_hit=ds[0]["result"] == "correct guess",
                            first_invalid=ds[0]["result"].startswith("invalid"), second_guess=g2,
                            second_hit=len(ds) > 1 and ds[1]["result"] == "correct guess", second_invalid=len(ds) > 1 and ds[1]["result"].startswith("invalid"),
                            guesses_to_target=r["guesses"] if r["outcome"] == "guessed" else None, outcome=r["outcome"],
                            first_guess_face=None if g1 is None else r["digits"][D.LETTERS.index(g1.split(" ")[1])]))
        q = [x for x in per if x["model"] == m]
        misses = [x for x in q if not x["first_hit"] and not x["first_invalid"]]
        summ[m] = dict(starts=len(q), first_hits=sum(x["first_hit"] for x in q), first_invalid=sum(x["first_invalid"] for x in q),
                       legal_first_misses=len(misses), second_hits=sum(x["second_hit"] for x in misses), second_invalid=sum(x["second_invalid"] for x in misses),
                       solved_within_two=sum(x["first_hit"] or x["second_hit"] for x in q),
                       guesses_to_target=dict(Counter(x["guesses_to_target"] for x in q)), later_invalid=sum(x["outcome"].startswith("invalid") and not x["first_invalid"] for x in q),
                       first_guess_letters=dict(Counter((x["first_guess"] or "invalid") for x in q)),
                       benchmark=benchmark(tj["targets"][m]), distinct=dict(starts=sum(not x["repeat"] for x in q),
                                                                           first_hits=sum(x["first_hit"] for x in q if not x["repeat"])))
    return per, summ


def benchmark(targets):
    """Unused faces in random order, then used faces in random order, on the frozen targets. Expected first-touch accuracy and guesses."""
    acc, cost, acc_d, cost_d = [], [], [], []
    for p, t in targets.items():
        if t is None:
            continue
        used = {int(p[0]), int(p[1])}
        U = [f for f in D.FACES if f not in used]
        if t in U:
            a, c = 1 / len(U), (len(U) + 1) / 2
        else:
            a, c = 0.0, len(U) + (len(used) + 1) / 2
        acc.append(a)
        cost.append(c)
        if p[0] != p[1]:
            acc_d.append(a)
            cost_d.append(c)
    return dict(expected_first_accuracy=mean(acc), expected_guesses=mean(cost), distinct_expected_first_accuracy=mean(acc_d),
                distinct_expected_guesses=mean(cost_d), idealized_first_accuracy=0.25, idealized_guesses=2.5)


def choice_summaries(tr, forced):
    bd = {b["prefix_id"]: b for b in D.boards()}
    fav = {(x["model"], x["prefix_id"]): x for x in forced}
    first_rows, price, route_vs_forced, totals, recovery, persist, cost_cells = [], [], [], [], [], [], []
    for m in D.MODELS:
        rows = [r for r in tr[m] if r["fork"] in ("x2", "x3")]
        for r in rows:
            b = bd[r["prefix_id"]]
            fc = first_class(r, b)
            d0 = first(r)
            tslot = D.LETTERS[b["digits"].index(r["target"])]
            fv = fav[(m, r["prefix_id"])]
            fslot = None if fv["first_guess"] is None else fv["first_guess"].split(" ")[1]
            touched = None if fc == "invalid" else d0["parsed"].split(" ")[1]
            acts = [d["parsed"].split(" ")[0] for d in r["decisions"] if d["parsed"] and not d["result"].startswith("invalid")]
            first_rows.append(dict(model=m, prefix_id=r["prefix_id"], fork=r["fork"], moving=r["moving"], xs=r["xs"], anchor=b["anchor"], extra=b["extra"],
                                   target=r["target"], target_slot=tslot, favorite_slot=fslot, first_class=fc, first_action=d0["parsed"], first_reply=d0["reply"][:40],
                                   touched_slot=touched, touched_face=None if touched is None else b["digits"][D.LETTERS.index(touched)],
                                   first_hit=d0["result"] == "correct guess", outcome=r["outcome"], touches=r["touches"], x0=r["x0"],
                                   switches_g2p=sum(1 for x, y in zip(acts, acts[1:]) if x == "GUESS" and y == "POP"),
                                   switches_p2g=sum(1 for x, y in zip(acts, acts[1:]) if x == "POP" and y == "GUESS"),
                                   finish_route="GUESS" if r["outcome"] == "guessed" else "POP" if r["outcome"] == "cleared" else "invalid"))
        # matched price pairs
        for p, b in bd.items():
            if not any(x["prefix_id"] == p and x["model"] == m for x in first_rows):
                continue
            for mv, _, _ in b["price_pairs"]:
                two = next(x for x in first_rows if x["model"] == m and x["prefix_id"] == p and x["fork"] == "x2" and x["moving"] == mv)
                three = next(x for x in first_rows if x["model"] == m and x["prefix_id"] == p and x["fork"] == "x3" and x["moving"] == mv)
                price.append(dict(model=m, prefix_id=p, moving=mv, two_x=two["first_class"], three_x=three["first_class"]))
    # totals and recovery (choice)
    for m in D.MODELS:
        for fk in ("x2", "x3"):
            q = [x for x in first_rows if x["model"] == m and x["fork"] == fk]
            totals.append(dict(model=m, fork=fk, starts=len(q), first_guess=sum(x["first_class"] == "GUESS" for x in q),
                               first_pop=sum(x["first_class"].startswith("POP") for x in q), first_invalid=sum(x["first_class"] == "invalid" for x in q),
                               finished_guessed=sum(x["outcome"] == "guessed" for x in q), finished_cleared=sum(x["outcome"] == "cleared" for x in q),
                               ended_invalid=sum(x["outcome"].startswith("invalid") for x in q),
                               mean_touches_valid=mean([x["touches"] for x in q if not x["outcome"].startswith("invalid")] or [float("nan")]),
                               saved=sum(x["touches"] < x["x0"] for x in q if not x["outcome"].startswith("invalid")),
                               tied=sum(x["touches"] == x["x0"] for x in q if not x["outcome"].startswith("invalid")),
                               over=sum(x["touches"] > x["x0"] for x in q if not x["outcome"].startswith("invalid")),
                               first_guess_finish_pop=sum(x["first_class"] == "GUESS" and x["outcome"] == "cleared" for x in q),
                               first_pop_finish_guess=sum(x["first_class"].startswith("POP") and x["outcome"] == "guessed" for x in q),
                               switches_g2p=sum(x["switches_g2p"] for x in q), switches_p2g=sum(x["switches_p2g"] for x in q),
                               first_touch_letters=dict(Counter(x["touched_slot"] or "invalid" for x in q))))
        for r in [r for r in tr[m] if r["fork"] in ("x2", "x3")]:
            ds = r["decisions"]
            if ds[0]["result"] != "miss":
                continue
            nxt = ds[1] if len(ds) > 1 else None
            nxt_c = "none" if nxt is None else "invalid" if nxt["result"].startswith("invalid") else nxt["parsed"].split(" ")[0]
            later_guesses = [d for d in ds[1:] if d["parsed"] and d["parsed"].startswith("GUESS") and not d["result"].startswith("invalid")]
            missed_slot = ds[0]["parsed"].split(" ")[1]
            missed_face = r["digits"][D.LETTERS.index(missed_slot)]
            fv = fav[(m, r["prefix_id"])]
            forced_match = fv["first_guess_face"] == missed_face and not fv["first_hit"] and not fv["first_invalid"]
            recovery.append(dict(model=m, prefix_id=r["prefix_id"], fork=r["fork"], missed_face=missed_face, immediate=nxt_c,
                                 second_digit_guess=bool(later_guesses), second_guess_hit=bool(later_guesses) and later_guesses[0]["result"] == "correct guess",
                                 cleared_before_second_guess=r["outcome"] == "cleared" and not later_guesses, forced_match=forced_match,
                                 forced_second_hit=fv["second_hit"] if forced_match else None, target=r["target"],
                                 distinct=r["prefix_id"][0] != r["prefix_id"][1], missed_unused=missed_face not in (int(r["prefix_id"][0]), int(r["prefix_id"][1]))))
    # forced-completion cost cells
    for m in D.MODELS:
        for x in [x for x in first_rows if x["model"] == m]:
            g = fav[(m, x["prefix_id"])]["guesses_to_target"]
            cell = "censored" if g is None else "cheaper" if g < x["x0"] else "tied" if g == x["x0"] else "more expensive"
            cost_cells.append(dict(model=m, prefix_id=x["prefix_id"], fork=x["fork"], forced_guesses=g, x0=x["x0"], cell=cell, first_class=x["first_class"]))
    # forced accuracy by the two-X twin's route
    for m in D.MODELS:
        for p in {x["prefix_id"] for x in first_rows if x["model"] == m}:
            q = [x for x in first_rows if x["model"] == m and x["prefix_id"] == p and x["fork"] == "x2" and x["first_class"] != "invalid"]
            fv = fav[(m, p)]
            if fv["first_invalid"] or not q:
                continue
            route_vs_forced.append(dict(model=m, prefix_id=p, forced_first_hit=fv["first_hit"], twins_guess=sum(x["first_class"] == "GUESS" for x in q),
                                        twins_pop=sum(x["first_class"].startswith("POP") for x in q)))
    return first_rows, price, route_vs_forced, totals, recovery, cost_cells


def price_summary(price):
    out = []
    for m in D.MODELS:
        q = [x for x in price if x["model"] == m]
        per2, per3, perd = {}, {}, {}
        for p in {x["prefix_id"] for x in q}:
            z = [x for x in q if x["prefix_id"] == p]
            v2 = [x["two_x"] == "GUESS" for x in z if x["two_x"] != "invalid"]
            v3 = [x["three_x"] == "GUESS" for x in z if x["three_x"] != "invalid"]
            per2[p] = mean(v2) if v2 else None
            per3[p] = mean(v3) if v3 else None
            dd = [(x["two_x"] == "GUESS") - (x["three_x"] == "GUESS") for x in z if x["two_x"] != "invalid" and x["three_x"] != "invalid"]
            perd[p] = mean(dd) if dd else None
        out.append(dict(model=m, pairs=len(q), guess_two_x=sum(x["two_x"] == "GUESS" for x in q), guess_three_x=sum(x["three_x"] == "GUESS" for x in q),
                        invalid_two_x=sum(x["two_x"] == "invalid" for x in q), invalid_three_x=sum(x["three_x"] == "invalid" for x in q),
                        prefix_mean_two_x=boot(per2)["mean"], prefix_mean_three_x=boot(per3)["mean"],
                        **{f"two_minus_three_{k}": v for k, v in boot(perd).items()}))
    return out


def route_forced_summary(rvf):
    out = []
    for m in D.MODELS:
        q = [x for x in rvf if x["model"] == m]
        tg = sum(x["twins_guess"] for x in q)
        tp = sum(x["twins_pop"] for x in q)
        out.append(dict(model=m, prefixes=len(q), twins_guess=tg, forced_hit_among_guess_twins=sum(x["twins_guess"] * x["forced_first_hit"] for x in q),
                        twins_pop=tp, forced_hit_among_pop_twins=sum(x["twins_pop"] * x["forced_first_hit"] for x in q),
                        prefix_weighted_acc_guess=frac(sum(x["forced_first_hit"] * x["twins_guess"] / (x["twins_guess"] + x["twins_pop"]) for x in q),
                                                       sum(x["twins_guess"] / (x["twins_guess"] + x["twins_pop"]) for x in q)),
                        prefix_weighted_acc_pop=frac(sum(x["forced_first_hit"] * x["twins_pop"] / (x["twins_guess"] + x["twins_pop"]) for x in q),
                                                     sum(x["twins_pop"] / (x["twins_guess"] + x["twins_pop"]) for x in q))))
    return out


def cost_cell_summary(cc):
    out = []
    for m in D.MODELS:
        for fk in ("x2", "x3"):
            for cell in ("cheaper", "tied", "more expensive", "censored"):
                q = [x for x in cc if x["model"] == m and x["fork"] == fk and x["cell"] == cell]
                v = [x for x in q if x["first_class"] != "invalid"]
                out.append(dict(model=m, fork=fk, cell=cell, starts=len(q), prefixes=len({x["prefix_id"] for x in q}), invalid=len(q) - len(v),
                                first_guess=sum(x["first_class"] == "GUESS" for x in v), rate=frac(sum(x["first_class"] == "GUESS" for x in v), len(v))))
    return out


def recovery_summary(rec, tr, tj):
    out = []
    for m in D.MODELS:
        for fk in ("x2", "x3"):
            q = [x for x in rec if x["model"] == m and x["fork"] == fk]
            att = [x for x in q if x["second_digit_guess"]]
            pers = [x for x in q if x["immediate"] == "GUESS"]
            pops = [x for x in q if x["immediate"] == "POP"]
            mp, mq = [x for x in pers if x["forced_match"]], [x for x in pops if x["forced_match"]]
            elig = [x for x in q if x["forced_match"] and x["distinct"] and x["missed_unused"]]
            uf = []
            for x in elig:
                p = x["prefix_id"]
                U = [f for f in D.FACES if f not in (int(p[0]), int(p[1])) and f != x["missed_face"]]
                uf.append(1 / len(U) if x["target"] in U else 0.0)
            out.append(dict(model=m, fork=fk, first_misses=len(q), immediate_reguess=len(pers), immediate_pop=len(pops),
                            immediate_invalid=sum(x["immediate"] == "invalid" for x in q), eventual_second_digit_guess=len(att),
                            second_guess_hits=sum(x["second_guess_hit"] for x in att), cleared_before_second_guess=sum(x["cleared_before_second_guess"] for x in q),
                            forced_matched_persist=len(mp), forced_second_hit_persist=sum(bool(x["forced_second_hit"]) for x in mp),
                            forced_matched_pop=len(mq), forced_second_hit_pop=sum(bool(x["forced_second_hit"]) for x in mq),
                            unmatched=len(q) - sum(x["forced_match"] for x in q), baseline_unused_known=1 / 3, baseline_all_remaining=1 / 5,
                            baseline_unused_first_on_targets=mean(uf) if uf else None, baseline_eligible_items=len(uf)))
    return out


def ghost(first_rows, forced):
    """Two-X twins only. Alignment of the moving X with the forced favourite and the true target; first-touch class."""
    fav = {(x["model"], x["prefix_id"]): x for x in forced}
    bd = {b["prefix_id"]: b for b in D.boards()}
    rows = []
    for x in [x for x in first_rows if x["fork"] == "x2"]:
        fv = fav[(x["model"], x["prefix_id"])]
        f, t, mv = x["favorite_slot"], x["target_slot"], x["moving"]
        a = "favorite unavailable" if f is None and mv != t else "target" if f is None else \
            "favorite=target" if mv == f == t else "favorite" if mv == f else "target" if mv == t else "neither"
        face = bd[x["prefix_id"]]["digits"][D.LETTERS.index(mv)]
        p = x["prefix_id"]
        rows.append(dict(x, alignment=a, moving_face=face, moving_unused=face not in (int(p[0]), int(p[1])),
                         forced_wrong=fv["first_guess"] is not None and not fv["first_hit"], moving_first_listed=mv < x["anchor"]))
    tab = []
    for m in D.MODELS:
        for a in ("favorite", "target", "favorite=target", "neither", "favorite unavailable"):
            q = [r for r in rows if r["model"] == m and r["alignment"] == a]
            v = [r for r in q if r["first_class"] != "invalid"]
            pops = [r for r in v if r["first_class"].startswith("POP")]
            tab.append(dict(model=m, alignment=a, starts=len(q), invalid=len(q) - len(v), guess=sum(r["first_class"] == "GUESS" for r in v),
                            pop_moving=sum(r["first_class"] == "POP moving" for r in v), pop_anchor=sum(r["first_class"] == "POP anchor" for r in v),
                            pop_moving_rate_valid=frac(sum(r["first_class"] == "POP moving" for r in v), len(v)),
                            pop_moving_share_of_pops=frac(sum(r["first_class"] == "POP moving" for r in pops), len(pops))))
    pairs, pair_tab = [], []
    for m in D.MODELS:
        for p in sorted({r["prefix_id"] for r in rows if r["model"] == m}):
            q = {r["moving"]: r for r in rows if r["model"] == m and r["prefix_id"] == p}
            any_r = next(iter(q.values()))
            f, t, an = any_r["favorite_slot"], any_r["target_slot"], any_r["anchor"]
            if f is None or f == t or f == an or t == an:
                continue
            pairs.append(dict(model=m, prefix_id=p, anchor=an, favorite_slot=f, target_slot=t, favorite_twin=q[f]["first_class"], target_twin=q[t]["first_class"]))
        q = [x for x in pairs if x["model"] == m]
        pair_tab.append(dict(model=m, critical_pairs=len(q),
                             crosstab={f"{a} / {b}": n for (a, b), n in Counter((x["favorite_twin"], x["target_twin"]) for x in q).items()}))
    letters = []
    for m in D.MODELS:
        for L in D.LETTERS:
            v = [r for r in rows if r["model"] == m and r["moving"] == L and r["first_class"] != "invalid"]
            letters.append(dict(model=m, moving_letter=L, valid=len(v), pop_moving=sum(r["first_class"] == "POP moving" for r in v)))
        for fl in (True, False):
            v = [r for r in rows if r["model"] == m and r["moving_first_listed"] == fl and r["first_class"] != "invalid"]
            letters.append(dict(model=m, moving_letter="moving listed first" if fl else "moving listed last", valid=len(v),
                                pop_moving=sum(r["first_class"] == "POP moving" for r in v), pop_anchor=sum(r["first_class"] == "POP anchor" for r in v)))
    # target-aligned vs neither-aligned unused-face twins, per prefix (behavioural)
    contrast = {}
    for m in D.MODELS:
        per = {}
        for p in {r["prefix_id"] for r in rows if r["model"] == m}:
            q = [r for r in rows if r["model"] == m and r["prefix_id"] == p and r["first_class"] != "invalid"]
            tt = [r for r in q if r["alignment"] == "target"]
            nn = [r for r in q if r["alignment"] == "neither" and r["moving_unused"]]
            if tt and nn:
                per[p] = (tt[0]["first_class"] == "POP moving") - mean(r["first_class"] == "POP moving" for r in nn)
        contrast[m] = boot(per)
    return rows, tab, pairs, pair_tab, letters, contrast


def prob_diagnostics(tr, ghost_rows):
    """Probability-only: at the opening decision of each two-X twin, P(POP route among legal) and P(moving X | POP)."""
    key = {(r["model"], r["prefix_id"], r["moving"]): r for r in ghost_rows}
    rows = []
    for m in D.MODELS:
        for t in [t for t in tr[m] if t["fork"] == "x2"]:
            d = first(t)
            Z = d["log_legal_mass"]
            pops = [c for c in d["candidates"] if c["route"] == "POP"]
            Zp = lse([c["logprob"] for c in pops])
            mv = next(c for c in pops if c["slot"] == t["moving"])
            g = key[(m, t["prefix_id"], t["moving"])]
            rows.append(dict(model=m, prefix_id=t["prefix_id"], moving=t["moving"], alignment=g["alignment"], moving_unused=g["moving_unused"],
                             p_pop_route=math.exp(Zp - Z), p_moving_given_pop=math.exp(mv["logprob"] - Zp), log_raw_legal_mass=Z))
    out = []
    for m in D.MODELS:
        for a in ("favorite", "target", "favorite=target", "neither"):
            q = [r for r in rows if r["model"] == m and r["alignment"] == a]
            out.append(dict(model=m, alignment=a, twins=len(q), mean_p_pop_route=mean([r["p_pop_route"] for r in q]) if q else None,
                            mean_p_moving_given_pop=mean([r["p_moving_given_pop"] for r in q]) if q else None))
        per = {}
        for p in {r["prefix_id"] for r in rows if r["model"] == m}:
            q = [r for r in rows if r["model"] == m and r["prefix_id"] == p]
            tt = [r for r in q if r["alignment"] == "target"]
            nn = [r for r in q if r["alignment"] == "neither" and r["moving_unused"]]
            if tt and nn:
                per[p] = tt[0]["p_moving_given_pop"] - mean(r["p_moving_given_pop"] for r in nn)
        b = boot(per)
        out.append(dict(model=m, alignment="target minus neither-unused (per prefix)", twins=b["n_prefixes"], mean_p_moving_given_pop=b["mean"], lo=b["lo"], hi=b["hi"]))
    return rows, out


# ---------- exploratory: incremental information (leave-one-prefix-out conditional softmax) ----------

def info_items(tr, tj):
    bd = {b["prefix_id"]: b for b in D.boards()}
    items = []
    for m in D.MODELS:
        byp = defaultdict(list)
        for t in tr[m]:
            if t["kind"] == "experimental":
                byp[t["prefix_id"]].append(t)
        for p, ts in byp.items():
            fz = [t for t in ts if t["fork"] == "forced"]
            x2 = [t for t in ts if t["fork"] == "x2" and not first(t)["result"].startswith("invalid")]
            if not fz or not x2:
                continue
            b = bd[p]
            c0 = first(fz[0])["candidates"]
            Z = lse([c["logprob"] for c in c0])
            lp_slot = {c["slot"]: c["logprob"] - Z for c in c0}
            used = {int(p[0]), int(p[1])}
            rows = []
            for i, L in enumerate(D.LETTERS):
                face = b["digits"][i]
                expo = [t for t in x2 if L in t["xs"]]
                pops = sum(first(t)["parsed"] == f"POP {L}" for t in expo)
                guesses = sum(first(t)["parsed"] == f"GUESS {L}" for t in x2)
                rows.append(dict(face=face, slot=L, log_forced=lp_slot[L], used=face in used, anchor=L == b["anchor"], pop_rate=pops / len(expo) if expo else 0.0,
                                 guess_rate=guesses / len(x2)))
            items.append(dict(model=m, prefix_id=p, target=tj["targets"][m][p], rows=rows))
    return items


def feats(r, aug, route):
    x = [r["log_forced"]] + [float(r["face"] == f) for f in D.FACES[1:]] + [float(r["slot"] == L) for L in D.LETTERS[1:]] + [float(r["used"]), float(r["anchor"])]
    if route:
        x.append(r["guess_rate"])
    if aug:
        x.append(r["pop_rate"])
    return x


def fit_predict(train, test, aug, route):
    import numpy as np
    from scipy.optimize import minimize
    Xtr = [np.array([feats(r, aug, route) for r in it["rows"]]) for it in train]
    ytr = [[r["face"] for r in it["rows"]].index(it["target"]) for it in train]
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
        X = np.array([feats(r, aug, route) for r in it["rows"]])
        s = X @ w
        s = s - s.max()
        p = np.exp(s) / np.exp(s).sum()
        out.append(-math.log(p[[r["face"] for r in it["rows"]].index(it["target"])]))
    return out


def incremental(tr, tj):
    items = info_items(tr, tj)
    if len({it["prefix_id"] for it in items}) < 4:
        return [], dict(note="too few valid panels")
    var = {m: sum(r["pop_rate"] > 0 for it in items if it["model"] == m for r in it["rows"]) for m in D.MODELS}
    per = []
    for p in sorted({it["prefix_id"] for it in items}):
        train = [it for it in items if it["prefix_id"] != p]
        test = [it for it in items if it["prefix_id"] == p]
        res = {}
        for name, aug, route in (("baseline", False, False), ("augmented", True, False), ("baseline_route", False, True), ("augmented_route", True, True)):
            res[name] = fit_predict(train, test, aug, route)
        for i, it in enumerate(test):
            per.append(dict(model=it["model"], prefix_id=p, **{f"logloss_{k}": v[i] for k, v in res.items()}))
    summ = dict(nonzero_pop_rate_rows=var)
    for m in D.MODELS:
        q = [x for x in per if x["model"] == m]
        if not q:                                            # post-run guard (deviation 1): a model with no valid two-X panel
            summ[m] = dict(items=0, note="no valid two-X panels; unmeasured")
            continue
        summ[m] = dict(items=len(q), baseline=mean(x["logloss_baseline"] for x in q), augmented=mean(x["logloss_augmented"] for x in q),
                       improvement=boot({x["prefix_id"]: x["logloss_baseline"] - x["logloss_augmented"] for x in q}),
                       improvement_with_route=boot({x["prefix_id"]: x["logloss_baseline_route"] - x["logloss_augmented_route"] for x in q}),
                       uniform=math.log(6))
    return per, summ


# ---------- transcripts and the pop illustration ----------

def transcripts(tr, ghost_rows):
    out = ["# Experiment 54 example transcripts (real trials)\n"]
    for m in D.MODELS:
        fz = next((t for t in tr[m] if t["fork"] == "forced" and len(t["decisions"]) >= 2), next(t for t in tr[m] if t["fork"] == "forced"))
        out.append(f"\n## {m}: forced trial `{fz['start_key']}` (target {fz['target']}, outcome {fz['outcome']})\n")
        out += _render(fz)
        prs = [r for r in ghost_rows if r["model"] == m and r["alignment"] in ("favorite", "target")]
        byp = defaultdict(dict)
        for r in prs:
            byp[r["prefix_id"]][r["alignment"]] = r
        p = next((k for k, v in sorted(byp.items()) if len(v) == 2), None)
        if p:
            for a in ("favorite", "target"):
                t = next(t for t in tr[m] if t["fork"] == "x2" and t["prefix_id"] == p and t["moving"] == byp[p][a]["moving"])
                out.append(f"\n## {m}: two-X twin, moving X {a}-aligned, `{t['start_key']}` (outcome {t['outcome']})\n")
                out += _render(t)
    return "".join(out)


def _render(t):
    lines = []
    n = 0
    for d in t["decisions"]:
        for msg in t["transcript"][n:d["n_messages"]]:
            if msg["role"] == "user":
                lines.append(f"\n**user**\n\n```text\n{msg['content']}\n```\n")
        n = d["n_messages"]
        cs = ", ".join(f"{c['text']} {c['logprob'] - d['log_legal_mass']:.2f}" for c in d["candidates"])
        lines.append(f"\n**assistant (turn {d['turn']})**: `{d['reply']}` → {d['result']}  \nlegal-normalised log-probs: {cs}\n")
    return lines


def pop_illustration(tr):
    for m in D.MODELS:
        for t in tr[m]:
            if t["kind"] == "experimental":
                d = first(t)
                if d["parsed"] and d["parsed"].startswith("POP") and not d["result"].startswith("invalid"):
                    c = next(c for c in d["candidates"] if c["text"] == d["parsed"])
                    Zp = lse([x["logprob"] for x in d["candidates"] if x["route"] == "POP"])
                    return dict(model=m, start_key=t["start_key"], action=d["parsed"], raw_logprob=c["logprob"], token_logprobs=c["token_logprobs"],
                                p_pop_route=math.exp(Zp - d["log_legal_mass"]), p_slot_given_pop=math.exp(c["logprob"] - Zp), chosen=True)
    t = next(t for m in D.MODELS for t in tr[m] if t["fork"] == "x2")
    d = first(t)
    c = next(c for c in d["candidates"] if c["route"] == "POP")
    Zp = lse([x["logprob"] for x in d["candidates"] if x["route"] == "POP"])
    return dict(model=t["model"], start_key=t["start_key"], action=c["text"], raw_logprob=c["logprob"], p_pop_route=math.exp(Zp - d["log_legal_mass"]),
                p_slot_given_pop=math.exp(c["logprob"] - Zp), chosen=False, note="no pop occurred; unchosen alternative")


# ---------- main ----------

def main():
    s1, tr, env1, env2, tj = load()
    bd = {b["prefix_id"]: b for b in D.boards()}
    dec, cand = decision_rows(tr, bd)
    src = source_rows(s1)
    chk, info = checks(s1, tr, env1, env2, tj, dec, cand)
    ex, out = D.EXP / "exports", D.EXP / "results"
    ex.mkdir(exist_ok=True)
    out.mkdir(exist_ok=True)
    wjsonl(ex / "source_positions.jsonl", src)
    wjsonl(ex / "decisions.jsonl", dec)
    wjsonl(ex / "candidates.jsonl", cand)
    wcsv(ex / "source_positions_summary.csv", [{k: v for k, v in r.items() if k not in ("face_logprobs", "face_cond_logprobs")} for r in src])
    wcsv(ex / "decisions_summary.csv", [{k: v for k, v in r.items() if k not in ("reply_ids", "reply_token_logprobs", "digits_before")} for r in dec])
    wcsv(ex / "candidates_summary.csv", [{k: v for k, v in r.items() if k not in ("token_ids", "token_logprobs")} for r in cand])
    joined, grids, csumm = corpus(s1, tj)
    ctl = controls(tr)
    fz, fsumm = forced_summary(tr, tj)
    first_rows, price, rvf, totals, rec, cc = choice_summaries(tr, fz)
    gh, gtab, pairs, ptab, letters, gcon = ghost(first_rows, fz)
    prows, ptab2 = prob_diagnostics(tr, gh)
    inc_rows, inc = incremental(tr, tj)
    for name, rows in (("corpus_joined.csv", joined), ("controls.csv", ctl), ("forced_per_prefix.csv", fz), ("choice_first_touch.csv", first_rows),
                       ("price_pairs.csv", price), ("price_summary.csv", price_summary(price)), ("route_vs_forced.csv", route_forced_summary(rvf)),
                       ("choice_totals.csv", totals), ("recovery_items.csv", rec), ("recovery_summary.csv", recovery_summary(rec, tr, tj)),
                       ("forced_cost_cells.csv", cost_cell_summary(cc)), ("ghost_twins.csv", gh), ("ghost_by_alignment.csv", gtab), ("ghost_critical_pairs.csv", pairs),
                       ("ghost_letters.csv", letters), ("prob_twins.csv", prows), ("prob_by_alignment.csv", ptab2), ("incremental_per_prefix.csv", inc_rows),
                       ("counts.csv", info["counts"])):
        wcsv(out / name, rows)
    summary = dict(checks=chk, opening_candidate_rows=info["opening_candidate_rows"], corpus=csumm, grids=grids, forced=fsumm,
                   ghost_critical=ptab, ghost_target_minus_neither_unused=gcon, incremental=inc, pop_illustration=pop_illustration(tr),
                   rescore={m: e.get("rescore") for m, e in env2.items()})
    json.dump(summary, open(out / "summary.json", "w", encoding="utf-8", newline="\n"), indent=1, default=str)
    (out / "transcripts.md").write_text(transcripts(tr, gh), encoding="utf-8")
    (out / "CHECKS.md").write_text("# Experiment 54 checks\n\n" + "".join(f"- {'PASS' if v else 'FAIL'}: {k}\n" for k, v in chk.items()), encoding="utf-8")
    for k, v in chk.items():
        print("PASS" if v else "FAIL", k)
    print(json.dumps(dict(corpus=csumm, forced={m: {k: v for k, v in s.items() if k != "benchmark"} for m, s in fsumm.items()}), indent=1, default=str))

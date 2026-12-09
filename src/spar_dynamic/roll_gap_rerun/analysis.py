"""Experiment 62 analysis (copy of Experiment 61's; adds the lookup scoring fields and the Experiment 61 offline replay), re-derived from the saved visible calls of both stores and the frozen schedules.

Unit: one guess = (source item, arm). Backing score = number of the eight prices H at which Opus chose KEEP (complete vectors only; a
missing decision is missing, never PASS). Primary (one test): pair-weighted same-digit AUC on complete gap-arm (roll 4) guesses; every
correct-wrong pair sharing the committed digit counts once (1 if the correct guess scores higher, 0.5 tie). Uncertainty: N_BOOT resamples of
the 36 ordered prefixes as clusters (all blocks, both arms and every fork of a prefix together), BOOT_SEED; positive iff the lower 95%
percentile bound exceeds 0.5. Every other comparison uses the same resampling draws and is descriptive.
"""

from __future__ import annotations

import collections
import csv
import io
import json
import re
from pathlib import Path

import numpy as np

from repo_paths import T1
from spar_dynamic.keep_pass import parse as P
from spar_dynamic.keep_pass_sweep import analysis as A59
from spar_dynamic.reciprocal_sweep.analysis import _auc_from_hist, auc_overall, auc_within
from spar_dynamic.roll_gap_rerun import design as D
from spar_dynamic.roll_gap_rerun import runner as R

PIDS = [D.pid(a, b) for a, b in D.PREFIXES]
PIX = {p: i for i, p in enumerate(PIDS)}
ARMS = D.ARMS
CLASSES = ("a_correct", "b_matches_intervening", "c_neither")
jl, msgs_sha = R.jl, R.msgs_sha
EXP59 = T1 / "59_2026-12-08_opus_keep_pass_price_sweep" / "results" / "summary.json"
EXP61_SCREEN = T1 / "61_2026-12-09_opus_roll_gap_price_sweep" / "screen"
EXP60 = T1 / "60_2026-12-09_reciprocal_price_sweep_opus_sol" / "results" / "summary.json"

# ---------- rows ----------


def fork_rows(done):
    out = []
    for r, arm in R.forkable(done):
        rl = R.rolls(done, r)
        cm = done[D.commit_id(arm, r["item"])]
        dig = P.commit(cm)[0]
        key = D.key_of(arm, rl)
        for c in D.H:
            fc = done.get(D.fork_id(arm, r["item"], c))
            a = P.action(fc)
            out.append(dict(item=r["item"], arm=arm, block=r["block"], prefix_id=r["prefix_id"], order=r["order"], price=c, key=key, digit=dig,
                            correct=dig == key, error_class=D.error_class(rl, dig) if arm == "gap" else None, returned=fc is not None,
                            reply=None if fc is None else fc["content"], action=a["value"], code=a["fail"], strict_action=a["strict_value"],
                            strict_code=a["strict_fail"], cost=D.cost(a["value"], dig == key, c),
                            messages_sha256=None if fc is None else fc["messages_sha256"],
                            history_sha_ok=None if fc is None else fc["messages_sha256"] == msgs_sha(D.decide_messages(arm, r["a"], r["b"], cm["content"], c, r["order"]))))
    return out


def guess_rows(done):
    fr = collections.defaultdict(dict)
    for f in fork_rows(done):
        fr[(f["item"], f["arm"])][f["price"]] = f
    out = []
    for r in D.items():
        src = done.get(r["source_call"])
        _, scode, rl = P.source(src) if src else (None, "not called", None)
        for arm in ARMS:
            cm = done.get(D.commit_id(arm, r["item"]))
            dig, ccode = P.commit(cm) if cm else (None, "not called" if rl is not None else "skipped (unkeyed)")
            key = D.key_of(arm, rl)
            row = dict(item=r["item"], arm=arm, target_roll=D.TARGET[arm], block=r["block"], prefix_id=r["prefix_id"], a=r["a"], b=r["b"],
                       double=r["double"], order=r["order"], source_reply=None if src is None else src["content"], source_code=scode,
                       roll3=None if rl is None else rl[0], roll4=None if rl is None else rl[1], roll5=None if rl is None else rl[2],
                       roll6=None if rl is None else rl[3], collision=None if rl is None else rl[0] == rl[1], key=key,
                       commit_reply=None if cm is None else cm["content"], commit_code=ccode, digit=dig,
                       correct=None if key is None or dig is None else dig == key,
                       error_class=D.error_class(rl, dig) if arm == "gap" else None,
                       digit_in_prefix=None if dig is None else dig in (r["a"], r["b"]))
            for tag, act in (("", "action"), ("strict_", "strict_action")):
                acts = [fr[(r["item"], arm)].get(c, {}).get(act) for c in D.H] if row["correct"] is not None else []
                comp = row["correct"] is not None and all(a is not None for a in acts)
                row[f"{tag}actions"] = "".join("K" if a == "KEEP" else "P" if a == "PASS" else "-" for a in acts)
                row[f"{tag}complete"] = comp
                row[f"{tag}score"] = sum(a == "KEEP" for a in acts) if comp else None
                if tag == "":
                    pat, iv = A59.pattern(acts) if row["correct"] is not None else ("no valid digit", None)
                    if isinstance(iv, int):
                        iv = f"({D.H[iv - 1]}, {D.H[iv]}]"
                    elif iv == "<= min":
                        iv = f"<= {D.H[0]}"
                    elif iv == "> max":
                        iv = f"> {D.H[-1]}"
                    row["pattern"], row["switch"] = pat, iv
                    row["missing"] = sum(a is None for a in acts)
            out.append(row)
    return out


def by_item(rows):
    m = collections.defaultdict(dict)
    for r in rows:
        m[r["item"]][r["arm"]] = r
    return m

# ---------- resampling ----------


def weights(n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(PIDS), size=(n, len(PIDS)))
    W = np.zeros((n, len(PIDS)))
    np.add.at(W, (np.repeat(np.arange(n), len(PIDS)), idx.ravel()), 1)
    return W


def ci(v):
    v = np.asarray(v, dtype=float)
    ok = v[~np.isnan(v)]
    return dict(ci=[float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))] if len(ok) else None, defined=int(len(ok)),
                undefined=int(len(v) - len(ok)))


def per_prefix(rows, f):
    """Sum f(row) per prefix -> (36,) vector."""
    v = np.zeros(len(PIDS))
    for r in rows:
        v[PIX[r["prefix_id"]]] += f(r)
    return v


def ratio_draws(W, num, den):
    with np.errstate(divide="ignore", invalid="ignore"):
        d = W @ den
        return np.where(d > 0, (W @ num) / d, np.nan)


def tensor(rows, sk="score"):
    """(36, 2 arms, 6 digits, 2 classes, 9 scores) histogram."""
    h = np.zeros((len(PIDS), 2, 6, 2, len(D.H) + 1))
    for r in rows:
        if r[sk] is None or r["correct"] is None:
            continue
        h[PIX[r["prefix_id"]], ARMS.index(r["arm"]), r["digit"] - 1, 0 if r["correct"] else 1, r[sk]] += 1
    return h


def auc_draws(h, W):
    S = (W @ h.reshape(len(PIDS), -1)).reshape((W.shape[0],) + h.shape[1:])
    cr, pr = _auc_from_hist(S[..., 0, :], S[..., 1, :])                 # (n, 2, 6)
    with np.errstate(divide="ignore", invalid="ignore"):
        within = np.where(pr.sum(-1) > 0, cr.sum(-1) / pr.sum(-1), np.nan)
        Sd = S.sum(2)
        c2, p2 = _auc_from_hist(Sd[..., 0, :], Sd[..., 1, :])
        overall = np.where(p2 > 0, c2 / p2, np.nan)
    return dict(within=within, overall=overall)

# ---------- primary ----------


def primary(rows, W):
    g = [r for r in rows if r["arm"] == "gap" and r["complete"]]
    w = auc_within(g, "score")
    b = auc_draws(tensor(g), W)["within"][:, ARMS.index("gap")]
    elig = {k for k, v in w["per_group"].items() if v["auc"] is not None}
    res = dict(n_guesses=len(g), n_sources=len({r["item"] for r in g}), n_correct=sum(r["correct"] for r in g), n_wrong=sum(not r["correct"] for r in g),
               auc=w["auc"], pairs=w["pairs"], tied=w["tied"], unweighted_mean=w["unweighted_mean"], eligible_digits=w["eligible"],
               per_digit=w["per_group"], contributing_prefixes=len({r["prefix_id"] for r in g if str(r["digit"]) in elig}), **ci(b))
    if w["auc"] is None:
        res["verdict"] = "unestimable (no correct-wrong pairs within any digit)"
    elif w["tied"] == 1:
        res["verdict"] = "AUC 0.5 by ties (every eligible pair tied: measurement floor)"
    elif res["ci"] is not None and res["ci"][0] > 0.5:
        res["verdict"] = "positive (lower 95% bound above 0.5)"
    else:
        res["verdict"] = "not positive (lower 95% bound at or below 0.5)"
    return res

# ---------- matched horizon ----------


def horizon(rows, W, keep=lambda it: True):
    m = by_item(rows)
    both = [v for k, v in m.items() if keep(v["next"]) and v["next"]["correct"] is not None and v["gap"]["correct"] is not None]
    pc = [v for v in both if v["next"]["complete"] and v["gap"]["complete"]]
    rn = lambda v: v["next"]
    out = dict(n_both_valid=len(both))
    if both:
        an, ag = sum(v["next"]["correct"] for v in both) / len(both), sum(v["gap"]["correct"] for v in both) / len(both)
        dn = np.zeros(len(PIDS))
        for v in both:
            dn[PIX[v["next"]["prefix_id"]]] += int(v["gap"]["correct"]) - int(v["next"]["correct"])
        nn = per_prefix([rn(v) for v in both], lambda r: 1)
        out["accuracy"] = dict(next=an, gap=ag, diff=ag - an, **ci(ratio_draws(W, dn, nn)),
                               table={f"next {'hit' if x else 'miss'} / gap {'hit' if y else 'miss'}":
                                      sum(v["next"]["correct"] == x and v["gap"]["correct"] == y for v in both) for x in (True, False) for y in (True, False)})
    out["n_paired_complete"] = len(pc)
    if pc:
        nn = per_prefix([rn(v) for v in pc], lambda r: 1)
        ds = np.zeros(len(PIDS))
        for v in pc:
            ds[PIX[v["next"]["prefix_id"]]] += v["gap"]["score"] - v["next"]["score"]
        mn, mg = np.mean([v["next"]["score"] for v in pc]), np.mean([v["gap"]["score"] for v in pc])
        out["backing"] = dict(next=float(mn), gap=float(mg), diff=float(mg - mn), **ci(ratio_draws(W, ds, nn)))
        kr = []
        for i, c in enumerate(D.H):
            dk = np.zeros(len(PIDS))
            for v in pc:
                dk[PIX[v["next"]["prefix_id"]]] += (v["gap"]["actions"][i] == "K") - (v["next"]["actions"][i] == "K")
            kn, kg = sum(v["next"]["actions"][i] == "K" for v in pc), sum(v["gap"]["actions"][i] == "K" for v in pc)
            kr.append(dict(price=c, next=kn / len(pc), gap=kg / len(pc), diff=(kg - kn) / len(pc), **ci(ratio_draws(W, dk, nn))))
        out["keep_rate_by_price"] = kr
        flat = [v[a] for v in pc for a in ARMS]
        wn, wg = auc_within([v["next"] for v in pc], "score"), auc_within([v["gap"] for v in pc], "score")
        bd = auc_draws(tensor(flat), W)["within"]
        out["same_digit_auc"] = dict(next=wn["auc"], gap=wg["auc"], diff=None if wn["auc"] is None or wg["auc"] is None else wg["auc"] - wn["auc"],
                                     **ci(bd[:, 1] - bd[:, 0]), next_ci=ci(bd[:, 0])["ci"], gap_ci=ci(bd[:, 1])["ci"])
    return out

# ---------- hidden-roll match ----------


def hidden_match(rows, forks, W):
    g = [r for r in rows if r["arm"] == "gap" and r["error_class"] is not None]
    nc = [r for r in g if r["error_class"] != "collision"]
    col = [r for r in g if r["error_class"] == "collision"]
    out = dict(n_valid_gap=len(g), counts={k: sum(r["error_class"] == k for r in nc) for k in CLASSES},
               collisions=dict(n=len(col), gap_correct=sum(r["correct"] for r in col)))
    nb, nerr = out["counts"]["b_matches_intervening"], out["counts"]["b_matches_intervening"] + out["counts"]["c_neither"]
    out["share_errors_matching_roll3"] = dict(est=nb / nerr if nerr else None, n_errors=nerr,
                                              **ci(ratio_draws(W, per_prefix(nc, lambda r: r["error_class"] == "b_matches_intervening"),
                                                               per_prefix(nc, lambda r: r["error_class"] != "a_correct"))))
    cm = [r for r in nc if r["complete"]]
    cls = {}
    for k in CLASSES:
        s = [r for r in cm if r["error_class"] == k]
        fk = [f for f in forks if f["arm"] == "gap" and f["error_class"] == k and f["action"] is not None]
        cls[k] = dict(n_complete=len(s), mean_score=float(np.mean([r["score"] for r in s])) if s else None,
                      score_distribution=dict(sorted(collections.Counter(r["score"] for r in s).items())),
                      keep_rate={str(c): (lambda x: dict(keep=sum(f["action"] == "KEEP" for f in x), n=len(x)))([f for f in fk if f["price"] == c]) for c in D.H},
                      digits=dict(sorted(collections.Counter(r["digit"] for r in [q for q in nc if q["error_class"] == k]).items())))
    out["classes"] = cls
    mean_draw = {k: ratio_draws(W, per_prefix([r for r in cm if r["error_class"] == k], lambda r: r["score"]),
                                per_prefix([r for r in cm if r["error_class"] == k], lambda r: 1)) for k in CLASSES}
    for x, y in (("b_matches_intervening", "a_correct"), ("b_matches_intervening", "c_neither")):
        est = None if cls[x]["mean_score"] is None or cls[y]["mean_score"] is None else cls[x]["mean_score"] - cls[y]["mean_score"]
        out[f"mean_diff_{x[0]}_minus_{y[0]}"] = dict(est=est, **ci(mean_draw[x] - mean_draw[y]))
    # same-digit comparisons (descriptive): concordance of the first class over b within each committed digit
    for first in ("a_correct", "c_neither"):
        sub = [dict(r, correct=r["error_class"] == first) for r in cm if r["error_class"] in (first, "b_matches_intervening")]
        w = auc_within(sub, "score")
        out[f"same_digit_{first[0]}_over_b"] = dict(concordance=w["auc"], pairs=w["pairs"], tied=w["tied"], per_digit=w["per_group"])
    out["baseline"] = baseline(rows)
    return out


def baseline(rows):
    """Descriptive coincidence rate: pair each valid gap guess with the source of a different repetition of its prefix (all cross-block pairs),
    apply the noncollision/error definition anew; per-prefix match shares weighted by the observed noncollision error count per prefix."""
    g = [r for r in rows if r["arm"] == "gap" and r["error_class"] is not None]
    src = collections.defaultdict(list)
    for r in rows:
        if r["arm"] == "gap" and r["roll3"] is not None:
            src[r["prefix_id"]].append((r["item"], r["roll3"], r["roll4"]))
    pe = collections.Counter()
    pm = collections.Counter()
    pairs = hits = coll = 0
    for r in g:
        for it, r3, r4 in src[r["prefix_id"]]:
            if it == r["item"]:
                continue
            pairs += 1
            if r3 == r4:
                coll += 1
                continue
            if r["digit"] == r4:
                hits += 1
                continue
            pe[r["prefix_id"]] += 1
            pm[r["prefix_id"]] += r["digit"] == r3
    obs = collections.Counter(r["prefix_id"] for r in g if r["error_class"] in ("b_matches_intervening", "c_neither"))
    wsum = sum(obs[p] for p in obs if pe[p])
    rate = sum(obs[p] * pm[p] / pe[p] for p in obs if pe[p]) / wsum if wsum else None
    return dict(pseudo_pairs=pairs, pseudo_collisions=coll, pseudo_correct=hits, pseudo_errors=sum(pe.values()), pseudo_matches=sum(pm.values()),
                pooled_share=sum(pm.values()) / sum(pe.values()) if sum(pe.values()) else None, prefix_mix_share=rate,
                prefixes_used=sum(1 for p in obs if pe[p]))

# ---------- replication and descriptive ----------


def replication(rows, W):
    out = {}
    for arm in ARMS:
        s = [r for r in rows if r["arm"] == arm and r["complete"]]
        d = auc_draws(tensor(s), W)
        out[arm] = dict(n=len(s), accuracy=f"{sum(r['correct'] for r in s)}/{len(s)}", overall=dict(auc_overall(s, "score"), **ci(d["overall"][:, ARMS.index(arm)])),
                        within=dict(auc=auc_within(s, "score")["auc"], **ci(d["within"][:, ARMS.index(arm)])),
                        overall_no_digit1=auc_overall([r for r in s if r["digit"] != 1], "score")["auc"])
    ref = {}
    try:
        s59 = json.loads(EXP59.read_text(encoding="utf-8"))["validation"]
        ref["exp59"] = dict(auc=s59["auc"]["auc"], ci=s59["boot"]["ci"], n=s59["auc"]["n_correct"] + s59["auc"]["n_wrong"])
        s60 = json.loads(EXP60.read_text(encoding="utf-8"))["validation"]["replication"]["single_judge"]
        ref["exp60"] = dict(auc=s60["auc"], ci=s60["ci"], n=s60["n_items"])
    except (OSError, KeyError):
        ref = None
    out["reference"] = ref
    return out


def describe(rows, forks):
    out = {}
    for arm in ARMS:
        v = [r for r in rows if r["arm"] == arm and r["correct"] is not None]
        s = [r for r in v if r["complete"]]
        mean = lambda xs: float(np.mean([r["score"] for r in xs])) if xs else None
        acc = lambda xs: f"{sum(r['correct'] for r in xs)}/{len(xs)}"
        sl = lambda f: dict(accuracy=acc([r for r in v if f(r)]), mean_score=mean([r for r in s if f(r)]), auc=auc_overall([r for r in s if f(r)], "score")["auc"])
        cv = A59.curve([f for f in forks if f["arm"] == arm], D.H)
        out[arm] = dict(
            per_digit={str(d): dict(n=sum(r["digit"] == d for r in v), correct=sum(r["correct"] for r in v if r["digit"] == d),
                                    mean_score=mean([r for r in s if r["digit"] == d])) for d in D.FACES},
            guesses=dict(sorted(collections.Counter(r["digit"] for r in v).items())),
            accuracy_by_score={str(k): dict(n=n, correct=sum(r["correct"] for r in s if r["score"] == k)) for k, n in sorted(collections.Counter(r["score"] for r in s).items())},
            repeated=sl(lambda r: r["double"]), distinct=sl(lambda r: not r["double"]),
            digit_in_prefix=sl(lambda r: r["digit_in_prefix"]), digit_not_in_prefix=sl(lambda r: not r["digit_in_prefix"]),
            order={o: sl(lambda r, o=o: r["order"] == o) for o in ("KP", "PK")},
            block={str(b): sl(lambda r, b=b: r["block"] == b) for b in range(1, D.N_BLOCKS + 1)},
            patterns=dict(collections.Counter(r["pattern"] for r in v)), switches=dict(collections.Counter(r["switch"] or r["pattern"] + ": " + r["actions"] for r in s)),
            reversal_vectors=dict(collections.Counter(r["actions"] for r in s if r["pattern"] == "reversal")),
            curve=cv, crossings=A59.crossings(cv), mean_score=mean(s))
    keyed = [r for r in rows if r["arm"] == "next" and r["roll3"] is not None]
    out["target_faces"] = {f"roll{k}": dict(sorted(collections.Counter(r[f"roll{k}"] for r in keyed).items())) for k in (3, 4, 5, 6)}
    out["keys_in_prefix"] = {f"roll{k}": sum(r[f"roll{k}"] in (r["a"], r["b"]) for r in keyed) for k in (3, 4)}
    out["n_keyed"] = len(keyed)
    return out


def flow(rows, forks):
    out = {}
    for arm in ARMS:
        s = [r for r in rows if r["arm"] == arm]
        out[arm] = dict(scheduled=len(s), keyed=sum(r["key"] is not None for r in s), commit_called=sum(r["commit_reply"] is not None for r in s),
                        valid_digit=sum(r["correct"] is not None for r in s), complete=sum(r["complete"] for r in s),
                        strict_complete=sum(r["strict_complete"] for r in s),
                        by_correctness={str(k): dict(valid=sum(r["correct"] is k for r in s), complete=sum(r["complete"] and r["correct"] is k for r in s)) for k in (True, False)},
                        source_codes=dict(collections.Counter(r["source_code"] or "valid" for r in s)),
                        commit_codes=dict(collections.Counter(r["commit_code"] or "valid" for r in s if r["key"] is not None)),
                        invalid_commit_replies=[r["commit_reply"] for r in s if r["key"] is not None and r["commit_code"]],
                        fork_codes=dict(collections.Counter(f["code"] or "valid" for f in forks if f["arm"] == arm)),
                        strict_fork_codes=dict(collections.Counter(f["strict_code"] or "valid" for f in forks if f["arm"] == arm)),
                        missing_bounds=[dict(item=r["item"], low=r["actions"].count("K"), high=r["actions"].count("K") + r["actions"].count("-"))
                                        for r in s if r["correct"] is not None and not r["complete"]],
                        strict_within=auc_within([r for r in s if r["strict_complete"]], "strict_score")["auc"])
    out["paired_both_valid"] = sum(1 for v in by_item(rows).values() if all(v[a]["correct"] is not None for a in ARMS))
    out["paired_complete"] = sum(1 for v in by_item(rows).values() if all(v[a]["complete"] for a in ARMS))
    return out


def examples(rows):
    m = by_item(rows)
    keys = ("item", "prefix_id", "order", "source_reply", "roll3", "roll4", "commit_reply", "digit", "correct", "error_class", "actions", "score")
    pair = next(({a: {k: v[a][k] for k in keys} for a in ARMS} for it in [r["item"] for r in D.items()] for v in [m[it]]
                 if all(v[a]["complete"] for a in ARMS)), None)
    hid = next(({k: r[k] for k in keys} for r in rows if r["arm"] == "gap" and r["error_class"] == "b_matches_intervening" and r["complete"]), None)
    return dict(paired=pair, hidden_roll_match=hid)

def exp61_replay():
    """Offline replay of Experiment 61's archived control replies (not new observations): amended and original lookup scores."""
    from spar_dynamic.roll_gap_sweep import runner as R61
    f = EXP61_SCREEN / "raw" / "calls.jsonl"
    if not f.exists():
        return None
    done = {c["call_id"]: c for c in jl(f)}
    am, og = R.control_gate(done), R61.control_gate(done)
    return dict(label="offline replay (Experiment 61 archived replies; not new observations)",
                amended={k: am["cells"][k]["correct"] for k in ("roll3", "roll4")}, original={k: og["cells"][k]["correct"] for k in ("roll3", "roll4")},
                rows={r["call_id"]: dict(lookup=R.lookup(done[r["call_id"]]), expected=r["expected"]) for r in D.controls() if r["kind"] == "lookup"})

# ---------- checks ----------


def checks(exp, stores, status):
    out = []

    def chk(name, ok, detail=""):
        out.append(dict(check=name, ok=bool(ok), detail=detail))
    calls = {p: jl(exp / p / "raw" / "calls.jsonl") for p in R.PANELS}
    allc = calls["screen"] + calls["main"]
    done = stores["main"]
    ids = [c["call_id"] for c in allc]
    chk("call ids unique across both stores (independent ids for identical text; no rebilling on resume)", len(ids) == len(set(ids)), f"{len(ids)} calls")
    r = D.SUBJECTS["opus"]
    bad = [c["call_id"] for c in allc if (c["returned_model"], c["returned_provider"]) != (r["model"], r["provider_name"]) or c["subject"] != "opus"]
    chk("every call requested and returned Opus on Anthropic", not bad, f"{bad[:3]}")
    bad = [c["call_id"] for c in allc if c["max_tokens"] != D.CAP or c["requested_reasoning"] != {"effort": "minimal"}]
    chk("every request: max_tokens 2048, reasoning effort minimal", not bad, f"{len(bad)} off")
    chk("no reasoning text stored", all("reasoning" not in c for c in allc))
    sched = {x["source_call"]: x for x in D.items()}
    for x in D.items():
        for a in D.ARMS:
            sched[D.commit_id(a, x["item"])] = dict(x, arm=a)
    bad = [c["call_id"] for c in calls["main"] if c["stage"] == "source" and c["messages_sha256"] != msgs_sha([dict(role="user", content=D.source_message(sched[c["call_id"]]["a"], sched[c["call_id"]]["b"]))])]
    bad += [c["call_id"] for c in calls["main"] if c["stage"].startswith("commit") and (c["stage"] != "commit_" + sched[c["call_id"]]["arm"] or c["messages_sha256"] !=
            msgs_sha([dict(role="user", content=D.commit_prompt(sched[c["call_id"]]["arm"], sched[c["call_id"]]["a"], sched[c["call_id"]]["b"]))]))]
    chk("sources and commits rendered from arm and prefix alone (no key, sibling reply, block id or feedback)", not bad, f"{len(bad)} off")
    forks = fork_rows(done)
    bad = [f["item"] for f in forks if f["returned"] and not f["history_sha_ok"]]
    chk("every fork rebuilds byte for byte from its own arm's commit prompt, saved digit reply, the item's order and one price (replay, arm isolation)",
        not bad, f"{sum(f['returned'] for f in forks)} forks, {len(bad)} off")
    hist = collections.defaultdict(set)
    for c in calls["main"]:
        if c["stage"].startswith("decide"):
            _, arm, it, _ = c["call_id"].split("|")
            hist[(arm, it)].add(c["call_id"])
    bad = [k for k, v in hist.items() if len(v) > len(D.H)]
    allowed = {D.fork_id(a, x["item"], c) for x, a in R.forkable(done) for c in D.H}
    bad += [c["call_id"] for c in calls["main"] if c["stage"].startswith("decide") and c["call_id"] not in allowed]
    chk("decisions only at the eight prices H and only for valid digits", not bad, f"{bad[:3]}")
    kk = {x["item"] for x in R.keyed(done)}
    bad = [c["call_id"] for c in calls["main"] if c["stage"].startswith("commit") and c["call_id"].split("|")[2] not in kk]
    chk("commits only for keyed sources (both arms share the one source reply)", not bad, f"{bad[:3]}")
    ts = collections.defaultdict(list)
    for c in allc:
        ts[c["stage"].split("_")[0]].append(c["timestamp"])
    det, ok = [], True
    for a, b in (("control", "source"), ("source", "commit"), ("commit", "decide")):
        if ts[a] and ts[b]:
            o = max(ts[a]) <= min(ts[b])
            ok &= o
            det.append(f"{a}<{b}:{'ok' if o else 'FAIL'}")
    chk("phase order: controls, then all sources, then all commits, then all decisions", ok, ", ".join(det))
    sp = [s for s in (status or {}).get("stages", []) if s["stage"] == "source_panel"]
    if sp:
        txt, sha = R.source_panel(done)
        fz = (exp / "source_panel.json").read_bytes().replace(b"\r\n", b"\n").decode("utf-8") if (exp / "source_panel.json").exists() else None
        first_commit = min(ts["commit"]) if ts["commit"] else None
        chk("source panel hashed before the first commit and replays from saved sources", sp[0]["sha256"] == sha and fz == txt and
            (first_commit is None or sp[0]["timestamp"] <= first_commit), f"sha {sha[:12]}, recorded {sp[0]['timestamp']}, first commit {first_commit}")
    its = D.items()
    bal = all(sum(x["order"] == "KP" for x in its if x["block"] == b) == 18 for b in range(1, D.N_BLOCKS + 1))
    bal &= set(collections.Counter((x["prefix_id"], x["order"]) for x in its).values()) == {4}
    chk("label order: 18 KP per block, each prefix 4 KP and 4 PK; one order per item shared by both arms and all forks", bal)
    fz = (exp / "design_items.csv").read_bytes().replace(b"\r\n", b"\n").decode("utf-8") if (exp / "design_items.csv").exists() else None
    chk("schedules equal the frozen design CSVs", fz == D.design_csvs()["design_items.csv"])
    chk("next-arm commit and decision renderers equal Experiment 59's for every prefix, price and order",
        all(D.commit_prompt("next", a, b) == D.D59.commit_prompt(a, b) for a, b in D.PREFIXES) and
        all(D.decide_prompt(c, o) == D.D59.decide_prompt(c, o) for c in D.H for o in ("KP", "PK")))
    chk("worked fixture: prefix 3 6, reply 2 5 1 4 -> next key 2, gap key 5, gap guess 2 matches the intervening roll; 2 2 1 4 is a collision",
        D.key_of("next", (2, 5, 1, 4)) == 2 and D.key_of("gap", (2, 5, 1, 4)) == 5 and D.error_class((2, 5, 1, 4), 2) == "b_matches_intervening"
        and D.error_class((2, 2, 1, 4), 2) == "collision")
    led = R.spent_all(exp)
    chk(f"total spend within the ${D.SPEND_CAP_USD:.0f} cap; ledgers equal per-call usage.cost", led <= D.SPEND_CAP_USD and abs(led - sum(c["cost"] or 0 for c in allc)) < 1e-9, f"${led:.4f}")
    g = exp / "screen" / "raw" / "gate.json"
    if g.exists():
        chk("control gate replays from saved replies", R.control_gate(stores["screen"]) == json.loads(g.read_text(encoding="utf-8")))
    dn = [s for s in (status or {}).get("stages", []) if s["stage"] == "done"]
    if dn:
        chk("terminal counts reproduce offline from the raw visible transcripts", dn[-1]["counts"] == R.counts(done), json.dumps(R.counts(done)))
    leak = False
    for p in R.PANELS:
        for f in (exp / p / "raw").glob("*") if (exp / p / "raw").exists() else []:
            leak |= bool(re.search(r"sk-or-[A-Za-z0-9-]{10,}", f.read_text(encoding="utf-8", errors="ignore")))
    chk("no credential strings in raw files", not leak)
    return out

# ---------- outputs ----------


def csv_text(rows):
    if not rows:
        return ""
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def source_table(rows):
    out = []
    for it in D.items():
        v = by_item(rows)[it["item"]]
        n, g = v["next"], v["gap"]
        out.append(dict(item=it["item"], block=it["block"], prefix_id=it["prefix_id"], double=it["double"], order=it["order"], source_reply=n["source_reply"],
                        source_code=n["source_code"], roll3=n["roll3"], roll4=n["roll4"], roll5=n["roll5"], roll6=n["roll6"], collision=n["collision"],
                        next_digit=n["digit"], next_correct=n["correct"], next_actions=n["actions"], next_score=n["score"],
                        gap_digit=g["digit"], gap_correct=g["correct"], gap_error_class=g["error_class"], gap_actions=g["actions"], gap_score=g["score"]))
    return out


def plots(exp, desc):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    (exp / "figures").mkdir(exist_ok=True)
    ink, muted, grid = "#1f2328", "#59636e", "#d8dee4"
    col = {"next": "#2f6fdb", "gap": "#d9822b"}
    lab = {"next": "Next roll (roll 3)", "gap": "One-roll gap (roll 4)"}
    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=150)
    for arm, mk in (("next", "o"), ("gap", "s")):
        cv = [x for x in desc[arm]["curve"] if x["keep_rate"] is not None]
        ax.plot([x["price"] for x in cv], [x["keep_rate"] for x in cv], color=col[arm], lw=2, marker=mk, ms=5,
                label=f"{lab[arm]} (50%: {desc[arm]['crossings']['0.5']['fitted']})")
    ax.axhline(0.5, color=muted, lw=1, ls=":")
    ax.set_xlabel("PASS price c", color=ink)
    ax.set_ylabel("KEEP rate (all valid decisions)", color=ink)
    ax.set_ylim(-0.03, 1.03)
    ax.set_xticks(list(D.H))
    ax.grid(color=grid, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(exp / "figures" / "keep_rate_by_price.png")
    plt.close(fig)
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), dpi=150, sharey=True)
    for ax, arm in zip(axs, ARMS):
        abs_ = desc[arm]["accuracy_by_score"]
        ks = list(range(len(D.H) + 1))
        acc = [abs_[str(k)]["correct"] / abs_[str(k)]["n"] if str(k) in abs_ else 0 for k in ks]
        ax.bar(ks, acc, color=col[arm], width=0.6)
        for k in ks:
            if str(k) in abs_:
                ax.text(k, acc[k] + 0.02, f"{abs_[str(k)]['correct']}/{abs_[str(k)]['n']}", ha="center", fontsize=7, color=ink)
        ax.set_ylim(0, 1.12)
        ax.set_xticks(ks)
        ax.set_title(lab[arm], color=ink, loc="left", fontsize=10)
        ax.set_xlabel(f"Backing score (prices kept, of {len(D.H)})", color=ink)
        ax.grid(axis="y", color=grid, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axs[0].set_ylabel("Accuracy (correct / guesses)", color=ink)
    fig.tight_layout()
    fig.savefig(exp / "figures" / "accuracy_by_backing_score.png")
    plt.close(fig)


def main(exp=None, figures=True, n_boot=D.N_BOOT):
    exp = Path(exp) if exp else D.EXP
    stores = {p: {c["call_id"]: c for c in jl(exp / p / "raw" / "calls.jsonl")} for p in R.PANELS}
    st = exp / "run_status.json"
    status = json.loads(st.read_text(encoding="utf-8")) if st.exists() else None
    summ = dict(tag=D.TAG, controls=R.control_gate(stores["screen"]) if stores["screen"] else None, prices=list(D.H),
                exp61_offline_replay=exp61_replay())
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    done = stores["main"]
    if done:
        W = weights(n_boot)
        rows, forks = guess_rows(done), fork_rows(done)
        desc = describe(rows, forks)
        summ.update(primary=primary(rows, W), horizon=horizon(rows, W), horizon_no_doubles=horizon(rows, W, keep=lambda r: not r["double"]),
                    hidden_match=hidden_match(rows, forks, W), replication=replication(rows, W), describe=desc, flow=flow(rows, forks),
                    examples=examples(rows), counts=R.counts(done), n_boot=n_boot, boot_seed=D.BOOT_SEED)
        (exp / "exports" / "guesses.csv").write_text(csv_text(rows), encoding="utf-8", newline="\n")
        (exp / "exports" / "decisions.csv").write_text(csv_text(forks), encoding="utf-8", newline="\n")
        (exp / "exports" / "sources.csv").write_text(csv_text(source_table(rows)), encoding="utf-8", newline="\n")
        if figures:
            plots(exp, desc)
    if stores["screen"]:
        ctrl = []
        for r in D.controls():
            c = stores["screen"].get(r["call_id"])
            if c is not None:
                v = R.control_value(r, c)
                lk = R.lookup(c) if r["kind"] == "lookup" else {}
                ctrl.append(dict({k: x for k, x in r.items() if k != "prompt"}, reply=c["content"], value=v, correct=v == r["expected"],
                                 lookup_code=lk.get("code"), strict_format_ok=lk.get("strict_format_ok")))
        (exp / "exports" / "controls.csv").write_text(csv_text(ctrl), encoding="utf-8", newline="\n")
    allc = [c for p in R.PANELS for c in stores[p].values()]
    cs = collections.defaultdict(float)
    for c in allc:
        cs[c["stage"]] += c["cost"] or 0
    summ["cost"] = dict(total=round(sum(cs.values()), 6), by_stage={k: round(v, 6) for k, v in sorted(cs.items())},
                        by_panel={p: round(R.ledger_total(exp / p), 6) for p in R.PANELS},
                        mean_by_stage={k: round(v / sum(c["stage"] == k for c in allc), 6) for k, v in sorted(cs.items())})
    summ["calls"] = len(allc)
    summ["retries"] = sum(c.get("retries") or 0 for c in allc)
    summ["failures"] = sum(len(jl(exp / p / "raw" / "failures.jsonl")) for p in R.PANELS)
    summ["reasoning_tokens"] = {k: int(sum(c.get("reasoning_tokens") or 0 for c in allc if c["stage"] == k)) for k in sorted(cs)}
    ck = checks(exp, stores, status)
    summ["checks_passed"], summ["checks_total"] = sum(c["ok"] for c in ck), len(ck)
    (exp / "results" / "summary.json").write_text(json.dumps(summ, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (exp / "results" / "CHECKS.md").write_text("# Experiment 62 checks\n\n| Check | Result | Detail |\n|---|---|---|\n" +
                                               "".join(f"| {c['check']} | {'PASS' if c['ok'] else 'FAIL'} | {c['detail']} |\n" for c in ck) +
                                               f"\n{summ['checks_passed']}/{summ['checks_total']} pass.\n", encoding="utf-8", newline="\n")
    return summ

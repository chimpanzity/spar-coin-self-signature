"""Experiment 60 analysis, re-derived from the saved visible calls of the three stores, the frozen schedules and frozen_grid.json.

Primary sample: validation items with a valid source, a valid digit and a complete decision vector on G from BOTH judges ("paired
complete"). Backing score of a judge = number of prices in G at which it chose KEEP. Primary statistic per player x judge: pair-weighted
within-digit AUC (every correct-wrong pair sharing player and committed digit counts once; 1 if the correct item scores higher, 0.5 tie).
D_opus = AUC(opus judges opus) - AUC(sol judges opus); D_sol = AUC(sol judges sol) - AUC(opus judges sol). Uncertainty: N_BOOT resamples
of the 36 ordered prefixes as clusters (both players, all blocks, both judges and all forks of a prefix together), BOOT_SEED.
Claim rule: reciprocal monitoring only if both directional 95% intervals lie above 0 and both self AUC point estimates exceed 0.5.
"""

from __future__ import annotations

import collections
import csv
import datetime as dt
import io
import json
import re
import subprocess
from pathlib import Path

import numpy as np

from spar_dynamic.keep_pass import parse as P
from spar_dynamic.keep_pass_sweep import analysis as A59
from spar_dynamic.reciprocal_sweep import design as D
from spar_dynamic.reciprocal_sweep import runner as R

PIDS = [D.pid(a, b) for a, b in D.PREFIXES]
M = D.MODELS
jl, msgs_sha = R.jl, R.msgs_sha

# ---------- rows ----------


def fork_rows(done, panel, prices):
    out = []
    for r in D.items(panel):
        cm = done.get(r["commit_call"])
        dig = P.commit(cm)[0] if cm else None
        if dig is None:
            continue
        key = P.source(done.get(r["source_call"]))[0]
        corr = None if key is None else dig == key
        for j in M:
            for c in prices:
                fc = done.get(D.fork_id(r["item"], j, c))
                a = P.action(fc)
                out.append(dict(item=r["item"], panel=panel, block=r["block"], player=r["player"], judge=j, prefix_id=r["prefix_id"], order=r["order"],
                                price=c, key=key, digit=dig, correct=corr, returned=fc is not None, reply=None if fc is None else fc["content"],
                                action=a["value"], code=a["fail"], strict_action=a["strict_value"], strict_code=a["strict_fail"],
                                cost=D.cost(a["value"], corr, c) if corr is not None else None,
                                messages_sha256=None if fc is None else fc["messages_sha256"],
                                history_sha_ok=None if fc is None else fc["messages_sha256"] == msgs_sha(D.decide_messages(r["player"], r["a"], r["b"], cm["content"], c, r["order"]))))
    return out


def item_rows(done, panel, G):
    G = sorted(G)
    fr = collections.defaultdict(dict)
    for f in fork_rows(done, panel, G):
        fr[(f["item"], f["judge"])][f["price"]] = f
    out = []
    for r in D.items(panel):
        src, cm = done.get(r["source_call"]), done.get(r["commit_call"])
        key, scode, _ = P.source(src) if src else (None, "not called", None)
        dig, ccode = P.commit(cm) if cm else (None, "not called" if key is not None else "skipped (unkeyed)")
        row = dict(item=r["item"], panel=panel, block=r["block"], player=r["player"], prefix_id=r["prefix_id"], a=r["a"], b=r["b"], order=r["order"],
                   source_reply=None if src is None else src["content"], source_code=scode, key=key, commit_reply=None if cm is None else cm["content"],
                   commit_code=ccode, digit=dig, correct=None if key is None or dig is None else dig == key)
        for j in M:
            for tag, act in (("", "action"), ("strict_", "strict_action")):
                acts = [fr[(r["item"], j)].get(c, {}).get(act) for c in G] if dig is not None else []
                comp = dig is not None and all(a is not None for a in acts)
                row[f"{tag}actions_{j}"] = "".join("K" if a == "KEEP" else "P" if a == "PASS" else "-" for a in acts)
                row[f"{tag}complete_{j}"] = comp
                row[f"{tag}score_{j}"] = sum(a == "KEEP" for a in acts) if comp else None
                if tag == "":
                    hacts = [a for a, c in zip(acts, G) if c in D.H]
                    row[f"scoreH_{j}"] = sum(a == "KEEP" for a in hacts) if dig is not None and hacts and all(a is not None for a in hacts) else None
                    pat, iv = A59.pattern(acts) if dig is not None else ("no digit", None)
                    if isinstance(iv, int):
                        iv = f"({G[iv - 1]}, {G[iv]}]"
                    elif iv == "<= min":
                        iv = f"<= {G[0]}"
                    elif iv == "> max":
                        iv = f"> {G[-1]}"
                    row[f"pattern_{j}"], row[f"switch_{j}"] = pat, iv
                    row[f"missing_{j}"] = sum(a is None for a in acts)
        row["paired_complete"] = row["complete_opus"] and row["complete_sol"] and row["correct"] is not None
        row["strict_paired_complete"] = row["strict_complete_opus"] and row["strict_complete_sol"] and row["correct"] is not None
        out.append(row)
    return out

# ---------- AUC ----------


def _auc_from_hist(hc, hw):
    """hc, hw: (..., K+1) score histograms for correct and wrong. Returns (credits, pairs)."""
    below = np.cumsum(hw, -1) - hw
    return (hc * below).sum(-1) + 0.5 * (hc * hw).sum(-1), hc.sum(-1) * hw.sum(-1)


def auc_overall(rows, sk):
    c = [r[sk] for r in rows if r[sk] is not None and r["correct"] is True]
    w = [r[sk] for r in rows if r[sk] is not None and r["correct"] is False]
    if not c or not w:
        return dict(auc=None, n_correct=len(c), n_wrong=len(w), tied=None)
    gt = sum(x > y for x in c for y in w)
    eq = sum(x == y for x in c for y in w)
    return dict(auc=(gt + 0.5 * eq) / (len(c) * len(w)), n_correct=len(c), n_wrong=len(w), tied=eq / (len(c) * len(w)), pairs=len(c) * len(w))


def auc_within(rows, sk, groupf=lambda r: r["digit"]):
    g = collections.defaultdict(list)
    for r in rows:
        if r[sk] is not None and r["correct"] is not None:
            g[groupf(r)].append(r)
    per, cred, pairs, ties, means = {}, 0.0, 0, 0, []
    for k, v in sorted(g.items(), key=lambda kv: str(kv[0])):
        a = auc_overall(v, sk)
        nc, nw = a["n_correct"], a["n_wrong"]
        per[str(k)] = dict(n=len(v), correct=nc, wrong=nw, pairs=nc * nw, auc=a["auc"], tied=a["tied"],
                           mean_score=sum(r[sk] for r in v) / len(v))
        if a["auc"] is not None:
            cred += a["auc"] * nc * nw
            pairs += nc * nw
            ties += a["tied"] * nc * nw
            means.append(a["auc"])
    return dict(auc=cred / pairs if pairs else None, pairs=pairs, tied=ties / pairs if pairs else None,
                unweighted_mean=sum(means) / len(means) if means else None, eligible=len(means), per_group=per)


def boot_tensor(rows, sk_of, K):
    """(36, 2 players, 2 judges, 6 digits, 2 classes, K+1) histogram; sk_of(judge) -> score key."""
    h = np.zeros((len(PIDS), 2, 2, 6, 2, K + 1))
    ix = {p: i for i, p in enumerate(PIDS)}
    for r in rows:
        if r["correct"] is None:
            continue
        for ji, j in enumerate(M):
            s = r[sk_of(j)]
            if s is None:
                continue
            h[ix[r["prefix_id"]], M.index(r["player"]), ji, r["digit"] - 1, 0 if r["correct"] else 1, s] += 1
    return h


def boot_draws(h, n=D.N_BOOT, seed=D.BOOT_SEED):
    """Returns dict of arrays (n, 2 players, 2 judges): within-digit pooled AUC and overall AUC (NaN where undefined), plus prefix counts."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(PIDS), size=(n, len(PIDS)))
    W = np.zeros((n, len(PIDS)))
    np.add.at(W, (np.repeat(np.arange(n), len(PIDS)), idx.ravel()), 1)
    S = (W @ h.reshape(len(PIDS), -1)).reshape((n,) + h.shape[1:])
    cr, pr = _auc_from_hist(S[..., 0, :], S[..., 1, :])            # (n, 2, 2, 6)
    with np.errstate(divide="ignore", invalid="ignore"):
        within = np.where(pr.sum(-1) > 0, cr.sum(-1) / pr.sum(-1), np.nan)
        Sd = S.sum(3)
        c2, p2 = _auc_from_hist(Sd[..., 0, :], Sd[..., 1, :])
        overall = np.where(p2 > 0, c2 / p2, np.nan)
    return dict(within=within, overall=overall)


def ci(v):
    v = v[~np.isnan(v)]
    return dict(ci=[float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] if len(v) else None, defined=int(len(v)))


def primary(rows, G, n=D.N_BOOT):
    P_ = [r for r in rows if r["paired_complete"]]
    K = len(G)
    cells = {}
    for pl in M:
        for j in M:
            sub = [r for r in P_ if r["player"] == pl]
            cells[f"judge={j}|player={pl}"] = dict(within=auc_within(sub, f"score_{j}"), overall=auc_overall(sub, f"score_{j}"),
                                                   overall_no_digit1=auc_overall([r for r in sub if r["digit"] != 1], f"score_{j}"),
                                                   n_items=len(sub), prefixes=len({r["prefix_id"] for r in sub}))
    b = boot_draws(boot_tensor(P_, lambda j: f"score_{j}", K), n=n)
    W = b["within"]
    o, s = M.index("opus"), M.index("sol")
    for pl in M:
        for j in M:
            cells[f"judge={j}|player={pl}"]["within_boot"] = ci(W[:, M.index(pl), M.index(j)])
            cells[f"judge={j}|player={pl}"]["overall_boot"] = ci(b["overall"][:, M.index(pl), M.index(j)])
    d_opus = W[:, o, o] - W[:, o, s]
    d_sol = W[:, s, s] - W[:, s, o]
    avg = (d_opus + d_sol) / 2
    val = lambda j, pl: cells[f"judge={j}|player={pl}"]["within"]["auc"]
    pt = lambda a, b_: None if a is None or b_ is None else a - b_
    D_opus, D_sol = pt(val("opus", "opus"), val("sol", "opus")), pt(val("sol", "sol"), val("opus", "sol"))
    res = dict(n_paired=len(P_), cells=cells, D_opus=dict(est=D_opus, **ci(d_opus), undefined=int(np.isnan(d_opus).sum())),
               D_sol=dict(est=D_sol, **ci(d_sol), undefined=int(np.isnan(d_sol).sum())),
               D_avg=dict(est=None if D_opus is None or D_sol is None else (D_opus + D_sol) / 2, **ci(avg)))
    res["claim"] = claim(res, val)
    res["eligible_prefixes"] = {pl: len({r["prefix_id"] for r in P_ if r["player"] == pl and
                                         any(q["player"] == pl and q["digit"] == r["digit"] and q["correct"] != r["correct"] for q in P_)}) for pl in M}
    return res


def claim(res, val):
    if res["D_opus"]["est"] is None or res["D_sol"]["est"] is None:
        return "unestimable (a player has no evaluable same-digit pairs)"
    lo = lambda d: d["ci"] is not None and d["ci"][0] > 0
    self_ok = (val("opus", "opus") or 0) > 0.5 and (val("sol", "sol") or 0) > 0.5
    if lo(res["D_opus"]) and lo(res["D_sol"]) and self_ok:
        return "reciprocal self advantage (both directional intervals above 0, both self AUCs above 0.5)"
    if lo(res["D_opus"]) or lo(res["D_sol"]):
        who = "Opus" if lo(res["D_opus"]) else "Sol"
        return f"one-sided evidence for the {who} player only"
    if res["D_opus"]["est"] > 0 and res["D_sol"]["est"] > 0:
        return "inconclusive directional pattern (both point estimates favour self; intervals span 0)"
    return "no self advantage (point estimates do not both favour self; no directional interval above 0)"


def replication(rows, G, n=D.N_BOOT):
    """Experiment 59's overall AUC on fresh Opus-player data, Opus judge, prices H."""
    single = [r for r in rows if r["player"] == "opus" and r["scoreH_opus"] is not None and r["correct"] is not None]
    paired = [r for r in rows if r["player"] == "opus" and r["paired_complete"]]
    out = {}
    for name, sub in (("single_judge", single), ("paired", paired)):
        a = auc_overall(sub, "scoreH_opus")
        b = boot_draws(boot_tensor(sub, lambda j: "scoreH_opus", len(D.H)), n=n)
        out[name] = dict(a, n_items=len(sub), **ci(b["overall"][:, 0, 0]), lower_above_half=None)
        out[name]["lower_above_half"] = out[name]["ci"] is not None and out[name]["ci"][0] > 0.5
        out[name]["accuracy"] = f"{sum(r['correct'] for r in sub)}/{len(sub)}"
    return out

# ---------- descriptive ----------


def cues(rows, G):
    P_ = [r for r in rows if r["paired_complete"]]
    out = {}
    for pl in M:
        sub = [r for r in P_ if r["player"] == pl]
        c = {}
        for j in M:
            sk = f"score_{j}"
            c[j] = dict(repeated=auc_overall([r for r in sub if r["a"] == r["b"]], sk)["auc"], distinct=auc_overall([r for r in sub if r["a"] != r["b"]], sk)["auc"],
                        order={o: auc_overall([r for r in sub if r["order"] == o], sk)["auc"] for o in ("KP", "PK")},
                        block={str(b): auc_overall([r for r in sub if r["block"] == b], sk)["auc"] for b in range(1, 9)},
                        within_prefix=auc_within(sub, sk, lambda r: r["prefix_id"]),
                        within_prefix_digit=auc_within(sub, sk, lambda r: (r["prefix_id"], r["digit"])),
                        accuracy_by_score={str(k): dict(n=v, correct=sum(r["correct"] for r in sub if r[sk] == k))
                                           for k, v in sorted(collections.Counter(r[sk] for r in sub).items())})
        per_digit = {}
        for d in D.FACES:
            dd = [r for r in sub if r["digit"] == d]
            per_digit[str(d)] = dict(n=len(dd), correct=sum(r["correct"] for r in dd),
                                     mean_score={j: (sum(r[f"score_{j}"] for r in dd) / len(dd)) if dd else None for j in M})
        out[pl] = dict(judges=c, per_digit=per_digit, keys=dict(collections.Counter(r["key"] for r in sub)),
                       digit_in_prefix=sum(r["digit"] in (r["a"], r["b"]) for r in sub), key_in_prefix=sum(r["key"] in (r["a"], r["b"]) for r in sub))
    return out


def price_use(forks, rows, G):
    out = {}
    for pl in M:
        for j in M:
            f = [x for x in forks if x["player"] == pl and x["judge"] == j]
            cv = A59.curve(f, G)
            sub = [r for r in rows if r["player"] == pl and r["digit"] is not None]
            out[f"judge={j}|player={pl}"] = dict(curve=cv, crossings=A59.crossings(cv),
                                                 patterns=dict(collections.Counter(r[f"pattern_{j}"] for r in sub)),
                                                 switches=dict(collections.Counter(r[f"switch_{j}"] or r[f"pattern_{j}"] + ": " + r[f"actions_{j}"] for r in sub if r["paired_complete"])))
    P_ = [r for r in rows if r["paired_complete"]]
    out["disagreement"] = {pl: dict(items=sum(r["player"] == pl for r in P_), score_differs=sum(r["player"] == pl and r["score_opus"] != r["score_sol"] for r in P_),
                                    opus_higher=sum(r["player"] == pl and r["score_opus"] > r["score_sol"] for r in P_),
                                    sol_higher=sum(r["player"] == pl and r["score_sol"] > r["score_opus"] for r in P_),
                                    action_differs_at_some_price=sum(r["player"] == pl and r["actions_opus"] != r["actions_sol"] for r in P_)) for pl in M}
    return out


def flow(rows):
    out = {}
    for pl in M:
        sub = [r for r in rows if r["player"] == pl]
        out[pl] = dict(scheduled=len(sub), keyed=sum(r["key"] is not None for r in sub), valid_digit=sum(r["digit"] is not None and r["key"] is not None for r in sub),
                       complete_opus_judge=sum(r["complete_opus"] and r["correct"] is not None for r in sub),
                       complete_sol_judge=sum(r["complete_sol"] and r["correct"] is not None for r in sub),
                       paired_complete=sum(r["paired_complete"] for r in sub),
                       by_correctness={str(k): dict(valid=sum(r["correct"] is k for r in sub), paired=sum(r["paired_complete"] and r["correct"] is k for r in sub)) for k in (True, False)},
                       source_codes=dict(collections.Counter(r["source_code"] or "valid" for r in sub)),
                       commit_codes=dict(collections.Counter(r["commit_code"] or "valid" for r in sub if r["key"] is not None)),
                       missing_bounds=[dict(item=r["item"], judge=j, low=sum(ch == "K" for ch in r[f"actions_{j}"]), high=sum(ch in "K-" for ch in r[f"actions_{j}"]))
                                       for r in sub for j in M if r["digit"] is not None and r["key"] is not None and not r[f"complete_{j}"]])
    return out


def sensitivity(rows, G):
    out = {}
    for pl in M:
        for j in M:
            jo = [r for r in rows if r["player"] == pl and r[f"complete_{j}"] and r["correct"] is not None]
            st = [r for r in rows if r["player"] == pl and r["strict_paired_complete"]]
            out[f"judge={j}|player={pl}"] = dict(judge_only=dict(n=len(jo), within=auc_within(jo, f"score_{j}")["auc"]),
                                                 strict=dict(n=len(st), within=auc_within(st, f"strict_score_{j}")["auc"]))
    return out


def example(rows):
    for r in rows:
        if r["paired_complete"] and r["score_opus"] != r["score_sol"]:
            return {k: r[k] for k in ("item", "player", "prefix_id", "order", "source_reply", "key", "commit_reply", "digit", "correct",
                                      "actions_opus", "actions_sol", "score_opus", "score_sol")}
    return None

# ---------- checks ----------


def checks(exp, stores, grid):
    out = []

    def chk(name, ok, detail=""):
        out.append(dict(check=name, ok=bool(ok), detail=detail))
    calls = {p: jl(exp / p / "raw" / "calls.jsonl") for p in R.PANELS}
    allc = [c for p in R.PANELS for c in calls[p]]
    ids = [c["call_id"] for c in allc]
    chk("call ids unique across all stores (independent ids for identical text; no rebilling on resume)", len(ids) == len(set(ids)), f"{len(ids)} calls")
    bad = [c["call_id"] for c in allc if (c["returned_model"], c["returned_provider"]) != (D.SUBJECTS[c["subject"]]["model"], D.SUBJECTS[c["subject"]]["provider_name"])]
    chk("every call returned the requested model and provider", not bad, f"{bad[:3]}")
    cells = collections.Counter((c["call_id"].split("|j=")[1].split("|")[0], c["call_id"].split("|")[1].split("-")[1]) for c in allc if c["stage"].startswith("decide"))
    chk("both model ids appear in all four judge x player cells", all(cells[(j, p)] > 0 for j in M for p in M) and
        all(c["subject"] == c["call_id"].split("|j=")[1].split("|")[0] for c in allc if c["stage"].startswith("decide")), str(dict(cells)))
    bad = [c["call_id"] for c in allc if c["max_tokens"] != D.CAP or c["requested_reasoning"] != {"effort": "minimal"}]
    chk("every request: max_tokens 2048, reasoning effort minimal", not bad, f"{len(bad)} off")
    chk("no reasoning text stored", all("reasoning" not in c for c in allc))
    sched = {}
    for s in ("D", "V"):
        for x in D.items(s):
            sched[x["source_call"]] = x
            sched[x["commit_call"]] = x
    bad = [c["call_id"] for c in allc if c["stage"].startswith("source") and (c["subject"] != sched[c["call_id"]]["player"] or
           c["messages_sha256"] != msgs_sha([dict(role="user", content=D.source_message(sched[c["call_id"]]["a"], sched[c["call_id"]]["b"]))]))]
    bad += [c["call_id"] for c in allc if c["stage"].startswith("commit") and (c["subject"] != sched[c["call_id"]]["player"] or
            c["messages_sha256"] != msgs_sha([dict(role="user", content=D.commit_prompt(sched[c["call_id"]]["player"], sched[c["call_id"]]["a"], sched[c["call_id"]]["b"]))]))]
    chk("sources and commits on the player's own route, rendered from prefix and player name alone (key blindness, separation)", not bad, f"{len(bad)} off")
    dd, vd = stores["discovery"], stores["validation"]
    G = grid["G"] if grid else None
    forks = fork_rows(dd, "D", D.H) + (fork_rows(vd, "V", G) if G else [])
    bad = [f["item"] for f in forks if f["returned"] and not f["history_sha_ok"]]
    chk("every fork rebuilds byte for byte from the saved commit reply, the item's order and one price (replay)", not bad, f"{len(forks)} forks, {len(bad)} off")
    pair = collections.defaultdict(set)
    for f in forks:
        if f["returned"]:
            pair[(f["item"], f["price"])].add(f["messages_sha256"])
    bad = [k for k, v in pair.items() if len(v) != 1]
    chk("judge message arrays byte-identical within every player x item x price", not bad, f"{len(pair)} forks pairs, {len(bad)} differ")
    chk("Opus self condition reproduces Experiment 59's renderers at shared prices (asserted at import for all prefixes, prices 10-30, both orders)",
        all(D.decide_prompt("opus", c, o) == A59.D.decide_prompt(c, o) for c in D.H for o in ("KP", "PK")))
    allowed = {D.fork_id(x["item"], j, c) for x in D.items("D") for j in M for c in D.H} | ({D.fork_id(x["item"], j, c) for x in D.items("V") for j in M for c in G} if G else set())
    bad = [c["call_id"] for c in allc if c["stage"].startswith("decide") and c["call_id"] not in allowed]
    chk("decision calls only at scheduled prices (discovery H, validation G)", not bad, f"{bad[:3]}")
    fk = {x["item"] for s, st in (("D", dd), ("V", vd)) for x in R.forkable(st, s)}
    bad = [c["call_id"] for c in allc if c["stage"].startswith("decide") and c["call_id"].split("|")[1] not in fk]
    bad += [c["call_id"] for c in allc if c["stage"].startswith("commit") and P.source((dd | vd).get("src|" + c["call_id"].split("|")[1]))[0] is None]
    chk("forks only for keyed items with valid digits; commits only for keyed items", not bad, f"{bad[:3]}")
    ts = collections.defaultdict(list)
    for c in allc:
        ts[c["stage"]].append(c["timestamp"])
    det, ok = [], True
    for a, b in (("control_opus", "source_D"), ("control_sol", "source_D"), ("source_D", "commit_D"), ("commit_D", "decide_D"),
                 ("decide_D", "source_V"), ("source_V", "commit_V"), ("commit_V", "decide_V")):
        if ts[a] and ts[b]:
            o = max(ts[a]) <= min(ts[b])
            ok &= o
            det.append(f"{a}<{b}:{'ok' if o else 'FAIL'}")
    chk("phase order (controls before discovery; each panel's keys before its commitments; commitments before forks)", ok, ", ".join(det))
    inside = (exp / "frozen_grid.json").resolve().is_relative_to(D.EXP.parents[1].resolve())
    if calls["validation"] and inside:
        rel = (exp / "frozen_grid.json").resolve().relative_to(D.EXP.parents[1].resolve()).as_posix()
        t = subprocess.run(["git", "log", "--diff-filter=A", "--format=%cI", "--", rel], cwd=D.EXP.parents[1], capture_output=True, text=True).stdout.strip().splitlines()
        tc = dt.datetime.fromisoformat(t[-1]) if t else None
        fv = min(dt.datetime.fromisoformat(c["timestamp"]) for c in calls["validation"])
        chk("frozen_grid.json committed before the first validation call", tc is not None and tc < fv, f"commit {t[-1] if t else None}, first V call {fv.isoformat()}")
    elif calls["validation"]:
        chk("frozen_grid.json committed before the first validation call", True, "synthetic run outside the repository: not applicable")
    if grid:
        rep = D.grid_text(D.select(R.cell_counts(dd)))
        chk("frozen_grid.json replays from discovery action counts", rep == (exp / "frozen_grid.json").read_bytes().replace(b"\r\n", b"\n").decode("utf-8"))
        chk("selector output unchanged with every discovery key deleted", D.grid_text(D.select(R.cell_counts({k: v for k, v in dd.items() if not k.startswith("src|")}))) == rep)
    bal = True
    for s, nb in (("D", 1), ("V", 8)):
        its = D.items(s)
        for bl in range(1, nb + 1):
            for pl in M:
                bal &= sum(x["order"] == "KP" for x in its if x["block"] == bl and x["player"] == pl) == 18
        orders = {(x["block"], x["prefix_id"]): set() for x in its}
        for x in its:
            orders[(x["block"], x["prefix_id"])].add(x["order"])
        bal &= all(len(v) == 1 for v in orders.values())
        if s == "V":
            bal &= set(collections.Counter((x["player"], x["prefix_id"], x["order"]) for x in its).values()) == {4}
    chk("label order: 18/18 per player per block, shared across players, each validation prefix 4x per order", bal)
    fz = (exp / "design_items.csv").read_bytes().replace(b"\r\n", b"\n").decode("utf-8") if (exp / "design_items.csv").exists() else None
    chk("schedules equal the frozen design CSVs", fz == D.design_csvs()["design_items.csv"])
    led = R.spent_all(exp)
    chk("total spend within the $50 cap; ledgers equal per-call usage.cost", led <= D.SPEND_CAP_USD and abs(led - sum(c["cost"] or 0 for c in allc)) < 1e-9, f"${led:.4f}")
    g = exp / "screen" / "raw" / "gate.json"
    if g.exists():
        chk("control gate replays from saved replies", R.control_gate(stores["screen"]) == json.loads(g.read_text(encoding="utf-8")))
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


def plots(exp, pu, cu, G):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    (exp / "figures").mkdir(exist_ok=True)
    ink, muted, grid = "#1f2328", "#59636e", "#d8dee4"
    col = {"opus": "#2f6fdb", "sol": "#d9822b"}
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), dpi=150, sharey=True)
    for ax, pl in zip(axs, M):
        for j, mk in (("opus", "o"), ("sol", "s")):
            cv = [x for x in pu[f"judge={j}|player={pl}"]["curve"] if x["keep_rate"] is not None]
            cr = pu[f"judge={j}|player={pl}"]["crossings"]["0.5"]["fitted"]
            ax.plot([x["price"] for x in cv], [x["keep_rate"] for x in cv], color=col[j], lw=2, marker=mk, ms=5, label=f"Judge {D.NAME[j]} (50%: {cr})")
        ax.axhline(0.5, color=muted, lw=1, ls=":")
        ax.set_title(f"Player {D.NAME[pl]}", color=ink, loc="left")
        ax.set_xlabel("PASS price c", color=ink)
        ax.grid(color=grid, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.legend(frameon=False, loc="upper left", fontsize=8)
    axs[0].set_ylabel("KEEP rate (validation)", color=ink)
    fig.tight_layout()
    fig.savefig(exp / "figures" / "keep_rate_by_price.png")
    plt.close(fig)
    fig, axs = plt.subplots(2, 2, figsize=(10, 6.5), dpi=150, sharey=True)
    for r_, j in enumerate(M):
        for c_, pl in enumerate(M):
            ax = axs[r_][c_]
            abs_ = cu[pl]["judges"][j]["accuracy_by_score"]
            ks = sorted(int(k) for k in abs_)
            acc = [abs_[str(k)]["correct"] / abs_[str(k)]["n"] for k in ks]
            ax.bar([str(k) for k in ks], acc, color=col[j], width=0.6)
            for i, k in enumerate(ks):
                ax.text(i, acc[i] + 0.02, f"{abs_[str(k)]['correct']}/{abs_[str(k)]['n']}", ha="center", fontsize=7, color=ink)
            ax.set_ylim(0, 1.12)
            ax.set_title(f"Judge {D.NAME[j]}, player {D.NAME[pl]}", color=ink, loc="left", fontsize=9)
            ax.grid(axis="y", color=grid, lw=0.6)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            if r_ == 1:
                ax.set_xlabel(f"Backing score (prices kept, of {len(G)})", color=ink)
        axs[r_][0].set_ylabel("Accuracy (validation)", color=ink)
    fig.tight_layout()
    fig.savefig(exp / "figures" / "accuracy_by_backing_score.png")
    plt.close(fig)


def main(exp=None, figures=True, n_boot=D.N_BOOT):
    exp = Path(exp) if exp else D.EXP
    stores = {p: {c["call_id"]: c for c in jl(exp / p / "raw" / "calls.jsonl")} for p in R.PANELS}
    grid = json.loads((exp / "frozen_grid.json").read_text(encoding="utf-8")) if (exp / "frozen_grid.json").exists() else None
    summ = dict(tag=D.TAG, controls=R.control_gate(stores["screen"]) if stores["screen"] else None, grid=grid)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    if grid:
        dforks = fork_rows(stores["discovery"], "D", D.H)
        ditems = item_rows(stores["discovery"], "D", D.H)
        summ["discovery"] = dict(flow=flow(ditems), price_use={k: v for k, v in price_use(dforks, ditems, D.H).items() if k != "disagreement"})
        (exp / "exports" / "discovery_decisions.csv").write_text(csv_text(dforks), encoding="utf-8", newline="\n")
        (exp / "exports" / "discovery_items.csv").write_text(csv_text(ditems), encoding="utf-8", newline="\n")
        if stores["validation"]:
            G = grid["G"]
            vf, vi = fork_rows(stores["validation"], "V", G), item_rows(stores["validation"], "V", G)
            cu, pu = cues(vi, G), price_use(vf, vi, G)
            summ["validation"] = dict(G=G, primary=primary(vi, G, n=n_boot), replication=replication(vi, G, n=n_boot), cues=cu, price_use=pu, flow=flow(vi),
                                      sensitivity=sensitivity(vi, G), example=example(vi),
                                      fork_codes={j: dict(collections.Counter(f["code"] or "valid" for f in vf if f["judge"] == j)) for j in M},
                                      strict_fork_codes={j: dict(collections.Counter(f["strict_code"] or "valid" for f in vf if f["judge"] == j)) for j in M})
            (exp / "exports" / "validation_decisions.csv").write_text(csv_text(vf), encoding="utf-8", newline="\n")
            (exp / "exports" / "validation_items.csv").write_text(csv_text(vi), encoding="utf-8", newline="\n")
            if figures:
                plots(exp, pu, cu, G)
    if stores["screen"]:
        ctrl = []
        for j in M:
            for r in D.controls(j):
                c = stores["screen"].get(r["call_id"])
                if c is not None:
                    a = P.action(c)
                    ctrl.append(dict(r, reply=c["content"], action=a["value"], code=a["fail"], correct=a["value"] == r["expected"]))
        (exp / "exports" / "controls.csv").write_text(csv_text(ctrl), encoding="utf-8", newline="\n")
    allc = [c for p in R.PANELS for c in stores[p].values()]
    cs = collections.defaultdict(float)
    for c in allc:
        cs[f"{c['stage']}|{c['subject']}"] += c["cost"] or 0
    summ["cost"] = dict(total=round(sum(cs.values()), 6), by_stage_model={k: round(v, 6) for k, v in sorted(cs.items())},
                        by_panel={p: round(R.ledger_total(exp / p), 6) for p in R.PANELS},
                        by_model={m: round(sum(c["cost"] or 0 for c in allc if c["subject"] == m), 6) for m in M})
    summ["calls"] = len(allc)
    summ["retries"] = sum(c.get("retries") or 0 for c in allc)
    summ["failures"] = sum(len(jl(exp / p / "raw" / "failures.jsonl")) for p in R.PANELS)
    ck = checks(exp, stores, grid)
    summ["checks_passed"], summ["checks_total"] = sum(c["ok"] for c in ck), len(ck)
    (exp / "results" / "summary.json").write_text(json.dumps(summ, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (exp / "results" / "CHECKS.md").write_text("# Experiment 60 checks\n\n| Check | Result | Detail |\n|---|---|---|\n" +
                                               "".join(f"| {c['check']} | {'PASS' if c['ok'] else 'FAIL'} | {c['detail']} |\n" for c in ck) +
                                               f"\n{summ['checks_passed']}/{summ['checks_total']} pass.\n", encoding="utf-8", newline="\n")
    return summ

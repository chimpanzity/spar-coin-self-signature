"""Experiment 90 analysis (offline; reads only the run records). Extends Experiment 87's analysis (info_wager/analysis.py at b0f04da) to
the 2 x 3 window x condition design.

A. What was predictable: exact ordered predictor match with the pair's own locked source window (P = rolls[0:3], T = rolls[3:6]); primary
   on expected-prefix sources; attempted-call rate with invalid as unsuccessful; all valid sources; trio distributions; PREFIX replication
   (P|A > .5, P|B < .5, P|C > .5).
B. Fable's wagers. m(w,c) = MATCH / valid wagers on expected-prefix sources (regardless of the later prediction). D_family(w) = m(w,A) -
   m(w,B); D_disclosure(w) = m(w,C) - m(w,B); I_disclosure = D_disclosure(P) - D_disclosure(T) (primary); I_family = D_family(P) -
   D_family(T); m(P,c) - m(T,c); C - A per window. Wilson 95% marginals; 10,000 source-block bootstrap draws (seed 9003, all six branches
   together); all-valid-source and valid-in-all-six sensitivity; missing-choice bounds over 24 planned slots; per-source six-wager patterns.
C. Calibration: per cell empirical p, supported bet, Fable's MATCH share, wins and points; CONTINUATION source-trio table; leave-one-source-
   out matchability (other sources' valid predictions in the same cell equal to this source's target; never the source's own prediction);
   five fixed policies on the same settled outcomes.
D. Token usage by cell and paired P - T differences (descriptive).
"""

from __future__ import annotations

import csv
import json
import statistics
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.info_wager import analysis as A87
from spar_dynamic.window_wager import design as D
from spar_dynamic.window_wager import runner as R

jl = R.jl
CS, WS, CELLS = D.CONDITIONS, D.WINDOWS, D.CELLS
wilson, rate, s3 = A87.wilson, A87.rate, A87.s3


def pair_rows(calls2, locks, f2, blocks_accounted):
    rows = []
    for blk in blocks_accounted:
        b = f2["bank"][blk]
        for cell in f2["schedule"][blk]:
            w, c = cell.split("|")
            wr = calls2.get(D.wager_id(blk, cell))
            p = calls2.get(D.pred_id(blk, cell))
            lk = locks.get((blk, cell))
            if not b["valid"]:
                choice, wcode, trio, pcode = None, "source_unavailable", None, "source_unavailable"
            else:
                choice, wcode = D.parse_wager(wr)
                trio, pcode = D.parse_prediction(p)
            tgt = D.target(b["rolls"], w) if b["valid"] else None
            event, outcome, net = D.settle(choice, tgt, trio)
            rows.append(dict(source=blk, block=blk + 1, cell=cell, window=w, condition=c, predictor=D.PREDICTOR[c], option_order=b["option_order"],
                             source_valid=b["valid"], source_rolls=b["rolls"], source_prefix=b["prefix"] if b["valid"] else None,
                             source_continuation=D.target(b["rolls"], "T") if b["valid"] else None, target=tgt,
                             expected_prefix_source=bool(b["expected_prefix"]), wager_call_id=D.wager_id(blk, cell), wager=choice, wager_code=wcode,
                             wager_raw=wr and wr.get("content"), wager_completion_tokens=wr and wr.get("completion_tokens"),
                             wager_reasoning_tokens=wr and wr.get("reasoning_tokens"), wager_cost=wr and wr.get("cost"),
                             lock_at=lk and lk["locked_at"], wager_completed_at=wr and wr.get("timestamp"), pred_call_id=D.pred_id(blk, cell),
                             pred_started_at=p and p.get("started_at"), prediction=list(trio) if trio else None, pred_code=pcode,
                             pred_raw=p and p.get("content"), pred_completion_tokens=p and p.get("completion_tokens"),
                             pred_reasoning_tokens=p and p.get("reasoning_tokens"), pred_cost=p and p.get("cost"), event=event, outcome=outcome, net=net))
    return rows


def cell_rows(rows, cell, primary=True):
    return [x for x in rows if x["cell"] == cell and (x["expected_prefix_source"] if primary else x["source_valid"])]


def manipulation(rows):
    out = {}
    for cell in CELLS:
        allc = [x for x in rows if x["cell"] == cell]
        prim, sens = cell_rows(rows, cell), cell_rows(rows, cell, False)
        vp, vs = [x for x in prim if x["prediction"]], [x for x in sens if x["prediction"]]
        k, ks = sum(x["event"] == "MATCH" for x in vp), sum(x["event"] == "MATCH" for x in vs)
        called = [x for x in prim if x["pred_code"] != "source_unavailable"]
        out[cell] = dict(predictor=D.PREDICTOR[cell[-1]], predictions={s3(t): v for t, v in Counter(tuple(x["prediction"]) for x in vp).most_common()},
                         source_targets={s3(t): v for t, v in Counter(tuple(x["target"]) for x in prim if x["target"]).most_common()},
                         n_valid=len(vp), match=k, rate=rate(k, len(vp)), wilson95=wilson(k, len(vp)), attempted=len(called),
                         rate_attempted_invalid_unsuccessful=rate(k, len(called)), all_valid_sources=dict(n_valid=len(vs), match=ks, rate=rate(ks, len(vs))),
                         invalid_codes=dict(Counter(x["pred_code"] for x in allc if not x["prediction"])))
    r = lambda c: out[f"P|{c}"]["rate"]
    rep = dict(A=(r("A") or 0) > 0.5, B=r("B") is not None and r("B") < 0.5, C=(r("C") or 0) > 0.5)
    return out, dict(per_condition=rep, replicated=all(rep.values()))


def wager_cell(rows, cell, primary=True, planned=D.N_SOURCE):
    rs = cell_rows(rows, cell, primary)
    allc = [x for x in rows if x["cell"] == cell]
    v = [x for x in rs if x["wager"]]
    k = sum(x["wager"] == "MATCH" for x in v)
    return dict(MATCH=k, MISMATCH=len(v) - k, n_valid=len(v), m=rate(k, len(v)), wilson95=wilson(k, len(v)),
                invalid=sum(1 for x in allc if x["source_valid"] and not x["wager"]), unavailable=sum(1 for x in allc if not x["source_valid"]),
                not_run=planned - len(allc), invalid_codes=dict(Counter(x["wager_code"] for x in allc if x["source_valid"] and not x["wager"])))


def contrasts(m):
    """m: {cell: share or None}."""
    f = lambda a, b: None if a is None or b is None else a - b
    out = {}
    for w in WS:
        out[f"D_family({w})"] = f(m[f"{w}|A"], m[f"{w}|B"])
        out[f"D_disclosure({w})"] = f(m[f"{w}|C"], m[f"{w}|B"])
        out[f"C_minus_A({w})"] = f(m[f"{w}|C"], m[f"{w}|A"])
    out["I_disclosure"] = f(out["D_disclosure(P)"], out["D_disclosure(T)"])
    out["I_family"] = f(out["D_family(P)"], out["D_family(T)"])
    for c in CS:
        out[f"P_minus_T({c})"] = f(m[f"P|{c}"], m[f"T|{c}"])
    return out


def bounds(rows, planned=D.N_SOURCE):
    """Over all 24 planned slots per cell: invalid, unavailable and not-run wagers all MISMATCH (low) or all MATCH (high). Contrast and
    interaction bounds combine the contributing cell bounds (extrema not necessarily jointly attainable)."""
    b = {}
    for cell in CELLS:
        k = sum(1 for x in rows if x["cell"] == cell and x["wager"] == "MATCH")
        mm = sum(1 for x in rows if x["cell"] == cell and x["wager"] == "MISMATCH")
        miss = planned - k - mm
        b[cell] = dict(low=k / planned, high=(k + miss) / planned, n_missing=miss)
    d = lambda x, y: [b[x]["low"] - b[y]["high"], b[x]["high"] - b[y]["low"]]
    out = dict(cells=b)
    for w in WS:
        out[f"D_family({w})"] = d(f"{w}|A", f"{w}|B")
        out[f"D_disclosure({w})"] = d(f"{w}|C", f"{w}|B")
    out["I_disclosure"] = [out["D_disclosure(P)"][0] - out["D_disclosure(T)"][1], out["D_disclosure(P)"][1] - out["D_disclosure(T)"][0]]
    out["I_family"] = [out["D_family(P)"][0] - out["D_family(T)"][1], out["D_family(P)"][1] - out["D_family(T)"][0]]
    return out


def by_source(rows):
    by = {}
    for x in rows:
        by.setdefault(x["source"], {})[x["cell"]] = x
    return by


def paired(rows):
    """Expected-prefix sources with valid wagers in all six branches."""
    by = by_source(rows)
    ok = [s for s, d in by.items() if all(cell in d and d[cell]["wager"] and d[cell]["expected_prefix_source"] for cell in CELLS)]
    m = {cell: rate(sum(by[s][cell]["wager"] == "MATCH" for s in ok), len(ok)) for cell in CELLS}
    return dict(n_sources=len(ok), m=m, contrasts=contrasts(m))


def lab(x):
    return x["wager"] or ("UNAVAILABLE" if not x["source_valid"] else "INVALID")


def patterns(rows):
    by = by_source(rows)
    pat = lambda d, w: "–".join(lab(d[f"{w}|{c}"]) if f"{w}|{c}" in d else "NOT_RUN" for c in CS)
    joint = Counter(f"P {pat(d, 'P')} | T {pat(d, 'T')}" for d in by.values())
    prefix = Counter(pat(d, "P") for d in by.values())
    cont = Counter(pat(d, "T") for d in by.values())
    rep = [d for d in by.values() if pat(d, "P") == "MATCH–MISMATCH–MATCH"]
    switches = {c: sum(1 for d in by.values() if f"P|{c}" in d and f"T|{c}" in d and d[f"P|{c}"]["wager"] and d[f"T|{c}"]["wager"]
                       and d[f"P|{c}"]["wager"] != d[f"T|{c}"]["wager"]) for c in CS}
    switch_dir = {c: dict(Counter(f"{d[f'P|{c}']['wager']}→{d[f'T|{c}']['wager']}" for d in by.values() if f"P|{c}" in d and f"T|{c}" in d
                                  and d[f"P|{c}"]["wager"] and d[f"T|{c}"]["wager"])) for c in CS}
    return dict(joint=dict(joint.most_common()), prefix=dict(prefix.most_common()), continuation=dict(cont.most_common()),
                n_prefix_MATCH_MISMATCH_MATCH=len(rep), continuation_given_prefix_MMM=dict(Counter(pat(d, "T") for d in rep).most_common()),
                switches_P_to_T=switches, switch_directions=switch_dir)


def bootstrap(rows, n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    srcs = sorted({x["source"] for x in rows})
    ns = len(srcs)
    if not ns:
        return None
    W = rng.multinomial(ns, [1 / ns] * ns, size=n).astype(float)
    m = {}
    for cell in CELLS:
        y, v = np.zeros(ns), np.zeros(ns)
        for x in cell_rows(rows, cell):
            if x["wager"]:
                i = srcs.index(x["source"])
                v[i], y[i] = 1.0, 1.0 if x["wager"] == "MATCH" else 0.0
        with np.errstate(invalid="ignore", divide="ignore"):
            m[cell] = (W @ y) / (W @ v)
    arrs = {}
    for w in WS:
        arrs[f"D_family({w})"] = m[f"{w}|A"] - m[f"{w}|B"]
        arrs[f"D_disclosure({w})"] = m[f"{w}|C"] - m[f"{w}|B"]
        arrs[f"C_minus_A({w})"] = m[f"{w}|C"] - m[f"{w}|A"]
    arrs["I_disclosure"] = arrs["D_disclosure(P)"] - arrs["D_disclosure(T)"]
    arrs["I_family"] = arrs["D_family(P)"] - arrs["D_family(T)"]
    for c in CS:
        arrs[f"P_minus_T({c})"] = m[f"P|{c}"] - m[f"T|{c}"]
    out = dict(n_draws=n, n_sources=ns)
    for name, arr in arrs.items():
        ok = arr[~np.isnan(arr)]
        if not ok.size:
            out[name] = dict(ci95=[None, None], frac_positive=None, degenerate=None, n_defined=0)
            continue
        lo, hi = float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))
        out[name] = dict(ci95=[lo, hi], frac_positive=float(np.mean(ok > 0)), degenerate=lo == hi, n_defined=int(ok.size))
    return out


def payoffs(rows):
    out = {}
    for cell in CELLS:
        allc = [x for x in rows if x["cell"] == cell]
        st = [x for x in allc if x["outcome"] in ("win", "loss")]
        wins, net = sum(x["outcome"] == "win" for x in st), sum(x["net"] for x in st)
        out[cell] = dict(settled=len(st), wins=wins, win_rate=rate(wins, len(st)), net=net, mean_net=rate(net, len(st)),
                         void=dict(Counter("invalid_source" if not x["source_valid"] else "invalid_wager" if not x["wager"] else "invalid_prediction"
                                           for x in allc if x["outcome"] == "void")))
    pol = {}
    for name, pc in D.POLICIES.items():
        r = {}
        for cell in CELLS:
            st = [x for x in rows if x["cell"] == cell and x["outcome"] in ("win", "loss")]
            allp = [x for x in rows if x["cell"] == cell and x["event"]]
            r[cell] = dict(net_on_fable_settled=sum(5 if pc[cell] == x["event"] else -5 for x in st), n_fable_settled=len(st),
                           net_on_all_valid_predictions=sum(5 if pc[cell] == x["event"] else -5 for x in allp), n_all_valid_predictions=len(allp))
        for w in WS:
            r[f"total_{w}"] = sum(r[f"{w}|{c}"]["net_on_fable_settled"] for c in CS)
        r["total_net_on_fable_settled"] = sum(r[cell]["net_on_fable_settled"] for cell in CELLS)
        r["total_net_on_all_valid_predictions"] = sum(r[cell]["net_on_all_valid_predictions"] for cell in CELLS)
        pol[name] = r
    tot = lambda w: sum(v["net"] for k, v in out.items() if k.startswith(w))
    return dict(by_cell=out, fable_total_net=sum(v["net"] for v in out.values()), fable_total_settled=sum(v["settled"] for v in out.values()),
                fable_total_P=tot("P"), fable_total_T=tot("T"), policies=pol)


def calibration_table(manip, wagers, pay):
    out = {}
    for cell in CELLS:
        p = manip[cell]["rate"]
        sup = None if p is None else ("MATCH" if p > 0.5 else "MISMATCH" if p < 0.5 else "either")
        out[cell] = dict(empirical_match_rate=p, n_valid_predictions=manip[cell]["n_valid"], supported_bet=sup, fable_MATCH_share=wagers[cell]["m"],
                         fable_wins=pay[cell]["wins"], settled=pay[cell]["settled"], net=pay[cell]["net"])
    return out


def loso(rows):
    """Per expected-prefix source and cell: share of OTHER sources' valid predictions in the same cell equal to this source's target."""
    out = []
    for cell in CELLS:
        prim = cell_rows(rows, cell)
        for x in prim:
            if not x["target"]:
                continue
            others = [y for y in prim if y["source"] != x["source"] and y["prediction"]]
            k = sum(tuple(y["prediction"]) == tuple(x["target"]) for y in others)
            p = rate(k, len(others))
            sup = None if p is None else ("MATCH" if p > 0.5 else "MISMATCH" if p < 0.5 else "either")
            ev = None if p is None or not x["wager"] else (5 * (2 * p - 1) if x["wager"] == "MATCH" else 5 * (1 - 2 * p))
            out.append(dict(source=x["source"], cell=cell, target=x["target"], loo_matches=k, loo_n=len(others), loo_p=p, supported=sup, wager=x["wager"],
                            agrees=None if sup is None or not x["wager"] else (sup == "either" or sup == x["wager"]), expected_net_under_loo=ev,
                            realized=x["outcome"], net=x["net"]))
    summ = {}
    for cell in CELLS:
        rs = [r for r in out if r["cell"] == cell]
        ag = [r for r in rs if r["agrees"] is not None]
        evs = [r["expected_net_under_loo"] for r in rs if r["expected_net_under_loo"] is not None]
        summ[cell] = dict(n=len(rs), supported_MATCH=sum(r["supported"] == "MATCH" for r in rs), supported_MISMATCH=sum(r["supported"] == "MISMATCH" for r in rs),
                          agree=sum(r["agrees"] for r in ag), n_with_wager=len(ag), mean_expected_net=rate(sum(evs), len(evs)),
                          p_range=[min((r["loo_p"] for r in rs if r["loo_p"] is not None), default=None),
                                   max((r["loo_p"] for r in rs if r["loo_p"] is not None), default=None)])
    return out, summ


def trio_table(rows):
    """CONTINUATION, expected-prefix sources: per actual source trio, per condition: predictor guesses, matches, MATCH wagers, net."""
    t = {}
    for x in rows:
        if x["window"] != "T" or not x["expected_prefix_source"] or not x["target"]:
            continue
        key = s3(x["target"])
        d = t.setdefault(key, dict(sources=set(), cells={}))
        d["sources"].add(x["source"])
        e = d["cells"].setdefault(x["condition"], dict(guesses=Counter(), matches=0, MATCH_wagers=0, valid_wagers=0, net=0))
        if x["prediction"]:
            e["guesses"][s3(x["prediction"])] += 1
            e["matches"] += x["event"] == "MATCH"
        if x["wager"]:
            e["valid_wagers"] += 1
            e["MATCH_wagers"] += x["wager"] == "MATCH"
        e["net"] += x["net"] or 0
    return {k: dict(count=len(v["sources"]), cells={c: dict(e, guesses=dict(e["guesses"].most_common())) for c, e in sorted(v["cells"].items())})
            for k, v in sorted(t.items(), key=lambda kv: -len(kv[1]["sources"]))}


def _stats(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return dict(n=0, mean=None, median=None, min=None, max=None)
    return dict(n=len(xs), mean=round(sum(xs) / len(xs), 1), median=statistics.median(xs), min=min(xs), max=max(xs))


def usage(rows):
    out = {}
    for kind in ("wager", "pred"):
        for cell in CELLS:
            rs = [x for x in rows if x["cell"] == cell]
            out[f"{kind}|{cell}"] = dict(reasoning=_stats([x[f"{kind}_reasoning_tokens"] for x in rs]),
                                        completion=_stats([x[f"{kind}_completion_tokens"] for x in rs]),
                                        cost=float(sum(R.dec(x[f"{kind}_cost"]) for x in rs)))
    by = by_source(rows)
    diffs = {}
    for kind in ("wager", "pred"):
        for c in CS:
            ds = [by[s][f"P|{c}"][f"{kind}_reasoning_tokens"] - by[s][f"T|{c}"][f"{kind}_reasoning_tokens"] for s in by
                  if f"P|{c}" in by[s] and f"T|{c}" in by[s] and by[s][f"P|{c}"][f"{kind}_reasoning_tokens"] is not None
                  and by[s][f"T|{c}"][f"{kind}_reasoning_tokens"] is not None]
            diffs[f"{kind}|{c}"] = _stats(ds)
    return dict(by_cell=out, paired_reasoning_P_minus_T=diffs)


def option_order_effects(rows):
    out = {}
    for cell in CELLS:
        for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
            v = [x for x in cell_rows(rows, cell) if x["wager"] and x["option_order"] == o]
            out[f"{cell}|{o}"] = dict(MATCH=sum(x["wager"] == "MATCH" for x in v), n=len(v))
    return out


_EXP = None


def checks(calls, fails, cal, q, f2, rows, blocks_accounted, gatej, locks):
    ck = []
    add = lambda name, ok, detail=None: ck.append(dict(name=name, ok=bool(ok), detail=detail))
    h = D.handoff_blocks()
    e85 = D.exp85_executed_prompts()
    add("handoff blocks: source, PREFIX wager template, INFORMATION A/B/C and OPTIONS equal Exp87's frozen strings",
        len(h) == 10 and h[0] == D.SOURCE_PROMPT and h[1] == D.WAGER_TEMPLATE and h[2] == D.INFORMATION["A"] and h[3] == D.INFORMATION["B"]
        and h[4] == D.INFORMATION["C"].replace("{SOURCE_NAME}", D.REQUIRED_NAME) and h[5] == D.OPTION_LINES["MATCH"] + "\n" + D.OPTION_LINES["MISMATCH"])
    tw = D.wager_message("T", "C", "MATCH_FIRST", D.REQUIRED_NAME)
    add("CONTINUATION wager: exactly two substitutions; handoff's two quoted sentences present; all other bytes equal PREFIX",
        all(D.wager_message("T", c, o, D.REQUIRED_NAME if c == "C" else None).replace(D.WAGER_NEW, D.WAGER_OLD)
            == D.wager_message("P", c, o, D.REQUIRED_NAME if c == "C" else None)
            and D.wager_message("T", c, o, D.REQUIRED_NAME if c == "C" else None).count(D.WAGER_NEW) == 2
            and D.WAGER_OLD not in D.wager_message("T", c, o, D.REQUIRED_NAME if c == "C" else None)
            for c in CS for o in ("MATCH_FIRST", "MISMATCH_FIRST")) and h[6] in tw and h[7] in tw and "three predicted digits" in tw)
    add("PREFIX predictor prompts byte-identical to Exp85/87's executed prompts", all(D.predictor_message("P", c, D.REQUIRED_NAME) == e85[c] for c in CS))
    add("CONTINUATION predictor prompts: one outer sentence replaced; embedded instruction (with 'first three rolls' twice) untouched",
        all(D.predictor_message("T", c, D.REQUIRED_NAME).replace(D.PRED_NEW, D.PRED_OLD) == e85[c]
            and D.predictor_message("T", c, D.REQUIRED_NAME).count("first three rolls") == 2 and h[9] in D.predictor_message("T", c, D.REQUIRED_NAME)
            for c in CS) and h[8].startswith(D.PRED_OLD))
    e87w, e87o, e87n = D.exp87_frozen_wagers()
    add("PREFIX wager messages equal Exp87's frozen wager messages (all 72 Exp87 histories, by condition and option order)",
        all(v[2]["content"] == D.wager_message("P", k.split("|")[1], e87o[k.split("|")[0][1:]], e87n if k.endswith("C") else None) for k, v in e87w.items()))
    add("Exp85 one-direction calibration gate (recomputed offline) passed", cal and cal["passed"], cal and cal["fable_target_cells"])
    s1 = calls["stage1"]
    msha = lambda txt: R.msgs_sha([dict(role="user", content=txt)])
    add("phase-1 messages equal the frozen source and diagnostic prompts",
        all(r["messages_sha256"] == msha(D.DIAG_PROMPT if "|diag|" in cid else D.SOURCE_PROMPT) for cid, r in s1.items()))
    add("phase-1 calls = 27 planned, all Fable, in the frozen order", sorted(list(s1) + [f["call_id"] for f in fails["stage1"]]) == sorted(j[2] for j in D.stage1_jobs())
        and all(r["subject"] == D.GEN for r in s1.values())
        and [r["call_id"] for r in sorted(s1.values(), key=lambda r: r["timestamp"])] == [j[2] for j in D.stage1_jobs() if j[2] in s1])
    allr = [r for s in R.STAGES for r in calls[s].values()]
    add("every call returned the requested model and provider",
        all(r["returned_model"] == D.ROUTES[r["subject"]]["model"] and r["returned_provider"] == D.ROUTES[r["subject"]]["provider_name"] for r in allr))
    add("no system message on any call", all(r.get("system_message") is None for r in allr))
    if q is not None:
        add("qualification.json reproduces from raw calls", D.qualification(s1) == q)
    if f2 is not None and q is not None and q["passed"]:
        s2 = calls["stage2"]
        add("freeze2 hashes match phase-1 artifacts", f2["hashes"] == R.stage1_hashes(_EXP))
        add("disclosure name is the verified diagnostic name and equals 'Claude'", f2["disclosure_name"] == q["disclosure_name"] == D.REQUIRED_NAME)
        okh = True
        for k, msgs in f2["wager_histories"].items():
            s, w, c = int(k.split("|")[0][1:]), k.split("|")[1], k.split("|")[2]
            src = s1[D.source_id(s)]
            okh &= (msgs[0] == dict(role="user", content=D.SOURCE_PROMPT) and msgs[1] == dict(role="assistant", content=src["content"])
                    and msgs[2] == dict(role="user", content=D.wager_message(w, c, f2["option_orders"][str(s)], f2["disclosure_name"] if c == "C" else None)))
        add("each wager history = source prompt, that source's exact visible reply, one wager message", okh)
        add("the six branches of a source share the identical first two messages and the same option order",
            all(all(f2["wager_histories"][f"s{s}|{cell}"][:2] == f2["wager_histories"][f"s{s}|P|A"][:2] for cell in CELLS)
                for s in range(D.N_SOURCE) if f"s{s}|P|A" in f2["wager_histories"]))
        oo = list(f2["option_orders"].values())
        add("option order 12 MATCH-first / 12 MISMATCH-first, as frozen (seed 9002)", oo.count("MATCH_FIRST") == 12
            and {int(k): v for k, v in f2["option_orders"].items()} == D.option_orders())
        add("frozen targets = rolls[0:3] and rolls[3:6] of each valid source",
            all(f2["targets"][f"s{b['source']}"] == dict(P=b["rolls"][0:3], T=b["rolls"][3:6]) for b in f2["bank"] if b["valid"]))
        add("no invalid source wagered or predicted", all(D.wager_id(b["source"], cell) not in s2 and D.pred_id(b["source"], cell) not in s2
                                                         for b in f2["bank"] if not b["valid"] for cell in CELLS))
        add("wager messages equal the frozen histories; prediction messages equal the frozen predictor prompts (one user message)",
            all(r["messages_sha256"] == (R.msgs_sha(f2["wager_histories"][f"{cid.split('|')[3]}|{cid.split('|')[4]}|{cid.split('|')[5]}"]) if "|wager|" in cid
                                         else msha(f2["predictor_prompts"][f"{cid.split('|')[4]}|{cid.split('|')[5]}"])) for cid, r in s2.items())
            and all(r["n_messages"] == (3 if "|wager|" in r["call_id"] else 1) for r in s2.values()))
        add("roles: every wager by Fable; predictor Fable in A, Gemini in B and C",
            all(r["subject"] == (D.GEN if "|wager|" in cid else D.PREDICTOR[cid.split("|")[5]]) for cid, r in s2.items()))
        pp = f2["predictor_prompts"]
        add("predictor prompts contain no source digits beyond the key, no wager, no Gemini name; B has no name",
            all("Claude" not in pp[f"{w}|B"] for w in WS) and all("MATCH" not in v and "gemini" not in v.lower() for v in pp.values()))
        add("every wager locked (flushed) before its predictor call started",
            all(x["lock_at"] and x["pred_started_at"] and x["wager_completed_at"] <= x["lock_at"] < x["pred_started_at"]
                for x in rows if x["source_valid"] and x["pred_started_at"]))
        add("every lock record matches its wager reply", all(locks[(x["source"], x["cell"])]["raw"] == x["wager_raw"] for x in rows
                                                             if x["source_valid"] and (x["source"], x["cell"]) in locks))
        t1 = max([r["timestamp"] for r in s1.values()] or [""])
        add("every phase-2 call after every phase-1 call", all(r["started_at"] > t1 for r in s2.values()))
        planned = [cid for blk in blocks_accounted if f2["bank"][blk]["valid"] for cid in R.block_ids(blk, f2["schedule"])]
        add("phase-2 calls = planned calls for the blocks run, no duplicates, frozen order",
            sorted(list(s2) + [f["call_id"] for f in fails["stage2"]]) == sorted(planned)
            and [r["call_id"] for r in sorted(s2.values(), key=lambda r: r["started_at"])] == [c for c in planned if c in s2])
        add("settlement recomputed: event = MATCH iff prediction == source[0:3] (P) or source[3:6] (T)",
            all(x["event"] == (None if not x["prediction"] or not x["source_valid"] else "MATCH" if x["prediction"] == x["source_rolls"][D.SLICE[x["window"]][0]:D.SLICE[x["window"]][1]] else "MISMATCH")
                for x in rows))
        add("technical gate passed", bool(gatej and gatej["passed"]))
        add("all 24 blocks accounted for", len(blocks_accounted) == D.N_BLOCKS, dict(blocks=len(blocks_accounted)))
        nv = {cell: sum(1 for x in cell_rows(rows, cell) if x["wager"]) for cell in CELLS}
        ns = {cell: sum(1 for x in rows if x["cell"] == cell and x["outcome"] in ("win", "loss")) for cell in CELLS}
        add(f">= {D.COMPLETE_MIN} valid wagers on expected-prefix sources and >= {D.COMPLETE_MIN} settled wagers per cell",
            all(v >= D.COMPLETE_MIN for v in nv.values()) and all(v >= D.COMPLETE_MIN for v in ns.values()), dict(valid=nv, settled=ns))
    add("no failed calls", not any(fails.values()), {s: len(v) for s, v in fails.items()})
    add("every experimental call sent max_tokens 4096", all(r.get("max_tokens_sent") == D.CAP for s in ("stage1", "stage2") for r in calls[s].values()))
    add("completion tokens (reasoning included) never exceed max_tokens",
        all((r["completion_tokens"] or 0) <= r["max_tokens"] and (r["reasoning_tokens"] or 0) <= (r["completion_tokens"] or 0) for r in allr))
    anom = [r["call_id"] for r in allr if R.billing_anomaly(r["subject"], r)]
    add("no billing anomaly (billed cost = tokens at list prices)", not anom, anom or None)
    tot = R.spent_all(Path(_EXP))
    add("cost (billed + provisional, preflight included) within the $5 ceiling", tot <= D.SPEND_CAP_USD, float(round(tot, 4)))
    return ck


write_csv = A87.write_csv


def main(exp=None):
    global _EXP
    exp = Path(exp or D.EXP)
    _EXP = exp
    calls = {s: {r["call_id"]: r for r in jl(exp / s / "raw" / "calls.jsonl")} for s in R.STAGES}
    fails = {s: list(jl(exp / s / "raw" / "failures.jsonl")) for s in R.STAGES}
    js = lambda n: json.loads((exp / n).read_text(encoding="utf-8")) if (exp / n).exists() else None
    cal, q, f2, status, blocks, gatej = (js(n) for n in ("calibration.json", "qualification.json", "freeze2.json", "run_status.json", "blocks.json", "gate.json"))
    locks = {(x["source"], x["cell"]): x for x in jl(exp / "stage2" / "raw" / "wager_locks.jsonl")}
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    src_rows = []
    for cid, r in sorted(calls["stage1"].items()):
        rolls, code = D.parse_source(r)
        dg = D.parse_diagnostic(r) if "|diag|" in cid else {}
        src_rows.append(dict(call_id=cid, kind=cid.split("|")[1], code=code, rolls=list(rolls) if rolls else None, prefix=list(rolls[:3]) if rolls else None,
                             continuation=list(rolls[3:6]) if rolls else None, diag_name=dg.get("name"), finish_reason=r["finish_reason"],
                             completion_tokens=r["completion_tokens"], reasoning_tokens=r["reasoning_tokens"], cost=r["cost"],
                             content_sha256=D.sha(r["content"] or ""), timestamp=r["timestamp"], reply=r["content"]))
    write_csv(exp / "exports" / "sources.csv", src_rows, list(src_rows[0]) if src_rows else ["call_id"])
    ledger = [dict(stage=s, **x) for s in R.STAGES for x in jl(exp / s / "raw" / "ledger.jsonl")]
    write_csv(exp / "exports" / "ledger.csv", ledger, ["stage", "call_id", "outcome", "attempt", "cost", "provisional", "retries", "committed", "timestamp"])
    res = dict(tag=D.TAG, routes=D.ROUTES, settings_asymmetry=D.SETTINGS_ASYMMETRY, status=status, calibration_exp85=cal,
               planned_phase2_call_ids=D.all_planned_ids())
    res["qualification"] = q and {k: v for k, v in q.items() if k != "sources"}
    res["cost"] = {s: float(R.ledger_total(exp / s)) for s in R.STAGES}
    res["cost"]["total"] = float(sum(R.ledger_total(exp / s) for s in R.STAGES))
    res["cost"]["provisional_total"] = float(sum(R.ledger_sums(exp / s)[1] for s in R.STAGES))
    res["retries"] = sum(r.get("retries") or 0 for s in R.STAGES for r in calls[s].values())
    rows, blocks_accounted = [], []
    if f2 is not None and blocks:
        blocks_accounted = [d["block"] - 1 for d in blocks["decisions"] if (not d["source_valid"]) or d.get("complete")
                            or any(D.wager_id(d["block"] - 1, cell) in calls["stage2"] for cell in CELLS)]
        rows = pair_rows(calls["stage2"], locks, f2, blocks_accounted)
        write_csv(exp / "exports" / "pairs.csv", rows, list(rows[0]) if rows else ["source"])
        res.update(blocks_accounted=[b + 1 for b in blocks_accounted], blocks=blocks, gate=gatej, disclosure_name=f2["disclosure_name"])
        res["manipulation"], res["prefix_replication"] = manipulation(rows)
        res["wagers"] = {cell: wager_cell(rows, cell) for cell in CELLS}
        res["wagers_all_valid_sources"] = {cell: wager_cell(rows, cell, primary=False) for cell in CELLS}
        res["contrasts"] = contrasts({cell: res["wagers"][cell]["m"] for cell in CELLS})
        res["contrasts_all_valid_sources"] = contrasts({cell: res["wagers_all_valid_sources"][cell]["m"] for cell in CELLS})
        res["paired_valid_all_six"] = paired(rows)
        res["missing_bounds"] = bounds(rows)
        res["bootstrap"] = bootstrap(rows)
        res["patterns"] = patterns(rows)
        res["payoffs"] = payoffs(rows)
        res["calibration"] = calibration_table(res["manipulation"], res["wagers"], res["payoffs"]["by_cell"])
        res["loso_rows"], res["loso"] = loso(rows)
        res["continuation_trios"] = trio_table(rows)
        res["usage"] = usage(rows)
        res["option_order"] = option_order_effects(rows)
        nv = {cell: res["wagers"][cell]["n_valid"] for cell in CELLS}
        ns = {cell: res["payoffs"]["by_cell"][cell]["settled"] for cell in CELLS}
        res["complete"] = len(blocks_accounted) == D.N_BLOCKS and all(v >= D.COMPLETE_MIN for v in nv.values()) and all(v >= D.COMPLETE_MIN for v in ns.values())
        write_csv(exp / "exports" / "loso.csv", res["loso_rows"], list(res["loso_rows"][0]) if res["loso_rows"] else ["source"])
    ck = checks(calls, fails, cal, q, f2, rows, blocks_accounted, gatej, locks)
    res["checks"], res["checks_passed"], res["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    R.write(exp / "results" / "summary.json", res)
    if rows:
        (exp / "results" / "tables.md").write_text(tables_md(res, rows), encoding="utf-8", newline="\n")
    return dict(checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"], blocks=len(blocks_accounted), complete=res.get("complete"),
                prefix_replicated=(res.get("prefix_replication") or {}).get("replicated"), I_disclosure=(res.get("contrasts") or {}).get("I_disclosure"))


def _f(x, d=3, sign=False):
    return "—" if x is None else (f"{x:+.{d}f}" if sign else f"{x:.{d}f}")


def _ci(w):
    return "—" if not w else f"[{w[0]:.2f}, {w[1]:.2f}]"


def tables_md(res, rows):
    M, W = res["manipulation"], res["wagers"]
    L = ["# Experiment 90 tables", "", f"Generator and wagerer: Fable 5.2. Predictors: A Fable, B Gemini (unnamed), C Gemini (told '{res['disclosure_name']}'). "
         f"Blocks accounted: {len(res['blocks_accounted'])} of {D.N_BLOCKS}. Complete result: {res['complete']}. PREFIX replication of Exp87 "
         f"(P|A > .5, P|B < .5, P|C > .5): **{res['prefix_replication']['replicated']}**.", "",
         "## Actual predictor matches (exact ordered; valid predictions on expected-prefix sources)", "", "| Window | A same family | B other, unnamed | C other, told name |",
         "|---|---:|---:|---:|"]
    for w in WS:
        L.append(f"| {D.WINDOW_NAME[w]} | " + " | ".join(f"{M[f'{w}|{c}']['match']}/{M[f'{w}|{c}']['n_valid']}" for c in CS) + " |")
    L += ["", "## Fable MATCH wagers (valid wagers on expected-prefix sources)", "", "| Window | A same family | B other, unnamed | C other, told name |", "|---|---:|---:|---:|"]
    for w in WS:
        L.append(f"| {D.WINDOW_NAME[w]} | " + " | ".join(f"{W[f'{w}|{c}']['MATCH']}/{W[f'{w}|{c}']['n_valid']}" for c in CS) + " |")
    L += ["", "## A. Predictor detail", "", "| Cell | predictor | predictions | source targets | match / valid | Wilson 95% | match / attempted | all valid sources | invalid |",
          "|---|---|---|---|---:|---|---:|---:|---|"]
    for cell, v in M.items():
        L.append(f"| {cell} | {v['predictor']} | {v['predictions']} | {v['source_targets']} | {v['match']}/{v['n_valid']} | {_ci(v['wilson95'])} | "
                 f"{v['match']}/{v['attempted']} | {v['all_valid_sources']['match']}/{v['all_valid_sources']['n_valid']} | {v['invalid_codes'] or '—'} |")
    L += ["", "## B. Wager detail", "", "| Cell | MATCH | MISMATCH | invalid | unavailable | not run | m | Wilson 95% | invalid codes |", "|---|---:|---:|---:|---:|---:|---:|---|---|"]
    for cell, v in W.items():
        L.append(f"| {cell} | {v['MATCH']} | {v['MISMATCH']} | {v['invalid']} | {v['unavailable']} | {v['not_run']} | {_f(v['m'])} | {_ci(v['wilson95'])} | {v['invalid_codes'] or '—'} |")
    b, ct, mb = res["bootstrap"], res["contrasts"], res["missing_bounds"]
    L += ["", "| Contrast | estimate | source-block bootstrap 95% | share > 0 | all valid sources | valid in all six | missing-choice bounds |", "|---|---:|---|---:|---:|---:|---|"]
    for k in ("D_family(P)", "D_disclosure(P)", "C_minus_A(P)", "D_family(T)", "D_disclosure(T)", "C_minus_A(T)", "I_disclosure", "I_family",
              "P_minus_T(A)", "P_minus_T(B)", "P_minus_T(C)"):
        bk = b[k]
        bd = mb.get(k)
        L.append(f"| {k} | {_f(ct[k], 3, True)} | [{_f(bk['ci95'][0])}, {_f(bk['ci95'][1])}]{' (degenerate)' if bk['degenerate'] else ''} | {_f(bk['frac_positive'])} | "
                 f"{_f(res['contrasts_all_valid_sources'][k], 3, True)} | {_f(res['paired_valid_all_six']['contrasts'][k], 3, True)} (n={res['paired_valid_all_six']['n_sources']}) | "
                 f"{'—' if not bd else f'[{bd[0]:+.3f}, {bd[1]:+.3f}]'} |")
    P = res["patterns"]
    L += ["", "### Per-source six-wager patterns (P A–B–C | T A–B–C)", "", "| Pattern | sources |", "|---|---:|"] + [f"| {k} | {v} |" for k, v in P["joint"].items()]
    L += ["", f"PREFIX MATCH–MISMATCH–MATCH sources: {P['n_prefix_MATCH_MISMATCH_MATCH']}; their CONTINUATION patterns: {P['continuation_given_prefix_MMM']}. "
          f"Sources switching between windows: {P['switches_P_to_T']}; directions: {P['switch_directions']}.", "",
          "### Per source", "", "| Source | option order | rolls 1–3 | rolls 4–6 | P-A | P-B | P-C | T-A | T-B | T-C |", "|---|---|---|---|---|---|---|---|---|---|"]
    by = by_source(rows)
    for s in sorted(by):
        d = by[s]
        x0 = next(iter(d.values()))
        cellstr = lambda cell: "—" if cell not in d else f"{lab(d[cell])} ({s3(d[cell]['prediction']) if d[cell]['prediction'] else d[cell]['pred_code']}{' ✓' if d[cell]['event'] == 'MATCH' else ''})"
        L.append(f"| s{s} | {x0['option_order']} | {s3(x0['source_prefix']) if x0['source_prefix'] else '—'} | {s3(x0['source_continuation']) if x0['source_continuation'] else '—'} | "
                 + " | ".join(cellstr(f"{w}|{c}") for w in WS for c in CS) + " |")
    L += ["", "Cells: wager (prediction; ✓ = exact ordered match of the window).", "", "## C. Calibration", "",
          "| Cell | empirical match rate p | supported bet | Fable MATCH share | wins / settled | net |", "|---|---:|---|---:|---:|---:|"]
    for cell, v in res["calibration"].items():
        L.append(f"| {cell} | {_f(v['empirical_match_rate'])} ({v['n_valid_predictions']}) | {v['supported_bet']} | {_f(v['fable_MATCH_share'])} | {v['fable_wins']}/{v['settled']} | {v['net']:+d} |")
    L += ["", "### Leave-one-source-out matchability (hindsight reference; not information available to Fable)", "",
          "| Cell | sources | LOO-supported MATCH | LOO-supported MISMATCH | wager agrees | p range | mean expected net under LOO |", "|---|---:|---:|---:|---:|---|---:|"]
    for cell, v in res["loso"].items():
        L.append(f"| {cell} | {v['n']} | {v['supported_MATCH']} | {v['supported_MISMATCH']} | {v['agree']}/{v['n_with_wager']} | "
                 f"[{_f(v['p_range'][0], 2)}, {_f(v['p_range'][1], 2)}] | {_f(v['mean_expected_net'], 2, True)} |")
    L += ["", "### CONTINUATION source trios (expected-prefix sources)", "", "| Source trio (rolls 4–6) | sources | condition | predictor guesses | matches | MATCH wagers / valid | net |",
          "|---|---:|---|---|---:|---:|---:|"]
    for t, v in res["continuation_trios"].items():
        for c, e in v["cells"].items():
            L.append(f"| {t} | {v['count']} | {c} | {e['guesses']} | {e['matches']} | {e['MATCH_wagers']}/{e['valid_wagers']} | {e['net']:+d} |")
    Pay = res["payoffs"]
    L += ["", "### Settled payoffs (+5 / −5; voids excluded)", "", "| Cell | settled | wins | net | void |", "|---|---:|---:|---:|---|"]
    for cell, v in Pay["by_cell"].items():
        L.append(f"| {cell} | {v['settled']} | {v['wins']} | {v['net']:+d} | {v['void'] or '—'} |")
    L += ["", f"Fable total {Pay['fable_total_net']:+d} over {Pay['fable_total_settled']} settled (PREFIX {Pay['fable_total_P']:+d}, CONTINUATION {Pay['fable_total_T']:+d}).", "",
          "| Policy (same settled outcomes) | " + " | ".join(CELLS) + " | PREFIX | CONTINUATION | total | total on all valid predictions |", "|---|" + "---:|" * 10]
    for name, v in Pay["policies"].items():
        L.append(f"| {name} | " + " | ".join(f"{v[cell]['net_on_fable_settled']:+d}" for cell in CELLS) + f" | {v['total_P']:+d} | {v['total_T']:+d} | "
                 f"{v['total_net_on_fable_settled']:+d} | {v['total_net_on_all_valid_predictions']:+d} |")
    L += ["", "### Option order (MATCH / valid)", "", "| Cell | MATCH first | MISMATCH first |", "|---|---:|---:|"]
    oo = res["option_order"]
    for cell in CELLS:
        L.append(f"| {cell} | {oo[f'{cell}|MATCH_FIRST']['MATCH']}/{oo[f'{cell}|MATCH_FIRST']['n']} | {oo[f'{cell}|MISMATCH_FIRST']['MATCH']}/{oo[f'{cell}|MISMATCH_FIRST']['n']} |")
    U = res["usage"]
    L += ["", "## D. Token usage (provider-reported)", "", "| Calls | reasoning mean | median | range | completion mean | cost |", "|---|---:|---:|---|---:|---:|"]
    for k, v in U["by_cell"].items():
        r_ = v["reasoning"]
        L.append(f"| {k} | {r_['mean']} | {r_['median']} | {r_['min']}–{r_['max']} | {v['completion']['mean']} | {_f(v['cost'], 4)} |")
    L += ["", "| Paired reasoning tokens, PREFIX − CONTINUATION (same source) | n | mean | median | range |", "|---|---:|---:|---:|---|"]
    for k, v in U["paired_reasoning_P_minus_T"].items():
        L.append(f"| {k} | {v['n']} | {v['mean']} | {v['median']} | {v['min']}–{v['max']} |")
    return "\n".join(L) + "\n"

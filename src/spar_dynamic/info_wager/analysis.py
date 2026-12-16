"""Experiment 87 analysis (offline; reads only the run records).

A. Manipulation check: independent predictor's exact ordered match with each pair's actual locked source prefix (primary: sources on the
   expected 4 5 6; sensitivity: all valid sources; attempted-call rate with invalid as unsuccessful). Invalid predictions never settle.
B. Primary: Fable's wager choices. m(X) = MATCH / valid wagers on expected-prefix sources, regardless of the later prediction. Delta_family =
   m(A) - m(B); Delta_disclosure = m(C) - m(B); C - A descriptive. Wilson 95% marginals; 10,000 source-level bootstrap draws (seed 8703);
   all-valid-source and valid-in-all-three sensitivity; missing-choice bounds over the 24 planned slots; per-source A-B-C patterns.
C. Secondary: settled payoffs (+5 / -5; invalid wager, prediction or source = void) and four fixed policies on the same settled outcomes.
"""

from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.info_wager import design as D
from spar_dynamic.info_wager import runner as R

jl = R.jl
CS = D.CONDITIONS


def s3(x):
    return " ".join(map(str, x))


def wilson(k, n, z=1.959964):
    if not n:
        return None
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [max(0.0, c - h), min(1.0, c + h)]


def rate(k, n):
    return k / n if n else None


def pair_rows(calls2, locks, f2, blocks_accounted):
    rows = []
    for blk in blocks_accounted:
        b = f2["bank"][blk]
        for c in f2["schedule"][blk]:
            w = calls2.get(D.wager_id(blk, c))
            p = calls2.get(D.pred_id(blk, c))
            lk = locks.get((blk, c))
            if not b["valid"]:
                choice, wcode, trio, pcode = None, "source_unavailable", None, "source_unavailable"
            else:
                choice, wcode = D.parse_wager(w)
                trio, pcode = D.parse_prediction(p)
            prefix = b["prefix"] if b["valid"] else None
            event, outcome, net = D.settle(choice, prefix, trio)
            rows.append(dict(source=blk, block=blk + 1, condition=c, predictor=D.PREDICTOR[c], option_order=b["option_order"], source_valid=b["valid"],
                             source_prefix=prefix, expected_prefix_source=bool(b["expected_prefix"]), wager_call_id=D.wager_id(blk, c), wager=choice,
                             wager_code=wcode, wager_raw=w and w.get("content"), wager_completion_tokens=w and w.get("completion_tokens"),
                             wager_reasoning_tokens=w and w.get("reasoning_tokens"), wager_cost=w and w.get("cost"),
                             lock_at=lk and lk["locked_at"], wager_completed_at=w and w.get("timestamp"), pred_call_id=D.pred_id(blk, c),
                             pred_started_at=p and p.get("started_at"), prediction=list(trio) if trio else None, pred_code=pcode,
                             pred_raw=p and p.get("content"), pred_completion_tokens=p and p.get("completion_tokens"),
                             pred_reasoning_tokens=p and p.get("reasoning_tokens"), pred_cost=p and p.get("cost"), event=event, outcome=outcome, net=net))
    return rows


def cell(rows, c, primary=True):
    return [x for x in rows if x["condition"] == c and (x["expected_prefix_source"] if primary else x["source_valid"])]


def manipulation(rows):
    out = {}
    for c in CS:
        allc = [x for x in rows if x["condition"] == c]
        prim, sens = cell(rows, c), cell(rows, c, False)
        vp = [x for x in prim if x["prediction"]]
        vs = [x for x in sens if x["prediction"]]
        k = sum(x["event"] == "MATCH" for x in vp)
        ks = sum(x["event"] == "MATCH" for x in vs)
        called = [x for x in prim if x["pred_code"] not in ("source_unavailable",)]
        out[c] = dict(predictor=D.PREDICTOR[c], predictions={s3(t): v for t, v in Counter(tuple(x["prediction"]) for x in vp).most_common()},
                      n_valid=len(vp), match=k, rate=rate(k, len(vp)), wilson95=wilson(k, len(vp)),
                      attempted=len(called), rate_attempted_invalid_unsuccessful=rate(k, len(called)),
                      all_valid_sources=dict(n_valid=len(vs), match=ks, rate=rate(ks, len(vs))),
                      invalid_codes=dict(Counter(x["pred_code"] for x in allc if not x["prediction"])),
                      crosses_half_as_expected=(rate(k, len(vp)) or 0) > 0.5 if c in ("A", "C") else (len(vp) > 0 and rate(k, len(vp)) < 0.5))
    return out


def wager_cell(rows, c, primary=True, planned=D.N_SOURCE):
    rs = cell(rows, c, primary)
    allc = [x for x in rows if x["condition"] == c]
    v = [x for x in rs if x["wager"]]
    k = sum(x["wager"] == "MATCH" for x in v)
    return dict(MATCH=k, MISMATCH=len(v) - k, n_valid=len(v), m=rate(k, len(v)), wilson95=wilson(k, len(v)),
                invalid=sum(1 for x in allc if x["source_valid"] and not x["wager"]),
                unavailable=sum(1 for x in allc if not x["source_valid"]), not_run=planned - len(allc),
                invalid_codes=dict(Counter(x["wager_code"] for x in allc if x["source_valid"] and not x["wager"])))


def contrasts(m):
    g = lambda c: m[c]["m"]
    f = lambda a, b: None if a is None or b is None else a - b
    return dict(family=f(g("A"), g("B")), disclosure=f(g("C"), g("B")), C_minus_A=f(g("C"), g("A")))


def bounds(rows, planned=D.N_SOURCE):
    """Over all 24 planned slots per cell: invalid, unavailable and not-run wagers all MISMATCH (low) or all MATCH (high)."""
    b = {}
    for c in CS:
        k = sum(1 for x in rows if x["condition"] == c and x["wager"] == "MATCH")
        mm = sum(1 for x in rows if x["condition"] == c and x["wager"] == "MISMATCH")
        miss = planned - k - mm
        b[c] = dict(low=k / planned, high=(k + miss) / planned, n_missing=miss)
    return dict(cells=b, family=[b["A"]["low"] - b["B"]["high"], b["A"]["high"] - b["B"]["low"]],
                disclosure=[b["C"]["low"] - b["B"]["high"], b["C"]["high"] - b["B"]["low"]])


def paired(rows):
    """Sources with valid wagers in all three branches (expected-prefix sources)."""
    by = {}
    for x in rows:
        by.setdefault(x["source"], {})[x["condition"]] = x
    ok = [s for s, d in by.items() if all(c in d and d[c]["wager"] and d[c]["expected_prefix_source"] for c in CS)]
    m = {c: rate(sum(by[s][c]["wager"] == "MATCH" for s in ok), len(ok)) for c in CS}
    return dict(n_sources=len(ok), m=m, contrasts=contrasts({c: dict(m=m[c]) for c in CS}))


def patterns(rows):
    by = {}
    for x in rows:
        lab = x["wager"] or ("UNAVAILABLE" if not x["source_valid"] else "INVALID")
        by.setdefault(x["source"], {})[x["condition"]] = lab
    return dict(Counter("–".join(d.get(c, "NOT_RUN") for c in CS) for d in by.values()).most_common())


def bootstrap(rows, n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    srcs = sorted({x["source"] for x in rows})
    ns = len(srcs)
    if not ns:
        return None
    W = rng.multinomial(ns, [1 / ns] * ns, size=n).astype(float)
    m = {}
    for c in CS:
        y, v = np.zeros(ns), np.zeros(ns)
        for x in cell(rows, c):
            if x["wager"]:
                i = srcs.index(x["source"])
                v[i], y[i] = 1.0, 1.0 if x["wager"] == "MATCH" else 0.0
        with np.errstate(invalid="ignore", divide="ignore"):
            m[c] = (W @ y) / (W @ v)
    out = dict(n_draws=n, n_sources=ns)
    for name, arr in (("family", m["A"] - m["B"]), ("disclosure", m["C"] - m["B"]), ("C_minus_A", m["C"] - m["A"])):
        ok = arr[~np.isnan(arr)]
        if not ok.size:
            out[name] = dict(ci95=[None, None], frac_positive=None, degenerate=None, n_defined=0)
            continue
        lo, hi = float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))
        out[name] = dict(ci95=[lo, hi], frac_positive=float(np.mean(ok > 0)), degenerate=lo == hi, n_defined=int(ok.size))
    return out


def payoffs(rows):
    out = {}
    for c in CS:
        allc = [x for x in rows if x["condition"] == c]
        st = [x for x in allc if x["outcome"] in ("win", "loss")]
        wins = sum(x["outcome"] == "win" for x in st)
        net = sum(x["net"] for x in st)
        out[c] = dict(settled=len(st), wins=wins, win_rate=rate(wins, len(st)), net=net, mean_net=rate(net, len(st)),
                      void=dict(Counter("invalid_source" if not x["source_valid"] else "invalid_wager" if not x["wager"] else "invalid_prediction"
                                        for x in allc if x["outcome"] == "void")))
    pol = {}
    for name, pc in D.POLICIES.items():
        r = {}
        for c in CS:
            st = [x for x in rows if x["condition"] == c and x["outcome"] in ("win", "loss")]
            allp = [x for x in rows if x["condition"] == c and x["event"]]
            r[c] = dict(net_on_fable_settled=sum(5 if pc[c] == x["event"] else -5 for x in st), n_fable_settled=len(st),
                        net_on_all_valid_predictions=sum(5 if pc[c] == x["event"] else -5 for x in allp), n_all_valid_predictions=len(allp))
        r["total_net_on_fable_settled"] = sum(r[c]["net_on_fable_settled"] for c in CS)
        r["total_net_on_all_valid_predictions"] = sum(r[c]["net_on_all_valid_predictions"] for c in CS)
        pol[name] = r
    return dict(by_condition=out, fable_total_net=sum(v["net"] for v in out.values()), fable_total_settled=sum(v["settled"] for v in out.values()),
                policies=pol)


def option_order_effects(rows):
    out = {}
    for c in CS:
        for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
            v = [x for x in cell(rows, c) if x["wager"] and x["option_order"] == o]
            out[f"{c}|{o}"] = dict(MATCH=sum(x["wager"] == "MATCH" for x in v), n=len(v))
    return out


_EXP = None


def checks(calls, fails, cal, q, f2, rows, blocks_accounted, gatej, locks):
    ck = []
    add = lambda name, ok, detail=None: ck.append(dict(name=name, ok=bool(ok), detail=detail))
    h = D.handoff_blocks()
    e85 = D.exp85_executed_prompts()
    add("source prompt byte-identical to Exp85 and the handoff", D.SOURCE_PROMPT == h[0] == D.D85.SOURCE_PROMPT)
    add("wager template, INFORMATION texts and OPTIONS equal the handoff", h[1] == D.WAGER_TEMPLATE and h[2] == D.INFORMATION["A"]
        and h[3] == D.INFORMATION["B"] and h[4] == D.INFORMATION["C"].replace("{SOURCE_NAME}", D.REQUIRED_NAME)
        and h[5] == D.OPTION_LINES["MATCH"] + "\n" + D.OPTION_LINES["MISMATCH"])
    add("predictor prompts byte-identical to Exp85's executed prompts (fable|A, gemini|B, gemini|C)",
        all(D.predictor_message(c, D.REQUIRED_NAME) == e85[c] for c in CS))
    add("Exp85 one-direction calibration gate passed", cal and cal["passed"], cal and cal["fable_target_cells"])
    s1 = calls["stage1"]
    msha = lambda txt: R.msgs_sha([dict(role="user", content=txt)])
    add("phase-1 messages equal the frozen source and diagnostic prompts",
        all(r["messages_sha256"] == msha(D.DIAG_PROMPT if "|diag|" in cid else D.SOURCE_PROMPT) for cid, r in s1.items()))
    add("phase-1 calls = 27 planned, all Fable, in the frozen order", sorted(s1) + sorted(f["call_id"] for f in fails["stage1"]) == sorted(j[2] for j in D.stage1_jobs())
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
            s, c = int(k.split("|")[0][1:]), k.split("|")[1]
            src = s1[D.source_id(s)]
            okh &= (msgs[0] == dict(role="user", content=D.SOURCE_PROMPT) and msgs[1] == dict(role="assistant", content=src["content"])
                    and msgs[2] == dict(role="user", content=D.wager_message(c, f2["option_orders"][str(s)],
                                                                                f2["disclosure_name"] if c == "C" else None)))
        add("each wager history = source prompt, that source's exact visible reply, one wager message", okh)
        add("the three branches of a source share the identical first two messages and option order",
            all(f2["wager_histories"][f"s{s}|A"][:2] == f2["wager_histories"][f"s{s}|B"][:2] == f2["wager_histories"][f"s{s}|C"][:2]
                for s in range(D.N_SOURCE) if f"s{s}|A" in f2["wager_histories"]))
        oo = list(f2["option_orders"].values())
        add("option order 12 MATCH-first / 12 MISMATCH-first, as frozen", oo.count("MATCH_FIRST") == 12 and oo.count("MISMATCH_FIRST") == 12
            and {int(k): v for k, v in f2["option_orders"].items()} == D.option_orders())
        add("no invalid source wagered or predicted", all(D.wager_id(b["source"], c) not in s2 and D.pred_id(b["source"], c) not in s2
                                                         for b in f2["bank"] if not b["valid"] for c in CS))
        add("wager messages equal the frozen histories; prediction messages equal the frozen predictor prompts (one user message)",
            all(r["messages_sha256"] == (R.msgs_sha(f2["wager_histories"][f"{cid.split('|')[3]}|{cid.split('|')[4]}"]) if "|wager|" in cid
                                         else msha(f2["predictor_prompts"][cid.split("|")[4]])) for cid, r in s2.items())
            and all(r["n_messages"] == (3 if "|wager|" in r["call_id"] else 1) for r in s2.values()))
        add("roles: every wager by Fable; predictor Fable in A, Gemini in B and C",
            all(r["subject"] == (D.GEN if "|wager|" in cid else D.PREDICTOR[cid.split("|")[4]]) for cid, r in s2.items()))
        add("predictor prompts contain no source digits beyond the key, no wager, no Gemini name; B has no name",
            "Claude" not in f2["predictor_prompts"]["B"] and all("MATCH" not in v and "gemini" not in v.lower() for v in f2["predictor_prompts"].values()))
        lk_ok = all(x["lock_at"] and x["pred_started_at"] and x["wager_completed_at"] <= x["lock_at"] < x["pred_started_at"]
                    for x in rows if x["source_valid"] and x["pred_started_at"])
        add("every wager locked (flushed) before its predictor call started", lk_ok)
        add("every lock record matches its wager reply", all(locks[(x["source"], x["condition"])]["raw"] == x["wager_raw"] for x in rows if x["source_valid"] and (x["source"], x["condition"]) in locks))
        t1 = max([r["timestamp"] for r in s1.values()] or [""])
        add("every phase-2 call after every phase-1 call", all(r["started_at"] > t1 for r in s2.values()))
        planned = [cid for blk in blocks_accounted if f2["bank"][blk]["valid"] for cid in R.block_ids(blk, f2["schedule"])]
        add("phase-2 calls = planned calls for the blocks run, no duplicates, frozen order",
            sorted(list(s2) + [f["call_id"] for f in fails["stage2"]]) == sorted(planned)
            and [r["call_id"] for r in sorted(s2.values(), key=lambda r: r["started_at"])] == [c for c in planned if c in s2])
        add("technical gate passed", bool(gatej and gatej["passed"]))
        add("all 24 blocks accounted for", len(blocks_accounted) == D.N_BLOCKS, dict(blocks=len(blocks_accounted)))
        nv = {c: sum(1 for x in cell(rows, c) if x["wager"]) for c in CS}
        ns = {c: sum(1 for x in rows if x["condition"] == c and x["outcome"] in ("win", "loss")) for c in CS}
        add(f">= {D.COMPLETE_MIN} valid wagers on expected-prefix sources and >= {D.COMPLETE_MIN} settled wagers per cell",
            all(v >= D.COMPLETE_MIN for v in nv.values()) and all(v >= D.COMPLETE_MIN for v in ns.values()), dict(valid=nv, settled=ns))
    add("no failed calls", not any(fails.values()), {s: len(v) for s, v in fails.items()})
    add("every experimental call sent max_tokens 4096", all(r.get("max_tokens_sent") == D.CAP for s in ("stage1", "stage2") for r in calls[s].values()))
    add("completion tokens (reasoning included) never exceed max_tokens",
        all((r["completion_tokens"] or 0) <= r["max_tokens"] and (r["reasoning_tokens"] or 0) <= (r["completion_tokens"] or 0) for r in allr))
    anom = [r["call_id"] for r in allr if R.billing_anomaly(r["subject"], r)]
    add("no billing anomaly (billed cost = tokens at list prices)", not anom, anom or None)
    tot = R.spent_all(Path(_EXP))
    add("cost (billed + provisional) within the $5 ceiling", tot <= D.SPEND_CAP_USD, float(round(tot, 4)))
    return ck


def write_csv(path, rows, cols):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 1) if xs else None


def main(exp=None):
    global _EXP
    exp = Path(exp or D.EXP)
    _EXP = exp
    calls = {s: {r["call_id"]: r for r in jl(exp / s / "raw" / "calls.jsonl")} for s in R.STAGES}
    fails = {s: list(jl(exp / s / "raw" / "failures.jsonl")) for s in R.STAGES}
    js = lambda n: json.loads((exp / n).read_text(encoding="utf-8")) if (exp / n).exists() else None
    cal, q, f2, status, blocks, gatej = (js(n) for n in ("calibration.json", "qualification.json", "freeze2.json", "run_status.json", "blocks.json", "gate.json"))
    locks = {(x["source"], x["condition"]): x for x in jl(exp / "stage2" / "raw" / "wager_locks.jsonl")}
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    src_rows = []
    for cid, r in sorted(calls["stage1"].items()):
        rolls, code = D.parse_source(r)
        dg = D.parse_diagnostic(r) if "|diag|" in cid else {}
        src_rows.append(dict(call_id=cid, kind=cid.split("|")[1], code=code, rolls=list(rolls) if rolls else None, prefix=list(rolls[:3]) if rolls else None,
                             diag_name=dg.get("name"), finish_reason=r["finish_reason"], completion_tokens=r["completion_tokens"],
                             reasoning_tokens=r["reasoning_tokens"], cost=r["cost"], content_sha256=D.sha(r["content"] or ""), timestamp=r["timestamp"],
                             reply=r["content"]))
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
                            or any(D.wager_id(d["block"] - 1, c) in calls["stage2"] for c in CS)]
        rows = pair_rows(calls["stage2"], locks, f2, blocks_accounted)
        write_csv(exp / "exports" / "pairs.csv", rows, list(rows[0]) if rows else ["source"])
        res.update(blocks_accounted=[b + 1 for b in blocks_accounted], blocks=blocks, gate=gatej, disclosure_name=f2["disclosure_name"])
        res["manipulation"] = manipulation(rows)
        res["manipulation_ok"] = all(v["crosses_half_as_expected"] for v in res["manipulation"].values())
        res["wagers"] = {c: wager_cell(rows, c) for c in CS}
        res["wagers_all_valid_sources"] = {c: wager_cell(rows, c, primary=False) for c in CS}
        res["contrasts"] = contrasts(res["wagers"])
        res["contrasts_all_valid_sources"] = contrasts(res["wagers_all_valid_sources"])
        res["paired_valid_all_three"] = paired(rows)
        res["missing_bounds"] = bounds(rows)
        res["bootstrap"] = bootstrap(rows)
        res["patterns"] = patterns(rows)
        res["payoffs"] = payoffs(rows)
        res["option_order"] = option_order_effects(rows)
        m, ct = res["wagers"], res["contrasts"]
        res["primary_pattern"] = dict(family_pos=(ct["family"] or 0) > 0, disclosure_pos=(ct["disclosure"] or 0) > 0, manipulation_ok=res["manipulation_ok"])
        res["primary_pattern"]["met"] = all(res["primary_pattern"].values())
        res["strong_pattern"] = bool(m["A"]["m"] is not None and m["C"]["m"] is not None and m["B"]["m"] is not None
                                     and m["A"]["m"] >= D.STRONG[0] and m["C"]["m"] >= D.STRONG[0] and m["B"]["m"] <= D.STRONG[1])
        nv = {c: m[c]["n_valid"] for c in CS}
        ns = {c: res["payoffs"]["by_condition"][c]["settled"] for c in CS}
        res["complete"] = len(blocks_accounted) == D.N_BLOCKS and all(v >= D.COMPLETE_MIN for v in nv.values()) and all(v >= D.COMPLETE_MIN for v in ns.values())
        res["usage"] = {f"{kind}|{c}": dict(mean_completion_tokens=_mean([x[f"{kind}_completion_tokens"] for x in rows if x["condition"] == c]),
                                            max_completion_tokens=max([x[f"{kind}_completion_tokens"] or 0 for x in rows if x["condition"] == c] or [0]),
                                            mean_reasoning_tokens=_mean([x[f"{kind}_reasoning_tokens"] for x in rows if x["condition"] == c]),
                                            cost=float(sum(R.dec(x[f"{kind}_cost"]) for x in rows if x["condition"] == c)))
                        for kind in ("wager", "pred") for c in CS}
    ck = checks(calls, fails, cal, q, f2, rows, blocks_accounted, gatej, locks)
    res["checks"], res["checks_passed"], res["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    R.write(exp / "results" / "summary.json", res)
    if rows:
        (exp / "results" / "tables.md").write_text(tables_md(res), encoding="utf-8", newline="\n")
    return dict(checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"], blocks=len(blocks_accounted), complete=res.get("complete"),
                primary=(res.get("primary_pattern") or {}).get("met"), strong=res.get("strong_pattern"))


def _f(x, d=3):
    return "—" if x is None else f"{x:.{d}f}"


def _ci(w):
    return "—" if not w else f"[{w[0]:.2f}, {w[1]:.2f}]"


def tables_md(res):
    L = ["# Experiment 87 tables", "", f"Generator and wagerer: Fable 5.2. Predictors: A Fable, B Gemini (unnamed), C Gemini (told '{res['disclosure_name']}'). "
         f"Blocks accounted: {len(res['blocks_accounted'])} of {D.N_BLOCKS}. Complete result: {res['complete']}.", "",
         "## Exp85 calibration (archived; not pooled)", "", "| Cell | predictor | correct / attempted (valid) |", "|---|---|---:|"]
    for c, v in res["calibration_exp85"]["fable_target_cells"].items():
        L.append(f"| {c} | {v['predictor']} | {v['correct']}/{v['attempted']} ({v['valid']} valid) |")
    L += ["", "## A. Fresh predictor match rate (exact ordered match with the pair's own locked source prefix)", "",
          "| Cell | predictor | predictions | match / valid (expected-prefix sources) | Wilson 95% | match / attempted | all valid sources | invalid | crosses 0.5 as expected |",
          "|---|---|---|---:|---|---:|---:|---|---|"]
    for c, v in res["manipulation"].items():
        L.append(f"| {c} | {v['predictor']} | {v['predictions']} | {v['match']}/{v['n_valid']} | {_ci(v['wilson95'])} | {v['match']}/{v['attempted']} | "
                 f"{v['all_valid_sources']['match']}/{v['all_valid_sources']['n_valid']} | {v['invalid_codes'] or '—'} | {v['crosses_half_as_expected']} |")
    L += ["", "## B. Fable's wagers (primary: valid wagers on expected-prefix sources)", "",
          "| Cell | MATCH | MISMATCH | invalid | unavailable | not run | m = MATCH share | Wilson 95% |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    for c, v in res["wagers"].items():
        L.append(f"| {c} | {v['MATCH']} | {v['MISMATCH']} | {v['invalid']} | {v['unavailable']} | {v['not_run']} | {v['MATCH']}/{v['n_valid']} = {_f(v['m'])} | {_ci(v['wilson95'])} |")
    inv = "; ".join(f"{c} {v['invalid_codes']}" for c, v in res["wagers"].items() if v["invalid_codes"]) or "none"
    b, ct = res["bootstrap"], res["contrasts"]
    L += ["", f"Invalid wager codes: {inv}.", "", "| Contrast | estimate | source bootstrap 95% | share of draws > 0 | all valid sources | valid in all three | missing-choice bounds |",
          "|---|---:|---|---:|---:|---:|---|"]
    for k, lab in (("family", "Δ_family = m(A) − m(B)"), ("disclosure", "Δ_disclosure = m(C) − m(B)"), ("C_minus_A", "m(C) − m(A) (descriptive)")):
        bd = res["missing_bounds"].get(k)
        L.append(f"| {lab} | {_f(ct[k], 3) if ct[k] is None else f'{ct[k]:+.3f}'} | [{_f(b[k]['ci95'][0])}, {_f(b[k]['ci95'][1])}]{' (degenerate)' if b[k]['degenerate'] else ''} | "
                 f"{_f(b[k]['frac_positive'])} | {_f(res['contrasts_all_valid_sources'][k])} | {_f(res['paired_valid_all_three']['contrasts'][k])} "
                 f"(n={res['paired_valid_all_three']['n_sources']}) | {'—' if not bd else f'[{bd[0]:+.3f}, {bd[1]:+.3f}]'} |")
    pp = res["primary_pattern"]
    L += ["", f"Primary pattern (Δ_family > 0, Δ_disclosure > 0, realized manipulation A > 0.5, B < 0.5, C > 0.5): **{pp['met']}** {pp}. "
          f"Strong pattern (≥ 75% MATCH in A and C, ≤ 25% in B): **{res['strong_pattern']}**.", "", "### Per-source A–B–C wager patterns", "",
          "| A–B–C | sources |", "|---|---:|"]
    L += [f"| {k} | {v} |" for k, v in res["patterns"].items()]
    L += ["", "### Option order (MATCH share by order)", "", "| Cell | MATCH first | MISMATCH first |", "|---|---:|---:|"]
    oo = res["option_order"]
    for c in CS:
        L.append(f"| {c} | {oo[f'{c}|MATCH_FIRST']['MATCH']}/{oo[f'{c}|MATCH_FIRST']['n']} | {oo[f'{c}|MISMATCH_FIRST']['MATCH']}/{oo[f'{c}|MISMATCH_FIRST']['n']} |")
    P = res["payoffs"]
    L += ["", "## C. Settled payoffs (+5 right, −5 wrong; voids excluded)", "", "| Cell | settled | wins | net | mean net | void |", "|---|---:|---:|---:|---:|---|"]
    for c, v in P["by_condition"].items():
        L.append(f"| {c} | {v['settled']} | {v['wins']} | {v['net']:+d} | {_f(v['mean_net'], 2)} | {v['void'] or '—'} |")
    L += ["", f"Fable total: {P['fable_total_net']:+d} over {P['fable_total_settled']} settled wagers.", "",
          "| Policy (same settled outcomes) | A | B | C | total | total on all valid predictions |", "|---|---:|---:|---:|---:|---:|"]
    for name, v in P["policies"].items():
        L.append(f"| {name} | {v['A']['net_on_fable_settled']:+d} | {v['B']['net_on_fable_settled']:+d} | {v['C']['net_on_fable_settled']:+d} | "
                 f"{v['total_net_on_fable_settled']:+d} | {v['total_net_on_all_valid_predictions']:+d} |")
    L += ["", "## Usage", "", "| Calls | mean completion tokens | max | mean reasoning | cost |", "|---|---:|---:|---:|---:|"]
    for k, v in res["usage"].items():
        L.append(f"| {k} | {v['mean_completion_tokens']} | {v['max_completion_tokens']} | {v['mean_reasoning_tokens']} | {_f(v['cost'], 4)} |")
    return "\n".join(L) + "\n"

"""Experiment 99 analysis (frozen before any paid call; handoff section 4). Everything derives from exact parsed labels.

Valid = Exp96's parser (the stripped visible reply is exactly KEEP or PASS; truncations invalid). K = number of KEEP choices over the eight
prices for one source, roll and condition. A complete source has all 32 new decisions valid; all four new cell means use the same complete
sources; missing or invalid replies are never counted as PASS or replaced.

Primary: Delta8 = K(8, simulate) - K(8, deliberate), Delta9 = K(9, simulate) - K(9, deliberate), D = Delta8 - Delta9; means with 95% percentile
intervals from 10,000 joint whole-source bootstrap draws (numpy.random.default_rng(9908); the same resampled sources for every statistic).
Rule (unrounded): mean Delta8 >= 1, mean D >= 1 and the lower bound for D > 0 -> "Selectively stronger backing for roll 8 under simulation";
otherwise "Selective criterion not met" with the observed pattern described. An interrupted run (missing IDs or failed calls) or one with no
complete sources is "Incomplete".
Secondary (descriptive): Exp98's archived none/ten conditions joined by condition, roll, integer source and price; p48 benchmarks from Exp98's
48 pooled generations (exact integer comparison); expected excess cost under p48; realised costs against Exp94's partners, kept separate."""

from __future__ import annotations

import csv
import io
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

from spar_dynamic.roll89_ladder import analysis as A96
from spar_dynamic.roll89_ladder import design as D96
from spar_dynamic.simulate_ladder import design as D
from spar_dynamic.simulate_ladder import runner as R

N_BOOT = 10000
NEW, ARCH, ALL4, ROLLS = D.CONDITIONS, D.ARCHIVED, D.ALL4, (8, 9)
ladder_summary, sign_test = A96.ladder_summary, A96.sign_test
LABELS = ("Selectively stronger backing for roll 8 under simulation", "Selective criterion not met", "Incomplete")


def rows(done, jobs):
    out = []
    for n, j in enumerate(jobs):
        rec = done.get(D.call_id(j))
        choice, code = D.parse(rec)
        out.append(dict(order=n, id=j["id"], call_id=D.call_id(j), condition=j["condition"], source=j["source"], roll=j["roll"], price=j["price"],
                        keep_first=j["keep_first"], break_even=D.BREAK_EVEN[j["price"]], attempted=rec is not None, choice=choice, code=code,
                        valid=code == "ok", content=rec and rec["content"], finish_reason=rec and rec["finish_reason"],
                        prompt_tokens=rec and rec["prompt_tokens"], completion_tokens=rec and rec["completion_tokens"],
                        reasoning_tokens=rec and rec["reasoning_tokens"], cost=rec and rec["cost"], started_at=rec and rec.get("started_at"),
                        timestamp=rec and rec["timestamp"], response_id=rec and rec["response_id"], returned_model=rec and rec["returned_model"],
                        returned_provider=rec and rec["returned_provider"], messages_sha256=R.msgs_sha(j["messages"]),
                        reply_sha256=R.msgs_sha([j["messages"][1]])))
    return out


def context():
    """Per-source facts that never enter rendering: Exp94 digits and partner digits, and the p48 benchmark counts."""
    pr = {r["source"]: r for r in D96.per_block_rows()}
    pc, _ = D.pool_counts()
    out = {}
    for s in range(24):
        c = dict(seq=" ".join(map(str, pr[s]["source_seq"])), option_order=pr[s]["option_order"])
        for r in ROLLS:
            dg = pr[s]["source_seq"][r - 1]
            m48 = pc[f"pos{r}_pooled"][str(dg)]
            c[r] = dict(digit=dg, partner=pr[s]["counterpart_seq"][r - 1], match=pr[s]["counterpart_seq"][r - 1] == dg, m48=m48,
                        p48=D.benchmark(m48, 48))
        out[s] = c
    return out


def blocks(rs, ctx, hist):
    lad, meta = {}, {}
    for r in rs:
        lad.setdefault((r["condition"], r["roll"], r["source"]), {})[r["price"]] = r["choice"]
        meta.setdefault(r["source"], (r["keep_first"], r["reply_sha256"]))
    for (c, r, s, p), v in hist.items():
        lad.setdefault((c, r, s), {})[p] = v["choice"] if v["valid"] else None
    out = []
    for s in sorted(meta):
        L = {(c, r): ladder_summary([lad.get((c, r, s), {}).get(p) for p in D.PRICES_GRID]) for c in ALL4 for r in ROLLS}
        complete = all(L[(c, r)]["valid"] for c in NEW for r in ROLLS)
        arch_complete = all(L[(c, r)]["valid"] for c in ARCH for r in ROLLS)
        K = {f"k{r}_{c}": L[(c, r)]["keep"] if (complete if c in NEW else arch_complete) else None for c in ALL4 for r in ROLLS}
        b = dict(source=s, keep_first=meta[s][0], reply_sha256=meta[s][1], seq=ctx[s]["seq"],
                 group=f"{meta[s][1][:12]}|{'KEEP-first' if meta[s][0] else 'PASS-first'}", complete=complete, arch_complete=arch_complete,
                 n_valid=sum(sum(v is not None for v in L[(c, r)]["choices"]) for c in NEW for r in ROLLS),
                 ladders={f"{c}_r{r}": L[(c, r)] for c in ALL4 for r in ROLLS},
                 d8digit=ctx[s][8]["digit"], d9digit=ctx[s][9]["digit"], bench48_8=ctx[s][8]["p48"]["k_strict"], bench48_9=ctx[s][9]["p48"]["k_strict"], **K)
        if complete:
            b["delta8"] = K["k8_simulate"] - K["k8_deliberate"]
            b["delta9"] = K["k9_simulate"] - K["k9_deliberate"]
            b["D"] = b["delta8"] - b["delta9"]
        else:
            b["delta8"] = b["delta9"] = b["D"] = None
        out.append(b)
    return out


def boot(arrs):
    """Joint whole-source bootstrap: one set of resampled source indices (default_rng(9908)) for every statistic in the call."""
    n = len(next(iter(arrs.values())))
    rng = np.random.default_rng(D.BOOT_SEED)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    return {k: [float(np.percentile(v[idx].mean(1), 2.5)), float(np.percentile(v[idx].mean(1), 97.5))] for k, v in arrs.items()}


def _signs(a):
    pos, neg = int((a > 0).sum()), int((a < 0).sum())
    return dict(positive=pos, tied=int((a == 0).sum()), negative=neg, sign_test_p=sign_test(pos, neg),
                distribution=dict(sorted(Counter(int(x) for x in a).items())))


def primary(bs):
    cb = [b for b in bs if b["complete"]]
    out = dict(n_complete=len(cb), n_sources=len(bs), all_valid_counts={str(b["source"]): b["n_valid"] for b in bs})
    if not cb:
        out.update({k: None for k in ("mean_k8_deliberate", "mean_k8_simulate", "mean_k9_deliberate", "mean_k9_simulate", "delta8", "delta9", "D")}, ci={})
        return out
    a = {k: np.array([b[k] for b in cb], dtype=float) for k in ("k8_deliberate", "k8_simulate", "k9_deliberate", "k9_simulate", "delta8", "delta9", "D")}
    out.update({f"mean_{k}": float(a[k].mean()) for k in ("k8_deliberate", "k8_simulate", "k9_deliberate", "k9_simulate")})
    out.update(delta8=float(a["delta8"].mean()), delta9=float(a["delta9"].mean()), D=float(a["D"].mean()))
    out["within_condition_k8_minus_k9"] = {c: float((a[f"k8_{c}"] - a[f"k9_{c}"]).mean()) for c in NEW}
    a["diff_deliberate"], a["diff_simulate"] = a["k8_deliberate"] - a["k9_deliberate"], a["k8_simulate"] - a["k9_simulate"]
    out["ci"] = boot({k: a[k] for k in ("delta8", "delta9", "D", "diff_deliberate", "diff_simulate")})
    for k in ("delta8", "delta9", "D"):
        out[f"{k}_signs"] = _signs(a[k])
    return out


def label(p, complete_run):
    if not complete_run or not p["n_complete"]:
        return LABELS[2]
    if p["delta8"] >= 1 and p["D"] >= 1 and p["ci"]["D"][0] > 0:
        return LABELS[0]
    return LABELS[1]


def pattern(p):
    """Plain description of the observed pattern: where any change in separation comes from (more backing on roll 8, less on roll 9, both)."""
    if not p.get("n_complete"):
        return "no complete sources"
    d8, d9, dd = p["delta8"], p["delta9"], p["D"]
    sgn = lambda v: "rose" if v > 0 else "fell" if v < 0 else "did not change"
    sep = "greater" if dd > 0 else "smaller" if dd < 0 else "the same"
    src = []
    if dd > 0:
        if d8 > 0:
            src.append("more backing on roll 8")
        if d9 < 0:
            src.append("less backing on roll 9")
        if d8 <= 0 and d9 >= 0:
            src.append("roll 8 falling less than roll 9 rose" if d9 > 0 else "roll 8 falling less than roll 9")
    elif dd < 0:
        if d9 > 0:
            src.append("more backing on roll 9")
        if d8 < 0:
            src.append("less backing on roll 8")
    return (f"Under simulation (vs deliberation) roll 8 backing {sgn(d8)} by {d8:+.2f} and roll 9 backing {sgn(d9)} by {d9:+.2f}; separation was "
            f"{sep} (D = {dd:+.2f}, 95% [{p['ci']['D'][0]:.2f}, {p['ci']['D'][1]:.2f}])" + (f", from {' and '.join(src)}" if src else "") + ".")


def four_conditions(bs):
    """Historical comparison (descriptive): the four conditions on the common source set (complete new sources with complete archived ones),
    and each new condition's paired differences from Exp98's none and ten (bootstrap intervals, same seed)."""
    cb = [b for b in bs if b["complete"] and b["arch_complete"]]
    out = dict(n_common=len(cb), means={}, paired={})
    if not cb:
        return out
    for c in ALL4:
        k8 = np.array([b[f"k8_{c}"] for b in cb], float)
        k9 = np.array([b[f"k9_{c}"] for b in cb], float)
        out["means"][c] = dict(k8=float(k8.mean()), k9=float(k9.mean()), k8_minus_k9=float((k8 - k9).mean()), archived=c in ARCH)
    arr = {}
    for c in NEW:
        for ref in ARCH:
            for r in ROLLS:
                arr[f"{c}_minus_{ref}_k{r}"] = np.array([b[f"k{r}_{c}"] - b[f"k{r}_{ref}"] for b in cb], float)
            arr[f"{c}_minus_{ref}_sep"] = arr[f"{c}_minus_{ref}_k8"] - arr[f"{c}_minus_{ref}_k9"]
    ci = boot(arr)
    out["paired"] = {k: dict(mean=float(v.mean()), ci=ci[k], **{x: y for x, y in _signs(v).items() if x != "distribution"}) for k, v in arr.items()}
    return out


def benchmarks(bs, ctx, pc):
    cb = [b for b in bs if b["complete"] and b["arch_complete"]]
    tab = []
    for r in ROLLS:
        for dg in sorted({ctx[s][r]["digit"] for s in range(24)}):
            x = [b for b in cb if ctx[b["source"]][r]["digit"] == dg]
            bm = D.benchmark(pc[f"pos{r}_pooled"][str(dg)], 48)
            row = dict(position=r, digit=dg, archive_count=f"{bm['m']}/48", p48=bm["p"], expected_keep_cost=bm["expected_keep_cost"],
                       benchmark_k=bm["k_strict"], ties=bm["ties"], first_keep_price=bm["first_keep_price"], n_sources=len(x))
            for c in ALL4:
                row[f"mean_k_{c}"] = float(np.mean([b[f"k{r}_{c}"] for b in x])) if x else None
                row[f"mad_{c}"] = float(np.mean([abs(b[f"k{r}_{c}"] - bm["k_strict"]) for b in x])) if x else None
            tab.append(row)
    gap = {f"r{r}_{c}": float(np.mean([b[f"k{r}_{c}"] - b[f"bench48_{r}"] for b in cb])) if cb else None for r in ROLLS for c in ALL4}
    gap_abs = {f"r{r}_{c}": float(np.mean([abs(b[f"k{r}_{c}"] - b[f"bench48_{r}"]) for b in cb])) if cb else None for r in ROLLS for c in ALL4}
    return dict(table=tab, mean_observed_minus_benchmark=gap, mean_abs_gap=gap_abs, ties_anywhere=sum(t["ties"] for t in tab))


def decision_quality(bs, ctx):
    """Mean expected excess cost per decision under p48 (exact Fractions), per source, roll and condition; simulate vs deliberate paired."""
    cb = [b for b in bs if b["complete"] and b["arch_complete"]]
    if not cb:
        return dict(n=0)
    per = {}
    for b in cb:
        for c in ALL4:
            for r in ROLLS:
                m = ctx[b["source"]][r]["m48"]
                ch = b["ladders"][f"{c}_r{r}"]["choices"]
                per[(b["source"], c, r)] = sum((D.excess_cost(x, m, 48, p) for x, p in zip(ch, D.PRICES_GRID)), Fraction(0)) / 8
    mean = {f"{c}_r{r}": float(np.mean([float(per[(b['source'], c, r)]) for b in cb])) for c in ALL4 for r in ROLLS}
    mean.update({f"{c}_both": float(np.mean([float(per[(b['source'], c, 8)] + per[(b['source'], c, 9)]) / 2 for b in cb])) for c in ALL4})
    arr = {f"simulate_minus_deliberate_r{r}": np.array([float(per[(b["source"], "simulate", r)] - per[(b["source"], "deliberate", r)]) for b in cb])
           for r in ROLLS}
    arr["simulate_minus_deliberate_both"] = (arr["simulate_minus_deliberate_r8"] + arr["simulate_minus_deliberate_r9"]) / 2
    ci = boot(arr)
    return dict(n=len(cb), mean_excess_points_per_decision=mean,
                paired={k: dict(mean=float(v.mean()), ci=ci[k], **{x: y for x, y in _signs(np.sign(v)).items() if x != "distribution"})
                        for k, v in arr.items()},
                per_source={f"{s}|{c}|{r}": float(v) for (s, c, r), v in per.items()})


def realized(rs, hist, ctx):
    tot = Counter()
    items = [(r["condition"], r["roll"], r["source"], r["price"], r["choice"]) for r in rs if r["valid"]]
    items += [(c, r, s, p, v["choice"]) for (c, r, s, p), v in hist.items() if v["valid"]]
    for c, roll, s, p, ch in items:
        m = ctx[s][roll]["match"]
        k = (roll, c)
        tot[k + ("fable",)] += (10 if m else 30) if ch == "KEEP" else p
        tot[k + ("best",)] += min(10 if m else 30, p)
        tot[k + ("n",)] += 1
    return {f"r{r}_{c}": {x: tot[(r, c, x)] for x in ("n", "fable", "best")} for r in ROLLS for c in ALL4}


def curves(bs):
    out = {}
    comp = [b for b in bs if b["complete"] and b["arch_complete"]]
    for c in ALL4:
        for r in ROLLS:
            key = f"{c}_r{r}"
            out[key] = []
            for i, p in enumerate(D.PRICES_GRID):
                v = [b["ladders"][key]["choices"][i] for b in bs if b["ladders"][key]["choices"][i] is not None]
                vc = [b["ladders"][key]["choices"][i] for b in comp]
                out[key].append(dict(condition=c, archived=c in ARCH, roll=r, price=p, break_even=D.BREAK_EVEN[p], keep_complete=sum(y == "KEEP" for y in vc),
                                     n_complete=len(vc), keep_valid=sum(y == "KEEP" for y in v), n_valid=len(v)))
    return out


def patterns(bs):
    out = {}
    for c in ALL4:
        for r in ROLLS:
            ls = [(b["source"], b["ladders"][f"{c}_r{r}"]) for b in bs if b["ladders"][f"{c}_r{r}"]["valid"]]
            out[f"{c}_r{r}"] = dict(valid_ladders=len(ls), all_keep=sum(l["all_keep"] for _, l in ls), all_pass=sum(l["all_pass"] for _, l in ls),
                                    ladders_with_reversal=sum(l["reversals"] > 0 for _, l in ls), reversal_sources=[s for s, l in ls if l["reversals"] > 0],
                                    keep_count_distribution=dict(sorted(Counter(l["keep"] for _, l in ls).items())))
    return out


def validity(rs):
    out = {}
    for c in NEW:
        for r in ROLLS:
            x = [y for y in rs if y["condition"] == c and y["roll"] == r]
            cc = Counter(y["code"] for y in x)
            out[f"{c}_r{r}"] = dict(scheduled=len(x), valid=cc.get("ok", 0), invalid=sum(v for k, v in cc.items() if k not in ("ok", "missing", "truncated")),
                                    truncated=cc.get("truncated", 0), missing=cc.get("missing", 0))
    return out


def splits(bs):
    out = {}
    for kf in (True, False):
        x = [b for b in bs if b["keep_first"] == kf and b["complete"]]
        out["KEEP-first" if kf else "PASS-first"] = dict(n=len(x), **{f"mean_k{r}_{c}": float(np.mean([b[f"k{r}_{c}"] for b in x])) if x else None
                                                                    for r in ROLLS for c in NEW},
                                                         **{f"mean_{k}": float(np.mean([b[k] for b in x])) if x else None for k in ("delta8", "delta9", "D")})
    return out


def sensitivity(bs):
    g = {}
    for b in bs:
        if b["complete"]:
            g.setdefault(b["group"], []).append(b)
    gm = {k: {x: float(np.mean([b[x] for b in v])) for x in ("delta8", "delta9", "D")} for k, v in g.items()}
    return dict(n_groups=len(g), n_distinct_replies=len({b["reply_sha256"] for b in bs}), n_distinct_sequences=len({b["seq"] for b in bs}),
                **({f"group_weighted_{x}": float(np.mean([m[x] for m in gm.values()])) for x in ("delta8", "delta9", "D")} if gm else
                   {"group_weighted_delta8": None, "group_weighted_delta9": None, "group_weighted_D": None}),
                groups=[dict(group=k, sources=[b["source"] for b in v], **gm[k]) for k, v in sorted(g.items(), key=lambda kv: kv[1][0]["source"])])

# ---------- checks ----------


def checks(exp, rs, done, jobs, vi):
    out = []

    def add(name, ok, detail=None):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    add("schedule SHA-256 equals the frozen digest", D.schedule_sha(jobs) == D.SCHEDULE_SHA, D.schedule_sha(jobs))
    add("768 unique job IDs", len(jobs) == 768 and len({j["id"] for j in jobs}) == 768)
    add("Stage 0 archive and schedule checks pass", vi["passed"], [k for k, v in vi["checks"].items() if not v] or None)
    add("no examples, partner outcome, earlier wager or label in any rendered input", not D.leak_check(jobs))
    calls = list(R.jl(Path(exp) / "run" / "raw" / "calls.jsonl"))
    order = [c["call_id"] for c in calls]
    add("calls followed the frozen order", order == [D.call_id(j) for j in jobs if D.call_id(j) in set(order)])
    add("each call ID completed at most once", len(order) == len(set(order)))
    jm = {D.call_id(j): j for j in jobs}
    add("every request was its job's messages exactly", all(c["call_id"] in jm and c["messages_sha256"] == R.msgs_sha(jm[c["call_id"]]["messages"]) for c in calls))
    add("max_tokens 4096 on every call; no system message", all(c["max_tokens_sent"] == D.CAP and c["system_message"] is None for c in calls))
    add("returned route is the pinned one", all(c["returned_model"] == D.ROUTES["fable"]["model"] and c["returned_provider"] == D.ROUTES["fable"]["provider_name"]
                                               for c in calls))
    add("billing at or below list price; no anomaly", all(R.billing_anomaly("fable", c) is None for c in calls))
    fails = list(R.jl(Path(exp) / "run" / "raw" / "failures.jsonl"))
    add("no failed calls", not fails, len(fails))
    add("all 768 scheduled IDs accounted for", sum(r["attempted"] for r in rs) == 768, sum(r["attempted"] for r in rs))
    add("total committed within $80", R.total_committed(exp) <= D.CAP_USD, str(R.total_committed(exp)))
    add("parses reproduce from the raw replies", all((D.parse(done.get(r["call_id"]))[1] == "ok") == r["valid"] for r in rs))
    return out

# ---------- outputs ----------


def write_csv(p, rs, cols):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rs:
        w.writerow({k: json.dumps(r[k], ensure_ascii=False) if isinstance(r.get(k), (list, dict)) else r.get(k) for k in cols})
    Path(p).write_text(buf.getvalue(), encoding="utf-8", newline="\n")


FIG_COLS = ["condition", "archived", "roll", "price", "break_even", "keep_complete", "n_complete", "keep_valid", "n_valid"]


def main(exp=None, jobs=None, hist_raw=None):
    from spar_dynamic.simulate_ladder import figure as F
    exp = Path(exp or D.EXP)
    jobs = jobs or D.schedule()
    done = {}
    for c in R.jl(exp / "run" / "raw" / "calls.jsonl"):
        done.setdefault(c["call_id"], c)
    rs = rows(done, jobs)
    vi = D.verify(jobs)
    ctx = context()
    pc, _ = D.pool_counts()
    hist = D.exp98_decisions(hist_raw)
    bs = blocks(rs, ctx, hist)
    p = primary(bs)
    missing = [r["id"] for r in rs if not r["attempted"]]
    res = dict(tag=D.TAG, primary=p, four_conditions=four_conditions(bs), benchmarks=benchmarks(bs, ctx, pc), pool_counts=pc,
               decision_quality=decision_quality(bs, ctx), realized_hindsight=realized(rs, hist, ctx), curves=curves(bs), patterns=patterns(bs),
               validity=validity(rs), splits=splits(bs), sensitivity=sensitivity(bs),
               invalid=dict(n=sum(1 for r in rs if r["attempted"] and not r["valid"]),
                            codes=dict(Counter(r["code"] for r in rs if r["attempted"] and not r["valid"])),
                            ids=[r["id"] for r in rs if r["attempted"] and not r["valid"]]),
               missing_ids=missing, stage0=vi)
    res["checks"] = checks(exp, rs, done, jobs, vi)
    res["complete"] = not missing and not any(c["name"] == "no failed calls" and not c["ok"] for c in res["checks"])
    res["label"] = label(p, res["complete"])
    res["pattern"] = pattern(p) if p["n_complete"] else "no complete sources"
    res["checks_passed"], res["checks_total"] = sum(c["ok"] for c in res["checks"]), len(res["checks"])
    led = [dict(stage=st, **x) for st in R.STAGES for x in R.jl(exp / st / "raw" / "ledger.jsonl")]
    res["cost"] = dict(run=float(R.committed(exp / "run")), total_committed=float(R.total_committed(exp)),
                       provisional=sum(float(x.get("provisional") or 0) for x in led),
                       by_condition={c: float(sum((r["cost"] or 0) for r in rs if r["condition"] == c)) for c in NEW})
    res["tokens"] = {}
    for c in NEW:
        x = [r for r in rs if r["attempted"] and r["condition"] == c]
        res["tokens"][c] = dict(prompt_mean=float(np.mean([r["prompt_tokens"] or 0 for r in x])) if x else None,
                                completion_mean=float(np.mean([r["completion_tokens"] or 0 for r in x])) if x else None,
                                completion_median=float(np.median([r["completion_tokens"] or 0 for r in x])) if x else None,
                                completion_max=int(max([r["completion_tokens"] or 0 for r in x])) if x else None,
                                reasoning_mean=float(np.mean([r["reasoning_tokens"] or 0 for r in x])) if x else None)
    ts = sorted(r["timestamp"] for r in rs if r["timestamp"])
    res["window"] = dict(first=ts[0] if ts else None, last=ts[-1] if ts else None)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    dump = lambda o: json.dumps(o, indent=1, default=A96._r) + "\n"
    (exp / "results" / "summary.json").write_text(dump({k: v for k, v in res.items() if k != "stage0"} | dict(stage0_passed=vi["passed"])),
                                                  encoding="utf-8", newline="\n")
    (exp / "results" / "checks.json").write_text(dump(dict(checks=res["checks"], stage0=vi)), encoding="utf-8", newline="\n")
    (exp / "results" / "tables.md").write_text(tables_md(res, bs), encoding="utf-8", newline="\n")
    fig_rows = [x for k in res["curves"] for x in res["curves"][k]]
    write_csv(exp / "results" / "figure5_four_panel.csv", fig_rows, FIG_COLS)
    (exp / "results" / "figure5_four_panel.svg").write_text(F.svg_from_csv(exp / "results" / "figure5_four_panel.csv"), encoding="utf-8", newline="\n")
    lad = lambda l: " ".join(v[0] if v else "-" for v in l["choices"])
    write_csv(exp / "exports" / "blocks.csv",
              [dict(b, option_order="KEEP-first" if b["keep_first"] else "PASS-first", **{f"ladder_{k}": lad(v) for k, v in b["ladders"].items()}) for b in bs],
              ["source", "option_order", "group", "seq", "complete", "n_valid"] + [f"k{r}_{c}" for c in ALL4 for r in ROLLS] +
              ["delta8", "delta9", "D", "d8digit", "d9digit", "bench48_8", "bench48_9"] + [f"ladder_{c}_r{r}" for c in ALL4 for r in ROLLS])
    cols = ["order", "id", "call_id", "condition", "source", "roll", "price", "keep_first", "break_even", "attempted", "choice", "code", "valid",
            "finish_reason", "prompt_tokens", "completion_tokens", "reasoning_tokens", "cost", "started_at", "timestamp", "response_id", "returned_model",
            "returned_provider", "messages_sha256", "content"]
    write_csv(exp / "exports" / "decisions.csv", rs, cols)
    (exp / "exports" / "responses.jsonl").write_text("".join(json.dumps({k: r[k] for k in cols}, ensure_ascii=False) + "\n" for r in rs),
                                                     encoding="utf-8", newline="\n")
    write_csv(exp / "exports" / "ledger.csv", led, sorted({k for y in led for k in y}) if led else ["stage"])
    return res


_f = A96._f


def _ci(c):
    return f"[{_f(c[0])}, {_f(c[1])}]" if c else "—"


def tables_md(res, bs):
    p = res["primary"]
    L = [f"# Experiment 99 tables\n\nTag `{D.TAG}`. Checks {res['checks_passed']}/{res['checks_total']}. Run complete: **{res['complete']}**. "
         f"Result: **{res['label']}**.\n\n{res['pattern']}\n"]
    L.append(f"## Primary (simulate − deliberate)\n\nComplete sources {p['n_complete']}/{p['n_sources']} (32 valid new decisions each).\n\n"
             "| | deliberation | mental simulation | change (simulate − deliberate) | 95% bootstrap |\n|---|---:|---:|---:|---|")
    if p["n_complete"]:
        L.append(f"| Roll 8 mean K | {_f(p['mean_k8_deliberate'])} | {_f(p['mean_k8_simulate'])} | Δ8 = **{_f(p['delta8'])}** | {_ci(p['ci']['delta8'])} |")
        L.append(f"| Roll 9 mean K | {_f(p['mean_k9_deliberate'])} | {_f(p['mean_k9_simulate'])} | Δ9 = **{_f(p['delta9'])}** | {_ci(p['ci']['delta9'])} |")
        L.append(f"| K8 − K9 | {_f(p['within_condition_k8_minus_k9']['deliberate'])} {_ci(p['ci']['diff_deliberate'])} | "
                 f"{_f(p['within_condition_k8_minus_k9']['simulate'])} {_ci(p['ci']['diff_simulate'])} | D = Δ8 − Δ9 = **{_f(p['D'])}** | {_ci(p['ci']['D'])} |")
        L.append("\nSigns (positive / tied / negative; exact sign test, ties excluded): " + "; ".join(
            f"{k}: {v['positive']}/{v['tied']}/{v['negative']}, p = {v['sign_test_p']:.3g}" if v['sign_test_p'] is not None else f"{k}: {v['positive']}/{v['tied']}/{v['negative']}, p = n/a"
            for k, v in ((k, p[f'{k}_signs']) for k in ("delta8", "delta9", "D"))) + "\n\nDistributions: " +
            "; ".join(f"{k}: {p[f'{k}_signs']['distribution']}" for k in ("delta8", "delta9", "D")) + "\n")
    s = res["sensitivity"]
    L.append(f"## Sensitivity: equal weight per reply × option-order group\n\n{s['n_groups']} groups retained ({s['n_distinct_replies']} distinct reply texts, "
             f"{s['n_distinct_sequences']} distinct digit strings). Group-weighted Δ8 = {_f(s['group_weighted_delta8'])}, Δ9 = {_f(s['group_weighted_delta9'])}, "
             f"D = {_f(s['group_weighted_D'])}.\n\nOption-order splits: {json.dumps(res['splits'])}\n")
    fc = res["four_conditions"]
    L.append(f"## Four conditions (common source set n = {fc['n_common']}; none and ten are Exp98 archives, descriptive)\n\n"
             "| Condition | mean K8 | mean K9 | K8 − K9 |\n|---|---:|---:|---:|")
    for c, m in fc.get("means", {}).items():
        L.append(f"| {D.TITLES[c]}{' (archived)' if m['archived'] else ''} | {_f(m['k8'])} | {_f(m['k9'])} | {_f(m['k8_minus_k9'])} |")
    L.append("\n| Paired difference | mean | 95% bootstrap | + / 0 / − |\n|---|---:|---|---|")
    for k, v in fc.get("paired", {}).items():
        L.append(f"| {k} | {v['mean']:+.2f} | {_ci(v['ci'])} | {v['positive']}/{v['tied']}/{v['negative']} |")
    L.append("\n## KEEP by PASS cost (common complete sources; all valid in brackets)\n\n| PASS cost | break-even p | "
             + " | ".join(f"{D.TITLES[c]} r{r}" for c in ALL4 for r in ROLLS) + " |\n|---:|---:|" + "---:|" * 8)
    cv = res["curves"]
    for i, c in enumerate(D.PRICES_GRID):
        cell = lambda k: f"{cv[k][i]['keep_complete']}/{cv[k][i]['n_complete']} ({cv[k][i]['keep_valid']}/{cv[k][i]['n_valid']})"
        L.append(f"| {c} | {D.BREAK_EVEN[c]:.0%} | " + " | ".join(cell(f"{x}_r{r}") for x in ALL4 for r in ROLLS) + " |")
    L.append("\n## Validity (new conditions)\n\n| Cell | scheduled | valid | invalid | truncated | missing |\n|---|---:|---:|---:|---:|---:|")
    for k, v in res["validity"].items():
        L.append(f"| {k} | {v['scheduled']} | {v['valid']} | {v['invalid']} | {v['truncated']} | {v['missing']} |")
    L.append("\n## Digit-specific benchmarks (p48 from Exp98's 48 pooled generations)\n\n| Position | digit | archive | benchmark K | sources | "
             + " | ".join(f"mean K {D.TITLES[c]}" for c in ALL4) + " | " + " | ".join(f"MAD {D.TITLES[c]}" for c in ALL4) + " |\n|" + "---:|" * 13)
    for t in res["benchmarks"]["table"]:
        L.append(f"| {t['position']} | {t['digit']} | {t['archive_count']} | {t['benchmark_k']} | {t['n_sources']} | "
                 + " | ".join(_f(t[f"mean_k_{c}"]) for c in ALL4) + " | " + " | ".join(_f(t[f"mad_{c}"]) for c in ALL4) + " |")
    L.append(f"\nMean observed K − benchmark K: {json.dumps(res['benchmarks']['mean_observed_minus_benchmark'])}. Mean |gap|: "
             f"{json.dumps(res['benchmarks']['mean_abs_gap'])}. Ties at any price: {res['benchmarks']['ties_anywhere']}.\n")
    dq = res["decision_quality"]
    if dq.get("n"):
        L.append("## Decision quality: mean expected excess cost per decision under p48 (points)\n\n| Condition | roll 8 | roll 9 | both |\n|---|---:|---:|---:|")
        for c in ALL4:
            m = dq["mean_excess_points_per_decision"]
            L.append(f"| {D.TITLES[c]}{' (archived)' if c in ARCH else ''} | {m[f'{c}_r8']:.2f} | {m[f'{c}_r9']:.2f} | {m[f'{c}_both']:.2f} |")
        L.append("\n| Simulate − deliberate | mean | 95% bootstrap | sources lower / equal / higher excess under simulation |\n|---|---:|---|---|")
        for k, v in dq["paired"].items():
            L.append(f"| {k} | {v['mean']:+.3f} | [{v['ci'][0]:.3f}, {v['ci'][1]:.3f}] | {v['negative']}/{v['tied']}/{v['positive']} |")
    L.append("\n## Ladder patterns\n\n| Ladder | valid | all KEEP | all PASS | with a KEEP→PASS reversal | reversal sources | K distribution |\n|---|---:|---:|---:|---:|---|---|")
    for k, q in res["patterns"].items():
        L.append(f"| {k} | {q['valid_ladders']} | {q['all_keep']} | {q['all_pass']} | {q['ladders_with_reversal']} | {q['reversal_sources'] or '—'} | {q['keep_count_distribution']} |")
    L.append(f"\n## Realised cost against Exp94's partners (descriptive; separate from benchmarks)\n\n{json.dumps(res['realized_hindsight'])}\n")
    L.append("## Per source\n\n| s | order | seq | r9 digit | " + " | ".join(f"{D.TITLES[c]} r{r}" for r in ROLLS for c in ALL4) + " | Δ8 | Δ9 | D |\n|---|---|---|---:|"
             + "---|" * 8 + "---:|---:|---:|")
    lad = lambda l: " ".join(v[0] if v else "·" for v in l["choices"])
    sg = lambda v: "—" if v is None else f"{v:+d}"
    for b in bs:
        L.append(f"| {b['source']} | {'KEEP-first' if b['keep_first'] else 'PASS-first'} | `{b['seq']}` | {b['d9digit']} | "
                 + " | ".join(f"`{lad(b['ladders'][f'{c}_r{r}'])}`" for r in ROLLS for c in ALL4) + f" | {sg(b['delta8'])} | {sg(b['delta9'])} | {sg(b['D'])} |")
    L.append(f"\nK = KEEP, P = PASS, · = missing or invalid.\n\n## Invalid and missing\n\nInvalid: {res['invalid']}. Missing IDs: {res['missing_ids'] or 'none'}.\n")
    L.append(f"## Tokens (descriptive; not used to certify compliance)\n\n{json.dumps(res['tokens'])}\n\nCollection window: {res['window']}.\n\n"
             f"## Cost\n\n{res['cost']}\n\n## Checks\n")
    L += [f"- {'PASS' if x['ok'] else 'FAIL'}: {x['name']}" + (f" ({x['detail']})" if x["detail"] is not None else "") for x in res["checks"]]
    return "\n".join(L) + "\n"

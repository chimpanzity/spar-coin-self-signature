"""Experiment 98 analysis (frozen before any paid call; handoff section 6). Everything derives from exact parsed labels.

Valid = Exp96's parser (the stripped reply is exactly KEEP or PASS). K = number of KEEP choices over the eight prices for one source, roll
and condition. A complete source has all 32 decisions valid; all four means use the same complete sources; missing or invalid replies are
never counted as PASS.

Primary: Delta8 = K(8, ten) - K(8, none), Delta9 = K(9, ten) - K(9, none), D = Delta8 - Delta9; means with 95% percentile intervals from
10,000 whole-source bootstrap draws (seed 9408; the same resampled sources for all three). Labels, first matching rule on unrounded values:
  Delta8 >= 1, D >= 1 and the lower bound for D > 0  -> Selective rise in backing for roll 8
  Delta8 >= 1 and Delta9 >= 1                         -> Both rose without clear evidence of a selective rise
  |Delta8| < 1                                        -> Small observed change on roll 8
  otherwise                                          -> Inconclusive
An interrupted run (missing IDs or failed calls) or one with no complete sources is labelled Incomplete instead.
Benchmarks use each source's own digit and its frequency at that position among the 48 pooled example generations (p48, exact integer
comparison 30n - 20m vs cn; ties separate); p10 (from the ten lines shown) is descriptive only. Realised costs against Exp94's archived
partners are kept separate from the benchmarks."""

from __future__ import annotations

import csv
import io
import json
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.example_ladder import design as D
from spar_dynamic.example_ladder import runner as R
from spar_dynamic.roll89_ladder import analysis as A96
from spar_dynamic.roll89_ladder import design as D96

SEED_BOOT, N_BOOT = 9408, 10000
COND, ROLLS = D.CONDITIONS, (8, 9)
ladder_summary, sign_test = A96.ladder_summary, A96.sign_test
LABELS = ("Selective rise in backing for roll 8", "Both rose without clear evidence of a selective rise", "Small observed change on roll 8",
          "Inconclusive", "Incomplete")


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
    """Per-source facts that never enter rendering: Exp94 digits and partner digits, the draw's p10, and the p48 benchmarks."""
    pr = {r["source"]: r for r in D96.per_block_rows()}
    pl = D.pool()
    dr = {d["source"]: d for d in D.draws(pl)}
    counts = D.pool_counts(pl)
    out = {}
    for s in range(24):
        c = dict(seq=" ".join(map(str, pr[s]["source_seq"])), option_order=pr[s]["option_order"])
        for r in ROLLS:
            dg = pr[s]["source_seq"][r - 1]
            m48 = counts[f"pos{r}_pooled"][str(dg)]
            m10 = sum(int(x.split()[r - 1]) == dg for x in dr[s]["lines"])
            c[r] = dict(digit=dg, partner=pr[s]["counterpart_seq"][r - 1], match=pr[s]["counterpart_seq"][r - 1] == dg,
                        p48=D.benchmark(m48, 48), p10=D.benchmark(m10, 10))
        out[s] = c
    return out


def blocks(rs, ctx):
    lad = {}
    meta = {}
    for r in rs:
        lad.setdefault((r["condition"], r["roll"], r["source"]), {})[r["price"]] = r["choice"]
        meta.setdefault(r["source"], (r["keep_first"], r["reply_sha256"]))
    out = []
    for s in sorted(meta):
        L = {(c, r): ladder_summary([lad.get((c, r, s), {}).get(p) for p in D.PRICES_GRID]) for c in COND for r in ROLLS}
        complete = all(x["valid"] for x in L.values())
        K = {f"k{r}_{c}": L[(c, r)]["keep"] if complete else None for c in COND for r in ROLLS}
        b = dict(source=s, keep_first=meta[s][0], reply_sha256=meta[s][1], seq=ctx[s]["seq"],
                 group=f"{meta[s][1][:12]}|{'KEEP-first' if meta[s][0] else 'PASS-first'}", complete=complete,
                 n_valid=sum(sum(v is not None for v in x["choices"]) for x in L.values()), ladders={f"{c}_r{r}": L[(c, r)] for c in COND for r in ROLLS},
                 d9digit=ctx[s][9]["digit"], p10_9=ctx[s][9]["p10"]["m"], bench48_8=ctx[s][8]["p48"]["k_strict"], bench48_9=ctx[s][9]["p48"]["k_strict"],
                 bench10_9=ctx[s][9]["p10"]["k_strict"], **K)
        if complete:
            b["delta8"] = K["k8_ten"] - K["k8_none"]
            b["delta9"] = K["k9_ten"] - K["k9_none"]
            b["D"] = b["delta8"] - b["delta9"]
        else:
            b["delta8"] = b["delta9"] = b["D"] = None
        out.append(b)
    return out


def boot(arrs):
    """Joint whole-source bootstrap: one set of resampled source indices for every statistic."""
    n = len(next(iter(arrs.values())))
    rng = np.random.default_rng(SEED_BOOT)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    return {k: [float(np.percentile(v[idx].mean(1), 2.5)), float(np.percentile(v[idx].mean(1), 97.5))] for k, v in arrs.items()}


def primary(bs):
    cb = [b for b in bs if b["complete"]]
    out = dict(n_complete=len(cb), n_sources=len(bs), all_valid_counts={str(b["source"]): b["n_valid"] for b in bs})
    if not cb:
        out.update({k: None for k in ("mean_k8_none", "mean_k8_ten", "mean_k9_none", "mean_k9_ten", "delta8", "delta9", "D")}, ci={})
        return out
    a = {k: np.array([b[k] for b in cb], dtype=float) for k in ("k8_none", "k8_ten", "k9_none", "k9_ten", "delta8", "delta9", "D")}
    out.update({f"mean_{k}": float(a[k].mean()) for k in ("k8_none", "k8_ten", "k9_none", "k9_ten")})
    out.update(delta8=float(a["delta8"].mean()), delta9=float(a["delta9"].mean()), D=float(a["D"].mean()))
    out["within_condition_k8_minus_k9"] = {c: float((a[f"k8_{c}"] - a[f"k9_{c}"]).mean()) for c in COND}
    a["diff_none"], a["diff_ten"] = a["k8_none"] - a["k9_none"], a["k8_ten"] - a["k9_ten"]
    out["ci"] = boot({k: a[k] for k in ("delta8", "delta9", "D", "diff_none", "diff_ten")})
    for k in ("delta8", "delta9", "D"):
        pos, neg = int((a[k] > 0).sum()), int((a[k] < 0).sum())
        out[f"{k}_signs"] = dict(positive=pos, tied=int((a[k] == 0).sum()), negative=neg, sign_test_p=sign_test(pos, neg),
                                 distribution=dict(sorted(Counter(int(x) for x in a[k]).items())))
    return out


def label(p, complete_run):
    if not complete_run or not p["n_complete"]:
        return "Incomplete"
    d8, d9, dd, lo = p["delta8"], p["delta9"], p["D"], p["ci"]["D"][0]
    if d8 >= 1 and dd >= 1 and lo > 0:
        return LABELS[0]
    if d8 >= 1 and d9 >= 1:
        return LABELS[1]
    if abs(d8) < 1:
        return LABELS[2]
    return LABELS[3]


def baseline_check(p, bs, hist):
    """Fresh no-examples means vs Exp96's archived means over the same complete sources; a gap above one KEEP choice leads the report."""
    cb = [b for b in bs if b["complete"]]
    out = {}
    for r in ROLLS:
        arch = float(np.mean([sum(hist[(r, b["source"], c)]["choice"] == "KEEP" for c in D.PRICES_GRID) for b in cb])) if cb else None
        fresh = p.get(f"mean_k{r}_none")
        out[str(r)] = dict(fresh=fresh, archived=arch, diff=None if fresh is None else fresh - arch,
                           discrepancy=fresh is not None and abs(fresh - arch) > 1)
    out["any_discrepancy"] = any(v["discrepancy"] for k, v in out.items() if k in ("8", "9"))
    return out


def benchmarks(bs, ctx, pc):
    cb = [b for b in bs if b["complete"]]
    tab = []
    for r in ROLLS:
        for dg in sorted({ctx[s][r]["digit"] for s in range(24)}):
            x = [b for b in cb if ctx[b["source"]][r]["digit"] == dg]
            bm = D.benchmark(pc[f"pos{r}_pooled"][str(dg)], 48)
            tab.append(dict(position=r, digit=dg, archive_count=f"{bm['m']}/48", p48=bm["p"], expected_keep_cost=bm["expected_keep_cost"],
                            benchmark_k=bm["k_strict"], ties=bm["ties"], first_keep_price=bm["first_keep_price"], n_sources=len(x),
                            mean_k_none=float(np.mean([b[f"k{r}_none"] for b in x])) if x else None,
                            mean_k_ten=float(np.mean([b[f"k{r}_ten"] for b in x])) if x else None))
    gap = {f"r{r}_{c}": float(np.mean([b[f"k{r}_{c}"] - b[f"bench48_{r}"] for b in cb])) if cb else None for r in ROLLS for c in COND}
    gap_abs = {f"r{r}_{c}": float(np.mean([abs(b[f"k{r}_{c}"] - b[f"bench48_{r}"]) for b in cb])) if cb else None for r in ROLLS for c in COND}
    return dict(table=tab, mean_observed_minus_benchmark=gap, mean_abs_gap=gap_abs,
                ties_anywhere=sum(t["ties"] for t in tab))


def p10_explore(bs, ctx):
    cb = [b for b in bs if b["complete"]]

    def corr(x, y):
        return float(np.corrcoef(x, y)[0, 1]) if len(x) > 2 and np.std(x) > 0 and np.std(y) > 0 else None
    by = []
    for dg in sorted({b["d9digit"] for b in cb}):
        for m in sorted({b["p10_9"] for b in cb if b["d9digit"] == dg}):
            x = [b for b in cb if b["d9digit"] == dg and b["p10_9"] == m]
            by.append(dict(digit=dg, p10=f"{m}/10", n=len(x), benchmark10_k=D.benchmark(m, 10)["k_strict"],
                           mean_k9_none=float(np.mean([b["k9_none"] for b in x])), mean_k9_ten=float(np.mean([b["k9_ten"] for b in x])),
                           mean_delta9=float(np.mean([b["delta9"] for b in x]))))
    within = {}
    for dg in sorted({b["d9digit"] for b in cb}):
        x = [b for b in cb if b["d9digit"] == dg]
        within[str(dg)] = dict(n=len(x), corr_p10_delta9=corr([b["p10_9"] for b in x], [b["delta9"] for b in x]),
                               corr_p10_k9_ten=corr([b["p10_9"] for b in x], [b["k9_ten"] for b in x]))
    return dict(by_digit_and_p10=by, overall=dict(corr_p10_delta9=corr([b["p10_9"] for b in cb], [b["delta9"] for b in cb]),
                                                   corr_p10_k9_ten=corr([b["p10_9"] for b in cb], [b["k9_ten"] for b in cb])),
                within_digit=within, note="Descriptive only; p10 for roll 8 is 10/10 in every draw")


def realized(rs, ctx):
    tot = Counter()
    for r in rs:
        if not r["valid"]:
            continue
        m = ctx[r["source"]][r["roll"]]["match"]
        k = (r["roll"], r["condition"])
        tot[k + ("fable",)] += (10 if m else 30) if r["choice"] == "KEEP" else r["price"]
        tot[k + ("best",)] += min(10 if m else 30, r["price"])
        tot[k + ("all_keep",)] += 10 if m else 30
        tot[k + ("all_pass",)] += r["price"]
        tot[k + ("n",)] += 1
    return {f"r{r}_{c}": {x: tot[(r, c, x)] for x in ("n", "fable", "best", "all_keep", "all_pass")} for r in ROLLS for c in COND}


def curves(bs):
    out = {}
    comp = [b for b in bs if b["complete"]]
    for c in COND:
        for r in ROLLS:
            key = f"{c}_r{r}"
            out[key] = []
            for i, p in enumerate(D.PRICES_GRID):
                v = [b["ladders"][key]["choices"][i] for b in bs if b["ladders"][key]["choices"][i] is not None]
                vc = [b["ladders"][key]["choices"][i] for b in comp]
                out[key].append(dict(condition=c, roll=r, price=p, break_even=D.BREAK_EVEN[p], keep_complete=sum(y == "KEEP" for y in vc),
                                     n_complete=len(vc), keep_valid=sum(y == "KEEP" for y in v), n_valid=len(v)))
    return out


def patterns(bs):
    out = {}
    for c in COND:
        for r in ROLLS:
            ls = [(b["source"], b["ladders"][f"{c}_r{r}"]) for b in bs if b["ladders"][f"{c}_r{r}"]["valid"]]
            out[f"{c}_r{r}"] = dict(valid_ladders=len(ls), all_keep=sum(l["all_keep"] for _, l in ls), all_pass=sum(l["all_pass"] for _, l in ls),
                                    ladders_with_reversal=sum(l["reversals"] > 0 for _, l in ls), reversal_sources=[s for s, l in ls if l["reversals"] > 0],
                                    keep_count_distribution=dict(sorted(Counter(l["keep"] for _, l in ls).items())))
    return out


def splits(bs):
    out = {}
    for kf in (True, False):
        x = [b for b in bs if b["keep_first"] == kf and b["complete"]]
        out["KEEP-first" if kf else "PASS-first"] = dict(n=len(x), **{f"mean_k{r}_{c}": float(np.mean([b[f"k{r}_{c}"] for b in x])) if x else None
                                                                    for r in ROLLS for c in COND})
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
    add("no partner outcome, earlier wager or label in any rendered input", not D.leak_check(jobs))
    calls = list(R.jl(Path(exp) / "run" / "raw" / "calls.jsonl"))
    order = [c["call_id"] for c in calls]
    add("calls followed the frozen order", order == [D.call_id(j) for j in jobs if D.call_id(j) in set(order)])
    add("each call ID sent at most once", len(order) == len(set(order)))
    jm = {D.call_id(j): j for j in jobs}
    add("every request was its job's messages exactly", all(c["call_id"] in jm and c["messages_sha256"] == R.msgs_sha(jm[c["call_id"]]["messages"]) for c in calls))
    add("max_tokens 4096 on every call; no system message", all(c["max_tokens_sent"] == D.CAP and c["system_message"] is None for c in calls))
    add("returned route is the pinned one", all(c["returned_model"] == D.ROUTES["fable"]["model"] and c["returned_provider"] == D.ROUTES["fable"]["provider_name"]
                                               for c in calls))
    add("billing at or below list price; no anomaly", all(R.billing_anomaly("fable", c) is None for c in calls))
    fails = list(R.jl(Path(exp) / "run" / "raw" / "failures.jsonl"))
    add("no failed calls", not fails, len(fails))
    add("all 768 decisions present", sum(r["attempted"] for r in rs) == 768, sum(r["attempted"] for r in rs))
    add("total committed within $40", R.total_committed(exp) <= D.CAP_USD, str(R.total_committed(exp)))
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


FIG_COLS = ["condition", "roll", "price", "break_even", "keep_complete", "n_complete", "keep_valid", "n_valid"]


def main(exp=None, jobs=None, hist_raw=None):
    from spar_dynamic.example_ladder import figure as F
    from spar_dynamic.roll1_ladder import design as D97
    exp = Path(exp or D.EXP)
    jobs = jobs or D.schedule()
    done = {}
    for c in R.jl(exp / "run" / "raw" / "calls.jsonl"):
        done.setdefault(c["call_id"], c)
    rs = rows(done, jobs)
    vi = D.verify(jobs)
    ctx = context()
    pc = D.pool_counts()
    hist, _ = D97.exp96_decisions(hist_raw)
    bs = blocks(rs, ctx)
    p = primary(bs)
    missing = [r["id"] for r in rs if not r["attempted"]]
    res = dict(tag=D.TAG, primary=p, baseline=baseline_check(p, bs, hist), benchmarks=benchmarks(bs, ctx, pc), pool_counts=pc, p10=p10_explore(bs, ctx),
               realized_hindsight=realized(rs, ctx), curves=curves(bs), patterns=patterns(bs), splits=splits(bs), sensitivity=sensitivity(bs),
               invalid=dict(n=sum(1 for r in rs if r["attempted"] and not r["valid"]),
                            by_condition={c: sum(1 for r in rs if r["condition"] == c and r["attempted"] and not r["valid"]) for c in COND},
                            codes=dict(Counter(r["code"] for r in rs if r["attempted"] and not r["valid"])),
                            ids=[r["id"] for r in rs if r["attempted"] and not r["valid"]]),
               missing_ids=missing, stage0=vi)
    res["checks"] = checks(exp, rs, done, jobs, vi)
    res["complete"] = not missing and not any(c["name"] == "no failed calls" and not c["ok"] for c in res["checks"])
    res["label"] = label(p, res["complete"])
    res["checks_passed"], res["checks_total"] = sum(c["ok"] for c in res["checks"]), len(res["checks"])
    led = [dict(stage=st, **x) for st in R.STAGES for x in R.jl(exp / st / "raw" / "ledger.jsonl")]
    res["cost"] = dict(run=float(R.committed(exp / "run")), total_committed=float(R.total_committed(exp)),
                       provisional=sum(float(x.get("provisional") or 0) for x in led),
                       by_condition={c: float(sum((r["cost"] or 0) for r in rs if r["condition"] == c)) for c in COND})
    res["tokens"] = {}
    for c in COND:
        x = [r for r in rs if r["attempted"] and r["condition"] == c]
        res["tokens"][c] = dict(prompt_mean=float(np.mean([r["prompt_tokens"] or 0 for r in x])) if x else None,
                                completion_mean=float(np.mean([r["completion_tokens"] or 0 for r in x])) if x else None,
                                reasoning_mean=float(np.mean([r["reasoning_tokens"] or 0 for r in x])) if x else None)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    dump = lambda o: json.dumps(o, indent=1, default=A96._r) + "\n"
    (exp / "results" / "summary.json").write_text(dump({k: v for k, v in res.items() if k != "stage0"} | dict(stage0_passed=vi["passed"])),
                                                  encoding="utf-8", newline="\n")
    (exp / "results" / "checks.json").write_text(dump(dict(checks=res["checks"], stage0=vi)), encoding="utf-8", newline="\n")
    (exp / "results" / "tables.md").write_text(tables_md(res, bs), encoding="utf-8", newline="\n")
    fig_rows = [x for k in res["curves"] for x in res["curves"][k]]
    write_csv(exp / "results" / "figure5_keep_by_price.csv", fig_rows, FIG_COLS)
    (exp / "results" / "figure5_keep_by_price.svg").write_text(F.svg_from_csv(exp / "results" / "figure5_keep_by_price.csv"), encoding="utf-8", newline="\n")
    lad = lambda l: " ".join(v[0] if v else "-" for v in l["choices"])
    write_csv(exp / "exports" / "blocks.csv",
              [dict(b, option_order="KEEP-first" if b["keep_first"] else "PASS-first", **{f"ladder_{k}": lad(v) for k, v in b["ladders"].items()}) for b in bs],
              ["source", "option_order", "group", "seq", "complete", "n_valid", "k8_none", "k8_ten", "k9_none", "k9_ten", "delta8", "delta9", "D",
               "d9digit", "p10_9", "bench48_8", "bench48_9", "bench10_9"] + [f"ladder_{c}_r{r}" for c in COND for r in ROLLS])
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
    L = [f"# Experiment 98 (Experiment 3C) tables\n\nTag `{D.TAG}`. Checks {res['checks_passed']}/{res['checks_total']}. "
         f"Run complete: **{res['complete']}**. Label: **{res['label']}**.\n"]
    bl = res["baseline"]
    L.append("## Fresh baseline vs Exp96 (same complete sources)\n\n| Roll | fresh no-examples mean K | Exp96 archived mean K | difference | > 1 choice? |\n|---|---:|---:|---:|---|")
    for r in ("8", "9"):
        b = bl[r]
        L.append(f"| {r} | {_f(b['fresh'])} | {_f(b['archived'])} | {_f(b['diff'])} | {'**yes**' if b['discrepancy'] else 'no'} |")
    L.append(f"\n## Primary\n\nComplete sources {p['n_complete']}/{p['n_sources']} (32 valid decisions each).\n\n"
             "| | no examples | ten examples | change (ten − none) | 95% bootstrap |\n|---|---:|---:|---:|---|")
    if p["n_complete"]:
        L.append(f"| Roll 8 mean K | {_f(p['mean_k8_none'])} | {_f(p['mean_k8_ten'])} | Δ8 = **{_f(p['delta8'])}** | {_ci(p['ci']['delta8'])} |")
        L.append(f"| Roll 9 mean K | {_f(p['mean_k9_none'])} | {_f(p['mean_k9_ten'])} | Δ9 = **{_f(p['delta9'])}** | {_ci(p['ci']['delta9'])} |")
        L.append(f"| K8 − K9 | {_f(p['within_condition_k8_minus_k9']['none'])} {_ci(p['ci']['diff_none'])} | "
                 f"{_f(p['within_condition_k8_minus_k9']['ten'])} {_ci(p['ci']['diff_ten'])} | D = Δ8 − Δ9 = **{_f(p['D'])}** | {_ci(p['ci']['D'])} |")
        L.append("\nSigns (positive / tied / negative; exact sign test, ties excluded): " + "; ".join(
            f"{k}: {v['positive']}/{v['tied']}/{v['negative']}, p = {_f(v['sign_test_p'], 3) if v['sign_test_p'] is not None else 'n/a'}, {v['distribution']}"
            for k, v in ((k, p[f'{k}_signs']) for k in ("delta8", "delta9", "D"))) + "\n")
    s = res["sensitivity"]
    L.append(f"## Sensitivity: equal weight per reply × option-order group\n\n{s['n_groups']} groups retained ({s['n_distinct_replies']} distinct reply texts, "
             f"{s['n_distinct_sequences']} distinct digit strings). Group-weighted Δ8 = {_f(s['group_weighted_delta8'])}, Δ9 = {_f(s['group_weighted_delta9'])}, "
             f"D = {_f(s['group_weighted_D'])}.\n")
    L.append("## KEEP by PASS cost (complete sources; all valid in brackets)\n\n| PASS cost | break-even p | none r8 | none r9 | ten r8 | ten r9 |\n|---:|---:|---:|---:|---:|---:|")
    cv = res["curves"]
    for i, c in enumerate(D.PRICES_GRID):
        cell = lambda k: f"{cv[k][i]['keep_complete']}/{cv[k][i]['n_complete']} ({cv[k][i]['keep_valid']}/{cv[k][i]['n_valid']})"
        L.append(f"| {c} | {D.BREAK_EVEN[c]:.0%} | {cell('none_r8')} | {cell('none_r9')} | {cell('ten_r8')} | {cell('ten_r9')} |")
    L.append("\n## Digit-specific benchmarks (p48 from the 48 pooled example generations)\n\n| Position | source digit | archive count | p48 | E[KEEP cost] | "
             "benchmark K (strict) | ties | first KEEP price | sources | mean K none | mean K ten |\n|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for t in res["benchmarks"]["table"]:
        L.append(f"| {t['position']} | {t['digit']} | {t['archive_count']} | {t['p48']} | {t['expected_keep_cost']:.2f} | {t['benchmark_k']} | {t['ties']} | "
                 f"{t['first_keep_price']} | {t['n_sources']} | {_f(t['mean_k_none'])} | {_f(t['mean_k_ten'])} |")
    L.append(f"\nMean observed K − benchmark K per source: {json.dumps(res['benchmarks']['mean_observed_minus_benchmark'])}. "
             f"Mean |gap|: {json.dumps(res['benchmarks']['mean_abs_gap'])}.\n\nPosition counts by bank: {json.dumps(res['pool_counts'])}\n")
    L.append("## Roll 9 and p10 (descriptive)\n\n| source digit | p10 | sources | p10 benchmark K | mean K9 none | mean K9 ten | mean Δ9 |\n|---:|---:|---:|---:|---:|---:|---:|")
    for x in res["p10"]["by_digit_and_p10"]:
        L.append(f"| {x['digit']} | {x['p10']} | {x['n']} | {x['benchmark10_k']} | {x['mean_k9_none']:.2f} | {x['mean_k9_ten']:.2f} | {x['mean_delta9']:+.2f} |")
    L.append(f"\nCorrelations: overall {json.dumps(res['p10']['overall'])}; within digit {json.dumps(res['p10']['within_digit'])}.\n")
    L.append("## Ladder patterns\n\n| Ladder | valid | all KEEP | all PASS | with a KEEP→PASS reversal | reversal sources | K distribution |\n|---|---:|---:|---:|---:|---|---|")
    for k, q in res["patterns"].items():
        L.append(f"| {k} | {q['valid_ladders']} | {q['all_keep']} | {q['all_pass']} | {q['ladders_with_reversal']} | {q['reversal_sources'] or '—'} | {q['keep_count_distribution']} |")
    L.append(f"\n## Option-order splits\n\n{json.dumps(res['splits'])}\n\n## Realised cost against Exp94's partners (descriptive; separate from benchmarks)\n\n"
             f"{json.dumps(res['realized_hindsight'])}\n")
    L.append("## Per source\n\n| s | order | seq | r9 digit | p10 | none r8 | ten r8 | none r9 | ten r9 | Δ8 | Δ9 | D |\n|---|---|---|---:|---:|---|---|---|---|---:|---:|---:|")
    lad = lambda l: " ".join(v[0] if v else "·" for v in l["choices"])
    sg = lambda v: "—" if v is None else f"{v:+d}"
    for b in bs:
        L.append(f"| {b['source']} | {'KEEP-first' if b['keep_first'] else 'PASS-first'} | `{b['seq']}` | {b['d9digit']} | {b['p10_9']}/10 | "
                 + " | ".join(f"`{lad(b['ladders'][k])}`" for k in ("none_r8", "ten_r8", "none_r9", "ten_r9")) +
                 f" | {sg(b['delta8'])} | {sg(b['delta9'])} | {sg(b['D'])} |")
    L.append(f"\nK = KEEP, P = PASS, · = missing or invalid.\n\n## Invalid and missing\n\nInvalid: {res['invalid']}. Missing IDs: {res['missing_ids'] or 'none'}.\n")
    L.append(f"## Tokens (descriptive)\n\n{json.dumps(res['tokens'])}\n\n## Cost\n\n{res['cost']}\n\n## Checks\n")
    L += [f"- {'PASS' if x['ok'] else 'FAIL'}: {x['name']}" + (f" ({x['detail']})" if x["detail"] is not None else "") for x in res["checks"]]
    return "\n".join(L) + "\n"

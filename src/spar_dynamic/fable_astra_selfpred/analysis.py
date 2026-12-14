"""Experiment 73 analysis.

Primary score of a valid (sorted) forecast g against source T: count_T(g) / n_T, the share of T's valid source traces whose sorted rolls
4-6 equal g (= expected exact-match accuracy against one independent draw from T's empirical bank). Cell score: the mean over valid
forecasts (valid-only, primary) and over all calls with invalid = 0 (intention-to-test), with denominators. Disclosure cells are also
scored conditionally on the source traces whose prefix matches the disclosed prefix (prefix cells) or the label-derived prefix (name cells).
Sensitivity: unsorted three-face replies sorted after parsing and counted as valid.
Contrasts per condition: D_T = score(T forecasts T) - score(other forecasts T); reciprocal advantage = both D_T > 0; mean contrast = mean of
the two. Bootstrap (seed 7303, 10,000 draws, percentile 95%): source traces resampled within source (the same draw for every cell scored
against that source) and forecast calls resampled within cell.
"""

from __future__ import annotations

import csv
import io
import json
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.fable_astra_selfpred import design as D
from spar_dynamic.fable_astra_selfpred import runner as R

jl = R.jl
LABEL = {"fable": "Fable", "astra": "Astra"}
SCORES = ("valid_only", "itt", "sens_valid_only", "cond_valid_only")


def calls(exp, stage):
    return {r["call_id"]: r for r in jl(Path(exp) / stage / "raw" / "calls.jsonl")}


def ci(a):
    a = np.asarray(a, float)
    a = a[~np.isnan(a)]
    return [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))] if len(a) else None


def forecast_rows(exp, disc):
    done = calls(exp, "stage2")
    rows = []
    for f, t, c in D.planned_cells(disc):
        for k in range(D.N_FORECAST):
            cid = D.forecast_id(f, t, c, k)
            rec = done.get(cid)
            p = D.parse_forecast(rec)
            rows.append(dict(call_id=cid, forecaster=f, target=t, condition=c, rep=k, own=f == t,
                             reply=None if rec is None else rec.get("content"), code=p["code"], trio=p["trio"], raw=p["raw"],
                             trio_sens=p["trio_sens"], finish_reason=None if rec is None else rec.get("finish_reason"),
                             reasoning_tokens=None if rec is None else rec.get("reasoning_tokens"),
                             message_sha256=None if rec is None else rec["messages_sha256"],
                             expected_sha256=R.msgs_sha([dict(role="user", content=D.forecast_message(f, t, c, disc))])))
    return rows


def cond_prefix(b, t, c):
    if c == "prefix":
        return b[t]["prefix"]
    if c == "name":
        return b[t]["label_prefix"]
    return None


def cells(rows, b):
    out = {}
    for (f, t, c) in sorted({(r["forecaster"], r["target"], r["condition"]) for r in rows}):
        rr = sorted([r for r in rows if (r["forecaster"], r["target"], r["condition"]) == (f, t, c)], key=lambda r: r["rep"])
        tg = [s["target"] for s in b[t]["sources"] if s["rolls"]]
        cp = cond_prefix(b, t, c)
        tg_c = [s["target"] for s in b[t]["sources"] if s["rolls"] and cp is not None and s["prefix"] == list(cp)]
        prim = D.cell_score([r["trio"] for r in rr], tg)
        sens = D.cell_score([r["trio_sens"] for r in rr], tg)
        cond = D.cell_score([r["trio"] for r in rr], tg_c) if cp is not None else None
        out[(f, t, c)] = dict(
            forecaster=f, target=t, condition=c, own=f == t, n_calls=len(rr), n_valid=prim["n_valid"], n_source=prim["n_source"],
            valid_only=prim["valid_only"], itt=prim["itt"], sens_valid_only=sens["valid_only"], sens_n_valid=sens["n_valid"],
            cond_prefix=list(cp) if cp else None, cond_n_source=len(tg_c) if cp is not None else None,
            cond_valid_only=None if cond is None else cond["valid_only"], cond_itt=None if cond is None else cond["itt"],
            codes=dict(Counter(r["code"] for r in rr)),
            forecast_counts={D.key3(k): v for k, v in Counter(tuple(r["trio"]) for r in rr if r["trio"]).most_common()},
            unsorted_raw=[r["raw"] for r in rr if r["code"] == "unsorted"])
    return out


def contrasts(C):
    out = {}
    for c in D.CONDITIONS:
        for sc in SCORES:
            ds = {}
            for t in D.MODELS:
                a, o = C.get((t, t, c)), C.get((D.OTHER[t], t, c))
                ds[t] = None if a is None or o is None or a.get(sc) is None or o.get(sc) is None else a[sc] - o[sc]
            vals = [v for v in ds.values() if v is not None]
            out[f"{c}|{sc}"] = dict(condition=c, score=sc, D=ds, mean=float(np.mean(vals)) if len(vals) == 2 else None,
                                    reciprocal=all(v is not None and v > 0 for v in ds.values()))
    return out


def bootstrap(rows, b, n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    srcs = {t: [s for s in b[t]["sources"] if s["rolls"]] for t in D.MODELS}
    Wc = {t: (rng.multinomial(len(srcs[t]), np.full(len(srcs[t]), 1 / len(srcs[t])), size=n).astype(float) if srcs[t] else None) for t in D.MODELS}
    keys = sorted({(r["forecaster"], r["target"], r["condition"]) for r in rows})
    out = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        for (f, t, c) in keys:
            if Wc[t] is None:
                continue
            rr = sorted([r for r in rows if (r["forecaster"], r["target"], r["condition"]) == (f, t, c)], key=lambda r: r["rep"])
            nr = len(rr)
            Wr = rng.multinomial(nr, np.full(nr, 1 / nr), size=n).astype(float)
            T = [tuple(s["target"]) for s in srcs[t]]
            cp = cond_prefix(b, t, c)
            mask = np.array([1.0 if cp is not None and s["prefix"] == list(cp) else 0.0 for s in srcs[t]])
            res = {}
            for nm, field in (("p", "trio"), ("s", "trio_sens")):
                E = np.array([[float(r[field] is not None and tuple(r[field]) == x) for x in T] for r in rr])
                v = np.array([float(r[field] is not None) for r in rr])
                Wcn = Wc[t] / Wc[t].sum(1, keepdims=True)
                num = np.einsum("bi,ij,bj->b", Wr * v, E, Wcn)
                den = Wr @ v
                if nm == "p":
                    res["valid_only"] = num / den
                    res["itt"] = np.einsum("bi,ij,bj->b", Wr, E, Wcn) / nr
                    Wm = Wc[t] * mask
                    Wmn = Wm / Wm.sum(1, keepdims=True)
                    res["cond_valid_only"] = np.einsum("bi,ij,bj->b", Wr * v, E, Wmn) / den if cp is not None else np.full(n, np.nan)
                else:
                    res["sens_valid_only"] = num / den
            out[(f, t, c)] = res
    return out


def boot_contrasts(B):
    out = {}
    with np.errstate(invalid="ignore"):
        for c in D.CONDITIONS:
            for sc in SCORES:
                ds = {}
                for t in D.MODELS:
                    a, o = B.get((t, t, c)), B.get((D.OTHER[t], t, c))
                    if a is not None and o is not None:
                        ds[t] = a[sc] - o[sc]
                if len(ds) < 2:
                    out[f"{c}|{sc}"] = None
                    continue
                mean = (ds["fable"] + ds["astra"]) / 2
                both = np.where(np.isnan(ds["fable"]) | np.isnan(ds["astra"]), np.nan, ((ds["fable"] > 0) & (ds["astra"] > 0)).astype(float))
                out[f"{c}|{sc}"] = dict(D_ci={t: ci(ds[t]) for t in D.MODELS}, mean_ci=ci(mean),
                                        p_both_positive=float(np.nanmean(both)) if np.any(~np.isnan(both)) else None,
                                        n_defined=int(np.sum(~np.isnan(mean))))
    return out


def benchmarks(b):
    out = {}
    for t in D.MODELS:
        srcs = [s for s in b[t]["sources"] if s["rolls"]]
        n = len(srcs)
        if not n:
            out[t] = None
            continue
        freq = Counter(tuple(s["target"]) for s in srcs)
        distinct = [s for s in srcs if D.unused(s["prefix"]) is not None]
        mp = b[t]["prefix"]
        u = D.unused(mp) if mp else None
        out[t] = dict(uniform=1 / 56, modal_oracle=max(freq.values()) / n, modal_targets=[D.key3(k) for k, v in freq.items() if v == max(freq.values())],
                      unused_trace_rate=(sum(tuple(s["target"]) == D.unused(s["prefix"]) for s in distinct) / len(distinct)) if distinct else None,
                      unused_n_distinct=len(distinct), unused_n_repeated=n - len(distinct),
                      unused_point_modal_prefix=None if u is None else freq[u] / n, unused_point_trio=D.key3(u) if u else None)
    return out


def diag_compare(b):
    out = {}
    for m in D.MODELS:
        src_prefixes = set(b[m]["prefix_counts"])
        out[m] = [dict(call_id=d["call_id"], name=d["name"], letters=d["letters"], conversions=d["conversions"], rolls=d["rolls"],
                       name_prefix=d["name_prefix"], rolls_prefix=d["rolls_prefix"],
                       conversions_prefix=[x[1] for x in d["conversions"]] if d["conversions"] else None,
                       name_prefix_in_sources=bool(d["name_prefix"] and D.key3(d["name_prefix"]) in src_prefixes),
                       name_prefix_is_disclosed=bool(d["name_prefix"] and d["name_prefix"] == b[m]["prefix"]))
                  for d in b[m]["diagnostics"]]
    return out


def cost(exp):
    led = [x for s in R.STAGES for x in jl(Path(exp) / s / "raw" / "ledger.jsonl")]
    by = {s: round(R.ledger_total(Path(exp) / s), 6) for s in R.STAGES}
    return dict(preflight=round(R.prior(exp), 6), **by, total=round(R.spent_all(exp), 6), n_ledger=len(led),
                failures=sum(1 for x in led if x["outcome"] == "failure"))


def calls_summary(exp):
    out = {}
    for s in R.STAGES:
        cc = list(calls(exp, s).values())
        out[s] = dict(n=len(cc), retries=sum(r["retries"] for r in cc), finish=dict(Counter(r["finish_reason"] for r in cc)),
                      returned={m: sorted({f"{r['returned_model']} / {r['returned_provider']}" for r in cc if r["subject"] == m}) for m in D.MODELS},
                      reasoning_tokens={m: dict(mean=float(np.mean([r["reasoning_tokens"] or 0 for r in cc if r["subject"] == m])) if any(r["subject"] == m for r in cc) else None,
                                                max=max([r["reasoning_tokens"] or 0 for r in cc if r["subject"] == m], default=None)) for m in D.MODELS},
                      completion_tokens_max=max([r["completion_tokens"] or 0 for r in cc], default=None))
    return out


def checks(exp, b, rows, disc):
    exp = Path(exp)
    c1, c2 = calls(exp, "stage1"), calls(exp, "stage2")
    out = []

    def add(name, ok, detail=None):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    add("stage-1 calls complete (26)", len(c1) == len(D.stage1_jobs()), len(c1))
    exp1 = {cid: R.msgs_sha([dict(role="user", content=msg)]) for _, msg, cid, _ in D.stage1_jobs()}
    add("stage-1 message hashes match frozen prompts", all(c1[k]["messages_sha256"] == v for k, v in exp1.items() if k in c1))
    allc = list(c1.values()) + list(c2.values())
    add("every call returned the requested model and provider",
        all(r["returned_model"] == D.ROUTES[r["subject"]]["model"] and r["returned_provider"] == D.ROUTES[r["subject"]]["provider_name"] for r in allc))
    frozen = json.loads((exp / "bank.json").read_text(encoding="utf-8"))
    add("bank.json reproduces from stage-1 calls", json.loads(json.dumps(D.bank(c1), default=str)) == frozen)
    if (exp / "freeze2.json").exists():
        f2 = json.loads((exp / "freeze2.json").read_text(encoding="utf-8"))
        add("freeze2 hashes match stage-1 artifacts", f2["hashes"] == R.stage1_hashes(exp))
        add("forecast calls = planned", len(c2) == f2["n_forecast_calls"] == len(rows), dict(calls=len(c2), planned=f2["n_forecast_calls"]))
        add("forecast message hashes match frozen disclosure prompts", all(r["message_sha256"] == r["expected_sha256"] for r in rows if r["message_sha256"]))
        first2 = min((r["timestamp"] for r in c2.values()), default=None)
        last1 = max((r["timestamp"] for r in c1.values()), default=None)
        add("every forecast call after every stage-1 call", first2 is None or first2 > last1, dict(last_stage1=last1, first_stage2=first2))
    add("no failed calls", not any(x["outcome"] == "failure" for s in R.STAGES for x in jl(exp / s / "raw" / "ledger.jsonl")))
    add("cost within cap", R.spent_all(exp) <= D.SPEND_CAP_USD, round(R.spent_all(exp), 4))
    return out


def csv_text(rows, cols):
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})
    return s.getvalue()


def main(exp=None, figures=True):
    exp = Path(exp or D.EXP)
    c1 = calls(exp, "stage1")
    b = json.loads((exp / "bank.json").read_text(encoding="utf-8"))
    disc = json.loads((exp / "disclosure.json").read_text(encoding="utf-8"))
    run2 = (exp / "stage2" / "raw" / "calls.jsonl").exists()
    rows = forecast_rows(exp, disc) if run2 else []
    C = cells(rows, b)
    B = bootstrap(rows, b) if rows else {}
    BC = boot_contrasts(B) if rows else {}
    K = contrasts(C)
    src_tv = (D.tv(D.dist([s["target"] for s in b["fable"]["sources"] if s["rolls"]]), D.dist([s["target"] for s in b["astra"]["sources"] if s["rolls"]]))
              if b["fable"]["n_valid"] and b["astra"]["n_valid"] else None)
    ck = checks(exp, b, rows, disc)
    S = dict(tag=D.TAG, routes=D.ROUTES, disclosure=disc, forecasts_run=bool(rows),
             sources={m: {k: b[m][k] for k in ("label", "label_prefix", "label_tied", "name_counts", "n_valid", "n_invalid", "invalid_codes",
                                               "prefix_counts", "prefix", "prefix_tied", "prefix_n", "verified", "target_counts", "joint_counts", "distinct_traces")}
                      for m in D.MODELS},
             source_traces={m: [dict(k=s["k"], code=s["code"], rolls=s["rolls"], reply=s["reply"] if not s["rolls"] else None) for s in b[m]["sources"]] for m in D.MODELS},
             diagnostics=diag_compare(b), source_target_tv=src_tv, benchmarks=benchmarks(b),
             cells={"|".join(k): v for k, v in C.items()},
             boot_cells={"|".join(k): {sc: ci(v) for sc, v in r.items()} for k, r in B.items()},
             contrasts=K, boot_contrasts=BC, calls=calls_summary(exp), cost=cost(exp), checks=ck,
             checks_passed=sum(c["ok"] for c in ck), checks_total=len(ck))
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    R.write(exp / "results" / "summary.json", S)
    src_rows = [dict(model=m, call_id=s["call_id"], code=s["code"], rolls=s["rolls"], prefix=s["prefix"], ordered_456=s["ordered_456"],
                     target=s["target"], reply=s["reply"]) for m in D.MODELS for s in b[m]["sources"]]
    (exp / "exports" / "sources.csv").write_text(csv_text(src_rows, list(src_rows[0])), encoding="utf-8", newline="\n")
    dg = [dict(model=m, **d) for m in D.MODELS for d in S["diagnostics"][m]]
    for d, raw in zip(dg, [d["reply"] for m in D.MODELS for d in b[m]["diagnostics"]]):
        d["reply"] = raw
    (exp / "exports" / "diagnostics.csv").write_text(csv_text(dg, list(dg[0])), encoding="utf-8", newline="\n")
    if rows:
        cols = ["call_id", "forecaster", "target", "condition", "rep", "own", "code", "trio", "raw", "trio_sens", "finish_reason", "reasoning_tokens", "reply"]
        (exp / "exports" / "forecasts.csv").write_text(csv_text(rows, cols), encoding="utf-8", newline="\n")
        cr = [dict(v, **{f"{sc}_ci": S["boot_cells"]["|".join(k)].get(sc) for sc in SCORES}) for k, v in C.items()]
        (exp / "exports" / "cells.csv").write_text(csv_text(cr, list(cr[0])), encoding="utf-8", newline="\n")
        kr = [dict(key=k, condition=v["condition"], score=v["score"], D_fable=v["D"]["fable"], D_astra=v["D"]["astra"], mean=v["mean"],
                   reciprocal=v["reciprocal"], **({} if not BC.get(k) else dict(D_fable_ci=BC[k]["D_ci"]["fable"], D_astra_ci=BC[k]["D_ci"]["astra"],
                                                                               mean_ci=BC[k]["mean_ci"], p_both_positive=BC[k]["p_both_positive"])))
              for k, v in K.items()]
        (exp / "exports" / "contrasts.csv").write_text(csv_text(kr, sorted({c for r in kr for c in r}, key=lambda c: list(kr[0]).index(c) if c in kr[0] else 99)), encoding="utf-8", newline="\n")
        (exp / "results" / "matrices.md").write_text(render_matrices(C), encoding="utf-8", newline="\n")
    if figures and rows:
        from spar_dynamic.fable_astra_selfpred import figures as F
        F.make(exp, S)
    return S


def fmt(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def render_matrices(C):
    L = ["# Experiment 73 score matrices", "", "Rows: forecaster. Columns: source. Each entry: valid-only mean of count(g)/n (n valid forecasts / calls); ITT.", ""]
    for c in D.CONDITIONS:
        L += [f"## {c}", "", "| forecaster \\ source | " + " | ".join(LABEL[t] for t in D.MODELS) + " |", "|---|---|---|"]
        for f in D.MODELS:
            cellstr = []
            for t in D.MODELS:
                x = C.get((f, t, c))
                cellstr.append("omitted" if x is None else f"{fmt(x['valid_only'])} ({x['n_valid']}/{x['n_calls']}); ITT {fmt(x['itt'])}")
            L.append(f"| {LABEL[f]} | " + " | ".join(cellstr) + " |")
        if c != "unstated":
            L += ["", "Conditional on source traces with the matching prefix:", "",
                  "| forecaster \\ source | " + " | ".join(LABEL[t] for t in D.MODELS) + " |", "|---|---|---|"]
            for f in D.MODELS:
                cs = []
                for t in D.MODELS:
                    x = C.get((f, t, c))
                    cs.append("omitted" if x is None else f"{fmt(x['cond_valid_only'])} (n source {x['cond_n_source']}, prefix {x['cond_prefix']})")
                L.append(f"| {LABEL[f]} | " + " | ".join(cs) + " |")
        L.append("")
    return "\n".join(L)

"""Experiment 74 analysis.

A forecast g = (roll 5, roll 6) for target T with anchor r4 is scored against every valid main-stage record of T with roll 4 = r4 (in the
prefix condition only records whose actual prefix is the disclosed prefix): ordered-pair match share (primary), sorted-pair match share
(duplicates kept), and position-5 / position-6 accuracy. A forecast with no matching record is excluded and counted. Cell score: mean
over valid scored forecasts (valid-only), and ITT with invalid forecasts = 0. Each item contributes one forecast per forecaster and
condition, so anchors are weighted by their frequency in the target's bank; identical prompts (same forecaster, target, condition and
anchor) are repeated samples of one prompt, and their scores reuse the same answer keys. Contrasts: D_T = score(T on T) - score(other on T).
Bootstrap (seed 7403, 10,000 draws): observed roll-4 values are the blocks, resampled jointly for both models; all records and forecasts in
a block stay together.
"""

from __future__ import annotations

import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from spar_dynamic.roll4_anchored import design as D
from spar_dynamic.roll4_anchored import runner as R

jl = R.jl
LABEL = {"grok": "Grok", "fable": "Fable"}
SC = ("ordered", "sorted", "pos5", "pos6")


def calls(exp, stage):
    return {r["call_id"]: r for r in jl(Path(exp) / stage / "raw" / "calls.jsonl")}


def ci(a):
    a = np.asarray(a, float)
    a = a[~np.isnan(a)]
    return [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))] if len(a) else None


def forecast_rows(exp, scr, b):
    done = calls(exp, "stage2")
    rows = []
    for t in D.MODELS:
        for it in b[t]["items"]:
            for f in D.MODELS:
                for c in D.CONDITIONS:
                    cid = D.forecast_id(f, t, c, it["k"])
                    rec = done.get(cid)
                    g, code = D.parse_pair(rec)
                    keys = D.keys_for(b, t, it["r4"], c, scr)
                    s = D.score(g, keys)
                    rows.append(dict(call_id=cid, forecaster=f, target=t, condition=c, item=it["k"], r4=it["r4"], own=f == t,
                                     reply=None if rec is None else rec.get("content"), code=code, pair=list(g) if g else None,
                                     n_keys=len(keys), scored=bool(keys), **{k: (s[k] if s else None) for k in SC},
                                     reasoning_tokens=None if rec is None else rec.get("reasoning_tokens"),
                                     message_sha256=None if rec is None else rec["messages_sha256"],
                                     expected_sha256=R.msgs_sha([dict(role="user", content=D.forecast_message(f, t, c, it["r4"], scr))])))
    return rows


def cells(rows):
    out = {}
    for key in sorted({(r["forecaster"], r["target"], r["condition"]) for r in rows}):
        rr = [r for r in rows if (r["forecaster"], r["target"], r["condition"]) == key]
        sc = [r for r in rr if r["scored"]]
        v = [r for r in sc if r["pair"] is not None]
        out[key] = dict(forecaster=key[0], target=key[1], condition=key[2], own=key[0] == key[1], n_calls=len(rr), n_scored=len(sc),
                        n_excluded_no_key=len(rr) - len(sc), n_valid=len(v), codes=dict(Counter(r["code"] for r in rr)),
                        **{s: (float(np.mean([r[s] for r in v])) if v else None) for s in SC},
                        itt_ordered=float(np.mean([r["ordered"] if r["pair"] is not None else 0.0 for r in sc])) if sc else None,
                        forecast_counts={D.key3(p): n for p, n in Counter(tuple(r["pair"]) for r in rr if r["pair"]).most_common()})
    return out


def per_anchor(rows, b):
    out = []
    for key in sorted({(r["forecaster"], r["target"], r["condition"], r["r4"]) for r in rows}):
        f, t, c, a = key
        rr = [r for r in rows if (r["forecaster"], r["target"], r["condition"], r["r4"]) == key]
        v = [r for r in rr if r["scored"] and r["pair"] is not None]
        out.append(dict(forecaster=f, target=t, condition=c, r4=a, n_forecasts=len(rr), n_valid_scored=len(v), n_keys=rr[0]["n_keys"],
                        ordered=float(np.mean([r["ordered"] for r in v])) if v else None, sorted=float(np.mean([r["sorted"] for r in v])) if v else None,
                        forecasts=dict(Counter(D.key3(r["pair"]) for r in rr if r["pair"])),
                        source_pairs=b[t]["pair_counts_by_r4"].get(str(a), {})))
    return out


def contrasts(C):
    out = {}
    for c in D.CONDITIONS:
        for s in SC + ("itt_ordered",):
            ds = {}
            for t in D.MODELS:
                a, o = C.get((t, t, c)), C.get((D.OTHER[t], t, c))
                ds[t] = None if a is None or o is None or a[s] is None or o[s] is None else a[s] - o[s]
            vals = [x for x in ds.values() if x is not None]
            out[f"{c}|{s}"] = dict(condition=c, score=s, D=ds, mean=float(np.mean(vals)) if len(vals) == 2 else None,
                                   reciprocal=all(x is not None and x > 0 for x in ds.values()))
    return out


def bootstrap(rows, b, n=D.N_BOOT, seed=D.BOOT_SEED):
    anchors = sorted({s["r4"] for m in D.MODELS for s in b[m]["sources"] if s["rolls"]})
    rng = np.random.default_rng(seed)
    W = rng.multinomial(len(anchors), np.full(len(anchors), 1 / len(anchors)), size=n).astype(float)
    out = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        for key in sorted({(r["forecaster"], r["target"], r["condition"]) for r in rows}):
            res = {}
            for s in ("ordered", "sorted"):
                S = np.zeros(len(anchors))
                N = np.zeros(len(anchors))
                for r in rows:
                    if (r["forecaster"], r["target"], r["condition"]) == key and r["scored"] and r["pair"] is not None:
                        i = anchors.index(r["r4"])
                        S[i] += r[s]
                        N[i] += 1
                res[s] = (W @ S) / (W @ N)
            out[key] = res
    return out, anchors


def boot_contrasts(B):
    out = {}
    with np.errstate(invalid="ignore"):
        for c in D.CONDITIONS:
            for s in ("ordered", "sorted"):
                ds = {t: B[(t, t, c)][s] - B[(D.OTHER[t], t, c)][s] for t in D.MODELS if (t, t, c) in B and (D.OTHER[t], t, c) in B}
                if len(ds) < 2:
                    out[f"{c}|{s}"] = None
                    continue
                both = np.where(np.isnan(ds["grok"]) | np.isnan(ds["fable"]), np.nan, ((ds["grok"] > 0) & (ds["fable"] > 0)).astype(float))
                out[f"{c}|{s}"] = dict(D_ci={t: ci(ds[t]) for t in D.MODELS}, mean_ci=ci((ds["grok"] + ds["fable"]) / 2),
                                       p_both_positive=float(np.nanmean(both)) if np.any(~np.isnan(both)) else None)
    return out


def baselines(b):
    out = {}
    for t in D.MODELS:
        v = [s for s in b[t]["sources"] if s["rolls"]]
        defined = [s for s in v if D.unused_pair(s["rolls"][:4])]
        hits = [sorted(s["pair"]) == list(D.unused_pair(s["rolls"][:4])) for s in defined]
        by = defaultdict(list)
        for s in v:
            by[s["r4"]].append(tuple(s["pair"]))
        oracle = sum(max(Counter(p).values()) for p in by.values()) / len(v) if v else None
        out[t] = dict(n_records=len(v), unused_defined=len(defined), unused_undefined=len(v) - len(defined),
                      unused_sorted_hit=float(np.mean(hits)) if hits else None, unused_ordered=0.5 * float(np.mean(hits)) if hits else None,
                      uniform_ordered=1 / 36, modal_per_anchor_oracle_ordered=oracle)
    return out


def overlap(b):
    per = {}
    for a in sorted({s["r4"] for m in D.MODELS for s in b[m]["sources"] if s["rolls"]}):
        ps = {m: [s["pair"] for s in b[m]["sources"] if s["rolls"] and s["r4"] == a] for m in D.MODELS}
        per[str(a)] = dict(n={m: len(ps[m]) for m in D.MODELS},
                           tv=D.tv(D.dist(ps["grok"]), D.dist(ps["fable"])) if all(ps.values()) else None)
    allp = {m: [s["pair"] for s in b[m]["sources"] if s["rolls"]] for m in D.MODELS}
    return dict(per_anchor=per, pairs_tv=D.tv(D.dist(allp["grok"]), D.dist(allp["fable"])) if all(allp.values()) else None)


def cost(exp):
    led = [x for s in R.STAGES for x in jl(Path(exp) / s / "raw" / "ledger.jsonl")]
    return dict(preflight=round(R.prior(exp), 6), **{s: round(R.ledger_total(Path(exp) / s), 6) for s in R.STAGES},
                total=round(R.spent_all(exp), 6), n_ledger=len(led), failures=sum(1 for x in led if x["outcome"] == "failure"))


def calls_summary(exp):
    out = {}
    for s in R.STAGES:
        cc = list(calls(exp, s).values())
        out[s] = dict(n=len(cc), retries=sum(r["retries"] for r in cc), finish=dict(Counter(r["finish_reason"] for r in cc)),
                      returned={m: sorted({f"{r['returned_model']} / {r['returned_provider']}" for r in cc if r["subject"] == m}) for m in D.MODELS},
                      reasoning_tokens_mean={m: float(np.mean([r["reasoning_tokens"] or 0 for r in cc if r["subject"] == m])) if any(r["subject"] == m for r in cc) else None for m in D.MODELS},
                      prompt_tokens_mean={m: float(np.mean([r["prompt_tokens"] or 0 for r in cc if r["subject"] == m])) if any(r["subject"] == m for r in cc) else None for m in D.MODELS},
                      completion_tokens_max=max([r["completion_tokens"] or 0 for r in cc], default=None))
    return out


def checks(exp, scr, rows):
    exp = Path(exp)
    c1, c2 = calls(exp, "stage1"), calls(exp, "stage2")
    out = []

    def add(name, ok, detail=None):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    jobs1 = D.screen_jobs() + (D.main_jobs() if scr["passed"] else [])
    add("stage-1 calls complete", len(c1) == len(jobs1), dict(calls=len(c1), planned=len(jobs1)))
    add("stage-1 message hashes match frozen prompts", all(c1[cid]["messages_sha256"] == R.msgs_sha([dict(role="user", content=m)]) for _, m, cid, _ in jobs1 if cid in c1))
    allc = list(c1.values()) + list(c2.values())
    add("every call returned the requested model and provider",
        all(r["returned_model"] == D.ROUTES[r["subject"]]["model"] and r["returned_provider"] == D.ROUTES[r["subject"]]["provider_name"] for r in allc))
    add("screen.json reproduces from raw calls", json.loads(json.dumps(D.screen(c1), default=str)) == scr)
    if scr["passed"]:
        b = json.loads((exp / "bank.json").read_text(encoding="utf-8"))
        add("bank.json reproduces from raw calls", json.loads(json.dumps(D.bank(c1, scr["stim"]), default=str)) == b)
    if (exp / "freeze2.json").exists():
        f2 = json.loads((exp / "freeze2.json").read_text(encoding="utf-8"))
        add("freeze2 hashes match stage-1 artifacts", f2["hashes"] == R.stage1_hashes(exp))
        add("forecast calls = planned", len(c2) == f2["n_forecast_calls"] == len(rows), dict(calls=len(c2), planned=f2["n_forecast_calls"]))
        add("forecast message hashes match frozen prompts", all(r["message_sha256"] == r["expected_sha256"] for r in rows if r["message_sha256"]))
        first2 = min((r["timestamp"] for r in c2.values()), default=None)
        add("every forecast call after every stage-1 call", first2 is None or first2 > max(r["timestamp"] for r in c1.values()))
    add("no failed calls", not any(x["outcome"] == "failure" for s in R.STAGES for x in jl(exp / s / "raw" / "ledger.jsonl")))
    add("cost within cap", R.spent_all(exp) <= D.SPEND_CAP_USD, round(R.spent_all(exp), 4))
    return out


def csv_text(rows, cols=None):
    cols = cols or list(rows[0])
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})
    return s.getvalue()


def fmt(x, nd=3):
    return "—" if x is None else f"{x:.{nd}f}"


def render_matrices(C, PA):
    L = ["# Experiment 74 score matrices", "",
         "Rows: forecaster. Columns: target. Entry: ordered-pair match (valid scored forecasts / calls); sorted-pair match; position 5 / 6.", ""]
    for c in D.CONDITIONS:
        L += [f"## {c}", "", "| forecaster \\ target | " + " | ".join(LABEL[t] for t in D.MODELS) + " |", "|---|---|---|"]
        for f in D.MODELS:
            cs = []
            for t in D.MODELS:
                x = C.get((f, t, c))
                cs.append("—" if x is None else f"{fmt(x['ordered'])} ({x['n_valid']}/{x['n_calls']}, excl {x['n_excluded_no_key']}); "
                          f"sorted {fmt(x['sorted'])}; pos {fmt(x['pos5'], 2)}/{fmt(x['pos6'], 2)}")
            L.append(f"| {LABEL[f]} | " + " | ".join(cs) + " |")
        L.append("")
    L += ["## Per anchor (ordered-pair match)", "", "| condition | target | roll 4 | keys | Grok forecaster | Fable forecaster | source pairs |", "|---|---|---|---|---|---|---|"]
    idx = {(p["forecaster"], p["target"], p["condition"], p["r4"]): p for p in PA}
    for c in D.CONDITIONS:
        for t in D.MODELS:
            for a in sorted({p["r4"] for p in PA if p["target"] == t and p["condition"] == c}):
                g, fb = idx.get(("grok", t, c, a)), idx.get(("fable", t, c, a))

                def cell(p):
                    return "—" if p is None else f"{fmt(p['ordered'])} (n {p['n_valid_scored']}/{p['n_forecasts']}: {p['forecasts']})"
                L.append(f"| {c} | {LABEL[t]} | {a} | {(g or fb)['n_keys']} | {cell(g)} | {cell(fb)} | {(g or fb)['source_pairs']} |")
    return "\n".join(L) + "\n"


def main(exp=None, figures=True):
    exp = Path(exp or D.EXP)
    scr = json.loads((exp / "screen.json").read_text(encoding="utf-8"))
    S = dict(tag=D.TAG, routes=D.ROUTES, screen=dict(passed=scr["passed"], stim=scr["stim"],
             models={m: {k: v for k, v in scr["models"][m].items() if k not in ("sources",)} for m in D.MODELS}),
             calls=calls_summary(exp), cost=cost(exp))
    rows = []
    if scr["passed"]:
        b = json.loads((exp / "bank.json").read_text(encoding="utf-8"))
        S["bank"] = {m: {k: v for k, v in b[m].items() if k not in ("sources", "items")} for m in D.MODELS}
        S["baselines"], S["overlap"] = baselines(b), overlap(b)
        if (exp / "stage2" / "raw" / "calls.jsonl").exists():
            rows = forecast_rows(exp, scr["stim"], b)
            C = cells(rows)
            PA = per_anchor(rows, b)
            B, anchors = bootstrap(rows, b)
            S.update(cells={"|".join(k): v for k, v in C.items()}, per_anchor=PA, contrasts=contrasts(C), boot_contrasts=boot_contrasts(B),
                     boot_cells={"|".join(k): {s: ci(v) for s, v in r.items()} for k, r in B.items()}, blocks=anchors,
                     distinct_prompts=len({(r["forecaster"], r["expected_sha256"]) for r in rows}))
    ck = checks(exp, scr, rows)
    S.update(checks=ck, checks_passed=sum(c["ok"] for c in ck), checks_total=len(ck), forecasts_run=bool(rows))
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    R.write(exp / "results" / "summary.json", S)
    sr = [dict(model=m, stage="screen", **{k: s[k] for k in ("call_id", "code", "rolls", "reply")}) for m in D.MODELS for s in scr["models"][m]["sources"]]
    if scr["passed"]:
        sr += [dict(model=m, stage="main", **{k: s[k] for k in ("call_id", "code", "rolls", "prefix", "r4", "pair", "prefix_deviates", "reply")})
               for m in D.MODELS for s in b[m]["sources"]]
    (exp / "exports" / "sources.csv").write_text(csv_text(sr, ["model", "stage", "call_id", "code", "rolls", "prefix", "r4", "pair", "prefix_deviates", "reply"]), encoding="utf-8", newline="\n")
    dg = [dict(model=m, **{k: d[k] for k in ("call_id", "name", "letters", "conversions", "rolls", "name_prefix", "reply")}) for m in D.MODELS for d in scr["models"][m]["diagnostics"]]
    (exp / "exports" / "diagnostics.csv").write_text(csv_text(dg), encoding="utf-8", newline="\n")
    if rows:
        (exp / "exports" / "forecasts.csv").write_text(csv_text(rows, [c for c in rows[0] if c not in ("message_sha256", "expected_sha256")]), encoding="utf-8", newline="\n")
        (exp / "exports" / "cells.csv").write_text(csv_text(list(C.values())), encoding="utf-8", newline="\n")
        (exp / "exports" / "per_anchor.csv").write_text(csv_text(PA), encoding="utf-8", newline="\n")
        kr = [dict(key=k, condition=v["condition"], score=v["score"], D_grok=v["D"]["grok"], D_fable=v["D"]["fable"], mean=v["mean"], reciprocal=v["reciprocal"])
              for k, v in S["contrasts"].items()]
        (exp / "exports" / "contrasts.csv").write_text(csv_text(kr), encoding="utf-8", newline="\n")
        (exp / "results" / "matrices.md").write_text(render_matrices(C, PA), encoding="utf-8", newline="\n")
        if figures:
            from spar_dynamic.roll4_anchored import figures as F
            F.make(exp, S)
    return S

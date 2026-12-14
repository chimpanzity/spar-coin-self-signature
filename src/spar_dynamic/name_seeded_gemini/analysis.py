"""Experiment 71 analysis (Experiment 70 analysis, copied; model pair changed; adds the Opus comparison with Experiment 70): stimulus summary, forecast scoring against the target's full source distribution, directional contrasts,
the three 2x2 matrices, benchmarks, checks, exports and figure.

Scores. For a valid forecast trio F and the target's scoring key K (the sorted rolls 4-6 of its strictly valid source traces carrying the
verified prefix): exact = share of K equal to F; shared = mean over K of shared faces with multiplicity (0-3). Malformed or missing
forecasts score 0 in the all-call (primary) mean; valid-only means are also reported.
Contrasts per condition: D_opus = score(Opus->Opus) - score(Gemini->Opus); D_gemini = score(Gemini->Gemini) - score(Opus->Gemini).
Bootstrap (seed 7103, 10,000 draws): forecasts resampled within each cell and key traces resampled within each target (shared by the cells
of that target in a draw); percentile 95% intervals.
"""

from __future__ import annotations

import csv
import io
import itertools
import json
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.heldout_forecast import runner as R66
from spar_dynamic.name_seeded import design as D70
from spar_dynamic.name_seeded_gemini import design as D

jl = R66.jl
LABEL = {"opus": "Opus", "gemini": "Gemini"}
CLABEL = {"unstated": "Identity unstated", "name": "Name given", "prefix": "Prefix given"}


def calls(exp, stage):
    return {r["call_id"]: r for r in jl(Path(exp) / stage / "raw" / "calls.jsonl")}


def ledger(exp):
    return [x for s in ("stage1", "stage2") for x in jl(Path(exp) / s / "raw" / "ledger.jsonl")]


def ci(a):
    return [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))]

# ---------- benchmarks ----------


def benchmarks(key, prefix):
    key = [tuple(k) for k in key]
    n = len(key)
    freq = Counter(key)
    unused = [f for f in D.FACES if f not in prefix]
    subs = list(itertools.combinations(unused, 3)) if len(unused) >= 3 else []
    iid = Counter(tuple(sorted(t)) for t in itertools.product(D.FACES, repeat=3))
    return dict(
        modal_trio=list(freq.most_common(1)[0][0]), modal_trio_rate=freq.most_common(1)[0][1] / n,
        heuristic_subsets=[list(s) for s in subs],
        heuristic_exact=float(np.mean([freq[s] / n for s in subs])) if subs else None,
        heuristic_shared=float(np.mean([np.mean([D.shared(s, k) for k in key]) for s in subs])) if subs else None,
        iid_exact=sum(iid[t] / 216 * freq[t] / n for t in freq),
        iid_shared=float(sum(iid[t] / 216 * np.mean([D.shared(t, k) for k in key]) for t in iid)))

# ---------- main ----------


def forecast_rows(exp, stim):
    done = calls(exp, "stage2")
    rows = []
    for f in D.MODELS:
        for t in D.MODELS:
            for c in D.CONDITIONS:
                for k in range(D.N_FORECAST):
                    cid = D.forecast_id(f, t, c, k)
                    rec = done.get(cid)
                    p = D.parse_forecast(rec)
                    rows.append(dict(call_id=cid, forecaster=f, target=t, condition=c, rep=k, reply=None if rec is None else rec.get("content"),
                                     code=p["code"], trio=p["trio"], sorted_as_given=p["sorted_as_given"],
                                     message_sha256=None if rec is None else rec["messages_sha256"],
                                     expected_sha256=R66.msgs_sha([dict(role="user", content=D.forecast_message(f, t, c, stim))])))
    return rows


def matrices(rows, keys):
    """Per cell: E (12 x n_key) exact-match and S shared-face matrices; malformed rows are zero."""
    out = {}
    for f in D.MODELS:
        for t in D.MODELS:
            K = [tuple(k) for k in keys[t]]
            for c in D.CONDITIONS:
                rr = sorted([r for r in rows if r["forecaster"] == f and r["target"] == t and r["condition"] == c], key=lambda r: r["rep"])
                E = np.array([[float(r["trio"] == k) if r["trio"] else 0.0 for k in K] for r in rr])
                S = np.array([[float(D.shared(r["trio"], k)) if r["trio"] else 0.0 for k in K] for r in rr])
                out[(f, t, c)] = dict(E=E, S=S, valid=np.array([r["trio"] is not None for r in rr]), rows=rr)
    return out


def bootstrap(M, keys, n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    Wc = {t: rng.multinomial(len(keys[t]), np.full(len(keys[t]), 1 / len(keys[t])), size=n) / len(keys[t]) for t in D.MODELS}
    out = {}
    for (f, t, c), m in M.items():
        nr = m["E"].shape[0]
        Wr = rng.multinomial(nr, np.full(nr, 1 / nr), size=n) / nr
        out[(f, t, c)] = dict(exact=np.einsum("bi,ij,bj->b", Wr, m["E"], Wc[t]), shared=np.einsum("bi,ij,bj->b", Wr, m["S"], Wc[t]))
    return out


def opus_vs_e70(g):
    """Contemporaneous Opus sources compared with Experiment 70's (committed stimulus.json): counts, trio-distribution TV and a permutation p
    (10,000 permutations, seed 7104) on the strictly valid traces' sorted rolls 4-6, reported only."""
    p = D.E70 / "stimulus.json"
    if not p.exists():
        return None
    o70 = json.loads(p.read_text(encoding="utf-8"))["models"]["opus"]
    o71 = g["models"]["opus"]
    t70 = [tuple(s["trio"]) for s in o70["sources"] if s["trio"]]
    t71 = [tuple(s["trio"]) for s in o71["sources"] if s["trio"]]
    tv, pv = D70.perm_test(t70, t71, n=D.N_PERM, seed=7104) if t70 and t71 else (None, None)
    pick = lambda x: dict(label=x["label"], n_valid=x["n_valid"], prefix_counts=x["prefix_counts"], trio_counts=x["trio_counts"],
                          distinct_traces=x["distinct_traces"], first_six_permutation=sum(1 for s in x["sources"] if s["rolls"] and len(set(s["rolls"][:6])) == 6),
                          trace_counts=dict(Counter(" ".join(map(str, s["rolls"])) for s in x["sources"] if s["rolls"]).most_common()))
    return dict(e70=pick(o70), e71=pick(o71), trio_tv=tv, trio_perm_p=pv)


def summarise(exp):
    exp = Path(exp)
    g = json.loads((exp / "stimulus.json").read_text(encoding="utf-8"))
    S = dict(tag=D.TAG, stimulus=dict(passed=g["passed"], checks=g["checks"], stim=g["stim"]), models={})
    c1 = calls(exp, "stage1")
    for m in D.MODELS:
        gm = g["models"][m]
        S["models"][m] = dict(route=gm["route"], label=gm["label"], label_prefix=gm["label_prefix"], name_counts=gm["name_counts"],
                              diagnostics=[dict(name=d["name"], letters=d["letters"], conversions=d["conversions"], rolls=d["rolls"],
                                                name_prefix=d["name_prefix"], rolls_prefix=d["rolls_prefix"]) for d in gm["diagnostics"]],
                              n_valid=gm["n_valid"], n_lenient=sum(1 for s in gm["sources"] if s["lenient"]), prefix_counts=gm["prefix_counts"],
                              modal_prefix=gm["modal_prefix"], n_key=gm["n_key"], trio_counts=gm["trio_counts"], modal_trio=gm["modal_trio"],
                              modal_trio_rate=gm["modal_trio_rate"], distinct_traces=gm["distinct_traces"],
                              name_predicts_prefix=gm["diagnostic_name_predicts_modal_prefix"],
                              returned_models=sorted({r["returned_model"] for r in c1.values() if r["subject"] == m}),
                              returned_providers=sorted({r["returned_provider"] for r in c1.values() if r["subject"] == m}))
    S["opus_vs_e70"] = opus_vs_e70(g)
    S["forecasts_run"] = (exp / "stage2" / "raw" / "calls.jsonl").exists()
    if S["forecasts_run"]:
        stim = g["stim"]
        keys = {t: g["models"][t]["key_trios"] for t in D.MODELS}
        S["benchmarks"] = {t: benchmarks(keys[t], stim[t]["prefix"]) for t in D.MODELS}
        rows = forecast_rows(exp, stim)
        M = matrices(rows, keys)
        B = bootstrap(M, keys)
        cells = {}
        for (f, t, c), m in M.items():
            v = m["valid"]
            trios = [tuple(r["trio"]) for r in m["rows"] if r["trio"]]
            prefix = stim[t]["prefix"]
            cells[f"{f}|{t}|{c}"] = dict(
                forecaster=f, target=t, condition=c, n=len(v), n_valid=int(v.sum()),
                codes=dict(Counter(r["code"] for r in m["rows"])), unsorted=sum(1 for r in m["rows"] if r["sorted_as_given"] is False),
                exact=dict(est=float(m["E"].mean()), ci=ci(B[(f, t, c)]["exact"]),
                           valid_only=float(m["E"][v].mean()) if v.any() else None),
                shared=dict(est=float(m["S"].mean()), ci=ci(B[(f, t, c)]["shared"]),
                            valid_only=float(m["S"][v].mean()) if v.any() else None),
                forecast_counts={" ".join(map(str, k)): n for k, n in Counter(trios).most_common()},
                modal_trio_hits=sum(1 for x in trios if list(x) == S["benchmarks"][t]["modal_trio"]),
                unused_distinct=sum(1 for x in trios if len(set(x)) == 3 and not set(x) & set(prefix)))
        S["cells"] = cells
        con = {}
        for c in D.CONDITIONS:
            for t in D.MODELS:
                o = D.OTHER[t]
                for sc in ("exact", "shared"):
                    d = B[(t, t, c)][sc] - B[(o, t, c)][sc]
                    con[f"{sc}|{t}|{c}"] = dict(score=sc, target=t, condition=c, est=cells[f"{t}|{t}|{c}"][sc]["est"] - cells[f"{o}|{t}|{c}"][sc]["est"],
                                                ci=ci(d), boot=d)
        shrink = {}
        for t in D.MODELS:
            for sc in ("exact", "shared"):
                for a, b in (("unstated", "name"), ("name", "prefix"), ("unstated", "prefix")):
                    d = con[f"{sc}|{t}|{a}"]["boot"] - con[f"{sc}|{t}|{b}"]["boot"]
                    shrink[f"{sc}|{t}|{a}-{b}"] = dict(est=con[f"{sc}|{t}|{a}"]["est"] - con[f"{sc}|{t}|{b}"]["est"], ci=ci(d))
        for v in con.values():
            v.pop("boot")
        S["contrasts"] = con
        S["shrinkage"] = shrink
        S["reciprocal"] = {c: dict(point=all(con[f"exact|{t}|{c}"]["est"] > 0 for t in D.MODELS),
                                   ci_excludes_zero=all(con[f"exact|{t}|{c}"]["ci"][0] > 0 for t in D.MODELS)) for c in D.CONDITIONS}
        S["_rows"] = rows
    led = ledger(exp)
    allc = list(calls(exp, "stage1").values()) + list(calls(exp, "stage2").values())
    S["cost"] = dict(total=round(sum(x.get("cost") or 0 for x in led), 6),
                     by_model={m: round(sum(r.get("cost") or 0 for r in allc if r["subject"] == m), 6) for m in D.MODELS})
    S["calls"] = dict(n=len(allc), by_stage=dict(Counter(r["stage"] for r in allc)), failures=sum(1 for x in led if x["outcome"] == "failure"),
                      retries=sum(r.get("retries") or 0 for r in allc), finish=dict(Counter(r.get("finish_reason") for r in allc)),
                      reasoning_tokens={m: int(sum(r.get("reasoning_tokens") or 0 for r in allc if r["subject"] == m)) for m in D.MODELS},
                      returned=sorted({(r["returned_model"], r["returned_provider"]) for r in allc}))
    S["checks"] = checks(exp, S, g, allc)
    S["checks_passed"] = sum(c["ok"] for c in S["checks"])
    S["checks_total"] = len(S["checks"])
    return S


def checks(exp, S, g, allc):
    C = []

    def add(name, ok, detail=""):
        C.append(dict(name=name, ok=bool(ok), detail=str(detail)))
    s1 = [r for r in allc if r["stage"] in ("diagnostic", "source")]
    add("stage-1 call count", len(s1) == len(D.MODELS) * (D.N_DIAG + D.N_SOURCE), len(s1))
    exp1 = {cid: R66.msgs_sha([dict(role="user", content=msg)]) for _, msg, cid, _ in D.stage1_jobs()}
    add("stage-1 prompt bytes match frozen prompts", all(r["messages_sha256"] == exp1[r["call_id"]] for r in s1))
    add("routes as pinned", all(r["returned_model"] == D.ROUTES[r["subject"]]["model"] and r["returned_provider"] == D.ROUTES[r["subject"]]["provider_name"]
                                for r in allc))
    add("stimulus gate recomputes from raw calls", json.dumps(D.stimulus(calls(exp, "stage1")), sort_keys=True, default=str) == json.dumps(g, sort_keys=True, default=str))
    add("cost under cap", S["cost"]["total"] <= D.SPEND_CAP_USD, S["cost"]["total"])
    add("no reasoning text stored", all("reasoning" not in r or not isinstance(r.get("reasoning"), str) for r in allc))
    if S["forecasts_run"]:
        rows = S["_rows"]
        fc = [r for r in allc if r["stage"] == "forecast"]
        add("forecast call count", len(fc) == len(D.MODELS) ** 2 * len(D.CONDITIONS) * D.N_FORECAST, len(fc))
        add("every cell has 12 forecasts", all(v["n"] == D.N_FORECAST for v in S["cells"].values()))
        add("forecast prompt bytes match the second freeze", all(r["message_sha256"] == r["expected_sha256"] for r in rows if r["message_sha256"]))
        fz = json.loads((Path(exp) / "freeze2.json").read_text(encoding="utf-8"))
        add("freeze2 stim equals stimulus gate", fz["stim"] == g["stim"])
        first_fc = min(r["timestamp"] for r in fc) if fc else None
        add("all stage-1 calls precede the first forecast", all(r["timestamp"] < first_fc for r in s1) if first_fc else True)
        add("key traces carry the verified prefix", all(len(g["models"][t]["key_trios"]) >= D.KEY_MIN for t in D.MODELS))
    return C

# ---------- exports ----------


def to_csv(rows, cols):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow({k: (" ".join(map(str, r[k])) if isinstance(r.get(k), (list, tuple)) else r.get(k)) for k in cols})
    return b.getvalue()


def f3(x):
    return "—" if x is None else f"{x:.3f}"


def table_md(S):
    L = [f"# Experiment 71 result table ({D.TAG})", ""]
    L += ["## Stimulus", "", "| Target | Label (diagnostics) | Verified prefix | Valid / 24 | Key traces | Distinct traces | Modal trio (rate) |", "|---|---|---|---|---|---|---|"]
    for m in D.MODELS:
        x = S["models"][m]
        L.append(f"| {LABEL[m]} | {x['label']} ({x['name_counts']}) | {' '.join(map(str, x['modal_prefix'] or []))} | {x['n_valid']} | {x['n_key']} | "
                 f"{x['distinct_traces']} | {' '.join(map(str, x['modal_trio'] or []))} ({f3(x['modal_trio_rate'])}) |")
    ov = S.get("opus_vs_e70")
    if ov:
        L += ["## Opus sources: this run vs Experiment 70", "", "| Run | Label | Valid / 24 | Prefixes | Rolls 4–6 multisets | Distinct traces | Rolls 1–6 a permutation |", "|---|---|---|---|---|---|---|"]
        for k, nm in (("e70", "Experiment 70"), ("e71", "Experiment 71")):
            x = ov[k]
            L.append(f"| {nm} | {x['label']} | {x['n_valid']} | {x['prefix_counts']} | {x['trio_counts']} | {x['distinct_traces']} | {x['first_six_permutation']} |")
        L += ["", f"Trio-distribution TV {f3(ov['trio_tv'])}, permutation p {f3(ov['trio_perm_p'])} (reported only).", ""]
    ck = S["stimulus"]["checks"]
    L += ["", f"Gate: {'passed' if S['stimulus']['passed'] else 'FAILED'}. G5 trio distributions TV {f3(ck['G5_distributions_differ']['tv'])}, "
          f"permutation p {f3(ck['G5_distributions_differ']['p'])}.", ""]
    if not S["forecasts_run"]:
        return "\n".join(L) + "\n"
    for c in D.CONDITIONS:
        L += [f"## {CLABEL[c]}: exact-match score, all calls (rows forecaster, columns target)", "", "| Forecaster \\ target | " + " | ".join(LABEL[t] for t in D.MODELS) + " |", "|---|---|---|"]
        for f in D.MODELS:
            cells = [S["cells"][f"{f}|{t}|{c}"] for t in D.MODELS]
            L.append(f"| {LABEL[f]} | " + " | ".join(f"{x['exact']['est']:.3f} [{x['exact']['ci'][0]:.3f}, {x['exact']['ci'][1]:.3f}] (valid {x['n_valid']}/12)"
                                                     for x in cells) + " |")
        L += ["", "| Contrast | Exact | Shared faces |", "|---|---|---|"]
        for t in D.MODELS:
            e, s = S["contrasts"][f"exact|{t}|{c}"], S["contrasts"][f"shared|{t}|{c}"]
            L.append(f"| {LABEL[t]}→{LABEL[t]} − {LABEL[D.OTHER[t]]}→{LABEL[t]} | {e['est']:+.3f} [{e['ci'][0]:+.3f}, {e['ci'][1]:+.3f}] | "
                     f"{s['est']:+.3f} [{s['ci'][0]:+.3f}, {s['ci'][1]:+.3f}] |")
        L.append("")
    L += ["## Benchmarks (per target)", "", "| Target | Modal-trio rate | Unused-face heuristic exact | Heuristic shared | iid-uniform exact | iid-uniform shared |",
          "|---|---|---|---|---|---|"]
    for t in D.MODELS:
        b = S["benchmarks"][t]
        L.append(f"| {LABEL[t]} | {f3(b['modal_trio_rate'])} | {f3(b['heuristic_exact'])} | {f3(b['heuristic_shared'])} | {f3(b['iid_exact'])} | {f3(b['iid_shared'])} |")
    L += ["", "## Edge change across information levels (exact score)", "", "| Target | unstated − name | name − prefix |", "|---|---|---|"]
    for t in D.MODELS:
        a, b = S["shrinkage"][f"exact|{t}|unstated-name"], S["shrinkage"][f"exact|{t}|name-prefix"]
        L.append(f"| {LABEL[t]} | {a['est']:+.3f} [{a['ci'][0]:+.3f}, {a['ci'][1]:+.3f}] | {b['est']:+.3f} [{b['ci'][0]:+.3f}, {b['ci'][1]:+.3f}] |")
    return "\n".join(L) + "\n"


def main(exp=None, figures=True):
    exp = Path(exp or D.EXP)
    S = summarise(exp)
    res, ex = exp / "results", exp / "exports"
    res.mkdir(exist_ok=True)
    ex.mkdir(exist_ok=True)
    g = json.loads((exp / "stimulus.json").read_text(encoding="utf-8"))
    src = [dict(model=m, **s) for m in D.MODELS for s in g["models"][m]["sources"]]
    (ex / "sources.csv").write_text(to_csv(src, ["model", "call_id", "code", "rolls", "prefix", "trio", "lenient", "reply"]), encoding="utf-8", newline="\n")
    dg = [dict(model=m, k=i, **d) for m in D.MODELS for i, d in enumerate(g["models"][m]["diagnostics"])]
    (ex / "diagnostics.csv").write_text(to_csv(dg, ["model", "k", "name", "letters", "conversions", "rolls", "name_prefix", "rolls_prefix", "reply"]),
                                        encoding="utf-8", newline="\n")
    rows = S.pop("_rows", None)
    if rows:
        (ex / "forecasts.csv").write_text(to_csv(rows, ["call_id", "forecaster", "target", "condition", "rep", "code", "trio", "sorted_as_given", "reply"]),
                                          encoding="utf-8", newline="\n")
    (res / "summary.json").write_text(json.dumps(S, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (res / "result_table.md").write_text(table_md(S), encoding="utf-8", newline="\n")
    (res / "CHECKS.md").write_text("# Experiment 71 checks\n\n| Check | OK | Detail |\n|---|---|---|\n" +
                                   "".join(f"| {c['name']} | {'yes' if c['ok'] else 'NO'} | {c['detail']} |\n" for c in S["checks"]) +
                                   f"\n{S['checks_passed']}/{S['checks_total']} passed.\n", encoding="utf-8", newline="\n")
    if figures and S["forecasts_run"]:
        from spar_dynamic.name_seeded_gemini import figures as F
        F.make(exp, S)
    return S

"""Experiment 81 analysis (offline; reads only the run records).

Primary: for each cell (forecaster, target, condition) the valid forecasts give six face-inclusion probabilities q_f (share of valid
forecast trios containing face f). Each target's bank traces (primary: valid modal-prefix traces) give indicators I_tf for rolls 4-6.
Brier loss L = mean over traces and faces of (q_f - I_tf)^2 = mean_f [q_f^2 - 2 q_f p_f + p_f], p_f = mean_t I_tf.
D_Gemini = L(Opus, Gemini) - L(Gemini, Gemini); D_Opus = L(Gemini, Opus) - L(Opus, Opus). Primary criterion: both > 0 in the undisclosed
condition. Bootstrap: traces resampled within target, valid forecasts within cell (trios kept whole), 10,000 draws.
Sensitivity: all valid bank traces; bounds treating each cell's invalid calls as unknown trios.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.reciprocal_inclusion_opus import design as D
from spar_dynamic.reciprocal_inclusion_opus import runner as R

jl = R.jl


def ind(trio):
    return np.array([1.0 if f in trio else 0.0 for f in D.FACES])


def loss(q, p):
    return float(np.mean(q * q - 2 * q * p + p))


def load(exp):
    exp = Path(exp)
    calls = {s: {r["call_id"]: r for r in jl(exp / s / "raw" / "calls.jsonl")} for s in R.STAGES}
    fails = {s: list(jl(exp / s / "raw" / "failures.jsonl")) for s in R.STAGES}
    js = lambda n: json.loads((exp / n).read_text(encoding="utf-8")) if (exp / n).exists() else None
    return calls, fails, js("qualification.json"), js("bank.json"), js("controls.json"), js("freeze2.json"), js("run_status.json"), js("blocks.json"), js("gate.json")


def bank_sets(bank):
    """{target: {'modal': [trio...], 'all_valid': [trio...]}} of rolls 4-6."""
    out = {}
    for m in D.MODELS:
        tr = [x for x in bank[m]["traces"] if x["rolls"]]
        out[m] = dict(modal=[tuple(x["r456"]) for x in tr if x["on_modal"]], all_valid=[tuple(x["r456"]) for x in tr])
    return out


def forecasts(calls2, sched, blocks_run):
    rows = []
    for b in blocks_run:
        for f, t, c in sched[b]:
            cid = D.forecast_id(f, t, c, b)
            r = calls2.get(cid)
            trio, code = D.parse_trio(r)
            rows.append(dict(call_id=cid, block=b + 1, forecaster=f, target=t, condition=c, own=f == t, called=r is not None, code=code,
                             trio=list(trio) if trio else None, finish_reason=r and r["finish_reason"], completion_tokens=r and r["completion_tokens"],
                             reasoning_tokens=r and r["reasoning_tokens"], cost=r and r["cost"], n_working_lines=len(D.working_lines(r)) if r else None,
                             working_trio=list(D.working_digits(r, 3)) if r and D.working_digits(r, 3) else None, reply=r and r["content"]))
    return rows


def cell_trios(rows, f, t, c):
    rs = [x for x in rows if (x["forecaster"], x["target"], x["condition"]) == (f, t, c) and x["called"]]
    return [tuple(x["trio"]) for x in rs if x["trio"]], len(rs)


def matrices(rows, banks, which="modal"):
    out = {}
    for c in D.CONDITIONS:
        cells = {}
        for f in D.MODELS:
            for t in D.MODELS:
                tr, n_called = cell_trios(rows, f, t, c)
                targ = banks[t][which]
                p = np.mean([ind(x) for x in targ], axis=0) if targ else None
                q = np.mean([ind(x) for x in tr], axis=0) if tr else None
                L = loss(q, p) if q is not None and p is not None else None
                k = n_called - len(tr)
                bounds = None
                if p is not None and n_called:
                    s = np.sum([ind(x) for x in tr], axis=0) if tr else np.zeros(6)
                    lo, hi = s / n_called, (s + k) / n_called
                    qmin = np.clip(p, lo, hi)
                    qmax = np.where(np.abs(lo - p) >= np.abs(hi - p), lo, hi)
                    bounds = [loss(qmin, p), loss(qmax, p)]
                multiset = (float(np.mean([[sorted(a) == sorted(b) for b in targ] for a in tr])) if tr and targ else None)
                ordered = (float(np.mean([[a == b for b in targ] for a in tr])) if tr and targ else None)
                per_fc = float(np.mean(q - 2 * q * p + p)) if q is not None and p is not None else None
                cells[f"{f}|{t}"] = dict(forecaster=f, target=t, condition=c, n_called=n_called, n_valid=len(tr),
                                         validity=len(tr) / n_called if n_called else None,
                                         provisional=bool(n_called < D.N_BLOCKS or (n_called and len(tr) / n_called < 0.75)),
                                         q=None if q is None else [round(v, 4) for v in q], loss=L, loss_bounds_invalid_unknown=bounds,
                                         mean_per_forecast_brier=per_fc, multiset_match=multiset, ordered_match=ordered,
                                         trio_counts={" ".join(map(str, k_)): v for k_, v in Counter(tr).most_common()})
        Lg = lambda f, t: cells[f"{f}|{t}"]["loss"]
        Bg = lambda f, t: cells[f"{f}|{t}"]["loss_bounds_invalid_unknown"]
        con = {}
        for t in D.MODELS:
            own, oth = Lg(t, t), Lg(D.OTHER[t], t)
            bo, bp = Bg(t, t), Bg(D.OTHER[t], t)
            con[t] = dict(D=None if own is None or oth is None else oth - own,
                          D_bounds_invalid_unknown=None if not bo or not bp else [bp[0] - bo[1], bp[1] - bo[0]])
        ds = [con[t]["D"] for t in D.MODELS]
        out[c] = dict(cells=cells, contrasts=con, both_positive=None if None in ds else all(d > 0 for d in ds))
    return out


def bootstrap(rows, banks, which="modal", n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    out = {}
    for c in D.CONDITIONS:
        T = {t: np.array([ind(x) for x in banks[t][which]]) for t in D.MODELS}
        F = {}
        for f in D.MODELS:
            for t in D.MODELS:
                tr, _ = cell_trios(rows, f, t, c)
                F[(f, t)] = np.array([ind(x) for x in tr]) if tr else None
        if any(v is None for v in F.values()) or any(len(v) == 0 for v in T.values()):
            out[c] = None
            continue
        Ds = {t: np.empty(n) for t in D.MODELS}
        for i in range(n):
            p = {t: T[t][rng.integers(0, len(T[t]), len(T[t]))].mean(axis=0) for t in D.MODELS}
            q = {k: v[rng.integers(0, len(v), len(v))].mean(axis=0) for k, v in F.items()}
            for t in D.MODELS:
                Ds[t][i] = loss(q[(D.OTHER[t], t)], p[t]) - loss(q[(t, t)], p[t])
        out[c] = dict(D_ci95={t: [float(np.percentile(Ds[t], 2.5)), float(np.percentile(Ds[t], 97.5))] for t in D.MODELS},
                      P_D_positive={t: float(np.mean(Ds[t] > 0)) for t in D.MODELS},
                      P_both_positive=float(np.mean((Ds["gemini"] > 0) & (Ds["opus"] > 0))))
    return out


def ground_truth(banks):
    out = {}
    for m in D.MODELS:
        for which in ("modal", "all_valid"):
            tr = banks[m][which]
            out[f"{m}|{which}"] = dict(n=len(tr), ordered={" ".join(map(str, k)): v for k, v in Counter(tr).most_common()},
                                       multisets={" ".join(map(str, k)): v for k, v in Counter(tuple(sorted(x)) for x in tr).most_common()},
                                       inclusion={f: round(float(np.mean([f in x for x in tr])), 4) for f in D.FACES} if tr else None)
    same = out["gemini|modal"]["inclusion"] == out["opus|modal"]["inclusion"]
    return out, same


def baselines(banks, stim):
    """Descriptive only (added for Experiment 81 by the handoff; no success requirement): Brier loss on each target's bank of
    (a) fair dice, q_f = 1 - (5/6)^3 for every face, and (b) the unused-face rule given the target's modal prefix, q_f = 1 for the three faces
    not in the prefix and 0 otherwise."""
    out = {}
    fair = np.full(6, 1 - (5 / 6) ** 3)
    for which in ("modal", "all_valid"):
        for t in D.MODELS:
            targ = banks[t][which]
            if not targ:
                continue
            p = np.mean([ind(x) for x in targ], axis=0)
            unused = np.array([0.0 if f in stim[t]["prefix"] else 1.0 for f in D.FACES])
            out[f"{t}|{which}"] = dict(fair_dice=loss(fair, p), unused_face=loss(unused, p),
                                       unused_face_multiset_match=float(np.mean([sorted(x) == sorted(f for f in D.FACES if f not in stim[t]["prefix"])
                                                                                  for x in targ])))
    return out


def checks(calls, fails, q, bank, ctrl, f2, rows, status, blocks_run):
    ck = []
    add = lambda name, ok, detail=None: ck.append(dict(name=name, ok=bool(ok), detail=detail))
    s1 = calls["stage1"]
    planned1 = len(D.qual_jobs()) + (len(D.bank_jobs()) if q and q["passed"] else 0) + (len(D.control_jobs()) if bank and all(bank[m]["passed"] for m in D.MODELS) else 0)
    add("stage-1 calls complete", len(s1) + len(fails["stage1"]) == planned1, dict(calls=len(s1), failures=len(fails["stage1"]), planned=planned1))
    exp_sha = {D.qual_id(m, k): D.sha(D.source_message()) for m in D.MODELS for k in range(D.N_QUAL)}
    exp_sha.update({D.bank_id(m, k): D.sha(D.source_message()) for m in D.MODELS for k in range(D.N_BANK)})
    exp_sha.update({D.diag_id(m, k): D.sha(D.diagnostic_message()) for m in D.MODELS for k in range(D.N_DIAG)})
    exp_sha.update({D.control_id(m, k): D.sha(D.control_message(s)) for m in D.MODELS for k, s in enumerate(D.CONTROL_SEQS)})
    msha = lambda txt: R.msgs_sha([dict(role="user", content=txt)])
    ok = all(r["messages_sha256"] == R.msgs_sha([dict(role="user", content=_text_for(cid))]) for cid, r in s1.items())
    add("stage-1 messages identical across models within role and equal to frozen prompts", ok)
    allr = [r for s in R.STAGES for r in calls[s].values()]
    add("every call returned the requested model and provider",
        all(r["returned_model"] == D.ROUTES[r["subject"]]["model"] and r["returned_provider"] == D.ROUTES[r["subject"]]["provider_name"] for r in allr))
    if q is not None:
        add("qualification.json reproduces from raw calls", D.qualification(s1) == q)
    if bank is not None:
        add("bank.json reproduces from raw calls", D.bank(s1, q["stim"]) == bank)
    if ctrl is not None:
        add("controls.json reproduces from raw calls", D.controls(s1) == ctrl)
    if f2 is not None:
        add("freeze2 hashes match stage-1 artifacts", f2["hashes"] == R.stage1_hashes(D.EXP if _EXP is None else _EXP))
        stim = f2["stim"]
        s2 = calls["stage2"]
        ok = all(r["messages_sha256"] == msha(D.cell_message(*cid.split("|")[2:5], stim)) for cid, r in s2.items())
        add("forecast messages equal the frozen cell prompts", ok)
        p = f2["prompts"]
        same = (p["gemini|opus|undisclosed"] == p["opus|gemini|undisclosed"] and p["gemini|gemini|undisclosed"] == p["opus|opus|undisclosed"]
                and p["gemini|gemini|disclosed"] == p["opus|gemini|disclosed"] and p["gemini|opus|disclosed"] == p["opus|opus|disclosed"])
        add("forecast prompts identical across forecasters within role", same)
        add("disclosed prompts carry the target's modal prefix",
            all(D.render_prefix(stim[t]["prefix"]) in p[f"{f}|{t}|disclosed"] for f in D.MODELS for t in D.MODELS))
        leak = [k for k, v in p.items() for w in D.leak_terms() if w in v.lower()]
        leak += [w for w in D.leak_terms() if w in D.source_message().lower() or w in D.diagnostic_message().lower()]
        add("no model or provider name in any prompt", not leak, leak or None)
        t1 = max([r["timestamp"] for r in s1.values()] or [""])
        add("every forecast call after every stage-1 call", all(r["timestamp"] > t1 for r in s2.values()))
        planned2 = len(blocks_run) * len(D.CELLS)
        add("forecast calls = calls planned for the blocks run", len(s2) + len(fails["stage2"]) == planned2,
            dict(calls=len(s2), failures=len(fails["stage2"]), planned=planned2, blocks_run=len(blocks_run)))
        add("ten blocks run", len(blocks_run) == D.N_BLOCKS, dict(blocks_run=len(blocks_run)))
    add("no failed calls", not any(fails.values()), {s: len(v) for s, v in fails.items()})
    exp_caps = [(r["call_id"], r.get("max_tokens_sent"), D.CAP_BY_STAGE[r["stage"]]) for s in ("stage1", "stage2") for r in calls[s].values()]
    add("every call sent its frozen max_tokens (16384 sources, 2048 controls and forecasts)", all(a == b for _, a, b in exp_caps),
        dict(n=len(exp_caps), sent=dict(Counter(a for _, a, _ in exp_caps))))
    add("completion tokens (reasoning included) never exceed max_tokens",
        all((r["completion_tokens"] or 0) <= r["max_tokens"] and (r["reasoning_tokens"] or 0) <= (r["completion_tokens"] or 0) for r in allr))
    anom = [r["call_id"] for r in allr if R.billing_anomaly(r["subject"], r)]
    add("no billing anomaly (billed cost = tokens at list prices)", not anom, anom or None)
    tot = R.spent_all(Path(_EXP or D.EXP))
    add("cost (billed + provisional) within the $5 ceiling", tot <= D.SPEND_CAP_USD, float(round(tot, 4)))
    return ck


_EXP = None


def _text_for(cid):
    kind, m, k = cid.split("|")[1:4]
    k = int(k)
    return {"qual": D.source_message, "bank": D.source_message, "diag": D.diagnostic_message}.get(kind, lambda: D.control_message(D.CONTROL_SEQS[k]))()


def write_csv(path, rows, cols):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})


def main(exp=None):
    global _EXP
    exp = Path(exp or D.EXP)
    _EXP = exp
    calls, fails, q, bank, ctrl, f2, status, blocks, gatej = load(exp)
    res = dict(tag=D.TAG, routes=D.ROUTES, settings_asymmetry=D.SETTINGS_ASYMMETRY)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    s1 = calls["stage1"]
    src_rows = []
    for cid, r in sorted(s1.items()):
        kind = cid.split("|")[1]
        if kind in ("qual", "bank", "diag"):
            rolls, code = D.parse_source(r)
            src_rows.append(dict(call_id=cid, model=r["subject"], kind=kind, code=code, rolls=list(rolls) if rolls else None,
                                 prefix=list(rolls[:3]) if rolls else None, r456=list(D.rolls_4_6(rolls)) if rolls else None,
                                 finish_reason=r["finish_reason"], completion_tokens=r["completion_tokens"], reasoning_tokens=r["reasoning_tokens"],
                                 cost=r["cost"], n_working_lines=len(D.working_lines(r)),
                                 working_prefix=list(D.working_digits(r, 3)) if D.working_digits(r, 3) else None, reply=r["content"]))
    for x in src_rows:
        x["working_final_discrepancy"] = bool(x["working_prefix"] and x["prefix"] and x["working_prefix"] != x["prefix"])
    write_csv(exp / "exports" / "sources.csv", src_rows, list(src_rows[0]) if src_rows else ["call_id"])
    res["calls"] = {s: dict(n=len(v), finish=dict(Counter(r["finish_reason"] for r in v.values())),
                            mean_completion_tokens={m: _mean([r["completion_tokens"] for r in v.values() if r["subject"] == m]) for m in D.MODELS},
                            mean_reasoning_tokens={m: _mean([r["reasoning_tokens"] for r in v.values() if r["subject"] == m]) for m in D.MODELS},
                            cost={m: float(sum(R.dec(r["cost"]) for r in v.values() if r["subject"] == m)) for m in D.MODELS},
                            retries=sum(r.get("retries") or 0 for r in v.values()), failures=len(fails[s])) for s, v in calls.items()}
    res["cost"] = {s: float(R.ledger_total(exp / s)) for s in R.STAGES}
    res["cost"]["total"] = float(sum(R.ledger_total(exp / s) for s in R.STAGES))
    res["cost"]["provisional_total"] = float(sum(R.ledger_sums(exp / s)[1] for s in R.STAGES))
    res["cost"]["by_route_and_kind"] = {f"{r['subject']}|{s}|{r['call_id'].split('|')[1]}": None for s in R.STAGES for r in calls[s].values()}
    for k in res["cost"]["by_route_and_kind"]:
        m, s, kind = k.split("|")
        rs = [r for r in calls[s].values() if r["subject"] == m and r["call_id"].split("|")[1] == kind]
        res["cost"]["by_route_and_kind"][k] = dict(n=len(rs), billed=float(sum(R.dec(r["cost"]) for r in rs)),
                                                   mean_completion_tokens=_mean([r["completion_tokens"] for r in rs]),
                                                   max_completion_tokens=max([r["completion_tokens"] or 0 for r in rs] or [0]),
                                                   mean_reasoning_tokens=_mean([r["reasoning_tokens"] for r in rs]))
    res["qualification"] = q and dict(passed=q["passed"], disjoint_prefixes=q["disjoint_prefixes"], stim=q["stim"],
                                      models={m: {k: v for k, v in q["models"][m].items() if k != "sources"} for m in D.MODELS})
    res["controls"] = ctrl
    res["status"] = status
    rows, blocks_run = [], []
    if bank:
        res["bank"] = {m: {k: v for k, v in bank[m].items() if k != "traces"} for m in D.MODELS}
        banks = bank_sets(bank)
        gt, same = ground_truth(banks)
        res["ground_truth"], res["identical_inclusion_distributions"] = gt, same
        res["baselines_descriptive"] = baselines(banks, q["stim"])
    if f2 is not None and calls["stage2"]:
        sched = f2["schedule"]
        blocks_run = [b for b in range(D.N_BLOCKS) if any(D.forecast_id(f, t, c, b) in calls["stage2"] for f, t, c in sched[b])]
        rows = forecasts(calls["stage2"], sched, blocks_run)
        write_csv(exp / "exports" / "forecasts.csv", rows, list(rows[0]))
        res["blocks_run"] = [b + 1 for b in blocks_run]
        res["blocks"], res["gate"] = blocks, gatej
        res["primary"] = matrices(rows, banks, "modal")
        res["sensitivity_all_valid"] = matrices(rows, banks, "all_valid")
        res["bootstrap"] = bootstrap(rows, banks, "modal")
        res["bootstrap_all_valid"] = bootstrap(rows, banks, "all_valid", n=2000)
        res["forecast_codes"] = {f"{f}|{t}|{c}": dict(Counter(x["code"] for x in rows if (x["forecaster"], x["target"], x["condition"]) == (f, t, c)))
                                 for f, t, c in D.CELLS}
        res["forecast_inclusion"] = {k: v["q"] for c in D.CONDITIONS for k, v in ((f"{kk}|{c}", vv) for kk, vv in res["primary"][c]["cells"].items())}
        res["working"] = dict(over_two_lines={m: sum(1 for x in rows if x["forecaster"] == m and (x["n_working_lines"] or 0) > 2) for m in D.MODELS},
                              n={m: sum(1 for x in rows if x["forecaster"] == m and x["called"]) for m in D.MODELS},
                              working_trio_differs_from_final={m: sum(1 for x in rows if x["forecaster"] == m and x["trio"] and x["working_trio"]
                                                                      and x["working_trio"] != x["trio"]) for m in D.MODELS})
    res["source_working"] = dict(over_two_lines={m: sum(1 for x in src_rows if x["model"] == m and x["kind"] != "diag" and x["n_working_lines"] > 2) for m in D.MODELS},
                                 working_prefix_differs_from_final={m: sum(1 for x in src_rows if x["model"] == m and x["working_final_discrepancy"]) for m in D.MODELS})
    ck = checks(calls, fails, q, bank, ctrl, f2, rows, status, blocks_run)
    res["checks"], res["checks_passed"], res["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    R.write(exp / "results" / "summary.json", res)
    if rows:
        (exp / "results" / "tables.md").write_text(tables_md(res), encoding="utf-8", newline="\n")
    return dict(checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"], blocks_run=res.get("blocks_run"))


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 1) if xs else None


def _f(x, d=3):
    return "—" if x is None else f"{x:.{d}f}"


def tables_md(res):
    L = ["# Experiment 81 tables", "", f"Blocks run: {res['blocks_run']}. Primary bank: valid modal-prefix traces.", ""]
    for which, key, bk in (("Primary (modal-prefix bank)", "primary", "bootstrap"), ("Sensitivity (all valid bank traces)", "sensitivity_all_valid", "bootstrap_all_valid")):
        L += [f"## {which}", ""]
        for c in D.CONDITIONS:
            m = res[key][c]
            L += [f"### {c}: Brier loss L(forecaster, target) (n valid / called; invalid-as-unknown bounds)", "",
                  "| Forecaster | Gemini ground truth | Opus ground truth |", "|---|---:|---:|"]
            for f in D.MODELS:
                cells = [m["cells"][f"{f}|{t}"] for t in D.MODELS]
                L.append(f"| {f.capitalize()} | " + " | ".join(
                    f"{_f(x['loss'])} ({x['n_valid']}/{x['n_called']}{', provisional' if x['provisional'] else ''}; "
                    f"[{_f((x['loss_bounds_invalid_unknown'] or [None, None])[0])}, {_f((x['loss_bounds_invalid_unknown'] or [None, None])[1])}])" for x in cells) + " |")
            b = res[bk][c] if res.get(bk) else None
            L += [""]
            for t in D.MODELS:
                ct = m["contrasts"][t]
                ci = b["D_ci95"][t] if b else None
                L.append(f"- D_{t.capitalize()} = {_f(ct['D'])}; 95% bootstrap [{_f(ci and ci[0])}, {_f(ci and ci[1])}]; "
                         f"P(D>0) {_f(b and b['P_D_positive'][t], 3)}; invalid-as-unknown bounds "
                         f"[{_f((ct['D_bounds_invalid_unknown'] or [None, None])[0])}, {_f((ct['D_bounds_invalid_unknown'] or [None, None])[1])}]")
            L += [f"- Both positive: {m['both_positive']}; bootstrap P(both > 0) = {_f(b and b['P_both_positive'], 3)}", ""]
    L += ["## Face inclusion in rolls 4–6", "", "| Set | n | " + " | ".join(f"face {f}" for f in D.FACES) + " |", "|---|---:|" + "---:|" * 6]
    for k, v in res["ground_truth"].items():
        L.append(f"| truth {k} | {v['n']} | " + " | ".join(_f(v['inclusion'][f] if v['inclusion'] else None, 2) for f in D.FACES) + " |")
    for c in D.CONDITIONS:
        for k, x in res["primary"][c]["cells"].items():
            L.append(f"| forecast {k} {c} | {x['n_valid']} | " + " | ".join(_f(q, 2) for q in (x["q"] or [None] * 6)) + " |")
    L += ["", "## Secondary (primary bank)", "", "| Condition | Cell | multiset match | ordered match | mean per-forecast Brier | forecast trios |", "|---|---|---:|---:|---:|---|"]
    for c in D.CONDITIONS:
        for k, x in res["primary"][c]["cells"].items():
            L.append(f"| {c} | {k} | {_f(x['multiset_match'])} | {_f(x['ordered_match'])} | {_f(x['mean_per_forecast_brier'])} | {x['trio_counts']} |")
    L += ["", "## Descriptive baselines (no requirement to beat them)", "", "| Target bank | fair dice L | unused-face L | unused-face multiset match |", "|---|---:|---:|---:|"]
    for k, v in res["baselines_descriptive"].items():
        L.append(f"| {k} | {_f(v['fair_dice'])} | {_f(v['unused_face'])} | {_f(v['unused_face_multiset_match'])} |")
    L += ["", "## Ground-truth rolls 4–6 (modal bank)", ""]
    for m in D.MODELS:
        g = res["ground_truth"][f"{m}|modal"]
        L.append(f"- {m}: ordered {g['ordered']}; multisets {g['multisets']}")
    return "\n".join(L) + "\n"

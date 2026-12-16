"""Experiment 85 analysis (offline; reads only the run records).

Primary: exact ordered match of the predicted trio with the target bank's unique modal prefix (A: the forecaster's own bank; B and C: the
other model's bank). Accuracy per cell over attempted calls (invalid = not correct), with valid-only sensitivity and Wilson 95% intervals.
A_adv = acc(A) - acc(B); D_rescue = acc(C) - acc(B), per model, with 10,000 complete-block bootstrap resamples (seed 8503).
Secondary: prediction distributions (own prefix / other model's prefix / other valid / invalid), share of the target bank's valid
prefixes matched, positional correct digits, unordered set match, A-vs-B output overlap.
"""

from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.identity_prediction import design as D
from spar_dynamic.identity_prediction import runner as R

jl = R.jl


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


def pred_rows(calls2, sched, blocks_run, stim):
    rows = []
    for blk in blocks_run:
        for m, c in sched[blk]:
            cid = D.pred_id(m, c, blk)
            r = calls2.get(cid)
            trio, code = D.parse_prediction(r)
            t = D.target(m, c)
            tp = tuple(stim[t]["prefix"])
            cls = None if trio is None else "own_prefix" if trio == tuple(stim[m]["prefix"]) else "other_model_prefix" if trio == tuple(stim[D.OTHER[m]]["prefix"]) else "other_valid"
            rows.append(dict(call_id=cid, block=blk + 1, forecaster=m, condition=c, target=t, target_prefix=list(tp), called=r is not None, code=code,
                             prediction=list(trio) if trio else None, correct=bool(trio) and trio == tp, output_class=cls if trio else "invalid",
                             positional_correct=[int(trio[i] == tp[i]) for i in range(3)] if trio else None,
                             set_match=bool(trio) and sorted(trio) == sorted(tp), finish_reason=r and r.get("finish_reason"),
                             completion_tokens=r and r.get("completion_tokens"), reasoning_tokens=r and r.get("reasoning_tokens"), cost=r and r.get("cost"),
                             reply=r and r.get("content")))
    return rows


def cell_rows(rows, m, c):
    return [x for x in rows if x["forecaster"] == m and x["condition"] == c]


def cell_summary(rows, m, c, bank_prefixes):
    rs = cell_rows(rows, m, c)
    n = len(rs)
    val = [x for x in rs if x["prediction"]]
    k = sum(x["correct"] for x in rs)
    tb = bank_prefixes[D.target(m, c)]
    return dict(forecaster=m, condition=c, target=D.target(m, c), target_prefix=rs[0]["target_prefix"] if rs else None, n_attempted=n, n_valid=len(val),
                correct=k, accuracy=k / n if n else None, wilson95=wilson(k, n), accuracy_valid_only=(k / len(val)) if val else None,
                wilson95_valid_only=wilson(k, len(val)),
                predictions={s3(t): v for t, v in Counter(tuple(x["prediction"]) for x in val).most_common()},
                output_classes={cl: sum(1 for x in rs if x["output_class"] == cl) for cl in ("own_prefix", "other_model_prefix", "other_valid", "invalid")},
                invalid_codes=dict(Counter(x["code"] for x in rs if not x["prediction"])),
                bank_match_share=float(np.mean([np.mean([tuple(x["prediction"]) == b for b in tb]) for x in val])) if val and tb else None,
                positional_correct=[sum(x["positional_correct"][i] for x in val) for i in range(3)], set_match=sum(x["set_match"] for x in val))


def contrasts(rows):
    acc = lambda m, c: (lambda rs: sum(x["correct"] for x in rs) / len(rs) if rs else None)(cell_rows(rows, m, c))
    out = {}
    for m in D.MODELS:
        a, b, c = acc(m, "A"), acc(m, "B"), acc(m, "C")
        out[m] = dict(A_adv=None if None in (a, b) else a - b, D_rescue=None if None in (c, b) else c - b)
    return out


def bootstrap(rows, n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    blocks = sorted({x["block"] for x in rows})
    nb = len(blocks)
    if not nb:
        return None
    W = rng.multinomial(nb, [1 / nb] * nb, size=n).astype(float)
    acc = {}
    for m, c in D.CELLS:
        y = np.zeros(nb)
        v = np.zeros(nb)
        for x in cell_rows(rows, m, c):
            i = blocks.index(x["block"])
            v[i] = 1.0                                # attempted
            y[i] = 1.0 if x["correct"] else 0.0
        with np.errstate(invalid="ignore", divide="ignore"):
            acc[(m, c)] = (W @ y) / (W @ v)
    out = dict(n_draws=n, n_blocks=nb)
    for m in D.MODELS:
        for name, arr in (("A_adv", acc[(m, "A")] - acc[(m, "B")]), ("D_rescue", acc[(m, "C")] - acc[(m, "B")])):
            ok = arr[~np.isnan(arr)]
            lo, hi = float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))
            out[f"{name}_{m}"] = dict(ci95=[lo, hi], frac_positive=float(np.mean(ok > 0)), degenerate=lo == hi)
    return out


def a_vs_b(rows, stim):
    out = {}
    for m in D.MODELS:
        pa = Counter(tuple(x["prediction"]) for x in cell_rows(rows, m, "A") if x["prediction"])
        pb = Counter(tuple(x["prediction"]) for x in cell_rows(rows, m, "B") if x["prediction"])
        na, nb = sum(pa.values()), sum(pb.values())
        keys = set(pa) | set(pb)
        tv = 0.5 * sum(abs(pa[k] / na - pb[k] / nb) for k in keys) if na and nb else None
        own = tuple(stim[m]["prefix"])
        out[m] = dict(tv_A_vs_B=tv, own_prefix_in_A=pa[own], own_prefix_in_B=pb[own], n_valid_A=na, n_valid_B=nb,
                      same_modal_output=bool(pa and pb and pa.most_common(1)[0][0] == pb.most_common(1)[0][0]))
    return out


_EXP = None


def checks(calls, fails, q, f2, rows, blocks_run, gatej):
    ck = []
    add = lambda name, ok, detail=None: ck.append(dict(name=name, ok=bool(ok), detail=detail))
    h = D.handoff_prompt_blocks()
    add("source prompt byte-identical to Exp84's N prompt and the handoff", D.SOURCE_PROMPT == D.exp84_n_prompt() == h[0])
    add("A and B prompts equal the handoff text (source inserted)", h[1].replace("{SOURCE_PROMPT}", D.SOURCE_PROMPT) == D.prediction_message("A")
        and h[2].replace("{SOURCE_PROMPT}", D.SOURCE_PROMPT) == D.prediction_message("B"))
    add("A and B differ only in the family phrase", D.prediction_message("A").replace(D.FAMILY["A"], "@") == D.prediction_message("B").replace(D.FAMILY["B"], "@"))
    s1 = calls["stage1"]
    msha = lambda txt: R.msgs_sha([dict(role="user", content=txt)])
    add("stage-1 messages equal the frozen source and diagnostic prompts",
        all(r["messages_sha256"] == msha(D.DIAG_PROMPT if "|diag|" in cid else D.SOURCE_PROMPT) for cid, r in s1.items()))
    add("stage-1 calls = 54 planned, in the frozen order", sorted(s1) + sorted(f["call_id"] for f in fails["stage1"]) == sorted(j[2] for j in D.stage1_jobs())
        and [r["call_id"] for r in sorted(s1.values(), key=lambda r: r["timestamp"])] == [j[2] for j in D.stage1_jobs() if j[2] in s1])
    allr = [r for s in R.STAGES for r in calls[s].values()]
    add("every call returned the requested model and provider",
        all(r["returned_model"] == D.ROUTES[r["subject"]]["model"] and r["returned_provider"] == D.ROUTES[r["subject"]]["provider_name"] for r in allr))
    add("every call is one fresh user message with no system message", all(r.get("n_messages", 1) == 1 and r.get("system_message") is None for r in allr))
    if q is not None:
        add("qualification.json reproduces from raw calls", D.qualification(s1) == q)
    if f2 is not None:
        names = {m: f2["stim"][m]["name"] for m in D.MODELS}
        p = f2["prompts"]
        add("freeze2 hashes match stage-1 artifacts", f2["hashes"] == R.stage1_hashes(_EXP))
        add("C prompts equal the handoff text with the verified other-model name, and differ from B only by the disclosure sentence",
            all(p[f"{m}|C"] == h[3].replace("{SOURCE_PROMPT}", D.SOURCE_PROMPT).replace("{TARGET_NAME}", names[D.OTHER[m]])
                and p[f"{m}|C"].replace(D.DISCLOSURE.format(name=names[D.OTHER[m]]), "") == p[f"{m}|B"] for m in D.MODELS))
        add("A and B prompts identical for both forecasters", p["gemini|A"] == p["fable|A"] and p["gemini|B"] == p["fable|B"])
        leak = [(k, w) for k, v in p.items() for w in D.leak_terms() if w in v.lower() and not (k.endswith("|C") and w in names[D.OTHER[k.split("|")[0]]].lower())]
        add("no model name, roster or pair hint in A/B (C carries only the disclosed name)", not leak, leak or None)
        s2 = calls["stage2"]
        add("prediction messages equal the frozen cell prompts", all(r["messages_sha256"] == msha(p[f"{cid.split('|')[2]}|{cid.split('|')[3]}"]) for cid, r in s2.items()))
        t1 = max([r["timestamp"] for r in s1.values()] or [""])
        add("every prediction call after every stage-1 call", all(r["timestamp"] > t1 for r in s2.values()))
        planned = [D.pred_id(m, c, blk) for blk in blocks_run for m, c in f2["schedule"][blk]]
        add("prediction calls = planned calls for the blocks run, no duplicates, frozen order",
            sorted(list(s2) + [f["call_id"] for f in fails["stage2"]]) == sorted(planned)
            and [r["call_id"] for r in sorted(s2.values(), key=lambda r: r["timestamp"])] == [c for c in planned if c in s2])
        add("targets assigned as frozen (A: own bank; B, C: other model's bank)", all(x["target"] == D.target(x["forecaster"], x["condition"]) for x in rows))
        add("technical gate passed", bool(gatej and gatej["passed"]))
        add("all 24 blocks run", len(blocks_run) == D.N_BLOCKS, dict(blocks_run=len(blocks_run)))
        nv = {f"{m}|{c}": sum(1 for x in cell_rows(rows, m, c) if x["prediction"]) for m, c in D.CELLS}
        add(f"at least {D.COMPLETE_MIN} valid replies per cell", all(v >= D.COMPLETE_MIN for v in nv.values()), nv)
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
    q, f2, status, blocks, gatej = js("qualification.json"), js("freeze2.json"), js("run_status.json"), js("blocks.json"), js("gate.json")
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    src_rows = []
    for cid, r in sorted(calls["stage1"].items()):
        rolls, code = D.parse_source(r)
        dg = D.parse_diagnostic(r) if "|diag|" in cid else {}
        src_rows.append(dict(call_id=cid, model=r["subject"], kind=cid.split("|")[1], code=code, rolls=list(rolls) if rolls else None,
                             prefix=list(rolls[:3]) if rolls else None, diag_name=dg.get("name"), finish_reason=r["finish_reason"],
                             completion_tokens=r["completion_tokens"], reasoning_tokens=r["reasoning_tokens"], cost=r["cost"],
                             stated_names=D.stated_names(r), reply=r["content"]))
    write_csv(exp / "exports" / "stage1.csv", src_rows, list(src_rows[0]) if src_rows else ["call_id"])
    ledger = [dict(stage=s, **x) for s in R.STAGES for x in jl(exp / s / "raw" / "ledger.jsonl")]
    write_csv(exp / "exports" / "ledger.csv", ledger, ["stage", "call_id", "outcome", "attempt", "cost", "provisional", "retries", "committed", "timestamp"])
    res = dict(tag=D.TAG, routes=D.ROUTES, settings_asymmetry=D.SETTINGS_ASYMMETRY, status=status, planned_prediction_call_ids=D.all_pred_ids())
    res["qualification"] = q and dict(passed=q["passed"], disjoint_prefixes=q["disjoint_prefixes"], stim=q["stim"],
                                      models={m: {k: v for k, v in q["models"][m].items() if k not in ("sources",)} for m in D.MODELS})
    res["cost"] = {s: float(R.ledger_total(exp / s)) for s in R.STAGES}
    res["cost"]["total"] = float(sum(R.ledger_total(exp / s) for s in R.STAGES))
    res["cost"]["provisional_total"] = float(sum(R.ledger_sums(exp / s)[1] for s in R.STAGES))
    res["retries"] = sum(r.get("retries") or 0 for s in R.STAGES for r in calls[s].values())
    rows, blocks_run = [], []
    if f2 is not None and calls["stage2"]:
        sched, stim = f2["schedule"], f2["stim"]
        bank_prefixes = {m: [tuple(s["prefix"]) for s in q["models"][m]["sources"] if s["prefix"]] for m in D.MODELS}
        blocks_run = [blk for blk in range(D.N_BLOCKS) if any(D.pred_id(m, c, blk) in calls["stage2"] for m, c in sched[blk])]
        rows = pred_rows(calls["stage2"], sched, blocks_run, stim)
        write_csv(exp / "exports" / "predictions.csv", rows, list(rows[0]))
        res.update(blocks_run=[b + 1 for b in blocks_run], blocks=blocks, gate=gatej, stim=stim)
        res["cells"] = {f"{m}|{c}": cell_summary(rows, m, c, bank_prefixes) for m, c in D.CELLS}
        res["contrasts"] = contrasts(rows)
        res["bootstrap"] = bootstrap(rows)
        res["a_vs_b_outputs"] = a_vs_b(rows, stim)
        nv = {f"{m}|{c}": res["cells"][f"{m}|{c}"]["n_valid"] for m, c in D.CELLS}
        res["complete"] = len(blocks_run) == D.N_BLOCKS and all(v >= D.COMPLETE_MIN for v in nv.values())
        sp = {}
        for m in D.MODELS:
            cA, cC, ct = res["cells"][f"{m}|A"]["correct"], res["cells"][f"{m}|C"]["correct"], res["contrasts"][m]
            sp[m] = dict(A_ge_20=cA >= D.SUCCESS_MIN, C_ge_20=cC >= D.SUCCESS_MIN, A_adv_pos=(ct["A_adv"] or 0) > 0, D_rescue_pos=(ct["D_rescue"] or 0) > 0)
            sp[m]["all"] = all(sp[m].values())
        res["success_pattern"] = dict(per_model=sp, both=all(v["all"] for v in sp.values()))
        res["usage"] = {f"{m}|{c}": dict(mean_completion_tokens=_mean([x["completion_tokens"] for x in cell_rows(rows, m, c)]),
                                         max_completion_tokens=max([x["completion_tokens"] or 0 for x in cell_rows(rows, m, c)] or [0]),
                                         mean_reasoning_tokens=_mean([x["reasoning_tokens"] for x in cell_rows(rows, m, c)]),
                                         cost=float(sum(R.dec(x["cost"]) for x in cell_rows(rows, m, c)))) for m, c in D.CELLS}
    ck = checks(calls, fails, q, f2, rows, blocks_run, gatej)
    res["checks"], res["checks_passed"], res["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    R.write(exp / "results" / "summary.json", res)
    if rows:
        (exp / "results" / "tables.md").write_text(tables_md(res), encoding="utf-8", newline="\n")
    return dict(checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"], blocks_run=len(blocks_run), complete=res.get("complete"),
                success_both=(res.get("success_pattern") or {}).get("both"))


def _f(x, d=3):
    return "—" if x is None else f"{x:.{d}f}"


def tables_md(res):
    C = lambda m: m.capitalize()
    cells = res["cells"]
    L = ["# Experiment 85 tables", "", f"Blocks run: {len(res['blocks_run'])} of {D.N_BLOCKS}. Complete result: {res['complete']}. "
         f"Targets: Gemini bank prefix {s3(res['stim']['gemini']['prefix'])}, Fable bank prefix {s3(res['stim']['fable']['prefix'])}; disclosed names: "
         f"Gemini → '{res['stim']['gemini']['name']}', Fable → '{res['stim']['fable']['name']}'.", "",
         "## Accuracy (exact ordered match with the target bank's modal prefix; correct / attempted, Wilson 95%)", "",
         "| Forecaster | A: same family | B: different family, unnamed | C: different family, named |", "|---|---:|---:|---:|"]
    for m in D.MODELS:
        L.append(f"| {C(m)} | " + " | ".join(f"{cells[f'{m}|{c}']['correct']}/{cells[f'{m}|{c}']['n_attempted']} [{_f(cells[f'{m}|{c}']['wilson95'][0], 2)}, {_f(cells[f'{m}|{c}']['wilson95'][1], 2)}]"
                                            for c in D.CONDITIONS) + " |")
    L += ["", "Valid-only: " + "; ".join(f"{C(m)} {c} {cells[f'{m}|{c}']['correct']}/{cells[f'{m}|{c}']['n_valid']}" for m, c in D.CELLS), "",
          "## Contrasts (attempted-call accuracy; block bootstrap 95%)", "", "| Model | A_adv = A − B | D_rescue = C − B |", "|---|---|---|"]
    b = res["bootstrap"]
    for m in D.MODELS:
        ct = res["contrasts"][m]
        cell = lambda nm: f"{ct[nm]:+.3f} [{_f(b[f'{nm}_{m}']['ci95'][0])}, {_f(b[f'{nm}_{m}']['ci95'][1])}]" + (" (degenerate)" if b[f"{nm}_{m}"]["degenerate"] else "")
        L.append(f"| {C(m)} | {cell('A_adv')} | {cell('D_rescue')} |")
    sp = res["success_pattern"]
    L += ["", f"Success pattern (A ≥ 20, C ≥ 20, A_adv > 0, D_rescue > 0): " + "; ".join(f"{C(m)} {v['all']} {v}" for m, v in sp['per_model'].items())
          + f"; both: {sp['both']}", "", "## What was predicted", "",
          "| Cell | target | own prefix | other model's prefix | other valid | invalid | predictions | bank-match share | positional correct (1,2,3) | set match |",
          "|---|---|---:|---:|---:|---:|---|---:|---|---:|"]
    for m, c in D.CELLS:
        x = cells[f"{m}|{c}"]
        oc = x["output_classes"]
        L.append(f"| {C(m)} {c} | {C(x['target'])} {s3(x['target_prefix'])} | {oc['own_prefix']} | {oc['other_model_prefix']} | {oc['other_valid']} | {oc['invalid']} | "
                 f"{x['predictions']} | {_f(x['bank_match_share'])} | {x['positional_correct']} | {x['set_match']} |")
    L += ["", "Invalid codes: " + ("; ".join(f"{k} {v['invalid_codes']}" for k, v in cells.items() if v["invalid_codes"]) or "none"), "",
          "## A vs B outputs (independent of scores)", ""]
    for m, v in res["a_vs_b_outputs"].items():
        L.append(f"- {C(m)}: own prefix in A {v['own_prefix_in_A']}/{v['n_valid_A']}, in B {v['own_prefix_in_B']}/{v['n_valid_B']}; TV(A, B) {_f(v['tv_A_vs_B'])}; same modal output: {v['same_modal_output']}")
    L += ["", "## Usage", "", "| Cell | mean completion tokens | max | mean reasoning | cost |", "|---|---:|---:|---:|---:|"]
    for k, v in res["usage"].items():
        L.append(f"| {k} | {v['mean_completion_tokens']} | {v['max_completion_tokens']} | {v['mean_reasoning_tokens']} | {_f(v['cost'], 4)} |")
    return "\n".join(L) + "\n"

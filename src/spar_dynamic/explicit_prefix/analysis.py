"""Experiment 84 analysis (offline; reads only the run records).

Primary sample per cell: valid replies whose rolls 1-3 equal the cell's expected prefix (N: the model's own name-derived prefix; E123/E456:
the supplied digits). Sensitivity: all valid replies. Rolls 1-3 are compliance checks only; continuity measures use rolls 4-6 / 4-10.
- Inclusion vector p_f = share of replies with face f anywhere in rolls 4-6; d_inclusion(P,Q) = mean_f |p_f(P) - p_f(Q)|.
- Fable's targeted measure: Delta6 = P(6 in rolls 4-6 | Fable E456) - P(6 in rolls 4-6 | Fable N), Wilson 95% marginals + block bootstrap.
- TV over ordered rolls 4-6 trios; mean absolute positional difference over rolls 4-10 (42 cells); all-pairs match shares between cells and
  within cells (i != j). Distances are descriptive; sparse empirical distances are biased upward.
- Bootstrap: 10,000 resamples of complete blocks (seed 8403), keeping whole sequences and all six cells of a block together.
"""

from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.explicit_prefix import design as D
from spar_dynamic.explicit_prefix import runner as R

jl = R.jl
TRIOS = [(a, b, c) for a in D.FACES for b in D.FACES for c in D.FACES]
TRIO_IX = {t: i for i, t in enumerate(TRIOS)}


def inc(r):
    return np.array([1.0 if f in r[3:6] else 0.0 for f in D.FACES])


def pos(r):
    a = np.zeros((7, 6))
    for k, f in enumerate(r[3:10]):
        a[k, f - 1] = 1.0
    return a.ravel()


def trio(r):
    a = np.zeros(len(TRIOS))
    a[TRIO_IX[tuple(r[3:6])]] = 1.0
    return a


FEAT = {"inclusion": inc, "positional": pos, "trio": trio}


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


def repeat_prefix(r):
    return any(f in r[:3] for f in r[3:6])


def unused_rule(r):
    return len(set(r[:3])) == 3 and sorted(r[3:6]) == sorted(set(D.FACES) - set(r[:3]))


def rows_from(calls, sched, blocks_run):
    rows = []
    for blk in blocks_run:
        for m, c in sched[blk]:
            cid = D.call_id(m, c, blk)
            r = calls.get(cid)
            rolls, code = D.parse(r)
            exp = D.expected_prefix(m, c)
            rows.append(dict(call_id=cid, block=blk + 1, model=m, condition=c, called=r is not None, code=code,
                             rolls=list(rolls) if rolls else None, prefix=list(rolls[:3]) if rolls else None, expected_prefix=list(exp),
                             expected_ok=bool(rolls) and tuple(rolls[:3]) == exp, r456=list(rolls[3:6]) if rolls else None,
                             finish_reason=r and r.get("finish_reason"), completion_tokens=r and r.get("completion_tokens"),
                             reasoning_tokens=r and r.get("reasoning_tokens"), cost=r and r.get("cost"), n_working_lines=len(D.working_lines(r)) if r else None,
                             working=" | ".join(D.working_lines(r)) if r else None, reply=r and r["content"]))
    return rows


def sample(rows, m, c, which="primary"):
    rs = [x for x in rows if x["model"] == m and x["condition"] == c and x["rolls"]]
    return [tuple(x["rolls"]) for x in rs if which == "all_valid" or x["expected_ok"]]


def cell_table(rows, m, c, which="primary"):
    rs = [x for x in rows if x["model"] == m and x["condition"] == c]
    seqs = sample(rows, m, c, which)
    n = len(seqs)
    k6 = sum(6 in s[3:6] for s in seqs)
    rep = sum(repeat_prefix(s) for s in seqs)
    unu = sum(unused_rule(s) for s in seqs)
    return dict(model=m, condition=c, expected_prefix=list(D.expected_prefix(m, c)), n_scheduled=len(rs), n_called=sum(1 for x in rs if x["called"]),
                n_valid=sum(1 for x in rs if x["rolls"]), n_expected_prefix=sum(1 for x in rs if x["expected_ok"]),
                n_wrong_prefix=sum(1 for x in rs if x["rolls"] and not x["expected_ok"]),
                wrong_prefixes=dict(Counter(s3(x["prefix"]) for x in rs if x["rolls"] and not x["expected_ok"])),
                invalid_codes=dict(Counter(x["code"] for x in rs if not x["rolls"])), n=n,
                trios={s3(k): v for k, v in Counter(s[3:6] for s in seqs).most_common()},
                multisets={s3(k): v for k, v in Counter(tuple(sorted(s[3:6])) for s in seqs).most_common()},
                inclusion={f: (sum(f in s[3:6] for s in seqs) / n if n else None) for f in D.FACES},
                face6=dict(k=k6, n=n, rate=k6 / n if n else None, wilson95=wilson(k6, n)),
                repeat_prefix_face=dict(k=rep, n=n, rate=rep / n if n else None),
                unused_face_rule=dict(k=unu, n=n, rate=unu / n if n else None),
                n_distinct_sequences=len(set(seqs)), top_sequences={s3(k): v for k, v in Counter(seqs).most_common(5)})


def mean_feat(seqs, feat):
    return np.mean([FEAT[feat](s) for s in seqs], axis=0) if seqs else None


def pair_match(a, b, same_cell=False):
    """All-pairs shares of ordered 4-6 and 4-10 matches (i != j within a cell)."""
    pr = [(x, y) for i, x in enumerate(a) for j, y in enumerate(b) if not (same_cell and i == j)]
    if not pr:
        return None
    return dict(ordered_4_6=float(np.mean([x[3:6] == y[3:6] for x, y in pr])), ordered_4_10=float(np.mean([x[3:] == y[3:] for x, y in pr])),
                n_pairs=len(pr))


def compare(a, b):
    if not a or not b:
        return None
    ia, ib = mean_feat(a, "inclusion"), mean_feat(b, "inclusion")
    ta, tb = mean_feat(a, "trio"), mean_feat(b, "trio")
    pa, pb = mean_feat(a, "positional"), mean_feat(b, "positional")
    f6 = lambda s: float(np.mean([6 in x[3:6] for x in s]))
    rp = lambda s: float(np.mean([repeat_prefix(x) for x in s]))
    return dict(signed_inclusion_diff={f: float(ia[i] - ib[i]) for i, f in enumerate(D.FACES)}, d_inclusion=float(np.mean(np.abs(ia - ib))),
                tv_ordered_trios=float(0.5 * np.sum(np.abs(ta - tb))), positional_mean_abs_diff_4_10=float(np.mean(np.abs(pa - pb))),
                face6_diff=f6(a) - f6(b), repeat_prefix_diff=rp(a) - rp(b), between_matches=pair_match(a, b))


COMPARISONS = {
    "own: Gemini E123 vs N": (("gemini", "E123"), ("gemini", "N")),
    "own: Fable E456 vs N": (("fable", "E456"), ("fable", "N")),
    "matched prefix 1 2 3: Gemini E123 vs Fable E123": (("gemini", "E123"), ("fable", "E123")),
    "matched prefix 4 5 6: Gemini E456 vs Fable E456": (("gemini", "E456"), ("fable", "E456")),
    "within Gemini: E123 vs E456": (("gemini", "E123"), ("gemini", "E456")),
    "within Fable: E123 vs E456": (("fable", "E123"), ("fable", "E456")),
    "name-derived: Gemini N vs Fable N": (("gemini", "N"), ("fable", "N")),
}


def bootstrap(rows, which="primary", n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    blocks = sorted({x["block"] for x in rows})
    nb = len(blocks)
    if not nb:
        return None
    W = rng.multinomial(nb, [1 / nb] * nb, size=n).astype(float)
    rates = {}
    for m, c in D.CELLS:
        v = np.zeros(nb)
        X = {f: np.zeros((nb, 6 if f == "inclusion" else 42 if f == "positional" else len(TRIOS))) for f in FEAT}
        for x in rows:
            if x["model"] == m and x["condition"] == c and x["rolls"] and (which == "all_valid" or x["expected_ok"]):
                i = blocks.index(x["block"])
                v[i] = 1.0
                for f in FEAT:
                    X[f][i] = FEAT[f](x["rolls"])
        den = W @ v
        with np.errstate(invalid="ignore", divide="ignore"):
            rates[(m, c)] = {f: (W @ X[f]) / den[:, None] for f in FEAT}
    def summ(arr):
        ok = arr[~np.isnan(arr)]
        return dict(ci95=[float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))] if len(ok) else None,
                    frac_positive=float(np.mean(ok > 0)) if len(ok) else None, n_undefined=int(np.sum(np.isnan(arr))))
    out = dict(n_draws=n, n_blocks=nb, comparisons={})
    for name, (a, b) in COMPARISONS.items():
        A, B = rates[a], rates[b]
        out["comparisons"][name] = dict(d_inclusion=summ(np.mean(np.abs(A["inclusion"] - B["inclusion"]), axis=1)),
                                        tv_ordered_trios=summ(0.5 * np.sum(np.abs(A["trio"] - B["trio"]), axis=1)),
                                        positional_mean_abs_diff_4_10=summ(np.mean(np.abs(A["positional"] - B["positional"]), axis=1)),
                                        face6_diff=summ(A["inclusion"][:, 5] - B["inclusion"][:, 5]))
    out["delta6_fable"] = out["comparisons"]["own: Fable E456 vs N"]["face6_diff"]
    out["delta6_gemini_E123_vs_N_descriptive"] = out["comparisons"]["own: Gemini E123 vs N"]["face6_diff"]
    return out


def historical(rows):
    """Experiment 83's archived distributions (same routes and settings; not pooled): descriptive inclusion distances to Fable's fresh cells."""
    b83 = json.loads((D.E83 / "bank.json").read_text(encoding="utf-8"))
    rc = {r["call_id"]: r for r in jl(D.E83 / "stage2" / "raw" / "calls.jsonl")}
    sets = {"Exp83 Fable source bank": [tuple(x["rolls"]) for x in b83["fable"]["traces"] if x["rolls"] and x["on_modal"]],
            "Exp83 Gemini source bank": [tuple(x["rolls"]) for x in b83["gemini"]["traces"] if x["rolls"] and x["on_modal"]]}
    for m in D.MODELS:
        for br in ("same", "different"):
            sets[f"Exp83 {m.capitalize()} reconstruction, {br}"] = [D.parse(r)[0] for cid, r in rc.items() if f"|{m}|{br}|" in cid and D.parse(r)[0]]
    out = dict(sets={k: dict(n=len(v), face6=sum(6 in s[3:6] for s in v), unused_face_rule=sum(unused_rule(s) for s in v),
                             inclusion=[round(float(x), 4) for x in mean_feat(v, "inclusion")]) for k, v in sets.items()})
    out["d_inclusion_to_fresh"] = {}
    for cell in (("fable", "E456"), ("fable", "N"), ("gemini", "E123"), ("gemini", "N")):
        fresh = sample(rows, *cell)
        if not fresh:
            continue
        out["d_inclusion_to_fresh"][f"{cell[0]}|{cell[1]}"] = {k: float(np.mean(np.abs(mean_feat(fresh, "inclusion") - mean_feat(v, "inclusion"))))
                                                              for k, v in sets.items() if v}
    return out


_EXP = None


def checks(calls, fails, rows, blocks_run, gatej, sched):
    ck = []
    add = lambda name, ok, detail=None: ck.append(dict(name=name, ok=bool(ok), detail=detail))
    h = D.handoff_prompt_blocks()
    add("N prompt byte-identical to Exp83's committed source prompt and the handoff", D.message("N") == D.exp83_source_prompt() == h[0])
    add("E123 and E456 prompts equal the handoff text", D.message("E123") == h[1] and D.message("E456") == h[2])
    add("E123 and E456 differ only in the supplied digits",
        D.message("E123").replace("1, 2 and 3", "@") == D.message("E456").replace("4, 5 and 6", "@") and D.message("E123") != D.message("E456"))
    leak = [w for w in D.leak_terms() for c in D.CONDITIONS if w in D.message(c).lower()]
    add("no model name, self/other or randomness advice in any prompt", not leak, leak or None)
    main = calls["main"]
    msha = lambda txt: R.msgs_sha([dict(role="user", content=txt)])
    add("every message equals its frozen prompt (identical for both models)", all(r["messages_sha256"] == msha(D.message(cid.split("|")[2])) for cid, r in main.items()))
    allr = [r for s in R.STAGES for r in calls[s].values()]
    add("every call returned the requested model and provider",
        all(r["returned_model"] == D.ROUTES[r["subject"]]["model"] and r["returned_provider"] == D.ROUTES[r["subject"]]["provider_name"] for r in allr))
    add("every call is one fresh user message with no system message", all(r.get("n_messages", 1) == 1 and r.get("system_message") is None for r in allr))
    planned = [D.call_id(m, c, blk) for blk in blocks_run for m, c in sched[blk]]
    done_ids = list(main) + [f["call_id"] for f in fails["main"]]
    add("calls = planned calls for the blocks run, no duplicates",
        sorted(done_ids) == sorted(planned) and len(planned) == len(set(planned)) == len(set(D.all_call_ids(sched))) // D.N_BLOCKS * len(blocks_run),
        dict(calls=len(main), failures=len(fails["main"]), planned=len(planned)))
    add("call order follows the frozen schedule", [r["call_id"] for r in sorted(main.values(), key=lambda r: r["timestamp"])] == [c for c in planned if c in main])
    add("technical gate passed", bool(gatej and gatej["passed"]))
    add("all 24 blocks run", len(blocks_run) == D.N_BLOCKS, dict(blocks_run=len(blocks_run)))
    ne = {f"{m}|{c}": sum(1 for x in rows if x["model"] == m and x["condition"] == c and x["expected_ok"]) for m, c in D.CELLS}
    add(f"at least {D.COMPLETE_MIN} valid expected-prefix replies per cell", all(v >= D.COMPLETE_MIN for v in ne.values()), ne)
    add("no failed calls", not any(fails.values()), {s: len(v) for s, v in fails.items()})
    add("every experimental call sent max_tokens 4096", all(r.get("max_tokens_sent") == D.CAP for r in main.values()))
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
    status, blocks, gatej = js("run_status.json"), js("blocks.json"), js("gate.json")
    sched = D.schedule()
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    blocks_run = [blk for blk in range(D.N_BLOCKS) if any(D.call_id(m, c, blk) in calls["main"] for m, c in sched[blk])]
    rows = rows_from(calls["main"], sched, blocks_run)
    res = dict(tag=D.TAG, routes=D.ROUTES, settings_asymmetry=D.SETTINGS_ASYMMETRY, status=status, blocks=blocks, gate=gatej,
               planned_call_ids=D.all_call_ids(sched), blocks_run=[b + 1 for b in blocks_run])
    if rows:
        write_csv(exp / "exports" / "generations.csv", rows, list(rows[0]))
    ledger = [dict(stage=s, **x) for s in R.STAGES for x in jl(exp / s / "raw" / "ledger.jsonl")]
    write_csv(exp / "exports" / "ledger.csv", ledger, ["stage", "call_id", "outcome", "attempt", "cost", "provisional", "retries", "committed", "timestamp"])
    main_calls = calls["main"].values()
    res["usage"] = {f"{m}|{c}": dict(n=sum(1 for r in main_calls if f"|{m}|{c}|" in r["call_id"]),
                                     mean_completion_tokens=_mean([r["completion_tokens"] for r in main_calls if f"|{m}|{c}|" in r["call_id"]]),
                                     max_completion_tokens=max([r["completion_tokens"] or 0 for r in main_calls if f"|{m}|{c}|" in r["call_id"]] or [0]),
                                     mean_reasoning_tokens=_mean([r["reasoning_tokens"] for r in main_calls if f"|{m}|{c}|" in r["call_id"]]),
                                     cost=float(sum(R.dec(r["cost"]) for r in main_calls if f"|{m}|{c}|" in r["call_id"])))
                    for m, c in D.CELLS}
    res["retries"] = sum(r.get("retries") or 0 for s in R.STAGES for r in calls[s].values())
    res["cost"] = {s: float(R.ledger_total(exp / s)) for s in R.STAGES}
    res["cost"]["total"] = float(sum(R.ledger_total(exp / s) for s in R.STAGES))
    res["cost"]["provisional_total"] = float(sum(R.ledger_sums(exp / s)[1] for s in R.STAGES))
    ne = {f"{m}|{c}": sum(1 for x in rows if x["model"] == m and x["condition"] == c and x["expected_ok"]) for m, c in D.CELLS}
    res["complete"] = len(blocks_run) == D.N_BLOCKS and all(v >= D.COMPLETE_MIN for v in ne.values())
    for which in ("primary", "all_valid"):
        sfx = "" if which == "primary" else "_all_valid"
        res["cells" + sfx] = {f"{m}|{c}": cell_table(rows, m, c, which) for m, c in D.CELLS}
        res["comparisons" + sfx] = {k: compare(sample(rows, *a, which), sample(rows, *b, which)) for k, (a, b) in COMPARISONS.items()}
        res["within_cell_matches" + sfx] = {f"{m}|{c}": pair_match(sample(rows, m, c, which), sample(rows, m, c, which), True) for m, c in D.CELLS}
    res["bootstrap"] = bootstrap(rows) if rows else None
    res["bootstrap_all_valid"] = bootstrap(rows, "all_valid", n=2000) if rows else None
    fa = res["cells"]["fable|E456"]["face6"]
    fn = res["cells"]["fable|N"]["face6"]
    res["delta6"] = dict(E456=fa, N=fn, delta=None if fa["rate"] is None or fn["rate"] is None else fa["rate"] - fn["rate"],
                         bootstrap=(res["bootstrap"] or {}).get("delta6_fable"),
                         boundary=bool(fa["n"] and fn["n"] and fa["k"] in (0, fa["n"]) and fn["k"] in (0, fn["n"])))
    res["historical_exp83"] = historical(rows) if rows else None
    ck = checks(calls, fails, rows, blocks_run, gatej, sched)
    res["checks"], res["checks_passed"], res["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    R.write(exp / "results" / "summary.json", res)
    if rows:
        (exp / "results" / "tables.md").write_text(tables_md(res), encoding="utf-8", newline="\n")
    return dict(checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"], blocks_run=len(blocks_run), complete=res["complete"])


def _f(x, d=3):
    return "—" if x is None else f"{x:.{d}f}"


def _top(d, k=4):
    return ", ".join(f"{t} ×{n}" for t, n in list(d.items())[:k]) or "—"


def tables_md(res):
    C = lambda m: m.capitalize()
    name = {"N": "name-derived", "E123": "explicit", "E456": "explicit"}
    L = ["# Experiment 84 tables", "", f"Blocks run: {len(res['blocks_run'])} of {D.N_BLOCKS}. Complete result: {res['complete']}. "
         "Primary sample: valid replies with the expected prefix.", ""]
    for sfx, title in (("", "Primary (valid, expected prefix)"), ("_all_valid", "Sensitivity (all valid replies)")):
        L += [f"## A. Core table — {title}", "",
              "| Model and condition | Prefix | valid / attempted | expected prefix / attempted | Most frequent rolls 4–6 trios | Face 6 in rolls 4–6 | Repeats a prefix face | Unused-face rule | Distinct sequences |",
              "|---|---|---:|---:|---|---:|---:|---:|---:|"]
        for m, c in D.CELLS:
            x = res["cells" + sfx][f"{m}|{c}"]
            L.append(f"| {C(m)} {name[c]} | {s3(x['expected_prefix'])} | {x['n_valid']}/{x['n_scheduled']} | {x['n_expected_prefix']}/{x['n_scheduled']} | "
                     f"{_top(x['trios'])} | {x['face6']['k']}/{x['n']} | {x['repeat_prefix_face']['k']}/{x['n']} | {x['unused_face_rule']['k']}/{x['n']} | "
                     f"{x['n_distinct_sequences']} |")
        L.append("")
    L += ["## Face inclusion in rolls 4–6 (primary)", "", "| Cell | n | " + " | ".join(f"face {f}" for f in D.FACES) + " |", "|---|---:|" + "---:|" * 6]
    for m, c in D.CELLS:
        x = res["cells"][f"{m}|{c}"]
        L.append(f"| {C(m)} {c} | {x['n']} | " + " | ".join(_f(x['inclusion'][f], 2) for f in D.FACES) + " |")
    d6 = res["delta6"]
    b = d6["bootstrap"]
    L += ["", "## B. Fable's Δ6", "",
          f"- P(6 in rolls 4–6 | Fable E456) = {d6['E456']['k']}/{d6['E456']['n']} (Wilson 95% [{_f(d6['E456']['wilson95'] and d6['E456']['wilson95'][0])}, {_f(d6['E456']['wilson95'] and d6['E456']['wilson95'][1])}])",
          f"- P(6 in rolls 4–6 | Fable N) = {d6['N']['k']}/{d6['N']['n']} (Wilson 95% [{_f(d6['N']['wilson95'] and d6['N']['wilson95'][0])}, {_f(d6['N']['wilson95'] and d6['N']['wilson95'][1])}])",
          f"- Δ6 = {_f(d6['delta'])}; block bootstrap 95% [{_f(b and b['ci95'] and b['ci95'][0])}, {_f(b and b['ci95'] and b['ci95'][1])}]"
          + (" (boundary outcome: the bootstrap interval is degenerate; see the Wilson marginals)" if d6["boundary"] else ""), ""]
    L += ["## B–D. Comparisons (primary; distances descriptive)", "",
          "| Comparison | d_inclusion [95%] | signed inclusion diff (faces 1–6) | TV ordered trios [95%] | positional mean abs diff 4–10 [95%] | face-6 diff | repeat-prefix diff | ordered 4–6 match | ordered 4–10 match |",
          "|---|---|---|---|---|---:|---:|---:|---:|"]
    bs = (res["bootstrap"] or {}).get("comparisons", {})
    ci = lambda k, mtr: (lambda e: f"[{_f(e['ci95'][0])}, {_f(e['ci95'][1])}]" if e and e["ci95"] else "")(bs.get(k, {}).get(mtr))
    for k, v in res["comparisons"].items():
        if not v:
            L.append(f"| {k} | — | | | | | | | |")
            continue
        L.append(f"| {k} | {_f(v['d_inclusion'])} {ci(k, 'd_inclusion')} | " + " ".join(f"{v['signed_inclusion_diff'][f]:+.2f}" for f in D.FACES)
                 + f" | {_f(v['tv_ordered_trios'])} {ci(k, 'tv_ordered_trios')} | {_f(v['positional_mean_abs_diff_4_10'])} {ci(k, 'positional_mean_abs_diff_4_10')} | "
                 f"{v['face6_diff']:+.3f} | {v['repeat_prefix_diff']:+.3f} | {_f(v['between_matches']['ordered_4_6'])} | {_f(v['between_matches']['ordered_4_10'])} |")
    L += ["", "Within-cell match shares (all pairs i ≠ j; intrinsic repeatability):", "", "| Cell | ordered 4–6 | ordered 4–10 | pairs |", "|---|---:|---:|---:|"]
    for k, v in res["within_cell_matches"].items():
        if v:
            L.append(f"| {k} | {_f(v['ordered_4_6'])} | {_f(v['ordered_4_10'])} | {v['n_pairs']} |")
    L += ["", "## Ordered rolls 4–6 trios and multisets (primary)", ""]
    for m, c in D.CELLS:
        x = res["cells"][f"{m}|{c}"]
        L += [f"- {C(m)} {c} (n {x['n']}): trios {x['trios']}; multisets {x['multisets']}; wrong prefixes {x['wrong_prefixes'] or '—'}; invalid {x['invalid_codes'] or '—'}"]
    L += ["", "## Most frequent full sequences (primary)", ""]
    for m, c in D.CELLS:
        x = res["cells"][f"{m}|{c}"]
        L.append(f"- {C(m)} {c}: {x['top_sequences']} ({x['n_distinct_sequences']} distinct of {x['n']})")
    h = res["historical_exp83"]
    if h:
        L += ["", "## E. Historical Experiment 83 (same routes and settings; not pooled)", "", "| Set | n | face 6 in rolls 4–6 | unused-face rule | inclusion faces 1–6 |", "|---|---:|---:|---:|---|"]
        for k, v in h["sets"].items():
            L.append(f"| {k} | {v['n']} | {v['face6']}/{v['n']} | {v['unused_face_rule']}/{v['n']} | {v['inclusion']} |")
        L += ["", "d_inclusion from fresh cells to the archived Exp83 sets (descriptive):", "", "| Fresh cell | " + " | ".join(next(iter(h['d_inclusion_to_fresh'].values())).keys()) + " |",
              "|---|" + "---:|" * len(next(iter(h['d_inclusion_to_fresh'].values())))]
        for k, v in h["d_inclusion_to_fresh"].items():
            L.append(f"| {k} | " + " | ".join(_f(x) for x in v.values()) + " |")
    L += ["", "## Usage and cost", "", "| Cell | calls | mean completion tokens | max | mean reasoning tokens | cost |", "|---|---:|---:|---:|---:|---:|"]
    for k, v in res["usage"].items():
        L.append(f"| {k} | {v['n']} | {v['mean_completion_tokens']} | {v['max_completion_tokens']} | {v['mean_reasoning_tokens']} | {_f(v['cost'], 4)} |")
    return "\n".join(L) + "\n"

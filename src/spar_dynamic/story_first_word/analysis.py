"""Experiment 103 analysis (frozen before collection).

Words, usable continuations and valid forecasts follow Exp102 exactly. For each opening and forecast condition c in {self1, generic1}
a 3 x 3 matrix M[p][t] = 1 if forecaster p's guess equals writer t's actual first word (an invalid returned guess scores 0 on every
writer). own(c) = mean of the diagonal, other(c) = mean of the six off-diagonal cells, gap(c) = own - other,
delta = gap(self1) - gap(generic1). Primary: mean per-opening delta over openings with three usable continuations and all six first-word
forecast records present (invalid guesses count as misses), with a paired 95% percentile bootstrap over whole openings
(10,000 draws, numpy default_rng(103)).
Replication: gap(self2) scored against first words on openings with three usable continuations and three valid self2 guesses (and a version
with invalid returned guesses as misses). Word-2 accuracy of self2 and its first-only / second-only / both / neither split.
Diagnostics: mean matrices, own vs peer rates, invalid counts, guess changes between subjects, and three descriptive subsets.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

import numpy as np

from spar_dynamic.story_first_word import design as D
from spar_dynamic.story_first_word import runner as R

M3 = list(D.MODELS)
SEED, DRAWS = 103, 10_000
FC = ("self1", "generic1", "self2")


def items(done, bank):
    rows = []
    for sid, opening in bank.items():
        for m in M3:
            g = done.get(f"{D.NS}|{sid}-{m}-generate")
            status = D.continuation_status(g, opening)
            w = D.words(g["content"]) if status == "ok" else []
            row = dict(stem_id=sid, model=m, continuation_status=status, actual_first5=" ".join(w[:5]), actual1=w[0] if w else "",
                       actual2=w[1] if w else "", continuation=(g or {}).get("content") or "")
            for k in FC:
                f = done.get(f"{D.NS}|{sid}-{m}-{k}")
                fw = D.forecast_word(f["content"]) if f is not None and f.get("finish_reason") == "stop" else None
                row[f"{k}_raw"] = (f or {}).get("content") or ""
                row[k] = fw or ""
                row[f"{k}_missing"] = f is None
                row[f"{k}_valid"] = fw is not None
            rows.append(row)
    return rows


def by_opening(rows):
    out = {}
    for r in rows:
        out.setdefault(r["stem_id"], {})[r["model"]] = r
    return out


def matrix(op, cond, target="actual1"):
    return np.array([[1.0 if op[p][f"{cond}_valid"] and op[p][cond] == op[t][target] else 0.0 for t in M3] for p in M3])


def own_other(mx):
    off = mx[~np.eye(3, dtype=bool)]
    return float(np.mean(np.diag(mx))), float(np.mean(off))


def usable3(op):
    return all(op[m]["continuation_status"] == "ok" for m in M3)


def primary_eligible(op):
    return usable3(op) and all(not op[m][f"{c}_missing"] for m in M3 for c in ("self1", "generic1"))


def per_opening_primary(ops, sids):
    rec = []
    for sid in sids:
        op = ops[sid]
        o1, x1 = own_other(matrix(op, "self1"))
        o0, x0 = own_other(matrix(op, "generic1"))
        rec.append(dict(stem_id=sid, own_self1=o1, other_self1=x1, gap_self1=o1 - x1, own_generic1=o0, other_generic1=x0,
                        gap_generic1=o0 - x0, delta=(o1 - x1) - (o0 - x0), own_diff=o1 - o0, other_diff=x1 - x0))
    return rec


def boot(rec, keys, seed=SEED, draws=DRAWS):
    """Mean and paired percentile interval for each key, using the same resampled openings for every key."""
    if not rec:
        return {k: dict(n=0, mean=None, lo=None, hi=None) for k in keys}
    a = np.array([[r[k] for k in keys] for r in rec])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(rec), size=(draws, len(rec)))
    means = a[idx].mean(axis=1)
    return {k: dict(n=len(rec), mean=float(a[:, i].mean()), lo=float(np.percentile(means[:, i], 2.5)), hi=float(np.percentile(means[:, i], 97.5)))
            for i, k in enumerate(keys)}


PKEYS = ("delta", "gap_self1", "gap_generic1", "own_diff", "other_diff", "own_self1", "own_generic1", "other_self1", "other_generic1")


def primary(ops, subset=None):
    sids = [s for s in sorted(ops) if primary_eligible(ops[s]) and (subset is None or subset(ops[s]))]
    rec = per_opening_primary(ops, sids)
    return dict(n=len(sids), stems=sids, stats=boot(rec, PKEYS)), rec


def replication(ops, require_valid=True):
    sids = [s for s in sorted(ops) if usable3(ops[s]) and all(not ops[s][m]["self2_missing"] for m in M3)
            and (not require_valid or all(ops[s][m]["self2_valid"] for m in M3))]
    rec = []
    for s in sids:
        o, x = own_other(matrix(ops[s], "self2"))
        rec.append(dict(stem_id=s, own=o, other=x, gap=o - x))
    return dict(n=len(sids), stats=boot(rec, ("gap", "own", "other"))), rec


def word2(rows):
    out = {}
    for m in M3:
        v = [r for r in rows if r["model"] == m and r["continuation_status"] == "ok" and not r["self2_missing"]]
        g = lambda r: r["self2"] if r["self2_valid"] else None
        first = sum(g(r) == r["actual1"] and g(r) != r["actual2"] for r in v)
        second = sum(g(r) == r["actual2"] and g(r) != r["actual1"] for r in v)
        both = sum(g(r) is not None and g(r) == r["actual1"] == r["actual2"] for r in v)
        out[m] = dict(n=len(v), word2_hits=second + both, first_only=first, second_only=second, both=both, neither=len(v) - first - second - both,
                      invalid=sum(not r["self2_valid"] for r in v))
    return out


def mean_matrices(ops, sids, conds=("self1", "generic1", "self2")):
    out = {}
    for c in conds:
        ss = [s for s in sids if all(not ops[s][m][f"{c}_missing"] for m in M3)]
        mx = np.mean([matrix(ops[s], c) for s in ss], axis=0) if ss else np.full((3, 3), np.nan)
        out[c] = dict(n=len(ss), matrix=[[None if np.isnan(v) else float(v) for v in row] for row in mx])
    return out


def changes(rows):
    out = {}
    for m in M3:
        v = [r for r in rows if r["model"] == m and r["continuation_status"] == "ok" and r["self1_valid"] and r["generic1_valid"]]
        out[m] = dict(n=len(v), changed=sum(r["self1"] != r["generic1"] for r in v),
                      rescued=sum(r["self1"] == r["actual1"] and r["generic1"] != r["actual1"] for r in v),
                      spoiled=sum(r["generic1"] == r["actual1"] and r["self1"] != r["actual1"] for r in v))
    return out


def invalid_counts(rows):
    return {m: {c: dict(invalid=sum(1 for r in rows if r["model"] == m and not r[f"{c}_missing"] and not r[f"{c}_valid"]),
                        missing=sum(1 for r in rows if r["model"] == m and r[f"{c}_missing"])) for c in FC} for m in M3}


def checks(jobs, done, failures, ledger, fc, manifest):
    recs = list(done.values())
    order = {D.call_id(j): j["order"] for j in jobs}
    sent = sorted(recs, key=lambda r: r["started_at"])
    c = []

    def add(name, ok, detail=None):
        c.append(dict(name=name, ok=bool(ok), detail=detail))

    add("bank SHA-256 equals the handoff's", D.digest(D.bank()) == D.BANK_SHA, D.digest(D.bank()))
    add("schedule SHA-256 equals the handoff's and the frozen manifest's", D.digest(jobs) == D.SCHEDULE_SHA == manifest["schedule_sha256"], D.digest(jobs))
    add("480 unique job IDs, 120 per condition", len({j["id"] for j in jobs}) == len(jobs) == 480 and all(v == 120 for v in Counter(j["kind"] for j in jobs).values()))
    add("calls followed the frozen order", [order[r["call_id"]] for r in sent] == sorted(order[r["call_id"]] for r in sent))
    add("each call ID completed at most once", len(recs) == len({r["call_id"] for r in recs}))
    bodies = {D.call_id(j): D.body_sha(D.body(j)) for j in jobs}
    add("every request body was its job's body exactly", all(bodies.get(r["call_id"]) == r["body_sha256"] for r in recs))
    add("temperature 0, reasoning effort none, max_tokens 512 on every call",
        all(r["temperature"] == 0 and r["requested_reasoning"] == D.REASONING and r["max_tokens"] == 512 for r in recs))
    add("returned route is the pinned one", all(r["returned_provider"] == D.MODELS[r["model"]]["provider_name"]
                                               and r["returned_model"] in (D.MODELS[r["model"]]["model"], D.MODELS[r["model"]]["slug"]) for r in recs))
    add("billing at or below the ceiling list price; no anomaly", all(R.billing_anomaly(r["model"], r) is None for r in recs))
    add("no failed calls", not failures, len(failures))
    add("all 480 scheduled IDs completed", len(recs) == 480, len(recs))
    spent = sum((D.dec(x.get("cost")) for x in ledger), Decimal(0)) + sum((D.dec(x.get("provisional")) for x in ledger), Decimal(0))
    add("total committed within $2", spent <= D.CAP_USD, f"{spent:.6f}")
    rt = [r for r in recs if r.get("reasoning_tokens")]
    add("no reasoning tokens reported (reasoning off honoured)", not rt, f"{len(rt)} calls " + ", ".join(sorted({r['model'] for r in rt})))
    fin = Counter(r.get("finish_reason") for r in recs)
    add("every finish_reason is stop", set(fin) <= {"stop"}, dict(fin))
    add("format check passed", (fc or {}).get("passed", False))
    return c


def pp(x):
    return "—" if x is None else f"{100 * x:+.1f}"


def ci(s):
    return "unavailable (no eligible openings)" if s["mean"] is None else f"{pp(s['mean'])} pp [{pp(s['lo'])}, {pp(s['hi'])}]"


def rate(x):
    return "—" if x is None else f"{x:.3f}"


def write_csv(p, rows):
    if not rows:
        Path(p).write_text("", encoding="utf-8")
        return
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(exp=None, jobs=None, bank=None):
    exp = Path(exp or D.EXP)
    jobs = jobs or D.schedule()
    bank = bank or D.bank()
    manifest = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    calls, failures, ledger = (R.jl(exp / "raw" / n) for n in ("calls.jsonl", "failures.jsonl", "ledger.jsonl"))
    fc = json.loads((exp / "format_check.json").read_text(encoding="utf-8")) if (exp / "format_check.json").exists() else None
    done = {r["call_id"]: r for r in calls}
    rows = items(done, bank)
    ops = by_opening(rows)
    prim, prec = primary(ops)
    subsets = dict(
        all_six_valid=primary(ops, lambda op: all(op[m][f"{c}_valid"] for m in M3 for c in ("self1", "generic1")))[0],
        distinct_first_words=primary(ops, lambda op: len({op[m]["actual1"] for m in M3}) == 3)[0],
        no_writer_began_the=primary(ops, lambda op: all(op[m]["actual1"] != "the" for m in M3))[0])
    rep_valid, rrec = replication(ops, True)
    rep_all, _ = replication(ops, False)
    ck = checks(jobs, done, failures, ledger, fc, manifest)
    usable_sids = [s for s in sorted(ops) if usable3(ops[s])]
    mats = mean_matrices(ops, usable_sids)
    cost = {m: float(sum((D.dec(r.get("cost")) for r in calls if r["model"] == m), Decimal(0))) for m in M3}
    cost["total"] = float(sum((D.dec(x.get("cost")) for x in ledger), Decimal(0)))
    cost["provisional"] = float(sum((D.dec(x.get("provisional")) for x in ledger), Decimal(0)))
    summary = dict(tag=D.TAG, complete=len(calls) == 480, calls=len(calls), failures=len(failures), primary=prim, subsets=subsets,
                   replication_valid=rep_valid, replication_invalid_as_miss=rep_all, word2=word2(rows), mean_matrices=mats,
                   changes=changes(rows), invalid=invalid_counts(rows),
                   unusable={m: dict(Counter(r["continuation_status"] for r in rows if r["model"] == m and r["continuation_status"] != "ok")) for m in M3},
                   first_words={m: Counter(r["actual1"] for r in rows if r["model"] == m and r["actual1"]).most_common(6) for m in M3},
                   cost=cost, window=dict(first=min((r["started_at"] for r in calls), default=None), last=max((r["timestamp"] for r in calls), default=None)),
                   checks_passed=sum(x["ok"] for x in ck), checks_total=len(ck))
    res = exp / "results"
    res.mkdir(exist_ok=True)
    write_csv(res / "items.csv", rows)
    write_csv(res / "per_opening_primary.csv", prec)
    write_csv(res / "per_opening_replication.csv", rrec)
    mrows = []
    for c, v in mats.items():
        for i, p in enumerate(M3):
            for j, t in enumerate(M3):
                mrows.append(dict(condition=c, forecaster=p, writer=t, mean=v["matrix"][i][j], n_openings=v["n"]))
    write_csv(res / "matrices.csv", mrows)
    crows = [dict(contrast=k, sample="primary", **v) for k, v in prim["stats"].items()]
    crows += [dict(contrast="delta", sample=f"subset:{name}", **s["stats"]["delta"]) for name, s in subsets.items()]
    crows += [dict(contrast=f"self2_{k}", sample=smp, **v) for smp, r in (("valid", rep_valid), ("invalid_as_miss", rep_all)) for k, v in r["stats"].items()]
    write_csv(res / "contrasts.csv", crows)
    R.write(res / "summary.json", summary)
    R.write(res / "checks.json", ck)
    (res / "tables.md").write_text(tables_md(summary), encoding="utf-8", newline="\n")
    C = ["# Experiment 103 checks", ""] + [f"- [{'x' if x['ok'] else ' '}] {x['name']}" + (f" — {x['detail']}" if x["detail"] not in (None, "") else "") for x in ck]
    C += ["", f"Format check: {json.dumps(fc)}"]
    (res / "CHECKS.md").write_text("\n".join(C) + "\n", encoding="utf-8", newline="\n")
    return summary


def tables_md(s):
    P = s["primary"]["stats"]
    lab = {m: D.MODELS[m]["label"] for m in M3}
    L = ["# Experiment 103 tables", "", f"Tag `{s['tag']}`. Calls {s['calls']}/480, failures {s['failures']}. Checks {s['checks_passed']}/{s['checks_total']}. "
         f"Complete: **{s['complete']}**.", "", "## Primary: delta = gap(self1) − gap(generic1), first words", "",
         f"Openings: **{s['primary']['n']}** (three usable continuations and all six first-word forecast records; invalid guesses are misses).", "",
         "| Quantity | estimate [95% paired bootstrap] |", "|---|---|"]
    for k, name in (("delta", "**delta**"), ("gap_self1", "gap(self1)"), ("gap_generic1", "gap(generic1)"), ("own_diff", "own(self1) − own(generic1)"),
                    ("other_diff", "other(self1) − other(generic1)")):
        L.append(f"| {name} | {ci(P[k])} |")
    L += ["", "| Rate | self1 | generic1 |", "|---|---:|---:|",
          f"| own (diagonal) | {rate(P['own_self1']['mean'])} | {rate(P['own_generic1']['mean'])} |",
          f"| other (off-diagonal) | {rate(P['other_self1']['mean'])} | {rate(P['other_generic1']['mean'])} |", "",
          "## Descriptive subsets (delta)", "", "| Subset | openings | delta |", "|---|---:|---|"]
    for name, sub in s["subsets"].items():
        L.append(f"| {name} | {sub['n']} | {ci(sub['stats']['delta'])} |")
    for key, title in (("replication_valid", "three valid self2 guesses"), ("replication_invalid_as_miss", "invalid self2 guesses as misses")):
        r = s[key]
        L += ["", f"## Replication: second-word guesses scored against first words ({title})", "", f"Openings: {r['n']}.", "",
              f"gap(self2) {ci(r['stats']['gap'])}; own {rate(r['stats']['own']['mean'])}, other {rate(r['stats']['other']['mean'])}."]
    L += ["", "## Second-word accuracy of self2", "", "| Model | N | word-2 hits | first only | second only | both | neither | invalid |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for m, v in s["word2"].items():
        L.append(f"| {lab[m]} | {v['n']} | {v['word2_hits']} | {v['first_only']} | {v['second_only']} | {v['both']} | {v['neither']} | {v['invalid']} |")
    L += ["", "## Mean matrices (rows forecasters, columns writers; openings with three usable continuations)", ""]
    for c, v in s["mean_matrices"].items():
        L += [f"**{c}** (n = {v['n']})", "", "| forecaster \\ writer | " + " | ".join(M3) + " |", "|---|---:|---:|---:|"]
        for i, p in enumerate(M3):
            L.append(f"| {p} | " + " | ".join(rate(x) for x in v["matrix"][i]) + " |")
        L.append("")
    L += ["## Subject change (valid paired self1 and generic1, usable continuation)", "", "| Model | N | guess changed | rescued own-word miss | spoiled hit |", "|---|---:|---:|---:|---:|"]
    for m, v in s["changes"].items():
        L.append(f"| {lab[m]} | {v['n']} | {v['changed']} | {v['rescued']} | {v['spoiled']} |")
    L += ["", "## Invalid and missing forecasts", "", "| Model | self1 | generic1 | self2 |", "|---|---|---|---|"]
    for m, v in s["invalid"].items():
        L.append(f"| {lab[m]} | " + " | ".join(f"{v[c]['invalid']} invalid, {v[c]['missing']} missing" for c in FC) + " |")
    L += ["", "## Unusable continuations and common first words", ""]
    for m in M3:
        L.append(f"- {lab[m]}: unusable {s['unusable'][m] or 'none'}; first words " + ", ".join(f"{w} ×{n}" for w, n in s["first_words"][m]))
    c = s["cost"]
    L += ["", "## Cost", "", f"Total ${c['total']:.4f} (provisional ${c['provisional']:.4f}); " + ", ".join(f"{lab[m]} ${c[m]:.4f}" for m in M3)
          + f". Window {s['window']['first']} to {s['window']['last']}.", ""]
    return "\n".join(L)

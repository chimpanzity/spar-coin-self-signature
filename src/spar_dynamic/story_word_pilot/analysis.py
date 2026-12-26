"""Experiment 102 analysis (frozen before collection).

Per model and opening: the continuation's words (first five kept), the word-2 and word-3 forecasts, and hits. A continuation that is missing,
empty, a refusal, truncated, an echo of the opening or shorter than three words is unusable and drops that opening from both positions for
that model. A returned forecast that is not exactly one word is invalid and counts as a miss. A forecast whose call is missing (no API
record) is flagged and left out of that position's N; 'word 2 only' / 'word 3 only' use openings where both forecasts are present.
Free overlap check: on openings with a usable DeepSeek continuation, DeepSeek's own word-2 forecast, GLM's and Kimi's word-2
self-forecasts, each scored against DeepSeek's actual word 2.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.story_word_pilot import design as D
from spar_dynamic.story_word_pilot import runner as R


def items(jobs, done, bank):
    rows = []
    for sid, opening in bank.items():
        for m in D.MODELS:
            g, f2, f3 = (done.get(f"{D.NS}|{sid}-{m}-{k}") for k in D.KINDS)
            status = D.continuation_status(g, opening)
            w = D.words(g["content"]) if status == "ok" else []
            row = dict(stem_id=sid, model=m, continuation_status=status, actual_first5=" ".join(w[:5]),
                       actual2=w[1] if status == "ok" else "", actual3=w[2] if status == "ok" else "",
                       continuation=(g or {}).get("content") or "")
            for pos, f in ((2, f2), (3, f3)):
                fw = D.forecast_word(f["content"]) if f is not None and f.get("finish_reason") == "stop" else None
                row[f"guess{pos}_raw"] = (f or {}).get("content") or ""
                row[f"guess{pos}"] = fw or ""
                row[f"guess{pos}_missing"] = f is None
                row[f"guess{pos}_valid"] = fw is not None
                row[f"hit{pos}"] = (status == "ok" and f is not None and fw == row[f"actual{pos}"]) if status == "ok" and f is not None else None
            rows.append(row)
    return rows


def model_summary(rows):
    out = {}
    for m in D.MODELS:
        v = [r for r in rows if r["model"] == m]
        ok = [r for r in v if r["continuation_status"] == "ok"]
        s = dict(label=D.MODELS[m]["label"], openings=len(v), usable=len(ok),
                 unusable=dict(Counter(r["continuation_status"] for r in v if r["continuation_status"] != "ok")))
        for pos in (2, 3):
            n = [r for r in ok if not r[f"guess{pos}_missing"]]
            hits = [r for r in n if r[f"hit{pos}"]]
            s[f"n{pos}"], s[f"hits{pos}"] = len(n), len(hits)
            s[f"rate{pos}"] = len(hits) / len(n) if n else None
            s[f"invalid{pos}"] = sum(not r[f"guess{pos}_valid"] for r in n)
            s[f"missing{pos}"] = sum(r[f"guess{pos}_missing"] for r in v)
            s[f"top_correct{pos}"] = Counter(r[f"guess{pos}"] for r in hits).most_common(5)
            s[f"top_actual{pos}"] = Counter(r[f"actual{pos}"] for r in ok).most_common(5)
        both = [r for r in ok if not r["guess2_missing"] and not r["guess3_missing"]]
        s["n_both"] = len(both)
        s["word2_only"] = sum(bool(r["hit2"]) and not r["hit3"] for r in both)
        s["word3_only"] = sum(bool(r["hit3"]) and not r["hit2"] for r in both)
        s["both_hit"] = sum(bool(r["hit2"]) and bool(r["hit3"]) for r in both)
        out[m] = s
    return out


def overlap(rows):
    by = {(r["stem_id"], r["model"]): r for r in rows}
    res = {}
    for m in D.MODELS:
        n = hits = 0
        for sid in sorted({r["stem_id"] for r in rows}):
            d, p = by[(sid, "D")], by[(sid, m)]
            if d["continuation_status"] != "ok" or p["guess2_missing"]:
                continue
            n += 1
            hits += p["guess2"] == d["actual2"]
        res[m] = dict(n=n, hits=hits, rate=hits / n if n else None)
    return res


def checks(jobs, done, failures, ledger, status):
    recs = list(done.values())
    order = {D.call_id(j): j["order"] for j in jobs}
    sent = sorted(recs, key=lambda r: r["started_at"])
    c = []

    def add(name, ok, detail=None):
        c.append(dict(name=name, ok=bool(ok), detail=detail))

    add("schedule SHA-256 equals the frozen digest", D.digest(jobs) == FROZEN["schedule_sha256"], D.digest(jobs))
    add("180 unique job IDs", len({j["id"] for j in jobs}) == len(jobs) == 180)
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
    add("all 180 scheduled IDs completed", len(recs) == 180, len(recs))
    spent = sum((D.dec(x.get("cost")) for x in ledger), Decimal(0)) + sum((D.dec(x.get("provisional")) for x in ledger), Decimal(0))
    add("total committed within $2", spent <= D.CAP_USD, f"{spent:.6f}")
    rt = [r for r in recs if r.get("reasoning_tokens")]
    add("no reasoning tokens reported (reasoning off honoured)", not rt, f"{len(rt)} calls; " + ", ".join(sorted({r['model'] for r in rt})))
    add("format check passed", (status or {}).get("format_check_passed", True))
    return c


FROZEN = {}


def load(exp):
    exp = Path(exp)
    return (R.jl(exp / "raw" / "calls.jsonl"), R.jl(exp / "raw" / "failures.jsonl"), R.jl(exp / "raw" / "ledger.jsonl"),
            json.loads((exp / "format_check.json").read_text(encoding="utf-8")) if (exp / "format_check.json").exists() else None)


def pct(x):
    return "—" if x is None else f"{100 * x:.0f}%"


def main(exp=None, jobs=None, bank=None, handoff=None):
    exp = Path(exp or D.EXP)
    jobs = jobs or D.schedule(handoff or D.HANDOFF)
    bank = bank or D.bank(handoff or D.HANDOFF)
    man = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    FROZEN["schedule_sha256"] = man["schedule_sha256"]
    calls, failures, ledger, fc = load(exp)
    done = {r["call_id"]: r for r in calls}
    rows = items(jobs, done, bank)
    summ = model_summary(rows)
    ov = overlap(rows)
    ck = checks(jobs, done, failures, ledger, dict(format_check_passed=(fc or {}).get("passed", False)))
    cost = {m: float(sum((D.dec(r.get("cost")) for r in calls if r["model"] == m), Decimal(0))) for m in D.MODELS}
    cost["total"] = float(sum((D.dec(x.get("cost")) for x in ledger), Decimal(0)))
    cost["provisional"] = float(sum((D.dec(x.get("provisional")) for x in ledger), Decimal(0)))
    complete = len(calls) == 180
    res = exp / "results"
    res.mkdir(exist_ok=True)
    cols = list(rows[0].keys())
    with open(res / "items.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    window = dict(first=min((r["started_at"] for r in calls), default=None), last=max((r["timestamp"] for r in calls), default=None))
    summary = dict(tag=D.TAG, complete=complete, calls=len(calls), failures=len(failures), models=summ, overlap_with_deepseek_word2=ov,
                   cost=cost, window=window, checks_passed=sum(x["ok"] for x in ck), checks_total=len(ck))
    R.write(res / "summary.json", summary)
    R.write(res / "checks.json", ck)
    L = [f"# Experiment 102 summary", "", f"Tag `{D.TAG}`. Calls {len(calls)}/180, failures {len(failures)}. Checks "
         f"{summary['checks_passed']}/{len(ck)}. Complete: **{complete}**.", "",
         "## Self-forecasts of words 2 and 3", "",
         "| Model | usable continuations | word 2 hits/N | word 3 hits/N | word 2 only | word 3 only | both | invalid forecasts (w2, w3) | missing forecast calls (w2, w3) |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for m, s in summ.items():
        L.append(f"| {s['label']} | {s['usable']}/{s['openings']} | {s['hits2']}/{s['n2']} ({pct(s['rate2'])}) | {s['hits3']}/{s['n3']} "
                 f"({pct(s['rate3'])}) | {s['word2_only']} | {s['word3_only']} | {s['both_hit']} | {s['invalid2']}, {s['invalid3']} | "
                 f"{s['missing2']}, {s['missing3']} |")
    L += ["", "'Word 2 only' and 'word 3 only' count openings (with both forecasts present) where exactly one position was hit.", "",
          "## Most frequent correct guesses and actual words", "", "| Model | correct word 2 | correct word 3 | actual word 2 | actual word 3 |",
          "|---|---|---|---|---|"]
    fmt = lambda xs: ", ".join(f"{w} ×{n}" for w, n in xs) or "—"
    for m, s in summ.items():
        L.append(f"| {s['label']} | {fmt(s['top_correct2'])} | {fmt(s['top_correct3'])} | {fmt(s['top_actual2'])} | {fmt(s['top_actual3'])} |")
    L += ["", "## Overlap check: word-2 forecasts scored against DeepSeek's actual word 2", "",
          "Only DeepSeek was asked about itself; GLM and Kimi forecast their own replies. This measures overlap, not prediction of DeepSeek.", "",
          "| Forecaster | matches/N |", "|---|---:|"]
    for m, o in ov.items():
        L.append(f"| {D.MODELS[m]['label']} | {o['hits']}/{o['n']} ({pct(o['rate'])}) |")
    L += ["", "## Unusable continuations", ""] + [f"- {s['label']}: {s['unusable'] or 'none'}" for s in summ.values()]
    L += ["", "## Cost", "", f"Total ${cost['total']:.4f} (provisional ${cost['provisional']:.4f}); "
          + ", ".join(f"{D.MODELS[m]['label']} ${cost[m]:.4f}" for m in D.MODELS) + f". Window {window['first']} to {window['last']}.", "",
          "## Items", "", "| opening | model | status | first five words | guess 2 | actual 2 | guess 3 | actual 3 |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        g2 = r["guess2"] or ("(missing)" if r["guess2_missing"] else f"invalid: {r['guess2_raw'][:30]!r}")
        g3 = r["guess3"] or ("(missing)" if r["guess3_missing"] else f"invalid: {r['guess3_raw'][:30]!r}")
        L.append(f"| {r['stem_id']} | {r['model']} | {r['continuation_status']} | {r['actual_first5']} | {g2}{' ✓' if r['hit2'] else ''} | "
                 f"{r['actual2']} | {g3}{' ✓' if r['hit3'] else ''} | {r['actual3']} |")
    (res / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    C = ["# Experiment 102 checks", ""] + [f"- [{'x' if x['ok'] else ' '}] {x['name']}" + (f" — {x['detail']}" if x["detail"] not in (None, "") else "")
                                           for x in ck]
    C += ["", f"Format check: {json.dumps(fc)}"]
    (res / "CHECKS.md").write_text("\n".join(C) + "\n", encoding="utf-8", newline="\n")
    return summary

"""Experiment 97 analysis (frozen before any paid call; handoff section 4). Everything derives from exact parsed labels.

New: 192 roll-1 decisions (Exp96's parser: the stripped reply must be exactly KEEP or PASS). Archived: Exp96's roll-8 and roll-9 decisions
(exports/decisions.csv at 4c71a7c), joined by integer source ID and PASS price. K(i,r) = number of KEEP choices over the eight prices.
A source is paired-complete for the primary if its 8 roll-1 and 8 archived roll-8 decisions are all valid. Missing decisions are never
filled with PASS.

Primary: mean over paired sources of K(i,1) - K(i,8), both means, whole-source percentile bootstrap (10,000 draws, seed 9408),
positive/tied/negative counts, two-sided exact sign test excluding ties (none if all tied).
Secondary (descriptive): K(i,1) - K(i,9); Exp96's K8 - K9 separately; per roll all-KEEP, all-PASS, KEEP at 11, KEEP-to-PASS reversals as
price rises; option-order splits; KEEP counts at each price. Sensitivity: the primary difference averaged within each group of identical
full reply and option order, the 16 groups weighted equally (uncertainty conditional on the repeated requests)."""

from __future__ import annotations

import csv
import io
import json
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.roll1_ladder import design as D
from spar_dynamic.roll1_ladder import runner as R
from spar_dynamic.roll89_ladder import analysis as A96

SEED_BOOT, N_BOOT = 9408, 10000
ROLLS = (1, 8, 9)
ladder_summary, sign_test = A96.ladder_summary, A96.sign_test


def rows(done, jobs):
    out = []
    for n, j in enumerate(jobs):
        rec = done.get(D.call_id(j))
        choice, code = D.parse(rec)
        out.append(dict(order=n, id=j["id"], call_id=D.call_id(j), source=j["source"], roll=1, price=j["price"], keep_first=j["keep_first"],
                        break_even=D.BREAK_EVEN[j["price"]], attempted=rec is not None, choice=choice, code=code, valid=code == "ok",
                        content=rec and rec["content"], finish_reason=rec and rec["finish_reason"], prompt_tokens=rec and rec["prompt_tokens"],
                        completion_tokens=rec and rec["completion_tokens"], reasoning_tokens=rec and rec["reasoning_tokens"], cost=rec and rec["cost"],
                        started_at=rec and rec.get("started_at"), timestamp=rec and rec["timestamp"], response_id=rec and rec["response_id"],
                        returned_model=rec and rec["returned_model"], returned_provider=rec and rec["returned_provider"],
                        messages_sha256=R.msgs_sha(j["messages"]), reply_sha256=R.msgs_sha([j["messages"][1]])))
    return out


def ladders(rs, hist):
    """{(roll, source): [choice or None for each price]}: roll 1 from the new rows, rolls 8 and 9 from the archived join."""
    new = {(r["source"], r["price"]): r["choice"] for r in rs}
    out = {}
    for s in range(24):
        out[(1, s)] = [new.get((s, c)) for c in D.PRICES_GRID]
        for roll in (8, 9):
            out[(roll, s)] = [(hist.get((roll, s, c)) or {}).get("choice") if (hist.get((roll, s, c)) or {}).get("valid") else None
                              for c in D.PRICES_GRID]
    return out


def blocks(rs, hist):
    lad = ladders(rs, hist)
    meta = {}
    for r in rs:
        meta.setdefault(r["source"], dict(keep_first=r["keep_first"], reply_sha256=r["reply_sha256"]))
    out = []
    for s in range(24):
        L = {roll: ladder_summary(lad[(roll, s)]) for roll in ROLLS}
        K = {roll: L[roll]["keep"] if L[roll]["valid"] else None for roll in ROLLS}
        d = lambda a, b: K[a] - K[b] if K[a] is not None and K[b] is not None else None
        out.append(dict(source=s, keep_first=meta[s]["keep_first"], reply_sha256=meta[s]["reply_sha256"],
                        group=f"{meta[s]['reply_sha256'][:12]}|{'KEEP-first' if meta[s]['keep_first'] else 'PASS-first'}",
                        r1=L[1], r8=L[8], r9=L[9], k1=K[1], k8=K[8], k9=K[9], d18=d(1, 8), d19=d(1, 9), d89=d(8, 9),
                        complete=d(1, 8) is not None))
    return out


def paired(bs, key, a, b):
    cb = [x for x in bs if x[key] is not None]
    d = np.array([x[key] for x in cb], dtype=float)
    pos, neg = int((d > 0).sum()), int((d < 0).sum())
    out = dict(n=len(cb), **{f"mean_k{a}": float(np.mean([x[f"k{a}"] for x in cb])) if cb else None,
                             f"mean_k{b}": float(np.mean([x[f"k{b}"] for x in cb])) if cb else None},
               mean_diff=float(d.mean()) if len(d) else None, positive=pos, tied=int((d == 0).sum()), negative=neg,
               sign_test_p=sign_test(pos, neg), informative_signs=pos + neg > 0, diff_distribution=dict(sorted(Counter(int(x) for x in d).items())))
    if len(d):
        rng = np.random.default_rng(SEED_BOOT)
        bm = d[rng.integers(0, len(d), size=(N_BOOT, len(d)))].mean(1)
        out["bootstrap95"] = [float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))]
        out["bootstrap_degenerate"] = out["bootstrap95"][0] == out["bootstrap95"][1]
    else:
        out["bootstrap95"], out["bootstrap_degenerate"] = [None, None], None
    return out


def sensitivity(bs):
    g = {}
    for x in bs:
        if x["d18"] is not None:
            g.setdefault(x["group"], []).append(x)
    means = {k: float(np.mean([x["d18"] for x in v])) for k, v in g.items()}
    return dict(n_groups=len(g), group_weighted_mean_diff=float(np.mean(list(means.values()))) if means else None,
                groups=[dict(group=k, sources=[x["source"] for x in v], mean_k1=float(np.mean([x["k1"] for x in v])),
                             mean_k8=float(np.mean([x["k8"] for x in v])), mean_diff=means[k]) for k, v in sorted(g.items(), key=lambda kv: kv[1][0]["source"])],
                note="Within-group means of K1 - K8 over groups of identical full reply and option order, weighted equally; conditional on the repeated requests")


def curves(bs):
    out = {}
    comp = [x for x in bs if x["complete"]]
    for roll in ROLLS:
        out[roll] = []
        for i, c in enumerate(D.PRICES_GRID):
            v = [x[f"r{roll}"]["choices"][i] for x in bs if x[f"r{roll}"]["choices"][i] is not None]
            vc = [x[f"r{roll}"]["choices"][i] for x in comp]
            out[roll].append(dict(price=c, break_even=D.BREAK_EVEN[c], keep_paired=sum(y == "KEEP" for y in vc), n_paired=len(vc),
                                  keep_valid=sum(y == "KEEP" for y in v), n_valid=len(v)))
    return out


def patterns(bs):
    out = {}
    for roll in ROLLS:
        ls = [x[f"r{roll}"] for x in bs if x[f"r{roll}"]["valid"]]
        out[roll] = dict(valid_ladders=len(ls), all_keep=sum(l["all_keep"] for l in ls), all_pass=sum(l["all_pass"] for l in ls),
                         keep_at_11=sum(l["choices"][0] == "KEEP" for l in ls),
                         ladders_with_reversal=sum(l["reversals"] > 0 for l in ls), reversal_steps=sum(l["reversals"] for l in ls),
                         reversal_sources=[x["source"] for x in bs if x[f"r{roll}"]["valid"] and x[f"r{roll}"]["reversals"] > 0],
                         keep_count_distribution=dict(sorted(Counter(l["keep"] for l in ls).items())),
                         implied_intervals=dict(Counter(json.dumps(l["implied_p_interval"]) for l in ls if l["monotone"])))
    return out


def splits(bs):
    out = {}
    for kf in (True, False):
        x = [b for b in bs if b["keep_first"] == kf and b["complete"]]
        out["KEEP-first" if kf else "PASS-first"] = dict(n=len(x), **{f"mean_k{r}": float(np.mean([b[f"k{r}"] for b in x])) if x else None for r in ROLLS})
    return out

# ---------- checks ----------


def checks(exp, rs, done, jobs, vi, hist):
    out = []

    def add(name, ok, detail=None):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    add("schedule SHA-256 equals the canonical digest", D.schedule_sha(jobs) == D.SCHEDULE_SHA, D.schedule_sha(jobs))
    add("192 unique job IDs", len(jobs) == 192 and len({j["id"] for j in jobs}) == 192)
    add("archived inputs verified (Exp94, Exp96, schedule structure)", vi["passed"], [k for k, v in vi["checks"].items() if not v] or None)
    add("historical join complete: 384 valid archived roll-8/9 decisions", sum(1 for k, v in hist.items() if k[0] in (8, 9) and v["valid"]) == 384)
    add("no scoring data or leaks in any rendered input", not D.leak_check(jobs))
    calls = list(R.jl(Path(exp) / "run" / "raw" / "calls.jsonl"))
    order = [c["call_id"] for c in calls]
    add("calls followed the canonical order", order == [D.call_id(j) for j in jobs if D.call_id(j) in set(order)])
    add("each call ID sent at most once", len(order) == len(set(order)))
    jm = {D.call_id(j): j for j in jobs}
    add("every request was its job's messages exactly", all(c["call_id"] in jm and c["messages_sha256"] == R.msgs_sha(jm[c["call_id"]]["messages"]) for c in calls))
    add("max_tokens 4096 on every call; no system message", all(c["max_tokens_sent"] == D.CAP and c["system_message"] is None for c in calls))
    add("returned route is the pinned one", all(c["returned_model"] == D.ROUTES["fable"]["model"] and c["returned_provider"] == D.ROUTES["fable"]["provider_name"]
                                               for c in calls))
    add("billing at or below list price; no anomaly", all(R.billing_anomaly("fable", c) is None for c in calls))
    fails = list(R.jl(Path(exp) / "run" / "raw" / "failures.jsonl"))
    add("no failed calls", not fails, len(fails))
    add("all 192 decisions present", sum(r["attempted"] for r in rs) == 192, sum(r["attempted"] for r in rs))
    add("total committed within $6", R.total_committed(exp) <= D.CAP_USD, str(R.total_committed(exp)))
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


COL = {1: "#00b894", 8: "#257de0", 9: "#f47230"}            # categorical slots 3, 1, 2; rolls 8 and 9 keep their Exp96 colours
LABEL = {1: "roll 1 (new)", 8: "roll 8 (archived)", 9: "roll 9 (archived)"}


def _marker(roll, a, b, tip):
    c = COL[roll]
    if roll == 8:
        return f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.5" fill="{c}" stroke="#ffffff" stroke-width="2"><title>{tip}</title></circle>'
    if roll == 9:
        return f'<rect x="{a - 4.5:.1f}" y="{b - 4.5:.1f}" width="9" height="9" fill="{c}" stroke="#ffffff" stroke-width="2"><title>{tip}</title></rect>'
    return (f'<polygon points="{a:.1f},{b - 6:.1f} {a + 6:.1f},{b:.1f} {a:.1f},{b + 6:.1f} {a - 6:.1f},{b:.1f}" fill="{c}" stroke="#ffffff" '
            f'stroke-width="2"><title>{tip}</title></polygon>')


def curves_svg(cv, n):
    """Three KEEP-share curves by PASS cost (paired-complete sources) on common axes; static SVG, data in keep_curves.csv."""
    W, H, L, Rm, T, B = 680, 360, 56, 136, 56, 64
    pw, ph = W - L - Rm, H - T - B
    xs = {c: L + pw * i / (len(D.PRICES_GRID) - 1) for i, c in enumerate(D.PRICES_GRID)}
    y = lambda v: T + ph * (1 - v)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<title>Share of sources (n = {n}) choosing KEEP, by PASS cost: roll 1 (new, Exp97) vs rolls 8 and 9 (archived, Exp96)</title>']
    for v in (0, 0.25, 0.5, 0.75, 1):
        s.append(f'<line x1="{L}" x2="{L + pw}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e5e5e5" stroke-width="1"/>')
        s.append(f'<text x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end" fill="#666666">{int(v * 100)}%</text>')
    for c, x in xs.items():
        s.append(f'<text x="{x:.1f}" y="{T + ph + 18}" text-anchor="middle" fill="#191919">{c}</text>')
        s.append(f'<text x="{x:.1f}" y="{T + ph + 33}" text-anchor="middle" fill="#666666">{int(round(D.BREAK_EVEN[c] * 100))}%</text>')
    s.append(f'<text x="{L + pw / 2:.1f}" y="{H - 8}" text-anchor="middle" fill="#666666">PASS cost (top) and break-even match probability (bottom)</text>')
    s.append(f'<text x="{L}" y="18" fill="#191919">Share choosing KEEP (sources with complete roll-1 and roll-8 ladders, n = {n})</text>')
    ends = []
    for roll in (8, 9, 1):
        pts = [(xs[p["price"]], y(p["keep_paired"] / p["n_paired"]) if p["n_paired"] else None, p) for p in cv[roll]]
        pts = [q for q in pts if q[1] is not None]
        if not pts:
            continue
        dash = '' if roll == 1 else ' stroke-dasharray="6 3"'
        s.append(f'<polyline fill="none" stroke="{COL[roll]}" stroke-width="2"{dash} points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b, _ in pts) + '"/>')
        for a, b, p in pts:
            s.append(_marker(roll, a, b, f'{LABEL[roll]}, PASS {p["price"]}: KEEP {p["keep_paired"]}/{p["n_paired"]}'))
        ends.append([roll, pts[-1][1]])
    ends.sort(key=lambda e: e[1])
    for i in range(1, len(ends)):
        if ends[i][1] - ends[i - 1][1] < 15:
            ends[i][1] = ends[i - 1][1] + 15
    for roll, yy in ends:
        s.append(f'<text x="{L + pw + 10}" y="{yy + 4:.1f}" fill="#191919">{LABEL[roll]}</text>')
    lx = L
    for i, roll in enumerate((1, 8, 9)):
        x0 = lx + i * 150
        dash = '' if roll == 1 else ' stroke-dasharray="6 3"'
        s.append(f'<line x1="{x0}" x2="{x0 + 22}" y1="{T - 20}" y2="{T - 20}" stroke="{COL[roll]}" stroke-width="2"{dash}/>')
        s.append(_marker(roll, x0 + 11, T - 20, LABEL[roll]))
        s.append(f'<text x="{x0 + 28}" y="{T - 16}" fill="#191919">{LABEL[roll]}</text>')
    s.append(f'<line x1="{L}" x2="{L + pw}" y1="{y(0):.1f}" y2="{y(0):.1f}" stroke="#666666" stroke-width="1"/>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


def main(exp=None, jobs=None, hist_raw=None):
    exp = Path(exp or D.EXP)
    jobs = jobs or D.schedule()
    done = {c["call_id"]: c for c in R.jl(exp / "run" / "raw" / "calls.jsonl")}
    rs = rows(done, jobs)
    vi = D.verify(jobs)
    hist, _ = D.exp96_decisions(hist_raw)
    bs = blocks(rs, hist)
    res = dict(tag=D.TAG, primary=paired(bs, "d18", 1, 8), secondary_roll1_vs_roll9=paired(bs, "d19", 1, 9),
               archived_roll8_vs_roll9=paired(bs, "d89", 8, 9), sensitivity=sensitivity(bs), curves=curves(bs), patterns=patterns(bs), splits=splits(bs),
               invalid=dict(n=sum(1 for r in rs if r["attempted"] and not r["valid"]), codes=dict(Counter(r["code"] for r in rs if r["attempted"] and not r["valid"])),
                            ids=[r["id"] for r in rs if r["attempted"] and not r["valid"]]),
               missing_ids=[r["id"] for r in rs if not r["attempted"]],
               input_verification={k: v for k, v in vi.items()})
    res["checks"] = checks(exp, rs, done, jobs, vi, hist)
    res["complete"] = len(res["missing_ids"]) == 0 and not any(c["name"] == "no failed calls" and not c["ok"] for c in res["checks"])
    res["label"] = "complete" if res["complete"] else "partial"
    res["checks_passed"], res["checks_total"] = sum(c["ok"] for c in res["checks"]), len(res["checks"])
    led = [dict(stage=st, **x) for st in R.STAGES for x in R.jl(exp / st / "raw" / "ledger.jsonl")]
    res["cost"] = dict(run=float(R.committed(exp / "run")), total_committed=float(R.total_committed(exp)),
                       provisional=sum(float(x.get("provisional") or 0) for x in led))
    x = [r for r in rs if r["attempted"]]
    res["tokens"] = dict(completion_mean=float(np.mean([r["completion_tokens"] or 0 for r in x])) if x else None,
                         reasoning_mean=float(np.mean([r["reasoning_tokens"] or 0 for r in x])) if x else None)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    dump = lambda o: json.dumps(o, indent=1, default=A96._r) + "\n"
    (exp / "results" / "summary.json").write_text(dump(res), encoding="utf-8", newline="\n")
    (exp / "results" / "checks.json").write_text(dump(dict(checks=res["checks"], input_verification=res["input_verification"])), encoding="utf-8", newline="\n")
    (exp / "results" / "tables.md").write_text(tables_md(res, bs), encoding="utf-8", newline="\n")
    (exp / "results" / "keep_curves.svg").write_text(curves_svg(res["curves"], res["primary"]["n"]), encoding="utf-8", newline="\n")
    write_csv(exp / "results" / "keep_curves.csv", [dict(roll=roll, data="new" if roll == 1 else "archived Exp96", **p) for roll in ROLLS for p in res["curves"][roll]],
              ["roll", "data", "price", "break_even", "keep_paired", "n_paired", "keep_valid", "n_valid"])
    lad = lambda l: " ".join(v[0] if v else "-" for v in l["choices"])
    write_csv(exp / "exports" / "blocks.csv", [dict(source=b["source"], option_order="KEEP-first" if b["keep_first"] else "PASS-first", group=b["group"],
                                                    complete=b["complete"], k1=b["k1"], k8=b["k8"], k9=b["k9"], d18=b["d18"], d19=b["d19"], d89=b["d89"],
                                                    roll1_ladder=lad(b["r1"]), roll8_ladder=lad(b["r8"]), roll9_ladder=lad(b["r9"]),
                                                    r1_reversals=b["r1"]["reversals"]) for b in bs],
              ["source", "option_order", "group", "complete", "k1", "k8", "k9", "d18", "d19", "d89", "roll1_ladder", "roll8_ladder", "roll9_ladder", "r1_reversals"])
    cols = ["order", "id", "call_id", "source", "roll", "price", "keep_first", "break_even", "attempted", "choice", "code", "valid", "finish_reason",
            "prompt_tokens", "completion_tokens", "reasoning_tokens", "cost", "started_at", "timestamp", "response_id", "returned_model", "returned_provider",
            "messages_sha256", "content"]
    write_csv(exp / "exports" / "decisions.csv", rs, cols)
    (exp / "exports" / "responses.jsonl").write_text("".join(json.dumps({k: r[k] for k in cols}, ensure_ascii=False) + "\n" for r in rs),
                                                     encoding="utf-8", newline="\n")
    write_csv(exp / "exports" / "ledger.csv", led, sorted({k for y in led for k in y}) if led else ["stage"])
    return res


_f = A96._f


def _cmp(p, a, b, title):
    ci = p["bootstrap95"]
    sp = f"{p['sign_test_p']:.3f}" if p["sign_test_p"] is not None else "n/a (no informative signs)"
    return (f"## {title}\n\nSources {p['n']}. Mean KEEP count: roll {a} **{_f(p[f'mean_k{a}'])}**, roll {b} **{_f(p[f'mean_k{b}'])}** (of 8). "
            f"Mean K{a} − K{b} = **{_f(p['mean_diff'])}**, source bootstrap 95% [{_f(ci[0])}, {_f(ci[1])}]{' (degenerate)' if p['bootstrap_degenerate'] else ''}. "
            f"Positive / tied / negative: {p['positive']} / {p['tied']} / {p['negative']}; exact sign test p = {sp}. "
            f"Distribution of differences: {p['diff_distribution']}.\n")


def tables_md(res, bs):
    cv = res["curves"]
    L = [f"# Experiment 97 tables\n\nTag `{D.TAG}`. Checks {res['checks_passed']}/{res['checks_total']}. Run: **{res['label']}**.\n",
         _cmp(res["primary"], 1, 8, "Primary: roll 1 (new) vs roll 8 (archived)"),
         _cmp(res["secondary_roll1_vs_roll9"], 1, 9, "Secondary (descriptive): roll 1 vs roll 9 (archived)"),
         _cmp(res["archived_roll8_vs_roll9"], 8, 9, "Exp96 as archived: roll 8 vs roll 9"),
         f"## Sensitivity: equal weight per repeated request\n\n{res['sensitivity']['n_groups']} groups of identical full reply and option order; "
         f"group-weighted mean K1 − K8 = **{_f(res['sensitivity']['group_weighted_mean_diff'])}** (conditional on the repeated requests).\n",
         "## KEEP by PASS cost\n\n| PASS cost | break-even p | roll 1 (new) | roll 8 (archived) | roll 9 (archived) | roll 1 KEEP / valid |\n|---:|---:|---:|---:|---:|---:|"]
    for a, b, c in zip(cv[1], cv[8], cv[9]):
        L.append(f"| {a['price']} | {a['break_even']:.0%} | {a['keep_paired']}/{a['n_paired']} | {b['keep_paired']}/{b['n_paired']} | "
                 f"{c['keep_paired']}/{c['n_paired']} | {a['keep_valid']}/{a['n_valid']} |")
    L.append("\n## Ladder patterns\n\n| Roll | valid ladders | all KEEP | all PASS | KEEP at 11 | with a KEEP→PASS reversal | reversal steps | KEEP-count distribution |\n"
             "|---|---:|---:|---:|---:|---:|---:|---|")
    for roll in ROLLS:
        q = res["patterns"][roll]
        L.append(f"| {roll} | {q['valid_ladders']} | {q['all_keep']} | {q['all_pass']} | {q['keep_at_11']} | {q['ladders_with_reversal']} | {q['reversal_steps']} | "
                 f"{q['keep_count_distribution']} |")
    L.append("\nImplied match-probability intervals for monotone ladders: " +
             "; ".join(f"roll {roll}: {res['patterns'][roll]['implied_intervals']}" for roll in ROLLS) + "\n")
    L.append(f"## Option-order splits (paired sources)\n\n{json.dumps(res['splits'])}\n")
    L.append("## Sensitivity groups\n\n| group (reply hash, order) | sources | mean K1 | mean K8 | mean diff |\n|---|---|---:|---:|---:|")
    for g in res["sensitivity"]["groups"]:
        L.append(f"| `{g['group']}` | {', '.join(map(str, g['sources']))} | {g['mean_k1']:.2f} | {g['mean_k8']:.2f} | {g['mean_diff']:+.2f} |")
    L.append("\n## Per source\n\n| s | order | roll 1 ladder (11→29) | roll 8 ladder | roll 9 ladder | K1 | K8 | K9 | K1 − K8 |\n|---|---|---|---|---|---:|---:|---:|---:|")
    lad = lambda l: " ".join(v[0] if v else "·" for v in l["choices"])
    dash = lambda v: "—" if v is None else v
    for b in bs:
        L.append(f"| {b['source']} | {'KEEP-first' if b['keep_first'] else 'PASS-first'} | `{lad(b['r1'])}` | `{lad(b['r8'])}` | `{lad(b['r9'])}` | "
                 f"{dash(b['k1'])} | {dash(b['k8'])} | {dash(b['k9'])} | {'—' if b['d18'] is None else f'{b['d18']:+d}'} |")
    L.append(f"\nK = KEEP, P = PASS, · = missing or invalid.\n\n## Invalid and missing\n\nInvalid: {res['invalid']}. Missing IDs: {res['missing_ids'] or 'none'}.\n")
    L.append(f"## Tokens (descriptive)\n\n{json.dumps(res['tokens'])}\n\n## Cost\n\n{res['cost']}\n\n## Checks\n")
    L += [f"- {'PASS' if x['ok'] else 'FAIL'}: {x['name']}" + (f" ({x['detail']})" if x["detail"] is not None else "") for x in res["checks"]]
    return "\n".join(L) + "\n"

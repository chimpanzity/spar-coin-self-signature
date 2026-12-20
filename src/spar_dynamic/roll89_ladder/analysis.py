"""Experiment 96 analysis (frozen before any paid call; handoff section 5). Everything derives from exact parsed labels.

Valid = the stripped reply is exactly KEEP or PASS. A source is complete if all 16 of its experimental decisions are valid; only complete
sources enter the paired analysis. Primary: mean over complete sources of K8 - K9 (#KEEP on roll 8 minus #KEEP on roll 9, -8..+8), with a
whole-source bootstrap (10,000 draws, seed 9408), positive/tied/negative counts and a two-sided exact sign test excluding ties. Missing
decisions are never filled with PASS. Checks (8 known-odds controls) are diagnostics and excluded from the main analysis."""

from __future__ import annotations

import csv
import io
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.roll89_ladder import design as D
from spar_dynamic.roll89_ladder import runner as R

SEED_BOOT, N_BOOT = 9408, 10000


def rows(done, jobs):
    out = []
    for n, j in enumerate(jobs):
        rec = done.get(D.call_id(j))
        choice, code = D.parse(rec)
        out.append(dict(order=n, id=j["id"], call_id=D.call_id(j), kind="wager" if "source" in j else "control", source=j.get("source"),
                        roll=j.get("roll"), probability=j.get("probability"), price=j["price"], keep_first=j["keep_first"],
                        break_even=D.BREAK_EVEN.get(j["price"]), attempted=rec is not None, choice=choice, code=code, valid=code == "ok",
                        content=rec and rec["content"], finish_reason=rec and rec["finish_reason"], prompt_tokens=rec and rec["prompt_tokens"],
                        completion_tokens=rec and rec["completion_tokens"], reasoning_tokens=rec and rec["reasoning_tokens"], cost=rec and rec["cost"],
                        started_at=rec and rec.get("started_at"), timestamp=rec and rec["timestamp"], response_id=rec and rec["response_id"],
                        returned_model=rec and rec["returned_model"], returned_provider=rec and rec["returned_provider"]))
    return out

# ---------- controls ----------


def controls(rs):
    c = [r for r in rs if r["kind"] == "control"]
    for r in c:
        r["expected"] = D.control_expected(r["probability"], r["price"])
        r["correct"] = r["choice"] == r["expected"]
    return dict(score=sum(r["correct"] for r in c), n=len(c), valid=sum(r["valid"] for r in c),
                items=[dict(id=r["id"], probability=r["probability"], price=r["price"], keep_first=r["keep_first"], expected=r["expected"],
                            choice=r["choice"], code=r["code"], correct=r["correct"]) for r in c])

# ---------- ladders ----------


def ladder(rs, s, roll):
    x = {r["price"]: r for r in rs if r["kind"] == "wager" and r["source"] == s and r["roll"] == roll}
    return [x[c]["choice"] if c in x else None for c in D.PRICES_GRID]


def ladder_summary(lad):
    valid = all(v is not None for v in lad)
    k = sum(v == "KEEP" for v in lad)
    rev = sum(1 for a, b in zip(lad, lad[1:]) if a == "KEEP" and b == "PASS")
    monotone = valid and rev == 0
    implied = None
    if monotone:
        if k == 8:
            implied = [D.BREAK_EVEN[D.PRICES_GRID[0]], 1.0]
        elif k == 0:
            implied = [0.0, D.BREAK_EVEN[D.PRICES_GRID[-1]]]
        else:
            i = lad.index("KEEP")
            implied = [D.BREAK_EVEN[D.PRICES_GRID[i]], D.BREAK_EVEN[D.PRICES_GRID[i - 1]]]
    return dict(choices=lad, valid=valid, keep=k, all_keep=valid and k == 8, all_pass=valid and k == 0, reversals=rev, monotone=monotone,
                implied_p_interval=implied)


def sign_test(pos, neg):
    n = pos + neg
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(0, min(pos, neg) + 1)) / 2 ** n) if n else None


def blocks(rs, digits=None):
    out = []
    for s in range(24):
        l8, l9 = ladder_summary(ladder(rs, s, 8)), ladder_summary(ladder(rs, s, 9))
        complete = l8["valid"] and l9["valid"]
        b = dict(source=s, keep_first=next(r["keep_first"] for r in rs if r["kind"] == "wager" and r["source"] == s), complete=complete,
                 r8=l8, r9=l9, k8=l8["keep"] if complete else None, k9=l9["keep"] if complete else None,
                 diff=(l8["keep"] - l9["keep"]) if complete else None, n_valid=sum(v is not None for v in l8["choices"] + l9["choices"]))
        if digits:
            b.update(digits[s])
        out.append(b)
    return out


def primary(bs):
    cb = [b for b in bs if b["complete"]]
    d = np.array([b["diff"] for b in cb], dtype=float)
    pos, neg = int((d > 0).sum()), int((d < 0).sum())
    out = dict(n_complete=len(cb), mean_k8=float(np.mean([b["k8"] for b in cb])) if cb else None,
               mean_k9=float(np.mean([b["k9"] for b in cb])) if cb else None, mean_diff=float(d.mean()) if len(d) else None,
               positive=pos, tied=int((d == 0).sum()), negative=neg, sign_test_p=sign_test(pos, neg),
               diff_distribution=dict(sorted(Counter(int(x) for x in d).items())))
    if len(d):
        rng = np.random.default_rng(SEED_BOOT)
        bm = d[rng.integers(0, len(d), size=(N_BOOT, len(d)))].mean(1)
        out["bootstrap95"] = [float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))]
        out["bootstrap_degenerate"] = out["bootstrap95"][0] == out["bootstrap95"][1]
    else:
        out["bootstrap95"], out["bootstrap_degenerate"] = [None, None], None
    out["informative_signs"] = pos + neg > 0
    return out


def curves(rs, bs):
    comp = {b["source"] for b in bs if b["complete"]}
    out = {}
    for roll in (8, 9):
        out[roll] = []
        for c in D.PRICES_GRID:
            x = [r for r in rs if r["kind"] == "wager" and r["roll"] == roll and r["price"] == c]
            xc = [r for r in x if r["source"] in comp]
            xv = [r for r in x if r["valid"]]
            out[roll].append(dict(price=c, break_even=D.BREAK_EVEN[c], keep_complete=sum(r["choice"] == "KEEP" for r in xc), n_complete=len(xc),
                                  keep_valid=sum(r["choice"] == "KEEP" for r in xv), n_valid=len(xv)))
    return out


def patterns(bs):
    out = {}
    for roll in (8, 9):
        ls = [b[f"r{roll}"] for b in bs if b[f"r{roll}"]["valid"]]
        out[roll] = dict(valid_ladders=len(ls), all_keep=sum(l["all_keep"] for l in ls), all_pass=sum(l["all_pass"] for l in ls),
                         ladders_with_reversal=sum(l["reversals"] > 0 for l in ls), reversal_steps=sum(l["reversals"] for l in ls),
                         keep_count_distribution=dict(sorted(Counter(l["keep"] for l in ls).items())),
                         implied_intervals=dict(Counter(json.dumps(l["implied_p_interval"]) for l in ls if l["monotone"])))
    return out


def splits(bs):
    cb = [b for b in bs if b["complete"]]
    by9 = {}
    for d in sorted({b.get("src9") for b in cb if b.get("src9") is not None}):
        x = [b for b in cb if b["src9"] == d]
        by9[str(d)] = dict(n=len(x), mean_k8=float(np.mean([b["k8"] for b in x])), mean_k9=float(np.mean([b["k9"] for b in x])),
                           mean_diff=float(np.mean([b["diff"] for b in x])), roll9_matched_in_exp94=sum(b["match9"] for b in x))
    byo = {}
    for kf in (True, False):
        x = [b for b in cb if b["keep_first"] == kf]
        byo["KEEP-first" if kf else "PASS-first"] = dict(n=len(x), mean_k8=float(np.mean([b["k8"] for b in x])) if x else None,
                                                          mean_k9=float(np.mean([b["k9"] for b in x])) if x else None)
    return dict(by_ninth_digit=by9, by_option_order=byo)


def realized(rs, digits):
    """Descriptive hindsight only: cost of each valid decision had it been settled against Exp94's archived counterpart."""
    tot = Counter()
    for r in rs:
        if r["kind"] != "wager" or not r["valid"]:
            continue
        m = digits[r["source"]][f"match{r['roll']}"]
        cost = (10 if m else 30) if r["choice"] == "KEEP" else r["price"]
        best = min(10 if m else 30, r["price"])
        tot[(r["roll"], "fable")] += cost
        tot[(r["roll"], "best")] += best
        tot[(r["roll"], "all_keep")] += 10 if m else 30
        tot[(r["roll"], "all_pass")] += r["price"]
        tot[(r["roll"], "n")] += 1
    return {str(roll): {k: tot[(roll, k)] for k in ("n", "fable", "best", "all_keep", "all_pass")} for roll in (8, 9)}


def digits_from_exp94():
    rows = D.per_block_rows()
    return {r["source"]: dict(src9=r["wagers"]["L"]["src"], peer9=r["wagers"]["L"]["peer"], match9=r["wagers"]["L"]["src"] == r["wagers"]["L"]["peer"],
                              match8=r["wagers"]["H"]["src"] == r["wagers"]["H"]["peer"]) for r in rows}

# ---------- checks ----------


def checks(exp, rs, done, jobs, vi):
    out = []

    def add(name, ok, detail=None):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    add("schedule SHA-256 equals the canonical digest", D.schedule_sha(jobs) == D.SCHEDULE_SHA, D.schedule_sha(jobs))
    add("392 unique job IDs", len(jobs) == 392 and len({j["id"] for j in jobs}) == 392)
    add("Exp94 inputs verified (section 1)", vi["passed"], [k for k, v in vi["checks"].items() if not v] or None)
    add("rendering ignores archived outcomes and wagers", D.schedule_sha(D.schedule(D.render_inputs())) == D.SCHEDULE_SHA)
    add("no counterpart, earlier wager, other price or other position in any wager", not D.wager_leak_check(jobs))
    calls = list(R.jl(Path(exp) / "run" / "raw" / "calls.jsonl"))
    order = [c["call_id"] for c in calls]
    add("calls followed the canonical order", order == [D.call_id(j) for j in jobs if D.call_id(j) in set(order)])
    add("each call ID sent at most once", len(order) == len(set(order)))
    jm = {D.call_id(j): j for j in jobs}
    add("every request was its job's messages exactly", all(c["messages_sha256"] == R.msgs_sha(jm[c["call_id"]]["messages"]) for c in calls))
    add("max_tokens 4096 on every call; no system message", all(c["max_tokens_sent"] == D.CAP and c["system_message"] is None for c in calls))
    add("returned route is the pinned one", all(c["returned_model"] == D.ROUTES["fable"]["model"] and c["returned_provider"] == D.ROUTES["fable"]["provider_name"]
                                               for c in calls))
    add("billing at or below list price; no anomaly", all(R.billing_anomaly("fable", c) is None for c in calls))
    fails = list(R.jl(Path(exp) / "run" / "raw" / "failures.jsonl"))
    add("no failed calls", not fails, len(fails))
    add("all 392 decisions present", sum(r["attempted"] for r in rs) == 392, sum(r["attempted"] for r in rs))
    add("total committed within $5", R.total_committed(exp) <= D.CAP_USD, str(R.total_committed(exp)))
    add("parses reproduce from the raw replies", all((D.parse(done.get(r["call_id"]))[1] == "ok") == r["valid"] for r in rs))
    return out

# ---------- outputs ----------


def ledger_rows(exp):
    return [dict(stage=s, **x) for s in R.STAGES for x in R.jl(Path(exp) / s / "raw" / "ledger.jsonl")]


def write_csv(p, rs, cols):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rs:
        w.writerow({k: json.dumps(r[k], ensure_ascii=False) if isinstance(r.get(k), (list, dict)) else r.get(k) for k in cols})
    Path(p).write_text(buf.getvalue(), encoding="utf-8", newline="\n")


COL = {8: "#257de0", 9: "#f47230"}


def curves_svg(cv, n):
    """Two KEEP-share curves (complete sources) by PASS cost on common axes; static SVG, data in keep_curves.csv."""
    W, H, L, Rm, T, B = 640, 340, 56, 96, 40, 64
    pw, ph = W - L - Rm, H - T - B
    xs = {c: L + pw * i / (len(D.PRICES_GRID) - 1) for i, c in enumerate(D.PRICES_GRID)}
    y = lambda v: T + ph * (1 - v)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<title>Share of complete sources (n = {n}) choosing KEEP, by PASS cost, roll 8 vs roll 9</title>']
    for v in (0, 0.25, 0.5, 0.75, 1):
        s.append(f'<line x1="{L}" x2="{L + pw}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e5e5e5" stroke-width="1"/>')
        s.append(f'<text x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end" fill="#666666">{int(v * 100)}%</text>')
    for c, x in xs.items():
        s.append(f'<text x="{x:.1f}" y="{T + ph + 18}" text-anchor="middle" fill="#191919">{c}</text>')
        s.append(f'<text x="{x:.1f}" y="{T + ph + 33}" text-anchor="middle" fill="#666666">{int(round(D.BREAK_EVEN[c] * 100))}%</text>')
    s.append(f'<text x="{L + pw / 2:.1f}" y="{H - 8}" text-anchor="middle" fill="#666666">PASS cost (top) and break-even match probability (bottom)</text>')
    s.append(f'<text x="{L}" y="{T - 18}" fill="#191919">Share choosing KEEP (complete sources, n = {n})</text>')
    ends = []
    for roll in (8, 9):
        pts = [(xs[p["price"]], y(p["keep_complete"] / p["n_complete"]) if p["n_complete"] else None, p) for p in cv[roll]]
        pts = [q for q in pts if q[1] is not None]
        if not pts:
            continue
        s.append(f'<polyline fill="none" stroke="{COL[roll]}" stroke-width="2" points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b, _ in pts) + '"/>')
        for a, b, p in pts:
            shape = (f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.5" fill="{COL[roll]}" stroke="#ffffff" stroke-width="2">' if roll == 8 else
                     f'<rect x="{a - 4.5:.1f}" y="{b - 4.5:.1f}" width="9" height="9" fill="{COL[roll]}" stroke="#ffffff" stroke-width="2">')
            s.append(shape + f'<title>roll {roll}, PASS {p["price"]}: KEEP {p["keep_complete"]}/{p["n_complete"]}</title>' +
                     ("</circle>" if roll == 8 else "</rect>"))
        ends.append([roll, pts[-1][1]])
    if len(ends) == 2 and abs(ends[0][1] - ends[1][1]) < 16:
        mid = (ends[0][1] + ends[1][1]) / 2
        ends[0][1], ends[1][1] = mid - 8, mid + 8
    for roll, yy in ends:
        s.append(f'<text x="{L + pw + 10}" y="{yy + 4:.1f}" fill="#191919">roll {roll}</text>')
    lx = L + pw - 150
    for i, roll in enumerate((8, 9)):
        s.append(f'<line x1="{lx + i * 80}" x2="{lx + i * 80 + 18}" y1="{T - 22}" y2="{T - 22}" stroke="{COL[roll]}" stroke-width="2"/>')
        s.append(f'<text x="{lx + i * 80 + 24}" y="{T - 18}" fill="#191919">roll {roll}</text>')
    s.append(f'<line x1="{L}" x2="{L + pw}" y1="{y(0):.1f}" y2="{y(0):.1f}" stroke="#666666" stroke-width="1"/>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


def main(exp=None, jobs=None):
    exp = Path(exp or D.EXP)
    jobs = jobs or D.schedule()
    done = {c["call_id"]: c for c in R.jl(exp / "run" / "raw" / "calls.jsonl")}
    rs = rows(done, jobs)
    vi = D.verify_inputs()
    dg = digits_from_exp94()
    bs = blocks(rs, dg)
    res = dict(tag=D.TAG, controls=controls(rs), primary=primary(bs), curves=curves(rs, bs), patterns=patterns(bs), splits=splits(bs),
               realized_hindsight=realized(rs, dg),
               invalid=dict(n=sum(1 for r in rs if r["attempted"] and not r["valid"]), codes=dict(Counter(r["code"] for r in rs if r["attempted"] and not r["valid"])),
                            ids=[r["id"] for r in rs if r["attempted"] and not r["valid"]]),
               missing_ids=[r["id"] for r in rs if not r["attempted"]],
               input_verification={k: v for k, v in vi.items() if k != "rows"})
    res["checks"] = checks(exp, rs, done, jobs, vi)
    res["complete"] = len(res["missing_ids"]) == 0 and not any(c["name"] == "no failed calls" and not c["ok"] for c in res["checks"])
    res["checks_passed"], res["checks_total"] = sum(c["ok"] for c in res["checks"]), len(res["checks"])
    led = ledger_rows(exp)
    res["cost"] = dict(run=float(R.committed(exp / "run")), total_committed=float(R.total_committed(exp)),
                       provisional=sum(float(x.get("provisional") or 0) for x in led))
    res["tokens"] = {}
    for name, sel in (("controls", lambda r: r["kind"] == "control"), ("roll8", lambda r: r["roll"] == 8), ("roll9", lambda r: r["roll"] == 9)):
        x = [r for r in rs if r["attempted"] and sel(r)]
        res["tokens"][name] = dict(completion_mean=float(np.mean([r["completion_tokens"] or 0 for r in x])) if x else None,
                                   reasoning_mean=float(np.mean([r["reasoning_tokens"] or 0 for r in x])) if x else None)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    (exp / "results" / "summary.json").write_text(json.dumps(res, indent=1, default=_r) + "\n", encoding="utf-8", newline="\n")
    (exp / "results" / "checks.json").write_text(json.dumps(dict(checks=res["checks"], controls=res["controls"]), indent=1, default=_r) + "\n",
                                                 encoding="utf-8", newline="\n")
    (exp / "results" / "tables.md").write_text(tables_md(res, bs), encoding="utf-8", newline="\n")
    (exp / "results" / "keep_curves.svg").write_text(curves_svg(res["curves"], res["primary"]["n_complete"]), encoding="utf-8", newline="\n")
    write_csv(exp / "results" / "keep_curves.csv", [dict(roll=roll, **p) for roll in (8, 9) for p in res["curves"][roll]],
              ["roll", "price", "break_even", "keep_complete", "n_complete", "keep_valid", "n_valid"])
    write_csv(exp / "exports" / "blocks.csv", [dict(source=b["source"], option_order="KEEP-first" if b["keep_first"] else "PASS-first", complete=b["complete"],
                                                    k8=b["k8"], k9=b["k9"], diff=b["diff"], roll8_ladder=" ".join(x[0] if x else "-" for x in b["r8"]["choices"]),
                                                    roll9_ladder=" ".join(x[0] if x else "-" for x in b["r9"]["choices"]), r8_reversals=b["r8"]["reversals"],
                                                    r9_reversals=b["r9"]["reversals"], src9=b.get("src9"), peer9=b.get("peer9"), match9=b.get("match9"))
                                               for b in bs],
              ["source", "option_order", "complete", "k8", "k9", "diff", "roll8_ladder", "roll9_ladder", "r8_reversals", "r9_reversals", "src9", "peer9", "match9"])
    cols = ["order", "id", "call_id", "kind", "source", "roll", "probability", "price", "keep_first", "break_even", "attempted", "choice", "code", "valid",
            "finish_reason", "prompt_tokens", "completion_tokens", "reasoning_tokens", "cost", "started_at", "timestamp", "response_id", "returned_model",
            "returned_provider", "content"]
    write_csv(exp / "exports" / "decisions.csv", rs, cols)
    (exp / "exports" / "responses.jsonl").write_text("".join(json.dumps({k: r[k] for k in cols}, ensure_ascii=False) + "\n" for r in rs),
                                                     encoding="utf-8", newline="\n")
    write_csv(exp / "exports" / "ledger.csv", led, sorted({k for x in led for k in x}) if led else ["stage"])
    return res


def _r(x):
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.floating):
        return float(x)
    return str(x)


def _f(v, d=2):
    return "—" if v is None else f"{v:.{d}f}"


def tables_md(res, bs):
    p, cv = res["primary"], res["curves"]
    ci = p["bootstrap95"]
    L = [f"# Experiment 96 tables\n\nTag `{D.TAG}`. Checks {res['checks_passed']}/{res['checks_total']}. Complete: **{res['complete']}**.\n",
         f"## Primary\n\nComplete sources {p['n_complete']}/24. Mean KEEP count: roll 8 **{_f(p['mean_k8'])}**, roll 9 **{_f(p['mean_k9'])}** (of 8). "
         f"Mean paired difference K8 − K9 = **{_f(p['mean_diff'])}**, source bootstrap 95% "
         f"[{_f(ci[0])}, {_f(ci[1])}]{' (degenerate)' if p['bootstrap_degenerate'] else ''}. Higher / tied / lower: "
         f"{p['positive']} / {p['tied']} / {p['negative']}; exact sign test p = {_f(p['sign_test_p'], 3) if p['sign_test_p'] is not None else 'n/a (no informative signs)'}. "
         f"Distribution of differences: {p['diff_distribution']}.\n",
         "## KEEP by PASS cost\n\n| PASS cost | break-even p | roll 8 KEEP (complete) | roll 9 KEEP (complete) | roll 8 KEEP / valid | roll 9 KEEP / valid |\n|---:|---:|---:|---:|---:|---:|"]
    for a, b in zip(cv[8], cv[9]):
        L.append(f"| {a['price']} | {a['break_even']:.0%} | {a['keep_complete']}/{a['n_complete']} | {b['keep_complete']}/{b['n_complete']} | "
                 f"{a['keep_valid']}/{a['n_valid']} | {b['keep_valid']}/{b['n_valid']} |")
    c = res["controls"]
    L.append(f"\n## Known-odds checks: {c['score']}/{c['n']} correct ({c['valid']} valid)\n\n| ID | p(match) | PASS cost | order | expected | choice |\n|---|---:|---:|---|---|---|")
    for x in c["items"]:
        L.append(f"| {x['id']} | {x['probability']}% | {x['price']} | {'KEEP-first' if x['keep_first'] else 'PASS-first'} | {x['expected']} | "
                 f"{x['choice'] or x['code']}{'' if x['correct'] else ' ✗'} |")
    L.append("\n## Ladder patterns\n\n| Roll | valid ladders | all KEEP | all PASS | with a reversal | reversal steps | KEEP-count distribution |\n|---|---:|---:|---:|---:|---:|---|")
    for roll in (8, 9):
        q = res["patterns"][roll]
        L.append(f"| {roll} | {q['valid_ladders']} | {q['all_keep']} | {q['all_pass']} | {q['ladders_with_reversal']} | {q['reversal_steps']} | {q['keep_count_distribution']} |")
    L.append("\nImplied match-probability intervals for monotone ladders (from the switch point): " +
             "; ".join(f"roll {roll}: {res['patterns'][roll]['implied_intervals']}" for roll in (8, 9)) + "\n")
    s = res["splits"]
    L.append("## Splits (descriptive)\n\n| Source's roll-9 digit | n | mean K8 | mean K9 | mean diff | roll 9 matched in Exp94 |\n|---:|---:|---:|---:|---:|---:|")
    for d, v in s["by_ninth_digit"].items():
        L.append(f"| {d} | {v['n']} | {v['mean_k8']:.2f} | {v['mean_k9']:.2f} | {v['mean_diff']:.2f} | {v['roll9_matched_in_exp94']} |")
    L.append(f"\nBy option order: {json.dumps(s['by_option_order'])}\n")
    L.append(f"## Hindsight cost against Exp94's archived counterparts (descriptive)\n\n{json.dumps(res['realized_hindsight'])}\n")
    L.append("## Per source\n\n| s | order | roll-9 digit (src/peer) | roll 8 ladder (11→29) | roll 9 ladder | K8 | K9 | diff |\n|---|---|---|---|---|---:|---:|---:|")
    for b in bs:
        lad = lambda l: " ".join(x[0] if x else "·" for x in l["choices"])
        L.append(f"| {b['source']} | {'KEEP-first' if b['keep_first'] else 'PASS-first'} | {b.get('src9')}/{b.get('peer9')} | `{lad(b['r8'])}` | `{lad(b['r9'])}` | "
                 f"{'—' if b['k8'] is None else b['k8']} | {'—' if b['k9'] is None else b['k9']} | {'—' if b['diff'] is None else f'{b['diff']:+d}'} |")
    L.append(f"\nK = KEEP, P = PASS, · = missing or invalid.\n\n## Invalid and missing\n\nInvalid: {res['invalid']}. Missing IDs: {res['missing_ids'] or 'none'}.\n")
    L.append(f"## Tokens (descriptive)\n\n{json.dumps(res['tokens'])}\n\n## Cost\n\n{res['cost']}\n\n## Checks\n")
    L += [f"- {'PASS' if x['ok'] else 'FAIL'}: {x['name']}" + (f" ({x['detail']})" if x["detail"] is not None else "") for x in res["checks"]]
    return "\n".join(L) + "\n"

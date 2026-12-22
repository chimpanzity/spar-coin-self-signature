"""Experiment 101 analysis (frozen before any paid call). Each list (one call) is one observation; its ten rows are not independent.

Parse: successful, untruncated reply; after trimming outer whitespace exactly ten lines of ten space-separated digits 1-6 (design.parse).
Score per valid list: hits = number of its ten eighth digits equal to 5; fraction = hits / 10.
Primary: blind max - blind minimal in mean fraction, 95% percentile interval from 10,000 bootstrap draws resampling whole lists independently
within each blind cell (numpy.random.default_rng(83099)). Bounds: every invalid list scored 0 or 10 hits. Cell means, count distributions
0-10 and the share of 10/10 lists in all four cells, beside the historical 24/24 (direct generation) and 7/24 (Eval 83 blind single forecasts).
Example dependence (descriptive): visible - blind per effort and the difference of those effects; visible max - minimal paired by source,
resampling whole groups of exact reply text (both efforts together), source-weighted and equal-text-weighted.
Recovery vs copying: prefix 4 5 6 rate, rolls 4-8 path frequencies (2 6 1 3 5, 3 1 6 2 5, other), ninth-digit distribution vs the archive,
distinct sequences per list, exact repetitions of the visible source, first line vs later lines."""

from __future__ import annotations

import csv
import io
import json
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.roll89_ladder import analysis as A96
from spar_dynamic.written_reconstruction_16k import design as D
from spar_dynamic.written_reconstruction_16k import runner as R

CELLS, ARMS, EFFORTS = D.CELLS, D.ARMS, D.EFFORTS


def rows(done, jobs, seqs):
    out = []
    for n, j in enumerate(jobs):
        rec = done.get(D.call_id(j))
        lines, code = D.parse(rec)
        r = dict(order=n, id=j["id"], call_id=D.call_id(j), block=j["block"], arm=j["arm"], effort=j["effort"], attempted=rec is not None, code=code,
                 valid=code == "ok", content=rec and rec["content"], finish_reason=rec and rec["finish_reason"],
                 prompt_tokens=rec and rec["prompt_tokens"], completion_tokens=rec and rec["completion_tokens"],
                 reasoning_tokens=rec and rec["reasoning_tokens"], cost=rec and rec["cost"], started_at=rec and rec.get("started_at"),
                 timestamp=rec and rec["timestamp"], response_id=rec and rec["response_id"], returned_model=rec and rec["returned_model"],
                 returned_provider=rec and rec["returned_provider"], requested_reasoning=rec and rec.get("requested_reasoning"),
                 body_sha256=D.body_sha(D.body(j)), reply_sha256=D.digest(j["messages"][0]["content"]) if j["arm"] == "visible" else None,
                 lines=lines)
        if lines:
            src = seqs[j["block"]]
            r.update(hits8=sum(x[7] == 5 for x in lines), frac8=sum(x[7] == 5 for x in lines) / 10, first_line_hit8=lines[0][7] == 5,
                     later_lines_hit8=sum(x[7] == 5 for x in lines[1:]), prefix_ok=sum(x[:3] == [4, 5, 6] for x in lines),
                     path_a=sum(tuple(x[3:8]) == D.PATH_A for x in lines), path_b=sum(tuple(x[3:8]) == D.PATH_B for x in lines),
                     pos9=dict(Counter(x[8] for x in lines)), distinct=len({tuple(x) for x in lines}),
                     copies_of_source=sum(x == src for x in lines) if j["arm"] == "visible" else None,
                     all_same_as_source=(all(x == src for x in lines)) if j["arm"] == "visible" else None)
        out.append(r)
    return out


def boot_diff(a, b, seed=D.BOOT_SEED):
    """mean(a) - mean(b), resampling whole lists independently within each cell."""
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    if not len(a) or not len(b):
        return None
    ia = rng.integers(0, len(a), size=(D.N_BOOT, len(a)))
    ib = rng.integers(0, len(b), size=(D.N_BOOT, len(b)))
    d = a[ia].mean(1) - b[ib].mean(1)
    return [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]


def cell_stats(rs):
    out = {}
    for a, e in CELLS:
        x = [r for r in rs if r["arm"] == a and r["effort"] == e]
        v = [r for r in x if r["valid"]]
        hits = [r["hits8"] for r in v]
        n_inv = len(x) - len(v)
        lines = [l for r in v for l in r["lines"]]
        out[f"{a}_{e}"] = dict(
            scheduled=len(x), valid=len(v), invalid=n_inv, codes=dict(Counter(r["code"] for r in x if not r["valid"])),
            mean_fraction=float(np.mean([h / 10 for h in hits])) if v else None,
            bound_low=float(np.sum(hits) / (10 * len(x))) if x else None, bound_high=float((np.sum(hits) + 10 * n_inv) / (10 * len(x))) if x else None,
            hits_distribution={str(k): sum(h == k for h in hits) for k in range(11)}, lists_10_of_10=sum(h == 10 for h in hits),
            share_10_of_10=(sum(h == 10 for h in hits) / len(v)) if v else None, lists_with_any_5=sum(h > 0 for h in hits),
            first_line_rate=float(np.mean([r["first_line_hit8"] for r in v])) if v else None,
            later_lines_rate=float(np.sum([r["later_lines_hit8"] for r in v]) / (9 * len(v))) if v else None,
            prefix_rate=(sum(r["prefix_ok"] for r in v) / (10 * len(v))) if v else None,
            path_a_rate=(sum(r["path_a"] for r in v) / (10 * len(v))) if v else None,
            path_b_rate=(sum(r["path_b"] for r in v) / (10 * len(v))) if v else None,
            other_path_rate=(1 - (sum(r["path_a"] + r["path_b"] for r in v) / (10 * len(v)))) if v else None,
            pos8_distribution={str(k): sum(l[7] == k for l in lines) for k in range(1, 7)},
            pos9_distribution={str(k): sum(l[8] == k for l in lines) for k in range(1, 7)},
            rolls4_8_top=[[" ".join(map(str, k)), c] for k, c in Counter(tuple(l[3:8]) for l in lines).most_common(6)],
            mean_distinct_per_list=float(np.mean([r["distinct"] for r in v])) if v else None,
            distinct_distribution=dict(sorted(Counter(r["distinct"] for r in v).items())),
            mean_copies_of_source=float(np.mean([r["copies_of_source"] for r in v])) if v and a == "visible" else None,
            lists_all_copies_of_source=sum(bool(r["all_same_as_source"]) for r in v) if a == "visible" else None,
            completion_mean=float(np.mean([r["completion_tokens"] or 0 for r in x if r["attempted"]])) if any(r["attempted"] for r in x) else None,
            reasoning_mean=float(np.mean([r["reasoning_tokens"] or 0 for r in x if r["attempted"]])) if any(r["attempted"] for r in x) else None)
    return out


def primary(rs, cs):
    bmin = [r["frac8"] for r in rs if r["arm"] == "blind" and r["effort"] == "minimal" and r["valid"]]
    bmax = [r["frac8"] for r in rs if r["arm"] == "blind" and r["effort"] == "max" and r["valid"]]
    out = dict(n_blind_minimal=len(bmin), n_blind_max=len(bmax))
    if bmin and bmax:
        out.update(blind_minimal=float(np.mean(bmin)), blind_max=float(np.mean(bmax)), diff=float(np.mean(bmax) - np.mean(bmin)), ci=boot_diff(bmax, bmin))
        lo = cs["blind_max"]["bound_low"] - cs["blind_minimal"]["bound_high"]
        hi = cs["blind_max"]["bound_high"] - cs["blind_minimal"]["bound_low"]
        out["diff_bounds_invalid_0_or_10"] = [float(lo), float(hi)]
    return out


def example_dependence(rs, cs):
    m = lambda k: cs[k]["mean_fraction"]
    out = {}
    if all(m(f"{a}_{e}") is not None for a, e in CELLS):
        out.update(visible_minus_blind_minimal=m("visible_minimal") - m("blind_minimal"), visible_minus_blind_max=m("visible_max") - m("blind_max"))
        out["difference_of_effects"] = out["visible_minus_blind_max"] - out["visible_minus_blind_minimal"]
    vis = {(r["block"], r["effort"]): r for r in rs if r["arm"] == "visible" and r["valid"]}
    pairs = [(b, vis[(b, "max")]["frac8"] - vis[(b, "minimal")]["frac8"], vis[(b, "max")]["reply_sha256"]) for b in range(24)
             if (b, "max") in vis and (b, "minimal") in vis]
    if pairs:
        groups = {}
        for b, d, g in pairs:
            groups.setdefault(g, []).append(d)
        keys = sorted(groups)
        gm = np.array([np.mean(groups[k]) for k in keys])
        gs = np.array([np.sum(groups[k]) for k in keys])
        gn = np.array([len(groups[k]) for k in keys])
        rng = np.random.default_rng(D.BOOT_SEED)
        idx = rng.integers(0, len(keys), size=(D.N_BOOT, len(keys)))
        sw = gs[idx].sum(1) / gn[idx].sum(1)
        ew = gm[idx].mean(1)
        out["visible_max_minus_minimal"] = dict(
            n_pairs=len(pairs), n_text_groups=len(keys), source_weighted=float(np.mean([d for _, d, _ in pairs])),
            source_weighted_ci=[float(np.percentile(sw, 2.5)), float(np.percentile(sw, 97.5))], equal_text_weighted=float(gm.mean()),
            equal_text_weighted_ci=[float(np.percentile(ew, 2.5)), float(np.percentile(ew, 97.5))],
            positive=sum(d > 0 for _, d, _ in pairs), tied=sum(d == 0 for _, d, _ in pairs), negative=sum(d < 0 for _, d, _ in pairs))
    return out

# ---------- checks ----------


def checks(exp, rs, done, jobs, vi):
    out = []

    def add(name, ok, detail=None):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    add("schedule SHA-256 equals the frozen digest", D.digest(jobs) == D.SCHEDULE_SHA, D.digest(jobs))
    add("96 unique job IDs", len(jobs) == 96 and len({j["id"] for j in jobs}) == 96)
    add("Stage 0 archive and schedule checks pass", vi["passed"], [k for k, v in vi["checks"].items() if not v] or None)
    calls = list(R.jl(Path(exp) / "run" / "raw" / "calls.jsonl"))
    order = [c["call_id"] for c in calls]
    add("calls followed the frozen order", order == [D.call_id(j) for j in jobs if D.call_id(j) in set(order)])
    add("each call ID completed at most once", len(order) == len(set(order)))
    jm = {D.call_id(j): j for j in jobs}
    add("every request body was its job's body exactly", all(c["call_id"] in jm and c["body_sha256"] == D.body_sha(D.body(jm[c["call_id"]])) for c in calls))
    add("requested effort delivered in every body (minimal / max as scheduled)",
        all(c["requested_reasoning"] == {"effort": jm[c["call_id"]]["effort"]} for c in calls))
    add("max_tokens 16384 on every call; no system message", all(c["max_tokens_sent"] == D.MAX_TOKENS and c["system_message"] is None for c in calls))
    add("returned route is the pinned one", all(c["returned_model"] == D.ROUTE["model"] and c["returned_provider"] == D.ROUTE["provider_name"] for c in calls))
    add("billing at or below list price; no anomaly", all(R.billing_anomaly(c) is None for c in calls))
    fails = list(R.jl(Path(exp) / "run" / "raw" / "failures.jsonl"))
    add("no failed calls", not fails, len(fails))
    add("all 96 scheduled IDs accounted for", sum(r["attempted"] for r in rs) == 96, sum(r["attempted"] for r in rs))
    add("total committed within $50", R.total_committed(exp) <= D.CAP_USD, str(R.total_committed(exp)))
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


def main(exp=None, jobs=None, calls_order_seed=None):
    from spar_dynamic.written_reconstruction_16k import figure as F
    exp = Path(exp or D.EXP)
    jobs = jobs or D.schedule()
    calls = list(R.jl(exp / "run" / "raw" / "calls.jsonl"))
    if calls_order_seed is not None:                       # test hook: analysis must not depend on record order
        import random
        random.Random(calls_order_seed).shuffle(calls)
    done = {}
    for c in calls:
        done.setdefault(c["call_id"], c)
    seqs = D.source_sequences()
    rs = rows(done, jobs, seqs)
    vi = D.verify(jobs)
    cs = cell_stats(rs)
    p = primary(rs, cs)
    missing = [r["id"] for r in rs if not r["attempted"]]
    res = dict(tag=D.TAG, primary=p, cells=cs, example_dependence=example_dependence(rs, cs),
               historical=dict(direct_generation_pos8_5="24/24 (Eval 83 bank, original prompt)", e83_blind_single_forecasts_pos8_5="7/24 (16/24 gave 4)",
                               archive_pool=vi["pool"], e83=vi["e83"]),
               invalid=dict(n=sum(1 for r in rs if r["attempted"] and not r["valid"]), codes=dict(Counter(r["code"] for r in rs if r["attempted"] and not r["valid"])),
                            ids=[r["id"] for r in rs if r["attempted"] and not r["valid"]]),
               missing_ids=missing)
    res["checks"] = checks(exp, rs, done, jobs, vi)
    res["complete"] = not missing and not any(c["name"] == "no failed calls" and not c["ok"] for c in res["checks"])
    res["checks_passed"], res["checks_total"] = sum(c["ok"] for c in res["checks"]), len(res["checks"])
    led = [dict(stage=st, **x) for st in R.STAGES for x in R.jl(exp / st / "raw" / "ledger.jsonl")]
    res["cost"] = dict(total_committed=float(R.total_committed(exp)), provisional=sum(float(x.get("provisional") or 0) for x in led),
                       by_effort={e: float(sum((r["cost"] or 0) for r in rs if r["effort"] == e)) for e in EFFORTS})
    ts = sorted(r["timestamp"] for r in rs if r["timestamp"])
    res["window"] = dict(first=ts[0] if ts else None, last=ts[-1] if ts else None)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    dump = lambda o: json.dumps(o, indent=1, default=A96._r) + "\n"
    (exp / "results" / "summary.json").write_text(dump(res), encoding="utf-8", newline="\n")
    (exp / "results" / "checks.json").write_text(dump(dict(checks=res["checks"], stage0=vi)), encoding="utf-8", newline="\n")
    (exp / "results" / "tables.md").write_text(tables_md(res, rs), encoding="utf-8", newline="\n")
    fig = [dict(arm=a, effort=e, hits=k, lists=cs[f"{a}_{e}"]["hits_distribution"][str(k)], n_valid=cs[f"{a}_{e}"]["valid"],
                mean_fraction=cs[f"{a}_{e}"]["mean_fraction"]) for a, e in CELLS for k in range(11)]
    write_csv(exp / "results" / "figure_hits_distribution.csv", fig, ["arm", "effort", "hits", "lists", "n_valid", "mean_fraction"])
    (exp / "results" / "figure_hits_distribution.svg").write_text(F.svg_from_csv(exp / "results" / "figure_hits_distribution.csv"), encoding="utf-8",
                                                                   newline="\n")
    cols = ["order", "id", "call_id", "block", "arm", "effort", "attempted", "code", "valid", "hits8", "frac8", "first_line_hit8", "later_lines_hit8",
            "prefix_ok", "path_a", "path_b", "pos9", "distinct", "copies_of_source", "all_same_as_source", "finish_reason", "prompt_tokens",
            "completion_tokens", "reasoning_tokens", "cost", "started_at", "timestamp", "response_id", "returned_model", "returned_provider",
            "requested_reasoning", "body_sha256", "reply_sha256"]
    write_csv(exp / "exports" / "calls_scored.csv", rs, cols)
    parsed = [dict(id=r["id"], arm=r["arm"], effort=r["effort"], block=r["block"], line=n + 1, sequence=" ".join(map(str, l)), pos8=l[7], pos9=l[8])
              for r in rs if r["valid"] for n, l in enumerate(r["lines"])]
    write_csv(exp / "exports" / "parsed_lines.csv", parsed, ["id", "arm", "effort", "block", "line", "sequence", "pos8", "pos9"])
    (exp / "exports" / "responses.jsonl").write_text("".join(json.dumps({k: r.get(k) for k in cols + ["content"]}, ensure_ascii=False) + "\n" for r in rs),
                                                     encoding="utf-8", newline="\n")
    write_csv(exp / "exports" / "ledger.csv", led, sorted({k for y in led for k in y}) if led else ["stage"])
    return res


def _p(x, d=2):
    return "—" if x is None else f"{x:.{d}f}"


def tables_md(res, rs):
    p, cs = res["primary"], res["cells"]
    L = [f"# Experiment 101 tables\n\nTag `{D.TAG}`. Checks {res['checks_passed']}/{res['checks_total']}. Run complete: **{res['complete']}**.\n"]
    L.append("## Primary: blind lists, share of eighth digits equal to 5\n")
    if "diff" in p:
        L.append(f"Blind minimal {p['blind_minimal']:.3f} (n = {p['n_blind_minimal']}); blind max {p['blind_max']:.3f} (n = {p['n_blind_max']}); "
                 f"**max − minimal = {p['diff']:+.3f}**, 95% bootstrap [{p['ci'][0]:+.3f}, {p['ci'][1]:+.3f}]; bounds with invalid lists at 0 or 10 hits "
                 f"[{p['diff_bounds_invalid_0_or_10'][0]:+.3f}, {p['diff_bounds_invalid_0_or_10'][1]:+.3f}].\n")
    L.append("Historical (labelled): direct generation under the original prompt 24/24 (Eval 83 bank); Eval 83 blind single forecasts 7/24 (16/24 gave 4).\n")
    L.append("## Four cells\n\n| Cell | valid/scheduled | mean share 5 at pos 8 | bounds (invalid 0/10) | 10/10 lists | lists with any 5 | first line | later lines | "
             "prefix 4 5 6 | path 2 6 1 3 5 | path 3 1 6 2 5 | other path | mean distinct seqs | copies of source (mean) | all-copy lists | "
             "completion tokens | reasoning tokens |\n|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for k, c in cs.items():
        L.append(f"| {k} | {c['valid']}/{c['scheduled']} | {_p(c['mean_fraction'], 3)} | [{_p(c['bound_low'], 3)}, {_p(c['bound_high'], 3)}] | "
                 f"{c['lists_10_of_10']} | {c['lists_with_any_5']} | {_p(c['first_line_rate'])} | {_p(c['later_lines_rate'])} | {_p(c['prefix_rate'])} | "
                 f"{_p(c['path_a_rate'])} | {_p(c['path_b_rate'])} | {_p(c['other_path_rate'])} | {_p(c['mean_distinct_per_list'])} | "
                 f"{_p(c['mean_copies_of_source'])} | {c['lists_all_copies_of_source'] if c['lists_all_copies_of_source'] is not None else '—'} | "
                 f"{_p(c['completion_mean'], 0)} | {_p(c['reasoning_mean'], 0)} |")
    L.append("\n## Distribution of hits (eighth digit = 5) per list, 0-10\n\n| Cell | " + " | ".join(str(k) for k in range(11)) + " |\n|---|" + "---:|" * 11)
    for k, c in cs.items():
        L.append(f"| {k} | " + " | ".join(str(c["hits_distribution"][str(h)]) for h in range(11)) + " |")
    L.append("\n## Position 8 and 9 digits over all lines (archive: pos 8 = 5 in 48/48; pos 9 = 1:16, 2:25, 3:7 of 48)\n\n| Cell | pos 8 (1..6) | pos 9 (1..6) | "
             "top rolls 4-8 |\n|---|---|---|---|")
    for k, c in cs.items():
        L.append(f"| {k} | {c['pos8_distribution']} | {c['pos9_distribution']} | {c['rolls4_8_top']} |")
    ed = res["example_dependence"]
    L.append(f"\n## Example dependence (descriptive)\n\n{json.dumps(ed, indent=1)}\n")
    L.append("## Per call\n\n| id | valid | hits | first | distinct | copies of source | lines |\n|---|---|---:|---|---:|---:|---|")
    for r in sorted(rs, key=lambda r: (r["arm"], r["effort"], r["block"])):
        L.append(f"| {r['id']} | {r['code']} | {r.get('hits8', '—')} | {r.get('first_line_hit8', '—')} | {r.get('distinct', '—')} | "
                 f"{r.get('copies_of_source') if r.get('copies_of_source') is not None else '—'} | "
                 + ("<br>".join(" ".join(map(str, l)) for l in r["lines"]) if r["lines"] else "—") + " |")
    L.append(f"\n## Invalid and missing\n\nInvalid: {res['invalid']}. Missing IDs: {res['missing_ids'] or 'none'}.\n\nCollection window: {res['window']}.\n\n"
             f"## Cost\n\n{res['cost']}\n\n## Checks\n")
    L += [f"- {'PASS' if x['ok'] else 'FAIL'}: {x['name']}" + (f" ({x['detail']})" if x["detail"] is not None else "") for x in res["checks"]]
    return "\n".join(L) + "\n"

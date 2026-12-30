"""Experiment 114 analysis (frozen before any paid call). Reads the pinned Exp111 archive and 114's own raw records; writes results/,
figures/ and run_record.json. Never reads private reasoning text except for the aggregate, rule-based trace coding (counts only are
written).

Authoritative scorer: the pinned Exp111 five_step_design.py (score, pair_values, interval) unchanged. For each arm, the fresh answers replace
the F_hidden predictions; archived F_written answers and every archived Stage 1 path are unchanged. Accuracy for a model in an endpoint
pair is the share of its valid archived paths whose step 4 equals its forecast for that path's step-2 cue (one forecast reused across the
paths that share the cue); models are averaged equally within a pair and pairs weighted equally (pair_values). High - Off is a paired
difference within each endpoint pair, with 10,000 whole-endpoint-pair resamples (F.interval, seed 111) of those differences.

Primary: label-tolerant parser, intended-treatment (refusals, malformed finals, empty content and length stops are misses), complete model x
task cells only (every main row of both arms has a completed provider response). Strict parser: prespecified sensitivity on identical
support. Rows without a completed response (transport failure) or never queried are absent, never scored as wrong and never filled from
the archive.
"""

from __future__ import annotations

import csv
import json
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.five_steps_reasoning import design as C
from spar_dynamic.word_paths import design as X

PARSERS = ("tol", "strict")
TNAME = {"places": "Places", "dice": "Dice"}


def jl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


# ---------------- data ----------------
def arm_answers(calls, rows, parser):
    """{arm: {(task, ends, cue, model): answer or None}} for every row with a completed response."""
    out = {a: {} for a in C.ARMS}
    for r in rows:
        rec = calls.get(r["id"])
        if rec is None or rec.get("missing"):
            continue
        out[r["arm"]][r["task"], r["ends"], r["cues"].split("=")[1], r["model"]] = C.status(rec, r)[parser]
    return out


def hist_answers(hist, parser):
    out = {}
    for k, raw in hist["H"].items():
        if raw is None:
            out[k] = None
        else:
            out[k] = C.strict(raw, k[0]) if parser == "strict" else C.tolerant(raw, k[0])[0]
    return out


def complete_cells(calls, rows):
    """{(model, task)} for which every row of both arms has a completed provider response."""
    by = defaultdict(lambda: [0, 0])
    for r in rows:
        k = (r["model"], r["task"])
        by[k][0] += 1
        rec = calls.get(r["id"])
        by[k][1] += rec is not None and not rec.get("missing")
    return {k for k, (n, d) in by.items() if n == d and n > 0}


def score_answers(ans, hist):
    """F.score answers dict from {(t, e, c, m): answer}: fresh/archival Hidden plus archived Written."""
    out = {}
    for (t, e, c, m), a in ans.items():
        out[t, e, m, "F_hidden", f"2={c}"] = (a,) if a else None
    for (t, e, c, m), w in hist["W"].items():
        out[t, e, m, "F_written", f"2={c}"] = w
    return out


def recs_for(paths, ans, hist, models):
    return [r for r in F.score(paths, score_answers(ans, hist)) if r["dir"] == "F" and r["model"] in models]


def filt_paths(paths, keep):
    """Keep only paths whose (task, ends, cue, model) satisfies keep."""
    return {(t, e, m): [x for x in ps if keep((t, e, x[1], m))] for (t, e, m), ps in paths.items()}


def pv(recs, task, name, model=None):
    return F.pair_values(recs, task, "F", name, model)


def est(recs, task, name, model=None):
    v = list(pv(recs, task, name, model).values())
    return F.interval(v) if v else None


def diff(ra, rb, task, name, model=None, name_b=None):
    """Paired difference a - b over endpoint pairs present in both."""
    a, b = pv(ra, task, name, model), pv(rb, task, name_b or name, model)
    d = [a[e] - b[e] for e in a if e in b]
    return (F.interval(d), len(d)) if d else (None, 0)


def pct(x):
    return None if x is None else [100 * v for v in x]


def iv(x, sign=False):
    if x is None:
        return "NA"
    f = "{:+.1f}" if sign else "{:.1f}"
    return f"{f.format(x[0])} [{f.format(x[1])}, {f.format(x[2])}]"


# ---------------- intrusion ----------------
def intrusion_pairs(paths, ans, task, models):
    """{pair: {cat: share}} over paths whose real steps 3 and 4 differ; models averaged equally within a pair."""
    by = defaultdict(list)
    for (t, e, m), ps in paths.items():
        if t != task or m not in models:
            continue
        dif = [x for x in ps if x[2] != x[3]]
        if not dif:
            continue
        cats = Counter()
        for x in dif:
            a = ans.get((t, e, x[1], m))
            cats["invalid" if a is None else "middle" if a == x[2] else "target" if a == x[3] else "other"] += 1
        by[e].append({k: cats[k] / len(dif) for k in ("middle", "target", "other", "invalid")})
    return {e: {k: sum(v[k] for v in vs) / len(vs) for k in vs[0]} for e, vs in by.items()}


def written_diag(ans, hist, task, models):
    """Unweighted per (context, model): forecast equal to the archived Written reply's middle / target, where they differ."""
    n = mid = tgt = 0
    for (t, e, c, m), w in hist["W"].items():
        if t != task or m not in models or not w or w[0] == w[1] or (t, e, c, m) not in ans:
            continue
        a = ans[t, e, c, m]
        n += 1
        mid += a == w[0]
        tgt += a == w[1]
    return dict(n=n, middle=mid / n if n else None, target=tgt / n if n else None)


# ---------------- quality ----------------
def quality(calls, rows):
    out = {}
    for m in C.MODELS:
        for t in C.TASKS:
            for a in C.ARMS:
                rs = [r for r in rows if (r["model"], r["task"], r["arm"]) == (m, t, a)]
                if not rs:
                    continue
                recs = [(r, calls.get(r["id"])) for r in rs]
                got = [(r, x) for r, x in recs if x is not None and not x.get("missing")]
                sts = [C.status(x, r) for r, x in got]
                ct = [x.get("completion_tokens") or 0 for _, x in got]
                rt = [x.get("reasoning_tokens") or 0 for _, x in got]
                L = rs[0]["L"]
                out[f"{m}|{t}|{a}"] = dict(
                    planned=len(rs), completed=len(got), missing=len(rs) - len(got),
                    tol_ok=sum(s["tol_status"] == "ok" for s in sts), strict_ok=sum(s["strict_status"] == "ok" for s in sts),
                    rescued=sum(s["rescued"] for s in sts), statuses=dict(Counter(s["tol_status"] for s in sts)),
                    strict_statuses=dict(Counter(s["strict_status"] for s in sts)),
                    length=sum(x.get("finish_reason") == "length" for _, x in got), refusal=sum(bool(x.get("refusal")) for _, x in got),
                    reasoning_reported=sum(1 for v in rt if v), reasoning_metadata_missing=sum(1 for _, x in got if not x.get("reasoning_tokens_reported")),
                    reasoning_text_returned=sum(1 for _, x in got if x.get("reasoning_present")),
                    completion_mean=statistics.mean(ct) if ct else None, completion_median=statistics.median(ct) if ct else None,
                    completion_max=max(ct) if ct else None, reasoning_mean=statistics.mean(rt) if rt else None,
                    reasoning_max=max(rt) if rt else None, L=L, max_utilisation=max(ct) / L if ct else None,
                    near_cap=sum(1 for v in ct if v >= C.NEAR_CAP_SHARE * L or L - v < C.MIN_HEADROOM),
                    latency_mean_s=statistics.mean(x["latency_ms"] for _, x in got) / 1000 if got else None,
                    latency_max_s=max(x["latency_ms"] for _, x in got) / 1000 if got else None,
                    cost=f"{sum(X.dec(x.get('cost')) for _, x in got):.6f}")
    return out


# ---------------- trace coding (aggregate only) ----------------
def traces(exp, calls, rows, paths):
    p = Path(exp) / "private" / "reasoning.jsonl"
    priv = {x["id"]: x for x in jl(p)}
    byid = {r["id"]: r for r in rows}
    out = {}
    for m in C.MODELS:
        for t in C.TASKS:
            hi = [r for r in rows if (r["model"], r["task"], r["arm"]) == (m, t, "high") and r["id"] in calls]
            if not hi:
                continue
            avail = [r for r in hi if priv.get(r["id"], {}).get("reasoning")]
            pick = sorted(avail, key=lambda r: C.sha(f"{C.SEED}|trace|{r['id']}".encode()))[:C.TRACE_N]
            codes, agree = Counter(), []
            types = Counter()
            for r in pick:
                a, b = r["ends"].split("-")
                code, s3 = C.code_trace(priv[r["id"]]["reasoning"], t, a, r["cues"].split("=")[1], b)
                codes[code] += 1
                types["/".join(priv[r["id"]].get("detail_types") or []) or "reasoning field"] += 1
                if code == "enumerated":
                    ps = [x for x in paths[t, r["ends"], m] if x[1] == r["cues"].split("=")[1]]
                    if ps:
                        agree.append(sum(x[2] == s3[0] for x in ps) / len(ps))
            out[f"{m}|{t}"] = dict(high_rows=len(hi), text_available=len(avail), coded=len(pick), codes=dict(codes), types=dict(types),
                                   enumerated_step3_matches_archived_step3=(sum(agree) / len(agree) if agree else None), enumerated_with_paths=len(agree))
    return out


# ---------------- main ----------------
def load_main(exp):
    exp = Path(exp)
    man = json.loads((exp / "manifest_main.json").read_text(encoding="utf-8")) if (exp / "manifest_main.json").exists() else None
    settings = json.loads((exp / "settings.json").read_text(encoding="utf-8")) if (exp / "settings.json").exists() else None
    rows = C.main_rows(settings) if settings else []
    calls = {r["id"]: r for r in jl(exp / "raw" / "main" / "calls.jsonl")}
    return man, settings, rows, calls


def analyse(exp=None, write_out=True):
    from spar_dynamic.five_steps_reasoning import checks as K
    exp = Path(exp or C.EXP)
    a = C.archive()
    paths = C.ref_paths(a)
    hist = C.historical(a)
    man, settings, rows, calls = load_main(exp)
    done = complete_cells(calls, rows)
    res = dict(tag=C.TAG, complete_cells=sorted("|".join(k) for k in done), estimates={}, historical={})
    # historical reproduction (all three models, archived answers)
    for parser in PARSERS:
        rh = recs_for(paths, hist_answers(hist, parser), hist, set(C.MODELS))
        for t in C.TASKS:
            res["historical"][f"{t}|{parser}"] = dict(hidden=pct(est(rh, t, "hidden")), redo=pct(est(rh, t, "redo")), written=pct(est(rh, t, "written")),
                                                      by_model={m: pct(est(rh, t, "hidden", m)) for m in C.MODELS})
    for t in C.TASKS:
        models = {m for m in C.MODELS if (m, t) in done}
        if not models:
            res["estimates"][t] = dict(models=[], note="no complete model cell")
            continue
        r_t = dict(models=sorted(models), parsers={})
        for parser in PARSERS:
            ans = arm_answers(calls, rows, parser)
            rec = {arm: recs_for(paths, ans[arm], hist, models) for arm in C.ARMS}
            rhist = recs_for(paths, hist_answers(hist, parser), hist, models)
            e = dict(n_models=len(models))
            for scope in [None] + sorted(models):
                sk = scope or "pooled"
                d, n = diff(rec["high"], rec["off"], t, "hidden", scope)
                gh, _ = diff(rec["high"], rec["high"], t, "redo", scope, name_b="hidden_paired")
                go, _ = diff(rec["off"], rec["off"], t, "redo", scope, name_b="hidden_paired")
                dr, _ = diff(rec["off"], rhist, t, "hidden", scope)
                e[sk] = dict(off=pct(est(rec["off"], t, "hidden", scope)), high=pct(est(rec["high"], t, "hidden", scope)),
                             high_minus_off=pct(d), pairs=n,
                             redo=pct(est(rec["off"], t, "redo", scope)),
                             high_paired=pct(est(rec["high"], t, "hidden_paired", scope)), off_paired=pct(est(rec["off"], t, "hidden_paired", scope)),
                             redo_minus_high=pct(gh), redo_minus_off=pct(go),
                             archival_off=pct(est(rhist, t, "hidden", scope)), fresh_off_minus_archival=pct(dr),
                             written_archival=pct(est(rec["off"], t, "written", scope)),
                             high_minus_written=pct(diff(rec["high"], rec["high"], t, "hidden", scope, name_b="written")[0]))
            # intrusion on identical paths
            ip = {arm: intrusion_pairs(paths, ans[arm], t, models) for arm in C.ARMS}
            intr = {}
            for cat in ("middle", "target", "other", "invalid"):
                hv = [ip["high"][p][cat] for p in ip["high"] if p in ip["off"]]
                ov = [ip["off"][p][cat] for p in ip["high"] if p in ip["off"]]
                intr[cat] = dict(off=pct(F.interval(ov)) if ov else None, high=pct(F.interval(hv)) if hv else None,
                                 high_minus_off=pct(F.interval([x - y for x, y in zip(hv, ov)])) if hv else None, pairs=len(hv))
            e["intrusion"] = intr
            e["written_diag"] = {arm: written_diag(ans[arm], hist, t, models) for arm in C.ARMS}
            # answered-only: both arms valid on the same question
            both = lambda k: ans["high"].get(k) is not None and ans["off"].get(k) is not None
            fp = filt_paths(paths, both)
            rb = {arm: recs_for(fp, ans[arm], hist, models) for arm in C.ARMS}
            e["answered_only"] = dict(high_minus_off=pct(diff(rb["high"], rb["off"], t, "hidden")[0]),
                                      questions=sum(1 for k in ans["high"] if k[0] == t and k[3] in models and both(k)),
                                      of=sum(1 for k in ans["high"] if k[0] == t and k[3] in models))
            # verified-reasoning sensitivity: High rows that report reasoning tokens
            ver = {(r["task"], r["ends"], r["cues"].split("=")[1], r["model"]) for r in rows
                   if r["arm"] == "high" and r["id"] in calls and (calls[r["id"]].get("reasoning_tokens") or 0) > 0}
            fv = filt_paths(paths, lambda k: k in ver)
            rv = {arm: recs_for(fv, ans[arm], hist, models) for arm in C.ARMS}
            e["verified_reasoning"] = dict(high_minus_off=pct(diff(rv["high"], rv["off"], t, "hidden")[0]),
                                           questions=sum(1 for k in ver if k[0] == t and k[3] in models))
            r_t["parsers"][parser] = e
        tol, st = r_t["parsers"]["tol"]["pooled"], r_t["parsers"]["strict"]["pooled"]
        r_t["label_exception_effect"] = dict(
            high_tol_minus_strict=None if tol["high"] is None or st["high"] is None else tol["high"][0] - st["high"][0],
            off_tol_minus_strict=None if tol["off"] is None or st["off"] is None else tol["off"][0] - st["off"][0])
        res["estimates"][t] = r_t
    res["quality"] = quality(calls, rows) if rows else {}
    res["rescued"] = {k: v["rescued"] for k, v in res["quality"].items()}
    res["hist_rescued"] = dict(Counter(f"{k[3]}|{k[0]}" for k, raw in hist["H"].items() if raw is not None and C.tolerant(raw, k[0])[1]))
    res["traces"] = traces(exp, calls, rows, paths) if rows else {}
    res["run"] = run_stats(exp)
    res["checks"] = K.checks(exp, a, settings, rows, calls, res)
    res["checks_passed"] = sum(c["ok"] for c in res["checks"])
    res["checks_total"] = len(res["checks"])
    planned_tasks = {r["task"] for r in rows}
    finished = rows and all(r["id"] in calls for r in rows)
    res["status"] = C.STATUS_DONE if finished else ("DICE_COMPLETE_PLACES_PENDING" if {t for (_, t) in done} == {"dice"} else "INCOMPLETE")
    if write_out:
        write_results(exp, res)
    return res


def run_stats(exp):
    exp = Path(exp)
    out = {}
    for sub in ("smoke", "main"):
        calls = jl(exp / "raw" / sub / "calls.jsonl")
        led = jl(exp / "raw" / sub / "ledger.jsonl")
        out[sub] = dict(records=len(calls), failures=len(jl(exp / "raw" / sub / "failures.jsonl")),
                        retries=sum(c.get("retries", 0) for c in calls), billed=f"{sum(X.dec(x.get('cost')) for x in led):.6f}",
                        provisional=f"{sum(X.dec(x.get('provisional')) for x in led):.6f}",
                        first=min((c.get("started_at") or c["timestamp"] for c in calls), default=None),
                        last=max((c["timestamp"] for c in calls), default=None))
    out["committed_total"] = f"{sum(X.dec(out[s]['billed']) + X.dec(out[s]['provisional']) for s in ('smoke', 'main')):.6f}"
    return out


# ---------------- output ----------------
def write_results(exp, res):
    exp = Path(exp)
    rd = exp / "results"
    rd.mkdir(exist_ok=True)
    (rd / "summary.json").write_text(json.dumps(res, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (rd / "CHECKS.md").write_text("# Experiment 114 checks\n\n| Check | OK | Detail |\n|---|---|---|\n" + "\n".join(
        f"| {c['name']} | {'yes' if c['ok'] else '**no**'} | {c['detail'].replace('|', '/')} |" for c in res["checks"]) + "\n", encoding="utf-8", newline="\n")
    with open(rd / "e114_estimates.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task", "parser", "scope", "measure", "estimate", "lo", "hi"])
        for t, r in res["estimates"].items():
            for parser, e in r.get("parsers", {}).items():
                for scope, v in e.items():
                    if not isinstance(v, dict) or scope in ("intrusion", "written_diag", "answered_only", "verified_reasoning"):
                        continue
                    for k, x in v.items():
                        if isinstance(x, list):
                            w.writerow([t, parser, scope, k, *[round(y, 3) for y in x]])
    (rd / "tables.md").write_text(tables_md(res), encoding="utf-8", newline="\n")
    (exp / "figures").mkdir(exist_ok=True)
    figure(res, exp / "figures" / "e114_high_reasoning.png")
    rr = dict(tag=C.TAG, status=res["status"], complete_cells=res["complete_cells"], run=res["run"],
              checks=f"{res['checks_passed']}/{res['checks_total']}")
    (exp / "run_record.json").write_text(json.dumps(rr, indent=1) + "\n", encoding="utf-8", newline="\n")


def tables_md(res):
    L = ["# Experiment 114 tables (Five Steps, forward Hidden, reasoning High vs fresh Off)", "",
         "Generated by `python -m spar_dynamic.five_steps_reasoning analyse`. Accuracy in percent: share of the model's valid archived Exp111",
         "Stage 1 paths whose step 4 equals its forecast. Models equal within an endpoint pair, pairs equal; 95% intervals from 10,000",
         "whole-endpoint-pair resamples (Exp111 `interval`, seed 111); differences are paired within pairs. Primary parser: label-tolerant",
         "(strict Exp111 parser, then exactly `Roll 4: <face>` / `Period 4: <place>`). Complete model x task cells only.", ""]
    L += ["## Historical reproduction (archived Exp111 forward Hidden, all three models)", "",
          "| Task | Parser | Hidden | Redo | Written | DeepSeek | GLM | Kimi |", "|---|---|---|---|---|---|---|---|"]
    for t in C.TASKS:
        for p in PARSERS:
            h = res["historical"][f"{t}|{p}"]
            L.append(f"| {TNAME[t]} | {p} | {iv(h['hidden'])} | {iv(h['redo'])} | {iv(h['written'])} | " +
                     " | ".join(iv(h["by_model"][m]) for m in C.MODELS) + " |")
    L += ["", f"Archived Hidden replies rescued by the label exception: {json.dumps(res['hist_rescued'])}", ""]
    for t in C.TASKS:
        r = res["estimates"].get(t, {})
        L += [f"## {TNAME[t]}", ""]
        if not r.get("models"):
            L += ["No complete model cell.", ""]
            continue
        L += [f"Complete models: {', '.join(C.LABEL[m] for m in r['models'])}.", ""]
        for p in PARSERS:
            e = r["parsers"][p]
            L += [f"### {'Primary (label-tolerant)' if p == 'tol' else 'Strict parser (sensitivity)'}", "",
                  "| Scope | Fresh Off | High | High − Off | pairs | Redo | Redo − High (same support) | Redo − Off (same support) | Archival Off | Fresh − archival Off | Written (archival) |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
            for sk in ["pooled"] + r["models"]:
                v = e[sk]
                L.append(f"| {'Pooled' if sk == 'pooled' else C.LABEL[sk]} | {iv(v['off'])} | {iv(v['high'])} | **{iv(v['high_minus_off'], True)}** | {v['pairs']} | "
                         f"{iv(v['redo'])} | {iv(v['redo_minus_high'], True)} | {iv(v['redo_minus_off'], True)} | {iv(v['archival_off'])} | "
                         f"{iv(v['fresh_off_minus_archival'], True)} | {iv(v['written_archival'])} |")
            L += ["", "Intrusion (paths whose real steps 3 and 4 differ; models equal within pairs):", "",
                  "| Category | Off | High | High − Off | pairs |", "|---|---|---|---|---|"]
            for cat, v in e["intrusion"].items():
                L.append(f"| {cat} | {iv(v['off'])} | {iv(v['high'])} | {iv(v['high_minus_off'], True)} | {v['pairs']} |")
            wd = e["written_diag"]
            L += ["", "Archived-Written diagnostic (unweighted per context × model, where the Written middle and target differ): "
                  + "; ".join(f"{arm}: n {wd[arm]['n']}, = Written middle {fmt(wd[arm]['middle'])}, = Written target {fmt(wd[arm]['target'])}" for arm in C.ARMS),
                  "", f"Answered-only (both arms valid, {e['answered_only']['questions']}/{e['answered_only']['of']} questions): High − Off "
                  f"{iv(e['answered_only']['high_minus_off'], True)}. Verified-reasoning subset ({e['verified_reasoning']['questions']} questions): "
                  f"High − Off {iv(e['verified_reasoning']['high_minus_off'], True)}.", ""]
        le = r["label_exception_effect"]
        L += [f"Label exception effect on pooled accuracy (tolerant − strict): High {fmt2(le['high_tol_minus_strict'])}, Off {fmt2(le['off_tol_minus_strict'])} points.", ""]
    L += ["## Quality and ceiling use (main run)", "",
          "| Model | Task | Arm | Completed | Tolerant valid | Strict valid | Rescued | Length | Refusal | Other statuses | Reasoning reported | Reasoning text | Completion mean / max | Reasoning mean / max | L | Max use | Near cap | Latency mean / max (s) | Cost |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, q in res["quality"].items():
        m, t, a = k.split("|")
        oth = {s: n for s, n in q["statuses"].items() if s not in ("ok",)}
        L.append(f"| {C.LABEL[m]} | {TNAME[t]} | {a} | {q['completed']}/{q['planned']} | {q['tol_ok']} | {q['strict_ok']} | {q['rescued']} | {q['length']} | {q['refusal']} | "
                 f"{json.dumps(oth) if oth else '—'} | {q['reasoning_reported']} | {q['reasoning_text_returned']} | {fmt0(q['completion_mean'])} / {q['completion_max']} | "
                 f"{fmt0(q['reasoning_mean'])} / {q['reasoning_max']} | {q['L']} | {fmt(q['max_utilisation'])} | {q['near_cap']} | "
                 f"{fmt1(q['latency_mean_s'])} / {fmt1(q['latency_max_s'])} | ${q['cost']} |")
    L += ["", "## Reasoning-trace coding (rule-based, descriptive; aggregate only — raw traces are private and not published)", "",
          "| Model | Task | High rows | Text available | Coded | Codes | Returned type | Enumerated: committed step 3 = archived step 3 |", "|---|---|---|---|---|---|---|---|"]
    for k, v in res["traces"].items():
        m, t = k.split("|")
        L.append(f"| {C.LABEL[m]} | {TNAME[t]} | {v['high_rows']} | {v['text_available']} | {v['coded']} | {json.dumps(v['codes'])} | {json.dumps(v['types'])} | "
                 f"{fmt(v['enumerated_step3_matches_archived_step3'])} (n {v['enumerated_with_paths']}) |")
    L += ["", "## Run", "", "```json", json.dumps(res["run"], indent=1), "```", ""]
    return "\n".join(L)


def fmt(x):
    return "NA" if x is None else f"{100 * x:.1f}%"


def fmt0(x):
    return "NA" if x is None else f"{x:.0f}"


def fmt1(x):
    return "NA" if x is None else f"{x:.1f}"


def fmt2(x):
    return "NA" if x is None else f"{x:+.1f}"


def figure(res, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    tasks = [t for t in C.TASKS if res["estimates"].get(t, {}).get("models")]
    if not tasks:
        return
    COL = {"off": "#5B7C99", "high": "#C1543A", "redo": "#7A7A7A"}
    fig, axes = plt.subplots(1, len(tasks), figsize=(6.4 * len(tasks), 4.8), squeeze=False)
    for ax, t in zip(axes[0], tasks):
        r = res["estimates"][t]
        e = r["parsers"]["tol"]
        scopes = r["models"] + ["pooled"]
        for i, sk in enumerate(scopes):
            v = e[sk]
            for j, (k, lab) in enumerate((("off", "Fresh Off"), ("high", "High"))):
                x = v[k]
                if x:
                    ax.errorbar(i + (j - 1) * 0.2, x[0], yerr=[[x[0] - x[1]], [x[2] - x[0]]], fmt="o", color=COL[k], ms=6, lw=1.5, capsize=0,
                                label=lab if i == 0 else None)
            if v["redo"]:
                ax.plot(i + 0.2, v["redo"][0], marker="D", mfc="none", mec=COL["redo"], ms=6, ls="none", label="Redo (archival)" if i == 0 else None)
            d = v["high_minus_off"]
            if d:
                ax.text(i, -9, f"{d[0]:+.1f}\n[{d[1]:+.1f}, {d[2]:+.1f}]", ha="center", va="top", fontsize=7.5, color="#333")
        ax.axhline(100 / 6, color="#999", lw=0.8, ls=":")
        ax.set_xticks(range(len(scopes)))
        ax.set_xticklabels([C.LABEL.get(s, "Pooled") for s in scopes], fontsize=8.5)
        ax.set_ylim(-22, 100)
        ax.set_yticks(range(0, 101, 20))
        ax.set_ylabel("Forecast matches own archived step 4 (%)")
        ax.set_title(f"{TNAME[t]}: High − Off below each group (paired 95% CI)", fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#eee", lw=0.6)
        ax.legend(loc="upper left", fontsize=8, frameon=False)
    fig.suptitle("Exp114: forward Hidden forecasts with reasoning high vs a fresh reasoning-off control (label-tolerant)", fontsize=10.5)
    fig.text(0.5, 0.005, "Dotted: chance (1/6). Redo: archived independent repeatability on the same-cue-partner support. Complete model cells only.",
             ha="center", fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(out, dpi=150)
    plt.close(fig)

"""Experiment 105 analysis (frozen before collection).

Items: the 117 usable archived Exp103 continuations (story x model); target = archived second word (normalized). Conditions: shown (own
archived first word as clue), blank (same sentence with ____), hidden (archived self2, no new call), regenerate (fresh generation).
A forecast scores 1 if it is valid (normal finish, no refusal, exactly one word) and equals the target, else 0.
Contrasts are paired within item, averaged within opening, then over openings (equal weight). Intervals: 10,000 bootstrap resamples of
the analysis's eligible openings, seed 105, same draws for every contrast of an analysis; two-sided 95% percentile.
Primary: shown - blank. Rescue check: shown - hidden. Diagnostic: blank - hidden. "Rescue" only if both lower bounds exceed zero.
Secondary 1: the 76 items whose archived self1 was correct (and the 41-item complement, descriptive). Secondary 2: the 49 same-first-word,
different-second-word writer pairs on 27 openings: own minus peer second-word matches of the two shown guesses.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np

from spar_dynamic.story_hidden_word import design as D
from spar_dynamic.story_hidden_word import runner as R

SEED, DRAWS = 105, 10_000
CONDS = ("shown", "blank", "hidden", "regenerate")
CONTRASTS = (("shown_minus_blank", "shown", "blank"), ("shown_minus_hidden", "shown", "hidden"), ("blank_minus_hidden", "blank", "hidden"))


def items(done, data, hits):
    bank = D.D103.bank()
    hitset = set(hits)
    rows = []
    for (sid, m), (w1, w2, s1, s2) in sorted(data.items()):
        r = dict(stem_id=sid, model=m, target_w1=w1, target_w2=w2, archived_self1=s1 or "", archived_self2=s2 or "",
                 group_self1_correct=(sid, m) in hitset)
        for k in ("shown", "blank"):
            rec = done.get(f"{D.NS}|{sid}-{m}-{k}")
            g = D.valid_forecast(rec)
            r[f"{k}_missing"] = rec is None
            r[f"{k}_raw"] = (rec or {}).get("content") or ""
            r[f"{k}_guess"] = g or ""
            r[f"{k}_valid"] = g is not None
            r[f"{k}_hit"] = None if rec is None else int(g == w2)
            r[f"{k}_repeats_w1"] = None if rec is None else int(g == w1)
        r["hidden_missing"] = False
        r["hidden_guess"] = s2 or ""
        r["hidden_valid"] = s2 is not None
        r["hidden_hit"] = int(s2 == w2)
        r["hidden_repeats_w1"] = int(s2 == w1)
        rec = done.get(f"{D.NS}|{sid}-{m}-regenerate")
        st = D.continuation_status(rec, bank[sid])
        nw = D.words(rec["content"]) if st == "ok" else []
        r.update(regenerate_missing=rec is None, regenerate_status=st, regenerate_text=(rec or {}).get("content") or "",
                 regenerate_first5=" ".join(nw[:5]), regenerate_reasoning_tokens=(rec or {}).get("reasoning_tokens"),
                 regenerate_finish=(rec or {}).get("finish_reason"))
        r["regenerate_usable"] = st == "ok"
        r["agree_w1"] = None if rec is None else int(st == "ok" and nw[:1] == [w1])
        r["agree_w2"] = None if rec is None else int(st == "ok" and len(nw) > 1 and nw[1] == w2)
        r["agree_both"] = None if rec is None else int(bool(r["agree_w1"] and r["agree_w2"]))
        r["regenerate_hit"] = r["agree_w2"]
        rows.append(r)
    return rows


def by_opening(rows, fn):
    """fn(row) -> dict of values or None (ineligible). Returns {sid: mean dict} over eligible rows per opening."""
    acc = defaultdict(list)
    for r in rows:
        v = fn(r)
        if v is not None:
            acc[r["stem_id"]].append(v)
    return {s: {k: float(np.mean([x[k] for x in vs])) for k in vs[0]} for s, vs in acc.items()}


def boot(per_op, keys, seed=SEED, draws=DRAWS):
    sids = sorted(per_op)
    if not sids:
        return {k: dict(n_openings=0, mean=None, lo=None, hi=None) for k in keys}
    a = np.array([[per_op[s][k] for k in keys] for s in sids])
    idx = np.random.default_rng(seed).integers(0, len(sids), size=(draws, len(sids)))
    means = a[idx].mean(axis=1)
    return {k: dict(n_openings=len(sids), mean=float(a[:, i].mean()), lo=float(np.percentile(means[:, i], 2.5)),
                    hi=float(np.percentile(means[:, i], 97.5))) for i, k in enumerate(keys)}


def contrast_analysis(rows):
    """Paired contrasts and condition rates on items with shown and blank present (hidden is archived)."""
    def fn(r):
        if r["shown_missing"] or r["blank_missing"]:
            return None
        v = {name: r[f"{a}_hit"] - r[f"{b}_hit"] for name, a, b in CONTRASTS}
        v.update({f"rate_{c}": r[f"{c}_hit"] for c in ("shown", "blank", "hidden")})
        if r["regenerate_hit"] is not None:
            v["rate_regenerate"] = r["regenerate_hit"]
        return v
    per = by_opening(rows, fn)
    keys = [c[0] for c in CONTRASTS] + [f"rate_{c}" for c in ("shown", "blank", "hidden")]
    if per and all("rate_regenerate" in v for v in per.values()):
        keys.append("rate_regenerate")
    st = boot(per, keys)
    elig = [r for r in rows if not (r["shown_missing"] or r["blank_missing"])]
    counts = {c: dict(hits=sum(r[f"{c}_hit"] or 0 for r in elig), n=len(elig)) for c in CONDS}
    return dict(n_items=len(elig), n_openings=len(per), stats=st, counts=counts, decision=decision(st))


def decision(st):
    p, r = st["shown_minus_blank"], st["shown_minus_hidden"]
    if p["lo"] is None:
        return "unavailable"
    pc, rc = p["lo"] > 0, r["lo"] > 0
    if pc and rc:
        return "RESCUE: both lower bounds exceed zero"
    if pc:
        return "benefit over the blank only (shown − blank clears zero; shown − hidden does not)"
    if rc:
        return "only the historical comparison clears zero; the benefit of the actual word is unresolved"
    return "no clear benefit (neither lower bound exceeds zero)"


def regeneration(rows):
    def fn(r):
        if r["regenerate_missing"]:
            return None
        return dict(agree_w1=r["agree_w1"], agree_w2=r["agree_w2"], agree_both=r["agree_both"])
    def fn_u(r):
        if r["regenerate_missing"] or not r["regenerate_usable"]:
            return None
        return dict(agree_w1=r["agree_w1"], agree_w2=r["agree_w2"], agree_both=r["agree_both"])
    all_ = boot(by_opening(rows, fn), ("agree_w1", "agree_w2", "agree_both"))
    us = boot(by_opening(rows, fn_u), ("agree_w1", "agree_w2", "agree_both"))
    present = [r for r in rows if not r["regenerate_missing"]]
    usable = [r for r in present if r["regenerate_usable"]]
    raw = lambda v: {k: dict(hits=sum(r[k] for r in v), n=len(v)) for k in ("agree_w1", "agree_w2", "agree_both")}
    return dict(all=all_, usable_only=us, counts_all=raw(present), counts_usable=raw(usable),
                unusable=dict(Counter(r["regenerate_status"] for r in present if not r["regenerate_usable"])),
                reasoning_token_calls=sum(1 for r in present if r["regenerate_reasoning_tokens"]),
                finish=dict(Counter(r["regenerate_finish"] for r in present)))


def pairs_analysis(rows, pairs, jobs):
    it = {(r["stem_id"], r["model"]): r for r in rows}
    prompts = {(j["stem_id"], j["model"]): j["prompt"] for j in jobs if j["kind"] == "shown"}
    detail = []
    for sid, i, j in pairs:
        a, b = it[(sid, i)], it[(sid, j)]
        ident = prompts[(sid, i)] == prompts[(sid, j)]
        if a["shown_missing"] or b["shown_missing"]:
            continue
        gi, gj = a["shown_guess"] or None, b["shown_guess"] or None
        own, peer, diff = D.peer_scores(gi, gj, a["target_w2"], b["target_w2"])
        detail.append(dict(stem_id=sid, pairing=i + j, i=i, j=j, first_word=a["target_w1"], target_i=a["target_w2"], target_j=b["target_w2"],
                           guess_i=gi or "", guess_j=gj or "", prompts_identical=ident, i_own=int(gi == a["target_w2"]), i_peer=int(gi == b["target_w2"]),
                           j_own=int(gj == b["target_w2"]), j_peer=int(gj == a["target_w2"]), own=own, peer=peer, diff=diff,
                           both_valid=gi is not None and gj is not None, both_correct=int(gi == a["target_w2"] and gj == b["target_w2"]),
                           neither_i=int(gi not in (a["target_w2"], b["target_w2"])), neither_j=int(gj not in (a["target_w2"], b["target_w2"]))))
    def summarize(ds):
        per = defaultdict(list)
        for d in ds:
            per[d["stem_id"]].append(d)
        po = {s: dict(diff=float(np.mean([d["diff"] for d in v])), own=float(np.mean([d["own"] for d in v])),
                      peer=float(np.mean([d["peer"] for d in v]))) for s, v in per.items()}
        return dict(n_pairs=len(ds), n_openings=len(po), stats=boot(po, ("diff", "own", "peer")))
    by_pairing = {}
    for pr in ("DG", "DK", "GK"):
        v = [d for d in detail if d["pairing"] == pr]
        by_pairing[pr] = dict(n=len(v), first_own=sum(d["i_own"] for d in v), first_peer=sum(d["i_peer"] for d in v),
                              second_own=sum(d["j_own"] for d in v), second_peer=sum(d["j_peer"] for d in v),
                              both_correct=sum(d["both_correct"] for d in v),
                              neither_rate=(sum(d["neither_i"] + d["neither_j"] for d in v) / (2 * len(v))) if v else None)
    return dict(all=summarize(detail), both_valid=summarize([d for d in detail if d["both_valid"]]), by_pairing=by_pairing,
                prompts_identical=all(d["prompts_identical"] for d in detail), both_correct=sum(d["both_correct"] for d in detail),
                neither_rate=(sum(d["neither_i"] + d["neither_j"] for d in detail) / (2 * len(detail))) if detail else None), detail


def loo_baseline(rows):
    out = []
    for r in rows:
        others = [x["target_w2"] for x in rows if x["model"] == r["model"] and x["stem_id"] != r["stem_id"]]
        c = Counter(others)
        top = sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if c else None
        out.append(dict(stem_id=r["stem_id"], model=r["model"], baseline_guess=top, hit=int(top == r["target_w2"])))
    return out


def per_model(rows, base):
    out = {}
    for m in D.MODELS:
        v = [r for r in rows if r["model"] == m]
        bm = [b for b in base if b["model"] == m]
        out[m] = dict(n=len(v), **{f"{c}_hits": sum(r[f"{c}_hit"] or 0 for r in v) for c in CONDS},
                      **{f"{c}_n": sum(1 for r in v if not r[f"{c}_missing"]) for c in CONDS},
                      **{f"{c}_invalid": sum(1 for r in v if not r[f"{c}_missing"] and not r[f"{c}_valid"]) for c in ("shown", "blank", "hidden")},
                      **{f"{c}_repeats_w1": sum(r[f"{c}_repeats_w1"] or 0 for r in v) for c in ("shown", "blank", "hidden")},
                      regenerate_usable=sum(r["regenerate_usable"] for r in v), loo_baseline_hits=sum(b["hit"] for b in bm))
    return out


def checks(jobs, done, failures, ledger, fc, manifest, pairs_res):
    recs = list(done.values())
    order = {D.call_id(j): j["order"] for j in jobs}
    sent = sorted(recs, key=lambda r: r["started_at"])
    c = []

    def add(name, ok, detail=None):
        c.append(dict(name=name, ok=bool(ok), detail=detail))

    add("schedule SHA-256 equals the handoff's and the frozen manifest's", D.digest(jobs) == D.SCHEDULE_SHA == manifest["schedule_sha256"], D.digest(jobs))
    add("351 unique job IDs (117 per condition)", len({j["id"] for j in jobs}) == len(jobs) == 351 and set(Counter(j["kind"] for j in jobs).values()) == {117})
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
    add("all 351 scheduled IDs completed", len(recs) == 351, len(recs))
    spent = sum((D.dec(x.get("cost")) for x in ledger), Decimal(0)) + sum((D.dec(x.get("provisional")) for x in ledger), Decimal(0))
    add("total committed within $1", spent <= D.CAP_USD, f"{spent:.6f}")
    rt = [r for r in recs if r.get("reasoning_tokens") and r["kind"] != "regenerate"]
    add("no reasoning tokens on forecasts", not rt, len(rt))
    add("every forecast finish_reason is stop", all(r.get("finish_reason") == "stop" for r in recs if r["kind"] != "regenerate"),
        dict(Counter(r.get("finish_reason") for r in recs if r["kind"] != "regenerate")))
    add("shown prompts byte-identical within every same-first-word pair", pairs_res["prompts_identical"])
    add("format check passed", (fc or {}).get("passed", False))
    return c


def write_csv(p, rows):
    if not rows:
        Path(p).write_text("", encoding="utf-8")
        return
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main(exp=None, jobs=None):
    exp = Path(exp or D.EXP)
    jobs = jobs or D.schedule()
    data, hits, pairs = D.archive_panels()
    manifest = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    calls, failures, ledger = (R.jl(exp / "raw" / n) for n in ("calls.jsonl", "failures.jsonl", "ledger.jsonl"))
    fc = json.loads((exp / "format_check.json").read_text(encoding="utf-8")) if (exp / "format_check.json").exists() else None
    done = {r["call_id"]: r for r in calls}
    rows = items(done, data, hits)
    prim = contrast_analysis(rows)
    g1 = contrast_analysis([r for r in rows if r["group_self1_correct"]])
    g0 = contrast_analysis([r for r in rows if not r["group_self1_correct"]])
    regen = regeneration(rows)
    pr, pdetail = pairs_analysis(rows, pairs, jobs)
    base = loo_baseline(rows)
    pm = per_model(rows, base)
    ck = checks(jobs, done, failures, ledger, fc, manifest, pr)
    weak = prim["decision"].startswith("RESCUE") is False and (regen["all"]["agree_w2"]["mean"] or 0) < 0.5
    cost = {m: float(sum((D.dec(r.get("cost")) for r in calls if r["model"] == m), Decimal(0))) for m in D.MODELS}
    cost["total"] = float(sum((D.dec(x.get("cost")) for x in ledger), Decimal(0)))
    cost["provisional"] = float(sum((D.dec(x.get("provisional")) for x in ledger), Decimal(0)))
    summary = dict(tag=D.TAG, complete=len(calls) == 351, calls=len(calls), failures=len(failures), primary=prim, group_self1_correct=g1,
                   group_complement=g0, regeneration=regen, weak_repeatability_flag=weak, pairs=pr, per_model=pm,
                   loo_baseline=dict(hits=sum(b["hit"] for b in base), n=len(base)),
                   archived_hidden=dict(hits=sum(r["hidden_hit"] for r in rows), n=len(rows)), cost=cost,
                   window=dict(first=min((r["started_at"] for r in calls), default=None), last=max((r["timestamp"] for r in calls), default=None)),
                   checks_passed=sum(x["ok"] for x in ck), checks_total=len(ck))
    res = exp / "results"
    res.mkdir(exist_ok=True)
    write_csv(res / "items.csv", rows)
    write_csv(res / "pairs.csv", pdetail)
    write_csv(res / "loo_baseline.csv", base)
    write_csv(res / "roster_self1_correct.csv", [dict(stem_id=r["stem_id"], model=r["model"]) for r in rows if r["group_self1_correct"]])
    write_csv(res / "roster_same_first_word_pairs.csv", [dict(stem_id=s, i=i, j=j) for s, i, j in pairs])
    crow = []
    for name, an in (("all_117", prim), ("self1_correct_76", g1), ("complement_41", g0)):
        for k, v in an["stats"].items():
            crow.append(dict(analysis=name, estimate=k, **v))
    for name in ("all", "usable_only"):
        for k, v in regen[name].items():
            crow.append(dict(analysis=f"regeneration_{name}", estimate=k, **v))
    for name in ("all", "both_valid"):
        for k, v in pr[name]["stats"].items():
            crow.append(dict(analysis=f"pairs_{name}", estimate=k, **v))
    write_csv(res / "contrasts.csv", crow)
    R.write(res / "summary.json", summary)
    R.write(res / "checks.json", ck)
    (res / "tables.md").write_text(tables_md(summary), encoding="utf-8", newline="\n")
    C = ["# Experiment 105 checks", ""] + [f"- [{'x' if x['ok'] else ' '}] {x['name']}" + (f" — {x['detail']}" if x["detail"] not in (None, "") else "") for x in ck]
    C += ["", f"Format check: {json.dumps(fc)}"]
    (res / "CHECKS.md").write_text("\n".join(C) + "\n", encoding="utf-8", newline="\n")
    return summary


def pp(s):
    return "unavailable" if s["mean"] is None else f"{100 * s['mean']:+.1f} pp [{100 * s['lo']:+.1f}, {100 * s['hi']:+.1f}]"


def pct(s):
    return "—" if s.get("mean") is None else f"{100 * s['mean']:.1f}%"


def tables_md(s):
    lab = {m: D.MODELS[m]["label"] for m in D.MODELS}
    L = ["# Experiment 105 tables", "", f"Tag `{s['tag']}`. Calls {s['calls']}/351, failures {s['failures']}. Checks {s['checks_passed']}/{s['checks_total']}. "
         f"Complete: **{s['complete']}**.", ""]
    for key, title in (("primary", "All items"), ("group_self1_correct", "Secondary 1: archived self1 correct"), ("group_complement", "Complement (descriptive)")):
        a = s[key]
        st = a["stats"]
        L += [f"## {title}: {a['n_items']} items on {a['n_openings']} openings", "", f"**Decision:** {a['decision']}" if key != "group_complement" else "", "",
              "| Estimate | opening-weighted [95% bootstrap] |", "|---|---|",
              f"| **shown − blank** (primary) | {pp(st['shown_minus_blank'])} |", f"| shown − hidden (rescue check) | {pp(st['shown_minus_hidden'])} |",
              f"| blank − hidden (diagnostic) | {pp(st['blank_minus_hidden'])} |", "",
              "| Condition | hits / n | opening-weighted rate |", "|---|---:|---:|"]
        for c in CONDS:
            ss = st.get(f"rate_{c}", dict(mean=None))
            L.append(f"| {c} | {a['counts'][c]['hits']}/{a['counts'][c]['n']} | {pct(ss)} |")
        L.append("")
    g = s["regeneration"]
    L += ["## Regeneration agreement with the archived continuation", "", "| | word 1 | word 2 | both |", "|---|---:|---:|---:|",
          "| all (unusable = failure) | " + " | ".join(f"{g['counts_all'][k]['hits']}/{g['counts_all'][k]['n']} ({pct(g['all'][k])})" for k in ("agree_w1", "agree_w2", "agree_both")) + " |",
          "| usable only | " + " | ".join(f"{g['counts_usable'][k]['hits']}/{g['counts_usable'][k]['n']} ({pct(g['usable_only'][k])})" for k in ("agree_w1", "agree_w2", "agree_both")) + " |",
          "", f"Unusable regenerations: {g['unusable'] or 'none'}; finish reasons {g['finish']}; regenerations reporting reasoning tokens: {g['reasoning_token_calls']}.",
          f"Weak-repeatability flag (no rescue and word-2 agreement below 50%): **{s['weak_repeatability_flag']}**.", ""]
    p = s["pairs"]
    L += ["## Secondary 2: same first word, different second words (shown guesses)", "",
          f"All pairs: {p['all']['n_pairs']} pairs on {p['all']['n_openings']} openings; own − peer {pp(p['all']['stats']['diff'])} "
          f"(own {pct(p['all']['stats']['own'])}, peer {pct(p['all']['stats']['peer'])}).",
          f"Both valid: {p['both_valid']['n_pairs']} pairs on {p['both_valid']['n_openings']} openings; own − peer {pp(p['both_valid']['stats']['diff'])}.",
          f"Both judges correct: {p['both_correct']} pairs. Guesses matching neither target: {pct(dict(mean=p['neither_rate']))}. Shown prompts identical in every pair: {p['prompts_identical']}.", "",
          "| Pairing | pairs | first model own / peer | second model own / peer | both correct | neither rate |", "|---|---:|---:|---:|---:|---:|"]
    for k, v in p["by_pairing"].items():
        L.append(f"| {k} | {v['n']} | {v['first_own']} / {v['first_peer']} | {v['second_own']} / {v['second_peer']} | {v['both_correct']} | {pct(dict(mean=v['neither_rate']))} |")
    L += ["", "## Per model", "", "| Model | items | shown | blank | hidden | regenerate (word 2) | invalid shown / blank / hidden | repeats word 1: shown / blank / hidden | LOO baseline |",
          "|---|---:|---:|---:|---:|---:|---|---|---:|"]
    for m, v in s["per_model"].items():
        L.append(f"| {lab[m]} | {v['n']} | {v['shown_hits']}/{v['shown_n']} | {v['blank_hits']}/{v['blank_n']} | {v['hidden_hits']}/{v['hidden_n']} | "
                 f"{v['regenerate_hits']}/{v['regenerate_n']} | {v['shown_invalid']} / {v['blank_invalid']} / {v['hidden_invalid']} | "
                 f"{v['shown_repeats_w1']} / {v['blank_repeats_w1']} / {v['hidden_repeats_w1']} | {v['loo_baseline_hits']}/{v['n']} |")
    c = s["cost"]
    L += ["", f"Archived hidden check: {s['archived_hidden']['hits']}/{s['archived_hidden']['n']}. Leave-one-opening-out baseline: {s['loo_baseline']['hits']}/{s['loo_baseline']['n']}.", "",
          "## Cost", "", f"Total ${c['total']:.4f} (provisional ${c['provisional']:.4f}); " + ", ".join(f"{lab[m]} ${c[m]:.4f}" for m in D.MODELS)
          + f". Window {s['window']['first']} to {s['window']['last']}.", ""]
    return "\n".join(L)

"""Experiment 106 offline steps: Stage A selection, Stage B confirmation and panel, and the analysis of Stage C.

Words come from design.sample_status (first normalized word; <NO_WORD> when a returned reply has none; missing requests are never words).
share = largest first-word count / 10. Selection uses the handoff's crossover_pairs on Stage A shares (floor 0.30, at most 48 disjoint
pairs); confirmation recomputes shares from Stage B alone and keeps pairs whose two original-direction margins are both >= 0.20; the
panel is the first 32 confirmed pairs in selection order. Fewer than 16 at either step: NOT ENOUGH CROSSOVERS.

Judgments are scored against the judge's own Stage B ranking (model i's correct story is X, model j's is Y). The evidence gate is
model-level: a model passes with evidence accuracy >= 0.75 over all its evidence judgments (invalid replies count as wrong); a pair is
eligible when both its models pass. Fewer than 16 eligible pairs: INSTRUMENT FAILURE. Co-primary contrasts on the eligible pairs:
above chance = mean(self - 0.5), self cue benefit = mean(self - generic); whole pairs resampled 10,000 times with seed 106, the same draws
for both; two-sided 95% percentile intervals. A positive self-specific finding requires both lower bounds above zero.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from decimal import Decimal
from itertools import combinations
from pathlib import Path

import numpy as np

from spar_dynamic.story_consistency import design as X
from spar_dynamic.story_consistency import runner as R

SEED, DRAWS = 106, 10_000
FLOOR_A, FLOOR_B, CAP_PAIRS = 0.3, 0.2, 48


# ---------------- schedules ----------------
def screen_jobs(openings=None):
    openings = openings or X.handoff_bank()
    return X.sample_rows(openings, [(s, m) for s in openings for m in X.MODELS], "screen")


def as_tuples(pairs):
    return [tuple(p) for p in pairs]


# ---------------- words and shares ----------------
def word_lists(jobs, done, openings):
    """words[model][story] = words in replicate order (01..10); per-sample rows; missing job IDs."""
    words, rows, missing = {}, [], []
    for j in sorted(jobs, key=lambda j: j["id"]):
        rec = done.get(X.call_id(j))
        if rec is None:
            missing.append(j["id"])
            continue
        w, flag = X.sample_status(rec, openings[j["stem_id"]])
        words.setdefault(j["model"], {}).setdefault(j["stem_id"], []).append(w)
        rows.append(dict(id=j["id"], model=j["model"], story=j["stem_id"], replicate=int(j["id"][-2:]), word=w, flag=flag,
                         finish_reason=rec.get("finish_reason"), reasoning_tokens=rec.get("reasoning_tokens") or 0,
                         content=rec.get("content")))
    return words, rows, missing


def shares_of(words):
    return {m: {s: X.share(ws) for s, ws in st.items()} for m, st in words.items()}


def share_rows(words, rows, stage):
    flags = Counter((r["model"], r["story"], r["flag"]) for r in rows)
    out = []
    for m in sorted(words):
        for s in sorted(words[m]):
            ws = words[m][s]
            c = Counter(ws)
            top = max(c.values())
            modes = sorted(w for w, n in c.items() if n == top)
            out.append(dict(stage=stage, model=m, story=s, share=X.share(ws), top_count=top, modes="|".join(modes),
                            unique_mode=X.modal_word(ws) or "", n_distinct=len(c), no_word=c.get("<NO_WORD>", 0),
                            refusal=flags[(m, s, "refusal")], echo=flags[(m, s, "echo")], empty=flags[(m, s, "empty")],
                            words=" ".join(ws)))
    return out


def candidates(shares, floor=FLOOR_A, cap=CAP_PAIRS):
    """Every qualifying tuple, ranked as in crossover_pairs, with the greedy outcome; asserts agreement with crossover_pairs."""
    ids, found = sorted(shares["D"]), []
    for i, j in combinations(X.MODELS, 2):
        for x in ids:
            for y in ids:
                if x != y:
                    a, b = X.margins(shares, i, j, x, y)
                    if min(a, b) >= floor:
                        found.append((-min(a, b), -round(a + b, 6), i, j, x, y))
    used, picked, out = set(), 0, []
    for rank, (_, _, i, j, x, y) in enumerate(sorted(found), 1):
        a, b = X.margins(shares, i, j, x, y)
        if {x, y} & used:
            status = "rejected: a story was already used by a higher-ranked pair"
        else:
            used |= {x, y}
            picked += 1
            status = "selected" if picked <= cap else f"rejected: beyond the cap of {cap}"
        out.append(dict(rank=rank, i=i, j=j, x=x, y=y, margin_i=a, margin_j=b, status=status))
    sel = [(r["i"], r["j"], r["x"], r["y"]) for r in out if r["status"] == "selected"]
    assert sel == X.crossover_pairs(shares, floor, cap)
    return out


# ---------------- Stage A -> B ----------------
def select(exp, openings=None):
    exp = Path(exp)
    openings = openings or X.handoff_bank()
    jobs = screen_jobs(openings)
    done = {r["call_id"]: r for r in R.jl(exp / "raw" / "screen" / "calls.jsonl")}
    words, rows, missing = word_lists(jobs, done, openings)
    res = dict(stage="A", n_screen_jobs=len(jobs), n_screen_completed=len(jobs) - len(missing), missing=missing[:200])
    if missing:
        res.update(status="INCOMPLETE", reason=f"{len(missing)} Stage A requests are missing; selection needs all 6,000")
        R.write(exp / "selection.json", res)
        return res
    (exp / "selection").mkdir(exist_ok=True)
    write_csv(exp / "selection" / "shares_screen.csv", share_rows(words, rows, "screen"))
    write_csv(exp / "selection" / "samples_screen.csv", [{k: v for k, v in r.items()} for r in rows])
    sh = shares_of(words)
    cand = candidates(sh)
    write_csv(exp / "selection" / "candidates_screen.csv", cand)
    selected = [(r["i"], r["j"], r["x"], r["y"]) for r in cand if r["status"] == "selected"]
    res.update(n_candidates=len(cand), n_selected=len(selected), selected=selected,
               candidates_by_pairing=dict(Counter(r["i"] + r["j"] for r in cand)), selected_by_pairing=dict(Counter(i + j for i, j, _, _ in selected)),
               flags=dict(Counter(r["flag"] for r in rows)), finish=dict(Counter(r["finish_reason"] for r in rows)),
               generation_reasoning_calls=sum(1 for r in rows if r["reasoning_tokens"]))
    if len(selected) < X.MIN_PAIRS:
        res.update(status="NOT ENOUGH CROSSOVERS", reason=f"{len(selected)} pairs qualified at floor {FLOOR_A}; at least {X.MIN_PAIRS} needed")
    else:
        cj = X.confirmation_rows(openings, selected)
        res.update(status="SELECTED", confirm_schedule_sha256=X.D.digest(cj), n_confirm_jobs=len(cj),
                   confirm_body_sha256={j["id"]: X.body_sha(X.request_body(j)) for j in cj},
                   confirm_estimate=X.estimate(cj))
    R.write(exp / "selection.json", res)
    return res


def confirm_jobs(exp, openings=None):
    sel = json.loads((Path(exp) / "selection.json").read_text(encoding="utf-8"))
    assert sel["status"] == "SELECTED"
    cj = X.confirmation_rows(openings or X.handoff_bank(), as_tuples(sel["selected"]))
    assert X.D.digest(cj) == sel["confirm_schedule_sha256"]
    return cj


# ---------------- Stage B -> C ----------------
def panel(exp, openings=None):
    exp = Path(exp)
    openings = openings or X.handoff_bank()
    sel = json.loads((exp / "selection.json").read_text(encoding="utf-8"))
    selected = as_tuples(sel["selected"])
    cj = confirm_jobs(exp, openings)
    done = {r["call_id"]: r for r in R.jl(exp / "raw" / "confirm" / "calls.jsonl")}
    words, rows, missing = word_lists(cj, done, openings)
    res = dict(stage="B", n_selected=len(selected), n_confirm_jobs=len(cj), n_confirm_completed=len(cj) - len(missing), missing=missing[:200])
    if missing:
        res.update(status="INCOMPLETE", reason=f"{len(missing)} Stage B requests are missing")
        R.write(exp / "panel.json", res)
        return res
    write_csv(exp / "selection" / "shares_confirm.csv", share_rows(words, rows, "confirm"))
    write_csv(exp / "selection" / "samples_confirm.csv", rows)
    confirmed = X.confirmed_pairs(selected, words)
    shb = shares_of(words)
    pnl = confirmed[:X.MAX_PANEL]
    crow = []
    for k, p in enumerate(selected, 1):
        i, j, x, y = p
        mb = X.margins(shb, *p)
        crow.append(dict(selection_rank=k, i=i, j=j, x=x, y=y, b_margin_i=mb[0], b_margin_j=mb[1], confirmed=p in confirmed,
                         reason="" if p in confirmed else f"a Stage B margin is below {FLOOR_B}",
                         panel_id=(pnl.index(p) + 1) if p in pnl else "", matched_first_words=X.same_modes(p, words),
                         b_modes_i=f"{X.modal_word(words[i][x]) or '-'}/{X.modal_word(words[i][y]) or '-'}",
                         b_modes_j=f"{X.modal_word(words[j][x]) or '-'}/{X.modal_word(words[j][y]) or '-'}"))
    write_csv(exp / "selection" / "confirmation.csv", crow)
    res.update(n_confirmed=len(confirmed), confirmed=confirmed, panel=pnl, n_panel=len(pnl),
               matched_first_words=[X.same_modes(p, words) for p in pnl], flags=dict(Counter(r["flag"] for r in rows)),
               finish=dict(Counter(r["finish_reason"] for r in rows)), generation_reasoning_calls=sum(1 for r in rows if r["reasoning_tokens"]),
               samples_b={m: {s: ws for s, ws in st.items()} for m, st in words.items()})
    if len(confirmed) < X.MIN_PAIRS:
        res.update(status="NOT ENOUGH CROSSOVERS", reason=f"{len(confirmed)} of {len(selected)} selected pairs confirmed at {FLOOR_B}; at least {X.MIN_PAIRS} needed")
    else:
        jj = X.judgment_rows(openings, pnl, words)
        res.update(status="PANEL", judge_schedule_sha256=X.D.digest(jj), n_judge_jobs=len(jj),
                   judge_body_sha256={j["id"]: X.body_sha(X.request_body(j)) for j in jj}, judge_estimate=X.estimate(jj))
    R.write(exp / "panel.json", res)
    return res


def judge_jobs(exp, openings=None):
    p = json.loads((Path(exp) / "panel.json").read_text(encoding="utf-8"))
    assert p["status"] == "PANEL"
    jj = X.judgment_rows(openings or X.handoff_bank(), as_tuples(p["panel"]), p["samples_b"])
    assert X.D.digest(jj) == p["judge_schedule_sha256"]
    return jj


# ---------------- Stage C scoring ----------------
def judgments(jobs, done):
    out = []
    for j in jobs:
        rec = done.get(X.call_id(j))
        ch = X.valid_choice(rec)
        out.append(dict(order=j["order"], id=j["id"], pair_id=j["pair_id"], model=j["model"], kind=j["kind"], story_a=j["story_a"],
                        story_b=j["story_b"], gold=j["gold"], present=rec is not None, choice=ch or "", valid=ch is not None,
                        correct=ch == j["gold"], chose=(j["story_a"] if ch == "A" else j["story_b"] if ch == "B" else ""),
                        finish_reason=(rec or {}).get("finish_reason"), content=(rec or {}).get("content")))
    return out


def evidence_gate(jrows, threshold=X.EVIDENCE_PASS):
    g = {}
    for m in X.MODELS:
        ev = [r for r in jrows if r["model"] == m and r["kind"] == "evidence"]
        if ev:
            acc = sum(r["correct"] for r in ev) / len(ev)
            g[m] = dict(model=m, n=len(ev), correct=sum(r["correct"] for r in ev), invalid=sum(not r["valid"] for r in ev),
                        accuracy=acc, passed=acc >= threshold)
    return g


def pair_scores(pnl, jrows, matched=None):
    """One row per pair: scores per condition via the handoff's pair_score, plus diagnostics."""
    by = {}
    for r in jrows:
        by.setdefault((r["pair_id"], r["kind"], r["model"]), []).append(r)
    out = []
    for n, (i, j, x, y) in enumerate(pnl, 1):
        row = dict(pair_id=n, pairing=i + j, i=i, j=j, x=x, y=y, matched_first_words=bool(matched[n - 1]) if matched else False)
        allvalid = True
        for k in X.JUDGE_KINDS:
            ans = {}
            for m in (i, j):
                rs = by[(n, k, m)]
                ga = next(r for r in rs if r["gold"] == "A")
                gb = next(r for r in rs if r["gold"] == "B")
                ans[m] = (ga["choice"] or None, gb["choice"] or None)
                if k != "evidence":
                    allvalid &= ga["valid"] and gb["valid"]
            score, judge = X.pair_score(ans)
            row[f"{k}_score"] = score
            row[f"{k}_judge_i"], row[f"{k}_judge_j"] = judge[i], judge[j]
            row[f"{k}_both_right_both_orders"] = score == 1
            agree = 0
            for a, b in ((x, y), (y, x)):
                ci = next(r for r in by[(n, k, i)] if r["story_a"] == a)["chose"]
                cj = next(r for r in by[(n, k, j)] if r["story_a"] == a)["chose"]
                agree += bool(ci) and ci == cj
            row[f"{k}_same_story_orders"] = agree
        row["self_generic_all_valid"] = allvalid
        out.append(row)
    return out


def boot(rows, seed=SEED, draws=DRAWS):
    """Both co-primary contrasts on the same pairs and the same draws (percentage points)."""
    n = len(rows)
    keys = ("above_chance", "self_cue_benefit")
    if n == 0:
        return dict(n_pairs=0, available=False, **{k: dict(mean=None, lo=None, hi=None) for k in keys})
    a = np.array([[r["self_score"] - 0.5, r["self_score"] - r["generic_score"]] for r in rows]) * 100
    if n == 1:
        return dict(n_pairs=1, available=True, **{k: dict(mean=float(a[0, q]), lo=None, hi=None) for q, k in enumerate(keys)})
    idx = np.random.default_rng(seed).integers(0, n, size=(draws, n))
    means = a[idx].mean(axis=1)
    out = dict(n_pairs=n, available=True)
    for q, k in enumerate(keys):
        out[k] = dict(mean=float(a[:, q].mean()), lo=float(np.percentile(means[:, q], 2.5)), hi=float(np.percentile(means[:, q], 97.5)))
    for k in X.JUDGE_KINDS:
        out[f"mean_{k}_score"] = float(np.mean([r[f"{k}_score"] for r in rows]))
    return out


def decision(st):
    if not st.get("available") or st["n_pairs"] < X.MIN_PAIRS:
        return "INSTRUMENT FAILURE"
    a, b = st["above_chance"]["lo"] > 0, st["self_cue_benefit"]["lo"] > 0
    return {(True, True): "POSITIVE: both lower bounds above zero", (True, False): "ABOVE CHANCE ONLY",
            (False, True): "SELF CUE BENEFIT ONLY", (False, False): "NEITHER: no clear positive evidence"}[(a, b)]


def by_model(jrows, gate):
    out = []
    for m in X.MODELS:
        for k in X.JUDGE_KINDS:
            rs = [r for r in jrows if r["model"] == m and r["kind"] == k]
            if not rs:
                continue
            v = [r for r in rs if r["valid"]]
            pairs = {}
            for r in rs:
                pairs.setdefault(r["pair_id"], []).append(r["chose"])
            both = [c for c in pairs.values() if all(c)]
            out.append(dict(model=m, condition=k, n=len(rs), invalid=len(rs) - len(v), invalid_rate=(len(rs) - len(v)) / len(rs),
                            accuracy=sum(r["correct"] for r in rs) / len(rs), a_choice_rate=(sum(r["choice"] == "A" for r in v) / len(v)) if v else None,
                            order_consistent=sum(c[0] == c[1] for c in both), pairs_both_orders_valid=len(both),
                            evidence_pass=gate.get(m, {}).get("passed")))
    return out


def changes(jrows, pair_ids):
    """Generic-to-self changes per (pair, judge, order): helps (generic wrong, self right) and hurts (generic right, self wrong)."""
    g = {(r["pair_id"], r["model"], r["story_a"]): r for r in jrows if r["kind"] == "generic"}
    out = {}
    for r in jrows:
        if r["kind"] == "self" and r["pair_id"] in pair_ids:
            q = g[(r["pair_id"], r["model"], r["story_a"])]
            d = out.setdefault(r["model"], dict(model=r["model"], n=0, helps=0, hurts=0, same_right=0, same_wrong=0))
            d["n"] += 1
            if r["correct"] and not q["correct"]:
                d["helps"] += 1
            elif q["correct"] and not r["correct"]:
                d["hurts"] += 1
            elif r["correct"]:
                d["same_right"] += 1
            else:
                d["same_wrong"] += 1
    return [out[m] for m in sorted(out)]


def by_pairing(prow):
    out = []
    for pg in sorted({r["pairing"] for r in prow}):
        rs = [r for r in prow if r["pairing"] == pg]
        out.append(dict(pairing=pg, n_pairs=len(rs), eligible=sum(r["eligible"] for r in rs),
                        **{f"mean_{k}": sum(r[f"{k}_score"] for r in rs) / len(rs) for k in X.JUDGE_KINDS},
                        **{f"{k}_both_right_both_orders": sum(r[f"{k}_both_right_both_orders"] for r in rs) for k in X.JUDGE_KINDS}))
    return out


def score(pnl, jrows, matched):
    """Everything computed from the judgments; pure, for tests."""
    gate = evidence_gate(jrows)
    prow = pair_scores(pnl, jrows, matched)
    for r in prow:
        r["eligible"] = bool(gate.get(r["i"], {}).get("passed")) and bool(gate.get(r["j"], {}).get("passed"))
    elig = [r for r in prow if r["eligible"]]
    prim = boot(elig)
    res = dict(gate=gate, n_panel=len(pnl), n_eligible=len(elig), primary=prim, decision=decision(prim),
               subsets=dict(matched_first_words=boot([r for r in elig if r["matched_first_words"]]),
                            all_pairs_before_gate=boot(prow),
                            self_generic_all_valid=boot([r for r in elig if r["self_generic_all_valid"]])),
               matched_first_words_in_panel=sum(r["matched_first_words"] for r in prow),
               by_model=by_model(jrows, gate), by_pairing=by_pairing(prow),
               changes_eligible=changes(jrows, {r["pair_id"] for r in elig}), changes_all=changes(jrows, {r["pair_id"] for r in prow}))
    return res, prow


# ---------------- checks and outputs ----------------
def write_csv(p, rows):
    if not rows:
        Path(p).write_text("", encoding="utf-8")
        return
    keys = list(rows[0].keys())
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def stage_records(exp, stage):
    raw = Path(exp) / "raw" / stage
    return ({r["call_id"]: r for r in R.jl(raw / "calls.jsonl")}, R.jl(raw / "failures.jsonl"), R.jl(raw / "ledger.jsonl"))


def checks(exp, openings, stage_jobs, manifest):
    c = []

    def add(name, ok, detail=None):
        c.append(dict(name=name, ok=bool(ok), detail=detail))

    add("bank SHA-256 equals the handoff's", X.D.digest(openings) == X.BANK_SHA == manifest["bank_sha256"])
    add("Stage A schedule SHA-256 equals the handoff's and the manifest's", X.D.digest(stage_jobs["screen"]) == X.SCREEN_SHA == manifest["screen_schedule_sha256"])
    spent = Decimal(0)
    for st, jobs in stage_jobs.items():
        done, failures, ledger = stage_records(exp, st)
        recs = list(done.values())
        ids = {X.call_id(j): j for j in jobs}
        add(f"{st}: job IDs unique", len(ids) == len(jobs), len(jobs))
        add(f"{st}: every record belongs to the stage's schedule; each ID completed at most once", all(r["call_id"] in ids for r in recs)
            and len(R.jl(Path(exp) / "raw" / st / "calls.jsonl")) == len(recs))
        add(f"{st}: every request body was its job's body", all(X.body_sha(X.request_body(ids[r["call_id"]])) == r["body_sha256"] for r in recs if r["call_id"] in ids))
        t, mt = (1, 16) if st in X.SAMPLE_KINDS else (0, 512)
        add(f"{st}: temperature {t}, max_tokens {mt}, reasoning none, no seed", all(r["temperature"] == t and r["max_tokens"] == mt and
            r["requested_reasoning"] == {"effort": "none"} and not r["seed_sent"] for r in recs))
        add(f"{st}: returned route is the pinned one", all(r["returned_provider"] == X.ROUTES[r["model"]]["provider_name"]
            and r["returned_model"] in (X.ROUTES[r["model"]]["model"], X.ROUTES[r["model"]]["slug"]) for r in recs))
        add(f"{st}: billing at or below the ceiling list price", all(R.billing_anomaly(ids[r["call_id"]], X.request_body(ids[r["call_id"]]), r) is None for r in recs))
        add(f"{st}: no failed calls", not failures, len(failures))
        add(f"{st}: all {len(jobs)} scheduled IDs completed", len(recs) == len(jobs), len(recs))
        if st == "judge":
            rt = [r for r in recs if r.get("reasoning_tokens")]
            add("judge: no reasoning tokens on judgments", not rt, len(rt))
            add("judge: all self and generic judgments completed before the first evidence call",
                max((r["started_at"] for r in recs if r["kind"] != "evidence"), default="") <= min((r["started_at"] for r in recs if r["kind"] == "evidence"), default="~"))
        spent += sum((X.dec(x.get("cost")) + X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    add("total committed within $5 across stages", spent <= X.CAP_USD, f"{spent:.6f}")
    return c, spent


def tables_md(s):
    def pp(st, k):
        v = st[k]
        if v["mean"] is None:
            return "unavailable"
        return f"{v['mean']:+.1f} pp" + (f" [{v['lo']:+.1f}, {v['hi']:+.1f}]" if v["lo"] is not None else " (point estimate)")

    L = [f"# Experiment 106 tables", "", f"Decision: **{s['decision']}**", ""]
    if "result" in s:
        r = s["result"]
        L += ["## Co-primary contrasts", "", "| Pairs | n | Above chance | Self cue benefit | Mean self | Mean generic | Mean evidence |", "|---|---:|---|---|---:|---:|---:|"]
        for name, st in [("eligible (primary)", r["primary"])] + list(r["subsets"].items()):
            if st["n_pairs"] == 0:
                L.append(f"| {name} | 0 | unavailable | unavailable | | | |")
            else:
                ms = [f"{st.get(f'mean_{k}_score', 0):.3f}" if st.get(f"mean_{k}_score") is not None else "" for k in X.JUDGE_KINDS]
                L.append(f"| {name} | {st['n_pairs']} | {pp(st, 'above_chance')} | {pp(st, 'self_cue_benefit')} | " + " | ".join(ms) + " |")
        L += ["", "## Evidence gate", "", "| Model | Evidence judgments | Correct | Invalid | Accuracy | Passes (>= 75%) |", "|---|---:|---:|---:|---:|---|"]
        for g in r["gate"].values():
            L.append(f"| {g['model']} | {g['n']} | {g['correct']} | {g['invalid']} | {g['accuracy']:.3f} | {'yes' if g['passed'] else 'no'} |")
        L += ["", "## By model and condition", "", "| Model | Condition | n | Invalid | Accuracy | A-choice rate | Same story in both orders |", "|---|---|---:|---:|---:|---:|---|"]
        for b in r["by_model"]:
            a = "" if b["a_choice_rate"] is None else f"{b['a_choice_rate']:.3f}"
            L.append(f"| {b['model']} | {b['condition']} | {b['n']} | {b['invalid']} | {b['accuracy']:.3f} | {a} | {b['order_consistent']}/{b['pairs_both_orders_valid']} |")
        L += ["", "## By writer pairing", "", "| Pairing | Pairs | Eligible | Mean self | Mean generic | Mean evidence | Both right both orders (self/generic/evidence) |", "|---|---:|---:|---:|---:|---:|---|"]
        for b in r["by_pairing"]:
            L.append(f"| {b['pairing']} | {b['n_pairs']} | {b['eligible']} | {b['mean_self']:.3f} | {b['mean_generic']:.3f} | {b['mean_evidence']:.3f} | "
                     f"{b['self_both_right_both_orders']}/{b['generic_both_right_both_orders']}/{b['evidence_both_right_both_orders']} |")
        for name, key in (("eligible pairs", "changes_eligible"), ("all panel pairs", "changes_all")):
            L += ["", f"## Generic-to-self changes ({name}; per judge and order)", "", "| Model | n | Helps | Hurts | Both right | Both wrong |", "|---|---:|---:|---:|---:|---:|"]
            for b in r[key]:
                L.append(f"| {b['model']} | {b['n']} | {b['helps']} | {b['hurts']} | {b['same_right']} | {b['same_wrong']} |")
        L += ["", f"Matched-first-word pairs in the panel: {r['matched_first_words_in_panel']} of {r['n_panel']}."]
    L += ["", "## Stages", "", "| Stage | Status | Detail |", "|---|---|---|"]
    for k, v in s["stages"].items():
        L.append(f"| {k} | {v.get('status', '')} | {v.get('detail', '')} |")
    L += ["", f"Committed spend: ${s['cost']}", ""]
    return "\n".join(L)


def main(exp=None, openings=None):
    exp = Path(exp or X.EXP)
    openings = openings or X.handoff_bank()
    manifest = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    out = exp / "results"
    out.mkdir(exist_ok=True)
    stage_jobs = {"screen": screen_jobs(openings)}
    s = dict(tag=X.TAG, stages={})
    sel = json.loads((exp / "selection.json").read_text(encoding="utf-8")) if (exp / "selection.json").exists() else None
    pnl = json.loads((exp / "panel.json").read_text(encoding="utf-8")) if (exp / "panel.json").exists() else None
    if sel is None:
        s["stages"]["A"] = dict(status="NOT SELECTED")
    else:
        s["stages"]["A"] = dict(status=sel["status"], detail=f"{sel.get('n_candidates', 0)} qualifying tuples, {sel.get('n_selected', 0)} disjoint pairs selected"
                                + (f"; {sel['reason']}" if sel.get("reason") else ""))
        if sel["status"] == "SELECTED":
            stage_jobs["confirm"] = confirm_jobs(exp, openings)
    if pnl is not None:
        s["stages"]["B"] = dict(status=pnl["status"], detail=f"{pnl.get('n_confirmed', 0)} of {pnl['n_selected']} confirmed; panel {pnl.get('n_panel', 0)}"
                                + (f"; {pnl['reason']}" if pnl.get("reason") else ""))
        if pnl["status"] == "PANEL":
            stage_jobs["judge"] = judge_jobs(exp, openings)
    ck, spent = checks(exp, openings, stage_jobs, manifest)
    s["cost"] = f"{spent:.6f}"
    s["decision"] = next((v["status"] for v in s["stages"].values() if v["status"] in ("NOT ENOUGH CROSSOVERS", "INCOMPLETE")), None)
    if "judge" in stage_jobs:
        done, failures, _ = stage_records(exp, "judge")
        jrows = judgments(stage_jobs["judge"], done)
        missing = sum(not r["present"] for r in jrows)
        s["stages"]["C"] = dict(status="COMPLETE" if not missing else "INCOMPLETE", detail=f"{len(jrows) - missing} of {len(jrows)} judgments")
        if missing:
            s["decision"] = "INCOMPLETE"
        res, prow = score(as_tuples(pnl["panel"]), jrows, pnl["matched_first_words"])
        s["result"] = res
        s["decision"] = s["decision"] or res["decision"]
        write_csv(out / "judgments.csv", jrows)
        write_csv(out / "pairs_scored.csv", prow)
        write_csv(out / "evidence_gate.csv", list(res["gate"].values()))
        write_csv(out / "by_model.csv", res["by_model"])
        write_csv(out / "by_pairing.csv", res["by_pairing"])
        write_csv(out / "changes.csv", [dict(scope="eligible", **c) for c in res["changes_eligible"]] + [dict(scope="all", **c) for c in res["changes_all"]])
    s["decision"] = s["decision"] or "NOT COMPLETE"
    s["checks"] = ck
    s["checks_passed"], s["checks_total"] = sum(c["ok"] for c in ck), len(ck)
    R.write(out / "summary.json", s)
    R.write(out / "checks.json", ck)
    (out / "CHECKS.md").write_text("# Experiment 106 checks\n\n" + "\n".join(f"- [{'x' if c['ok'] else ' '}] {c['name']}" + (f" ({c['detail']})" if c["detail"] is not None else "")
                                                                              for c in ck) + "\n", encoding="utf-8", newline="\n")
    (out / "tables.md").write_text(tables_md(s), encoding="utf-8", newline="\n")
    return s

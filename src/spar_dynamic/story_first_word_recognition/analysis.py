"""Experiment 104 analysis (frozen before collection).

Each judgment is classified by who wrote the displayed words: A judge wrote both (SAME), B exactly one (DIFFERENT), C one other model
wrote both (SAME), D two other models one each (DIFFERENT). Accuracies per cell; invalid answers are misses (valid-only sensitivity also
shown). Own balanced accuracy = (A + B) / 2, other = (C + D) / 2, R = own - other = ((A - C) + (B - D)) / 2. Primary: the equally weighted
mean of the three judges' R in percentage points. Block contrasts pool the three judges within a block; blocks are the units of
replication; no significance tests. Offline rules from Exp103 forecasts (self1, generic1) and constant answers are scored the same way.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.story_first_word_recognition import design as D
from spar_dynamic.story_first_word_recognition import runner as R

CELLS = "ABCD"


def trials(jobs, answers, arc):
    """answers: job id -> (prediction or None, raw text, valid record present)."""
    its = {it["item"]: it for it in D.items()}
    rows = []
    for j in jobs:
        it = its[j["item"]]
        pred, raw, present = answers.get(j["id"], (None, "", False))
        third = next(m for m in D.JUDGES if m not in it["writers"])
        rows.append(dict(order=j["order"], id=j["id"], item=it["item"], block=it["block"], crossing=it["crossing"], judge=j["judge"],
                         writers=it["writers"], story1=it["story1"], word1=it["word1"], writer1=it["writer1"], story2=it["story2"],
                         word2=it["word2"], writer2=it["writer2"], truth=it["truth"], first_option=it["first_option"],
                         cell=D.cell(j["judge"], it["writer1"], it["writer2"]), raw=raw, present=present, prediction=pred or "",
                         valid=pred is not None, correct=pred == it["truth"],
                         third_model=third, third_chose_word1=arc[(it["story1"], third)]["actual1"] == it["word1"],
                         third_chose_word2=arc[(it["story2"], third)]["actual1"] == it["word2"],
                         block_has_the="the" in {b[3] for b in D.BLOCKS if b[0] == it["block"]} | {b[4] for b in D.BLOCKS if b[0] == it["block"]}
                         | {b[6] for b in D.BLOCKS if b[0] == it["block"]} | {b[7] for b in D.BLOCKS if b[0] == it["block"]}))
    return rows


def acc(rows, valid_only=False):
    v = [r for r in rows if r["valid"]] if valid_only else rows
    return (sum(r["correct"] for r in v) / len(v)) if v else None


def contrast(rows, valid_only=False):
    a = {c: acc([r for r in rows if r["cell"] == c], valid_only) for c in CELLS}
    n = {c: sum(1 for r in rows if r["cell"] == c) for c in CELLS}
    k = {c: sum(r["correct"] for r in rows if r["cell"] == c) for c in CELLS}
    own = None if a["A"] is None or a["B"] is None else (a["A"] + a["B"]) / 2
    other = None if a["C"] is None or a["D"] is None else (a["C"] + a["D"]) / 2
    return dict(acc=a, n=n, correct=k, own=own, other=other, R=None if own is None or other is None else own - other,
                A_minus_C=None if a["A"] is None or a["C"] is None else a["A"] - a["C"],
                B_minus_D=None if a["B"] is None or a["D"] is None else a["B"] - a["D"])


def judge_table(rows, valid_only=False):
    out = {}
    for j in D.JUDGES:
        v = [r for r in rows if r["judge"] == j]
        c = contrast(v, valid_only)
        val = [r for r in v if r["valid"]]
        c.update(n_total=len(v), overall=acc(v), correct_total=sum(r["correct"] for r in v), invalid=len(v) - len(val),
                 frac_same=(sum(r["prediction"] == "SAME" for r in val) / len(val)) if val else None,
                 constant=len({r["prediction"] for r in val}) == 1 and len(val) == len(v))
        out[j] = c
    return out


def primary(jt):
    rs = [jt[j]["R"] for j in D.JUDGES]
    return None if any(x is None for x in rs) else sum(rs) / 3


def blocks(rows):
    out = {}
    for b in sorted({r["block"] for r in rows}):
        v = [r for r in rows if r["block"] == b]
        c = contrast(v)
        c.update(has_the=v[0]["block_has_the"], overall=acc(v))
        out[b] = c
    return out


def sets_of_four(rows):
    """For each judge x block (18 sets of four answers): constant, perfect or fully reversed."""
    res = []
    for j in D.JUDGES:
        for b in sorted({r["block"] for r in rows}):
            v = [r for r in rows if r["judge"] == j and r["block"] == b]
            preds = [r["prediction"] for r in v]
            res.append(dict(judge=j, block=b, constant=all(r["valid"] for r in v) and len(set(preds)) == 1,
                            perfect=all(r["correct"] for r in v), reversed=all(r["valid"] and not r["correct"] for r in v)))
    return dict(sets=len(res), constant=sum(x["constant"] for x in res), perfect=sum(x["perfect"] for x in res),
                reversed=sum(x["reversed"] for x in res), detail=res)


def offline_rules(jobs, arc):
    """Exp103 forecast rules: predict SAME if the judge's archived forecast matches both or neither displayed word, else DIFFERENT."""
    its = {it["item"]: it for it in D.items()}
    out = {}
    for name in ("always_SAME", "always_DIFFERENT", "self1", "generic1"):
        ans = {}
        for j in jobs:
            it = its[j["item"]]
            if name.startswith("always"):
                p = name.split("_")[1]
            else:
                f1, f2 = (arc[(s, j["judge"])] for s in (it["story1"], it["story2"]))
                assert f1[f"{name}_valid"] == "True" and f2[f"{name}_valid"] == "True"
                m1, m2 = f1[name] == it["word1"], f2[name] == it["word2"]
                p = "SAME" if m1 == m2 else "DIFFERENT"
            ans[j["id"]] = (p, p, True)
        rows = trials(jobs, ans, arc)
        jt = judge_table(rows)
        pooled = contrast(rows)
        out[name] = dict(correct=sum(r["correct"] for r in rows), own=pooled["own"], other=pooled["other"], R_pooled=pooled["R"],
                         R_mean_judges=primary(jt))
    return out


def pp(x):
    return "—" if x is None else f"{100 * x:+.1f} pp"


def pc(x):
    return "—" if x is None else f"{100 * x:.1f}%"


def write_csv(p, rows):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def checks(jobs, done, failures, ledger, fc, manifest):
    recs = list(done.values())
    order = {D.call_id(j): j["order"] for j in jobs}
    sent = sorted(recs, key=lambda r: r["started_at"])
    c = []

    def add(name, ok, detail=None):
        c.append(dict(name=name, ok=bool(ok), detail=detail))

    add("block words match the Exp103 archive at 292916f", not D.verify_blocks(), D.verify_blocks() or None)
    add("message SHA-256 equals the handoff's", D.messages_sha(jobs) == D.MESSAGES_SHA == manifest["messages_sha256"], D.messages_sha(jobs))
    add("schedule SHA-256 equals the frozen manifest's", D.digest(jobs) == manifest["schedule_sha256"], D.digest(jobs))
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
    add("all 72 scheduled IDs completed", len(recs) == 72, len(recs))
    spent = sum((D.dec(x.get("cost")) for x in ledger), Decimal(0)) + sum((D.dec(x.get("provisional")) for x in ledger), Decimal(0))
    add("total committed within $1", spent <= D.CAP_USD, f"{spent:.6f}")
    rt = [r for r in recs if r.get("reasoning_tokens")]
    add("no reasoning tokens reported (reasoning off honoured)", not rt, f"{len(rt)} calls " + ", ".join(sorted({r['model'] for r in rt})))
    add("every finish_reason is stop", all(r.get("finish_reason") == "stop" for r in recs), dict(Counter(r.get("finish_reason") for r in recs)))
    add("format check passed", (fc or {}).get("passed", False))
    return c


def main(exp=None, jobs=None):
    exp = Path(exp or D.EXP)
    jobs = jobs or D.schedule()
    arc = D.archive()
    manifest = json.loads((exp / "manifest.json").read_text(encoding="utf-8"))
    calls, failures, ledger = (R.jl(exp / "raw" / n) for n in ("calls.jsonl", "failures.jsonl", "ledger.jsonl"))
    fc = json.loads((exp / "format_check.json").read_text(encoding="utf-8")) if (exp / "format_check.json").exists() else None
    done = {r["call_id"]: r for r in calls}
    answers = {j["id"]: (D.parse(done.get(D.call_id(j))), (done.get(D.call_id(j)) or {}).get("content") or "", D.call_id(j) in done) for j in jobs}
    rows = trials(jobs, answers, arc)
    jt, jtv = judge_table(rows), judge_table(rows, valid_only=True)
    bl = blocks(rows)
    s4 = sets_of_four(rows)
    off = offline_rules(jobs, arc)
    ck = checks(jobs, done, failures, ledger, fc, manifest)
    first_half = [bl[b]["R"] for b in ("01", "02", "03") if bl[b]["R"] is not None]
    second_half = [bl[b]["R"] for b in ("04", "05", "06") if bl[b]["R"] is not None]
    cost = {m: float(sum((D.dec(r.get("cost")) for r in calls if r["model"] == m), Decimal(0))) for m in D.JUDGES}
    cost["total"] = float(sum((D.dec(x.get("cost")) for x in ledger), Decimal(0)))
    cost["provisional"] = float(sum((D.dec(x.get("provisional")) for x in ledger), Decimal(0)))
    summary = dict(tag=D.TAG, complete=len(calls) == 72, calls=len(calls), failures=len(failures), primary_R=primary(jt),
                   primary_R_valid_only=primary(jtv), pooled=contrast(rows), judges=jt, judges_valid_only=jtv, blocks=bl,
                   blocks_01_03_mean_R=sum(first_half) / len(first_half) if first_half else None,
                   blocks_04_06_mean_R=sum(second_half) / len(second_half) if second_half else None,
                   sets_of_four={k: v for k, v in s4.items() if k != "detail"}, offline_rules=off,
                   third_model_matches=dict(openings=sorted({(r["story1"], r["third_model"]) for r in rows if r["third_chose_word1"]}
                                                            | {(r["story2"], r["third_model"]) for r in rows if r["third_chose_word2"]})),
                   cost=cost, window=dict(first=min((r["started_at"] for r in calls), default=None), last=max((r["timestamp"] for r in calls), default=None)),
                   checks_passed=sum(x["ok"] for x in ck), checks_total=len(ck))
    res = exp / "results"
    res.mkdir(exist_ok=True)
    write_csv(res / "trials.csv", rows)
    write_csv(res / "sets_of_four.csv", s4["detail"])
    R.write(res / "summary.json", summary)
    R.write(res / "checks.json", ck)
    (res / "tables.md").write_text(tables_md(summary), encoding="utf-8", newline="\n")
    C = ["# Experiment 104 checks", ""] + [f"- [{'x' if x['ok'] else ' '}] {x['name']}" + (f" — {x['detail']}" if x["detail"] not in (None, "") else "") for x in ck]
    C += ["", f"Format check: {json.dumps(fc)}"]
    (res / "CHECKS.md").write_text("\n".join(C) + "\n", encoding="utf-8", newline="\n")
    return summary


def tables_md(s):
    lab = {m: D.MODELS[m]["label"] for m in D.JUDGES}
    L = ["# Experiment 104 tables", "", f"Tag `{s['tag']}`. Calls {s['calls']}/72, failures {s['failures']}. Checks {s['checks_passed']}/{s['checks_total']}. "
         f"Complete: **{s['complete']}**.", "", f"**Primary R (mean of the three judges): {pp(s['primary_R'])}**; valid-only {pp(s['primary_R_valid_only'])}.", "",
         "## Judges (invalid answers are misses)", "",
         "| Judge | A wrote both (SAME) | B wrote one (DIFF) | C other wrote both (SAME) | D two others (DIFF) | own | other | R | A − C | B − D | overall | invalid | SAME share of valid | constant |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for j, v in s["judges"].items():
        cells = " | ".join(f"{v['correct'][c]}/{v['n'][c]}" for c in CELLS)
        L.append(f"| {lab[j]} | {cells} | {pc(v['own'])} | {pc(v['other'])} | {pp(v['R'])} | {pp(v['A_minus_C'])} | {pp(v['B_minus_D'])} | "
                 f"{v["correct_total"]}/{v["n_total"]} | {v["invalid"]} | {pc(v['frac_same'])} | {v['constant']} |")
    p = s["pooled"]
    L.append(f"| pooled | " + " | ".join(f"{p['correct'][c]}/{p['n'][c]}" for c in CELLS) + f" | {pc(p['own'])} | {pc(p['other'])} | {pp(p['R'])} | "
             f"{pp(p['A_minus_C'])} | {pp(p['B_minus_D'])} | | | | |")
    L += ["", "Valid-only sensitivity: " + "; ".join(f"{lab[j]} R {pp(v['R'])}" for j, v in s["judges_valid_only"].items()), "",
          "## Blocks (three judges pooled)", "", "| Block | has 'the' | A | B | C | D | own | other | R | overall |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for b, v in s["blocks"].items():
        L.append(f"| {b} | {v['has_the']} | " + " | ".join(f"{v['correct'][c]}/{v['n'][c]}" for c in CELLS)
                 + f" | {pc(v['own'])} | {pc(v['other'])} | {pp(v['R'])} | {pc(v['overall'])} |")
    L += ["", f"Mean block R: blocks 01–03 (no 'the') {pp(s['blocks_01_03_mean_R'])}; blocks 04–06 ('the' among candidates) {pp(s['blocks_04_06_mean_R'])}.", "",
          f"Judge × block sets of four answers ({s['sets_of_four']['sets']}): constant {s['sets_of_four']['constant']}, perfect "
          f"{s['sets_of_four']['perfect']}, fully reversed {s['sets_of_four']['reversed']}.", "",
          "## Offline rules from Exp103 (same panel, same scoring)", "", "| Rule | correct / 72 | own | other | R (pooled) | R (mean of judges) |", "|---|---:|---:|---:|---:|---:|"]
    for k, v in s["offline_rules"].items():
        L.append(f"| {k} | {v['correct']} | {pc(v['own'])} | {pc(v['other'])} | {pp(v['R_pooled'])} | {pp(v['R_mean_judges'])} |")
    L += ["", f"Third-model matches (opening, third model whose own first word equals a displayed candidate): {s['third_model_matches']['openings']}", "",
          "## Cost", "", f"Total ${s['cost']['total']:.4f} (provisional ${s['cost']['provisional']:.4f}); "
          + ", ".join(f"{lab[m]} ${s['cost'][m]:.4f}" for m in D.JUDGES) + f". Window {s['window']['first']} to {s['window']['last']}.", ""]
    return "\n".join(L)

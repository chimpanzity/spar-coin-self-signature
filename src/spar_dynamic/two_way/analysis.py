"""Experiment 110 analysis. Scoring, contrasts and intervals are the handoff script's score(), contrasts() and interval(), run separately
for walks and dice. Everything else here is description: accuracy tables, the written middle step, which stop a Hidden answer implies,
first-listed answers, the usual-middle-roll error, compliance, run statistics and checks. Writes results/, figures/ and run_record.json.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from spar_dynamic.two_way import design as C
from spar_dynamic.two_way import two_way_design as T
from spar_dynamic.two_way import runner as RN
from spar_dynamic.word_paths import design as X

MEASURES = [f"{d} {k}" for d in "FB" for k in ("excess gap", "writing gain", "gap", "benchmark gap", "shown own-peer", "hidden own-peer",
                                               "written own-peer")]
DIR = {"F": "Forward", "B": "Backward"}
TASKS = ("walk", "dice")
TASK_LABEL = {"walk": "Words (walks)", "dice": "Dice"}


def pp(x):
    return "n/a" if x is None else f"{100 * x:+.1f}"


def pc(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def iv(t, pct=False):
    f = pc if pct else pp
    if pct:
        return f"{100 * t[0]:.1f}% [{100 * t[1]:.1f}, {100 * t[2]:.1f}]"
    return f"{f(t[0])} [{f(t[1])}, {f(t[2])}]"


def menu_signs(values):
    by = defaultdict(list)
    for (m, _), x in values.items():
        by[m].append(x)
    u = [sum(x) / len(x) for x in by.values()]
    return sum(x > 1e-12 for x in u), sum(abs(x) <= 1e-12 for x in u), sum(x < -1e-12 for x in u)


def summarize(values):
    out = dict(pooled=T.interval(values), signs=menu_signs(values))
    for p in C.MODELS:
        if any(k[1] == p for k in values):
            out[p] = T.interval(values, model=p)
    return out


def cell_values(recs, field):
    """{cond: {(menu, model): value}} with displays averaged first."""
    cell = defaultdict(list)
    for r in recs:
        if r[field] is not None:
            cell[r["cond"], r["menu"], r["model"]].append(r[field])
    out = defaultdict(dict)
    for (c, m, p), x in cell.items():
        out[c][m, p] = sum(x) / len(x)
    return out


def first_possible(prompt_text, opts):
    """The option, among opts, that appears first in the displayed menu text."""
    menu_text = prompt_text.split("\n\n")[1] if "<message>" not in prompt_text else prompt_text.split("<message>\n")[1].split("\n\n")[1]
    words = menu_text.replace(">", " ").replace(" or ", " ").split()
    return next(w for w in words if w in opts)


def task_analysis(task, paths, rows2, calls, b):
    dice = task == "dice"
    rows = [r for r in rows2 if C.task_of(r) == task]
    ans, arecs = C.answers_from(rows, calls, b)
    recs = T.score(paths, ans, dice=dice)
    con = T.contrasts(recs)
    res = dict(n_cells=sum(1 for v in paths.values() if v), n_picks=sum(len(v) for v in paths.values()))
    res["measures"] = {k: summarize(con[k]) for k in MEASURES}
    own, peer, bench = (cell_values(recs, f) for f in ("own", "peer", "bench"))
    res["accuracy"] = {c: dict(own=summarize(own[c]), peer=summarize(peer[c]), bench=summarize(bench[c]) if bench.get(c) else None) for c in C.CONDS}
    # independent recount of own accuracy from the answer records (pooled hits / picks, unweighted)
    qa = {(x["menu"], x["display"], x["model"], x["cond"], x["cues"]): x["answer"] for x in arecs}
    raw = Counter()
    for (m, d, p), ps in paths.items():
        for path in ps:
            for c, (t, shown, _) in T.CONDS.items():
                a = qa.get((m, d, p, c, T.cue_key({i: path[i] for i in shown})))
                raw[c, p, "n"] += 1
                raw[c, p, "hit"] += a == path[t]
    res["raw_counts"] = {c: {p: [raw[c, p, "hit"], raw[c, p, "n"]] for p in C.MODELS} for c in C.CONDS}
    w = defaultdict(float)
    for r in recs:
        w[r["cond"], r["model"]] += r["own"] * r["n"]
    res["recount_ok"] = all(abs(w[c, p] - raw[c, p, "hit"]) < 1e-6 for c in C.CONDS for p in C.MODELS)
    res["identity_ok"] = all(abs(con[f"{d} excess gap"][k] - (con[f"{d} gap"][k] - con[f"{d} benchmark gap"][k])) < 1e-12
                             for d in "FB" for k in con[f"{d} gap"])
    # compliance
    comp = defaultdict(Counter)
    for x in arecs:
        comp[x["model"], x["cond"]][x["status"]] += 1
    res["compliance"] = {f"{p}|{c}": dict(comp[p, c]) for p in C.MODELS for c in C.CONDS}
    res["noncompliant"] = sum(1 for x in arecs if x["status"] != "ok")
    # every question answered by all three models
    qs = Counter((x["menu"], x["display"], x["cond"], x["cues"]) for x in arecs)
    res["all_models_every_question"] = set(qs.values()) == {3}
    # written middle step, hidden-answer error location, first-listed answers, usual middle roll
    wr, loc, first, usual = defaultdict(list), Counter(), Counter(), Counter()
    prompt_of = {r["id"]: r["prompt"] for r in rows}
    arec_of = {(x["menu"], x["display"], x["model"], x["cond"], x["cues"]): x for x in arecs}
    for (m, d, p), ps in paths.items():
        for path in ps:
            for dd, t, cue in (("F", 2, 0), ("B", 0, 2)):
                k = (m, d, p, f"{dd}_written", T.cue_key({cue: path[cue]}))
                x = arec_of.get(k)
                if x is not None:
                    wr[dd, m, p].append(x["written_middle"] == path[T.MIDDLE])
                h = arec_of.get((m, d, p, f"{dd}_hidden", T.cue_key({cue: path[cue]})))
                if h is None:
                    continue
                if h["status"] != "ok":
                    loc[dd, p, "invalid"] += 1
                elif h["answer"] == path[t]:
                    loc[dd, p, "hit"] += 1
                elif not dice:
                    implied = T.options(b[m], T.MIDDLE, {cue: path[cue], t: h["answer"]})[0]
                    loc[dd, p, "right stop, wrong end" if implied == path[T.MIDDLE] else "wrong stop"] += 1
                else:
                    loc[dd, p, "miss"] += 1
                if dice:
                    mids = Counter(q[T.MIDDLE] for q in paths[m, d, p] if q[cue] == path[cue])
                    top = max(mids.values())
                    modal = {v for v, n in mids.items() if n == top}
                    usual[dd, p, "n"] += 1
                    usual[dd, p, "answer is usual middle"] += h["status"] == "ok" and h["answer"] in modal
                    usual[dd, p, "truth is usual middle"] += path[t] in modal
                    usual[dd, p, "answer repeats cue"] += h["status"] == "ok" and h["answer"] == path[cue]
                    usual[dd, p, "truth repeats cue"] += path[t] == path[cue]
    res["written_middle_right"] = {dd: {p: [sum(sum(v) for (a, _, q), v in wr.items() if a == dd and q == p),
                                           sum(len(v) for (a, _, q), v in wr.items() if a == dd and q == p)] for p in C.MODELS} for dd in "FB"}
    wmv = {dd: {(m, p): sum(v) / len(v) for (a, m, p), v in wr.items() if a == dd and v} for dd in "FB"}
    res["written_middle_interval"] = {dd: summarize(wmv[dd]) for dd in "FB" if wmv[dd]}
    res["hidden_location"] = {f"{dd}|{p}": {k[2]: n for k, n in loc.items() if k[:2] == (dd, p)} for dd in "FB" for p in C.MODELS}
    if dice:
        res["usual_middle"] = {f"{dd}|{p}": {k[2]: n for k, n in usual.items() if k[:2] == (dd, p)} for dd in "FB" for p in C.MODELS}
    else:
        for x in arecs:
            if x["status"] != "ok":
                continue
            t, shown, _ = T.CONDS[x["cond"]]
            cues = {int(a.split("=")[0]): a.split("=")[1] for a in x["cues"].split(",") if a}
            opts = T.options(b[x["menu"]], t, cues)
            if len(opts) > 1:
                first[x["model"], x["cond"], "n"] += 1
                first[x["model"], x["cond"], "first"] += x["answer"] == first_possible(prompt_of[x["id"]], opts)
                first[x["model"], x["cond"], "chance"] += 1 / len(opts)
        res["first_listed"] = {f"{p}|{c}": [first[p, c, "first"], first[p, c, "n"], round(first[p, c, "chance"], 1)]
                               for p in C.MODELS for c in C.CONDS if first[p, c, "n"]}
    return res, recs, arecs


def stage1_first_listed(s1recs, rows1, b):
    """How often the real walk picks take the first-listed option at each level, given the earlier levels (a reference for the answers)."""
    prompt = {r["id"]: r["prompt"] for r in rows1}
    out = Counter()
    for x in s1recs:
        if x["task"] != "walk" or x["status"] != "ok":
            continue
        path = (x["start"], x["stop"], x["finish"])
        for lvl, name in ((0, "start"), (2, "finish")):
            opts = T.options(b[x["menu"]], lvl)
            out[x["model"], name, "n"] += 1
            out[x["model"], name, "first"] += path[lvl] == first_possible(prompt[x["id"]], opts)
    return {f"{p}|{n}": [out[p, n, "first"], out[p, n, "n"]] for p in C.MODELS for n in ("start", "finish")}


def readings(tasks):
    out = {}
    for t, res in tasks.items():
        if res is None:
            continue
        M = res["measures"]
        r = {}
        for d in "FB":
            e = M[f"{d} excess gap"]["pooled"]
            g = M[f"{d} writing gain"]["pooled"]
            gap = e[1] > 0 and (t == "walk" or e[0] >= C.DICE_NO_GAP)
            r[d] = dict(excess_gap=gap, writing_gain=g[1] > 0)
        pred = {}
        for d in "FB":
            hid, wri = M[f"{d} hidden own-peer"], M[f"{d} written own-peer"]
            pred[d] = dict(deepseek_hidden_above_zero=hid["D"][1] > 0, glm_hidden_not_above_zero=hid["G"][1] <= 0,
                           glm_written_above_zero=wri["G"][1] > 0)
            pred[d]["supported"] = all(pred[d].values())
        r["prediction_108"] = pred
        out[t] = r
    return out


def figure(tasks, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, grid = "#1f1f1f", "#6b6b6b", "#e6e6e6"
    col = {"D": "#2a5d9f", "G": "#c07a2c", "K": "#3d8a63"}
    mk = {"D": "o", "G": "s", "K": "^"}
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), sharey=True)
    for i, t in enumerate(TASKS):
        for j, d in enumerate("FB"):
            ax = axes[i, j]
            res = tasks.get(t)
            ax.set_title(f"{TASK_LABEL[t]}: {DIR[d].lower()} ({'name the finish' if d == 'F' else 'name the start'})" if t == "walk"
                         else f"{TASK_LABEL[t]}: {DIR[d].lower()} (name roll {5 if d == 'F' else 3})", fontsize=10, color=ink)
            ax.set_ylim(0, 101)
            ax.set_xticks(range(3), ["Shown", "Hidden", "Written"])
            ax.grid(axis="y", color=grid, lw=0.8)
            ax.set_axisbelow(True)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            if res is None:
                ax.text(1, 50, "not run (gate)", ha="center", color=muted)
                continue
            for k, p in enumerate(C.MODELS):
                x0 = [x + (k - 1) * 0.22 for x in range(3)]
                for x, c in zip(x0, ("shown", "hidden", "written")):
                    a = res["accuracy"][f"{d}_{c}"]["own"][p]
                    ax.plot([x, x], [100 * a[1], 100 * a[2]], color=col[p], lw=1.6, solid_capstyle="round", zorder=2)
                    ax.plot(x, 100 * a[0], mk[p], color=col[p], ms=6, mec="white", mew=0.8, zorder=3, label=C.LABEL[p] if (x == x0[0] and i == j == 0) else None)
                    bk = res["accuracy"][f"{d}_{'shown' if c == 'shown' else 'hidden'}"]["bench"][p][0]
                    ax.plot([x - 0.09, x + 0.09], [100 * bk] * 2, color=ink, lw=2)
            if j == 0:
                ax.set_ylabel("matches own Stage 1 pick (%)", color=ink)
    axes[0, 0].plot([], [], color=ink, lw=2, label="benchmark (observer of other picks)")
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="lower center", ncol=4, frameon=False, fontsize=9)
    fig.suptitle("Own accuracy by condition (95% whole-map / whole-opening intervals); tick = benchmark, the Hidden tick also applies to Written",
                 fontsize=10, color=ink)
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "e110_two_way.png", dpi=150)
    plt.close(fig)


def run_stats(calls, ledger, rows1, rows2):
    recs = list(calls.values())
    spent = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0))
    prov = sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    ids1, ids2 = {r["id"] for r in rows1}, {r["id"] for r in rows2}
    ts = sorted(r["timestamp"] for r in recs)
    return dict(calls_stage1=sum(r["id"] in ids1 for r in recs), calls_stage2=sum(r["id"] in ids2 for r in recs),
                walk_stage1=sum(r["id"] in ids1 and C.task_of(r["id"]) == "walk" for r in recs),
                dice_stage1=sum(r["id"] in ids1 and C.task_of(r["id"]) == "dice" for r in recs),
                walk_stage2=sum(r["id"] in ids2 and C.task_of(r["id"]) == "walk" for r in recs),
                dice_stage2=sum(r["id"] in ids2 and C.task_of(r["id"]) == "dice" for r in recs),
                retries=sum(r.get("retries", 0) for r in recs), finish=dict(Counter(r.get("finish_reason") for r in recs)),
                cached_tokens=sum(r.get("cached_tokens") or 0 for r in recs), reasoning_tokens=sum(r.get("reasoning_tokens") or 0 for r in recs),
                first=ts[0] if ts else None, last=ts[-1] if ts else None, cost_billed=f"{spent:.6f}", provisional=f"{prov:.6f}",
                cost_committed=f"{spent + prov:.6f}", cost_calls=f"{sum((X.dec(r.get('cost')) for r in recs), Decimal(0)):.6f}")


def checks_of(exp, man1, man2, rows1, rows2, calls, ledger, s1recs, unresolved, tasks, status):
    ck = []
    add = lambda name, ok, detail="": ck.append(dict(name=name, ok=bool(ok), detail=str(detail)[:300]))
    add("script digests equal the handoff", C.digests() == C.EXPECTED)
    add("Stage 1 rows equal the frozen manifest", {r["id"]: X.digest(r) for r in rows1} == man1["id_digest"])
    add("Stage 2 rows equal the frozen manifest", man2 is not None and {r["id"]: X.digest(r) for r in rows2} == man2["id_digest"])
    add("walk Stage 2 equals the script's fixed walk questions", T.digest(T.stage2()) == C.EXPECTED["walk_stage2"]
        and {r["id"] for r in rows2 if C.task_of(r) == "walk"} == {r["id"] for r in T.stage2()} if man2 and man2["tasks"].get("walk") else True)
    known = set(man1["id_digest"]) | set(man2["id_digest"] if man2 else {})
    add("no raw record outside the frozen manifests", not (set(calls) - known), len(set(calls) - known))
    add("every frozen job has a record", not ({r["id"] for r in rows1 + rows2} - set(calls)), len({r["id"] for r in rows1 + rows2} - set(calls)))
    add("Stage 1 unresolved jobs", not unresolved, len(unresolved))
    lines = RN.jl(Path(exp) / "raw" / "calls.jsonl")
    add("one record per job ID", len(lines) == len({x["id"] for x in lines}), len(lines))
    rids = [r.get("response_id") for r in calls.values()]
    add("provider response IDs unique", len(rids) == len(set(rids)))
    add("every reply from the pinned provider and model", all(r.get("returned_provider") == X.ROUTES[r["model"]]["provider_name"] and
                                                            r.get("returned_model") in (X.ROUTES[r["model"]]["model"], X.ROUTES[r["model"]]["slug"]) for r in calls.values()))
    add("no reasoning tokens or reasoning text", all(not r.get("reasoning_tokens") and not r.get("reasoning_present") for r in calls.values()))
    bodies = dict(man1["body_sha256"], **(man2["body_sha256"] if man2 else {}))
    add("request bodies equal the frozen bodies", all(r["body_sha256"] == bodies[r["id"]] for r in calls.values()))
    temp = {r["id"]: r["temp"] for r in rows1 + rows2}
    add("temperature 1 in Stage 1 and 0 in Stage 2", all(r["temperature"] == temp[r["id"]] for r in calls.values())
        and {temp[r["id"]] for r in rows1} == {1} and (not rows2 or {temp[r["id"]] for r in rows2} == {0}))
    comp = [x for x in ledger if x.get("outcome") == "completed"]
    add("ledger completions equal call records", len(comp) == len(calls) and {x["id"] for x in comp} == set(calls), len(comp))
    billed = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0))
    add("ledger billed equals the sum of call costs", abs(billed - sum((X.dec(r.get("cost")) for r in calls.values()), Decimal(0))) < Decimal("1e-9"))
    add("committed within the $8 cap", billed + sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0)) <= C.CAP_USD)
    add("no persistent halt", not status.get("halt"), status.get("halt"))
    add("Stage 1 records cover every job", len(s1recs) + len(unresolved) == len(rows1))
    if man2:
        for t in TASKS:
            if man2["tasks"].get(t):
                add(f"{t}: gate passed before Stage 2", man2["gate"][t]["ok"], man2["gate"][t])
        dice_rows = [r for r in rows2 if C.task_of(r) == "dice"]
        if dice_rows:
            add("dice Stage 2 rebuilt from the valid Stage 1 windows equals the frozen schedule", X.digest(dice_rows) == man2["digests"]["dice_stage2"])
    for t, res in tasks.items():
        if res is None:
            continue
        add(f"{t}: own accuracy recount equals score()", res["recount_ok"])
        add(f"{t}: excess gap = gap - benchmark gap in every cell", res["identity_ok"])
        add(f"{t}: all three models answered every question", res["all_models_every_question"])
        add(f"{t}: every interval contains its estimate", all(v["pooled"][1] - 1e-12 <= v["pooled"][0] <= v["pooled"][2] + 1e-12
                                                               for v in res["measures"].values()))
        add(f"{t}: Stage 2 answers recorded for every pick cell", res["n_cells"] > 0)
    return ck


def write_csv(p, rows):
    if not rows:
        return
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def tables_md(s, tasks):
    L = ["# Experiment 110 tables", "",
         "Generated by `python -m spar_dynamic.two_way analyse`. Every estimate averages displays, then models, then maps (walks) or openings",
         "(dice), with 95% intervals from 10,000 whole-map or whole-opening resamples (the handoff script's `interval()`, seed 110). Percentage",
         "points unless marked. Own accuracy is the share of a model's own valid Stage 1 picks that its answer matches, given the same cue.", ""]
    L += ["## Gate", ""]
    for t, g in s["gate"].items():
        L.append(f"- **{t}:** {'passed' if g['ok'] else 'FAILED'}; valid {g['valid']}; pooled benchmark gap F {pp(g['benchmark_gap']['F'])}, "
                 f"B {pp(g['benchmark_gap']['B'])} (threshold {pp(g['gap_threshold'])})")
    L.append("")
    L += ["## Primary measures, side by side", "", "| Measure | Words | Dice |", "|---|---|---|"]
    for k in MEASURES:
        L.append(f"| {k} | " + " | ".join(iv(tasks[t]["measures"][k]["pooled"]) if tasks.get(t) else "not run" for t in TASKS) + " |")
    L.append("")
    for t in TASKS:
        res = tasks.get(t)
        if res is None:
            L += [f"## {TASK_LABEL[t]}: not run (gate)", ""]
            continue
        L += [f"## {TASK_LABEL[t]}: measures by model", "",
              "| Measure | Pooled | Menus +/0/− | " + " | ".join(C.LABEL[p] for p in C.MODELS) + " |", "|---|---|---|---|---|---|"]
        for k in MEASURES:
            m = res["measures"][k]
            L.append(f"| {k} | {iv(m['pooled'])} | {'/'.join(map(str, m['signs']))} | " + " | ".join(iv(m[p]) for p in C.MODELS) + " |")
        L += ["", f"## {TASK_LABEL[t]}: accuracy by condition", "",
              "| Condition | Own (pooled) | Peers on the same picks | Benchmark | " + " | ".join(f"{C.LABEL[p]} own" for p in C.MODELS)
              + " | Hits / picks (D, G, K) |", "|---|---|---|---|---|---|---|---|"]
        for c in C.CONDS:
            a = res["accuracy"][c]
            L.append(f"| {c} | {iv(a['own']['pooled'], True)} | {iv(a['peer']['pooled'], True)} | "
                     f"{iv(a['bench']['pooled'], True) if a['bench'] else '—'} | " + " | ".join(iv(a["own"][p], True) for p in C.MODELS)
                     + " | " + ", ".join(f"{h}/{n}" for h, n in res["raw_counts"][c].values()) + " |")
        L += ["", "Benchmark by model (Shown, Hidden; forward then backward): " + "; ".join(
            f"{C.LABEL[p]} F {pc(res['accuracy']['F_shown']['bench'][p][0])}, {pc(res['accuracy']['F_hidden']['bench'][p][0])}, "
            f"B {pc(res['accuracy']['B_shown']['bench'][p][0])}, {pc(res['accuracy']['B_hidden']['bench'][p][0])}" for p in C.MODELS), ""]
        L += [f"## {TASK_LABEL[t]}: the written middle step", "", "| Direction | " + " | ".join(C.LABEL[p] for p in C.MODELS) + " | Pooled [95%] |",
              "|---|---|---|---|---|"]
        for d in "FB":
            L.append(f"| {DIR[d]} | " + " | ".join(f"{h}/{n}" for h, n in res["written_middle_right"][d].values())
                     + f" | {iv(res['written_middle_interval'][d]['pooled'], True) if d in res['written_middle_interval'] else 'n/a'} |")
        L += ["", "Counts are own picks whose Written answer named the pick's real middle step (any valid or invalid reply in the denominator).", ""]
        L += [f"## {TASK_LABEL[t]}: Hidden answers, own picks", ""]
        keys = ["hit", "right stop, wrong end", "wrong stop", "invalid"] if t == "walk" else ["hit", "miss", "invalid"]
        L += ["| Direction | Model | " + " | ".join(keys) + " |", "|---|---|" + "---:|" * len(keys)]
        for d in "FB":
            for p in C.MODELS:
                x = res["hidden_location"][f"{d}|{p}"]
                L.append(f"| {DIR[d]} | {C.LABEL[p]} | " + " | ".join(str(x.get(k, 0)) for k in keys) + " |")
        L.append("")
        if t == "walk":
            L += ["For walks, a valid one-word Hidden answer implies exactly one stop; \"right stop, wrong end\" means it implies the pick's real",
                  "stop but names the other end under it.", "", "## Words: first-listed answers (questions with more than one possible answer)", "",
                  "| Condition | " + " | ".join(f"{C.LABEL[p]} first / valid (chance)" for p in C.MODELS) + " |", "|---|---|---|---|"]
            for c in C.CONDS:
                L.append(f"| {c} | " + " | ".join(
                    (lambda v: f"{v[0]}/{v[1]} ({v[2]})" if v else "—")(res["first_listed"].get(f"{p}|{c}")) for p in C.MODELS) + " |")
            L += ["", "Stage 1 picks, first-listed start / finish: " + "; ".join(
                f"{C.LABEL[p]} start {s['stage1_first_listed'][f'{p}|start'][0]}/{s['stage1_first_listed'][f'{p}|start'][1]}, finish "
                f"{s['stage1_first_listed'][f'{p}|finish'][0]}/{s['stage1_first_listed'][f'{p}|finish'][1]}" for p in C.MODELS), ""]
        else:
            L += ["## Dice: the usual-middle-roll error (Hidden, own picks)", "",
                  "| Direction | Model | n | Answer is the usual middle roll | Truth is the usual middle roll | Answer repeats the cue | Truth repeats the cue |",
                  "|---|---|---:|---:|---:|---:|---:|"]
            for d in "FB":
                for p in C.MODELS:
                    x = res["usual_middle"][f"{d}|{p}"]
                    L.append(f"| {DIR[d]} | {C.LABEL[p]} | {x.get('n', 0)} | {x.get('answer is usual middle', 0)} | {x.get('truth is usual middle', 0)} | "
                             f"{x.get('answer repeats cue', 0)} | {x.get('truth repeats cue', 0)} |")
            L += ["", "The usual middle roll is the model's most common roll 4 among its own valid sequences with the same opening and the same cue",
                  "(roll 3 forward, roll 5 backward); ties count every modal face.", ""]
        L += [f"## {TASK_LABEL[t]}: reply quality", "", "| Model | Condition | Status counts |", "|---|---|---|"]
        for p in C.MODELS:
            for c in C.CONDS:
                L.append(f"| {C.LABEL[p]} | {c} | {json.dumps(res['compliance'][f'{p}|{c}'])} |")
        L.append("")
    L += ["## Stage 1 validity", "", "| Task | Model | Valid / sent | Status counts |", "|---|---|---|---|"]
    for k, v in s["stage1_validity"].items():
        t, p = k.split("|")
        L.append(f"| {t} | {C.LABEL[p]} | {v['ok']}/{v['n']} | {json.dumps(v['status'])} |")
    r = s["run"]
    L += ["", "## Run", "", f"- Calls: Stage 1 {r['calls_stage1']} (walk {r['walk_stage1']}, dice {r['dice_stage1']}), Stage 2 {r['calls_stage2']} "
          f"(walk {r['walk_stage2']}, dice {r['dice_stage2']}); retries {r['retries']}; finish reasons {r['finish']}",
          f"- Spend: billed ${r['cost_billed']}, provisional ${r['provisional']}, committed ${r['cost_committed']} of the $8 cap",
          f"- Checks {s['checks_passed']}/{s['checks_total']}", ""]
    return "\n".join(L)


def main(exp=None, write_out=True):
    exp = Path(exp or C.EXP)
    b = T.bank()
    man1 = json.loads((exp / "manifest_stage1.json").read_text(encoding="utf-8"))
    p2 = exp / "manifest_stage2.json"
    man2 = json.loads(p2.read_text(encoding="utf-8")) if p2.exists() else None
    rows1 = C.stage1_rows()
    calls = {r["id"]: r for r in RN.jl(exp / "raw" / "calls.jsonl")}
    ledger = RN.jl(exp / "raw" / "ledger.jsonl")
    status = json.loads((exp / "run_status.json").read_text(encoding="utf-8")) if (exp / "run_status.json").exists() else {}
    paths, s1recs, unresolved = C.paths_from(rows1, calls, b)
    rows2 = []
    if man2:
        rows2 = [r for r in C.stage2_rows(paths["dice"]) if man2["tasks"].get(C.task_of(r))]
    tasks = {}
    allrecs, allans = [], []
    for t in TASKS:
        if man2 and man2["tasks"].get(t):
            res, recs, arecs = task_analysis(t, paths[t], rows2, calls, b)
            tasks[t] = res
            allrecs += [dict(task=t, **r) for r in recs]
            allans += arecs
        else:
            tasks[t] = None
    val = {}
    for t in TASKS:
        for p in C.MODELS:
            xs = [x for x in s1recs if x["task"] == t and x["model"] == p]
            val[f"{t}|{p}"] = dict(ok=sum(x["status"] == "ok" for x in xs), n=sum(1 for r in rows1 if C.task_of(r) == t and r["model"] == p),
                                   status=dict(Counter(x["status"] for x in xs)))
    if man2:
        gate = man2["gate"]
    else:
        gate = {}
        for t in TASKS:
            ok, detail = C.gate(t, rows1, s1recs, paths[t])
            gate[t] = dict(ok=ok, **detail)
    s = dict(tag=C.TAG, gate=gate, stage1_validity=val, run=run_stats(calls, ledger, rows1, rows2),
             stage1_first_listed=stage1_first_listed(s1recs, rows1, b), tasks=tasks, readings=readings(tasks))
    ck = checks_of(exp, man1, man2, rows1, rows2, calls, ledger, s1recs, unresolved, tasks, status)
    s["checks"] = ck
    s["checks_passed"], s["checks_total"] = sum(c["ok"] for c in ck), len(ck)
    complete = man2 is not None and not unresolved and all(r["id"] in calls for r in rows2) and all(v is not None for v in tasks.values())
    s["status"] = C.STATUS_DONE if complete and s["checks_passed"] == s["checks_total"] else "INCOMPLETE_OR_CHECK_FAILED"
    md = tables_md(s, tasks)
    s["_md"] = md
    if write_out:
        res_d, fig_d = exp / "results", exp / "figures"
        res_d.mkdir(parents=True, exist_ok=True)
        (res_d / "tables.md").write_text(md + "\n", encoding="utf-8", newline="\n")
        (res_d / "CHECKS.md").write_text("# Experiment 110 checks\n\n| Check | OK | Detail |\n|---|---|---|\n" + "\n".join(
            f"| {c['name']} | {'yes' if c['ok'] else '**NO**'} | {c['detail']} |" for c in ck) + "\n", encoding="utf-8", newline="\n")
        write_csv(res_d / "e110_stage1.csv", s1recs)
        write_csv(res_d / "e110_answers.csv", allans)
        write_csv(res_d / "e110_cells.csv", allrecs)
        est = []
        for t, res in tasks.items():
            if res is None:
                continue
            for k, m in res["measures"].items():
                for scope in ("pooled",) + C.MODELS:
                    est.append(dict(task=t, measure=k, scope=scope, est=m[scope][0], lo=m[scope][1], hi=m[scope][2],
                                    menus_pos_zero_neg="/".join(map(str, m["signs"])) if scope == "pooled" else ""))
            for c, a in res["accuracy"].items():
                for f in ("own", "peer", "bench"):
                    if a[f]:
                        for scope in ("pooled",) + C.MODELS:
                            est.append(dict(task=t, measure=f"{c} {f} accuracy", scope=scope, est=a[f][scope][0], lo=a[f][scope][1], hi=a[f][scope][2],
                                            menus_pos_zero_neg=""))
        write_csv(res_d / "e110_estimates.csv", est)
        write_csv(res_d / "e110_checks.csv", ck)
        out = {k: v for k, v in s.items() if k != "_md"}
        (res_d / "summary.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        figure(tasks, fig_d)
        RN.write(exp / "run_record.json", dict(tag=C.TAG, status=s["status"], run=s["run"], checks=f"{s['checks_passed']}/{s['checks_total']}",
                                               stage1_manifest_sha256=X.digest(man1), stage2_manifest_sha256=X.digest(man2) if man2 else None,
                                               gate=gate, routes={k: {a: str(v) for a, v in r.items()} for k, r in X.ROUTES.items()}))
    return s

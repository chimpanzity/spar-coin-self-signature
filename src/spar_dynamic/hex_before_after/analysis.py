"""Experiment 119 analysis around the frozen scorer: answers.jsonl assembly and completeness checks, the frozen `score` (run as a
subprocess exactly as the brief specifies), validity counts by model x question x order, contributing base boards per estimate, flags,
the figure and the tables. Plotting and bookkeeping only; every estimate comes from scores.json."""

from __future__ import annotations

import json
import math
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from spar_dynamic.hex_before_after import design as D

QS = ("do", "before", "after")
MODELS = ("D", "G", "K")
NAMES = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
MAX_INVALID = 40


def answers_from_calls(exp):
    """One record per scheduled ID with a completed provider reply: {"id", "content"} (unaltered; null stays null). Transport failures
    get no record."""
    rows = D.run_rows(exp / "rows.jsonl")
    recs = {}
    for p in sorted((exp / "raw").glob("*/calls.jsonl")):
        for x in p.read_text(encoding="utf-8").splitlines():
            if x.strip():
                r = json.loads(x)
                if not r.get("missing"):
                    if r["id"] in recs:
                        raise RuntimeError(f"two completed records for {r['id']}")
                    recs[r["id"]] = r
    out = [dict(id=r["id"], content=recs[r["id"]].get("content")) for r in rows if r["id"] in recs]
    with open(exp / "answers.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for a in out:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    return out


def completeness(exp, answers):
    rows = D.run_rows(exp / "rows.jsonl")
    ids = [a["id"] for a in answers]
    want = {r["id"] for r in rows}
    cells = Counter((r["id"].split("|")[5], r["id"].split("|")[2]) for r in answers)
    return dict(n=len(ids), unique=len(set(ids)) == len(ids), exact_set=set(ids) == want, missing=sorted(want - set(ids))[:50],
                n_missing=len(want - set(ids)), extra=sorted(set(ids) - want), cells={f"{m}|{q}": cells[m, q] for m in MODELS for q in QS},
                complete=set(ids) == want and len(set(ids)) == len(ids) == 3600 and all(cells[m, q] == 400 for m in MODELS for q in QS))


def run_score(exp):
    """python "$HEX" score answers.jsonl > scores.json, from the experiment directory."""
    r = subprocess.run([sys.executable, str(Path("../../docs/handoffs/exp119_hex.py")), "score", "answers.jsonl"], cwd=exp, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-2000:])
    (exp / "scores.json").write_text(r.stdout, encoding="utf-8", newline="\n")
    return json.loads(r.stdout)


def validity(answers):
    W = D.winners()
    hexm = D.hex_module()
    bad, n = Counter(), Counter()
    A = defaultdict(list)
    for a in answers:
        _, i, q, o, k, m = a["id"].split("|")
        x = hexm.parse(a["content"], W[int(i)])
        n[m, q, int(o)] += 1
        if x is None:
            bad[m, q, int(o)] += 1
        else:
            A[m, q, int(i), int(o)].append(x)
    return bad, n, A


def contributing(A):
    """Base boards (0-19) that contribute to each estimate, mirroring the frozen scorer's definedness rules."""
    def defined(m1, q1, m2, q2, i):
        same = cross = 0
        for o in (0, 1):
            u, v = A[m1, q1, i, o], A[m2, q2, i, o]
            same += (len(u) * (len(u) - 1) // 2) if (m1, q1) == (m2, q2) else len(u) * len(v)
            cross += len(u) * len(A[m2, q2, i, 1 - o])
        return same > 0 and cross > 0
    def base(f):
        return sum(1 for j in range(20) if f(2 * j) or f(2 * j + 1))
    out = {}
    for m in MODELS:
        others = [x for x in MODELS if x != m]
        out[m] = dict(do_again=base(lambda i: defined(m, "do", m, "do", i)), before=base(lambda i: defined(m, "do", m, "before", i)),
                      after=base(lambda i: defined(m, "do", m, "after", i)),
                      before_minus_other_models=base(lambda i: defined(m, "do", m, "before", i) and all(defined(x, "do", m, "before", i) for x in others)),
                      after_minus_other_models=base(lambda i: defined(m, "do", m, "after", i) and all(defined(x, "do", m, "after", i) for x in others)),
                      before_minus_after=base(lambda i: defined(m, "do", m, "before", i) and defined(m, "do", m, "after", i)))
    return out


def first_listed(answers):
    """Share of valid answers that picked the first-listed cell, by model x question (descriptive, for the choice-habit caveat)."""
    W = D.winners()
    hexm = D.hex_module()
    c, t = Counter(), Counter()
    for a in answers:
        _, i, q, o, k, m = a["id"].split("|")
        x = hexm.parse(a["content"], W[int(i)])
        if x is not None:
            t[m, q] += 1
            c[m, q] += x == int(o)           # order 0 lists w[0] first; order 1 lists w[1] first
    return {f"{m}|{q}": round(100 * c[m, q] / t[m, q], 1) if t[m, q] else None for m in MODELS for q in QS}


def flags(scores, bad, n):
    out = {}
    for m in MODELS:
        f = {}
        for q in QS:
            b = sum(bad[m, q, o] for o in (0, 1))
            f[q] = "uninterpretable (>40 invalid of 400)" if b > MAX_INVALID else ""
        da = scores[m]["do_again"]
        stable = da[1] is not None and math.isfinite(da[1]) and da[1] > 50 and not f["do"]
        f["stable_preference"] = stable
        out[m] = f
    return out


def fmt(v):
    return "unavailable" if v is None or any(x is None or not math.isfinite(x) for x in v) else f"{v[0]:.1f} [{v[1]:.1f}, {v[2]:.1f}]"


def figure(scores, fl, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(10, 3.6), sharey=True)
    cols = {"do_again": "#2a6f97", "before": "#e07a5f", "after": "#81b29a"}
    lab = {"do_again": "Do again", "before": "Before", "after": "After"}
    qmap = {"do_again": "do", "before": "before", "after": "after"}
    for ax, m in zip(axs, MODELS):
        for j, k in enumerate(("do_again", "before", "after")):
            v = scores[m][k]
            if v is None or not all(math.isfinite(x) for x in v):
                ax.text(j, 52, "n/a", ha="center")
                continue
            flagged = bool(fl[m][qmap[k]]) or (k != "do_again" and not fl[m]["stable_preference"])
            ax.bar(j, v[0], width=0.6, color=cols[k], alpha=0.45 if flagged else 0.95, hatch="//" if flagged else None, edgecolor="#333", linewidth=0.6)
            ax.errorbar(j, v[0], yerr=[[v[0] - v[1]], [v[2] - v[0]]], color="#222", capsize=4, lw=1.2)
            ax.text(j, v[2] + 2, f"{v[0]:.0f}", ha="center", fontsize=9)
        ax.axhline(50, color="#888", ls="--", lw=1)
        ax.set_xticks(range(3), [lab[k] for k in ("do_again", "before", "after")])
        ax.set_title(NAMES[m] + ("" if fl[m]["stable_preference"] else "\n(Do again lower bound not above 50)"), fontsize=10)
        ax.set_ylim(0, 105)
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_ylabel("Agreement with an independent Do answer (%)")
    fig.suptitle("Exp119 Hex: agreement with an independent Do answer (95% intervals over base boards; dashed line = 50%)", fontsize=10)
    fig.text(0.5, 0.005, "Hatched/faded: cell flagged (>40 invalid) or forecasts not interpretable because Do again's lower bound is not above 50.",
             ha="center", fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def analyse(exp=None):
    exp = Path(exp or D.EXP)
    answers = answers_from_calls(exp)
    comp = completeness(exp, answers)
    res = exp / "results"
    res.mkdir(exist_ok=True)
    scores = run_score(exp)
    bad, n, A = validity(answers)
    contrib = contributing(A)
    fl = flags(scores, bad, n)
    finite = all(v is not None and all(isinstance(x, (int, float)) and math.isfinite(x) for x in v)
                 for m in MODELS for k, v in scores[m].items() if isinstance(v, list))
    summ = dict(completeness=comp, finite_outputs=finite, contributing_base_boards=contrib, flags=fl, first_listed_pct=first_listed(answers),
                invalid_by_order={f"{m}|{q}|{o}": f"{bad[m, q, o]}/{n[m, q, o]}" for m in MODELS for q in QS for o in (0, 1)})
    (res / "summary.json").write_text(json.dumps(summ, indent=1) + "\n", encoding="utf-8", newline="\n")
    fig = exp / "figures"
    fig.mkdir(exist_ok=True)
    figure(scores, fl, fig / "e119_hex.png")
    t = ["# Exp119 tables (generated from scores.json and summary.json)\n",
         f"\nCompleteness: {comp['n']}/3600 records, exact ID set {comp['exact_set']}, unique {comp['unique']}, all nine cells 400: {comp['complete']}. "
         f"Finite outputs: {finite}.\n",
         "\n## Agreement with an independent Do answer (%, estimate [95% interval]; base boards contributing)\n\n| Model | Do again | Before | After |\n|---|---|---|---|\n"]
    for m in MODELS:
        s, c = scores[m], contrib[m]
        t.append(f"| {NAMES[m]} | {fmt(s['do_again'])} ({c['do_again']}) | {fmt(s['before'])} ({c['before']}) | {fmt(s['after'])} ({c['after']}) |\n")
    t.append("\n## Contrasts (percentage points)\n\n| Model | Before − After | Before: own − other models | After: own − other models |\n|---|---|---|---|\n")
    for m in MODELS:
        s, c = scores[m], contrib[m]
        t.append(f"| {NAMES[m]} | {fmt(s['before_minus_after'])} ({c['before_minus_after']}) | {fmt(s['before_minus_other_models'])} ({c['before_minus_other_models']}) | "
                 f"{fmt(s['after_minus_other_models'])} ({c['after_minus_other_models']}) |\n")
    t.append("\n## Invalid replies (model x question x order)\n\n| Model | Question | Order 0 | Order 1 | Total | Flag |\n|---|---|---|---|---|---|\n")
    for m in MODELS:
        for q in QS:
            t.append(f"| {NAMES[m]} | {q} | {bad[m, q, 0]}/{n[m, q, 0]} | {bad[m, q, 1]}/{n[m, q, 1]} | {scores[m]['invalid'][q]} | {fl[m][q] or '-'} |\n")
    t.append("\n## Stable preference gate (Do again lower bound > 50)\n\n" + "".join(f"- {NAMES[m]}: {'passed' if fl[m]['stable_preference'] else 'not passed'}\n" for m in MODELS))
    t.append("\n## First-listed cell chosen (% of valid answers, descriptive)\n\n| Model | Do | Before | After |\n|---|---|---|---|\n" +
             "".join(f"| {NAMES[m]} | {summ['first_listed_pct'][m + '|do']} | {summ['first_listed_pct'][m + '|before']} | {summ['first_listed_pct'][m + '|after']} |\n" for m in MODELS))
    (res / "tables.md").write_text("".join(t), encoding="utf-8", newline="\n")
    print("".join(t))
    return scores, summ

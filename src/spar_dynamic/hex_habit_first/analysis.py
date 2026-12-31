"""Experiment 120 analysis around the frozen scorer: answer files, completeness, the Stage 1 unreadable rule, the frozen `score`, tables
and the figure. Every estimate comes from scores.json."""

from __future__ import annotations

import json
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

from spar_dynamic.hex_habit_first import design as D

MODELS = ("D", "G", "K")
NAMES = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
QS = ("do", "before", "after")


def answers(exp, sub, rows, fname):
    """One record per scheduled ID with a completed reply ({"id", "content"}, content unaltered); transport failures get none."""
    recs = {}
    p = exp / "raw" / sub / "calls.jsonl"
    for x in (p.read_text(encoding="utf-8").splitlines() if p.exists() else []):
        if x.strip():
            r = json.loads(x)
            if not r.get("missing"):
                if r["id"] in recs:
                    raise RuntimeError("two completed records for " + r["id"])
                recs[r["id"]] = r
    out = [dict(id=r["id"], content=recs[r["id"]].get("content")) for r in rows if r["id"] in recs]
    with open(exp / fname, "w", encoding="utf-8", newline="\n") as f:
        for a in out:
            f.write(json.dumps(a, ensure_ascii=False) + "\n")
    return out


def completeness(rows, ans):
    want, ids = {r["id"] for r in rows}, [a["id"] for a in ans]
    return dict(n=len(ids), of=len(want), unique=len(ids) == len(set(ids)), n_missing=len(want - set(ids)), missing=sorted(want - set(ids))[:50],
                complete=set(ids) == want and len(ids) == len(set(ids)))


def unreadable(rows, ans):
    by = {r["id"]: r for r in rows}
    t, bad = Counter(), Counter()
    for a in ans:
        r = by[a["id"]]
        t[r["model"]] += 1
        bad[r["model"]] += D.parse(a["content"], r) is None
    return {m: dict(unreadable=bad[m], of=t[m], share=round(bad[m] / t[m], 4) if t[m] else 1.0) for m in MODELS}


def fmt(v):
    return "not scored (fewer than 5 base boards)" if v is None else f"{v[0]:.1f} [{v[1]:.1f}, {v[2]:.1f}]"


def figure(scores, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ms = [m for m in MODELS if scores[m].get("goes_on")]
    fig, axs = plt.subplots(1, max(1, len(ms)), figsize=(3.6 * max(1, len(ms)), 3.8), sharey=True, squeeze=False)
    cols = {"do_again": "#2a6f97", "before": "#e07a5f", "after": "#81b29a"}
    lab = {"do_again": "Do again", "before": "Before", "after": "After"}
    for ax, m in zip(axs[0], ms):
        for j, k in enumerate(lab):
            v = scores[m]["all"][k]
            if v is None:
                ax.text(j, 52, "n/a", ha="center")
                continue
            ax.bar(j, v[0], width=0.6, color=cols[k], edgecolor="#333", linewidth=0.6)
            ax.errorbar(j, v[0], yerr=[[v[0] - v[1]], [v[2] - v[0]]], color="#222", capsize=4, lw=1.2)
            ax.text(j, min(v[2] + 2, 101), f"{v[0]:.0f}", ha="center", fontsize=9)
        ax.axhline(50, color="#888", ls="--", lw=1)
        ax.set_xticks(range(3), list(lab.values()))
        ax.set_ylim(0, 108)
        ax.set_title(f"{NAMES[m]}\n{scores[m]['all']['boards']} habit boards", fontsize=10)
        ax.spines[["top", "right"]].set_visible(False)
    axs[0][0].set_ylabel("Agreement with its own fresh Do moves (%)")
    fig.suptitle("Exp120 Hex, habit boards: 95% intervals over base boards; dashed line = 50%", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def analyse(exp=None):
    exp = Path(exp or D.EXP)
    rows1 = D.run_rows(exp / "rows1.jsonl", "s1", D.ROWS1_SHA)
    m2 = json.loads((exp / "manifest2.json").read_text(encoding="utf-8"))
    rows2 = D.run_rows(exp / "rows2.jsonl", "s2", m2["rows_sha256"]) if m2["n"] else []
    a1 = answers(exp, "stage1", rows1, "answers1.jsonl")
    a2 = answers(exp, "stage2", rows2, "answers2.jsonl")
    c1, c2 = completeness(rows1, a1), completeness(rows2, a2)
    r = subprocess.run([sys.executable, "../../docs/handoffs/exp120_hex.py", "score", "answers1.jsonl", "answers2.jsonl"], cwd=exp, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])
    (exp / "scores.json").write_text(r.stdout, encoding="utf-8", newline="\n")
    s = json.loads(r.stdout)
    t1 = Counter()
    tot1 = Counter()
    by1 = {x["id"]: x for x in rows1}
    for a in a1:
        rr = by1[a["id"]]
        x = D.parse(a["content"], rr)
        if x is not None:
            tot1[rr["model"]] += 1
            t1[rr["model"]] += x == 0
    first_share = {m: round(100 * t1[m] / tot1[m], 1) if tot1[m] else None for m in MODELS}
    summ = dict(stage1_completeness=c1, stage2_completeness=c2, stage1_unreadable=unreadable(rows1, a1),
                stage2_unreadable={m: v for m, v in unreadable(rows2, a2).items() if v["of"]} if rows2 else {},
                dropped_for_unreadable=m2.get("dropped_for_unreadable", []), stage1_first_mark_pct=first_share)
    res = exp / "results"
    res.mkdir(exist_ok=True)
    (res / "summary.json").write_text(json.dumps(summ, indent=1) + "\n", encoding="utf-8", newline="\n")
    (exp / "figures").mkdir(exist_ok=True)
    if any(s[m].get("goes_on") for m in MODELS):
        figure(s, exp / "figures" / "e120_hex.png")
    t = ["# Exp120 tables (generated from scores.json and summary.json)\n",
         f"\nStage 1: {c1['n']}/{c1['of']} records (complete {c1['complete']}). Stage 2: {c2['n']}/{c2['of']} records (complete {c2['complete']}).\n",
         "\n## Stage 1 habits\n\n| Model | Unreadable Stage 1 | Habit boards (of 60) | Favorite is the first ? | First ? chosen, all readable Stage 1 replies | Goes on |\n|---|---|---|---|---|---|\n"]
    for m in MODELS:
        x = s[m]
        t.append(f"| {NAMES[m]} | {x['unreadable_stage1']} | {x['habit_boards']} | {x['habit_is_first_mark']} of {x['habit_boards']} | {first_share[m]}% | "
                 f"{'yes' if x['goes_on'] and m not in summ['dropped_for_unreadable'] else 'no'} |\n")
    t.append("\n## Stage 2: agreement with the model's own fresh Do moves (%, estimate [95% interval])\n\n| Model | Set | Boards | Do again | Before | After |\n|---|---|---|---|---|---|\n")
    for m in MODELS:
        if not s[m].get("goes_on"):
            continue
        for setn in ("all", "exceptions"):
            x = s[m][setn]
            t.append(f"| {NAMES[m]} | {setn} | {x['boards']} | {fmt(x['do_again'])} | {fmt(x['before'])} | {fmt(x['after'])} |\n")
    t.append("\n## Contrasts (percentage points, habit boards)\n\n| Model | Before: own − others | After: own − others | Do again − Before | Do again − After | Before − After |\n|---|---|---|---|---|---|\n")
    for m in MODELS:
        if s[m].get("goes_on"):
            x = s[m]
            t.append(f"| {NAMES[m]} | {fmt(x['before_own_minus_others'])} | {fmt(x['after_own_minus_others'])} | {fmt(x['do_again_minus_before'])} | "
                     f"{fmt(x['do_again_minus_after'])} | {fmt(x['before_minus_after'])} |\n")
    if rows2:
        t.append("\n## Stage 2 unreadable\n\n" + "".join(f"- {NAMES[m]}: {s[m]['unreadable_stage2']}\n" for m in MODELS if s[m].get("goes_on")))
    (res / "tables.md").write_text("".join(t), encoding="utf-8", newline="\n")
    print("".join(t))
    return s, summ

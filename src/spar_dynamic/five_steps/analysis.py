"""Experiment 111 analysis (frozen before any paid call).

Everything is scored with the handoff script's score(); pooled estimates and 95% intervals come from its estimate() (whole endpoint-pair
bootstrap, models averaged within a pair, seed 111), places_minus_dice() (tasks resampled separately) and forward_minus_backward()
(directions paired within a pair). Two helpers are added and frozen here: model_minus_model() (two models' values of the same measure,
differenced within each endpoint pair on the pairs both support, then bootstrapped like estimate()) and an independent recount of
shown/hidden/written/redo/mode/peer used only as a check of score(). Undefined values are None (NA), never zero; empty bootstrap inputs
give None. Written-diagnostic strata (gain_right, gain_wrong, target_right, target_wrong, joint) are descriptive: pooled as reply-weighted
totals with their denominators.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from spar_dynamic.five_steps import design as C
from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.five_steps import runner as RN
from spar_dynamic.word_paths import design as X

DIR = {"F": "Forward (predict step 4)", "B": "Backward (predict step 2)"}
TNAME = {"places": "Places", "dice": "Dice"}
LEVELS = ("shown", "written", "hidden", "redo", "hidden_paired", "mode")
PRIMARY = ("redo - hidden", "written - hidden")
CONTRAST_NAMES = ("redo - hidden", "written - hidden", "mode - hidden", "shown - hidden", "own - peer, hidden", "own - peer, written")
MODEL_PAIRS = (("D", "G"), ("D", "K"), ("G", "K"))
MODEL_MEASURES = ("hidden", "written", "redo", "redo - hidden", "written - hidden", "mode - hidden", "own - peer, hidden")
UNIFORM = 1 / 6
N_BOOT = 10000


def pp(x):
    return "NA" if x is None else f"{100 * x:+.1f}"


def pc(x):
    return "NA" if x is None else f"{100 * x:.1f}"


def iv(t, pct=False):
    if t is None:
        return "NA"
    f = pc if pct else pp
    return f"{f(t[0])} [{f(t[1])}, {f(t[2])}]"


def safe(fn, *a, **k):
    try:
        return fn(*a, **k)
    except (ZeroDivisionError, IndexError, ValueError):
        return None


def est(recs, task, d, name, model=None, doubles=True):
    vals = list(F.pair_values(recs, task, d, name, model, doubles).values())
    return F.interval(vals, n=N_BOOT) if vals else None


def n_pairs(recs, task, d, name, model=None, doubles=True):
    return len(F.pair_values(recs, task, d, name, model, doubles))


def model_minus_model(recs, task, d, name, a, b, doubles=True):
    """Model a minus model b on the endpoint pairs where both have a value, differenced within pair, 95% pair bootstrap."""
    va, vb = (F.pair_values(recs, task, d, name, m, doubles) for m in (a, b))
    common = [e for e in va if e in vb]
    return (F.interval([va[e] - vb[e] for e in common], n=N_BOOT) + (len(common),)) if common else None


# ---------------- Stage 1 descriptives ----------------
def loo_full(ps):
    """Leave-one-out full-path repeat agreement: mean over replies of the share of the other replies identical to it."""
    if len(ps) < 2:
        return None
    c = Counter(ps)
    return sum((c[x] - 1) / (len(ps) - 1) for x in ps) / len(ps)


def stage1_descriptives(paths, recs):
    out = {}
    for t in C.TASKS:
        for p in C.MODELS:
            cells = {k[1]: v for k, v in paths.items() if k[0] == t and k[2] == p}
            nz = [v for v in cells.values() if v]
            xs = [x for x in recs if x["task"] == t and x["model"] == p]
            interior = Counter(o for v in nz for x in v for o in x[1:4])
            tot = sum(interior.values())
            loo = [loo_full(v) for v in nz if loo_full(v) is not None]
            stay = [x[i] == x[i - 1] for v in nz for x in v for i in (1, 2, 3, 4)]
            out[f"{t}|{p}"] = dict(
                valid=sum(x["status"] == "ok" for x in xs), n=len(xs), status=dict(Counter(x["status"] for x in xs)),
                pairs_with_paths=len(nz), mean_valid_per_pair=round(sum(map(len, nz)) / len(nz), 2) if nz else None,
                mean_distinct_paths=round(sum(len(set(v)) for v in nz) / len(nz), 2) if nz else None,
                mean_modal_share=round(sum(Counter(v).most_common(1)[0][1] / len(v) for v in nz) / len(nz), 3) if nz else None,
                loo_full_path_agreement=round(sum(loo) / len(loo), 3) if loo else None,
                mean_distinct=dict({f"step{i}": round(sum(len({x[i - 1] for x in v}) for v in nz) / len(nz), 2) for i in (2, 3, 4)}) if nz else None,
                interior_share={o: round(interior[o] / tot, 3) for o in F.OPTIONS[t]} if tot else None,
                stay_share=round(sum(stay) / len(stay), 3) if stay else None)
    return out


def cue_support(recs1):
    """Partner coverage: share of valid reference paths with at least one same-cue partner (Redo/Mode support), per task x model x dir."""
    out = {}
    for t in C.TASKS:
        for d in "FB":
            for p in C.MODELS + (None,):
                rs = [r for r in recs1 if r["task"] == t and r["dir"] == d and p in (None, r["model"])]
                n, k = sum(r["n"] for r in rs), sum(r["partners"] for r in rs)
                out[f"{t}|{d}|{p or 'all'}"] = dict(paths=n, with_partner=k, coverage=round(k / n, 4) if n else None)
    return out


# ---------------- Stage 2 ----------------
def written_diag(recs, task, d, model=None):
    """Reply-weighted totals for Written's middle step and its strata, with denominators (descriptive, not mediation)."""
    rs = [r for r in recs if r["task"] == task and r["dir"] == d and model in (None, r["model"])]
    n = sum(r["n"] for r in rs)
    nr = sum(round(r["n"] * r["middle"]) for r in rs)
    nw = n - nr
    hits_r = sum(r["target_right"] * round(r["n"] * r["middle"]) for r in rs if r["target_right"] is not None)
    hits_w = sum(r["target_wrong"] * (r["n"] - round(r["n"] * r["middle"])) for r in rs if r["target_wrong"] is not None)
    gr = sum(r["gain_right"] * round(r["n"] * r["middle"]) for r in rs if r["gain_right"] is not None)
    gw = sum(r["gain_wrong"] * (r["n"] - round(r["n"] * r["middle"])) for r in rs if r["gain_wrong"] is not None)
    sm_n = sum(r["middle_n"] for r in rs)
    sm = sum(r["says_middle"] * r["middle_n"] for r in rs if r["says_middle"] is not None)
    div = lambda a, b: a / b if b else None
    return dict(n=n, middle=div(nr, n), n_right=nr, n_wrong=nw, target_right=div(hits_r, nr), target_wrong=div(hits_w, nw),
                gain_right=div(gr, nr), gain_wrong=div(gw, nw), joint=div(hits_r, n), says_middle=div(sm, sm_n), middle_n=sm_n)


def recount(paths, ans):
    """Independent recount of the main per-record values (a check of score(), not a second analysis)."""
    out = {}
    for (t, e, p), ps in paths.items():
        if not ps:
            continue
        for d in "FB":
            tgt = F.CONDS[f"{d}_hidden"][0] - 1
            hc = F.CONDS[f"{d}_hidden"][1]
            sc = F.CONDS[f"{d}_shown"][1]
            key = lambda x, s: ",".join(f"{i}={x[i - 1]}" for i in sorted(s))
            def pred(q, c, x, s):
                a = ans.get((t, e, q, c, key(x, s)))
                return a[-1] if a else None
            v = {}
            for k, s in (("shown", sc), ("hidden", hc), ("written", hc)):
                v[k] = sum(pred(p, f"{d}_{k}", x, s) == x[tgt] for x in ps) / len(ps)
                v["peer_" + k] = sum(sum(pred(q, f"{d}_{k}", x, s) == x[tgt] for x in ps) / len(ps) for q in C.MODELS if q != p) / 2
            redo, paired = [], []
            for i, x in enumerate(ps):
                same = [y for j, y in enumerate(ps) if j != i and key(y, hc) == key(x, hc)]
                if same:
                    redo.append(sum(y[tgt] == x[tgt] for y in same) / len(same))
                    paired.append(pred(p, f"{d}_hidden", x, hc) == x[tgt])
            v["redo"] = sum(redo) / len(redo) if redo else None
            v["hidden_paired"] = sum(paired) / len(paired) if paired else None
            out[t, e, p, d] = v
    return out


def leakage(rows2):
    """No probe shows its own target step, and Hidden/Written probes never show step 3."""
    bad = 0
    for r in rows2:
        tgt, shown, _ = F.CONDS[r["cond"]]
        u = F.UNIT[r["task"]].capitalize()
        q = r["prompt"].split("</message>")[1]
        if f"\n{u} {tgt}:" in q or ((f"\n{u} 3:" in q) != (3 in shown)):
            bad += 1
    return bad


def run_stats(calls, ledger, rows1, rows2):
    recs = list(calls.values())
    spent = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0))
    prov = sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    ids1, ids2 = {r["id"] for r in rows1}, {r["id"] for r in rows2}
    ts = sorted(r["timestamp"] for r in recs)
    by = lambda ids: {p: f"{sum((X.dec(r.get('cost')) for r in recs if r['id'] in ids and r['model'] == p), Decimal(0)):.6f}" for p in C.MODELS}
    return dict(calls_stage1=sum(r["id"] in ids1 for r in recs), calls_stage2=sum(r["id"] in ids2 for r in recs),
                planned_stage1=len(rows1), planned_stage2=len(rows2),
                retries=sum(r.get("retries", 0) for r in recs), finish=dict(Counter(r.get("finish_reason") for r in recs)),
                cached_tokens=sum(r.get("cached_tokens") or 0 for r in recs), reasoning_tokens=sum(r.get("reasoning_tokens") or 0 for r in recs),
                prompt_tokens=sum(r.get("prompt_tokens") or 0 for r in recs), completion_tokens=sum(r.get("completion_tokens") or 0 for r in recs),
                first=ts[0] if ts else None, last=ts[-1] if ts else None, cost_billed=f"{spent:.6f}", provisional=f"{prov:.6f}",
                cost_committed=f"{spent + prov:.6f}", cost_calls=f"{sum((X.dec(r.get('cost')) for r in recs), Decimal(0)):.6f}",
                cost_stage1_by_model=by(ids1), cost_stage2_by_model=by(ids2),
                failures=0)


def checks_of(exp, man1, man2, rows1, rows2, calls, ledger, unresolved, recs, ans, paths, status):
    ck = []
    add = lambda name, ok, detail="": ck.append(dict(name=name, ok=bool(ok), detail=str(detail)[:300]))
    add("script byte SHA-256 equals the handoff", man1["script_sha256"] == C.SCRIPT_SHA256, man1["script_sha256"][:16])
    add("Stage 1 schedule digest equals the handoff", man1["digests"]["stage1"] == C.EXPECTED["stage1"], man1["digests"]["stage1"][:16])
    add("Stage 1 rows equal the frozen allowlist", {r["id"]: X.digest(r) for r in rows1} == man1["id_digest"], len(rows1))
    add("Stage 1 complete (no unresolved jobs)", not unresolved, len(unresolved))
    ids = [json.loads(x)["id"] for x in (Path(exp) / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    add("no duplicate call records", len(ids) == len(set(ids)), len(ids) - len(set(ids)))
    known = set(man1["id_digest"]) | (set(man2["id_digest"]) if man2 else set())
    add("every call record belongs to a frozen manifest", set(calls) <= known, len(set(calls) - known))
    bodies = dict(man1["body_sha256"], **(man2["body_sha256"] if man2 else {}))
    add("every call body equals its frozen body digest", all(bodies.get(i) == r["body_sha256"] for i, r in calls.items()))
    add("returned route equals the pinned route", all(r["returned_provider"] == X.ROUTES[r["model"]]["provider_name"] and
                                                      r["returned_model"] in (X.ROUTES[r["model"]]["model"], X.ROUTES[r["model"]]["slug"]) for r in calls.values()))
    add("no reasoning reported", all(not r.get("reasoning_tokens") and not r.get("reasoning_present") for r in calls.values()))
    rids = [r["response_id"] for r in calls.values() if r.get("response_id")]
    add("provider response IDs unique", len(rids) == len(set(rids)))
    add("temperature 1 in Stage 1, 0 in Stage 2", all(r["temperature"] == (1 if r["id"].split("|")[1] == "s1" else 0) for r in calls.values()))
    spent = sum((X.dec(x.get("cost")) for x in ledger), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in ledger), Decimal(0))
    add(f"committed spend within the ${C.CAP_USD} cap", spent <= C.CAP_USD, f"{spent:.6f}")
    add("ledger reconciles with call records", sum((X.dec(x.get("cost")) for x in ledger if x.get("outcome") == "completed"), Decimal(0))
        == sum((X.dec(r.get("cost")) for r in calls.values()), Decimal(0)))
    add("no persisted halt", not status.get("halt"), status.get("halt"))
    if man2:
        add("Stage 2 rows equal the frozen manifest", {r["id"]: X.digest(r) for r in rows2} == man2["id_digest"], len(rows2))
        add("Stage 2 complete", all(r["id"] in calls for r in rows2), sum(r["id"] not in calls for r in rows2))
        add("no probe shows its own target (or step 3 in Hidden/Written)", leakage(rows2) == 0, leakage(rows2))
        cues = Counter((r["task"], r["ends"], r["cond"], r["cues"]) for r in rows2)
        add("every cue context asked of all three models once", set(cues.values()) == {3}, len(cues))
        if recs:
            rc = recount(paths, ans)
            diff = 0
            for r in recs:
                v = rc[r["task"], r["ends"], r["model"], r["dir"]]
                for k in ("shown", "hidden", "written", "peer_shown", "peer_hidden", "peer_written", "redo", "hidden_paired"):
                    a, b = r[k], v[k]
                    if (a is None) != (b is None) or (a is not None and abs(a - b) > 1e-12):
                        diff += 1
            add("independent recount equals score()", diff == 0, f"{diff} differing values over {len(recs)} records")
            add("redo, hidden_paired and mode defined on the same replies", all((r["redo"] is None) == (r["hidden_paired"] is None) == (r["mode"] is None)
                                                                            for r in recs))
    return ck


def figure(est_tab, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out.mkdir(parents=True, exist_ok=True)
    order = [("shown", "Shown"), ("written", "Written"), ("hidden", "Hidden"), ("redo", "Redo*"), ("hidden_paired", "Hidden, paired*")]
    color = {"shown": "#2a6fb0", "written": "#3f9b6e", "hidden": "#c0623a", "redo": "#6b6b6b", "hidden_paired": "#c0623a"}
    fig, axs = plt.subplots(2, 2, figsize=(10, 7.2), sharey=True)
    for i, t in enumerate(C.TASKS):
        for j, d in enumerate("FB"):
            ax = axs[i][j]
            for k, (f, lab) in enumerate(order):
                v = est_tab[t][d]["levels"][f]["pooled"]
                if v is None:
                    continue
                hollow = f == "hidden_paired"
                ax.errorbar(k, 100 * v[0], yerr=[[100 * (v[0] - v[1])], [100 * (v[2] - v[0])]], fmt="o", ms=8, color=color[f],
                            mfc="white" if hollow else color[f], mew=2, capsize=0, elinewidth=1.5)
                ax.annotate(f"{100 * v[0]:.0f}", (k, 100 * v[2]), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=8, color="#333")
            m = est_tab[t][d]["levels"]["mode"]["pooled"]
            if m is not None:
                ax.plot([2.65, 4.35], [100 * m[0]] * 2, color="#222", lw=1.2, ls="--")
                ax.annotate(f"Mode* {100 * m[0]:.0f}", (2.65, 100 * m[0]), textcoords="offset points", xytext=(0, -11), ha="left", fontsize=8)
            ax.axhline(100 * UNIFORM, color="#999", lw=0.8, ls=":")
            ax.axvline(2.5, color="#ddd", lw=0.8)
            ax.set_xticks(range(len(order)), [o[1] for o in order], fontsize=9)
            ax.set_ylim(0, 105)
            ax.set_title(f"{TNAME[t]}: {DIR[d]}", fontsize=10)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.grid(axis="y", color="#eee", lw=0.6)
            ax.set_axisbelow(True)
            if j == 0:
                ax.set_ylabel("Agreement (%)")
    fig.suptitle("Exp111: agreement with the model's own sampled step, pooled over models (95% endpoint-pair bootstrap)", fontsize=11)
    fig.text(0.5, 0.005, "Shown, Written, Hidden: all valid reference paths. *Redo, Hidden-paired and Mode: only paths with a same-cue partner. "
             "Dotted line: 1/6.", ha="center", fontsize=8, color="#444")
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    fig.savefig(out / "e111_five_steps.png", dpi=150)
    plt.close(fig)


def write_csv(p, rows):
    if not rows:
        return
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def estimates(recs):
    tab = {}
    for t in C.TASKS:
        tab[t] = {}
        for d in "FB":
            x = dict(levels={}, contrasts={}, contrasts_no_doubles={}, n_pairs={}, written={})
            for f in LEVELS:
                x["levels"][f] = {s: est(recs, t, d, f, None if s == "pooled" else s) for s in ("pooled",) + C.MODELS}
                x["n_pairs"][f] = n_pairs(recs, t, d, f)
            for c in CONTRAST_NAMES:
                x["contrasts"][c] = {s: est(recs, t, d, c, None if s == "pooled" else s) for s in ("pooled",) + C.MODELS}
                x["contrasts_no_doubles"][c] = {s: est(recs, t, d, c, None if s == "pooled" else s, doubles=False) for s in ("pooled",) + C.MODELS}
                x["n_pairs"][c] = n_pairs(recs, t, d, c)
            x["written"] = {s: written_diag(recs, t, d, None if s == "pooled" else s) for s in ("pooled",) + C.MODELS}
            x["model_diffs"] = {f"{a}-{b}|{m}": model_minus_model(recs, t, d, m, a, b) for a, b in MODEL_PAIRS for m in MODEL_MEASURES}
            tab[t][d] = x
    direct = dict(
        places_minus_dice={f"{d}|{c}|{s}": safe(F.places_minus_dice, recs, d, c, None if s == "pooled" else s, n=N_BOOT)
                           for d in "FB" for c in CONTRAST_NAMES[:4] for s in ("pooled",) + C.MODELS},
        forward_minus_backward={f"{t}|{c}|{s}": safe(F.forward_minus_backward, recs, t, c, None if s == "pooled" else s, n=N_BOOT)
                                for t in C.TASKS for c in CONTRAST_NAMES[:4] for s in ("pooled",) + C.MODELS})
    return tab, direct


def tables_md(s):
    tab, direct = s["estimates"], s["direct"]
    L = ["# Experiment 111 tables", "", "Generated by `python -m spar_dynamic.five_steps analyse`. Percent agreement with the model's own valid Stage 1",
         "replies (contrasts in percentage points). Pooled: models averaged within each endpoint pair, then pairs averaged; 95% intervals from",
         "10,000 whole-pair resamples (seed 111). Redo, Hidden-paired and Mode use only replies with a same-cue partner. NA: undefined.", ""]
    L += ["## Stage 1", "", "| Task | Model | Valid | Distinct paths / pair | Modal path share | Full-path repeat (LOO) | Distinct step 2 / 3 / 4 | Stay share |",
          "|---|---|---|---|---|---|---|---|"]
    for k, v in s["stage1"].items():
        t, p = k.split("|")
        md = v["mean_distinct"] or {}
        L.append(f"| {TNAME[t]} | {C.LABEL[p]} | {v['valid']}/{v['n']} | {v['mean_distinct_paths']} | {pc(v['mean_modal_share'])}% | "
                 f"{pc(v['loo_full_path_agreement'])}% | {md.get('step2')} / {md.get('step3')} / {md.get('step4')} | {pc(v['stay_share'])}% |")
    L += ["", "Interior choices (steps 2 to 4), share of each option:", "", "| Task | Model | " + " | ".join(F.PLACES) + " |", "|---|---|" + "---|" * 6]
    for k, v in s["stage1"].items():
        t, p = k.split("|")
        if v["interior_share"]:
            L.append(f"| {TNAME[t]} | {C.LABEL[p]} | " + " | ".join(f"{F.OPTIONS[t][i]}: {pc(v['interior_share'][F.OPTIONS[t][i]])}" for i in range(6)) + " |")
    L += ["", "Stage 1 status counts:", "", "| Task | Model | Statuses |", "|---|---|---|"]
    for k, v in s["stage1"].items():
        t, p = k.split("|")
        L.append(f"| {TNAME[t]} | {C.LABEL[p]} | {json.dumps(v['status'])} |")
    L += ["", "Same-cue partner coverage (share of valid reference paths that have a partner sharing the Hidden cue):", "",
          "| Task | Direction | DeepSeek | GLM | Kimi | All |", "|---|---|---|---|---|---|"]
    for t in C.TASKS:
        for d in "FB":
            cs = s["cue_support"]
            L.append(f"| {TNAME[t]} | {d} | " + " | ".join(f"{cs[f'{t}|{d}|{p}']['with_partner']}/{cs[f'{t}|{d}|{p}']['paths']}" for p in C.MODELS + ("all",)) + " |")
    if not tab:
        return "\n".join(L)
    L += ["", "## Agreement levels, pooled", "", "| Task | Direction | Shown | Written | Hidden | Redo* | Hidden-paired* | Mode* |", "|---|---|---|---|---|---|---|---|"]
    for t in C.TASKS:
        for d in "FB":
            lv = tab[t][d]["levels"]
            L.append(f"| {TNAME[t]} | {d} | " + " | ".join(iv(lv[f]["pooled"], True) for f in ("shown", "written", "hidden", "redo", "hidden_paired", "mode")) + " |")
    L += ["", "## Agreement levels by model", "", "| Task | Dir | Model | Shown | Written | Hidden | Redo* | Hidden-paired* | Mode* |", "|---|---|---|---|---|---|---|---|---|"]
    for t in C.TASKS:
        for d in "FB":
            lv = tab[t][d]["levels"]
            for p in C.MODELS:
                L.append(f"| {TNAME[t]} | {d} | {C.LABEL[p]} | " + " | ".join(iv(lv[f][p], True) for f in ("shown", "written", "hidden", "redo", "hidden_paired", "mode")) + " |")
    for title, key in (("## Contrasts (all 36 pairs)", "contrasts"), ("## Contrasts without the six identical-endpoint pairs", "contrasts_no_doubles")):
        L += ["", title, "", "| Task | Dir | Contrast | Pooled | DeepSeek | GLM | Kimi |", "|---|---|---|---|---|---|---|"]
        for t in C.TASKS:
            for d in "FB":
                for c in CONTRAST_NAMES:
                    x = tab[t][d][key][c]
                    L.append(f"| {TNAME[t]} | {d} | {c} | {iv(x['pooled'])} | " + " | ".join(iv(x[p]) for p in C.MODELS) + " |")
    L += ["", "## Direct tests of differences", "", "Places minus Dice (tasks resampled separately):", "", "| Direction | Contrast | Pooled | DeepSeek | GLM | Kimi |",
          "|---|---|---|---|---|---|"]
    for d in "FB":
        for c in CONTRAST_NAMES[:4]:
            L.append(f"| {d} | {c} | " + " | ".join(iv(direct["places_minus_dice"][f"{d}|{c}|{s}"]) for s in ("pooled",) + C.MODELS) + " |")
    L += ["", "Forward minus Backward (paired within endpoint pair):", "", "| Task | Contrast | Pooled | DeepSeek | GLM | Kimi |", "|---|---|---|---|---|---|"]
    for t in C.TASKS:
        for c in CONTRAST_NAMES[:4]:
            L.append(f"| {TNAME[t]} | {c} | " + " | ".join(iv(direct["forward_minus_backward"][f"{t}|{c}|{s}"]) for s in ("pooled",) + C.MODELS) + " |")
    L += ["", "## Model differences (paired within endpoint pair, common support)", "", "| Task | Dir | Measure | DeepSeek − GLM | DeepSeek − Kimi | GLM − Kimi |",
          "|---|---|---|---|---|---|"]
    for t in C.TASKS:
        for d in "FB":
            for m in MODEL_MEASURES:
                cells = []
                for a, b in MODEL_PAIRS:
                    v = tab[t][d]["model_diffs"][f"{a}-{b}|{m}"]
                    cells.append("NA" if v is None else f"{iv(v[:3])} (n={v[3]})")
                L.append(f"| {TNAME[t]} | {d} | {m} | " + " | ".join(cells) + " |")
    L += ["", "## Written diagnostics (reply-weighted, descriptive)", "",
          "| Task | Dir | Scope | Replies | Middle right | Target if middle right (n) | Target if middle wrong (n) | Gain if right | Gain if wrong | Joint hit | Hidden says middle (n) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for t in C.TASKS:
        for d in "FB":
            for sc in ("pooled",) + C.MODELS:
                w = tab[t][d]["written"][sc]
                L.append(f"| {TNAME[t]} | {d} | {C.LABEL.get(sc, 'Pooled')} | {w['n']} | {pc(w['middle'])}% | {pc(w['target_right'])}% ({w['n_right']}) | "
                         f"{pc(w['target_wrong'])}% ({w['n_wrong']}) | {pp(w['gain_right'])} | {pp(w['gain_wrong'])} | {pc(w['joint'])}% | "
                         f"{pc(w['says_middle'])}% ({w['middle_n']}) |")
    L += ["", "## Stage 2 answer statuses", "", "| Task | Model | Condition | Statuses |", "|---|---|---|---|"]
    for k, v in s["stage2_status"].items():
        t, p, c = k.split("|")
        L.append(f"| {TNAME[t]} | {C.LABEL[p]} | {c} | {json.dumps(v)} |")
    return "\n".join(L)


def main(exp=None, write_out=True):
    exp = Path(exp or C.EXP)
    man1 = json.loads((exp / "manifest_stage1.json").read_text(encoding="utf-8"))
    p2 = exp / "manifest_stage2.json"
    man2 = json.loads(p2.read_text(encoding="utf-8")) if p2.exists() else None
    rows1 = C.stage1_rows()
    calls = {r["id"]: r for r in RN.jl(exp / "raw" / "calls.jsonl")}
    ledger = RN.jl(exp / "raw" / "ledger.jsonl")
    status = json.loads((exp / "run_status.json").read_text(encoding="utf-8")) if (exp / "run_status.json").exists() else {}
    paths, s1recs, unresolved = C.paths_from(rows1, calls)
    ok, gate = C.gate(rows1, s1recs)
    rows2 = C.stage2_rows(paths) if man2 else []
    ans, arecs = C.answers_from(rows2, calls) if man2 else ({}, [])
    recs = F.score(paths, ans) if man2 else []
    recs1 = F.score(paths, {})     # partner coverage only
    s = dict(tag=C.TAG, gate=dict(ok=ok, **gate), run=run_stats(calls, ledger, rows1, rows2), stage1=stage1_descriptives(paths, s1recs),
             cue_support=cue_support(recs1), estimates={}, direct={},
             stage2_status={f"{t}|{p}|{c}": dict(Counter(a["status"] for a in arecs if a["task"] == t and a["model"] == p and a["cond"] == c))
                            for t in C.TASKS for p in C.MODELS for c in C.CONDS} if man2 else {})
    if man2:
        s["estimates"], s["direct"] = estimates(recs)
    ck = checks_of(exp, man1, man2, rows1, rows2, calls, ledger, unresolved, recs, ans, paths, status)
    s["checks"] = ck
    s["checks_passed"], s["checks_total"] = sum(c["ok"] for c in ck), len(ck)
    complete = man2 is not None and not unresolved and all(r["id"] in calls for r in rows2)
    s["status"] = C.STATUS_DONE if complete and s["checks_passed"] == s["checks_total"] else "INCOMPLETE_OR_CHECK_FAILED"
    md = tables_md(s)
    if write_out:
        res_d, fig_d = exp / "results", exp / "figures"
        res_d.mkdir(parents=True, exist_ok=True)
        (res_d / "tables.md").write_text(md + "\n", encoding="utf-8", newline="\n")
        (res_d / "CHECKS.md").write_text("# Experiment 111 checks\n\n| Check | OK | Detail |\n|---|---|---|\n" + "\n".join(
            f"| {c['name']} | {'yes' if c['ok'] else '**NO**'} | {c['detail']} |" for c in ck) + "\n", encoding="utf-8", newline="\n")
        write_csv(res_d / "e111_stage1.csv", s1recs)
        write_csv(res_d / "e111_answers.csv", arecs)
        write_csv(res_d / "e111_records.csv", recs)
        rows = []
        for t, dd in s["estimates"].items():
            for d, x in dd.items():
                for grp in ("levels", "contrasts", "contrasts_no_doubles"):
                    for m, v in x[grp].items():
                        for sc, e in v.items():
                            rows.append(dict(task=t, dir=d, kind=grp, measure=m, scope=sc, est=e and e[0], lo=e and e[1], hi=e and e[2]))
        write_csv(res_d / "e111_estimates.csv", rows)
        out = dict(s)
        (res_d / "summary.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        if s["estimates"]:
            figure(s["estimates"], fig_d)
        RN.write(exp / "run_record.json", dict(tag=C.TAG, status=s["status"], run=s["run"], checks=f"{s['checks_passed']}/{s['checks_total']}",
                                               stage1_manifest_sha256=X.digest(man1), stage2_manifest_sha256=X.digest(man2) if man2 else None,
                                               gate=s["gate"], routes={k: {a: str(v) for a, v in r.items()} for k, r in X.ROUTES.items()}))
    s["_md"] = md
    return s

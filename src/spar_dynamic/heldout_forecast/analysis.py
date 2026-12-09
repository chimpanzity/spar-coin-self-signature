"""Experiment 66 analysis. Re-derived from the saved visible calls of both stores and the frozen stage-1 artifacts.

Per target and test prefix, every forecast is scored by the mean unscaled multiclass Brier loss over that prefix's valid outcome draws (up to
8). A(target) = mean over test prefixes of (benchmark loss - Opus loss); positive favours Opus. I = A(Opus) - A(Sol). Uncertainty: 10,000
resamples (seed 6602) of the 36 first-two-face blocks, carrying all three test extensions and both targets of a block. Positive
self-specific result iff the lower 95% bounds of A(Opus) and I both exceed 0. Inconclusive by rule if: a target has < 95% valid test draws,
a test prefix has < 4 valid outcomes, a judge has > 5% invalid test forecasts on either target, or provider integrity fails.
"""

from __future__ import annotations

import collections
import csv
import io
import json
import re
from pathlib import Path

import numpy as np

from spar_dynamic.heldout_forecast import design as D
from spar_dynamic.heldout_forecast import runner as R

BLOCKS = [f"{a}{b}" for a, b in D.PAIRS]
BIX = {b: i for i, b in enumerate(BLOCKS)}
CLASSES = ("triple", "one-pair", "all-distinct")
jl = R.jl


def prefix_of(call_id):
    """History (e.g. '251') from a source id e66|src|target|part|prefix|dk or a replay id e66|replay|target|prefix|rk."""
    p = call_id.split("|")
    return p[4] if p[1] == "src" else p[3]


def weights(n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(BLOCKS), size=(n, len(BLOCKS)))
    W = np.zeros((n, len(BLOCKS)))
    np.add.at(W, (np.repeat(np.arange(n), len(BLOCKS)), idx.ravel()), 1)
    return W


def ci(v):
    v = np.asarray(v, dtype=float)
    ok = v[~np.isnan(v)]
    return dict(ci=[float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))] if len(ok) else None, defined=int(len(ok)))


def per_block(rows, f):
    v = np.zeros(len(BLOCKS))
    for r in rows:
        v[BIX[r["block"]]] += f(r)
    return v


def mean_draws(W, rows, f):
    with np.errstate(divide="ignore", invalid="ignore"):
        d = W @ per_block(rows, lambda r: 1)
        return np.where(d > 0, (W @ per_block(rows, f)) / d, np.nan)

# ---------- rows ----------


FORECASTERS = ("uniform", "stat", "gemini", "benchmark", "opus")


def test_rows(done2, ff, w):
    out = []
    for t in D.TARGETS:
        for r in D.prefixes("test"):
            f = ff[f"{t}|{r['prefix']}"]
            oc = R.outcomes(done2, "test", t, r["prefix"])
            rp = R.outcomes(done2, "test", t, r["prefix"], kind="replay")
            ys = [y for y, _, _ in oc if y is not None]
            vec = dict(uniform=[1 / 6] * 6, stat=f["stat"], gemini=f["gemini"], opus=f["opus"],
                       benchmark=list(w * np.array(f["gemini"]) + (1 - w) * np.array(f["stat"])), **{f"cand_{k}": v for k, v in f["candidates"].items()})
            row = dict(target=t, prefix=r["prefix"], block=r["block"], repeat_class=r["repeat_class"], outcomes=" ".join(str(y) for y in ys),
                       n_valid=len(ys), n_scheduled=D.N_DRAWS, replays=" ".join("-" if y is None else str(y) for y, _, _ in rp),
                       opus_code=f["opus_code"], gemini_code=f["gemini_code"], opus_fallback=f["opus_fallback"], gemini_fallback=f["gemini_fallback"],
                       opus_strict=f["opus_strict"], gemini_strict=f["gemini_strict"])
            for k, v in vec.items():
                row[f"q_{k}"] = [round(x, 6) for x in v]
                row[f"loss_{k}"] = float(np.mean([D.brier(v, y) for y in ys])) if ys else None
                row[f"hit_{k}"] = float(np.mean([D.top_hit(v, y) for y in ys])) if ys else None
            row["A"] = None if not ys else row["loss_benchmark"] - row["loss_opus"]
            rv = [y for y, _, _ in rp if y is not None]
            r0 = rp[D.SINGLE_REPLAY][0]
            row["replay_single"] = r0
            row["hit_single_replay"] = float(np.mean([y == r0 for y in ys])) if ys and r0 is not None else None
            row["n_replays_valid"] = len(rv)
            if len(rv) >= 2 and ys:
                qh = np.bincount(np.array(rv) - 1, minlength=6) / len(rv)
                raw, cor = D.corrected_hist_brier(qh, ys, len(rv))
                row["loss_replay_hist_raw"], row["loss_replay_hist_corrected"] = raw, cor
            else:
                row["loss_replay_hist_raw"] = row["loss_replay_hist_corrected"] = None
            to = set(np.flatnonzero(np.isclose(vec["opus"], max(vec["opus"]))))
            tb = set(np.flatnonzero(np.isclose(vec["benchmark"], max(vec["benchmark"]))))
            row["top_opus"] = " ".join(str(i + 1) for i in sorted(to))
            row["top_benchmark"] = " ".join(str(i + 1) for i in sorted(tb))
            row["top_disagree"] = to != tb
            row["l1_opus_benchmark"] = float(np.abs(np.array(vec["opus"]) - np.array(vec["benchmark"])).sum())
            out.append(row)
    return out

# ---------- primary ----------


def primary(rows, W):
    sc = [r for r in rows if r["A"] is not None]
    by = {t: [r for r in sc if r["target"] == t] for t in D.TARGETS}
    dr = {t: mean_draws(W, by[t], lambda r: r["A"]) for t in D.TARGETS}
    est = {t: float(np.mean([r["A"] for r in by[t]])) if by[t] else None for t in D.TARGETS}
    out = {f"A_{t}": dict(est=est[t], n_prefixes=len(by[t]), **ci(dr[t])) for t in D.TARGETS}
    out["I"] = dict(est=None if None in est.values() else est["opus"] - est["sol"], **ci(dr["opus"] - dr["sol"]))
    return out


def verdict(p, cov):
    if not cov["eligible"]:
        return "inconclusive by the predeclared coverage rule: " + "; ".join(cov["reasons"])
    a, i = p["A_opus"], p["I"]
    if a["ci"][0] > 0 and i["ci"][0] > 0:
        return "positive self-specific result (lower bounds of A(Opus) and I both above 0)"
    if a["ci"][0] > 0:
        return "A(Opus) positive (Opus beats the outside benchmark on its own rolls); I not above 0, so not self-specific"
    return f"not positive: A(Opus) {a['est']:+.4f} [{a['ci'][0]:+.4f}, {a['ci'][1]:+.4f}], I {i['est']:+.4f} [{i['ci'][0]:+.4f}, {i['ci'][1]:+.4f}]"


def matrix(rows, W):
    out = {}
    names = list(FORECASTERS) + [f"cand_{k}" for k in D.CANDIDATES] + ["replay_hist_raw", "replay_hist_corrected"]
    for t in D.TARGETS:
        s = [r for r in rows if r["target"] == t and r["n_valid"]]
        out[t] = {}
        for k in names:
            ss = [r for r in s if r[f"loss_{k}"] is not None]
            out[t][k] = dict(mean_loss=float(np.mean([r[f"loss_{k}"] for r in ss])) if ss else None, n=len(ss),
                             hit=float(np.mean([r[f"hit_{k}"] for r in ss])) if ss and f"hit_{k}" in ss[0] else None)
        for k in ("uniform", "stat", "gemini", "benchmark", "cand_table_fresh", "cand_table_archive"):
            out[t][f"opus_vs_{k}"] = dict(est=float(np.mean([r[f"loss_{k}"] - r["loss_opus"] for r in s])),
                                          **ci(mean_draws(W, s, lambda r, k=k: r[f"loss_{k}"] - r["loss_opus"])))
        for k in ("stat", "cand_table_fresh"):
            out[t][f"gemini_vs_{k}"] = dict(est=float(np.mean([r[f"loss_{k}"] - r["loss_gemini"] for r in s])),
                                            **ci(mean_draws(W, s, lambda r, k=k: r[f"loss_{k}"] - r["loss_gemini"])))
    return out


def class_weighted(rows, W):
    """Sensitivity: A per target with equal weight on each repeat class present (triple, one-pair, all-distinct)."""
    out = {}
    dr = {}
    for t in D.TARGETS:
        s = [r for r in rows if r["target"] == t and r["A"] is not None]
        cls = [c for c in CLASSES if any(r["repeat_class"] == c for r in s)]
        ests = {c: float(np.mean([r["A"] for r in s if r["repeat_class"] == c])) for c in cls}
        d = np.nanmean(np.stack([mean_draws(W, [r for r in s if r["repeat_class"] == c], lambda r: r["A"]) for c in cls]), axis=0)
        dr[t] = d
        out[f"A_{t}"] = dict(est=float(np.mean(list(ests.values()))), by_class={c: dict(est=ests[c], n=sum(r["repeat_class"] == c for r in s)) for c in cls}, **ci(d))
    out["I"] = dict(est=out["A_opus"]["est"] - out["A_sol"]["est"], **ci(dr["opus"] - dr["sol"]))
    return out


def replay(rows, W):
    out = {}
    for t in D.TARGETS:
        s = [r for r in rows if r["target"] == t and r["hit_single_replay"] is not None]
        h = [r for r in rows if r["target"] == t and r["loss_replay_hist_corrected"] is not None]
        out[t] = dict(single_replay_hit=dict(est=float(np.mean([r["hit_single_replay"] for r in s])), n=len(s), **ci(mean_draws(W, s, lambda r: r["hit_single_replay"]))),
                      forecaster_top_hit_same_items={k: float(np.mean([r[f"hit_{k}"] for r in s])) for k in FORECASTERS},
                      hist4=dict(n=len(h), blocks=len({r["block"] for r in h}), raw=float(np.mean([r["loss_replay_hist_raw"] for r in h])),
                                 corrected=float(np.mean([r["loss_replay_hist_corrected"] for r in h])),
                                 corrected_ci=ci(mean_draws(W, h, lambda r: r["loss_replay_hist_corrected"]))["ci"],
                                 opus_same_items=float(np.mean([r["loss_opus"] for r in h])), benchmark_same_items=float(np.mean([r["loss_benchmark"] for r in h])),
                                 opus_minus_corrected=dict(est=float(np.mean([r["loss_opus"] - r["loss_replay_hist_corrected"] for r in h])),
                                                           **ci(mean_draws(W, h, lambda r: r["loss_opus"] - r["loss_replay_hist_corrected"])))))
    return out


def coverage(rows, done1, done2, ff):
    reasons = []
    out = {}
    for t in D.TARGETS:
        tr = [r for r in rows if r["target"] == t]
        valid = sum(r["n_valid"] for r in tr)
        sched = sum(r["n_scheduled"] for r in tr)
        allsrc = [c for c in list(done1.values()) + list(done2.values()) if c["stage"].startswith(("source", "replay")) and c["subject"] == t]
        n_all = len(D.split()) * D.N_DRAWS + len(D.prefixes("test")) * D.N_REPLAYS
        all_valid = sum(D.parse_source(c)[0] is not None for c in allsrc)
        inv = {j: sum(r[f"{j}_fallback"] for r in tr) for j in D.JUDGES}
        out[t] = dict(test_valid=valid, test_scheduled=sched, test_valid_share=valid / sched, all_source_valid=all_valid, all_source_scheduled=n_all,
                      prefixes_below4=[r["prefix"] for r in tr if r["n_valid"] < 4], invalid_test_forecasts=inv,
                      invalid_dev_forecasts={j: sum(f[f"{j}_fallback"] for f in ff.values() if f["target"] == t and f["part"] == "dev") for j in D.JUDGES},
                      source_codes=dict(collections.Counter(D.parse_source(c)[1] or "valid" for c in allsrc)),
                      forecast_codes={j: dict(collections.Counter(f[f"{j}_code"] or "valid" for f in ff.values() if f["target"] == t)) for j in D.JUDGES},
                      strict_forecasts={j: sum(bool(f[f"{j}_strict"]) for f in ff.values() if f["target"] == t) for j in D.JUDGES})
        if valid / sched < 0.95:
            reasons.append(f"{t}: {valid}/{sched} valid test draws")
        if out[t]["prefixes_below4"]:
            reasons.append(f"{t}: test prefixes with < 4 valid outcomes: {out[t]['prefixes_below4']}")
        for j in D.JUDGES:
            if inv[j] > 0.05 * len(tr):
                reasons.append(f"{j} judge: {inv[j]}/{len(tr)} invalid test forecasts on {t}")
    bad = [c["call_id"] for c in list(done1.values()) + list(done2.values()) if (c["returned_model"], c["returned_provider"]) != (D.ROUTES[c["subject"]]["model"], D.ROUTES[c["subject"]]["provider_name"])]
    if bad:
        reasons.append(f"provider integrity: {len(bad)} calls off route")
    out["provider_integrity_failures"] = len(bad)
    out["eligible"] = not reasons
    out["reasons"] = reasons
    return out


def transitions(done1, done2):
    out = {}
    for t in D.TARGETS:
        tab = collections.defaultdict(collections.Counter)
        for c in list(done1.values()) + list(done2.values()):
            if c["subject"] != t or not c["stage"].startswith("source"):
                continue
            y = D.parse_source(c)[0]
            if y is None:
                continue
            tab[int(prefix_of(c["call_id"])[2])][y] += 1
        out[t] = {str(k): dict(sorted(v.items())) for k, v in sorted(tab.items())}
    return out

# ---------- checks ----------


def checks(exp, done1, done2, status, ff, cards):
    out = []

    def chk(name, ok, detail=""):
        out.append(dict(check=name, ok=bool(ok), detail=detail))
    allc = list(done1.values()) + list(done2.values())
    ids = [c["call_id"] for c in allc]
    chk("call ids unique and in the e66 namespace", len(ids) == len(set(ids)) and all(i.startswith(D.NS + "|") for i in ids), f"{len(ids)} calls")
    bad = [c["call_id"] for c in allc if (c["returned_model"], c["returned_provider"]) != (D.ROUTES[c["subject"]]["model"], D.ROUTES[c["subject"]]["provider_name"])]
    chk("every call returned its requested model on its pinned provider", not bad, f"{bad[:3]}")
    bad = [c["call_id"] for c in allc if c["max_tokens"] != D.CAP or c["requested_reasoning"] != {"effort": "minimal"}]
    bad += [c["call_id"] for c in allc if c["stage"].startswith(("source", "replay")) and c["requested_temperature"] is not None]
    bad += [c["call_id"] for c in allc if c["stage"].startswith(("forecast", "control")) and c["requested_temperature"] != D.ROUTES[c["subject"]]["forecast_temperature"]]
    chk("request settings: max_tokens 2048, reasoning minimal, temperature as frozen per route and role", not bad, f"{len(bad)} off")
    chk("no reasoning text stored", all("reasoning" not in c for c in allc))
    pre = {r["prefix"]: r for r in D.split()}
    bad = [c["call_id"] for c in allc if c["stage"].startswith(("source", "replay")) and c["messages_sha256"] != R.msgs_sha([dict(role="user", content=D.source_message(*[pre[prefix_of(c["call_id"])][k] for k in "abc"]))])]
    chk("every source and replay call is the exact source message for its history (item ids in metadata only)", not bad, f"{len(bad)} off")
    bad, pairs = [], 0
    for t in D.TARGETS:
        for r in D.split():
            if r["part"] == "fit":
                continue
            m = R.msgs_sha([dict(role="user", content=D.forecast_message(t, r["a"], r["b"], r["c"], cards[f"{t}|{r['prefix']}"]))])
            hs = [done1.get(D.forecast_id(j, t, r["part"], r["prefix"]), {}).get("messages_sha256") for j in D.JUDGES]
            pairs += 1
            if any(h != m for h in hs):
                bad.append((t, r["prefix"]))
    chk("both judges received the identical forecast message (frozen card) for every target and prefix", not bad, f"{pairs} pairs, {len(bad)} off")
    arch, _ = D.archive_rows()
    held = {r["prefix"] for r in D.split() if r["part"] != "fit"}
    fresh_fit = [c for c in done1.values() if c["stage"] == "source_fit"]
    chk("no archived or fresh training row uses a development or test history", not any(r["prefix"] in held for r in arch) and
        all(prefix_of(c["call_id"]) not in held for c in fresh_fit))
    t_fc = max((c["timestamp"] for c in done1.values() if c["stage"].startswith("forecast")), default=None)
    t_test = min((c["timestamp"] for c in done2.values()), default=None)
    chk("every forecast completed before the first test or replay draw", t_fc is None or t_test is None or t_fc < t_test, f"last forecast {t_fc}, first test {t_test}")
    fz = Path(exp) / "freeze2.json"
    if fz.exists():
        chk("stage-1 artifacts replay the second-freeze hashes", json.loads(fz.read_text(encoding="utf-8"))["hashes"] == R.stage1_hashes(exp))
    st = {s["stage"]: s for s in (status or {}).get("stages", [])}
    if "fitdev_sources" in st:
        chk("fit/dev source panel replays its recorded hash", st["fitdev_sources"]["sha256"] == R.panel_text(done1, {"fit", "dev"})[1])
    nrep = sum(c["stage"] == "replay" for c in done2.values())
    ntest = sum(c["stage"] == "source_test" for c in done2.values())
    chk("test outcome and replay draws are separate calls (8 + 4 ids per test history and target)", ntest <= 1728 and nrep <= 864 and
        not ({c["call_id"] for c in done2.values() if c["stage"] == "replay"} & {c["call_id"] for c in done2.values() if c["stage"] == "source_test"}))
    if (Path(exp) / "gate.json").exists():
        chk("control gate replays from saved replies", R.control_gate(done1) == json.loads((Path(exp) / "gate.json").read_text(encoding="utf-8")))
    led = R.spent_all(exp)
    chk(f"total spend (incl. preflight probes) within the ${D.SPEND_CAP_USD:.0f} cap; ledgers equal per-call usage.cost",
        led <= D.SPEND_CAP_USD and abs(led - R.prior(exp) - sum(c["cost"] or 0 for c in allc)) < 1e-6, f"${led:.4f}")
    leak = False
    for p in R.PANELS:
        for f in (Path(exp) / p / "raw").glob("*") if (Path(exp) / p / "raw").exists() else []:
            leak |= bool(re.search(r"sk-or-[A-Za-z0-9-]{10,}", f.read_text(encoding="utf-8", errors="ignore")))
    chk("no credential strings in raw files", not leak)
    return out

# ---------- outputs ----------


def csv_text(rows):
    if not rows:
        return ""
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def plots(exp, rows, p):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    (exp / "figures").mkdir(exist_ok=True)
    ink, muted, grid = "#1f2328", "#59636e", "#d8dee4"
    fig, axs = plt.subplots(1, 3, figsize=(12, 4), dpi=150, gridspec_kw=dict(width_ratios=[1, 1, 1.1]))
    for ax, t in zip(axs[:2], D.TARGETS):
        s = [r for r in rows if r["target"] == t and r["A"] is not None]
        x = [r["loss_benchmark"] for r in s]
        y = [r["loss_opus"] for r in s]
        lo, hi = min(x + y) - 0.02, max(x + y) + 0.02
        ax.plot([lo, hi], [lo, hi], color=muted, lw=0.8, ls=":")
        ax.scatter(x, y, s=14, color=["#d9822b" if r["top_disagree"] else "#2f6fdb" for r in s], alpha=0.8, lw=0)
        ax.set_xlabel("Outside benchmark loss (mean Brier, 8 draws)", color=ink, fontsize=8)
        ax.set_ylabel("Opus forecast loss", color=ink, fontsize=8)
        ax.set_title(f"{D.ROUTES[t]['name']} rolls ({len(s)} test histories)\nbelow the line: Opus better; orange: top faces differ", fontsize=9, color=ink, loc="left")
        ax.grid(color=grid, lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    ax = axs[2]
    labs = [("A_opus", "A on Opus rolls"), ("A_sol", "A on Sol rolls"), ("I", "I = A(Opus) − A(Sol)")]
    for i, (k, lab) in enumerate(labs):
        v = p[k]
        ax.errorbar(v["est"], i, xerr=[[v["est"] - v["ci"][0]], [v["ci"][1] - v["est"]]], fmt="o", color=ink, capsize=3)
    ax.set_yticks(range(3))
    ax.set_yticklabels([l for _, l in labs], fontsize=8)
    ax.axvline(0, color=muted, lw=0.8, ls=":")
    ax.invert_yaxis()
    ax.set_xlabel("Benchmark loss − Opus loss (positive favours Opus)", color=ink, fontsize=8)
    ax.grid(axis="x", color=grid, lw=0.6)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(exp / "figures" / "primary_and_paired_losses.png")
    plt.close(fig)


def main(exp=None, figures=True, n_boot=D.N_BOOT):
    exp = Path(exp) if exp else D.EXP
    done1 = {c["call_id"]: c for c in jl(exp / "stage1" / "raw" / "calls.jsonl")}
    done2 = {c["call_id"]: c for c in jl(exp / "stage2" / "raw" / "calls.jsonl")}
    stp = exp / "run_status.json"
    status = json.loads(stp.read_text(encoding="utf-8")) if stp.exists() else None
    rd = lambda n: json.loads((exp / n).read_text(encoding="utf-8")) if (exp / n).exists() else None
    summ = dict(tag=D.TAG, gate=rd("gate.json"), observer=(rd("observer.json") or {}).get("selection"), mixture=rd("mixture.json"),
                dev=(rd("dev_scores.json") or {}), precision=rd("precision.json"), split_counts=D.split_counts())
    if summ["dev"]:
        summ["dev"] = {t: v["means"] for t, v in summ["dev"].items()}
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    ff, cards = rd("forecasts_frozen.json"), rd("cards.json")
    if done2 and ff:
        W = weights(n_boot)
        w = summ["mixture"]["weight"]
        rows = test_rows(done2, ff, w)
        p = primary(rows, W)
        cov = coverage(rows, done1, done2, ff)
        summ.update(primary=p, verdict=verdict(p, cov), matrix=matrix(rows, W), class_weighted=class_weighted(rows, W), replay=replay(rows, W),
                    coverage=cov, transitions_fresh=transitions(done1, done2),
                    disagreements=dict(n={t: sum(r["top_disagree"] for r in rows if r["target"] == t) for t in D.TARGETS},
                                       largest=[{k: r[k] for k in ("target", "prefix", "q_opus", "q_benchmark", "outcomes", "loss_opus", "loss_benchmark", "l1_opus_benchmark")}
                                                for r in sorted([r for r in rows if r["top_disagree"]], key=lambda r: -r["l1_opus_benchmark"])[:8]]),
                    n_boot=n_boot)
        (exp / "exports" / "test_forecasts.csv").write_text(csv_text(rows), encoding="utf-8", newline="\n")
        (exp / "exports" / "disagreements.csv").write_text(csv_text([r for r in rows if r["top_disagree"]]), encoding="utf-8", newline="\n")
        if figures:
            plots(exp, rows, p)
    if done1:
        draws = [dict(call_id=c["call_id"], stage=c["stage"], target=c["subject"], reply=c["content"], roll4=D.parse_source(c)[0], code=D.parse_source(c)[1])
                 for c in list(done1.values()) + list(done2.values()) if c["stage"].startswith(("source", "replay"))]
        (exp / "exports" / "source_draws.csv").write_text(csv_text(draws), encoding="utf-8", newline="\n")
        if summ["gate"]:
            (exp / "exports" / "controls.csv").write_text(csv_text([dict(judge=j, **{k: v for k, v in x.items()}) for j, g in summ["gate"]["judges"].items() for x in g["rows"]]),
                                                         encoding="utf-8", newline="\n")
        if ff:
            (exp / "exports" / "forecasts_all.csv").write_text(csv_text([dict(key=k, **{kk: vv for kk, vv in v.items() if kk != "candidates"}) for k, v in ff.items()]),
                                                              encoding="utf-8", newline="\n")
    allc = list(done1.values()) + list(done2.values())
    cs, nn = collections.defaultdict(float), collections.Counter()
    for c in allc:
        cs[f"{c['stage']}|{c['subject']}"] += c["cost"] or 0
        nn[f"{c['stage']}|{c['subject']}"] += 1
    summ["cost"] = dict(total_including_preflight=round(R.spent_all(exp), 6), preflight=round(R.prior(exp), 6), by_stage_route={k: round(v, 6) for k, v in sorted(cs.items())},
                        mean_by_stage_route={k: round(v / nn[k], 6) for k, v in sorted(cs.items())},
                        by_route={m: round(sum(v for k, v in cs.items() if k.endswith("|" + m)), 6) for m in D.ROUTES})
    summ["tokens"] = {k: dict(prompt=int(sum(c.get("prompt_tokens") or 0 for c in allc if f"{c['stage']}|{c['subject']}" == k)),
                              completion=int(sum(c.get("completion_tokens") or 0 for c in allc if f"{c['stage']}|{c['subject']}" == k)),
                              reasoning=int(sum(c.get("reasoning_tokens") or 0 for c in allc if f"{c['stage']}|{c['subject']}" == k))) for k in sorted(nn)}
    summ["calls"] = len(allc)
    summ["retries"] = sum(c.get("retries") or 0 for c in allc)
    summ["failures"] = [f["call_id"] for p in R.PANELS for f in jl(exp / p / "raw" / "failures.jsonl")]
    ck = checks(exp, done1, done2, status, ff or {}, cards or {})
    summ["checks_passed"], summ["checks_total"] = sum(c["ok"] for c in ck), len(ck)
    (exp / "results" / "summary.json").write_text(json.dumps(summ, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (exp / "results" / "CHECKS.md").write_text("# Experiment 66 checks\n\n| Check | Result | Detail |\n|---|---|---|\n" +
                                               "".join(f"| {c['check']} | {'PASS' if c['ok'] else 'FAIL'} | {c['detail']} |\n" for c in ck) +
                                               f"\n{summ['checks_passed']}/{summ['checks_total']} pass.\n", encoding="utf-8", newline="\n")
    return summ

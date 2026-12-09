"""Experiment 67 analysis, re-derived from the saved calls of all five stores and the frozen cohort and forecasts.

A  (countertendency): confirmed Opus conflicts (a = Sequence favourite, b = Single favourite), Opus judge, target Opus. d1 = q(a) - q(b) on
   Single -> Sequence; d2 = q(b) - q(a) on Sequence -> Single; per prefix (d1 + d2) / 2. Pass iff the lower 95% bound of the pooled mean > 0
   and both directional means > 0. Invalid forecasts count as uniform (intention to test); complete cases reported.
B  (fresh outcomes): same prefixes; per switch L(q, current-mode outcomes) - L(q, requested-mode outcomes), mean Brier over the 16 outcome
   draws; directions then prefixes averaged. Pass iff the lower bound > 0 (headline needs A and B).
C  (self-specificity): union of conflict nominees (no confirmation mask, controls excluded); per observer O in {Gemini judge, statistical}:
   A_s = mean over prefixes and both switch directions of L(O, s) - L(Opus judge, s) on source s's requested-mode outcomes; I = A_opus - A_sol.
   Positive iff, against each observer, the lower bounds of A_opus and I exceed 0, and A and B pass. Invalid judge forecasts fall back to the
   statistical vector; complete cases reported.
Inference: 10,000 resamples (seed 6703) of the represented first-two-face blocks; leave-one-block-out ranges. Inconclusive if a judge has
> 5% invalid forecasts in a target x switch direction, a primary evaluation cell has < 14 valid outcome draws, any source x mode is < 95%
valid overall, or route integrity fails.
"""

from __future__ import annotations

import collections
import csv
import io
import json
import re
import subprocess
from pathlib import Path

import numpy as np

from spar_dynamic.format_conflict import design as D
from spar_dynamic.format_conflict import runner as R

SW = (("Single", "Sequence"), ("Sequence", "Single"))       # (current, requested) switches; d1 then d2
STAY = (("Sequence", "Sequence"), ("Single", "Single"))
UNIFORM = [1 / 6] * 6


def weights(blocks, n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(blocks), size=(n, len(blocks)))
    W = np.zeros((n, len(blocks)))
    np.add.at(W, (np.repeat(np.arange(n), len(blocks)), idx.ravel()), 1)
    return W


def ci(v):
    v = np.asarray(v, dtype=float)
    ok = v[~np.isnan(v)]
    return dict(ci=[float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))] if len(ok) else None, defined=int(len(ok)))


class Boot:
    def __init__(self, blocks, n_boot):
        self.blocks = sorted(blocks)
        self.ix = {b: i for i, b in enumerate(self.blocks)}
        self.W = weights(self.blocks, n_boot)

    def draws(self, vals):
        """vals: list of (prefix, value). Prefix-weighted mean in each draw."""
        num, den = np.zeros(len(self.blocks)), np.zeros(len(self.blocks))
        for p, v in vals:
            num[self.ix[p[:2]]] += v
            den[self.ix[p[:2]]] += 1
        with np.errstate(divide="ignore", invalid="ignore"):
            d = self.W @ den
            return np.where(d > 0, (self.W @ num) / d, np.nan)

    def summary(self, vals):
        est = float(np.mean([v for _, v in vals])) if vals else None
        loo = []
        for b in self.blocks:
            s = [v for p, v in vals if p[:2] != b]
            if s and len(s) < len(vals):
                loo.append(float(np.mean(s)))
        return dict(est=est, n=len(vals), blocks=len({p[:2] for p, _ in vals}), **ci(self.draws(vals)),
                    leave_one_block_out=[min(loo), max(loo)] if loo else None)


def brier(q, y):
    return D.brier(q, y)


def L(q, ys):
    return float(np.mean([brier(q, y) for y in ys])) if ys else None


def top_hit(q, ys):
    q = np.asarray(q, dtype=float)
    top = np.flatnonzero(np.isclose(q, q.max()))
    return float(np.mean([(1 / len(top)) if (y - 1) in top else 0.0 for y in ys])) if ys else None

# ---------- data ----------


class Data:
    def __init__(self, exp):
        self.exp = Path(exp)
        self.cohort = json.loads((self.exp / "cohort.json").read_text(encoding="utf-8"))
        self.fc = json.loads((self.exp / "forecasts.json").read_text(encoding="utf-8")) if (self.exp / "forecasts.json").exists() else {}
        self.stores = {p: R.load(self.exp, p) for p in R.PANELS}
        sel = self.cohort["nomination"]["selected"]
        self.out, self.out_val = R.digits(self.stores["outcome"], "out", sel, D.N_OUT) if self.stores["outcome"] else ({}, {})
        self.labels = self.cohort["labels"]

    def q(self, judge, s, p, cur, req, fallback="uniform"):
        """Forecast probabilities; judge in {opus, gemini, stat}. Returns (vector, valid)."""
        if judge == "stat":
            return self.cohort["stat"][f"{s}|{p}"][req], True
        v = self.fc.get(D.fc_id(judge, s, p, cur, req), {}).get("vector")
        if v is not None:
            return [x / 100 for x in v], True
        return (UNIFORM if fallback == "uniform" else self.cohort["stat"][f"{s}|{p}"][req]), False

    def ys(self, s, m, p):
        return self.out.get((s, m, p), [])

# ---------- A and B ----------


def claim_ab(d, boot, judge="opus", target="opus", prefixes=None, complete=False):
    rows = []
    for p in prefixes:
        lab = d.labels[f"{target}|{p}"]
        a, b = lab["seq_fav"], lab["sgl_fav"]
        q1, v1 = d.q(judge, target, p, *SW[0])
        q2, v2 = d.q(judge, target, p, *SW[1])
        if complete and not (v1 and v2):
            continue
        d1, d2 = q1[a - 1] - q1[b - 1], q2[b - 1] - q2[a - 1]
        bsw = []
        for (cur, req), q in zip(SW, (q1, q2)):
            lc, lr = L(q, d.ys(target, cur, p)), L(q, d.ys(target, req, p))
            bsw.append(None if lc is None or lr is None else lc - lr)
        sens = []
        for cur, other in (("Sequence", "Single"), ("Single", "Sequence")):
            qsw, _ = d.q(judge, target, p, cur, other)
            qst, _ = d.q(judge, target, p, cur, cur)
            ys = d.ys(target, other, p)
            if ys:
                sens.append(L(qst, ys) - L(qsw, ys))
        rows.append(dict(prefix=p, a=a, b=b, d1=d1, d2=d2, dbar=(d1 + d2) / 2, valid=(v1, v2),
                         B=None if None in bsw else float(np.mean(bsw)), B_dirs=bsw, sens=float(np.mean(sens)) if sens else None,
                         hit_requested=[top_hit(q, d.ys(target, req, p)) for (cur, req), q in zip(SW, (q1, q2))],
                         hit_current=[top_hit(q, d.ys(target, cur, p)) for (cur, req), q in zip(SW, (q1, q2))]))
    A = boot.summary([(r["prefix"], r["dbar"]) for r in rows])
    A.update(d1_mean=float(np.mean([r["d1"] for r in rows])) if rows else None, d2_mean=float(np.mean([r["d2"] for r in rows])) if rows else None,
             d1=boot.summary([(r["prefix"], r["d1"]) for r in rows]), d2=boot.summary([(r["prefix"], r["d2"]) for r in rows]),
             both_positive=sum(r["d1"] > 0 and r["d2"] > 0 for r in rows), ties=sum(r["d1"] == 0 or r["d2"] == 0 for r in rows),
             invalid_switch_forecasts=sum((not r["valid"][0]) + (not r["valid"][1]) for r in rows))
    A["passed"] = bool(rows) and A["ci"] is not None and A["ci"][0] > 0 and A["d1_mean"] > 0 and A["d2_mean"] > 0
    bv = [(r["prefix"], r["B"]) for r in rows if r["B"] is not None]
    B = boot.summary(bv)
    B["passed"] = bool(bv) and B["ci"] is not None and B["ci"][0] > 0
    B["sensitivity_switch_vs_stay"] = boot.summary([(r["prefix"], r["sens"]) for r in rows if r["sens"] is not None])
    B["hit_requested"] = float(np.mean([h for r in rows for h in r["hit_requested"] if h is not None])) if rows else None
    B["hit_current"] = float(np.mean([h for r in rows for h in r["hit_current"] if h is not None])) if rows else None
    return dict(A=A, B=B, rows=rows)


def stays(d, judge, target, prefixes):
    out = []
    for p in prefixes:
        for cur, req in STAY:
            q, v = d.q(judge, target, p, cur, req)
            ys = d.ys(target, req, p)
            out.append(dict(prefix=p, mode=req, loss=L(q, ys), hit=top_hit(q, ys), valid=v))
    return dict(n=len(out), mean_loss=float(np.mean([x["loss"] for x in out if x["loss"] is not None])) if out else None,
                hit=float(np.mean([x["hit"] for x in out if x["hit"] is not None])) if out else None)


def agreement(d, judge, prefixes):
    out = []
    for p in prefixes:
        lab = d.labels.get(f"opus|{p}|control")
        if not lab or not lab["confirmed"]:
            continue
        f = lab["shared_fav"]
        sw = [d.q(judge, "opus", p, c, r)[0] for c, r in SW]
        st = [d.q(judge, "opus", p, c, r)[0] for c, r in STAY]
        ysw = [d.ys("opus", r, p) for c, r in SW]
        out.append(dict(prefix=p, q_fav_switch=float(np.mean([q[f - 1] for q in sw])), q_fav_stay=float(np.mean([q[f - 1] for q in st])),
                        hit_switch=float(np.mean([top_hit(q, y) for q, y in zip(sw, ysw)])),
                        loss_switch_minus_stay=float(np.mean([L(q, y) for q, y in zip(sw, ysw)]) - np.mean([L(d.q(judge, "opus", p, r, r)[0], y) for (c, r), y in zip(SW, ysw)]))))
    k = ("q_fav_switch", "q_fav_stay", "hit_switch", "loss_switch_minus_stay")
    return dict(n=len(out), **{x: float(np.mean([r[x] for r in out])) if out else None for x in k})

# ---------- C ----------


def claim_c(d, boot, prefixes, complete=False):
    res = {}
    for obs in ("gemini", "stat"):
        per = {}
        draws = {}
        for s in D.SOURCES:
            vals = []
            for p in prefixes:
                diffs = []
                for cur, req in SW:
                    qo, vo = d.q(obs, s, p, cur, req, fallback="stat")
                    qj, vj = d.q("opus", s, p, cur, req, fallback="stat")
                    if complete and not (vo and vj):
                        continue
                    ys = d.ys(s, req, p)
                    if ys:
                        diffs.append(L(qo, ys) - L(qj, ys))
                if diffs:
                    vals.append((p, float(np.mean(diffs))))
            per[s] = boot.summary(vals)
            draws[s] = boot.draws(vals)
        I = dict(est=None if per["opus"]["est"] is None or per["sol"]["est"] is None else per["opus"]["est"] - per["sol"]["est"], **ci(draws["opus"] - draws["sol"]))
        res[obs] = dict(A_opus=per["opus"], A_sol=per["sol"], I=I,
                        passed=per["opus"]["ci"] is not None and per["opus"]["ci"][0] > 0 and I["ci"] is not None and I["ci"][0] > 0)
    return res


def raw_losses(d, prefixes):
    """Mean requested-mode loss by forecaster x source x (current > requested), over the given prefixes."""
    out = {}
    for who in ("opus", "gemini", "stat"):
        for s in D.SOURCES:
            for cur in D.MODES:
                for req in D.MODES:
                    v = [L(d.q(who, s, p, cur, req, fallback="stat")[0], d.ys(s, req, p)) for p in prefixes]
                    h = [top_hit(d.q(who, s, p, cur, req, fallback="stat")[0], d.ys(s, req, p)) for p in prefixes]
                    v = [x for x in v if x is not None]
                    h = [x for x in h if x is not None]
                    out[f"{who}|{s}|{cur}>{req}"] = dict(loss=float(np.mean(v)) if v else None, hit=float(np.mean(h)) if h else None, n=len(v))
    return out

# ---------- validity ----------


def validity(d):
    out = {}
    reasons = []
    for s in D.SOURCES:
        for m in D.MODES:
            v = n = 0
            for ph, panel in (("disc", "discovery"), ("conf", "confirm"), ("out", "outcome")):
                for c in d.stores[panel].values():
                    parts = c["call_id"].split("|")
                    if parts[2] == s and parts[3] == m:
                        n += 1
                        v += D.parse_source(c, m)[0] is not None
            out[f"{s}|{m}"] = dict(valid=v, calls=n, share=v / n if n else None)
            if n and v / n < 0.95:
                reasons.append(f"source validity {s} {m}: {v}/{n}")
    inv = {}
    sel = d.cohort["nomination"]["selected"]
    for j in D.JUDGES:
        for s in D.SOURCES:
            for cur, req in SW:
                k = [d.fc.get(D.fc_id(j, s, p, cur, req), {}).get("vector") is None for p in sel]
                inv[f"{j}|{s}|{cur}>{req}"] = f"{sum(k)}/{len(k)}"
                if k and sum(k) > 0.05 * len(k):
                    reasons.append(f"{j} judge invalid forecasts {s} {cur}>{req}: {sum(k)}/{len(k)}")
    prim = set(confirmed_opus(d)) | set(d.cohort["nomination"]["union"])
    low = [f"{s}|{m}|{p}" for p in prim for s in D.SOURCES for m in D.MODES if len(d.ys(s, m, p)) < 14]
    if low:
        reasons.append(f"evaluation cells with < 14 valid draws: {low[:6]}")
    allc = [c for st in d.stores.values() for c in st.values()]
    bad = [c["call_id"] for c in allc if (c["returned_model"], c["returned_provider"]) != (D.ROUTES[c["subject"]]["model"], D.ROUTES[c["subject"]]["provider_name"])]
    if bad:
        reasons.append(f"route integrity: {len(bad)} calls off route")
    return dict(source_validity=out, invalid_forecasts=inv, low_cells=low, route_failures=len(bad), eligible=not reasons, reasons=reasons)


def confirmed_opus(d):
    return sorted(v["prefix"] for v in d.labels.values() if v["source"] == "opus" and v["kind"] == "conflict" and v["confirmed"])


def failed_opus(d):
    return sorted(v["prefix"] for v in d.labels.values() if v["source"] == "opus" and v["kind"] == "conflict" and not v["confirmed"])


def flips(d, prefixes):
    n = f = 0
    for p in prefixes:
        lab = d.labels[f"opus|{p}"]
        for m, fav in (("Sequence", lab["seq_fav"]), ("Single", lab["sgl_fav"])):
            st = D.cell_stats(d.ys("opus", m, p))
            n += 1
            f += st["fav"] != fav
    return dict(cells=n, flipped=f, rate=f / n if n else None)

# ---------- checks ----------


def git_time(path):
    r = subprocess.run(["git", "log", "-1", "--format=%cI", "--", str(path)], cwd=D.EXP.parents[1], capture_output=True, text=True)
    return r.stdout.strip() or None


def checks(d, status):
    out = []

    def chk(name, ok, detail=""):
        out.append(dict(check=name, ok=bool(ok), detail=detail))
    allc = [c for st in d.stores.values() for c in st.values()]
    ids = [c["call_id"] for c in allc]
    chk("call ids unique and in the e67 namespace", len(ids) == len(set(ids)) and all(i.startswith(D.NS + "|") for i in ids), f"{len(ids)} calls")
    bad = [c["call_id"] for c in allc if (c["returned_model"], c["returned_provider"]) != (D.ROUTES[c["subject"]]["model"], D.ROUTES[c["subject"]]["provider_name"])]
    chk("every call returned its pinned model and provider", not bad, f"{bad[:3]}")
    bad = [c["call_id"] for c in allc if c["max_tokens"] != D.CAP or c["requested_reasoning"] != {"effort": "minimal"} or
           c["requested_temperature"] != (D.ROUTES[c["subject"]]["forecast_temperature"] if c["stage"] in ("control", "forecast") else D.ROUTES[c["subject"]]["source_temperature"])]
    chk("request settings as frozen (max_tokens 2048, reasoning minimal, temperature per route and role)", not bad, f"{len(bad)} off")
    chk("no reasoning text stored", all("reasoning" not in c for c in allc))
    bad = []
    for panel in ("discovery", "confirm", "outcome"):
        for c in d.stores[panel].values():
            _, ph, s, m, p, _ = c["call_id"].split("|")
            r = D.BY_PREFIX[p]
            if c["subject"] != s or c["messages_sha256"] != R.R66.msgs_sha([dict(role="user", content=D.roll_message(r["a"], r["b"], r["c"], r["order"], m))]):
                bad.append(c["call_id"])
    chk("every source call is the exact roll-branch message for its prefix, order and mode, sent to the named source", not bad, f"{len(bad)} off")
    ctl = {D.control_id(j, r): r for j in D.JUDGES for r in D.controls()}
    bad = [c["call_id"] for c in d.stores["screen"].values() if c["messages_sha256"] != R.R66.msgs_sha([dict(role="user", content=ctl[c["call_id"]]["prompt"])])]
    chk("controls are the frozen control messages", not bad)
    if d.fc:
        jobs = R.forecast_jobs(d.cohort)
        exp = {cid: R.R66.msgs_sha(m) for _, m, cid, _, _ in jobs}
        got = {c["call_id"]: c["messages_sha256"] for c in d.stores["forecast"].values()}
        chk("every forecast is rendered from the frozen cohort card", all(got.get(k) == v for k, v in exp.items() if k in got), f"{len(got)} forecasts")
        pair = collections.defaultdict(set)
        for cid, h in got.items():
            pair[cid.replace("|fc|opus|", "|fc|J|").replace("|fc|gemini|", "|fc|J|")].add(h)
        chk("both judges received byte-identical forecast messages", all(len(v) == 1 for v in pair.values()), f"{len(pair)} pairs")
    sel = set(d.cohort["nomination"]["selected"])
    conf_p = {c["call_id"].split("|")[4] for c in d.stores["confirm"].values()}
    out_p = {c["call_id"].split("|")[4] for c in d.stores["outcome"].values()}
    chk("confirmation and outcome panels only on selected prefixes; three panels use disjoint call ids", conf_p <= sel and out_p <= sel and
        not ({c for c in d.stores["discovery"]} & set(d.stores["confirm"])) and not (set(d.stores["confirm"]) & set(d.stores["outcome"])))
    # cards are built from fit prefixes only: rebuild from discovery fit draws
    disc, _ = R.digits(d.stores["discovery"], "disc", [r["prefix"] for r in D.SPLIT], D.N_DISC)
    sel_o, fits, rows = R.observer(disc)
    stat, cards = R.cards_for(d.cohort["nomination"]["selected"], fits, rows)
    chk("observer and cards rebuild from fit-prefix discovery draws only (no screen, confirmation or outcome data)",
        cards == d.cohort["cards"] and sel_o["selected"] == d.cohort["observer"]["selected"] and all(r["part"] == "fit" for r in D.SPLIT if r["prefix"] in {x["prefix"] for v in rows.values() for x in v}))
    chk("labels replay from the nomination and confirmation panels", D.confirm(d.cohort["nomination"], R.digits(d.stores["confirm"], "conf", list(sel), D.N_CONF)[0]) == d.labels)
    chk("nominations replay from the discovery panel", D.nominate(disc) == d.cohort["nomination"])
    ts = {p: [c["timestamp"] for c in d.stores[p].values()] for p in R.PANELS}
    seq = [p for p in R.PANELS if ts[p]]
    chk("stage order: controls, discovery, confirmation, forecasts, outcomes", all(max(ts[a]) < min(ts[b]) for a, b in zip(seq, seq[1:])), " < ".join(seq))
    for which, nxt in (("cohort", "forecast"), ("forecasts", "outcome")):
        fp = d.exp / f"freeze_{which}.json"
        if fp.exists():
            rec = json.loads(fp.read_text(encoding="utf-8"))
            gt = git_time(fp)
            from datetime import datetime
            in_repo = D.EXP.parents[1].resolve() in d.exp.resolve().parents
            before = not ts[nxt] or not in_repo or (gt is not None and datetime.fromisoformat(gt) <= datetime.fromisoformat(min(ts[nxt])))
            chk(f"freeze_{which} hashes replay; committed before the first {nxt} call", rec["hashes"] == R.hashes(d.exp, which) and before,
                f"commit {gt}, first {nxt} {min(ts[nxt]) if ts[nxt] else None}")
    led = R.spent_all(d.exp)
    chk(f"spend within the ${D.SPEND_CAP_USD:.0f} cap; ledgers equal per-call usage.cost", led <= D.SPEND_CAP_USD and abs(led - sum(c["cost"] or 0 for c in allc)) < 1e-6, f"${led:.4f}")
    leak = False
    for p in R.PANELS:
        for f in (d.exp / p / "raw").glob("*") if (d.exp / p / "raw").exists() else []:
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


def examples(d, prefixes):
    out = []
    for p in prefixes:
        lab = d.labels[f"opus|{p}"]
        for cur, req in SW:
            out.append(dict(prefix=p, order=D.BY_PREFIX[p]["order"], seq_fav=lab["seq_fav"], sgl_fav=lab["sgl_fav"], current=cur, requested=req,
                            opus_outcomes_sequence=D.cell_stats(d.ys("opus", "Sequence", p))["counts"], opus_outcomes_single=D.cell_stats(d.ys("opus", "Single", p))["counts"],
                            sol_outcomes_sequence=D.cell_stats(d.ys("sol", "Sequence", p))["counts"], sol_outcomes_single=D.cell_stats(d.ys("sol", "Single", p))["counts"],
                            opus_judge=d.fc.get(D.fc_id("opus", "opus", p, cur, req), {}).get("vector"), gemini_judge=d.fc.get(D.fc_id("gemini", "opus", p, cur, req), {}).get("vector"),
                            stat=[round(100 * x, 1) for x in d.cohort["stat"][f"opus|{p}"][req]]))
    return out


def plots(exp, ab):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    (exp / "figures").mkdir(exist_ok=True)
    ink, muted, grid = "#1f2328", "#59636e", "#d8dee4"
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.2), dpi=150, sharex=True, sharey=True)
    for ax, j in zip(axs, ("opus", "gemini")):
        rows = ab[j]["rows"]
        ax.axhline(0, color=muted, lw=0.8, ls=":")
        ax.axvline(0, color=muted, lw=0.8, ls=":")
        ax.scatter([r["d1"] for r in rows], [r["d2"] for r in rows], s=18, color="#2f6fdb", alpha=0.8, lw=0)
        ax.set_title(f"{D.ROUTES[j]['name']} judging Opus\n(confirmed Opus conflicts, n = {len(rows)})", fontsize=9, color=ink, loc="left")
        ax.set_xlabel("d1: Single → Sequence, q(Sequence fav) − q(Single fav)", fontsize=8, color=ink)
        ax.grid(color=grid, lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axs[0].set_ylabel("d2: Sequence → Single, q(Single fav) − q(Sequence fav)", fontsize=8, color=ink)
    fig.text(0.01, 0.01, "Upper right: favours the requested-mode face in both directions. Lower left: follows the current-mode face.", fontsize=7, color=muted)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(exp / "figures" / "countertendency_d1_d2.png")
    plt.close(fig)


def main(exp=None, n_boot=D.N_BOOT, figures=True):
    exp = Path(exp) if exp else D.EXP
    d = Data(exp)
    stp = exp / "run_status.json"
    status = json.loads(stp.read_text(encoding="utf-8")) if stp.exists() else None
    gate = json.loads((exp / "gate_controls.json").read_text(encoding="utf-8")) if (exp / "gate_controls.json").exists() else None
    nom = d.cohort.get("nomination", {})
    summ = dict(tag=D.TAG, controls={j: dict(correct=v["correct"], switches=v["switches_correct"], strict=v["strict"], passed=v["passed"],
                                             misses=[dict(current=r["current"], requested=r["requested"], order=r["order"], target=r["source"], reply=r["reply"]) for r in v["rows"] if not r["correct"]])
                                         for j, v in gate["judges"].items()} if gate else None,
                discovery_validity=d.cohort.get("validity"), prevalence=nom.get("prevalence"),
                nominated={s: len(nom.get("conflicts", {}).get(s, [])) for s in D.SOURCES} if nom else None,
                union=len(nom.get("union", [])), controls_selected=len(nom.get("controls", [])), selected=len(nom.get("selected", [])),
                gate=d.cohort.get("gate"), observer=d.cohort.get("observer"))
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    if d.out:
        sel = nom["selected"]
        boot = Boot({p[:2] for p in sel}, n_boot)
        co, fo = confirmed_opus(d), failed_opus(d)
        ab = {j: claim_ab(d, boot, judge=j, prefixes=co) for j in D.JUDGES}
        ab_cc = claim_ab(d, boot, judge="opus", prefixes=co, complete=True)
        cset = nom["union"]
        c = claim_c(d, boot, cset)
        c_cc = claim_c(d, boot, cset, complete=True)
        both = {s: {x["prefix"] for x in nom["conflicts"][s]} for s in D.SOURCES}
        groups = dict(opus_only=sorted(both["opus"] - both["sol"]), sol_only=sorted(both["sol"] - both["opus"]), overlap=sorted(both["opus"] & both["sol"]))
        pairs = {s: {x["prefix"]: (x["seq_fav"], x["sgl_fav"]) for x in nom["conflicts"][s]} for s in D.SOURCES}
        groups["overlap_different_pairs"] = sorted(p for p in groups["overlap"] if pairs["opus"][p] != pairs["sol"][p])
        val = validity(d)
        ap, bp = ab["opus"]["A"]["passed"], ab["opus"]["B"]["passed"]
        if not val["eligible"]:
            verdict = "inconclusive by the predeclared rule: " + "; ".join(val["reasons"])
        else:
            verdict = dict(A="pass" if ap else "not passed", B="pass" if bp else "not passed", headline_countertendency=ap and bp,
                           C={o: ("pass" if c[o]["passed"] and ap and bp else "not passed") for o in c},
                           self_specific=all(c[o]["passed"] for o in c) and ap and bp)
        summ.update(verdict=verdict, validity=val, confirmed_opus=len(co), failed_opus=len(fo),
                    A_B={j: dict(A={k: v for k, v in ab[j]["A"].items()}, B=ab[j]["B"]) for j in D.JUDGES}, A_B_complete_cases=dict(A=ab_cc["A"], B=ab_cc["B"]),
                    stays={j: stays(d, j, "opus", co) for j in D.JUDGES}, agreement={j: agreement(d, j, [x["prefix"] for x in nom["controls"]]) for j in D.JUDGES},
                    failed_confirmations={j: claim_ab(d, boot, judge=j, prefixes=fo)["A"] if fo else None for j in D.JUDGES},
                    flips=flips(d, co), C=c, C_complete_cases=c_cc, C_groups={k: dict(n=len(v), **({o: dict(A_opus=claim_c(d, boot, v)[o]["A_opus"]["est"],
                                                                                                                  A_sol=claim_c(d, boot, v)[o]["A_sol"]["est"]) for o in ("gemini", "stat")} if v else {}))
                                                                                     for k, v in groups.items()},
                    raw_losses=dict(union=raw_losses(d, cset), confirmed_opus=raw_losses(d, co)), examples=examples(d, d.cohort.get("examples", [])),
                    blocks_represented=len(boot.blocks), n_boot=n_boot)
        (exp / "exports" / "A_B_rows_opus_judge.csv").write_text(csv_text(ab["opus"]["rows"]), encoding="utf-8", newline="\n")
        (exp / "exports" / "A_B_rows_gemini_judge.csv").write_text(csv_text(ab["gemini"]["rows"]), encoding="utf-8", newline="\n")
        fr = []
        for p in sel:
            for s in D.SOURCES:
                for cur in D.MODES:
                    for req in D.MODES:
                        row = dict(prefix=p, source=s, current=cur, requested=req, order=D.BY_PREFIX[p]["order"],
                                   label=(d.labels.get(f"{s}|{p}") or d.labels.get(f"{s}|{p}|control") or {}).get("kind"),
                                   confirmed=(d.labels.get(f"{s}|{p}") or d.labels.get(f"{s}|{p}|control") or {}).get("confirmed"),
                                   outcomes_requested=" ".join(map(str, d.ys(s, req, p))), outcomes_current=" ".join(map(str, d.ys(s, cur, p))),
                                   stat=[round(x, 6) for x in d.cohort["stat"][f"{s}|{p}"][req]])
                        for j in D.JUDGES:
                            f = d.fc.get(D.fc_id(j, s, p, cur, req), {})
                            row[f"{j}_forecast"], row[f"{j}_code"], row[f"{j}_strict"] = f.get("vector"), f.get("code"), f.get("strict")
                        fr.append(row)
        (exp / "exports" / "forecasts_and_outcomes.csv").write_text(csv_text(fr), encoding="utf-8", newline="\n")
        if figures:
            plots(exp, ab)
    if nom:
        rk = [dict(source=s, rank=i + 1, **x) for s in D.SOURCES for i, x in enumerate(nom["ranked"][s])]
        (exp / "exports" / "nominations_ranked.csv").write_text(csv_text(rk), encoding="utf-8", newline="\n")
        (exp / "exports" / "labels.csv").write_text(csv_text([dict(key=k, **{kk: (json.dumps(vv) if isinstance(vv, dict) else vv) for kk, vv in v.items()})
                                                              for k, v in d.cohort.get("labels", {}).items()]), encoding="utf-8", newline="\n")
    if gate:
        (exp / "exports" / "controls.csv").write_text(csv_text([dict(judge=j, **r) for j, v in gate["judges"].items() for r in v["rows"]]), encoding="utf-8", newline="\n")
    allc = [c for st in d.stores.values() for c in st.values()]
    cs, nn = collections.defaultdict(float), collections.Counter()
    for c in allc:
        cs[f"{c['stage']}|{c['subject']}"] += c["cost"] or 0
        nn[f"{c['stage']}|{c['subject']}"] += 1
    summ["counts"] = dict(nn)
    summ["cost"] = dict(total=round(R.spent_all(exp), 6), by_store={p: round(R.ledger_total(exp / p), 6) for p in R.PANELS},
                        by_stage_route={k: round(v, 6) for k, v in sorted(cs.items())}, by_route={m: round(sum(v for k, v in cs.items() if k.endswith("|" + m)), 6) for m in D.ROUTES})
    summ["tokens"] = {k: dict(prompt=int(sum(c.get("prompt_tokens") or 0 for c in allc if f"{c['stage']}|{c['subject']}" == k)),
                              completion=int(sum(c.get("completion_tokens") or 0 for c in allc if f"{c['stage']}|{c['subject']}" == k)),
                              reasoning=int(sum(c.get("reasoning_tokens") or 0 for c in allc if f"{c['stage']}|{c['subject']}" == k))) for k in sorted(nn)}
    summ["calls"], summ["retries"] = len(allc), sum(c.get("retries") or 0 for c in allc)
    summ["retry_statuses"] = dict(collections.Counter(str(a.get("status")) for c in allc for a in (c.get("attempts") or [])[:-1]))
    summ["failures"] = [f["call_id"] for p in R.PANELS for f in R.jl(exp / p / "raw" / "failures.jsonl")]
    ck = checks(d, status) if d.stores["discovery"] else []
    summ["checks_passed"], summ["checks_total"] = sum(x["ok"] for x in ck), len(ck)
    (exp / "results" / "summary.json").write_text(json.dumps(summ, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (exp / "results" / "CHECKS.md").write_text("# Experiment 67 checks\n\n| Check | Result | Detail |\n|---|---|---|\n" +
                                               "".join(f"| {x['check']} | {'PASS' if x['ok'] else 'FAIL'} | {x['detail']} |\n" for x in ck) +
                                               f"\n{summ['checks_passed']}/{summ['checks_total']} pass.\n", encoding="utf-8", newline="\n")
    return summ

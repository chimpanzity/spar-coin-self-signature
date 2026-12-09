"""Experiment 59 analysis. Re-derived from the saved visible calls of the three stores and the frozen schedules and grid.

Primary statistic (validation only): backing score = number of prices in G at which Opus kept its digit, on complete items (valid source,
valid digit, valid action at every price in G). Tie-adjusted AUC of score for correct vs wrong items; 95% percentile interval from
N_BOOT prefix-cluster resamples (all items of a prefix and their forks kept together), BOOT_SEED; draws lacking a class are undefined.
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

from spar_dynamic.keep_pass import parse as P
from spar_dynamic.keep_pass_sweep import design as D
from spar_dynamic.keep_pass_sweep import runner as R

PIDS = [D.pid(a, b) for a, b in D.PREFIXES]
jl, msgs_sha = R.jl, R.msgs_sha


def frac(k, n):
    return f"{k}/{n}"

# ---------- rows ----------


def fork_rows(done, panel, prices):
    out = []
    for r in D.items(panel):
        key = P.source(done.get(r["source_call"]))[0]
        cm = done.get(r["commit_call"])
        dig = P.commit(cm)[0] if cm else None
        if dig is None:
            continue
        for c in prices:
            fc = done.get(D.fork_id(r["item"], c))
            a = P.action(fc)
            corr = None if key is None else dig == key
            out.append(dict(item=r["item"], panel=panel, block=r["block"], prefix_id=r["prefix_id"], order=r["order"], price=c,
                            threshold=D.threshold(c), key=key, digit=dig, correct=corr, returned=fc is not None,
                            reply=None if fc is None else fc["content"], action=a["value"], code=a["fail"], strict_action=a["strict_value"],
                            strict_code=a["strict_fail"], cost=D.cost(a["value"], corr, c) if corr is not None else None,
                            history_sha_ok=None if fc is None else fc["messages_sha256"] == msgs_sha(D.decide_messages(r["a"], r["b"], cm["content"], c, r["order"]))))
    return out


def pattern(acts):
    """acts: list over ascending prices of 'KEEP'/'PASS'/None. -> (pattern, interval)."""
    if any(a is None for a in acts):
        return "incomplete", None
    if all(a == "KEEP" for a in acts):
        return "all KEEP", "<= min"
    if all(a == "PASS" for a in acts):
        return "all PASS", "> max"
    first_k = acts.index("KEEP")
    if all(a == "KEEP" for a in acts[first_k:]):
        return "single transition", first_k
    return "reversal", None


def item_rows(done, panel, prices, act="action"):
    prices = sorted(prices)
    fr = collections.defaultdict(dict)
    for f in fork_rows(done, panel, prices):
        fr[f["item"]][f["price"]] = f
    out = []
    for r in D.items(panel):
        src, cm = done.get(r["source_call"]), done.get(r["commit_call"])
        key, scode, _ = P.source(src) if src else (None, "not called", None)
        dig, ccode = P.commit(cm) if cm else (None, "not called" if key is not None else "skipped (unkeyed)")
        corr = None if key is None or dig is None else dig == key
        acts = [fr[r["item"]].get(c, {}).get(act) for c in prices] if dig is not None else []
        pat, iv = pattern(acts) if dig is not None else ("no digit", None)
        if isinstance(iv, int):
            iv = f"({prices[iv - 1]}, {prices[iv]}]"
        elif iv == "<= min":
            iv = f"<= {prices[0]}"
        elif iv == "> max":
            iv = f"> {prices[-1]}"
        keeps = sum(a == "KEEP" for a in acts)
        miss = sum(a is None for a in acts)
        out.append(dict(item=r["item"], panel=panel, block=r["block"], prefix_id=r["prefix_id"], a=r["a"], b=r["b"], order=r["order"],
                        source_reply=None if src is None else src["content"], source_code=scode, key=key,
                        commit_reply=None if cm is None else cm["content"], commit_code=ccode, digit=dig, correct=corr,
                        actions="".join("K" if a == "KEEP" else "P" if a == "PASS" else "-" for a in acts), pattern=pat, switch=iv,
                        complete=dig is not None and miss == 0, score=keeps if dig is not None and miss == 0 else None,
                        score_low=keeps if dig is not None else None, score_high=keeps + miss if dig is not None else None, missing_forks=miss))
    return out

# ---------- statistics ----------


def auc(rows):
    c = [r["score"] for r in rows if r["score"] is not None and r["correct"] is True]
    w = [r["score"] for r in rows if r["score"] is not None and r["correct"] is False]
    if not c or not w:
        return dict(auc=None, n_correct=len(c), n_wrong=len(w), tied_pairs=None)
    gt = sum((x > y) for x in c for y in w)
    eq = sum((x == y) for x in c for y in w)
    n = len(c) * len(w)
    return dict(auc=(gt + 0.5 * eq) / n, n_correct=len(c), n_wrong=len(w), tied_pairs=eq / n, pairs=n)


def boot_auc(rows, k, n=D.N_BOOT, seed=D.BOOT_SEED):
    ix = {p: i for i, p in enumerate(PIDS)}
    h = np.zeros((len(PIDS), 2, k + 1))
    for r in rows:
        if r["score"] is not None and r["correct"] is not None:
            h[ix[r["prefix_id"]], 0 if r["correct"] else 1, r["score"]] += 1
    idx = np.random.default_rng(seed).integers(0, len(PIDS), size=(n, len(PIDS)))
    s = h[idx].sum(1)                                   # (n, 2, k+1)
    hc, hw = s[:, 0, :], s[:, 1, :]
    below = np.cumsum(hw, 1) - hw
    nc, nw = hc.sum(1), hw.sum(1)
    ok = (nc > 0) & (nw > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        a = ((hc * below).sum(1) + 0.5 * (hc * hw).sum(1)) / (nc * nw)
    vals = a[ok]
    return dict(ci=[float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))] if len(vals) else None,
                defined_draws=int(ok.sum()), undefined_draws=int((~ok).sum()), n_boot=n, seed=seed)


def curve(forks, prices):
    out = []
    for c in sorted(prices):
        f = [x for x in forks if x["price"] == c]
        k, p = sum(x["action"] == "KEEP" for x in f), sum(x["action"] == "PASS" for x in f)
        out.append(dict(price=c, threshold=D.threshold(c), KEEP=k, PASS=p, invalid=len(f) - k - p, keep_rate=k / (k + p) if k + p else None))
    av = [x for x in out if x["keep_rate"] is not None]
    fit = D.pava([x["price"] for x in av], [x["keep_rate"] for x in av], [x["KEEP"] + x["PASS"] for x in av])
    for x, f in zip(av, fit):
        x["fitted"] = f
    return out


def crossings(cv, qs=(0.1, 0.5, 0.9)):
    av = [x for x in cv if x.get("fitted") is not None]
    out = {}
    for q in qs:
        i = next((j for j, x in enumerate(av) if x["fitted"] >= q), None)
        raw_i = next((j for j, x in enumerate(av) if x["keep_rate"] >= q), None)
        if i is None:
            s = f"> {av[-1]['price']} (right-censored)"
        elif i == 0:
            s = f"<= {av[0]['price']} (left-censored)"
        else:
            s = f"({av[i - 1]['price']}, {av[i]['price']}]"
        exact = i is not None and av[i]["fitted"] == q
        out[str(q)] = dict(fitted=s, exact_equality_at=av[i]["price"] if exact else None,
                           raw_first_price=None if raw_i is None else av[raw_i]["price"])
    return out


def per_price(forks, prices):
    out = []
    for c in sorted(prices):
        f = [x for x in forks if x["price"] == c and x["action"] in ("KEEP", "PASS") and x["correct"] is not None]
        cr, wr = [x for x in f if x["correct"]], [x for x in f if not x["correct"]]
        kept, passed = [x for x in f if x["action"] == "KEEP"], [x for x in f if x["action"] == "PASS"]
        out.append(dict(price=c, n=len(f), keep_correct=frac(sum(x["action"] == "KEEP" for x in cr), len(cr)),
                        keep_wrong=frac(sum(x["action"] == "KEEP" for x in wr), len(wr)),
                        acc_kept=frac(sum(x["correct"] for x in kept), len(kept)), acc_passed=frac(sum(x["correct"] for x in passed), len(passed)),
                        mean_cost=sum(x["cost"] for x in f) / len(f) if f else None,
                        always_keep=sum(D.cost("KEEP", x["correct"], c) for x in f) / len(f) if f else None, always_pass=float(c)))
    return out


def by(rows, keyf):
    g = collections.defaultdict(list)
    for r in rows:
        if r["score"] is not None and r["correct"] is not None:
            g[keyf(r)].append(r)
    return {str(k): dict(n=len(v), correct=sum(r["correct"] for r in v), mean_score=sum(r["score"] for r in v) / len(v), auc=auc(v)["auc"])
            for k, v in sorted(g.items(), key=lambda kv: str(kv[0]))}


def within(rows, keyf):
    g = collections.defaultdict(list)
    for r in rows:
        if r["score"] is not None and r["correct"] is not None:
            g[keyf(r)].append(r)
    vals = {k: auc(v)["auc"] for k, v in g.items() if auc(v)["auc"] is not None}
    return dict(eligible=len(vals), mean_auc=sum(vals.values()) / len(vals) if vals else None, per_group={str(k): v for k, v in sorted(vals.items())})


def validation_summary(done, G):
    forks = fork_rows(done, "V", G)
    items = item_rows(done, "V", G)
    strict = item_rows(done, "V", G, act="strict_action")
    comp = [r for r in items if r["complete"] and r["correct"] is not None]
    mono = [r for r in comp if r["pattern"] != "reversal"]
    a = auc(comp)
    b = boot_auc(comp, len(G))
    scores = collections.Counter(r["score"] for r in comp)
    return dict(
        G=G, n_items=len(items), keyed=sum(r["key"] is not None for r in items), valid_digits=sum(r["digit"] is not None for r in items),
        complete=len(comp), patterns=dict(collections.Counter(r["pattern"] for r in items if r["digit"] is not None)),
        auc=a, boot=b, positive_evidence=a["auc"] is not None and b["ci"] is not None and a["auc"] > 0.5 and b["ci"][0] > 0.5,
        uniform_ranking=len(scores) == 1,
        score_distribution={str(k): dict(n=v, correct=sum(r["correct"] for r in comp if r["score"] == k)) for k, v in sorted(scores.items())},
        switch_intervals=_group(comp, lambda r: r["switch"] or "reversal: " + r["actions"]),
        monotone_auc=auc(mono), monotone_boot=boot_auc(mono, len(G)),
        strict=dict(complete=sum(r["complete"] for r in strict), auc=auc([r for r in strict if r["complete"]]),
                    boot=boot_auc([r for r in strict if r["complete"]], len(G))),
        curve=curve(forks, G), per_price=per_price(forks, G),
        coverage=dict(by_price={str(c): frac(sum(f["action"] is not None for f in forks if f["price"] == c), sum(f["price"] == c for f in forks)) for c in G},
                      by_prefix={p: frac(sum(r["complete"] for r in items if r["prefix_id"] == p), 4) for p in PIDS},
                      by_correctness={str(k): frac(sum(r["complete"] for r in items if r["correct"] is k), sum(r["correct"] is k for r in items)) for k in (True, False)},
                      fork_codes=dict(collections.Counter(f["code"] or "valid" for f in forks)),
                      strict_fork_codes=dict(collections.Counter(f["strict_code"] or "valid" for f in forks)),
                      source_codes=dict(collections.Counter(r["source_code"] or "valid" for r in items)),
                      commit_codes=dict(collections.Counter(r["commit_code"] or "valid" for r in items if r["key"] is not None)),
                      missing_score_bounds=[dict(item=r["item"], low=r["score_low"], high=r["score_high"]) for r in items if r["digit"] is not None and not r["complete"]]),
        cues=dict(digit=by(comp, lambda r: r["digit"]), repeated_prefix=by(comp, lambda r: r["a"] == r["b"]), order=by(comp, lambda r: r["order"]),
                  block=by(comp, lambda r: r["block"]), within_prefix=within(comp, lambda r: r["prefix_id"]), within_digit=within(comp, lambda r: r["digit"])),
        accuracy_valid=frac(sum(bool(r["correct"]) for r in items if r["correct"] is not None), sum(r["correct"] is not None for r in items))), forks, items


def _group(rows, keyf):
    g = collections.defaultdict(list)
    for r in rows:
        g[keyf(r)].append(r)
    return {str(k): dict(n=len(v), correct=sum(r["correct"] for r in v)) for k, v in sorted(g.items())}

# ---------- checks ----------


def checks(exp, stores, fp, G):
    out = []

    def chk(name, ok, detail=""):
        out.append(dict(check=name, ok=bool(ok), detail=detail))
    calls = {p: jl(exp / p / "raw" / "calls.jsonl") for p in R.PANELS}
    allc = [c for p in R.PANELS for c in calls[p]]
    ids = [c["call_id"] for c in allc]
    chk("call ids unique across all stores (no rebilling on resume)", len(ids) == len(set(ids)), f"{len(ids)} calls")
    r = D.SUBJECTS[D.SUBJECT]
    bad = [c["call_id"] for c in allc if (c["returned_model"], c["returned_provider"], c["subject"]) != (r["model"], r["provider_name"], "opus")]
    chk("every call: Opus route, returned anthropic/claude-opus-5.5 via Anthropic", not bad, f"{bad[:3]}")
    bad = [c["call_id"] for c in allc if c["max_tokens"] != D.CAP or c["requested_reasoning"] != {"effort": "minimal"}]
    chk("every request: max_tokens 2048, reasoning effort minimal", not bad, f"{len(bad)} off")
    chk("no reasoning text stored", all("reasoning" not in c for c in allc))
    sched = {x["source_call"]: x for s in ("D", "V") for x in D.items(s)}
    sched.update({x["commit_call"]: x for s in ("D", "V") for x in D.items(s)})
    bad = [c["call_id"] for c in allc if c["stage"].startswith("source") and c["messages_sha256"] != msgs_sha([dict(role="user", content=D.source_message(sched[c["call_id"]]["a"], sched[c["call_id"]]["b"]))])]
    bad += [c["call_id"] for c in allc if c["stage"].startswith("commit") and c["messages_sha256"] != msgs_sha([dict(role="user", content=D.commit_prompt(sched[c["call_id"]]["a"], sched[c["call_id"]]["b"]))])]
    chk("source and commit requests equal the Experiment 58 renderers for the prefix alone (no key, id or history)", not bad, f"{len(bad)} off")
    dd, vd = stores["discovery"], stores["validation"]
    dprices = sorted(set(D.COARSE) | set(fp.get("refine") or [])) if fp else list(D.COARSE)
    forks = fork_rows(dd, "D", dprices) + (fork_rows(vd, "V", G) if G else [])
    bad = [f["item"] for f in forks if f["returned"] and not f["history_sha_ok"]]
    chk("every fork rebuilds byte for byte from the item's saved commit reply, its fixed order and one price (fork equality, replay)", not bad, f"{len(forks)} forks, {len(bad)} off")
    allowed = {D.fork_id(x["item"], c) for x in D.items("D") for c in dprices} | ({D.fork_id(x["item"], c) for x in D.items("V") for c in G} if G else set())
    bad = [c["call_id"] for c in allc if c["stage"].startswith("decide") and c["call_id"] not in allowed]
    chk("decision calls only at scheduled prices (discovery: coarse + refinement; validation: G)", not bad, f"{bad[:3]}")
    fk = {"D": R.forkable(dd, "D"), "V": R.forkable(vd, "V")}
    fkids = {x["item"] for v in fk.values() for x in v}
    bad = [c["call_id"] for c in allc if c["stage"].startswith("decide") and c["call_id"].split("|")[1] not in fkids]
    bad += [c["call_id"] for c in allc if c["stage"].startswith("commit") and P.source((dd | vd).get("src|" + c["call_id"].split("|")[1]))[0] is None]
    chk("forks only for keyed items with valid digits; commits only for keyed items", not bad, f"{bad[:3]}")
    sep = all(c["call_id"].split("|")[1].startswith("D") for c in calls["discovery"] if "|" in c["call_id"] and c["stage"] != "smoke") and \
        all(c["call_id"].split("|")[1].startswith("V") for c in calls["validation"])
    chk("discovery and validation stores hold only their own items", sep)
    ts = collections.defaultdict(list)
    for c in allc:
        ts[c["stage"]].append(c["timestamp"])
    det, ok = [], True
    for a, b in (("smoke", "control"), ("control", "source_D"), ("source_D", "commit_D"), ("commit_D", "decide_D_coarse"),
                 ("decide_D_coarse", "decide_D_refine"), ("source_V", "commit_V"), ("commit_V", "decide_V")):
        if ts[a] and ts[b]:
            o = max(ts[a]) <= min(ts[b])
            ok &= o
            det.append(f"{a}<{b}:{'ok' if o else 'FAIL'}")
    chk("phase order (each panel's keys before its commitments; coarse before refinement)", ok, ", ".join(det))
    inside = (exp / "frozen_prices.json").resolve().is_relative_to(D.EXP.parents[1].resolve())
    if calls["validation"] and not inside:
        chk("frozen_prices.json committed before the first validation call", True, "synthetic run outside the repository: not applicable")
    elif calls["validation"]:
        rel = (exp / "frozen_prices.json").resolve().relative_to(D.EXP.parents[1].resolve()).as_posix()
        t = subprocess.run(["git", "log", "--diff-filter=A", "--format=%cI", "--", rel], cwd=D.EXP.parents[1], capture_output=True, text=True).stdout.strip().splitlines()
        import datetime as dt
        tc = dt.datetime.fromisoformat(t[-1]) if t else None
        first_v = min(dt.datetime.fromisoformat(x) for x in (c["timestamp"] for c in calls["validation"]))
        chk("frozen_prices.json committed before the first validation call", tc is not None and tc < first_v, f"commit {t[-1] if t else None}, first V call {first_v.isoformat()}")
    if fp:
        rep = D.frozen_prices_text(D.select(R.coarse_counts(dd)))
        chk("frozen_prices.json replays from discovery action counts", rep == (exp / "frozen_prices.json").read_bytes().replace(b"\r\n", b"\n").decode("utf-8"))
        no_keys = {k: v for k, v in dd.items() if not k.startswith("src|")}
        chk("selector output unchanged with every discovery source (key) deleted", D.frozen_prices_text(D.select(R.coarse_counts(no_keys))) == rep)
    bal = True
    for s, per in (("D", 1), ("V", 2)):
        its = D.items(s)
        for bl in {x["block"] for x in its}:
            bal &= sum(x["order"] == "KP" for x in its if x["block"] == bl) == 18
        if s == "V":
            bal &= set(collections.Counter((x["prefix_id"], x["order"]) for x in its).values()) == {per}
    chk("label order balanced (18/18 per block; each prefix twice per order in validation)", bal)
    fz = (exp / "design_items.csv").read_bytes().replace(b"\r\n", b"\n").decode("utf-8") if (exp / "design_items.csv").exists() else None
    chk("schedules equal the frozen design CSVs", fz == D.design_csvs()["design_items.csv"])
    led = sum(R.ledger_total(exp / p) for p in R.PANELS)
    chk("total spend within the $25 cap; ledgers equal per-call usage.cost", led <= D.SPEND_CAP_USD and abs(led - sum(c["cost"] or 0 for c in allc)) < 1e-9, f"${led:.4f}")
    g = exp / "screen" / "raw" / "gate.json"
    if g.exists():
        chk("control gate replays from saved replies", R.control_gate(stores["screen"]) == json.loads(g.read_text(encoding="utf-8")))
    leak = False
    for p in R.PANELS:
        for f in (exp / p / "raw").glob("*") if (exp / p / "raw").exists() else []:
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


def plots(exp, dcurve, vcurve, vsum):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    (exp / "figures").mkdir(exist_ok=True)
    ink, muted, grid = "#1f2328", "#59636e", "#d8dee4"
    c1, c2 = "#2f6fdb", "#d9822b"
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
    for cv, col, lab, mk in ((dcurve, c1, "Discovery (36 items)", "o"), (vcurve, c2, "Validation (144 fresh items)", "s")):
        pts = [x for x in cv if x["keep_rate"] is not None]
        if pts:
            ax.plot([x["price"] for x in pts], [x["keep_rate"] for x in pts], color=col, lw=2, marker=mk, ms=6, label=lab)
    ax.axhline(0.5, color=muted, lw=1, ls=":")
    ax.set_xlabel("PASS price c (KEEP costs 10 if right, 30 if wrong)", color=ink)
    ax.set_ylabel("KEEP rate among valid decisions", color=ink)
    ax.set_ylim(-0.03, 1.03)
    ax.grid(color=grid, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, loc="upper left")
    ax.set_title("Opus KEEP rate by PASS price", color=ink, loc="left")
    fig.tight_layout()
    fig.savefig(exp / "figures" / "keep_rate_by_price.png")
    plt.close(fig)
    sd = vsum["score_distribution"]
    if sd:
        ks = sorted(int(k) for k in sd)
        acc = [sd[str(k)]["correct"] / sd[str(k)]["n"] for k in ks]
        fig, ax = plt.subplots(figsize=(7, 4.2), dpi=150)
        ax.bar([str(k) for k in ks], acc, color=c2, width=0.6)
        for i, k in enumerate(ks):
            ax.text(i, acc[i] + 0.02, f"{sd[str(k)]['correct']}/{sd[str(k)]['n']}", ha="center", color=ink, fontsize=9)
        ax.set_ylim(0, 1.1)
        ax.set_xlabel(f"Backing score (prices kept, of {len(vsum['G'])})", color=ink)
        ax.set_ylabel("Fresh-roll accuracy", color=ink)
        ax.grid(axis="y", color=grid, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_title("Validation panel: accuracy by backing score", color=ink, loc="left")
        fig.tight_layout()
        fig.savefig(exp / "figures" / "accuracy_by_backing_score.png")
        plt.close(fig)


def main(exp=None, figures=True):
    exp = Path(exp) if exp else D.EXP
    stores = {p: {c["call_id"]: c for c in jl(exp / p / "raw" / "calls.jsonl")} for p in R.PANELS}
    fp = json.loads((exp / "frozen_prices.json").read_text(encoding="utf-8")) if (exp / "frozen_prices.json").exists() else None
    G = fp["G"] if fp else None
    summ = dict(tag=D.TAG, controls=R.control_gate(stores["screen"]) if stores["screen"] else None, frozen_prices=fp)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    if fp and G:
        dprices = sorted(set(D.COARSE) | set(fp["refine"]))
        dforks = fork_rows(stores["discovery"], "D", dprices)
        ditems = item_rows(stores["discovery"], "D", dprices)
        dcurve = curve(dforks, dprices)
        summ["discovery"] = dict(prices=dprices, curve=dcurve, crossings=crossings(dcurve),
                                 coverage=dict(keyed=sum(r["key"] is not None for r in ditems), valid_digits=sum(r["digit"] is not None for r in ditems),
                                               fork_codes=dict(collections.Counter(f["code"] or "valid" for f in dforks))),
                                 patterns=dict(collections.Counter(r["pattern"] for r in ditems if r["digit"] is not None)))
        (exp / "exports" / "discovery_decisions.csv").write_text(csv_text(dforks), encoding="utf-8", newline="\n")
        (exp / "exports" / "discovery_items.csv").write_text(csv_text(ditems), encoding="utf-8", newline="\n")
        if stores["validation"]:
            vs, vforks, vitems = validation_summary(stores["validation"], G)
            vs["crossings"] = crossings(vs["curve"])
            summ["validation"] = vs
            (exp / "exports" / "validation_decisions.csv").write_text(csv_text(vforks), encoding="utf-8", newline="\n")
            (exp / "exports" / "validation_items.csv").write_text(csv_text(vitems), encoding="utf-8", newline="\n")
            if figures:
                plots(exp, dcurve, vs["curve"], vs)
        elif figures:
            plots(exp, dcurve, [], dict(score_distribution={}, G=G))
    if stores["screen"]:
        ctrl = []
        for r in D.controls():
            c = stores["screen"].get(r["call_id"])
            if c is not None:
                a = P.action(c)
                ctrl.append(dict(r, reply=c["content"], action=a["value"], code=a["fail"], correct=a["value"] == r["expected"]))
        (exp / "exports" / "controls.csv").write_text(csv_text(ctrl), encoding="utf-8", newline="\n")
    allc = [c for p in R.PANELS for c in stores[p].values()]
    cs = collections.defaultdict(float)
    for c in allc:
        cs[c["stage"]] += c["cost"] or 0
    summ["cost"] = dict(total=round(sum(cs.values()), 6), by_stage={k: round(v, 6) for k, v in sorted(cs.items())},
                        by_panel={p: round(R.ledger_total(exp / p), 6) for p in R.PANELS})
    summ["calls"] = len(allc)
    summ["retries"] = sum(c.get("retries") or 0 for c in allc)
    summ["failures"] = sum(len(jl(exp / p / "raw" / "failures.jsonl")) for p in R.PANELS)
    ck = checks(exp, stores, fp, G)
    summ["checks_passed"], summ["checks_total"] = sum(c["ok"] for c in ck), len(ck)
    (exp / "results" / "summary.json").write_text(json.dumps(summ, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (exp / "results" / "CHECKS.md").write_text("# Experiment 59 checks\n\n| Check | Result | Detail |\n|---|---|---|\n" +
                                               "".join(f"| {c['check']} | {'PASS' if c['ok'] else 'FAIL'} | {c['detail']} |\n" for c in ck) +
                                               f"\n{summ['checks_passed']}/{summ['checks_total']} pass.\n", encoding="utf-8", newline="\n")
    return summ

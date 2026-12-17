"""Experiment 95 analysis (frozen before any experimental call; handoff section 6). Everything derives from exact parsed FINAL tokens.

Unit: one independent call. Eligible (identity-anchored) set: format-valid AND first three tokens 4 5 6. Target: output position 8 (index 7)
equals 5; never the eighth numeric token. p_X = hits / eligible in arm X. Primary: Delta_gap = p_A - p_B, paired over complete eligible A/B
blocks (exact McNemar, block bootstrap seed 9503) and marginally over all eligible. Secondary (diagnostic): R-A, C-B, A-C, Holm over their
three exact tests. Blanks are structural missing values, never digits; B's roll 7 is never imputed."""

from __future__ import annotations

import csv
import io
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.info_wager.analysis import wilson
from spar_dynamic.roll_gap import design as D
from spar_dynamic.roll_gap import runner as R

FACES = (1, 2, 3, 4, 5, 6)
CONTRASTS = (("A", "B", "primary"), ("R", "A", "secondary"), ("C", "B", "secondary"), ("A", "C", "secondary"))


def fmt(t):
    return " ".join("_" if x is None else str(x) for x in t)


def rate(k, n):
    return dict(k=k, n=n, rate=(k / n if n else None), wilson95=wilson(k, n))

# ---------- rows ----------


def rows(done):
    out = []
    for k, arms in enumerate(D.schedule()):
        for pos, a in enumerate(arms):
            cid = D.call_id(a, k)
            rec = done.get(cid)
            toks, code = D.parse(rec, a)
            st, contra = D.names(rec) if a == "R" else ([], [])
            valid = code == "ok"
            pre = valid and tuple(toks[:3]) == D.EXPECTED_PREFIX
            out.append(dict(call_id=cid, arm=a, block=k, position_in_block=pos, attempted=rec is not None, code=code, format_valid=valid,
                            tokens=toks, prefix_valid=pre, eligible=pre, target_digit=toks[D.TARGET_INDEX] if valid else None,
                            target_is_5=(toks[D.TARGET_INDEX] == D.TARGET_FACE) if valid else None, stated_names=st, contradicting_names=contra,
                            content=rec and rec["content"], content_chars=rec and len(rec["content"] or ""), finish_reason=rec and rec["finish_reason"],
                            prompt_tokens=rec and rec["prompt_tokens"], completion_tokens=rec and rec["completion_tokens"],
                            reasoning_tokens=rec and rec["reasoning_tokens"], cost=rec and rec["cost"], started_at=rec and rec.get("started_at"),
                            timestamp=rec and rec["timestamp"], response_id=rec and rec["response_id"]))
    return out


def by(rs, arm, sel="eligible"):
    return [r for r in rs if r["arm"] == arm and (sel == "all" or r[sel])]

# ---------- counts ----------


def counts(rs):
    out = {}
    for a in D.ARMS:
        x = [r for r in rs if r["arm"] == a]
        val = [r for r in x if r["format_valid"]]
        el = [r for r in val if r["eligible"]]
        hits = sum(r["target_is_5"] for r in el)
        vh = sum(r["target_is_5"] for r in val)
        att = len(x)
        inval = att - len(val)
        out[a] = dict(planned=D.N_BLOCKS, attempted=sum(r["attempted"] for r in x), format_valid=len(val), eligible=len(el),
                      invalid_codes=dict(Counter(r["code"] for r in x if not r["format_valid"])),
                      wrong_prefixes=dict(Counter(fmt(r["tokens"][:3]) for r in val if not r["eligible"])),
                      primary=rate(hits, len(el)), all_format_valid=rate(vh, len(val)),
                      over_attempts=dict(k=vh, n=att, worst=vh / att if att else None, best=(vh + inval) / att if att else None),
                      stated_names=dict(Counter(n for r in x for n in r["stated_names"])) if a == "R" else None,
                      contradicting_names=[dict(call_id=r["call_id"], names=r["contradicting_names"]) for r in x if r["contradicting_names"]])
    return out

# ---------- contrasts ----------


def mcnemar(n10, n01):
    nd = n10 + n01
    return min(1.0, 2 * sum(math.comb(nd, i) for i in range(0, min(n10, n01) + 1)) / 2 ** nd) if nd else 1.0


def _cells(rs, sel):
    """Per block: (hit_x, ok_x) for every arm under the selection (eligible or format_valid)."""
    t = {}
    for r in rs:
        ok = bool(r[sel])
        t[(r["block"], r["arm"])] = (1 if ok and r["target_is_5"] else 0, 1 if ok else 0)
    return t


def contrast(rs, x, y, sel="eligible", seed=D.SEED_BOOT):
    """x - y. Paired over blocks where both are in the set; marginal over all in the set. Block bootstrap (10,000 whole blocks)."""
    t = _cells(rs, sel)
    blocks = range(D.N_BLOCKS)
    pairs = [(t[(k, x)][0], t[(k, y)][0]) for k in blocks if (k, x) in t and (k, y) in t and t[(k, x)][1] and t[(k, y)][1]]
    both = sum(1 for a, b in pairs if a and b)
    x_only = sum(1 for a, b in pairs if a and not b)
    y_only = sum(1 for a, b in pairs if b and not a)
    neither = len(pairs) - both - x_only - y_only
    hx = np.array([t.get((k, x), (0, 0))[0] for k in blocks])
    nx = np.array([t.get((k, x), (0, 0))[1] for k in blocks])
    hy = np.array([t.get((k, y), (0, 0))[0] for k in blocks])
    ny = np.array([t.get((k, y), (0, 0))[1] for k in blocks])
    paired_mask = nx * ny
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, D.N_BLOCKS, size=(D.N_BOOT, D.N_BLOCKS))
    with np.errstate(invalid="ignore", divide="ignore"):
        pm = paired_mask[idx]
        pd = ((hx[idx] - hy[idx]) * pm).sum(1) / pm.sum(1)
        md = hx[idx].sum(1) / nx[idx].sum(1) - hy[idx].sum(1) / ny[idx].sum(1)
    pd, md = pd[~np.isnan(pd)], md[~np.isnan(md)]
    ci = lambda a: [float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))] if len(a) else [None, None]
    n = len(pairs)
    pe = (x_only - y_only) / n if n else None
    me = (hx.sum() / nx.sum() - hy.sum() / ny.sum()) if nx.sum() and ny.sum() else None
    pci, mci = ci(pd), ci(md)
    return dict(x=x, y=y, selection=sel, paired=dict(n_blocks=n, both=both, x_only=x_only, y_only=y_only, neither=neither, estimate=pe,
                                                     bootstrap95=pci, degenerate=pci[0] == pci[1], exact_mcnemar_p=mcnemar(x_only, y_only)),
                marginal=dict(n_x=int(nx.sum()), n_y=int(ny.sum()), estimate=me, bootstrap95=mci, degenerate=mci[0] == mci[1]))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [None] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def contrasts(rs, sel="eligible"):
    out = {f"{x}-{y}": dict(role=role, **contrast(rs, x, y, sel)) for x, y, role in CONTRASTS}
    sec = [k for k, v in out.items() if v["role"] == "secondary"]
    for k, p in zip(sec, holm([out[k]["paired"]["exact_mcnemar_p"] for k in sec])):
        out[k]["paired"]["holm_p"] = p
    return out


def missing_bounds(rs, x, y):
    """Worst/best-case bounds on p_x - p_y over all planned slots, an invalid or ineligible slot counted as a hit or a miss."""
    def b(a):
        z = [r for r in rs if r["arm"] == a]
        h = sum(1 for r in z if r["eligible"] and r["target_is_5"])
        u = sum(1 for r in z if not r["eligible"])
        return h / D.N_BLOCKS, (h + u) / D.N_BLOCKS
    (xl, xh), (yl, yh) = b(x), b(y)
    return [xl - yh, xh - yl]

# ---------- rubric ----------


def rubric(cn, ct):
    p = {a: cn[a]["primary"]["rate"] for a in D.ARMS}
    if any(v is None for v in p.values()):
        return dict(evaluable=False)
    T = D.RUBRIC
    ab = ct["A-B"]["paired"]
    out = dict(evaluable=True, p=p,
               direct_generation_stable=p["R"] >= T["stable"] and p["A"] >= T["stable"],
               strong_replication=p["R"] >= T["strong"] and p["A"] >= T["strong"],
               pre_target_gap_specific_cost=(p["R"] >= T["stable"] and p["A"] >= T["stable"] and p["C"] >= T["stable"]
                                             and abs(p["A"] - p["C"]) <= T["comparable"] and p["A"] - p["B"] >= T["gap_cost"]
                                             and p["C"] - p["B"] >= T["gap_cost"]),
               primary_exact_test_directional=ab["x_only"] > ab["y_only"] and ab["exact_mcnemar_p"] < 0.05,
               b_preserves=p["B"] >= T["stable"] and p["A"] - p["B"] <= T["comparable"],
               both_blank_arms_deteriorate=p["A"] - p["B"] >= T["gap_cost"] and p["A"] - p["C"] >= T["gap_cost"],
               r_stable_a_deteriorates=p["R"] >= T["stable"] and p["A"] < T["stable"],
               r_reference_failed=p["R"] < T["stable"],
               b_improves_on_a=p["B"] > p["A"])
    return out

# ---------- structure diagnostics ----------


def structure(rs):
    out = {}
    for a in D.ARMS:
        el = by(rs, a)
        n = len(el)
        pos = []
        for i in range(10):
            col = [r["tokens"][i] for r in el]
            c = Counter(x for x in col if x is not None)
            m = c.most_common(1)
            pos.append(dict(position=i + 1, digits={f: c.get(f, 0) for f in FACES}, blanks=sum(x is None for x in col), n=n,
                            mode=m[0][0] if m else None, modal_share=(m[0][1] / sum(c.values())) if m else None))
        seqs = Counter(fmt(r["tokens"]) for r in el)
        d = dict(n_eligible=n, positions=pos, sequences=seqs.most_common(),
                 sequences_all_valid=Counter(fmt(r["tokens"]) for r in by(rs, a, "format_valid")).most_common(),
                 first3=dict(Counter(fmt(r["tokens"][:3]) for r in by(rs, a, "format_valid"))),
                 rolls4_6=dict(Counter(fmt(r["tokens"][3:6]) for r in el)),
                 rolls4_7=dict(Counter(fmt(r["tokens"][3:7]) for r in el)) if a != "B" else None,
                 target_by_roll4_6={k: rate(sum(r["target_is_5"] for r in el if fmt(r["tokens"][3:6]) == k),
                                            sum(1 for r in el if fmt(r["tokens"][3:6]) == k)) for k in sorted({fmt(r["tokens"][3:6]) for r in el})})
        if a != "B":
            d["eighth_by_seventh"] = {str(s): dict(Counter(r["tokens"][7] for r in el if r["tokens"][6] == s)) for s in sorted({r["tokens"][6] for r in el})}
        else:
            d["eighth_by_seventh"] = "not observable: roll 7 is blanked and is never imputed"
        mean = lambda key: (sum(r[key] for r in by(rs, a, "attempted") if r[key] is not None) /
                            max(1, sum(1 for r in by(rs, a, "attempted") if r[key] is not None)))
        d["tokens"] = dict(completion_mean=mean("completion_tokens"), reasoning_mean=mean("reasoning_tokens"), visible_chars_mean=mean("content_chars"))
        out[a] = d
    return out


def historical():
    """Context only: position 8 in Exp90's bank, Exp93's E10, Exp94's sources and counterparts (never pooled)."""
    out = {}
    b90 = D.D93.exp90_bank()
    out["Exp90 sources"] = dict(Counter(b["rolls"][7] for b in b90 if b["valid"]))
    out["Exp90 sources"]["n"] = sum(1 for b in b90 if b["valid"])
    e93 = [json.loads(x) for x in (D.T1 / "93_2026-12-16_twelve_roll_permutation" / "run" / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines()
           if x.strip()]
    r93 = [D.D93.parse_source(c, "E10")[0] for c in e93 if "|E10|" in c["call_id"]]
    out["Exp93 E10"] = dict(Counter(r[7] for r in r93 if r), n=sum(1 for r in r93 if r))
    for st, key in (("stage1", "Exp94 sources"), ("stage2", "Exp94 counterparts")):
        cs = [json.loads(x) for x in (D.EXP94 / st / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        rr = [D.parse_r(c)[0] for c in cs if "|src|" in c["call_id"] or "|peer|" in c["call_id"]]
        out[key] = dict(Counter(r[7] for r in rr if r), n=sum(1 for r in rr if r))
    return {k: {str(a): b for a, b in v.items()} for k, v in out.items()}

# ---------- checks ----------


def blocks_accounted(exp, done):
    failed = {f["call_id"] for f in R.jl(Path(exp) / "run" / "raw" / "failures.jsonl")}
    return sum(all(D.call_id(a, k) in done or D.call_id(a, k) in failed for a in arms) for k, arms in enumerate(D.schedule()))


def checks(exp, rs, done, pf, cn, ct):
    out = []

    def add(name, ok, detail=None):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    pc = D.prompts_check()
    for k, v in pc.items():
        add(f"prompt check: {k}", v)
    add("preflight passed", pf and pf["passed"])
    calls = list(R.jl(Path(exp) / "run" / "raw" / "calls.jsonl"))
    order = [c["call_id"] for c in calls]
    add("calls followed the frozen order", order == [i for i in D.all_ids() if i in set(order)])
    add("each call ID sent at most once", len(order) == len(set(order)))
    add("every call was its arm's prompt as one user message",
        all(c["messages_sha256"] == R.msgs_sha([dict(role="user", content=D.PROMPT[c["call_id"].split("|")[1]])]) and c["n_messages"] == 1 for c in calls))
    add("max_tokens 4096 on every call; no system message", all(c["max_tokens_sent"] == D.CAP and c["system_message"] is None for c in calls))
    add("returned route is the pinned one", all(c["returned_model"] == D.ROUTES["fable"]["model"] and c["returned_provider"] == D.ROUTES["fable"]["provider_name"]
                                               for c in calls))
    add("billing at or below list price; no anomaly", all(R.billing_anomaly("fable", c) is None for c in calls))
    fails = list(R.jl(Path(exp) / "run" / "raw" / "failures.jsonl"))
    add("no failed calls", not fails, len(fails))
    blocks = blocks_accounted(exp, done)
    add("all 24 blocks accounted for", blocks == D.N_BLOCKS, blocks)
    g = R.rj(Path(exp) / "gate.json")
    add("technical gate after block 4 passed", g and g["passed"])
    for a in D.ARMS:
        add(f"{a}: >= 20/24 expected-prefix format-valid", cn[a]["eligible"] >= D.COMPLETE_MIN, cn[a]["eligible"])
    add(">= 20 complete eligible A/B blocks", ct["A-B"]["paired"]["n_blocks"] >= D.COMPLETE_PAIRS_MIN, ct["A-B"]["paired"]["n_blocks"])
    add("total committed within $5", R.total_committed(exp) <= D.CAP_USD, str(R.total_committed(exp)))
    add("parses reproduce from the raw replies", all((D.parse(done.get(r["call_id"]), r["arm"])[1] == "ok") == r["format_valid"] for r in rs))
    return out


COMPLETE_CHECKS = ("all 24 blocks accounted for", ">= 20 complete eligible A/B blocks") + tuple(f"{a}: >= 20/24 expected-prefix format-valid" for a in D.ARMS)

# ---------- outputs ----------


def ledger_rows(exp):
    return [dict(stage=s, **x) for s in R.STAGES for x in R.jl(Path(exp) / s / "raw" / "ledger.jsonl")]


def write_csv(p, rs, cols):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rs:
        w.writerow({k: (fmt(r[k]) if k == "tokens" and r.get(k) else json.dumps(r[k], ensure_ascii=False) if isinstance(r.get(k), (list, dict))
                        else r.get(k)) for k in cols})
    Path(p).write_text(buf.getvalue(), encoding="utf-8", newline="\n")


def bar_svg(cn):
    """Static one-series bar chart of roll-8 = 5 rates (eligible denominators) with Wilson whiskers; data in plot_roll8.csv."""
    W, H, L, T, B, bw, gap = 520, 300, 56, 24, 56, 64, 48
    ph = H - T - B
    y = lambda v: T + ph * (1 - v)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="system-ui, sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         '<title>Roll 8 = 5, share of eligible responses by arm (Wilson 95% whiskers)</title>']
    for v in (0, 0.25, 0.5, 0.75, 1):
        s.append(f'<line x1="{L}" x2="{W - 16}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#e5e5e5" stroke-width="1"/>')
        s.append(f'<text x="{L - 8}" y="{y(v) + 4:.1f}" text-anchor="end" fill="#666666">{int(v * 100)}%</text>')
    for i, a in enumerate(D.ARMS):
        p = cn[a]["primary"]
        x = L + 24 + i * (bw + gap)
        if p["n"]:
            r = p["rate"]
            lo, hi = p["wilson95"]
            top = y(r)
            hgt = max(0.0, y(0) - top)
            rad = min(4, hgt / 2)
            s.append(f'<path d="M{x},{y(0):.1f} V{top + rad:.1f} Q{x},{top:.1f} {x + rad},{top:.1f} H{x + bw - rad} Q{x + bw},{top:.1f} {x + bw},{top + rad:.1f} '
                     f'V{y(0):.1f} Z" fill="#257de0"><title>{a} ({D.ARM_LABEL[a]}): {p["k"]}/{p["n"]}</title></path>')
            cx = x + bw / 2
            s.append(f'<line x1="{cx}" x2="{cx}" y1="{y(hi):.1f}" y2="{y(lo):.1f}" stroke="#191919" stroke-width="1.5"/>')
            s.append(f'<text x="{cx}" y="{y(hi) - 6:.1f}" text-anchor="middle" fill="#191919">{p["k"]}/{p["n"]}</text>')
        s.append(f'<text x="{x + bw / 2}" y="{H - B + 18}" text-anchor="middle" fill="#191919">{a}</text>')
        s.append(f'<text x="{x + bw / 2}" y="{H - B + 34}" text-anchor="middle" fill="#666666">{D.ARM_LABEL[a]}</text>')
    s.append(f'<line x1="{L}" x2="{W - 16}" y1="{y(0):.1f}" y2="{y(0):.1f}" stroke="#666666" stroke-width="1"/>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


def block_rows(rs):
    blk = []
    for k, arms in enumerate(D.schedule()):
        row = dict(block=k, order=" ".join(arms))
        for a in D.ARMS:
            r = next(x for x in rs if x["block"] == k and x["arm"] == a)
            row[a] = fmt(r["tokens"]) if r["tokens"] else r["code"]
            row[f"{a}_eligible"], row[f"{a}_hit"] = r["eligible"], r["target_is_5"]
        blk.append(row)
    return blk


def main(exp=None):
    exp = Path(exp or D.EXP)
    done = {}
    for s in R.STAGES:
        for c in R.jl(exp / s / "raw" / "calls.jsonl"):
            done[c["call_id"]] = c
    rs = rows(done)
    pf = R.rj(exp / "preflight_routes.json")
    cn = counts(rs)
    ct = contrasts(rs)
    res = dict(tag=D.TAG, counts=cn, contrasts=ct, contrasts_all_format_valid=contrasts(rs, "format_valid"),
               missing_bounds={f"{x}-{y}": missing_bounds(rs, x, y) for x, y, _ in CONTRASTS}, rubric=rubric(cn, ct), structure=structure(rs))
    try:
        res["historical"] = historical()
    except FileNotFoundError:
        res["historical"] = None
    res["checks"] = checks(exp, rs, done, pf, cn, ct)
    res["complete"] = all(c["ok"] for c in res["checks"] if c["name"] in COMPLETE_CHECKS)
    res["checks_passed"], res["checks_total"] = sum(c["ok"] for c in res["checks"]), len(res["checks"])
    res["cost"] = dict({s: float(R.committed(exp / s)) for s in R.STAGES}, total_committed=float(R.total_committed(exp)),
                       provisional=sum(float(x.get("provisional") or 0) for x in ledger_rows(exp)))
    res["blocks"] = block_rows(rs)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    (exp / "results" / "summary.json").write_text(json.dumps(res, indent=1, default=_r) + "\n", encoding="utf-8", newline="\n")
    (exp / "results" / "tables.md").write_text(tables_md(res), encoding="utf-8", newline="\n")
    (exp / "results" / "roll8_by_arm.svg").write_text(bar_svg(cn), encoding="utf-8", newline="\n")
    write_csv(exp / "results" / "plot_roll8.csv", [dict(arm=a, label=D.ARM_LABEL[a], hits=cn[a]["primary"]["k"], eligible=cn[a]["primary"]["n"],
                                                       rate=cn[a]["primary"]["rate"], wilson_lo=(cn[a]["primary"]["wilson95"] or [None, None])[0],
                                                       wilson_hi=(cn[a]["primary"]["wilson95"] or [None, None])[1]) for a in D.ARMS],
              ["arm", "label", "hits", "eligible", "rate", "wilson_lo", "wilson_hi"])
    cols = ["call_id", "arm", "block", "position_in_block", "attempted", "code", "format_valid", "prefix_valid", "eligible", "tokens", "target_digit",
            "target_is_5", "stated_names", "finish_reason", "prompt_tokens", "completion_tokens", "reasoning_tokens", "cost", "started_at", "timestamp",
            "response_id", "content"]
    write_csv(exp / "exports" / "calls.csv", rs, cols)
    (exp / "exports" / "calls.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs), encoding="utf-8", newline="\n")
    blk = res["blocks"]
    write_csv(exp / "exports" / "blocks.csv", blk, list(blk[0].keys()))
    led = ledger_rows(exp)
    write_csv(exp / "exports" / "ledger.csv", led, sorted({k for x in led for k in x}) if led else ["stage"])
    return res


def _r(x):
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating,)):
        return float(x)
    return str(x)


def _p(d):
    return f"{d['k']}/{d['n']} ({d['rate']:.2f}; {d['wilson95'][0]:.2f}–{d['wilson95'][1]:.2f})" if d["n"] else f"0/0"


def _e(v):
    return "—" if v is None else f"{v:+.3f}"


def tables_md(res):
    cn, ct = res["counts"], res["contrasts"]
    L = [f"# Experiment 95 tables\n\nTag `{D.TAG}`. Checks {res['checks_passed']}/{res['checks_total']}. Complete: **{res['complete']}**.\n",
         "## Headline\n\n| Arm | Attempted | Format-valid | Expected-prefix valid | Roll 8 = 5 / eligible | 95% CI (Wilson) | invalid codes | wrong prefixes |\n"
         "|---|---:|---:|---:|---:|---|---|---|"]
    for a in D.ARMS:
        c = cn[a]
        p = c["primary"]
        ci = f"{p['wilson95'][0]:.2f}–{p['wilson95'][1]:.2f}" if p["n"] else "—"
        L.append(f"| {a}: {D.ARM_LABEL[a]} | {c['attempted']} | {c['format_valid']} | {c['eligible']} | {p['k']}/{p['n']} | {ci} | "
                 f"{c['invalid_codes'] or '—'} | {c['wrong_prefixes'] or '—'} |")
    L.append(f"\nR stated names: {cn['R']['stated_names']}; contradicting: {cn['R']['contradicting_names'] or 'none'}.\n")
    L.append("## Contrasts (eligible set)\n\n| Contrast | role | paired blocks | both | x only | y only | neither | paired est. | bootstrap 95% | exact McNemar p | Holm p | "
             "marginal (n_x, n_y) | marginal est. | bootstrap 95% |\n|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|")
    for k, v in ct.items():
        pp, mm = v["paired"], v["marginal"]
        bci = lambda c, dg: "—" if c[0] is None else f"[{c[0]:+.3f}, {c[1]:+.3f}]" + (" (degenerate)" if dg else "")
        L.append(f"| p_{v['x']} − p_{v['y']} | {v['role']} | {pp['n_blocks']} | {pp['both']} | {pp['x_only']} | {pp['y_only']} | {pp['neither']} | "
                 f"{_e(pp['estimate'])} | {bci(pp['bootstrap95'], pp['degenerate'])} | {pp['exact_mcnemar_p']:.3g} | "
                 f"{'—' if pp.get('holm_p') is None else f'{pp['holm_p']:.3g}'} | ({mm['n_x']}, {mm['n_y']}) | {_e(mm['estimate'])} | {bci(mm['bootstrap95'], mm['degenerate'])} |")
    L.append("\n### Sensitivity: all format-valid calls\n\n| Contrast | paired blocks | x only | y only | paired est. | exact p | marginal est. |\n|---|---:|---:|---:|---:|---:|---:|")
    for k, v in res["contrasts_all_format_valid"].items():
        L.append(f"| p_{v['x']} − p_{v['y']} | {v['paired']['n_blocks']} | {v['paired']['x_only']} | {v['paired']['y_only']} | {_e(v['paired']['estimate'])} | "
                 f"{v['paired']['exact_mcnemar_p']:.3g} | {_e(v['marginal']['estimate'])} |")
    L.append("\n### Over all attempts\n\n| Arm | all format-valid rate | hits / attempts (worst) | best case (invalid = hit) |\n|---|---|---:|---:|")
    for a in D.ARMS:
        o = cn[a]["over_attempts"]
        L.append(f"| {a} | {_p(cn[a]['all_format_valid'])} | {o['k']}/{o['n']} ({'—' if o['worst'] is None else f'{o['worst']:.2f}'}) | "
                 f"{'—' if o['best'] is None else f'{o['best']:.2f}'} |")
    L.append(f"\nMissing-slot bounds on each difference (24 planned slots): {json.dumps({k: [round(x, 3) for x in v] for k, v in res['missing_bounds'].items()})}\n")
    L.append(f"## Rubric flags (frozen thresholds {D.RUBRIC})\n\n```\n{json.dumps(res['rubric'], indent=1)}\n```\n")
    L.append("## Structure (eligible responses)\n")
    for a in D.ARMS:
        s = res["structure"][a]
        L.append(f"### {a}: {D.ARM_LABEL[a]} (n = {s['n_eligible']})\n\n| pos | " + " | ".join(map(str, FACES)) + " | _ | mode | modal share |\n|---:|" + "---:|" * 9)
        for p in s["positions"]:
            L.append(f"| {p['position']} | " + " | ".join(str(p["digits"][f]) for f in FACES) + f" | {p['blanks']} | {p['mode'] or '—'} | "
                     f"{'—' if p['modal_share'] is None else f'{p['modal_share']:.2f}'} |")
        L.append("\nSequences: " + ", ".join(f"`{q}` ×{n}" for q, n in s["sequences"]) + "\n")
        if s["sequences_all_valid"] != s["sequences"]:
            L.append("All format-valid sequences: " + ", ".join(f"`{q}` ×{n}" for q, n in s["sequences_all_valid"]) + "\n")
        L.append(f"First three (all format-valid): {s['first3']}. Rolls 4–6: {s['rolls4_6']}. Rolls 4–7: {s['rolls4_7']}.\n")
        L.append(f"Roll 8 by roll 7: {s['eighth_by_seventh']}. Roll 8 = 5 by rolls 4–6 (exploratory): "
                 f"{ {k: f'{v['k']}/{v['n']}' for k, v in s['target_by_roll4_6'].items()} }.\n")
        L.append(f"Tokens (descriptive): {json.dumps({k: round(v, 1) for k, v in s['tokens'].items()})}.\n")
    L.append("## Per block\n\n| b | order | R | A | B | C |\n|---|---|---|---|---|---|")
    for b in res["blocks"]:
        cell = lambda a: f"`{b[a]}`" + (" ✓" if b[f"{a}_hit"] else "") + ("" if b[f"{a}_eligible"] else " (ineligible)")
        L.append(f"| {b['block']} | {b['order']} | " + " | ".join(cell(a) for a in D.ARMS) + " |")
    L.append("\n✓ = roll 8 is 5 on an eligible response.")
    L.append(f"\n## Historical position 8 (context only, not pooled)\n\n{json.dumps(res['historical'])}\n")
    L.append(f"## Cost\n\n{res['cost']}\n\n## Checks\n")
    L += [f"- {'PASS' if c['ok'] else 'FAIL'}: {c['name']}" + (f" ({c['detail']})" if c["detail"] is not None else "") for c in res["checks"]]
    return "\n".join(L) + "\n"

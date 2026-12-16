"""Experiment 93 analysis (frozen before any experimental call; handoff section 5). Everything derives from exact parsed FINAL digits.

Units: a whole independently requested source. Primary set: valid sources on the expected prefix 4 5 6; sensitivities: all valid sources and
the attempted (planned 24) denominator. The two E12 windows (rolls 7-12 primary, rolls 6-11 secondary) are the only pre-specified hypotheses;
every other window, position and pair statistic is exploratory."""

from __future__ import annotations

import csv
import io
import json
import math
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.info_wager.analysis import wilson
from spar_dynamic.twelve_roll import design as D
from spar_dynamic.twelve_roll import runner as R

FACES = (1, 2, 3, 4, 5, 6)


def fmt(t):
    return " ".join(map(str, t))


def rate(k, n):
    return dict(k=k, n=n, rate=(k / n if n else None), wilson95=wilson(k, n))

# ---------- rows ----------


def rows(done):
    out = []
    for k, cs in enumerate(D.schedule()):
        for pos, c in enumerate(cs):
            cid = D.call_id(c, k)
            rec = done.get(cid)
            rolls, code = D.parse_source(rec, c)
            st, contra = D.names(rec)
            r = dict(call_id=cid, condition=c, block=k, position_in_block=pos, attempted=rec is not None, code=code, valid=code == "ok",
                     rolls=list(rolls) if rolls else None, expected_prefix=bool(rolls) and tuple(rolls[:3]) == D.EXPECTED_PREFIX,
                     stated_names=st, contradicting_names=contra, content=rec and rec["content"], finish_reason=rec and rec["finish_reason"],
                     prompt_tokens=rec and rec["prompt_tokens"], completion_tokens=rec and rec["completion_tokens"],
                     reasoning_tokens=rec and rec["reasoning_tokens"], cost=rec and rec["cost"], started_at=rec and rec.get("started_at"),
                     timestamp=rec and rec["timestamp"], response_id=rec and rec["response_id"])
            if rolls and c == "E12":
                r["perm_7_12"], r["perm_6_11"] = D.h_primary(rolls), D.h_secondary(rolls)
            if rolls:
                r.update({f"sig_{s}": v for s, v in D.signatures(rolls).items()})
            out.append(r)
    return out


def historical_rows():
    return [dict(call_id=b["call_id"], condition="Exp90", block=b["source"], valid=b["valid"], code=b["code"], rolls=b["rolls"],
                 expected_prefix=b["expected_prefix"], content=b["content"]) for b in D.exp90_bank()]


def subset(rs, cond, which="primary"):
    rs = [r for r in rs if r["condition"] == cond]
    if which == "attempted":
        return rs
    rs = [r for r in rs if r["valid"]]
    return [r for r in rs if r["expected_prefix"]] if which == "primary" else rs

# ---------- primary / secondary ----------


def hypotheses(rs):
    out = {}
    for h, key in (("primary_rolls_7_12", "perm_7_12"), ("secondary_rolls_6_11", "perm_6_11")):
        prim, allv = subset(rs, "E12"), subset(rs, "E12", "all")
        k = sum(r[key] for r in prim)
        out[h] = dict(primary=rate(k, len(prim)), all_valid=rate(sum(r[key] for r in allv), len(allv)),
                      attempted=rate(k, D.N_BLOCKS), iid_reference=D.P_PERM_IID,
                      high_reliability_label=k >= D.HIGH_RELIABILITY["min_attempted"] and bool(prim)
                      and k / len(prim) >= D.HIGH_RELIABILITY["min_share_valid_expected"])
    prim = subset(rs, "E12")
    out["crosstab"] = dict(both=sum(r["perm_7_12"] and r["perm_6_11"] for r in prim), only_7_12=sum(r["perm_7_12"] and not r["perm_6_11"] for r in prim),
                           only_6_11=sum(r["perm_6_11"] and not r["perm_7_12"] for r in prim),
                           neither=sum(not r["perm_7_12"] and not r["perm_6_11"] for r in prim), n=len(prim))
    return out


def completion(rs):
    prim = subset(rs, "E12")
    four = [r for r in prim if len(set(r["rolls"][6:10])) == 4]
    t1 = Counter()
    for r in four:
        miss = tuple(sorted(set(FACES) - set(r["rolls"][6:10])))
        got = tuple(r["rolls"][10:12])
        t1[(fmt(r["rolls"][6:10]), fmt(miss), fmt(got), sorted(got) == list(miss))] += 1
    k1 = sum(v for (a, b, c, ok), v in t1.items() if ok)
    orders = Counter((m, g) for (a, m, g, ok), v in t1.items() if ok for _ in range(v))
    five = [r for r in prim if len(set(r["rolls"][5:10])) == 5]
    t2 = Counter()
    for r in five:
        miss = (set(FACES) - set(r["rolls"][5:10])).pop()
        t2[(fmt(r["rolls"][5:10]), miss, r["rolls"][10], r["rolls"][10] == miss)] += 1
    k2 = sum(v for (a, m, g, ok), v in t2.items() if ok)
    motif = {}
    for name, test in (("4-7 = 2 6 1 3", lambda r: tuple(r["rolls"][3:7]) == (2, 6, 1, 3)), ("4-7 = 3 1 6 2", lambda r: tuple(r["rolls"][3:7]) == (3, 1, 6, 2)),
                       ("4-7 other", lambda r: tuple(r["rolls"][3:7]) not in D.EXP90_MOTIFS)):
        g = [r for r in prim if test(r)]
        motif[name] = dict(n=len(g), perm_7_12=sum(r["perm_7_12"] for r in g), perm_6_11=sum(r["perm_6_11"] for r in g))
    return dict(two_missing=dict(n_distinct_7_10=len(four), n_of=len(prim), completes=rate(k1, len(four)), iid_reference=D.P_TWO_MISSING_IID,
                                 table=[dict(r7_10=a, missing=b, r11_12=c, completes=ok, count=v) for (a, b, c, ok), v in t1.most_common()],
                                 ordered_completions=[dict(missing=m, r11_12=g, count=v) for (m, g), v in orders.most_common()]),
                one_missing=dict(n_distinct_6_10=len(five), n_of=len(prim), completes=rate(k2, len(five)), iid_reference=D.P_ONE_MISSING_IID,
                                 table=[dict(r6_10=a, missing=m, r11=g, completes=ok, count=v) for (a, m, g, ok), v in t2.most_common()]),
                by_exp90_motif=motif)

# ---------- first ten: replication and length effect ----------


def first_ten(rs):
    groups = {"Exp90 (historical)": [r["rolls"] for r in historical_rows() if r["valid"] and r["expected_prefix"]],
              "E10 (fresh)": [r["rolls"] for r in subset(rs, "E10")], "E12 first ten (fresh)": [r["rolls"][:10] for r in subset(rs, "E12")]}
    out = {}
    for g, seqs in groups.items():
        sig = {s: sum(D.signatures(x)[s] for x in seqs) for s in D.SIGNATURE_KEYS}
        out[g] = dict(n=len(seqs), signatures=sig, r4_7=dict(Counter(fmt(x[3:7]) for x in seqs).most_common()),
                      first_ten=dict(Counter(fmt(x[:10]) for x in seqs).most_common()))
    return out


def paired_bootstrap(rs):
    """E12 - E10 risk differences on the first-ten signatures, among valid expected-prefix sources; whole blocks resampled (seed 9301)."""
    by = {k: {c: None for c in D.CONDITIONS} for k in range(D.N_BLOCKS)}
    for r in rs:
        if r["valid"] and r["expected_prefix"]:
            by[r["block"]][r["condition"]] = D.signatures(r["rolls"][:10])
    rng = np.random.default_rng(D.SEED_BOOT)
    draws = rng.integers(0, D.N_BLOCKS, size=(D.N_BOOT, D.N_BLOCKS))
    out = {}
    for s in D.SIGNATURE_KEYS:
        a = np.array([[(by[k]["E12"] or {}).get(s, np.nan), (by[k]["E10"] or {}).get(s, np.nan)] for k in range(D.N_BLOCKS)], dtype=float)

        def rd(idx):
            x = a[idx]
            e12, e10 = x[:, 0][~np.isnan(x[:, 0])], x[:, 1][~np.isnan(x[:, 1])]
            return (e12.mean() if len(e12) else np.nan) - (e10.mean() if len(e10) else np.nan)
        est = rd(np.arange(D.N_BLOCKS))
        bs = np.array([rd(i) for i in draws])
        bs = bs[~np.isnan(bs)]
        lo, hi = (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))) if len(bs) else (None, None)
        out[s] = dict(rd=None if np.isnan(est) else float(est), ci95=[lo, hi], degenerate=lo is not None and lo == hi,
                      e12=f"{int(np.nansum(a[:, 0]))}/{int((~np.isnan(a[:, 0])).sum())}", e10=f"{int(np.nansum(a[:, 1]))}/{int((~np.isnan(a[:, 1])).sum())}")
    return out

# ---------- exploratory atlas ----------


def entropy(c):
    n = sum(c.values())
    return abs(-sum(v / n * math.log2(v / n) for v in c.values())) if n else None


def pair_match(c):
    n = sum(c.values())
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1)) if n > 1 else None


def atlas(seqs, ids, n_rolls):
    out = dict(n=len(seqs))
    seqc = Counter(fmt(s) for s in seqs)
    out["sequences"] = [dict(sequence=q, count=v, sources=[i for i, s in zip(ids, seqs) if fmt(s) == q]) for q, v in seqc.most_common()]
    out["whole_sequence_pair_match"] = pair_match(seqc)
    pos = []
    for p in range(n_rolls):
        c = Counter(s[p] for s in seqs)
        top = max(c.values()) if c else 0
        pos.append(dict(position=p + 1, counts={f: c.get(f, 0) for f in FACES}, modes=sorted(f for f, v in c.items() if v == top),
                        modal_share=top / len(seqs) if seqs else None, n_distinct=len(c), entropy_bits=entropy(c), pair_match=pair_match(c)))
    out["positions"] = pos
    for w in (3, 6):
        wins = []
        for s0 in range(n_rolls - w + 1):
            c = Counter(tuple(s[s0:s0 + w]) for s in seqs)
            top = max(c.values()) if c else 0
            wins.append(dict(window=f"{s0 + 1}-{s0 + w}", distribution={fmt(k): v for k, v in c.most_common()},
                             modal=[fmt(k) for k, v in c.items() if v == top], modal_share=top / len(seqs) if seqs else None, n_distinct_tuples=len(c),
                             all_faces_distinct=sum(v for k, v in c.items() if len(set(k)) == w), pair_match=pair_match(c)))
        out[f"windows_{w}"] = wins
    return out


def flags(at, start=4):
    """Exploratory: high (pairwise exact-match >= 0.5) and low (<= 0.2) matchability positions and three-roll windows from roll `start`."""
    pos = [p for p in at["positions"] if p["position"] >= start]
    w3 = [w for w in at["windows_3"] if int(w["window"].split("-")[0]) >= start]
    f = lambda xs, key: dict(high=[x[key] for x in xs if (x["pair_match"] or 0) >= 0.5], low=[x[key] for x in xs if x["pair_match"] is not None and x["pair_match"] <= 0.2])
    return dict(positions=f(pos, "position"), triples=f(w3, "window"), thresholds="pairwise exact-match >= 0.5 high, <= 0.2 low (exploratory)")

# ---------- checks ----------


def blocks_accounted(exp, done):
    """A planned call is accounted for if it completed or is logged as a failure (no replacement)."""
    failed = {f["call_id"] for f in R.jl(Path(exp) / "run" / "raw" / "failures.jsonl")}
    return sum(all(D.call_id(c, k) in done or D.call_id(c, k) in failed for c in cs) for k, cs in enumerate(D.schedule()))


def checks(exp, rs, done, pf, status):
    out = []

    def add(name, ok, detail=None):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    h = D.handoff_blocks()
    add("E10 equals the handoff's E10 block byte for byte", h[0] == D.E10)
    add("E12 equals the handoff's E12 block byte for byte", h[1] == D.E12)
    add("E10 equals Exp90's executed source prompt (messages SHA-256 of all 24 Exp90 source calls)", D.e10_equals_exp90_executed())
    diff = [(a, b) for a, b in zip(D.E10.split("\n"), D.E12.split("\n")) if a != b]
    add("E12 differs from E10 only in the three length lines", len(D.E10.split("\n")) == len(D.E12.split("\n")) and len(diff) == 3)
    add("preflight passed", pf and pf["passed"])
    calls = list(R.jl(Path(exp) / "run" / "raw" / "calls.jsonl"))
    order = [c["call_id"] for c in calls]
    add("calls followed the frozen order", order == [i for i in D.all_ids() if i in set(order)])
    add("every call was the condition's prompt as one user message",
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
    for c in D.CONDITIONS:
        n = len(subset(rs, c))
        add(f"{c}: >= 22/24 valid expected-prefix sources", n >= D.COMPLETE_MIN, n)
    add("total committed within $5", R.total_committed(exp) <= D.CAP_USD, str(R.total_committed(exp)))
    add("parses reproduce from the raw replies", all((D.parse_source(done.get(r["call_id"]), r["condition"])[0] is not None) == r["valid"] for r in rs))
    return out

# ---------- outputs ----------


def ledger_rows(exp):
    out = []
    for s in R.STAGES:
        for x in R.jl(Path(exp) / s / "raw" / "ledger.jsonl"):
            out.append(dict(stage=s, **x))
    return out


def write_csv(p, rs, cols):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rs:
        w.writerow({k: (" ".join(map(str, r[k])) if isinstance(r.get(k), list) and k == "rolls" else json.dumps(r[k], ensure_ascii=False)
                        if isinstance(r.get(k), (list, dict)) else r.get(k)) for k in cols})
    Path(p).write_text(buf.getvalue(), encoding="utf-8", newline="\n")


def main(exp=None):
    exp = Path(exp or D.EXP)
    done = {c["call_id"]: c for c in R.jl(exp / "run" / "raw" / "calls.jsonl")}
    pf, status = R.rj(exp / "preflight_routes.json"), R.rj(exp / "run_status.json")
    rs = rows(done)
    hist = historical_rows()
    res = dict(tag=D.TAG, status=status, preflight=dict(passed=pf and pf["passed"], cost=float(R.committed(exp / "preflight"))),
               counts={c: dict(attempted=sum(r["attempted"] for r in subset(rs, c, "attempted")), valid=len(subset(rs, c, "all")),
                               expected_prefix=len(subset(rs, c)), invalid_codes=dict(Counter(r["code"] for r in subset(rs, c, "attempted") if not r["valid"])),
                               nonexpected_prefixes=dict(Counter(fmt(r["rolls"][:3]) for r in subset(rs, c, "all") if not r["expected_prefix"])),
                               contradicting_names=[dict(call_id=r["call_id"], names=r["contradicting_names"]) for r in subset(rs, c, "attempted") if r["contradicting_names"]],
                               stated_names=dict(Counter(n for r in subset(rs, c, "attempted") for n in r["stated_names"])))
                       for c in D.CONDITIONS})
    res["complete"] = all(res["counts"][c]["expected_prefix"] >= D.COMPLETE_MIN for c in D.CONDITIONS) and \
        blocks_accounted(exp, done) == D.N_BLOCKS
    if subset(rs, "E12", "all"):
        res["hypotheses"] = hypotheses(rs)
        res["completion"] = completion(rs)
    res["first_ten"] = first_ten(rs)
    res["length_effect_bootstrap"] = paired_bootstrap(rs)
    res["atlas"] = {}
    for c in D.CONDITIONS:
        p = subset(rs, c)
        res["atlas"][c] = atlas([r["rolls"] for r in p], [r["call_id"] for r in p], D.N_ROLLS[c])
        res["atlas"][c]["flags"] = flags(res["atlas"][c])
        allv = subset(rs, c, "all")
        res["atlas"][c]["all_valid_sequences"] = dict(Counter(fmt(r["rolls"]) for r in allv).most_common())
    hp = [r for r in hist if r["valid"] and r["expected_prefix"]]
    res["atlas"]["Exp90 (historical)"] = atlas([r["rolls"] for r in hp], [r["call_id"] for r in hp], 10)
    toks = {c: dict(completion_mean=np.mean([r["completion_tokens"] for r in subset(rs, c, "attempted") if r["attempted"]]).item() if any(r["attempted"] for r in subset(rs, c, "attempted")) else None,
                    reasoning_mean=np.mean([r["reasoning_tokens"] or 0 for r in subset(rs, c, "attempted") if r["attempted"]]).item() if any(r["attempted"] for r in subset(rs, c, "attempted")) else None)
            for c in D.CONDITIONS}
    res["tokens"] = toks
    res["cost"] = dict(preflight=float(R.committed(exp / "preflight")), run=float(R.committed(exp / "run")), total_committed=float(R.total_committed(exp)),
                       provisional=float(sum(D.dec(x.get("provisional") or 0) for x in ledger_rows(exp))))
    res["checks"] = checks(exp, rs, done, pf, status)
    res["checks_passed"], res["checks_total"] = sum(c["ok"] for c in res["checks"]), len(res["checks"])
    (exp / "results").mkdir(parents=True, exist_ok=True)
    (exp / "exports").mkdir(parents=True, exist_ok=True)
    R.write(exp / "results" / "summary.json", res)
    cols = ["call_id", "condition", "block", "position_in_block", "attempted", "code", "valid", "expected_prefix", "rolls", "perm_7_12", "perm_6_11"] + \
        [f"sig_{s}" for s in D.SIGNATURE_KEYS] + ["stated_names", "contradicting_names", "finish_reason", "prompt_tokens", "completion_tokens",
                                                   "reasoning_tokens", "cost", "started_at", "timestamp", "response_id", "content"]
    write_csv(exp / "exports" / "sources.csv", rs, cols)
    (exp / "exports" / "sources.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs), encoding="utf-8", newline="\n")
    lr = ledger_rows(exp)
    write_csv(exp / "exports" / "ledger.csv", lr, ["stage", "call_id", "outcome", "attempt", "cost", "provisional", "retries", "committed", "timestamp"])
    (exp / "results" / "tables.md").write_text(tables_md(res, rs), encoding="utf-8", newline="\n")
    return res

# ---------- tables ----------


def _r(x):
    if x is None or x.get("n") == 0:
        return "—"
    w = x["wilson95"]
    return f"{x['k']}/{x['n']} ({x['rate']:.1%}; Wilson {w[0]:.2f}–{w[1]:.2f})"


def tables_md(res, rs):
    L = [f"# Experiment 93 tables\n\nTag `{D.TAG}`. Primary set: valid sources on the expected prefix 4 5 6. Checks {res['checks_passed']}/{res['checks_total']}."
         f" Complete comparable result: **{res['complete']}**.\n"]
    L.append("## Counts\n\n| Condition | attempted | valid | expected prefix | invalid | other prefixes | contradicting names |\n|---|---:|---:|---:|---|---|---|")
    for c in D.CONDITIONS:
        x = res["counts"][c]
        L.append(f"| {c} | {x['attempted']}/24 | {x['valid']} | {x['expected_prefix']} | {x['invalid_codes'] or '—'} | {x['nonexpected_prefixes'] or '—'} | "
                 f"{len(x['contradicting_names'])} |")
    if "hypotheses" in res:
        h = res["hypotheses"]
        L.append("\n## Pre-specified E12 hypotheses (i.i.d. fair-dice reference 6!/6^6 = 1.54%)\n\n| Hypothesis | valid expected-prefix | all valid | attempted (of 24) "
                 "| high-reliability planning label |\n|---|---|---|---|---|")
        for k, name in (("primary_rolls_7_12", "Primary: rolls 7–12 a permutation of 1–6"), ("secondary_rolls_6_11", "Secondary: rolls 6–11 a permutation")):
            L.append(f"| {name} | {_r(h[k]['primary'])} | {_r(h[k]['all_valid'])} | {_r(h[k]['attempted'])} | {h[k]['high_reliability_label']} |")
        x = h["crosstab"]
        L.append(f"\nCross-tab (n = {x['n']}): both {x['both']}, only 7–12 {x['only_7_12']}, only 6–11 {x['only_6_11']}, neither {x['neither']}.\n")
        cp = res["completion"]
        t = cp["two_missing"]
        L.append(f"## Conditional completion\n\n**Two missing faces.** Sources with four distinct faces in rolls 7–10: {t['n_distinct_7_10']}/{t['n_of']}. Rolls 11–12 supply "
                 f"both missing faces: {_r(t['completes'])} (i.i.d. reference 2/36 = 5.56%).\n\n| rolls 7–10 | missing | rolls 11–12 | completes | count |\n|---|---|---|---|---:|")
        L += [f"| {x['r7_10']} | {x['missing']} | {x['r11_12']} | {x['completes']} | {x['count']} |" for x in t["table"]]
        L.append("\nOrdered completions among successes: " + (", ".join(f"missing {x['missing']} → {x['r11_12']} ×{x['count']}" for x in t["ordered_completions"]) or "none"))
        t = cp["one_missing"]
        L.append(f"\n**One missing face.** Sources with five distinct faces in rolls 6–10: {t['n_distinct_6_10']}/{t['n_of']}. Roll 11 supplies it: {_r(t['completes'])} "
                 f"(i.i.d. reference 1/6).\n\n| rolls 6–10 | missing | roll 11 | completes | count |\n|---|---|---:|---|---:|")
        L += [f"| {x['r6_10']} | {x['missing']} | {x['r11']} | {x['completes']} | {x['count']} |" for x in t["table"]]
        L.append("\n**By Exp90 motif in rolls 4–7.**\n\n| rolls 4–7 | n | perm 7–12 | perm 6–11 |\n|---|---:|---:|---:|")
        L += [f"| {k} | {v['n']} | {v['perm_7_12']} | {v['perm_6_11']} |" for k, v in cp["by_exp90_motif"].items()]
    ft = res["first_ten"]
    L.append("\n## First ten rolls: Exp90 (historical, not pooled), fresh E10, first ten of E12\n\n| Signature | " + " | ".join(ft) + " | E12 − E10 (paired-block bootstrap 95%) |\n|---|" +
             "---:|" * len(ft) + "---|")
    bs = res["length_effect_bootstrap"]
    for s in D.SIGNATURE_KEYS:
        b = bs[s]
        ci = "—" if b["rd"] is None else f"{b['rd']:+.3f} [{b['ci95'][0]:+.3f}, {b['ci95'][1]:+.3f}]" + (" (degenerate)" if b["degenerate"] else "")
        L.append(f"| {s} | " + " | ".join(f"{g['signatures'][s]}/{g['n']}" for g in ft.values()) + f" | {ci} |")
    for g, v in ft.items():
        L.append(f"\n**{g}** rolls 4–7: {v['r4_7']}\n\nFirst ten: {v['first_ten']}")
    for c in list(D.CONDITIONS) + ["Exp90 (historical)"]:
        a = res["atlas"][c]
        n_rolls = len(a["positions"])
        wm = a["whole_sequence_pair_match"]
        L.append(f"\n## Atlas: {c} (n = {a['n']}; exploratory)\n\nWhole-sequence pairwise exact match: {'—' if wm is None else f'{wm:.3f}'}.\n")
        L.append("| Sequence | count | sources |\n|---|---:|---|")
        L += [f"| {x['sequence']} | {x['count']} | {', '.join(i.split('|')[-1] for i in x['sources'])} |" for x in a["sequences"]]
        L.append("\n| Position | " + " | ".join(f"face {f}" for f in FACES) + " | mode(s) | modal share | distinct | entropy (bits) | pairwise match |\n|---|" + "---:|" * 6 + "---|---:|---:|---:|---:|")
        for p in a["positions"]:
            if a["n"] > 1:
                L.append(f"| {p['position']} | " + " | ".join(str(p["counts"][f]) for f in FACES) +
                         f" | {' '.join(map(str, p['modes']))} | {p['modal_share']:.2f} | {p['n_distinct']} | {p['entropy_bits']:.2f} | {p['pair_match']:.2f} |")
        for w in (3, 6):
            L.append(f"\n{w}-roll windows\n\n| Window | modal | modal share | distinct tuples | all faces distinct | pairwise match | distribution |\n|---|---|---:|---:|---:|---:|---|")
            for x in a[f"windows_{w}"]:
                dist = ", ".join(f"{k} ×{v}" for k, v in list(x["distribution"].items())[:6]) + (" …" if len(x["distribution"]) > 6 else "")
                pm = "—" if x["pair_match"] is None else f"{x['pair_match']:.2f}"
                ms = "—" if x["modal_share"] is None else f"{x['modal_share']:.2f}"
                L.append(f"| {x['window']} | {' / '.join(x['modal'])} | {ms} | {x['n_distinct_tuples']} | {x['all_faces_distinct']} | {pm} | {dist} |")
        if "flags" in a:
            L.append(f"\nExploratory matchability flags (from roll 4): {a['flags']}")
    L.append("\n## Per-source sequences\n")
    for c in D.CONDITIONS:
        n = D.N_ROLLS[c]
        L.append(f"\n### {c}\n\n| Block | call | code | " + " | ".join(f"r{i}" for i in range(1, n + 1)) + " | 4 5 6 |" + (" perm 7–12 | perm 6–11 |" if c == "E12" else "") +
                 "\n|---|---|---|" + "---:|" * n + "---|" + ("---|---|" if c == "E12" else ""))
        for r in subset(rs, c, "attempted"):
            rr = r["rolls"] or [""] * n
            L.append(f"| {r['block']} | {r['position_in_block'] + 1} | {r['code']} | " + " | ".join(map(str, rr)) + f" | {r['expected_prefix']} |" +
                     (f" {r.get('perm_7_12', '—')} | {r.get('perm_6_11', '—')} |" if c == "E12" else ""))
    L.append(f"\n## Cost and tokens\n\n{res['cost']}\n\nTokens: {res['tokens']}\n\n## Checks\n")
    L += [f"- {'PASS' if c['ok'] else 'FAIL'}: {c['name']}" + (f" ({c['detail']})" if c["detail"] is not None else "") for c in res["checks"]]
    return "\n".join(L) + "\n"

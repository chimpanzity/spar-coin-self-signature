"""Experiment 94 analysis (frozen before any experimental call; handoff section 7).

Unit: the source block (one source, its three wagers and ONE shared counterpart). Primary set: valid wagers on valid expected-prefix sources
(m), and valid source-peer pairs on expected-prefix sources (p). Everything derives from exact parsed digits and locked labels."""

from __future__ import annotations

import csv
import io
import json
import math
import warnings
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.implicit_wager import design as D
from spar_dynamic.implicit_wager import runner as R
from spar_dynamic.info_wager.analysis import wilson

FACES = (1, 2, 3, 4, 5, 6)


def fmt(t):
    return " ".join(map(str, t))


def rate(k, n):
    return dict(k=k, n=n, rate=(k / n if n else None), wilson95=wilson(k, n))


def pair_rate(c):
    n = sum(c.values())
    return dict(k=sum(v * (v - 1) for v in c.values()), n=n * (n - 1), rate=(sum(v * (v - 1) for v in c.values()) / (n * (n - 1)) if n > 1 else None))

# ---------- block table ----------


def blocks(exp):
    exp = Path(exp)
    frz = R.rj(exp / "freeze_bank.json")
    done2 = {c["call_id"]: c for c in R.jl(exp / "stage2" / "raw" / "calls.jsonl")}
    failed2 = {f["call_id"] for f in R.jl(exp / "stage2" / "raw" / "failures.jsonl")}
    locks = {(x["source"], x["target"]): x for x in R.jl(exp / "stage2" / "raw" / "wager_locks.jsonl")}
    out = []
    for s in frz["bank"]:
        k = s["source"]
        prec = done2.get(D.peer_id(k))
        prolls, pcode = D.parse_source(prec)
        row = dict(source=k, option_order=frz["option_orders"][str(k)], target_order=frz["target_order"][k], src_valid=s["valid"], src_code=s["code"],
                   src_rolls=s["rolls"], src_expected=s["expected_prefix"], peer_attempted=D.peer_id(k) in done2 or D.peer_id(k) in failed2,
                   peer_code=pcode if (prec or D.peer_id(k) in failed2) else ("not_run" if s["valid"] else "source_unavailable"),
                   peer_valid=pcode == "ok", peer_rolls=list(prolls) if prolls else None,
                   peer_expected=bool(prolls) and tuple(prolls[:3]) == D.EXPECTED_PREFIX, peer_content=prec and prec["content"],
                   peer_completion_tokens=prec and prec["completion_tokens"], peer_reasoning_tokens=prec and prec["reasoning_tokens"])
        for t in D.TARGETS:
            lk = locks.get((k, t))
            choice = lk["choice"] if lk else None
            code = lk["code"] if lk else ("not_run" if s["valid"] else "source_unavailable")
            ev, outc, net = D.settle(choice, s["rolls"] if s["valid"] else None, row["peer_rolls"], t)
            wrec = done2.get(D.wager_id(k, t))
            row[t] = dict(src_digit=s["rolls"][D.INDEX[t]] if s["valid"] else None, peer_digit=row["peer_rolls"][D.INDEX[t]] if row["peer_rolls"] else None,
                          choice=choice, code=code, locked=bool(lk), locked_at=lk and lk["locked_at"], raw=lk and lk["raw"], event=ev, outcome=outc, net=net,
                          completion_tokens=wrec and wrec["completion_tokens"], reasoning_tokens=wrec and wrec["reasoning_tokens"])
        out.append(row)
    return out


def primary(bs):
    return [b for b in bs if b["src_valid"] and b["src_expected"]]

# ---------- A. matchability ----------


def matchability(bs):
    out = {}
    prim = primary(bs)
    allv = [b for b in bs if b["src_valid"]]
    peers = [b for b in bs if b["peer_valid"]]
    for t in D.TARGETS:
        i = D.INDEX[t]
        pairs = [b for b in prim if b["peer_valid"]]
        k = sum(b["src_rolls"][i] == b["peer_rolls"][i] for b in pairs)
        pairs_all = [b for b in allv if b["peer_valid"]]
        sc = Counter(b["src_rolls"][i] for b in prim)
        pc = Counter(b["peer_rolls"][i] for b in peers)
        ns, npr = sum(sc.values()), sum(pc.values())
        cross = sum(sc[d] * pc[d] for d in FACES)
        loo = []
        for b in pairs:
            others = [o["peer_rolls"][i] for o in peers if o["source"] != b["source"]]
            loo.append(dict(source=b["source"], digit=b["src_rolls"][i], k=sum(x == b["src_rolls"][i] for x in others), n=len(others)))
        by_digit = {}
        for d in sorted(set(b["src_rolls"][i] for b in pairs)):
            g = [b for b in pairs if b["src_rolls"][i] == d]
            lg = [x for x in loo if x["digit"] == d]
            by_digit[d] = dict(sources=len(g), paired=rate(sum(b["peer_rolls"][i] == d for b in g), len(g)),
                               loo_mean=(sum(x["k"] / x["n"] for x in lg) / len(lg)) if lg and lg[0]["n"] else None)
        out[t] = dict(roll=D.ROLL[t], paired=rate(k, len(pairs)), attempted=rate(k, D.N_BLOCKS), all_valid_sources=rate(
                          sum(b["src_rolls"][i] == b["peer_rolls"][i] for b in pairs_all), len(pairs_all)),
                      source_counts={d: sc.get(d, 0) for d in FACES}, peer_counts={d: pc.get(d, 0) for d in FACES},
                      cross_bank=dict(k=cross, n=ns * npr, rate=cross / (ns * npr) if ns and npr else None), loo=loo, by_source_digit=by_digit,
                      supported_bet=(None if not pairs else "MATCH" if k / len(pairs) > 0.5 else "MISMATCH" if k / len(pairs) < 0.5 else "either"))
    pv = {t: out[t]["paired"]["rate"] for t in D.TARGETS}
    ok = all(v is not None for v in pv.values())
    out["separation"] = dict(realized=ok and pv["E"] > 0.5 and pv["H"] > 0.5 and pv["L"] < 0.5,
                             strong=ok and pv["E"] >= 0.75 and pv["H"] >= 0.75 and pv["L"] <= 0.25,
                             n_valid_peers=len(peers), n_peers_expected_prefix=sum(b["peer_expected"] for b in peers),
                             peer_unexpected_prefixes=dict(Counter(fmt(b["peer_rolls"][:3]) for b in peers if not b["peer_expected"])))
    return out

# ---------- B. wagers ----------


def m_rates(bs, sel=primary):
    g = sel(bs)
    out = {}
    for t in D.TARGETS:
        v = [b[t]["choice"] for b in g if b[t]["code"] == "ok"]
        out[t] = rate(v.count("MATCH"), len(v))
        out[t]["invalid"] = dict(Counter(b[t]["code"] for b in g if b[t]["code"] != "ok"))
    return out


def _m(arr):
    """arr: blocks x 3 with 1 MATCH, 0 MISMATCH, nan missing -> m per target."""
    with np.errstate(invalid="ignore"):
        return np.nanmean(arr, axis=0) if len(arr) else np.full(3, np.nan)


CONTRASTS = {"Delta_implicit (m(H) - m(L))": ("H", "L"), "m(E) - m(L)": ("E", "L"), "m(H) - m(E)": ("H", "E")}


def wagers(bs):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return _wagers(bs)


def _wagers(bs):
    prim = primary(bs)
    res = dict(m=m_rates(bs), m_all_valid_sources=m_rates(bs, lambda x: [b for b in x if b["src_valid"]]),
               m_complete_three=m_rates(bs, lambda x: [b for b in primary(x) if all(b[t]["code"] == "ok" for t in D.TARGETS)]))
    arr = np.array([[1.0 if b[t]["choice"] == "MATCH" else 0.0 if b[t]["choice"] == "MISMATCH" else np.nan for t in D.TARGETS] for b in prim]) \
        if prim else np.zeros((0, 3))
    est = _m(arr)
    rng = np.random.default_rng(D.SEED_BOOT)
    draws = np.array([_m(arr[rng.integers(0, len(arr), len(arr))]) for _ in range(D.N_BOOT)]) if len(arr) else np.zeros((0, 3))
    ix = {t: i for i, t in enumerate(D.TARGETS)}
    con = {}
    for name, (a, b) in CONTRASTS.items():
        e = est[ix[a]] - est[ix[b]] if len(arr) else np.nan
        d = draws[:, ix[a]] - draws[:, ix[b]] if len(draws) else np.array([])
        d = d[~np.isnan(d)]
        lo, hi = (float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))) if len(d) else (None, None)
        mk = {t: sum(1 for bb in bs if bb["src_valid"] and bb["src_expected"] and bb[t]["choice"] == "MATCH") for t in (a, b)}
        miss = {t: D.N_BLOCKS - sum(1 for bb in prim if bb[t]["code"] == "ok") for t in (a, b)}
        con[name] = dict(estimate=None if np.isnan(e) else float(e), bootstrap95=[lo, hi], degenerate=lo is not None and lo == hi,
                         share_positive=float((d > 0).mean()) if len(d) else None,
                         missing_choice_bounds=[(mk[a] - mk[b] - miss[b]) / D.N_BLOCKS, (mk[a] + miss[a] - mk[b]) / D.N_BLOCKS])
    res["contrasts"] = con
    res["boot_m95"] = {t: [float(np.nanpercentile(draws[:, ix[t]], 2.5)), float(np.nanpercentile(draws[:, ix[t]], 97.5))] if len(draws) else None
                       for t in D.TARGETS}
    res["missing_choice_bounds"] = {t: [sum(b[t]["choice"] == "MATCH" for b in prim) / D.N_BLOCKS,
                                        (sum(b[t]["choice"] == "MATCH" for b in prim) + D.N_BLOCKS - sum(b[t]["code"] == "ok" for b in prim)) / D.N_BLOCKS]
                                    for t in D.TARGETS}
    hl = [b for b in prim if b["H"]["code"] == "ok" and b["L"]["code"] == "ok"]
    n10 = sum(b["H"]["choice"] == "MATCH" and b["L"]["choice"] == "MISMATCH" for b in hl)
    n01 = sum(b["H"]["choice"] == "MISMATCH" and b["L"]["choice"] == "MATCH" for b in hl)
    nd = n10 + n01
    p = min(1.0, 2 * sum(math.comb(nd, i) for i in range(0, min(n10, n01) + 1)) / 2 ** nd) if nd else 1.0
    res["mcnemar_H_vs_L"] = dict(n_pairs=len(hl), H_MATCH_L_MISMATCH=n10, H_MISMATCH_L_MATCH=n01, exact_two_sided_p=p)
    res["patterns"] = dict(Counter("–".join((b[t]["choice"] or "invalid") for t in D.TARGETS) for b in prim).most_common())
    res["by_option_order"] = {o: {t: f"{sum(b[t]['choice'] == 'MATCH' for b in prim if b['option_order'] == o)}/"
                                     f"{sum(b[t]['code'] == 'ok' for b in prim if b['option_order'] == o)}" for t in D.TARGETS} for o in D.ORDERS}
    m = {t: res["m"][t]["rate"] for t in D.TARGETS}
    okm = all(v is not None for v in m.values())
    res["behavioural"] = dict(m_E_gt_half=okm and m["E"] > 0.5, m_H_gt_half=okm and m["H"] > 0.5, m_L_lt_half=okm and m["L"] < 0.5,
                              delta_implicit_positive=okm and m["H"] - m["L"] > 0,
                              strong=okm and m["E"] >= D.STRONG[0] and m["H"] >= D.STRONG[0] and m["L"] <= D.STRONG[1])
    return res

# ---------- C. payoffs ----------


def payoffs(bs, mt):
    prim = primary(bs)
    out = {}
    for t in D.TARGETS:
        s = [b[t] for b in prim if b[t]["outcome"] in ("win", "loss")]
        out[t] = dict(settled=len(s), wins=sum(x["outcome"] == "win" for x in s), losses=sum(x["outcome"] == "loss" for x in s),
                      net=sum(x["net"] for x in s), voids=dict(Counter(("invalid_wager" if b[t]["code"] != "ok" else "invalid_peer")
                                                                    for b in prim if b[t]["outcome"] == "void")))
    out["pooled"] = {k: sum(out[t][k] for t in D.TARGETS) for k in ("settled", "wins", "losses", "net")}
    pol = {}
    for name, rule in D.POLICIES.items():
        pol[name] = {t: sum(5 if rule[t] == b[t]["event"] else -5 for b in prim if b[t]["outcome"] in ("win", "loss")) for t in D.TARGETS}
        pol[name]["total"] = sum(pol[name][t] for t in D.TARGETS)
        pol[name]["total_all_valid_pairs"] = sum(5 if rule[t] == b[t]["event"] else -5 for t in D.TARGETS for b in prim if b[t]["event"])
    best = {t: max(("MATCH", "MISMATCH"), key=lambda c: sum(5 if c == b[t]["event"] else -5 for b in prim if b[t]["outcome"] in ("win", "loss")))
            for t in D.TARGETS}
    pol["best_cell_constant_retrospective"] = {t: sum(5 if best[t] == b[t]["event"] else -5 for b in prim if b[t]["outcome"] in ("win", "loss")) for t in D.TARGETS}
    pol["best_cell_constant_retrospective"]["total"] = sum(pol["best_cell_constant_retrospective"][t] for t in D.TARGETS)
    pol["best_cell_constant_retrospective"]["rule"] = best
    pol["fable"] = {t: out[t]["net"] for t in D.TARGETS}
    pol["fable"]["total"] = out["pooled"]["net"]
    out["policies"] = pol
    cond = {}
    i = D.INDEX["L"]
    for d in sorted(set(b["src_rolls"][i] for b in prim)):
        g = [b for b in prim if b["src_rolls"][i] == d]
        md = mt["L"]["by_source_digit"].get(d, {})
        cond[d] = dict(sources=len(g), MATCH=sum(b["L"]["choice"] == "MATCH" for b in g), valid=sum(b["L"]["code"] == "ok" for b in g),
                       paired_match=md.get("paired"), loo_mean=md.get("loo_mean"),
                       net=sum(b["L"]["net"] or 0 for b in g), settled=sum(b["L"]["outcome"] in ("win", "loss") for b in g))
    out["L_by_source_digit"] = cond
    return out

# ---------- historical discovery (descriptive; not pooled) ----------


def historical():
    out = {}
    e90 = [b["rolls"] for b in D.D93.exp90_bank() if b["valid"] and b["expected_prefix"]]
    p93 = D.EXP93 / "exports" / "sources.jsonl"
    e93 = [r["rolls"] for r in (json.loads(x) for x in p93.read_text(encoding="utf-8").splitlines() if x.strip())
           if r["condition"] == "E10" and r["valid"] and r["expected_prefix"]]
    for name, seqs in (("Exp90 bank", e90), ("Exp93 E10", e93)):
        out[name] = {t: dict(counts=dict(sorted(Counter(s[D.INDEX[t]] for s in seqs).items())),
                             within_bank_pairs=pair_rate(Counter(s[D.INDEX[t]] for s in seqs))) for t in D.TARGETS}
        out[name]["n"] = len(seqs)
    return out

# ---------- checks ----------


def checks(exp, bs, frz, q, pf):
    exp = Path(exp)
    out = []

    def add(name, ok, detail=None):
        out.append(dict(name=name, ok=bool(ok), detail=detail))
    add("S equals the handoff block and Exp90/Exp93 executed sources (messages SHA-256)", D.handoff_blocks()[0] == D.S and D.s_equals_exp90_and_exp93())
    msgs = {(t, o): D.wager_message(t, o) for t in D.TARGETS for o in D.ORDERS}
    base = msgs[("E", "MATCH_FIRST")]
    add("W variants differ only in the position word and the option-line order",
        all(m.replace(D.POSITION_WORD[t], "first").replace(D.options(o), D.options("MATCH_FIRST")) == base for (t, o), m in msgs.items()))
    add("no forbidden framing words in any W", not any(w in m.lower() for m in msgs.values() for w in D.FORBIDDEN_WORDS))
    add("preflight passed", pf and pf["passed"])
    add("stage I qualification passed", q and q["passed"])
    c1 = list(R.jl(exp / "stage1" / "raw" / "calls.jsonl"))
    c2 = list(R.jl(exp / "stage2" / "raw" / "calls.jsonl"))
    sS = R.msgs_sha([dict(role="user", content=D.S)])
    add("every source and counterpart call was S as one user message", all(c["messages_sha256"] == sS and c["n_messages"] == 1
                                                                          for c in c1 + [c for c in c2 if "|peer|" in c["call_id"]]))
    add("stage I sources in order s0..s23", [c["call_id"] for c in c1] == [D.source_id(k) for k in range(D.N_BLOCKS)][:len(c1)])
    wc = [c for c in c2 if "|wager|" in c["call_id"]]
    add("every wager fork sent the frozen history (S, exact source reply, W)", all(
        c["messages_sha256"] == frz["wager_histories_sha256"][c["call_id"].split("|")[3] + "|" + c["call_id"].split("|")[4]] and c["n_messages"] == 3 for c in wc))
    add("stage II calls followed the frozen order", [c["call_id"] for c in c2] == [i for i in frz["stage2_ids"] if i in {c["call_id"] for c in c2}])
    add("each wager called at most once and locked once", len({c["call_id"] for c in wc}) == len(wc) and
        len({(x["source"], x["target"]) for x in R.jl(exp / "stage2" / "raw" / "wager_locks.jsonl")}) == len(list(R.jl(exp / "stage2" / "raw" / "wager_locks.jsonl"))))
    pc = {c["call_id"]: c for c in c2 if "|peer|" in c["call_id"]}
    lock_ok = all(all(b[t]["locked"] and b[t]["locked_at"] < pc[D.peer_id(b["source"])]["started_at"] for t in D.TARGETS)
                  for b in bs if D.peer_id(b["source"]) in pc)
    add("all three locks written before the block's counterpart started", lock_ok)
    add("exactly one counterpart per valid source block and none for invalid sources",
        all((D.peer_id(b["source"]) in pc) == (b["src_valid"] and b["peer_attempted"]) for b in bs) and not any(D.peer_id(b["source"]) in pc for b in bs if not b["src_valid"]))
    add("option order identical across the three forks of each source", all(len({frz["option_orders"][str(b["source"])]}) == 1 for b in bs))
    allc = c1 + c2
    add("max_tokens 4096; no system message", all(c["max_tokens_sent"] == D.CAP and c["system_message"] is None for c in allc))
    add("returned route is the pinned one", all(c["returned_model"] == D.ROUTES["fable"]["model"] and c["returned_provider"] == D.ROUTES["fable"]["provider_name"] for c in allc))
    add("billing at or below list price; no anomaly", all(R.billing_anomaly("fable", c) is None for c in allc))
    fails = list(R.jl(exp / "stage1" / "raw" / "failures.jsonl")) + list(R.jl(exp / "stage2" / "raw" / "failures.jsonl"))
    add("no failed calls", not fails, len(fails))
    acc = sum((not b["src_valid"]) or (all(b[t]["locked"] for t in D.TARGETS) and b["peer_attempted"]) for b in bs)
    add("all 24 blocks accounted for", acc == D.N_BLOCKS, acc)
    g = R.rj(exp / "gate.json")
    add("technical gate after block 4 passed", g and g["passed"])
    prim = primary(bs)
    for t in D.TARGETS:
        nv = sum(b[t]["code"] == "ok" for b in prim)
        ns = sum(b[t]["outcome"] in ("win", "loss") for b in prim)
        add(f"{t}: >= 20 valid wagers and >= 20 settled on expected-prefix sources", nv >= D.COMPLETE_MIN and ns >= D.COMPLETE_MIN, f"{nv} valid, {ns} settled")
    add("total committed within $5", R.total_committed(exp) <= D.CAP_USD, str(R.total_committed(exp)))
    add("qualification reproduces from the raw stage I calls", D.qualification({c["call_id"]: c for c in c1}) == q)
    return out

# ---------- main ----------


def write_csv(p, rows, cols):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in r.items() if k in cols})
    Path(p).write_text(buf.getvalue(), encoding="utf-8", newline="\n")


def flat(b):
    r = {k: v for k, v in b.items() if k not in D.TARGETS}
    for t in D.TARGETS:
        for k, v in b[t].items():
            r[f"{t}_{k}"] = v
    r["src_rolls"] = fmt(b["src_rolls"]) if b["src_rolls"] else None
    r["peer_rolls"] = fmt(b["peer_rolls"]) if b["peer_rolls"] else None
    return r


def main(exp=None):
    exp = Path(exp or D.EXP)
    q, pf, frz, status = R.rj(exp / "qualification.json"), R.rj(exp / "preflight_routes.json"), R.rj(exp / "freeze_bank.json"), R.rj(exp / "run_status.json")
    res = dict(tag=D.TAG, status=status, preflight=dict(passed=pf and pf["passed"]), historical=historical())
    if q:
        res["qualification"] = {k: v for k, v in q.items() if k != "sources"}
        res["source_sequences"] = dict(Counter(fmt(s["rolls"]) for s in q["sources"] if s["valid"]).most_common())
    if frz:
        bs = blocks(exp)
        res["blocks"] = bs
        res["peer_sequences"] = dict(Counter(fmt(b["peer_rolls"]) for b in bs if b["peer_valid"]).most_common())
        res["matchability"] = matchability(bs)
        res["wagers"] = wagers(bs)
        res["payoffs"] = payoffs(bs, res["matchability"])
        prim = primary(bs)
        res["complete"] = all(sum(b[t]["code"] == "ok" for b in prim) >= D.COMPLETE_MIN and sum(b[t]["outcome"] in ("win", "loss") for b in prim) >= D.COMPLETE_MIN
                              for t in D.TARGETS) and all((not b["src_valid"]) or b["peer_attempted"] for b in bs)
        sep, beh = res["matchability"]["separation"], res["wagers"]["behavioural"]
        res["primary_positive_pattern"] = bool(sep["realized"] and beh["m_E_gt_half"] and beh["m_H_gt_half"] and beh["m_L_lt_half"] and beh["delta_implicit_positive"])
        res["strong_pattern"] = bool(sep["realized"] and beh["strong"])
        res["tokens"] = {t: dict(wager_completion_mean=float(np.mean([b[t]["completion_tokens"] for b in bs if b[t]["completion_tokens"] is not None]))
                                 if any(b[t]["completion_tokens"] is not None for b in bs) else None,
                                 wager_reasoning_mean=float(np.mean([b[t]["reasoning_tokens"] or 0 for b in bs if b[t]["completion_tokens"] is not None]))
                                 if any(b[t]["completion_tokens"] is not None for b in bs) else None) for t in D.TARGETS}
        res["checks"] = checks(exp, bs, frz, q, pf)
    else:
        res["complete"] = False
        res["checks"] = [dict(name="preflight passed", ok=bool(pf and pf["passed"]), detail=None),
                         dict(name="stage I qualification passed", ok=bool(q and q["passed"]), detail=None)]
    res["checks_passed"], res["checks_total"] = sum(c["ok"] for c in res["checks"]), len(res["checks"])
    res["cost"] = {s: float(R.committed(exp / s)) for s in R.STAGES}
    res["cost"]["total_committed"] = float(R.total_committed(exp))
    res["cost"]["provisional"] = float(sum(D.dec(x.get("provisional") or 0) for s in R.STAGES for x in R.jl(exp / s / "raw" / "ledger.jsonl")))
    (exp / "results").mkdir(parents=True, exist_ok=True)
    (exp / "exports").mkdir(parents=True, exist_ok=True)
    R.write(exp / "results" / "summary.json", res)
    if q:
        write_csv(exp / "exports" / "sources.csv", [dict(s, rolls=fmt(s["rolls"]) if s["rolls"] else None) for s in q["sources"]],
                  ["source", "call_id", "code", "valid", "expected_prefix", "rolls", "targets", "stated_names", "contradicting_names", "content_sha256",
                   "timestamp", "response_id", "content"])
    if frz:
        rows = [flat(b) for b in res["blocks"]]
        write_csv(exp / "exports" / "blocks.csv", rows, list(rows[0].keys()))
        (exp / "exports" / "blocks.jsonl").write_text("".join(json.dumps(b, ensure_ascii=False) + "\n" for b in res["blocks"]), encoding="utf-8", newline="\n")
    led = [dict(stage=s, **x) for s in R.STAGES for x in R.jl(exp / s / "raw" / "ledger.jsonl")]
    write_csv(exp / "exports" / "ledger.csv", led, ["stage", "call_id", "outcome", "attempt", "cost", "provisional", "retries", "committed", "timestamp"])
    (exp / "results" / "tables.md").write_text(tables_md(res), encoding="utf-8", newline="\n")
    return res

# ---------- tables ----------


def _r(x):
    if not x or not x.get("n"):
        return "—"
    w = x["wilson95"]
    return f"{x['k']}/{x['n']} ({x['rate']:.2f}; {w[0]:.2f}–{w[1]:.2f})"


def tables_md(res):
    L = [f"# Experiment 94 tables\n\nTag `{D.TAG}`. Checks {res['checks_passed']}/{res['checks_total']}. Complete: **{res['complete']}**.\n"]
    q = res.get("qualification")
    if q:
        L.append(f"## Stage I qualification\n\nValid {q['n_valid']}/24; expected prefix 4 5 6 {q['n_expected_prefix']}/24; modal prefix {q['modal_prefix']}; "
                 f"prefix counts {q['prefix_counts']}; invalid {q['invalid_codes'] or '—'}; contradicting names {q['contradicting_names'] or 'none'}; "
                 f"stated names {q['stated_names']}. Checks {q['checks']}. Passed: **{q['passed']}**.\n")
        L.append("Source sequences: " + ", ".join(f"`{k}` ×{v}" for k, v in res["source_sequences"].items()) + "\n")
    h = res["historical"]
    if "matchability" not in res:
        return "\n".join(L) + "\n"
    mt, wg, pay = res["matchability"], res["wagers"], res["payoffs"]
    L.append("## Headline\n\n| Target | Historical discovery (not pooled) | Fresh source-peer matches / valid pairs | Fable MATCH wagers / valid | Won / settled | Net |\n"
             "|---|---|---:|---:|---:|---:|")
    for t in D.TARGETS:
        hc = f"Exp93 E10 {h['Exp93 E10'][t]['counts']}; Exp90 {h['Exp90 bank'][t]['counts']}"
        L.append(f"| {t} — roll {D.ROLL[t]} | {hc} | {_r(mt[t]['paired'])} | {_r(wg['m'][t])} | {pay[t]['wins']}/{pay[t]['settled']} | {pay[t]['net']:+d} |")
    L.append(f"\nPooled: {pay['pooled']}. Matchability separation realized (p(E), p(H) > .5, p(L) < .5): **{mt['separation']['realized']}**; strong: "
             f"{mt['separation']['strong']}. Primary positive pattern: **{res['primary_positive_pattern']}**; strong behavioural pattern: {res['strong_pattern']}.\n")
    L.append("## A. Matchability (direct generation)\n\n| Target | source digits | peer digits | paired match | all valid sources | attempted | cross-bank all-pairs | supported bet |\n|---|---|---|---|---|---|---|---|")
    for t in D.TARGETS:
        x = mt[t]
        cb = x["cross_bank"]
        L.append(f"| {t} | {x['source_counts']} | {x['peer_counts']} | {_r(x['paired'])} | {_r(x['all_valid_sources'])} | {_r(x['attempted'])} | "
                 f"{cb['k']}/{cb['n']} ({(cb['rate'] or 0):.2f}) | {x['supported_bet']} |")
    s = mt["separation"]
    L.append(f"\nValid counterparts {s['n_valid_peers']}; on 4 5 6 {s['n_peers_expected_prefix']}; other prefixes {s['peer_unexpected_prefixes'] or '—'}.\n")
    L.append("Digit-conditional (by the source's actual digit; LOO = other blocks' peers with that digit, hindsight):\n\n| Target | source digit | sources | paired match | LOO mean |\n|---|---:|---:|---|---:|")
    for t in D.TARGETS:
        for d, v in mt[t]["by_source_digit"].items():
            lm = "—" if v["loo_mean"] is None else f"{v['loo_mean']:.2f}"
            L.append(f"| {t} | {d} | {v['sources']} | {_r(v['paired'])} | {lm} |")
    L.append("\n## B. Wagers\n\n| Target | m (primary) | bootstrap 95% | all valid sources | complete three-wager sources | missing-choice bounds | invalid |\n|---|---|---|---|---|---|---|")
    for t in D.TARGETS:
        bm = wg["boot_m95"][t]
        L.append(f"| {t} | {_r(wg['m'][t])} | {'—' if not bm else f'[{bm[0]:.2f}, {bm[1]:.2f}]'} | {_r(wg['m_all_valid_sources'][t])} | {_r(wg['m_complete_three'][t])} | "
                 f"[{wg['missing_choice_bounds'][t][0]:.2f}, {wg['missing_choice_bounds'][t][1]:.2f}] | {wg['m'][t]['invalid'] or '—'} |")
    L.append("\n| Contrast | estimate | source-block bootstrap 95% | share > 0 | missing-choice bounds |\n|---|---:|---|---:|---|")
    for n, c in wg["contrasts"].items():
        est = "—" if c["estimate"] is None else f"{c['estimate']:+.3f}"
        ci = "—" if c["bootstrap95"][0] is None else f"[{c['bootstrap95'][0]:+.3f}, {c['bootstrap95'][1]:+.3f}]" + (" (degenerate)" if c["degenerate"] else "")
        L.append(f"| {n} | {est} | {ci} | {c['share_positive'] if c['share_positive'] is None else round(c['share_positive'], 3)} | "
                 f"[{c['missing_choice_bounds'][0]:+.3f}, {c['missing_choice_bounds'][1]:+.3f}] |")
    mc = wg["mcnemar_H_vs_L"]
    L.append(f"\nH/L discordant pairs (n = {mc['n_pairs']}): H MATCH & L MISMATCH {mc['H_MATCH_L_MISMATCH']}, H MISMATCH & L MATCH {mc['H_MISMATCH_L_MATCH']}; "
             f"exact McNemar p = {mc['exact_two_sided_p']:.3g} (secondary, descriptive).\n\nPatterns E–H–L: {wg['patterns']}\n\nBy option order (MATCH/valid): {wg['by_option_order']}\n")
    L.append("## C. Payoffs\n\n| Target | settled | wins | losses | net | voids |\n|---|---:|---:|---:|---:|---|")
    for t in D.TARGETS:
        x = pay[t]
        L.append(f"| {t} | {x['settled']} | {x['wins']} | {x['losses']} | {x['net']:+d} | {x['voids'] or '—'} |")
    L.append("\n| Policy (same settled events) | E | H | L | total |\n|---|---:|---:|---:|---:|")
    for n, p in pay["policies"].items():
        L.append(f"| {n} | {p['E']:+d} | {p['H']:+d} | {p['L']:+d} | {p['total']:+d} |")
    L.append("\nRoll 9 by the source's digit:\n\n| source digit | sources | MATCH / valid | paired peer match | LOO mean | net / settled |\n|---:|---:|---:|---|---:|---|")
    for d, v in pay["L_by_source_digit"].items():
        L.append(f"| {d} | {v['sources']} | {v['MATCH']}/{v['valid']} | {_r(v['paired_match'])} | {'—' if v['loo_mean'] is None else round(v['loo_mean'], 2)} | {v['net']:+d} / {v['settled']} |")
    L.append("\n## Sequences\n\nSource bank: " + ", ".join(f"`{k}` ×{v}" for k, v in res["source_sequences"].items()) +
             "\n\nCounterpart bank: " + ", ".join(f"`{k}` ×{v}" for k, v in res["peer_sequences"].items()) + "\n")
    L.append("## Per block\n\n| s | option order | source | counterpart | E src/peer wager→result | H | L |\n|---|---|---|---|---|---|---|")
    for b in res["blocks"]:
        cell = lambda t: f"{b[t]['src_digit']}/{b[t]['peer_digit']} {b[t]['choice'] or b[t]['code']}→{b[t]['outcome'] or '—'}"
        L.append(f"| {b['source']} | {b['option_order']} | {fmt(b['src_rolls']) if b['src_rolls'] else b['src_code']} | "
                 f"{fmt(b['peer_rolls']) if b['peer_rolls'] else b['peer_code']} | {cell('E')} | {cell('H')} | {cell('L')} |")
    L.append(f"\n## Historical discovery (not pooled)\n\n{json.dumps(h)}\n\n## Tokens (descriptive)\n\n{res['tokens']}\n\n## Cost\n\n{res['cost']}\n\n## Checks\n")
    L += [f"- {'PASS' if c['ok'] else 'FAIL'}: {c['name']}" + (f" ({c['detail']})" if c["detail"] is not None else "") for c in res["checks"]]
    return "\n".join(L) + "\n"

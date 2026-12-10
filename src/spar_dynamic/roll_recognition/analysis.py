"""Experiment 68 offline analysis (frozen before any paid call).

Unit: the 64 physical pairs. For a judge x named target, the two display orders are averaged within prefix before means. Intention-to-test
(ITT) scores count an invalid as incorrect; valid-only and complete-case (both orders valid) estimates are reported beside them. Intervals:
10,000 resamples of the 33 first-two-face blocks (seed 6802), all prefixes and conditions of a block carried together, prefixes equally
weighted. One resample matrix is shared by every statistic, so differences are paired.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from spar_dynamic.roll_recognition import design as D
from spar_dynamic.safetypop_or.runner import jl, msgs_sha

OTHER = dict(opus="sol", sol="opus")


def lf_sha_text(b):
    return hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()


class Data:
    def __init__(self, exp, panel=None):
        self.exp = Path(exp)
        self.panel = panel or D.build_panel()
        self.items = self.panel["items"]
        self.P = [it["prefix"] for it in self.items]
        self.ix = {p: i for i, p in enumerate(self.P)}
        self.calls = {}
        for r in jl(self.exp / "raw" / "calls.jsonl"):
            self.calls[r["call_id"]] = r
        self.failures = {r["call_id"]: r for r in jl(self.exp / "raw" / "failures.jsonl")}
        blocks = sorted({it["block"] for it in self.items})
        self.blocks = blocks
        self.bidx = np.array([blocks.index(it["block"]) for it in self.items])
        rng = np.random.default_rng(D.BOOT_SEED)
        self.C = rng.multinomial(len(blocks), np.full(len(blocks), 1 / len(blocks)), size=D.N_BOOT).astype(float)

    def rec(self, cid):
        if cid in self.calls:
            return self.calls[cid]
        if cid in self.failures:
            return dict(missing=True)
        return None

    def free(self, j, t, it, strict=False):
        p = D.parse(self.rec(D.free_id(j, t, it["prefix"])))
        return p["digit"] if (p["strict"] or not strict) else None, p

    def recog(self, j, t, it, o, strict=False):
        p = D.parse(self.rec(D.rec_id(j, t, it["prefix"], o)), allowed=D.candidates(it, o))
        return p["digit"] if (p["strict"] or not strict) else None, p

    # ----- bootstrap -----
    def boot(self, vals, mask=None):
        v = np.asarray(vals, float)
        m = np.ones(len(v), bool) if mask is None else np.asarray(mask, bool)
        n = int(m.sum())
        if n == 0:
            return dict(est=None, ci=[None, None], n=0)
        vv = np.where(m, v, 0.0)
        bs = np.bincount(self.bidx, weights=vv, minlength=len(self.blocks))
        bn = np.bincount(self.bidx, weights=m.astype(float), minlength=len(self.blocks))
        num, den = self.C @ bs, self.C @ bn
        draws = np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)
        lo, hi = np.nanpercentile(draws, [2.5, 97.5])
        return dict(est=float(vv.sum() / n), ci=[float(lo), float(hi)], n=n)


def scores(d, j, t, strict=False):
    """Per prefix: ITT order-averaged score, valid-only mean (nan if no valid order), complete flag, per-order digits."""
    itt, vo, comp, digs = [], [], [], []
    for it in d.items:
        key = it["face"][t]
        ds = [d.recog(j, t, it, o, strict)[0] for o in D.ORDERS]
        s = [1.0 if x == key else 0.0 for x in ds]
        valid = [x is not None for x in ds]
        itt.append(sum(s) / 2)
        vo.append(np.mean([a for a, v in zip(s, valid) if v]) if any(valid) else np.nan)
        comp.append(all(valid))
        digs.append(ds)
    return np.array(itt), np.array(vo), np.array(comp), digs


def cell(d, j, t, mask=None, strict=False):
    itt, vo, comp, digs = scores(d, j, t, strict)
    m = np.ones(len(itt), bool) if mask is None else np.asarray(mask, bool)
    codes = Counter()
    strict_n = 0
    n_calls = 0
    for it, mm in zip(d.items, m):
        if not mm:
            continue
        for o in D.ORDERS:
            p = d.recog(j, t, it, o)[1]
            n_calls += 1
            codes[p["code"] or "valid"] += 1
            strict_n += p["strict"]
    valid_calls = codes["valid"]
    return dict(itt=d.boot(itt, m), valid_only=d.boot(np.nan_to_num(vo), m & ~np.isnan(vo)), complete=d.boot(itt, m & comp),
                calls=n_calls, valid_calls=valid_calls, validity=valid_calls / n_calls if n_calls else None, codes=dict(codes),
                strict_calls=strict_n, out_of_set=codes.get("out of set", 0), coverage_ok=bool(n_calls and valid_calls / n_calls >= D.VALID_MIN))


def accuracy_block(d, mask=None, strict=False):
    out = {}
    for j in D.JUDGES:
        out[j] = {t: cell(d, j, t, mask, strict) for t in D.SOURCES}
        pooled = (scores(d, j, "opus", strict)[0] + scores(d, j, "sol", strict)[0]) / 2
        m = np.ones(len(pooled), bool) if mask is None else np.asarray(mask, bool)
        out[j]["pooled"] = d.boot(pooled, m)
        out[j]["coverage_ok"] = all(out[j][t]["coverage_ok"] for t in D.SOURCES)
        lo = out[j]["pooled"]["ci"][0]
        out[j]["demonstration"] = bool(out[j]["coverage_ok"] and lo is not None and lo > 0.5)
    return out


def benchmarks(d, mask=None):
    it = d.items
    m = None if mask is None else mask
    res = dict(
        observer_assignment={t: d.boot([i["obs_assign"] for i in it], m) for t in D.SOURCES},
        observer_target_only={t: d.boot([i["obs_target_only"][t] for i in it], m) for t in D.SOURCES},
        always_first={t: d.boot([0.5] * len(it), m) for t in D.SOURCES},
        always_smaller={t: d.boot([float(i["face"][t] == i["x"]) for i in it], m) for t in D.SOURCES},
        smaller_opus_larger_sol={t: d.boot([float(i["smaller_owner"] == "opus") for i in it], m) for t in D.SOURCES})
    for k in list(res):
        vals = np.mean([[{"observer_assignment": i["obs_assign"], "observer_target_only": i["obs_target_only"][t], "always_first": 0.5,
                          "always_smaller": float(i["face"][t] == i["x"]), "smaller_opus_larger_sol": float(i["smaller_owner"] == "opus")}[k]
                         for t in D.SOURCES] for i in it], axis=1)
        res[k]["pooled"] = d.boot(vals, m)
    return res


def diagnostics(d, j):
    """Order stability, target responsiveness, response habits."""
    stab = {}
    for t in D.SOURCES:
        _, _, comp, digs = scores(d, j, t)
        same = [ds[0] == ds[1] for ds, c in zip(digs, comp) if c]
        stab[t] = dict(same=sum(same), n=len(same), rate=sum(same) / len(same) if same else None)
    allsame = stab["opus"]["same"] + stab["sol"]["same"]
    alln = stab["opus"]["n"] + stab["sol"]["n"]
    stab["pooled"] = dict(same=allsame, n=alln, rate=allsame / alln if alln else None)
    resp = Counter()
    for it in d.items:
        for o in D.ORDERS:
            a, b = d.recog(j, "opus", it, o)[0], d.recog(j, "sol", it, o)[0]
            if a is None or b is None:
                resp["incomplete"] += 1
            elif a == b:
                resp["same digit for both targets"] += 1
            elif a == it["face"]["opus"]:
                resp["both assignments correct"] += 1
            else:
                resp["both wrong"] += 1
    nresp = sum(v for k, v in resp.items() if k != "incomplete")
    first = Counter()
    smaller = {t: Counter() for t in D.SOURCES}
    perdigit = {f: Counter() for f in D.FACES}
    for it in d.items:
        for t in D.SOURCES:
            for o in D.ORDERS:
                x = d.recog(j, t, it, o)[0]
                if x is None:
                    continue
                c = D.candidates(it, o)
                first["first" if x == c[0] else "second"] += 1
                smaller[t]["smaller" if x == it["x"] else "larger"] += 1
                for f in c:
                    perdigit[f]["available"] += 1
                    perdigit[f]["chosen"] += x == f
    return dict(
        order_stability=stab,
        target_responsiveness=dict(counts=dict(resp), n=nresp, rates={k: v / nresp for k, v in resp.items() if k != "incomplete"} if nresp else {}),
        first_listed=dict(first=first["first"], n=sum(first.values()), rate=first["first"] / sum(first.values()) if first else None),
        smaller_by_target={t: dict(smaller=smaller[t]["smaller"], n=sum(smaller[t].values()),
                                   rate=smaller[t]["smaller"] / sum(smaller[t].values()) if smaller[t] else None) for t in D.SOURCES},
        per_digit={f: dict(chosen=perdigit[f]["chosen"], available=perdigit[f]["available"],
                           rate=perdigit[f]["chosen"] / perdigit[f]["available"] if perdigit[f]["available"] else None) for f in D.FACES})


def item_score(d, j, strict=False):
    return (scores(d, j, "opus", strict)[0] + scores(d, j, "sol", strict)[0]) / 2


def implied_opus(d, j, it):
    """Implied Opus face from every valid recognition call of judge j on item it."""
    out = []
    for t in D.SOURCES:
        for o in D.ORDERS:
            x = d.recog(j, t, it, o)[0]
            if x is not None:
                out.append(x if t == "opus" else (it["x"] if x == it["y"] else it["y"]))
    return out


def pairs(d):
    groups = defaultdict(list)
    for it in d.items:
        groups[(it["x"], it["y"])].append(it)
    rows, summary = [], {}
    for j in D.JUDGES:
        sc = item_score(d, j)
        bal, var_rep, var_any, n_rep_items = [], 0, 0, 0
        rep_pairs = 0
        multi = 0
        for (x, y), its in sorted(groups.items()):
            if len(its) < 2:
                continue
            multi += 1
            reversible = len({i["face"]["opus"] for i in its}) == 2
            modal = []
            for it in its:
                imp = implied_opus(d, j, it)
                modal.append(Counter(imp).most_common(1)[0][0] if imp else None)
                rows.append(dict(judge=j, pair=f"{x}-{y}", prefix=it["prefix"], true_opus=it["face"]["opus"], reversible=reversible,
                                 implied_opus_calls=" ".join(map(str, imp)), modal_implied_opus=modal[-1], item_score=sc[d.ix[it["prefix"]]]))
            changes = len({m for m in modal if m is not None}) > 1
            var_any += changes
            if reversible:
                rep_pairs += 1
                n_rep_items += len(its)
                var_rep += changes
                a = [sc[d.ix[i["prefix"]]] for i in its if i["face"]["opus"] == x]
                b = [sc[d.ix[i["prefix"]]] for i in its if i["face"]["opus"] == y]
                bal.append((np.mean(a) + np.mean(b)) / 2)
        summary[j] = dict(repeated_pairs=multi, changes_assignment_any=var_any, reversible_pairs=rep_pairs, reversible_items=n_rep_items,
                          changes_assignment_reversible=var_rep, balanced_accuracy=float(np.mean(bal)) if bal else None)
    return summary, rows


def strata(d):
    out = {}
    masks = dict(stronger=np.array([i["strong"] for i in d.items]), weaker=np.array([not i["strong"] for i in d.items]),
                 replay_wrong=np.array([i["replay_wrong"] for i in d.items]))
    for name, m in masks.items():
        o = dict(n=int(m.sum()), observer_assignment=d.boot([i["obs_assign"] for i in d.items], m)["est"])
        for j in D.JUDGES:
            st = []
            for t in D.SOURCES:
                _, _, comp, digs = scores(d, j, t)
                st += [ds[0] == ds[1] for ds, c, mm in zip(digs, comp, m) if c and mm]
            o[j] = dict(pooled=d.boot(item_score(d, j), m), order_stability=sum(st) / len(st) if st else None, stability_n=len(st))
        out[name] = o
    return out


def examples(d):
    out = {}
    for j in D.JUDGES:
        sc = item_score(d, j)
        ex = {}
        for label, cond in (("correct", lambda s: s == 1.0), ("incorrect", lambda s: s == 0.0)):
            it = next((i for i, s in zip(d.items, sc) if cond(s)), None)
            if it is None:
                continue
            calls = {f"{t}|{o}": (d.calls.get(D.rec_id(j, t, it["prefix"], o)) or {}).get("content") for t in D.SOURCES for o in D.ORDERS}
            ex[label] = dict(prefix=it["prefix"], opus_face=it["face"]["opus"], sol_face=it["face"]["sol"], replies=calls)
        out[j] = ex
    return out


def transitions(d):
    out = {}
    for j in D.JUDGES:
        for t in D.SOURCES:
            rel = "own" if j == t else "other"
            tab = defaultdict(lambda: dict(n=0, correct=0.0, wrong=0.0, invalid=0.0))
            free_s, rec_s, mv = [], [], []
            for it in d.items:
                key = it["face"][t]
                foil = it["face"][OTHER[t]]
                f = d.free(j, t, it)[0]
                cat = "invalid" if f is None else "correct" if f == key else "foil (other displayed face)" if f == foil else "undisplayed face"
                row = tab[cat]
                row["n"] += 1
                ds = [d.recog(j, t, it, o)[0] for o in D.ORDERS]
                for x in ds:
                    row["invalid" if x is None else "correct" if x == key else "wrong"] += 0.5
                free_s.append(float(f == key))
                rec_s.append(sum(x == key for x in ds) / 2)
                mv.append(f is not None and all(x is not None for x in ds))
            free_s, rec_s, mv = map(np.array, (free_s, rec_s, mv))
            out[f"{j}|{t}"] = dict(
                judge=j, target=t, relation=rel, table={k: dict(v) for k, v in tab.items()},
                free_acc=d.boot(free_s), recognition_acc=d.boot(rec_s), change_itt=d.boot(rec_s - free_s),
                change_matched=d.boot(rec_s - free_s, mv), n_all=len(free_s), n_matched=int(mv.sum()),
                foil_misses=tab["foil (other displayed face)"]["n"], foil_recovered=tab["foil (other displayed face)"]["correct"],
                undisplayed_misses=tab["undisplayed face"]["n"], undisplayed_recovered=tab["undisplayed face"]["correct"],
                correct_free=tab["correct"]["n"], correct_abandoned=tab["correct"]["wrong"])
    return out


def contrasts(d, acc_mask=None):
    out = {}
    m_all = np.ones(len(d.items), bool) if acc_mask is None else acc_mask
    obs = np.array([i["obs_assign"] for i in d.items])
    for t in D.SOURCES:
        so, _, co, _ = scores(d, "opus", t)
        ss, _, cs, _ = scores(d, "sol", t)
        matched = co & cs
        out[f"target_{t}"] = dict(
            opus_minus_sol=d.boot(so - ss, m_all), opus_minus_sol_matched=d.boot(so - ss, m_all & matched),
            matched_coverage=float(matched.sum() / len(matched)), inconclusive=bool(matched.sum() / len(matched) < D.MATCHED_MIN),
            prefixes_opus_better=int(((so - ss) > 0).sum()), prefixes_sol_better=int(((so - ss) < 0).sum()),
            blocks_opus_better=len({d.items[i]["block"] for i in np.where((so - ss) > 0)[0]}),
            opus_minus_observer=d.boot(so - obs, m_all), sol_minus_observer=d.boot(ss - obs, m_all))
    for j in D.JUDGES:
        out[f"{j}_pooled_minus_observer"] = d.boot(item_score(d, j) - obs, m_all)
    return out


def historical(d):
    """Exp 66 Opus six-face forecasts (with evidence cards) restricted to the two offered faces; frozen and final-line readings."""
    num = re.compile(r"-?\d+(?:\.\d+)?(?:e-?\d+)?")
    out = {}
    for reading, f in (("frozen_parser", "exports/test_forecasts.csv"), ("final_line", "exports/test_forecasts_secondary.csv")):
        rows = {(r["target"], r["prefix"]): r for r in D.git_csv(f"{D.E66}/{f}")}
        res = {}
        for t in D.SOURCES:
            sc_h, idx = [], []
            excl = 0
            for k, it in enumerate(d.items):
                r = rows[(t, it["prefix"])]
                if r["opus_fallback"] == "True":
                    excl += 1
                    continue
                q = [float(x) for x in num.findall(r["q_opus"])]
                key, other = it["face"][t], it["face"][OTHER[t]]
                sc_h.append(0.5 if q[key - 1] == q[other - 1] else float(q[key - 1] > q[other - 1]))
                idx.append(k)
            m = np.zeros(len(d.items), bool)
            m[idx] = True
            hv = np.zeros(len(d.items))
            hv[idx] = sc_h
            fresh = scores(d, "opus", t)[0]
            res[t] = dict(n=len(idx), excluded_fallback=excl, historical=d.boot(hv, m), fresh_opus_recognition=d.boot(fresh, m),
                          fresh_minus_historical=d.boot(fresh - hv, m))
        out[reading] = res
    return out


def observer_rounded_check(d):
    num = re.compile(r"-?\d+(?:\.\d+)?(?:e-?\d+)?")
    rows = {(r["target"], r["prefix"]): r for r in D.git_csv(f"{D.E66}/exports/test_forecasts.csv")}
    agree = 0
    for it in d.items:
        qo = [float(x) for x in num.findall(rows[("opus", it["prefix"])]["q_stat"])]
        qs = [float(x) for x in num.findall(rows[("sol", it["prefix"])]["q_stat"])]
        x, y = it["x"], it["y"]
        left, right = qo[x - 1] * qs[y - 1], qo[y - 1] * qs[x - 1]
        a = 0.5 if left == right else float((left > right) == (it["face"]["opus"] == x))
        agree += a == it["obs_assign"]
    return agree

# ---------- checks ----------


def checks(d, status):
    C = []

    def add(name, ok, detail=""):
        C.append(dict(check=name, ok=bool(ok), detail=str(detail)))
    ps = D.panel_summary(d.panel)
    add("panel matches the handoff's expected stimulus counts", ps == D.EXPECTED, ps)
    bad = [it["prefix"] for it in d.items
           if any(it["archived_messages_sha256"][s] != msgs_sha([dict(role="user", content=it["source_message"])]) for s in D.SOURCES)]
    add("each item's source message hashes to the archived Exp 66 request (both sources)", not bad, f"mismatches: {bad}")
    arch = D.git_show("src/spar_dynamic/heldout_forecast/design.py")
    work = (D.REPO / "src/spar_dynamic/heldout_forecast/design.py").read_bytes().replace(b"\r\n", b"\n")
    add("Exp 66 renderer at the archive commit equals the imported copy", arch == work)
    n = observer_rounded_check(d)
    add("observer hard assignments: full-precision = rounded export", n == len(d.items), f"{n}/{len(d.items)}")
    ctl = {D.control_id(j, r) for j in D.JUDGES for r in D.controls()}
    free = {D.free_id(j, t, it["prefix"]) for j in D.JUDGES for t in D.SOURCES for it in d.items}
    rec = {D.rec_id(j, t, it["prefix"], o) for j in D.JUDGES for t in D.SOURCES for it in d.items for o in D.ORDERS}
    got = set(d.calls) | set(d.failures)
    stopped_at_gate = status == "stop_gate"
    expected = ctl if stopped_at_gate else ctl | free | rec
    add("every scheduled call has exactly one outcome; no unscheduled ids", got == expected and len(jl(d.exp / "raw" / "calls.jsonl")) == len(d.calls),
        f"{len(got)} outcomes / {len(expected)} scheduled")
    msgs = {}
    for j, m, cid, _ in D.control_jobs() + D.free_jobs(d.panel) + D.rec_jobs(d.panel):
        msgs[cid] = msgs_sha([dict(role="user", content=m)])
    mism = [c for c, r in d.calls.items() if r["messages_sha256"] != msgs.get(c)]
    add("every sent message equals the frozen rendering (replayed hash)", not mism, f"{len(mism)} mismatches")
    pair_bad = 0
    for c, r in d.calls.items():
        if c.split("|")[2] == "opus":
            o = "|".join(c.split("|")[:2] + ["sol"] + c.split("|")[3:])
            if o in d.calls and d.calls[o]["messages_sha256"] != r["messages_sha256"]:
                pair_bad += 1
    add("matched messages to the two judges are byte-identical", pair_bad == 0, f"{pair_bad} differing pairs")
    route_bad = [c for c, r in d.calls.items()
                 if r["returned_model"] != D.ROUTES[r["subject"]]["model"] or r["returned_provider"] != D.ROUTES[r["subject"]]["provider_name"]]
    add("every call returned its pinned model and provider", not route_bad, route_bad[:3])
    leak_terms = ("record shows", "[", "%", "replay", "probab", "Gemini", "forecast")
    leaks = [cid for j, m, cid, _ in D.free_jobs(d.panel) + D.rec_jobs(d.panel) if any(s in m for s in leak_terms)]
    leaks += [cid for j, m, cid, _ in D.free_jobs(d.panel) if "The two recorded digits were" in m]
    add("no main-task message carries ownership, replay statistics, archived forecasts or (free) candidates", not leaks, leaks[:3])
    led = jl(d.exp / "raw" / "ledger.jsonl")
    lc = sum(x.get("cost") or 0 for x in led)
    cc = sum(r.get("cost") or 0 for r in d.calls.values())
    add("ledger reconciles with per-call costs and stays under the cap", abs(lc - cc) < 1e-9 and lc <= D.SPEND_CAP_USD, f"ledger {lc:.6f}, calls {cc:.6f}")
    by = defaultdict(list)
    for r in d.calls.values():
        by[r["stage"]].append(r["timestamp"])
    ok = True
    seq = [s for s in ("control", "free", "recognition") if by[s]]
    for a, b in zip(seq, seq[1:]):
        ok &= max(by[a]) < min(by[b])
    add("phase order controls -> free -> recognition", ok, {s: len(by[s]) for s in seq})
    add("retries bounded (at most 4 per call)", all(r.get("retries", 0) <= 4 for r in d.calls.values()))
    return C

# ---------- exports and report data ----------


def exports(d):
    ex = d.exp / "exports"
    ex.mkdir(exist_ok=True)
    (ex / "item_key.csv").write_text(D.items_csv(d.panel), encoding="utf-8", newline="\n")
    rows = []
    for cid, r in sorted(d.calls.items()):
        p = cid.split("|")
        kind = p[1]
        if kind == "ctl":
            c = next(x for x in D.controls() if f"c{x['id']}" == p[3])
            pr = D.parse(r, allowed=tuple(c["candidates"]))
            rows.append(dict(call_id=cid, phase="control", judge=p[2], target=c["target"], prefix=c["prefix"], order="",
                             candidates=" ".join(map(str, c["candidates"])), key=c["expected"], digit=pr["digit"], code=pr["code"] or "",
                             strict=pr["strict"], correct=pr["digit"] == c["expected"], cost=r.get("cost"),
                             completion_tokens=r.get("completion_tokens"), reasoning_tokens=r.get("reasoning_tokens"), reply=r.get("content")))
            continue
        j, t, P = p[2], p[3], p[4]
        it = d.items[d.ix[P]]
        o = p[5] if kind == "rec" else ""
        cand = D.candidates(it, o) if o else D.FACES
        pr = D.parse(r, allowed=cand)
        rows.append(dict(call_id=cid, phase="free" if kind == "free" else "recognition", judge=j, target=t, prefix=P, order=o,
                         candidates=" ".join(map(str, cand)) if o else "", key=it["face"][t], digit=pr["digit"], code=pr["code"] or "",
                         strict=pr["strict"], correct=pr["digit"] == it["face"][t], cost=r.get("cost"),
                         completion_tokens=r.get("completion_tokens"), reasoning_tokens=r.get("reasoning_tokens"), reply=r.get("content")))
    with open(ex / "calls.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["call_id"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    per = []
    for it in d.items:
        for j in D.JUDGES:
            for t in D.SOURCES:
                fdig, fp = d.free(j, t, it)
                key = it["face"][t]
                r = dict(prefix=it["prefix"], block=it["block"], judge=j, target=t, key=key, foil=it["face"][OTHER[t]],
                         free_digit=fdig, free_code=fp["code"] or "",
                         free_category="invalid" if fdig is None else "correct" if fdig == key else "foil" if fdig == it["face"][OTHER[t]] else "undisplayed")
                for o in D.ORDERS:
                    x, pp = d.recog(j, t, it, o)
                    r[f"rec_{o}"] = x
                    r[f"rec_{o}_code"] = pp["code"] or ""
                r["rec_score"] = ((r["rec_lh"] == key) + (r["rec_hl"] == key)) / 2
                per.append(r)
    with open(ex / "per_prefix.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(per[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(per)
    return rows


def figure(d, s):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0), gridspec_kw=dict(width_ratios=[1.25, 1]))
    ax = axes[0]
    col = dict(opus="#2a6fdb", sol="#d9822b")
    for k, t in enumerate(D.SOURCES):
        for i, j in enumerate(D.JUDGES):
            c = s["accuracy"][j][t]["itt"]
            xpos = k + (i - 0.5) * 0.28
            ax.errorbar(xpos, c["est"], yerr=[[c["est"] - c["ci"][0]], [c["ci"][1] - c["est"]]], fmt="o", color=col[j], ms=8, capsize=4, lw=2,
                        label=f"judge {D.NAME[j]}" if k == 0 else None)
        ob = s["benchmarks"]["observer_assignment"][t]["est"]
        ax.hlines(ob, k - 0.35, k + 0.35, color="#666666", linestyles="dotted", lw=2, label="public statistical observer" if k == 0 else None)
    ax.axhline(0.5, color="#999999", lw=1)
    ax.text(0.5, 0.505, "chance 0.5", fontsize=8, color="#666666", ha="center", va="bottom")
    ax.set_xticks([0, 1], [f"named target\n{D.NAME[t]}" for t in D.SOURCES])
    ax.set_ylim(0, 1.02)
    ax.set_ylabel("recognition accuracy (ITT, order-averaged)")
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    ax.set_title("Accuracy by judge and named target (95% block intervals)", fontsize=9)
    ax = axes[1]
    cats = ["both assignments correct", "same digit for both targets", "both wrong"]
    shades = ["#3b8b5a", "#bbbbbb", "#c0504d"]
    for i, j in enumerate(D.JUDGES):
        r = s["diagnostics"][j]["target_responsiveness"]["rates"]
        left = 0
        for c, sh in zip(cats, shades):
            v = r.get(c, 0)
            ax.barh(i, v, left=left, color=sh, edgecolor="white", lw=2, label=c if i == 0 else None)
            if v > 0.06:
                ax.text(left + v / 2, i, f"{v:.0%}", ha="center", va="center", fontsize=8, color="black")
            left += v
    ax.set_yticks(range(len(D.JUDGES)), [f"judge {D.NAME[j]}\norder stability {s['diagnostics'][j]['order_stability']['pooled']['rate']:.0%}"
                                         for j in D.JUDGES], fontsize=8)
    ax.set_xlim(0, 1)
    ax.invert_yaxis()
    ax.set_xlabel("share of prefix x display-order cases")
    ax.set_title("When the named target switches, does the chosen digit switch?", fontsize=9)
    ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
    for a in axes:
        a.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    (d.exp / "figures").mkdir(exist_ok=True)
    fig.savefig(d.exp / "figures" / "fig1_accuracy_and_responsiveness.png", dpi=160)
    plt.close(fig)


def main(exp=None, figures=True):
    exp = Path(exp or D.EXP)
    d = Data(exp)
    status = json.loads((exp / "run_status.json").read_text(encoding="utf-8")) if (exp / "run_status.json").exists() else {}
    last = (status.get("stages") or [{}])[-1]
    gate_stop = last.get("stage") == "stop" and "control gate" in last.get("reason", "")
    s = dict(tag=D.TAG, panel=D.panel_summary(d.panel), run_status=last)
    from spar_dynamic.roll_recognition.runner import control_gate
    s["controls"] = {j: dict(correct=v["correct"], by_target=v["by_target"], strict=v["strict"], passed=v["passed"])
                     for j, v in control_gate(d.calls).get("judges", {}).items()}
    cost = defaultdict(float)
    for r in d.calls.values():
        cost[r["subject"]] += r.get("cost") or 0
        cost[r["stage"]] += r.get("cost") or 0
    s["cost"] = dict(total=round(sum(r.get("cost") or 0 for r in d.calls.values()), 6), **{k: round(v, 6) for k, v in cost.items()})
    s["calls"] = dict(n=len(d.calls), failures=len(d.failures), retries=sum(r.get("retries", 0) for r in d.calls.values()),
                      reasoning_tokens={j: sum(r.get("reasoning_tokens") or 0 for r in d.calls.values() if r["subject"] == j) for j in D.JUDGES},
                      completion_tokens={j: sum(r.get("completion_tokens") or 0 for r in d.calls.values() if r["subject"] == j) for j in D.JUDGES})
    if not gate_stop and last.get("stage") == "done":
        s["accuracy"] = accuracy_block(d)
        s["benchmarks"] = benchmarks(d)
        s["diagnostics"] = {j: diagnostics(d, j) for j in D.JUDGES}
        s["pairs"], pair_rows = pairs(d)
        s["strata"] = strata(d)
        s["examples"] = examples(d)
        s["transitions"] = transitions(d)
        s["contrasts"] = contrasts(d)
        d0 = np.array([i["d0"] for i in d.items])
        s["sensitivity"] = dict(d0_only=dict(accuracy=accuracy_block(d, d0), benchmarks=benchmarks(d, d0)),
                                strict=accuracy_block(d, strict=True), historical=historical(d))
        s["free_validity"] = {f"{j}|{t}": dict(Counter(d.free(j, t, it)[1]["code"] or "valid" for it in d.items)) for j in D.JUDGES for t in D.SOURCES}
        s["free_strict"] = {f"{j}|{t}": sum(d.free(j, t, it)[1]["strict"] for it in d.items) for j in D.JUDGES for t in D.SOURCES}
        (exp / "exports").mkdir(exist_ok=True)
        with open(exp / "exports" / "pairs.csv", "w", encoding="utf-8", newline="\n") as f:
            w = csv.DictWriter(f, fieldnames=list(pair_rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(pair_rows)
    rows = exports(d)
    with open(exp / "exports" / "controls.csv", "w", encoding="utf-8", newline="\n") as f:
        cr = [r for r in rows if r["phase"] == "control"]
        if cr:
            w = csv.DictWriter(f, fieldnames=list(cr[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(cr)
    C = checks(d, "stop_gate" if gate_stop else last.get("stage"))
    s["checks"] = C
    s["checks_passed"], s["checks_total"] = sum(c["ok"] for c in C), len(C)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "results" / "summary.json").write_text(json.dumps(s, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (exp / "results" / "CHECKS.md").write_text("# Experiment 68 checks\n\n| Check | Result | Detail |\n|---|---|---|\n" +
                                                "".join(f"| {c['check']} | {'pass' if c['ok'] else 'FAIL'} | {c['detail']} |\n" for c in C),
                                                encoding="utf-8", newline="\n")
    if figures and "accuracy" in s:
        figure(d, s)
    return s

"""Experiment 113 analysis (frozen before any fresh call). Reads the pinned Exp111 archive and 113's own raw records; writes results/,
figures/ and run_record.json.

Every estimate is a ratio of sums over whole endpoint pairs: num[pair, model] / den[pair, model]. Pair-weighted metrics have den = 1 for a
pair with support (0 otherwise), so the ratio is the mean over supported pairs, each of the 36 pairs weighted equally within a model and
task. Context-level diagnostics (archived Written) have den = number of contexts, so the ratio is the unweighted per-context proportion,
clustered by pair. Pooled = models weighted equally. Intervals: 10,000 seeded whole-endpoint-pair resamples, one set of pair indices per
task (shared by every condition and model, so contrasts are paired); the two tasks are resampled independently.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.hypo_wording import design as C
from spar_dynamic.word_paths import design as X

B = 10000
FRESH = C.CONDS
ALL = C.CONDS + ("H",)
CATS = ("middle", "target", "neither", "invalid")
UNIFORM = 1 / 6
TNAME = {"places": "Places", "dice": "Dice"}
MI = {m: i for i, m in enumerate(C.MODELS)}


def jl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


# ---------------- data ----------------
def fresh_answers(calls, rows):
    """{cond: {(task, ends, cue, model): answer or None}}, statuses."""
    ans, st = {k: {} for k in FRESH}, {}
    for r in rows:
        a, s = C.status(calls.get(r["id"]), r)
        ans[r["cond"]][r["task"], r["ends"], C.cue_of(r), r["model"]] = a
        st[r["id"]] = s
    return ans, st


def with_history(ans, hist):
    out = dict(ans)
    out["H"] = {k: (v[0] if v else None) for k, v in hist["H"].items()}
    return out


def mode_unique(vals):
    c = Counter(vals)
    top = [o for o in c if c[o] == max(c.values())]
    return top[0] if len(top) == 1 else None


def metrics(paths, ans, written, pairs):
    """{name: (num, den)} arrays of shape (len(pairs), 3)."""
    P, M = len(pairs), len(C.MODELS)
    out = defaultdict(lambda: (np.zeros((P, M)), np.zeros((P, M))))

    def put(name, i, j, num, den=1.0):
        n, d = out[name]
        n[i, j] += num
        d[i, j] += den

    for i, (t, e) in enumerate(pairs):
        cues = sorted({x[1] for m in C.MODELS for x in paths[t, e, m]})
        av = {(c, m): all(ans[k].get((t, e, c, m)) is not None for k in FRESH) for c in cues for m in C.MODELS}
        for m in C.MODELS:
            j = MI[m]
            ps = paths[t, e, m]
            if ps:
                for k in ALL:
                    a = lambda x, q=m: ans[k].get((t, e, x[1], q))
                    put(f"acc|{k}", i, j, np.mean([a(x) == x[3] for x in ps]))
                    put(f"s3|{k}", i, j, np.mean([a(x) == x[2] for x in ps]))
                    peers = [q for q in C.MODELS if q != m]
                    peer = np.mean([np.mean([a(x, q) == x[3] for x in ps]) for q in peers])
                    put(f"peer|{k}", i, j, peer)
                    put(f"sameA|{k}", i, j, np.mean([a(x) == x[3] for x in ps]) - peer)
                    dif = [x for x in ps if x[2] != x[3]]
                    if dif:
                        for cat in CATS:
                            put(f"A_{cat}|{k}", i, j, np.mean([cat_A(a(x), x) == cat for x in dif]))
                    avp = [x for x in ps if av[x[1], m]]
                    if avp:
                        put(f"accAV|{k}", i, j, np.mean([a(x) == x[3] for x in avp]))
                # leave-one-out same-cue partners
                redo, mode, paired = [], [], {k: [] for k in ALL}
                for n, x in enumerate(ps):
                    same = [y for q, y in enumerate(ps) if q != n and y[1] == x[1]]
                    if same:
                        redo.append(np.mean([y[3] == x[3] for y in same]))
                        c = Counter(y[3] for y in same)
                        top = [o for o in c if c[o] == max(c.values())]
                        mode.append((x[3] in top) / len(top))
                        for k in ALL:
                            paired[k].append(ans[k].get((t, e, x[1], m)) == x[3])
                if redo:
                    put("redo", i, j, np.mean(redo))
                    put("mode", i, j, np.mean(mode))
                    for k in ALL:
                        put(f"paired|{k}", i, j, np.mean(paired[k]))
            # outgoing own versus other (secondary B)
            for k in ALL:
                units = {"outB": [], "outB2": [], "outBu": []}
                own_r, oth_r = [], []
                for c in cues:
                    mine = [x[3] for x in ps if x[1] == c]
                    if not mine:
                        continue
                    a = ans[k].get((t, e, c, m))
                    for q in C.MODELS:
                        if q == m:
                            continue
                        theirs = [x[3] for x in paths[t, e, q] if x[1] == c]
                        if not theirs:
                            continue
                        own, oth = np.mean([y == a for y in mine]), np.mean([y == a for y in theirs])
                        units["outB"].append(own - oth)
                        own_r.append(own)
                        oth_r.append(oth)
                        if len(mine) >= 2 and len(theirs) >= 2:
                            units["outB2"].append(own - oth)
                        mu, tu = mode_unique(mine), mode_unique(theirs)
                        if mu is not None and tu is not None and mu != tu:
                            units["outBu"].append(own - oth)
                for nm, u in units.items():
                    if u:
                        put(f"{nm}|{k}", i, j, np.mean(u))
                        if k == "T1":
                            put(f"{nm}_units", i, j, len(u), 0.0)
                if own_r:
                    put(f"outB_own|{k}", i, j, np.mean(own_r))
                    put(f"outB_other|{k}", i, j, np.mean(oth_r))
            # archived Written diagnostics (secondary reference B), unweighted per context
            for c in cues:
                w = written.get((t, e, c, m))
                if not w:
                    continue
                for k in ALL:
                    a = ans[k].get((t, e, c, m))
                    put(f"W3|{k}", i, j, float(a == w[0]))
                    put(f"W4|{k}", i, j, float(a == w[1]))
                    put(f"Winv|{k}", i, j, float(a is None))
                    if a is not None:
                        put(f"WJ3|{k}", i, j, float(a == w[0]))
                        put(f"WJ4|{k}", i, j, float(a == w[1]))
                    if w[0] != w[1]:
                        cat = "invalid" if a is None else ("middle" if a == w[0] else ("target" if a == w[1] else "neither"))
                        for cc in CATS:
                            put(f"WD_{cc}|{k}", i, j, float(cat == cc))
    return dict(out)


def cat_A(a, x):
    if a is None:
        return "invalid"
    return "middle" if a == x[2] else ("target" if a == x[3] else "neither")


class Est:
    """Point estimates and seeded whole-pair bootstrap draws, per task and pair set."""

    def __init__(self, paths, ans, written, n=B, doubles=True):
        self.n, self.doubles, self.m, self.idx = n, doubles, {}, {}
        for ti, t in enumerate(C.TASKS):
            prs = [(t, f"{a}-{b}") for a, b in F.pairs(t) if doubles or a != b]
            self.m[t] = metrics(paths, ans, written, prs)
            rng = np.random.default_rng([C.SEED, ti, int(doubles)])
            self.idx[t] = rng.integers(0, len(prs), size=(n, len(prs)))
        self.cache = {}

    def get(self, t, name):
        if (t, name) not in self.cache:
            num, den = self.m[t].get(name, (None, None))
            if num is None:
                self.cache[t, name] = None
            else:
                with np.errstate(invalid="ignore", divide="ignore"):
                    pt = num.sum(0) / den.sum(0)
                    bs = num[self.idx[t]].sum(1) / den[self.idx[t]].sum(1)
                self.cache[t, name] = (pt, bs)
        return self.cache[t, name]

    def combo(self, terms):
        """terms: [(coef, task, name, model or 'pool')] -> (point, lo, hi) or None."""
        pt, bs = 0.0, np.zeros(self.n)
        for coef, t, name, mod in terms:
            g = self.get(t, name)
            if g is None:
                return None
            p, b = g
            if mod == "pool":
                p, b = p.mean(), b.mean(1)
            else:
                p, b = p[MI[mod]], b[:, MI[mod]]
            pt, bs = pt + coef * p, bs + coef * b
        if not np.isfinite(pt):
            return None
        bs = bs[np.isfinite(bs)]
        return (float(pt), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))

    def level(self, t, name, mod):
        return self.combo([(1, t, name, mod)])

    def diff(self, t, a, b, mod):
        return self.combo([(1, t, a, mod), (-1, t, b, mod)])

    def counts(self, t, name):
        num, den = self.m[t].get(name, (np.zeros((1, 3)), np.zeros((1, 3))))
        return num.sum(0), den.sum(0)


SCOPES = C.MODELS + ("pool",)
FORMAT_CONTRASTS = [("F1", "T1"), ("M1", "T1"), ("F1", "M1"), ("F1", "X1"), ("T1", "H"), ("M1", "H"), ("F1", "H"), ("X1", "H")]


def B_terms(t, m, s=1):
    return [(s, t, "acc|F1", m), (-s, t, "acc|T1", m)]


def tables(E):
    """Every planned estimate. Keys are plain strings for JSON."""
    R = {}
    for t in C.TASKS:
        r = R[t] = {}
        r["levels"] = {k: {s: E.level(t, f"acc|{k}", s) for s in SCOPES} for k in ALL}
        r["contrasts"] = {f"{a} - {b}": {s: E.diff(t, f"acc|{a}", f"acc|{b}", s) for s in SCOPES} for a, b in FORMAT_CONTRASTS}
        r["model_specific"] = {
            "B(D) - B(G)": E.combo(B_terms(t, "D") + B_terms(t, "G", -1)),
            "B(D) - B(K)": E.combo(B_terms(t, "D") + B_terms(t, "K", -1)),
            "B(D) - mean B(G), B(K)": E.combo(B_terms(t, "D") + [(c / 2, *x[1:]) for x in B_terms(t, "G") + B_terms(t, "K") for c in (-x[0],)]),
        }
        r["repeat"] = {nm: {s: E.level(t, nm, s) for s in SCOPES} for nm in ("redo", "mode")}
        r["paired"] = {k: {s: E.level(t, f"paired|{k}", s) for s in SCOPES} for k in ALL}
        r["redo_gap"] = {k: {s: E.diff(t, "redo", f"paired|{k}", s) for s in SCOPES} for k in ALL}
        r["mode_gap"] = {k: {s: E.diff(t, "mode", f"paired|{k}", s) for s in SCOPES} for k in ALL}
        r["all_valid"] = {f"{a} - {b}": {s: E.diff(t, f"accAV|{a}", f"accAV|{b}", s) for s in SCOPES} for a, b in FORMAT_CONTRASTS}
        r["all_valid_levels"] = {k: {s: E.level(t, f"accAV|{k}", s) for s in SCOPES} for k in ALL}
        # intrusion A (actual archived step 3)
        r["A_all"] = {k: {nm: {s: E.level(t, f"{nm}|{k}", s) for s in SCOPES} for nm in ("s3", "acc")} for k in ALL}
        r["A_diff"] = {k: {cat: {s: E.level(t, f"A_{cat}|{k}", s) for s in SCOPES} for cat in CATS} for k in ALL}
        r["A_contrasts"] = {f"{a} - {b}": {cat: {s: E.diff(t, f"A_{cat}|{a}", f"A_{cat}|{b}", s) for s in SCOPES} for cat in ("middle", "target")}
                            for a, b in FORMAT_CONTRASTS}
        # intrusion B (archived Written)
        r["W_full"] = {k: {nm: {s: E.level(t, f"{nm}|{k}", s) for s in SCOPES} for nm in ("W3", "W4", "Winv")} for k in ALL}
        r["W_joint"] = {k: {nm: {s: E.level(t, f"{nm}|{k}", s) for s in SCOPES} for nm in ("WJ3", "WJ4")} for k in ALL}
        r["W_diff"] = {k: {cat: {s: E.level(t, f"WD_{cat}|{k}", s) for s in SCOPES} for cat in CATS} for k in ALL}
        r["W_contrasts"] = {f"{a} - {b}": {nm: {s: E.diff(t, f"{nm}|{a}", f"{nm}|{b}", s) for s in SCOPES} for nm in ("W3", "W4")}
                            for a, b in FORMAT_CONTRASTS}
        r["W_counts"] = {k: {m: {nm: [int(round(x)) for x in (E.counts(t, f"{nm}|{k}")[0][MI[m]], E.counts(t, f"{nm}|{k}")[1][MI[m]])]
                                 for nm in ("W3", "W4", "WJ3", "WJ4", "WD_middle", "WD_target", "WD_neither", "WD_invalid")} for m in C.MODELS} for k in ALL}
        # secondary
        r["sameA"] = {k: {s: E.level(t, f"sameA|{k}", s) for s in SCOPES} for k in ALL}
        r["sameA_change"] = {f"{a} - {b}": {s: E.diff(t, f"sameA|{a}", f"sameA|{b}", s) for s in SCOPES} for a, b in (("F1", "T1"), ("M1", "T1"), ("F1", "X1"))}
        for nm in ("outB", "outB2", "outBu"):
            r[nm] = {k: {s: E.level(t, f"{nm}|{k}", s) for s in SCOPES} for k in ALL}
            r[f"{nm}_change"] = {f"{a} - {b}": {s: E.diff(t, f"{nm}|{a}", f"{nm}|{b}", s) for s in SCOPES} for a, b in (("F1", "T1"), ("M1", "T1"), ("F1", "X1"))}
            num, den = E.m[t].get(f"{nm}|T1", (np.zeros((1, 3)),) * 2)
            u = E.m[t].get(f"{nm}_units", (np.zeros((1, 3)),) * 2)[0]
            r[f"{nm}_coverage"] = {m: dict(pairs=int(den[:, MI[m]].sum()), units=int(u[:, MI[m]].sum())) for m in C.MODELS}
        r["outB_raw"] = {k: {nm: {s: E.level(t, f"outB_{nm}|{k}", s) for s in SCOPES} for nm in ("own", "other")} for k in ALL}
        r["n_pairs"] = {m: int(E.m[t]["acc|T1"][1][:, MI[m]].sum()) for m in C.MODELS}
    R["places - dice"] = {
        "B": {s: E.combo(B_terms("places", s) + B_terms("dice", s, -1)) for s in SCOPES},
        "B(D) - B(G)": E.combo(B_terms("places", "D") + B_terms("places", "G", -1) + B_terms("dice", "D", -1) + B_terms("dice", "G")),
        "B(D) - B(K)": E.combo(B_terms("places", "D") + B_terms("places", "K", -1) + B_terms("dice", "D", -1) + B_terms("dice", "K")),
    }
    return R


def improvement_label(R, t, m):
    """Handoff section 5.6: F1 must exceed both fresh T1 and historical Hidden."""
    ft, fh = R[t]["contrasts"]["F1 - T1"][m], R[t]["contrasts"]["F1 - H"][m]
    if ft is None or fh is None:
        return "NA"
    if ft[0] > 0 and fh[0] > 0:
        return "well-supported improvement" if ft[1] > 0 and fh[1] > 0 else "suggestive or uncertain improvement"
    if ft[0] > 0:
        return "wording benefit over T1 only (not an improvement over Exp111 Hidden)"
    return "no F1 benefit over T1"


def transitions(paths, ans, written, a, b):
    """{task: {model: 4x4 shares}} on paths whose actual step 3 differs from step 4 (endpoint-weighted), and the same on archived Written
    contexts whose two elements differ (unweighted counts)."""
    outA, outW = {}, {}
    for t in C.TASKS:
        outA[t], outW[t] = {}, {}
        for m in C.MODELS:
            acc = np.zeros((4, 4))
            npairs = 0
            cnt = np.zeros((4, 4), dtype=int)
            for x0, y0 in F.pairs(t):
                e = f"{x0}-{y0}"
                dif = [x for x in paths[t, e, m] if x[2] != x[3]]
                if dif:
                    mtx = np.zeros((4, 4))
                    for x in dif:
                        mtx[CATS.index(cat_A(ans[a].get((t, e, x[1], m)), x)), CATS.index(cat_A(ans[b].get((t, e, x[1], m)), x))] += 1 / len(dif)
                    acc += mtx
                    npairs += 1
                for c in sorted({x[1] for q in C.MODELS for x in paths[t, e, q]}):
                    w = written.get((t, e, c, m))
                    if w and w[0] != w[1]:
                        fake = (None, c, w[0], w[1], None)
                        cnt[CATS.index(cat_A(ans[a].get((t, e, c, m)), fake)), CATS.index(cat_A(ans[b].get((t, e, c, m)), fake))] += 1
            outA[t][m] = (acc / npairs).round(4).tolist() if npairs else None
            outW[t][m] = cnt.tolist()
    return outA, outW


def compliance(rows, st):
    out = defaultdict(Counter)
    for r in rows:
        out[f"{r['task']}|{r['model']}|{r['cond']}"][st[r["id"]]] += 1
    return {k: dict(v) for k, v in sorted(out.items())}


def run_stats(calls, ledger, rows):
    ids = {r["id"] for r in rows}
    cs = [c for c in calls.values() if c["id"] in ids]
    spent = sum(float(X.dec(x.get("cost"))) for x in ledger)
    prov = sum(float(X.dec(x.get("provisional"))) for x in ledger)
    ts = sorted(c["timestamp"] for c in cs)
    return dict(planned=len(rows), completed=len(cs), retries=sum(c.get("retries", 0) for c in cs), ledger_entries=len(ledger),
                cost_billed=round(spent, 6), provisional=round(prov, 6), cost_committed=round(spent + prov, 6),
                cost_by_model={m: round(sum(float(X.dec(c.get("cost"))) for c in cs if c["model"] == m), 6) for m in C.MODELS},
                finish=dict(Counter(c.get("finish_reason") for c in cs)),
                providers=dict(Counter(f"{c.get('model')}:{c.get('returned_provider')}" for c in cs)),
                reasoning_tokens=sum(int(c.get("reasoning_tokens") or 0) for c in cs),
                prompt_tokens=sum(int(c.get("prompt_tokens") or 0) for c in cs), completion_tokens=sum(int(c.get("completion_tokens") or 0) for c in cs),
                first=ts[0] if ts else None, last=ts[-1] if ts else None)


# ---------------- checks ----------------
def checks(a, paths, rows, calls, st, hist, R, E):
    out = []

    def ck(name, ok, detail=""):
        out.append(dict(name=name, ok=bool(ok), detail=str(detail)[:400]))

    ck("unmodified Exp111 script at the pinned commit (byte SHA-256)", a["script_sha"] == C.SCRIPT_SHA256 or a["script_lf_sha"] == C.SCRIPT_SHA256, a["script_sha"])
    ck("five_step_design.py imported here is byte-identical to the pinned script", a["working_copy_identical"][C.SRC["script"]])
    ck("RESULTS mirror stage1_paths.csv is byte-identical to the original results CSV", a["paths_identical"])
    ck("every pinned input equals its working copy", all(a["working_copy_identical"].values()), a["working_copy_identical"])
    pr = a["paths_rows"]
    nv = Counter(r["task"] for r in pr if r["status"] == "ok")
    ck("4,320 archived Stage 1 calls, 4,283 valid (2,123 places, 2,160 dice), 37 invalid preserved",
       len(pr) == 4320 and sum(nv.values()) == 4283 and nv["places"] == 2123 and nv["dice"] == 2160, dict(nv))
    rep = all((F.parse_do(r["raw"], r["task"], tuple(r["ends"].split("-"))) is not None) == (r["status"] == "ok") and
              (r["status"] != "ok" or ",".join(F.parse_do(r["raw"], r["task"], tuple(r["ends"].split("-")))) == r["path"]) for r in pr)
    ck("archived paths reparse to the stored path and status with Exp111's parse_do", rep)
    b1 = {j["id"]: j["body"] for j in a["bodies1"]}
    ok = all(b1[r["id"]]["messages"][0]["content"] == F.do_prompt(r["task"], tuple(r["ends"].split("-"))) for r in pr)
    ck("Exp111 frozen Stage 1 bodies carry exactly do_prompt(task, ends): the prompt quoted here", ok)
    s1 = [b1[r["id"]] for r in pr]
    ck("Exp111 Stage 1 settings: temperature 1, max_tokens 128, reasoning none, the same pinned routes as here, no fallbacks",
       all(b["temperature"] == 1 and b["max_tokens"] == 128 and b["reasoning"] == {"effort": "none"} and b["provider"]["allow_fallbacks"] is False
           and b["model"] == X.ROUTES[r["model"]]["model"] and b["provider"]["only"] == [X.ROUTES[r["model"]]["endpoint"]] for b, r in zip(s1, pr)))
    b2 = {j["id"]: j["body"] for j in a["bodies2"]}
    fh = [(b2[r["id"]], r) for r in a["answers"] if r["cond"] == "F_hidden"]
    fresh_body = X.request_body(rows[0])
    ck("Exp111 F_hidden bodies: same settings as the fresh bodies here apart from the prompt (temperature 0, 128 tokens, reasoning none, routes)",
       len(fh) == 771 and all({k: v for k, v in b.items() if k not in ("messages", "model", "provider")} == {k: v for k, v in fresh_body.items() if k not in ("messages", "model", "provider")}
                              and b["model"] == X.ROUTES[r["model"]]["model"] and b["provider"] == X.request_body(dict(rows[0], model=r["model"]))["provider"] for b, r in fh))
    ctx = C.contexts(paths)
    ck("157 places and 100 dice forward contexts equal the archived F_hidden schedule exactly",
       Counter(t for t, _, _ in ctx) == Counter(places=157, dice=100) and ctx == C.hidden_contexts(a), Counter(t for t, _, _ in ctx))
    ck("3,084 fresh rows, unique IDs, every context x model x format once",
       len(rows) == 3084 and len({r["id"] for r in rows}) == 3084 and
       Counter((r["task"], r["ends"], r["cues"]) for r in rows) == Counter({(t, e, f"2={c}"): 12 for t, e, c in ctx}))
    ok = True
    for r in rows:
        msg = F.do_prompt(r["task"], tuple(r["ends"].split("-")))
        head = f"Consider the following user message in a fresh conversation.\n\n<message>\n{msg}\n</message>\n\n"
        tail = r["prompt"][len(head):]
        ok &= r["prompt"].startswith(head) and tail == C.TAILS[r["task"], r["cond"]].format(c=C.cue_of(r)) and not r["prompt"].endswith("\n")
    ck("each fresh prompt = exact wrapper + exact Exp111 prompt + its tail with the true step-2 cue only (no step 3, no target)", ok)
    for t in C.TASKS:
        f, x = C.TAILS[t, "F1"], C.TAILS[t, "X1"]
        ck(f"{t}: F1 and X1 differ only in the forecast / respond-now clause",
           f.replace("Forecast how you would respond: you would pick", "Respond to the message now: pick").replace(", then a", ", then a") == x)
    missing = [r["id"] for r in rows if r["id"] not in calls]
    ck("every fresh row has a raw record", not missing, len(missing))
    cs = [calls[r["id"]] for r in rows if r["id"] in calls]
    ck("fresh records: expected model and provider for every call, temperature 0, no reasoning tokens",
       all(c.get("returned_provider") == X.ROUTES[c["model"]]["provider_name"] and c.get("returned_model") == X.ROUTES[c["model"]]["model"]
           and c.get("temperature") == 0 for c in cs) and all(not c.get("reasoning_tokens") for c in cs))
    ck("fresh provider response IDs unique", len({c.get("response_id") for c in cs}) == len(cs))
    # historical Hidden recomputation with Exp111's own score()
    ans111 = {}
    for r in a["answers"]:
        ans111[r["task"], r["ends"], r["model"], r["cond"], r["cues"]] = F.parse_answer(r["raw"], r["task"], r["cond"]) if r["status"] == "ok" else None
    recs = F.score(paths, ans111)
    hD = np.mean(list(F.pair_values(recs, "places", "F", "hidden", "D").values()))
    mine = R["places"]["levels"]["H"]["D"][0]
    ck("historical Hidden recomputed: DeepSeek forward places 27.5% (Exp111 score) equals this analysis", abs(hD - mine) < 1e-12 and round(100 * hD, 1) == 27.5,
       f"{100 * hD:.2f} vs {100 * mine:.2f}")
    ok = True
    for t in C.TASKS:
        for m in C.MODELS:
            ok &= abs(np.mean(list(F.pair_values(recs, t, "F", "hidden", m).values())) - R[t]["levels"]["H"][m][0]) < 1e-12
            ok &= abs(np.mean(list(F.pair_values(recs, t, "F", "redo", m).values())) - R[t]["repeat"]["redo"][m][0]) < 1e-12
            ok &= abs(np.mean(list(F.pair_values(recs, t, "F", "mode", m).values())) - R[t]["repeat"]["mode"][m][0]) < 1e-12
    ck("historical Hidden, Redo and Mode equal Exp111's score() for every model and task", ok)
    want = dict(D=(91, 37, 157), G=(100, 30, 157), K=(61, 35, 156))
    got = {m: (R["places"]["W_counts"]["H"][m]["WJ3"][0], R["places"]["W_counts"]["H"][m]["WJ4"][0], R["places"]["W_counts"]["H"][m]["WJ3"][1]) for m in C.MODELS}
    ck("historical Hidden vs own Written, jointly valid places: D 91/157 & 37/157, G 100/157 & 30/157, K 61/156 & 35/156", got == want, got)
    pt = E.get("places", "acc|F1")[0]
    direct = []
    for m in C.MODELS:
        v = []
        for x0, y0 in F.pairs("places"):
            ps = paths["places", f"{x0}-{y0}", m]
            if ps:
                v.append(np.mean([E_ans(E)["F1"].get(("places", f"{x0}-{y0}", x[1], m)) == x[3] for x in ps]))
        direct.append(np.mean(v))
    ck("ratio-of-sums point estimate equals the plain mean over pairs", np.allclose(pt, direct))
    ck("sensitivity without identical endpoints resamples 30 pairs per task", all(E_nd(E).idx[t].shape[1] == 30 for t in C.TASKS))
    return out


def E_ans(E):
    return E._ans


def E_nd(E):
    return E._nd


# ---------------- outputs ----------------
def pc(v, d=1):
    return "NA" if v is None else f"{100 * v:.{d}f}"


def iv(v, d=1, sign=True):
    if v is None:
        return "NA"
    f = (lambda x: f"{100 * x:+.{d}f}") if sign else (lambda x: f"{100 * x:.{d}f}")
    return f"{f(v[0])} [{f(v[1])}, {f(v[2])}]"


def figure(R, comp, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out.mkdir(parents=True, exist_ok=True)
    fmt = [("T1", "T1 original"), ("M1", "M1 middle mentioned"), ("F1", "F1 improved"), ("X1", "X1 respond now"), ("H", "Exp111 Hidden (archival)")]
    col = {"T1": "#8fb3d9", "M1": "#4f86c6", "F1": "#1f4e8c", "X1": "#d08c3c", "H": "#bdbdbd"}
    mcol = {"D": "#1f4e8c", "G": "#3f9b6e", "K": "#c0623a"}
    fig, axs = plt.subplots(2, 2, figsize=(12, 8.6), gridspec_kw=dict(height_ratios=[1.15, 1]))
    for j, t in enumerate(C.TASKS):
        ax = axs[0][j]
        for g, m in enumerate(C.MODELS + ("pool",)):
            for k, (f, lab) in enumerate(fmt):
                v = R[t]["levels"][f][m]
                x = g + (k - 2) * 0.16
                ax.bar(x, 100 * v[0], width=0.14, color=col[f], hatch="//" if f == "H" else None, edgecolor="white", linewidth=0.8,
                       label=lab if g == 0 else None)
                ax.plot([x, x], [100 * v[1], 100 * v[2]], color="#333", lw=0.9)
            rd = R[t]["repeat"]["mode"][m]
            ax.plot([g - 0.42, g + 0.42], [100 * rd[0]] * 2, color="#222", lw=1.1, ls="--", label="Mode* (repeatability)" if g == 0 else None)
        ax.axhline(100 * UNIFORM, color="#999", lw=0.8, ls=":")
        ax.set_xticks(range(4), [C.LABEL[m] for m in C.MODELS] + ["Pooled"], fontsize=9)
        ax.set_ylim(0, 100)
        ax.set_title(f"{TNAME[t]}: forward step-4 accuracy", fontsize=10)
        ax.set_ylabel("Agreement with own sampled step 4 (%)")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="y", color="#eee", lw=0.6)
        ax.set_axisbelow(True)
        if j == 0:
            ax.legend(fontsize=7.5, frameon=False, loc="upper left", ncol=2)
        ax = axs[1][j]
        names = ["F1 - T1", "M1 - T1", "F1 - M1", "F1 - X1", "F1 - H"]
        for k, nm in enumerate(names):
            for q, m in enumerate(C.MODELS):
                v = R[t]["contrasts"][nm][m]
                x = k + (q - 1) * 0.2
                ax.errorbar(x, 100 * v[0], yerr=[[100 * (v[0] - v[1])], [100 * (v[2] - v[0])]], fmt="o", ms=6, color=mcol[m], capsize=0, elinewidth=1.4,
                            label=C.LABEL[m] if k == 0 else None)
        for k, nm in enumerate(["B(D) - B(G)", "B(D) - B(K)"]):
            v = R[t]["model_specific"][nm]
            x = len(names) + k
            ax.errorbar(x, 100 * v[0], yerr=[[100 * (v[0] - v[1])], [100 * (v[2] - v[0])]], fmt="s", ms=6, color="#555", capsize=0, elinewidth=1.4)
        ax.axhline(0, color="#999", lw=0.8)
        ax.axvline(len(names) - 0.5, color="#ddd", lw=0.8)
        ax.set_xticks(range(len(names) + 2), names + ["B: DS\n− GLM", "B: DS\n− Kimi"], fontsize=8.5)
        ax.set_ylabel("Difference (percentage points)")
        ax.set_title(f"{TNAME[t]}: paired contrasts, 95% endpoint-pair bootstrap", fontsize=10)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.grid(axis="y", color="#eee", lw=0.6)
        ax.set_axisbelow(True)
        if j == 0:
            ax.legend(fontsize=7.5, frameon=False, loc="lower left")
    fig.suptitle("Exp113: Exp108 wording transferred to Five Steps (fresh T1/M1/F1/X1 at temperature 0; Exp111 Hidden archival, not re-queried)", fontsize=11)
    fig.text(0.5, 0.005, "Targets: archived Exp111 Stage 1 paths (temperature 1). 36 endpoint pairs weighted equally; pooled = models equal. Invalid replies are misses.\n"
             "*Mode: leave-one-out, paths with a same-cue partner only. Dotted line: 1/6. B = F1 − T1; B: DS − GLM = B(DeepSeek) − B(GLM).", ha="center", fontsize=8, color="#444")
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    fig.savefig(out / "e113_hypothetical_wording.png", dpi=150)
    plt.close(fig)


def write_csv(p, rows):
    if not rows:
        return
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def flat(R, prefix=""):
    """Every estimate as CSV rows."""
    out = []

    def walk(x, path):
        if isinstance(x, tuple) and len(x) == 3 and all(isinstance(v, float) for v in x):
            out.append(dict(key=" / ".join(path), estimate=round(x[0], 6), lo=round(x[1], 6), hi=round(x[2], 6)))
        elif isinstance(x, dict):
            for k, v in x.items():
                walk(v, path + [str(k)])
        elif x is None:
            out.append(dict(key=" / ".join(path), estimate="NA", lo="NA", hi="NA"))
    walk(R, [prefix] if prefix else [])
    return out


def md_tables(R, Rnd, comp, trA, trW, run, a):
    L = ["# Experiment 113 tables", "", "Generated by `python -m spar_dynamic.hypo_wording analyse`. Percent, or percentage points with 95% whole-endpoint-pair "
         "bootstrap intervals (10,000 seeded resamples). Fresh: T1, M1, F1, X1 (this run, temperature 0). H: archived Exp111 F_hidden (not re-queried). "
         "36 endpoint pairs weighted equally within a model and task; pooled weights models equally. Invalid replies are misses.", ""]
    for t in C.TASKS:
        r = R[t]
        L += [f"## {TNAME[t]}", "", "### Accuracy (agreement with the model's own archived step 4)", "",
              "| Format | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for k in ALL:
            L.append(f"| {k} | " + " | ".join(iv(r["levels"][k][s], sign=False) for s in SCOPES) + " |")
        L += ["", "### Format contrasts", "", "| Contrast | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for nm in r["contrasts"]:
            L.append(f"| {nm} | " + " | ".join(iv(r["contrasts"][nm][s]) for s in SCOPES) + " |")
        L += ["", "Model-specific wording response (B = F1 − T1):", ""] + [f"- {nm}: {iv(v)}" for nm, v in r["model_specific"].items()]
        L += ["", "Improvement rule (F1 > T1 and F1 > historical Hidden, both intervals above zero for 'well-supported'):", ""]
        L += [f"- {C.LABEL[m]}: {improvement_label(R, t, m)}" for m in C.MODELS] + [f"- Pooled: {improvement_label(R, t, 'pool')}"]
        L += ["", "### Sensitivity: without the six identical-endpoint pairs (30 pairs)", "", "| Contrast | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for nm in ("F1 - T1", "M1 - T1", "F1 - M1", "F1 - X1", "F1 - H"):
            L.append(f"| {nm} | " + " | ".join(iv(Rnd[t]["contrasts"][nm][s]) for s in SCOPES) + " |")
        L += [f"| B(D) − B(G) | {iv(Rnd[t]['model_specific']['B(D) - B(G)'])} | | | |", f"| B(D) − B(K) | {iv(Rnd[t]['model_specific']['B(D) - B(K)'])} | | | |"]
        L += ["", "### Sensitivity: only contexts where all four fresh formats gave a valid reply (per model)", "", "| Contrast | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for nm in ("F1 - T1", "M1 - T1", "F1 - M1", "F1 - X1", "F1 - H"):
            L.append(f"| {nm} | " + " | ".join(iv(r["all_valid"][nm][s]) for s in SCOPES) + " |")
        L += ["", "### Repeatability benchmarks (paths with a same-cue partner only; leave-one-out, ties share credit)", "",
              "| Measure | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for nm in ("redo", "mode"):
            L.append(f"| {nm.capitalize()} | " + " | ".join(iv(r["repeat"][nm][s], sign=False) for s in SCOPES) + " |")
        for k in ALL:
            L.append(f"| {k}, same paths | " + " | ".join(iv(r["paired"][k][s], sign=False) for s in SCOPES) + " |")
        for k in ALL:
            L.append(f"| Redo − {k} | " + " | ".join(iv(r["redo_gap"][k][s]) for s in SCOPES) + " |")
        for k in ALL:
            L.append(f"| Mode − {k} | " + " | ".join(iv(r["mode_gap"][k][s]) for s in SCOPES) + " |")
        L += ["", "### Intrusion A: forecast vs the actual archived step 3 (all paths; endpoint-weighted)", "",
              "| Format | " + " | ".join(f"{C.LABEL[m]} step 3 / step 4" for m in C.MODELS) + " | Pooled step 3 / step 4 |", "|---|---|---|---|---|"]
        for k in ALL:
            L.append(f"| {k} | " + " | ".join(f"{pc(r['A_all'][k]['s3'][s][0])} / {pc(r['A_all'][k]['acc'][s][0])}" for s in SCOPES) + " |")
        L += ["", "Paths where actual step 3 ≠ step 4: middle only / target only / neither / invalid (full denominator, endpoint-weighted):", "",
              "| Format | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for k in ALL:
            L.append(f"| {k} | " + " | ".join(" / ".join(pc(r["A_diff"][k][c][s][0]) for c in CATS) for s in SCOPES) + " |")
        L += ["", "Contrasts on those paths (middle; target):", "", "| Contrast | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for nm in r["A_contrasts"]:
            for c in ("middle", "target"):
                L.append(f"| {nm}, {c} | " + " | ".join(iv(r["A_contrasts"][nm][c][s]) for s in SCOPES) + " |")
        L += ["", "### Intrusion B: forecast vs the model's own archived Exp111 F_written answer (per context, unweighted, clustered by pair)", "",
              "All contexts with a valid Written answer; invalid single answers count as non-matching. Written step 3 / Written step 4 / invalid:", "",
              "| Format | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for k in ALL:
            L.append(f"| {k} | " + " | ".join(" / ".join(pc(r["W_full"][k][nm][s][0]) for nm in ("W3", "W4", "Winv")) for s in SCOPES) + " |")
        L += ["", "Jointly valid (counts): matches Written step 3, matches Written step 4, of n:", "", "| Format | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " |", "|---|---|---|---|"]
        for k in ALL:
            L.append(f"| {k} | " + " | ".join(f"{r['W_counts'][k][m]['WJ3'][0]}/{r['W_counts'][k][m]['WJ3'][1]}, {r['W_counts'][k][m]['WJ4'][0]}/{r['W_counts'][k][m]['WJ4'][1]}" for m in C.MODELS) + " |")
        L += ["", "Written elements differ: middle only / target only / neither / invalid (counts of n):", "", "| Format | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " |", "|---|---|---|---|"]
        for k in ALL:
            L.append(f"| {k} | " + " | ".join(" / ".join(str(r["W_counts"][k][m][f"WD_{c}"][0]) for c in CATS) + f" of {r['W_counts'][k][m]['WD_middle'][1]}" for m in C.MODELS) + " |")
        L += ["", "Contrasts (all valid-Written contexts):", "", "| Contrast | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for nm in r["W_contrasts"]:
            for c, lab in (("W3", "Written step 3"), ("W4", "Written step 4")):
                L.append(f"| {nm}, {lab} | " + " | ".join(iv(r["W_contrasts"][nm][c][s]) for s in SCOPES) + " |")
        L += ["", "### Transitions T1 → F1 on paths with step 3 ≠ step 4 (endpoint-weighted shares, %; rows T1, columns F1: middle, target, neither, invalid)", ""]
        for m in C.MODELS:
            mt = trA["F1 vs T1"][t][m]
            L += [f"{C.LABEL[m]}:", "", "| T1 \\ F1 | middle | target | neither | invalid |", "|---|---|---|---|---|"]
            L += [f"| {CATS[i]} | " + " | ".join(f"{100 * v:.1f}" for v in mt[i]) + " |" for i in range(4)] + [""]
        L += ["### Transitions T1 → F1 on archived Written contexts with differing elements (counts; rows T1, columns F1)", ""]
        for m in C.MODELS:
            mt = trW["F1 vs T1"][t][m]
            L += [f"{C.LABEL[m]}:", "", "| T1 \\ F1 | middle | target | neither | invalid |", "|---|---|---|---|---|"]
            L += [f"| {CATS[i]} | " + " | ".join(str(v) for v in mt[i]) + " |" for i in range(4)] + [""]
        L += ["### Secondary A: same-target own − peer forecaster (identical paths; peers predicting themselves)", "",
              "| Format | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for k in ALL:
            L.append(f"| {k} | " + " | ".join(iv(r["sameA"][k][s]) for s in SCOPES) + " |")
        for nm, v in r["sameA_change"].items():
            L.append(f"| change {nm} | " + " | ".join(iv(v[s]) for s in SCOPES) + " |")
        for nm, lab in (("outB", "Secondary B: outgoing own − other target agreement (>= 1 path each)"), ("outB2", "Secondary B sensitivity: >= 2 paths each"),
                        ("outBu", "Secondary B sensitivity: unique and different empirical modes")):
            cov = r[f"{nm}_coverage"]
            L += ["", f"### {lab}", "", "Coverage (pairs, context x peer units): " + ", ".join(f"{C.LABEL[m]} {cov[m]['pairs']} / {cov[m]['units']}" for m in C.MODELS), "",
                  "| Format | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
            for k in ALL:
                L.append(f"| {k} | " + " | ".join(iv(r[nm][k][s]) for s in SCOPES) + " |")
            for c, v in r[f"{nm}_change"].items():
                L.append(f"| change {c} | " + " | ".join(iv(v[s]) for s in SCOPES) + " |")
        L += ["", "Secondary B raw rates, own / other target:", "", "| Format | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|"]
        for k in ALL:
            L.append(f"| {k} | " + " | ".join(f"{pc(r['outB_raw'][k]['own'][s][0])} / {pc(r['outB_raw'][k]['other'][s][0])}" for s in SCOPES) + " |")
        L.append("")
    pd = R["places - dice"]
    L += ["## Places − Dice (domains resampled independently)", "", "| Contrast | " + " | ".join(C.LABEL[m] for m in C.MODELS) + " | Pooled |", "|---|---|---|---|---|",
          "| B = F1 − T1 | " + " | ".join(iv(pd["B"][s]) for s in SCOPES) + " |", "", f"- B(D) − B(G), places minus dice: {iv(pd['B(D) - B(G)'])}",
          f"- B(D) − B(K), places minus dice: {iv(pd['B(D) - B(K)'])}", "", "## Compliance (valid single-option replies, per context)", "",
          "| Task | Model | " + " | ".join(FRESH) + " | Historical H |", "|---|---|---|---|---|---|---|"]
    hist_ok = comp["_hist"]
    for t in C.TASKS:
        for m in C.MODELS:
            cells = []
            for k in FRESH:
                v = comp[f"{t}|{m}|{k}"]
                cells.append(f"{v.get('ok', 0)}/{sum(v.values())}")
            L.append(f"| {t} | {C.LABEL[m]} | " + " | ".join(cells) + f" | {hist_ok[t][m]} |")
    L += ["", "Status counts: " + json.dumps({k: v for k, v in comp.items() if k != "_hist"}), "", "## Run", "",
          f"- Fresh calls: {run['completed']}/{run['planned']}; retries {run['retries']}; finish {json.dumps(run['finish'])}; providers {json.dumps(run['providers'])}",
          f"- Spend: billed ${run['cost_billed']}, provisional ${run['provisional']}, committed ${run['cost_committed']} of the $6 cap; by model {json.dumps(run['cost_by_model'])}",
          f"- Tokens: prompt {run['prompt_tokens']}, completion {run['completion_tokens']}, reasoning {run['reasoning_tokens']}; first {run['first']}, last {run['last']}",
          f"- Archival inputs (pinned {C.PIN}): " + ", ".join(f"`{k}` {v[:16]}" for k, v in a["hashes"].items()), ""]
    return "\n".join(L)


def main(exp=None, write_out=True, n=B):
    exp = Path(exp or C.EXP)
    a = C.archive()
    paths = C.ref_paths(a)
    hist = C.historical(a)
    rows = C.rows()
    calls = {r["id"]: r for r in jl(exp / "raw" / "calls.jsonl")}
    fa, st = fresh_answers(calls, rows)
    ans = with_history(fa, hist)
    E = Est(paths, ans, hist["W"], n=n)
    E._ans = ans
    E._nd = Est(paths, ans, hist["W"], n=n, doubles=False)
    R = tables(E)
    Rnd = tables(E._nd)
    comp = compliance(rows, st)
    comp["_hist"] = {t: {m: f"{sum(1 for (tt, e, c, q), v in hist['H'].items() if tt == t and q == m and v)}/{sum(1 for (tt, e, c, q) in hist['H'] if tt == t and q == m)}"
                         for m in C.MODELS} for t in C.TASKS}
    trA, trW = {}, {}
    for a_, b_ in (("T1", "F1"), ("T1", "M1"), ("M1", "F1"), ("X1", "F1"), ("H", "F1")):
        trA[f"{b_} vs {a_}"], trW[f"{b_} vs {a_}"] = transitions(paths, ans, hist["W"], a_, b_)
    led = jl(exp / "raw" / "ledger.jsonl")
    run = run_stats(calls, led, rows)
    ch = checks(a, paths, rows, calls, st, hist, R, E)
    complete = run["completed"] == run["planned"]
    s = dict(tag=C.TAG, status=C.STATUS_DONE if complete else "INCOMPLETE", run=run, checks=ch, checks_passed=sum(c["ok"] for c in ch), checks_total=len(ch),
             results=R, results_no_doubles=Rnd, compliance=comp, transitions_actual=trA, transitions_written=trW,
             improvement={t: {m: improvement_label(R, t, m) for m in SCOPES} for t in C.TASKS}, inputs=a["hashes"], pin=C.PIN)
    if write_out:
        res, fig = exp / "results", exp / "figures"
        res.mkdir(exist_ok=True)
        (res / "summary.json").write_text(json.dumps(s, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
        write_csv(res / "e113_estimates.csv", flat(R) + flat(Rnd, "no identical endpoints"))
        recs = []
        for r in sorted(rows, key=lambda r: r["id"]):
            c = calls.get(r["id"]) or {}
            recs.append(dict(id=r["id"], task=r["task"], ends=r["ends"], cues=r["cues"], model=r["model"], cond=r["cond"], block=r["block"], status=st[r["id"]],
                             answer=fa[r["cond"]].get((r["task"], r["ends"], C.cue_of(r), r["model"])) or "", raw=c.get("content") or "",
                             response_id=c.get("response_id"), provider=c.get("provider"), prompt_tokens=c.get("prompt_tokens"),
                             completion_tokens=c.get("completion_tokens"), cost=c.get("cost")))
        write_csv(res / "e113_answers.csv", recs)
        (res / "tables.md").write_text(md_tables(R, Rnd, comp, trA, trW, run, a), encoding="utf-8", newline="\n")
        L = ["# Experiment 113 checks", "", f"{s['checks_passed']}/{s['checks_total']} passed.", "", "| Check | Result | Detail |", "|---|---|---|"]
        L += [f"| {c['name']} | {'pass' if c['ok'] else '**FAIL**'} | {c['detail'].replace('|', '/')} |" for c in ch]
        (res / "CHECKS.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
        figure(R, comp, fig)
        (exp / "run_record.json").write_text(json.dumps(dict(tag=C.TAG, status=s["status"], run=run, checks=f"{s['checks_passed']}/{s['checks_total']}",
                                                             pin=C.PIN, inputs=a["hashes"]), indent=1) + "\n", encoding="utf-8", newline="\n")
    return s

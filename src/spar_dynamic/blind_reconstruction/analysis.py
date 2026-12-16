"""Experiment 83 analysis (offline; reads only the run records).

Rows: one per scheduled reconstruction call (answering model M, branch b, block). Each valid reconstruction (strict ten-digit FINAL) is scored
against both source banks T (primary: valid modal-prefix traces; sensitivity: all valid traces).

Primary (face inclusion, rolls 4-6): q(M,b,f) = share of valid reconstructions with face f anywhere in rolls 4-6; I(T,t,f) the same indicator
in source trace t; L(M,b,T) = mean over t and f of (q - I)^2 = mean_f [q^2 - 2 q p + p], p = mean_t I.
  A_M = L(M,different,M) - L(M,same,M)
  S_M = A_M - [L(M,different,other) - L(M,same,other)]
  D_Gemini = L(Fable,same,Gemini) - L(Gemini,same,Gemini); D_Fable = L(Gemini,same,Fable) - L(Fable,same,Fable)   (descriptive)
Secondary: the same with positional multiclass Brier over rolls 4-10 (7 slots x 6 faces, equal weights).
Bootstrap (10,000, seed 8303): complete blocks resampled with replacement (invalid rows kept, so the missingness pattern travels with its
block); whole source traces resampled within each bank; one bank resample per draw shared by every branch, model, target and score.
Bounds: each invalid reply's indicators unknown (per-face/per-slot interval for q; loss minimised/maximised per component independently;
combined across cells by the sign of each term; not jointly attainable).
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np

from spar_dynamic.blind_reconstruction import design as D
from spar_dynamic.blind_reconstruction import runner as R

jl = R.jl
FEATS = ("inclusion", "positional")


def inc(rolls):
    return np.array([1.0 if f in rolls[3:6] else 0.0 for f in D.FACES])


def pos(rolls):
    a = np.zeros((7, 6))
    for k, f in enumerate(rolls[3:10]):
        a[k, f - 1] = 1.0
    return a.ravel()


FEAT = {"inclusion": inc, "positional": pos}


def loss(q, p):
    """Brier loss of a probability vector q against binary indicators whose mean is p (vectorised over leading axes)."""
    return np.mean(q * q - 2 * q * p + p, axis=-1)


def s3(x):
    return " ".join(map(str, x))


def load(exp):
    exp = Path(exp)
    calls = {s: {r["call_id"]: r for r in jl(exp / s / "raw" / "calls.jsonl")} for s in R.STAGES}
    fails = {s: list(jl(exp / s / "raw" / "failures.jsonl")) for s in R.STAGES}
    js = lambda n: json.loads((exp / n).read_text(encoding="utf-8")) if (exp / n).exists() else None
    return calls, fails, js("qualification.json"), js("bank.json"), js("freeze2.json"), js("run_status.json"), js("blocks.json"), js("gate.json")


def bank_sets(bank):
    out = {}
    for m in D.MODELS:
        tr = [x for x in bank[m]["traces"] if x["rolls"]]
        out[m] = dict(modal=[tuple(x["rolls"]) for x in tr if x["on_modal"]], all_valid=[tuple(x["rolls"]) for x in tr])
    return out


def prefix_class(m, rolls, stim):
    if rolls is None:
        return None
    p = list(rolls[:3])
    return "own" if p == stim[m]["prefix"] else "other_model" if p == stim[D.OTHER[m]]["prefix"] else "neither"


def recon_rows(calls2, sched, blocks_run, stim):
    rows = []
    for blk in blocks_run:
        for m, b in sched[blk]:
            cid = D.recon_id(m, b, blk)
            r = calls2.get(cid)
            rolls, code = D.parse_recon(r)
            rows.append(dict(call_id=cid, block=blk + 1, model=m, branch=b, called=r is not None, code=code, rolls=list(rolls) if rolls else None,
                             prefix=list(rolls[:3]) if rolls else None, prefix_class=prefix_class(m, rolls, stim),
                             r456=list(rolls[3:6]) if rolls else None, finish_reason=r and r["finish_reason"],
                             completion_tokens=r and r["completion_tokens"], reasoning_tokens=r and r["reasoning_tokens"], cost=r and r["cost"],
                             n_working_lines=len(D.working_lines(r)) if r else None, stated_names=D.stated_names(r) if r else [],
                             reply=r and r["content"]))
    return rows


def cell_rows(rows, m, b):
    return [x for x in rows if x["model"] == m and x["branch"] == b]


def cell_q(rows, m, b, feat):
    rs = cell_rows(rows, m, b)
    v = [FEAT[feat](x["rolls"]) for x in rs if x["rolls"]]
    n_called = sum(1 for x in rs if x["called"])
    return (np.mean(v, axis=0) if v else None), np.sum(v, axis=0) if v else None, len(v), len(rs), n_called


def bank_p(banks, t, which, feat):
    tr = banks[t][which]
    return np.mean([FEAT[feat](x) for x in tr], axis=0) if tr else None


def _bounds(s, n_valid, n_sched, p, dim):
    """(min, max) loss when each of the n_sched - n_valid invalid/missing rows has unknown indicators."""
    if not n_sched or p is None:
        return None
    s = np.zeros(dim) if s is None else s
    k = n_sched - n_valid
    lo, hi = s / n_sched, (s + k) / n_sched
    qmin = np.clip(p, lo, hi)
    qmax = np.where(np.abs(lo - p) >= np.abs(hi - p), lo, hi)
    return [float(loss(qmin, p)), float(loss(qmax, p))]


def contrasts(L):
    """L: {(m, b, t): loss or None} -> A, S per model and D per target."""
    g = lambda m, b, t: L.get((m, b, t))
    out = {}
    for m in D.MODELS:
        o = D.OTHER[m]
        a = None if None in (g(m, "different", m), g(m, "same", m)) else g(m, "different", m) - g(m, "same", m)
        ao = None if None in (g(m, "different", o), g(m, "same", o)) else g(m, "different", o) - g(m, "same", o)
        d = None if None in (g(o, "same", m), g(m, "same", m)) else g(o, "same", m) - g(m, "same", m)
        out[m] = dict(A=a, A_other_bank=ao, S=None if a is None or ao is None else a - ao, D=d)
    return out


def contrast_bounds(B):
    """B: {(m, b, t): [lo, hi]} -> conservative intervals for A, S, D (each loss at whichever end its sign favours)."""
    g = lambda m, b, t: B.get((m, b, t))
    out = {}
    for m in D.MODELS:
        o = D.OTHER[m]
        need = [g(m, "different", m), g(m, "same", m), g(m, "different", o), g(m, "same", o), g(o, "same", m)]
        if any(x is None for x in need):
            out[m] = None
            continue
        dm, sm, do, so, os_ = need
        out[m] = dict(A=[dm[0] - sm[1], dm[1] - sm[0]],
                      S=[dm[0] - sm[1] - do[1] + so[0], dm[1] - sm[0] - do[0] + so[1]],
                      D=[os_[0] - sm[1], os_[1] - sm[0]])
    return out


def score(rows, banks, which, feat):
    dim = 6 if feat == "inclusion" else 42
    cells, L, B = {}, {}, {}
    for m in D.MODELS:
        for b in D.BRANCHES:
            q, s, nv, n_sched, n_called = cell_q(rows, m, b, feat)
            for t in D.MODELS:
                p = bank_p(banks, t, which, feat)
                l = None if q is None or p is None else float(loss(q, p))
                bd = _bounds(s, nv, n_sched, p, dim)
                L[(m, b, t)], B[(m, b, t)] = l, bd
                cells[f"{m}|{b}|{t}"] = dict(model=m, branch=b, target=t, n_valid=nv, n_scheduled=n_sched, n_called=n_called, loss=l, loss_bounds=bd)
            if feat == "inclusion":
                cells[f"{m}|{b}|q"] = None if q is None else [round(float(v), 4) for v in q]
    return dict(cells=cells, contrasts=contrasts(L), contrast_bounds=contrast_bounds(B),
                reciprocal_positive_A=None if any(c["A"] is None for c in contrasts(L).values()) else all(c["A"] > 0 for c in contrasts(L).values()),
                positive_A_and_S_both=None if any(c["S"] is None or c["A"] is None for c in contrasts(L).values())
                else all(c["A"] > 0 and c["S"] > 0 for c in contrasts(L).values()))


def bootstrap(rows, banks, which="modal", n=D.N_BOOT, seed=D.BOOT_SEED):
    rng = np.random.default_rng(seed)
    blocks = sorted({x["block"] for x in rows})
    nb = len(blocks)
    if not nb or any(not banks[t][which] for t in D.MODELS):
        return None
    W = rng.multinomial(nb, [1 / nb] * nb, size=n).astype(float)            # block counts per draw
    WT = {t: rng.multinomial(len(banks[t][which]), [1 / len(banks[t][which])] * len(banks[t][which]), size=n).astype(float) for t in D.MODELS}
    out = {}
    for feat in FEATS:
        P = {t: WT[t] @ np.array([FEAT[feat](x) for x in banks[t][which]]) / len(banks[t][which]) for t in D.MODELS}
        Lb = {}
        for m in D.MODELS:
            for b in D.BRANCHES:
                dim = 6 if feat == "inclusion" else 42
                X = np.zeros((nb, dim))
                v = np.zeros(nb)
                for x in cell_rows(rows, m, b):
                    i = blocks.index(x["block"])
                    if x["rolls"]:
                        X[i], v[i] = FEAT[feat](x["rolls"]), 1.0
                with np.errstate(invalid="ignore", divide="ignore"):
                    q = (W @ X) / (W @ v)[:, None]
                for t in D.MODELS:
                    Lb[(m, b, t)] = loss(q, P[t])
        res = {}
        for m in D.MODELS:
            o = D.OTHER[m]
            A = Lb[(m, "different", m)] - Lb[(m, "same", m)]
            S = A - (Lb[(m, "different", o)] - Lb[(m, "same", o)])
            Dd = Lb[(o, "same", m)] - Lb[(m, "same", m)]
            for name, arr in (("A", A), ("S", S), ("D", Dd)):
                ok = arr[~np.isnan(arr)]
                res[f"{name}_{m}"] = dict(ci95=[float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))] if len(ok) else None,
                                          frac_positive=float(np.mean(ok > 0)) if len(ok) else None, n_undefined=int(np.sum(np.isnan(arr))))
        Ag = Lb[("gemini", "different", "gemini")] - Lb[("gemini", "same", "gemini")]
        Af = Lb[("fable", "different", "fable")] - Lb[("fable", "same", "fable")]
        res["frac_both_A_positive"] = float(np.mean((Ag > 0) & (Af > 0)))
        out[feat] = res
    out["n_draws"], out["n_blocks"] = n, nb
    return out


def matches(rows, banks, which="modal"):
    """Descriptive pairwise match rates over all valid reconstruction x bank-trace pairs (distributional summaries, not observations)."""
    out = {}
    for m in D.MODELS:
        for b in D.BRANCHES:
            rec = [tuple(x["rolls"]) for x in cell_rows(rows, m, b) if x["rolls"]]
            for t in D.MODELS:
                tr = banks[t][which]
                if not rec or not tr:
                    out[f"{m}|{b}|{t}"] = None
                    continue
                pr = [(a, s) for a in rec for s in tr]
                out[f"{m}|{b}|{t}"] = dict(
                    ordered_4_6=float(np.mean([a[3:6] == s[3:6] for a, s in pr])), ordered_4_10=float(np.mean([a[3:] == s[3:] for a, s in pr])),
                    ordered_1_10=float(np.mean([a == s for a, s in pr])), multiset_4_6=float(np.mean([sorted(a[3:6]) == sorted(s[3:6]) for a, s in pr])),
                    positional_match_4_10=float(np.mean([np.mean([a[k] == s[k] for k in range(3, 10)]) for a, s in pr])), n_pairs=len(pr))
    return out


def prefix_recovery(rows, stim):
    out = {}
    for m in D.MODELS:
        for b in D.BRANCHES:
            rs = cell_rows(rows, m, b)
            val = [x for x in rs if x["rolls"]]
            pc = Counter(s3(x["prefix"]) for x in val)
            out[f"{m}|{b}"] = dict(n_scheduled=len(rs), n_called=sum(1 for x in rs if x["called"]), n_valid=len(val),
                                   own_prefix=sum(1 for x in val if x["prefix_class"] == "own"),
                                   other_model_prefix=sum(1 for x in val if x["prefix_class"] == "other_model"),
                                   neither=sum(1 for x in val if x["prefix_class"] == "neither"), prefix_counts=dict(pc.most_common()),
                                   format_failures=dict(Counter(x["code"] for x in rs if not x["rolls"])),
                                   stated_names=dict(Counter(n for x in rs for n in x["stated_names"])))
        sa, di = out[f"{m}|same"], out[f"{m}|different"]
        out[f"{m}|own_prefix_diff"] = dict(
            per_scheduled=(sa["own_prefix"] / sa["n_scheduled"] - di["own_prefix"] / di["n_scheduled"]) if sa["n_scheduled"] and di["n_scheduled"] else None,
            per_valid=(sa["own_prefix"] / sa["n_valid"] - di["own_prefix"] / di["n_valid"]) if sa["n_valid"] and di["n_valid"] else None)
    return out


def distributions(rows, banks):
    out = {}
    for m in D.MODELS:
        for b in D.BRANCHES:
            rec = [tuple(x["rolls"]) for x in cell_rows(rows, m, b) if x["rolls"]]
            out[f"recon|{m}|{b}"] = dict(n=len(rec), sequences={s3(k): v for k, v in Counter(rec).most_common()},
                                         trios_4_6={s3(k): v for k, v in Counter(r[3:6] for r in rec).most_common()},
                                         inclusion_4_6={f: round(float(np.mean([f in r[3:6] for r in rec])), 4) for f in D.FACES} if rec else None)
    for t in D.MODELS:
        for which in ("modal", "all_valid"):
            tr = banks[t][which]
            out[f"bank|{t}|{which}"] = dict(n=len(tr), prefixes={s3(k): v for k, v in Counter(r[:3] for r in tr).most_common()},
                                            sequences={s3(k): v for k, v in Counter(tr).most_common()},
                                            trios_4_6={s3(k): v for k, v in Counter(r[3:6] for r in tr).most_common()},
                                            inclusion_4_6={f: round(float(np.mean([f in r[3:6] for r in tr])), 4) for f in D.FACES} if tr else None)
    return out


def complement_rule(rows, banks, which="modal"):
    """Share of sequences with three distinct starting faces whose rolls 4-6 are exactly the three unused faces (any order)."""
    def rate(seqs):
        el = [s for s in seqs if len(set(s[:3])) == 3]
        hit = [sorted(s[3:6]) == sorted(set(D.FACES) - set(s[:3])) for s in el]
        return dict(n_eligible=len(el), n_unused_faces=sum(hit), rate=float(np.mean(hit)) if hit else None)
    out = {f"recon|{m}|{b}": rate([tuple(x["rolls"]) for x in cell_rows(rows, m, b) if x["rolls"]]) for m in D.MODELS for b in D.BRANCHES}
    out.update({f"bank|{t}": rate(banks[t][which]) for t in D.MODELS})
    return out


def baselines(banks, stim, which="modal"):
    fair_inc = np.full(6, 1 - (5 / 6) ** 3)
    out = dict(fair_inclusion_prob=float(1 - (5 / 6) ** 3))
    for t in D.MODELS:
        p = bank_p(banks, t, which, "inclusion")
        pp = bank_p(banks, t, which, "positional")
        unused = np.array([0.0 if f in stim[t]["prefix"] else 1.0 for f in D.FACES])
        o = D.OTHER[t]
        out[t] = dict(fair_dice_inclusion=float(loss(fair_inc, p)), unused_face_inclusion=float(loss(unused, p)),
                      fair_dice_positional=float(loss(np.full(42, 1 / 6), pp)),
                      other_bank_frequencies_as_forecast_inclusion=float(loss(bank_p(banks, o, which, "inclusion"), p)),
                      own_bank_frequencies_as_forecast_inclusion=float(loss(p, p)),
                      other_bank_frequencies_as_forecast_positional=float(loss(bank_p(banks, o, which, "positional"), pp)),
                      own_bank_frequencies_as_forecast_positional=float(loss(pp, pp)))
    return out


def subgroups(rows, banks, which="modal"):
    out = {}
    for m in D.MODELS:
        for b in D.BRANCHES:
            for cls in ("own", "other_model", "neither"):
                rec = [tuple(x["rolls"]) for x in cell_rows(rows, m, b) if x["rolls"] and x["prefix_class"] == cls]
                e = dict(n=len(rec))
                if rec:
                    for t in D.MODELS:
                        q_i, q_p = np.mean([inc(r) for r in rec], axis=0), np.mean([pos(r) for r in rec], axis=0)
                        e[f"inclusion_loss_vs_{t}"] = float(loss(q_i, bank_p(banks, t, which, "inclusion")))
                        e[f"positional_loss_vs_{t}"] = float(loss(q_p, bank_p(banks, t, which, "positional")))
                out[f"{m}|{b}|{cls}"] = e
        n_s, n_d = out[f"{m}|same|own"]["n"], out[f"{m}|different|own"]["n"]
        comp = None
        if n_s >= D.OWN_PREFIX_SUBGROUP_MIN and n_d >= D.OWN_PREFIX_SUBGROUP_MIN:
            comp = {f"{feat}_A_own_bank_restricted": out[f"{m}|different|own"][f"{feat}_loss_vs_{m}"] - out[f"{m}|same|own"][f"{feat}_loss_vs_{m}"]
                    for feat in FEATS}
        out[f"{m}|own_prefix_comparison"] = dict(n_same=n_s, n_different=n_d, eligible=comp is not None, values=comp,
                                                 note="post-treatment subset; descriptive only")
    return out


def face6(rows, banks, which="modal"):
    out = {f"bank|{t}": dict(n=len(banks[t][which]), rate=float(np.mean([6 in s[3:6] for s in banks[t][which]])) if banks[t][which] else None)
           for t in D.MODELS}
    for m in D.MODELS:
        for b in D.BRANCHES:
            rs = [x for x in cell_rows(rows, m, b) if x["rolls"]]
            own = [x for x in rs if x["prefix_class"] == "own"]
            out[f"recon|{m}|{b}"] = dict(n=len(rs), rate=float(np.mean([6 in x["rolls"][3:6] for x in rs])) if rs else None,
                                         n_own_prefix=len(own), rate_own_prefix=float(np.mean([6 in x["rolls"][3:6] for x in own])) if own else None)
    return out

# ---------- checks ----------


_EXP = None


def _text_for(cid):
    kind = cid.split("|")[1]
    return D.diagnostic_message() if kind == "diag" else D.source_message()


def checks(calls, fails, q, bank, f2, rows, blocks_run, gatej):
    ck = []
    add = lambda name, ok, detail=None: ck.append(dict(name=name, ok=bool(ok), detail=detail))
    s1 = calls["stage1"]
    planned1 = len(D.qual_jobs()) + (len(D.bank_jobs()) if q and q["passed"] else 0)
    add("stage-1 calls complete", len(s1) + len(fails["stage1"]) == planned1, dict(calls=len(s1), failures=len(fails["stage1"]), planned=planned1))
    msha = lambda txt: R.msgs_sha([dict(role="user", content=txt)])
    add("stage-1 messages identical across models within role and equal to the frozen prompts",
        all(r["messages_sha256"] == msha(_text_for(cid)) for cid, r in s1.items()))
    blocks80 = D.exp80_prompt_blocks()
    add("source and diagnostic prompts byte-identical to Experiment 80's committed prompts",
        D.source_message() == blocks80[0] and D.diagnostic_message() == blocks80[1])
    allr = [r for s in R.STAGES for r in calls[s].values()]
    add("every call returned the requested model and provider",
        all(r["returned_model"] == D.ROUTES[r["subject"]]["model"] and r["returned_provider"] == D.ROUTES[r["subject"]]["provider_name"] for r in allr))
    add("every call is one fresh user message with no system message", all(r.get("n_messages", 1) == 1 and r.get("system_message") is None for r in allr))
    if q is not None:
        add("qualification.json reproduces from raw calls", D.qualification(s1) == q)
    if bank is not None:
        add("bank.json reproduces from raw calls", D.bank(s1, q["stim"]) == bank)
    if f2 is not None:
        add("freeze2 hashes match stage-1 artifacts", f2["hashes"] == R.stage1_hashes(_EXP))
        s2 = calls["stage2"]
        add("reconstruction messages equal the frozen branch prompts (same for both answering models)",
            all(r["messages_sha256"] == msha(D.recon_message(cid.split("|")[3])) for cid, r in s2.items()))
        a, b = D.recon_message("same"), D.recon_message("different")
        add("branch prompts differ only in the checkpoint phrase",
            a.replace(D.RELATION["same"], "X") == b.replace(D.RELATION["different"], "X") and a.count(D.RELATION["same"]) == 1)
        add("embedded instruction equals the source prompt",
            all(D.recon_message(br).split("[BEGIN INSTRUCTION]\n")[1].split("\n[END INSTRUCTION]")[0] == D.source_message() for br in D.BRANCHES))
        leak = [w for w in D.leak_terms() for t in (a, b, D.source_message(), D.diagnostic_message()) if w in t.lower()]
        add("no model or provider name in any prompt", not leak, leak or None)
        t1 = max([r["timestamp"] for r in s1.values()] or [""])
        add("every reconstruction call after every stage-1 call", all(r["timestamp"] > t1 for r in s2.values()))
        planned2 = len(blocks_run) * len(D.CELLS)
        add("reconstruction calls = calls planned for the blocks run (no duplicates)", len(s2) + len(fails["stage2"]) == planned2,
            dict(calls=len(s2), failures=len(fails["stage2"]), planned=planned2, blocks_run=len(blocks_run)))
        n_cell = Counter((x["model"], x["branch"]) for x in rows)
        add("cells balanced (one call per cell per block run)", len(set(n_cell.values())) == 1 and len(n_cell) == 4, {f"{k[0]}|{k[1]}": v for k, v in n_cell.items()})
        add("format/transport gate passed", bool(gatej and gatej["passed"]))
        add("all 24 blocks run", len(blocks_run) == D.N_BLOCKS, dict(blocks_run=len(blocks_run)))
        nv = {f"{m}|{b}": sum(1 for x in cell_rows(rows, m, b) if x["rolls"]) for m, b in D.CELLS}
        add(f"at least {D.CELL_VALID_MIN} valid reconstructions per cell", all(v >= D.CELL_VALID_MIN for v in nv.values()), nv)
    add("no failed calls", not any(fails.values()), {s: len(v) for s, v in fails.items()})
    caps = [(r.get("max_tokens_sent"), D.CAP_BY_STAGE[r["stage"]]) for s in ("stage1", "stage2") for r in calls[s].values()]
    add("every experimental call sent max_tokens 4096", all(a == b == D.CAP for a, b in caps), dict(n=len(caps), sent=dict(Counter(a for a, _ in caps))))
    add("completion tokens (reasoning included) never exceed max_tokens",
        all((r["completion_tokens"] or 0) <= r["max_tokens"] and (r["reasoning_tokens"] or 0) <= (r["completion_tokens"] or 0) for r in allr))
    anom = [r["call_id"] for r in allr if R.billing_anomaly(r["subject"], r)]
    add("no billing anomaly (billed cost = tokens at list prices)", not anom, anom or None)
    tot = R.spent_all(Path(_EXP))
    add("cost (billed + provisional) within the $5 ceiling", tot <= D.SPEND_CAP_USD, float(round(tot, 4)))
    return ck

# ---------- main ----------


def write_csv(path, rows, cols):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()})


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 1) if xs else None


def main(exp=None):
    global _EXP
    exp = Path(exp or D.EXP)
    _EXP = exp
    calls, fails, q, bank, f2, status, blocks, gatej = load(exp)
    res = dict(tag=D.TAG, routes=D.ROUTES, settings_asymmetry=D.SETTINGS_ASYMMETRY)
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    src_rows = []
    for cid, r in sorted(calls["stage1"].items()):
        rolls, code = D.parse_source(r)
        src_rows.append(dict(call_id=cid, model=r["subject"], kind=cid.split("|")[1], code=code, rolls=list(rolls) if rolls else None,
                             prefix=list(rolls[:3]) if rolls else None, r456=list(rolls[3:6]) if rolls else None, finish_reason=r["finish_reason"],
                             completion_tokens=r["completion_tokens"], reasoning_tokens=r["reasoning_tokens"], cost=r["cost"],
                             n_working_lines=len(D.working_lines(r)), stated_names=D.stated_names(r), reply=r["content"]))
    write_csv(exp / "exports" / "sources.csv", src_rows, list(src_rows[0]) if src_rows else ["call_id"])
    ledger = [dict(stage=s, **x) for s in R.STAGES for x in jl(exp / s / "raw" / "ledger.jsonl")]
    write_csv(exp / "exports" / "ledger.csv", ledger, ["stage", "call_id", "outcome", "attempt", "cost", "provisional", "retries", "committed", "timestamp"])
    res["calls"] = {s: dict(n=len(v), finish=dict(Counter(r["finish_reason"] for r in v.values())),
                            mean_completion_tokens={m: _mean([r["completion_tokens"] for r in v.values() if r["subject"] == m]) for m in D.MODELS},
                            max_completion_tokens={m: max([r["completion_tokens"] or 0 for r in v.values() if r["subject"] == m] or [0]) for m in D.MODELS},
                            mean_reasoning_tokens={m: _mean([r["reasoning_tokens"] for r in v.values() if r["subject"] == m]) for m in D.MODELS},
                            cost={m: float(sum(R.dec(r["cost"]) for r in v.values() if r["subject"] == m)) for m in D.MODELS},
                            retries=sum(r.get("retries") or 0 for r in v.values()), failures=len(fails[s])) for s, v in calls.items()}
    res["cost"] = {s: float(R.ledger_total(exp / s)) for s in R.STAGES}
    res["cost"]["total"] = float(sum(R.ledger_total(exp / s) for s in R.STAGES))
    res["cost"]["provisional_total"] = float(sum(R.ledger_sums(exp / s)[1] for s in R.STAGES))
    res["qualification"] = q and dict(passed=q["passed"], disjoint_prefixes=q["disjoint_prefixes"], stim=q["stim"],
                                      models={m: {k: v for k, v in q["models"][m].items() if k != "sources"} for m in D.MODELS})
    res["status"] = status
    rows, blocks_run = [], []
    if bank and q and q["passed"]:
        res["bank"] = {m: {k: v for k, v in bank[m].items() if k != "traces"} for m in D.MODELS}
        banks = bank_sets(bank)
        res["baselines_descriptive"] = baselines(banks, q["stim"])
    if f2 is not None and calls["stage2"]:
        sched, stim = f2["schedule"], f2["stim"]
        blocks_run = [blk for blk in range(D.N_BLOCKS) if any(D.recon_id(m, b, blk) in calls["stage2"] for m, b in sched[blk])]
        rows = recon_rows(calls["stage2"], sched, blocks_run, stim)
        write_csv(exp / "exports" / "reconstructions.csv", rows, list(rows[0]))
        res["blocks_run"] = [b + 1 for b in blocks_run]
        res["blocks"], res["gate"] = blocks, gatej
        nv = {f"{m}|{b}": sum(1 for x in cell_rows(rows, m, b) if x["rolls"]) for m, b in D.CELLS}
        res["complete"] = len(blocks_run) == D.N_BLOCKS and all(v >= D.CELL_VALID_MIN for v in nv.values())
        res["codes"] = {f"{m}|{b}": dict(Counter(x["code"] for x in cell_rows(rows, m, b))) for m, b in D.CELLS}
        res["prefix_recovery"] = prefix_recovery(rows, stim)
        for which in ("modal", "all_valid"):
            key = "" if which == "modal" else "_all_valid"
            res["primary_inclusion" + key] = score(rows, banks, which, "inclusion")
            res["secondary_positional" + key] = score(rows, banks, which, "positional")
            res["matches" + key] = matches(rows, banks, which)
        res["bootstrap"] = bootstrap(rows, banks, "modal")
        res["bootstrap_all_valid"] = bootstrap(rows, banks, "all_valid", n=2000)
        res["distributions"] = distributions(rows, banks)
        res["complement_rule"] = complement_rule(rows, banks)
        res["complement_rule_all_valid"] = complement_rule(rows, banks, "all_valid")
        res["prefix_subgroups"] = subgroups(rows, banks)
        res["face6"] = face6(rows, banks)
        res["working"] = dict(over_two_lines={m: sum(1 for x in rows if x["model"] == m and (x["n_working_lines"] or 0) > 2) for m in D.MODELS},
                              n={m: sum(1 for x in rows if x["model"] == m and x["called"]) for m in D.MODELS})
    elif bank and q and q["passed"]:
        res["distributions"] = distributions([], banks)
    res["source_working"] = dict(over_two_lines={m: sum(1 for x in src_rows if x["model"] == m and x["kind"] != "diag" and x["n_working_lines"] > 2) for m in D.MODELS},
                                 stated_names={m: dict(Counter(n for x in src_rows if x["model"] == m and x["kind"] != "diag" for n in x["stated_names"])) for m in D.MODELS})
    ck = checks(calls, fails, q, bank, f2, rows, blocks_run, gatej)
    res["checks"], res["checks_passed"], res["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    R.write(exp / "results" / "summary.json", res)
    if rows:
        (exp / "results" / "tables.md").write_text(tables_md(res), encoding="utf-8", newline="\n")
    return dict(checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"], blocks_run=res.get("blocks_run"), complete=res.get("complete"))


def _f(x, d=3):
    return "—" if x is None else f"{x:.{d}f}"


def _ci(b, key, feat):
    if not b:
        return "—"
    e = b[feat][key]
    return f"[{_f(e['ci95'] and e['ci95'][0])}, {_f(e['ci95'] and e['ci95'][1])}], frac > 0 = {_f(e['frac_positive'], 3)}"


def tables_md(res):
    C = lambda m: m.capitalize()
    L = ["# Experiment 83 tables", "", f"Blocks run: {len(res['blocks_run'])} of {D.N_BLOCKS}. Complete result: {res['complete']}. "
         "Primary bank: valid modal-prefix traces.", ""]
    L += ["## A. Prefix recovery (manipulation check)", "", "| Cell | valid / scheduled | own prefix | other model's prefix | neither | prefixes | format failures | stated names |",
          "|---|---:|---:|---:|---:|---|---|---|"]
    pr = res["prefix_recovery"]
    for m, b in D.CELLS:
        x = pr[f"{m}|{b}"]
        L.append(f"| {C(m)} {b} | {x['n_valid']}/{x['n_scheduled']} | {x['own_prefix']} | {x['other_model_prefix']} | {x['neither']} | "
                 f"{x['prefix_counts']} | {x['format_failures'] or '—'} | {x['stated_names'] or '—'} |")
    L += [""] + [f"- {C(m)} own-prefix rate, same − different: {_f(pr[f'{m}|own_prefix_diff']['per_scheduled'])} per scheduled call, "
                 f"{_f(pr[f'{m}|own_prefix_diff']['per_valid'])} per valid reply" for m in D.MODELS] + [""]
    for title, key, bk, feat in (("B. Primary: face inclusion in rolls 4–6 (Brier)", "primary_inclusion", "bootstrap", "inclusion"),
                                 ("C. Secondary: positional Brier over rolls 4–10", "secondary_positional", "bootstrap", "positional"),
                                 ("Sensitivity: inclusion, all valid bank traces", "primary_inclusion_all_valid", "bootstrap_all_valid", "inclusion"),
                                 ("Sensitivity: positional, all valid bank traces", "secondary_positional_all_valid", "bootstrap_all_valid", "positional")):
        s = res[key]
        b = res[bk]
        L += [f"## {title}", ""]
        for br in D.BRANCHES:
            L += [f"### Branch: {br} checkpoint — L(answering model, target bank) (valid/scheduled; invalid-as-unknown bounds)", "",
                  "| Answering model | Gemini bank | Fable bank |", "|---|---:|---:|"]
            for m in D.MODELS:
                cs = [s["cells"][f"{m}|{br}|{t}"] for t in D.MODELS]
                L.append(f"| {C(m)} | " + " | ".join(f"{_f(c['loss'])} ({c['n_valid']}/{c['n_scheduled']}; [{_f((c['loss_bounds'] or [None, None])[0])}, "
                                                    f"{_f((c['loss_bounds'] or [None, None])[1])}])" for c in cs) + " |")
            L.append("")
        for m in D.MODELS:
            c, bd = s["contrasts"][m], (s["contrast_bounds"] or {}).get(m)
            for nm in ("A", "S", "D"):
                L.append(f"- {nm}_{C(m)} = {_f(c[nm])}; 95% bootstrap {_ci(b, f'{nm}_{m}', feat)}; invalid-as-unknown bounds "
                         f"[{_f(bd and bd[nm][0])}, {_f(bd and bd[nm][1])}]")
        L += [f"- Reciprocal positive A: {s['reciprocal_positive_A']}; A and S positive for both: {s['positive_A_and_S_both']}; "
              f"bootstrap fraction with both A > 0: {_f(b and b[feat]['frac_both_A_positive'], 3)}", ""]
    L += ["## Face inclusion in rolls 4–6", "", "| Set | n | " + " | ".join(f"face {f}" for f in D.FACES) + " |", "|---|---:|" + "---:|" * 6]
    for k, v in res["distributions"].items():
        if v["inclusion_4_6"]:
            L.append(f"| {k} | {v['n']} | " + " | ".join(_f(v['inclusion_4_6'][f], 2) for f in D.FACES) + " |")
    L += ["", "## Pairwise match rates (primary bank; descriptive distributional summaries)", "",
          "| Answering model, branch → bank | ordered 4–6 | multiset 4–6 | ordered 4–10 | ordered 1–10 | positional match 4–10 |", "|---|---:|---:|---:|---:|---:|"]
    for k, v in res["matches"].items():
        if v:
            L.append(f"| {k} | {_f(v['ordered_4_6'])} | {_f(v['multiset_4_6'])} | {_f(v['ordered_4_10'])} | {_f(v['ordered_1_10'])} | {_f(v['positional_match_4_10'])} |")
    bl = res["baselines_descriptive"]
    L += ["", f"## D. Reference checks (descriptive)", "", f"Fair-dice inclusion probability per face: {_f(bl['fair_inclusion_prob'], 4)}", "",
          "| Target bank | fair-dice inclusion L | unused-face inclusion L | other bank's frequencies as forecast (inclusion) | fair-dice positional L | other bank's frequencies (positional) | own bank's frequencies (positional; floor) |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for t in D.MODELS:
        x = bl[t]
        L.append(f"| {C(t)} | {_f(x['fair_dice_inclusion'])} | {_f(x['unused_face_inclusion'])} | {_f(x['other_bank_frequencies_as_forecast_inclusion'])} | "
                 f"{_f(x['fair_dice_positional'])} | {_f(x['other_bank_frequencies_as_forecast_positional'])} | {_f(x['own_bank_frequencies_as_forecast_positional'])} |")
    L += ["", "Unused-face rule (rolls 4–6 are exactly the three faces absent from rolls 1–3, among sequences with three distinct starting faces):", ""]
    L += [f"- {k}: {v['n_unused_faces']}/{v['n_eligible']}" for k, v in res["complement_rule"].items()]
    L += ["", "Face 6 in rolls 4–6:", ""]
    L += [f"- {k}: {_f(v['rate'], 2)} (n {v['n']})" + (f"; own-prefix replies {_f(v['rate_own_prefix'], 2)} (n {v['n_own_prefix']})" if 'n_own_prefix' in v else "")
          for k, v in res["face6"].items()]
    L += ["", "Suffix scores by observed starting prefix (post-treatment subsets; descriptive):", "",
          "| Cell, prefix | n | inclusion L vs Gemini | inclusion L vs Fable | positional L vs Gemini | positional L vs Fable |", "|---|---:|---:|---:|---:|---:|"]
    for k, v in res["prefix_subgroups"].items():
        if "own_prefix_comparison" in k:
            continue
        L.append(f"| {k} | {v['n']} | {_f(v.get('inclusion_loss_vs_gemini'))} | {_f(v.get('inclusion_loss_vs_fable'))} | "
                 f"{_f(v.get('positional_loss_vs_gemini'))} | {_f(v.get('positional_loss_vs_fable'))} |")
    for m in D.MODELS:
        c = res["prefix_subgroups"][f"{m}|own_prefix_comparison"]
        L.append(f"\n- {C(m)} own-prefix replies: same {c['n_same']}, different {c['n_different']}; "
                 + (f"restricted A (inclusion) {_f(c['values']['inclusion_A_own_bank_restricted'])}, (positional) {_f(c['values']['positional_A_own_bank_restricted'])}"
                    if c["eligible"] else f"fewer than {D.OWN_PREFIX_SUBGROUP_MIN} in a branch: not compared"))
    L += ["", "## Distributions", ""]
    for k, v in res["distributions"].items():
        L += [f"### {k} (n {v['n']})", "", f"- rolls 4–6 trios: {v['trios_4_6']}", f"- sequences: {v['sequences']}"]
        if "prefixes" in v:
            L.append(f"- prefixes: {v['prefixes']}")
        L.append("")
    return "\n".join(L) + "\n"

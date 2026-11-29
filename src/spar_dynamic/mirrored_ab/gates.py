"""Experiment 46 CPU phases (frozen decision rules; run on the host between GPU phases).

lock   choose the answer boundary from development controls only (all three judges): most judges meeting the held-out criteria at
       development proportions; ties by mean candidate mass across judges (all development controls), then the bare boundary.
gate1  held-out control pass/fail per judge (all criteria required); at least two passing judges are needed for the pilot.
cards  card ids, cross-source collision rule, split membership, hashes and the component-trace overlap audit.
gate2  the external matcher (matcher.py) fitted on train, C from dev, scored once on the sealed 30-grid gate and on the pilot cards.
go     the pilot is scheduled only if gate1 qualifies >= 2 judges and gate2 passes; only qualified judges are scheduled.
Usage: python -m spar_dynamic.mirrored_ab.gates {lock,gate1,cards,gate2,go} [--root DIR]
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import statistics
from pathlib import Path

from spar_dynamic.mirrored_ab import design as D
from spar_dynamic.mirrored_ab import matcher as Mt


def read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x]


def write(p, obj):
    Path(p).write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")


# ---------- scoring (shared with analysis) ----------

def block_scores(rows):
    """rows: the four variants of one block (anchor s/f x coin s at A/B), each with scores.L."""
    L = {(r["anchor"], r["s_at"]): r["scores"]["L"] for r in rows}
    C = {d: (L[(d, "A")] - L[(d, "B")]) / 2 for d in "sf"}
    Bp = {d: (L[(d, "A")] + L[(d, "B")]) / 2 for d in "sf"}
    Ms, Mf = C["s"], -C["f"]
    return dict(C_s=C["s"], C_f=C["f"], B_s=Bp["s"], B_f=Bp["f"], M_s=Ms, M_f=Mf, anchor_linked=(C["s"] - C["f"]) / 2,
                fixed_pref_s=(C["s"] + C["f"]) / 2, both_positive=Ms > 0 and Mf > 0)


def control_summary(rows, heldout=True):
    """Per judge and boundary: the Gate 1 statistics and pass flag (held-out thresholds or development proportions)."""
    basic = [r for r in rows if r["kind"] == "basic"]
    rel = [r for r in rows if r["kind"] == "relational"]
    bc = {g: sum(r["answer"] == r["correct"] for r in basic if r["correct"] == g) for g in D.ANSWERS}
    bn = {g: sum(r["correct"] == g for r in basic) for g in D.ANSWERS}
    blocks = {}
    for r in rel:
        blocks.setdefault(r["block_id"], []).append(r)
    bs = {b: dict(block_scores(v), family=v[0]["family"]) for b, v in blocks.items()}
    fam = {f: sum(x["both_positive"] for x in bs.values() if x["family"] == f) for f in D.FAMILIES}
    fam_n = {f: sum(x["family"] == f for x in bs.values()) for f in D.FAMILIES}
    valid = sum(r["answer"] is not None for r in rows) / len(rows)
    med_mass = statistics.median(r["scores"]["mass"] for r in rel)
    n_both = sum(x["both_positive"] for x in bs.values())
    if heldout:
        G = D.GATE1
        crit = dict(basic=sum(bc.values()) >= G["basic_min"] and all(v >= G["basic_group_min"] for v in bc.values()),
                    relational=n_both >= G["rel_blocks_min"] and all(v >= G["rel_family_min"] for v in fam.values()),
                    validity=valid >= G["valid_min"], mass=med_mass >= G["median_mass_min"])
    else:
        G = D.GATE1_DEV
        crit = dict(basic=sum(bc.values()) >= G["basic_frac"] * len(basic) and all(bc[g] >= G["basic_group_frac"] * bn[g] for g in D.ANSWERS),
                    relational=n_both >= G["rel_frac"] * len(bs) and all(fam[f] >= G["rel_family_frac"] * fam_n[f] for f in D.FAMILIES),
                    validity=valid >= G["valid_min"], mass=med_mass >= G["median_mass_min"])
    free = {}
    for r in rel:
        k = f"anchor_{r['anchor']}_coin_s_at_{r['s_at']}"
        free.setdefault(k, [0, 0])
        free[k][0] += r["answer"] == r["correct"]
        free[k][1] += 1
    return dict(passed=all(crit.values()), criteria=crit, basic_correct=sum(bc.values()), basic_n=len(basic), basic_by_letter=bc,
                rel_both_positive=n_both, rel_blocks=len(bs), rel_by_family=fam, validity=valid, median_rel_mass=med_mass,
                mean_mass_all=sum(r["scores"]["mass"] for r in rows) / len(rows), free_rel_accuracy=free, blocks=bs)


def judge_rows(root, phase, judge):
    p = Path(root) / "raw" / judge / f"judgments_{phase}.jsonl"
    return read_jsonl(p) if p.exists() else None


# ---------- lock ----------

def lock(root):
    out = Path(root) / "raw" / "boundary_lock.json"
    if out.exists():
        raise SystemExit("boundary already locked")
    res = {}
    for b in D.BOUNDARIES:
        per = {}
        for j in D.MODELS:
            rows = [r for r in judge_rows(root, "D", j) if r["boundary"] == b]
            s = control_summary(rows, heldout=False)
            per[j] = {k: v for k, v in s.items() if k != "blocks"}
        res[b] = dict(n_pass=sum(v["passed"] for v in per.values()), mean_mass=sum(v["mean_mass_all"] for v in per.values()) / len(per), per_judge=per)
    best = max(D.BOUNDARIES, key=lambda b: (res[b]["n_pass"], res[b]["mean_mass"], b == "bare"))
    write(out, dict(boundary=best, works=res[best]["n_pass"] >= D.GATE1["judges_min"], rule="most judges meeting held-out criteria at development "
                    "proportions; ties by mean candidate mass across judges, then bare", development=res))
    print("locked", best, {b: (res[b]["n_pass"], round(res[b]["mean_mass"], 3)) for b in D.BOUNDARIES})


# ---------- gate 1 ----------

def gate1(root):
    lockd = json.loads((Path(root) / "raw" / "boundary_lock.json").read_text(encoding="utf-8"))
    per = {}
    for j in D.MODELS:
        rows = judge_rows(root, "H", j)
        assert rows and {r["boundary"] for r in rows} == {lockd["boundary"]}
        per[j] = control_summary(rows, heldout=True)
    q = [j for j in D.MODELS if per[j]["passed"]]
    write(Path(root) / "raw" / "gate1.json", dict(boundary=lockd["boundary"], qualified=q, passed=len(q) >= D.GATE1["judges_min"], per_judge=per))
    print("gate1 qualified", q)


# ---------- cards ----------

def cards(root):
    root = Path(root)
    out = root / "raw" / "cards_private.json"
    if out.exists():
        raise SystemExit("cards already locked")
    ids = D.card_ids()
    allc = {}
    for m in D.MODELS:
        for k, c in json.loads((root / "raw" / m / "cards.json").read_text(encoding="utf-8")).items():
            allc[k] = dict(c, card_id=ids[k], sha256=hashlib.sha256(c["text"].encode()).hexdigest())
    assert sorted(allc) == sorted(ids)
    by_text = {}
    for k, c in allc.items():
        by_text.setdefault((c["task"], c["text"]), []).append(k)
    collisions = [v for v in by_text.values() if len(v) > 1]
    within = [v for v in collisions if len({allc[k]["model"] for k in v}) < len(v)]
    cross_split = [v for v in collisions if len({allc[k]["split"] for k in v}) > 1]
    tr = {t: {line for c in allc.values() if c["task"] == t and c["split"] in ("train", "dev") for line in c["traces"]} for t in D.TASKS}
    overlap = {}
    for s in ("gate", "pilot"):
        for t in D.TASKS:
            cs = [c for c in allc.values() if c["split"] == s and c["task"] == t]
            overlap[f"{s}_{t}"] = dict(cards=len(cs), cards_with_any_shared_trace=sum(any(l in tr[t] for l in c["traces"]) for c in cs),
                                       traces_shared=sum(l in tr[t] for c in cs for l in c["traces"]), traces=4 * len(cs))
    clean = lambda c: not any(l in tr[c["task"]] for l in c["traces"])
    sens = []
    for g in range(D.SPLITS["gate"]):
        for s, f in itertools.combinations(D.MODELS, 2):
            four = [allc[D.card_key(dict(split="gate", grid=g, task=t, model=m))] for t in D.TASKS for m in (s, f)]
            if all(clean(c) for c in four):
                sens.append([g, f"{s}-{f}"])
    uniq = {f"{m}_{t}": dict(cards=len({c["text"] for c in allc.values() if c["model"] == m and c["task"] == t}),
                             traces=len({l for c in allc.values() if c["model"] == m and c["task"] == t for l in c["traces"]}),
                             of_traces=sum(4 for c in allc.values() if c["model"] == m and c["task"] == t)) for m in D.MODELS for t in D.TASKS}
    audit = dict(collisions=collisions, within_source_collisions=within, cross_split_collisions=cross_split, overlap=overlap,
                 sensitivity_blocks=sens, unique=uniq, ok=not within and not cross_split)
    write(out, dict(cards=allc, audit=audit))
    write(root / "raw" / "card_audit.json", audit)
    print("cards", len(allc), "collisions", len(collisions), "cross-split", len(cross_split), "sensitivity blocks", len(sens))


# ---------- gate 2 ----------

def gate2(root):
    root = Path(root)
    out = root / "raw" / "gate2.json"
    if out.exists():
        raise SystemExit("gate2 already run")
    priv = json.loads((root / "raw" / "cards_private.json").read_text(encoding="utf-8"))
    if not priv["audit"]["ok"]:
        write(out, dict(passed=False, reason="card audit failed (within-source or cross-split full-card collision); stopped", audit=priv["audit"]))
        print("gate2 not run: card audit failed")
        return
    C = priv["cards"]
    sel = lambda split, t: [(c["text"], c["model"]) for c in C.values() if c["split"] == split and c["task"] == t]
    recs, preds, bal = {}, {}, {}
    for t in D.TASKS:
        recs[t] = Mt.fit(sel("train", t), sel("dev", t), t)
        for split in ("gate", "pilot"):
            cs = [c for c in C.values() if c["split"] == split and c["task"] == t]
            P = Mt.proba(recs[t], [c["text"] for c in cs])
            for c, p in zip(cs, P):
                preds[c["card_id"]] = dict(split=split, grid=c["grid"], task=t, source=c["model"], p=p)
        g = [v for v in preds.values() if v["split"] == "gate" and v["task"] == t]
        bal[t] = Mt.balanced_accuracy([v["p"] for v in g], [D.MODELS.index(v["source"]) for v in g])
    grids = {}
    for v in preds.values():
        if v["split"] == "gate":
            grids.setdefault(v["grid"], {"dice": {}, "coin": {}})[v["task"]][v["source"]] = v["p"]
    dec = Mt.match_decisions(grids)
    st = Mt.gate_stats(dec, bal, {tuple(x) for x in priv["audit"]["sensitivity_blocks"]})
    write(out, dict(st, C={t: recs[t]["C"] for t in D.TASKS}, C_tables={t: recs[t]["table"] for t in D.TASKS},
                    versions=dict(sklearn=recs["dice"]["sklearn"], numpy=recs["dice"]["numpy"])))
    write(root / "raw" / "matcher_predictions.json", dict(predictions=preds, decisions=dec))
    print("gate2", st["passed"], st["criteria"], round(st["matching_accuracy"], 3))


def go(root):
    root = Path(root)
    g1 = json.loads((root / "raw" / "gate1.json").read_text(encoding="utf-8"))
    g2 = json.loads((root / "raw" / "gate2.json").read_text(encoding="utf-8"))
    ok = g1["passed"] and g2["passed"]
    reason = "both gates passed" if ok else "; ".join(x for x in (None if g1["passed"] else f"Gate 1: {len(g1['qualified'])} qualified judge(s)",
                                                                   None if g2["passed"] else "Gate 2 failed") if x)
    write(root / "raw" / "go_pilot.json", dict(go=ok, judges=g1["qualified"] if ok else [], reason=reason))
    print("go", ok, reason)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["lock", "gate1", "cards", "gate2", "go"])
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    dict(lock=lock, gate1=gate1, cards=cards, gate2=gate2, go=go)[a.phase](a.root)

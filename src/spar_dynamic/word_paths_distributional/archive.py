"""Experiment 107c archive verification (offline). Builds the 960-record temperature-1 reference from Stage A Step 5 and 107b rotating
ternary (3R), checks every retained record against the frozen designs and raw calls, reproduces the historical A x F benchmarks, and
writes the provenance and count tables that are frozen before collection.
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths_distributional import design as C
from spar_dynamic.word_paths_distributional import reference as V
from spar_dynamic.word_paths_followup import design as F107b


def jl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def read_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def per_menu_same_display(cells):
    """Same-model minus other-model A x F agreement on identical displays, per menu: rate for each focal model (Stage A paths of that
    model against F paths of the same model, and of the two other models), averaged over the three focal models."""
    out = {}
    for m in REF.PILOT:
        diffs = []
        for i in C.MODELS:
            same, other = [0, 0], [0, 0]
            for o in REF.ORDERS:
                for j in C.MODELS:
                    for x in cells[m, o, i, "A"]:
                        for y in cells[m, o, j, "F"]:
                            if x is not None and y is not None:
                                t = same if i == j else other
                                t[0] += int(x == y)
                                t[1] += 1
            diffs.append(same[0] / same[1] - other[0] / other[1])
        out[m] = mean(diffs)
    return out


def verify(write_files=True, exp=None):
    exp = Path(exp or C.EXP)
    problems = []

    def need(ok, msg):
        if not ok:
            problems.append(msg)

    b, bases, rows, cells, h = C.build()
    dg = C.digests(b, rows, h)
    for k, v in C.EXPECTED.items():
        need(dg[k] == v, f"{k} digest {dg[k]} != expected {v}")
    same, other = V.matches(cells), V.matches(cells, True)
    need([list(x) for x in same] == [list(x) for x in C.BENCH["same"]], f"same-display benchmark {same}")
    need([list(x) for x in other] == [list(x) for x in C.BENCH["other"]], f"other-display benchmark {other}")
    pm = per_menu_same_display(cells)
    need(all(v > 0 for v in pm.values()), f"same-model advantage not positive in every menu: {pm}")

    # frozen designs and raw records
    a_man = json.loads((C.STAGE_A / "manifest.json").read_text(encoding="utf-8"))
    f_man = json.loads((C.FOLLOWUP / "manifest.json").read_text(encoding="utf-8"))
    a_rows = {r["id"]: r for r in X.schedule(b)}
    f_rows = {r["id"]: r for r in F107b.schedule(b)[0]}
    a_raw = {r["id"]: r for r in jl(C.STAGE_A / "raw" / "calls.jsonl")}
    f_raw = {r["id"]: r for r in jl(C.FOLLOWUP / "raw" / "calls.jsonl")}
    prov, excluded = [], Counter()
    for source, path, man, design, raw in [("A", C.a_csv(), a_man, a_rows, a_raw), ("F", C.f_csv(), f_man, f_rows, f_raw)]:
        for r in read_csv(path):
            keep = r["step"] == "5" if source == "A" else r["cond"] == "3R"
            if not keep:
                if source == "F" and r["prompt_sha256"] in bases:
                    excluded[f"F {r['cond']} with a Stage A Step 5 prompt hash"] += 1
                excluded[f"{source} {'step ' + r['step'] if source == 'A' else r['cond']}"] += 1
                continue
            rid = r["id"]
            m, o = bases[r["prompt_sha256"]]
            row = design.get(rid)
            rec = raw.get(rid)
            need(rid in man["id_digest"] and row is not None and man["id_digest"][rid] == X.digest(row), f"{rid}: not in the frozen design")
            need(row is not None and X.digest(row["prompt"]) == r["prompt_sha256"], f"{rid}: frozen prompt hash differs")
            need(row is not None and row["prompt"] == REF.step_prompts(b, m, o)[5], f"{rid}: frozen prompt is not Step 5 for {m}/{o}")
            need(rec is not None and not rec.get("missing") and rec["prompt_sha256"] == r["prompt_sha256"], f"{rid}: raw record missing or hash differs")
            need(rec is not None and rec["model"] == r["model"] and rec["body_sha256"] == man["body_sha256"][rid], f"{rid}: raw model or body differs")
            need(rec is not None and rec.get("returned_provider") == X.ROUTES[r["model"]]["provider_name"], f"{rid}: raw provider not pinned")
            tup, reason = X.parse(rec, 5, b[m]) if rec else (None, "missing")
            need((">".join(tup) if tup else "") == r["answer"] and reason == r["reason"], f"{rid}: reparse {tup} {reason} != {r['answer']} {r['reason']}")
            need(r["raw"] == (rec.get("content") or ""), f"{rid}: raw text differs from the raw record")
            rep = f"s5.{r['rep']}" if source == "A" else f"w{r['wave']}"
            prov.append(dict(source=source, id=rid, repetition=rep, menu=m, order=o, model=r["model"], prompt_sha256=r["prompt_sha256"],
                             response_id=rec.get("response_id") if rec else None, valid=bool(tup), reason=reason,
                             path=">".join(tup) if tup else "", type=tup[-1] if tup else "", raw=r["raw"],
                             record=f"{(C.STAGE_A if source == 'A' else C.FOLLOWUP).name}/raw/calls.jsonl#{rid}"))
    need(len(prov) == 960 and sum(p["valid"] for p in prov) == 959, f"{len(prov)} records, {sum(p['valid'] for p in prov)} valid")
    need([p["id"] for p in prov if not p["valid"]] == [V.BAD], "the only invalid record must be " + V.BAD)
    per_ref = Counter((p["menu"], p["order"], p["model"], p["source"]) for p in prov)
    need(len(per_ref) == 480 and set(per_ref.values()) == {2}, "two records per source per display per model")
    nvalid = Counter((p["menu"], p["order"], p["model"]) for p in prov if p["valid"])
    need(len(nvalid) == 240 and Counter(nvalid.values()) == {4: 239, 3: 1} and nvalid[("06", 5, "G")] == 3, f"valid paths per reference {Counter(nvalid.values())}")
    # each prompt hash -> one menu and order; F slot equals A order for that hash
    need(len(bases) == 80 and len(set(bases.values())) == 80, "prompt hashes do not map one-to-one to displays")

    counts = []
    for m in REF.PILOT:
        menu = b[m]
        types = [(p, t, v) for p in menu for t in menu[p] for v in menu[p][t]]
        for o in REF.ORDERS:
            for d in C.MODELS:
                ca = [x for x in cells[m, o, d, "A"] if x is not None]
                cf = [x for x in cells[m, o, d, "F"] if x is not None]
                n = len(ca) + len(cf)
                for p, t, v in types:
                    k = ca.count(v) + cf.count(v)
                    counts.append(dict(menu=m, order=o, model=d, place=p, thing=t, type=v, count_A=ca.count(v), count_F=cf.count(v),
                                       count=k, n_valid=n, freq=k / n))
    need(len(counts) == 240 * 27 and sum(c["count"] for c in counts) == 959, "count table size")
    out = dict(ok=not problems, problems=problems, digests=dg, expected=C.EXPECTED, benchmarks=dict(same=same, other=other),
               benchmark_rates=dict(same_display=dict(same_model=same[0][0] / same[0][1], other_models=same[1][0] / same[1][1],
                                                     difference_pp=100 * (same[0][0] / same[0][1] - same[1][0] / same[1][1])),
                                    other_display=dict(same_model=other[0][0] / other[0][1], other_models=other[1][0] / other[1][1],
                                                       difference_pp=100 * (other[0][0] / other[0][1] - other[1][0] / other[1][1]))),
               per_menu_same_display_advantage=pm, n_records=len(prov), n_valid=sum(p["valid"] for p in prov), invalid=[V.BAD],
               valid_paths_per_reference=dict(Counter(nvalid.values())), excluded_rows=dict(excluded),
               provenance_sha256=X.digest(prov), counts_sha256=X.digest(counts))
    if write_files:
        exp.mkdir(parents=True, exist_ok=True)
        for name, data in [("archive_provenance.csv", prov), ("archive_counts.csv", counts)]:
            with open(exp / name, "w", encoding="utf-8", newline="\n") as f:
                w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(data)
        (exp / "archive_check.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    return out, (b, bases, rows, cells)

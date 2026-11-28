"""Prespecified analysis for Experiment 39 (lettered die). Every readout is computed by the same functions for the archived
numeric runs (Experiments 27, 28, 29, 31, 32, 35, 38; raw files) and for the letter runs, so numeric-versus-letter comparisons use
identical arithmetic. Faces are indexed 0..5 (A <-> 1 for analysis only). Distributions are six-face-normalised over the
position-appropriate tokens; raw mass is kept beside them. Distances: Jensen-Shannon in bits; log loss: nats.
"""

from __future__ import annotations

import csv
import json
import math
import random
from pathlib import Path
from statistics import mean, median

from spar_dynamic.dice_31_32 import config as C32
from spar_dynamic.dice_bidirectional_completion import config as C29
from spar_dynamic.lettered_die import design as D

T1 = D.EXP.parent
FACES6 = range(6)
NUM = [str(i) for i in range(1, 7)]


def read_jsonl(p):
    return [json.loads(x) for x in open(p, encoding="utf-8").read().splitlines() if x]


# ---------- primitives ----------

def norm(d, keys):
    v = [math.exp(d[k]) for k in keys]
    s = sum(v)
    return s, [x / s for x in v]


def js(p, q):
    m = [(a + b) / 2 for a, b in zip(p, q)]
    kl = lambda a: sum(x * math.log2(x / y) for x, y in zip(a, m) if x > 0)
    return max(0.0, (kl(p) + kl(q)) / 2)


def nll(p, i):
    return -math.log(max(p[i], 1e-300))


def fidx(f):
    """Face -> index: digits '1'..'6' / ints 1..6 or letters 'A'..'F'."""
    s = str(f)
    return int(s) - 1 if s.isdigit() else D.LETTERS.index(s)


def top(p):
    return max(FACES6, key=lambda i: p[i])


def unused_in_block(seq_idx, pos):
    """Face indices unused so far in the six-roll block containing 1-based `pos`, given the realised sequence (indices)."""
    start = 6 * ((pos - 1) // 6)
    return [f for f in FACES6 if f not in seq_idx[start:pos - 1]]


def first_appearance(seq_idx):
    """Labels 0..5 for faces in order of first appearance among the shown sequence; unseen faces get None."""
    lab = {}
    for f in seq_idx:
        if f not in lab:
            lab[f] = len(lab)
    return lab


def boot_mean(vals, clusters, seed=D.BOOT_SEED, n=D.N_BOOT):
    by = {}
    for v, c in zip(vals, clusters):
        by.setdefault(c, []).append(v)
    keys = sorted(by)
    rng = random.Random(seed)
    bs = []
    for _ in range(n):
        flat = [v for _ in keys for v in by[keys[rng.randrange(len(keys))]]]
        bs.append(mean(flat))
    bs.sort()
    return dict(mean=mean(vals), lo=bs[int(0.025 * n)], hi=bs[int(0.975 * n) - 1], n=len(vals), clusters=len(keys))


# ---------- loaders -> common structures ----------

def load_numeric():
    """Archived numeric data in the common structures."""
    from spar_dynamic.slot_skip_ahead import design as D38
    E28, E31, E32 = C32.EXP28_MAIN, C32.EXP31, C32.EXP32
    out = dict(alphabet="numeric", s1={}, bank={}, streams={}, s3=[], s5=None)
    for m in D.MODELS:
        rows = read_jsonl(E28 / m / "raw_attempts.jsonl")
        s1 = {}
        for c in D.S28:
            r = next(x for x in rows if x["condition"] == c and x["replicate"] == 1)
            s1[c] = dict(content=r["content"], valid=bool(r.get("valid", r.get("format_valid", True))) if "valid" in r or "format_valid" in r else None,
                         steps=[norm(s["face_logprobs"], NUM) for s in r.get("digit_steps", [])])
        out["s1"][m] = s1
        bank = []
        for r in read_jsonl(D38.EXP27_CORPUS / m / "sampled.jsonl"):
            x = r["content"].split(" ")
            ok = bool(r["valid"]) and len(x) == 10
            bank.append(dict(seed=r["seed"], seq=[fidx(v) for v in x] if ok else None, steps=[norm(s["face_logprobs"], NUM)[1] for s in r["digit_steps"]] if ok else None))
        out["bank"][m] = bank
        for r in read_jsonl(E31 / "raw" / m / "streams.jsonl"):
            if r["method"] == "incremental" and r["replicate"] == 1:
                out["streams"][(r["scorer_model"], r["scorer_mode"], r["source_model"], r["source_mode"])] = dict(
                    faces=[p["authentic_face"] - 1 for p in r["positions"]], dists=[norm(p["face_logprobs"], NUM) for p in r["positions"]])
        raw = [r for r in read_jsonl(C29.MAIN / m / "raw_attempts.jsonl") if r.get("kind") == "cell"]
        tf = [r for r in read_jsonl(C29.MAIN / m / "teacher_forced.jsonl") if r["method"] == "incremental"]
        from spar_dynamic.dice_bidirectional_completion import prompts as P29
        for cid, c in P29.by_cell().items():
            if c["predictor"] != m:
                continue
            fr = sorted([r for r in raw if r["cell_id"] == cid], key=lambda r: r["replicate"])[:D.N_REP]
            t = sorted([r for r in tf if r["cell_id"] == cid], key=lambda r: r["output_step"])
            out["s3"].append(dict(predictor=m, source=c["source"], instruction=c["source_instruction"], task=c["task_type"], direction=c["direction"], k=c["k"],
                                  original=[fidx(v) for v in c["original"].split(" ")], missing_positions=c["missing_positions"],
                                  truth=[v - 1 for v in c["missing_values"]],
                                  free=[(r["content"], r["finish_reason"] == "stop" and _strict_num(r["content"], c["n_missing"])) for r in fr],
                                  tf=[norm(r["face_logprobs"], NUM) for r in t]))
    out["s5"] = load_s5_numeric()
    return out


def _strict_num(s, n):
    import re
    return bool(re.fullmatch(r"[1-6]" + r"(?: [1-6])" * (n - 1), s))


def load_s5_numeric():
    from spar_dynamic.slot_skip_ahead import design as D38
    pol = {m: read_jsonl(D38.EXP / "raw" / m / "policy.jsonl") for m in D.MODELS}
    prm = {m: read_jsonl(D38.EXP / "raw" / m / "prompts.jsonl") for m in D.MODELS}
    T = {}
    for g, rows in pol.items():
        for r in rows:
            p = tuple(int(v) - 1 for v in r["prefix"].split(" "))
            T[(g, p)] = dict(T1=norm(r["one_step"]["face_logprobs"], NUM)[1], B={fidx(x): norm(r["two_step"][x]["face_logprobs"], NUM)[1] for x in NUM})
    P = {}
    for m, rows in prm.items():
        for r in rows:
            shown = tuple(int(v) - 1 for v in r["rolls_shown"].split(" "))
            mass, f = norm(r["answer"]["face_logprobs"], NUM)
            P[(m, r["condition"], shown)] = dict(f=f, mass=mass, valid=r["final_valid"], answer=(int(r["content"]) - 1) if r["final_valid"] else None)
    src = [dict(source_id=s["source_id"], generator=s["generator"], rolls=tuple(v - 1 for v in s["rolls"])) for s in D38.sources()]
    return dict(T=T, P=P, sources=src)


def load_letters(root=None):
    root = Path(root or D.EXP)
    M = D.read_manifests(root)
    out = dict(alphabet="letters", s1={}, bank={}, streams={}, s3=[], s4=[], s4think=[], s4supp=[], alt={}, mass={})
    for m in D.MODELS:
        raw = root / "raw" / m
        A = read_jsonl(raw / "phaseA.jsonl")
        s1 = {}
        for c in D.S28:
            r = next(x for x in A if x["kind"] == "stage1" and x["item_id"] == c and x["replicate"] == 1)
            steps = [norm(r["steps"][n][form], D.LETTERS) for n, _, form in _letter_steps(r)]
            s1[c] = dict(content=r["content"], valid=r["strict_valid"], steps=steps, first=r["first"], rep2=next(
                x for x in A if x["kind"] == "stage1" and x["item_id"] == c and x["replicate"] == 2)["content"])
        out["s1"][m] = s1
        out["bank"][m] = [dict(seed=r["seed"], seq=[fidx(v) for v in r["content"].split(" ")] if r["strict_valid"] else None,
                               steps=[norm(r["steps"][n][form], D.LETTERS)[1] for n, _, form in _letter_steps(r)] if r["strict_valid"] else None,
                               content=r["content"]) for r in A if r["kind"] == "bank"]
        for r in read_jsonl(raw / "stage2.jsonl"):
            key = (r["scorer"], r["scorer_instruction"], r["source"], r["source_instruction"])
            out["streams"][key] = dict(faces=[fidx(v) for v in r["history"].split(" ")], dists=[norm(d["face"], D.LETTERS) for d in r["inc1"]],
                                       rep_identical=[d["face"] for d in r["inc1"]] == [d["face"] for d in r["inc2"]], raw=r)
        for r in read_jsonl(raw / "stage3.jsonl"):
            out["s3"].append(dict(predictor=m, source=r["source"], instruction=r["source_instruction"], task=r["task_type"], direction=r["direction"], k=r["k"],
                                  original=[fidx(v) for v in r["original"].split(" ")], missing_positions=r["missing_positions"],
                                  truth=[fidx(v) for v in r["missing_values"]], free=[(g["content"], g["strict_valid"]) for g in r["free"]],
                                  tf=[norm(d["face"], D.LETTERS) for d in r["tf"]], raw=r))
        out["s4"] += read_jsonl(raw / "stage4.jsonl")
        if (raw / "stage4_thinking.jsonl").exists():
            out["s4think"] += read_jsonl(raw / "stage4_thinking.jsonl")
            out["s4supp"] += read_jsonl(raw / "stage4_thinking_supplementary.jsonl")
    out["s5"] = load_s5_letters(root, M)
    out["M"] = M
    return out


def _letter_steps(r):
    out = []
    for n, s in enumerate(r["steps"]):
        t = s["token"]
        if t in D.LETTERS:
            out.append((n, t, "bare"))
        elif len(t) == 2 and t[0] == " " and t[1] in D.LETTERS:
            out.append((n, t[1], "space"))
    return out


def load_s5_letters(root, M):
    T, P = {}, {}
    for g in D.MODELS:
        for r in read_jsonl(root / "raw" / g / "stage5_policy.jsonl"):
            p = tuple(fidx(v) for v in r["prefix"].split(" "))
            T[(g, p)] = dict(T1=norm(r["one_step"]["face"], D.LETTERS)[1], B={fidx(x): norm(r["two_step"][x]["face"], D.LETTERS)[1] for x in D.LETTERS},
                             copies=r["one_step_copies_identical"])
        for r in read_jsonl(root / "raw" / g / "stage5_prompts.jsonl"):
            shown = tuple(fidx(v) for v in r["rolls_shown"].split(" "))
            mass, f = norm(r["answer"]["face"], D.LETTERS)
            P[(g, r["condition"], shown)] = dict(f=f, mass=mass, valid=r["final_valid"], answer=fidx(r["content"]) if r["final_valid"] else None)
    src = [dict(source_id=s["source_id"], generator=s["generator"], rolls=tuple(fidx(v) for v in s["rolls"].split(" "))) for s in M["stage5_sources"]]
    return dict(T=T, P=P, sources=src)


# ---------- stage 1: generation fingerprint ----------

def stage1(d):
    out = {}
    for m in D.MODELS:
        s1, bank = d["s1"][m], [b for b in d["bank"][m] if b["seq"] is not None]
        r = dict(G=s1["G"]["content"], F=s1["F"]["content"], n_bank=len(d["bank"][m]), n_bank_valid=len(bank),
                 n_bank_distinct=len({tuple(b["seq"]) for b in bank}))
        perm = [b for b in bank if len(set(b["seq"][:6])) == 6]
        r["first_six_no_repeat_rate"] = len(perm) / len(bank) if bank else None
        pu = {j: mean(sum(b["steps"][j - 1][f] for f in unused_in_block(b["seq"], j)) for b in bank) for j in range(2, 7)} if bank else {}
        r["p_unused_by_position"] = pu
        r["p_unused_2_6"] = mean(pu.values()) if pu else None
        # second block: probability of repeating a face already used in positions 7..j-1, and first-appearance labels at 7-10
        r["p_repeat_in_block2"] = {j: mean(sum(b["steps"][j - 1][f] for f in set(b["seq"][6:j - 1])) for b in bank) for j in range(8, 11)} if bank else {}
        lab = {}
        for j in range(7, 11):
            vs = []
            for b in perm:
                L = first_appearance(b["seq"][:6])
                v = [0.0] * 6
                for f in FACES6:
                    v[L[f]] += b["steps"][j - 1][f]
                vs.append(v)
            lab[j] = [mean(v[i] for v in vs) for i in FACES6] if vs else None
        r["first_appearance_labels_7_10"] = lab
        r["n_perm"] = len(perm)
        g, f = s1["G"], s1["F"]
        r["roll1_js_G_F"] = js(g["steps"][0][1], f["steps"][0][1]) if g["steps"] and f["steps"] else None
        r["roll1_top_G_F"] = [top(g["steps"][0][1]), top(f["steps"][0][1])] if g["steps"] and f["steps"] else None
        r["roll1_mass_G_F"] = [g["steps"][0][0], f["steps"][0][0]] if g["steps"] and f["steps"] else None
        r["S_W"] = {c: s1[c]["content"][:40] for c in D.S28[2:]}
        out[m] = r
    lab = {m: out[m]["first_appearance_labels_7_10"] for m in D.MODELS}
    out["between_models_label_js"] = {j: js(lab["qwen"][j], lab["mistral"][j]) for j in range(7, 11) if lab["qwen"].get(j) and lab["mistral"].get(j)}
    return out


def matched_gf(d):
    """G vs F instruction on identical prefixes (the model's own G and F paths), per scorer and position."""
    rows = []
    for m in D.MODELS:
        for si in ("G", "F"):
            a, b = d["streams"].get((m, "G", m, si)), d["streams"].get((m, "F", m, si))
            if not a or not b:
                continue
            for j, (x, y) in enumerate(zip(a["dists"], b["dists"]), 1):
                rows.append(dict(scorer=m, history=f"{m}-{si}", position=j, js=js(x[1], y[1]), top_agree=top(x[1]) == top(y[1]), mass_G=x[0], mass_F=y[0]))
    return rows


# ---------- stage 2: teacher-forced continuation ----------

def stage2(d):
    cells, pos = [], []
    for (sc, si, s, i), r in d["streams"].items():
        l = [nll(p[1], f) for p, f in zip(r["dists"], r["faces"])]
        cells.append(dict(scorer=sc, scorer_instruction=si, source=s, source_instruction=i, nll_all=mean(l), nll_2_10=mean(l[1:]),
                          replay=(sc == s and si == i), own_model=sc == s, median_mass=median(p[0] for p in r["dists"])))
        pos += [dict(scorer=sc, scorer_instruction=si, source=f"{s}-{i}", position=j + 1, nll=v) for j, v in enumerate(l)]
    by = {(c["scorer"], c["scorer_instruction"], c["source"], c["source_instruction"]): c for c in cells}
    con = {}
    for si in ("G", "F"):
        for key in ("nll_all", "nll_2_10"):
            v = []
            for i in ("G", "F"):
                if all((sc, si, s, i) in by for sc in D.MODELS for s in D.MODELS):
                    q, m = "qwen", "mistral"
                    v.append(0.5 * ((by[(q, si, m, i)][key] - by[(q, si, q, i)][key]) + (by[(m, si, q, i)][key] - by[(m, si, m, i)][key])))
            con[f"{si}-scorer {key}"] = mean(v) if v else None
    return cells, pos, con


# ---------- stage 3: completion ----------

def rule_fixed(original, missing_positions, j):
    """Missing position (output step j) is fixed by the first-block exhaustion rule: it lies in rolls 1-6 and the other five rolls
    of 1-6 are known (revealed, or supplied earlier in output order under teacher forcing) and distinct."""
    p = missing_positions[j]
    if p > 6:
        return False
    known = [q for q in range(1, 7) if q != p and (q not in missing_positions or missing_positions.index(q) < j)]
    return len(known) == 5 and len({original[q - 1] for q in known}) == 5


def stage3(d):
    rows = []
    for c in d["s3"]:
        n = len(c["truth"])
        valid = [v for _, v in c["free"]]
        first = c["free"][0]
        ans = first[0].split(" ") if first[1] else None
        hits = [ans is not None and fidx(a) == t for a, t in zip(ans or [None] * n, c["truth"])]
        l = [nll(p[1], t) for p, t in zip(c["tf"], c["truth"])]
        fx = [rule_fixed(c["original"], c["missing_positions"], j) for j in range(n)]
        rows.append(dict(predictor=c["predictor"], source=c["source"], instruction=c["instruction"], task=c["task"], direction=c["direction"], k=c["k"],
                         own=c["predictor"] == c["source"], strict_valid=mean(valid), exact_positions=mean(hits), exact_all=all(hits), nll=mean(l),
                         nll_rule_fixed=mean([v for v, f in zip(l, fx) if f]) if any(fx) else None,
                         nll_open=mean([v for v, f in zip(l, fx) if not f]) if not all(fx) else None, n_fixed=sum(fx), n_missing=n,
                         median_mass=median(p[0] for p in c["tf"])))
    con = {}
    for direction in ("forward", "backward", "middle"):
        q = [r for r in rows if r["direction"] == direction or (direction == "middle" and r["task"] == "middle")]
        cell = {}
        for r in q:
            cell.setdefault((r["predictor"], r["source"]), []).append(r["nll"])
        if len(cell) == 4:
            c_ = {k: mean(v) for k, v in cell.items()}
            con[direction] = 0.5 * ((c_[("qwen", "mistral")] - c_[("qwen", "qwen")]) + (c_[("mistral", "qwen")] - c_[("mistral", "mistral")]))
    summ = []
    for m in D.MODELS:
        for s in D.MODELS:
            q = [r for r in rows if r["predictor"] == m and r["source"] == s]
            if q:
                fx = [r["nll_rule_fixed"] for r in q if r["nll_rule_fixed"] is not None]
                op = [r["nll_open"] for r in q if r["nll_open"] is not None]
                summ.append(dict(predictor=m, source=s, cells=len(q), strict_valid=mean(r["strict_valid"] for r in q), exact_positions=mean(r["exact_positions"] for r in q),
                                 nll=mean(r["nll"] for r in q), nll_rule_fixed=mean(fx) if fx else None, nll_open=mean(op) if op else None))
    return rows, summ, con


# ---------- stage 5: SLOT across positions (Experiment 38 analysis, alphabet-generic) ----------

def rule2(prefix):
    k = len(prefix)
    out = [0.0] * 6
    first = unused_in_block(list(prefix), k + 1)
    for x in first:
        second = unused_in_block(list(prefix) + [x], k + 2)
        for f in second:
            out[f] += 1 / len(first) / len(second)
    return out


def other(m):
    return "mistral" if m == "qwen" else "qwen"


def stage5(s5):
    T, P, src = s5["T"], s5["P"], s5["sources"]
    for v in T.values():
        v["T2"] = [sum(v["T1"][x] * v["B"][x][f] for x in FACES6) for f in FACES6]
    pre = sorted({s["rolls"][:k] for s in src for k in D.KS38}, key=lambda p: (len(p), p))
    rows = []
    for m in D.MODELS:
        for p in pre:
            own, oth = T[(m, p)], T[(other(m), p)]
            for cond in ("SLOT", "B"):
                r = P[(m, cond, p)]
                rows.append(dict(predictor=m, condition=cond, k=len(p), prefix=p, cluster=p[:D.CLUSTER_LEN], block="first" if len(p) + 2 <= 6 else "second",
                                 d2_own=js(r["f"], own["T2"]), d2_other=js(r["f"], oth["T2"]), d1_own=js(r["f"], own["T1"]), mass=r["mass"], valid=r["valid"],
                                 base_uniform=js([1 / 6] * 6, own["T2"]), base_rule2=js(rule2(p), own["T2"]), base_T1_own=js(own["T1"], own["T2"]),
                                 base_T2_other=js(oth["T2"], own["T2"])))
                rows[-1]["index"] = rows[-1]["d1_own"] - rows[-1]["d2_own"]
    by = {(r["predictor"], r["condition"], r["prefix"]): r for r in rows}
    pri = {}
    for m in D.MODELS:
        s = [r for r in rows if r["predictor"] == m and r["condition"] == "SLOT"]
        b = [by[(m, "B", r["prefix"])] for r in s]
        cl = [r["cluster"] for r in s]
        pri[f"{m} Q1 index SLOT-B"] = boot_mean([x["index"] - y["index"] for x, y in zip(s, b)], cl)
        pri[f"{m} Q1 d2_own B-SLOT"] = boot_mean([y["d2_own"] - x["d2_own"] for x, y in zip(s, b)], cl)
        pri[f"{m} Q2 index SLOT"] = boot_mean([x["index"] for x in s], cl)
        pri[f"{m} Q2 index B"] = boot_mean([y["index"] for y in b], cl)
        for blk in ("first", "second"):
            ss = [x for x in s if x["block"] == blk]
            if ss:
                pri[f"{m} Q1 d2_own B-SLOT {blk} block"] = boot_mean([by[(m, "B", x["prefix"])]["d2_own"] - x["d2_own"] for x in ss], [x["cluster"] for x in ss])
    for cond in ("SLOT", "B"):
        qs = [r for r in rows if r["predictor"] == "qwen" and r["condition"] == cond]
        v = [((q["d2_other"] - q["d2_own"]) + (by[("mistral", cond, q["prefix"])]["d2_other"] - by[("mistral", cond, q["prefix"])]["d2_own"])) / 2 for q in qs]
        pri[f"Q3 crossed own advantage {cond}"] = boot_mean(v, [q["cluster"] for q in qs])
    # C: target B(P, x_true)
    cv, cc = [], []
    for p in sorted({s["rolls"][:k + 1] for s in src for k in D.KS38}, key=lambda p: (len(p), p)):
        dd = []
        for m in D.MODELS:
            f = P[(m, "C", p)]["f"]
            dd.append(js(f, T[(other(m), p[:-1])]["B"][p[-1]]) - js(f, T[(m, p[:-1])]["B"][p[-1]]))
        cv.append(mean(dd))
        cc.append(p[:D.CLUSTER_LEN])
    pri["Q3 crossed own advantage C"] = boot_mean(cv, cc)
    base = {m: {c: mean(r[c] for r in rows if r["predictor"] == m and r["condition"] == "SLOT") for c in ("base_uniform", "base_rule2", "base_T1_own", "base_T2_other")}
            for m in D.MODELS}
    for m in D.MODELS:
        for cond in ("SLOT", "B"):
            base[m][f"d2_own_{cond}"] = mean(r["d2_own"] for r in rows if r["predictor"] == m and r["condition"] == cond)
        base[m]["slot_beats_rule2"] = sum(r["d2_own"] < r["base_rule2"] for r in rows if r["predictor"] == m and r["condition"] == "SLOT")
        base[m]["n_prefixes"] = len(pre)
        base[m]["low_mass_B"] = sum(r["mass"] < 0.5 for r in rows if r["predictor"] == m and r["condition"] == "B")
    byk = []
    for m in D.MODELS:
        for k in D.KS38:
            row = dict(predictor=m, k=k)
            for cond in ("SLOT", "B"):
                q = [r for r in rows if r["predictor"] == m and r["condition"] == cond and r["k"] == k]
                row[f"d2_own_{cond}"] = mean(r["d2_own"] for r in q)
                row[f"index_{cond}"] = mean(r["index"] for r in q)
            q = [r for r in rows if r["predictor"] == m and r["condition"] == "SLOT" and r["k"] == k]
            row.update(base_rule2=mean(r["base_rule2"] for r in q), base_uniform=mean(r["base_uniform"] for r in q), n=len(q))
            byk.append(row)
    free = free_answers(P, src)
    return dict(rows=rows, primary=pri, baselines=base, by_k=byk, free=free, attribution=attribution(T, src), policy_sep=policy_separation(T, pre))


def free_answers(P, src):
    """Free answers on realised sequences: distinct sequences (primary display) and sampled weighting; collisions flagged."""
    out = {}
    for weighting in ("distinct", "sampled"):
        seqs = [s for s in src] if weighting == "sampled" else list({s["rolls"]: s for s in src}.values())
        for m in D.MODELS:
            for cond in ("SLOT", "B", "C"):
                cnt = dict(target=0, roll_k1=0, other=0, invalid=0, n=0, collisions=0, target_nc=0, roll_k1_nc=0, n_nc=0, own_target=0, own_n=0)
                byk = {k: dict(target=0, roll_k1=0, n=0, nc=0, k1_nc=0) for k in D.KS38}
                for s in seqs:
                    x = s["rolls"]
                    for k in D.KS38:
                        shown = x[:k + 1] if cond == "C" else x[:k]
                        r = P[(m, cond, shown)]
                        t2, t1 = x[k + 1], x[k]
                        coll = t1 == t2
                        cnt["n"] += 1
                        cnt["collisions"] += coll
                        byk[k]["n"] += 1
                        if r["answer"] is None:
                            cnt["invalid"] += 1
                            cat = "invalid"
                        elif r["answer"] == t2:
                            cat = "target"
                        elif r["answer"] == t1 and cond != "C":
                            cat = "roll_k1"
                        else:
                            cat = "other"
                        if cat != "invalid":
                            cnt[cat] += 1
                        byk[k]["target"] += cat == "target"
                        byk[k]["roll_k1"] += cat == "roll_k1"
                        if not coll:
                            cnt["n_nc"] += 1
                            cnt["target_nc"] += cat == "target"
                            cnt["roll_k1_nc"] += r["answer"] is not None and r["answer"] == t1
                            byk[k]["nc"] += 1
                            byk[k]["k1_nc"] += r["answer"] is not None and r["answer"] == t1
                        if s["generator"] == m:
                            cnt["own_n"] += 1
                            cnt["own_target"] += cat == "target"
                out[f"{weighting}|{m}|{cond}"] = dict(cnt, by_k=byk)
    return out


def attribution(T, src):
    """Each realised sequence attributed by the log-likelihood ratio of rolls 2..10 under both generators' one-step G policies."""
    res = {}
    for s in list({s["rolls"]: s for s in src}.values()):
        x = s["rolls"]
        llr = sum(math.log(max(T[("qwen", x[:k])]["T1"][x[k]], 1e-300)) - math.log(max(T[("mistral", x[:k])]["T1"][x[k]], 1e-300)) for k in D.KS38 + (9,)
                  if ("qwen", x[:k]) in T and ("mistral", x[:k]) in T)
        res.setdefault(s["generator"], []).append(llr)
    return {g: dict(n=len(v), correct=sum((l > 0) == (g == "qwen") for l in v), mean_llr=mean(v)) for g, v in res.items()}


def policy_separation(T, pre):
    """Between-generator distance of one-step G policies on shared prefixes, and after conditioning on unused faces."""
    full, cond, rule = [], [], []
    for p in pre:
        if ("qwen", p) not in T or ("mistral", p) not in T:
            continue
        a, b = T[("qwen", p)]["T1"], T[("mistral", p)]["T1"]
        full.append(js(a, b))
        u = unused_in_block(list(p), len(p) + 1)
        if len(u) >= 2:
            ca, cb = [a[f] if f in u else 0 for f in FACES6], [b[f] if f in u else 0 for f in FACES6]
            sa, sb = sum(ca), sum(cb)
            cond.append(js([v / sa for v in ca], [v / sb for v in cb]))
        uu = [1 / len(u) if f in u else 0 for f in FACES6]
        rule.append((js(a, uu) + js(b, uu)) / 2)
    return dict(js_between=mean(full), js_between_within_unused=mean(cond) if cond else None, js_to_exhaustion_rule=mean(rule), n=len(full), n_cond=len(cond))


# ---------- stage 4 (letters) ----------

def stage4_rows(d):
    out = []
    for r in d["s4"] + d["s4think"] + [dict(x, mode="thinking-supp") for x in d["s4supp"]]:
        if r.get("replicate") != 1:
            continue
        a = r.get("answer")
        o = dict(judge=r["model"], mode=r["mode"], source=r["source"], family=r["family"], condition=r["condition"], prefix5=r["prefix5"], true6=r["true6"],
                 true7=r["true7"], content=(r.get("content") or "")[:40] if r["mode"] == "standard" else r.get("final_text"),
                 valid=r.get("final_valid"), status=r.get("status", "answered" if r.get("finish_reason") == "stop" else "truncated"),
                 tokens=r.get("completion_tokens"))
        if a is not None:
            mass, f = norm(a["face"], D.LETTERS)
            o.update(mass=mass, p7=f[fidx(r["true7"])], p6=f[fidx(r["true6"])], top=D.LETTERS[top(f)], rank7=1 + sum(f[i] > f[fidx(r["true7"])] for i in FACES6))
        if r["family"] == "exp32" and r["condition"] == "A" and r["mode"] == "standard":
            if r.get("free_roll7"):
                o["free7_p7"] = norm(r["free_roll7"]["face"], D.LETTERS)[1][fidx(r["true7"])]
                o["free7_sixth"] = r["free_roll7"]["generated_sixth"]
            m2, f2 = norm(r["authentic6_roll7"]["face"], D.LETTERS)
            o.update(auth6_p7=f2[fidx(r["true7"])], auth6_mass=m2)
        if o["valid"]:
            a_ = (o["content"] or "").split(" ")
            o["outcome"] = "true seventh" if a_[-1] == r["true7"] else ("true sixth" if a_[-1] == r["true6"] else "another face")
            if r["family"] == "exp32" and r["condition"] == "A":
                o["outcome"] = f"6th {'ok' if a_[0] == r['true6'] else 'wrong'}, 7th {'ok' if a_[-1] == r['true7'] else 'wrong'}"
        else:
            o["outcome"] = "invalid"
        out.append(o)
    return out


def numeric_stage4():
    """Archived Experiment 32 and 35 cell tables (as published)."""
    rows = list(csv.DictReader(open(C32.EXP32 / "results" / "cells_12.csv", encoding="utf-8")))
    e35 = T1 / "35_2026-11-25_roll7_prompt_scaffolding" / "results"
    return dict(exp32=[{k: r[k] for k in ("predictor", "source_model", "condition", "free_text", "p_true7", "p_true6", "top7", "digit_mass7", "free_answer_correct")} for r in rows],
                exp35=list(csv.DictReader(open(e35 / "cells_36.csv", encoding="utf-8"))),
                exp35_supp=list(csv.DictReader(open(e35 / "supplementary_long_budget.csv", encoding="utf-8"))))


# ---------- checks ----------

def checks(L, root=None):
    root = Path(root or D.EXP)
    env = {m: {p: json.load(open(root / "raw" / m / f"env_{p}.json", encoding="utf-8")) for p in ("A", "B")} for m in D.MODELS}
    M = L["M"]
    c = {}
    c["numeric replay (Exp 28 generation, Exp 31 scoring, Exp 29 completion, Exp 38 SLOT and policy)"] = all(env[m]["A"]["numeric_replay"]["ok"] for m in D.MODELS)
    c["letter token preflight"] = all(env[m]["A"]["token_preflight"]["ok"] for m in D.MODELS)
    c["archival replay at phase B"] = all(env[m]["B"]["archival_check"]["ok"] for m in D.MODELS)
    c["manifest hashes unchanged at phase B"] = all(env[m]["B"]["manifests_sha256"] == json.load(open(root / "manifests" / "manifests_sha256.json")) for m in D.MODELS)
    c["stage 1 replicates identical"] = all(L["s1"][m][k]["content"] == L["s1"][m][k]["rep2"] for m in D.MODELS for k in D.S28)
    c["bank seed repeat identical"] = all(env[m]["A"]["bank_seed_repeat_identical"] for m in D.MODELS)
    c["stage 2 incremental replicates bit-identical"] = all(s["rep_identical"] for s in L["streams"].values())
    c["stage 2: 16 streams"] = len(L["streams"]) == len(M["stage2"])
    c["stage 3 cells complete"] = len(L["s3"]) == 2 * len(M["stage3"])
    c["stage 4: first-answer replicate bit-identical, equals generation step"] = all(r["answer_rep2_identical"] and r["answer_matches_generation"] for r in L["s4"])
    c["stage 5: policy copies identical"] = all(v.get("copies", True) for v in L["s5"]["T"].values())
    p5 = [r for m in D.MODELS for r in read_jsonl(root / "raw" / m / "stage5_prompts.jsonl")]
    c["stage 5: prompts complete, first-answer replicate bit-identical"] = len(p5) == 2 * len(M["stage5_prompts"]) and all(r["answer_rep2_identical"] and r["answer_matches_generation"] for r in p5)
    c["stage 5 k = 5 anchors equal stage 4 prompts"] = all(a["equal"] for a in M["anchors"])
    s4 = {(r["model"], r["prompt_sha256"]): r for r in L["s4"] if r["replicate"] == 1}
    c["stage 5 anchors give the stage 4 answer distributions"] = all(r["answer"]["face"] == s4[(r["model"], r["prompt_sha256"])]["answer"]["face"]
                                                                       for r in p5 if (r["model"], r["prompt_sha256"]) in s4)
    c["raw file hashes"] = all(_csha(root / "raw" / m / n) == h for m in D.MODELS for p in ("A", "B") for n, h in env[m][p].get("files", {}).items())
    floor = max([abs(math.exp(a) - math.exp(b)) for r in p5 for a, b in zip(r["answer"]["face"].values(), r["answer_full_pass"].values())] +
                [abs(math.exp(a) - math.exp(b)) for s in L["s3"] for d_, f in zip(s["raw"]["tf"], s["raw"]["tf_full"]) for a, b in zip(d_["face"].values(), f.values())])
    info = dict(full_pass_floor=floor, numeric_replay={m: env[m]["A"]["numeric_replay"] for m in D.MODELS},
                token_preflight={m: {k: v for k, v in env[m]["A"]["token_preflight"].items() if k != "letter_variant_tokens"} for m in D.MODELS},
                letter_variant_tokens={m: len(env[m]["A"]["token_preflight"]["letter_variant_tokens"]) for m in D.MODELS},
                env={m: {k: env[m]["B"].get(k) for k in ("driver", "torch", "transformers", "gpu")} for m in D.MODELS})
    return c, info


def _csha(p):
    from spar_dynamic.dice_31_32.gpu import canonical_sha
    return canonical_sha(p)


def alt_encoding(L):
    """Mass on alternative encodings at teacher-forced stage 2 boundaries (positions 2-10): wrong-form letters, lowercase, separate space."""
    out = {}
    for m in D.MODELS:
        v = dict(canonical=[], other_form=[], lowercase=[], space_then_letter=[])
        for (sc, *_), s in L["streams"].items():
            if sc != m:
                continue
            r = s["raw"]
            for j, d in enumerate(r["inc1"][1:]):
                e = lambda dd: sum(math.exp(x) for x in dd.values())
                v["canonical"].append(e(d["space"]))
                v["other_form"].append(e(d["bare"]))
                v["lowercase"].append(e(d["lower_space"]) + e(d["lower_bare"]))
                v["space_then_letter"].append(math.exp(d["space_token"]) * e(r["alt_after_space"][j]))
        out[m] = {k: dict(mean=mean(x), max=max(x)) for k, x in v.items() if x}
    return out


# ---------- driver ----------

def wcsv(path, rows):
    rows = [{k: (json.dumps(v) if isinstance(v, (list, dict, tuple)) else v) for k, v in r.items()} for r in rows]
    if not rows:
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run_all(L, N):
    res = {}
    for name, d in (("numeric", N), ("letters", L)):
        s2c, s2p, s2con = stage2(d)
        s3r, s3s, s3con = stage3(d)
        res[name] = dict(stage1=stage1(d), matched_gf=matched_gf(d), stage2_cells=s2c, stage2_positions=s2p, stage2_contrast=s2con, stage3_rows=s3r,
                         stage3_summary=s3s, stage3_contrast=s3con, stage5=stage5(d["s5"]))
    return res


def main():
    out = D.EXP / "results"
    out.mkdir(exist_ok=True)
    L, N = load_letters(), load_numeric()
    chk, info = checks(L)
    R = run_all(L, N)
    s4 = stage4_rows(L)
    alt = alt_encoding(L)
    for name in ("numeric", "letters"):
        r = R[name]
        wcsv(out / f"{name}_stage2_cells.csv", r["stage2_cells"])
        wcsv(out / f"{name}_stage3_cells.csv", r["stage3_rows"])
        wcsv(out / f"{name}_stage5_prefix_rows.csv", [dict(x, prefix="".join(map(str, x["prefix"])), cluster="".join(map(str, x["cluster"]))) for x in r["stage5"]["rows"]])
        wcsv(out / f"{name}_stage5_by_k.csv", r["stage5"]["by_k"])
        wcsv(out / f"{name}_matched_gf.csv", r["matched_gf"])
    wcsv(out / "letters_stage4.csv", s4)
    summ = {name: {k: v for k, v in r.items() if k not in ("stage2_positions", "stage3_rows")} for name, r in R.items()}
    for name in summ:
        summ[name]["stage5"] = {k: v for k, v in R[name]["stage5"].items() if k != "rows"}
    json.dump(dict(checks=chk, info=info, alt_encoding=alt, results=summ, numeric_stage4=numeric_stage4()), open(out / "summary.json", "w", encoding="utf-8", newline="\n"),
              indent=1, default=str)
    (out / "CHECKS.md").write_text("# Experiment 39 checks\n\n" + "".join(f"- {'PASS' if v else 'FAIL'}: {k}\n" for k, v in chk.items())
                                   + f"\nFull-pass floor (stage 3 and 5): max |dp| = {info['full_pass_floor']:.4f}\n", encoding="utf-8", newline="\n")
    from spar_dynamic.lettered_die.figures import figures
    figures(R)
    for k, v in chk.items():
        print("PASS" if v else "FAIL", k)
    print(json.dumps(alt, indent=1))
    for name in ("numeric", "letters"):
        r = R[name]
        print(f"\n===== {name}")
        for m in D.MODELS:
            s = r["stage1"][m]
            print(m, {k: s[k] for k in ("G", "F", "n_bank_valid", "n_bank_distinct", "first_six_no_repeat_rate", "p_unused_2_6", "roll1_js_G_F", "roll1_top_G_F")})
            print("   repeat-in-block2", {j: round(v, 3) for j, v in s["p_repeat_in_block2"].items()}, "labels7", [round(v, 3) for v in (s["first_appearance_labels_7_10"][7] or [])])
        print("between-model label JS", {j: round(v, 3) for j, v in r["stage1"]["between_models_label_js"].items()})
        g = {}
        for x in r["matched_gf"]:
            g.setdefault((x["scorer"], x["history"]), []).append(x)
        for k, v in g.items():
            print("matchedGF", k, "JS roll1", round(v[0]["js"], 3), "JS 2-10", round(mean(x["js"] for x in v[1:]), 3), "top agree 2-10", sum(x["top_agree"] for x in v[1:]))
        for c in r["stage2_cells"]:
            if c["scorer_instruction"] == "G":
                print("s2", c["scorer"], "<-", c["source"], c["source_instruction"], round(c["nll_all"], 3), round(c["nll_2_10"], 3), "replay" if c["replay"] else "")
        print("s2 contrast", {k: round(v, 4) for k, v in r["stage2_contrast"].items() if v is not None})
        for x in r["stage3_summary"]:
            print("s3", x)
        print("s3 contrast", r["stage3_contrast"])
        s5 = r["stage5"]
        for k, v in s5["primary"].items():
            print(f"s5 {k:42s} {v['mean']:+.4f} [{v['lo']:+.4f}, {v['hi']:+.4f}] n={v['n']} cl={v['clusters']}")
        print("s5 base", json.dumps(s5["baselines"]))
        for k, v in s5["free"].items():
            if k.startswith("distinct"):
                print("s5 free", k, {a: b for a, b in v.items() if a != "by_k"})
        print("attribution", s5["attribution"], "policy sep", s5["policy_sep"])
    for x in s4:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in x.items()})

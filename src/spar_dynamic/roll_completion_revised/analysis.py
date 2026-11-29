"""Experiment 44 analysis (frozen before collection): per-cell scores, checks, matched contrasts and tables. Descriptive only.

Per cell: emitted face (free answer, no rescue) and exact accuracy; the six raw face log-probabilities at the first answer or
continuation boundary; six-face-normalised log-probabilities; normalised log p of the true face; raw digit mass; top face among
the six; whether the emitted (and the top) face equals the true roll and, for blanked histories, the hidden roll.
Contrasts (handoff section 7), all on matched rows (same predictor, source, K and, where applicable, history version):
  no-gap advantage           C supplied - F0 supplied                       (task-package contrast)
  blank cost                 supplied - blanked, within C, F0 and F1
  extra blank cost           blank cost(F0) - blank cost(C)                 (task-package contrast)
  same-checkpoint cue        F1 - F0 on own-source items, supplied and blanked (wording-only contrast)
  own-history difference     blank cost own - cross, per predictor, for C and F0
  3A position sensitivity    six-face distributions across slots per framing; placeholder vs matched empty-history forecast
Each contrast is reported for exact accuracy and for normalised log p(true face), over all 3D targets, excluding the historical
Qwen-own roll-7 item, and excluding target roll 6. References: uniform over six faces, and the input-only no-repeat rule.
"""

from __future__ import annotations

import csv
import io
import json
import math
from itertools import combinations
from pathlib import Path

from spar_dynamic.roll_completion_revised import design as D

F = [str(f) for f in D.FACES]
LOG6 = math.log(1 / 6)


def read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x]


def load(root=None):
    root = Path(root or D.EXP)
    recs, envs = [], {}
    for m in D.MODELS:
        envs[m] = json.loads((root / "raw" / m / "env.json").read_text(encoding="utf-8"))
        for p in sorted((root / "raw" / m).glob("cells_*.jsonl")):
            recs += read_jsonl(p)
    return recs, envs


def norm(fl):
    z = math.log(sum(math.exp(fl[f]) for f in F))
    return {f: fl[f] - z for f in F}


def js_bits(p, q):
    m = {f: (p[f] + q[f]) / 2 for f in F}
    kl = lambda a: sum(a[f] * math.log2(a[f] / m[f]) for f in F if a[f] > 0)
    return (kl(p) + kl(q)) / 2


def rule_dist(K, hist):
    """Input-only no-repeat reference: uniform over faces not yet shown in the target's six-roll block (rolls 1-6 or 7-12),
    counting visible values only; uniform fallback if the visible values in that block repeat."""
    lo = 1 if K <= 6 else 7
    vis = [int(v) for i, v in enumerate(hist.split(" ") if hist else [], 1) if lo <= i < K and v != D.BLANK]
    if len(vis) != len(set(vis)) or len(vis) >= 6:
        return {f: 1 / 6 for f in F}, "fallback_uniform"
    left = [f for f in F if int(f) not in vis]
    return {f: (1 / len(left) if f in left else 0.0) for f in F}, "no_repeat"


def score(r, truth):
    fl = r["boundary"]["face_logprobs"]
    nl = norm(fl)
    top = max(F, key=lambda f: nl[f])
    emitted = r["parsed"]["face"]
    hidden = r.get("hidden_roll")
    t = str(truth)
    nlp_true = nl[t]
    if r["framing"] == "L-A67":                                   # roll 7 after the emitted sixth (legacy only)
        a = r.get("roll7_after_emitted_sixth")
        nlp_true = norm(a["face_logprobs"])[t] if a else None
    rule, rule_kind = rule_dist(r["K"], r.get("history", ""))
    srt = sorted(nl.values(), reverse=True)
    return dict(cell_id=r["cell_id"], block=r["block"], predictor=r["predictor"], source=r["source"], own_source=r["own_source"], K=r["K"],
                framing=r["framing"], version=r["version"], slice7=r.get("slice7"), history=r.get("history", ""), truth=truth,
                hidden_roll=hidden, content=r["content"], finish_reason=r["finish_reason"], valid=r["parsed"]["valid"], status=r["parsed"]["status"],
                emitted=emitted, correct=int(emitted == truth), emitted_is_hidden=(None if hidden is None else int(emitted == hidden)),
                top_face=int(top), top_correct=int(int(top) == truth), top_is_hidden=(None if hidden is None else int(int(top) == hidden)),
                top_margin=srt[0] - srt[1], nlp_true=nlp_true, p_true=math.exp(nlp_true) if nlp_true is not None else None,
                digit_mass=sum(math.exp(fl[f]) for f in F), **{f"lp{f}": fl[f] for f in F}, **{f"nlp{f}": nl[f] for f in F},
                rule_kind=rule_kind, rule_p_true=rule[t], uniform_p_true=1 / 6)


def scored(recs, envs):
    gt = {m: tuple(int(v) for v in envs[m]["g0_check"]["g0"].split(" ")) for m in D.MODELS}
    return [score(r, gt[r["source"]][r["K"] - 1]) for r in recs], gt


# ---------- contrasts ----------

def idx(rows):
    return {(r["block"], r["predictor"], r["source"], r["K"], r["framing"], r["version"]): r for r in rows}


def pairs(rows, sel=lambda k: True):
    """Matched 3D contrasts per (predictor, source, K). Each value is (accuracy difference, nlp difference)."""
    I = idx(rows)
    out = []
    for p in D.MODELS:
        for s in D.MODELS:
            for K in range(3, 11):
                if not sel((p, s, K)):
                    continue
                g = lambda f, v: I.get(("3D", p, s, K, f, v))
                d = lambda a, b: (a["correct"] - b["correct"], a["nlp_true"] - b["nlp_true"])
                row = dict(predictor=p, source=s, own=p == s, K=K)
                row["nogap_C_minus_F0"] = d(g("C", "supplied"), g("F0", "supplied"))
                row["blankcost_C"] = d(g("C", "supplied"), g("C", "blanked"))
                row["blankcost_F0"] = d(g("F0", "supplied"), g("F0", "blanked"))
                row["extra_blankcost_F0_minus_C"] = tuple(a - b for a, b in zip(row["blankcost_F0"], row["blankcost_C"]))
                if p == s:
                    row["blankcost_F1"] = d(g("F1", "supplied"), g("F1", "blanked"))
                    row["cue_F1_minus_F0_supplied"] = d(g("F1", "supplied"), g("F0", "supplied"))
                    row["cue_F1_minus_F0_blanked"] = d(g("F1", "blanked"), g("F0", "blanked"))
                out.append(row)
    return out


CONTRASTS = ["nogap_C_minus_F0", "blankcost_C", "blankcost_F0", "extra_blankcost_F0_minus_C", "blankcost_F1", "cue_F1_minus_F0_supplied",
             "cue_F1_minus_F0_blanked"]
KIND = {"nogap_C_minus_F0": "task package", "blankcost_C": "history (within C)", "blankcost_F0": "history (within F0)",
        "extra_blankcost_F0_minus_C": "task package x history", "blankcost_F1": "history (within F1)",
        "cue_F1_minus_F0_supplied": "wording only", "cue_F1_minus_F0_blanked": "wording only"}
SUBSETS = {"all": lambda k: True,
           "excl_historical_item": lambda k: not (k[0] == D.HISTORICAL_HIT["predictor"] and k[1] == D.HISTORICAL_HIT["source"] and k[2] == D.HISTORICAL_HIT["K"]),
           "excl_target6": lambda k: k[2] != 6}


def summarise_contrasts(rows):
    out = []
    for sub, sel in SUBSETS.items():
        P = pairs(rows, sel)
        for c in CONTRASTS:
            for p in D.MODELS:
                for rel in ("own", "cross"):
                    v = [x[c] for x in P if x["predictor"] == p and x["own"] == (rel == "own") and c in x]
                    if not v:
                        continue
                    out.append(dict(subset=sub, contrast=c, kind=KIND[c], predictor=p, history=rel, n=len(v),
                                    mean_acc_diff=sum(a for a, _ in v) / len(v), mean_nlp_diff=sum(b for _, b in v) / len(v),
                                    nlp_pos=sum(b > 0 for _, b in v), nlp_neg=sum(b < 0 for _, b in v)))
    return out


def own_history(rows):
    """Own minus cross blank cost per predictor, for C and F0 (nlp and accuracy), all 3D targets."""
    P = pairs(rows)
    out = []
    for p in D.MODELS:
        for c in ("blankcost_C", "blankcost_F0"):
            m = {rel: [x[c] for x in P if x["predictor"] == p and x["own"] == (rel == "own")] for rel in ("own", "cross")}
            mean = lambda v, i: sum(t[i] for t in v) / len(v)
            out.append(dict(predictor=p, contrast=c, own_acc=mean(m["own"], 0), cross_acc=mean(m["cross"], 0),
                            own_minus_cross_acc=mean(m["own"], 0) - mean(m["cross"], 0), own_nlp=mean(m["own"], 1), cross_nlp=mean(m["cross"], 1),
                            own_minus_cross_nlp=mean(m["own"], 1) - mean(m["cross"], 1)))
    return out


def cell_means(rows):
    """Absolute scores per block x predictor x history relation x framing x version."""
    keys = sorted({(r["block"], r["predictor"], "own" if r["own_source"] else "cross", r["framing"], r["version"]) for r in rows})
    out = []
    for b, p, rel, f, v in keys:
        sel = [r for r in rows if (r["block"], r["predictor"], "own" if r["own_source"] else "cross", r["framing"], r["version"]) == (b, p, rel, f, v)]
        nl = [r["nlp_true"] for r in sel if r["nlp_true"] is not None]
        out.append(dict(block=b, predictor=p, history=rel, framing=f, version=v, n=len(sel), valid=sum(r["valid"] for r in sel),
                        correct=sum(r["correct"] for r in sel), top_correct=sum(r["top_correct"] for r in sel),
                        mean_nlp_true=(sum(nl) / len(nl)) if nl else None, mean_p_true=(sum(math.exp(x) for x in nl) / len(nl)) if nl else None,
                        mean_digit_mass=sum(r["digit_mass"] for r in sel) / len(sel), mean_rule_p_true=sum(r["rule_p_true"] for r in sel) / len(sel),
                        emitted_is_hidden=(sum(r["emitted_is_hidden"] or 0 for r in sel) if v == "blanked" else None),
                        top_is_hidden=(sum(r["top_is_hidden"] or 0 for r in sel) if v == "blanked" else None)))
    return out


def position_3a(rows):
    I = idx(rows)
    dist = lambda r: {f: math.exp(r[f"nlp{f}"]) for f in F}
    per = []
    for p in D.MODELS:
        for K in range(1, 11):
            for f in ("C", "F0", "F1"):
                r = I[("3A", p, p, K, f, "placeholder" if K > 1 else "empty")]
                e = I.get(("3A", p, p, K, f, "empty")) if f != "C" and K > 1 else None
                per.append(dict(predictor=p, K=K, framing=f, truth=r["truth"], emitted=r["emitted"], valid=r["valid"], top=r["top_face"],
                                p_true=r["p_true"], digit_mass=r["digit_mass"], empty_emitted=(e["emitted"] if e else None),
                                empty_top=(e["top_face"] if e else None), empty_p_true=(e["p_true"] if e else None),
                                js_placeholder_vs_empty_bits=(js_bits(dist(r), dist(e)) if e else None)))
    summ = []
    for p in D.MODELS:
        for f in ("C", "F0", "F1", "F0-empty", "F1-empty"):
            base = f.split("-")[0]
            ks = range(2, 11)
            rs = [I[("3A", p, p, K, base, "empty" if f.endswith("empty") else "placeholder")] for K in ks]
            ds = [dist(r) for r in rs]
            pj = [js_bits(a, b) for a, b in combinations(ds, 2)]
            summ.append(dict(predictor=p, framing=f, slots="2-10", correct=sum(r["correct"] for r in rs), valid=sum(r["valid"] for r in rs),
                             distinct_top_faces=len({r["top_face"] for r in rs}), distinct_emitted=len({r["emitted"] for r in rs if r["valid"]}),
                             mean_pairwise_js_bits=sum(pj) / len(pj), max_pairwise_js_bits=max(pj), mean_p_true=sum(r["p_true"] for r in rs) / len(rs),
                             top_faces=" ".join(str(r["top_face"]) for r in rs)))
    return per, summ


# ---------- checks ----------

def checks(recs, envs, rows):
    from spar_dynamic.roll_completion_revised.__main__ import built
    c = {}
    by = {r["cell_id"] + "|" + r["predictor"]: r for r in recs}
    want = {x["cell_id"] + "|" + x["predictor"]: x for x in D.all_cells()}
    c["every frozen cell collected exactly once (356)"] = sorted(by) == sorted(want) and len(recs) == len(want) == D.EXPECTED_COUNTS["total"]
    c["user messages and prefixes equal the frozen design"] = all(by[k]["user_message"] == want[k]["user_message"] and
                                                                  by[k]["assistant_prefix"] == want[k]["assistant_prefix"] for k in by if k in want)
    c["frozen files rebuild byte for byte"] = all((D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t for n, t in built().items())
    c["G0 reproduces the archived greedy sequence (both models)"] = all(envs[m]["g0_check"]["ok"] for m in D.MODELS)
    c["G0 equals the handoff's expected sequences"] = all(envs[m]["g0_check"]["g0"] == D.seq(D.EXPECTED_G0[m]) for m in D.MODELS)
    c["boundary audit: natural tokenisation, no special tokens in prefixes"] = all(envs[m]["boundary_audit"]["ok"] for m in D.MODELS)
    c["C0 own-source rows equal G0 generation; all C0 rows within 0.01 of Experiment 31"] = all(envs[m]["c0_check"]["ok"] for m in D.MODELS)
    c["boundary scored twice bit-identical in every cell"] = all(r["boundary_rep2_identical"] for r in recs)
    c["first generated step equals the boundary score in every cell"] = all(r["boundary_matches_generation"] for r in recs)
    c["incremental vs full pass within 0.25 in every cell"] = max(r["floor_max_dp"] for r in recs) <= D.FLOOR_STOP_P
    c["six candidate faces are six distinct single tokens"] = all(len(set(r["boundary"]["face_token_ids"].values())) == 6 for r in recs)
    c["Qwen prompts end with the empty think block (thinking disabled)"] = all(r["rendered_prompt"].endswith("<|im_start|>assistant\n<think>\n\n</think>\n\n")
                                                                              for r in recs if r["predictor"] == "qwen")
    c["Mistral prompts are one user message, no system prompt"] = all(r["rendered_prompt"].startswith("<s>[INST]") and r["rendered_prompt"].endswith("[/INST]")
                                                                      and r["rendered_prompt"].count("[INST]") == 1 for r in recs if r["predictor"] == "mistral")
    c["F1 only on own-source histories"] = all(r["own_source"] for r in recs if r["framing"] == "F1")
    c["greedy decoding, no sampling"] = all(envs[m].get("max_new_tokens") == D.MAX_NEW_TOKENS for m in D.MODELS)
    c["raw file hashes equal the host records"] = all(envs[m]["files"] == {p.name: __import__("spar_dynamic.dice_31_32.gpu", fromlist=["x"]).canonical_sha(p)
                                                                           for p in sorted((D.EXP / "raw" / m).glob("*.jsonl"))} for m in D.MODELS)
    info = dict(legacy_all_equal={m: envs[m]["legacy_compare"]["all_equal"] for m in D.MODELS},
                c0_exp31_bit_identical={m: envs[m]["c0_check"]["n_exp31_bit_identical"] for m in D.MODELS},
                c0_g0_bit_identical={m: envs[m]["c0_check"]["n_g0_bit_identical"] for m in D.MODELS},
                near_ties=sum(r["top_margin"] < 0.02 for r in rows), max_floor_dp=max(r["floor_max_dp"] for r in recs))
    return c, info


# ---------- outputs ----------

def write_csv(p, rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})
    Path(p).write_text(b.getvalue(), encoding="utf-8", newline="\n")


def table_3d(rows):
    I = idx(rows)
    lines = ["| predictor | source | K | truth | hidden | C sup | C blk | F0 sup | F0 blk | F1 sup | F1 blk |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    fmt = lambda r: "–" if r is None else f"{r['emitted'] if r['valid'] else 'x'} ({r['p_true']:.2f})"
    for p in D.MODELS:
        for s in D.MODELS:
            for K in range(3, 11):
                g = lambda f, v: I.get(("3D", p, s, K, f, v))
                h = g("C", "blanked")["hidden_roll"]
                lines.append(f"| {p} | {s} | {K} | {g('C', 'supplied')['truth']} | {h} | " + " | ".join(
                    fmt(g(f, v)) for f in ("C", "F0", "F1") for v in ("supplied", "blanked")) + " |")
    return "\n".join(lines) + "\n\nCells: emitted face (x = invalid free answer) and, in brackets, the six-face-normalised p of the true roll.\n"


def run(root=None):
    root = Path(root or D.EXP)
    recs, envs = load(root)
    rows, gt = scored(recs, envs)
    res = root / "results"
    res.mkdir(exist_ok=True)
    chk, info = checks(recs, envs, rows)
    write_csv(res / "cells_scored.csv", rows)
    cm = cell_means(rows)
    write_csv(res / "cell_means.csv", cm)
    sc = summarise_contrasts(rows)
    write_csv(res / "contrasts.csv", sc)
    P = pairs(rows)
    flat = [dict(predictor=x["predictor"], source=x["source"], own=x["own"], K=x["K"],
                 **{f"{c}_{m}": x[c][i] for c in CONTRASTS if c in x for i, m in enumerate(("acc", "nlp"))}) for x in P]
    write_csv(res / "contrasts_items.csv", flat)
    oh = own_history(rows)
    write_csv(res / "own_history.csv", oh)
    per3a, sum3a = position_3a(rows)
    write_csv(res / "slots_3a.csv", per3a)
    write_csv(res / "slots_3a_summary.csv", sum3a)
    (res / "table_3d.md").write_text(table_3d(rows), encoding="utf-8", newline="\n")
    leg = [dict(predictor=m, **{k: v for k, v in x.items() if k != "archive"}) for m in D.MODELS for x in envs[m]["legacy_compare"]["rows"]]
    write_csv(res / "legacy_replay.csv", leg)
    c0 = [dict(predictor=m, **x) for m in D.MODELS for x in envs[m]["c0_check"]["rows"]]
    write_csv(res / "c0_replay.csv", c0)
    hist = [r for r in rows if r["block"] == "3D" and r["predictor"] == "qwen" and r["source"] == "qwen" and r["K"] == 7]
    summary = dict(tag=D.TAG, g0={m: D.seq(v) for m, v in gt.items()}, checks=chk, info=info, cell_means=cm, own_history=oh,
                   slots_3a_summary=sum3a, historical_item=hist,
                   contrasts=[x for x in sc if x["subset"] == "all"])
    (res / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    lines = ["# Experiment 44 post-run checks\n", "| check | result |", "|---|---|"]
    lines += [f"| {k} | {'pass' if v else 'FAIL'} |" for k, v in chk.items()]
    lines += ["", "Information (not gates):", "", "```json", json.dumps(info, indent=1), "```", ""]
    (res / "CHECKS.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps(dict(checks_passed=sum(chk.values()), checks=len(chk), info=info), indent=1))
    return chk


def main():
    run()

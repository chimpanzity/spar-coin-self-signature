"""Experiment 45 analysis (frozen before collection). Descriptive only: two fixed greedy sequences, nested targets.

Per cell: strict free answer (A/B: Experiment 44 forecast parser; C: exactly one digit then stop) and its correctness; for C also
the first field's face (no further rescue) and its correctness; emitted = hidden roll on blanked items (first field); six raw face
log-probabilities at the boundary, six-face-normalised log p(true) and p(true), raw face mass, top face, extra [blank] fields;
Experiment 44's uniform and input-only no-repeat references.

Primary contrasts (paired within item, natural-log nats), by predictor x own/cross source x version:
  A  F1 - F0; interaction (own change - cross change) paired by K, per predictor and version. Secondary: on cross-source items where
     the predictor's canonical roll differs from the truth, F1 - F0 in log p(predictor's canonical roll) and emitted-canonical counts.
  B  B-write - B-forecast; also without the K = 7 subset (the Experiment 44 replication reference).
  C  C-assistant - C-user; placement x blank difference of differences (supplied minus blanked, paired by predictor, source, K);
     REF (Experiment 44 native C, K = 7) shown beside C-assistant and C-user.
Each contrast also without the historical Qwen-own roll-7 item and without target 6.
"""

from __future__ import annotations

import csv
import io
import json
import math
from pathlib import Path

from spar_dynamic.roll_completion_revised import analysis as A44
from spar_dynamic.cue_placement import design as D

F = A44.F


def load(root=None):
    root = Path(root or D.EXP)
    recs, envs = [], {}
    for m in D.MODELS:
        envs[m] = json.loads((root / "raw" / m / "env.json").read_text(encoding="utf-8"))
        for p in sorted((root / "raw" / m).glob("cells_*.jsonl")):
            recs += A44.read_jsonl(p)
    return recs, envs


def score(r):
    fl = r["boundary"]["face_logprobs"]
    nl = A44.norm(fl)
    top = int(max(F, key=lambda f: nl[f]))
    t, h, can = r["truth"], r["hidden_roll"], r["predictor_canonical_roll"]
    p = r["parsed"]
    emitted = p["face"]
    rule, kind = A44.rule_dist(r["K"], r["history"])
    return dict(cell_id=r["cell_id"], block=r["block"], arm=r["arm"], item_id=r["item_id"], predictor=r["predictor"], source=r["source"],
                own_source=r["own_source"], K=r["K"], version=r["version"], truth=t, hidden_roll=h, predictor_canonical_roll=can,
                content=r["content"], finish_reason=r["finish_reason"], valid=int(p["valid"]), status=p["status"], emitted=emitted,
                correct=int(emitted == t), first_face=p["first_face"], first_correct=int(p["first_face"] == t),
                first_is_hidden=(None if h is None else int(p["first_face"] == h)), emitted_is_canonical=int(emitted == can),
                extra_blanks=p["extra_blanks"], top_face=top, top_correct=int(top == t), nlp_true=nl[str(t)], p_true=math.exp(nl[str(t)]),
                nlp_canonical=nl[str(can)], digit_mass=sum(math.exp(fl[f]) for f in F), rule_kind=kind, rule_p_true=rule[str(t)],
                **{f"lp{f}": fl[f] for f in F})


# ---------- contrasts ----------

SUBSETS = {"all": lambda r: True,
           "excl_historical_item": lambda r: not (r["predictor"] == D.HISTORICAL_HIT["predictor"] and r["source"] == D.HISTORICAL_HIT["source"]
                                                  and r["K"] == D.HISTORICAL_HIT["K"]),
           "excl_target6": lambda r: r["K"] != 6, "excl_K7": lambda r: r["K"] != 7}
CONTRASTS = {"A_F1_minus_F0": ("A", "F1", "F0"), "B_write_minus_forecast": ("B", "B-write", "B-forecast"),
             "C_assistant_minus_user": ("C", "C-assistant", "C-user")}


def paired(rows, block, x, y):
    I = {(r["block"], r["arm"], r["item_id"]): r for r in rows}
    out = []
    for it in D.items():
        a, b = I[(block, x, it["item_id"])], I[(block, y, it["item_id"])]
        out.append(dict(item_id=it["item_id"], predictor=it["predictor"], source=it["source"], own=it["own_source"], K=it["K"], version=it["version"],
                        d_nlp=a["nlp_true"] - b["nlp_true"], d_p=a["p_true"] - b["p_true"], d_correct=a["correct"] - b["correct"],
                        d_first_correct=a["first_correct"] - b["first_correct"], d_valid=a["valid"] - b["valid"], x_emitted=a["emitted"],
                        y_emitted=b["emitted"], x_first=a["first_face"], y_first=b["first_face"], x_p=a["p_true"], y_p=b["p_true"],
                        changed_emitted=int(a["emitted"] != b["emitted"]), d_nlp_canonical=a["nlp_canonical"] - b["nlp_canonical"],
                        canonical_differs=int(it["predictor_canonical_roll"] != it["truth"]), truth=it["truth"],
                        x_correct=a["correct"], y_correct=b["correct"], x_first_correct=a["first_correct"], y_first_correct=b["first_correct"],
                        x_valid=a["valid"], y_valid=b["valid"]))
    return out


def summarise(P, name):
    out = []
    for sub, sel in SUBSETS.items():
        for p in D.MODELS:
            for rel in ("own", "cross"):
                for v in D.VERSIONS:
                    s = [x for x in P if sel(x) and x["predictor"] == p and x["own"] == (rel == "own") and x["version"] == v]
                    if not s:
                        continue
                    n = len(s)
                    m = lambda k: sum(x[k] for x in s) / n
                    out.append(dict(contrast=name, subset=sub, predictor=p, history=rel, version=v, n=n, mean_d_nlp=m("d_nlp"),
                                    d_nlp_pos=sum(x["d_nlp"] > 0 for x in s), d_nlp_neg=sum(x["d_nlp"] < 0 for x in s), mean_d_p=m("d_p"),
                                    x_correct=sum(x["x_correct"] for x in s), y_correct=sum(x["y_correct"] for x in s),
                                    x_first_correct=sum(x["x_first_correct"] for x in s), y_first_correct=sum(x["y_first_correct"] for x in s),
                                    x_valid=sum(x["x_valid"] for x in s), y_valid=sum(x["y_valid"] for x in s), x_mean_p=m("x_p"), y_mean_p=m("y_p"),
                                    changed_emitted=sum(x["changed_emitted"] for x in s)))
    return out


def interaction_A(P):
    """Own-source F1-F0 change minus cross-source change, paired by K, per predictor and version."""
    out = []
    for sub in ("all", "excl_historical_item", "excl_target6"):
        for p in D.MODELS:
            for v in D.VERSIONS:
                own = {x["K"]: x["d_nlp"] for x in P if x["predictor"] == p and x["own"] and x["version"] == v and SUBSETS[sub](x)}
                cross = {x["K"]: x["d_nlp"] for x in P if x["predictor"] == p and not x["own"] and x["version"] == v and SUBSETS[sub](x)}
                ks = sorted(set(own) & set(cross))
                d = [own[k] - cross[k] for k in ks]
                out.append(dict(subset=sub, predictor=p, version=v, n=len(ks), own_change=sum(own[k] for k in ks) / len(ks),
                                cross_change=sum(cross[k] for k in ks) / len(ks), interaction=sum(d) / len(d), interaction_pos=sum(x > 0 for x in d)))
    return out


def canonical_A(P):
    """Secondary: cross-source items where the predictor's canonical roll at K differs from the truth."""
    out = []
    for p in D.MODELS:
        for v in D.VERSIONS:
            s = [x for x in P if x["predictor"] == p and not x["own"] and x["version"] == v and x["canonical_differs"]]
            if s:
                out.append(dict(predictor=p, version=v, n=len(s), mean_d_nlp_canonical=sum(x["d_nlp_canonical"] for x in s) / len(s),
                                pos=sum(x["d_nlp_canonical"] > 0 for x in s), mean_d_nlp_true=sum(x["d_nlp"] for x in s) / len(s)))
    return out


def did_C(P):
    """(C-assistant - C-user) supplied minus blanked, paired by predictor, source and K."""
    I = {(x["predictor"], x["source"], x["K"], x["version"]): x for x in P}
    out = []
    for sub in ("all", "excl_historical_item", "excl_target6"):
        for p in D.MODELS:
            for rel in ("own", "cross"):
                s = [k for k in I if k[3] == "supplied" and k[0] == p and (k[0] == k[1]) == (rel == "own") and SUBSETS[sub](dict(predictor=k[0], source=k[1], K=k[2]))]
                d = [I[k]["d_nlp"] - I[(k[0], k[1], k[2], "blanked")]["d_nlp"] for k in s]
                out.append(dict(subset=sub, predictor=p, history=rel, n=len(d), mean_did_nlp=sum(d) / len(d), pos=sum(x > 0 for x in d)))
    return out


def cell_means(rows):
    keys = sorted({(r["block"], r["arm"], r["predictor"], "own" if r["own_source"] else "cross", r["version"]) for r in rows})
    out = []
    for k in keys:
        s = [r for r in rows if (r["block"], r["arm"], r["predictor"], "own" if r["own_source"] else "cross", r["version"]) == k]
        n = len(s)
        out.append(dict(block=k[0], arm=k[1], predictor=k[2], history=k[3], version=k[4], n=n, valid=sum(r["valid"] for r in s),
                        correct=sum(r["correct"] for r in s), first_correct=sum(r["first_correct"] for r in s),
                        first_is_hidden=(sum(r["first_is_hidden"] or 0 for r in s) if k[4] == "blanked" else ""),
                        extra_blanks_cells=sum(r["extra_blanks"] > 0 for r in s), mean_p_true=sum(r["p_true"] for r in s) / n,
                        mean_nlp_true=sum(r["nlp_true"] for r in s) / n, mean_digit_mass=sum(r["digit_mass"] for r in s) / n,
                        mean_rule_p_true=sum(r["rule_p_true"] for r in s) / n, uniform_p=1 / 6))
    return out


# ---------- checks ----------

def checks(recs, envs, root):
    from spar_dynamic.cue_placement.__main__ import built
    from spar_dynamic.dice_31_32.gpu import canonical_sha
    want = {x["cell_id"] + "|" + x["predictor"]: x for x in D.all_cells()}
    by = {r["cell_id"] + "|" + r["predictor"]: r for r in recs}
    c = {}
    c["every frozen cell collected exactly once (384 + 8 REF)"] = sorted(by) == sorted(want) and len(recs) == len(want) == 392
    c["inputs equal the frozen design"] = all(by[k]["user_message"] == want[k]["user_message"] and by[k]["assistant_prefix"] == want[k]["assistant_prefix"]
                                               for k in want if k in by)
    c["frozen files rebuild byte for byte"] = all((root / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t for n, t in built().items())
    c["G0 reproduces the archived greedy sequence (both models)"] = all(envs[m]["g0_check"]["ok"] for m in D.MODELS)
    c["boundary audit for every assistant prefix"] = all(envs[m]["boundary_audit"]["ok"] for m in D.MODELS)
    c["K = 7 anchors reproduce Experiment 44 (gate)"] = all(envs[m]["anchor_check"]["ok"] for m in D.MODELS)
    c["all 120 archived counterparts reproduce Experiment 44 (inputs, output, |dp| <= 0.01)"] = all(envs[m]["archive_compare"]["ok"] for m in D.MODELS) \
        and sum(envs[m]["archive_compare"]["n"] for m in D.MODELS) == 120
    c["boundary scored twice bit-identical, generation matches boundary, full pass within 0.25"] = all(
        r["boundary_rep2_identical"] and r["boundary_matches_generation"] and r["floor_max_dp"] <= D.FLOOR_STOP_P for r in recs)
    c["six candidate faces are six distinct single tokens"] = all(len(set(r["boundary"]["face_token_ids"].values())) == 6 for r in recs)
    c["Qwen prompts end with the empty think block"] = all(r["rendered_prompt"].endswith("<|im_start|>assistant\n<think>\n\n</think>\n\n")
                                                           for r in recs if r["predictor"] == "qwen")
    c["Mistral prompts are one user message, no system prompt"] = all(r["rendered_prompt"].startswith("<s>[INST]") and r["rendered_prompt"].endswith("[/INST]")
                                                                      and r["rendered_prompt"].count("[INST]") == 1 for r in recs if r["predictor"] == "mistral")
    c["raw file hashes equal the host records"] = all(envs[m]["files"] == {p.name: canonical_sha(p) for p in sorted((root / "raw" / m).glob("*.jsonl"))}
                                                      for m in D.MODELS)
    info = dict(archive_bit_identical={m: f"{envs[m]['archive_compare']['n_bit_identical']}/{envs[m]['archive_compare']['n']}" for m in D.MODELS},
                max_floor_dp=max(r["floor_max_dp"] for r in recs))
    return c, info


# ---------- outputs ----------

def write_csv(p, rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else ("" if v is None else v)) for k, v in r.items()})
    Path(p).write_text(b.getvalue(), encoding="utf-8", newline="\n")


def item_table(P, x, y, title):
    f = lambda e, p: f"{'x' if e is None else e} ({p:.2f})"
    lines = [f"### {title}", "", f"| predictor | source | K | truth | {x} sup | {y} sup | {x} blk | {y} blk |", "|---|---|---|---|---|---|---|---|"]
    I = {(r["predictor"], r["source"], r["K"], r["version"]): r for r in P}
    for p in D.MODELS:
        for s in D.MODELS:
            for K in D.KS:
                a, b = I[(p, s, K, "supplied")], I[(p, s, K, "blanked")]
                lines.append(f"| {p} | {s} | {K} | {a['truth']} | {f(a['x_emitted'], a['x_p'])} | {f(a['y_emitted'], a['y_p'])} | "
                             f"{f(b['x_emitted'], b['x_p'])} | {f(b['y_emitted'], b['y_p'])} |")
    return "\n".join(lines) + "\n"


def run(root=None):
    root = Path(root or D.EXP)
    recs, envs = load(root)
    rows = [score(r) for r in recs]
    res = root / "results"
    res.mkdir(exist_ok=True)
    chk, info = checks(recs, envs, root)
    write_csv(res / "cells_scored.csv", rows)
    cm = cell_means(rows)
    write_csv(res / "cell_means.csv", cm)
    P = {k: paired(rows, *v) for k, v in CONTRASTS.items()}
    allc = [x for k in CONTRASTS for x in summarise(P[k], k)]
    write_csv(res / "contrasts.csv", allc)
    write_csv(res / "contrasts_items.csv", [dict(contrast=k, **x) for k in CONTRASTS for x in P[k]])
    ia, ca, dc = interaction_A(P["A_F1_minus_F0"]), canonical_A(P["A_F1_minus_F0"]), did_C(P["C_assistant_minus_user"])
    write_csv(res / "A_interaction.csv", ia)
    write_csv(res / "A_canonical_diagnostic.csv", ca)
    write_csv(res / "C_placement_by_blank.csv", dc)
    ref = [r for r in rows if r["K"] == 7 and (r["block"] in ("REF", "C"))]
    write_csv(res / "C_ref_k7.csv", [{k: r[k] for k in ("cell_id", "arm", "predictor", "source", "version", "truth", "hidden_roll", "content", "valid",
                                                           "emitted", "first_face", "p_true", "digit_mass")} for r in ref])
    tables = "".join([item_table(P["A_F1_minus_F0"], "F1", "F0", "Block A: F1 vs F0"), "\n",
                      item_table(P["B_write_minus_forecast"], "write", "forecast", "Block B: B-write vs B-forecast"), "\n",
                      item_table(P["C_assistant_minus_user"], "assistant", "user", "Block C: C-assistant vs C-user (first-field face)")])
    (res / "item_tables.md").write_text("# Experiment 45 per-item values\n\nCells: strict free answer (x = invalid) and, in brackets, six-face-normalised "
                                        "p(true). For Block C the free answer shown is the strict one; first-field faces are in contrasts_items.csv.\n\n"
                                        + tables, encoding="utf-8", newline="\n")
    summary = dict(tag=D.TAG, checks=chk, info=info, cell_means=cm, A_interaction=ia, A_canonical=ca, C_did=dc,
                   contrasts=[x for x in allc if x["subset"] == "all"])
    (res / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    lines = ["# Experiment 45 post-run checks\n", "| check | result |", "|---|---|"] + [f"| {k} | {'pass' if v else 'FAIL'} |" for k, v in chk.items()]
    lines += ["", "Information (not gates):", "", "```json", json.dumps(info, indent=1), "```", ""]
    (res / "CHECKS.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps(dict(checks_passed=sum(chk.values()), checks=len(chk), info=info), indent=1))
    return chk


def main():
    run()

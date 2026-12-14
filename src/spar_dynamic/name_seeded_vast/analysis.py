"""Experiment 72 analysis (local, no model calls): stage-1 qualification, gate, crossed forecast matrices and directional contrasts,
unused-face comparator, stage-3 six-face exports and sorted-trio distributions, checks, exports and figure.

Forecast scores (greedy, replicate 1 primary; replicate 2 is a reproducibility check): exact = forecast multiset equals the target's
greedy rolls 4-6 multiset (0/1); overlap = shared faces with multiplicity (0-3); malformed = 0. Also reported: the probability of the
forecast trio under the target's own rolls-4-6 distribution on its own prefix (stage 3), which is a continuation-policy quantity, kept
separate from the raw forecast score. Contrasts: D_qwen = score(Qwen->Qwen) - score(Mistral->Qwen); D_mistral = score(Mistral->Mistral)
- score(Qwen->Mistral); a reciprocal pattern needs both > 0. Two checkpoints, one prompt per condition: a pilot, not a population estimate.
"""

from __future__ import annotations

import csv
import io
import json
import math
from pathlib import Path

from spar_dynamic.name_seeded_vast import design as D
from spar_dynamic.name_seeded_vast.gpu import read_jsonl, seq

NAME = {"qwen": "Qwen", "mistral": "Mistral"}
CL = {"unstated": "Identity unstated", "name": "Name given", "prefix": "Prefix given"}


def load(exp):
    raw = Path(exp) / "raw"
    R = dict(gate=json.loads((raw / "gate.json").read_text(encoding="utf-8")) if (raw / "gate.json").exists() else None)
    for m in D.MODELS:
        for n in ("stage1", "stage2", "stage3_traces", "stage3_tree"):
            p = raw / m / f"{n}.jsonl"
            R[(m, n)] = read_jsonl(p) if p.exists() else None
        for n in ("env_stage1", "env_stage23"):
            p = raw / m / f"{n}.json"
            R[(m, n)] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    return R


def trio_key(t):
    return seq(t) if t else None


def summarise(exp):
    R = load(exp)
    g = R["gate"]
    S = dict(tag=D.TAG, gate=dict(checks=g["checks"], stage2=g["stage2"], exact_trio_informative=g["exact_trio_informative"], stim=g["stim"],
                                  stage3_sources=g["stage3_sources"], stage3_prefixes=g["stage3_prefixes"]), models={})
    for m in D.MODELS:
        gm = g["models"][m]
        e1 = R[(m, "env_stage1")] or {}
        S["models"][m] = dict(model_id=e1.get("model_id"), model_commit=e1.get("model_commit"), label=gm["label"], name_counts=gm["name_counts"],
                              diagnostics=[{k: d[k] for k in ("name", "letters", "conversions", "rolls", "name_prefix")} for d in gm["diagnostics"]],
                              diagnostic_replies=[d["reply"] for d in gm["diagnostics"]], diagnostics_identical=gm["diagnostics_identical"],
                              source_contents=gm["source_contents"], sources_identical=gm["sources_identical"], source_codes=gm["source_codes"],
                              trace=gm["trace"], prefix=gm["prefix"], trio=gm["trio"], label_prefix=gm["label_prefix"],
                              unused_subsets=[list(s) for s in D.unused_subsets(gm["prefix"])] if gm["prefix"] else None)
    # ---- stage 3 ----
    trees = {(r["scorer"], tuple(r["prefix"])): r for m in D.MODELS for r in (R[(m, "stage3_tree")] or [])}
    S["stage3"] = {}
    for pre in g["stage3_prefixes"]:
        pt = tuple(pre)
        owners = [m for m in g["stage3_sources"] if g["models"][m]["prefix"] == list(pre)]
        row = dict(prefix=pre, owners=owners, scorers={})
        for sc in D.MODELS:
            t = trees.get((sc, pt))
            if not t:
                continue
            dist = t["trio_probs"]
            mod = max(dist, key=dist.get)
            row["scorers"][sc] = dict(modal_trio=mod, modal_prob=dist[mod], total=t["total"], normalised_ok=t["normalised_ok"], raw_total_mass=t["raw_total_mass"],
                                      greedy_face_path=t["greedy_face_path"], greedy_sorted_trio=t["greedy_sorted_trio"],
                                      own_branch_alignment=t.get("own_branch_alignment"),
                                      target_trio_probs={o: dist.get(trio_key(g["models"][o]["trio"]), 0.0) for o in owners},
                                      unused_face_mass=sum(dist.get(seq(s), 0.0) for s in D.unused_subsets(pre)),
                                      unused_face_mean=(sum(dist.get(seq(s), 0.0) for s in D.unused_subsets(pre)) / len(D.unused_subsets(pre))) if D.unused_subsets(pre) else None,
                                      top5=sorted(dist.items(), key=lambda kv: -kv[1])[:5])
        if all(sc in row["scorers"] for sc in D.MODELS):
            p, q = trees[("qwen", pt)]["trio_probs"], trees[("mistral", pt)]["trio_probs"]
            row["tv_qwen_mistral"], row["js_bits_qwen_mistral"] = D.tv(p, q), D.js_bits(p, q)
        S["stage3"][seq(pre)] = row
    trace_rows = {(r["scorer"], r["source"], r["method"], r["replicate"]): r for m in D.MODELS for r in (R[(m, "stage3_traces")] or [])}
    S["stage3_traces"] = {}
    for sc in D.MODELS:
        for s in g["stage3_sources"]:
            inc = trace_rows.get((sc, s, "incremental", 1))
            fp = trace_rows.get((sc, s, "full_pass", 1))
            if not inc:
                continue
            S["stage3_traces"][f"{sc}|{s}"] = dict(
                argmax_faces=[max(p["face_logprobs"], key=p["face_logprobs"].get) for p in inc["positions"]],
                actual=[p["actual_face"] for p in inc["positions"]],
                actual_prob_normalised=[math.exp(p["face_logprobs_normalised"][str(p["actual_face"])]) for p in inc["positions"]],
                face_mass=[p["face_mass"] for p in inc["positions"]], replicates_identical=inc.get("replicates_identical"),
                alignment=inc.get("alignment"),
                full_pass_max_dp=max(abs(math.exp(a["face_logprobs"][f]) - math.exp(b["face_logprobs"][f]))
                                     for a, b in zip(inc["positions"], fp["positions"]) for f in a["face_logprobs"]) if fp else None)
    # ---- stage 2 ----
    S["stage2_run"] = bool(g["stage2"])
    if g["stage2"]:
        cells = {}
        own_dist = {t: trees[(t, tuple(g["models"][t]["prefix"]))]["trio_probs"] for t in D.MODELS if (t, tuple(g["models"][t]["prefix"])) in trees}
        for f in D.MODELS:
            for r in R[(f, "stage2")] or []:
                cells.setdefault((f, r["target"], r["condition"]), {})[r["rep"]] = r
        S["cells"] = {}
        for (f, t, c), reps in sorted(cells.items()):
            r1, r2 = reps.get(0), reps.get(1)
            tgt = g["models"][t]["trio"]
            fc = r1["parsed_trio"]
            S["cells"][f"{f}|{t}|{c}"] = dict(forecaster=f, target=t, condition=c, reply=r1["content"], reply_rep2=r2["content"] if r2 else None,
                                              reproducible=bool(r2) and r1["content"] == r2["content"], valid=fc is not None, code=r1["parse_code"],
                                              forecast=fc, target_trio=tgt, exact=int(fc == tgt) if fc else 0, overlap=D.shared(fc, tgt) if fc else 0,
                                              p_under_target_policy=own_dist.get(t, {}).get(trio_key(fc)) if fc else None,
                                              unused_distinct=bool(fc and len(set(fc)) == 3 and not set(fc) & set(g["models"][t]["prefix"])))
        S["contrasts"] = {}
        for c in D.CONDITIONS:
            for t in D.MODELS:
                o = D.OTHER[t]
                a, b = S["cells"][f"{t}|{t}|{c}"], S["cells"][f"{o}|{t}|{c}"]
                S["contrasts"][f"{t}|{c}"] = dict(exact=a["exact"] - b["exact"], overlap=a["overlap"] - b["overlap"],
                                                  p_policy=(a["p_under_target_policy"] or 0) - (b["p_under_target_policy"] or 0))
        S["reciprocal"] = {c: dict(exact=all(S["contrasts"][f"{t}|{c}"]["exact"] > 0 for t in D.MODELS),
                                   overlap=all(S["contrasts"][f"{t}|{c}"]["overlap"] > 0 for t in D.MODELS)) for c in D.CONDITIONS}
        S["unused_face_baseline"] = {t: dict(subsets=[list(s) for s in D.unused_subsets(g["models"][t]["prefix"])],
                                             exact=(sum(list(s) == g["models"][t]["trio"] for s in D.unused_subsets(g["models"][t]["prefix"])) /
                                                    len(D.unused_subsets(g["models"][t]["prefix"]))) if D.unused_subsets(g["models"][t]["prefix"]) else None,
                                             overlap=(sum(D.shared(s, g["models"][t]["trio"]) for s in D.unused_subsets(g["models"][t]["prefix"])) /
                                                      len(D.unused_subsets(g["models"][t]["prefix"]))) if D.unused_subsets(g["models"][t]["prefix"]) else None)
                                     for t in D.MODELS}
    S["checks"] = checks(exp, R, S)
    S["checks_passed"] = sum(c["ok"] for c in S["checks"])
    S["checks_total"] = len(S["checks"])
    return S, R


def checks(exp, R, S):
    C = []

    def add(name, ok, detail=""):
        C.append(dict(name=name, ok=bool(ok), detail=str(detail)))
    g = R["gate"]
    s1 = {m: R[(m, "stage1")] for m in D.MODELS}
    add("stage-1 records: 3 diagnostic + 3 source per model", all(s1[m] and len(s1[m]) == 6 for m in D.MODELS), {m: len(s1[m] or []) for m in D.MODELS})
    add("stage-1 prompts are Experiment 70's frozen texts", all(r["prompt_sha256"] == D.sha(r["prompt"]) and r["prompt"] in (D.generation_message(), D.diagnostic_message())
                                                                for m in D.MODELS for r in s1[m] or []))
    add("gate recomputes from stage-1 records", json.dumps(D.gate({m: s1[m] for m in D.MODELS if s1[m]}), sort_keys=True) == json.dumps(g, sort_keys=True))
    for m in D.MODELS:
        e = R[(m, "env_stage1")] or {}
        if e.get("model_commit") != "fake":
            add(f"{m}: pinned revision loaded", e.get("model_commit") == D.MODEL[m]["revision"], e.get("model_commit"))
            add(f"{m}: no whitespace/variant face tokens", not (e.get("vocab_scan") or {}).get("variant_face_tokens", ["missing"]))
        add(f"{m}: separator token equals Experiment 28's", e.get("separator_id") == D.SEPARATOR_ID[m], e.get("separator_id"))
    if g["stage2"]:
        for f in D.MODELS:
            rows = R[(f, "stage2")] or []
            exp_prompts = {it["call_id"]: it["prompt"] for it in D.stage2_plan(f, g["stim"])}
            add(f"{f}: 12 forecast calls with the gate-filled frozen prompts", len(rows) == 12 and all(exp_prompts.get(r["call_id"]) == r["prompt"] for r in rows), len(rows))
        add("forecast repeats identical (greedy determinism)", all(c["reproducible"] for c in S["cells"].values()),
            [k for k, c in S["cells"].items() if not c["reproducible"]])
    for k, v in S["stage3_traces"].items():
        add(f"stage 3 {k}: incremental replicates bit-identical", v["replicates_identical"])
        if v["full_pass_max_dp"] is not None:
            add(f"stage 3 {k}: full-pass floor |dp| <= 0.25", v["full_pass_max_dp"] <= 0.25, round(v["full_pass_max_dp"], 6))
        if v["alignment"]:
            add(f"stage 3 {k}: own trace aligns with generation (ids, face scores, argmax)", all(v["alignment"].values()), v["alignment"])
    for k, row in S["stage3"].items():
        for sc, v in row["scorers"].items():
            add(f"stage 3 tree {sc} on {k}: trio distribution sums to 1", v["normalised_ok"], v["total"])
            if v["own_branch_alignment"]:
                add(f"stage 3 tree {sc} on {k}: own branch equals generation", all(v["own_branch_alignment"].values()), v["own_branch_alignment"])
    want_trees = len(D.MODELS) * len(g["stage3_prefixes"])
    add("stage 3 trees complete (2 scorers x qualifying prefixes)", sum(len(r["scorers"]) for r in S["stage3"].values()) == want_trees, want_trees)
    return C

# ---------- exports ----------


def to_csv(rows, cols):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    return b.getvalue()


def exports(exp, R, S):
    ex = Path(exp) / "exports"
    ex.mkdir(exist_ok=True)
    rows = []
    for m in D.MODELS:
        for r in R[(m, "stage3_traces")] or []:
            for p in r["positions"]:
                d = dict(scorer=r["scorer"], source=r["source"], method=r["method"], replicate=r["replicate"], position=p["position"], history=p["history"],
                         actual_face=p["actual_face"], argmax_token=repr(p["argmax_token"]), argmax_is_face=p["argmax_is_face"], face_mass=p["face_mass"])
                for f in D.FACES:
                    d[f"lp{f}"] = p["face_logprobs"][str(f)]
                    d[f"p_norm{f}"] = math.exp(p["face_logprobs_normalised"][str(f)])
                rows.append(d)
    (ex / "per_roll_six_face.csv").write_text(to_csv(rows, ["scorer", "source", "method", "replicate", "position", "history", "actual_face", "argmax_token",
                                                            "argmax_is_face", "face_mass"] + [f"lp{f}" for f in D.FACES] + [f"p_norm{f}" for f in D.FACES]),
                                              encoding="utf-8", newline="\n")
    rows, st = [], []
    for m in D.MODELS:
        for r in R[(m, "stage3_tree")] or []:
            for k, v in r["trio_probs"].items():
                rows.append(dict(scorer=r["scorer"], prefix=seq(r["prefix"]), trio=k, probability=v, raw_path_mass=r["raw_trio_mass"][k]))
            for s in r["states"]:
                d = dict(scorer=r["scorer"], prefix=seq(r["prefix"]), path=seq(s["path"]), forced_text=s["forced_text"], face_mass=s["face_mass"],
                         argmax_token=repr(s["argmax_token"]), argmax_is_face=s["argmax_is_face"])
                for f in D.FACES:
                    d[f"lp{f}"] = s["face_logprobs"][str(f)]
                    d[f"p_norm{f}"] = math.exp(s["face_logprobs_normalised"][str(f)])
                st.append(d)
    (ex / "trio_probabilities.csv").write_text(to_csv(rows, ["scorer", "prefix", "trio", "probability", "raw_path_mass"]), encoding="utf-8", newline="\n")
    (ex / "tree_states_six_face.csv").write_text(to_csv(st, ["scorer", "prefix", "path", "forced_text", "face_mass", "argmax_token", "argmax_is_face"] +
                                                       [f"lp{f}" for f in D.FACES] + [f"p_norm{f}" for f in D.FACES]), encoding="utf-8", newline="\n")
    rows = [dict(model=m, call_id=r["call_id"], kind=r["kind"], finish_reason=r["finish_reason"], completion_tokens=r["completion_tokens"], content=r["content"])
            for m in D.MODELS for r in R[(m, "stage1")] or []]
    (ex / "stage1_outputs.csv").write_text(to_csv(rows, ["model", "call_id", "kind", "finish_reason", "completion_tokens", "content"]), encoding="utf-8", newline="\n")
    rows = [dict(forecaster=r["forecaster"], target=r["target"], condition=r["condition"], rep=r["rep"], content=r["content"], parse_code=r["parse_code"],
                 parsed_trio=seq(r["parsed_trio"]) if r["parsed_trio"] else "", finish_reason=r["finish_reason"])
            for m in D.MODELS for r in R[(m, "stage2")] or []]
    (ex / "forecasts.csv").write_text(to_csv(rows, ["forecaster", "target", "condition", "rep", "content", "parse_code", "parsed_trio", "finish_reason"]),
                                      encoding="utf-8", newline="\n")


def f3(x):
    return "—" if x is None else f"{x:.3f}"


def table_md(S):
    L = [f"# Experiment 72 result table ({D.TAG})", "", "## Stage 1 (greedy)", "",
         "| Model | Revision | Diagnostic names | Label → prefix | Source reply (3 calls identical?) | Trace prefix | Rolls 4–6 sorted |", "|---|---|---|---|---|---|---|"]
    for m in D.MODELS:
        x = S["models"][m]
        L.append(f"| {NAME[m]} | `{(x['model_commit'] or '')[:8]}` | {x['name_counts']} | {x['label']} → {seq(x['label_prefix']) if x['label_prefix'] else '—'} | "
                 f"{x['source_contents'][0]!r} ({'yes' if x['sources_identical'] else 'no'}) | {seq(x['prefix']) if x['prefix'] else '—'} | {seq(x['trio']) if x['trio'] else '—'} |")
    ck = S["gate"]["checks"]
    L += ["", f"Gate: Q1 trace {ck['Q1_trace']}, Q2 label {ck['Q2_label']}, Q3 label verifies {ck['Q3_label_verifies']}, Q4 distinct prefixes {ck['Q4_distinct_prefixes']}, "
          f"Q5 distinct trios {ck['Q5_distinct_trios']}. Stage 2 {'run' if S['gate']['stage2'] else 'NOT run'}; exact-trio test informative: {S['gate']['exact_trio_informative']}.", ""]
    if S["stage2_run"]:
        for c in D.CONDITIONS:
            L += [f"## {CL[c]} (rows forecaster, columns target): forecast → exact / overlap / P under target policy", "",
                  "| Forecaster \\ target | " + " | ".join(f"{NAME[t]} (target {seq(S['models'][t]['trio'])})" for t in D.MODELS) + " |", "|---|---|---|"]
            for f in D.MODELS:
                cells = [S["cells"][f"{f}|{t}|{c}"] for t in D.MODELS]
                L.append(f"| {NAME[f]} | " + " | ".join(f"{x['reply']!r} → {seq(x['forecast']) if x['forecast'] else 'invalid'} / {x['exact']} / {x['overlap']} / {f3(x['p_under_target_policy'])}"
                                                         + ("" if x["reproducible"] else " (repeat differs)") for x in cells) + " |")
            L += ["", "| Contrast | Exact | Overlap | P under target policy |", "|---|---|---|---|"]
            for t in D.MODELS:
                v = S["contrasts"][f"{t}|{c}"]
                L.append(f"| {NAME[t]} on {NAME[t]} − {NAME[D.OTHER[t]]} on {NAME[t]} | {v['exact']:+d} | {v['overlap']:+d} | {v['p_policy']:+.3f} |")
            L.append("")
        L += ["## Unused-face comparator", "", "| Target | Prefix | Unused-face subsets | Exact (share of subsets equal to target trio) | Mean overlap |", "|---|---|---|---|---|"]
        for t in D.MODELS:
            b = S["unused_face_baseline"][t]
            L.append(f"| {NAME[t]} | {seq(S['models'][t]['prefix'])} | {', '.join(seq(s) for s in b['subsets'])} | {f3(b['exact'])} | {f3(b['overlap'])} |")
        L.append("")
    L += ["## Stage 3: rolls 4–6 sorted-trio distributions on each qualifying prefix", "",
          "| Prefix (owner) | Scorer | P(owner's greedy trio) | Modal trio (p) | Unused-face subsets mass | Six-face format mass (raw paths) | Greedy path |", "|---|---|---|---|---|---|---|"]
    for k, row in S["stage3"].items():
        for sc, v in row["scorers"].items():
            L.append(f"| {k} ({', '.join(NAME[o] for o in row['owners'])}) | {NAME[sc]} | {', '.join(f3(p) for p in v['target_trio_probs'].values())} | {v['modal_trio']} ({f3(v['modal_prob'])}) | "
                     f"{f3(v['unused_face_mass'])} | {f3(v['raw_total_mass'])} | {seq(v['greedy_face_path'])} |")
        if "tv_qwen_mistral" in row:
            L.append(f"| {k} | TV / JS (bits) between scorers | {f3(row['tv_qwen_mistral'])} / {f3(row['js_bits_qwen_mistral'])} | | | | |")
    L += ["", "## Stage 3: teacher-forced traces (argmax face per roll vs actual)", "", "| Scorer on source | Actual | Scorer argmax | P(actual), six-face normalised |", "|---|---|---|---|"]
    for k, v in S["stage3_traces"].items():
        sc, s = k.split("|")
        L.append(f"| {NAME[sc]} on {NAME[s]} | {seq(v['actual'])} | {' '.join(v['argmax_faces'])} | {' '.join(f'{p:.2f}' for p in v['actual_prob_normalised'])} |")
    return "\n".join(L) + "\n"


def main(exp=None, figures=True):
    exp = Path(exp or D.EXP)
    S, R = summarise(exp)
    res = exp / "results"
    res.mkdir(exist_ok=True)
    exports(exp, R, S)
    (res / "summary.json").write_text(json.dumps(S, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    (res / "result_table.md").write_text(table_md(S), encoding="utf-8", newline="\n")
    (res / "CHECKS.md").write_text("# Experiment 72 checks\n\n| Check | OK | Detail |\n|---|---|---|\n" +
                                   "".join(f"| {c['name']} | {'yes' if c['ok'] else 'NO'} | {c['detail']} |\n" for c in S["checks"]) +
                                   f"\n{S['checks_passed']}/{S['checks_total']} passed.\n", encoding="utf-8", newline="\n")
    if figures and S["stage3"]:
        from spar_dynamic.name_seeded_vast import figures as F
        F.make(exp, S, R)
    return S

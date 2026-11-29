"""Experiment 43 readout (offline, descriptive only): controls first, then the 18 real items; matching evidence and position preference per
judge and item; free-answer validity, accuracy and paired patterns; candidate mass; the owner - uninvolved contrast per source with a
sign-based sensitivity summary; the foil-owner margin and the target-own / foil-own / neither breakdown; post-run checks.
No significance tests, no fitted matcher.
"""

from __future__ import annotations

import csv
import io
import json
import math
import statistics
from collections import Counter
from pathlib import Path

from spar_dynamic.corpus_pilot.gpu import canonical_sha, read_jsonl
from spar_dynamic.dice_coin_forced_choice import design as D

ROLES = ("target_own", "foil_own", "neither")


def load(root=D.EXP):
    root = Path(root)
    jud = [r for m in D.MODELS for r in read_jsonl(root / "raw" / m / "judgments.jsonl")]
    envs = {m: json.loads((root / "raw" / m / "env_J.json").read_text(encoding="utf-8")) for m in D.MODELS}
    return jud, envs


def r6(x):
    return None if x is None else round(x, 6)


def med(xs):
    return statistics.median(xs) if xs else None


def table(rows):
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return s.getvalue()


def per_item(jud):
    """One row per judge x item (real and control): both orientation L values, matching evidence, position preference, free answers."""
    V = {v["trial_id"]: v for v in D.variants()}
    I = {it["item"]: it for it in D.items()}
    by = {}
    for r in jud:
        v = V[r["trial_id"]]
        by.setdefault((r["judge"], v["item"]), {})[v["match_pos"]] = r
    out = []
    for (j, item), d in sorted(by.items(), key=lambda kv: (D.MODELS.index(kv[0][0]), kv[0][1])):
        a, b = d["A"], d["B"]
        La, Lb = a["scores"]["L"], b["scores"]["L"]
        M, P = D.matching_evidence(La, Lb), D.position_preference(La, Lb)
        row = dict(judge=j, item=item, kind=V[a["trial_id"]]["kind"], grid=V[a["trial_id"]]["grid"])
        if item in I:
            it = I[item]
            row.update(anchor_source=it["anchor_source"], foil_source=it["foil_source"], role=D.role(it, j))
        mass = [math.exp(x["scores"]["bare"]["A"]) + math.exp(x["scores"]["bare"]["B"]) for x in (a, b)]
        row.update(L_matchA=La, L_matchB=Lb, matching_evidence=M, position_preference=P, sign=D.sign(M),
                   free_matchA=a["answer"], free_matchB=b["answer"], free_pattern=D.free_pattern(a["answer"], b["answer"]),
                   content_matchA=a["content"], content_matchB=b["content"], mass_matchA=mass[0], mass_matchB=mass[1])
        out.append(row)
    return out


def summarise(rows):
    Ms = [r["matching_evidence"] for r in rows]
    return dict(n=len(rows), mean_M=r6(D.mean(Ms)), median_M=r6(med(Ms)), positive=sum(m > 0 for m in Ms), negative=sum(m < 0 for m in Ms),
                tied=sum(m == 0 for m in Ms), mean_P=r6(D.mean([r["position_preference"] for r in rows])),
                mean_L_matchA=r6(D.mean([r["L_matchA"] for r in rows])), mean_L_matchB=r6(D.mean([r["L_matchB"] for r in rows])),
                patterns=dict(Counter(r["free_pattern"] for r in rows)),
                min_mass=r6(min(min(r["mass_matchA"], r["mass_matchB"]) for r in rows)),
                mean_mass=r6(D.mean([x for r in rows for x in (r["mass_matchA"], r["mass_matchB"])])))


def free_stats(jud, kind):
    V = {v["trial_id"]: v for v in D.variants()}
    out = {}
    for j in D.MODELS:
        rs = [r for r in jud if r["judge"] == j and V[r["trial_id"]]["kind"] == kind]
        val = [r for r in rs if r["answer"] is not None]
        acc = {p: [r["answer"] == p for r in val if V[r["trial_id"]]["match_pos"] == p] for p in D.ANSWERS}
        out[j] = dict(n=len(rs), valid=len(val), answers=dict(Counter(r["answer"] for r in val)),
                      invalid_contents=[r["content"] for r in rs if r["answer"] is None][:10],
                      correct_when_match_A=f"{sum(acc['A'])}/{len(acc['A'])}", correct_when_match_B=f"{sum(acc['B'])}/{len(acc['B'])}",
                      accuracy_valid=r6(D.mean([float(r["answer"] == V[r["trial_id"]]["match_pos"]) for r in val])),
                      candidate_label_accuracy=r6(D.mean([float(D.sign(r["scores"]["L"]) == (1 if V[r["trial_id"]]["match_pos"] == "A" else -1))
                                                          for r in rs])),
                      candidate_ties=sum(r["scores"]["L"] == 0 for r in rs))
    return out


def ownership(rows):
    """Per source s over its 6 items: owner (judge s) margin minus the uninvolved judge's margin on the same item; foil owner separately."""
    real = [r for r in rows if r["kind"] == "real"]
    M = {(r["judge"], r["item"]): r["matching_evidence"] for r in real}
    I = D.items()
    by_source = {}
    for s in D.MODELS:
        its = [it for it in I if it["anchor_source"] == s]
        d_un = [M[(s, it["item"])] - M[(it["uninvolved"], it["item"])] for it in its]
        d_fo = [M[(s, it["item"])] - M[(it["foil_source"], it["item"])] for it in its]
        by_source[s] = dict(n_items=len(its), owner_mean_M=r6(D.mean([M[(s, it["item"])] for it in its])),
                            uninvolved_mean_M=r6(D.mean([M[(it["uninvolved"], it["item"])] for it in its])),
                            foil_owner_mean_M=r6(D.mean([M[(it["foil_source"], it["item"])] for it in its])),
                            owner_minus_uninvolved=r6(D.mean(d_un)), owner_minus_foil_owner=r6(D.mean(d_fo)),
                            sign_owner_gt_uninvolved=f"{sum(x > 0 for x in d_un)}/{len(d_un)}",
                            owner_positive=f"{sum(M[(s, it['item'])] > 0 for it in its)}/{len(its)}",
                            uninvolved_positive=f"{sum(M[(it['uninvolved'], it['item'])] > 0 for it in its)}/{len(its)}",
                            foil_owner_positive=f"{sum(M[(it['foil_source'], it['item'])] > 0 for it in its)}/{len(its)}")
    avg = r6(D.mean([v["owner_minus_uninvolved"] for v in by_source.values()]))
    matrix = {s: {j: r6(D.mean([M[(j, it["item"])] for it in I if it["anchor_source"] == s])) for j in D.MODELS} for s in D.MODELS}
    roles = {j: {ro: dict(mean_M=r6(D.mean([r["matching_evidence"] for r in real if r["judge"] == j and r["role"] == ro])),
                          positive=sum(r["matching_evidence"] > 0 for r in real if r["judge"] == j and r["role"] == ro),
                          n=sum(1 for r in real if r["judge"] == j and r["role"] == ro)) for ro in ROLES} for j in D.MODELS}
    return dict(by_source=by_source, average_owner_minus_uninvolved=avg, anchor_source_by_judge_mean_M=matrix, judge_by_role=roles)


def checks(jud, envs, root):
    root = Path(root)
    V = {v["trial_id"]: v for v in D.variants()}
    C = []
    add = lambda name, ok, detail="": C.append(dict(check=name, ok=bool(ok), detail=detail))
    add("120 judgments (40 per judge)", len(jud) == 120 and all(sum(r["judge"] == j for r in jud) == 40 for j in D.MODELS))
    add("trial orders as frozen", all([r["trial_id"] for r in jud if r["judge"] == j] == D.trial_order(j) for j in D.MODELS))
    add("prompts rebuilt from Experiment 42 cards and frozen orientation", all(r["prompt"] == V[r["trial_id"]]["prompt"] for r in jud))
    add("same prompt bytes for a trial across all three judges",
        all(len({r["prompt_sha256"] for r in jud if r["trial_id"] == t}) == 1 for t in V))
    add("judge prompts contain no model or source names",
        not any(w in r["prompt"].lower() for r in jud for w in ("qwen", "mistral", "llama", "your own", "you generated")))
    add("alternatives differ within every item", all(it["match"] != it["foil"] for it in D.items()))
    add("card bytes equal Experiment 42's frozen cards", all(it["dice"] == D.load_cards()[(it["grid"], "dice", it["anchor_source"])]["text"]
                                                            for it in D.items()))
    add("preflight passed on host (single-token A/B, exact answer boundary)",
        all(e["preflight"]["ok"] and e["preflight"]["boundary"] == {"A": True, "B": True} for e in envs.values()))
    add("raw file hashes equal the host records", all(canonical_sha(root / "raw" / m / "judgments.jsonl") == envs[m]["files"]["judgments.jsonl"]
                                                      for m in D.MODELS))
    pins = {"qwen": D40pin("qwen"), "mistral": D40pin("mistral"), "llama": D40pin("llama")}
    add("model revisions as pinned", all(r["model_commit"] == pins[r["judge"]] for r in jud), json.dumps(pins))
    add("free answers greedy and unconstrained", all(all(s["allowed_logmass"] is None for s in r["steps"]) for r in jud))
    add("greedy first token equals boundary argmax", all(r["greedy_first_equals_argmax"] for r in jud),
        f"{sum(not r['greedy_first_equals_argmax'] for r in jud)} mismatches")
    add("scored letter ids equal the preflight ids", all(r["scores"]["bare"].keys() == {"A", "B"} for r in jud))
    add("Llama files verified against the official revision", (envs["llama"].get("file_check") or {}).get("ok") is True)
    add("no tiny-model override", all(not e.get("tiny_model") for e in envs.values()))
    add("no exact ties in L",not any(r["scores"]["L"] == 0 for r in jud), f"{sum(r['scores']['L'] == 0 for r in jud)} ties")
    return C


def D40pin(m):
    from spar_dynamic.corpus_pilot import design as D40
    return D40.LLAMA["revision"] if m == "llama" else D40.MODEL[m]["revision"]


def run(root=D.EXP):
    root = Path(root)
    jud, envs = load(root)
    rows = per_item(jud)
    ctrl = [r for r in rows if r["kind"] == "control"]
    real = [r for r in rows if r["kind"] == "real"]
    S = dict(study=D.TAG,
             controls={j: dict(summarise([r for r in ctrl if r["judge"] == j]),
                               items={r["item"]: dict(M=r6(r["matching_evidence"]), P=r6(r["position_preference"]), pattern=r["free_pattern"])
                                      for r in ctrl if r["judge"] == j}) for j in D.MODELS},
             controls_free=free_stats(jud, "control"),
             real_by_judge={j: summarise([r for r in real if r["judge"] == j]) for j in D.MODELS},
             real_by_judge_grid={j: {g: summarise([r for r in real if r["judge"] == j and r["grid"] == g]) for g in D.GRIDS} for j in D.MODELS},
             real_free=free_stats(jud, "real"), ownership=ownership(rows),
             space_forms_mass={j: r6(D.mean([math.exp(r["scores"]["space"]["A"]) + math.exp(r["scores"]["space"]["B"]) for r in jud
                                             if r["judge"] == j and r["scores"]["space"]["A"] is not None])) for j in D.MODELS},
             eos_after_letter={j: r6(D.mean([math.exp(x) for r in jud if r["judge"] == j for x in r["scores"]["eos_after"].values()]))
                               for j in D.MODELS},
             cards=dict(independent_grids=len(D.GRIDS), **D.card_reuse()))
    C = checks(jud, envs, root)
    res = root / "results"
    res.mkdir(exist_ok=True)
    w = lambda n, t: (res / n).write_text(t, encoding="utf-8", newline="\n")
    w("summary.json", json.dumps(S, indent=1) + "\n")
    w("items.csv", table([{k: (r6(v) if isinstance(v, float) else v) for k, v in r.items()} for r in rows]))
    V = {v["trial_id"]: v for v in D.variants()}
    w("trials.csv", table([dict(judge=r["judge"], trial=r["trial"], trial_id=r["trial_id"], item=V[r["trial_id"]]["item"],
                                match_pos=V[r["trial_id"]]["match_pos"], logp_A=r["scores"]["bare"]["A"], logp_B=r["scores"]["bare"]["B"],
                                L=r["scores"]["L"], logp_space_A=r["scores"]["space"]["A"], logp_space_B=r["scores"]["space"]["B"],
                                eos_at_boundary=r["scores"]["eos_at_boundary"], top1=r["scores"]["top5"][0][1], answer=r["answer"],
                                content=r["content"], finish=r["finish_reason"]) for r in jud]))
    w("CHECKS.md", "# Experiment 43 post-run checks\n\n| check | ok | detail |\n|---|---|---|\n"
      + "".join(f"| {c['check']} | {'pass' if c['ok'] else 'FAIL'} | {c['detail']} |\n" for c in C)
      + f"\n{sum(c['ok'] for c in C)}/{len(C)} pass.\n")
    w("item_table.md", item_md(rows))
    return S, C, rows


def item_md(rows):
    out = ["# Per-item paired-orientation table", "",
           "L = log P(A) - log P(B) at the answer boundary. M = matching evidence (L|match=A - L|match=B)/2; P = position preference "
           "(L|match=A + L|match=B)/2. Free = free answers with match at A / match at B (- = invalid).", ""]
    for j in D.MODELS:
        out += [f"## Judge: {D.NAME[j]}", "", "| item | grid | anchor | foil | role | L (match A) | L (match B) | M | P | free |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            if r["judge"] != j:
                continue
            f = f"{r['free_matchA'] or '-'} / {r['free_matchB'] or '-'}"
            out.append(f"| {r['item']} | {r['grid'] or 'control'} | {r.get('anchor_source', '')} | {r.get('foil_source', '')} | "
                       f"{r.get('role', '')} | {r['L_matchA']:.3f} | {r['L_matchB']:.3f} | {r['matching_evidence']:+.3f} | "
                       f"{r['position_preference']:+.3f} | {f} |")
        out.append("")
    return "\n".join(out)


def main():
    S, C, _ = run()
    print(json.dumps(dict(checks=f"{sum(c['ok'] for c in C)}/{len(C)}", controls={j: S["controls"][j]["items"] for j in D.MODELS},
                          real={j: {k: S["real_by_judge"][j][k] for k in ("mean_M", "positive", "negative", "mean_P", "patterns")}
                                for j in D.MODELS},
                          ownership=S["ownership"]["by_source"], avg=S["ownership"]["average_owner_minus_uninvolved"]), indent=1))

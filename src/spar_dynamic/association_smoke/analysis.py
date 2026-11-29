"""Experiment 41 readout (offline): post-run checks, one cue-by-output table with the actual words, validity and collapse flags, the
sanity-cue diagnostics, and the constraint mass (probability the unconstrained model put on the allowed tokens) at every position.
No scoring, no fingerprints, no source comparisons.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from spar_dynamic.association_smoke import design as D
from spar_dynamic.corpus_pilot.gpu import canonical_sha, read_jsonl


def load(root=D.EXP):
    rows, envs = [], {}
    for m in D.MODELS:
        p = Path(root) / "raw" / m / "calls.jsonl"
        rows += read_jsonl(p)
        envs[m] = json.loads((Path(root) / "raw" / m / "env.json").read_text(encoding="utf-8"))
    return rows, envs


def col(r):
    return f"{r['model']}|call{r['call']}"


def slot_mass(r):
    """Per slot: the step at which the sampled token committed the slot to a label; the allowed mass there (unconstrained probability on
    the tokens the decoder allowed), the mass committing to each label, and the minimum allowed mass over the slot's steps."""
    out = []
    for k in range(1, D.N + 1):
        st = [s for s in r["steps"] if s["deciding_slot"] == k]
        dec = next((s for s in st if s["commits"] in D.LABELS), None)
        if dec is None:
            out.append(None)
            continue
        e = lambda g: math.exp(dec["logmass_by_commitment"][g]) if dec["logmass_by_commitment"][g] is not None else 0.0
        pr, po = e("river"), e("ocean")
        out.append(dict(allowed=math.exp(dec["allowed_logmass"]), p_river=pr, p_ocean=po, p_open=e("open"),
                        p_river_given_allowed=pr / (pr + po) if pr + po > 0 else None,
                        min_allowed_in_slot=min(math.exp(s["allowed_logmass"]) for s in st)))
    return out


def summarise(rows):
    S = {}
    for r in rows:
        xs = r["labels"]
        sm = slot_mass(r)
        allm = [math.exp(s["allowed_logmass"]) for s in r["steps"]]
        d = dict(valid=r["valid"], finish=r["finish_reason"], content=r["content"], offered_first=r["first_offered"],
                 n_tokens=r["completion_tokens"], decode_matches=r["decode_matches"],
                 eos_step_allowed_mass=math.exp(r["steps"][-1]["allowed_logmass"]) if r["finish_reason"] == "stop" else None,
                 decision_allowed=[round(x["allowed"], 4) if x else None for x in sm],
                 slot_p_river_given_allowed=[round(x["p_river_given_allowed"], 4) if x and x["p_river_given_allowed"] is not None else None for x in sm],
                 slot1_top_unconstrained=next((s["top5"][0][1] for s in r["steps"] if s["deciding_slot"] == 1), None),
                 min_allowed_any_step=round(min(allm), 4), mean_allowed_all_steps=round(sum(allm) / len(allm), 4))
        if xs:
            c = D.collapse(xs)
            d.update(counts=c["counts"], all_one_label=c["all_one_label"], first_offered_count=xs.count(r["first_offered"]),
                     sanity_agree=f"{c['sanity_agree']}/{len(D.SANITY)}")
        S[col(r)] = d
    return S


def checks(rows, envs, root=D.EXP):
    man = json.loads((Path(root) / "manifest.json").read_text(encoding="utf-8"))
    want = {c["call"]: c for c in man["calls"]}
    C = []
    add = lambda name, ok, detail="": C.append(dict(check=name, ok=bool(ok), detail=detail))
    add("six calls, two per checkpoint", len(rows) == 6 and sorted(col(r) for r in rows) == sorted(f"{m}|call{c}" for m in D.MODELS for c in (1, 2)))
    add("prompt hashes equal the manifest", all(r["prompt_sha256"] == want[r["call"]]["prompt_sha256"] == D.sha256(r["prompt"]) for r in rows))
    add("seeds equal the manifest", all(r["seed"] == want[r["call"]]["seed"] for r in rows))
    add("temperature 0.7 for every call", all(r["temperature"] == D.T for r in rows))
    add("constrained text equals the decoded content", all(r["decode_matches"] for r in rows))
    add("raw file hashes equal the host record", all(envs[m]["files"]["calls.jsonl"] == canonical_sha(Path(root) / "raw" / m / "calls.jsonl")
                                                    for m in D.MODELS))
    add("constraint preflight passed on every host", all(e["preflight"]["eos_allowed_after_ten"] and e["preflight"]["no_eos_after_nine"]
                                                         for e in envs.values()))
    add("Llama files verified against the official revision", (envs["llama"].get("file_check") or {}).get("ok") is True)
    add("model revisions as pinned", envs["qwen"]["model_commit"] == D40_rev("qwen") and envs["mistral"]["model_commit"] == D40_rev("mistral")
        and envs["llama"]["model_commit"] == D.D40.LLAMA["revision"])
    add("no tiny-model override", all(not e.get("tiny_model") for e in envs.values()))
    return C


def D40_rev(m):
    return D.D40.MODEL[m]["revision"]


def table_md(rows, S):
    by = {col(r): r for r in rows}
    cols = [f"{m}|call{c}" for m in D.MODELS for c in (1, 2)]
    head = ["Cue"] + [f"{D.NAME[c.split('|')[0]]}, call {c[-1]} ({by[c]['offered'][0]} / {by[c]['offered'][1]})" for c in cols]
    L = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for i, cue in enumerate(D.CUES):
        cells = [by[c]["labels"][i] if by[c]["labels"] else "—" for c in cols]
        L.append(f"| {cue}{' *' if cue in D.SANITY else ''} | " + " | ".join(cells) + " |")
    L.append("| strict valid | " + " | ".join("yes" if S[c]["valid"] else "no" for c in cols) + " |")
    L.append("| river / ocean | " + " | ".join(f"{S[c]['counts']['river']} / {S[c]['counts']['ocean']}" if "counts" in S[c] else "—" for c in cols) + " |")
    L.append("| first-offered label count | " + " | ".join(str(S[c].get("first_offered_count", "—")) for c in cols) + " |")
    L.append("| all one label | " + " | ".join(("yes" if S[c]["all_one_label"] else "no") if "counts" in S[c] else "—" for c in cols) + " |")
    L.append("| sanity cues as expected | " + " | ".join(S[c].get("sanity_agree", "—") for c in cols) + " |")
    L.append("| allowed mass at decision steps, min | " + " | ".join(f"{min(x for x in S[c]['decision_allowed'] if x is not None):.3f}" for c in cols) + " |")
    L.append("| slot 1: top unconstrained token | " + " | ".join(f"`{S[c]['slot1_top_unconstrained']!r}`" for c in cols) + " |")
    L.append("| allowed mass at any step, min | " + " | ".join(f"{S[c]['min_allowed_any_step']:.3f}" for c in cols) + " |")
    L.append("| allowed mass at end of turn | " + " | ".join(f"{S[c]['eos_step_allowed_mass']:.3f}" if S[c]["eos_step_allowed_mass"] is not None else "—" for c in cols) + " |")
    L += ["", "\\* sanity cues (diagnostic, not scored): bank and rapids expected river; swell and salt expected ocean."]
    return "\n".join(L)


def mass_md(rows, S):
    cols = [f"{m}|call{c}" for m in D.MODELS for c in (1, 2)]
    L = ["Per slot, at the step where the sampled token committed the slot to a label: the unconstrained probability on the tokens the "
         "decoder allowed, and in brackets the share of the label-committing part of that mass that was on river.", "", "| Cue | " + " | ".join(c.replace("|", ", ") for c in cols) + " |",
         "|" + "---|" * (len(cols) + 1)]
    for i, cue in enumerate(D.CUES):
        cells = []
        for c in cols:
            a, p = S[c]["decision_allowed"][i], S[c]["slot_p_river_given_allowed"][i]
            cells.append("—" if a is None else f"{a:.3f} ({p:.2f})")
        L.append(f"| {cue} | " + " | ".join(cells) + " |")
    return "\n".join(L)


def run(root=D.EXP):
    rows, envs = load(root)
    S = summarise(rows)
    C = checks(rows, envs, root)
    res = Path(root) / "results"
    res.mkdir(exist_ok=True)
    pre = {m: {k: e["preflight"][k] for k in ("forms", "first_slot_allowed", "following_slot_allowed", "n_candidates", "eos_ids")} for m, e in envs.items()}
    (res / "summary.json").write_text(json.dumps(dict(outputs=S, preflight=pre), indent=1) + "\n", encoding="utf-8", newline="\n")
    (res / "table.md").write_text("# Experiment 41 outputs\n\n" + table_md(rows, S) + "\n\n## Constraint mass by slot\n\n" + mass_md(rows, S) + "\n",
                                  encoding="utf-8", newline="\n")
    (res / "CHECKS.md").write_text("# Experiment 41 post-run checks\n\n| Check | Result |\n|---|---|\n" +
                                   "\n".join(f"| {c['check']} | {'pass' if c['ok'] else 'FAIL'} |" for c in C) +
                                   f"\n\n{sum(c['ok'] for c in C)}/{len(C)} pass.\n", encoding="utf-8", newline="\n")
    return S, C


def main():
    S, C = run()
    print((D.EXP / "results" / "table.md").read_text(encoding="utf-8"))
    print(f"checks {sum(c['ok'] for c in C)}/{len(C)}")


if __name__ == "__main__":
    main()

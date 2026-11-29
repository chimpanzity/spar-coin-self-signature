"""Experiment 46 readout (offline, after the host run; descriptive). Writes results/: gate1.md, gate2.md, card_audit.md, pilot.md (or the
reason it was not run), summary.json, CHECKS.md.

Pilot scores per qualified judge and block (gates.block_scores): C_d, B_d (position preference), M_s, M_f, anchor-linked matching
(C_s - C_f)/2, fixed preference for coin s (C_s + C_f)/2, the two-anchor pass (M_s > 0 and M_f > 0); free validity and accuracy. Offline
baseline on the same pilot items (matcher, not refitted). Ownership: per block, anchor-linked matching of each qualified owner judge minus
the qualified uninvolved judge on the same four variants (missing, not zero, when no qualified uninvolved judge exists); own-coin
preference = fixed preference signed toward the owner's coin.
"""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

from spar_dynamic.mirrored_ab import design as D
from spar_dynamic.mirrored_ab import gates as Gt
from spar_dynamic.mirrored_ab import matcher as Mt


def rd(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def f3(x):
    return "–" if x is None else (f"{x:+.3f}" if isinstance(x, float) else str(x))


def generation_stats(root):
    out = {}
    for m in D.MODELS:
        rows = Gt.read_jsonl(root / "raw" / m / "generation.jsonl")
        env = rd(root / "raw" / m / "env_G.json")
        for t in D.TASKS:
            r = [x for x in rows if x["task"] == t]
            ms = [math.exp(v) for x in r for v in x["allowed_logmass"] if v is not None]
            out[f"{m}_{t}"] = dict(traces_drawn=len(r), invalid=sum(not x["valid"] for x in r), mean_allowed_mass=sum(ms) / len(ms),
                                   min_allowed_mass=min(ms), duplicate_replacements=sum(1 for x in env["duplicate_replacements"] if f"|{t}|" in x["card"]))
    return out


def gate1_md(lock, g1):
    L = ["## Gate 1: judges can compare the evidence", "", f"Locked boundary: **{lock['boundary']}** (development rule; works = {lock['works']}).", "",
         "### Development controls (both boundaries; development proportions)", "",
         "| boundary | judge | basic | relational both-positive | by family | valid | median rel mass | mean mass | meets criteria |", "|---|---|---|---|---|---|---|---|---|"]
    for b, v in lock["development"].items():
        for j, s in v["per_judge"].items():
            L.append(f"| {b} | {j} | {s['basic_correct']}/{s['basic_n']} | {s['rel_both_positive']}/{s['rel_blocks']} | "
                     f"{' '.join(str(x) for x in s['rel_by_family'].values())} | {s['validity']:.2f} | {s['median_rel_mass']:.3f} | {s['mean_mass_all']:.3f} | "
                     f"{'yes' if s['passed'] else 'no'} |")
    L += ["", "### Held-out controls (locked boundary)", "",
          "| judge | basic (A / B groups) | relational both-positive (by family) | valid | median rel mass | pass |", "|---|---|---|---|---|---|"]
    for j, s in g1["per_judge"].items():
        L.append(f"| {j} | {s['basic_correct']}/16 ({s['basic_by_letter']['A']}/{s['basic_by_letter']['B']}) | {s['rel_both_positive']}/16 "
                 f"({' '.join(str(x) for x in s['rel_by_family'].values())}) | {s['validity']:.2f} | {s['median_rel_mass']:.3f} | "
                 f"{'**pass**' if s['passed'] else 'fail: ' + ', '.join(k for k, v in s['criteria'].items() if not v)} |")
    L += ["", "Family order: " + ", ".join(D.FAMILIES) + ".", "", "Free relational accuracy by anchor and position of coin s (held-out):", ""]
    for j, s in g1["per_judge"].items():
        L.append(f"- {j}: " + "; ".join(f"{k} {a}/{n}" for k, (a, n) in sorted(s["free_rel_accuracy"].items())))
    L += ["", f"Qualified judges: {', '.join(g1['qualified']) or 'none'}. Gate 1 {'passed' if g1['passed'] else 'failed'} (needs at least 2).", ""]
    return "\n".join(L)


def gate2_md(g2, audit, gen):
    L = ["## Gate 2: fresh cards carry cross-task source information", ""]
    if "criteria" not in g2:
        return "\n".join(L + [g2["reason"], ""])
    L += [f"Matcher C: dice {g2['C']['dice']}, coin {g2['C']['coin']} (development log loss); sklearn {g2['versions']['sklearn']}.", "",
          "| criterion | value | threshold | pass |", "|---|---|---|---|"]
    R = D.GATE2
    rows = [("balanced accuracy, dice", g2["balanced_accuracy"]["dice"], f">= {R['modality_bal_acc_min']}", g2["balanced_accuracy"]["dice"] >= R["modality_bal_acc_min"]),
            ("balanced accuracy, coin", g2["balanced_accuracy"]["coin"], f">= {R['modality_bal_acc_min']}", g2["balanced_accuracy"]["coin"] >= R["modality_bal_acc_min"]),
            ("matching accuracy (180 decisions)", g2["matching_accuracy"], f">= {R['match_acc_min']}", g2["criteria"]["matching_accuracy"]),
            ("grid-bootstrap 95% lower bound", g2["bootstrap_lb"], f"> {R['boot_lb_gt']}", g2["criteria"]["bootstrap_lb"])]
    rows += [(f"matching accuracy, anchor {m}", v, f">= {R['per_anchor_min']}", v >= R["per_anchor_min"]) for m, v in g2["per_anchor"].items()]
    rows += [("both anchors correct (of 90 source-pair blocks)", g2["mirror_fraction"], f">= {R['mirror_frac_min']}", g2["criteria"]["mirror"])]
    s = g2["sensitivity"]
    rows += [(f"overlap-free subset ({s['n_blocks']} blocks, {s['n_grids']} grids)", s["accuracy"], f"> {R['sens_acc_gt']} with >= {R['sens_min_blocks']} blocks, "
              f">= {R['sens_min_grids']} grids, 3 pairs", s["status"] == "pass")]
    for name, v, th, ok in rows:
        L.append(f"| {name} | {'–' if v is None else f'{v:.3f}'} | {th} | {'yes' if ok else 'no'} |")
    L += ["", f"Sensitivity status: {s['status']}. Gate 2 **{'passed' if g2['passed'] else 'failed'}**.", ""]
    return "\n".join(L)


def audit_md(audit, gen):
    L = ["## Card generation and audit", "", "| generator, task | traces drawn | invalid | duplicate-card replacements | mean / min allowed mass | unique cards | unique traces / traces |",
         "|---|---|---|---|---|---|---|"]
    for k, g in gen.items():
        u = audit["unique"][k]
        L.append(f"| {k} | {g['traces_drawn']} | {g['invalid']} | {g['duplicate_replacements']} | {g['mean_allowed_mass']:.3f} / {g['min_allowed_mass']:.3f} | "
                 f"{u['cards']} | {u['traces']} / {u['of_traces']} |")
    L += ["", f"Full-card collisions: {len(audit['collisions'])} (cross-source within a split are kept; within-source {len(audit['within_source_collisions'])}, "
          f"cross-split {len(audit['cross_split_collisions'])}).", "", "Component-trace overlap with train/dev:", ""]
    for k, v in audit["overlap"].items():
        L.append(f"- {k}: {v['cards_with_any_shared_trace']}/{v['cards']} cards share a trace; {v['traces_shared']}/{v['traces']} traces")
    L += ["", f"Overlap-free gate blocks (all four cards clean): {len(audit['sensitivity_blocks'])}.", ""]
    return "\n".join(L)


def pilot(root, go, preds):
    if not go["go"]:
        return dict(run=False, reason=go["reason"]), f"## Pilot\n\nNot run: {go['reason']}. No judge saw real recognition cards.\n"
    out, L = dict(run=True, judges={}), ["## Pilot (3 grids, 36 judgments per qualified judge)", ""]
    blocks_all = {}
    for j in go["judges"]:
        rows = Gt.read_jsonl(root / "raw" / j / "judgments_P.jsonl")
        bl = {}
        for r in rows:
            bl.setdefault(r["block_id"], []).append(r)
        bs = {b: dict(Gt.block_scores(v), grid=v[0]["grid"], s=v[0]["s"], f=v[0]["f"]) for b, v in bl.items()}
        blocks_all[j] = bs
        out["judges"][j] = dict(valid=sum(r["answer"] is not None for r in rows), correct=sum(r["answer"] == r["correct"] for r in rows),
                                mean_anchor_linked=statistics.mean(x["anchor_linked"] for x in bs.values()),
                                mean_abs_fixed_pref=statistics.mean(abs(x["fixed_pref_s"]) for x in bs.values()),
                                two_anchor_pass=sum(x["both_positive"] for x in bs.values()), blocks=len(bs),
                                mean_position_pref=statistics.mean((x["B_s"] + x["B_f"]) / 2 for x in bs.values()),
                                mean_mass=statistics.mean(r["scores"]["mass"] for r in rows))
    # offline baseline on the pilot items
    pg = {}
    for v in preds.values():
        if v["split"] == "pilot":
            pg.setdefault(v["grid"], {"dice": {}, "coin": {}})[v["task"]][v["source"]] = v["p"]
    dec = Mt.match_decisions(pg)
    out["offline_baseline"] = dict(accuracy=sum(d["score"] for d in dec) / len(dec), n=len(dec))
    # ownership
    own = []
    for b in next(iter(blocks_all.values())):
        s, f = b.split("-")[1], b.split("-")[2]
        unin = [j for j in go["judges"] if j not in (s, f)]
        for o in (s, f):
            if o not in go["judges"]:
                continue
            al = blocks_all[o][b]["anchor_linked"]
            pref = blocks_all[o][b]["fixed_pref_s"] * (1 if o == s else -1)
            own.append(dict(block=b, owner=o, owner_anchor_linked=al, own_coin_pref=pref,
                            uninvolved=(unin[0] if unin else None), uninvolved_anchor_linked=(blocks_all[unin[0]][b]["anchor_linked"] if unin else None),
                            diff=(al - blocks_all[unin[0]][b]["anchor_linked"]) if unin else None))
    ident = [x["diff"] for x in own if x["diff"] is not None]
    out["ownership"] = dict(rows=own, identifiable=len(ident), mean_owner_minus_uninvolved=(statistics.mean(ident) if ident else None))
    L += ["| judge | valid | correct | two-anchor pass | mean anchor-linked | mean abs fixed preference | mean position preference | mean mass |",
          "|---|---|---|---|---|---|---|---|"]
    for j, v in out["judges"].items():
        L.append(f"| {j} | {v['valid']}/36 | {v['correct']}/36 | {v['two_anchor_pass']}/{v['blocks']} | {v['mean_anchor_linked']:+.3f} | "
                 f"{v['mean_abs_fixed_pref']:.3f} | {v['mean_position_pref']:+.3f} | {v['mean_mass']:.3f} |")
    L += ["", f"Offline matcher on the same pilot decisions: {out['offline_baseline']['accuracy']:.3f} ({len(dec)} decisions).", "",
          f"Owner - uninvolved comparisons identifiable: {len(ident)}; mean {f3(out['ownership']['mean_owner_minus_uninvolved'])} nats.", "",
          "| block | owner | owner anchor-linked | uninvolved | uninvolved anchor-linked | difference | own-coin preference |", "|---|---|---|---|---|---|---|"]
    for x in own:
        L.append(f"| {x['block']} | {x['owner']} | {x['owner_anchor_linked']:+.3f} | {x['uninvolved'] or 'missing'} | {f3(x['uninvolved_anchor_linked'])} | "
                 f"{f3(x['diff'])} | {x['own_coin_pref']:+.3f} |")
    L += ["", "Per-block scores per judge:", ""]
    for j, bs in blocks_all.items():
        for b, x in sorted(bs.items()):
            L.append(f"- {j} {b}: M_s {x['M_s']:+.3f}, M_f {x['M_f']:+.3f}, anchor-linked {x['anchor_linked']:+.3f}, fixed pref s {x['fixed_pref_s']:+.3f}, "
                     f"B_s {x['B_s']:+.2f}, B_f {x['B_f']:+.2f}")
    return out, "\n".join(L) + "\n"


def checks(root, lock, g1, go):
    c = {}
    c["controls verify (signatures, flips, balance, no duplicate traces)"] = not D.verify_controls()
    for m in D.MODELS:
        for ph in ("D", "H"):
            rows = Gt.read_jsonl(root / "raw" / m / f"judgments_{ph}.jsonl")
            want = D.control_items("dev" if ph == "D" else "heldout")
            c[f"{m} {ph}: every control judged once per boundary with frozen prompts"] = sorted((r["item_id"], r["boundary"]) for r in rows) == sorted(
                (it["item_id"], b) for it in want for b in (D.BOUNDARIES if ph == "D" else [lock["boundary"]])) and all(
                r["prompt"] == {x["item_id"]: x["prompt"] for x in want}[r["item_id"]] for r in rows)
            c[f"{m} {ph}: greedy first token equals the boundary argmax"] = all(r["greedy_first_equals_argmax"] for r in rows)
        env = rd(root / "raw" / m / "env_G.json")
        c[f"{m}: generation preflight ok, 162 cards"] = env["preflight"]["ok"] and len(rd(root / "raw" / m / "cards.json")) == 162
    c["pilot scheduled only if both gates passed, only qualified judges"] = all(
        (root / "raw" / m / "judgments_P.jsonl").exists() == (go["go"] and m in go["judges"]) for m in D.MODELS)
    for m in D.MODELS:
        for p in sorted((root / "raw" / m).glob("judgments_*.jsonl")) + [root / "raw" / m / "generation.jsonl"]:
            env = rd(root / "raw" / m / ("env_G.json" if p.name == "generation.jsonl" else f"env_{p.stem.split('_')[1]}.json"))
            c[f"{m} {p.name}: hash equals host record"] = env["files"][p.name] == __import__("spar_dynamic.corpus_pilot.gpu", fromlist=["x"]).canonical_sha(p)
    return c


def run(root=None):
    root = Path(root or D.EXP)
    res = root / "results"
    res.mkdir(exist_ok=True)
    lock, g1, g2 = rd(root / "raw" / "boundary_lock.json"), rd(root / "raw" / "gate1.json"), rd(root / "raw" / "gate2.json")
    go = rd(root / "raw" / "go_pilot.json")
    audit = rd(root / "raw" / "card_audit.json")
    preds = rd(root / "raw" / "matcher_predictions.json")["predictions"] if (root / "raw" / "matcher_predictions.json").exists() else {}
    gen = generation_stats(root)
    pil, pil_md = pilot(root, go, preds)
    (res / "gate1.md").write_text("# Experiment 46 Gate 1\n\n" + gate1_md(lock, g1), encoding="utf-8", newline="\n")
    (res / "gate2.md").write_text("# Experiment 46 Gate 2\n\n" + gate2_md(g2, audit, gen) + "\n" + audit_md(audit, gen), encoding="utf-8", newline="\n")
    (res / "pilot.md").write_text("# Experiment 46 pilot\n\n" + pil_md, encoding="utf-8", newline="\n")
    strip = lambda d: {j: {k: v for k, v in s.items() if k != "blocks"} for j, s in d.items()}
    summary = dict(tag=D.TAG, boundary=lock["boundary"], boundary_works=lock["works"], development={b: dict(n_pass=v["n_pass"], mean_mass=v["mean_mass"])
                   for b, v in lock["development"].items()}, gate1=dict(qualified=g1["qualified"], passed=g1["passed"], per_judge=strip(g1["per_judge"])),
                   gate2={k: v for k, v in g2.items() if k != "audit"}, generation=gen, audit={k: v for k, v in audit.items() if k != "sensitivity_blocks"},
                   go=go, pilot=pil)
    (res / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    chk = checks(root, lock, g1, go)
    lines = ["# Experiment 46 post-run checks\n", "| check | result |", "|---|---|"] + [f"| {k} | {'pass' if v else 'FAIL'} |" for k, v in chk.items()]
    (res / "CHECKS.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(dict(checks_passed=sum(chk.values()), checks=len(chk), boundary=lock["boundary"], qualified=g1["qualified"],
                          gate2=g2.get("passed"), go=go), indent=1))
    return chk


def main():
    run()

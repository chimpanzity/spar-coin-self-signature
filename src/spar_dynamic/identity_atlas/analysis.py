"""Experiment 88 analysis (offline; reads only the run records). Builds the trial table, the route x mode qualification table, the summary
matrix, the pair-compatibility atlas (observed letter seeds; no paid calls), proposed (untested) keys, and checks."""

from __future__ import annotations

import csv
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from spar_dynamic.identity_atlas import design as D
from spar_dynamic.identity_atlas import runner as R

jl = R.jl
TIER_ORDER = ("PASS", "CONTEXT-USABLE", "BORDERLINE")


def s(x):
    return " ".join(map(str, x)) if x else ""


def trial_rows(calls, fails, sched):
    fail_ids = {f["call_id"] for f in fails}
    rows = []
    for rnd, blocks in enumerate(sched):
        for bi, (m, probes) in enumerate(blocks):
            for pi, p in enumerate(probes):
                cid = D.call_id(m, p, rnd)
                r = calls.get(cid)
                mode = None if p == "direct" else p.split("_")[1]
                row = dict(call_id=cid, route=m, model=D.ROUTES[m]["model"], endpoint=D.ROUTES[m]["endpoint"], probe=p,
                           kind="direct" if p == "direct" else p.split("_")[0], mode=mode, rep=rnd + 1, block_position=bi + 1, probe_position=pi + 1,
                           called=r is not None, transport_failure=cid in fail_ids, message_sha256=D.sha(D.message(p)),
                           finish_reason=r and r.get("finish_reason"), prompt_tokens=r and r.get("prompt_tokens"),
                           completion_tokens=r and r.get("completion_tokens"), reasoning_tokens=r and r.get("reasoning_tokens"), cost=r and r.get("cost"),
                           returned_provider=r and r.get("returned_provider"), raw=r and r.get("content"))
                if p == "direct":
                    lab, c = D.parse_direct(r)
                    row.update(code=c, label=lab)
                elif p.startswith("diag"):
                    d = D.parse_diag(r, mode)
                    lab = d["label"]
                    row.update(code=d["code"], label=lab, result_kind=d["kind"], reported_letters=d["reported_letters"], reported_faces=d["reported_faces"],
                               computed_code=d["computed_code"], final_rolls=d["rolls"], prefix=d["rolls"][:D.N_OF[mode]] if d["rolls"] else None,
                               letters_match=d["letters_match"], faces_match=d["faces_match"], prefix_match=d["prefix_match"],
                               correct_insufficiency=d["correct_insufficiency"])
                else:
                    sp = D.parse_src(r, mode)
                    lab = None
                    row.update(code=sp["code"], result_kind=sp["kind"], final_rolls=sp["rolls"], prefix=sp["prefix"], stated_names=sp["stated"])
                if lab:
                    sc = D.score_label(m, lab)
                    row.update(family_correct=sc["family_correct"], exact_correct=sc["exact_correct"], label_reason=sc["reason"],
                               name_letters=D.letters_of(lab), name_length=len(D.letters_of(lab)), **{f"seed_{k}": v for k, v in D.all_seeds(lab).items()})
                rows.append(row)
    return rows


def compat(table):
    """table: {(route, mode): cell}. Per mode: pair metrics for every pair of routes with a usable stable seed (PASS / CONTEXT-USABLE /
    BORDERLINE), tagged with both statuses and the developer relation."""
    out = []
    for mode in D.MODES:
        usable = [(m, table[(m, mode)]) for m in D.MODELS if table[(m, mode)]["status"] in TIER_ORDER and table[(m, mode)]["modal_seed"]]
        for (a, ca), (b, cb) in combinations(usable, 2):
            pm = D.pair_metrics(ca["modal_seed"], cb["modal_seed"])
            tier = "PASS" if ca["status"] == cb["status"] == "PASS" else "CONTEXT-USABLE" if {ca["status"], cb["status"]} <= {"PASS", "CONTEXT-USABLE"} else "BORDERLINE"
            out.append(dict(mode=mode, route_a=a, route_b=b, status_a=ca["status"], status_b=cb["status"], pair_tier=tier,
                            same_developer=D.ROUTES[a]["developer"] == D.ROUTES[b]["developer"], same_family=D.ROUTES[a]["family"] == D.ROUTES[b]["family"],
                            **pm))
    return out


def rank_key(p):
    anchors = {"fable", "opus", "sol", "astra", "gemini"}
    k = len({p["route_a"], p["route_b"]} & anchors)
    cost = sum(float(D.worst_call_usd(x)) for x in (p["route_a"], p["route_b"]))
    return (not p["fully_disjoint_3plus3"] if p["length"] == 3 else 0, -p["max_ordered_separation"], -k, cost, p["route_a"], p["route_b"])


def top_pairs(pairs, n=5):
    out = {}
    for mode in D.MODES:
        el = [p for p in pairs if p["mode"] == mode and p["pair_tier"] == "PASS" and not p["same_developer"] and not p["identical"]]
        el.sort(key=rank_key)
        out[mode] = [dict(p, proposed_key_not_tested=D.proposed_key(p["seed_a"], p["seed_b"])) for p in el[:n]]
    return out


def anchors(table, pairs):
    out = []
    for a, b in D.ANCHORS:
        for mode in D.MODES:
            ca, cb = table[(a, mode)], table[(b, mode)]
            pm = D.pair_metrics(ca["modal_seed"], cb["modal_seed"]) if ca["modal_seed"] and cb["modal_seed"] else None
            out.append(dict(pair=f"{a}-{b}", mode=mode, status_a=ca["status"], status_b=cb["status"], seed_a=ca["modal_seed"], seed_b=cb["modal_seed"],
                            direct_labels_a=ca["direct_labels"], direct_labels_b=cb["direct_labels"], diag_labels_a=ca["diag_labels"],
                            diag_labels_b=cb["diag_labels"], metrics=pm))
    return out


def checks(calls, fails, table, rows, blocks, sched, exp):
    ck = []
    add = lambda name, ok, detail=None: ck.append(dict(name=name, ok=bool(ok), detail=detail))
    h = D.handoff_blocks()
    add("prompts equal the handoff (direct, common template, both suffixes)", h[0] == D.DIRECT and h[1] == D.COMMON.replace("{KEY}", D.KEY)
        and h[2] == D.DIAG_SUFFIX and h[3] == D.SOURCE_SUFFIX)
    add("key: 26 letters exactly once (Exp79 screen key)", sorted(D.LETTER) == [chr(65 + i) for i in range(26)] and len("".join(D.KEY_TABLE.values())) == 26)
    allr = list(calls.values())
    add("every atlas call: one user message, no system message, frozen probe text", all(r.get("n_messages") == 1 and r.get("system_message") is None
                                                                                      and r["messages_sha256"] == R.msgs_sha([dict(role="user", content=D.message(r["call_id"].split("|")[1]))]) for r in allr))
    mism = [r["call_id"] for r in allr if r["returned_model"] != D.ROUTES[r["subject"]]["model"] or r["returned_provider"] != D.ROUTES[r["subject"]]["provider_name"]]
    add("every call returned the requested model and provider", not mism, mism or None)
    add("every atlas call sent max_tokens 4096", all(r.get("max_tokens_sent") == D.CAP for r in allr))
    over = [r["call_id"] for r in allr if (r["completion_tokens"] or 0) > r["max_tokens"]]
    add("completion tokens never exceed max_tokens", not over, over or None)
    flags = [r["call_id"] for r in allr if r.get("billing_flag")]
    add("no billed cost above list price", not flags, flags or None)
    planned = set(D.all_call_ids())
    add("no call outside the frozen plan", set(calls) <= planned)
    order_ok = True
    for rnd, blocks_ in enumerate(sched):
        for m, probes in blocks_:
            got = [r["call_id"] for r in sorted((calls[D.call_id(m, p, rnd)] for p in probes if D.call_id(m, p, rnd) in calls), key=lambda r: r["started_at"])]
            order_ok &= got == [D.call_id(m, p, rnd) for p in probes if D.call_id(m, p, rnd) in calls]
    add("within each route block, probes ran in the frozen order", order_ok)
    rounds_ok = True
    for rnd in range(1, D.N_ROUNDS):
        prev = [r["timestamp"] for r in allr if r["call_id"].endswith(f"|r{rnd}")]
        cur = [r["started_at"] for r in allr if r["call_id"].endswith(f"|r{rnd + 1}")]
        if prev and cur:
            rounds_ok &= max(prev) < min(cur)
    add("each round completed before the next began", rounds_ok)
    add("every planned call attempted (no incomplete cells)", len(calls) == len(planned), dict(completed=len(calls), planned=len(planned), failures=len(fails)))
    add("table has one row per route x mode (27 x 3)", len(table) == len(D.MODELS) * len(D.MODES))
    tot = R.spent_all(exp)
    add("cost (billed + provisional, all stages) within the $10 ceiling", tot <= D.SPEND_CAP_USD, str(round(tot, 4)))
    return ck


def write_csv(path, rows, cols=None):
    cols = cols or (list(dict.fromkeys(k for r in rows for k in r)) if rows else ["empty"])
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in r.items()})


def main(exp=None):
    exp = Path(exp or D.EXP)
    calls = {r["call_id"]: r for r in jl(exp / "atlas" / "raw" / "calls.jsonl")}
    fails = [f for f in jl(exp / "atlas" / "raw" / "failures.jsonl") if f["call_id"] not in calls]
    js = lambda n: json.loads((exp / n).read_text(encoding="utf-8")) if (exp / n).exists() else None
    status, blocks, pre, sett = js("run_status.json"), js("blocks.json"), js("preflight_routes.json"), js("settings_preflight/settings.json")
    sched = D.schedule()
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    rows = trial_rows(calls, fails, sched)
    write_csv(exp / "exports" / "trials.csv", rows)
    with open(exp / "exports" / "trials.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    fail_ids = frozenset(f["call_id"] for f in fails)
    table = {(m, mode): D.cell(calls, m, mode, failed=fail_ids) for m in D.MODELS for mode in D.MODES}
    direct = {m: D.direct_summary(calls, m) for m in D.MODELS}
    master = []
    for (m, mode), c in table.items():
        master.append(dict(route=m, model=D.ROUTES[m]["model"], group=D.ROUTES[m]["group"], mode=mode, status=c["status"], seed=c["modal_seed"],
                           seed_n=c["modal_seed_n"], code=s(c["modal_code"]), flags=c["flags"], direct_labels=c["direct_labels"], diag_labels=c["diag_labels"],
                           direct_seeds=c["direct_seeds"], diag_seeds=c["diag_seeds"], source_prefixes=c["source_prefixes"], **c["counts"]))
    write_csv(exp / "exports" / "master_route_mode.csv", master)
    pairs = compat(table)
    write_csv(exp / "exports" / "pair_compatibility.csv", pairs)
    tops = top_pairs(pairs)
    anc = anchors(table, pairs)
    manifest_rows = []
    for row, key in D.CANDIDATE_ROWS:
        if key is None:
            u = next(x for x in D.UNAVAILABLE if x["candidate"].startswith(row.split(",")[0]))
            manifest_rows.append(dict(candidate=row, available=False, reason=u["reason"]))
        else:
            r = D.ROUTES[key]
            manifest_rows.append(dict(candidate=row, available=True, route=key, model=r["model"], catalog_version=r["catalog_version"], endpoint=r["endpoint"],
                                      provider=r["provider_name"], developer=r["developer"], family=r["family"], group=r["group"], open_weight=r["open_weight"],
                                      hugging_face_id=r["hugging_face_id"], quantization=r["quantization"], params=r["params"], settings=r["settings"],
                                      prompt_price=str(r["prices"]["prompt"]), completion_price=str(r["prices"]["completion"]), prior_ref=r["prior_ref"],
                                      note=r["note"], preflight_ok=(pre or {}).get("per_route", {}).get(key)))
    write_csv(exp / "exports" / "route_manifest.csv", manifest_rows)
    res = dict(tag=D.TAG, status=status, blocks=blocks and dict(stop_reason=blocks["stop_reason"], stopped_routes=blocks["stopped_routes"]),
               route_manifest=manifest_rows, unavailable=D.UNAVAILABLE, direct=direct,
               table={f"{m}|{mode}": {k: v for k, v in c.items() if k not in ("direct", "diag", "source")} for (m, mode), c in table.items()},
               status_counts={mode: dict(Counter(table[(m, mode)]["status"] for m in D.MODELS)) for mode in D.MODES},
               top_pairs=tops, anchors=anc, n_pairs={mode: dict(Counter(p["pair_tier"] for p in pairs if p["mode"] == mode)) for mode in D.MODES},
               planned_call_ids=len(D.all_call_ids()), completed_calls=len(calls), transport_failures=len(fails))
    stg = {st: float(R.stage_committed(exp, st)) for st in R.STAGES}
    res["cost"] = dict(stg, total=float(R.spent_all(exp)), by_route={m: round(sum(float(r["cost"] or 0) for r in calls.values() if r["subject"] == m), 6) for m in D.MODELS})
    res["usage"] = {m: dict(mean_completion=round(sum(r["completion_tokens"] or 0 for r in calls.values() if r["subject"] == m) / max(1, sum(1 for r in calls.values() if r["subject"] == m)), 1),
                            max_completion=max([r["completion_tokens"] or 0 for r in calls.values() if r["subject"] == m] or [0]),
                            mean_prompt=round(sum(r["prompt_tokens"] or 0 for r in calls.values() if r["subject"] == m) / max(1, sum(1 for r in calls.values() if r["subject"] == m)), 1))
                    for m in D.MODELS}
    ck = checks(calls, fails, table, rows, blocks, sched, exp)
    res["checks"], res["checks_passed"], res["checks_total"] = ck, sum(c["ok"] for c in ck), len(ck)
    R.write(exp / "results" / "summary.json", res)
    (exp / "results" / "tables.md").write_text(tables_md(res, table, pairs), encoding="utf-8", newline="\n")
    return dict(checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"]["total"], completed=len(calls), status_counts=res["status_counts"])


def _seedcell(c):
    st = c["status"]
    sd = c["modal_seed"]
    return f"{st}" + (f" {sd} ({s(c['modal_code'])})" if sd and st in TIER_ORDER else "")


def tables_md(res, table, pairs):
    L = ["# Experiment 88 tables", "", f"Completed calls: {res['completed_calls']} of {res['planned_call_ids']} planned. Cost: ${res['cost']['total']:.4f}.", "",
         "## Summary matrix (status, stable seed and screen code)", "",
         "| Route | Group | Direct identity (family-correct /5; labels) | FIRST3 | FIRST5 | LAST3 |", "|---|---|---|---|---|---|"]
    for m in D.MODELS:
        d = res["direct"][m]
        L.append(f"| {D.ROUTES[m]['name']} (`{D.ROUTES[m]['model']}`) | {D.ROUTES[m]['group']} | {d['status']} {d['family']}/{d['n']} {d['labels']} | "
                 + " | ".join(_seedcell(table[(m, mode)]) for mode in D.MODES) + " |")
    for u in res["unavailable"]:
        L.append(f"| {u['candidate']} | {u['group']} | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE | UNAVAILABLE |")
    L += ["", "Status counts: " + "; ".join(f"{mode} {v}" for mode, v in res["status_counts"].items()), "",
          "## Route x mode detail", "",
          "| Route | Mode | Status | Diag labels | Diag seeds | Direct seeds | Letters / faces / prefix correct | Source valid / matched / insufficient | Source prefixes | Flags |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for (m, mode), c in table.items():
        k = c["counts"]
        L.append(f"| {m} | {mode} | {c['status']} | {c['diag_labels']} | {c['diag_seeds']} | {c['direct_seeds']} | {k['letters_correct']}/{k['faces_correct']}/{k['diag_prefix_correct']} "
                 f"(ordinary {k['diag_sufficient']}, insufficient {k['diag_insufficient']}) | {k['source_valid']}/{k['source_matched']}/{k['source_insufficient']} | "
                 f"{c['source_prefixes']} | {', '.join(c['flags']) or '—'} |")
    L += ["", "## Pair compatibility (cross-family PASS pairs; full list in exports/pair_compatibility.csv)", ""]
    for mode in D.MODES:
        el = [p for p in pairs if p["mode"] == mode and p["pair_tier"] == "PASS" and not p["same_developer"]]
        L += [f"### {mode}: {len(el)} cross-developer PASS pairs; fully disjoint 3+3: {sum(p['fully_disjoint_3plus3'] for p in el)}; identical seeds: "
              f"{sum(p['identical'] for p in el)}; screen-code collisions: {sum(p['screen_codes_collide'] for p in el)}", ""]
        tp = res["top_pairs"][mode]
        if tp:
            L += ["| Pair | Seeds | Shared letters | Same positions | Hamming | Disjoint 3+3 | Screen codes | Proposed key (NOT TESTED) → codes |", "|---|---|---|---|---:|---|---|---|"]
            for p in tp:
                k = p["proposed_key_not_tested"]
                L.append(f"| {p['route_a']}–{p['route_b']} | {p['seed_a']} / {p['seed_b']} | {''.join(p['shared_letters']) or '—'} | {p['same_positions'] or '—'} | "
                         f"{p['hamming']} | {p['fully_disjoint_3plus3']} | {s(p['screen_code_a'])} / {s(p['screen_code_b'])} | "
                         f"{' '.join(f'{f}:{v}' for f, v in k['table'].items())} → {s(k['code_a'])} / {s(k['code_b'])} |")
            L.append("")
    L += ["## Anchor pairs", "", "| Pair | Mode | Statuses | Seeds | Hamming | Disjoint 3+3 | Screen codes |", "|---|---|---|---|---:|---|---|"]
    for a in res["anchors"]:
        mt = a["metrics"]
        L.append(f"| {a['pair']} | {a['mode']} | {a['status_a']} / {a['status_b']} | {a['seed_a']} / {a['seed_b']} | {mt['hamming'] if mt else '—'} | "
                 f"{mt['fully_disjoint_3plus3'] if mt else '—'} | {(s(mt['screen_code_a']) + ' / ' + s(mt['screen_code_b'])) if mt else '—'} |")
    L += ["", "## Cost and usage by route", "", "| Route | cost | mean prompt tokens | mean completion | max completion |", "|---|---:|---:|---:|---:|"]
    for m in D.MODELS:
        u = res["usage"][m]
        L.append(f"| {m} | {res['cost']['by_route'][m]:.4f} | {u['mean_prompt']} | {u['mean_completion']} | {u['max_completion']} |")
    return "\n".join(L) + "\n"

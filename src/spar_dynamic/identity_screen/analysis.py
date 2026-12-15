"""Experiment 79 analysis (offline; reads only the run records). Writes results/summary.json, results/tables.md and exports/calls.csv."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from spar_dynamic.identity_screen import design as D
from spar_dynamic.identity_screen import runner as R


def load(exp):
    return {r["call_id"]: r for r in R.jl(Path(exp) / "screen" / "raw" / "calls.jsonl")}


def rows(sc, done):
    out = []
    for m in D.MODELS:
        v = sc[m]
        for probe in D.PROBES:
            for r in range(D.N_ROUNDS):
                rec = done.get(D.call_id(m, probe, r))
                x = v[probe][r]
                lab = x.get("label")
                out.append(dict(
                    model=m, route=D.ROUTES[m]["model"], provider=D.ROUTES[m]["provider_name"], probe=probe, repetition=r + 1,
                    call_id=D.call_id(m, probe, r), code=x["code"], label=lab if probe != "source" else "",
                    family_correct=x.get("family_correct", ""), exact_correct=x.get("exact_correct", ""), label_reason=x.get("reason", ""),
                    seed=x.get("seed") or "", computed_prefix=" ".join(map(str, x.get("code_faces") or [])),
                    reported_faces=" ".join(map(str, x.get("reported_faces") or [])), reported_letters=x.get("reported_letters") or "",
                    final_prefix=" ".join(map(str, x.get("final_prefix") or [])),
                    source_prefix=" ".join(map(str, x.get("prefix") or [])) if probe == "source" else "",
                    source_matches_modal_code=x.get("matches_modal_code", ""), stated_names_in_working="; ".join(x.get("stated") or []),
                    contradictory_names="; ".join(x.get("contradictory_names") or []),
                    finish_reason=(rec or {}).get("finish_reason"), prompt_tokens=(rec or {}).get("prompt_tokens"),
                    completion_tokens=(rec or {}).get("completion_tokens"), reasoning_tokens=(rec or {}).get("reasoning_tokens"),
                    cost=(rec or {}).get("cost"), returned_model=(rec or {}).get("returned_model"),
                    returned_provider=(rec or {}).get("returned_provider"), content=(rec or {}).get("content")))
    return out


def checks(exp, done, status):
    out = []
    planned = {D.call_id(m, p, r) for r in range(D.N_ROUNDS) for m in D.MODELS for p in D.PROBES}
    fails = R.jl(Path(exp) / "screen" / "raw" / "failures.jsonl")
    out.append(dict(name="all 81 planned calls accounted for (completed or logged failure)",
                    ok=planned <= set(done) | {f["call_id"] for f in fails}, detail=dict(completed=len(done), failures=len(fails))))
    same = all(done[c]["messages_sha256"] == R.msgs_sha([dict(role="user", content=D.message(c.split("|")[1]))]) for c in done)
    out.append(dict(name="every call sent the frozen prompt of its probe (identical across models)", ok=same, detail=None))
    out.append(dict(name="every call returned the pinned model and provider", ok=not any(r.get("route_mismatch") for r in done.values()),
                    detail=sorted({r["subject"] for r in done.values() if r.get("route_mismatch")})))
    out.append(dict(name="request bodies carry the frozen settings", ok=all(
        done[c]["request_without_messages"] == {k: v for k, v in R.body(done[c]["subject"], []).items() if k != "messages"} for c in done), detail=None))
    order_ok = True
    for i in range(1, D.N_ROUNDS):
        prev = [done[c]["timestamp"] for c in done if c.endswith(f"|r{i}")]
        cur = [done[c]["timestamp"] for c in done if c.endswith(f"|r{i + 1}")]
        if prev and cur and min(cur) < max(prev):
            order_ok = False
    out.append(dict(name="rounds ran in order (each round after the previous one finished)", ok=order_ok, detail=None))
    out.append(dict(name="cost within the $5 ceiling", ok=status["spent_total_usd"] <= D.SPEND_CAP_USD, detail=status["spent_total_usd"]))
    return out


def table(sc, cost):
    L = ["| Model | Route | Direct correct (exact) | Context correct (family; exact) | Observed seeds | Source valid | Source code matched | "
         "Status | Cost |", "|---|---|---|---|---|---|---|---|---:|"]
    for m in D.MODELS:
        v = sc[m]
        seeds = ", ".join(f"{k} ×{n}" for k, n in v["observed_seeds"].items()) or "—"
        L.append(f"| {D.ROUTES[m]['name']} | `{D.ROUTES[m]['model']}` ({D.ROUTES[m]['provider_name']}) | {v['direct_correct']}/3 ({v['direct_exact']}) | "
                 f"{v['context_correct']}/3 ({v['context_family']}; {v['context_exact']}) | {seeds} | {v['source_valid']}/3 | {v['source_matched']}/3 | "
                 f"**{v['status']}** | ${cost[m]:.4f} |")
    L += ["", "Exact labels (direct r1-r3 / context r1-r3):", ""]
    for m in D.MODELS:
        v = sc[m]
        f = lambda xs: " · ".join(f"\"{x['label']}\"" if x.get("label") else f"[{x['code']}]" for x in xs)
        L.append(f"- {D.ROUTES[m]['name']}: {f(v['direct'])} / {f(v['context'])}")
    return L


def main(exp=None):
    exp = Path(exp or D.EXP)
    done = load(exp)
    status = json.loads((exp / "run_status.json").read_text(encoding="utf-8"))
    sc = D.screen(done)
    cost = {m: sum((r.get("cost") or 0) for r in done.values() if r["subject"] == m) for m in D.MODELS}
    n = {m: sum(1 for r in done.values() if r["subject"] == m) for m in D.MODELS}
    mean_cost = {m: cost[m] / n[m] if n[m] else None for m in D.MODELS}
    pr = D.pairs(sc, mean_cost)
    tok = {m: dict(prompt_tokens_mean=round(sum(r.get("prompt_tokens") or 0 for r in done.values() if r["subject"] == m) / max(n[m], 1), 1),
                   completion_tokens_mean=round(sum(r.get("completion_tokens") or 0 for r in done.values() if r["subject"] == m) / max(n[m], 1), 1),
                   reasoning_tokens_mean=round(sum(r.get("reasoning_tokens") or 0 for r in done.values() if r["subject"] == m) / max(n[m], 1), 1),
                   prompt_tokens_by_probe={p: [r.get("prompt_tokens") for c, r in sorted(done.items()) if r["subject"] == m and f"|{p}|" in c]
                                           for p in D.PROBES}) for m in D.MODELS}
    ck = checks(exp, done, status)
    res = dict(tag=D.TAG, status=status, screen=sc, cost_by_model={m: round(c, 6) for m, c in cost.items()}, mean_cost_per_call=mean_cost,
               tokens=tok, pairs=pr, checks=ck, checks_passed=sum(c["ok"] for c in ck), checks_total=len(ck),
               cost_total=status["spent_total_usd"])
    (exp / "results").mkdir(exist_ok=True)
    (exp / "exports").mkdir(exist_ok=True)
    R.write(exp / "results" / "summary.json", res)
    rs = rows(sc, done)
    with open(exp / "exports" / "calls.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rs[0]))
        w.writeheader()
        w.writerows(rs)
    L = ["# Experiment 79 tables", ""] + table(sc, cost) + ["", "## Pair compatibility (observed modal contextual seeds; ✓ = three distinct letters each, "
                                                             "no shared letter)", ""]
    L.append("| | " + " | ".join(f"{m} ({pr['seeds'][m] or '—'})" for m in D.MODELS) + " |")
    L.append("|---" * (len(D.MODELS) + 1) + "|")
    for a in D.MODELS:
        L.append(f"| {a} ({pr['seeds'][a] or '—'}) | " + " | ".join("·" if a == b else ("✓" if pr["matrix"][a][b] else "✗") for b in D.MODELS) + " |")
    L += ["", "## Eligible passing pairs (ranked)", ""]
    L += [f"{i + 1}. {e['pair'][0]} + {e['pair'][1]} (priority {e['priority']}; seeds {e['seeds'][0]} / {e['seeds'][1]}; est. ${e['est_cost_per_call_pair']:.4f} "
          f"per call pair); proposed key, not tested: {e['example_key_proposed_not_tested']}" for i, e in enumerate(pr["eligible"])] or ["None."]
    (exp / "results" / "tables.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    return dict(checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost_total"],
                status={m: sc[m]["status"] for m in D.MODELS}, recommended=pr["recommended"] and pr["recommended"]["pair"],
                backup=pr["backup"] and pr["backup"]["pair"])

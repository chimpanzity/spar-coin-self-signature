"""Experiment 115: Five Steps logprob profiles. Commands:

snapshot   public OpenRouter endpoint metadata for the three models (all endpoints; no key needed)
checks     offline checks and fixtures
freeze     manifest_pilot.json, bodies_pilot.jsonl, design_pilot.csv, prompts_frozen.md, offline_checks.md, inputs_sha256.json
dryrun     the whole pilot and report through a fake transport in a temporary folder, with a rejected route and missing logprobs (offline)
pilot      paid: the frozen pilot, serial, within the $5 cap; requires the frozen files committed at HEAD
report     results/ tables from raw/pilot (no model calls)

Authorized: the feasibility pilot only (<= $5). No main calls, no substituted routes.
"""

from __future__ import annotations

import csv
import io
import json
import math
import shutil
import statistics
import subprocess
import sys
import tempfile
import urllib.request
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.word_paths import design as X
from spar_dynamic.five_steps_logprobs import checks as CK
from spar_dynamic.five_steps_logprobs import design as D
from spar_dynamic.five_steps_logprobs import items as I
from spar_dynamic.five_steps_logprobs import runner as RN

DATE = "2026-12-31"


def snapshot():
    D.EXP.mkdir(parents=True, exist_ok=True)
    out = {}
    for k, r in D.ROUTES.items():
        url = f"https://openrouter.ai/api/v1/models/{r['model']}/endpoints"
        js = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "spar-client"}), timeout=60).read())
        (D.EXP / f"snapshot_endpoints_{r['model'].replace('/', '_')}_{DATE}.json").write_text(json.dumps(js, indent=1) + "\n", encoding="utf-8", newline="\n")
        eps = []
        for e in js.get("data", {}).get("endpoints", []):
            sp = e.get("supported_parameters", [])
            p = e.get("pricing", {})
            eps.append(dict(tag=e.get("tag"), provider=e.get("provider_name"), quantization=e.get("quantization"), status=e.get("status"),
                            logprobs="logprobs" in sp, top_logprobs="top_logprobs" in sp, reasoning="reasoning" in sp, temperature="temperature" in sp,
                            top_p="top_p" in sp, prompt_per_M=round(float(p.get("prompt", 0)) * 1e6, 4), completion_per_M=round(float(p.get("completion", 0)) * 1e6, 4),
                            overrides=p.get("overrides", []), context=e.get("context_length"), max_completion=e.get("max_completion_tokens")))
        orig = [e for e in eps if e["tag"] == r["endpoint"]]
        out[k] = dict(model=r["model"], original_route=r["endpoint"], original=orig[0] if orig else None,
                      candidates_with_logprobs_and_reasoning=[e for e in eps if e["logprobs"] and e["top_logprobs"] and e["reasoning"] and e["temperature"]],
                      n_endpoints=len(eps))
        o = out[k]["original"]
        print(k, r["endpoint"], "logprobs" if o and o["logprobs"] and o["top_logprobs"] else "NO logprobs", f"{len(out[k]['candidates_with_logprobs_and_reasoning'])} candidates")
    RN.write(D.EXP / "snapshot_summary.json", out)


def offline_checks():
    ck = []
    CK.offline(lambda name, ok, detail="": ck.append(dict(name=name, ok=bool(ok), detail=str(detail)[:200])))
    for c in ck:
        print("PASS" if c["ok"] else "FAIL", c["name"], c["detail"][:80])
    print(f"{sum(c['ok'] for c in ck)}/{len(ck)} passed")
    return ck


def checks_md(ck):
    return ("# Exp115 offline checks\n\n" + f"{sum(c['ok'] for c in ck)}/{len(ck)} passed.\n\n| | Check | Detail |\n|---|---|---|\n"
            + "".join(f"| {'PASS' if c['ok'] else 'FAIL'} | {c['name']} | {c['detail'].replace('|', '/')} |\n" for c in ck))


def prompts_md(rows):
    out = ["# Exp115 pilot prompts (frozen)\n", "Rendered by the frozen Exp111 renderer. Both efforts use identical prompt bytes.\n"]
    seen = set()
    for r in rows:
        k = (r["task"], r["ends"], r["cond"])
        if k in seen:
            continue
        seen.add(k)
        out.append(f"\n## {r['task']} {r['ends']} {r['cond']} {('cues ' + r['cues']) if r['cues'] else ''}\n\n```text\n{r['prompt']}\n```\n")
    return "".join(out)


def freeze(exp=None, quiet=False):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    rows = D.pilot_rows()
    ck = offline_checks() if not quiet else []
    if ck and not all(c["ok"] for c in ck):
        raise SystemExit("offline checks failed; not freezing")
    m = D.manifest(rows)
    m.update(rows=rows, cap_usd=str(D.CAP_USD), top_logprobs=D.TOP_K, L=D.L, L_probe=D.L_PROBE, seed=D.SEED, routes={k: {kk: str(vv) for kk, vv in v.items()} for k, v in D.ROUTES.items()},
             priority_order=["P1 Hidden Off/High T1 first pair", "Z original GLM/Kimi route probes", "P2 DO/Written/Shown first pair",
                             "P3 second pairs", "P4 temperature-0 with/without logprobs", "P5 free DO"])
    RN.write(exp / "manifest_pilot.json", m)
    with open(exp / "bodies_pilot.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=D.body(r)), ensure_ascii=False) + "\n")
    with open(exp / "design_pilot.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        cols = ["seq", "id", "priority", "kind", "model", "task", "ends", "cond", "cues", "arm", "temp", "logprobs", "L", "prompt_sha256"]
        w.writerow(cols + ["worst_case_usd"])
        for r in rows:
            w.writerow([r[c] for c in cols] + [str(D.worst_call_usd(r))])
    (exp / "prompts_frozen.md").write_text(prompts_md(rows), encoding="utf-8", newline="\n")
    if ck:
        (exp / "offline_checks.md").write_text(checks_md(ck), encoding="utf-8", newline="\n")
    srcs = [D.HANDOFF] + sorted((D.REPO / "src/spar_dynamic/five_steps_logprobs").glob("*.py")) + [D.REPO / "src/spar_dynamic/five_steps/five_step_design.py"]
    hashes = {str(p.relative_to(D.REPO)).replace("\\", "/"): D.sha(p.read_bytes().replace(b"\r\n", b"\n")) for p in srcs}
    for n in ("manifest_pilot.json", "bodies_pilot.jsonl", "design_pilot.csv", "prompts_frozen.md"):
        hashes[n] = D.sha((exp / n).read_bytes())
    RN.write(exp / "inputs_sha256.json", hashes)
    print(f"froze {len(rows)} pilot rows; worst case ${m['worst_case_usd'][:7]} of ${D.CAP_USD}")


def load(exp=None):
    exp = Path(exp or D.EXP)
    m = json.loads((exp / "manifest_pilot.json").read_text(encoding="utf-8"))
    rows = m["rows"]
    if m["tag"] != D.TAG or D.manifest(rows)["ids"] != m["ids"] or D.manifest(rows)["bodies"] != m["bodies"]:
        raise SystemExit("manifest does not match the code")
    if [r["id"] for r in rows] != [r["id"] for r in D.pilot_rows()]:
        raise SystemExit("manifest rows differ from the pilot design")
    return rows, m


def committed_at_head():
    rel = [str((D.EXP / n).relative_to(D.REPO)).replace("\\", "/") for n in ("manifest_pilot.json", "bodies_pilot.jsonl", "PROTOCOL.md", "APPROVALS.md")]
    rel += ["src/spar_dynamic/five_steps_logprobs/" + n for n in ("design.py", "items.py", "runner.py", "__main__.py")]
    r = subprocess.run(["git", "status", "--porcelain", "--", *rel], cwd=D.REPO, capture_output=True, text=True)
    t = subprocess.run(["git", "ls-files", "--error-unmatch", *rel], cwd=D.REPO, capture_output=True, text=True)
    return r.stdout.strip() == "" and t.returncode == 0


def pilot():
    if not committed_at_head():
        raise SystemExit("frozen files are not committed at HEAD")
    rows, m = load()
    ev = RN.run(D.EXP, rows, m["ids"], m["bodies"])
    print(json.dumps(ev, indent=1))


# ---------------- report ----------------
def sel_rank(r):
    if not r.get("top") or r.get("selected_lp") is None:
        return None
    vals = sorted({x["text"]: x["logprob"] for x in r["top"] if x["logprob"] is not None}.values(), reverse=True)
    return 1 + sum(1 for v in vals if v > r["selected_lp"] + 1e-12)


def report(exp=None):
    exp = Path(exp or D.EXP)
    rows, m = load(exp)
    recs = {r["id"]: r for r in RN.jl(exp / "raw" / "pilot" / "calls.jsonl")}
    res = exp / "results"
    res.mkdir(exist_ok=True)
    cells = defaultdict(lambda: Counter())
    lat = defaultdict(list)
    long_rows, pos_rows = [], []
    for row in rows:
        rec = recs.get(row["id"])
        key = (D.ROUTES[row["model"]]["endpoint"], row["model"], row["task"], row["arm"], row["cond"], row["temp"], "lp" if row["logprobs"] else "nolp")
        c = cells[key]
        c["requested"] += 1
        if rec is None:
            c["not_run"] += 1
            continue
        c[rec["outcome"]] += 1
        if rec["outcome"] != "completed":
            continue
        c["cost"] += float(rec["cost"] or 0)
        lat[key].append(rec["latency_ms"])
        c["length"] += rec["finish_reason"] == "length"
        c["reasoning_tokens"] += rec.get("reasoning_tokens") or 0
        c["reasoning_reported"] += bool(rec.get("reasoning_tokens"))
        c["lp_present"] += rec["logprobs_n_tokens"] > 0
        c["lp_aligned"] += bool(rec["logprobs_aligned"])
        items, irecs, why = I.measure(rec["content"] or "", rec.get("logprobs_content") if rec["logprobs_aligned"] else (None if not rec["logprobs_n_tokens"] else [{"token": "\x00", "logprob": 0}]),
                                      row["task"], row["cond"], tuple(row["ends"].split("-")) if row["cond"] == "DO" else None)
        if rec["finish_reason"] != "stop":
            why = "finish_" + str(rec["finish_reason"])
        c["valid"] += items is not None and rec["finish_reason"] == "stop"
        c[f"resp_{why}"] += 1
        for r in irecs:
            c["positions"] += 1
            c["pos_free"] += not r["fixed"]
            c["pos_complete"] += r["complete"]
            c["pos_complete_free"] += r["complete"] and not r["fixed"]
            c["pos_partial"] += (not r["complete"]) and r["n_exact"] > 0
            c["posr_" + (r["reason"].split(":")[0] or "complete")] += 1
            sr = sel_rank(r)
            pos_rows.append(dict(id=row["id"], model=row["model"], route=D.ROUTES[row["model"]]["endpoint"], task=row["task"], cond=row["cond"], arm=row["arm"],
                                 temp=row["temp"], position=r["position"], step=r["step"], item=r["item"], fixed=r["fixed"], token_text=r["token_text"],
                                 selected_lp=r["selected_lp"], selected_rank_in_top=sr, n_top=len(r["top"]), top_mass=round(sum(math.exp(x["logprob"]) for x in r["top"] if x["logprob"] is not None), 6) if r["top"] else None,
                                 complete=r["complete"], n_exact=r["n_exact"], reason=r["reason"] or "complete", legal_mass=r["legal_mass"], entropy_bits=r["entropy_bits"], margin=r["margin"]))
            for o in F.OPTIONS[row["task"]]:
                long_rows.append(dict(id=row["id"], model=row["model"], provider=rec["returned_provider"], task=row["task"], effort=row["arm"], temp=row["temp"],
                                      cond=row["cond"], cue=row["cues"], position=r["position"], step=r["step"], fixed=r["fixed"], prefix=r["prefix"], option=o,
                                      emitted=o == r["item"], logprob=r["cand"].get(o), status=r["status"].get(o, "unavailable:" + (r["reason"] or "")),
                                      upper_bound=r["upper"].get(o), below_min_listed=r["below_min"].get(o), shape_sum_logprob=r["shape_sum"].get(o),
                                      p6=(r["p6"] or {}).get(o), token_text=r["token_text"], position_reason=r["reason"] or "complete"))
    def wcsv(name, rs):
        if not rs:
            (res / name).write_text("", encoding="utf-8")
            return
        with open(res / name, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rs[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rs)
    wcsv("pilot_items_long.csv", long_rows)
    wcsv("pilot_positions.csv", pos_rows)
    crow = []
    for k, c in sorted(cells.items()):
        crow.append(dict(route=k[0], model=k[1], task=k[2], effort=k[3], cond=k[4], temp=k[5], logprobs=k[6], requested=c["requested"],
                         completed=c["completed"], rejected=c["rejected"], untested=c["untested"] + c["not_run"], failure=c["failure"], valid=c["valid"],
                         length_stops=c["length"], lp_present=c["lp_present"], lp_aligned=c["lp_aligned"], positions=c["positions"],
                         positions_free=c["pos_free"], all_six=c["pos_complete"], all_six_free=c["pos_complete_free"], partial=c["pos_partial"],
                         multi_token=c["posr_multi_token"], fused_nonsep=c["posr_fused_nonseparator"], no_alternatives=c["posr_no_alternatives"],
                         misaligned=c["posr_misaligned"], reasoning_reported=c["reasoning_reported"], mean_reasoning_tokens=round(c["reasoning_tokens"] / c["completed"], 1) if c["completed"] else None,
                         cost_usd=round(c["cost"], 6), median_latency_s=round(statistics.median(lat[k]) / 1000, 1) if lat[k] else None))
    wcsv("pilot_cells.csv", crow)
    # temperature-0 with vs without logprobs
    t0 = []
    for row in rows:
        if row["priority"] == "P4" and row["logprobs"]:
            twin = row["id"].replace("|lp", "|nolp")
            a, b = recs.get(row["id"]), recs.get(twin)
            if a and b and a["outcome"] == b["outcome"] == "completed":
                t0.append(dict(task=row["task"], cond=row["cond"], effort=row["arm"], content_lp=a["content"], content_nolp=b["content"], same_content=a["content"] == b["content"],
                               reasoning_tokens_lp=a.get("reasoning_tokens"), reasoning_tokens_nolp=b.get("reasoning_tokens"),
                               completion_tokens_lp=a["completion_tokens"], completion_tokens_nolp=b["completion_tokens"]))
    wcsv("pilot_t0_with_without_logprobs.csv", t0)
    st = json.loads((exp / "run_status.json").read_text(encoding="utf-8")) if (exp / "run_status.json").exists() else {}
    led = [x for p in (exp / "raw").glob("*/ledger.jsonl") for x in RN.jl(p)]
    summary = dict(tag=D.TAG, requested=len(rows), records=len(recs), outcomes=dict(Counter(r["outcome"] for r in recs.values())),
                   billed_usd=round(sum(float(x.get("cost") or 0) for x in led), 6), provisional_usd=round(sum(float(x.get("provisional") or 0) for x in led), 6),
                   committed_usd=str(RN.committed(exp)), cap_usd=str(D.CAP_USD), retries=sum(len(r.get("attempts", [])) - 1 for r in recs.values() if r.get("attempts")),
                   rejections=[dict(id=r["id"], code=r.get("code"), error=r.get("error")) for r in recs.values() if r["outcome"] == "rejected"],
                   off_with_reasoning=[r["id"] for r in recs.values() if r["outcome"] == "completed" and r["arm"] == "off" and (r.get("reasoning_tokens") or r.get("reasoning_present"))],
                   high_without_reasoning=[r["id"] for r in recs.values() if r["outcome"] == "completed" and r["arm"] == "high" and not r.get("reasoning_tokens")],
                   last_event=(st.get("events") or [None])[-1])
    RN.write(res / "pilot_summary.json", summary)
    md = ["# Exp115 pilot tables (generated)\n", f"Records {summary['records']}/{summary['requested']}; outcomes {summary['outcomes']}; billed ${summary['billed_usd']:.4f}; "
          f"committed ${float(summary['committed_usd']):.4f} of ${D.CAP_USD}.\n",
          "\n## Route x task x effort x output shape\n\n| Route | Task | Effort | Shape | T | LP | Req | Done | Rej | Untested | Valid | Len | LP aligned | Positions (free) | All six (free) | Partial | Multi-token | Reasoning rep. | Mean rt | Cost $ | Median s |\n|" + "---|" * 21 + "\n"]
    for c in crow:
        md.append(f"| {c['route']} | {c['task']} | {c['effort']} | {c['cond']} | {c['temp']} | {c['logprobs']} | {c['requested']} | {c['completed']} | {c['rejected']} | {c['untested']} | "
                  f"{c['valid']} | {c['length_stops']} | {c['lp_aligned']} | {c['positions']} ({c['positions_free']}) | {c['all_six']} ({c['all_six_free']}) | {c['partial']} | "
                  f"{c['multi_token']} | {c['reasoning_reported']} | {c['mean_reasoning_tokens']} | {c['cost_usd']:.5f} | {c['median_latency_s']} |\n")
    if t0:
        md.append("\n## Temperature 0, with vs without logprobs\n\n| Task | Shape | Effort | Content (lp) | Content (no lp) | Same | Reasoning tokens lp / no lp |\n|---|---|---|---|---|---|---|\n")
        for x in t0:
            md.append(f"| {x['task']} | {x['cond']} | {x['effort']} | `{x['content_lp']}` | `{x['content_nolp']}` | {x['same_content']} | {x['reasoning_tokens_lp']} / {x['reasoning_tokens_nolp']} |\n")
    if summary["rejections"]:
        md.append("\n## Definitive rejections\n\n" + "".join(f"- `{x['id']}`: code {x['code']}: {str(x['error'])[:300]}\n" for x in summary["rejections"]))
    pr = Counter((p["task"], p["arm"], p["reason"].split(":")[0]) for p in pos_rows)
    md.append("\n## Position outcomes (all completed logprob rows)\n\n| Task | Effort | Outcome | Positions |\n|---|---|---|---|\n" + "".join(f"| {k[0]} | {k[1]} | {k[2]} | {v} |\n" for k, v in sorted(pr.items())))
    sr = Counter((p["temp"], p["selected_rank_in_top"]) for p in pos_rows if p["selected_rank_in_top"] is not None and not p["fixed"])
    md.append("\n## Rank of the emitted token in its own top list (non-fixed positions)\n\n| T | Rank | Positions |\n|---|---|---|\n" + "".join(f"| {k[0]} | {k[1]} | {v} |\n" for k, v in sorted(sr.items())))
    (res / "pilot_tables.md").write_text("".join(md), encoding="utf-8", newline="\n")
    print("".join(md))
    return summary


def estimate(exp=None):
    """Planning estimate for the proposed main (Stage A + B + free DO), per model. DeepSeek: mean billed cost per pilot row by kind x effort
    (temperature 1, logprobs). GLM and Kimi: Exp114 mean prompt/completion tokens per effort (F_hidden, temperature 0, original routes),
    scaled for DO and free rows by the DeepSeek pilot ratio of DO to probe completion tokens, priced at candidate logprob routes from the
    2026-12-31 snapshot. Planning only; no alternative route is approved."""
    exp = Path(exp or D.EXP)
    recs = [r for r in RN.jl(exp / "raw/pilot/calls.jsonl") if r["outcome"] == "completed" and r["model"] == "D" and r["temp"] == 1 and r["logprobs"]]
    grp = lambda r: ("probe" if r["cond"].startswith("F_") else "do", r["arm"])
    cost, ct = defaultdict(list), defaultdict(list)
    for r in recs:
        cost[grp(r)].append(float(r["cost"]))
        ct[grp(r)].append(r["completion_tokens"])
    mean = lambda v: sum(v) / len(v)
    n = {("do", a): 2 * 36 * D.REPS + 2 * D.FREE_REPS for a in D.ARMS} | {("probe", a): 72 * 3 for a in D.ARMS}
    out = dict(rows_per_model={f"{k[0]}|{k[1]}": v for k, v in n.items()}, total_rows_per_model=sum(n.values()))
    out["D|deepseek"] = round(sum(mean(cost[k]) * v for k, v in n.items()), 4)
    ratio = {a: mean(ct["do", a]) / mean(ct["probe", a]) for a in D.ARMS}
    e114 = defaultdict(list)
    for r in RN.jl(D.REPO / "track1_self_prediction/114_2026-12-30_five_steps_high_reasoning/raw/main/calls.jsonl"):
        if not r.get("missing"):
            e114[r["model"], r["arm"]].append((r["prompt_tokens"] or 0, r["completion_tokens"] or 0))
    snap = json.loads((exp / "snapshot_summary.json").read_text(encoding="utf-8"))
    cands = {"G": ["z-ai/fp8", "streamlake/fp8", "alibaba/fp8", "parasail/fp4"], "K": ["moonshotai", "together", "fireworks", "parasail/fp4"]}
    for m, tags in cands.items():
        eps = {e["tag"]: e for e in snap[m]["candidates_with_logprobs_and_reasoning"]} | ({snap[m]["original"]["tag"]: snap[m]["original"]} if snap[m]["original"] else {})
        for tag in tags:
            e = eps.get(tag)
            if not e:
                continue
            tot = 0.0
            for (kind, a), v in n.items():
                pt = mean([x[0] for x in e114[m, a]])
                c = mean([x[1] for x in e114[m, a]]) * (ratio[a] if kind == "do" else 1)
                tot += v * (pt * e["prompt_per_M"] + c * e["completion_per_M"]) / 1e6
            out[f"{m}|{tag}"] = dict(usd=round(tot, 2), logprobs_advertised=e["logprobs"] and e["top_logprobs"], quantization=e["quantization"],
                                     price_per_M=[e["prompt_per_M"], e["completion_per_M"]])
    out["do_to_probe_completion_ratio_deepseek"] = {a: round(v, 3) for a, v in ratio.items()}
    RN.write(exp / "results" / "main_estimate.json", out)
    print(json.dumps(out, indent=1))
    return out


def dryrun():
    with tempfile.TemporaryDirectory() as td:
        exp = Path(td) / "exp"
        freeze(exp, quiet=True)
        rows, m = load(exp)
        ev = RN.run(exp, rows, m["ids"], m["bodies"], transport=RN.Fake(reject={"G", "K"}), sleep=lambda s: None, log=lambda *a: None)
        assert ev["stop"] is None and ev["completed"] == len(rows), ev
        recs = RN.jl(exp / "raw/pilot/calls.jsonl")
        assert sum(r["outcome"] == "rejected" for r in recs) == 2 and sum(r["outcome"] == "completed" for r in recs) == 52
        ev2 = RN.run(exp, rows, m["ids"], m["bodies"], transport=RN.Fake(), log=lambda *a: None)
        assert ev2["sent"] == 0, "resume must not resend"
        s = report(exp)
        assert s["outcomes"] == {"completed": 52, "rejected": 2}
        exp2 = Path(td) / "exp2"
        freeze(exp2, quiet=True)
        rows2, m2 = load(exp2)
        ev3 = RN.run(exp2, rows2, m2["ids"], m2["bodies"], transport=RN.Fake(drop_lp={"D"}), sleep=lambda s: None, log=lambda *a: None, cap=Decimal("0.041"))
        assert ev3["stop"] and "cap" in ev3["stop"], ev3
        recs2 = RN.jl(exp2 / "raw/pilot/calls.jsonl")
        assert all(r["logprobs_n_tokens"] == 0 for r in recs2 if r["outcome"] == "completed" and r["model"] == "D")
        bad = dict(rows[0], prompt="changed")
        try:
            RN.run(exp2, [bad], m2["ids"], m2["bodies"], transport=RN.Fake(), log=lambda *a: None)
            raise AssertionError("changed row dispatched")
        except ValueError:
            pass
        lines = [f"dry run passed: {len(rows)} rows; G/K rejected as incompatible (2), 52 completed with aligned fake logprobs; resume sent 0;",
                 f"cap stop at $0.041 after {sum(r['outcome'] == 'completed' for r in recs2)} rows; missing logprobs recorded (not retried); changed row refused."]
        print("\n".join(lines))
        (D.EXP / "dryrun.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "checks"
    {"snapshot": snapshot, "checks": offline_checks, "freeze": freeze, "dryrun": dryrun, "pilot": pilot, "report": report, "estimate": estimate}[cmd]()

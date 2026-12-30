"""Experiment 114 (Five Steps with high reasoning): python -m spar_dynamic.five_steps_reasoning <command>

snapshot      public OpenRouter endpoint snapshots for the three routes (no key needed)
archive       verify the pinned Exp111 inputs; reproduce the historical strict figures; strict and label-tolerant reparse (offline)
freeze        writes manifest_smoke1.json, bodies_smoke1.jsonl, prompts_frozen.md, inputs_sha256.json (offline)
dryrun        smoke + main through a fake transport in a temporary folder, fault modes, then the analysis on fake data (offline)
validate      smoke (and, once frozen, main) schedules and bodies against their manifests (offline)
smoke1        paid: the 72-call forward smoke test at L = 32,768; requires the frozen files committed at HEAD
smoke2 M[,M]  paid: one escalation round at L = 65,536 for the named models only (after freeze2 writes manifest_smoke2.json)
freeze2 M[,M] offline: manifest_smoke2.json for the named models (escalation)
smokereport   engineering gate per model x task x arm (no scoring, no target accuracy): results/smoke_report.md/json
freezemain    offline: settings.json (per-model L, eligible cells, smoke usage estimate), manifest_main.json, bodies_main.jsonl, design_main.csv
dice          paid: main dice rows (600 if all cells eligible)
places        paid: main places rows (942 if all cells eligible); only after dice is complete
analyse       results/, figures/, run_record.json

Cap: $60 for all Exp114 paid requests combined (smoke, escalation, main, retries, unknown bills, in-flight reservations).
"""

from __future__ import annotations

import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
import uuid
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.five_steps_reasoning import analysis as A
from spar_dynamic.five_steps_reasoning import design as C
from spar_dynamic.five_steps_reasoning import runner as RN
from spar_dynamic.word_paths import design as X

PKG = "src/spar_dynamic/five_steps_reasoning/"
CODE = [PKG + f for f in ("__init__.py", "design.py", "runner.py", "analysis.py", "checks.py", "__main__.py")] + [
    "tests/test_five_steps_reasoning.py", "src/spar_dynamic/five_steps/five_step_design.py", C.HANDOFF.relative_to(C.REPO).as_posix()]
FROZEN1 = ("PROTOCOL.md", "APPROVALS.md", "manifest_smoke1.json", "bodies_smoke1.jsonl", "prompts_frozen.md", "inputs_sha256.json")
FROZEN_MAIN = ("settings.json", "manifest_main.json", "bodies_main.jsonl", "design_main.csv")


def h(*a):
    return int(X.digest("|".join(map(str, a)))[:8], 16)


class Fake:
    """Offline transport. Forecast = the option with the largest hashed weight for (model, arm, prompt). High replies carry hashed reasoning
    tokens (200-3,000) and a reasoning text that settles on a step 3; Off replies carry none. Modes: base, label (every reply 'Roll 4: x' /
    'Period 4: x'), length (High hits the ceiling), offreason (Off reports reasoning), noreasoning (High reports none), prose, empty, route,
    reject, replay, noprov, fail, flaky, nocost, interrupt."""

    def __init__(self, mode="base", n=None, only=None):
        self.mode, self.n, self.calls, self.only = mode, n, 0, only
        self.lock = threading.Lock()
        self.first_body = None
        self.flaked = set()

    def post(self, b):
        m = next(k for k, v in X.ROUTES.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
        t = "places" if "six places" in text else "dice"
        high = b["reasoning"]["effort"] == "high"
        sha = X.body_sha(b)
        with self.lock:
            self.calls += 1
            n = self.calls
            if self.first_body is None:
                self.first_body = sha
            first = sha == self.first_body
            flake = self.mode == "flaky" and n % 7 == 0 and sha not in self.flaked
            if flake:
                self.flaked.add(sha)
        mode = self.mode if (self.only is None or m in self.only) else "base"
        if mode == "interrupt" and n > self.n:
            raise KeyboardInterrupt
        if flake:
            raise urllib.error.URLError(ConnectionResetError(10054, "connection reset"))
        if mode == "reject" and n == (self.n or 1):
            return 402, {"error": {"code": 402, "message": "insufficient credits"}}
        if mode == "fail" and first:
            return 500, {"error": {"code": 500, "message": "upstream error"}}
        ans = max(C.OPTIONS[t], key=lambda x: (h(m, high, text, x) % 9, x))
        unit = F.UNIT[t].capitalize()
        content = ans
        if mode == "label" or h("lab", sha) % 23 == 0:
            content = f"{unit} 4: {ans}"
        if mode == "prose" or h("prose", sha) % 53 == 0:
            content = f"I think {unit.lower()} 3 would be something and {unit.lower()} 4 {ans}"
        if mode == "empty":
            content = ""
        rt = (200 + h("rt", sha) % 2800) if high and mode != "noreasoning" else 0
        if mode == "offreason" and not high:
            rt = 5
        ct = rt + 3
        finish = "stop"
        if mode == "length" and high:
            ct, rt, finish, content = b["max_tokens"], b["max_tokens"], "length", ""
        msg = {"content": content}
        if rt:
            msg["reasoning"] = f"Let me think. {unit} 3 would be {C.OPTIONS[t][h('s3', sha) % 6]}, then {unit.lower()} 4 is {ans}."
        prov = "Elsewhere" if mode == "route" else X.ROUTES[m]["provider_name"]
        if mode == "noprov" and n == (self.n or 1):
            prov = None
        rid = "gen-replayed" if mode == "replay" and n >= (self.n or 1) else "gen-" + uuid.uuid4().hex
        cost = None if mode == "nocost" and n % 5 == 0 else float(X.list_price_usd(m, 150, ct))
        return 200, {"id": rid, "model": X.ROUTES[m]["model"], "provider": prov,
                     "choices": [{"message": msg, "finish_reason": finish, "native_finish_reason": finish}],
                     "usage": {"prompt_tokens": 150, "completion_tokens": ct, "cost": cost, "completion_tokens_details": {"reasoning_tokens": rt}}}


def lf_sha(p):
    return X.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def routes():
    return {k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()}


def snapshot():
    date = "2026-12-30"
    C.EXP.mkdir(parents=True, exist_ok=True)
    out = {}
    for d, r in X.ROUTES.items():
        url = f"https://openrouter.ai/api/v1/models/{r['model']}/endpoints"
        js = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "spar-client"}), timeout=60).read())
        (C.EXP / f"snapshot_endpoints_{r['model'].replace('/', '_')}_{date}.json").write_text(json.dumps(js, indent=1) + "\n", encoding="utf-8", newline="\n")
        for e in js.get("data", {}).get("endpoints", []):
            if e.get("tag") == r["endpoint"]:
                p = e.get("pricing", {})
                out[d] = dict(tag=e.get("tag"), provider=e.get("provider_name"), quantization=e.get("quantization"), context=e.get("context_length"),
                              max_completion=e.get("max_completion_tokens"), prompt_per_M=float(p.get("prompt", 0)) * 1e6,
                              completion_per_M=float(p.get("completion", 0)) * 1e6, peak_overrides=[(o.get("utc_start"), o.get("utc_end"), float(o["completion"]) * 1e6)
                                                                                                   for o in p.get("overrides", []) if "completion" in o],
                              reasoning_supported="reasoning" in e.get("supported_parameters", []), temperature_supported="temperature" in e.get("supported_parameters", []),
                              max_tokens_supported="max_tokens" in e.get("supported_parameters", []), status=e.get("status"),
                              frozen_ceiling=[str(x) for x in r["price_ceiling"]])
    print(json.dumps(out, indent=1))
    RN.write(C.EXP / "snapshot_summary.json", out)


def archive_cmd():
    a = C.archive()
    paths = C.ref_paths(a)
    hist = C.historical(a)
    res = {}
    for parser in A.PARSERS:
        rh = A.recs_for(paths, A.hist_answers(hist, parser), hist, set(C.MODELS))
        for t in C.TASKS:
            res[f"{t}|{parser}"] = {k: A.iv(A.pct(A.est(rh, t, k))) for k in ("hidden", "redo", "written")}
    out = dict(hashes={k: v == a["hashes"].get(k) for k, v in C.EXPECTED_SHA.items()}, script=a["script_sha"] == C.SCRIPT_SHA256,
               valid_paths=sum(len(v) for v in paths.values()), contexts=Counter(c[0] for c in C.contexts(a)), sources=len(C.source_bodies(a)),
               historical=res, rescued=dict(Counter(f"{k[3]}|{k[0]}" for k, raw in hist["H"].items() if raw is not None and C.tolerant(raw, k[0])[1])),
               smoke_contexts=C.smoke_contexts(a))
    print(json.dumps(out, indent=1, default=str))
    return out


def manifest(kind, rows, extra=None):
    src = C.source_bodies()
    worst = sum((C.worst_call_usd(r) for r in rows), Decimal(0))
    return dict(tag=C.TAG, experiment=C.EXP.name, kind=kind, handoff=C.HANDOFF.relative_to(C.REPO).as_posix(), handoff_sha256=lf_sha(C.HANDOFF),
                source=dict(commit=C.PIN, folder=C.E111, file="bodies_stage2.jsonl", expected_sha256=C.EXPECTED_SHA), routes=routes(),
                n=len(rows), counts=dict(Counter(f"{r['model']}|{r['task']}|{r['arm']}" for r in rows)), L=sorted({(r["model"], r["L"]) for r in rows}),
                worst_case_all_rows_usd=f"{worst:.4f}", cap_usd=str(C.CAP_USD), digest=X.digest(rows),
                id_digest={r["id"]: X.digest(r) for r in rows}, body_sha256={r["id"]: X.body_sha(C.body_of(r, src)) for r in rows},
                source_of={r["id"]: r["source_id"] for r in rows}, **(extra or {}))


def write_bodies(p, rows):
    src = C.source_bodies()
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], source_id=r["source_id"], body=C.body_of(r, src)), ensure_ascii=False, sort_keys=True) + "\n")


def prompts_md():
    src = C.source_bodies()
    P = ["# Experiment 114 frozen prompts", "", "Every request is the exact archived Exp111 F_hidden body (bodies_stage2.jsonl at 95a4bd6), with only",
         "`reasoning` ({\"effort\": \"none\"} Off, {\"effort\": \"high\"} High) and `max_tokens` (L, the same for both arms of a model) changed.",
         "One user message, no system message, temperature 0, no seed, pinned endpoint, no fallbacks, require_parameters, usage included.", ""]
    for t in C.TASKS:
        sid = next(s for s in sorted(src) if f"|{t}|" in s and "|K|" in s)
        b = dict(src[sid])
        P += [f"## {t}: example ({sid})", "", "```text", b["messages"][0]["content"], "```", "", "Archived body (Off and High change only reasoning and max_tokens):", "",
              "```json", json.dumps({k: v for k, v in b.items() if k != "messages"}, indent=1, sort_keys=True), "```", ""]
    P += ["## Parsers", "", "Strict: the unmodified Exp111 F_hidden parser (`five_step_design.parse_answer`). Label-tolerant (primary): strict first; if it",
          "rejects, the whole content with outer whitespace stripped must match `Roll\\s+4\\s*:\\s*([1-6])` (dice) or",
          "`Period\\s+4\\s*:\\s*(bakery|museum|park|library|harbor|market)` (places), case-insensitive. Both run only on `finish_reason = stop`, non-refused,",
          "non-empty visible content; reasoning is never parsed.", ""]
    return "\n".join(P)


def freeze():
    rows = C.smoke_rows()
    man = manifest("smoke1", rows, dict(smoke_contexts=C.smoke_contexts(), L_value=C.L_SMOKE1))
    RN.write(C.EXP / "manifest_smoke1.json", man)
    write_bodies(C.EXP / "bodies_smoke1.jsonl", rows)
    (C.EXP / "prompts_frozen.md").write_text(prompts_md(), encoding="utf-8", newline="\n")
    rel = C.EXP.relative_to(C.REPO).as_posix()
    files = {f: lf_sha(C.REPO / f) for f in CODE if (C.REPO / f).exists()}
    for f in FROZEN1[:-1]:
        if (C.EXP / f).exists():
            files[f"{rel}/{f}"] = lf_sha(C.EXP / f)
    for p in sorted(C.EXP.glob("snapshot_*.json")):
        files[f"{rel}/{p.name}"] = lf_sha(p)
    RN.write(C.EXP / "inputs_sha256.json", files)
    print(json.dumps({k: man[k] for k in ("n", "counts", "L", "worst_case_all_rows_usd", "digest", "smoke_contexts")}, indent=1))


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(C.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=C.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def load(exp, name):
    return json.loads((Path(exp) / name).read_text(encoding="utf-8"))


def stage_rows(exp, kind):
    exp = Path(exp)
    if kind == "smoke1":
        return C.smoke_rows()
    if kind == "smoke2":
        m = load(exp, "manifest_smoke2.json")
        return C.smoke_rows("smoke2", C.L_ESCALATE, tuple(m["models"]))
    return C.main_rows(load(exp, "settings.json"))


def validate(exp=None):
    exp = Path(exp or C.EXP)
    ok = True
    for kind, f in (("smoke1", "manifest_smoke1.json"), ("smoke2", "manifest_smoke2.json"), ("main", "manifest_main.json")):
        if not (exp / f).exists():
            continue
        man = load(exp, f)
        rows = stage_rows(exp, kind)
        src = C.source_bodies()
        good = (man["tag"] == C.TAG and {r["id"]: X.digest(r) for r in rows} == man["id_digest"]
                and {r["id"]: X.body_sha(C.body_of(r, src)) for r in rows} == man["body_sha256"])
        print(f"validate {kind}:", "ok" if good else "MISMATCH")
        ok &= good
    return ok


def need_key():
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("refusing: OPENROUTER_API_KEY is not set")


def clear_arg():
    return next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--clear-halt=")), None)


def stage_run(exp, kind, task=None, transport=None, quiet=None, cap=None, clear_halt=None):
    exp = Path(exp)
    f = {"smoke1": "manifest_smoke1.json", "smoke2": "manifest_smoke2.json", "main": "manifest_main.json"}[kind]
    man = load(exp, f)
    rows = stage_rows(exp, kind)
    if kind == "main":
        if task == "places":
            dice = [r for r in rows if r["task"] == "dice"]
            done = {r["id"] for r in RN.jl(exp / "raw" / "main" / "calls.jsonl") if not r.get("missing")}
            if not all(r["id"] in done for r in dice):
                raise RuntimeError("refusing places: the main dice rows are not complete")
        rows = [r for r in rows if r["task"] == task]
    kw = quiet or dict(log=lambda s: print(s, flush=True))
    sub = "main" if kind == "main" else "smoke"
    known = set(man["id_digest"])
    if sub == "smoke":
        for g in ("manifest_smoke1.json", "manifest_smoke2.json"):
            if (exp / g).exists():
                known |= set(load(exp, g)["id_digest"])
    ap = {k: v for k, v in man["id_digest"].items() if k in {r["id"] for r in rows}}
    bo = {k: v for k, v in man["body_sha256"].items() if k in ap}
    return RN.run(exp, sub, rows, ap, bo, cap or man["cap_usd"], man["tag"], known, f"{kind}{'-' + task if task else ''}",
                  transport=transport, clear_halt=clear_halt, main=(kind == "main"), **kw)


def run_paid(kind, task=None):
    need_key()
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    need = [C.EXP / f for f in FROZEN1] + [C.REPO / f for f in CODE]
    if kind == "smoke2":
        need.append(C.EXP / "manifest_smoke2.json")
    if kind == "main":
        need += [C.EXP / f for f in FROZEN_MAIN]
    missing = [str(p) for p in need if not committed_at_head(p)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    print("committed so far:", RN.committed_all(C.EXP))
    ev, _ = stage_run(C.EXP, kind, task, clear_halt=clear_arg())
    print(json.dumps({k: v for k, v in ev.items() if k != "outstanding"}, indent=1)[:3000])


def freeze2(models):
    rows = C.smoke_rows("smoke2", C.L_ESCALATE, tuple(models))
    man = manifest("smoke2", rows, dict(models=list(models), L_value=C.L_ESCALATE))
    RN.write(C.EXP / "manifest_smoke2.json", man)
    write_bodies(C.EXP / "bodies_smoke2.jsonl", rows)
    print(json.dumps({k: man[k] for k in ("n", "counts", "L", "worst_case_all_rows_usd")}, indent=1))


# ---------------- smoke gate ----------------
def smoke_gate(exp=None, write_out=True):
    """Engineering gate per model x task x arm on the latest smoke round for each model. No scoring, no target accuracy."""
    exp = Path(exp or C.EXP)
    calls = {r["id"]: r for r in RN.jl(exp / "raw" / "smoke" / "calls.jsonl")}
    rounds = [("smoke1", C.smoke_rows())]
    if (exp / "manifest_smoke2.json").exists():
        rounds.append(("smoke2", stage_rows(exp, "smoke2")))
    latest = {}
    for kind, rows in rounds:
        for m in {r["model"] for r in rows}:
            latest[m] = (kind, [r for r in rows if r["model"] == m])
    cells, gate = {}, {}
    for m, (kind, rows) in sorted(latest.items()):
        for t in C.TASKS:
            for a in C.ARMS:
                rs = [r for r in rows if (r["task"], r["arm"]) == (t, a)]
                got = [(r, calls.get(r["id"])) for r in rs]
                st = [C.status(x, r) if x else None for r, x in got]
                usable = sum(1 for s in st if s and s["tol_status"] == "ok")
                ct = [(x.get("completion_tokens") or 0) for _, x in got if x]
                rt = [(x.get("reasoning_tokens") or 0) for _, x in got if x]
                L = rs[0]["L"]
                near = sum(1 for v in ct if v >= C.NEAR_CAP_SHARE * L or L - v < C.MIN_HEADROOM)
                c = dict(round=kind, L=L, n=len(rs), completed=sum(1 for _, x in got if x and not x.get("missing")), usable=usable,
                         strict_ok=sum(1 for s in st if s and s["strict_status"] == "ok"), rescued=sum(1 for s in st if s and s["rescued"]),
                         statuses=dict(Counter(s["tol_status"] if s else "missing" for s in st)),
                         length=sum(1 for _, x in got if x and x.get("finish_reason") == "length"),
                         reasoning_reported=sum(1 for v in rt if v), reasoning_metadata_reported=sum(1 for _, x in got if x and x.get("reasoning_tokens_reported")),
                         reasoning_text=sum(1 for _, x in got if x and x.get("reasoning_present")),
                         completion_tokens=ct, reasoning_tokens=rt, max_completion=max(ct) if ct else None, near_cap=near,
                         latency_s=[round(x["latency_ms"] / 1000, 1) for _, x in got if x], cost=f"{sum(X.dec(x.get('cost')) for _, x in got if x):.6f}",
                         returned_route_ok=all(x.get("returned_provider") == X.ROUTES[m]["provider_name"] for _, x in got if x))
                c["pass"] = (c["completed"] == c["n"] == 6 and usable == 6 and c["length"] == 0 and c["returned_route_ok"] and near == 0 and
                             (c["reasoning_reported"] == 6 if a == "high" else (c["reasoning_reported"] == 0 and c["reasoning_text"] == 0)))
                cells[f"{m}|{t}|{a}"] = c
            gate[f"{m}|{t}"] = cells[f"{m}|{t}|off"]["pass"] and cells[f"{m}|{t}|high"]["pass"]
    out = dict(tag=C.TAG, cells=cells, eligible=sorted(k for k, v in gate.items() if v), not_eligible=sorted(k for k, v in gate.items() if not v),
               L={m: latest[m][1][0]["L"] for m in latest}, spent=f"{RN.committed_all(exp):.6f}")
    if write_out:
        (exp / "results").mkdir(exist_ok=True)
        RN.write(exp / "results" / "smoke_report.json", out)
        L = ["# Exp114 smoke gate (engineering only; answers are not scored)", "",
             "Pass: 6/6 completed, 6/6 usable under the label-tolerant parser, no length stop, correct route, no reply at >= 90% of L or within 512",
             "tokens of it; High: 6/6 report reasoning tokens; Off: 0 report reasoning tokens or text.", "",
             "| Model | Task | Arm | Round | L | Usable | Strict ok | Rescued | Statuses | Length | Reasoning reported (metadata present) | Reasoning text | Completion tokens | Max | Near cap | Latency (s) | Cost | Pass |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, c in cells.items():
            m, t, a = k.split("|")
            L.append(f"| {C.LABEL[m]} | {t} | {a} | {c['round']} | {c['L']} | {c['usable']}/{c['n']} | {c['strict_ok']} | {c['rescued']} | {json.dumps(c['statuses'])} | {c['length']} | "
                     f"{c['reasoning_reported']} ({c['reasoning_metadata_reported']}) | {c['reasoning_text']} | {c['completion_tokens']} | {c['max_completion']} | {c['near_cap']} | "
                     f"{c['latency_s']} | ${c['cost']} | {'yes' if c['pass'] else '**no**'} |")
        L += ["", f"Eligible model x task cells: {', '.join(out['eligible']) or 'none'}.", f"Not eligible: {', '.join(out['not_eligible']) or 'none'}.",
              f"Committed spend so far: ${out['spent']}.", ""]
        (exp / "results" / "smoke_report.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
        print("\n".join(L))
    return out


def freezemain(exp=None, write_out=True):
    exp = Path(exp or C.EXP)
    g = smoke_gate(exp, write_out=False)
    if not g["eligible"]:
        raise RuntimeError("no eligible cell: report to Chris")
    settings = dict(tag=C.TAG, L=g["L"], eligible=g["eligible"], not_eligible=g["not_eligible"])
    rows = C.main_rows(settings)
    # estimate from actual smoke usage per model x task x arm, x1.5 margin
    use = {}
    for k, c in g["cells"].items():
        use[k] = Decimal(c["cost"]) / max(1, c["completed"])
    counts = Counter(f"{r['model']}|{r['task']}|{r['arm']}" for r in rows)
    est = sum((use[k] * n for k, n in counts.items()), Decimal(0))
    spent = RN.committed_all(exp)
    settings["estimate"] = dict(per_call_from_smoke={k: f"{v:.6f}" for k, v in use.items()}, main_point=f"{est:.4f}", main_with_margin_1_5=f"{est * Decimal('1.5'):.4f}",
                                spent_before_main=f"{spent:.6f}", cap=str(C.CAP_USD), fits=bool(spent + est * Decimal("1.5") <= C.CAP_USD),
                                worst_single_call={m: f"{C.worst_call_usd(dict(model=m, L=g['L'][m])):.4f}" for m in g["L"]})
    if write_out:
        RN.write(exp / "settings.json", settings)
        man = manifest("main", rows, dict(settings=settings))
        RN.write(exp / "manifest_main.json", man)
        write_bodies(exp / "bodies_main.jsonl", rows)
        src = C.source_bodies()
        with open(exp / "design_main.csv", "w", encoding="utf-8", newline="\n") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["dispatch", "id", "block", "task", "ends", "cues", "model", "arm", "L", "source_id", "row_digest", "body_sha256"])
            for i, r in enumerate(rows):
                w.writerow([i + 1, r["id"], r["block"], r["task"], r["ends"], r["cues"], r["model"], r["arm"], r["L"], r["source_id"], X.digest(r),
                            X.body_sha(C.body_of(r, src))])
        print(json.dumps(settings, indent=1))
    return settings, rows


def analyse():
    s = A.analyse()
    print(json.dumps({k: s.get(k) for k in ("status", "complete_cells", "run", "checks_passed", "checks_total")}, indent=1, default=str))
    failed = [c for c in s["checks"] if not c["ok"]]
    if failed:
        print("FAILED CHECKS:", json.dumps(failed, indent=1))


# ---------------- dry run ----------------
def dryrun():
    out = []
    quiet = dict(sleep=lambda s: None, log=lambda s: None)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)

        def fresh(name):
            d = tmp / name
            d.mkdir()
            shutil.copy(C.EXP / "manifest_smoke1.json", d / "manifest_smoke1.json")
            return d

        d = fresh("main")
        try:
            stage_run(d, "smoke1", transport=Fake("interrupt", n=30), quiet=quiet)
        except KeyboardInterrupt:
            out.append(f"smoke1 interrupted after {len(RN.jl(d / 'raw' / 'smoke' / 'calls.jsonl'))} records")
        ev, _ = stage_run(d, "smoke1", transport=Fake(), quiet=quiet)
        out.append(f"smoke1 resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        f = Fake()
        ev, _ = stage_run(d, "smoke1", transport=f, quiet=quiet)
        out.append(f"smoke1 complete resume: {ev['stage']}, outgoing {f.calls}")
        g = smoke_gate(d, write_out=False)
        out.append(f"smoke gate on fake data: eligible {len(g['eligible'])}/6, failing cells {[k for k, c in g['cells'].items() if not c['pass']]}")
        settings, rows = freezemain(d, write_out=False)
        RN.write(d / "settings.json", settings)
        RN.write(d / "manifest_main.json", manifest("main", rows, dict(settings=settings)))
        out.append(f"main: {len(rows)} rows ({Counter(r['task'] for r in rows)}), estimate from fake smoke ${settings['estimate']['main_point']}")
        try:
            stage_run(d, "main", "places", transport=Fake(), quiet=quiet)
            out.append("FAILED: places ran before dice")
        except RuntimeError as e:
            out.append(f"places before dice refused: {str(e)[:60]}")
        ev, _ = stage_run(d, "main", "dice", transport=Fake(), quiet=quiet)
        out.append(f"main dice: {ev['stage']} {ev['completed']}/{ev['of']}")
        s = A.analyse(d, write_out=True)
        out.append(f"analysis after dice only: {s['status']}, complete cells {s['complete_cells']}, checks {s['checks_passed']}/{s['checks_total']}, "
                   f"dice High − Off {A.iv(s['estimates']['dice']['parsers']['tol']['pooled']['high_minus_off'], True)}")
        ev, _ = stage_run(d, "main", "places", transport=Fake(), quiet=quiet)
        out.append(f"main places: {ev['stage']} {ev['completed']}/{ev['of']}")
        s = A.analyse(d, write_out=True)
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        out.append(f"analysis complete: {s['status']}, checks {s['checks_passed']}/{s['checks_total']}; failed on fake data: {failed}")
        out.append(f"fake rescued counts by cell: {json.dumps({k: v for k, v in s['rescued'].items() if v})}")
        shutil.copy(d / "figures" / "e114_high_reasoning.png", C.EXP / "dryrun_figure_fake_data.png")
        out.append(f"private reasoning file written: {(d / 'private' / 'reasoning.jsonl').exists()}; public calls carry no reasoning text: "
                   f"{all('reasoning' not in r for r in RN.jl(d / 'raw' / 'main' / 'calls.jsonl'))}")
        out.append(f"trace coding on fake traces: {json.dumps({k: v['codes'] for k, v in s['traces'].items()})}")

        # partial places: analysis still reports dice; places cells incomplete are excluded
        e = fresh("partial")
        stage_run(e, "smoke1", transport=Fake(), quiet=quiet)
        st2, rows2 = freezemain(e, write_out=False)
        RN.write(e / "settings.json", st2)
        RN.write(e / "manifest_main.json", manifest("main", rows2, dict(settings=st2)))
        stage_run(e, "main", "dice", transport=Fake(), quiet=quiet)
        try:
            stage_run(e, "main", "places", transport=Fake("interrupt", n=200), quiet=quiet)
        except KeyboardInterrupt:
            pass
        s = A.analyse(e, write_out=False)
        out.append(f"cap/interrupt during places: status {s['status']}, complete cells {s['complete_cells']}; dice estimate present: "
                   f"{s['estimates']['dice']['parsers']['tol']['pooled']['high_minus_off'] is not None}")

        def smoke_mode(mode, only=None):
            e = fresh(mode)
            ev, _ = stage_run(e, "smoke1", transport=Fake(mode, n=5, only=only), quiet=quiet)
            return e, ev
        for mode in ("route", "reject", "replay", "noprov", "offreason"):
            e, ev = smoke_mode(mode)
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
        e, ev = smoke_mode("length", only={"K"})
        g = smoke_gate(e, write_out=False)
        out.append(f"Kimi High hits the ceiling: {ev['stage']}; alerts {len(ev.get('alerts', []))}; reason {ev.get('reason', '')[:80]}; "
                   f"gate eligible {g['eligible']}")
        e, ev = smoke_mode("label")
        g = smoke_gate(e, write_out=False)
        out.append(f"every reply 'Roll 4: x'/'Period 4: x': gate eligible {len(g['eligible'])}/6 (labels are usable), strict ok "
                   f"{sum(c['strict_ok'] for c in g['cells'].values())}/72, rescued {sum(c['rescued'] for c in g['cells'].values())}")
        e, ev = smoke_mode("noreasoning", only={"G"})
        g = smoke_gate(e, write_out=False)
        out.append(f"GLM High reports no reasoning: gate not eligible {g['not_eligible']}")
        e, ev = smoke_mode("empty", only={"D"})
        g = smoke_gate(e, write_out=False)
        out.append(f"DeepSeek empty finals: gate not eligible {g['not_eligible']}")
        e, ev = smoke_mode("fail")
        out.append(f"technical omission (HTTP 500 x5): {ev['stage']} {ev['completed']}/{ev['of']}, failures {len(RN.jl(e / 'raw' / 'smoke' / 'failures.jsonl'))}")
        e, ev = smoke_mode("flaky")
        out.append(f"intermittent transport errors: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        e, ev = smoke_mode("nocost")
        led = RN.jl(e / "raw" / "smoke" / "ledger.jsonl")
        out.append(f"unknown bills: {ev['stage']}; {sum(1 for x in led if x.get('provisional'))} held at worst case, committed {ev['committed'][:8]}")
        e = fresh("cap")
        ev, _ = stage_run(e, "smoke1", transport=Fake(), quiet=quiet, cap="1.0")
        out.append(f"cap $1.00 (worst-case reservations at L): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:90]}")
        try:
            stage_run(e, "smoke1", transport=Fake(), quiet=quiet, cap="1.0")
            out.append("FAILED: resume bypassed the cap halt")
        except RuntimeError as err:
            out.append(f"resume after the cap stop refused: {str(err)[:50]}")
        st = RN.Store(fresh("clamp"), "smoke", {}, {}, "500")
        out.append(f"a cap above $60 is clamped: Store cap {st.cap}")
        # main-run quality monitor
        e = fresh("quality")
        stage_run(e, "smoke1", transport=Fake(), quiet=quiet)
        st3, rows3 = freezemain(e, write_out=False)
        RN.write(e / "settings.json", st3)
        RN.write(e / "manifest_main.json", manifest("main", rows3, dict(settings=st3)))
        ev, _ = stage_run(e, "main", "dice", transport=Fake("prose", only={"G"}), quiet=quiet)
        out.append(f"main quality monitor (GLM prose): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        e = fresh("noreason_main")
        stage_run(e, "smoke1", transport=Fake(), quiet=quiet)
        RN.write(e / "settings.json", st3)
        RN.write(e / "manifest_main.json", manifest("main", rows3, dict(settings=st3)))
        ev, _ = stage_run(e, "main", "dice", transport=Fake("noreasoning", only={"D"}), quiet=quiet)
        out.append(f"main High stops reporting reasoning (DeepSeek): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
        man = load(d, "manifest_main.json")
        rd = [r for r in rows if r["task"] == "dice"]
        ap = {k: v for k, v in man["id_digest"].items() if k in {r["id"] for r in rd}}
        bo = {k: v for k, v in man["body_sha256"].items() if k in ap}
        r0 = rd[0]
        for name, rs, tg in (("wrong protocol", rd, "SPAR_EXP113_HYPOTHETICAL_WORDING_v1"), ("changed L", [dict(r0, L=8192)] + rd[1:], C.TAG),
                             ("changed arm", [dict(r0, arm="high" if r0["arm"] == "off" else "off")] + rd[1:], C.TAG), ("missing job", rd[1:], C.TAG),
                             ("duplicated ID", rd + [rd[0]], C.TAG), ("smoke row in main", [C.smoke_rows()[0]] + rd[1:], C.TAG)):
            e = fresh(re.sub(r"\W+", "_", name))
            f = Fake()
            try:
                RN.run(e, "main", rs, ap, bo, "60", tg, set(man["id_digest"]), "main-dice", transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as err:
                out.append(f"refused {name} before any request ({f.calls} sent): {str(err)[:60]}")
        e = fresh("foreign")
        (e / "raw" / "main").mkdir(parents=True)
        RN.write(e / "settings.json", settings)
        RN.write(e / "manifest_main.json", man)
        (e / "raw" / "main" / "calls.jsonl").write_text(json.dumps(dict(id="e114|smoke1-off|dice|2-3|D|2=6", body_sha256="x")) + "\n", encoding="utf-8")
        f = Fake()
        try:
            stage_run(e, "main", "dice", transport=f, quiet=quiet)
            out.append("FAILED: accepted a smoke record among main records")
        except RuntimeError as err:
            out.append(f"refused a smoke record among main records ({f.calls} sent): {str(err)[:60]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    cmd = sys.argv[1]
    arg = sys.argv[2].split(",") if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
    dict(snapshot=snapshot, archive=archive_cmd, freeze=freeze, dryrun=dryrun, validate=validate, smoke1=lambda: run_paid("smoke1"),
         smoke2=lambda: run_paid("smoke2"), freeze2=lambda: freeze2(arg), smokereport=smoke_gate, freezemain=freezemain,
         dice=lambda: run_paid("main", "dice"), places=lambda: run_paid("main", "places"), analyse=analyse)[cmd]()

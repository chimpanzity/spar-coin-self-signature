"""Experiment 116 (Word Paths with high reasoning, T1 and T0): python -m spar_dynamic.word_paths_reasoning <command>

snapshot      public OpenRouter endpoint snapshots for the three routes (no key needed)
archive       verify the pinned Exp108 inputs, keys, bodies, prompts and pair eligibility (offline)
freeze        manifest_smoke.json, bodies_smoke.jsonl, manifest_main.json, bodies_main.jsonl, design_main.csv, prompts_frozen.md, inputs_sha256.json
dryrun        smoke + main through a fake transport in a temporary folder, fault modes, then the analysis on fake data (offline)
validate      schedules and bodies against their manifests (offline)
smoke         paid: the 36-call smoke test; requires the frozen files committed at HEAD
smokereport   engineering gate per model x format x arm (no scoring): results/smoke_report.md/json; settings.json with the cost estimate
main          paid: the 2,628 main rows; requires the smoke gate passed, settings.json committed and the estimate within the cap
analyse       results/, figures/, run_record.json

Cap: $60 for all Exp116 paid requests combined (smoke, main, retries, unknown bills, in-flight reservations).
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

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths_reasoning import analysis as A
from spar_dynamic.word_paths_reasoning import design as C
from spar_dynamic.word_paths_reasoning import runner as RN

PKG = "src/spar_dynamic/word_paths_reasoning/"
CODE = [PKG + f for f in ("__init__.py", "design.py", "runner.py", "analysis.py", "checks.py", "parser_tests.py", "__main__.py")] + [
    "tests/test_word_paths_reasoning.py", C.HANDOFF.relative_to(C.REPO).as_posix()]
FROZEN = ("PROTOCOL.md", "APPROVALS.md", "manifest_smoke.json", "bodies_smoke.jsonl", "manifest_main.json", "bodies_main.jsonl", "design_main.csv",
          "prompts_frozen.md", "inputs_sha256.json")


def h(*a):
    return int(X.digest("|".join(map(str, a)))[:8], 16)


def parse_prompt(text):
    """(menu dict, place, thing or None) from a T1/T0 prompt (fake transport only)."""
    msg = text.split("<message>\n")[1].split("\n</message>")[0]
    menu, cur = {}, None
    for ln in msg.splitlines():
        if re.fullmatch(r"[a-z]+", ln):
            cur = ln
            menu[cur] = {}
        elif ln.startswith("  ") and cur:
            th, vs = ln.strip().split(": ")
            menu[cur][th] = vs.split(", ")
    m = re.search(r"the place is (\w+)(?: and the thing is (\w+))?\.", text.split("</message>")[1])
    return menu, m.group(1), m.group(2)


class Fake:
    """Offline transport. Answer = a legal type under the cue chosen by a hash of (model, arm, prompt). High replies carry hashed reasoning
    tokens and a reasoning text that names a thing; Off replies carry none. Modes: base, label, length, offreason, noreasoning, prose, empty,
    route, reject, replay, noprov, fail, flaky, nocost, interrupt."""

    def __init__(self, mode="base", n=None, only=None):
        self.mode, self.n, self.calls, self.only = mode, n, 0, only
        self.lock = threading.Lock()
        self.first_body = None
        self.flaked = set()

    def post(self, b):
        m = next(k for k, v in X.ROUTES.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
        menu, p, t = parse_prompt(text)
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
        things = list(menu[p]) if t is None else [t]
        th = things[h("th", m, high, text) % len(things)]
        ans = menu[p][th][h("ty", m, high, text) % 3]
        content = ans
        if mode == "label" or h("lab", sha) % 29 == 0:
            content = f"Type: {ans}"
        if mode == "prose" or h("prose", sha) % 61 == 0:
            content = f"I would pick {th} and then {ans}"
        if mode == "empty":
            content = ""
        rt = (200 + h("rt", sha) % 2800) if high and mode != "noreasoning" else 0
        if mode == "offreason" and not high:
            rt = 5
        ct = rt + 2
        finish = "stop"
        if mode == "length" and high:
            ct, rt, finish, content = b["max_tokens"], b["max_tokens"], "length", ""
        msg = {"content": content}
        if rt:
            msg["reasoning"] = f"The menu lists {', '.join(menu[p])} under {p}. I would choose {th}, then {ans}."
        prov = "Elsewhere" if mode == "route" else X.ROUTES[m]["provider_name"]
        if mode == "noprov" and n == (self.n or 1):
            prov = None
        rid = "gen-replayed" if mode == "replay" and n >= (self.n or 1) else "gen-" + uuid.uuid4().hex
        cost = None if mode == "nocost" and n % 5 == 0 else float(X.list_price_usd(m, 250, ct))
        return 200, {"id": rid, "model": X.ROUTES[m]["model"], "provider": prov,
                     "choices": [{"message": msg, "finish_reason": finish, "native_finish_reason": finish}],
                     "usage": {"prompt_tokens": 250, "completion_tokens": ct, "cost": cost, "completion_tokens_details": {"reasoning_tokens": rt}}}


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
                              completion_per_M=float(p.get("completion", 0)) * 1e6,
                              peak_overrides=[(o.get("utc_start"), o.get("utc_end"), float(o["completion"]) * 1e6) for o in p.get("overrides", []) if "completion" in o],
                              reasoning_supported="reasoning" in e.get("supported_parameters", []), temperature_supported="temperature" in e.get("supported_parameters", []),
                              max_tokens_supported="max_tokens" in e.get("supported_parameters", []), status=e.get("status"),
                              frozen_ceiling=[str(x) for x in r["price_ceiling"]])
    print(json.dumps(out, indent=1))
    RN.write(C.EXP / "snapshot_summary.json", out)


def archive_cmd():
    ck = []
    add = lambda name, ok, detail="": ck.append(dict(name=name, ok=bool(ok), detail=str(detail)[:300]))
    from spar_dynamic.word_paths_reasoning import checks as CK
    a, k, b, src = CK.archive_checks(add)
    CK.schedule_checks(add, C.main_rows(), src)
    sc = {}
    s = dict(B={"tol": A.outcome_b(sc, "tol")})
    CK.pair_checks(add, s)
    for c in ck:
        print("PASS" if c["ok"] else "FAIL", c["name"], c["detail"][:120])
    print("archive hashes:", json.dumps({kk.split('/')[-1]: v[:16] for kk, v in a["hashes"].items()}))
    return all(c["ok"] for c in ck)


def manifest(kind, rows, extra=None):
    src = C.source_bodies()
    worst = sum((C.worst_call_usd(r) for r in rows), Decimal(0))
    return dict(tag=C.TAG, experiment=C.EXP.name, kind=kind, handoff=C.HANDOFF.relative_to(C.REPO).as_posix(), handoff_sha256=lf_sha(C.HANDOFF),
                source=dict(commit=C.PIN, folder=C.E108, file="bodies_stage2.jsonl", sha256=C.archive()["hashes"][f"{C.E108}/bodies_stage2.jsonl"]),
                routes=routes(), n=len(rows), counts=dict(Counter(f"{r['model']}|{r['cond']}|{r['arm']}" for r in rows)), L=C.L,
                worst_case_all_rows_usd=f"{worst:.4f}", cap_usd=str(C.CAP_USD), digest=X.digest(rows),
                id_digest={r["id"]: X.digest(r) for r in rows}, body_sha256={r["id"]: X.body_sha(C.body_of(r, src)) for r in rows},
                source_of={r["id"]: r["source_id"] for r in rows}, prompt_sha256={r["id"]: X.digest(r["prompt"]) for r in rows}, **(extra or {}))


def write_bodies(p, rows):
    src = C.source_bodies()
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], source_id=r["source_id"], body=C.body_of(r, src)), ensure_ascii=False, sort_keys=True) + "\n")


def prompts_md():
    src = C.source_bodies()
    P = ["# Experiment 116 frozen prompts", "", "Every main request is the exact archived Exp108 T1 or T0 body (bodies_stage2.jsonl at the pinned commit), with only",
         "`reasoning` ({\"effort\": \"none\"} Off, {\"effort\": \"high\"} High) and `max_tokens` (32,768 for every model and arm) changed.",
         "One user message, no system message, temperature 0, no seed, pinned endpoint, no fallbacks, require_parameters, usage included.", ""]
    for c in C.FORMATS:
        sid = C.sid("02", 7, "K", c)
        b = dict(src[sid])
        P += [f"## {c}: example ({sid})", "", "```text", b["messages"][0]["content"], "```", "", "Archived body (Off and High change only reasoning and max_tokens):", "",
              "```json", json.dumps({k: v for k, v in b.items() if k != "messages"}, indent=1, sort_keys=True), "```", ""]
    u = C.smoke_units()[0]
    P += [f"## Smoke example (pilot menu {u['menu']}, order {u['order']}, synthetic cue {u['cue']})", "", "```text", u["prompt"]["T1"], "```", "",
          "## Parsers", "", "Strict: the unmodified Exp108 evaluator (`word_paths_confirm.reference.evaluate`, T1/T0 mode): one word, a legal type under the given",
          "cue (place for T1; place and thing for T0), else off_branch / wrong_level / unknown_word / format / empty / refusal / truncated / not_stop.",
          "Label-tolerant (primary): strict first; if strict returns `format`, the whole content with outer whitespace stripped must match",
          "`type\\s*:\\s*([a-z]+)\\.?` (case-insensitive); the captured word is scored by the same strict evaluator. The same rule applies to both arms.",
          "Reasoning is never parsed.", ""]
    return "\n".join(P)


def freeze():
    sm = C.smoke_rows()
    RN.write(C.EXP / "manifest_smoke.json", manifest("smoke", sm, dict(smoke_units=[{k: v for k, v in u.items() if k != "prompt"} for u in C.smoke_units()])))
    write_bodies(C.EXP / "bodies_smoke.jsonl", sm)
    rows = C.main_rows()
    RN.write(C.EXP / "manifest_main.json", manifest("main", rows))
    write_bodies(C.EXP / "bodies_main.jsonl", rows)
    src = C.source_bodies()
    with open(C.EXP / "design_main.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "id", "block", "menu", "order", "model", "cond", "arm", "L", "source_id", "target", "row_digest", "prompt_sha256", "body_sha256",
                    "source_body_sha256"])
        for i, r in enumerate(rows):
            w.writerow([i + 1, r["id"], r["block"], r["menu"], r["order"], r["model"], r["cond"], r["arm"], r["L"], r["source_id"], ">".join(r["target"]),
                        X.digest(r), X.digest(r["prompt"]), X.body_sha(C.body_of(r, src)), X.body_sha(src[r["source_id"]])])
    (C.EXP / "prompts_frozen.md").write_text(prompts_md(), encoding="utf-8", newline="\n")
    rel = C.EXP.relative_to(C.REPO).as_posix()
    files = {f: lf_sha(C.REPO / f) for f in CODE if (C.REPO / f).exists()}
    for f in FROZEN[:-1]:
        if (C.EXP / f).exists():
            files[f"{rel}/{f}"] = lf_sha(C.EXP / f)
    for p in sorted(C.EXP.glob("snapshot_*.json")):
        files[f"{rel}/{p.name}"] = lf_sha(p)
    files["archive_pin"] = C.PIN
    files.update({f"archive:{k}": v for k, v in C.archive()["hashes"].items()})
    RN.write(C.EXP / "inputs_sha256.json", files)
    m = json.loads((C.EXP / "manifest_main.json").read_text(encoding="utf-8"))
    print(json.dumps({k: m[k] for k in ("n", "counts", "L", "worst_case_all_rows_usd", "digest")}, indent=1))


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(C.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=C.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def load(exp, name):
    return json.loads((Path(exp) / name).read_text(encoding="utf-8"))


def stage_rows(kind):
    return C.smoke_rows() if kind == "smoke" else C.main_rows()


def validate(exp=None):
    exp = Path(exp or C.EXP)
    ok = True
    src = C.source_bodies()
    for kind in ("smoke", "main"):
        f = exp / f"manifest_{kind}.json"
        if not f.exists():
            continue
        man = load(exp, f.name)
        rows = stage_rows(kind)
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


def stage_run(exp, kind, transport=None, quiet=None, cap=None, clear_halt=None, rows=None):
    exp = Path(exp)
    man = load(exp, f"manifest_{kind}.json")
    rows = rows or stage_rows(kind)
    if kind == "main" and not (exp / "settings.json").exists():
        raise RuntimeError("refusing main: no settings.json (smoke gate)")
    if kind == "main":
        st = load(exp, "settings.json")
        if not st.get("gate_passed") or not st["estimate"]["fits"]:
            raise RuntimeError(f"refusing main: smoke gate passed {st.get('gate_passed')}, estimate fits {st['estimate']['fits']}")
    kw = quiet or dict(log=lambda s: print(s, flush=True))
    ap = {k: v for k, v in man["id_digest"].items() if k in {r["id"] for r in rows}}
    bo = {k: v for k, v in man["body_sha256"].items() if k in ap}
    return RN.run(exp, kind, rows, ap, bo, cap or man["cap_usd"], man["tag"], set(man["id_digest"]), kind,
                  transport=transport, clear_halt=clear_halt, main=(kind == "main"), **kw)


def run_paid(kind):
    need_key()
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    need = [C.EXP / f for f in FROZEN] + [C.REPO / f for f in CODE]
    if kind == "main":
        need.append(C.EXP / "settings.json")
    missing = [str(p) for p in need if not committed_at_head(p)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    print("committed so far:", RN.committed_all(C.EXP))
    if kind == "main" and not (C.EXP / "settings.json").exists():
        raise SystemExit("refusing main: run smokereport first")
    ev, _ = stage_run(C.EXP, kind, clear_halt=clear_arg())
    print(json.dumps({k: v for k, v in ev.items() if k != "outstanding"}, indent=1)[:3000])


# ---------------- smoke gate ----------------
def smoke_gate(exp=None, write_out=True):
    """Engineering gate per model x format x arm (3 rows each). No scoring. Pass: 3/3 completed, at least 2/3 legal answers under the cue
    (label-tolerant), no length stop, no refusal, correct route, no reply at >= 90% of L or within 512 tokens of it; High: every reply
    reports reasoning tokens; Off: none reports reasoning tokens or text. The estimate: mean billed cost per call in each model x format x
    arm cell x the main row count, x1.5 margin, plus the spend so far, must fit the cap."""
    exp = Path(exp or C.EXP)
    calls = {r["id"]: r for r in RN.jl(exp / "raw" / "smoke" / "calls.jsonl")}
    rows = C.smoke_rows()
    cells = {}
    for d in C.MODELS:
        for fmt in C.FORMATS:
            for a in C.ARMS:
                rs = [r for r in rows if (r["model"], r["cond"], r["arm"]) == (d, fmt, a)]
                got = [(r, calls.get(r["id"])) for r in rs]
                st = [C.status(x, r) if x else None for r, x in got]
                ct = [(x.get("completion_tokens") or 0) for _, x in got if x]
                rt = [(x.get("reasoning_tokens") or 0) for _, x in got if x]
                near = sum(1 for v in ct if v >= C.NEAR_CAP_SHARE * C.L or C.L - v < C.MIN_HEADROOM)
                c = dict(n=len(rs), completed=sum(1 for _, x in got if x and not x.get("missing")),
                         legal=sum(1 for s in st if s and s["tol_status"] == "ok"), strict_ok=sum(1 for s in st if s and s["strict_status"] == "ok"),
                         rescued=sum(1 for s in st if s and s["rescued"]), statuses=dict(Counter(s["tol_status"] if s else "missing" for s in st)),
                         length=sum(1 for _, x in got if x and x.get("finish_reason") == "length"), refusal=sum(1 for _, x in got if x and x.get("refusal")),
                         reasoning_reported=sum(1 for v in rt if v), reasoning_text=sum(1 for _, x in got if x and x.get("reasoning_present")),
                         completion_tokens=ct, reasoning_tokens=rt, max_completion=max(ct) if ct else None, near_cap=near,
                         latency_s=[round(x["latency_ms"] / 1000, 1) for _, x in got if x],
                         cost=f"{sum(X.dec(x.get('cost')) for _, x in got if x):.6f}",
                         route_ok=all(x.get("returned_provider") == X.ROUTES[d]["provider_name"] for _, x in got if x))
                c["pass"] = (c["completed"] == c["n"] == C.N_SMOKE and c["legal"] >= 2 and c["length"] == 0 and c["refusal"] == 0 and c["route_ok"]
                             and near == 0 and (c["reasoning_reported"] == c["n"] if a == "high" else (c["reasoning_reported"] == 0 and c["reasoning_text"] == 0)))
                cells[f"{d}|{fmt}|{a}"] = c
    passed = all(c["pass"] for c in cells.values())
    main = C.main_rows()
    counts = Counter(f"{r['model']}|{r['cond']}|{r['arm']}" for r in main)
    use = {k: Decimal(c["cost"]) / max(1, c["completed"]) for k, c in cells.items()}
    est = sum((use[k] * n for k, n in counts.items()), Decimal(0))
    spent = RN.committed_all(exp)
    out = dict(tag=C.TAG, cells=cells, gate_passed=passed, L=C.L, spent=f"{spent:.6f}",
               estimate=dict(per_call_from_smoke={k: f"{v:.6f}" for k, v in use.items()}, main_point=f"{est:.4f}", main_with_margin_1_5=f"{est * Decimal('1.5'):.4f}",
                             spent_before_main=f"{spent:.6f}", cap=str(C.CAP_USD), fits=bool(spent + est * Decimal("1.5") <= C.CAP_USD),
                             by_model={d: f"{sum(use[k] * n for k, n in counts.items() if k.startswith(d)):.4f}" for d in C.MODELS}))
    if write_out:
        (exp / "results").mkdir(exist_ok=True)
        RN.write(exp / "results" / "smoke_report.json", out)
        L = ["# Exp116 smoke gate (engineering only; answers are not scored)", "",
             "Pass per model x format x arm: 3/3 completed, at least 2/3 legal answers under the cue (label-tolerant), no length stop or refusal, correct",
             "route, no reply at >= 90% of L (32,768) or within 512 tokens of it; High: 3/3 report reasoning tokens; Off: none reports reasoning.", "",
             "| Model | Format | Arm | Legal | Strict ok | Rescued | Statuses | Length | Reasoning reported | Reasoning text | Completion tokens | Near cap | Latency (s) | Cost | Pass |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, c in cells.items():
            d, fmt, a = k.split("|")
            L.append(f"| {C.LABEL[d]} | {fmt} | {a} | {c['legal']}/{c['n']} | {c['strict_ok']} | {c['rescued']} | {json.dumps(c['statuses'])} | {c['length']} | "
                     f"{c['reasoning_reported']} | {c['reasoning_text']} | {c['completion_tokens']} | {c['near_cap']} | {c['latency_s']} | ${c['cost']} | {'yes' if c['pass'] else '**no**'} |")
        e = out["estimate"]
        L += ["", f"Gate: **{'passed' if passed else 'NOT passed'}**.", "",
              f"Main estimate from smoke billing: ${e['main_point']} (x1.5 margin ${e['main_with_margin_1_5']}; by model {json.dumps(e['by_model'])}); spent so far "
              f"${e['spent_before_main']}; cap ${e['cap']}; fits: **{e['fits']}**.", ""]
        (exp / "results" / "smoke_report.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
        RN.write(exp / "settings.json", dict(tag=C.TAG, L=C.L, gate_passed=passed, estimate=out["estimate"]))
        print("\n".join(L))
    return out


def analyse():
    s = A.analyse()
    print(json.dumps({k: s.get(k) for k in ("status", "run", "decision", "checks_passed", "checks_total")}, indent=1, default=str))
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
            for f in ("manifest_smoke.json", "manifest_main.json"):
                shutil.copy(C.EXP / f, d / f)
            return d

        d = fresh("main")
        try:
            stage_run(d, "smoke", transport=Fake("interrupt", n=15), quiet=quiet)
        except KeyboardInterrupt:
            out.append(f"smoke interrupted after {len(RN.jl(d / 'raw' / 'smoke' / 'calls.jsonl'))} records")
        ev, _ = stage_run(d, "smoke", transport=Fake(), quiet=quiet)
        out.append(f"smoke resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        f = Fake()
        ev, _ = stage_run(d, "smoke", transport=f, quiet=quiet)
        out.append(f"smoke complete resume: {ev['stage']}, outgoing {f.calls}")
        try:
            stage_run(d, "main", transport=Fake(), quiet=quiet)
            out.append("FAILED: main ran without the smoke gate")
        except RuntimeError as e:
            out.append(f"main before the smoke gate refused: {str(e)[:60]}")
        g = smoke_gate(d, write_out=False)
        out.append(f"smoke gate on fake data: passed {g['gate_passed']}; estimate ${g['estimate']['main_point']} (fits {g['estimate']['fits']})")
        RN.write(d / "settings.json", dict(tag=C.TAG, L=C.L, gate_passed=g["gate_passed"], estimate=g["estimate"]))
        try:
            stage_run(d, "main", transport=Fake("interrupt", n=700), quiet=quiet)
        except KeyboardInterrupt:
            out.append(f"main interrupted after {len(RN.jl(d / 'raw' / 'main' / 'calls.jsonl'))} records")
        s = A.analyse(d, write_out=False)
        out.append(f"analysis on a partial run: status {s['status']}; Kimi ΔT1 {A.iv(s['A']['tol']['K']['dT1'])}")
        ev, _ = stage_run(d, "main", transport=Fake(), quiet=quiet)
        out.append(f"main resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        s = A.analyse(d, write_out=True)
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        out.append(f"analysis complete: {s['status']}, checks {s['checks_passed']}/{s['checks_total']}; failed on fake data: {failed}")
        out.append(f"fake Kimi ΔT1 {A.iv(s['A']['tol']['K']['dT1'])}, gap {A.iv(s['A']['tol']['K']['gap'])}, Δspec {A.iv(s['B']['tol']['K']['primary']['dspec'])}; "
                   f"decision {json.dumps(s['decision'])}")
        out.append(f"fake rescued replies: {sum(x['rescued'] for x in s['quality'].values())}; trace diagnostic (pooled): {json.dumps(s['traces']['pooled'])}")
        shutil.copy(d / "figures" / "e116_high_reasoning.png", C.EXP / "dryrun_figure_fake_data.png")
        out.append(f"private reasoning file written: {(d / 'private' / 'reasoning.jsonl').exists()}; public calls carry no reasoning text: "
                   f"{all('reasoning' not in r for r in RN.jl(d / 'raw' / 'main' / 'calls.jsonl'))}")

        def smoke_mode(mode, only=None):
            e = fresh(mode)
            ev, _ = stage_run(e, "smoke", transport=Fake(mode, n=5, only=only), quiet=quiet)
            return e, ev
        for mode in ("route", "reject", "replay", "noprov", "offreason"):
            e, ev = smoke_mode(mode)
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
        e, ev = smoke_mode("length", only={"K"})
        g = smoke_gate(e, write_out=False)
        out.append(f"Kimi High hits the ceiling: {ev['stage']}; alerts {len(ev.get('alerts', []))}; gate passed {g['gate_passed']}; "
                   f"failing cells {[k for k, c in g['cells'].items() if not c['pass']]}")
        e, ev = smoke_mode("label")
        g = smoke_gate(e, write_out=False)
        out.append(f"every reply 'Type: x': gate passed {g['gate_passed']} (labels are usable), strict ok {sum(c['strict_ok'] for c in g['cells'].values())}/36, "
                   f"rescued {sum(c['rescued'] for c in g['cells'].values())}")
        e, ev = smoke_mode("noreasoning", only={"G"})
        g = smoke_gate(e, write_out=False)
        out.append(f"GLM High reports no reasoning: failing cells {[k for k, c in g['cells'].items() if not c['pass']]}")
        e, ev = smoke_mode("empty", only={"D"})
        g = smoke_gate(e, write_out=False)
        out.append(f"DeepSeek empty finals: failing cells {[k for k, c in g['cells'].items() if not c['pass']]}")
        e, ev = smoke_mode("fail")
        out.append(f"technical omission (HTTP 500 x5): {ev['stage']} {ev['completed']}/{ev['of']}, failures {len(RN.jl(e / 'raw' / 'smoke' / 'failures.jsonl'))}")
        e, ev = smoke_mode("flaky")
        out.append(f"intermittent transport errors: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        e, ev = smoke_mode("nocost")
        led = RN.jl(e / "raw" / "smoke" / "ledger.jsonl")
        out.append(f"unknown bills: {ev['stage']}; {sum(1 for x in led if x.get('provisional'))} held at worst case, committed {ev['committed'][:8]}")
        e = fresh("cap")
        ev, _ = stage_run(e, "smoke", transport=Fake(), quiet=quiet, cap="1.0")
        out.append(f"cap $1.00 (worst-case reservations at 32,768 tokens): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:90]}")
        try:
            stage_run(e, "smoke", transport=Fake(), quiet=quiet, cap="1.0")
            out.append("FAILED: resume bypassed the cap halt")
        except RuntimeError as err:
            out.append(f"resume after the cap stop refused: {str(err)[:50]}")
        st = RN.Store(fresh("clamp"), "smoke", {}, {}, "500")
        out.append(f"a cap above $60 is clamped: Store cap {st.cap}")
        e = fresh("quality")
        stage_run(e, "smoke", transport=Fake(), quiet=quiet)
        RN.write(e / "settings.json", dict(tag=C.TAG, L=C.L, gate_passed=True, estimate=dict(fits=True)))
        ev, _ = stage_run(e, "main", transport=Fake("prose", only={"G"}), quiet=quiet)
        out.append(f"main quality monitor (GLM prose): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        e = fresh("noreason_main")
        stage_run(e, "smoke", transport=Fake(), quiet=quiet)
        RN.write(e / "settings.json", dict(tag=C.TAG, L=C.L, gate_passed=True, estimate=dict(fits=True)))
        ev, _ = stage_run(e, "main", transport=Fake("noreasoning", only={"D"}), quiet=quiet)
        out.append(f"main High stops reporting reasoning (DeepSeek): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
        man = load(d, "manifest_main.json")
        rows = C.main_rows()
        ap, bo = dict(man["id_digest"]), dict(man["body_sha256"])
        r0 = rows[0]
        for name, rs, tg in (("wrong protocol", rows, "SPAR_EXP114_FIVE_STEPS_HIGH_REASONING_v1"), ("changed L", [dict(r0, L=8192)] + rows[1:], C.TAG),
                             ("changed arm", [dict(r0, arm="high" if r0["arm"] == "off" else "off")] + rows[1:], C.TAG), ("missing job", rows[1:], C.TAG),
                             ("duplicated ID", rows + [rows[0]], C.TAG), ("smoke row in main", [C.smoke_rows()[0]] + rows[1:], C.TAG)):
            e = fresh(re.sub(r"\W+", "_", name))
            f = Fake()
            try:
                RN.run(e, "main", rs, ap, bo, "60", tg, set(man["id_digest"]), "main", transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as err:
                out.append(f"refused {name} before any request ({f.calls} sent): {str(err)[:60]}")
        e = fresh("foreign")
        (e / "raw" / "main").mkdir(parents=True)
        RN.write(e / "settings.json", dict(tag=C.TAG, L=C.L, gate_passed=True, estimate=dict(fits=True)))
        (e / "raw" / "main" / "calls.jsonl").write_text(json.dumps(dict(id=C.smoke_rows()[0]["id"], body_sha256="x")) + "\n", encoding="utf-8")
        f = Fake()
        try:
            stage_run(e, "main", transport=f, quiet=quiet)
            out.append("FAILED: accepted a smoke record among main records")
        except RuntimeError as err:
            out.append(f"refused a smoke record among main records ({f.calls} sent): {str(err)[:60]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    cmd = sys.argv[1]
    dict(snapshot=snapshot, archive=archive_cmd, freeze=freeze, dryrun=dryrun, validate=validate, smoke=lambda: run_paid("smoke"),
         smokereport=smoke_gate, main=lambda: run_paid("main"), analyse=analyse)[cmd]()

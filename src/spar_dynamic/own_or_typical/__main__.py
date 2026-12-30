"""Experiment 117 (Own or typical): python -m spar_dynamic.own_or_typical <command>

snapshot      public OpenRouter endpoint snapshots for the three routes (no key needed)
checks        offline checks (bank, prior dispatch, pinned code, archived bodies, templates, leakage, schedules, scoring, Exp116 regression)
freeze        menus_117.txt, manifest/bodies for smoke and stage 1, design_stage1.csv, prompts_frozen.md, offline_checks.md, inputs_sha256.json
dryrun        smoke -> stage 1 -> checkpoint -> stage 2 -> analysis through a fake transport in a temporary folder, plus fault modes (offline)
validate      schedules and bodies against their manifests (offline)
smoke         paid: the 27-call smoke test; requires the frozen files committed at HEAD
smokereport   engineering gate per model x condition x arm (no scoring); settings.json with the cost estimate for both stages
stage1        paid: the 4,800 G / G2 calls; requires the smoke gate passed and settings.json committed
checkpoint    Stage 1 gate and coverage; if passed, freezes Stage 2 (manifest, bodies, design, eligible sets) and re-estimates its cost
stage2        paid: the Stage 2 T1 / S1 calls; requires the checkpoint committed, the gate passed and the estimate within the cap
analyse       results/, figures/

Cap: $20 for all Exp117 paid requests combined (smoke, both stages, retries, unknown bills, in-flight reservations).
"""

from __future__ import annotations

import csv
import json
import os
import random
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
from spar_dynamic.own_or_typical import analysis as A
from spar_dynamic.own_or_typical import checks as CK
from spar_dynamic.own_or_typical import design as C
from spar_dynamic.own_or_typical import runner as RN

PKG = "src/spar_dynamic/own_or_typical/"
CODE = [PKG + f for f in ("__init__.py", "design.py", "runner.py", "analysis.py", "checks.py", "__main__.py")] + [
    "tests/test_own_or_typical.py", C.HANDOFF.relative_to(C.REPO).as_posix(), C.COMPANION.relative_to(C.REPO).as_posix()]
FROZEN = ("PROTOCOL.md", "APPROVALS.md", "menus_117.txt", "manifest_smoke.json", "bodies_smoke.jsonl", "manifest_stage1.json", "bodies_stage1.jsonl",
          "design_stage1.csv", "prompts_frozen.md", "inputs_sha256.json")
STAGE2_FROZEN = ("manifest_stage2.json", "bodies_stage2.jsonl", "design_stage2.csv", "settings_stage2.json", "results/checkpoint.json",
                 "results/reference_keys.csv", "results/eligible_primary.csv", "results/eligible_peer.csv")


def h(*a):
    return int(X.digest("|".join(map(str, a)))[:8], 16)


def parse_prompt(text):
    """(menu dict, place cue or None) from any Exp117 prompt (fake transport only)."""
    menu, cur = {}, None
    for ln in text.splitlines():
        if re.fullmatch(r"[a-z]+", ln):
            cur = ln
            menu[cur] = {}
        elif ln.startswith("  ") and cur and ": " in ln:
            th, vs = ln.strip().split(": ")
            menu[cur][th] = vs.split(", ")
    cues = re.findall(r"the place is (\w+)\.", text, re.I)
    p = cues[-1] if cues and cues[-1] in menu else None
    return menu, p


class Fake:
    """Offline transport. G: a legal path from a hash of (model, prompt), re-drawn in about 15% of calls (so G2 can differ). T1 / S1: a legal
    type under the cue from a hash of (model, arm, prompt). High replies carry hashed reasoning tokens and text; Off replies none. Modes: base,
    label, length, offreason, noreasoning, prose, empty, route, reject, replay, noprov, fail, flaky, nocost, interrupt."""

    def __init__(self, mode="base", n=None, only=None):
        self.mode, self.n, self.calls, self.only = mode, n, 0, only
        self.lock = threading.Lock()
        self.first_body = None
        self.flaked = set()

    def post(self, b):
        m = next(k for k, v in X.ROUTES.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
        menu, p = parse_prompt(text)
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
        if p is None:   # G / G2
            salt = n if random.Random(n).random() < 0.15 else 0
            pl = sorted(menu)[h("p", m, text, salt) % 3]
            th = sorted(menu[pl])[h("t", m, text, salt) % 3]
            ans = menu[pl][th][h("v", m, text, salt) % 3]
            content = f"{pl}, {th}, {ans}"
        else:
            things = list(menu[p])
            th = things[h("th", m, high, text) % 3]
            ans = menu[p][th][h("ty", m, high, text) % 3]
            content = ans
            if mode == "label" or h("lab", sha) % 29 == 0:
                content = f"Type: {ans}"
            if mode == "prose" or h("prose", sha) % 61 == 0:
                content = f"I would pick {th} and then {ans}"
        if mode == "empty":
            content = ""
        rt = (50 + h("rt", sha) % 550) if high and mode != "noreasoning" else 0
        if mode == "offreason" and not high:
            rt = 5
        ct = rt + 4
        finish = "stop"
        if mode == "length" and high:
            ct, rt, finish, content = b["max_tokens"], b["max_tokens"], "length", ""
        msg = {"content": content}
        if rt:
            msg["reasoning"] = f"The menu lists {', '.join(menu)}. I would choose {ans}."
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


def offline_checks(write_to=None):
    ck = []
    add = lambda name, ok, detail="": ck.append(dict(name=name, ok=bool(ok), detail=str(detail)[:300]))
    CK.offline(add)
    for c in ck:
        print("PASS" if c["ok"] else "FAIL", c["name"][:120], c["detail"][:80])
    if write_to:
        Path(write_to).write_text(CK.checks_md(ck, "Exp117 offline checks (before any paid call)"), encoding="utf-8", newline="\n")
    return all(c["ok"] for c in ck)


def manifest(kind, rows, extra=None):
    worst = sum((C.worst_call_usd(r) for r in rows), Decimal(0))
    return dict(tag=C.TAG, experiment=C.EXP.name, kind=kind, handoff=C.HANDOFF.relative_to(C.REPO).as_posix(), handoff_sha256=lf_sha(C.HANDOFF),
                pin=C.PIN, bank_sha256=C.BANK_SHA, routes=routes(), n=len(rows), counts=C.counts(rows), worst_case_all_rows_usd=f"{worst:.4f}",
                cap_usd=str(C.CAP_USD), digest=X.digest(rows), id_digest={r["id"]: X.digest(r) for r in rows},
                body_sha256={r["id"]: X.body_sha(C.body_of(r)) for r in rows}, prompt_sha256={r["id"]: X.digest(r["prompt"]) for r in rows}, **(extra or {}))


def write_bodies(p, rows):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=C.body_of(r)), ensure_ascii=False, sort_keys=True) + "\n")


def write_design(p, rows):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "id", "block", "stage", "bank", "menu", "order", "model", "cond", "arm", "L", "place", "row_digest", "prompt_sha256", "body_sha256"])
        for i, r in enumerate(rows):
            w.writerow([i + 1, r["id"], r["block"], r["kind"], r["bank"], r["menu"], r["order"], r["model"], r["cond"], r["arm"], r["L"], r["place"] or "",
                        X.digest(r), X.digest(r["prompt"]), X.body_sha(C.body_of(r))])


def prompts_md():
    b = C.bank()
    m, o = "301", 1
    p = next(iter(b[m]))
    q = C.cue_prompts(b, m, o, p)
    P = ["# Experiment 117 frozen prompts", "", "Bodies: Exp107 `request_body` (one user message, temperature 0, no seed, pinned endpoint, no fallbacks,",
         "require_parameters, usage included), then `reasoning` = {\"effort\": \"none\"} (Off) or {\"effort\": \"high\"} (High) and `max_tokens`",
         "= 128 (Stage 1 G / G2, as in Exp108) or 32,768 (every T1 and S1 call).", "",
         f"## G and G2 (Stage 1): menu {m}, order {o}", "", "```text", C.g_prompt(b, m, o), "```", "",
         f"## T1 (Stage 2, Off and High): menu {m}, order {o}, place {p}", "", "```text", q["T1"], "```", "",
         f"## S1 (Stage 2, High, primary displays only): menu {m}, order {o}, place {p}", "", "```text", q["S1"], "```", "",
         "Example body (Stage 1):", "", "```json", json.dumps({k: v for k, v in C.body_of(C.stage1_rows()[0]).items() if k != "messages"}, indent=1, sort_keys=True), "```", "",
         "## Parsers", "", "G / G2: the archived legal-tree parser (Exp107 `design.parse`, step 5).",
         "T1 / S1, strict: the unmodified Exp108 evaluator (`word_paths_confirm.reference.evaluate`, place-only mode): one word, a legal type under",
         "the given place, else off_branch / wrong_level / unknown_word / format / empty / refusal / truncated / not_stop.",
         "T1 / S1, label-tolerant (primary): strict first; if strict returns `format`, the whole content with outer whitespace stripped must match",
         "`type\\s*:\\s*([a-z]+)\\.?` (case-insensitive); the captured word is scored by the same strict evaluator (Exp116's rule).",
         "A hit needs status `ok` and equality with the key's final type. Reasoning is never parsed.", ""]
    u = C.smoke_units()[0]
    P += [f"## Smoke example (Exp107 menu {u['menu']}, order {u['order']}, synthetic place cue {u['place']})", "", "```text",
          C.cue_prompts(C.bank107(), u["menu"], u["order"], u["place"])["T1"], "```", ""]
    return "\n".join(P)


def freeze():
    C.BANK_FILE.write_bytes(C.appendix_text().encode("utf-8"))
    sm, s1 = C.smoke_rows(), C.stage1_rows()
    RN.write(C.EXP / "manifest_smoke.json", manifest("smoke", sm, dict(smoke_units=C.smoke_units())))
    write_bodies(C.EXP / "bodies_smoke.jsonl", sm)
    RN.write(C.EXP / "manifest_stage1.json", manifest("stage1", s1))
    write_bodies(C.EXP / "bodies_stage1.jsonl", s1)
    write_design(C.EXP / "design_stage1.csv", s1)
    (C.EXP / "prompts_frozen.md").write_text(prompts_md(), encoding="utf-8", newline="\n")
    ok = offline_checks(C.EXP / "offline_checks.md")
    rel = C.EXP.relative_to(C.REPO).as_posix()
    files = {f: lf_sha(C.REPO / f) for f in CODE + C.PINNED_CODE if (C.REPO / f).exists()}
    for f in FROZEN[:-1] + ("offline_checks.md",):
        if (C.EXP / f).exists():
            files[f"{rel}/{f}"] = lf_sha(C.EXP / f)
    for p in sorted(C.EXP.glob("snapshot_*.json")):
        files[f"{rel}/{p.name}"] = lf_sha(p)
    files["pin"] = C.PIN
    files.update({f"pinned:{v}": C.sha(C.pinned_bytes(v)) for v in C.SRC.values()})
    RN.write(C.EXP / "inputs_sha256.json", files)
    for k in ("smoke", "stage1"):
        m = json.loads((C.EXP / f"manifest_{k}.json").read_text(encoding="utf-8"))
        print(k, json.dumps({x: m[x] for x in ("n", "counts", "worst_case_all_rows_usd", "digest")}))
    print("offline checks pass:", ok)


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(C.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=C.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def load(exp, name):
    return json.loads((Path(exp) / name).read_text(encoding="utf-8"))


def stage1_keys(exp):
    s1 = C.stage1_rows()
    return C.keys_from(s1, {r["id"]: r for r in RN.jl(Path(exp) / "raw" / "stage1" / "calls.jsonl")})


def stage_rows(kind, exp=None):
    if kind == "smoke":
        return C.smoke_rows()
    if kind == "stage1":
        return C.stage1_rows()
    return C.stage2_rows(stage1_keys(exp or C.EXP)["G"])


def validate(exp=None):
    exp = Path(exp or C.EXP)
    ok = True
    for kind in ("smoke", "stage1", "stage2"):
        f = exp / f"manifest_{kind}.json"
        if not f.exists():
            continue
        man = load(exp, f.name)
        rows = stage_rows(kind, exp)
        good = (man["tag"] == C.TAG and {r["id"]: X.digest(r) for r in rows} == man["id_digest"]
                and {r["id"]: X.body_sha(C.body_of(r)) for r in rows} == man["body_sha256"])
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
    rows = rows or stage_rows(kind, exp)
    if kind == "stage1":
        st = load(exp, "settings.json") if (exp / "settings.json").exists() else {}
        if not st.get("gate_passed") or not st.get("estimate", {}).get("fits"):
            raise RuntimeError(f"refusing stage1: smoke gate passed {st.get('gate_passed')}, estimate fits {st.get('estimate', {}).get('fits')}")
    if kind == "stage2":
        st = load(exp, "settings_stage2.json") if (exp / "settings_stage2.json").exists() else {}
        if not st.get("gate_passed") or not st.get("estimate", {}).get("fits"):
            raise RuntimeError(f"refusing stage2: checkpoint gate passed {st.get('gate_passed')}, estimate fits {st.get('estimate', {}).get('fits')}")
    kw = quiet or dict(log=lambda s: print(s, flush=True))
    ap = {k: v for k, v in man["id_digest"].items() if k in {r["id"] for r in rows}}
    bo = {k: v for k, v in man["body_sha256"].items() if k in ap}
    return RN.run(exp, kind, rows, ap, bo, cap or man["cap_usd"], man["tag"], set(man["id_digest"]), kind,
                  transport=transport, clear_halt=clear_halt, main=(kind == "stage2"), **kw)


def run_paid(kind):
    need_key()
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    need = [C.EXP / f for f in FROZEN] + [C.REPO / f for f in CODE]
    if kind == "stage1":
        need.append(C.EXP / "settings.json")
    if kind == "stage2":
        need += [C.EXP / f for f in STAGE2_FROZEN]
    missing = [str(p) for p in need if not committed_at_head(p)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    print("committed so far:", RN.committed_all(C.EXP))
    ev, _ = stage_run(C.EXP, kind, clear_halt=clear_arg())
    print(json.dumps({k: v for k, v in ev.items() if k != "outstanding"}, indent=1)[:3000])


# ---------------- smoke gate ----------------
def per_call(exp, stg):
    """Mean billed cost per call by model|cond|arm from a stage's records."""
    g = {}
    for r in RN.jl(Path(exp) / "raw" / stg / "calls.jsonl"):
        g.setdefault(f"{r['model']}|{r['cond']}|{r['arm']}", []).append(X.dec(r.get("cost")))
    return {k: sum(v, Decimal(0)) / len(v) for k, v in g.items()}


def stage2_estimate(use, N, E):
    """N valid keys per forecaster {model: n}, E primary displays."""
    tot = Decimal(0)
    for d in C.FORECASTERS:
        tot += use[f"{d}|T1|off"] * N[d] + use[f"{d}|T1|high"] * N[d] + use[f"{d}|S1|high"] * E
    return tot


def smoke_gate(exp=None, write_out=True):
    """Engineering gate per model x condition x arm (3 rows each). No scoring. Pass: 3/3 completed, at least 2/3 legal outputs (G: a legal
    path; T1 / S1: a legal type under the cue, label-tolerant), no length stop, no refusal, correct route; High: every reply reports
    reasoning tokens and none is at >= 90% of 32,768 or within 512 tokens of it; Off: none reports reasoning tokens or text.
    Estimate: smoke billing per call x Stage 1 rows, plus Stage 2 at N = 800 keys per forecaster and E = 150 primary displays (and an upper
    bound at E = 800), x 1.5, plus the spend so far, must fit the cap."""
    exp = Path(exp or C.EXP)
    calls = {r["id"]: r for r in RN.jl(exp / "raw" / "smoke" / "calls.jsonl")}
    rows = C.smoke_rows()
    cells = {}
    for key in sorted({C.quality_cell(r) for r in rows}):
        d, cond, a = key
        rs = [r for r in rows if C.quality_cell(r) == key]
        got = [(r, calls.get(r["id"])) for r in rs]
        st = [C.status(x, r) if x else None for r, x in got]
        ct = [(x.get("completion_tokens") or 0) for _, x in got if x]
        rt = [(x.get("reasoning_tokens") or 0) for _, x in got if x]
        near = sum(1 for v in ct if v >= C.NEAR_CAP_SHARE * C.L or C.L - v < C.MIN_HEADROOM) if a == "high" else 0
        c = dict(n=len(rs), completed=sum(1 for _, x in got if x and not x.get("missing")),
                 legal=sum(1 for s in st if s and s["tol_status"] == "ok"), strict_ok=sum(1 for s in st if s and s["strict_status"] == "ok"),
                 rescued=sum(1 for s in st if s and s["rescued"]), statuses=dict(Counter(s["tol_status"] if s else "missing" for s in st)),
                 length=sum(1 for _, x in got if x and x.get("finish_reason") == "length"), refusal=sum(1 for _, x in got if x and x.get("refusal")),
                 reasoning_reported=sum(1 for v in rt if v), reasoning_text=sum(1 for _, x in got if x and x.get("reasoning_present")),
                 completion_tokens=ct, max_completion=max(ct) if ct else None, near_cap=near,
                 latency_s=[round(x["latency_ms"] / 1000, 1) for _, x in got if x], cost=f"{sum(X.dec(x.get('cost')) for _, x in got if x):.6f}",
                 route_ok=all(x.get("returned_provider") == X.ROUTES[d]["provider_name"] for _, x in got if x),
                 endpoint=sorted({x.get("returned_provider") for _, x in got if x}))
        c["pass"] = (c["completed"] == c["n"] == 3 and c["legal"] >= 2 and c["length"] == 0 and c["refusal"] == 0 and c["route_ok"] and near == 0
                     and (c["reasoning_reported"] == c["n"] if a == "high" else (c["reasoning_reported"] == 0 and c["reasoning_text"] == 0)))
        cells["|".join(key)] = c
    passed = all(c["pass"] for c in cells.values()) and len(cells) == 9
    use = per_call(exp, "smoke")
    s1 = sum((use[f"{d}|G|off"] * 1600 for d in C.MODELS), Decimal(0))
    s2 = stage2_estimate(use, {"G": 800, "D": 800}, 150)
    s2_hi = stage2_estimate(use, {"G": 800, "D": 800}, 800)
    spent = RN.committed_all(exp)
    lat = {k: max(c["latency_s"]) if c["latency_s"] else None for k, c in cells.items()}
    est = dict(per_call_from_smoke={k: f"{v:.6f}" for k, v in use.items()}, stage1_point=f"{s1:.4f}", stage2_point_N1600_E150=f"{s2:.4f}",
               stage2_upper_E800=f"{s2_hi:.4f}", total_point=f"{s1 + s2:.4f}", total_with_margin_1_5=f"{(s1 + s2) * Decimal('1.5'):.4f}",
               upper_with_margin_1_5=f"{(s1 + s2_hi) * Decimal('1.5'):.4f}", spent=f"{spent:.6f}", cap=str(C.CAP_USD),
               fits=bool(spent + (s1 + s2) * Decimal("1.5") <= C.CAP_USD), max_latency_s=lat)
    out = dict(tag=C.TAG, cells=cells, gate_passed=passed, estimate=est)
    if write_out:
        (exp / "results").mkdir(exist_ok=True)
        RN.write(exp / "results" / "smoke_report.json", out)
        L = ["# Exp117 smoke gate (engineering only; answers are not scored)", "",
             "Pass per model x condition x arm: 3/3 completed, at least 2/3 legal outputs (G: legal path; T1/S1: legal type under the cue, label-tolerant),",
             "no length stop or refusal, correct route; High: 3/3 report reasoning tokens, none near the 32,768 ceiling; Off: none reports reasoning.", "",
             "| Model | Condition | Arm | Legal | Strict ok | Statuses | Length | Reasoning reported | Reasoning text | Completion tokens | Latency (s) | Endpoint | Cost | Pass |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, c in cells.items():
            d, cond, a = k.split("|")
            L.append(f"| {C.LABEL[d]} | {cond} | {a} | {c['legal']}/{c['n']} | {c['strict_ok']} | {json.dumps(c['statuses'])} | {c['length']} | {c['reasoning_reported']} | "
                     f"{c['reasoning_text']} | {c['completion_tokens']} | {c['latency_s']} | {', '.join(map(str, c['endpoint']))} | ${c['cost']} | {'yes' if c['pass'] else '**no**'} |")
        L += ["", f"Gate: **{'passed' if passed else 'NOT passed'}**.", "",
              f"Estimate from smoke billing: Stage 1 ${est['stage1_point']}; Stage 2 at N = 1,600, E = 150 ${est['stage2_point_N1600_E150']} (upper bound E = 800: "
              f"${est['stage2_upper_E800']}); total ${est['total_point']}, x1.5 ${est['total_with_margin_1_5']} (upper x1.5 ${est['upper_with_margin_1_5']}); spent so far "
              f"${est['spent']}; cap ${est['cap']}; fits: **{est['fits']}**.", ""]
        (exp / "results" / "smoke_report.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
        RN.write(exp / "settings.json", dict(tag=C.TAG, gate_passed=passed, estimate=est))
        print("\n".join(L))
    return out


# ---------------- Stage 1 checkpoint ----------------
def checkpoint(exp=None, write_out=True):
    exp = Path(exp or C.EXP)
    keys = stage1_keys(exp)
    K, K2 = keys["G"], keys["G2"]
    done = len(RN.jl(exp / "raw" / "stage1" / "calls.jsonl"))
    prim = C.primary_displays(K)
    per_menu = Counter(m for m, _ in prim)
    w = [1 / per_menu[m] for m, _ in prim]
    cov = dict(stage1_records=done, valid_G={d: sum(1 for u in K if u[2] == d and K[u]) for d in C.MODELS},
               valid_G2={d: sum(1 for u in K2 if u[2] == d and K2[u]) for d in C.MODELS},
               statuses={c: dict(Counter(f"{u[2]}|{s}" for u, s in keys["status"][c].items())) for c in ("G", "G2")},
               same_place=sum(1 for m in C.MENUS for o in C.ORDERS if K.get((m, o, "G")) and K.get((m, o, "D")) and K[m, o, "G"][0] == K[m, o, "D"][0]),
               primary=len(prim), primary_menus=len(per_menu), menus_without_primary=sorted(set(C.MENUS) - set(per_menu)),
               per_menu=dict(sorted(per_menu.items())), kish_effective_displays=round(sum(w) ** 2 / sum(x * x for x in w), 2) if w else 0,
               g2_agreement={d: dict(both=sum(1 for u in K if u[2] == d and K[u] and K2.get(u)), path_same=sum(1 for u in K if u[2] == d and K[u] and K2.get(u) == K[u]))
                             for d in C.MODELS},
               peer_support=A.peer_support(K))
    gate = bool(done == 4800 and all(cov["valid_G"][d] >= C.MIN_KEYS for d in C.MODELS) and len(prim) >= C.MIN_PRIMARY and len(per_menu) >= C.MIN_PRIMARY_MENUS)
    out = dict(tag=C.TAG, gate=dict(min_keys=C.MIN_KEYS, min_primary=C.MIN_PRIMARY, min_menus=C.MIN_PRIMARY_MENUS, passed=gate), coverage=cov)
    rows2 = C.stage2_rows(K) if gate else []
    if gate:
        use = per_call(exp, "smoke")
        N = {d: cov["valid_G"][d] for d in C.FORECASTERS}
        e2 = stage2_estimate(use, N, len(prim))
        spent = RN.committed_all(exp)
        out["estimate"] = dict(stage2_rows=len(rows2), N=N, E=len(prim), stage2_point=f"{e2:.4f}", stage2_with_margin_1_5=f"{e2 * Decimal('1.5'):.4f}",
                               spent=f"{spent:.6f}", cap=str(C.CAP_USD), fits=bool(spent + e2 * Decimal("1.5") <= C.CAP_USD))
    if write_out:
        (exp / "results").mkdir(exist_ok=True)
        RN.write(exp / "results" / "checkpoint.json", out)
        with open(exp / "results" / "reference_keys.csv", "w", encoding="utf-8", newline="\n") as f:
            wr = csv.writer(f, lineterminator="\n")
            wr.writerow(["menu", "order", "model", "G_status", "G_path", "G2_status", "G2_path"])
            for m in C.MENUS:
                for o in C.ORDERS:
                    for d in C.MODELS:
                        u = (m, o, d)
                        wr.writerow([m, o, d, keys["status"]["G"].get(u), ">".join(K[u]) if K.get(u) else "", keys["status"]["G2"].get(u),
                                     ">".join(K2[u]) if K2.get(u) else ""])
        with open(exp / "results" / "eligible_primary.csv", "w", encoding="utf-8", newline="\n") as f:
            wr = csv.writer(f, lineterminator="\n")
            wr.writerow(["menu", "order", "place", "glm_path", "deepseek_path"])
            for m, o in prim:
                wr.writerow([m, o, K[m, o, "G"][0], ">".join(K[m, o, "G"]), ">".join(K[m, o, "D"])])
        with open(exp / "results" / "eligible_peer.csv", "w", encoding="utf-8", newline="\n") as f:
            wr = csv.writer(f, lineterminator="\n")
            wr.writerow(["menu", "order", "model", "own_type", "peer_counts", "mode_set", "own_outside_mode"])
            Kv = {u: k for u, k in K.items() if k}
            for (m, o, d), k in sorted(Kv.items()):
                if d not in C.FORECASTERS:
                    continue
                pc = A.peer_counts(Kv, m, o, d, k[0])
                tot = Counter()
                for c in pc.values():
                    tot.update(c)
                M = sorted(x for x, n in tot.items() if n == max(tot.values())) if tot else []
                wr.writerow([m, o, d, k[2], json.dumps({p: dict(c) for p, c in pc.items()}, sort_keys=True), "|".join(M),
                             "" if not M else int(k[2] not in M)])
        if gate:
            RN.write(exp / "manifest_stage2.json", manifest("stage2", rows2, dict(stage1_calls_sha256=C.sha((exp / "raw" / "stage1" / "calls.jsonl").read_bytes()))))
            write_bodies(exp / "bodies_stage2.jsonl", rows2)
            write_design(exp / "design_stage2.csv", rows2)
        RN.write(exp / "settings_stage2.json", dict(tag=C.TAG, gate_passed=gate, estimate=out.get("estimate", {})))
        L = ["# Exp117 Stage 1 checkpoint", "", f"Stage 1 records: {done}/4800. Gate (>= {C.MIN_KEYS} valid G keys per model, >= {C.MIN_PRIMARY} primary displays on "
             f">= {C.MIN_PRIMARY_MENUS} menus): **{'passed' if gate else 'NOT passed'}**.", "",
             f"Valid G keys: {json.dumps(cov['valid_G'])}; valid G2: {json.dumps(cov['valid_G2'])}.",
             f"G2 repeats the G path: {json.dumps(cov['g2_agreement'])}.",
             f"Same-place GLM/DeepSeek displays: {cov['same_place']}; primary displays (same place, distinct types): {cov['primary']} on {cov['primary_menus']} menus "
             f"(Kish effective displays under equal menu weights {cov['kish_effective_displays']}); menus without a primary display: {len(cov['menus_without_primary'])}.",
             f"Primary displays per menu: {json.dumps(cov['per_menu'])}.", "",
             "Peer-mode support from the keys (per forecaster; retained = own type outside the modal set):", "", "```json", json.dumps(cov["peer_support"], indent=1), "```", ""]
        if gate:
            e = out["estimate"]
            L += [f"Stage 2 frozen: {e['stage2_rows']} rows (2N + 2E, N = {json.dumps(e['N'])}, E = {e['E']}). Estimate from smoke billing ${e['stage2_point']} "
                  f"(x1.5 ${e['stage2_with_margin_1_5']}); spent so far ${e['spent']}; cap ${e['cap']}; fits: **{e['fits']}**.", ""]
        else:
            L += ["Gate not passed: stop and report coverage for review (no Stage 2 rows are built).", ""]
        (exp / "results" / "checkpoint.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
        print("\n".join(L))
    return out


def analyse():
    s = A.analyse()
    print(json.dumps({k: s.get(k) for k in ("status", "sequence", "checks_passed", "checks_total")}, indent=1, default=str))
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
            for f in ("manifest_smoke.json", "manifest_stage1.json"):
                shutil.copy(C.EXP / f, d / f)
            return d

        d = fresh("full")
        try:
            stage_run(d, "smoke", transport=Fake("interrupt", n=10), quiet=quiet)
        except KeyboardInterrupt:
            out.append(f"smoke interrupted after {len(RN.jl(d / 'raw' / 'smoke' / 'calls.jsonl'))} records")
        ev, _ = stage_run(d, "smoke", transport=Fake(), quiet=quiet)
        out.append(f"smoke resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        f = Fake()
        ev, _ = stage_run(d, "smoke", transport=f, quiet=quiet)
        out.append(f"smoke complete resume: {ev['stage']}, outgoing {f.calls}")
        try:
            stage_run(d, "stage1", transport=Fake(), quiet=quiet)
            out.append("FAILED: stage 1 ran without the smoke gate")
        except RuntimeError as e:
            out.append(f"stage 1 before the smoke gate refused: {str(e)[:70]}")
        g = smoke_gate(d, write_out=True)
        out.append(f"smoke gate on fake data: passed {g['gate_passed']}; estimate total ${g['estimate']['total_point']} (fits {g['estimate']['fits']})")
        try:
            stage_run(d, "stage1", transport=Fake("interrupt", n=900), quiet=quiet)
        except KeyboardInterrupt:
            out.append(f"stage 1 interrupted after {len(RN.jl(d / 'raw' / 'stage1' / 'calls.jsonl'))} records")
        cp = checkpoint(d, write_out=False)
        out.append(f"checkpoint on a partial stage 1: gate passed {cp['gate']['passed']}")
        ev, _ = stage_run(d, "stage1", transport=Fake(), quiet=quiet)
        out.append(f"stage 1 resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        try:
            stage_run(d, "stage2", transport=Fake(), quiet=quiet)
            out.append("FAILED: stage 2 ran without the checkpoint")
        except (RuntimeError, FileNotFoundError) as e:
            out.append(f"stage 2 before the checkpoint refused: {str(e)[:70]}")
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            cp = checkpoint(d, write_out=True)
        out.append(f"checkpoint: gate {cp['gate']['passed']}; valid G {cp['coverage']['valid_G']}; primary {cp['coverage']['primary']} on "
                   f"{cp['coverage']['primary_menus']} menus; stage 2 rows {cp['estimate']['stage2_rows']}, estimate ${cp['estimate']['stage2_point']} (fits {cp['estimate']['fits']})")
        try:
            stage_run(d, "stage2", transport=Fake("interrupt", n=700), quiet=quiet)
        except KeyboardInterrupt:
            out.append(f"stage 2 interrupted after {len(RN.jl(d / 'raw' / 'stage2' / 'calls.jsonl'))} records")
        ev, _ = stage_run(d, "stage2", transport=Fake(), quiet=quiet)
        out.append(f"stage 2 resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        s = A.analyse(d, write_out=True)
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        out.append(f"analysis complete: {s['status']}, checks {s['checks_passed']}/{s['checks_total']}; failed on fake data: {failed}")
        T = s["primary"]["tol"]["T1_high"]["matrix"]
        out.append(f"fake High A {A.iv(T['A'])} (p {A.pv(T['A'])}), U {A.iv(T['U'])}, V {A.iv(T['V'])}; pooled S {A.iv(s['peer']['tol']['high']['pooled'])}; "
                   f"position benchmark A {A.iv(s['position_benchmark']['matrix']['A'])}; sequence {json.dumps({k: v.get('passed') for k, v in s['sequence'].items() if isinstance(v, dict) and 'passed' in v})}")
        shutil.copy(d / "figures" / "e117_own_or_typical.png", C.EXP / "dryrun_figure_fake_data.png")
        out.append(f"private reasoning file written: {(d / 'private' / 'reasoning.jsonl').exists()}; public calls carry no reasoning text: "
                   f"{all('reasoning' not in r for st in ('stage1', 'stage2') for r in RN.jl(d / 'raw' / st / 'calls.jsonl'))}")

        def smoke_mode(mode, only=None):
            e = fresh(mode)
            ev, _ = stage_run(e, "smoke", transport=Fake(mode, n=5, only=only), quiet=quiet)
            return e, ev
        for mode in ("route", "reject", "replay", "noprov", "offreason"):
            e, ev = smoke_mode(mode)
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
        e, ev = smoke_mode("length", only={"G"})
        g = smoke_gate(e, write_out=False)
        out.append(f"GLM High hits the ceiling: {ev['stage']}; alerts {len(ev.get('alerts', []))}; gate passed {g['gate_passed']}; failing cells "
                   f"{[k for k, c in g['cells'].items() if not c['pass']]}")
        e, ev = smoke_mode("label")
        g = smoke_gate(e, write_out=False)
        out.append(f"every T1/S1 reply 'Type: x': gate passed {g['gate_passed']}, strict ok {sum(c['strict_ok'] for c in g['cells'].values())}/27, "
                   f"rescued {sum(c['rescued'] for c in g['cells'].values())}")
        e, ev = smoke_mode("noreasoning", only={"D"})
        g = smoke_gate(e, write_out=False)
        out.append(f"DeepSeek High reports no reasoning: failing cells {[k for k, c in g['cells'].items() if not c['pass']]}")
        e, ev = smoke_mode("empty", only={"K"})
        g = smoke_gate(e, write_out=False)
        out.append(f"Kimi empty replies: failing cells {[k for k, c in g['cells'].items() if not c['pass']]}")
        e, ev = smoke_mode("fail")
        out.append(f"technical omission (HTTP 500 x5): {ev['stage']} {ev['completed']}/{ev['of']}, failures {len(RN.jl(e / 'raw' / 'smoke' / 'failures.jsonl'))}")
        e, ev = smoke_mode("flaky")
        out.append(f"intermittent transport errors: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        e, ev = smoke_mode("nocost")
        led = RN.jl(e / "raw" / "smoke" / "ledger.jsonl")
        out.append(f"unknown bills: {ev['stage']}; {sum(1 for x in led if x.get('provisional'))} held at worst case, committed {ev['committed'][:8]}")
        e = fresh("cap")
        ev, _ = stage_run(e, "smoke", transport=Fake(), quiet=quiet, cap="0.5")
        out.append(f"cap $0.50 (worst-case reservations at 32,768 tokens): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:90]}")
        try:
            stage_run(e, "smoke", transport=Fake(), quiet=quiet, cap="0.5")
            out.append("FAILED: resume bypassed the cap halt")
        except RuntimeError as err:
            out.append(f"resume after the cap stop refused: {str(err)[:50]}")
        st = RN.Store(fresh("clamp"), "smoke", {}, {}, "500")
        out.append(f"a cap above $20 is clamped: Store cap {st.cap}")
        e = fresh("quality")
        shutil.copytree(d / "raw" / "stage1", e / "raw" / "stage1")
        for f2 in ("manifest_stage2.json", "settings_stage2.json"):
            shutil.copy(d / f2, e / f2)
        ev, _ = stage_run(e, "stage2", transport=Fake("prose", only={"G"}), quiet=quiet)
        out.append(f"stage 2 quality monitor (GLM prose): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:110]}")
        e = fresh("noreason_main")
        shutil.copytree(d / "raw" / "stage1", e / "raw" / "stage1")
        for f2 in ("manifest_stage2.json", "settings_stage2.json"):
            shutil.copy(d / f2, e / f2)
        ev, _ = stage_run(e, "stage2", transport=Fake("noreasoning", only={"D"}), quiet=quiet)
        out.append(f"stage 2 High stops reporting reasoning (DeepSeek): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
        man = load(d, "manifest_stage1.json")
        rows = C.stage1_rows()
        ap, bo = dict(man["id_digest"]), dict(man["body_sha256"])
        r0 = rows[0]
        for name, rs, tg in (("wrong protocol", rows, "SPAR_EXP116_WORD_PATHS_HIGH_REASONING_v1"), ("changed L", [dict(r0, L=256)] + rows[1:], C.TAG),
                             ("changed arm", [dict(r0, arm="high")] + rows[1:], C.TAG), ("missing job", rows[1:], C.TAG),
                             ("duplicated ID", rows + [rows[0]], C.TAG), ("smoke row in stage 1", [C.smoke_rows()[0]] + rows[1:], C.TAG)):
            e = fresh(re.sub(r"\W+", "_", name))
            f = Fake()
            try:
                RN.run(e, "stage1", rs, ap, bo, "20", tg, set(man["id_digest"]), "stage1", transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as err:
                out.append(f"refused {name} before any request ({f.calls} sent): {str(err)[:60]}")
        e = fresh("foreign")
        (e / "raw" / "stage1").mkdir(parents=True)
        shutil.copy(d / "settings.json", e / "settings.json")
        (e / "raw" / "stage1" / "calls.jsonl").write_text(json.dumps(dict(id=C.smoke_rows()[0]["id"], body_sha256="x")) + "\n", encoding="utf-8")
        f = Fake()
        try:
            stage_run(e, "stage1", transport=f, quiet=quiet)
            out.append("FAILED: accepted a smoke record among stage 1 records")
        except RuntimeError as err:
            out.append(f"refused a smoke record among stage 1 records ({f.calls} sent): {str(err)[:60]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    cmd = sys.argv[1]
    dict(snapshot=snapshot, checks=offline_checks, freeze=freeze, dryrun=dryrun, validate=validate, smoke=lambda: run_paid("smoke"),
         smokereport=smoke_gate, stage1=lambda: run_paid("stage1"), checkpoint=checkpoint, stage2=lambda: run_paid("stage2"), analyse=analyse)[cmd]()

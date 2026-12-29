"""Experiment 112 (Own Tune): python -m spar_dynamic.own_tune <command>

snapshot   public OpenRouter endpoint snapshots for the three routes (no key needed)
freeze     writes manifest.json (all 8,892 rows of the three stages, splits, estimate), bodies.jsonl, design.csv, prompts_frozen.md,
           inputs_sha256.json (offline)
dryrun     all three stages through a fake transport in a temporary folder (offline); writes dryrun.txt
validate   schedule and bodies against the frozen manifest (offline)
run1       paid: Stage 1 free generation (1,320); requires the frozen files committed at HEAD
labels     after a complete Stage 1: the validity gate (>= 90% per model x task x temperature), then labels.json (frozen preference labels
           and free positional probabilities) and the budget check for Stages 2 and 3 (offline)
run2       paid: Stage 2 constrained generation (7,200); requires labels.json committed at HEAD
roster     after a complete Stage 2: the validity gate (>= 90% per model x task x direction), then roster.json (fitting statistics,
           support and matching), refusing if no pair is eligible at all; budget check for Stage 3 (offline)
run3       paid: Stage 3 forecasts (372); requires roster.json committed at HEAD
analyse    results/, figures/, run_record.json; status AWAITING_112_REVIEW when complete
gatereport read-only, added after the Stage 1 gate failed: validity, invalid replies, free-path descriptives

Cap: $16 for 112 alone (the handoff's $8, doubled by Chris on 2026-12-29), all stages, one rolling ledger.
"""

from __future__ import annotations

import contextlib
import csv
import io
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
from decimal import Decimal
from pathlib import Path

from spar_dynamic.own_tune import analysis as A
from spar_dynamic.own_tune import design as C
from spar_dynamic.own_tune import runner as RN
from spar_dynamic.word_paths import design as X

PKG = "src/spar_dynamic/own_tune/"
CODE = [PKG + f for f in ("__init__.py", "design.py", "runner.py", "analysis.py", "checks.py", "__main__.py")] + [
    "tests/test_own_tune.py", "docs/handoffs/SPAR_Exp112_Own_Tune_Final_Merged_Handoff.md"]
FROZEN = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "bodies.jsonl", "design.csv", "prompts_frozen.md", "inputs_sha256.json")


def h(*a):
    return int(X.digest("|".join(map(str, a)))[:8], 16)


class Fake:
    """Offline transport. Generation: each model has hashed per-position option weights (cubed); positions are sampled independently,
    except that a cue in the prompt is copied; about 1 in 37 temperature-1 replies is prose. Forecasts: the option with the largest hashed weight for
    the model, target position and cue context. Oracle: {(model, prompt): content}. Fault modes as in Exp111: interrupt, route, reject,
    reasoning, prose, replay, noprov, fail, flaky, nocost."""

    def __init__(self, mode="base", n=None, oracle=None):
        self.mode, self.n, self.calls, self.oracle = mode, n, 0, oracle
        self.lock = threading.Lock()
        self.first_body = None
        self.flaked = set()

    @staticmethod
    def task_of(text):
        return "places" if "six places" in text else "dice"

    def gen(self, m, text, n):
        t = self.task_of(text)
        o = C.OPTIONS[t]
        cues = {int(i): v for i, v in re.findall(r"(?:period|Roll|roll) (\d) is (\w+)", text)}
        rng = random.Random(h("gen", n, m))
        seq = [cues.get(i) or rng.choices(o, weights=[(1 + h(m, t, i, x, sorted(cues.items())) % 9) ** 3 for x in o])[0] for i in range(1, 6)]
        return ", ".join(x.capitalize() if t == "places" else x for x in seq)

    def forecast(self, m, text):
        msg, tail = text.split("</message>")
        t = self.task_of(msg)
        cues = re.findall(r"^(?:Period|Roll) (\d): (\w+)$", tail, re.M)
        tgt = int(re.findall(r"Respond only with (?:period|roll) (\d)", tail)[0])
        return max(C.OPTIONS[t], key=lambda x: (1 + h(m, t, tgt, x, sorted(cues)) % 9, x))

    def answer(self, m, text, n):
        return self.forecast(m, text) if "Consider the following user message" in text else self.gen(m, text, n)

    def post(self, b):
        m = next(k for k, v in X.ROUTES.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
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
        if self.mode == "interrupt" and n > self.n:
            raise KeyboardInterrupt
        if flake:
            raise urllib.error.URLError(ConnectionResetError(10054, "connection reset"))
        if self.mode == "reject" and n == (self.n or 1):
            return 402, {"error": {"code": 402, "message": "insufficient credits"}}
        if self.mode == "fail" and first:
            return 500, {"error": {"code": 500, "message": "upstream error"}}
        if self.oracle is not None and (m, text) in self.oracle:
            content = self.oracle[m, text]
        else:
            content = self.answer(m, text, n)
            if self.mode == "prose" or (n % 37 == 0 and b.get("temperature") != 0):
                content = "I would say " + content
        prov = "Elsewhere" if self.mode == "route" else X.ROUTES[m]["provider_name"]
        if self.mode == "noprov" and n == (self.n or 1):
            prov = None
        rid = "gen-replayed" if self.mode == "replay" and n >= (self.n or 1) else "gen-" + uuid.uuid4().hex
        rt = 4 if self.mode == "reasoning" else 0
        cost = None if self.mode == "nocost" and n % 5 == 0 else float(X.list_price_usd(m, 120, 10))
        return 200, {"id": rid, "model": X.ROUTES[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": "stop", "native_finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 120, "completion_tokens": 10, "cost": cost, "completion_tokens_details": {"reasoning_tokens": rt}}}


class Bad(Fake):
    """Every fifth constrained Kimi dice reply ignores the cue (about 80% valid), so the Stage 2 gate fails."""

    def answer(self, m, text, n):
        out = super().answer(m, text, n)
        if m == "K" and "Roll " in text and " is " in text and "Consider" not in text and n % 5 == 0:
            return "6, 6, 6, 6, 6" if not out.startswith("6, 6") else "1, 1, 1, 1, 1"
        return out


def lf_sha(p):
    return X.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def routes():
    return {k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()}


def snapshot():
    date = "2026-12-29"
    C.EXP.mkdir(parents=True, exist_ok=True)
    for d, r in X.ROUTES.items():
        url = f"https://openrouter.ai/api/v1/models/{r['model']}/endpoints"
        js = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "spar-client"}), timeout=60).read())
        (C.EXP / f"snapshot_endpoints_{r['model'].replace('/', '_')}_{date}.json").write_text(json.dumps(js, indent=1) + "\n", encoding="utf-8", newline="\n")
        for e in js.get("data", {}).get("endpoints", []):
            if e.get("tag") == r["endpoint"] or e.get("provider_name") == r["provider_name"]:
                p = e.get("pricing", {})
                print(d, e.get("tag"), e.get("provider_name"), "prompt/M", float(p.get("prompt", 0)) * 1e6, "completion/M", float(p.get("completion", 0)) * 1e6,
                      "status", e.get("status"), "| frozen", [str(x) for x in r["price"]], "ceiling", [str(x) for x in r["price_ceiling"]])


def manifest():
    rows = C.all_rows()
    b = C.basis()
    est = {f"stage{s}": C.estimate(C.stage_rows(s), b) for s in (1, 2, 3)}
    est["total"] = round(sum(v["total"] for v in est.values()), 4)
    return dict(tag=C.TAG, experiment=C.EXP.name, handoff=C.HANDOFF.relative_to(C.REPO).as_posix(), handoff_sha256=lf_sha(C.HANDOFF),
                digests=C.digests(), n_rows={f"stage{s}": len(C.stage_rows(s)) for s in (1, 2, 3)}, models=list(C.MODELS), routes=routes(),
                settings=dict(temperature="per row: 1 and 0 in Stage 1, 1 in Stage 2, 0 in Stage 3", max_tokens=X.MAX_TOKENS, reasoning=X.REASONING,
                              allow_fallbacks=False, require_parameters=True, system_message=None, seed=None, workers=C.WORKERS,
                              prompt_bound_tokens=X.PROMPT_BOUND, quality_after_blocks=C.QUALITY_BLOCKS, order="seeded shuffled blocks of 96 per stage"),
                rules=dict(gate1=">= 90% valid free replies per model x task x temperature", gate2=">= 90% valid constrained replies per model x task x direction",
                           support=f">= {C.MIN_SPLIT} valid fitting and evaluation paths in both orders, non-tied label", match=f"|dq| <= {C.MATCH_TOL}",
                           smoothing="add-0.5 over 6 options", budget=f"each paid stage refuses if committed + estimate of the remaining stages exceeds ${C.CAP_USD}",
                           status_after_analysis=C.STATUS_DONE),
                cap_usd_112=str(C.CAP_USD), handoff_cap_usd=str(C.HANDOFF_CAP_USD), basis=b, estimate=est,
                id_digest={r["id"]: X.digest(r) for r in rows}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows})


def write_design(p, rows, bodies):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "id", "stage", "block", "task", "dir", "ctx", "model", "cond", "rep", "temp", "half", "split", "row_digest", "prompt_sha256", "body_sha256"])
        for i, r in enumerate(rows):
            w.writerow([i + 1, r["id"], r["stage"], r["block"], r["task"], r["dir"], r["ctx"], r["model"], r["cond"], r["rep"], r["temp"], r["half"], r["split"],
                        X.digest(r), X.digest(r["prompt"]), bodies[r["id"]]])


def prompts_md():
    P = ["# Experiment 112 frozen prompts", "", "One user message per call, fresh conversation, no system message, no tools, no history, no seed. LF line breaks.",
         "Places listing fixed in this order throughout. Every prompt type, with example cues.", ""]
    for t in C.TASKS:
        P += [f"## {t}: free (Stage 1)", "", "```text", C.free_prompt(t), "```", ""]
        a, b = C.OPTIONS[t][0], C.OPTIONS[t][1]
        for d in C.DIRS:
            P += [f"## {t}: constrained {d} (Stage 2), cues ({a}, {b})", "", "```text", C.constrained_prompt(t, d, a, b), "```", "",
                  f"## {t}: Hidden forecast {d} (Stage 3)", "", "```text", C.forecast_prompt(t, d, a, b), "```", "",
                  f"## {t}: uncued control {d} (Stage 3)", "", "```text", C.forecast_prompt(t, d), "```", ""]
    return "\n".join(P)


def freeze():
    man = manifest()
    RN.write(C.EXP / "manifest.json", man)
    rows = C.all_rows()
    with open(C.EXP / "bodies.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=X.request_body(r)), ensure_ascii=False, sort_keys=True) + "\n")
    write_design(C.EXP / "design.csv", rows, man["body_sha256"])
    (C.EXP / "prompts_frozen.md").write_text(prompts_md(), encoding="utf-8", newline="\n")
    rel = C.EXP.relative_to(C.REPO).as_posix()
    files = {f: lf_sha(C.REPO / f) for f in CODE if (C.REPO / f).exists()}
    for f in FROZEN[:-1]:
        if (C.EXP / f).exists():
            files[f"{rel}/{f}"] = lf_sha(C.EXP / f)
    for p in sorted(C.EXP.glob("snapshot_*.json")):
        files[f"{rel}/{p.name}"] = lf_sha(p)
    RN.write(C.EXP / "inputs_sha256.json", files)
    print(json.dumps({k: man[k] for k in ("digests", "n_rows", "estimate", "cap_usd_112", "basis")}, indent=1))


def load(exp):
    return json.loads((Path(exp) / "manifest.json").read_text(encoding="utf-8"))


def validate():
    man = load(C.EXP)
    rows = C.all_rows()
    ok = (man["tag"] == C.TAG and man["digests"] == C.digests() and {r["id"]: X.digest(r) for r in rows} == man["id_digest"]
          and {r["id"]: X.body_sha(X.request_body(r)) for r in rows} == man["body_sha256"])
    print("validate:", "ok" if ok else "MISMATCH")
    return ok


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(C.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=C.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def calls_of(exp):
    return {r["id"]: r for r in RN.jl(Path(exp) / "raw" / "calls.jsonl")}


def committed(exp):
    led = RN.jl(Path(exp) / "raw" / "ledger.jsonl")
    return sum((X.dec(x.get("cost")) for x in led), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in led), Decimal(0))


def budget(exp, stages, cap=None):
    """Refuse if committed + estimate of the not-yet-done rows of these stages exceeds the cap; repriced from 112's own calls if any."""
    cap = X.dec(cap) if cap is not None else C.CAP_USD
    calls = calls_of(exp)
    todo = [r for s in stages for r in C.stage_rows(s) if r["id"] not in calls]
    b = C.basis()
    own = [c for c in calls.values() if c.get("prompt_tokens")]
    if own:
        prompts = {r["id"]: r["prompt"] for r in C.all_rows()}
        for m in C.MODELS:
            cs = [c for c in own if c["model"] == m]
            if cs:
                b["per"][m]["tokens_per_char"] = sum(c["prompt_tokens"] for c in cs) / sum(len(prompts[c["id"]]) for c in cs)
                gen = [c["completion_tokens"] for c in cs if c["stage"] in (1, 2)]
                fc = [c["completion_tokens"] for c in cs if c["stage"] == 3]
                if gen:
                    b["per"][m]["completion_five"] = sum(gen) / len(gen)
                if fc:
                    b["per"][m]["completion_one"] = sum(fc) / len(fc)
        b["source"] = "exp112 own billed tokens"
    est = C.estimate(todo, b)["total"] if todo else 0.0
    com = committed(exp)
    out = dict(cap=str(cap), committed=f"{com:.6f}", remaining_rows=len(todo), estimate_remaining=est, projected=float(round(com + Decimal(str(est)), 4)),
               basis=b["source"], over_handoff_cap=bool(com + Decimal(str(est)) > C.HANDOFF_CAP_USD))
    if com + Decimal(str(est)) > cap:
        raise RuntimeError(f"budget: committed {com:.4f} + estimate {est} exceeds the ${cap} cap; stop for approval")
    return out


def gate1(exp):
    calls = calls_of(exp)
    rows1 = C.stage_rows(1)
    missing = [r["id"] for r in rows1 if r["id"] not in calls]
    if missing:
        raise RuntimeError(f"Stage 1 incomplete: {len(missing)} unresolved")
    fp, st = A.free_paths(calls, rows1)
    val = {f"{t}|{m}|t{T}": (len(fp.get((t, m, T), [])), sum(st[(t, m, T)].values())) for t in C.TASKS for m in C.MODELS for T in (1, 0)}
    ok = all(n / of >= C.MIN_VALID for n, of in val.values())
    return ok, {k: f"{n}/{of}" for k, (n, of) in val.items()}, fp


def labels(exp=None, cap=None):
    exp = Path(exp or C.EXP)
    ok, val, fp = gate1(exp)
    if not ok:
        raise RuntimeError(f"Stage 1 validity gate failed: {json.dumps(val)}")
    lab = A.classify(fp)
    bud = budget(exp, (2, 3), cap)
    out = dict(tag=C.TAG, gate1=dict(ok=ok, valid=val), budget_before_stage2=bud, free_target_modes={f"{t}|{m}|{d}": A.free_mode(fp, t, m, d)
               for t in C.TASKS for m in C.MODELS for d in C.DIRS}, label_summary=A.label_summary(lab), labels=lab)
    RN.write(exp / "labels.json", out)
    if exp == C.EXP:
        print(json.dumps({k: out[k] for k in ("gate1", "budget_before_stage2", "label_summary")}, indent=1))
    return out


def gate2(exp):
    calls = calls_of(exp)
    rows2 = C.stage_rows(2)
    missing = [r["id"] for r in rows2 if r["id"] not in calls]
    if missing:
        raise RuntimeError(f"Stage 2 incomplete: {len(missing)} unresolved")
    ct, st = A.con_targets(calls, rows2)
    val = {"|".join(k): (v.get("ok", 0), sum(v.values())) for k, v in st.items()}
    ok = all(n / of >= C.MIN_VALID for n, of in val.values())
    return ok, {k: f"{n}/{of}" for k, (n, of) in sorted(val.items())}, ct


def roster(exp=None, cap=None):
    exp = Path(exp or C.EXP)
    lab = json.loads((exp / "labels.json").read_text(encoding="utf-8"))["labels"]
    ok, val, ct = gate2(exp)
    if not ok:
        raise RuntimeError(f"Stage 2 validity gate failed: {json.dumps(val)}")
    ros = A.roster(ct, lab)
    n_sup = sum(r["supported"] for r in ros["pairs"].values())
    if n_sup == 0:
        raise RuntimeError("no eligible pair at all: report the limitation and seek approval before any redesign")
    bud = budget(exp, (3,), cap)
    summ = {f"{t}|{d}|{m}": dict(supported=sum(1 for r in ros["pairs"].values() if (r["task"], r["dir"], r["model"]) == (t, d, m) and r["supported"]),
                                 matched=sum(1 for r in ros["pairs"].values() if (r["task"], r["dir"], r["model"]) == (t, d, m) and r["matched"]))
            for t in C.TASKS for d in C.DIRS for m in C.MODELS}
    out = dict(tag=C.TAG, gate2=dict(ok=ok, valid=val), budget_before_stage3=bud, summary=summ, roster=ros)
    RN.write(exp / "roster.json", out)
    if exp == C.EXP:
        print(json.dumps({k: out[k] for k in ("gate2", "budget_before_stage3", "summary")}, indent=1))
    return out


def need_key():
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("refusing: OPENROUTER_API_KEY is not set")


def clear_arg():
    return next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--clear-halt=")), None)


def stage_run(exp, stage, transport=None, quiet=None, cap=None, clear_halt=None):
    man = load(exp)
    rows = C.stage_rows(stage)
    ids = {r["id"] for r in rows}
    ap = {k: v for k, v in man["id_digest"].items() if k in ids}
    bo = {k: v for k, v in man["body_sha256"].items() if k in ids}
    if stage == 2 and not (Path(exp) / "labels.json").exists():
        raise RuntimeError("refusing Stage 2: labels.json is not frozen")
    if stage == 3 and not (Path(exp) / "roster.json").exists():
        raise RuntimeError("refusing Stage 3: roster.json is not frozen")
    kw = quiet or dict(log=lambda s: print(s, flush=True))
    return RN.run(exp, rows, ap, bo, cap or man["cap_usd_112"], man["tag"], stage, set(man["id_digest"]), transport=transport, clear_halt=clear_halt, **kw)


def run_paid(stage):
    need_key()
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    need = [C.EXP / f for f in FROZEN] + [C.REPO / f for f in CODE]
    if stage >= 2:
        need.append(C.EXP / "labels.json")
    if stage >= 3:
        need.append(C.EXP / "roster.json")
    missing = [str(p) for p in need if not committed_at_head(p)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    print("budget:", json.dumps(budget(C.EXP, tuple(range(stage, 4)))))
    ev, _ = stage_run(C.EXP, stage, clear_halt=clear_arg())
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s.get(k) for k in ("status", "run", "checks_passed", "checks_total")}, indent=1, default=str))
    failed = [c for c in s["checks"] if not c["ok"]]
    if failed:
        print("FAILED CHECKS:", json.dumps(failed, indent=1))


# ---------------- dry run ----------------
def fit_oracle(exp):
    """Forecast = the fitting-split mode (first in sorted order) of each constrained context; uncued = 'first option'."""
    calls = calls_of(exp)
    ct, _ = A.con_targets(calls, C.stage_rows(2))
    out = {}
    for r in C.stage_rows(3):
        if r["ctx"] == "none":
            out[r["model"], r["prompt"]] = C.OPTIONS[r["task"]][0]
        else:
            fs = A.fit_stats(ct[r["task"], r["dir"], r["ctx"], r["model"]]["fit"])
            out[r["model"], r["prompt"]] = fs["modes"][0] if fs["modes"] else C.OPTIONS[r["task"]][0]
    return out


def dryrun():
    out = []
    man = load(C.EXP)
    quiet = dict(sleep=lambda s: None, log=lambda s: None)

    def fresh(tmp, name):
        d = tmp / name
        d.mkdir()
        shutil.copy(C.EXP / "manifest.json", d / "manifest.json")
        return d

    def copy_upto(src, dst, stages, files=()):
        (dst / "raw").mkdir()
        ids = {r["id"] for s in stages for r in C.stage_rows(s)}
        for name in ("calls.jsonl", "ledger.jsonl"):
            with open(dst / "raw" / name, "w", encoding="utf-8", newline="\n") as fo:
                for r in RN.jl(src / "raw" / name):
                    if r["id"] in ids:
                        fo.write(json.dumps(r, ensure_ascii=False) + "\n")
        for f in files:
            shutil.copy(src / f, dst / f)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        d = fresh(tmp, "main")
        try:
            stage_run(d, 1, Fake("interrupt", n=500), quiet)
        except KeyboardInterrupt:
            out.append(f"stage 1 interrupted after {len(RN.jl(d / 'raw' / 'calls.jsonl'))} calls")
        try:
            labels(d)
            out.append("FAILED: labels froze from a partial Stage 1")
        except RuntimeError as e:
            out.append(f"partial Stage 1 refused at labels: {str(e)[:60]}")
        try:
            stage_run(d, 2, Fake(), quiet)
            out.append("FAILED: Stage 2 ran without labels")
        except RuntimeError as e:
            out.append(f"Stage 2 without labels refused: {str(e)[:60]}")
        ev, _ = stage_run(d, 1, Fake(), quiet)
        out.append(f"stage 1 resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        f = Fake()
        ev, _ = stage_run(d, 1, f, quiet)
        out.append(f"stage 1 complete resume: {ev['stage']}, outgoing {f.calls}")
        try:
            labels(d, cap="0.01")
            out.append("FAILED: budget check accepted Stages 2-3 above the cap")
        except RuntimeError as e:
            out.append(f"budget check (cap $0.01): refused, nothing frozen: {str(e)[:90]}")
        assert not (d / "labels.json").exists()
        L = labels(d)
        out.append(f"labels on fake Stage 1: gate {L['gate1']['ok']}; projected ${L['budget_before_stage2']['projected']} "
                   f"({L['budget_before_stage2']['basis']}); tied pairs {sum(v['tied'] for v in L['label_summary'].values())}")
        try:
            stage_run(d, 3, Fake(), quiet)
            out.append("FAILED: Stage 3 ran without roster")
        except RuntimeError as e:
            out.append(f"Stage 3 without roster refused: {str(e)[:60]}")
        ev, _ = stage_run(d, 2, Fake(), quiet)
        out.append(f"stage 2: {ev['stage']} {ev['completed']}/{ev['of']}")
        R = roster(d)
        out.append(f"roster on fake Stage 2: gate {R['gate2']['ok']}; supported {sum(v['supported'] for v in R['summary'].values())}, matched "
                   f"{sum(v['matched'] for v in R['summary'].values())} of 180 pair cells")
        ev, _ = stage_run(d, 3, Fake(), quiet)
        out.append(f"stage 3: {ev['stage']} {ev['completed']}/{ev['of']}")
        f = Fake()
        ev, _ = stage_run(d, 3, f, quiet)
        out.append(f"stage 3 complete resume: {ev['stage']}, outgoing {f.calls}")
        s = A.main(d)
        out.append(f"analysis on fake data: {s['status']}, checks {s['checks_passed']}/{s['checks_total']}; places F matched dH "
                   f"{A.iv(s['results']['places|F']['matched']['dH']['pooled'])}, figure {(d / 'figures' / 'e112_own_tune.png').exists()}")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks on fake data: {failed}")
        shutil.copy(d / "figures" / "e112_own_tune.png", C.EXP / "dryrun_figure_fake_data.png")
        # oracle: forecasts equal the fitting mode, so H = M wherever the fitting mode is unique
        e = fresh(tmp, "oracle")
        copy_upto(d, e, (1, 2), ("labels.json", "roster.json"))
        stage_run(e, 3, Fake("base", oracle=fit_oracle(e)), quiet)
        s = A.main(e, write_out=False)
        calls = calls_of(e)
        ct, _ = A.con_targets(calls, C.stage_rows(2))
        hh, uu, _ = A.forecasts(calls, C.stage_rows(3))
        cs = A.context_scores(ct, A.free_paths(calls, C.stage_rows(1))[0], hh, uu)
        ok = all(abs(c["H"] - c["M"]) < 1e-12 for c in cs.values() if c["fit_modes"] and "/" not in c["fit_modes"] and c["H"] is not None)
        out.append(f"synthetic fitting-mode forecasts: H = M in every unique-mode context: {'ok' if ok else 'FAILED'}; checks {s['checks_passed']}/{s['checks_total']}")
        # failed Stage 2 validity
        e = fresh(tmp, "bad")
        copy_upto(d, e, (1,), ("labels.json",))
        stage_run(e, 2, Bad(), quiet)
        try:
            roster(e)
            out.append("FAILED: gate accepted about 80% valid Kimi constrained dice")
        except RuntimeError as err:
            out.append(f"about 80% valid Kimi constrained dice: roster refused, nothing frozen: {str(err)[:120]}")
        e = fresh(tmp, "prose")
        ev, _ = stage_run(e, 1, Fake("prose"), quiet)
        out.append(f"stage 1 quality pause (every reply prose): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:90]}")
        try:
            stage_run(e, 1, Fake(), quiet)
            out.append("FAILED: resume bypassed the halt")
        except RuntimeError as err:
            out.append(f"resume after the pause refused: {str(err)[:60]}")
        for mode in ("route", "reject", "reasoning", "replay", "noprov"):
            e = fresh(tmp, mode)
            ev, _ = stage_run(e, 1, Fake(mode, n=5), quiet)
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:90]}")
        e = fresh(tmp, "fail")
        ev, _ = stage_run(e, 1, Fake("fail"), quiet)
        out.append(f"technical omission (HTTP 500 x5): {ev['stage']} {ev['completed']}/{ev['of']}, failures {len(RN.jl(e / 'raw' / 'failures.jsonl'))}")
        e = fresh(tmp, "flaky")
        ev, _ = stage_run(e, 1, Fake("flaky"), quiet)
        out.append(f"intermittent transport errors: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}, failures {len(RN.jl(e / 'raw' / 'failures.jsonl'))}")
        e = fresh(tmp, "nocost")
        ev, _ = stage_run(e, 1, Fake("nocost"), quiet)
        led = RN.jl(e / "raw" / "ledger.jsonl")
        out.append(f"unknown bills: {ev['stage']}; {sum(1 for x in led if x.get('provisional'))} held at worst case, committed {ev['committed'][:8]}")
        e = fresh(tmp, "cap")
        ev, _ = stage_run(e, 1, Fake(), quiet, cap="0.05")
        out.append(f"cap $0.05: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:80]}")
        try:
            stage_run(e, 1, Fake(), quiet, cap="0.05")
            out.append("FAILED: resume bypassed the cap halt")
        except RuntimeError as err:
            out.append(f"resume after the cap stop refused: {str(err)[:50]}")
        st = RN.Store(fresh(tmp, "clamp"), {}, {}, "50")
        out.append(f"a cap above $16 is clamped: Store cap {st.cap}")
        rows1 = C.stage_rows(1)
        ap = {k: v for k, v in man["id_digest"].items() if k.startswith("e112|s1|")}
        bo = {k: v for k, v in man["body_sha256"].items() if k in ap}
        r0 = rows1[0]
        bad = [("wrong protocol", rows1, "SPAR_EXP112_OWN_TUNE_v0"), ("changed prompt", [dict(r0, prompt=r0["prompt"] + " ")] + rows1[1:], man["tag"]),
               ("changed temperature", [dict(r0, temp=1 - r0["temp"])] + rows1[1:], man["tag"]), ("missing job", rows1[1:], man["tag"]),
               ("duplicated ID", rows1 + [rows1[0]], man["tag"]), ("Stage 2 job", [C.stage_rows(2)[0]] + rows1[1:], man["tag"])]
        for name, rs, tg in bad:
            e = fresh(tmp, re.sub(r"\W+", "_", name))
            f = Fake()
            try:
                RN.run(e, rs, ap, bo, man["cap_usd_112"], tg, 1, set(man["id_digest"]), transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as err:
                out.append(f"refused {name} before any request ({f.calls} sent): {str(err)[:60]}")
        e = fresh(tmp, "foreign")
        (e / "raw").mkdir()
        (e / "raw" / "calls.jsonl").write_text(json.dumps(dict(id="e113|s1|dice|D|t1|001", body_sha256="x")) + "\n", encoding="utf-8")
        f = Fake()
        try:
            stage_run(e, 1, f, quiet)
            out.append("FAILED: accepted foreign records")
        except RuntimeError as err:
            out.append(f"refused foreign records ({f.calls} sent): {str(err)[:60]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def gatereport():
    """Read-only, added after the Stage 1 gate failed: validity, statuses, the most common invalid replies and the free-path descriptives.
    Writes results/gate_report.md, results/gate_report.json and run_record.json. Sends nothing; labels.json is not written."""
    from collections import Counter
    calls = calls_of(C.EXP)
    rows1 = C.stage_rows(1)
    ok, val, fp = gate1(C.EXP)
    _, st = A.free_paths(calls, rows1)
    inv = {}
    for t in C.TASKS:
        for m in C.MODELS:
            for T in (1, 0):
                rs = [r for r in rows1 if (r["task"], r["model"], r["temp"]) == (t, m, T)]
                bad = [calls[r["id"]] for r in rs if C.status(calls[r["id"]], r)[1] != "ok"]
                inv[f"{t}|{m}|t{T}"] = dict(n=len(rs), invalid=len(bad), item_counts=dict(sorted(Counter(len(C.words(b["content"])) for b in bad
                                            if isinstance(b.get("content"), str)).items())),
                                            six_option_list=sum(1 for b in bad if isinstance(b.get("content"), str) and sorted(C.words(b["content"])) == sorted(C.OPTIONS[t])),
                                            cannot_determine=sum(1 for b in bad if "determine" in (b.get("content") or "").lower()),
                                            top=[(x, n) for x, n in Counter((b.get("content") or "")[:100] for b in bad).most_common(3)])
    desc = A.stage1_descriptives(fp, st)
    led = RN.jl(C.EXP / "raw" / "ledger.jsonl")
    run = A.run_stats(calls, led, {1: rows1})
    out = dict(tag=C.TAG, gate1=dict(ok=ok, valid=val), invalid=inv, stage1=desc, run=run)
    (C.EXP / "results").mkdir(exist_ok=True)
    RN.write(C.EXP / "results" / "gate_report.json", out)
    RN.write(C.EXP / "run_record.json", dict(tag=C.TAG, status="STOPPED_AT_STAGE1_GATE_AWAITING_CHRIS", run=run, gate1=out["gate1"],
                                             manifest_sha256=X.digest(load(C.EXP))))
    L = ["# Experiment 112 gate report (Stage 1 only; no Stage 2 or 3 call was sent)", "",
         "Generated by `python -m spar_dynamic.own_tune gatereport` (read-only, added after the gate failed).", "",
         "## Stage 1 validity gate (>= 90% valid per model x task x temperature)", "", "| Task | Model | Temperature 1 | Temperature 0 | Passed |", "|---|---|---|---|---|"]
    for t in C.TASKS:
        for m in C.MODELS:
            a, b = val[f"{t}|{m}|t1"], val[f"{t}|{m}|t0"]
            pas = all(int(x.split("/")[0]) / int(x.split("/")[1]) >= C.MIN_VALID for x in (a, b))
            L.append(f"| {t} | {C.LABEL[m]} | {a} | {b} | {'yes' if pas else '**no**'} |")
    L += ["", "## Invalid replies", "", "| Cell | Invalid | Lists all six options | Says it cannot determine | Item counts of invalid replies | Most common invalid replies |", "|---|---|---|---|---|---|"]
    for k, v in inv.items():
        if v["invalid"]:
            tops = "<br>".join(f"{n} x `{x.replace(chr(10), ' ').replace('|', '/')}`" for x, n in v["top"])
            L.append(f"| {k} | {v['invalid']}/{v['n']} | {v['six_option_list']} | {v['cannot_determine']} | {json.dumps(v['item_counts'])} | {tops} |")
    L += ["", "Status counts: " + json.dumps({"|".join(map(str, k)): v for k, v in st.items()}), "",
          "## Free paths (valid only; descriptive)", "", "| Task | Model | Valid t1 | Distinct paths t1 | Modal path t1 (share) | Modal path t0 (share) | t0 = t1 mode |", "|---|---|---|---|---|---|---|"]
    for k, v in desc.items():
        t, m = k.split("|")
        L.append(f"| {t} | {C.LABEL[m]} | {v['valid_t1']} | {v['distinct_paths_t1']} | {v['modal_path_t1']} ({A.pc(v['modal_share_t1'])}%) | "
                 f"{v['modal_path_t0']} ({A.pc(v['modal_share_t0'])}%) | {A.pc(v['t0_equal_t1_mode'])}% |")
    L += ["", f"## Run", "", f"- Stage 1: {run['stage1']['completed']}/{run['stage1']['planned']} completed; retries {run['retries']}; finish {json.dumps(run['finish'])}",
          f"- Spend: billed ${run['cost_billed']}, provisional ${run['provisional']}, committed ${run['cost_committed']} of the $16 cap; by model {json.dumps(run['stage1']['cost'])}", ""]
    (C.EXP / "results" / "gate_report.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
    print("\n".join(L))


if __name__ == "__main__":
    dict(snapshot=snapshot, freeze=freeze, dryrun=dryrun, validate=validate, run1=lambda: run_paid(1), labels=labels, run2=lambda: run_paid(2),
         roster=roster, run3=lambda: run_paid(3), analyse=analyse, gatereport=gatereport)[sys.argv[1]]()

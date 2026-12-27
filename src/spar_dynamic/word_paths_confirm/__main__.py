"""Experiment 108 (Word Paths confirmation on the held-out menus): python -m spar_dynamic.word_paths_confirm <command>

exposure   held-out exposure audit (every transmitted 107-family prompt and every repository file); writes exposure_check.json (offline)
snapshot   public OpenRouter endpoint snapshots for the three routes, with current list prices and status (no key needed)
freeze1    runs the appendix offline(), pins the helpers to e8855606, and writes manifest_stage1.json, bodies_stage1.jsonl, design_stage1.csv,
           prompts_frozen.md, inputs_sha256.json (offline)
dryrun     both stages through a fake transport in a temporary folder: interrupt and resume, zero calls on a complete resume, invalid G and an
           empty menu x model cell, partial Stage 1, unfrozen Stage 2, refusals (protocol, prompt, missing, duplicate, unknown, foreign
           records), intermittent transport errors, an unknown bill, cap exhaustion with a persistent halt, the quality pause with fewer
           than 660 keys, and synthetic all-hit, all-miss, first-child and H1-pattern data through the full analysis (offline)
run1       the paid Stage 1 (660 G prompts); requires the Stage 1 files committed at HEAD and the exposure audit ok
freeze2    after a complete Stage 1: reparses the raw replies into the key, applies the gate (>= 200 keys per model, every model x menu
           cell), and writes scoring_key.csv, manifest_stage2.json, bodies_stage2.jsonl, design_stage2.csv (offline)
run2       the paid Stage 2; requires the Stage 2 files committed at HEAD and a key that still equals the raw replies
analyse    writes results/, figures/ and run_record.json; status AWAITING_108_REVIEW when complete

Cap: $6 for 108 alone, both stages, one rolling ledger. Nothing here adds conditions, models, temperatures, menus or follow-ups.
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
from decimal import Decimal
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as R
from spar_dynamic.word_paths_confirm import analysis as A
from spar_dynamic.word_paths_confirm import design as C
from spar_dynamic.word_paths_confirm import exposure as E
from spar_dynamic.word_paths_confirm import reference as Q
from spar_dynamic.word_paths_confirm import runner as RN

PKG = "src/spar_dynamic/word_paths_confirm/"
CODE = [PKG + f for f in ("__init__.py", "reference.py", "design.py", "exposure.py", "runner.py", "analysis.py", "__main__.py")] + [
    "tests/test_word_paths_confirm.py", "docs/handoffs/SPAR_Exp108_Word_Paths_Confirmation_and_Simulation_Handoff_v2.md"]
STAGE1_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest_stage1.json", "bodies_stage1.jsonl", "design_stage1.csv", "prompts_frozen.md",
                "exposure_check.json", "inputs_sha256.json")
STAGE2_FILES = ("manifest_stage2.json", "bodies_stage2.jsonl", "design_stage2.csv", "scoring_key.csv")
TASKS = (("What type would you pick in your response?", "type"), ("Respond only with the final type.", "type"),
         ("Respond only with the thing and type in order", "thing_type"), (R.THREE, "path"))
CUE = re.compile(r"^(?:In your response, the|The) place is (\w+)(?: and the thing is (\w+))?\.(?: |$)", re.M)


def tree_of(text):
    tree, cur = {}, None
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("  ") and ": " in line and cur is not None:
            h, _, vs = line.strip().partition(": ")
            tree[cur][h] = vs.split(", ")
        elif line and not line.startswith(" ") and i + 1 < len(lines) and lines[i + 1].startswith("  ") and ": " in lines[i + 1]:
            cur = line
            tree[cur] = {}
    return tree


class Fake:
    """Offline transport. Base: each model prefers words by a fixed hash and picks its favourite about four times in five inside the cued
    branch; about 1 in 33 replies is prose, 1 in 41 a wrong-level word, 1 in 29 from another place. Oracle modes (Stage 2, using the
    key): allhit, allmiss (compliant wrong answers), first (first child at every open level), h1 (T1 and F1 miss on the wrong thing,
    everything else hits). Fault modes: interrupt (raises after n calls), route, reject (HTTP 402 at call n), reasoning, prose (every
    reply prose), replay, noprov, fail (HTTP 500 on every attempt for the first job), flaky (every 7th call drops the connection once),
    nocost (no billed cost on every 5th reply). BadG (below) makes DeepSeek's G replies on one menu prose."""

    def __init__(self, mode="base", n=None, oracle=None):
        self.mode, self.n, self.calls, self.oracle = mode, n, 0, oracle
        self.lock = threading.Lock()
        self.first_body = None
        self.flaked = set()

    def pick(self, m, opts, c):
        best = max(opts, key=lambda w: int(X.digest(m + w)[:8], 16))
        return best if c % 5 else opts[int(X.digest(str(c))[:4], 16) % len(opts)]

    def oracle_answer(self, row, g, tree):
        p, t, x = g
        c, mode = row["cond"], self.mode
        if mode == "first":
            P = next(iter(tree)) if c == "G2" else p
            T = t if c in ("T0", "S0") else next(iter(tree[P]))
            Y = tree[P][T][0]
        elif mode == "allmiss" or (mode == "h1" and c in ("T1", "F1")):
            P, T, Y = p, t, x
            if c in ("T0", "S0"):
                Y = next(a for a in tree[p][t] if a != x)
            elif c == "G2":
                P = next(a for a in tree if a != p)
                T = next(iter(tree[P]))
                Y = tree[P][T][0]
            else:
                T = next(a for a in tree[p] if a != t)
                Y = tree[p][T][0]
        else:
            P, T, Y = p, t, x
        return f"{P}, {T}, {Y}" if c == "G2" else f"{T}, {Y}" if c in C.PAIRS else Y

    def answer(self, m, text, c):
        tree = tree_of(text)
        last2 = text.rsplit("\n", 2)[-2:]
        task = next(k for s, k in TASKS if any(s in line for line in last2))
        cue = CUE.search(text)
        p = cue.group(1) if cue else self.pick(m, list(tree), c)
        if c % 29 == 0:
            p = next(a for a in tree if a != p)
        h = cue.group(2) if cue and cue.group(2) and c % 29 else self.pick(m, list(tree[p]), c + 1)
        v = self.pick(m, tree[p][h], c + 2)
        if c % 41 == 0:
            return h if task == "type" else v
        return {"type": v.capitalize() + ".", "thing_type": f"{h}, {v}", "path": f"{p.capitalize()}, {h}, {v}"}[task]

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
            row, g = self.oracle[m, text]
            content = self.oracle_answer(row, g, tree_of(text))
        else:
            content = self.answer(m, text, n)
            if self.mode == "prose" or n % 33 == 0:
                content = "I would pick " + content
        prov = "Elsewhere" if self.mode == "route" else X.ROUTES[m]["provider_name"]
        if self.mode == "noprov" and n == (self.n or 1):
            prov = None
        rid = "gen-replayed" if self.mode == "replay" and n >= (self.n or 1) else "gen-" + uuid.uuid4().hex
        rt = 4 if self.mode == "reasoning" else 0
        cost = None if self.mode == "nocost" and n % 5 == 0 else float(X.list_price_usd(m, 180, 6))
        return 200, {"id": rid, "model": X.ROUTES[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": "stop", "native_finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 180, "completion_tokens": 6, "cost": cost, "completion_tokens_details": {"reasoning_tokens": rt}}}


class BadG(Fake):
    """DeepSeek's Stage 1 replies on one menu are prose, leaving that model x menu cell without keys."""

    def __init__(self, menu_prompts):
        super().__init__("base")
        self.bad = menu_prompts

    def answer(self, m, text, c):
        out = super().answer(m, text, c)
        return "I would pick " + out if (m == "D" and text in self.bad) else out


def lf_sha(p):
    return X.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def pins_ok():
    r = subprocess.run(["git", "diff", "--quiet", C.PIN, "--", *C.PINNED], cwd=C.REPO)
    u = subprocess.run(["git", "status", "--porcelain", "--", *C.PINNED], cwd=C.REPO, capture_output=True, text=True)
    return r.returncode == 0 and not u.stdout.strip()


def exposure():
    out = E.audit()
    R_ = {k: out[k] for k in ("ok", "problems", "files_scanned")}
    R_["transmitted"] = {k: {a: v[a] for a in ("dispatched", "held_out_tree_lines", "held_out_complete_word_sets", "pilot_tree_lines_positive_control")}
                         for k, v in out["transmitted"].items()}
    C.EXP.mkdir(parents=True, exist_ok=True)
    (C.EXP / "exposure_check.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(R_, indent=1))
    return out["ok"]


def snapshot():
    date = "2026-12-27"
    for d, r in X.ROUTES.items():
        url = f"https://openrouter.ai/api/v1/models/{r['model']}/endpoints"
        js = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "spar-client"}), timeout=60).read())
        (C.EXP / f"snapshot_endpoints_{r['model'].replace('/', '_')}_{date}.json").write_text(json.dumps(js, indent=1) + "\n", encoding="utf-8", newline="\n")
        for e in js.get("data", {}).get("endpoints", []):
            if e.get("tag") == r["endpoint"] or e.get("provider_name") == r["provider_name"]:
                p = e.get("pricing", {})
                print(d, e.get("tag"), e.get("provider_name"), "prompt/M", float(p.get("prompt", 0)) * 1e6, "completion/M",
                      float(p.get("completion", 0)) * 1e6, "status", e.get("status"))


def routes():
    return {k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()}


def write_design(p, rows, bodies):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "id", "wave", "block", "menu", "order", "model", "cond", "base_hash", "row_digest", "prompt_sha256", "body_sha256"])
        for i, r in enumerate(rows):
            w.writerow([i + 1, r["id"], r["wave"], r["block"], r["menu"], r["order"], r["model"], r["cond"], r["base_hash"], X.digest(r),
                        X.digest(r["prompt"]), bodies[r["id"]]])


def write_bodies(p, rows):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=X.request_body(r)), ensure_ascii=False, sort_keys=True) + "\n")


def manifest1(b, first, exp_ok):
    fake = Q.synthetic(b)
    syn = Q.stage2(b, fake)
    est1, est2 = C.estimate(first), C.estimate(syn)
    return dict(tag=C.TAG, stage=1, experiment=C.EXP.name, handoff=C.HANDOFF.relative_to(C.REPO).as_posix(), handoff_sha256=lf_sha(C.HANDOFF),
                pin=C.PIN, pins_ok=pins_ok(), exposure_ok=exp_ok, digests=C.stage1_digests(b, first),
                synthetic_digests=dict(synthetic_stage2=X.digest(syn), synthetic_requests=Q.V.body_digest(syn)), expected=C.EXPECTED,
                seed=C.SEED, menus=list(C.MENUS), conditions=list(C.ARMS), n_rows=len(first), routes=routes(),
                settings=dict(temperature=0, max_tokens=X.MAX_TOKENS, reasoning=X.REASONING, allow_fallbacks=False, require_parameters=True,
                              system_message=None, seed=None, workers=C.WORKERS, prompt_bound_tokens=X.PROMPT_BOUND, quality_after_blocks=C.QUALITY_BLOCKS),
                rules=dict(key_gate=f">= {C.MIN_KEYS} valid keys per model and every model x menu cell non-empty",
                           primary="H1 = (S1 - T1) - (S0 - T0): supported if the 95% menu interval lies wholly above zero",
                           conditional="H2 = X1 - F1, tested only if H1 is supported", bootstrap="appendix interval(): 10,000 whole-menu draws, random.Random(10801)",
                           status_after_analysis=C.STATUS_DONE),
                cap_usd_108=str(C.CAP_USD), estimate=dict(stage1=est1, stage2_all_keys_valid=est2, total=round(est1["total"] + est2["total"], 4),
                                                         worst_case_total=round(est1["worst_case"] + est2["worst_case"], 4)),
                id_digest={r["id"]: X.digest(r) for r in first}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in first})


def freeze1():
    b = X.bank()
    Q.offline()
    assert pins_ok(), f"helpers differ from {C.PIN}"
    ex = json.loads((C.EXP / "exposure_check.json").read_text(encoding="utf-8"))
    first = C.stage1(b)
    man = manifest1(b, first, ex["ok"])
    assert man["digests"] == {k: C.EXPECTED[k] for k in man["digests"]} and man["synthetic_digests"] == {k: C.EXPECTED[k] for k in man["synthetic_digests"]}
    RN.write(C.EXP / "manifest_stage1.json", man)
    write_bodies(C.EXP / "bodies_stage1.jsonl", first)
    write_design(C.EXP / "design_stage1.csv", first, man["body_sha256"])
    fake = Q.synthetic(b)
    u = ("02", 1, "D")
    q = Q.prompts(b, "02", 1, *fake[u][:2])
    P = ["# Experiment 108 frozen prompts", "",
         "One user message per call, fresh conversation, no system message, no tools, no history, no examples, no seed. LF line breaks, no trailing",
         "newline. Stage 1 sends the Step 5 prompt (G). Stage 2 prompts are built by the appendix `prompts()` from each unit's own Stage 1 key;",
         "the examples below use the appendix's offline **synthetic** key for menu 02, order 01, DeepSeek "
         f"({' → '.join(fake[u])}), which is never sent. The live Stage 2 bodies are frozen in bodies_stage2.jsonl after Stage 1.", "",
         "## Stage 1: G", "", "```text", first[[r["id"] for r in first].index("e108|02|01|D|G")]["prompt"], "```", ""]
    for c in C.ARMS:
        P += [f"## Stage 2: {c}", "", "```text", q[c], "```", ""]
    (C.EXP / "prompts_frozen.md").write_text("\n".join(P), encoding="utf-8", newline="\n")
    rel = C.EXP.relative_to(C.REPO).as_posix()
    files = {f: lf_sha(C.REPO / f) for f in CODE}
    for f in STAGE1_FILES[:-1]:
        if (C.EXP / f).exists():
            files[f"{rel}/{f}"] = lf_sha(C.EXP / f)
    for p in sorted(C.EXP.glob("snapshot_*.json")):
        files[f"{rel}/{p.name}"] = lf_sha(p)
    RN.write(C.EXP / "inputs_sha256.json", files)
    print(json.dumps({k: man[k] for k in ("digests", "synthetic_digests", "pins_ok", "exposure_ok", "estimate", "cap_usd_108")}, indent=1))


def load1(exp):
    man = json.loads((Path(exp) / "manifest_stage1.json").read_text(encoding="utf-8"))
    return man, man["id_digest"], man["body_sha256"]


def known_ids(exp):
    ids = set(load1(exp)[1])
    p = Path(exp) / "manifest_stage2.json"
    if p.exists():
        ids |= set(json.loads(p.read_text(encoding="utf-8"))["id_digest"])
    return ids


def build2(exp, b):
    """Key and Stage 2 rows from a complete Stage 1 (refuses unresolved jobs and a failed gate)."""
    first = C.stage1(b)
    calls = {r["id"]: r for r in RN.jl(Path(exp) / "raw" / "calls.jsonl")}
    targets, key_rows, unresolved = C.keys_from(b, first, calls)
    if unresolved:
        raise RuntimeError(f"Stage 1 incomplete: {len(unresolved)} unresolved jobs (technical omissions are never misses)")
    ok, per = C.gate(b, targets)
    if not ok:
        raise RuntimeError(f"key gate failed: {per}")
    rows2 = Q.stage2(b, targets)
    return targets, key_rows, rows2


def manifest2(b, targets, key_rows, rows2, man1):
    est = C.estimate(rows2)
    return dict(tag=C.TAG, stage=2, stage1_manifest_sha256=X.digest(man1), key_sha256=X.digest(key_rows), n_keys=len(targets),
                keys_per_model={d: sum(1 for u in targets if u[2] == d) for d in C.MODELS},
                dropped=[r["g_id"] for r in key_rows if r["status"] != "ok"], digests=dict(stage2=X.digest(rows2), stage2_requests=Q.V.body_digest(rows2)),
                n_rows=len(rows2), estimate=est, id_digest={r["id"]: X.digest(r) for r in rows2},
                body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows2})


def freeze2(exp=None, b=None):
    exp = Path(exp or C.EXP)
    b = b or X.bank()
    man1 = load1(exp)[0]
    targets, key_rows, rows2 = build2(exp, b)
    Q.preflight(b, C.stage1(b), rows2, targets)
    man = manifest2(b, targets, key_rows, rows2, man1)
    RN.write(exp / "manifest_stage2.json", man)
    write_bodies(exp / "bodies_stage2.jsonl", rows2)
    write_design(exp / "design_stage2.csv", rows2, man["body_sha256"])
    with open(exp / "scoring_key.csv", "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(key_rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(key_rows)
    if exp == C.EXP:
        files = json.loads((exp / "inputs_sha256.json").read_text(encoding="utf-8"))
        rel = exp.relative_to(C.REPO).as_posix()
        for f in STAGE2_FILES:
            files[f"{rel}/{f}"] = lf_sha(exp / f)
        RN.write(exp / "inputs_sha256.json", files)
    return man


def load2(exp, b):
    """Frozen Stage 2: manifest present, key still equal to the raw replies, schedule and bodies equal to the manifest."""
    p = Path(exp) / "manifest_stage2.json"
    if not p.exists():
        raise RuntimeError("Stage 2 is not frozen (no manifest_stage2.json)")
    man = json.loads(p.read_text(encoding="utf-8"))
    targets, key_rows, rows2 = build2(exp, b)
    if X.digest(key_rows) != man["key_sha256"] or X.digest(rows2) != man["digests"]["stage2"] or {r["id"]: X.digest(r) for r in rows2} != man["id_digest"]:
        raise RuntimeError("Stage 2 schedule differs from the frozen manifest")
    if man["stage1_manifest_sha256"] != X.digest(load1(exp)[0]):
        raise RuntimeError("Stage 2 manifest belongs to another Stage 1 manifest")
    return man, targets, rows2


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(C.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=C.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def validate1():
    b = X.bank()
    man, ap, bo = load1(C.EXP)
    first = C.stage1(b)
    ok = (C.stage1_digests(b, first) == man["digests"] and {r["id"]: X.digest(r) for r in first} == ap and man["tag"] == C.TAG and pins_ok()
          and {r["id"]: X.body_sha(X.request_body(r)) for r in first} == bo)
    print("validate1:", "ok" if ok else "MISMATCH")
    return ok


def need_key():
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise SystemExit("refusing: OPENROUTER_API_KEY is not set")


def clear_arg():
    return next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--clear-halt=")), None)


def run1():
    need_key()
    if not validate1():
        raise SystemExit("refusing: Stage 1 does not match the frozen manifest")
    man, ap, bo = load1(C.EXP)
    if not man["exposure_ok"]:
        raise SystemExit("refusing: exposure audit failed")
    missing = [f for f in STAGE1_FILES if not committed_at_head(C.EXP / f)] + [f for f in CODE if not committed_at_head(C.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    b = X.bank()
    ev, _ = RN.run(C.EXP, C.stage1(b), ap, bo, man["cap_usd_108"], man["tag"], 1, known_ids(C.EXP), log=lambda s: print(s, flush=True), b=b,
                   clear_halt=clear_arg())
    print(json.dumps(ev, indent=1)[:2000])


def run2():
    need_key()
    b = X.bank()
    man2, targets, rows2 = load2(C.EXP, b)
    man1 = load1(C.EXP)[0]
    missing = [f for f in STAGE1_FILES + STAGE2_FILES if not committed_at_head(C.EXP / f)] + [f for f in CODE if not committed_at_head(C.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    ev, _ = RN.run(C.EXP, rows2, man2["id_digest"], man2["body_sha256"], man1["cap_usd_108"], man1["tag"], 2, known_ids(C.EXP), targets=targets,
                   log=lambda s: print(s, flush=True), b=b, clear_halt=clear_arg())
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    s.pop("_md", None)
    print(json.dumps({k: s.get(k) for k in ("status", "decision", "calls_stage1", "calls_stage2", "missing", "checks_passed", "checks_total",
                                            "cost_billed", "cost_committed", "keys_per_model", "noncompliant_stage2")}, indent=1, default=str))


# ---------------- dry run ----------------
def oracle_map(rows, targets):
    out = {(r["model"], r["prompt"]): (r, targets[r["menu"], r["order"], r["model"]]) for r in rows}
    assert len(out) == len(rows)
    return out


def dryrun():
    b = X.bank()
    man1, ap1, bo1 = load1(C.EXP)
    cap, tag = man1["cap_usd_108"], man1["tag"]
    first = C.stage1(b)
    quiet = dict(sleep=lambda s: None, log=lambda s: None, b=b)
    out = []

    def fresh(tmp, name):
        d = tmp / name
        d.mkdir()
        shutil.copy(C.EXP / "manifest_stage1.json", d / "manifest_stage1.json")
        return d

    def s1(d, transport, **kw):
        return RN.run(d, first, ap1, bo1, kw.pop("cap", cap), tag, 1, known_ids(d), transport=transport, **quiet, **kw)

    def s2(d, transport, **kw):
        man2, targets, rows2 = load2(d, b)
        return RN.run(d, rows2, man2["id_digest"], man2["body_sha256"], kw.pop("cap", cap), tag, 2, known_ids(d), targets=targets, transport=transport,
                      **quiet, **kw)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        d = fresh(tmp, "main")
        try:
            s1(d, Fake("interrupt", n=300))
        except KeyboardInterrupt:
            out.append(f"stage 1 interrupted after {len(RN.jl(d / 'raw' / 'calls.jsonl'))} completed calls")
        try:
            freeze2(d, b)
            out.append("FAILED: Stage 2 froze from a partial Stage 1")
        except RuntimeError as e:
            out.append(f"partial Stage 1 refused at freeze2: {str(e)[:80]}")
        try:
            s2(d, Fake())
            out.append("FAILED: unfrozen Stage 2 ran")
        except RuntimeError as e:
            out.append(f"unfrozen Stage 2 refused: {str(e)[:70]}")
        ev, _ = s1(d, Fake())
        ids = [r["id"] for r in RN.jl(d / "raw" / "calls.jsonl")]
        out.append(f"stage 1 resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}, duplicate IDs {len(ids) - len(set(ids))}")
        f = Fake()
        ev, _ = s1(d, f)
        out.append(f"stage 1 complete resume: {ev['stage']}, outgoing requests {f.calls}")
        man2 = freeze2(d, b)
        out.append(f"freeze2 on fake keys: {man2['n_keys']} keys (fewer than 660: {660 - man2['n_keys']} dropped), {man2['n_rows']} Stage 2 jobs, per model {man2['keys_per_model']}")
        try:
            s2(d, Fake("interrupt", n=900))
        except KeyboardInterrupt:
            out.append(f"stage 2 interrupted; {len(RN.jl(d / 'raw' / 'calls.jsonl'))} records in the shared log")
        ev, _ = s2(d, Fake())
        out.append(f"stage 2 resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        f = Fake()
        ev, _ = s2(d, f)
        out.append(f"stage 2 complete resume: {ev['stage']}, outgoing requests {f.calls}")
        s = A.main(d, b)
        out.append(f"analysis on fake data: {s['status']}, checks {s['checks_passed']}/{s['checks_total']}, H1 {A.pp(s['contrasts']['H1']['est'])} pp, decision {s['decision']}")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks on fake data: {failed}")
        # synthetic oracle data through the full pipeline, reusing the fake Stage 1 keys
        targets = load2(d, b)[1]
        rows2 = load2(d, b)[2]
        for mode in ("allhit", "allmiss", "first", "h1"):
            e = fresh(tmp, f"oracle_{mode}")
            (e / "raw").mkdir()
            s1ids = set(ap1)
            for name in ("calls.jsonl", "ledger.jsonl"):  # the Stage 1 records and their ledger entries
                with open(e / "raw" / name, "w", encoding="utf-8", newline="\n") as fo:
                    for r in RN.jl(d / "raw" / name):
                        if r["id"] in s1ids:
                            fo.write(json.dumps(r, ensure_ascii=False) + "\n")
            shutil.copy(d / "manifest_stage2.json", e / "manifest_stage2.json")
            ev, _ = s2(e, Fake(mode, oracle=oracle_map(rows2, targets)))
            s = A.main(e, b, write_out=False)
            acc = {c: s["accuracy"][c]["est"] for c in C.ARMS}
            con = s["contrasts"]
            ref = {r["cond"]: r for r in s["position_reference"]}
            if mode == "allhit":
                ok = all(abs(v - 1) < 1e-12 for v in acc.values()) and all(abs(con[n]["est"]) < 1e-12 for n in A.CONTRASTS)
            elif mode == "allmiss":
                ok = all(abs(v) < 1e-12 for v in acc.values()) and s["noncompliant_stage2"] == 0
            elif mode == "first":
                ok = all(ref[c]["hits"] == ref[c]["first_child_hits"] for c in C.ARMS)
            else:
                ok = abs(con["H1"]["est"] - 1) < 1e-12 and abs(con["H2"]["est"] - 1) < 1e-12 and s["decision"] == dict(H1="supported", H2="supported") \
                    and abs(con["gap0"]["est"]) < 1e-12
            ok = ok and s["checks_passed"] == s["checks_total"]
            out.append(f"synthetic {mode}: {'ok' if ok else 'FAILED'}; T1 {A.pc(acc['T1'])}, S1 {A.pc(acc['S1'])}, H1 {A.pp(con['H1']['est'])} pp, "
                       f"checks {s['checks_passed']}/{s['checks_total']}")
        # invalid G and an empty model x menu cell
        e = fresh(tmp, "badG")
        bad = {r["prompt"] for r in first if r["menu"] == "02"}
        s1(e, BadG(bad))
        try:
            freeze2(e, b)
            out.append("FAILED: gate accepted an empty model x menu cell")
        except RuntimeError as err:
            out.append(f"invalid G on DeepSeek menu 02: freeze2 refused: {str(err)[:90]}")
        # quality pause in Stage 2 with fewer than 660 keys
        e = fresh(tmp, "prose2")
        shutil.copy(d / "manifest_stage2.json", e / "manifest_stage2.json")
        (e / "raw").mkdir()
        with open(e / "raw" / "calls.jsonl", "w", encoding="utf-8", newline="\n") as fo:
            for r in RN.jl(d / "raw" / "calls.jsonl"):
                if r["id"] in set(ap1):
                    fo.write(json.dumps(r, ensure_ascii=False) + "\n")
        ev, _ = s2(e, Fake("prose"))
        out.append(f"stage 2 quality pause (every reply prose, {man2['n_keys']} keys): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
        try:
            s2(e, Fake())
            out.append("FAILED: resume bypassed the halt")
        except RuntimeError as err:
            out.append(f"resume after the pause refused: {str(err)[:80]}")
        # stops
        for mode in ("route", "reject", "reasoning", "replay", "noprov"):
            e = fresh(tmp, mode)
            ev, _ = s1(e, Fake(mode, n=5))
            out.append(f"{mode}: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
        e = fresh(tmp, "fail")
        ev, _ = s1(e, Fake("fail"))
        out.append(f"technical omission (HTTP 500 x5): {ev['stage']} {ev['completed']}/{ev['of']}, failures {len(RN.jl(e / 'raw' / 'failures.jsonl'))}")
        e = fresh(tmp, "flaky")
        ev, st = s1(e, Fake("flaky"))
        out.append(f"intermittent transport errors: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}, retried jobs "
                   f"{sum(1 for r in RN.jl(e / 'raw' / 'calls.jsonl') if r['retries'])}, failures {len(RN.jl(e / 'raw' / 'failures.jsonl'))}")
        e = fresh(tmp, "nocost")
        ev, st = s1(e, Fake("nocost"))
        led = RN.jl(e / "raw" / "ledger.jsonl")
        out.append(f"unknown bills: {ev['stage']}; {sum(1 for x in led if x.get('provisional'))} held at worst case, provisional ${sum(X.dec(x.get('provisional')) for x in led):.4f}, committed {ev['committed'][:8]}")
        e = fresh(tmp, "cap")
        ev, _ = s1(e, Fake(), cap="0.05")
        out.append(f"cap $0.05: {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:90]}")
        try:
            s1(e, Fake(), cap="0.05")
            out.append("FAILED: resume bypassed the cap halt")
        except RuntimeError as err:
            out.append(f"resume after the cap stop refused: {str(err)[:60]}")
        f = Fake()
        ev, _ = s1(e, f, cap="0.05", clear_halt="dry run: explicit clearance test")
        out.append(f"explicit clearance with the same cap: {ev['stage']} after {ev['completed']}, sent {f.calls}")
        # refusals before any request
        r0 = first[0]
        bad = [("wrong protocol", first, "SPAR_EXP108_WORD_PATHS_CONFIRM_v1"), ("changed prompt", [dict(r0, prompt=r0["prompt"] + " ")] + first[1:], tag),
               ("missing job", first[1:], tag), ("duplicated ID", first + [first[0]], tag),
               ("unknown ID", [dict(r0, id=r0["id"].replace("e108", "e109"))] + first[1:], tag), ("Stage A job", [R.schedule(b, "A")[0]] + first[1:], tag)]
        for name, rs, tg in bad:
            e = fresh(tmp, re.sub(r"\W+", "_", name))
            f = Fake()
            try:
                RN.run(e, rs, ap1, bo1, cap, tg, 1, known_ids(e), transport=f, **quiet)
                out.append(f"guard FAILED to refuse {name}")
            except ValueError as err:
                out.append(f"refused {name} before any request ({f.calls} sent): {str(err)[:60]}")
        e = fresh(tmp, "foreign")
        (e / "raw").mkdir()
        (e / "raw" / "calls.jsonl").write_text(json.dumps(dict(id="e108|02|01|D|T1", body_sha256="x")) + "\n", encoding="utf-8")
        f = Fake()
        try:
            s1(e, f)
            out.append("FAILED: accepted records from another manifest")
        except RuntimeError as err:
            out.append(f"refused mixed manifests ({f.calls} sent): {str(err)[:70]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    dict(exposure=exposure, snapshot=snapshot, freeze1=freeze1, dryrun=dryrun, validate1=validate1, run1=run1, freeze2=freeze2, run2=run2,
         analyse=analyse)[sys.argv[1]]()

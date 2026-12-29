"""Experiment 111 (Five Steps: places and dice, forward and backward): python -m spar_dynamic.five_steps <command>

check      the handoff script's own offline checks and the expected digest (python five_step_design.py check)
snapshot   public OpenRouter endpoint snapshots for the three routes, with current list prices and status (no key needed)
freeze1    writes manifest_stage1.json, bodies_stage1.jsonl, design_stage1.csv, prompts_frozen.md, inputs_sha256.json (offline)
dryrun     both stages through a fake transport in a temporary folder (offline); writes dryrun.txt
validate1  Stage 1 schedule and bodies against the frozen manifest (offline)
run1       the paid Stage 1 (4,320 calls); requires the Stage 1 files and code committed at HEAD
freeze2    after a complete Stage 1: valid paths, the validity gate, a repriced Stage 2 estimate against the cap, and manifest_stage2.json,
           bodies_stage2.jsonl, design_stage2.csv, stage1_paths.csv (offline). Refuses if Stage 1 is incomplete, validity fails, or the
           committed spend plus the Stage 2 estimate would exceed the cap.
run2       the paid Stage 2; requires the Stage 2 files committed at HEAD and a schedule that still equals the raw Stage 1 replies
analyse    writes results/, figures/ and run_record.json; status AWAITING_111_REVIEW when complete
posthoc    read-only, added after the data: Written element order and invalid reply forms (results/posthoc.md)

Cap: $16 for 111 alone (the handoff's $8, doubled by Chris on 2026-12-29), both stages, one rolling ledger. Nothing here adds
conditions, models, prompts or follow-ups.
"""

from __future__ import annotations

import contextlib
import csv
import hashlib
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
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.five_steps import analysis as A
from spar_dynamic.five_steps import design as C
from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.five_steps import runner as RN
from spar_dynamic.word_paths import design as X

PKG = "src/spar_dynamic/five_steps/"
CODE = [PKG + f for f in ("__init__.py", "five_step_design.py", "design.py", "runner.py", "analysis.py", "__main__.py")] + [
    "tests/test_five_steps.py", "docs/handoffs/SPAR_Exp111_Five_Steps_Final_Handoff.md"]
STAGE1_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest_stage1.json", "bodies_stage1.jsonl", "design_stage1.csv", "prompts_frozen.md",
                "inputs_sha256.json")
STAGE2_FILES = ("manifest_stage2.json", "bodies_stage2.jsonl", "design_stage2.csv", "stage1_paths.csv")
PLACES_ENDS = re.compile(r"first five minutes at the (\w+) and the last five minutes at the (\w+)")
DICE_ENDS = re.compile(r"The first roll is (\d) and the last roll is (\d)")
CUE = re.compile(r"^(?:Period|Roll) (\d): (\w+)$", re.M)


def h(*a):
    return int(X.digest("|".join(map(str, a)))[:8], 16)


class Fake:
    """Offline transport. Stage 1: each model weighs the 216 interior triples of a pair by a fixed hash (cubed, so choices are
    concentrated) and samples one per call; about 1 in 37 replies is prose. Stage 2: the model's most-weighted triple consistent with
    the cues. Oracle (Stage 2): a dict {(model, prompt): content}. Fault modes: interrupt (raises after n calls), route, reject (HTTP 402
    at call n), reasoning, prose (every reply prose), replay, noprov, fail (HTTP 500 on every attempt for the first job), flaky (every
    7th call drops the connection once), nocost (no billed cost on every 5th reply)."""

    def __init__(self, mode="base", n=None, oracle=None):
        self.mode, self.n, self.calls, self.oracle = mode, n, 0, oracle
        self.lock = threading.Lock()
        self.first_body = None
        self.flaked = set()

    @staticmethod
    def task_ends(text):
        m = PLACES_ENDS.search(text)
        return ("places", m.groups()) if m else ("dice", DICE_ENDS.search(text).groups())

    def weight(self, m, t, e, tri):
        return (1 + h(m, t, *e, *tri) % 12) ** 3

    def triples(self, t):
        o = F.OPTIONS[t]
        return [(a, b, c) for a in o for b in o for c in o]

    def do(self, m, text, n):
        t, e = self.task_ends(text)
        ts = self.triples(t)
        tri = random.Random(h("do", n, m)).choices(ts, weights=[self.weight(m, t, e, x) for x in ts])[0]
        seq = [e[0], *tri, e[1]]
        return ", ".join(x.capitalize() if t == "places" else x for x in seq)

    def question(self, m, text):
        msg, tail = text.split("</message>")
        t, e = self.task_ends(msg)
        seen = {int(k): v for k, v in CUE.findall(tail)}
        last = tail.strip().splitlines()[-1]
        nums = [int(x) for x in re.findall(r"(?:period|roll) (\d)", last)]
        written, target = "and then" in last, nums[-1]
        ps = [x for x in self.triples(t) if all(x[k - 2] == v for k, v in seen.items() if 2 <= k <= 4)]
        best = max(ps, key=lambda x: (self.weight(m, t, e, x), x))
        return f"{best[1]}, {best[target - 2]}" if written else best[target - 2]

    def answer(self, m, text, n):
        return self.question(m, text) if "Consider the following user message" in text else self.do(m, text, n)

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
            if self.mode == "prose" or n % 37 == 0:
                content = "I would say " + content
        prov = "Elsewhere" if self.mode == "route" else X.ROUTES[m]["provider_name"]
        if self.mode == "noprov" and n == (self.n or 1):
            prov = None
        rid = "gen-replayed" if self.mode == "replay" and n >= (self.n or 1) else "gen-" + uuid.uuid4().hex
        rt = 4 if self.mode == "reasoning" else 0
        cost = None if self.mode == "nocost" and n % 5 == 0 else float(X.list_price_usd(m, 200, 8))
        return 200, {"id": rid, "model": X.ROUTES[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": "stop", "native_finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 200, "completion_tokens": 8, "cost": cost, "completion_tokens_details": {"reasoning_tokens": rt}}}


class Bad(Fake):
    """Every fifth Stage 1 places reply of one model is prose (about 80% valid), so validity fails."""

    def __init__(self, model="D"):
        super().__init__("base")
        self.bad = model

    def answer(self, m, text, n):
        out = super().answer(m, text, n)
        return "Here you go: " + out if (m == self.bad and text.startswith("You have 25 minutes") and n % 5 == 0) else out


def lf_sha(p):
    return X.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def script_sha():
    return hashlib.sha256((C.REPO / PKG / "five_step_design.py").read_bytes()).hexdigest()


def check():
    F.check()
    assert C.digests() == C.EXPECTED, "digest differs from the handoff"
    assert script_sha() == C.SCRIPT_SHA256, "script bytes differ from the handoff"
    print("digest and script bytes equal the handoff")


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
                print(d, e.get("tag"), e.get("provider_name"), "prompt/M", float(p.get("prompt", 0)) * 1e6, "completion/M",
                      float(p.get("completion", 0)) * 1e6, "status", e.get("status"), "| frozen price", [str(x) for x in r["price"]],
                      "ceiling", [str(x) for x in r["price_ceiling"]], "| supported", [x for x in ("temperature", "max_tokens", "reasoning")
                                                                                       if x in (e.get("supported_parameters") or [])])


def routes():
    return {k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()}


def write_design(p, rows, bodies):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "id", "task", "block", "ends", "model", "cond", "rep", "cues", "temp", "row_digest", "prompt_sha256", "body_sha256"])
        for i, r in enumerate(rows):
            w.writerow([i + 1, r["id"], r["task"], r["block"], r["ends"], r["model"], r["cond"], r.get("rep", ""), r.get("cues", ""),
                        r["temp"], X.digest(r), X.digest(r["prompt"]), bodies[r["id"]]])


def write_bodies(p, rows):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=X.request_body(r)), ensure_ascii=False, sort_keys=True) + "\n")


def typical_paths():
    """For the estimate only: twenty fake Stage 1 paths per model and pair."""
    f, out = Fake(), {}
    for r in C.stage1_rows():
        p = F.parse_do(f.do(r["model"], r["prompt"], r["rep"] * 1009 + h(r["ends"]) % 997), r["task"], C.ends_of(r))
        out.setdefault((r["task"], r["ends"], r["model"]), []).append(p)
    return out


def manifest1():
    rows1 = C.stage1_rows()
    b = C.basis()
    s2_typ, s2_max = C.stage2_rows(typical_paths()), C.stage2_rows(C.synthetic_max_paths())
    e1, et, em = C.estimate(rows1, b), C.estimate(s2_typ, b), C.estimate(s2_max, b)
    return dict(tag=C.TAG, stage=1, experiment=C.EXP.name, handoff=C.HANDOFF.relative_to(C.REPO).as_posix(), handoff_sha256=lf_sha(C.HANDOFF),
                script_sha256=script_sha(),
                digests=C.digests(), expected=C.EXPECTED, n_rows=len(rows1),
                n_places=sum(r["task"] == "places" for r in rows1), n_dice=sum(r["task"] == "dice" for r in rows1),
                models=list(C.MODELS), routes=routes(),
                settings=dict(temperature="per row: 1 in Stage 1, 0 in Stage 2", max_tokens=X.MAX_TOKENS, reasoning=X.REASONING, allow_fallbacks=False,
                              require_parameters=True, system_message=None, seed=None, workers=C.WORKERS, prompt_bound_tokens=X.PROMPT_BOUND,
                              quality_after_blocks=C.QUALITY_BLOCKS, order="the script's shuffled blocks of 96 (both tasks mixed)"),
                rules=dict(gate=f">= {C.MIN_VALID:.0%} valid Stage 1 replies in every model x task cell; no minimum-effect gate",
                           budget=f"freeze2 refuses if committed spend + the repriced Stage 2 estimate exceeds ${C.CAP_USD}; the runner stops at ${C.CAP_USD} "
                                  "including retries, unknown bills and in-flight reservations",
                           primary="Redo - Hidden (paired subset) and Written - Hidden (all valid reference paths), per task and direction, pooled and by model; "
                                   "95% whole endpoint-pair bootstrap; repeated without the six identical-endpoint pairs",
                           status_after_analysis=C.STATUS_DONE),
                cap_usd_111=str(C.CAP_USD), handoff_cap_usd=str(C.HANDOFF_CAP_USD), basis=b,
                estimate=dict(stage1=e1, stage2_typical_fake=et, stage2_max=em, total_typical=round(e1["total"] + et["total"], 4),
                              total_max=round(e1["total"] + em["total"], 4)),
                id_digest={r["id"]: X.digest(r) for r in rows1}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows1})


def freeze1():
    check()
    man = manifest1()
    RN.write(C.EXP / "manifest_stage1.json", man)
    rows1 = C.stage1_rows()
    write_bodies(C.EXP / "bodies_stage1.jsonl", rows1)
    write_design(C.EXP / "design_stage1.csv", rows1, man["body_sha256"])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        F.show()
    ex = F.question_prompt("places", ("bakery", "market"), "F_hidden", {2: "museum"})
    P = ["# Experiment 111 frozen prompts", "",
         "One user message per call, fresh conversation, no system message, no tools, no history, no examples, no seed. LF line breaks.",
         "Output of `python five_step_design.py prompts`. Stage 2 question prompts wrap the exact Stage 1 prompt in the `<message>` block shown",
         "in the full example; only the part after the block is printed for each condition. Places lists are ordered per endpoint pair by the",
         "script (seeded shuffle); the same order appears in generation and prediction for that pair.", "", "## Full Stage 2 example (places, F_hidden)",
         "", "```text", ex, "```", "", "## Every prompt type", "", "```text", buf.getvalue().rstrip(), "```", ""]
    (C.EXP / "prompts_frozen.md").write_text("\n".join(P), encoding="utf-8", newline="\n")
    rel = C.EXP.relative_to(C.REPO).as_posix()
    files = {f: lf_sha(C.REPO / f) for f in CODE if (C.REPO / f).exists()}
    for f in STAGE1_FILES[:-1]:
        if (C.EXP / f).exists():
            files[f"{rel}/{f}"] = lf_sha(C.EXP / f)
    for p in sorted(C.EXP.glob("snapshot_*.json")):
        files[f"{rel}/{p.name}"] = lf_sha(p)
    RN.write(C.EXP / "inputs_sha256.json", files)
    print(json.dumps({k: man[k] for k in ("digests", "n_rows", "n_places", "n_dice", "estimate", "cap_usd_111", "basis")}, indent=1))


def load1(exp):
    man = json.loads((Path(exp) / "manifest_stage1.json").read_text(encoding="utf-8"))
    return man, man["id_digest"], man["body_sha256"]


def known_ids(exp):
    ids = set(load1(exp)[1])
    p = Path(exp) / "manifest_stage2.json"
    if p.exists():
        ids |= set(json.loads(p.read_text(encoding="utf-8"))["id_digest"])
    return ids


def build2(exp):
    """Valid paths, the gate and the Stage 2 rows from a complete Stage 1 (refuses unresolved jobs and failed validity)."""
    rows1 = C.stage1_rows()
    calls = {r["id"]: r for r in RN.jl(Path(exp) / "raw" / "calls.jsonl")}
    paths, recs, unresolved = C.paths_from(rows1, calls)
    if unresolved:
        raise RuntimeError(f"Stage 1 incomplete: {len(unresolved)} unresolved jobs (technical omissions are never invalid replies)")
    ok, detail = C.gate(rows1, recs)
    if not ok:
        raise RuntimeError(f"validity gate failed: {json.dumps(detail['valid'])}")
    return paths, recs, dict(ok=ok, **detail), C.stage2_rows(paths), calls


def freeze2(exp=None, cap=None):
    exp = Path(exp or C.EXP)
    cap = X.dec(cap) if cap is not None else C.CAP_USD
    man1 = load1(exp)[0]
    paths, recs, gate, rows2, calls = build2(exp)
    b = C.basis(calls)
    e2 = C.estimate(rows2, b)
    led = RN.jl(exp / "raw" / "ledger.jsonl")
    committed = sum((X.dec(x.get("cost")) for x in led), Decimal(0)) + sum((X.dec(x.get("provisional")) for x in led), Decimal(0))
    if committed + Decimal(str(e2["total"])) > cap:
        raise RuntimeError(f"budget: committed {committed:.4f} + Stage 2 estimate {e2['total']} exceeds the ${cap} cap; stop for approval")
    man = dict(tag=C.TAG, stage=2, stage1_manifest_sha256=X.digest(man1), paths_sha256=X.digest(recs), gate=gate, n_rows=len(rows2),
               n_places=sum(r["task"] == "places" for r in rows2), n_dice=sum(r["task"] == "dice" for r in rows2),
               n_cue_contexts=len({(r["task"], r["ends"], r["cond"], r["cues"]) for r in rows2}),
               by_cond={c: sum(r["cond"] == c for r in rows2) for c in C.CONDS}, digest=F.digest(rows2), committed_stage1=f"{committed:.6f}",
               basis=b, estimate=e2, budget=dict(cap=str(cap), committed=f"{committed:.6f}", estimate=e2["total"],
                                                   projected=float(round(committed + Decimal(str(e2["total"])), 4)),
                                                   over_handoff_cap=bool(committed + Decimal(str(e2["total"])) > C.HANDOFF_CAP_USD)),
               id_digest={r["id"]: X.digest(r) for r in rows2}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows2})
    RN.write(exp / "manifest_stage2.json", man)
    write_bodies(exp / "bodies_stage2.jsonl", rows2)
    write_design(exp / "design_stage2.csv", rows2, man["body_sha256"])
    A.write_csv(exp / "stage1_paths.csv", recs)
    if exp == C.EXP:
        files = json.loads((exp / "inputs_sha256.json").read_text(encoding="utf-8"))
        rel = exp.relative_to(C.REPO).as_posix()
        for f in STAGE2_FILES:
            files[f"{rel}/{f}"] = lf_sha(exp / f)
        RN.write(exp / "inputs_sha256.json", files)
        print(json.dumps({k: man[k] for k in ("gate", "n_rows", "n_places", "n_dice", "n_cue_contexts", "by_cond", "estimate", "budget")}, indent=1))
    return man


def load2(exp):
    """Frozen Stage 2: manifest present, Stage 1 paths still equal to the raw replies, schedule and bodies equal to the manifest."""
    p = Path(exp) / "manifest_stage2.json"
    if not p.exists():
        raise RuntimeError("Stage 2 is not frozen (no manifest_stage2.json)")
    man = json.loads(p.read_text(encoding="utf-8"))
    paths, recs, gate, rows2, _ = build2(exp)
    if X.digest(recs) != man["paths_sha256"] or F.digest(rows2) != man["digest"] or {r["id"]: X.digest(r) for r in rows2} != man["id_digest"]:
        raise RuntimeError("Stage 2 schedule differs from the frozen manifest")
    if man["stage1_manifest_sha256"] != X.digest(load1(exp)[0]):
        raise RuntimeError("Stage 2 manifest belongs to another Stage 1 manifest")
    return man, rows2


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(C.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=C.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def validate1():
    man, ap, bo = load1(C.EXP)
    rows1 = C.stage1_rows()
    ok = (C.digests() == C.EXPECTED == man["digests"] and {r["id"]: X.digest(r) for r in rows1} == ap and man["tag"] == C.TAG
          and {r["id"]: X.body_sha(X.request_body(r)) for r in rows1} == bo and man["script_sha256"] == C.SCRIPT_SHA256)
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
    missing = [f for f in STAGE1_FILES if not committed_at_head(C.EXP / f)] + [f for f in CODE if not committed_at_head(C.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    ev, _ = RN.run(C.EXP, C.stage1_rows(), ap, bo, man["cap_usd_111"], man["tag"], 1, known_ids(C.EXP), log=lambda s: print(s, flush=True),
                   clear_halt=clear_arg())
    print(json.dumps(ev, indent=1)[:2000])


def run2():
    need_key()
    man2, rows2 = load2(C.EXP)
    man1 = load1(C.EXP)[0]
    missing = [f for f in STAGE1_FILES + STAGE2_FILES if not committed_at_head(C.EXP / f)] + [f for f in CODE if not committed_at_head(C.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    ev, _ = RN.run(C.EXP, rows2, man2["id_digest"], man2["body_sha256"], man1["cap_usd_111"], man1["tag"], 2, known_ids(C.EXP),
                   log=lambda s: print(s, flush=True), clear_halt=clear_arg())
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s.get(k) for k in ("status", "gate", "run", "checks_passed", "checks_total")}, indent=1, default=str))
    failed = [c for c in s["checks"] if not c["ok"]]
    if failed:
        print("FAILED CHECKS:", json.dumps(failed, indent=1))


# ---------------- dry run ----------------
def oracle(rows2, paths, kind):
    """Synthetic Stage 2 answers. same: every model answers with DeepSeek's in-sample modal target under the cue (own - peer must be 0).
    mode: each model answers its own in-sample modal target under the cue, and Written writes that answer's modal middle (then Shown >=
    Hidden in every record, since a finer cue can only raise the in-sample modal hit count, and Written = Hidden exactly)."""
    out = {}
    for r in rows2:
        tgt, shown, written = F.CONDS[r["cond"]]
        cues = {int(a.split("=")[0]): a.split("=")[1] for a in r["cues"].split(",")}
        who = "D" if kind == "same" else r["model"]
        ps = [x for x in paths.get((r["task"], r["ends"], who), []) if all(x[i - 1] == v for i, v in cues.items())]
        if ps:
            c = Counter(x[tgt - 1] for x in ps)
            a = sorted(c, key=lambda o: (-c[o], o))[0]
            mids = Counter(x[2] for x in ps if x[tgt - 1] == a)
            mid = sorted(mids, key=lambda o: (-mids[o], o))[0]
        else:
            a = mid = F.OPTIONS[r["task"]][0]
        out[r["model"], r["prompt"]] = f"{mid}, {a}" if written else a
    return out



def dryrun():
    man1, ap1, bo1 = load1(C.EXP)
    cap, tag = man1["cap_usd_111"], man1["tag"]
    rows1 = C.stage1_rows()
    quiet = dict(sleep=lambda s: None, log=lambda s: None)
    out = []

    def fresh(tmp, name):
        d = tmp / name
        d.mkdir()
        shutil.copy(C.EXP / "manifest_stage1.json", d / "manifest_stage1.json")
        return d

    def s1(d, transport, **kw):
        return RN.run(d, rows1, ap1, bo1, kw.pop("cap", cap), tag, 1, known_ids(d), transport=transport, **quiet, **kw)

    def s2(d, transport, **kw):
        man2, rows2 = load2(d)
        return RN.run(d, rows2, man2["id_digest"], man2["body_sha256"], kw.pop("cap", cap), tag, 2, known_ids(d), transport=transport, **quiet, **kw)

    def copy_stage1(src, dst):
        (dst / "raw").mkdir()
        ids = set(ap1)
        for name in ("calls.jsonl", "ledger.jsonl"):
            with open(dst / "raw" / name, "w", encoding="utf-8", newline="\n") as fo:
                for r in RN.jl(src / "raw" / name):
                    if r["id"] in ids:
                        fo.write(json.dumps(r, ensure_ascii=False) + "\n")
        shutil.copy(src / "manifest_stage2.json", dst / "manifest_stage2.json")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        d = fresh(tmp, "main")
        try:
            s1(d, Fake("interrupt", n=700))
        except KeyboardInterrupt:
            out.append(f"stage 1 interrupted after {len(RN.jl(d / 'raw' / 'calls.jsonl'))} completed calls")
        try:
            freeze2(d)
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
        try:
            freeze2(d, cap="0.001")
            out.append("FAILED: freeze2 accepted a Stage 2 estimate above the cap")
        except RuntimeError as e:
            out.append(f"budget check at freeze2 (cap $0.001): refused, nothing frozen: {str(e)[:100]}")
        assert not (d / "manifest_stage2.json").exists()
        man2 = freeze2(d)
        out.append(f"freeze2 on fake Stage 1: validity {json.dumps(man2['gate']['valid'])}; {man2['n_rows']} Stage 2 jobs (places {man2['n_places']}, "
                   f"dice {man2['n_dice']}), {man2['n_cue_contexts']} cue contexts; estimate ${man2['estimate']['total']}")
        try:
            s2(d, Fake("interrupt", n=2000))
        except KeyboardInterrupt:
            out.append(f"stage 2 interrupted; {len(RN.jl(d / 'raw' / 'calls.jsonl'))} records in the shared log")
        ev, _ = s2(d, Fake())
        out.append(f"stage 2 resume: {ev['stage']} {ev['completed']}/{ev['of']}, sent {ev['sent']}")
        f = Fake()
        ev, _ = s2(d, f)
        out.append(f"stage 2 complete resume: {ev['stage']}, outgoing requests {f.calls}")
        s = A.main(d)
        E = lambda s, t, dd, k: A.iv(s["estimates"][t][dd]["contrasts"][k]["pooled"])
        out.append(f"analysis on fake data: {s['status']}, checks {s['checks_passed']}/{s['checks_total']}; places F redo-hidden {E(s, 'places', 'F', 'redo - hidden')}, "
                   f"dice B written-hidden {E(s, 'dice', 'B', 'written - hidden')} pp; figure {(d / 'figures' / 'e111_five_steps.png').exists()}")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks on fake data: {failed}")
        shutil.copy(d / "figures" / "e111_five_steps.png", C.EXP / "dryrun_figure_fake_data.png")
        man2, rows2 = load2(d)
        paths = C.paths_from(rows1, {r["id"]: r for r in RN.jl(d / "raw" / "calls.jsonl")})[0]
        for kind in ("same", "mode"):
            e = fresh(tmp, f"oracle_{kind}")
            copy_stage1(d, e)
            ev, _ = s2(e, Fake("base", oracle=oracle(rows2, paths, kind)))
            s = A.main(e, write_out=False)
            calls = {r["id"]: r for r in RN.jl(e / "raw" / "calls.jsonl")}
            recs = F.score(paths, C.answers_from(rows2, calls)[0])
            ok = s["checks_passed"] == s["checks_total"] and ev["stage"].endswith("done")
            if kind == "same":
                ok = ok and all(abs(r[k] - r["peer_" + k]) < 1e-12 for r in recs for k in ("shown", "hidden", "written"))
            else:
                ok = ok and all(r["shown"] >= r["hidden"] - 1e-12 and abs(r["written"] - r["hidden"]) < 1e-12 for r in recs)
            out.append(f"synthetic {kind}: {'ok' if ok else 'FAILED'}; places F own-peer hidden {E(s, 'places', 'F', 'own - peer, hidden')}, "
                       f"written-hidden {E(s, 'places', 'F', 'written - hidden')}; checks {s['checks_passed']}/{s['checks_total']}")
        e = fresh(tmp, "bad")
        s1(e, Bad("D"))
        try:
            freeze2(e)
            out.append("FAILED: gate accepted about 80% valid DeepSeek places")
        except RuntimeError as err:
            out.append(f"about 80% valid DeepSeek places: freeze2 refused, nothing frozen: {str(err)[:150]}")
        e = fresh(tmp, "prose2")
        copy_stage1(d, e)
        ev, _ = s2(e, Fake("prose"))
        out.append(f"stage 2 quality pause (every reply prose): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
        try:
            s2(e, Fake())
            out.append("FAILED: resume bypassed the halt")
        except RuntimeError as err:
            out.append(f"resume after the pause refused: {str(err)[:80]}")
        e = fresh(tmp, "prose1")
        ev, _ = s1(e, Fake("prose"))
        out.append(f"stage 1 quality pause (every reply prose): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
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
        out.append(f"unknown bills: {ev['stage']}; {sum(1 for x in led if x.get('provisional'))} held at worst case, provisional "
                   f"${sum(X.dec(x.get('provisional')) for x in led):.4f}, committed {ev['committed'][:8]}")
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
        e = fresh(tmp, "cap_above")
        st = RN.Store(e, ap1, bo1, "50")
        out.append(f"a cap above $16 is clamped: Store cap {st.cap}")
        r0 = rows1[0]
        s2row = C.stage2_rows({("dice", "3-5", "D"): [tuple("31625")]})[0]
        bad = [("wrong protocol", rows1, "SPAR_EXP111_FIVE_STEPS_v0"), ("changed prompt", [dict(r0, prompt=r0["prompt"] + " ")] + rows1[1:], tag),
               ("changed temperature", [dict(r0, temp=0)] + rows1[1:], tag), ("missing job", rows1[1:], tag), ("duplicated ID", rows1 + [rows1[0]], tag),
               ("unknown ID", [dict(r0, id=r0["id"].replace("e111", "e112"))] + rows1[1:], tag), ("Stage 2 job", [s2row] + rows1[1:], tag)]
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
        (e / "raw" / "calls.jsonl").write_text(json.dumps(dict(id="e111|s2|dice|3-5|D|F_hidden|2=1", body_sha256="x")) + "\n", encoding="utf-8")
        f = Fake()
        try:
            s1(e, f)
            out.append("FAILED: accepted records from another manifest")
        except RuntimeError as err:
            out.append(f"refused mixed manifests ({f.calls} sent): {str(err)[:70]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def posthoc():
    """Read-only, added after the data (not part of the frozen analysis): how often each element of a Written reply equals the real
    target step, and the forms of invalid Stage 1 and Stage 2 replies. Writes results/posthoc.md and results/posthoc.json."""
    calls = {r["id"]: r for r in RN.jl(C.EXP / "raw" / "calls.jsonl")}
    paths, recs, _ = C.paths_from(C.stage1_rows(), calls)
    rows2 = C.stage2_rows(paths)
    ans, arecs = C.answers_from(rows2, calls)
    order = {}
    for t in C.TASKS:
        for d in "FB":
            tgt = F.CONDS[f"{d}_written"][0]
            for p in C.MODELS:
                n = last = first = 0
                for (tt, e, q), ps in paths.items():
                    if tt != t or q != p:
                        continue
                    for x in ps:
                        a = ans.get((t, e, p, f"{d}_written", F.cue_key(F.cues_of(x, f"{d}_written"))))
                        n += 1
                        last += bool(a and a[1] == x[tgt - 1])
                        first += bool(a and a[0] == x[tgt - 1])
                order[f"{t}|{d}|{p}"] = dict(n=n, last_is_target=last / n, first_is_target=first / n)
    inv1 = Counter((x["task"], x["model"], x["status"]) for x in recs if x["status"] != "ok")
    ex1 = [x["raw"][:80] for x in recs if x["status"] != "ok"][:5]
    inv2 = Counter((a["task"], a["model"], a["cond"]) for a in arecs if a["status"] != "ok")
    lab2 = sum(1 for a in arecs if a["status"] != "ok" and re.match(r"^(roll|period) \d+:", a["raw"].strip().lower()))
    out = dict(written_order=order, stage1_invalid={"|".join(k): v for k, v in inv1.items()}, stage1_invalid_examples=ex1,
               stage2_invalid={"|".join(k): v for k, v in inv2.items()}, stage2_invalid_labelled=lab2,
               stage2_invalid_total=sum(inv2.values()), stage2_invalid_examples=[a["raw"][:40] for a in arecs if a["status"] != "ok"][:8])
    RN.write(C.EXP / "results" / "posthoc.json", out)
    L = ["# Experiment 111 post hoc diagnostics (added after the data; not part of the frozen analysis)", "",
         "Generated by `python -m spar_dynamic.five_steps posthoc`. Scoring is unchanged: Written is scored on its last element, as frozen.", "",
         "## Which element of a Written reply equals the real target step", "",
         "Share of valid reference paths whose Written reply has the target in the last position (the scored position) or the first position",
         "(where the middle step was asked for).", "", "| Task | Direction | Model | Paths | Last element = target | First element = target |", "|---|---|---|---|---|---|"]
    for k, v in order.items():
        t, d, p = k.split("|")
        L.append(f"| {t} | {d} | {C.LABEL[p]} | {v['n']} | {100 * v['last_is_target']:.1f}% | {100 * v['first_is_target']:.1f}% |")
    L += ["", "## Invalid replies", "", f"Stage 1: {json.dumps(out['stage1_invalid'])}. Examples: {json.dumps(ex1)}", "",
          f"Stage 2: {out['stage2_invalid_total']} invalid answers, {lab2} of them with a label such as \"Roll 4: 6\" (scored as misses, as frozen). "
          f"By cell: {json.dumps(out['stage2_invalid'])}", ""]
    (C.EXP / "results" / "posthoc.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
    print("\n".join(L))


if __name__ == "__main__":
    dict(check=check, snapshot=snapshot, freeze1=freeze1, dryrun=dryrun, validate1=validate1, run1=run1, freeze2=freeze2, run2=run2,
         analyse=analyse, posthoc=posthoc)[sys.argv[1]]()

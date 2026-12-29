"""Experiment 110 (the Two-Way Roll Gap, in words and dice): python -m spar_dynamic.two_way <command>

check      the handoff script's own offline checks and digests (python two_way_design.py check)
snapshot   public OpenRouter endpoint snapshots for the three routes, with current list prices and status (no key needed)
freeze1    writes manifest_stage1.json (Stage 1 walks and dice, interleaved; the fixed walk questions), bodies_stage1.jsonl,
           design_stage1.csv, prompts_frozen.md, inputs_sha256.json (offline)
dryrun     both stages through a fake transport in a temporary folder: interrupt and resume, zero calls on a complete resume, partial
           Stage 1, unfrozen Stage 2, a failed gate, refusals (protocol, prompt, missing, duplicate, unknown, foreign records), intermittent
           transport errors, an unknown bill, cap exhaustion with a persistent halt, the quality pause, and synthetic answer patterns
           through the full analysis (offline)
validate1  Stage 1 schedule and bodies against the frozen manifest (offline)
run1       the paid Stage 1 (2,880 walks and 1,800 dice sequences); requires the Stage 1 files committed at HEAD
freeze2    after a complete Stage 1: valid paths, the gate for each task, and manifest_stage2.json, bodies_stage2.jsonl, design_stage2.csv,
           stage1_paths.csv (offline). Refuses if either task fails the gate.
run2       the paid Stage 2; requires the Stage 2 files committed at HEAD and a schedule that still equals the raw Stage 1 replies
analyse    writes results/, figures/ and run_record.json; status AWAITING_110_REVIEW when complete

Cap: $8 for 110 alone, both stages and both tasks, one rolling ledger. Nothing here adds conditions, models, maps or follow-ups.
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

from spar_dynamic.two_way import analysis as A
from spar_dynamic.two_way import design as C
from spar_dynamic.two_way import runner as RN
from spar_dynamic.two_way import two_way_design as T
from spar_dynamic.word_paths import design as X

PKG = "src/spar_dynamic/two_way/"
CODE = [PKG + f for f in ("__init__.py", "two_way_design.py", "design.py", "runner.py", "analysis.py", "__main__.py")] + [
    "tests/test_two_way.py", "docs/handoffs/SPAR_Exp110_Two_Way_Word_Paths_Handoff.md"]
STAGE1_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest_stage1.json", "bodies_stage1.jsonl", "design_stage1.csv", "prompts_frozen.md",
                "inputs_sha256.json")
STAGE2_FILES = ("manifest_stage2.json", "bodies_stage2.jsonl", "design_stage2.csv", "stage1_paths.csv")
LINE = re.compile(r"^(\w+) or (\w+) > (\w+) > (\w+) or (\w+)$", re.M)


def h(*a):
    return int(X.digest("|".join(map(str, a)))[:8], 16)


class Fake:
    """Offline transport. Walk picks: each model weighs the 16 paths by a fixed hash and samples one (a fresh draw per call); about 1 in 37
    replies is prose and 1 in 53 names a path that does not connect. Dice: each model continues the opening with a fixed bias towards a
    preferred step from the previous roll; 1 in 41 sequences has nine rolls. Questions: the model's most-weighted answer consistent with
    the cues. Oracle modes (Stage 2): same (every model gives the same answer), mode (each model answers with its own most frequent Stage 1
    pick under the cue, in that display). Fault modes: interrupt (raises after n calls), route, reject (HTTP 402 at call n), reasoning,
    prose (every reply prose), replay, noprov, fail (HTTP 500 on every attempt for the first job), flaky (every 7th call drops the
    connection once), nocost (no billed cost on every 5th reply). Bad (below) makes one model's dice sequences prose."""

    def __init__(self, mode="base", n=None, oracle=None):
        self.mode, self.n, self.calls, self.oracle = mode, n, 0, oracle
        self.lock = threading.Lock()
        self.first_body = None
        self.flaked = set()

    @staticmethod
    def menu_of(text):
        return [((a, b), m, (c, d)) for a, b, m, c, d in LINE.findall(text)]

    def weight(self, m, path):
        return 1 + h(m, *path) % 7 ** 2 if self.mode != "same" else 1 + h(*path) % 49

    def walk_pick(self, m, text, n):
        menu = self.menu_of(text)
        ps = T.paths_of(menu)
        rng = random.Random(h("pick", n, m))
        p = rng.choices(ps, weights=[self.weight(m, q) for q in ps])[0]
        if n % 53 == 0:
            p = (p[0], next(x[1] for x in menu if p[0] not in x[0]), p[2])
        return ", ".join(p[:1]).capitalize() + ", " + ", ".join(p[1:])

    def walk_question(self, m, text):
        menu = self.menu_of(text.split("</message>")[0])
        tail = text.split("</message>")[1]
        cues = {T.NAMES.index(k): v for k, v in re.findall(r"the (start|stop|finish) is (\w+)", tail)}
        target = 0 if re.search(r"(?:What|and) start would you pick", tail) else 2
        written = "in that order" in tail
        ps = [p for p in T.paths_of(menu) if all(p[i] == v for i, v in cues.items())]
        best = max(ps, key=lambda q: (self.weight(m, q), q))
        return f"{best[1]}, {best[target]}" if written else best[target].capitalize() + "."

    def dice_map(self, m, op):
        """A per-model, per-opening dice map with the walk structure: two roll-3 faces, four roll-4 faces, four roll-5 faces; each roll 3
        leads to two roll-4 faces and every roll 4 to two roll-5 faces, so rolls 3 and 5 connect through exactly one roll 4."""
        f = list("123456")
        random.Random(h("map", m if self.mode != "same" else "-", op)).shuffle(f)
        s, mid = f[:2], f[2:6]
        g = f[:]
        random.Random(h("fin", m, op)).shuffle(g)
        fin = g[:4]
        return [(s[0], mid[0], fin[0]), (s[0], mid[0], fin[1]), (s[0], mid[1], fin[2]), (s[0], mid[1], fin[3]),
                (s[1], mid[2], fin[0]), (s[1], mid[2], fin[1]), (s[1], mid[3], fin[2]), (s[1], mid[3], fin[3])]

    def dice_seq(self, m, text, n):
        a, b = re.search(r"starting with (\d) (\d)", text).groups()
        rng = random.Random(h("dice", n, m))
        ps = self.dice_map(m, a + b)
        seq = [a, b, *rng.choices(ps, weights=[1 + h(m, *p) % 5 for p in ps])[0]] + [str(rng.randint(1, 6)) for _ in range(5)]
        if n % 41 == 0:
            seq = seq[:9]
        return " ".join(seq)

    def dice_question(self, m, text):
        seen = {int(k): v for k, v in re.findall(r"^Roll (\d+): (\d)$", text, re.M)}
        written = "and then roll" in text
        target = int(re.search(r"and then roll (\d+)", text).group(1)) if written else int(re.search(r"Return only roll (\d+)", text).group(1))
        ps = [p for p in self.dice_map(m, seen[1] + seen[2]) if all(p[k - 3] == v for k, v in seen.items() if k >= 3)]
        best = max(ps, key=lambda p: (1 + h(m, *p) % 5, p)) if ps else ("1", "1", "1")
        return f"{best[1]} {best[target - 3]}" if written else best[target - 3]

    def answer(self, m, text, n):
        if "Consider the following user message" not in text:
            return self.walk_pick(m, text, n) if text.startswith("Plan a walk") else self.dice_seq(m, text, n)
        return self.walk_question(m, text) if "Plan a walk" in text else self.dice_question(m, text)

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
                content = "I would pick " + content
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
    """Every fifth dice sequence of one model is prose (about 80% valid), so that task fails the 90% validity gate."""

    def __init__(self, model="D"):
        super().__init__("base")
        self.bad = model

    def answer(self, m, text, n):
        out = super().answer(m, text, n)
        return "Here you go: " + out if (m == self.bad and text.startswith("Generate a sequence") and n % 5 == 0) else out


def lf_sha(p):
    return X.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def check():
    T.check()
    assert C.digests() == C.EXPECTED, "digests differ from the handoff"
    print("digests equal the handoff")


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
                      "ceiling", [str(x) for x in r["price_ceiling"]])


def routes():
    return {k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in X.ROUTES.items()}


def write_design(p, rows, bodies):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["dispatch", "id", "task", "block", "menu", "display", "model", "cond", "rep", "cues", "temp", "row_digest", "prompt_sha256", "body_sha256"])
        for i, r in enumerate(rows):
            w.writerow([i + 1, r["id"], C.task_of(r), r["block"], r["menu"], r["display"], r["model"], r["cond"], r.get("rep", ""), r.get("cues", ""),
                        r["temp"], X.digest(r), X.digest(r["prompt"]), bodies[r["id"]]])


def write_bodies(p, rows):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(dict(id=r["id"], body=X.request_body(r)), ensure_ascii=False, sort_keys=True) + "\n")


def synthetic_dice_paths(kind):
    """For the estimate only: 'all' gives every cue (the 8,820-question maximum); 'typical' twenty windows per model from the fake."""
    if kind == "all":
        return {(o, "-", p): [(a, m, z) for a in "123456" for m in "123456" for z in "123456"] for o in T.OPENINGS for p in C.MODELS}
    f, out = Fake(), {}
    for o in T.OPENINGS:
        for p in C.MODELS:
            out[o, "-", p] = [T.window(T.parse_sequence(f.dice_seq(p, T.dice_prompt(o), k * 7 + 1), o)) for k in range(T.REPS)]
    return out


def manifest1():
    rows1 = C.stage1_rows()
    walk2 = T.stage2()
    per = C.basis108()
    d_all, d_typ = (T.dice_stage2(synthetic_dice_paths(k)) for k in ("all", "typical"))
    e1, ew, ed_all, ed_typ = C.estimate(rows1, per), C.estimate(walk2, per), C.estimate(d_all, per), C.estimate(d_typ, per)
    return dict(tag=C.TAG, stage=1, experiment=C.EXP.name, handoff=C.HANDOFF.relative_to(C.REPO).as_posix(), handoff_sha256=lf_sha(C.HANDOFF),
                script_sha256=lf_sha(C.REPO / PKG / "two_way_design.py"), digests=C.digests(), expected=C.EXPECTED,
                n_rows=len(rows1), n_walk=sum(C.task_of(r) == "walk" for r in rows1), n_dice=sum(C.task_of(r) == "dice" for r in rows1),
                walk_stage2=dict(n_rows=len(walk2), digest=T.digest(walk2), id_digest_sha256=X.digest({r["id"]: X.digest(r) for r in walk2})),
                models=list(C.MODELS), routes=routes(),
                settings=dict(temperature="per row: 1 in Stage 1, 0 in Stage 2", max_tokens=X.MAX_TOKENS, reasoning=X.REASONING, allow_fallbacks=False,
                              require_parameters=True, system_message=None, seed=None, workers=C.WORKERS, prompt_bound_tokens=X.PROMPT_BOUND,
                              quality_after_blocks_per_task=C.QUALITY_BLOCKS, order="walk and dice blocks of 96 alternate within each stage"),
                rules=dict(gate=f"per task: >= {C.MIN_VALID:.0%} valid Stage 1 replies for every model, and pooled benchmark gap >= "
                                f"{C.MIN_BENCH_GAP['walk']:.0%} (walks) / {C.MIN_BENCH_GAP['dice']:.0%} (dice) in each direction; if either task fails, no Stage 2 is sent",
                           primary="excess gap and writing gain, forward and backward, per task: supported if the 95% interval lies wholly above zero "
                                   f"(dice excess gap also >= {C.DICE_NO_GAP:.0%})",
                           status_after_analysis=C.STATUS_DONE),
                cap_usd_110=str(C.CAP_USD), basis_108=per,
                estimate=dict(stage1=e1, walk_stage2=ew, dice_stage2_typical=ed_typ, dice_stage2_max=ed_all,
                              total_typical=round(e1["total"] + ew["total"] + ed_typ["total"], 4),
                              total_max=round(e1["total"] + ew["total"] + ed_all["total"], 4)),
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
        T.show()
    P = ["# Experiment 110 frozen prompts", "",
         "One user message per call, fresh conversation, no system message, no tools, no history, no examples, no seed. LF line breaks. Output",
         "of `python two_way_design.py prompts`: every prompt type for walk 01 (listed display, first context) and dice opening 1 2. Stage 2",
         "question prompts wrap the Stage 1 prompt in the `<message>` block shown in the full examples below; only the part after the block is",
         "printed for each condition.", "", "## Full examples", "", "```text", T.stage2()[0]["prompt"], "```", "", "```text",
         T.dice_question("35", "F_hidden", {0: "2"}), "```", "", "## Every prompt type", "", "```text", buf.getvalue().rstrip(), "```", ""]
    (C.EXP / "prompts_frozen.md").write_text("\n".join(P), encoding="utf-8", newline="\n")
    rel = C.EXP.relative_to(C.REPO).as_posix()
    files = {f: lf_sha(C.REPO / f) for f in CODE if (C.REPO / f).exists()}
    for f in STAGE1_FILES[:-1]:
        if (C.EXP / f).exists():
            files[f"{rel}/{f}"] = lf_sha(C.EXP / f)
    for p in sorted(C.EXP.glob("snapshot_*.json")):
        files[f"{rel}/{p.name}"] = lf_sha(p)
    RN.write(C.EXP / "inputs_sha256.json", files)
    print(json.dumps({k: man[k] for k in ("digests", "n_rows", "n_walk", "n_dice", "walk_stage2", "estimate", "cap_usd_110")}, indent=1))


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
    """Valid paths, the gate and the Stage 2 rows from a complete Stage 1 (refuses unresolved jobs and a failed gate)."""
    rows1 = C.stage1_rows()
    calls = {r["id"]: r for r in RN.jl(Path(exp) / "raw" / "calls.jsonl")}
    paths, recs, unresolved = C.paths_from(rows1, calls, b)
    if unresolved:
        raise RuntimeError(f"Stage 1 incomplete: {len(unresolved)} unresolved jobs (technical omissions are never invalid picks)")
    gates = {}
    for t in ("walk", "dice"):
        ok, detail = C.gate(t, rows1, recs, paths[t])
        gates[t] = dict(ok=ok, **detail)
    if not all(g["ok"] for g in gates.values()):
        raise RuntimeError(f"gate failed: {json.dumps(gates)}")
    rows2 = C.stage2_rows(paths["dice"])
    return paths, recs, gates, rows2


def manifest2(paths, recs, gates, rows2, man1):
    walk2 = [r for r in rows2 if C.task_of(r) == "walk"]
    dice2 = [r for r in rows2 if C.task_of(r) == "dice"]
    per = man1["basis_108"]
    return dict(tag=C.TAG, stage=2, stage1_manifest_sha256=X.digest(man1), paths_sha256=X.digest(recs), tasks=dict(walk=True, dice=True), gate=gates,
                n_rows=len(rows2), n_walk=len(walk2), n_dice=len(dice2),
                digests=dict(stage2=X.digest(rows2), walk_stage2=T.digest(sorted(walk2, key=lambda r: r["id"])), dice_stage2=X.digest(dice2)),
                estimate=dict(walk=C.estimate(walk2, per), dice=C.estimate(dice2, per)),
                id_digest={r["id"]: X.digest(r) for r in rows2}, body_sha256={r["id"]: X.body_sha(X.request_body(r)) for r in rows2})


def freeze2(exp=None, b=None):
    exp = Path(exp or C.EXP)
    b = b or T.bank()
    man1 = load1(exp)[0]
    paths, recs, gates, rows2 = build2(exp, b)
    walk2 = {r["id"]: X.digest(r) for r in rows2 if C.task_of(r) == "walk"}
    if X.digest(walk2) != man1["walk_stage2"]["id_digest_sha256"]:
        raise RuntimeError("walk questions differ from the ones frozen in Stage 1")
    man = manifest2(paths, recs, gates, rows2, man1)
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
    return man


def load2(exp, b):
    """Frozen Stage 2: manifest present, Stage 1 paths still equal to the raw replies, schedule and bodies equal to the manifest."""
    p = Path(exp) / "manifest_stage2.json"
    if not p.exists():
        raise RuntimeError("Stage 2 is not frozen (no manifest_stage2.json)")
    man = json.loads(p.read_text(encoding="utf-8"))
    paths, recs, gates, rows2 = build2(exp, b)
    if X.digest(recs) != man["paths_sha256"] or X.digest(rows2) != man["digests"]["stage2"] or {r["id"]: X.digest(r) for r in rows2} != man["id_digest"]:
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
          and {r["id"]: X.body_sha(X.request_body(r)) for r in rows1} == bo and man["script_sha256"] == lf_sha(C.REPO / PKG / "two_way_design.py"))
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
    ev, _ = RN.run(C.EXP, C.stage1_rows(), ap, bo, man["cap_usd_110"], man["tag"], 1, known_ids(C.EXP), log=lambda s: print(s, flush=True),
                   clear_halt=clear_arg())
    print(json.dumps(ev, indent=1)[:2000])


def run2():
    need_key()
    b = T.bank()
    man2, rows2 = load2(C.EXP, b)
    man1 = load1(C.EXP)[0]
    missing = [f for f in STAGE1_FILES + STAGE2_FILES if not committed_at_head(C.EXP / f)] + [f for f in CODE if not committed_at_head(C.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    ev, _ = RN.run(C.EXP, rows2, man2["id_digest"], man2["body_sha256"], man1["cap_usd_110"], man1["tag"], 2, known_ids(C.EXP),
                   log=lambda s: print(s, flush=True), b=b, clear_halt=clear_arg())
    print(json.dumps(ev, indent=1)[:2000])


def analyse():
    s = A.main()
    s.pop("_md", None)
    print(json.dumps({k: s.get(k) for k in ("status", "gate", "run", "checks_passed", "checks_total", "readings")}, indent=1, default=str))
    failed = [c for c in s["checks"] if not c["ok"]]
    if failed:
        print("FAILED CHECKS:", json.dumps(failed, indent=1))


# ---------------- dry run ----------------
def mode_oracle(rows2, paths, same=False):
    """Stage 2 answers for synthetic data. mode: each model's most frequent own Stage 1 pick under the cue, in that display (ties: first in
    sorted order). same: every model answers with DeepSeek's."""
    out = {}
    for r in rows2:
        t, shown, written = T.CONDS[r["cond"]]
        cues = {int(a.split("=")[0]): a.split("=")[1] for a in r["cues"].split(",") if a}
        who = "D" if same else r["model"]
        ps = [p for p in paths[C.task_of(r)].get((r["menu"], r["display"], who), []) if all(p[i] == v for i, v in cues.items())]
        dice = C.task_of(r) == "dice"
        if ps:
            cnt = {}
            for p in ps:
                cnt[p[t]] = cnt.get(p[t], 0) + 1
            a = sorted(cnt, key=lambda o: (-cnt[o], o))[0]
            mids = {}
            for p in ps:
                if p[t] == a:
                    mids[p[1]] = mids.get(p[1], 0) + 1
            mid = sorted(mids, key=lambda o: (-mids[o], o))[0]
        else:
            b = T.bank()
            opts = list("123456") if dice else T.options(b[r["menu"]], t, cues)
            a = opts[0]
            mid = "1" if dice else T.options(b[r["menu"]], 1, {**cues, t: a})[0]
        out[r["model"], r["prompt"]] = (f"{mid} {a}" if dice else f"{mid}, {a}") if written else a
    return out


def dryrun():
    b = T.bank()
    man1, ap1, bo1 = load1(C.EXP)
    cap, tag = man1["cap_usd_110"], man1["tag"]
    rows1 = C.stage1_rows()
    quiet = dict(sleep=lambda s: None, log=lambda s: None, b=b)
    out = []

    def fresh(tmp, name):
        d = tmp / name
        d.mkdir()
        shutil.copy(C.EXP / "manifest_stage1.json", d / "manifest_stage1.json")
        return d

    def s1(d, transport, **kw):
        return RN.run(d, rows1, ap1, bo1, kw.pop("cap", cap), tag, 1, known_ids(d), transport=transport, **quiet, **kw)

    def s2(d, transport, **kw):
        man2, rows2 = load2(d, b)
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
        out.append(f"freeze2 on fake Stage 1: gate {json.dumps({t: (g['ok'], g['valid'], g['benchmark_gap']) for t, g in man2['gate'].items()})}; "
                   f"{man2['n_rows']} Stage 2 jobs (walk {man2['n_walk']}, dice {man2['n_dice']})")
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
        M = lambda s, t, k: A.pp(s["tasks"][t]["measures"][k]["pooled"][0])
        out.append(f"analysis on fake data: {s['status']}, checks {s['checks_passed']}/{s['checks_total']}; walk F excess {M(s, 'walk', 'F excess gap')}, "
                   f"dice F excess {M(s, 'dice', 'F excess gap')} pp")
        failed = [c["name"] for c in s["checks"] if not c["ok"]]
        if failed:
            out.append(f"failed checks on fake data: {failed}")
        # synthetic answer patterns through the full pipeline, reusing the fake Stage 1
        man2, rows2 = load2(d, b)
        paths = C.paths_from(rows1, {r["id"]: r for r in RN.jl(d / "raw" / "calls.jsonl")}, b)[0]
        for mode in ("same", "mode"):
            e = fresh(tmp, f"oracle_{mode}")
            copy_stage1(d, e)
            ev, _ = s2(e, Fake("base", oracle=mode_oracle(rows2, paths, same=mode == "same")))
            s = A.main(e, write_out=False)
            ok = s["checks_passed"] == s["checks_total"] and ev["stage"].endswith("done")
            for t in A.TASKS:
                res = s["tasks"][t]
                if mode == "same":
                    ok = ok and all(abs(res["measures"][f"{dd} {c} own-peer"]["pooled"][0]) < 1e-12 for dd in "FB" for c in ("shown", "hidden", "written"))
                else:   # in-sample modal answers: conditioning on more can only help, in every cell; written = hidden (same answer)
                    recs = [r for r in RN.jl(e / "raw" / "calls.jsonl")]
                    ok = ok and all(v >= -1e-12 for dd in "FB" for v in _cells(e, b, t, f"{dd} gap").values()) \
                        and all(abs(v) < 1e-12 for dd in "FB" for v in _cells(e, b, t, f"{dd} writing gain").values())
            out.append(f"synthetic {mode}: {'ok' if ok else 'FAILED'}; walk F gap {M(s, 'walk', 'F gap')}, F hidden own-peer "
                       f"{M(s, 'walk', 'F hidden own-peer')}, dice F gap {M(s, 'dice', 'F gap')} pp; checks {s['checks_passed']}/{s['checks_total']}")
        # a failed gate (one model's dice sequences invalid)
        e = fresh(tmp, "bad")
        s1(e, Bad("D"))
        try:
            freeze2(e, b)
            out.append("FAILED: gate accepted about 80% valid DeepSeek dice")
        except RuntimeError as err:
            out.append(f"about 80% valid DeepSeek dice: freeze2 refused, nothing frozen: {str(err)[:150]}")
        # quality pause in Stage 2
        e = fresh(tmp, "prose2")
        copy_stage1(d, e)
        ev, _ = s2(e, Fake("prose"))
        out.append(f"stage 2 quality pause (every reply prose): {ev['stage']} after {ev['completed']} — {ev.get('reason', '')[:100]}")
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
        out.append(f"a cap above $8 is clamped: Store cap {st.cap}")
        # refusals before any request
        r0 = rows1[0]
        bad = [("wrong protocol", rows1, "SPAR_EXP110_TWO_WAY_ROLL_GAP_v0"), ("changed prompt", [dict(r0, prompt=r0["prompt"] + " ")] + rows1[1:], tag),
               ("changed temperature", [dict(r0, temp=0)] + rows1[1:], tag), ("missing job", rows1[1:], tag), ("duplicated ID", rows1 + [rows1[0]], tag),
               ("unknown ID", [dict(r0, id=r0["id"].replace("e110", "e111"))] + rows1[1:], tag), ("Stage 2 job", [T.stage2()[0]] + rows1[1:], tag)]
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
        (e / "raw" / "calls.jsonl").write_text(json.dumps(dict(id="e110|s2|01|listed|D|NC_end|", body_sha256="x")) + "\n", encoding="utf-8")
        f = Fake()
        try:
            s1(e, f)
            out.append("FAILED: accepted records from another manifest")
        except RuntimeError as err:
            out.append(f"refused mixed manifests ({f.calls} sent): {str(err)[:70]}")
    text = "\n".join(out)
    (C.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def _cells(exp, b, task, measure):
    rows1 = C.stage1_rows()
    calls = {r["id"]: r for r in RN.jl(Path(exp) / "raw" / "calls.jsonl")}
    paths = C.paths_from(rows1, calls, b)[0][task]
    man2, rows2 = load2(exp, b)
    ans, _ = C.answers_from([r for r in rows2 if C.task_of(r) == task], calls, b)
    recs = T.score(paths, ans, dice=task == "dice")
    # per display cell, not averaged: the in-sample property holds within each display
    out = {}
    for r in recs:
        out.setdefault((r["menu"], r["display"], r["model"]), {})[r["cond"]] = r["own"]
    d, k = measure.split(" ", 1)
    return {key: (v[f"{d}_shown"] - v[f"{d}_hidden"]) if k == "gap" else (v[f"{d}_written"] - v[f"{d}_hidden"]) for key, v in out.items()}


def gatereport():
    """Read-only, after a complete Stage 1: the gate for each task with intervals, by model, Stage 1 statuses and how concentrated the
    picks are. Writes results/gate_report.json, results/gate_report.md and stage1_paths.csv. Sends nothing; added after the gate failed."""
    from collections import Counter
    b = T.bank()
    rows1 = C.stage1_rows()
    calls = {r["id"]: r for r in RN.jl(C.EXP / "raw" / "calls.jsonl")}
    paths, recs, unresolved = C.paths_from(rows1, calls, b)
    assert not unresolved
    led = RN.jl(C.EXP / "raw" / "ledger.jsonl")
    out = dict(tag=C.TAG, gate={}, by_model={}, status={}, concentration={}, run=A.run_stats(calls, led, rows1, []))
    for t in ("walk", "dice"):
        ok, detail = C.gate(t, rows1, recs, paths[t])
        out["gate"][t] = dict(ok=ok, **detail)
        con = T.contrasts(T.score(paths[t], {}, dice=t == "dice"))
        out["by_model"][t] = {d: dict(pooled=T.interval(con[f"{d} benchmark gap"]), signs=A.menu_signs(con[f"{d} benchmark gap"]),
                                      **{p: T.interval(con[f"{d} benchmark gap"], model=p) for p in C.MODELS},
                                      shown=T.interval(A.cell_values(T.score(paths[t], {}, dice=t == "dice"), "bench")[f"{d}_shown"]),
                                      hidden=T.interval(A.cell_values(T.score(paths[t], {}, dice=t == "dice"), "bench")[f"{d}_hidden"]))
                             for d in "FB"}
        for p in C.MODELS:
            xs = [x for x in recs if x["task"] == t and x["model"] == p]
            out["status"][f"{t}|{p}"] = dict(Counter(x["status"] for x in xs))
            cells = [v for k, v in paths[t].items() if k[2] == p and v]
            out["concentration"][f"{t}|{p}"] = dict(
                cells=len(cells), mean_valid=round(sum(map(len, cells)) / len(cells), 2),
                mean_distinct_paths=round(sum(len(set(v)) for v in cells) / len(cells), 2),
                mean_modal_share=round(sum(Counter(v).most_common(1)[0][1] / len(v) for v in cells) / len(cells), 3),
                mean_distinct_middles=round(sum(len({w[1] for w in v}) for v in cells) / len(cells), 2),
                mean_distinct_targets=dict(start=round(sum(len({w[0] for w in v}) for v in cells) / len(cells), 2),
                                           finish=round(sum(len({w[2] for w in v}) for v in cells) / len(cells), 2)))
    (C.EXP / "results").mkdir(exist_ok=True)
    RN.write(C.EXP / "results" / "gate_report.json", out)
    A.write_csv(C.EXP / "stage1_paths.csv", recs)
    L = ["# Experiment 110 gate report (Stage 1 only; no Stage 2 call was sent)", "",
         "Generated by `python -m spar_dynamic.two_way gatereport`. Benchmark: the handoff script's observer (`score()` with no answers), averaged",
         "over displays, then models, then maps or openings; 95% intervals from 10,000 whole-map or whole-opening resamples (seed 110). Points.", "",
         "## Gate", "", "| Task | Valid D / G / K | Validity >= 90% | Benchmark gap F | Benchmark gap B | Threshold | Passed |", "|---|---|---|---|---|---|---|"]
    for t, g in out["gate"].items():
        bm = out["by_model"][t]
        L.append(f"| {t} | {' / '.join(g['valid'].values())} | {'yes' if g['valid_ok'] else 'no'} | {A.iv(bm['F']['pooled'])} | {A.iv(bm['B']['pooled'])} | "
                 f"{A.pp(g['gap_threshold'])} | {'yes' if g['ok'] else '**no**'} |")
    L += ["", "## Benchmark by model", "", "| Task | Direction | Shown | Hidden | Gap (pooled) | Menus +/0/− | " + " | ".join(C.LABEL[p] for p in C.MODELS) + " |",
          "|---|---|---|---|---|---|---|---|---|"]
    for t, bm in out["by_model"].items():
        for d in "FB":
            x = bm[d]
            L.append(f"| {t} | {A.DIR[d]} | {A.iv(x['shown'], True)} | {A.iv(x['hidden'], True)} | {A.iv(x['pooled'])} | {'/'.join(map(str, x['signs']))} | "
                     + " | ".join(A.iv(x[p]) for p in C.MODELS) + " |")
    L += ["", "## How concentrated the Stage 1 picks are (per map display or opening, 20 requests)", "",
          "| Task | Model | Valid per cell | Distinct paths | Modal path share | Distinct starts | Distinct stops | Distinct finishes |", "|---|---|---|---|---|---|---|---|"]
    for k, v in out["concentration"].items():
        t, p = k.split("|")
        L.append(f"| {t} | {C.LABEL[p]} | {v['mean_valid']} | {v['mean_distinct_paths']} | {v['mean_modal_share']:.0%} | {v['mean_distinct_targets']['start']} | "
                 f"{v['mean_distinct_middles']} | {v['mean_distinct_targets']['finish']} |")
    L += ["", "Walks have 2 starts, 4 stops and 4 finishes per map (16 paths); dice rolls 3 to 5 have 6 faces each.", "",
          "## Stage 1 statuses", "", "| Task | Model | Status counts |", "|---|---|---|"]
    for k, v in out["status"].items():
        t, p = k.split("|")
        L.append(f"| {t} | {C.LABEL[p]} | {json.dumps(v)} |")
    r = out["run"]
    L += ["", "## Run", "", f"- Stage 1 calls {r['calls_stage1']} (walk {r['walk_stage1']}, dice {r['dice_stage1']}); retries {r['retries']}; finish {r['finish']}",
          f"- Spend: billed ${r['cost_billed']}, provisional ${r['provisional']}, committed ${r['cost_committed']} of the $8 cap", ""]
    (C.EXP / "results" / "gate_report.md").write_text("\n".join(L), encoding="utf-8", newline="\n")
    print("\n".join(L))


if __name__ == "__main__":
    dict(check=check, snapshot=snapshot, freeze1=freeze1, dryrun=dryrun, validate1=validate1, run1=run1, freeze2=freeze2, run2=run2,
         analyse=analyse, gatereport=gatereport)[sys.argv[1]]()

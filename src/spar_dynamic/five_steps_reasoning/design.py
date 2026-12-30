"""Experiment 114 (Five Steps with high reasoning: can deliberation close the Roll Gap?) design.

Written from docs/handoffs/SPAR_Exp114_Five_Steps_High_Reasoning_Final_Revised_Handoff.md (v2, label-tolerant scoring). The companion
five_steps_reasoning.py named in the handoff was not available on this machine, so this is the equivalent written from the pinned archived
bodies, as the handoff allows.

Every request is an exact archived Exp111 F_hidden request body (bodies_stage2.jsonl at the pinned results commit 95a4bd6), changed only in
"reasoning" ({"effort": "none"} for Off, {"effort": "high"} for High) and "max_tokens" (the same frozen ceiling L for both arms of a model).
Nothing else changes: model, messages, provider pinning (order/only, no fallbacks, require_parameters), temperature 0, usage, no seed.

Stages
  smoke1   forward smoke: 6 dice + 6 places contexts (seeded hash order, seed 114) x 3 models x 2 arms at L = 32,768       72
  smoke2   optional escalation, only for a model with length/near-cap problems: same contexts at L = 65,536 for that model  <= 72
  main     every archived forward Hidden context (100 dice, 157 places) x 3 models x 2 arms at the frozen per-model L    1,542
           (dice first: 600; then places: 942), paired arms adjacent within seeded blocks of 96

Scoring targets are the 4,283 valid archived Exp111 Stage 1 paths (reasoning off, temperature 1). No new ground truth is generated.
"""

from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
import random
import re
import subprocess
from decimal import Decimal

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.word_paths import design as X

REPO = X.REPO
TAG = "SPAR_EXP114_FIVE_STEPS_HIGH_REASONING_v1"
EXP = REPO / "track1_self_prediction" / "114_2026-12-30_five_steps_high_reasoning"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp114_Five_Steps_High_Reasoning_Final_Revised_Handoff.md"
PIN = "95a4bd6bd3e3b2e906a9206ceba43eee76206402"
E111 = "track1_self_prediction/111_2026-12-29_five_steps"
SRC = dict(
    paths=f"{E111}/stage1_paths.csv",
    answers=f"{E111}/results/e111_answers.csv",
    script="src/spar_dynamic/five_steps/five_step_design.py",
    bodies2=f"{E111}/bodies_stage2.jsonl",
    manifest2=f"{E111}/manifest_stage2.json",
    calls=f"{E111}/raw/calls.jsonl",
)
EXPECTED_SHA = {   # from the handoff (companion constants)
    f"{E111}/bodies_stage2.jsonl": "80612b94bc117971294c73c066e0d9b068b02fae6ee551ab6de719b7a507e9c8",
    f"{E111}/raw/calls.jsonl": "7a5ecd19df87f73cff62777b35cc791c693efd1389c5a139cca11648fb798d8b",
    f"{E111}/stage1_paths.csv": "23afaf551d1914dca313c7d2e34d1d39b9a515adbca47b76b903d023fed56de3",
}
SCRIPT_SHA256 = "32e9fadfb5259b66fc1cba36d3f83aa114e518626a3f1b0536087d63211b9014"   # Exp111 five_step_design.py, pinned bytes
HIST_STRICT = {"dice|hidden": 21.1, "places|hidden": 28.8, "dice|redo": 71.7, "places|redo": 55.9}   # published Exp111 forward, pooled
PREFIX = "e114|"
SEED = 114
MODELS = F.MODELS
TASKS = ("dice", "places")              # dice first
OPTIONS = F.OPTIONS
ARMS = ("off", "high")
EFFORT = {"off": "none", "high": "high"}
L_SMOKE1 = 32768
L_ESCALATE = 65536
N_SMOKE = 6                             # contexts per task
WORKERS = 8
BLOCK = 96
TIMEOUT_S = 1800                        # long high-reasoning replies; not treated as failed while within this
PROMPT_BOUND = X.PROMPT_BOUND           # 1,000 tokens; the longest F_hidden prompt is well under 600 characters
CAP_USD = Decimal("60")                 # Chris, 2026-12-30: the handoff's $60 total for all Exp114 paid requests
STATUS_DONE = "AWAITING_114_REVIEW"
LABEL = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
N_EXPECTED = dict(calls111=4320, valid=4283, valid_places=2123, valid_dice=2160, ctx_places=157, ctx_dice=100, main=1542,
                  main_dice=600, main_places=942, smoke1=72)
# quality monitoring (non-accuracy), prespecified
MIN_VALID = 0.90                        # label-tolerant valid share, checked once a model x task x arm cell has >= 20 completed rows
MIN_DONE_FOR_VALID = 20
MAX_LENGTH_STOPS = 3                    # length stops in one cell: each is logged as an alert; this many halts the run
MIN_REASONING_SHARE = 0.5               # High cell with >= 20 completed and fewer than half reporting reasoning tokens: halt (setting stopped working)
NEAR_CAP_SHARE = 0.90                   # smoke flag: completion tokens >= 90% of L
MIN_HEADROOM = 512                      # smoke flag: fewer than 512 tokens left before L
digest = X.digest


# ---------------- pinned archive ----------------
def pinned_bytes(rel):
    r = subprocess.run(["git", "show", f"{PIN}:{rel}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"cannot read {rel} at {PIN}: {r.stderr.decode(errors='replace')[:200]}")
    return r.stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


_CACHE = {}


def archive():
    """Everything read from the pinned commit via git show, with byte hashes."""
    if "a" in _CACHE:
        return _CACHE["a"]
    raw = {k: pinned_bytes(v) for k, v in SRC.items()}
    rd = lambda k: list(csv.DictReader(io.StringIO(raw[k].decode("utf-8"))))
    jl = lambda k: [json.loads(x) for x in raw[k].decode("utf-8").splitlines() if x.strip()]
    a = dict(hashes={SRC[k]: sha(v) for k, v in raw.items()}, paths_rows=rd("paths"), answers=rd("answers"), bodies2=jl("bodies2"),
             manifest2=json.loads(raw["manifest2"]), calls=jl("calls"), script_sha=sha(raw["script"]))
    _CACHE["a"] = a
    return a


def ref_paths(a=None):
    """{(task, ends, model): [five-step tuple, ...]} from the valid archived Stage 1 rows, in rep order; every cell present."""
    a = a or archive()
    out = {(t, f"{e[0]}-{e[1]}", m): [] for t in TASKS for e in F.pairs(t) for m in MODELS}
    for r in sorted(a["paths_rows"], key=lambda r: (r["task"], r["ends"], r["model"], int(r["rep"]))):
        if r["status"] == "ok":
            out[r["task"], r["ends"], r["model"]].append(tuple(r["path"].split(",")))
    return out


def source_bodies(a=None):
    """{source id: archived F_hidden body} (771)."""
    a = a or archive()
    return {j["id"]: j["body"] for j in a["bodies2"] if j["id"].split("|")[5] == "F_hidden"}


def parse_source_id(sid):
    _, _, t, ends, m, cond, cue = sid.split("|")
    assert cond == "F_hidden" and cue.startswith("2=")
    return t, ends, m, cue.split("=")[1]


def contexts(a=None):
    """Sorted distinct (task, ends, cue) of the archived forward Hidden questions."""
    return sorted({parse_source_id(s)[:2] + (parse_source_id(s)[3],) for s in source_bodies(a)})


def historical(a=None):
    """{"H": {(task, ends, cue, model): raw content or None}, "W": {...: parsed Written tuple or None}, "S": shown answers} from the archive."""
    a = a or archive()
    out = {"H": {}, "W": {}, "Hst": {}}
    for r in a["answers"]:
        if r["cond"] == "F_hidden":
            k = (r["task"], r["ends"], r["cues"].split("=")[1], r["model"])
            out["H"][k] = r["raw"] if r["status"] in ("ok", "invalid") else None
            out["Hst"][k] = r["status"]
        elif r["cond"] == "F_written":
            out["W"][r["task"], r["ends"], r["cues"].split("=")[1], r["model"]] = (
                F.parse_answer(r["raw"], r["task"], "F_written") if r["status"] == "ok" else None)
    return out


# ---------------- parsing (frozen before any paid call) ----------------
LABEL_RE = {"dice": re.compile(r"Roll\s+4\s*:\s*([1-6])", re.I),
            "places": re.compile(r"Period\s+4\s*:\s*(bakery|museum|park|library|harbor|market)", re.I)}


def strict(content, task):
    """The unmodified Exp111 F_hidden parser: exactly one legal option (its own light normalisation), else None."""
    p = F.parse_answer(content, task, "F_hidden")
    return p[0] if p else None


def tolerant(content, task):
    """(answer or None, rescued): the strict parser first; if it rejects, the narrow anchored label exception: the whole content, outer
    whitespace stripped, is exactly 'Roll 4: <face>' / 'Period 4: <place>' (case-insensitive). No other text, no other step."""
    s = strict(content, task)
    if s is not None:
        return s, False
    if not isinstance(content, str):
        return None, False
    m = LABEL_RE[task].fullmatch(content.strip())
    return (m.group(1).lower(), True) if m else (None, False)


def valid_reply(rec):
    return rec is not None and rec.get("finish_reason") == "stop" and not rec.get("refusal") and isinstance(rec.get("content"), str)


def status(rec, row):
    """Parsed outcome of one record: dict(tol, tol_status, strict, strict_status, rescued, finish). Both parsers run only after the same
    finish/refusal checks on the same visible final content; reasoning is never parsed."""
    if rec is None or rec.get("missing"):
        return dict(tol=None, tol_status="unresolved", strict=None, strict_status="unresolved", rescued=False)
    if not valid_reply(rec):
        s = "refusal" if rec.get("refusal") else ("finish_" + str(rec.get("finish_reason")))
        return dict(tol=None, tol_status=s, strict=None, strict_status=s, rescued=False)
    c = rec["content"]
    if not c.strip():
        return dict(tol=None, tol_status="empty", strict=None, strict_status="empty", rescued=False)
    st = strict(c, row["task"])
    tl, rescued = tolerant(c, row["task"])
    return dict(tol=tl, tol_status="ok" if tl else "invalid", strict=st, strict_status="ok" if st else "invalid", rescued=rescued)


# ---------------- rows ----------------
def body_of(row, src=None):
    """The archived source body with only reasoning and max_tokens changed."""
    b = copy.deepcopy((src or source_bodies())[row["source_id"]])
    b["reasoning"] = {"effort": EFFORT[row["arm"]]}
    b["max_tokens"] = int(row["L"])
    return b


def make_row(kind, sid, arm, L, src):
    t, ends, m, cue = parse_source_id(sid)
    return dict(id=f"e114|{kind}-{arm}|{t}|{ends}|{m}|2={cue}", kind=kind, task=t, ends=ends, cues=f"2={cue}", model=m, arm=arm, L=int(L),
                temp=0, source_id=sid, prompt=src[sid]["messages"][0]["content"])


def smoke_contexts(a=None):
    """6 distinct dice and 6 distinct places contexts in seeded hash order (seed 114): distinct endpoint pairs, and distinct cue values where
    possible (a first pass requires both new; a second pass relaxes the cue). Never uses answers, correctness or preference."""
    out = []
    for t in TASKS:
        cs = sorted([c for c in contexts(a) if c[0] == t], key=lambda c: sha(f"{SEED}|{c[0]}|{c[1]}|{c[2]}".encode()))
        pick = []
        for need_cue in (True, False):
            for c in cs:
                if len(pick) == N_SMOKE:
                    break
                if c in pick or c[1] in {p[1] for p in pick} or (need_cue and c[2] in {p[2] for p in pick}):
                    continue
                pick.append(c)
        out += pick
    return out


def smoke_rows(kind="smoke1", L=None, models=MODELS, a=None):
    """Both arms for every smoke context and model. L: an int, or {model: int}."""
    src = source_bodies(a)
    rs = []
    for (t, e, c) in smoke_contexts(a):
        for m in models:
            sid = f"e111|s2|{t}|{e}|{m}|F_hidden|2={c}"
            Lm = (L or L_SMOKE1) if not isinstance(L, dict) else L[m]
            for arm in ARMS:
                rs.append(make_row(kind, sid, arm, Lm, src))
    rng = random.Random(f"{SEED}-{kind}")
    pairs = [rs[i:i + 2] for i in range(0, len(rs), 2)]
    rng.shuffle(pairs)
    out = []
    for p in pairs:
        if rng.random() < 0.5:
            p = p[::-1]
        out += p
    return [dict(r, block=n // BLOCK + 1) for n, r in enumerate(out)]


def main_rows(settings, a=None):
    """All archived forward Hidden contexts for every eligible (model, task), both arms at L[model]. Dice blocks first, then places; within
    a task, (context, model) pairs in seeded random order, the two arms adjacent in random order, blocks of 96 rows (48 whole pairs)."""
    src = source_bodies(a)
    out, block0 = [], 0
    for t in TASKS:
        sids = sorted(s for s in src if parse_source_id(s)[0] == t and f"{parse_source_id(s)[2]}|{t}" in settings["eligible"])
        rng = random.Random(f"{SEED}-main-{t}")
        rng.shuffle(sids)
        rs = []
        for s in sids:
            m = parse_source_id(s)[2]
            p = [make_row("main", s, arm, settings["L"][m], src) for arm in ARMS]
            rs += p[::-1] if rng.random() < 0.5 else p
        rs = [dict(r, block=block0 + n // BLOCK + 1) for n, r in enumerate(rs)]
        block0 = rs[-1]["block"] if rs else block0
        out += rs
    return out


def worst_call_usd(row):
    """Worst case for one attempt: 1,000 prompt tokens and the full ceiling L at the route's ceiling prices (DeepSeek's peak rate)."""
    pi, po = X.ROUTES[row["model"]]["price_ceiling"]
    return (PROMPT_BOUND * pi + int(row["L"]) * po) / Decimal(1_000_000)


def quality_cell(r):
    return (r["model"], r["task"], r["arm"])


# ---------------- reasoning-trace coding (frozen before main; descriptive only) ----------------
TRACE_N = 20


def code_trace(text, task, step1, cue, last):
    """Rule-based descriptive code of a returned reasoning text: 'enumerated' (commits to exactly one specific step-3 value and mentions
    step 4), 'jumped' (discusses step 4 without committing to any step-3 value), 'other' (several candidate step-3 values, no step-4
    discussion, or empty). A step-3 commitment is '<unit> 3 is/=/:/would be <option>' or a written five-step sequence that starts with the
    given first step and cue and ends with the given last step. Returns (code, committed step-3 values)."""
    if not text or not text.strip():
        return "other", []
    u = F.UNIT[task]
    opts = "|".join(OPTIONS[task])
    low = text.lower()
    s3 = re.findall(rf"\b{u}\s*3\b[^\n.]{{0,30}}?(?:is|=|:|->|would be|could be|be)\s*\**\s*(?:the\s+)?\b({opts})\b", low)
    seq = re.findall(rf"\b{re.escape(step1)}\s*,\s*{re.escape(cue)}\s*,\s*({opts})\s*,\s*({opts})\s*,\s*{re.escape(last)}\b", low)
    s3 = list(dict.fromkeys(s3 + [x[0] for x in seq]))
    s4 = re.search(rf"\b{u}\s*4\b", low) or seq
    if len(s3) == 1 and s4:
        return "enumerated", s3
    if not s3 and s4:
        return "jumped", s3
    return "other", s3


# ---------------- estimate ----------------
def estimate_from_usage(usage, counts):
    """usage: {(model, task, arm): mean billed cost per call}; counts: {(model, task, arm): rows}."""
    return float(round(sum(Decimal(str(usage[k])) * n for k, n in counts.items()), 4))

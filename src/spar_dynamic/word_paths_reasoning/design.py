"""Experiment 116 (Word Paths with high reasoning, trimmed: T1 and T0 only) design.

Written from docs/handoffs/SPAR_Exp116_Word_Paths_High_Reasoning_Trimmed_Handoff.md.

Every main request is the exact archived Exp108 T1 or T0 request body (bodies_stage2.jsonl, read at the pinned commit), changed only in
"reasoning" ({"effort": "none"} Off, {"effort": "high"} High) and "max_tokens" (L = 32,768 for both arms of every model). Model, message,
provider pinning (order/only, no fallbacks, require_parameters), temperature 0, usage and the absence of a seed are unchanged.

Stages
  smoke   3 pilot-menu displays (outside the 22 main menus) with a synthetic seeded cue, rendered with the Exp108 prompt code
          x 3 models x 2 formats x 2 arms                                                                                    36
  main    every valid Exp108 G key (657) x 2 formats (T1, T0) x 2 arms                                                    2,628

Scoring targets are the 657 archived Exp108 Stage 1 G paths (reasoning off, temperature 0). No new ground truth, menus or cross-model calls.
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

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as R
from spar_dynamic.word_paths_confirm import reference as Q
from spar_dynamic.word_paths_hidden_step import reference as H

REPO = X.REPO
TAG = "SPAR_EXP116_WORD_PATHS_HIGH_REASONING_v1"
EXP = REPO / "track1_self_prediction" / "116_2026-12-30_word_paths_high_reasoning"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp116_Word_Paths_High_Reasoning_Trimmed_Handoff.md"
PIN = "e3cc352369f27f8d118b31b848937858d3099eff"   # HEAD at the start of Exp116 (holds the final Exp108 archive)
E108 = "track1_self_prediction/108_2026-12-27_word_paths_confirm"
SRC = dict(key=f"{E108}/scoring_key.csv", bodies2=f"{E108}/bodies_stage2.jsonl", manifest2=f"{E108}/manifest_stage2.json",
           design2=f"{E108}/design_stage2.csv", rows=f"{E108}/results/e108_rows.csv", responses=f"{E108}/results/e108_responses.csv",
           summary=f"{E108}/results/summary.json", calls=f"{E108}/raw/calls.jsonl", inputs=f"{E108}/inputs_sha256.json",
           prompts=f"{E108}/prompts_frozen.md")
PREFIX = "e116|"
SEED = 11601
MODELS = tuple(R.MODELS)                 # D, G, K
MENUS = tuple(Q.MENUS)                   # the 22 Exp108 menus
FORMATS = ("T1", "T0")
ARMS = ("off", "high")
EFFORT = {"off": "none", "high": "high"}
L = 32768
N_SMOKE = 3
WORKERS = 8
BLOCK = 96
TIMEOUT_S = 1800
PROMPT_BOUND = 1000                      # tokens; the longest T0 prompt is under 800 characters
CAP_USD = Decimal("60")                  # Chris, 2026-12-30: "double the spending limit" (handoff proposed $30)
STATUS_DONE = "AWAITING_116_REVIEW"
LABEL = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
FOCAL = "K"
N_EXPECTED = dict(keys=657, D=220, G=220, K=217, bodies=1314, main=2628, smoke=36, kimi_pairs=101, kimi_pairs_D=53, kimi_pairs_G=48,
                  kimi_units=88, kimi_menus=22, kimi_t0_pairs=43)
# quality monitoring (non-accuracy), prespecified
MIN_VALID = 0.75          # a legal word at the requested level (status ok or off_branch, label-tolerant), cell with >= 20 completed rows
MIN_DONE_FOR_VALID = 20   # (Exp108 Off: DeepSeek T1 was 93% valid, so 90% would halt on ordinary Off behaviour)
MAX_LENGTH_STOPS = 3
MIN_REASONING_SHARE = 0.5
NEAR_CAP_SHARE = 0.90
MIN_HEADROOM = 512
digest = X.digest


# ---------------- pinned archive ----------------
def pin():
    return PIN


def pinned_bytes(rel, commit=None):
    r = subprocess.run(["git", "show", f"{commit or pin()}:{rel}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"cannot read {rel} at {commit or pin()}: {r.stderr.decode(errors='replace')[:200]}")
    return r.stdout


def sha(b):
    return hashlib.sha256(b).hexdigest()


_CACHE = {}


def archive():
    if "a" in _CACHE:
        return _CACHE["a"]
    raw = {k: pinned_bytes(v) for k, v in SRC.items()}
    rd = lambda k: list(csv.DictReader(io.StringIO(raw[k].decode("utf-8"))))
    jl = lambda k: [json.loads(x) for x in raw[k].decode("utf-8").splitlines() if x.strip()]
    lf = {k: digest(v.decode("utf-8").replace("\r\n", "\n")) for k, v in raw.items()}
    a = dict(hashes={SRC[k]: sha(v) for k, v in raw.items()}, lf_digest={SRC[k]: v for k, v in lf.items()}, key=rd("key"),
             bodies2=jl("bodies2"), rows=rd("rows"), responses=rd("responses"), summary=json.loads(raw["summary"]),
             inputs108=json.loads(raw["inputs"]), calls=jl("calls"))
    _CACHE["a"] = a
    return a


def bank():
    return X.bank()


def keys(a=None):
    """{(menu, order, model): (place, thing, type)} for every valid Exp108 G key."""
    a = a or archive()
    return {(r["menu"], int(r["order"]), r["model"]): (r["place"], r["thing"], r["type"]) for r in a["key"] if r["status"] == "ok"}


def sid(m, o, d, c):
    return f"e108|{m}|{o:02d}|{d}|{c}"


def source_bodies(a=None):
    """{source id: body}: the archived Exp108 T1/T0 bodies of every valid key, plus the smoke bodies (rendered with the same code)."""
    if "src" in _CACHE:
        return _CACHE["src"]
    a = a or archive()
    k = keys(a)
    want = {sid(m, o, d, c) for (m, o, d) in k for c in FORMATS}
    out = {j["id"]: j["body"] for j in a["bodies2"] if j["id"] in want}
    for r in smoke_units():
        for c in FORMATS:
            out[r["sid"][c]] = X.request_body(dict(model=r["model"], prompt=r["prompt"][c], temp=0))
    _CACHE["src"] = out
    return out


# ---------------- smoke units ----------------
def smoke_units():
    """3 pilot-menu displays (distinct menus, seeded hash order, seed 11601), each with a synthetic seeded cue (a place and a thing under
    it), the same for all three models. Prompts come from the Exp108 prompt code (Q.prompts). Pilot menus are outside the main sample."""
    b = bank()
    ms = sorted(R.PILOT, key=lambda m: sha(f"{SEED}|smoke|{m}".encode()))[:N_SMOKE]
    out = []
    for m in ms:
        o = sorted(R.ORDERS, key=lambda o: sha(f"{SEED}|smoke|{m}|{o}".encode()))[0]
        p = sorted(b[m], key=lambda x: sha(f"{SEED}|p|{m}|{x}".encode()))[0]
        t = sorted(b[m][p], key=lambda x: sha(f"{SEED}|t|{m}|{x}".encode()))[0]
        q = Q.prompts(b, m, o, p, t)
        for d in MODELS:
            out.append(dict(menu=m, order=o, model=d, cue=(p, t), prompt={c: q[c] for c in FORMATS},
                            sid={c: f"smoke|{m}|{o:02d}|{d}|{c}" for c in FORMATS}))
    return out


# ---------------- parsing (frozen before any paid call) ----------------
LABEL_RE = re.compile(r"type\s*:\s*([a-z]+)\.?", re.I)


def valid_reply(rec):
    return rec is not None and rec.get("finish_reason") == "stop" and not rec.get("refusal") and isinstance(rec.get("content"), str)


def strict(rec, row, target, b=None):
    """The unmodified Exp108 evaluator (Q.evaluate -> 107d H.evaluate in T1/T0 mode): (answer tuple or None, status, hit)."""
    b = b or bank()
    return Q.evaluate(rec, dict(menu=row["menu"], cond=row["cond"]), b, tuple(target))


def tolerant(rec, row, target, b=None):
    """(answer, status, hit, rescued). Strict first. If strict rejects the reply's format, the narrow, symmetric label exception: the whole
    visible content, outer whitespace stripped, is exactly 'Type: <word>' (case-insensitive, optional final period); the word is then
    scored by the same strict evaluator. Nothing else is rescued."""
    ans, st, hit = strict(rec, row, target, b)
    if st != "format":
        return ans, st, hit, False
    m = LABEL_RE.fullmatch((rec.get("content") or "").strip())
    if not m:
        return ans, st, hit, False
    ans2, st2, hit2 = strict(dict(rec, content=m.group(1)), row, target, b)
    return ans2, st2, hit2, True


def status(rec, row, target=None, b=None):
    """Parsed outcome of one record under both parsers. Reasoning is never parsed. Shape-valid = a legal word at the requested level."""
    if rec is None or rec.get("missing"):
        return dict(tol=None, tol_status="unresolved", tol_hit=None, strict=None, strict_status="unresolved", strict_hit=None, rescued=False)
    tgt = target or row.get("target")
    a1, s1, h1 = strict(rec, row, tgt, b)
    a2, s2, h2, resc = tolerant(rec, row, tgt, b)
    return dict(tol=a2[0] if a2 else None, tol_status=s2, tol_hit=h2, strict=a1[0] if a1 else None, strict_status=s1, strict_hit=h1,
                rescued=resc)


def shape_valid(st):
    return st in ("ok", "off_branch")


# ---------------- rows ----------------
def body_of(row, src=None):
    b = copy.deepcopy((src or source_bodies())[row["source_id"]])
    b["reasoning"] = {"effort": EFFORT[row["arm"]]}
    b["max_tokens"] = int(row["L"])
    return b


def make_row(kind, m, o, d, c, arm, source_id, prompt, target):
    return dict(id=f"e116|{kind}-{arm}|{m}|{o:02d}|{d}|{c}", kind=kind, menu=m, order=o, model=d, cond=c, arm=arm, L=L, temp=0,
                source_id=source_id, target=list(target), prompt=prompt)


def smoke_rows():
    rs = []
    for u in smoke_units():
        p, t = u["cue"]
        tgt = (p, t, bank()[u["menu"]][p][t][0])     # placeholder target for parsing only; smoke answers are never scored
        for c in FORMATS:
            pair = [make_row("smoke", u["menu"], u["order"], u["model"], c, a, u["sid"][c], u["prompt"][c], tgt) for a in ARMS]
            rs.append(pair)
    rng = random.Random(f"{SEED}-smoke")
    rng.shuffle(rs)
    out = []
    for p in rs:
        out += p[::-1] if rng.random() < 0.5 else p
    return [dict(r, block=1) for r in out]


def main_rows(a=None):
    """Every valid key x T1/T0 x Off/High. The 1,314 (unit, format) pairs go into six queues (model x format), each in seeded random order
    (seed 11601); the dispatch order cycles through the six queues, in a freshly seeded order each cycle, taking one pair from each
    non-empty queue; the two arms of a pair are adjacent in seeded random order. Blocks of 96 rows (48 whole pairs)."""
    a = a or archive()
    k = keys(a)
    src = source_bodies(a)
    rng = random.Random(f"{SEED}-main")
    queues = {}
    for d in MODELS:
        for c in FORMATS:
            us = sorted(u for u in k if u[2] == d)
            rng.shuffle(us)
            queues[d, c] = us
    order = []
    while any(queues.values()):
        names = sorted(queues)
        rng.shuffle(names)
        for n in names:
            if queues[n]:
                order.append((queues[n].pop(), n[1]))
    out = []
    for (m, o, d), c in order:
        s = sid(m, o, d, c)
        pair = [make_row("main", m, o, d, c, arm, s, src[s]["messages"][0]["content"], k[m, o, d]) for arm in ARMS]
        out += pair[::-1] if rng.random() < 0.5 else pair
    return [dict(r, block=n // BLOCK + 1) for n, r in enumerate(out)]


def worst_call_usd(row):
    pi, po = X.ROUTES[row["model"]]["price_ceiling"]
    return (PROMPT_BOUND * pi + int(row["L"]) * po) / Decimal(1_000_000)


def quality_cell(r):
    return (r["model"], r["cond"], r["arm"])


# ---------------- lightweight trace diagnostic (frozen before main; descriptive mention counts) ----------------
SEL = r"(?:pick|picks|picking|choose|chooses|choosing|chose|select|selects|selecting|go with|going with|opt for|settle on|land on)"
ARROW = r"\s*(?:,|->|→|>|=>|then|and then)\s*"


def strip_menu(text, menu):
    """Remove quoted menu material: lines that hold a 'thing: a, b, c' listing or are a bare place name, and any line that repeats a menu
    line verbatim. What remains is the model's own discussion."""
    lines = []
    listing = re.compile(r"^\s*[-*•]?\s*\**\s*[a-z]+\s*\**\s*:\s*[a-z]+\s*,\s*[a-z]+\s*,\s*[a-z]+\s*\.?\s*$", re.I)
    menu_lines = {p for p in menu} | {f"{h}: {', '.join(v)}" for p in menu for h, v in menu[p].items()}
    for ln in text.splitlines():
        s = ln.strip().lower()
        if not s or listing.match(s) or s in menu_lines or s.strip("*-• ") in menu:
            continue
        lines.append(s)
    return "\n".join(lines)


def trace_code(text, menu, place, final_type):
    """Deterministic diagnostic of one High T1 trace (place given). Returns dict of mention counts:
    things: legal things under the given place that are mentioned outside quoted menu lines;
    thing_before_type: some such thing is mentioned before the first mention of the final answer type;
    multiple: two or more of the place's things are mentioned;
    selected: things that appear in an explicit selection ('pick/choose/go with ... <thing>' within 25 characters) or an explicit sequence
      '<place>, <thing>, <type>' / '<place> -> <thing> -> <type>' / '<thing>: <type>'-free arrow form;
    unique_selected: exactly one selected thing (the identifiable explicit thing), else None.
    These are mention counts in returned text, not measurements of computation."""
    if not text or not text.strip():
        return dict(empty=True, things=[], thing_before_type=False, multiple=False, selected=[], unique_selected=None)
    t = strip_menu(text, menu)
    things = list(menu[place])
    pos = {h: m.start() for h in things for m in [re.search(rf"\b{h}s?\b", t)] if m}
    ty = re.search(rf"\b{re.escape(final_type)}\b", t) if final_type else None
    sel = set()
    for h in things:
        if re.search(rf"\b{SEL}\b[^\n.]{{0,25}}?\b{h}s?\b", t) or re.search(rf"\b{place}{ARROW}{h}s?{ARROW}[a-z]+\b", t):
            sel.add(h)
    return dict(empty=False, things=sorted(pos), thing_before_type=bool(pos) and ty is not None and min(pos.values()) < ty.start(),
                multiple=len(pos) >= 2, selected=sorted(sel), unique_selected=next(iter(sel)) if len(sel) == 1 else None)

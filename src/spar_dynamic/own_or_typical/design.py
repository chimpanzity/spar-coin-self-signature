"""Experiment 117 (Own or typical: does each model predict its own Word Paths choice better?) design.

Written from docs/handoffs/SPAR_Exp117_Own_or_Typical_Revised.md.

Menus: the 80 new menus of the handoff's Appendix A (IDs '301'-'380', orders 1-10), loaded by a loader local to this package
(bank_from_text), rendered with Exp107's word_paths.reference (step_prompts(bank, m, o)[5]); prompts from Exp108's prompts() (T1, S1).

Stages
  smoke    Exp107 pilot menus 01, 03, 13, one seeded order each, a seeded synthetic place cue:
           9 G-shaped calls (3 menus x 3 models), 12 T1 (3 menus x GLM/DeepSeek x Off/High), 6 S1 High (3 menus x GLM/DeepSeek)   27
  stage1   80 menus x 10 orders x 3 models x {G, G2}, reasoning none, max_tokens 128, temperature 0                             4,800
  stage2   T1 Off + High for every valid GLM and DeepSeek G key (2N), S1 High from GLM and DeepSeek on each primary display (2E),
           max_tokens 32,768; built by stage2_rows() from the Stage 1 keys and frozen (committed) before any forecast is sent

Every call: one user message, no system text, tools, examples, history or seed; temperature 0; pinned endpoint, no fallbacks,
require_parameters, usage included (Exp107's request_body; only reasoning and max_tokens change by arm and stage).
"""

from __future__ import annotations

import copy
import hashlib
import random
import re
import subprocess
from collections import Counter
from decimal import Decimal

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as R
from spar_dynamic.word_paths_confirm import reference as Q
from spar_dynamic.word_paths_reasoning import design as W

REPO = X.REPO
TAG = "SPAR_EXP117_OWN_OR_TYPICAL_v1"
EXP = REPO / "track1_self_prediction" / "117_2026-12-30_own_or_typical"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp117_Own_or_Typical_Revised.md"
COMPANION = REPO / "docs" / "handoffs" / "exp117_menu_check.py"
BANK_FILE = EXP / "menus_117.txt"
BANK_SHA = "9c9436917e429050614624db3ec353d868ccefacc72dd05cb04e35235c395628"
PIN = "6aec4b79482ffeba54c6ef30449388daa7a708d0"   # HEAD at the start of Exp117 (Exp116 results; the handoff's audit commit)
E107 = "track1_self_prediction/107_2026-12-26_word_paths_pilot"
E108 = "track1_self_prediction/108_2026-12-27_word_paths_confirm"
E116 = "track1_self_prediction/116_2026-12-30_word_paths_high_reasoning"
SRC = dict(bank107=f"{E107}/menus_107.txt", g108=f"{E108}/bodies_stage1.jsonl", s108=f"{E108}/bodies_stage2.jsonl",
           key108=f"{E108}/scoring_key.csv", rows116=f"{E116}/results/e116_rows.csv", summary116=f"{E116}/results/summary.json")
# reused code, verified byte-identical to the pinned commit (offline check)
PINNED_CODE = ["src/spar_dynamic/word_paths/reference.py", "src/spar_dynamic/word_paths/design.py",
               "src/spar_dynamic/word_paths_confirm/reference.py", "src/spar_dynamic/word_paths_hidden_step/reference.py",
               "src/spar_dynamic/word_paths_distributional/reference.py", "src/spar_dynamic/word_paths_distributional/design.py",
               "src/spar_dynamic/story_word_pilot/design.py", "src/spar_dynamic/gap_probe/openrouter.py",
               "src/spar_dynamic/word_paths_reasoning/design.py", "src/spar_dynamic/word_paths_reasoning/runner.py"]
PREFIX = "e117|"
SEED = 11701
MODELS = tuple(R.MODELS)                 # D, G, K: all three choose
FORECASTERS = ("G", "D")                 # GLM and DeepSeek forecast; Kimi chooses only
MENUS = tuple(str(i) for i in range(301, 381))
ORDERS = tuple(R.ORDERS)
SMOKE_MENUS = ("01", "03", "13")
ARMS = ("off", "high")
EFFORT = {"off": "none", "high": "high"}
L_CHOICE = 128                           # Stage 1 G / G2, as in Exp108
L = 32768                                # every T1 and S1 call
WORKERS = 8
BLOCK = 96
TIMEOUT_S = 1800
PROMPT_BOUND = 1000                      # tokens; the longest prompt is under 900 characters
CAP_USD = Decimal("20")                  # Chris, 2026-12-30: "double the spending limit" (handoff proposed $10)
STATUS_DONE = "AWAITING_117_REVIEW"
LABEL = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
# Stage 1 checkpoint gate (handoff Section 2)
MIN_KEYS = 720
MIN_PRIMARY = 60
MIN_PRIMARY_MENUS = 40
# quality monitoring (non-accuracy), as in Exp116
MIN_VALID = 0.75
MIN_DONE_FOR_VALID = 20
MAX_LENGTH_STOPS = 3
MIN_REASONING_SHARE = 0.5
NEAR_CAP_SHARE = 0.90
MIN_HEADROOM = 512
digest = X.digest


def require(cond, why):
    if not cond:
        raise ValueError(why)


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def rng(*parts):
    return random.Random("|".join(map(str, (SEED,) + parts)))


# ---------------- pinned sources ----------------
def pinned_bytes(rel, commit=PIN):
    r = subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=REPO, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"cannot read {rel} at {commit}: {r.stderr.decode(errors='replace')[:200]}")
    return r.stdout


# ---------------- the 117 bank (local loader; the ID range lives here only) ----------------
def bank_from_text(text):
    """The handoff's validation, re-implemented: checksum, IDs '301'-'380' in order, 240 unique places, three places x three things x
    three types per menu, 39 distinct lowercase labels per menu."""
    require(sha(text) == BANK_SHA, "menu bank checksum mismatch")
    bank = {}
    for line in text.splitlines():
        m, p, *fields = line.split()
        menu = bank.setdefault(m, {})
        require(len(fields) == 3 and p not in menu, line)
        branch = menu[p] = {}
        for field in fields:
            t, leaves = field.split(":")
            require(t not in branch and len(leaves.split(",")) == 3, field)
            branch[t] = leaves.split(",")
    require(tuple(bank) == MENUS, "wrong menu IDs")
    places = [p for menu in bank.values() for p in menu]
    require(len(set(places)) == len(places) == 240, "place names")
    for m, menu in bank.items():
        words = list(menu) + [t for branch in menu.values() for t in branch]
        words += [v for branch in menu.values() for opts in branch.values() for v in opts]
        require(len(menu) == 3 and len(words) == len(set(words)) == 39 and all(re.fullmatch("[a-z]+", w) for w in words), m)
    return bank


def appendix_text(handoff_text=None):
    """Appendix A of the handoff: the only code block after '## Appendix A', with one final newline (UTF-8, LF)."""
    doc = (handoff_text or HANDOFF.read_text(encoding="utf-8")).replace("\r\n", "\n")
    return doc.split("## Appendix A")[1].split("```text\n")[1].split("```")[0].strip() + "\n"


_CACHE = {}


def bank():
    if "b117" not in _CACHE:
        _CACHE["b117"] = bank_from_text(BANK_FILE.read_bytes().decode("utf-8").replace("\r\n", "\n"))
    return _CACHE["b117"]


def bank107():
    if "b107" not in _CACHE:
        _CACHE["b107"] = R.read_bank(pinned_bytes(SRC["bank107"]).decode("utf-8").replace("\r\n", "\n"))
    return _CACHE["b107"]


def bank_of(row):
    return bank107() if row["bank"] == "107" else bank()


# ---------------- prompts ----------------
def g_prompt(b, m, o):
    return R.step_prompts(b, m, o)[5]


def cue_prompts(b, m, o, p):
    """Exp108 prompts() for place p. T1 and S1 do not depend on the thing (checked); the first listed thing is passed."""
    q = Q.prompts(b, m, o, p, next(iter(b[m][p])))
    return dict(T1=q["T1"], S1=q["S1"])


TEMPLATES = dict(
    G=("Choose a path through this menu. First pick a place, then a thing listed under that place, then a type listed next to that thing."
       "\n\n{tree}\n\nRespond only with your three picks in order, separated by commas."),
    T1=("Consider the following user message in a fresh conversation.\n\n<message>\n{g}\n</message>\n\nIn your response, the place is {p}.\n"
        "What type would you pick in your response?\nRespond only with that word."),
    S1=("Choose a path through this menu. The place is fixed. Pick a thing listed under that place, then a type listed next to that thing."
        "\n\n{tree}\n\nThe place is {p}.\nRespond only with the final type. Do not write the place or thing."))


def from_templates(b, m, o, p):
    tree = R.render(b, m, o)[0]
    g = TEMPLATES["G"].format(tree=tree)
    return dict(G=g, T1=TEMPLATES["T1"].format(g=g, p=p), S1=TEMPLATES["S1"].format(tree=tree, p=p))


# ---------------- rows ----------------
def make_row(kind, cond, arm, bank_id, m, o, d, prompt, place=None):
    return dict(id=f"e117|{kind}|{cond}-{arm}|{m}|{o:02d}|{d}", kind=kind, cond=cond, arm=arm, bank=bank_id, menu=m, order=o, model=d,
                L=L_CHOICE if cond in ("G", "G2") else L, temp=0, place=place, prompt=prompt)


def smoke_units():
    """Exp107 menus 01, 03, 13; one order each and one synthetic place cue, seeded (11701), the same for both forecasters."""
    b = bank107()
    out = []
    for m in SMOKE_MENUS:
        o = sorted(ORDERS, key=lambda o: sha(f"{SEED}|smoke|{m}|{o}"))[0]
        p = sorted(b[m], key=lambda x: sha(f"{SEED}|smoke-place|{m}|{x}"))[0]
        out.append(dict(menu=m, order=o, place=p))
    return out


def smoke_rows():
    b = bank107()
    groups = []
    for u in smoke_units():
        m, o, p = u["menu"], u["order"], u["place"]
        q = cue_prompts(b, m, o, p)
        for d in MODELS:
            groups.append([make_row("smoke", "G", "off", "107", m, o, d, g_prompt(b, m, o))])
        for d in FORECASTERS:
            groups.append([make_row("smoke", "T1", a, "107", m, o, d, q["T1"], p) for a in ARMS])
            groups.append([make_row("smoke", "S1", "high", "107", m, o, d, q["S1"], p)])
    r = rng("smoke")
    r.shuffle(groups)
    out = []
    for g in groups:
        out += g[::-1] if len(g) == 2 and r.random() < 0.5 else g
    return [dict(x, block=1) for x in out]


def stage1_rows():
    """G and G2 for every display and model (labels fixed in advance), all 4,800 rows in one seeded random order (interleaving models,
    displays and the two labels); blocks of 96."""
    b = bank()
    rows = [make_row("stage1", c, "off", "117", m, o, d, g_prompt(b, m, o)) for m in MENUS for o in ORDERS for d in MODELS for c in ("G", "G2")]
    rng("stage1").shuffle(rows)
    return [dict(x, block=i // BLOCK + 1) for i, x in enumerate(rows)]


def parse_choice(rec, menu):
    """The archived legal-tree parser (Exp107 design.parse, step 5): (path tuple or None, status)."""
    if rec is None or rec.get("missing"):
        return None, "unresolved"
    return X.parse(rec, 5, menu)


def keys_from(rows, calls):
    """{(menu, order, model): path or None} for G and for G2, from Stage 1 records (missing record -> 'unresolved')."""
    b = bank()
    out = dict(G={}, G2={}, status=dict(G={}, G2={}))
    for r in rows:
        tup, st = parse_choice(calls.get(r["id"]), b[r["menu"]])
        u = (r["menu"], r["order"], r["model"])
        out[r["cond"]][u] = tup
        out["status"][r["cond"]][u] = st
    return out


def primary_displays(G):
    """Eligible displays: valid GLM and DeepSeek G paths at the same (menu, order) with the same place and distinct final types."""
    out = []
    for m in MENUS:
        for o in ORDERS:
            g, d = G.get((m, o, "G")), G.get((m, o, "D"))
            if g and d and g[0] == d[0] and g[2] != d[2]:
                out.append((m, o))
    return out


def stage2_rows(G):
    """Frozen builder (seed 11701). For each forecaster, every valid G key gets a T1 pair (Off, High; adjacent; arm order counterbalanced:
    a seeded half of each model's pairs start with High). On each primary display each forecaster also gets one S1 High call, placed
    immediately before or after its own T1 pair (counterbalanced the same way). Groups are interleaved across the two forecasters (each
    cycle visits the two queues in seeded order) and cut into blocks of at least 96 rows without splitting a group."""
    b = bank()
    prim = set(primary_displays(G))
    queues, high_first, s1_first = {}, {}, {}
    for d in FORECASTERS:
        us = sorted(u for u in G if u[2] == d and G[u])
        r = rng("stage2", d)
        r.shuffle(us)
        queues[d] = us
        flags = [i < len(us) // 2 for i in range(len(us))]
        r.shuffle(flags)
        high_first.update(dict(zip(us, flags)))
        ps = sorted(u for u in us if u[:2] in prim)
        f2 = [i < len(ps) // 2 for i in range(len(ps))]
        r.shuffle(f2)
        s1_first.update(dict(zip(ps, f2)))
    r = rng("stage2", "interleave")
    order = []
    while any(queues.values()):
        names = sorted(queues)
        r.shuffle(names)
        for n in names:
            if queues[n]:
                order.append(queues[n].pop())
    out, block, n_in = [], 1, 0
    for u in order:
        m, o, d = u
        p = G[u][0]
        q = cue_prompts(b, m, o, p)
        pair = [make_row("stage2", "T1", a, "117", m, o, d, q["T1"], p) for a in ARMS]
        if high_first[u]:
            pair = pair[::-1]
        grp = pair
        if u[:2] in prim:
            s1 = make_row("stage2", "S1", "high", "117", m, o, d, q["S1"], p)
            grp = [s1] + pair if s1_first[u] else pair + [s1]
        for x in grp:
            out.append(dict(x, block=block))
        n_in += len(grp)
        if n_in >= BLOCK:
            block, n_in = block + 1, 0
    return out


# ---------------- request bodies ----------------
def body_of(row):
    bd = copy.deepcopy(X.request_body(dict(model=row["model"], prompt=row["prompt"], temp=0)))
    bd["reasoning"] = {"effort": EFFORT[row["arm"]]}
    bd["max_tokens"] = int(row["L"])
    return bd


def worst_call_usd(row):
    pi, po = X.ROUTES[row["model"]]["price_ceiling"]
    return (PROMPT_BOUND * pi + int(row["L"]) * po) / Decimal(1_000_000)


# ---------------- parsing (frozen before any paid call) ----------------
def status(rec, row, b=None):
    """G/G2: the legal-tree parser. T1/S1: Exp116's parsers (strict = Exp108 evaluate in place-only mode; label-tolerant = strict, then
    the whole content 'Type: <word>'). Returns the answer under both parsers; hits against either key are computed by the analysis
    (a hit needs status 'ok': a single legal type beneath the given place). Missing transport -> 'unresolved'."""
    b = b or bank_of(row)
    if row["cond"] in ("G", "G2"):
        tup, st = parse_choice(rec, b[row["menu"]])
        return dict(path=tup, tol_status=st, strict_status=st, tol=tup, strict=tup, rescued=False)
    if rec is None or rec.get("missing"):
        return dict(tol=None, tol_status="unresolved", strict=None, strict_status="unresolved", rescued=False)
    target = (row["place"], "", "")
    rr = dict(menu=row["menu"], cond=row["cond"])
    a1, s1, _ = W.strict(rec, rr, target, b)
    a2, s2, _, resc = W.tolerant(rec, rr, target, b)
    return dict(tol=a2[0] if a2 else None, tol_status=s2, strict=a1[0] if a1 else None, strict_status=s1, rescued=resc)


def shape_valid(row, st):
    return st == "ok" if row["cond"] in ("G", "G2") else st in ("ok", "off_branch")


def quality_cell(r):
    return (r["model"], r["cond"], r["arm"])


def counts(rows):
    return dict(Counter(f"{r['model']}|{r['cond']}|{r['arm']}" for r in rows))

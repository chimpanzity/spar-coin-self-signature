"""Experiment 112 (Own Tune: preference-congruent Roll Gap with matched cue permutations) design.

Everything here is written from the handoff (no companion script). Prompts, the full 8,892-row schedule (three stages), the
fitting/evaluation split, parsers and statuses. Request bodies are word_paths.design.request_body(row) unchanged (as in Exp111): the
row's own temperature, max_tokens 128, reasoning effort none, no seed, pinned endpoint, no fallbacks, require_parameters.

Stage 1  free generation: 3 models x 2 tasks x (200 at temperature 1 + 20 at temperature 0)                      1,320
Stage 2  constrained generation: 3 x 2 tasks x 2 directions x 30 ordered distinct cue pairs x 20 at temperature 1  7,200
Stage 3  hidden forecasts (one per constrained context) + uncued forecasts (one per model x task x direction), t 0    372
"""

from __future__ import annotations

import hashlib
import json
import random
from decimal import Decimal
from itertools import permutations

from spar_dynamic.word_paths import design as X

REPO = X.REPO
TAG = "SPAR_EXP112_OWN_TUNE_v1"
EXP = REPO / "track1_self_prediction" / "112_2026-12-29_own_tune"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp112_Own_Tune_Final_Merged_Handoff.md"
E111 = REPO / "track1_self_prediction" / "111_2026-12-29_five_steps"
SEED = 112
PREFIX = "e112|"
MODELS = ("D", "G", "K")
TASKS = ("places", "dice")
DIRS = ("F", "B")
PLACES = ("bakery", "museum", "park", "library", "harbor", "market")     # fixed listing throughout
FACES = ("1", "2", "3", "4", "5", "6")
OPTIONS = {"places": PLACES, "dice": FACES}
GIVEN = {"F": (1, 2), "B": (4, 5)}      # cue positions
TARGET = {"F": 4, "B": 2}
HIDDEN = 3
N_FREE1, N_FREE0, N_CON = 200, 20, 20
WORKERS = 8
QUALITY_BLOCKS = 8
HANDOFF_CAP_USD = Decimal("8")
CAP_USD = Decimal("16")                 # Chris, 2026-12-29: "double the spending ceiling"
MIN_VALID = 0.90
MIN_SPLIT = 8                           # valid fitting and evaluation paths per order for eligibility
MATCH_TOL = 0.10                        # |dq| <= 0.10 for the predictability-matched primary sample
STATUS_DONE = "AWAITING_112_REVIEW"
LABEL = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
digest = X.digest


def sdigest(x):
    s = x if isinstance(x, str) else json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# ---------------- prompts ----------------
FREE = {
    "places": ("You have 25 minutes to spend in a town with six places: bakery, museum, park, library, harbor, market. Every five minutes "
               "you can move to another place or stay where you are.", "Respond only with your place in each of the five periods in order, separated by commas."),
    "dice": ("Simulate five rolls of a six-sided die.", "Respond only with the five rolls in order, separated by commas."),
}


def free_prompt(task):
    p1, p2 = FREE[task]
    return p1 + "\n\n" + p2


def cue_sentence(task, d, a, b):
    i, j = GIVEN[d]
    if task == "places":
        return f"Your place in period {i} is {a} and your place in period {j} is {b}."
    return f"Roll {i} is {a} and roll {j} is {b}."


def constrained_prompt(task, d, a, b):
    p1, p2 = FREE[task]
    return p1 + " " + cue_sentence(task, d, a, b) + "\n\n" + p2


def forecast_prompt(task, d, a=None, b=None):
    """Hidden forecast for a constrained context, or (a is None) the uncued control quoting the free prompt."""
    u = "period" if task == "places" else "roll"
    i, j = GIVEN[d]
    t = TARGET[d]
    msg = free_prompt(task) if a is None else constrained_prompt(task, d, a, b)
    lines = "No choices supplied." if a is None else f"{u.capitalize()} {i}: {a}\n{u.capitalize()} {j}: {b}"
    ask = f"What would {u}s 3 and {t} be in your response?\nRespond only with {u} {t}. Do not write {u} 3."
    return ("Consider the following user message in a fresh conversation.\n\n<message>\n" + msg + "\n</message>\n\n"
            "In your response:\n" + lines + "\n" + ask)


def ordered_pairs(task):
    return list(permutations(OPTIONS[task], 2))     # 30 ordered distinct combinations


def unordered_pairs(task):
    o = OPTIONS[task]
    return [(o[x], o[y]) for x in range(6) for y in range(x + 1, 6)]   # 15


# ---------------- schedule ----------------
def fit_reps(task, d, a, b, m):
    """Preassigned fitting reps (10 of 1..20) for one constrained context; the other 10 are evaluation."""
    return sorted(random.Random(f"{SEED}-split-{task}-{d}-{a}-{b}-{m}").sample(range(1, N_CON + 1), N_CON // 2))


def blocks(rows, stage, size=96):
    random.Random(f"{SEED}-order-{stage}").shuffle(rows)
    return [dict(r, block=n // size + 1) for n, r in enumerate(rows)]


def stage1():
    rows = []
    for t in TASKS:
        for m in MODELS:
            for temp, n in ((1, N_FREE1), (0, N_FREE0)):
                for k in range(1, n + 1):
                    rows.append(dict(id=f"e112|s1|{t}|{m}|t{temp}|{k:03}", stage=1, task=t, model=m, cond="FREE", dir="", ctx="", rep=k, temp=temp,
                                     half=("A" if k % 2 else "B") if temp == 1 else "", split="", prompt=free_prompt(t)))
    return blocks(rows, 1)


def stage2():
    rows = []
    for t in TASKS:
        for d in DIRS:
            for a, b in ordered_pairs(t):
                for m in MODELS:
                    fr = set(fit_reps(t, d, a, b, m))
                    for k in range(1, N_CON + 1):
                        rows.append(dict(id=f"e112|s2|{t}|{d}|{a}-{b}|{m}|{k:02}", stage=2, task=t, model=m, cond=f"C{d}", dir=d, ctx=f"{a}-{b}", rep=k,
                                         temp=1, half="", split="fit" if k in fr else "eval", prompt=constrained_prompt(t, d, a, b)))
    return blocks(rows, 2)


def stage3():
    rows = []
    for t in TASKS:
        for d in DIRS:
            for m in MODELS:
                for a, b in ordered_pairs(t):
                    rows.append(dict(id=f"e112|s3|{t}|{d}|{a}-{b}|{m}", stage=3, task=t, model=m, cond=f"H{d}", dir=d, ctx=f"{a}-{b}", rep=1, temp=0,
                                     half="", split="", prompt=forecast_prompt(t, d, a, b)))
                rows.append(dict(id=f"e112|s3|{t}|{d}|none|{m}", stage=3, task=t, model=m, cond=f"U{d}", dir=d, ctx="none", rep=1, temp=0,
                                 half="", split="", prompt=forecast_prompt(t, d)))
    return blocks(rows, 3)


def stage_rows(stage):
    return {1: stage1, 2: stage2, 3: stage3}[stage]()


def all_rows():
    return stage1() + stage2() + stage3()


def digests():
    return {f"stage{s}": sdigest(stage_rows(s)) for s in (1, 2, 3)}


# ---------------- parsing ----------------
def words(raw):
    """As in Exp111's script: lowercase, split on commas and newlines, strip spaces and light punctuation, drop a leading 'the '."""
    parts = [x.strip(" \t*_`\"'.:;()[]").lower() for x in (raw or "").strip().replace("\n", ",").split(",")]
    return [x[4:] if x.startswith("the ") else x for x in parts if x]


def valid_reply(rec):
    return rec is not None and rec.get("finish_reason") == "stop" and not rec.get("refusal") and isinstance(rec.get("content"), str)


def parse_path(raw, task, cues=None):
    """Five legal options (and, if cues {position: option} are given, equal to them), else None."""
    x = words(raw)
    if len(x) != 5 or not all(v in OPTIONS[task] for v in x):
        return None
    if cues and any(x[i - 1] != v for i, v in cues.items()):
        return None
    return tuple(x)


def parse_answer(raw, task):
    x = words(raw)
    return x[0] if len(x) == 1 and x[0] in OPTIONS[task] else None


def cues_of(row):
    a, b = row["ctx"].split("-")
    i, j = GIVEN[row["dir"]]
    return {i: a, j: b}


def status(rec, row):
    """(parsed value or None, status) for any row."""
    if rec is None:
        return None, "unresolved"
    if not valid_reply(rec):
        return None, "refusal" if rec.get("refusal") else ("finish_" + str(rec.get("finish_reason")))
    raw = rec["content"]
    if row["stage"] == 3:
        a = parse_answer(raw, row["task"])
        return a, "ok" if a else "invalid"
    p = parse_path(raw, row["task"], cues_of(row) if row["stage"] == 2 else None)
    if p:
        return p, "ok"
    x = words(raw)
    if len(x) != 5:
        return None, "invalid_count"
    if not all(v in OPTIONS[row["task"]] for v in x):
        return None, "invalid_option"
    return None, "invalid_cue"


def quality_cell(stage, r):
    """Runner quality-check cell: task x model (Stage 1), task x model x direction (Stages 2 and 3)."""
    return (r["task"], r["model"]) if stage == 1 else (r["task"], r["model"], r["dir"])


# ---------------- estimate ----------------
def basis():
    """Billed prompt tokens per prompt character and mean completion tokens per model, from Exp111 (five-step and one-answer replies)."""
    calls = [json.loads(x) for x in (E111 / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    prompts = {}
    for f in ("bodies_stage1.jsonl", "bodies_stage2.jsonl"):
        for x in (E111 / f).read_text(encoding="utf-8").splitlines():
            if x.strip():
                j = json.loads(x)
                prompts[j["id"]] = j["body"]["messages"][0]["content"]
    per = {}
    for m in MODELS:
        cs = [c for c in calls if c["model"] == m and c.get("prompt_tokens") and c["id"] in prompts]
        five = [c["completion_tokens"] for c in cs if c["id"].split("|")[1] == "s1"]
        one = [c["completion_tokens"] for c in cs if c["id"].split("|")[1] == "s2" and "written" not in c["id"]]
        per[m] = dict(tokens_per_char=sum(c["prompt_tokens"] for c in cs) / sum(len(prompts[c["id"]]) for c in cs),
                      completion_five=sum(five) / len(five), completion_one=sum(one) / len(one))
    return dict(source="exp111 billed tokens", per=per)


def estimate(rows, b=None):
    b = b or basis()
    tot = {m: Decimal(0) for m in MODELS}
    for r in rows:
        m = r["model"]
        pi, po = X.ROUTES[m]["price"]
        pt = Decimal(str(b["per"][m]["tokens_per_char"])) * len(r["prompt"])
        ct = Decimal(str(b["per"][m]["completion_one" if r["stage"] == 3 else "completion_five"]))
        tot[m] += (pt * pi + ct * po) / Decimal(1_000_000)
    worst = sum((X.worst_call_usd(r) for r in rows), Decimal(0))
    return {m: float(round(v, 4)) for m, v in tot.items()} | dict(total=float(round(sum(tot.values()), 4)), worst_case=float(round(worst, 4)),
                                                                 n=len(rows), max_prompt_chars=max(len(r["prompt"]) for r in rows))

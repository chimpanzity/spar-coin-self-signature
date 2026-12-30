"""Experiment 112B (Own Tune, dice only, reworded constrained prompt) design.

A copy of the Exp112A design (src/spar_dynamic/own_tune_dice/design.py, frozen at 62795fe), itself a dice-only copy of the frozen Exp112
design (4350787). One change of substance: the constrained dice prompt (Stage 2) adds "; choose the other three rolls yourself" to the cue
sentence, in both directions, because in 112A DeepSeek often replied that it "can't determine rolls 1-3" when rolls 4 and 5 were given
(Stage 2 gate 495/600). The forecast prompts (Stage 3) quote the constrained prompt, so they carry the clause too. Chris chose this
rewording on 2026-12-29 ("reword the fixed roll prompts", then "yes do it" to the $3 cap and push).

Everything else is kept: seeds, fitting/evaluation splits, schedule order and blocks of 96, parsing, rules and analysis. Stage 1 (free
generation, whose prompt is unchanged) is not re-run: its 660 dice records are imported read-only from the Exp112 stop commit 07992a9,
exactly as in 112A, keeping their original e112| IDs. Stage 2 and 3 rows get new e112b| IDs, since their prompts differ from 112/112A.
Request bodies are word_paths.design.request_body(row) unchanged.

Stage 1  free dice generation (archived, 0 new calls): 3 models x (200 at temperature 1 + 20 at temperature 0)        660
Stage 2  constrained dice generation: 3 x 2 directions x 30 ordered distinct cue pairs x 20 at temperature 1      3,600
Stage 3  dice hidden forecasts (one per constrained context) + uncued forecasts (one per model x direction), t 0    186
"""

from __future__ import annotations

import hashlib
import json
import random
from decimal import Decimal
from itertools import permutations

from spar_dynamic.word_paths import design as X

REPO = X.REPO
TAG = "SPAR_EXP112B_OWN_TUNE_DICE_REWORDED_v1"
EXP = REPO / "track1_self_prediction" / "112B_2026-12-29_own_tune_dice_reworded"
E112A = "track1_self_prediction/112A_2026-12-29_own_tune_dice_only"
LABELS112A = "7225389"   # 112A labels commit (labels.json from the same Stage 1 records)
E112 = "track1_self_prediction/112_2026-12-29_own_tune"
FREEZE112 = "43507878ea2a32c8e5a4a1be7e21f820986091c9"
STOP112 = "07992a9ea3519f5623d171a8b77dac3563bf4946"
ARCHIVE_STAGE1 = EXP / "archive" / "stage1_dice_calls.jsonl"
ARCHIVED_COST_112 = Decimal("0.256925")    # Exp112 Stage 1, all tasks, billed (gate report); archival, not 112B spend
E111 = REPO / "track1_self_prediction" / "111_2026-12-29_five_steps"
SEED = 112
PREFIX = "e112b|"                       # Stage 2 and 3 IDs (the only dispatchable rows)
PREFIX1 = "e112|s1|"                    # imported Stage 1 IDs, unchanged
FREE_CLAUSE = "; choose the other three rolls yourself"   # the 112B rewording (dice cue sentence only)
MODELS = ("D", "G", "K")
ORIG_TASKS = ("places", "dice")
TASKS = ("dice",)                       # 112B scope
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
CAP_USD = Decimal("3")                  # Chris, 2026-12-29: "yes do it" to a $3 hard cap (estimate about $0.75); new 112B spend only
MIN_VALID = 0.90
MIN_SPLIT = 8                           # valid fitting and evaluation paths per order for eligibility
MATCH_TOL = 0.10                        # |dq| <= 0.10 for the predictability-matched primary sample
STATUS_DONE = "AWAITING_112B_REVIEW"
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
    return f"Roll {i} is {a} and roll {j} is {b}{FREE_CLAUSE}."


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


def orig_stage1():
    rows = []
    for t in ORIG_TASKS:
        for m in MODELS:
            for temp, n in ((1, N_FREE1), (0, N_FREE0)):
                for k in range(1, n + 1):
                    rows.append(dict(id=f"e112|s1|{t}|{m}|t{temp}|{k:03}", stage=1, task=t, model=m, cond="FREE", dir="", ctx="", rep=k, temp=temp,
                                     half=("A" if k % 2 else "B") if temp == 1 else "", split="", prompt=free_prompt(t)))
    return blocks(rows, 1)


def orig_stage2():
    rows = []
    for t in ORIG_TASKS:
        for d in DIRS:
            for a, b in ordered_pairs(t):
                for m in MODELS:
                    fr = set(fit_reps(t, d, a, b, m))
                    for k in range(1, N_CON + 1):
                        rows.append(dict(id=f"e112b|s2|{t}|{d}|{a}-{b}|{m}|{k:02}", stage=2, task=t, model=m, cond=f"C{d}", dir=d, ctx=f"{a}-{b}", rep=k,
                                         temp=1, half="", split="fit" if k in fr else "eval", prompt=constrained_prompt(t, d, a, b)))
    return blocks(rows, 2)


def orig_stage3():
    rows = []
    for t in ORIG_TASKS:
        for d in DIRS:
            for m in MODELS:
                for a, b in ordered_pairs(t):
                    rows.append(dict(id=f"e112b|s3|{t}|{d}|{a}-{b}|{m}", stage=3, task=t, model=m, cond=f"H{d}", dir=d, ctx=f"{a}-{b}", rep=1, temp=0,
                                     half="", split="", prompt=forecast_prompt(t, d, a, b)))
                rows.append(dict(id=f"e112b|s3|{t}|{d}|none|{m}", stage=3, task=t, model=m, cond=f"U{d}", dir=d, ctx="none", rep=1, temp=0,
                                 half="", split="", prompt=forecast_prompt(t, d)))
    return blocks(rows, 3)


def scope(rows):
    """The dice rows of a stage, in the original relative order (Stage 1 unchanged; Stages 2-3 reworded, new IDs)."""
    return [r for r in rows if r["task"] in TASKS]


def stage1():
    return scope(orig_stage1())


def stage2():
    return scope(orig_stage2())


def stage3():
    return scope(orig_stage3())


def rows_vs_112a():
    """Per stage, whether every 112B row equals the 112A row with the same position after undoing the two intended changes: the ID
    prefix e112b| -> e112| (Stages 2-3) and the added FREE_CLAUSE in the prompt (Stages 2-3; Stage 3 quotes the Stage 2 prompt)."""
    from spar_dynamic.own_tune_dice import design as P
    out = {}
    for s in (1, 2, 3):
        mine, theirs = stage_rows(s), P.stage_rows(s)
        undo = [dict(r, id=r["id"].replace("e112b|", "e112|", 1), prompt=r["prompt"].replace(FREE_CLAUSE, "")) for r in mine]
        changed = sum(1 for r in mine if FREE_CLAUSE in r["prompt"])
        out[s] = dict(equal_after_undo=undo == theirs, n=len(mine), prompts_with_clause=changed,
                      clause_once_per_prompt=all(r["prompt"].count(FREE_CLAUSE) == (1 if s > 1 and r["ctx"] != "none" else 0) for r in mine))
    return out


def dispatchable():
    """Only Stages 2 and 3 may ever be sent; Stage 1 is complete by import."""
    return stage2() + stage3()


def archived_stage1(exp=None):
    """{id: record} of the 660 imported Exp112 Stage 1 dice records (read-only), from exp/archive/stage1_dice_calls.jsonl."""
    p = (exp or EXP) / "archive" / "stage1_dice_calls.jsonl"
    return {r["id"]: r for r in (json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip())} if p.exists() else {}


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

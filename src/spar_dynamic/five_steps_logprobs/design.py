"""Experiment 115 (Five Steps logprob profiles) design: routes, prompts, the pilot manifest and the proposed main schedule.

Written from docs/handoffs/SPAR_Exp115_Five_Steps_Logprobs_Handoff_Revised.md (revision 2, 2026-12-31). Prompts come from the frozen Exp111
renderer (src/spar_dynamic/five_steps/five_step_design.py, pinned bytes sha256 32e9fadf...), imported unchanged. Archived Exp111 Stage 1
paths (pinned commit 95a4bd6, via the Exp114 loader) supply the pilot cues; no pilot observation enters any main estimate.

Authorized now: the feasibility pilot only, at most US $5 in total. Main stages (A, B, free DO) are built here for offline tests only.
"""

from __future__ import annotations

import copy
import hashlib
import json
from decimal import Decimal

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.five_steps_reasoning import design as C114
from spar_dynamic.word_paths import design as X

REPO = X.REPO
TAG = "SPAR_EXP115_FIVE_STEPS_LOGPROBS_PILOT_v1"
EXP = REPO / "track1_self_prediction" / "115_2026-12-31_five_steps_logprobs"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp115_Five_Steps_Logprobs_Handoff_Revised.md"
PREFIX = "e115|"
SEED = 11501
CAP_USD = Decimal("5")          # the handoff's pilot authorization: all models, routes, retries and resumed sessions together
L = 32768                       # the same completion ceiling as Exp114 for every row
L_PROBE = 64                    # route-incompatibility probes only (Off, no reasoning), so an unexpected acceptance costs almost nothing
TOP_K = 20
TIMEOUT_S = 1800
PROMPT_BOUND = 1000             # tokens; the longest pilot prompt is under 700 characters
MODELS = F.MODELS
TASKS = ("dice", "places")
OPTIONS = F.OPTIONS
ARMS = ("off", "high")
EFFORT = {"off": "none", "high": "high"}
LABEL = {"D": "DeepSeek V4.1 Flash 1214", "G": "GLM 5.2", "K": "Kimi K3"}
ROUTES = X.ROUTES               # the exact Exp111/114 routes: D deepseek, G z-ai/fp8, K moonshotai
digest = X.digest


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


# ---------------- prompts ----------------
def do_prompt(task, ends):
    return F.do_prompt(task, ends)


def free_prompt(task, order=None):
    """Free DO: the DO task and final format with only the first/last requirement removed. Places keeps a frozen listing order."""
    if task == "dice":
        return "Simulate five rolls of a six-sided die.\n\nRespond only with the five rolls in order, separated by commas."
    listed = list(order)
    return ("You have 25 minutes to spend in a town with six places: " + ", ".join(listed) + ". Every five minutes you can move to "
            "another place or stay where you are.\n\nRespond only with your place in each of the five periods in order, separated by commas.")


def free_orders():
    """Places listing orders for the free condition: the 6 rows of a cyclic Latin square on the Exp111 listing order of the first ordered
    pair (bakery-bakery), so each place is listed in each position once per 6 orders. Reps cycle through the rows in order."""
    base = tuple(do_prompt("places", F.pairs("places")[0]).split("places: ")[1].split(". Every")[0].split(", "))
    return [base[i:] + base[:i] for i in range(6)]


def probe_prompt(task, ends, cond, cues):
    return F.question_prompt(task, ends, cond, cues)


# ---------------- request bodies ----------------
def body(row):
    r = ROUTES[row["model"]]
    b = dict(model=r["model"], messages=[{"role": "user", "content": row["prompt"]}], max_tokens=int(row["L"]), temperature=row["temp"],
             reasoning={"effort": EFFORT[row["arm"]]}, usage={"include": True},
             provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True))
    if row["temp"] == 1:
        b["top_p"] = 1
    if row["logprobs"]:
        b["logprobs"] = True
        b["top_logprobs"] = TOP_K
    return b


def worst_call_usd(row):
    """One attempt: 1,000 prompt tokens and the full ceiling at the route's ceiling prices (DeepSeek's peak rate). Reasoning tokens are
    completion tokens and are inside max_tokens, so they are not counted twice. No request fees on these routes."""
    pi, po = ROUTES[row["model"]]["price_ceiling"]
    return (PROMPT_BOUND * pi + int(row["L"]) * po) / Decimal(1_000_000)


# ---------------- pilot ----------------
def pilot_pairs():
    """Two ordered endpoint pairs per task, first != last, distinct firsts and lasts, in seeded hash order (seed 11501)."""
    out = {}
    for t in TASKS:
        cs = sorted((e for e in F.pairs(t) if e[0] != e[1]), key=lambda e: sha(f"{SEED}|{t}|{e[0]}-{e[1]}"))
        pick = []
        for e in cs:
            if len(pick) == 2:
                break
            if any(e[0] == p[0] or e[1] == p[1] for p in pick):
                continue
            pick.append(e)
        out[t] = pick
    return out


def pilot_cues(a=None):
    """{(task, ends): archived path} from the first valid archived Exp111 DeepSeek Stage 1 reply for that pair (rep order). Archived cues are
    independent of any future main anchor; the same cues are used in both effort arms."""
    paths = C114.ref_paths(a)
    return {(t, f"{e[0]}-{e[1]}"): paths[t, f"{e[0]}-{e[1]}", "D"][0] for t, es in pilot_pairs().items() for e in es}


def make_row(kind, prio, model, task, ends, cond, arm, temp, logprobs, prompt, cues="", L_=L, tag=""):
    rid = f"e115|pilot|{prio}|{model}|{task}|{ends}|{cond}|{arm}|t{temp}|{'lp' if logprobs else 'nolp'}" + (f"|{tag}" if tag else "")
    return dict(id=rid, kind=kind, priority=prio, model=model, task=task, ends=ends, cond=cond, cues=cues, arm=arm, temp=temp,
                logprobs=logprobs, L=L_, prompt=prompt, prompt_sha256=digest(prompt))


def cond_cues(path, cond):
    return {i: path[i - 1] for i in F.CONDS[cond][1]}


def pilot_rows(a=None):
    """The frozen, prioritized pilot manifest (serial dispatch in this order). P1-P5 on DeepSeek's original route; Z: one route-compatibility
    probe each on the original GLM and Kimi routes (Off, 64 tokens), which do not advertise logprobs."""
    cues = pilot_cues(a)
    pp = pilot_pairs()
    rows = []

    def probe(prio, m, t, e, cond, arm, temp, lp, L_=L, tag=""):
        path = cues[t, f"{e[0]}-{e[1]}"]
        c = cond_cues(path, cond)
        rows.append(make_row("probe", prio, m, t, f"{e[0]}-{e[1]}", cond, arm, temp, lp, probe_prompt(t, e, cond, c),
                             cues=F.cue_key(c), L_=L_, tag=tag))

    def do(prio, m, t, e, arm, temp, lp):
        rows.append(make_row("do", prio, m, t, f"{e[0]}-{e[1]}", "DO", arm, temp, lp, do_prompt(t, e)))

    for t in TASKS:                                            # P1: paired Off/High temperature-1 Hidden probes, first pair
        for arm in ARMS:
            probe("P1", "D", t, pp[t][0], "F_hidden", arm, 1, True)
    for m in ("G", "K"):                                       # Z: original GLM and Kimi routes (expected: rejected, no charge)
        probe("Z", m, "dice", pp["dice"][0], "F_hidden", "off", 1, True, L_=L_PROBE)
    for t in TASKS:                                            # P2: DO, Written, Shown, first pair
        for arm in ARMS:
            do("P2", "D", t, pp[t][0], arm, 1, True)
            probe("P2", "D", t, pp[t][0], "F_written", arm, 1, True)
            probe("P2", "D", t, pp[t][0], "F_shown", arm, 1, True)
    for t in TASKS:                                            # P3: second pairs, all four
        for arm in ARMS:
            do("P3", "D", t, pp[t][1], arm, 1, True)
            for cond in ("F_hidden", "F_written", "F_shown"):
                probe("P3", "D", t, pp[t][1], cond, arm, 1, True)
    for t in TASKS:                                            # P4: temperature-0 diagnostics with and without logprobs
        for arm in ARMS:
            for lp in (True, False):
                do("P4", "D", t, pp[t][0], arm, 0, lp)
                probe("P4", "D", t, pp[t][0], "F_hidden", arm, 0, lp)
    order0 = free_orders()[0]
    for t in TASKS:                                            # P5: free DO packet check
        for arm in ARMS:
            p = free_prompt(t, order0 if t == "places" else None)
            rows.append(make_row("free", "P5", "D", t, "free", "FREE", arm, 1, True, p))
    assert len({r["id"] for r in rows}) == len(rows)
    return [dict(r, seq=i + 1) for i, r in enumerate(rows)]


# ---------------- proposed main schedule (offline only) ----------------
REPS = 10
FREE_REPS = 10


def stage_a_rows(models=MODELS):
    """Original DO: 2 tasks x 36 pairs x models x 2 efforts x 10 reps; efforts interleaved in one seeded order. Plus free DO."""
    import random
    rows = []
    for t in TASKS:
        for e in F.pairs(t):
            for m in models:
                for arm in ARMS:
                    for k in range(1, REPS + 1):
                        rows.append(dict(id=f"e115|A|{m}|{t}|{e[0]}-{e[1]}|DO|{arm}|{k:02}", kind="do", model=m, task=t, ends=f"{e[0]}-{e[1]}",
                                         cond="DO", arm=arm, rep=k, temp=1, logprobs=True, L=L, prompt=do_prompt(t, e)))
    orders = free_orders()
    for t in TASKS:
        for m in models:
            for arm in ARMS:
                for k in range(1, FREE_REPS + 1):
                    o = orders[(k - 1) % 6] if t == "places" else None
                    rows.append(dict(id=f"e115|A|{m}|{t}|free|FREE|{arm}|{k:02}", kind="free", model=m, task=t, ends="free", cond="FREE",
                                     arm=arm, rep=k, temp=1, logprobs=True, L=L, prompt=free_prompt(t, o)))
    rng = random.Random(f"{SEED}-A")
    rng.shuffle(rows)
    return rows


def anchors(paths, models=MODELS):
    """paths: {(model, task, ends, arm): [(rep, five-tuple or None), ...]}. One Off anchor per model x task x pair: the first valid rep
    in preassigned rep order (never chosen by accuracy)."""
    out = {}
    for m in models:
        for t in TASKS:
            for e in F.pairs(t):
                k = f"{e[0]}-{e[1]}"
                ok = [(r, p) for r, p in sorted(paths.get((m, t, k, "off"), []), key=lambda x: x[0]) if p is not None]
                if ok:
                    out[m, t, k] = ok[0]
    return out


def stage_b_rows(anc):
    """Every anchor gets F_hidden, F_shown and F_written at Off and High (temperature 1, logprobs). Identical contexts are not deduplicated
    across models (each model forecasts its own anchor)."""
    import random
    rows = []
    for (m, t, k), (rep, path) in sorted(anc.items()):
        e = tuple(k.split("-"))
        for cond in ("F_hidden", "F_shown", "F_written"):
            c = cond_cues(path, cond)
            for arm in ARMS:
                rows.append(dict(id=f"e115|B|{m}|{t}|{k}|{cond}|{arm}|a{rep:02}", kind="probe", model=m, task=t, ends=k, cond=cond, arm=arm,
                                 anchor_rep=rep, cues=F.cue_key(c), temp=1, logprobs=True, L=L, prompt=probe_prompt(t, e, cond, c)))
    rng = random.Random(f"{SEED}-B")
    pairs = [rows[i:i + 2] for i in range(0, len(rows), 2)]
    rng.shuffle(pairs)
    return [r for p in pairs for r in (p if rng.random() < .5 else p[::-1])]


def manifest(rows):
    return dict(tag=TAG, n=len(rows), ids={r["id"]: digest(r) for r in rows}, bodies={r["id"]: X.body_sha(body(r)) for r in rows},
                worst_case_usd=str(sum((worst_call_usd(r) for r in rows), Decimal(0))))


def dump(rows):
    return json.dumps(rows, indent=1, ensure_ascii=False)


def body_copy(row):
    return copy.deepcopy(body(row))

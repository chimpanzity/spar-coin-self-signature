"""Experiment 110 (the Two-Way Roll Gap, in words and dice) design.

Prompts, schedules, parsers, scoring, contrasts and the interval come from two_way_design.py (the handoff's script, verbatim). This
module adds paths, constants, the expected digests, the dispatch order (walk and dice blocks alternate within each stage), the Stage 1
reparse into valid paths, the Stage 2 answer reparse, the gate, and the cost estimate. Request bodies are word_paths.design.request_body
(row) unchanged: the row's own temperature, max_tokens 128, reasoning effort none, no seed, pinned endpoint without fallbacks.
"""

from __future__ import annotations

import json
from collections import defaultdict
from decimal import Decimal

from spar_dynamic.two_way import two_way_design as T
from spar_dynamic.word_paths import design as X

REPO = X.REPO
TAG = "SPAR_EXP110_TWO_WAY_ROLL_GAP_v1"
EXP = REPO / "track1_self_prediction" / "110_2026-12-29_two_way_roll_gap"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp110_Two_Way_Word_Paths_Handoff.md"
E108 = REPO / "track1_self_prediction" / "108_2026-12-27_word_paths_confirm"
PREFIX = "e110|"
MODELS = T.MODELS
CONDS = tuple(T.CONDS)
WORKERS = 8
QUALITY_BLOCKS = 8          # per task: checked once that task's first eight blocks of the stage are done
CAP_USD = Decimal("8")      # 110 alone, both stages and both tasks, retries and unresolved charges included
MIN_VALID = 0.90            # gate: share of valid Stage 1 replies, per model and task
MIN_BENCH_GAP = {"walk": 0.10, "dice": 0.05}   # gate: pooled benchmark gap, each direction
DICE_NO_GAP = 0.03          # handoff: a dice excess gap under about 3 points is read as no gap
STATUS_DONE = "AWAITING_110_REVIEW"
LABEL = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
EXPECTED = dict(walk_maps="b27a01056b19c2988e9a6693dfaaf7e4a07cef891e8c152260f5cdb9f002cdba",
                walk_stage1="6d2744eeee593eaa179992a6db21b927057a2049ad90d32d965130366973237c",
                walk_stage2="6db9dd9f0225918583f08feb1988ab6d68580bd7660391c24d12cd4bc1b7b6da",
                dice_stage1="7c3be140959794776c90a475d7cf9c4f2962b732dba909f54bd382dc4b87e1b5")
digest = X.digest


def task_of(row_or_id):
    rid = row_or_id if isinstance(row_or_id, str) else row_or_id["id"]
    return "walk" if rid.split("|")[1] in ("s1", "s2") else "dice"


def digests():
    return dict(walk_maps=T.digest(T.bank()), walk_stage1=T.digest(T.stage1()), walk_stage2=T.digest(T.stage2()),
                dice_stage1=T.digest(T.dice_stage1()))


def interleave(walk, dice):
    """Frozen dispatch order: walk block 1, dice block 1, walk block 2, ... (rows inside a block in the script's shuffled order); once one
    task runs out of blocks the other's remaining blocks follow."""
    def by_block(rows):
        out = defaultdict(list)
        for r in rows:
            out[r["block"]].append(r)
        return [out[k] for k in sorted(out)]
    w, d, out = by_block(walk), by_block(dice), []
    for i in range(max(len(w), len(d))):
        for part in (w, d):
            if i < len(part):
                out += part[i]
    return out


def stage1_rows():
    return interleave(T.stage1(), T.dice_stage1())


def valid_reply(rec):
    """A reply counts only if it finished normally with content and no refusal."""
    return rec is not None and rec.get("finish_reason") == "stop" and not rec.get("refusal") and isinstance(rec.get("content"), str)


def stage1_status(rec, row, b):
    """(parsed path or window, status). Walk: T.parse(..., "PICK"); dice: T.parse_sequence then T.window."""
    if rec is None:
        return None, "unresolved"
    if not valid_reply(rec):
        return None, "refusal" if rec.get("refusal") else ("finish_" + str(rec.get("finish_reason")))
    if task_of(row) == "walk":
        p = T.parse(rec["content"], b[row["menu"]], "PICK")
        return p, "ok" if p else "invalid"
    s = T.parse_sequence(rec["content"], row["menu"])
    return (T.window(s), "ok") if s else (None, "invalid")


def paths_from(rows, calls, b):
    """Valid Stage 1 picks per task: {(menu, display, model): [path in rep order]}, plus per-row records and unresolved IDs."""
    paths = {"walk": defaultdict(list), "dice": defaultdict(list)}
    recs, unresolved = [], []
    for r in sorted(rows, key=lambda r: (r["menu"], r["display"], r["model"], r["rep"], r["id"])):
        rec = calls.get(r["id"])
        p, st = stage1_status(rec, r, b)
        if st == "unresolved":
            unresolved.append(r["id"])
            continue
        t = task_of(r)
        recs.append(dict(id=r["id"], task=t, menu=r["menu"], display=r["display"], model=r["model"], rep=r["rep"], status=st,
                         start=p[0] if p else "", stop=p[1] if p else "", finish=p[2] if p else "", raw=(rec.get("content") or ""),
                         full=(rec.get("content") or "").strip() if t == "dice" else "", response_id=rec.get("response_id"),
                         body_sha256=rec.get("body_sha256")))
        if p:
            paths[t][r["menu"], r["display"], r["model"]].append(p)
    for t in paths:   # every cell present, even if empty, so that coverage is visible
        keys = {(r["menu"], r["display"], r["model"]) for r in rows if task_of(r) == t}
        for k in keys:
            paths[t].setdefault(k, [])
    return {t: dict(v) for t, v in paths.items()}, recs, unresolved


def answer_of(rec, row, b):
    """(scored option or None, parsed tuple or None, status). Written answers are scored on their last element."""
    if rec is None:
        return None, None, "unresolved"
    if not valid_reply(rec):
        return None, None, "refusal" if rec.get("refusal") else ("finish_" + str(rec.get("finish_reason")))
    p = T.parse(rec["content"], b[row["menu"]], row["cond"]) if task_of(row) == "walk" else T.parse_dice(rec["content"], row["cond"])
    return (p[-1], p, "ok") if p else (None, None, "invalid")


def answers_from(rows, calls, b):
    """{(menu, display, model, cond, cue_key): option or None} and per-row records."""
    ans, recs = {}, []
    for r in rows:
        rec = calls.get(r["id"])
        a, p, st = answer_of(rec, r, b)
        ans[r["menu"], r["display"], r["model"], r["cond"], r["cues"]] = a
        recs.append(dict(id=r["id"], task=task_of(r), menu=r["menu"], display=r["display"], model=r["model"], cond=r["cond"], cues=r["cues"],
                         status=st, answer=a or "", written_middle=(p[0] if p and len(p) == 2 else ""), raw=(rec or {}).get("content") or ""))
    return ans, recs


def bench_gap(task, paths):
    """Pooled benchmark gap (Shown - Hidden for the observer) per direction, from the script's score() with no answers."""
    recs = T.score(paths, {}, dice=task == "dice")
    c = T.contrasts(recs)
    return {d: T.interval(c[f"{d} benchmark gap"])[0] for d in "FB"}


def gate(task, rows, recs, paths):
    """(ok, detail) for one task: >= 90% valid Stage 1 replies for every model, and a pooled benchmark gap >= the threshold each way."""
    valid = {p: (sum(1 for x in recs if x["task"] == task and x["model"] == p and x["status"] == "ok"),
                 sum(1 for r in rows if task_of(r) == task and r["model"] == p)) for p in MODELS}
    gaps = bench_gap(task, paths)
    ok_valid = all(n / of >= MIN_VALID for n, of in valid.values())
    ok_gap = all(g >= MIN_BENCH_GAP[task] for g in gaps.values())
    return ok_valid and ok_gap, dict(valid={p: f"{n}/{of}" for p, (n, of) in valid.items()}, valid_ok=ok_valid,
                                     benchmark_gap={d: round(g, 4) for d, g in gaps.items()}, gap_threshold=MIN_BENCH_GAP[task], gap_ok=ok_gap)


def stage2_rows(dice_paths):
    """Walk questions (fixed in advance) and dice questions built from the valid Stage 1 windows, interleaved."""
    return interleave(T.stage2(), T.dice_stage2(dice_paths))


# ---------------- estimate ----------------
def basis108():
    """108's billed prompt tokens per prompt character and completion means by reply shape, per model."""
    calls = [json.loads(x) for x in (E108 / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    prompts = {}
    for f in ("bodies_stage1.jsonl", "bodies_stage2.jsonl"):
        for x in (E108 / f).read_text(encoding="utf-8").splitlines():
            if x.strip():
                j = json.loads(x)
                prompts[j["id"]] = j["body"]["messages"][0]["content"]
    shape = lambda c: "path" if c in ("G", "G2") else "two" if c in ("W1", "IW1") else "one"
    per = {}
    for d in MODELS:
        cs = [c for c in calls if c["model"] == d and c.get("prompt_tokens")]
        per[d] = dict(tokens_per_char=sum(c["prompt_tokens"] for c in cs) / sum(len(prompts[c["id"]]) for c in cs),
                      **{f"completion_{s}": (lambda v: sum(v) / len(v))([c["completion_tokens"] for c in cs if shape(c["cond"]) == s])
                         for s in ("one", "two", "path")})
    return per


DICE_SEQUENCE_TOKENS = 20   # assumed: ten digits and nine spaces; no 108 analogue


def shape_of(row):
    if row["cond"] == "PICK":
        return "path"
    if row["cond"] == "ROLL":
        return "sequence"
    return "two" if T.CONDS[row["cond"]][2] else "one"


def estimate(rows, per=None):
    per = per or basis108()
    tot = {d: Decimal(0) for d in MODELS}
    for r in rows:
        d = r["model"]
        pi, po = X.ROUTES[d]["price"]
        pt = Decimal(str(per[d]["tokens_per_char"])) * len(r["prompt"])
        s = shape_of(r)
        ct = Decimal(DICE_SEQUENCE_TOKENS) if s == "sequence" else Decimal(str(per[d][f"completion_{s}"]))
        tot[d] += (pt * pi + ct * po) / Decimal(1_000_000)
    worst = sum((X.worst_call_usd(r) for r in rows), Decimal(0))
    return {d: float(round(v, 4)) for d, v in tot.items()} | dict(total=float(round(sum(tot.values()), 4)), worst_case=float(round(worst, 4)),
                                                                 n=len(rows), max_prompt_chars=max(len(r["prompt"]) for r in rows))

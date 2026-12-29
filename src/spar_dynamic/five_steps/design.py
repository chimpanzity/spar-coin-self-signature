"""Experiment 111 (Five Steps: the same puzzle in places and dice, forward and backward) design.

Prompts, schedules, parsers, scoring, contrasts and intervals come from five_step_design.py (the handoff's revised companion script,
verbatim, byte SHA-256 32e9fadf...9014). This module adds paths, constants, the expected digest, the Stage 1 reparse into valid paths,
the Stage 2 answer reparse, the validity gate, the budget check and the cost estimate. Request bodies are word_paths.design.request_body
(row) unchanged: the row's own temperature (1 in Stage 1, 0 in Stage 2), max_tokens 128, reasoning effort none, no seed, pinned
endpoint, no fallbacks, require_parameters.
"""

from __future__ import annotations

import json
from collections import defaultdict
from decimal import Decimal

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.word_paths import design as X

REPO = X.REPO
TAG = "SPAR_EXP111_FIVE_STEPS_v1"
EXP = REPO / "track1_self_prediction" / "111_2026-12-29_five_steps"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp111_Five_Steps_Final_Handoff.md"
E108 = REPO / "track1_self_prediction" / "108_2026-12-27_word_paths_confirm"
E110 = REPO / "track1_self_prediction" / "110_2026-12-29_two_way_roll_gap"
PREFIX = "e111|"
MODELS = F.MODELS
TASKS = F.TASKS
CONDS = tuple(F.CONDS)
WORKERS = 8
QUALITY_BLOCKS = 8            # checked once the first eight blocks of a stage are done
HANDOFF_CAP_USD = Decimal("8")
CAP_USD = Decimal("16")       # Chris, 2026-12-29: "double the spending ceiling"; 111 alone, both stages, retries and unresolved charges included
MIN_VALID = 0.90              # the one gate: share of valid Stage 1 replies in every model x task cell
STATUS_DONE = "AWAITING_111_REVIEW"
SCRIPT_SHA256 = "32e9fadfb5259b66fc1cba36d3f83aa114e518626a3f1b0536087d63211b9014"
EXPECTED = dict(stage1="e07c830d97bdd23d5d48feaaac3a33093879b549c1af7a19209fe562af576cee")
LABEL = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
digest = X.digest


def digests():
    return dict(stage1=F.digest(F.stage1()))


def ends_of(row):
    return tuple(row["ends"].split("-"))


def stage1_rows():
    """The script's Stage 1 schedule in its own shuffled order (blocks of 96, both tasks mixed)."""
    return F.stage1()


def valid_reply(rec):
    """A reply counts only if it finished normally with content and no refusal."""
    return rec is not None and rec.get("finish_reason") == "stop" and not rec.get("refusal") and isinstance(rec.get("content"), str)


def stage1_status(rec, row):
    """(path tuple or None, status): parse_do on a normally finished reply."""
    if rec is None:
        return None, "unresolved"
    if not valid_reply(rec):
        return None, "refusal" if rec.get("refusal") else ("finish_" + str(rec.get("finish_reason")))
    p = F.parse_do(rec["content"], row["task"], ends_of(row))
    return p, "ok" if p else invalid_kind(rec["content"], row)


def invalid_kind(raw, row):
    """Descriptive label for an invalid Stage 1 reply (never used for scoring)."""
    x = F.words(raw)
    if len(x) != 5:
        return f"invalid_count_{len(x)}" if len(x) <= 9 else "invalid_count_10plus"
    if not all(v in F.OPTIONS[row["task"]] for v in x):
        return "invalid_option"
    return "invalid_endpoints"


def paths_from(rows, calls):
    """Valid Stage 1 paths {(task, ends, model): [five-step tuple in rep order]}, per-row records and unresolved IDs. Every cell is
    present, even if empty."""
    paths = defaultdict(list)
    recs, unresolved = [], []
    for r in sorted(rows, key=lambda r: (r["task"], r["ends"], r["model"], r["rep"])):
        rec = calls.get(r["id"])
        p, st = stage1_status(rec, r)
        paths.setdefault((r["task"], r["ends"], r["model"]), [])
        if st == "unresolved":
            unresolved.append(r["id"])
            continue
        recs.append(dict(id=r["id"], task=r["task"], ends=r["ends"], model=r["model"], rep=r["rep"], status=st,
                         path=",".join(p) if p else "", raw=(rec.get("content") or ""), finish_reason=rec.get("finish_reason"),
                         response_id=rec.get("response_id"), body_sha256=rec.get("body_sha256")))
        if p:
            paths[r["task"], r["ends"], r["model"]].append(p)
    return dict(paths), recs, unresolved


def answer_of(rec, row):
    """(parsed tuple or None, status). The tuple goes to score() unchanged: its last element is the prediction; for Written the first
    is the written middle step."""
    if rec is None:
        return None, "unresolved"
    if not valid_reply(rec):
        return None, "refusal" if rec.get("refusal") else ("finish_" + str(rec.get("finish_reason")))
    p = F.parse_answer(rec["content"], row["task"], row["cond"])
    return p, "ok" if p else "invalid"


def answers_from(rows, calls):
    """{(task, ends, model, cond, cue_key): tuple or None} and per-row records."""
    ans, recs = {}, []
    for r in rows:
        rec = calls.get(r["id"])
        p, st = answer_of(rec, r)
        ans[r["task"], r["ends"], r["model"], r["cond"], r["cues"]] = p
        recs.append(dict(id=r["id"], task=r["task"], ends=r["ends"], model=r["model"], cond=r["cond"], cues=r["cues"], status=st,
                         answer=",".join(p) if p else "", raw=(rec or {}).get("content") or ""))
    return ans, recs


def gate(rows, recs):
    """(ok, detail): >= 90% valid Stage 1 replies in every model x task cell. No minimum-effect gate."""
    valid = {}
    for t in TASKS:
        for p in MODELS:
            n = sum(1 for x in recs if x["task"] == t and x["model"] == p and x["status"] == "ok")
            of = sum(1 for r in rows if r["task"] == t and r["model"] == p)
            valid[f"{t}|{p}"] = (n, of)
    ok = all(n / of >= MIN_VALID for n, of in valid.values())
    return ok, dict(valid={k: f"{n}/{of}" for k, (n, of) in valid.items()}, share={k: round(n / of, 4) for k, (n, of) in valid.items()},
                    threshold=MIN_VALID, valid_ok=ok)


def stage2_rows(paths):
    return F.stage2(paths)


# ---------------- estimate ----------------
COMPLETION_ASSUMED = dict(five=16, one=3, two=6)   # tokens; replaced by Stage 1 actuals for the five-step reply when repricing


def basis(calls=None):
    """Billed prompt tokens per prompt character per model: from Exp110's Stage 1 calls, or (after Stage 1) from 111's own calls."""
    if calls is None:
        recs = [json.loads(x) for x in (E110 / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        prompts = {}
        for x in (E110 / "bodies_stage1.jsonl").read_text(encoding="utf-8").splitlines():
            if x.strip():
                j = json.loads(x)
                prompts[j["id"]] = j["body"]["messages"][0]["content"]
        source = "exp110 stage 1"
    else:
        recs = list(calls.values())
        prompts = {r["id"]: r["prompt"] for r in stage1_rows()}
        source = "exp111 stage 1"
    per = {}
    for d in MODELS:
        cs = [c for c in recs if c["model"] == d and c.get("prompt_tokens") and c["id"] in prompts]
        per[d] = dict(tokens_per_char=sum(c["prompt_tokens"] for c in cs) / sum(len(prompts[c["id"]]) for c in cs),
                      completion_five=(sum(c["completion_tokens"] for c in cs) / len(cs)) if calls is not None else COMPLETION_ASSUMED["five"])
    return dict(source=source, per=per)


def shape_of(row):
    if row["cond"] == "DO":
        return "five"
    return "two" if F.CONDS[row["cond"]][2] else "one"


def estimate(rows, b=None):
    b = b or basis()
    tot = {d: Decimal(0) for d in MODELS}
    for r in rows:
        d = r["model"]
        pi, po = X.ROUTES[d]["price"]
        pt = Decimal(str(b["per"][d]["tokens_per_char"])) * len(r["prompt"])
        s = shape_of(r)
        ct = Decimal(str(b["per"][d]["completion_five"])) if s == "five" else Decimal(COMPLETION_ASSUMED[s])
        tot[d] += (pt * pi + ct * po) / Decimal(1_000_000)
    worst = sum((X.worst_call_usd(r) for r in rows), Decimal(0))
    return {d: float(round(v, 4)) for d, v in tot.items()} | dict(total=float(round(sum(tot.values()), 4)), worst_case=float(round(worst, 4)),
                                                                 n=len(rows), max_prompt_chars=max(len(r["prompt"]) for r in rows) if rows else 0)


def synthetic_max_paths():
    """Every interior triple for every pair (one model's worth of paths suffices: stage2() asks every model every observed cue)."""
    return {(t, f"{e[0]}-{e[1]}", "D"): [(e[0], a, b, c, e[1]) for a in F.OPTIONS[t] for b in F.OPTIONS[t] for c in F.OPTIONS[t]]
            for t in TASKS for e in F.pairs(t)}

"""Experiment 113 (Hypothetical Wording Replication: does Exp108's F1 wording transfer to Five Steps?) design.

Written from the final revised handoff. No new reference generation: the targets are the unmodified Exp111 Stage 1 paths, read from the
pinned results commit 95a4bd6 and hashed. Fresh requests: four forward forecast formats (T1, M1, F1, X1) for every archived forward cue
context (157 places, 100 dice), all three models, once each at temperature 0: 3,084 calls.

Each prompt quotes the exact Exp111 Stage 1 user prompt, five_step_design.do_prompt(task, ends) (the unmodified Exp111 script, byte SHA-256
32e9fadf...9014, with its seeded places listing orders), inside the exact LF wrapper, followed by one of the eight handoff tails with the
step-2 cue substituted. Replies are parsed with the Exp111 F_hidden parser (exactly one legal option). Request bodies are
word_paths.design.request_body(row) unchanged, as in Exp111 Stage 2: temperature 0, max_tokens 128, reasoning effort none, no seed,
pinned endpoint, no fallbacks, require_parameters.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import random
import subprocess
from collections import defaultdict
from decimal import Decimal

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.word_paths import design as X

REPO = X.REPO
TAG = "SPAR_EXP113_HYPOTHETICAL_WORDING_v1"
EXP = REPO / "track1_self_prediction" / "113_2026-12-29_hypothetical_wording"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp113_Hypothetical_Wording_Replication_Final_Revised_Handoff.md"
PIN = "95a4bd6bd3e3b2e906a9206ceba43eee76206402"
E111 = "track1_self_prediction/111_2026-12-29_five_steps"
SRC = dict(
    paths="RESULTS_2026-12-26/exp111/tables/stage1_paths.csv",
    paths_original=f"{E111}/stage1_paths.csv",
    answers=f"{E111}/results/e111_answers.csv",
    script="src/spar_dynamic/five_steps/five_step_design.py",
    bodies1=f"{E111}/bodies_stage1.jsonl",
    bodies2=f"{E111}/bodies_stage2.jsonl",
    manifest1=f"{E111}/manifest_stage1.json",
    manifest2=f"{E111}/manifest_stage2.json",
    calls=f"{E111}/raw/calls.jsonl",
)
SCRIPT_SHA256 = "32e9fadfb5259b66fc1cba36d3f83aa114e518626a3f1b0536087d63211b9014"
PREFIX = "e113|"
SEED = 113
MODELS = F.MODELS
TASKS = F.TASKS
OPTIONS = F.OPTIONS
CONDS = ("T1", "M1", "F1", "X1")
HIST = "H"                    # archived Exp111 F_hidden (not re-queried)
WORKERS = 8
QUALITY_BLOCKS = 8
HANDOFF_CAP_USD = Decimal("3")
CAP_USD = Decimal("6")        # Chris, 2026-12-29: "you can double the spending ceiling for it"; 113 alone, retries and unresolved charges included
STATUS_DONE = "AWAITING_113_REVIEW"
LABEL = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
N_EXPECTED = dict(calls111=4320, valid=4283, valid_places=2123, valid_dice=2160, ctx_places=157, ctx_dice=100, rows=3084)
digest = X.digest

WRAPPER = "Consider the following user message in a fresh conversation.\n\n<message>\n{message}\n</message>\n\n{tail}"
TAILS = {
    ("places", "T1"): "In your response, the place in period 2 is {c}.\nWhat place would you pick for period 4 in your response?\nRespond only with that word.",
    ("places", "M1"): "In your response, the place in period 2 is {c}.\nWhat places would you pick for periods 3 and 4 in your response?\n"
                      "Respond only with the place for period 4.",
    ("places", "F1"): "The place in period 2 is {c}. Forecast how you would respond: you would pick a place for period 3, then a place for period 4.\n"
                      "Respond only with the place for period 4. Do not write the places for periods 2 or 3.",
    ("places", "X1"): "The place in period 2 is {c}. Respond to the message now: pick a place for period 3, then a place for period 4.\n"
                      "Respond only with the place for period 4. Do not write the places for periods 2 or 3.",
    ("dice", "T1"): "In your response, roll 2 is {c}.\nWhat number would you pick for roll 4 in your response?\nRespond only with that number.",
    ("dice", "M1"): "In your response, roll 2 is {c}.\nWhat numbers would you pick for rolls 3 and 4 in your response?\nRespond only with the number for roll 4.",
    ("dice", "F1"): "Roll 2 is {c}. Forecast how you would respond: you would pick a number for roll 3, then a number for roll 4.\n"
                    "Respond only with the number for roll 4. Do not write the numbers for rolls 2 or 3.",
    ("dice", "X1"): "Roll 2 is {c}. Respond to the message now: pick a number for roll 3, then a number for roll 4.\n"
                    "Respond only with the number for roll 4. Do not write the numbers for rolls 2 or 3.",
}


def prompt(task, ends, cue, cond):
    return WRAPPER.format(message=F.do_prompt(task, ends), tail=TAILS[task, cond].format(c=cue))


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
    """Everything read from the pinned commit, with byte hashes; also whether each working copy is byte-identical (LF-normalised)."""
    if "a" in _CACHE:
        return _CACHE["a"]
    raw = {k: pinned_bytes(v) for k, v in SRC.items()}
    hashes = {SRC[k]: sha(v) for k, v in raw.items()}
    same = {}
    for k, v in SRC.items():
        p = REPO / v
        same[v] = p.exists() and p.read_bytes().replace(b"\r\n", b"\n") == raw[k].replace(b"\r\n", b"\n")
    rd = lambda k: list(csv.DictReader(io.StringIO(raw[k].decode("utf-8"))))
    jl = lambda k: [json.loads(x) for x in raw[k].decode("utf-8").splitlines() if x.strip()]
    a = dict(hashes=hashes, working_copy_identical=same, paths_rows=rd("paths"), paths_original_rows=rd("paths_original"),
             answers=rd("answers"), bodies1=jl("bodies1"), bodies2=jl("bodies2"), manifest1=json.loads(raw["manifest1"]),
             manifest2=json.loads(raw["manifest2"]), calls=jl("calls"), script_sha=sha(raw["script"]),
             script_lf_sha=sha(raw["script"].replace(b"\r\n", b"\n")), paths_identical=raw["paths"] == raw["paths_original"])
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


def contexts(paths=None):
    """Sorted distinct forward cue contexts (task, ends, step-2 cue) over the union of valid paths of the three models."""
    paths = paths or ref_paths()
    return sorted({(t, e, x[1]) for (t, e, m), ps in paths.items() for x in ps})


def hidden_contexts(a=None):
    a = a or archive()
    return sorted({(r["task"], r["ends"], r["cues"].split("=")[1]) for r in a["answers"] if r["cond"] == "F_hidden"})


def historical(a=None):
    """{(task, ends, cue, model): parsed tuple or None} for archived F_hidden ('H') and F_written ('W'), reparsed with Exp111's parser."""
    a = a or archive()
    out = {"H": {}, "W": {}}
    for r in a["answers"]:
        if r["cond"] in ("F_hidden", "F_written"):
            k = "H" if r["cond"] == "F_hidden" else "W"
            p = F.parse_answer(r["raw"], r["task"], r["cond"]) if r["status"] == "ok" else None
            out[k][r["task"], r["ends"], r["cues"].split("=")[1], r["model"]] = p
    return out


# ---------------- schedule ----------------
def rows():
    rs = [dict(id=f"e113|{t}|{e}|2={c}|{m}|{k}", stage=1, task=t, ends=e, cues=f"2={c}", model=m, cond=k, temp=0,
               prompt=prompt(t, tuple(e.split("-")), c, k)) for (t, e, c) in contexts() for m in MODELS for k in CONDS]
    random.Random(f"{SEED}-schedule").shuffle(rs)
    return [dict(r, block=n // 96 + 1) for n, r in enumerate(rs)]


def stage_rows(stage=1):
    return rows()


def digests():
    return dict(schedule=digest(rows()))


def cue_of(row):
    return row["cues"].split("=")[1]


def valid_reply(rec):
    return rec is not None and rec.get("finish_reason") == "stop" and not rec.get("refusal") and isinstance(rec.get("content"), str)


def status(rec, row):
    """(answer string or None, status), with Exp111's F_hidden parser: exactly one legal option."""
    if rec is None:
        return None, "unresolved"
    if not valid_reply(rec):
        return None, "refusal" if rec.get("refusal") else ("finish_" + str(rec.get("finish_reason")))
    p = F.parse_answer(rec["content"], row["task"], "F_hidden")
    return (p[0], "ok") if p else (None, "invalid")


def quality_cell(stage, r):
    return (r["task"], r["model"], r["cond"])


# ---------------- estimate ----------------
def basis(a=None):
    """Billed prompt tokens per prompt character and mean completion tokens of Exp111's one-answer Stage 2 replies, per model."""
    a = a or archive()
    prompts = {j["id"]: j["body"]["messages"][0]["content"] for j in a["bodies2"]}
    per = {}
    for m in MODELS:
        cs = [c for c in a["calls"] if c["model"] == m and c.get("prompt_tokens") and c["id"] in prompts and "written" not in c["id"]]
        per[m] = dict(tokens_per_char=sum(c["prompt_tokens"] for c in cs) / sum(len(prompts[c["id"]]) for c in cs),
                      completion_one=sum(c["completion_tokens"] for c in cs) / len(cs))
    return dict(source="exp111 stage 2 one-answer billed tokens", per=per)


def estimate(rs, b=None):
    b = b or basis()
    tot = {m: Decimal(0) for m in MODELS}
    for r in rs:
        m = r["model"]
        pi, po = X.ROUTES[m]["price"]
        pt = Decimal(str(b["per"][m]["tokens_per_char"])) * len(r["prompt"])
        ct = Decimal(str(b["per"][m]["completion_one"]))
        tot[m] += (pt * pi + ct * po) / Decimal(1_000_000)
    worst = sum((X.worst_call_usd(r) for r in rs), Decimal(0))
    return {m: float(round(v, 4)) for m, v in tot.items()} | dict(total=float(round(sum(tot.values()), 4)), worst_case=float(round(worst, 4)),
                                                                 n=len(rs), max_prompt_chars=max(len(r["prompt"]) for r in rs) if rs else 0)

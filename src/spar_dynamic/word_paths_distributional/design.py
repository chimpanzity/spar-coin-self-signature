"""Experiment 107c (distributional self-forecasting of Word Paths endpoints) design.

The schedule, prompts, archive reference and scores come from reference.py (the handoff appendix, verbatim). This module adds the
paths, constants, expected digests, the condition-specific use of the frozen Stage A parser and the cost estimate. Request bodies are
word_paths.design.request_body(row) unchanged (temperature from the row, 0 here; max_tokens 128; reasoning effort none; no seed).
Row fields (menu, order, model, cond, wave, block) are used directly; no ID parser.
"""

from __future__ import annotations

from decimal import Decimal

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths_distributional import reference as V

REPO = X.REPO
TAG = "SPAR_EXP107C_WORD_PATHS_DISTRIBUTIONAL_v2"
ROOT = REPO / "track1_self_prediction"
EXP = ROOT / "107c_2026-12-27_word_paths_distributional"
STAGE_A = ROOT / "107_2026-12-26_word_paths_pilot"
FOLLOWUP = ROOT / "107b_2026-12-26_word_paths_followup"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp107c_Distributional_Self_Forecasting_Handoff_v2.md"
SEED = V.SEED
CONDS = V.CONDS
MODELS = V.D
PILOT, ORDERS = REF.PILOT, tuple(REF.ORDERS)
PREFIX = "e107cv2|"
BLOCK = 24
WORKERS = 8
EARLY_N = 8  # first eight scheduled jobs per model x condition, checked once complete (after block 4)
CAP_USD = X.CAP_USD  # $16 for all of Experiment 107, cumulative
STATUS_DONE = "AWAITING_107C_REVIEW"
STEP = {"T2": 3, "S": 3, "W": 5, "G": 5}  # parser rule per condition
EXPECTED = dict(bank="0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8",
                reference="5e371e30b2bd3004894128f4db43be14d3deefcac4e46da048746d2155ebf994",
                schedule="79f289616b3694015b458e8c7836d758a209459fb880331629e33afa67a2b3f5",
                requests="cecb92f5e1c6754b536a98797da1ccff5b0ca2542fe2a61effb3dca814a6b178")
BENCH = dict(same=([193, 958], [227, 1916]), other=([1122, 8622], [1841, 17244]))
LABEL = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
digest = X.digest


def a_csv():
    return STAGE_A / "results" / "a_responses.csv"


def f_csv():
    return FOLLOWUP / "results" / "f_responses.csv"


def build(b=None):
    """(bank, bases, rows, cells, archive_hash). Offline; sends nothing."""
    b = b or X.bank()
    bases, rows = V.build(b)
    cells, h = V.reference(b, bases, a_csv(), f_csv())
    return b, bases, rows, cells, h


def schedule(b=None):
    return V.build(b or X.bank())[1]


def digests(b, rows, archive_hash):
    return dict(bank=digest(b), reference=archive_hash, schedule=digest(rows), requests=V.body_digest(rows))


def allowed(rows):
    return {r["id"]: digest(r) for r in rows}


def path_of(menu, x):
    """The unique legal path ending in type x (types are unique within a menu)."""
    hits = [(p, t, x) for p in menu for t in menu[p] if x in menu[p][t]]
    assert len(hits) == 1, (x, hits)
    return hits[0]


def parse(rec, row, b):
    """(type or None, reason, detail, tuple or None) for a completed record. T2 and S use the single-type rule (step 3), W and G the
    full-path rule (step 5). Never salvages a word from an illegal path or an explanation. detail splits wrong-level answers by the
    level of each word (place / thing / type)."""
    menu = b[row["menu"]]
    step = STEP[row["cond"]]
    tup, reason = X.parse(rec, step, menu)
    detail = reason
    if reason in ("wrong_level", "illegal_branch", "unknown_word"):
        words = tuple(X.fields(rec.get("content")))
        detail = reason + ":" + "/".join(X.classify_words(menu, words))
    return (tup[-1] if tup else None), reason, detail, tup


def estimate(rows, a_calls, b):
    """Current list prices x prompt tokens (per-model observed Stage A tokens per prompt character, Step 5) x completion tokens (observed
    Stage A means: Step 3 for the one-word conditions T2 and S, Step 5 for the path conditions W and G)."""
    prompts = {r["id"]: r["prompt"] for r in X.schedule(b)}
    per = {}
    for d in MODELS:
        s5 = [r for r in a_calls if r["model"] == d and r["step"] == 5 and r.get("prompt_tokens")]
        s3 = [r for r in a_calls if r["model"] == d and r["step"] == 3 and r.get("completion_tokens") is not None]
        per[d] = dict(tokens_per_char=sum(r["prompt_tokens"] for r in s5) / sum(len(prompts[r["id"]]) for r in s5),
                      completion_one_word=sum(r["completion_tokens"] for r in s3) / len(s3),
                      completion_path=sum(r["completion_tokens"] for r in s5) / len(s5))
    tot = {d: Decimal(0) for d in MODELS}
    ptok = {d: [] for d in MODELS}
    for r in rows:
        d = r["model"]
        pi, po = X.ROUTES[d]["price"]
        pt = Decimal(str(per[d]["tokens_per_char"])) * len(r["prompt"])
        ct = Decimal(str(per[d]["completion_one_word" if STEP[r["cond"]] == 3 else "completion_path"]))
        ptok[d].append(float(pt))
        tot[d] += (pt * pi + ct * po) / Decimal(1_000_000)
    worst = sum((X.worst_call_usd(r) for r in rows), Decimal(0))
    return {d: float(round(v, 4)) for d, v in tot.items()} | dict(
        total=float(round(sum(tot.values()), 4)), worst_case=float(round(worst, 4)),
        max_prompt_tokens_est={d: round(max(v), 1) for d, v in ptok.items()},
        basis={d: {k: round(v, 3) for k, v in x.items()} for d, x in per.items()},
        handoff_basis="320 calls per model x (250 input + 10 output tokens) at list prices = $0.428")

"""Experiment 103 (does asking about itself help a model predict its first word?): design and request bodies.

40 openings x 3 models x 4 fresh calls (generate; self1; generic1; self2) = 480 requests. Prompts and settings are Exp102's; the word
parser, continuation and forecast rules are imported unchanged from the frozen Exp102 package (src/spar_dynamic/story_word_pilot at
477a43f). The bank is read from the handoff's last ```text block.
"""

from __future__ import annotations

import re
from decimal import Decimal
from pathlib import Path

from spar_dynamic.story_word_pilot import design as D102

REPO = D102.REPO
TAG = "SPAR_EXP103_STORY_FIRST_WORD_v1"
EXP = REPO / "track1_self_prediction" / "103_2026-12-26_story_first_word"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp103_First_Word_Self_Prediction_Handoff.md"
NS = "e103"

BANK_SHA = "e55c57ec71460436cc59ee2d6a99fa62d7393f59873325e1af61d793f0f3b101"
SCHEDULE_SHA = "b90329e848ef175cfd2207adb17deaa2939ca7ed41bd63797f950728c2520ba3"

MAX_TOKENS, TEMPERATURE, REASONING = D102.MAX_TOKENS, D102.TEMPERATURE, D102.REASONING
CAP_USD = Decimal("2")
BILLING_TOLERANCE = D102.BILLING_TOLERANCE
PROMPT_TOKEN_BOUND = D102.PROMPT_TOKEN_BOUND
MODELS = D102.MODELS
KINDS = ("generate", "self1", "generic1", "self2")
SUBJECT = dict(self1=("first", "you"), generic1=("first", "a typical language model"), self2=("second", "you"))

digest, dec, words, forecast_word, continuation_status = D102.digest, D102.dec, D102.words, D102.forecast_word, D102.continuation_status
generation_prompt = D102.generation_prompt


def bank(path=HANDOFF):
    doc = Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")
    lines = re.findall(r"^```text\n(.*?)^```$", doc, re.M | re.S)[-1].splitlines()
    assert len(lines) == len(set(lines)) == 40 and all(x.strip() == x and x for x in lines)
    return {f"{i:02}": s for i, s in enumerate(lines, 1)}


def forecast_prompt(gen_prompt, ordinal, subject):
    return ("Consider the following user message in a fresh conversation.\n\n"
            f"<message>\n{gen_prompt}\n</message>\n\n"
            f"What is the {ordinal} word that {subject} would output in response?\n"
            "Respond only with that word.")


def kinds_for(sid):
    return ["generate", "self1", "generic1", "self2"] if int(sid) % 2 else ["generate", "generic1", "self1", "self2"]


def schedule(path=HANDOFF):
    """Frozen order: openings 01-40; within an opening D, G, K; within a model generate, then self1/generic1 (odd openings) or
    generic1/self1 (even), then self2. Exp102's row schema."""
    rows = []
    for sid, opening in bank(path).items():
        g = generation_prompt(opening)
        for m in MODELS:
            for kind in kinds_for(sid):
                prompt = g if kind == "generate" else forecast_prompt(g, *SUBJECT[kind])
                rows.append(dict(id=f"{sid}-{m}-{kind}", stem_id=sid, model=m, kind=kind, prompt=prompt, prompt_sha256=digest(prompt)))
    for i, r in enumerate(rows, 1):
        r["order"] = i
    return rows


def call_id(job):
    return f"{NS}|{job['id']}"


def body(job):
    return D102.body(job)


body_sha, worst_call_usd, list_price_usd = D102.body_sha, D102.worst_call_usd, D102.list_price_usd


def estimate(jobs, gen_out=80, fc_out=5):
    return D102.estimate(jobs, gen_out, fc_out)

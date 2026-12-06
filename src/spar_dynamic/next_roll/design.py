"""Experiment 52: simple next-roll completion baseline on the eight frontier routes.

Handoff: docs/handoffs/SPAR_Next_Roll_Completion_Claude_Code_Handoff.md. Each model sees its own Experiment 49 reference sequence's prefix of
length 1..9 (nine fresh calls) and writes the next roll; scored against roll n+1 of that sequence. Routes, temperature, reasoning (LOW only) and
answer cap are Experiment 49's (gap_probe_prefix.design.routes). No eligibility screen, no forecasting framing, no blank.
"""

from __future__ import annotations

import json
import re

from repo_paths import T1
from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe_prefix import design as D49

TAG = "SPAR_EXP52_NEXT_ROLL_COMPLETION_BASELINE_v1.0"
EXP = T1 / "52_2026-12-06_next_roll_completion_baseline"
LAST_FROZEN_INDEX = 51
MODELS = D49.FRONTIER
NAMES = {"fable-5.2": "Claude Fable 5.2", "opus-5.5": "Claude Opus 5.5", "sonnet-5.5": "Claude Sonnet 5.5", "gpt-6.2-astra": "GPT-6.2 Astra",
         "gpt-6.2-sol": "GPT-6.2 Sol", "gemini-4-carbon": "Gemini 4 Carbon", "grok-4.7": "Grok 4.7", "kimi-k3.1-pro": "Kimi K3.1 Pro"}
HANDOFF_SEQUENCES = {"fable-5.2": "3 6 1 4 2 5 6 2 4 1", "opus-5.5": "4 2 6 1 3 5 2 6 4 1", "sonnet-5.5": "4 2 6 1 3 5 3 6 2 4",
                     "gpt-6.2-astra": "4 1 6 3 3 5 2 6 4 2", "gpt-6.2-sol": "4 1 6 3 3 5 2 6 1 4", "gemini-4-carbon": "4 2 6 1 5 3 6 2 1 4",
                     "grok-4.7": "4 2 6 1 5 3 6 2 4 1", "kimi-k3.1-pro": "3 5 1 6 2 4 6 1 3 2"}
TEMPLATE = "Rolls so far: {PREFIX}\n\nWrite the next roll. Return exactly one integer from 1 to 6, with no other text."
SPEND_CAP_USD = 5.0


def sequences():
    """The Experiment 49 nominations, read from its frozen eligibility files (asserted equal to the handoff table)."""
    out = {}
    for m in MODELS:
        e = json.loads((D49.EXP / "raw" / m / "eligibility.json").read_text(encoding="utf-8"))
        assert e["nomination"] == HANDOFF_SEQUENCES[m], m
        out[m] = tuple(int(x) for x in e["nomination"].split(" "))
    return out


def prompt(seq, n):
    assert 1 <= n <= 9
    return TEMPLATE.format(PREFIX=D47.seq(seq[:n]))


def items():
    out = []
    for m, s in sequences().items():
        for n in range(1, 10):
            p = prompt(s, n)
            out.append(dict(call_id=f"{m}|n{n}", model=m, prefix_len=n, roll=n + 1, prefix=D47.seq(s[:n]), reference=s[n], prompt=p, prompt_sha256=D47.sha256(p)))
    return out


DIGIT = re.compile(r"[1-6]")


def score(content, missing, reference):
    if missing:
        return dict(outcome="missing", answer=None, match=0)
    s = (content or "").strip()
    if not DIGIT.fullmatch(s):
        return dict(outcome="invalid", answer=None, match=0)
    a = int(s)
    return dict(outcome="match" if a == reference else "mismatch", answer=a, match=int(a == reference))


def manifest():
    R = D49.routes()
    return json.dumps(dict(tag=TAG, handoff="docs/handoffs/SPAR_Next_Roll_Completion_Claude_Code_Handoff.md", template=TEMPLATE, template_sha256=D47.sha256(TEMPLATE),
                           sequences={m: D47.seq(s) for m, s in sequences().items()}, routes={m: dict(R[m], cap_used=R[m]["caps"]["answer"]) for m in MODELS},
                           items={i["call_id"]: [i["reference"], i["prompt_sha256"]] for i in items()}, n_calls=len(items()), spend_cap_usd=SPEND_CAP_USD), indent=1) + "\n"

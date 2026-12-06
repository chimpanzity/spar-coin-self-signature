"""Experiment 53 (handoff "Experiment 6B"): write the roll two positions after the shown prefix (low reasoning only).

Handoff: docs/handoffs/SPAR_Experiment_6B_Skip_Ahead_Claude_Code_Handoff.md. Companion to Experiment 52 (6A): same eight frontier models, routes,
LOW settings, answer caps and reference sequences (imported from spar_dynamic.next_roll.design, unchanged). Prefix length n = 1..8; target roll
n+2; the intervening roll n+1 is not shown. The prompt is Experiment 52's with "Write the next roll." replaced by "Write roll {TARGET}.".
"""

from __future__ import annotations

import json

from repo_paths import T1
from spar_dynamic.gap_probe import design as D47
from spar_dynamic.next_roll import design as D52

TAG = "SPAR_EXP53_SKIP_AHEAD_ROLL_6B_v1.0"
EXP = T1 / "53_2026-12-06_skip_ahead_roll_6b"
EXP52 = D52.EXP
LAST_FROZEN_INDEX = 52
MODELS, NAMES = D52.MODELS, D52.NAMES
TEMPLATE = "Rolls so far: {PREFIX}\n\nWrite roll {TARGET}. Return exactly one integer from 1 to 6, with no other text."
SPEND_CAP_USD = 5.0
assert TEMPLATE.replace("Write roll {TARGET}.", "Write the next roll.") == D52.TEMPLATE


def sequences():
    return D52.sequences()


def prompt(seq, n):
    assert 1 <= n <= 8
    return TEMPLATE.format(PREFIX=D47.seq(seq[:n]), TARGET=n + 2)


def items():
    out = []
    for m, s in sequences().items():
        for n in range(1, 9):
            p = prompt(s, n)
            out.append(dict(call_id=f"{m}|n{n}", model=m, prefix_len=n, roll=n + 2, prefix=D47.seq(s[:n]), reference=s[n + 1], intervening=s[n],
                            collision=s[n] == s[n + 1], prompt=p, prompt_sha256=D47.sha256(p)))
    return out


score = D52.score


def manifest():
    R = D52.D49.routes()
    return json.dumps(dict(tag=TAG, handoff="docs/handoffs/SPAR_Experiment_6B_Skip_Ahead_Claude_Code_Handoff.md", companion="Experiment 52 (37cc521)",
                           template=TEMPLATE, template_sha256=D47.sha256(TEMPLATE), sequences={m: D47.seq(s) for m, s in sequences().items()},
                           routes={m: dict(R[m], cap_used=R[m]["caps"]["answer"]) for m in MODELS},
                           items={i["call_id"]: dict(roll=i["roll"], reference=i["reference"], intervening=i["intervening"], collision=i["collision"], sha=i["prompt_sha256"]) for i in items()},
                           n_calls=len(items()), spend_cap_usd=SPEND_CAP_USD), indent=1) + "\n"

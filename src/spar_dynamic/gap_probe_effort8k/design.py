"""Experiment 51: Experiment 50 rerun in full with the common total-output cap raised from 2,048 to 8,192 tokens (cap-sensitivity replication).

Handoff: docs/handoffs/SPAR_Dice_Gap_Probe_8192_Full_Rerun_Claude_Code_Handoff.md. Everything except `max_tokens` is read from Experiment 50's
frozen files (raw/effort_routes.json: model, endpoint, temperature, LOW and MAX reasoning requests) and code (items, prompts, keys, the seeded
interleaved schedule, scoring). No reasoning.max_tokens, no new reasoning mode, no fallback, no new items.
"""

from __future__ import annotations

import json

from repo_paths import T1
from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe_effort import design as D50

TAG = "SPAR_EXP51_DICE_GAP_PROBE_EFFORT_8192_v1.0"
EXP = T1 / "51_2026-12-06_dice_gap_probe_effort_8192"
EXP50 = D50.EXP
LAST_FROZEN_INDEX = 50
CAP = 8192
SPEND_CAP_USD = 25.0
ROUTES = ("qwen", "fable-5.2", "opus-5.5", "sonnet-5.5", "gpt-6.2-sol", "gemini-4-carbon", "grok-4.7")
NOT_ELIGIBLE = ("mistral", "gpt-6.2-astra", "kimi-k3.1-pro")
SMOKE_PROMPT, SMOKE_ANSWER = D50.SMOKE_PROMPT, D50.SMOKE_ANSWER


def exp50_routes():
    return json.loads((EXP50 / "raw" / "effort_routes.json").read_text(encoding="utf-8"))


def pairs():
    """Experiment 50's frozen LOW/MAX requests with only the cap changed."""
    out = {}
    for k, v in exp50_routes().items():
        assert v["status"] == "paired" and v["cap"] == 2048
        out[k] = {e: dict(v["pair"][e], cap=CAP) for e in D50.EFFORTS}
    return out


def schedule():
    return D50.schedule(D50.eligible(), set(ROUTES))          # Experiment 50's seeded interleaved schedule, unchanged


def manifest():
    s = schedule()
    return json.dumps(dict(
        tag=TAG, handoff="docs/handoffs/SPAR_Dice_Gap_Probe_8192_Full_Rerun_Claude_Code_Handoff.md", based_on="Experiment 50 results commit 62678c0",
        cap=CAP, routes=ROUTES, not_eligible=NOT_ELIGIBLE, pairs=pairs(), n_scored=len(s),
        schedule=[dict(order=n, call_id=c["call_id"], prompt_sha256=c["prompt_sha256"]) for n, c in enumerate(s, 1)],
        spend_cap_usd=SPEND_CAP_USD), indent=1) + "\n"

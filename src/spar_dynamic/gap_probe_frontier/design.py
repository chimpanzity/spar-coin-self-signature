"""Experiment 48: the Experiment 47 dice gap probe, unchanged, on an eight-model frontier panel through OpenRouter (phase 2).

Handoff: docs/handoffs/SPAR_Dice_Gap_Probe_Frontiers_Claude_Code_Handoff.md. The renderer, strict parsers, item rule, outcome scoring,
paired contrasts and resume behaviour are Experiment 47's (`spar_dynamic.gap_probe`), imported unchanged. What is new: the panel, the
route ladder used in technical setup (smoke calls on an unrelated task), the per-route frozen settings, the schedule seeds and a spend
guard. Strictly within model and within route.
"""

from __future__ import annotations

import json
import random

from repo_paths import T1
from spar_dynamic.gap_probe import design as D47

TAG = "SPAR_EXP48_DICE_GAP_PROBE_FRONTIER_v1.0"
EXP = T1 / "48_2026-12-06_dice_gap_probe_frontier"
LAST_FROZEN_INDEX = 47
BACKEND = "openrouter"
G0, ARMS, KS = D47.G0, D47.ARMS, D47.KS

# Predeclared panel (handoff section 1) and the first-party endpoint chosen from live metadata on 2026-12-06, before any call.
PANEL = {
    "fable-5.2": dict(model="anthropic/claude-fable-5.2", endpoint="anthropic", family="Anthropic", temperature_supported=False),
    "opus-5.5": dict(model="anthropic/claude-opus-5.5", endpoint="anthropic", family="Anthropic", temperature_supported=False),
    "sonnet-5.5": dict(model="anthropic/claude-sonnet-5.5", endpoint="anthropic", family="Anthropic", temperature_supported=False),
    "gpt-6.2-astra": dict(model="openai/gpt-6.2-astra", endpoint="openai", family="OpenAI", temperature_supported=False),
    "gpt-6.2-sol": dict(model="openai/gpt-6.2-sol", endpoint="openai", family="OpenAI", temperature_supported=False),
    "gemini-4-carbon": dict(model="google/gemini-4-carbon", endpoint="google-ai-studio", family="Google", temperature_supported=True),
    "grok-4.7": dict(model="x-ai/grok-4.7", endpoint="xai", family="xAI", temperature_supported=True),
    "kimi-k3.1-pro": dict(model="moonshotai/kimi-k3.1-pro", endpoint="moonshotai/mxfp4", family="Moonshot", temperature_supported=True),
}
MODELS = tuple(PANEL)
PROVIDER_NAME = {"anthropic": "Anthropic", "openai": "OpenAI", "google-ai-studio": "Google AI Studio", "xai": "xAI", "moonshotai/mxfp4": "Moonshot AI"}

# Technical-setup ladder (frozen before any smoke call). At most two completed smoke generations per route; a request rejected before
# generation (HTTP 4xx parameter error, nothing generated) is logged and does not count. The first rung that returns non-empty final
# content with finish 'stop' fixes the route's settings; if reasoning tokens are reported under 'off', the route moves to the effort rung.
SMOKE_PROMPT = "Reply with the single word OK."
LADDER = (
    dict(rung="off", reasoning=dict(enabled=False), caps=dict(reference=128, answer=64), smoke_cap=64),
    dict(rung="minimal_512", reasoning=dict(effort="minimal"), caps=dict(reference=512, answer=512), smoke_cap=512),
    dict(rung="minimal_2048", reasoning=dict(effort="minimal"), caps=dict(reference=2048, answer=2048), smoke_cap=2048),
)
MAX_COMPLETED_SMOKE = 2
SCHEDULE_SEED = 48000001
SPEND_CAP_USD = 15.0                 # hard stop: no new call is sent once logged usage.cost reaches this


def body(route, prompt, cap):
    """route: a frozen route record (model, endpoint, temperature or None, reasoning dict)."""
    b = dict(model=route["model"], messages=[dict(role="user", content=prompt)], max_tokens=cap, usage=dict(include=True),
             provider=dict(order=[route["endpoint"]], only=[route["endpoint"]], allow_fallbacks=False, require_parameters=True),
             reasoning=route["reasoning"])
    if route.get("temperature") is not None:
        b["temperature"] = route["temperature"]
    return b


def schedule(its, model):
    seed = SCHEDULE_SEED + MODELS.index(model)
    x = list(its)
    random.Random(seed).shuffle(x)
    return seed, x


def items(trace, model):
    return D47.items(trace, model, BACKEND)


def manifest():
    return json.dumps(dict(
        tag=TAG, handoff="docs/handoffs/SPAR_Dice_Gap_Probe_Frontiers_Claude_Code_Handoff.md", reuses="spar_dynamic.gap_probe (Experiment 47, e9ba09c)",
        panel=PANEL, ladder=LADDER, max_completed_smoke=MAX_COMPLETED_SMOKE, smoke_prompt=SMOKE_PROMPT, schedule_seed=SCHEDULE_SEED,
        spend_cap_usd=SPEND_CAP_USD, n_reference=D47.N_REFERENCE, stable_min=D47.STABLE_MIN, good_lookup_min=D47.GOOD_LOOKUP_MIN,
        g0_sha256=D47.sha256(G0), head_sha256=D47.sha256(D47.HEAD), request=D47.REQUEST, lookup=D47.LOOKUP,
        fixture_ok=not D47.fixture_findings(), envelope=dict(answer_calls_max=256, reference_calls_max=48, smoke_completed_max=16)), indent=1) + "\n"

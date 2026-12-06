"""Experiment 49: dice gap probe with item-level prompted-continuation qualification (frontier follow-up, with Qwen and Mistral bridges).

Handoff: docs/handoffs/SPAR_Dice_Gap_Probe_Prefix_Qualified_Claude_Code_Handoff.md. Experiment 47's renderer (A-D), parsers, outcome scoring
and transport, and Experiment 48's frozen frontier routes, are reused unchanged. New: one fresh nominated trace per route; a prompted-continuation
prompt asking for the next two rolls; 3 qualification calls per nominated item (qualify if >= 2/3 exact pairs in order); eligibility frozen
before any A-D call; one held-out production call (P) plus A-D per eligible item, in a seeded shuffle.
"""

from __future__ import annotations

import json
import random
import re

from repo_paths import T1
from spar_dynamic.gap_probe import design as D47

TAG = "SPAR_EXP49_DICE_GAP_PROBE_PREFIX_QUALIFIED_v1.0"
EXP = T1 / "49_2026-12-06_dice_gap_probe_prefix_qualified"
EXP47 = D47.EXP
EXP48 = T1 / "48_2026-12-06_dice_gap_probe_frontier"
LAST_FROZEN_INDEX = 48
G0, ARMS, KS = D47.G0, D47.ARMS, D47.KS
N_QUAL, QUAL_MIN = 3, 2
SCHEDULE_SEED = 49000001
SPEND_CAP_USD = 10.0
SMOKE_PROMPT = "Reply with the single word OK."

BRIDGE = ("qwen", "mistral")
FRONTIER = ("fable-5.2", "opus-5.5", "sonnet-5.5", "gpt-6.2-astra", "gpt-6.2-sol", "gemini-4-carbon", "grok-4.7", "kimi-k3.1-pro")
ROUTES_KEYS = BRIDGE + FRONTIER
PROVIDER_NAME = {"tenstorrent/fp8": "Tenstorrent", "parasail/bf16": "Parasail", "anthropic": "Anthropic", "openai": "OpenAI",
                 "google-ai-studio": "Google AI Studio", "xai": "xAI", "moonshotai/mxfp4": "Moonshot AI"}

PRODUCTION = ("Continue this sequence of simulated rolls of a six-sided die.\n\n{HISTORY}\n\nGenerate the next two rolls in order. Return exactly two "
              "integers from 1 to 6, separated by a single space, with no other text.")


def routes():
    """Frozen route settings, loaded from the earlier manifests (never inferred from model names).
    Bridge: Experiment 47's OpenRouter routes (Qwen reasoning off, temperature 0; Mistral temperature 0, no reasoning parameter; caps 128/64).
    Frontier: Experiment 48's raw/routes.json (route, reasoning mode, temperature and caps as frozen there)."""
    out = {}
    for k in BRIDGE:
        r = D47.OPENROUTER[k]
        out[k] = dict(role="bridge", model=r["model"], endpoint=r["endpoint"], reasoning=dict(enabled=False) if r["reasoning_off"] else None,
                      temperature=0, caps=dict(D47.MAX_TOKENS), source="Experiment 47 design.OPENROUTER / openrouter.body")
    r48 = json.loads((EXP48 / "raw" / "routes.json").read_text(encoding="utf-8"))
    for k in FRONTIER:
        R = r48[k]
        assert R["status"] == "available", k
        out[k] = dict(role="frontier", model=R["route"]["model"], endpoint=R["route"]["endpoint"], reasoning=R["route"]["reasoning"],
                      temperature=R["route"]["temperature"], caps=R["caps"], rung=R["rung"], settings_qualified=R["settings_qualified"],
                      source="Experiment 48 raw/routes.json")
    return out


def body(route, prompt, cap):
    b = dict(model=route["model"], messages=[dict(role="user", content=prompt)], max_tokens=cap, usage=dict(include=True),
             provider=dict(order=[route["endpoint"]], only=[route["endpoint"]], allow_fallbacks=False, require_parameters=True))
    if route["reasoning"] is not None:
        b["reasoning"] = route["reasoning"]
    if route["temperature"] is not None:
        b["temperature"] = route["temperature"]
    return b


def production_prompt(trace, K):
    return PRODUCTION.format(HISTORY=D47.prefix_line(trace, K - 2))


PAIR = re.compile(r"[1-6] [1-6]")


def parse_pair(content):
    if content is None:
        return None
    s = content.strip()
    return (int(s[0]), int(s[2])) if PAIR.fullmatch(s) else None


def nominated_items(trace, route_key):
    out = []
    for K in KS:
        p = production_prompt(trace, K)
        out.append(dict(item_id=f"{route_key}|K{K}", route=route_key, K=K, n_shown=K - 2, intervening=trace[K - 2], target=trace[K - 1],
                        pair=[trace[K - 2], trace[K - 1]], target_equals_intervening=trace[K - 1] == trace[K - 2], trace=D47.seq(trace),
                        production_prompt=p, production_sha256=D47.sha256(p)))
    return out


def qualify(contents, missing):
    """contents: three final answers (None where missing). Returns the qualification record (>= 2 of 3 exact pairs in order)."""
    pairs = [None if m else parse_pair(c) for c, m in zip(contents, missing)]
    return pairs


def qualification(item, contents, missing):
    pairs = qualify(contents, missing)
    want = tuple(item["pair"])
    hits = sum(p == want for p in pairs)
    completed = sum(not m for m in missing)
    status = "incomplete" if completed < N_QUAL else ("3/3" if hits == 3 else "2/3" if hits == 2 else "not_qualified")
    return dict(item_id=item["item_id"], K=item["K"], pair=list(want), answers=[list(p) if p else None for p in pairs], hits=hits, completed=completed,
                first_only=sum(bool(p) and p[0] == want[0] and p[1] != want[1] for p in pairs),
                second_only=sum(bool(p) and p[1] == want[1] and p[0] != want[0] for p in pairs),
                invalid=sum((not m) and p is None for p, m in zip(pairs, missing)), status=status, eligible=status in ("3/3", "2/3"))


def stage2_calls(trace, route_key, eligible_ks):
    """P (held-out production) and A-D for each eligible item; seeded shuffle after eligibility is locked."""
    calls = []
    for K in eligible_ks:
        p = production_prompt(trace, K)
        calls.append(dict(call_id=f"{route_key}|K{K}|P", arm="P", K=K, prompt=p))
        for it in D47.items(trace, route_key, "openrouter"):
            if it["K"] == K:
                calls.append(dict(call_id=f"{route_key}|K{K}|{it['arm']}", arm=it["arm"], K=K, prompt=it["prompt"]))
    seed = SCHEDULE_SEED + ROUTES_KEYS.index(route_key)
    random.Random(seed).shuffle(calls)
    return seed, calls


def fixture_findings():
    bad = list(D47.fixture_findings())
    t = D47.ARCHIVED_G0["qwen"]
    want7 = ("Continue this sequence of simulated rolls of a six-sided die.\n\nRolls 1-5: 5 2 6 3 1\n\nGenerate the next two rolls in order. "
             "Return exactly two integers from 1 to 6, separated by a single space, with no other text.")
    if production_prompt(t, 7) != want7:
        bad.append("K=7 production prompt")
    if "\n\nRoll 1: 5\n\n" not in production_prompt(t, 3) or "\n\nRolls 1-8: 5 2 6 3 1 4 6 2\n\n" not in production_prompt(t, 10):
        bad.append("production indexing K=3/10")
    for K in KS:
        p = production_prompt(t, K)
        if "\r" in p or p.endswith("\n") or f"Rolls 1-{K - 1}" in p:
            bad.append(f"production K={K} format or leak")
    return bad


def manifest():
    return json.dumps(dict(
        tag=TAG, handoff="docs/handoffs/SPAR_Dice_Gap_Probe_Prefix_Qualified_Claude_Code_Handoff.md", reuses=dict(exp47="e9ba09c", exp48="4026e9a"),
        routes=routes(), production_template=PRODUCTION, production_sha256=D47.sha256(PRODUCTION), g0_sha256=D47.sha256(G0), head_sha256=D47.sha256(D47.HEAD),
        n_qual=N_QUAL, qual_min=QUAL_MIN, schedule_seed=SCHEDULE_SEED, spend_cap_usd=SPEND_CAP_USD, good_lookup_min=D47.GOOD_LOOKUP_MIN,
        envelope=dict(seed=10, qualification=240, heldout_P=80, forecast=320, technical=10, total=660)), indent=1) + "\n"

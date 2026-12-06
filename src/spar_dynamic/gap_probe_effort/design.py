"""Experiment 50: paired LOW vs MAX reasoning on Experiment 49's originally eligible items (follow-up to Experiment 49).

Handoff: docs/handoffs/SPAR_Dice_Gap_Probe_Max_Reasoning_Claude_Code_Handoff.md. Items, prefixes, keys and routes come from Experiment 49's frozen
files (14 eligible items: 12 frontier, 2 Qwen); prompts from Experiment 49's production prompt and Experiment 47's A-D renderer, unchanged.
LOW = Experiment 49's reasoning setting (Qwen off; frontier 'minimal'); MAX = the highest effort the model documents in OpenRouter's model
metadata (fetched 2026-12-06, before any call). Everything else (model, endpoint, temperature, routing, messages, parser) is identical between
the two; both get the same common total-output cap, fixed in preflight from neutral smoke calls.
"""

from __future__ import annotations

import json
import random

from repo_paths import T1
from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe_prefix import design as D49

TAG = "SPAR_EXP50_DICE_GAP_PROBE_EFFORT_PAIRED_v1.0"
EXP = T1 / "50_2026-12-06_dice_gap_probe_effort_paired"
EXP49 = D49.EXP
LAST_FROZEN_INDEX = 49
CALLS = ("P", "A", "B", "C", "D")
EFFORTS = ("LOW", "MAX")
SCHEDULE_SEED = 50000001
SPEND_CAP_USD = 20.0
CAP_LADDER = (2048, 4096, 8192)        # smallest compatible common cap, chosen in preflight on a neutral prompt
SMOKE_PROMPT = "What is 37 multiplied by 43? Reply with only the number."
SMOKE_ANSWER = "1591"

# OpenRouter model metadata 'reasoning' (fetched 2026-12-06, before any call), and the MAX request derived from it.
REASONING_META = {
    "qwen": {"mandatory": False},
    "fable-5.2": {"mandatory": True, "supported_efforts": ["max", "xhigh", "high", "medium", "low"], "default_effort": "high"},
    "opus-5.5": {"mandatory": True, "supported_efforts": ["max", "xhigh", "high", "medium", "low"], "default_effort": "high"},
    "sonnet-5.5": {"mandatory": True, "supported_efforts": ["max", "xhigh", "high", "medium", "low"], "default_effort": "high"},
    "gpt-6.2-sol": {"mandatory": True, "default_enabled": True, "supported_efforts": ["max", "xhigh", "high", "medium", "low"], "default_effort": "medium"},
    "gemini-4-carbon": {"mandatory": True, "supported_efforts": ["high", "medium", "low"], "default_effort": "medium"},
    "grok-4.7": {"mandatory": True, "default_enabled": True, "supported_efforts": ["xhigh", "high", "medium", "low"], "default_effort": "high"},
}


def max_reasoning(key):
    m = REASONING_META[key]
    if m.get("supported_efforts"):
        return dict(effort=m["supported_efforts"][0]), f"highest documented effort '{m['supported_efforts'][0]}'"
    return dict(enabled=True), "no effort levels documented; reasoning is optional (mandatory false), so MAX = reasoning enabled via the API parameter"


def eligible():
    """Experiment 49's originally eligible items, read from its frozen eligibility and nomination files."""
    out = []
    for k in D49.ROUTES_KEYS:
        e = json.loads((EXP49 / "raw" / k / "eligibility.json").read_text(encoding="utf-8"))
        for K in e.get("eligible_ks", []):
            trace = tuple(int(x) for x in e["nomination"].split(" "))
            out.append(dict(route=k, K=K, item_id=f"{k}|K{K}", trace=D47.seq(trace), intervening=trace[K - 2], target=trace[K - 1],
                            target_equals_intervening=trace[K - 2] == trace[K - 1]))
    return out


def nominated_count():
    return sum(len(json.loads((EXP49 / "raw" / k / "nominated_items.json").read_text(encoding="utf-8"))) for k in D49.ROUTES_KEYS)


def prompts(item):
    trace = tuple(int(x) for x in item["trace"].split(" "))
    K = item["K"]
    out = {"P": D49.production_prompt(trace, K)}
    for it in D47.items(trace, item["route"], "openrouter"):
        if it["K"] == K:
            out[it["arm"]] = it["prompt"]
    return out


def route_pair(key, cap, max_reasoning_req):
    r = D49.routes()[key]
    base = dict(model=r["model"], endpoint=r["endpoint"], temperature=r["temperature"])
    return dict(LOW=dict(base, reasoning=r["reasoning"], cap=cap), MAX=dict(base, reasoning=max_reasoning_req, cap=cap))


def schedule(items, paired_routes):
    calls = []
    for it in items:
        if it["route"] not in paired_routes:
            continue
        P = prompts(it)
        for c in CALLS:
            for e in EFFORTS:
                calls.append(dict(call_id=f"{it['item_id']}|{c}|{e}", item_id=it["item_id"], route=it["route"], K=it["K"], call=c, effort=e,
                                  prompt=P[c], prompt_sha256=D47.sha256(P[c])))
    random.Random(SCHEDULE_SEED).shuffle(calls)
    return calls


def manifest():
    its = eligible()
    return json.dumps(dict(
        tag=TAG, handoff="docs/handoffs/SPAR_Dice_Gap_Probe_Max_Reasoning_Claude_Code_Handoff.md", based_on="Experiment 49 (01d71e2)",
        nominated=nominated_count(), eligible=len(its), eligible_by_route={k: sum(i["route"] == k for i in its) for k in D49.ROUTES_KEYS},
        items=[{x: i[x] for x in ("item_id", "trace", "intervening", "target")} | {"prompt_sha256": {c: D47.sha256(p) for c, p in prompts(i).items()}} for i in its],
        reasoning_meta=REASONING_META, max_requests={k: max_reasoning(k)[0] for k in REASONING_META}, low_requests={k: D49.routes()[k]["reasoning"] for k in REASONING_META},
        cap_ladder=CAP_LADDER, smoke_prompt=SMOKE_PROMPT, schedule_seed=SCHEDULE_SEED, spend_cap_usd=SPEND_CAP_USD,
        envelope=dict(scored_max=len(its) * 5 * 2)), indent=1) + "\n"

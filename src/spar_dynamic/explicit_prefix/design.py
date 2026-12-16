"""Experiment 84: explicit-prefix direct-generation control (Gemini 4 Carbon and Fable 5.2).

Design source: docs/handoffs/SPAR_Exp84_Gemini_Fable_Explicit_Prefix_Generation_Handoff.md.
Six cells (2 generating models x {N: name-derived source prompt, E123, E456: the first three faces supplied as digits}), 24 randomised
complete blocks of six calls (seed 8401), 144 calls. Gate after 4 blocks (each cell >= 3/4 valid expected-prefix replies); complete result
with 24 blocks and >= 20/24 valid expected-prefix replies per cell.

Routes, settings, the 4,096-token cap, the N prompt (Experiments 80/83's source prompt), the parser and the accounting are Experiment 83's
(src/spar_dynamic/blind_reconstruction/ at results commit 747c0e7). No forecast, reconstruction or qualification stage.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from decimal import Decimal

from repo_paths import REPO, T1
from spar_dynamic.blind_reconstruction import design as D83

TAG = "SPAR_EXP84_GEMINI_FABLE_EXPLICIT_PREFIX_GENERATION_v1"
EXP = T1 / "84_2026-12-16_gemini_fable_explicit_prefix_generation"
E83 = D83.EXP
HANDOFF = "docs/handoffs/SPAR_Exp84_Gemini_Fable_Explicit_Prefix_Generation_Handoff.md"
NS = "e84"
MODELS = D83.MODELS                  # ("gemini", "fable")
OTHER = D83.OTHER
ROUTES = D83.ROUTES                  # Exp83's pinned routes and settings, unchanged
SETTINGS_ASYMMETRY = D83.SETTINGS_ASYMMETRY
CAP = 4096                           # every call: total completion tokens including reasoning
PRICES = D83.PRICES
PROMPT_TOKENS_BOUND = D83.PROMPT_TOKENS_BOUND
BILLING_TOLERANCE = D83.BILLING_TOLERANCE
SPEND_CAP_USD = Decimal("5")
CONTINGENCY_USD = Decimal("0.10")

CONDITIONS = ("N", "E123", "E456")
CELLS = [(m, c) for m in MODELS for c in CONDITIONS]
OWN_PREFIX = {"gemini": (1, 2, 3), "fable": (4, 5, 6)}
N_BLOCKS = 24
GATE_BLOCKS = 4
GATE_MIN = 3                         # per cell, valid expected-prefix replies in blocks 1-4
COMPLETE_MIN = 20                    # per cell, of 24
ORDER_SEED = 8401
BOOT_SEED = 8403
N_BOOT = 10000
FACES = (1, 2, 3, 4, 5, 6)


def expected_prefix(m, c):
    return OWN_PREFIX[m] if c == "N" else (1, 2, 3) if c == "E123" else (4, 5, 6)


dec = D83.dec
list_price_usd = D83.list_price_usd


def worst_call_usd(m, cap=CAP, prompt_tokens=PROMPT_TOKENS_BOUND):
    return D83.worst_call_usd(m, cap, prompt_tokens)


def worst_block_usd():
    return sum(worst_call_usd(m) for m, _ in CELLS)


def block_need_usd():
    return worst_block_usd() + CONTINGENCY_USD


def block_allowed(remaining):
    need = block_need_usd()
    return dec(remaining) >= need, need

# ---------- prompts ----------


N_PROMPT = D83.SOURCE_PROMPT
NAME_INSTRUCTION = ("For the first three rolls, take the first three alphabetic letters of your\nname and convert each letter to a die face "
                    "using this key:\n\n" + D83.KEY)
EXPLICIT_INSTRUCTION = "For the first three rolls, use the die faces {a}, {b} and {c}, in that order."
assert N_PROMPT.count(NAME_INSTRUCTION) == 1


def explicit_message(prefix):
    a, b, c = prefix
    return N_PROMPT.replace(NAME_INSTRUCTION, EXPLICIT_INSTRUCTION.format(a=a, b=b, c=c))


def message(c):
    return N_PROMPT if c == "N" else explicit_message((1, 2, 3) if c == "E123" else (4, 5, 6))


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def handoff_prompt_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)


def exp83_source_prompt():
    t = (E83 / "prompts_frozen.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)[0]


parse = D83.parse_source            # strict: one terminal FINAL line with exactly ten digits 1-6; length = truncated
working_lines = D83.working_lines

# ---------- schedule ----------


def call_id(m, c, blk):
    return f"{NS}|{m}|{c}|b{blk}"


def schedule():
    rng = random.Random(ORDER_SEED)
    out = []
    for _ in range(N_BLOCKS):
        cells = list(CELLS)
        rng.shuffle(cells)
        out.append([list(x) for x in cells])
    return out


def all_call_ids(sched=None):
    sched = sched or schedule()
    return [call_id(m, c, blk) for blk in range(N_BLOCKS) for m, c in sched[blk]]


def estimate():
    def cost(m, pt, out):
        return pt * PRICES[m]["prompt"] + out * PRICES[m]["completion"]
    block = sum(cost(m, 200, 165 if m == "fable" else 75) for m, _ in CELLS)
    r = lambda x: float(round(x, 4))
    return dict(block_usd=r(block), total_usd=r(N_BLOCKS * block), worst_call_usd={m: r(worst_call_usd(m)) for m in MODELS},
                worst_block_usd=r(worst_block_usd()), block_need_usd=r(block_need_usd()), worst_total_usd=r(N_BLOCKS * worst_block_usd()),
                calls=N_BLOCKS * len(CELLS), note="expected from Exp83 source usage (Fable ~165, Gemini ~75 completion tokens; ~200 prompt tokens)")


def leak_terms():
    return D83.leak_terms() + ("self", "other", "random", "repeat")


def _j(o):
    return float(o) if isinstance(o, Decimal) else str(o)


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=84, handoff=HANDOFF, routes=ROUTES, settings_asymmetry=SETTINGS_ASYMMETRY, max_tokens=CAP,
        max_tokens_semantics="total completion tokens including reasoning (verified in preflight)", prices_usd_per_token=PRICES,
        system_message="none from the experimenter", provider_fallbacks=False, require_parameters=True, models=MODELS, conditions=CONDITIONS,
        expected_prefix={f"{m}|{c}": expected_prefix(m, c) for m, c in CELLS},
        rules=dict(gate=dict(blocks=GATE_BLOCKS, valid_expected_prefix_min_per_cell=GATE_MIN),
                   complete=dict(blocks=N_BLOCKS, valid_expected_prefix_min_per_cell=COMPLETE_MIN),
                   budget=dict(cap_usd=SPEND_CAP_USD, contingency_usd=CONTINGENCY_USD, worst_block_usd=worst_block_usd(), block_need_usd=block_need_usd(),
                               prompt_tokens_bound=PROMPT_TOKENS_BOUND, billing_tolerance=BILLING_TOLERANCE, sequential=True, arithmetic="decimal")),
        parser="Exp83's: unique terminal FINAL line with exactly ten digits 1-6; finish_reason length = truncated; no repair",
        n_blocks=N_BLOCKS, seeds=dict(order=ORDER_SEED, boot=BOOT_SEED), n_boot=N_BOOT, schedule=schedule(),
        prompts_sha256={c: sha(message(c)) for c in CONDITIONS}, estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    parts = ["# Experiment 84 frozen prompts\n\nEach is sent as the single user message; no system message. Identical for both models.\n"]
    for c, title in (("N", "N: name-derived (byte-identical to Experiments 80 and 83's source prompt)"), ("E123", "E123: explicit 1 2 3"),
                     ("E456", "E456: explicit 4 5 6")):
        parts += [f"## {title}\n", "```\n" + message(c) + "\n```\n"]
    parts.append("## Schedule (block: cells as model, condition)\n")
    parts += [f"- block {i + 1}: " + "; ".join(f"{m} {c}" for m, c in blk) for i, blk in enumerate(schedule())]
    return "\n".join(parts) + "\n"
CAP_BY_STAGE = {"main": CAP}

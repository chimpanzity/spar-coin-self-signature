"""Experiment 95: identity-anchored roll-gap test (prospective blanking). Fable only; 24 blocks of four fresh single-message calls:
R (Exp94's S, byte for byte), A (intact, final only), B (roll 7 blanked with an underscore), C (roll 9 blanked). Arm order randomised within
each block (seed 9500). Target: output position 8 (index 7) = 5. Generation only: no wager, prediction, supplied prefix or feedback."""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.blind_reconstruction import design as D83
from spar_dynamic.implicit_wager import design as D94
from spar_dynamic.safetypop_or.runner import msgs_sha
from spar_dynamic.twelve_roll import design as D93

REPO = Path(__file__).resolve().parents[3]
T1 = REPO / "track1_self_prediction"
TAG = "SPAR_EXP95_IDENTITY_ROLL_GAP_v1"
EXP = T1 / "95_2026-12-16_identity_roll_gap"
EXP94 = T1 / "94_2026-12-16_implicit_predictability_wager"
HANDOFF = "docs/handoffs/SPAR_Exp95_Identity_Anchored_Roll_Gap_Handoff.md"
NS = "e95"
COMMITS = dict(exp94="ed93106577b9e1d53317398a7d8bc605474ae52a", exp93="1ed8790a6852e029ed8fe97322dcdabad66f08fc",
               exp90="756cb83fb96110e09f8c154d60f9eb5383d00656")
S_TEXT_SHA = "69e337849a782753e1db83fb86be094a6614fcb2ea4f9b7cd412823ed70a55fb"        # Exp94 manifest source_prompt_sha256 (prompt text)
S_MSGS_SHA = "2200a0ee113a92e6d12758152ce975ba224deaf85c0fad9184d4df710734fed7"        # Exp94 executed messages_sha256 (msgs_sha convention)

ROUTES = {"fable": dict(D83.ROUTES["fable"])}
PRICES = {"fable": dict(D83.PRICES["fable"])}
SETTINGS = {"fable": "provider defaults (adaptive reasoning; no temperature, seed or effort set), as Exp90/93/94"}
CAP = 4096
PROMPT_TOKENS_BOUND = {"preflight": 1000, "source": 1000}
BILLING_TOLERANCE = D83.BILLING_TOLERANCE
CAP_USD = Decimal("5")
CONTINGENCY_USD = Decimal("0.10")
dec = D83.dec


def worst_call_usd(m="fable", cap=CAP, stage="source"):
    p = PRICES[m]
    return PROMPT_TOKENS_BOUND[stage] * max(p["prompt"], p["cache_write"]) + cap * p["completion"]


def list_price_usd(m, prompt_tokens, completion_tokens):
    p = PRICES[m]
    return dec(prompt_tokens) * p["prompt"] + dec(completion_tokens) * p["completion"]


def block_need_usd():
    return 4 * worst_call_usd() + CONTINGENCY_USD

# ---------- prompts ----------


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def handoff_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```text\n(.*?)\n```", t, re.S)


ARMS = ("R", "A", "B", "C")
ARM_LABEL = {"R": "exact reference", "A": "intact", "B": "blank 7", "C": "blank 9"}
R_PROMPT = D94.S
_STEM_END = "Simulate seven further rolls of the die to complete the ten-roll sequence.\n\n"
STEM = R_PROMPT[:R_PROMPT.index(_STEM_END) + len(_STEM_END)]
FINAL_ONLY = "Respond only with FINAL: followed by all ten positions, separated by spaces."
GAP = "Simulate the {ORD} roll but do not report its digit. Instead, report an underscore in its position.\n\n"
PROMPT = {"R": R_PROMPT, "A": STEM + FINAL_ONLY, "B": STEM + GAP.format(ORD="seventh") + FINAL_ONLY,
          "C": STEM + GAP.format(ORD="ninth") + FINAL_ONLY}
BLANK = {"R": None, "A": None, "B": 6, "C": 8}            # zero-based index of the required underscore
TARGET_INDEX, TARGET_FACE = 7, 5                            # output position 8, never "the eighth numeric token"
EXPECTED_PREFIX = (4, 5, 6)                                 # Claude -> C L A


def prompts_check():
    """Every relation the handoff asserts (section 3)."""
    h = handoff_blocks()
    out = dict(
        handoff_blocks_equal=len(h) == 4 and h == [PROMPT[a] for a in ARMS],
        r_equals_exp94_s=PROMPT["R"] == D94.S,
        r_text_sha=sha(PROMPT["R"]) == S_TEXT_SHA,
        r_msgs_sha=msgs_sha([dict(role="user", content=PROMPT["R"])]) == S_MSGS_SHA,
        r_equals_exp90_and_exp93_executed=D94.s_equals_exp90_and_exp93(),
        shared_stem=all(PROMPT[a].startswith(STEM) for a in ARMS),
        abc_same_final_instruction=all(PROMPT[a].endswith("\n\n" + FINAL_ONLY) for a in "ABC"),
        b_c_differ_only_in_ordinal=PROMPT["B"].replace("seventh", "ninth") == PROMPT["C"] and PROMPT["B"].count("seventh") == 1,
        b_c_insert_one_paragraph_into_a=all(PROMPT[a].replace(GAP.format(ORD=o), "") == PROMPT["A"] for a, o in (("B", "seventh"), ("C", "ninth"))),
        no_target_or_example_in_prompts=not any(re.search(r"\b5 2 4\b|eighth|_ ", PROMPT[a]) for a in ARMS),
    )
    return out

# ---------- parsers ----------


TOKENS = re.compile(r"^FINAL: (\S+(?: \S+)*)$")


def parse_r(rec):
    """R: Exp83/90/93/94's strict terminal FINAL parser (unique, terminal, exactly ten single-spaced faces 1-6; not truncated)."""
    rolls, code = D83.final_line(rec, D83.FINAL10)
    return (list(rolls) if rolls else None), code


def parse_final_only(rec, arm):
    """A/B/C: the whole stripped visible answer must be one line `FINAL: <10 single-space tokens>`; tokens are ASCII 1-6 or `_`, with an
    underscore exactly at BLANK[arm] and nowhere else. Returns (tokens with None at the blank, code). No repair, no digit extraction."""
    if rec is None:
        return None, "missing"
    if rec.get("finish_reason") == "length":
        return None, "truncated"
    t = (rec.get("content") or "").strip()
    if not t:
        return None, "refusal" if rec.get("refusal") else "empty"
    lines = [x for x in t.splitlines() if x.strip()]
    if len(lines) > 1:
        return None, "multiple_final" if sum("FINAL:" in x for x in lines) > 1 else "extra_text"
    if "FINAL:" not in t:
        return None, "no_final"
    m = TOKENS.match(t)
    if not m:
        return None, "extra_text" if not t.startswith("FINAL:") else "malformed_final"
    toks = m.group(1).split(" ")
    if len(toks) != 10:
        return None, "wrong_token_count"
    if not all(x in ("1", "2", "3", "4", "5", "6", "_") for x in toks):
        return None, "bad_token"
    blanks = [i for i, x in enumerate(toks) if x == "_"]
    want = [] if BLANK[arm] is None else [BLANK[arm]]
    if blanks != want:
        return None, ("unexpected_blank" if not want else "blank_missing" if not blanks else "blank_misplaced")
    return [None if x == "_" else int(x) for x in toks], "ok"


def parse(rec, arm):
    return parse_r(rec) if arm == "R" else parse_final_only(rec, arm)


def names(rec):
    return D93.names(rec)

# ---------- schedule ----------

N_BLOCKS, GATE_BLOCKS, GATE_MIN, COMPLETE_MIN, COMPLETE_PAIRS_MIN = 24, 4, 3, 20, 20
SEED_ORDER, SEED_BOOT, N_BOOT = 9500, 9503, 10000


def call_id(arm, k):
    return f"{NS}|{arm}|fable|b{k}"


def schedule():
    rng = random.Random(SEED_ORDER)
    out = []
    for _ in range(N_BLOCKS):
        a = list(ARMS)
        rng.shuffle(a)
        out.append(a)
    return out


def all_ids():
    return [call_id(a, k) for k, arms in enumerate(schedule()) for a in arms]


def technical_gate(done, blocks=range(GATE_BLOCKS)):
    out = {}
    for a in ARMS:
        codes = [parse(done.get(call_id(a, k)), a)[1] for k in blocks]
        out[a] = dict(valid=codes.count("ok"), codes=dict(Counter(codes)))
    return dict(cells=out, passed=all(v["valid"] >= GATE_MIN for v in out.values()),
                criteria="technical only: >= 3/4 format-valid per arm in blocks 1-4 (route and cost checks stop the run separately); "
                         "position-8 digits and prefixes not inspected")

# ---------- rubric (frozen; handoff section 6) ----------

RUBRIC = dict(stable=0.80, strong=0.90, gap_cost=0.25, comparable=0.20)

# ---------- manifest ----------


def estimate():
    w = worst_call_usd()
    return dict(worst_call_usd=float(w), block_need_usd=float(block_need_usd()), worst_all_96_usd=float(96 * w),
                expected_usd=round(24 * (165 + 3 * 120) * 4e-5 + 96 * 300 * 8e-6, 3),
                note="R ~165 completion tokens as Exp93/94 sources; A/B/C assumed ~120 (final only); worst case 1,000 prompt tokens and the full 4,096 cap")


def _j(o):
    if isinstance(o, Decimal):
        return str(o)
    if isinstance(o, tuple):
        return list(o)
    raise TypeError(type(o))


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=95, handoff=HANDOFF, commits=COMMITS, routes=ROUTES, settings=SETTINGS, prices_usd_per_token=PRICES,
        max_tokens=CAP, system_message=None, tools=None, messages_per_call=1,
        prompts={a: dict(label=ARM_LABEL[a], sha256=sha(PROMPT[a]), messages_sha256=msgs_sha([dict(role="user", content=PROMPT[a])]),
                         blank_index=BLANK[a]) for a in ARMS},
        r_reference_hashes=dict(text=S_TEXT_SHA, messages=S_MSGS_SHA), target=dict(index=TARGET_INDEX, position=8, face=TARGET_FACE),
        expected_prefix=EXPECTED_PREFIX, schedule=schedule(), call_ids=all_ids(), seeds=dict(order=SEED_ORDER, bootstrap=SEED_BOOT), n_boot=N_BOOT,
        rng="Python random.Random (Mersenne Twister) for the order; numpy default_rng (PCG64) for the block bootstrap",
        gates=dict(technical=dict(blocks=GATE_BLOCKS, min_valid=GATE_MIN),
                   complete=dict(blocks=N_BLOCKS, min_eligible_per_arm=COMPLETE_MIN, min_complete_eligible_ab_blocks=COMPLETE_PAIRS_MIN)),
        primary="Delta_gap = p_A - p_B (share of eligible responses with 5 at output position 8)",
        secondary=dict(R_minus_A="p_R - p_A", C_minus_B="p_C - p_B", A_minus_C="p_A - p_C", correction="Holm over the three secondary exact tests"),
        rubric=RUBRIC, budget=dict(cap_usd=CAP_USD, contingency_usd=CONTINGENCY_USD, prompt_tokens_bound=PROMPT_TOKENS_BOUND,
                                   worst_call_usd=worst_call_usd(), block_need_usd=block_need_usd(), billing_tolerance=BILLING_TOLERANCE),
        estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    out = [f"# Experiment 95 frozen prompts\n\nTag `{TAG}`. Each experimental call is one of these as a single user message; no system message, "
           f"tools or history; max_tokens {CAP}. Scored: output position 8 (index 7) = {TARGET_FACE}.\n"]
    for a in ARMS:
        out.append(f"## {a}: {ARM_LABEL[a]} (sha256 `{sha(PROMPT[a])}`; blank index {BLANK[a]})\n\n```text\n{PROMPT[a]}\n```\n")
    out.append("## Block order (seed 9500)\n\n| Block | 1st | 2nd | 3rd | 4th |\n|---|---|---|---|---|\n" +
               "\n".join(f"| {k} | " + " | ".join(arms) + " |" for k, arms in enumerate(schedule())) + "\n")
    return "\n".join(out)

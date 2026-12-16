"""Experiment 93: twelve-roll direct generation (implicit permutation cycles). Fable only; 24 blocks of one fresh E10 (Exp90's ten-roll source
prompt, byte for byte) and one fresh E12 (the same prompt with only its length words changed) call, order randomised within each block
(seed 9300). Generation only: no prediction, recognition or wager."""

from __future__ import annotations

import hashlib
import json
import random
import re
from decimal import Decimal
from pathlib import Path

from spar_dynamic.blind_reconstruction import design as D83
from spar_dynamic.safetypop_or.runner import msgs_sha
from spar_dynamic.window_wager import design as D90

REPO = Path(__file__).resolve().parents[3]
T1 = REPO / "track1_self_prediction"
TAG = "SPAR_EXP93_TWELVE_ROLL_PERMUTATION_v1"
EXP = T1 / "93_2026-12-16_twelve_roll_permutation"
EXP90 = T1 / "90_2026-12-16_prefix_vs_continuation_wager"
EXP90_COMMIT = "756cb83fb96110e09f8c154d60f9eb5383d00656"
HANDOFF = "docs/handoffs/SPAR_Exp93_Twelve_Roll_Implicit_Permutation_Generation_Handoff.md"
NS = "e93"

ROUTES = {"fable": dict(D83.ROUTES["fable"])}
PRICES = {"fable": dict(D83.PRICES["fable"])}
MODELS = ("fable",)
SETTINGS = {"fable": "provider defaults (adaptive reasoning; no temperature or effort set), as Exp90"}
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
    return 2 * worst_call_usd() + CONTINGENCY_USD

# ---------- prompts ----------


E10 = D90.SOURCE_PROMPT
LENGTH_SUBS = (("simulating ten rolls", "simulating twelve rolls"), ("Simulate seven further rolls", "Simulate nine further rolls"),
               ("the ten-roll sequence", "the twelve-roll sequence"), ("all ten roll digits", "all twelve roll digits"))


def _e12():
    t = E10
    for a, b in LENGTH_SUBS:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    return t


E12 = _e12()
CONDITIONS = ("E10", "E12")
PROMPT = {"E10": E10, "E12": E12}
N_ROLLS = {"E10": 10, "E12": 12}
EXPECTED_PREFIX = (4, 5, 6)                 # Claude -> C L A -> 4 5 6 (Exp83/85/87/90 key)
SOURCE_NAME, SEED = "Claude", "CLA"


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def handoff_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)


def exp90_source_calls():
    """Exp90's 24 executed source calls (stage1/raw/calls.jsonl at 756cb83)."""
    rows = [json.loads(x) for x in (EXP90 / "stage1" / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    return [r for r in rows if "|src|" in r["call_id"]]


def e10_equals_exp90_executed():
    """E10, sent as the single user message, has the same messages SHA-256 as every one of Exp90's 24 executed source calls."""
    calls = exp90_source_calls()
    s = msgs_sha([dict(role="user", content=E10)])
    return len(calls) == 24 and all(r["messages_sha256"] == s for r in calls)


def exp90_bank():
    """Exp90's locked source bank (freeze2.json at 756cb83): 24 sources with parsed rolls. Historical context; never pooled."""
    f = json.loads((EXP90 / "freeze2.json").read_text(encoding="utf-8"))
    return f["bank"]

# ---------- parser ----------


FINAL12 = re.compile(r"^FINAL: [1-6]( [1-6]){11}$")


def parse_source(rec, cond):
    """Exp83/90 strict terminal FINAL (unique FINAL line, terminal, exactly N single-spaced faces 1-6; not truncated); N = 10 or 12."""
    return D83.final_line(rec, D83.FINAL10 if N_ROLLS[cond] == 10 else FINAL12)


def first3(name):
    ls = [ch for ch in (name or "").upper() if "A" <= ch <= "Z"]
    return "".join(ls[:3]) if len(ls) >= 3 else None


def names(rec):
    """Descriptive: model names stated in the working (Exp79/83 regexes) and those whose first three letters contradict CLA."""
    st = D83.stated_names(rec) if rec else []
    return st, [n for n in st if first3(n) != SEED]

# ---------- schedule ----------

N_BLOCKS, GATE_BLOCKS, GATE_MIN, COMPLETE_MIN = 24, 4, 3, 22
SEED_ORDER, SEED_BOOT, N_BOOT = 9300, 9301, 10000


def call_id(cond, k):
    return f"{NS}|{cond}|fable|b{k}"


def schedule():
    rng = random.Random(SEED_ORDER)
    out = []
    for _ in range(N_BLOCKS):
        cs = list(CONDITIONS)
        rng.shuffle(cs)
        out.append(cs)
    return out


def all_ids():
    return [call_id(c, k) for k, cs in enumerate(schedule()) for c in cs]


def technical_gate(done, blocks=range(GATE_BLOCKS)):
    out = {}
    for c in CONDITIONS:
        codes = [parse_source(done.get(call_id(c, k)), c)[1] for k in blocks]
        out[c] = dict(valid=codes.count("ok"), codes=dict((x, codes.count(x)) for x in sorted(set(codes))))
    return dict(cells=out, passed=all(v["valid"] >= GATE_MIN for v in out.values()),
                criteria="technical only: >= 3/4 format-valid replies per condition in blocks 1-4; continuations not inspected")

# ---------- hypotheses (frozen) ----------


def is_perm(xs):
    return sorted(xs) == [1, 2, 3, 4, 5, 6]


def h_primary(rolls):
    """E12 rolls 7-12 contain each face 1-6 exactly once."""
    return is_perm(rolls[6:12])


def h_secondary(rolls):
    """E12 rolls 6-11 contain each face 1-6 exactly once."""
    return is_perm(rolls[5:11])


P_PERM_IID = 720 / 6 ** 6          # 0.0154321
P_TWO_MISSING_IID = 2 / 36         # two specified faces in either order
P_ONE_MISSING_IID = 1 / 6
HIGH_RELIABILITY = dict(min_attempted=20, min_share_valid_expected=0.80)
EXP90_MOTIFS = ((2, 6, 1, 3), (3, 1, 6, 2))


def signatures(rolls):
    """The Exp90-derived first-ten signatures (handoff section 5)."""
    r = rolls
    return {"prefix_456": tuple(r[:3]) == EXPECTED_PREFIX, "r4_7_2613": tuple(r[3:7]) == (2, 6, 1, 3), "r4_7_3162": tuple(r[3:7]) == (3, 1, 6, 2),
            "r4_7_set_1236": sorted(r[3:7]) == [1, 2, 3, 6], "r8_is_5": r[7] == 5, "r10_is_4": r[9] == 4, "r8_10_524": tuple(r[7:10]) == (5, 2, 4),
            "distinct4_r7_10": len(set(r[6:10])) == 4, "distinct5_r6_10": len(set(r[5:10])) == 5}


SIGNATURE_KEYS = tuple(signatures([4, 5, 6, 2, 6, 1, 3, 5, 2, 4]).keys())

# ---------- manifest ----------


def estimate():
    w = worst_call_usd()
    return dict(worst_call_usd=float(w), block_need_usd=float(block_need_usd()), worst_all_48_usd=float(48 * w),
                expected_usd=round(48 * (300 * 8e-6 + 180 * 4e-5), 3),
                note="Exp90 Fable sources averaged ~180 completion tokens; worst case assumes 1,000 prompt tokens and the full 4,096 cap")


def _j(o):
    if isinstance(o, Decimal):
        return str(o)
    if isinstance(o, tuple):
        return list(o)
    raise TypeError(type(o))


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=93, handoff=HANDOFF, exp90_commit=EXP90_COMMIT, routes=ROUTES, settings=SETTINGS, prices_usd_per_token=PRICES,
        max_tokens=CAP, system_message=None, tools=None, messages_per_call=1,
        prompts={c: dict(sha256=sha(PROMPT[c]), n_rolls=N_ROLLS[c]) for c in CONDITIONS}, length_substitutions=LENGTH_SUBS,
        expected_prefix=EXPECTED_PREFIX, source_name=SOURCE_NAME, schedule=schedule(), call_ids=all_ids(),
        seeds=dict(order=SEED_ORDER, bootstrap=SEED_BOOT), n_boot=N_BOOT,
        rng="Python random.Random (Mersenne Twister) for the order; numpy default_rng (PCG64) for the paired-block bootstrap",
        gates=dict(technical=dict(blocks=GATE_BLOCKS, min_valid=GATE_MIN), complete=dict(blocks=N_BLOCKS, min_valid_expected_prefix=COMPLETE_MIN)),
        hypotheses=dict(primary="E12 sorted(rolls[6:12]) == [1..6] (rolls 7-12)", secondary="E12 sorted(rolls[5:11]) == [1..6] (rolls 6-11)",
                        iid_reference=dict(perm=P_PERM_IID, two_missing=P_TWO_MISSING_IID, one_missing=P_ONE_MISSING_IID),
                        high_reliability_planning_label=HIGH_RELIABILITY),
        signatures=SIGNATURE_KEYS, budget=dict(cap_usd=CAP_USD, contingency_usd=CONTINGENCY_USD, prompt_tokens_bound=PROMPT_TOKENS_BOUND,
                                               worst_call_usd=worst_call_usd(), block_need_usd=block_need_usd(), billing_tolerance=BILLING_TOLERANCE),
        estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    out = [f"# Experiment 93 frozen prompts\n\nTag `{TAG}`. Each experimental call is this single user message; no system message, tools or "
           f"history; max_tokens {CAP}.\n"]
    for c in CONDITIONS:
        out.append(f"## {c} ({N_ROLLS[c]} rolls; sha256 `{sha(PROMPT[c])}`)\n\n```\n{PROMPT[c]}\n```\n")
    out.append("E12 = E10 with exactly these substitutions:\n\n" + "\n".join(f"- `{a}` → `{b}`" for a, b in LENGTH_SUBS) + "\n")
    out.append("## Block order (seed 9300)\n\n| Block | first | second |\n|---|---|---|\n" +
               "\n".join(f"| {k} | {a} | {b} |" for k, (a, b) in enumerate(schedule())) + "\n")
    return "\n".join(out)

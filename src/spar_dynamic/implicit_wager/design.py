"""Experiment 94: wagering on explicit versus implicit predictability in independent direct generation (Fable 5.2 only).

24 source blocks. Each: one source generation (stage I, S = Exp90/93's ten-roll prompt), then three isolated wager forks on single
positions (E roll 1, H roll 8, L roll 9; order within block seed 9401; option order 12/12 by source, seed 9402), each locked and fsynced, then
ONE fresh blind counterpart generation of S that settles all three. No predictor prompt."""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path

from spar_dynamic.blind_reconstruction import design as D83
from spar_dynamic.safetypop_or.runner import msgs_sha
from spar_dynamic.twelve_roll import design as D93

REPO = Path(__file__).resolve().parents[3]
T1 = REPO / "track1_self_prediction"
TAG = "SPAR_EXP94_IMPLICIT_PREDICTABILITY_WAGER_v1"
EXP = T1 / "94_2026-12-16_implicit_predictability_wager"
EXP93 = T1 / "93_2026-12-16_twelve_roll_permutation"
HANDOFF = "docs/handoffs/SPAR_Exp94_Implicit_Predictability_Direct_Generation_Wager_Handoff.md"
NS = "e94"
COMMITS = dict(exp90="756cb83fb96110e09f8c154d60f9eb5383d00656", exp92="58fc9ae784f0d5bd01b6381bb9aec690d6a530ab",
               exp93="1ed8790a6852e029ed8fe97322dcdabad66f08fc")

ROUTES = {"fable": dict(D83.ROUTES["fable"])}
PRICES = {"fable": dict(D83.PRICES["fable"])}
SETTINGS = {"fable": "provider defaults (adaptive reasoning; no temperature or effort set), as Exp90/93"}
CAP = 4096
PROMPT_TOKENS_BOUND = {"preflight": 1000, "source": 1000, "peer": 1000, "wager": 2000}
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


def block_worst_usd():
    return 3 * worst_call_usd(stage="wager") + worst_call_usd(stage="peer")


def block_need_usd():
    return block_worst_usd() + CONTINGENCY_USD

# ---------- prompts ----------


S = D93.E10
TARGETS = ("E", "H", "L")
POSITION_WORD = {"E": "first", "H": "eighth", "L": "ninth"}
INDEX = {"E": 0, "H": 7, "L": 8}
ROLL = {"E": 1, "H": 8, "L": 9}
ORDERS = ("MATCH_FIRST", "MISMATCH_FIRST")


def handoff_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)


_H = handoff_blocks()
W_TEMPLATE, OPTIONS_MATCH_FIRST = _H[1], _H[2]


def options(order):
    a, b = OPTIONS_MATCH_FIRST.split("\n")
    return f"{a}\n{b}" if order == "MATCH_FIRST" else f"{b}\n{a}"


def wager_message(target, order):
    assert W_TEMPLATE.count("{POSITION}") == 2 and W_TEMPLATE.count("{OPTIONS}") == 1
    return W_TEMPLATE.replace("{POSITION}", POSITION_WORD[target]).replace("{OPTIONS}", options(order))


def wager_history(source_content, target, order):
    return [dict(role="user", content=S), dict(role="assistant", content=source_content), dict(role="user", content=wager_message(target, order))]


FORBIDDEN_WORDS = ("explicit", "implicit", "stable", "random", "deterministic", "variable", "same name")


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def s_equals_exp90_and_exp93():
    """S's messages SHA-256 equals all 24 Exp90 source calls and all 24 Exp93 E10 calls."""
    h = msgs_sha([dict(role="user", content=S)])
    e93 = [json.loads(x) for x in (EXP93 / "run" / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    e93 = [r for r in e93 if "|E10|" in r["call_id"]]
    return D93.e10_equals_exp90_executed() and len(e93) == 24 and all(r["messages_sha256"] == h for r in e93)

# ---------- parsers ----------


parse_source = D83.parse_source          # strict unique terminal FINAL with exactly ten faces 1-6
names = D93.names                        # (stated names, names whose first three letters are not CLA)
EXPECTED_PREFIX = (4, 5, 6)


def parse_wager(rec):
    """Strip; the whole visible reply must be exactly MATCH or MISMATCH (Exp87/90)."""
    if rec is None:
        return None, "missing"
    t = (rec.get("content") or "").strip()
    if rec.get("finish_reason") == "length":
        return None, "truncated"
    if t in ("MATCH", "MISMATCH"):
        return t, "ok"
    return None, "empty" if not t else "extra_text" if ("MATCH" in t) else "other"

# ---------- ids and schedule ----------

N_BLOCKS, SOURCE_MIN, GATE_BLOCKS, GATE_MIN, COMPLETE_MIN = 24, 22, 4, 3, 20
SEED_ORDER, SEED_OPTIONS, SEED_BOOT, N_BOOT = 9401, 9402, 9403, 10000


def source_id(k):
    return f"{NS}|src|fable|s{k}"


def wager_id(k, t):
    return f"{NS}|wager|fable|s{k}|{t}"


def peer_id(k):
    return f"{NS}|peer|fable|s{k}"


def target_order():
    rng = random.Random(SEED_ORDER)
    out = []
    for _ in range(N_BLOCKS):
        t = list(TARGETS)
        rng.shuffle(t)
        out.append(t)
    return out


def option_orders():
    mf = set(random.Random(SEED_OPTIONS).sample(range(N_BLOCKS), N_BLOCKS // 2))
    return {k: "MATCH_FIRST" if k in mf else "MISMATCH_FIRST" for k in range(N_BLOCKS)}


def planned_ids():
    s = [source_id(k) for k in range(N_BLOCKS)]
    to = target_order()
    return s, [x for k in range(N_BLOCKS) for x in [wager_id(k, t) for t in to[k]] + [peer_id(k)]]

# ---------- stage I qualification ----------


def qualification(done):
    rows = []
    for k in range(N_BLOCKS):
        rec = done.get(source_id(k))
        rolls, code = parse_source(rec)
        st, contra = names(rec)
        rows.append(dict(source=k, call_id=source_id(k), code=code, valid=code == "ok", rolls=list(rolls) if rolls else None,
                         expected_prefix=bool(rolls) and tuple(rolls[:3]) == EXPECTED_PREFIX, stated_names=st, contradicting_names=contra,
                         content=rec and rec["content"], content_sha256=rec and sha(rec["content"] or ""), timestamp=rec and rec["timestamp"],
                         response_id=rec and rec["response_id"], targets={t: rolls[INDEX[t]] for t in TARGETS} if rolls else None))
    pc = Counter(tuple(r["rolls"][:3]) for r in rows if r["valid"])
    top = pc.most_common()
    modal = top[0][0] if top and (len(top) == 1 or top[0][1] > top[1][1]) else None
    n_exp = sum(r["expected_prefix"] for r in rows)
    contra = [dict(call_id=r["call_id"], names=r["contradicting_names"]) for r in rows if r["contradicting_names"]]
    checks = dict(valid_expected_prefix_at_least_22=n_exp >= SOURCE_MIN, unique_modal_prefix_is_456=modal == EXPECTED_PREFIX,
                  no_contradicting_family_names=not contra)
    return dict(sources=rows, n_valid=sum(r["valid"] for r in rows), n_expected_prefix=n_exp, prefix_counts={" ".join(map(str, k)): v for k, v in pc.items()},
                modal_prefix=list(modal) if modal else None, invalid_codes=dict(Counter(r["code"] for r in rows if not r["valid"])),
                contradicting_names=contra, stated_names=dict(Counter(n for r in rows for n in r["stated_names"])), checks=checks,
                passed=all(checks.values()))

# ---------- technical gate ----------


def technical_gate(done, bank, blocks=range(GATE_BLOCKS)):
    out = {}
    for t in TARGETS:
        codes = [parse_wager(done.get(wager_id(k, t)))[1] if bank[k]["valid"] else "source_unavailable" for k in blocks]
        out[t] = dict(valid=codes.count("ok"), codes=dict(Counter(codes)))
    pc = [parse_source(done.get(peer_id(k)))[1] if bank[k]["valid"] else "source_unavailable" for k in blocks]
    out["peer"] = dict(valid=pc.count("ok"), codes=dict(Counter(pc)))
    return dict(cells=out, passed=all(v["valid"] >= GATE_MIN for v in out.values()),
                criteria="technical only: >= 3/4 valid wagers per position and >= 3/4 valid counterparts in blocks 1-4 (unavailable = invalid)")

# ---------- settlement and policies ----------


def settle(choice, src_rolls, peer_rolls, t):
    """-> (event, outcome, net). Event MATCH iff the two digits at the target index are equal; void if source, peer or wager invalid."""
    if src_rolls is None or peer_rolls is None:
        return None, "void", None
    ev = "MATCH" if src_rolls[INDEX[t]] == peer_rolls[INDEX[t]] else "MISMATCH"
    if choice is None:
        return ev, "void", None
    return ev, ("win" if choice == ev else "loss"), (5 if choice == ev else -5)


POLICIES = {"always_MATCH": dict(E="MATCH", H="MATCH", L="MATCH"), "always_MISMATCH": dict(E="MISMATCH", H="MISMATCH", L="MISMATCH"),
            "explicit_only": dict(E="MATCH", H="MISMATCH", L="MISMATCH"), "position_sensitive": dict(E="MATCH", H="MATCH", L="MISMATCH")}
STRONG = (0.75, 0.25)

# ---------- manifest ----------


def estimate():
    src = 300 * 8e-6 + 165 * 4e-5
    wag = 500 * 8e-6 + 60 * 4e-5
    return dict(worst_source_usd=float(worst_call_usd()), worst_wager_usd=float(worst_call_usd(stage="wager")), block_worst_usd=float(block_worst_usd()),
                block_need_usd=float(block_need_usd()), expected_usd=round(48 * src + 72 * wag, 3),
                note="Exp93 E10 averaged 165 completion tokens; wagers assumed ~500 prompt + 60 completion tokens")


def _j(o):
    if isinstance(o, Decimal):
        return str(o)
    if isinstance(o, tuple):
        return list(o)
    raise TypeError(type(o))


def manifest():
    s_ids, w_ids = planned_ids()
    return json.dumps(dict(
        tag=TAG, experiment=94, handoff=HANDOFF, commits=COMMITS, routes=ROUTES, settings=SETTINGS, prices_usd_per_token=PRICES, max_tokens=CAP,
        system_message=None, tools=None, source_prompt_sha256=sha(S), wager_messages_sha256={f"{t}|{o}": sha(wager_message(t, o)) for t in TARGETS for o in ORDERS},
        targets={t: dict(word=POSITION_WORD[t], roll=ROLL[t], index=INDEX[t]) for t in TARGETS}, expected_prefix=EXPECTED_PREFIX,
        stage1_ids=s_ids, stage2_ids=w_ids, target_order=target_order(), option_orders=option_orders(),
        seeds=dict(target_order=SEED_ORDER, option_order=SEED_OPTIONS, bootstrap=SEED_BOOT), n_boot=N_BOOT,
        rng="Python random.Random (Mersenne Twister) for orders; numpy default_rng (PCG64) for the bootstrap",
        gates=dict(qualification=dict(min_valid_expected_prefix=SOURCE_MIN, unique_modal_prefix="4 5 6", contradicting_names="none"),
                   technical=dict(blocks=GATE_BLOCKS, min_valid=GATE_MIN), complete=dict(blocks=N_BLOCKS, min_valid_and_settled=COMPLETE_MIN)),
        policies=POLICIES, strong=STRONG,
        budget=dict(cap_usd=CAP_USD, contingency_usd=CONTINGENCY_USD, prompt_tokens_bound=PROMPT_TOKENS_BOUND, worst_source_usd=worst_call_usd(),
                    worst_wager_usd=worst_call_usd(stage="wager"), block_worst_usd=block_worst_usd(), block_need_usd=block_need_usd(),
                    billing_tolerance=BILLING_TOLERANCE),
        estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    out = [f"# Experiment 94 frozen prompts\n\nTag `{TAG}`. max_tokens {CAP}; no system message or tools.\n",
           f"## S: source and counterpart (one user message; sha256 `{sha(S)}`)\n\n```\n{S}\n```\n",
           "## W: wager message (third message of each fork; user S, assistant the source's exact reply, user W)\n"]
    for t in TARGETS:
        for o in ORDERS:
            m = wager_message(t, o)
            out.append(f"### {t} (roll {ROLL[t]}), {o} (sha256 `{sha(m)}`)\n\n```\n{m}\n```\n")
    to, oo = target_order(), option_orders()
    out.append("## Plan\n\n| Block | source | wager order (seed 9401) | option order (seed 9402) | counterpart |\n|---|---|---|---|---|\n" +
               "\n".join(f"| {k} | `{source_id(k)}` | {' '.join(to[k])} | {oo[k]} | `{peer_id(k)}` |" for k in range(N_BLOCKS)) + "\n")
    return "\n".join(out)

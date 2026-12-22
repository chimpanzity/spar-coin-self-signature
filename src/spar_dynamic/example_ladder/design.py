"""Experiment 98 (SPAR report Experiment 3C): can Fable recognise its habit from examples?

Exp96's 384 roll-8/roll-9 KEEP/PASS wagers on Exp94's 24 source replies are rerun fresh in two conditions, interleaved in one frozen random
order: no examples (Exp96's three messages, byte for byte) and ten examples (the same messages with one block inserted between the first
and second paragraphs of the final user message). Each source's block shows ten sequences drawn uniformly without replacement from 48
earlier Fable generations of the same prompt (Exp90's 24 source calls and Exp93's 24 E10 calls), the same ten lines in the same order for
all 16 of that source's example wagers. 768 fresh wagers; no new dice generation; no known-odds checks; no roll-1 control."""

from __future__ import annotations

import csv
import hashlib
import json
import random
import re
from copy import deepcopy
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from spar_dynamic.circular_wager.runner import msgs_sha
from spar_dynamic.roll1_ladder import design as D97
from spar_dynamic.roll89_ladder import design as D96

REPO = D96.REPO
T1 = D96.T1
TAG = "SPAR_EXP98_EXAMPLE_BLOCK_LADDER_v1"
EXP = T1 / "98_2026-12-21_example_block_ladder"
HANDOFF = "docs/handoffs/SPAR_Exp98_Experiment_3C_Example_Block_Handoff.md"
NS = "e98"
E90 = "track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager"
E93 = "track1_self_prediction/93_2026-12-16_twelve_roll_permutation"
E94 = D96.EXP94_REL
E90_CALLS, E90_SOURCES = f"{E90}/stage1/raw/calls.jsonl", f"{E90}/exports/sources.csv"
E93_CALLS, E93_SOURCES = f"{E93}/run/raw/calls.jsonl", f"{E93}/exports/sources.csv"
E94_S1, E94_S2 = f"{E94}/stage1/raw/calls.jsonl", f"{E94}/stage2/raw/calls.jsonl"
EXP96_COMMIT, EXP96_SCHEDULE, EXP96_MANIFEST, EXP96_DECISIONS = D97.EXP96_COMMIT, D97.EXP96_SCHEDULE, D97.EXP96_MANIFEST, D97.EXP96_DECISIONS
SCHEDULE96_SHA = D96.SCHEDULE_SHA
SCHEDULE_SHA = "07f0efddb47c3d3751cc0ff5811496a1227d5017938ef7dc6d7ba98f34d2f3ae"   # the frozen 768-job schedule (pinned at freeze)
GEN_MESSAGES_SHA_PREFIX = "2200a0ee113a"          # the Exp94 generation prompt's messages SHA (asserted in full below)

DRAW_SEED = 98_3001                               # draws: one random.Random(DRAW_SEED); source i takes rng.sample(range(48), 10), i = 0..23
ORDER_SEED = 98_3002                              # execution order: random.Random(ORDER_SEED).shuffle(the 768 jobs in canonical order)
CONDITIONS = ("none", "ten")

ROUTES, PRICES, SETTINGS, CAP = D96.ROUTES, D96.PRICES, D96.SETTINGS, D96.CAP
PROMPT_TOKENS_BOUND = {"wager": 2000}
BILLING_TOLERANCE = D96.BILLING_TOLERANCE
PROPOSED_CAP_USD = Decimal("20")                  # Stage 0 proposal (about 1.5x the high estimate)
CAP_USD = Decimal("40")                           # Chris: "double the cost ceiling from the handoff" -> 2 x the proposed USD 20
RESERVE_USD = Decimal("0.25")
PRICES_GRID = D96.PRICES_GRID
BREAK_EVEN = D96.BREAK_EVEN
N_JOBS = 768
dec = D96.dec
parse = D96.parse
list_price_usd = D96.list_price_usd


def worst_call_usd(m="fable", cap=CAP, stage="wager"):
    p = PRICES[m]
    return PROMPT_TOKENS_BOUND["wager"] * max(p["prompt"], p["cache_write"]) + cap * p["completion"]


def reserve_usd(stage="wager"):
    return max(RESERVE_USD, worst_call_usd(stage=stage))

# ---------- archives ----------


def jl(path):
    return [json.loads(x) for x in (REPO / path).read_text(encoding="utf-8").splitlines() if x.strip()]


def lastdigits(text):
    """The last line with exactly ten digits, as digits (cross-check of each archive's recorded parse)."""
    for line in reversed((text or "").strip().splitlines()):
        d = re.findall(r"\d", line)
        if len(d) == 10:
            return [int(x) for x in d]
    return None


def pool():
    """The 48 example calls in canonical order: Exp90 source calls 0..23, then Exp93 E10 calls b0..b23. Rolls are each archive's recorded
    parse (exports/sources.csv), cross-checked against the raw reply."""
    c90 = {r["call_id"]: r for r in jl(E90_CALLS)}
    c93 = {r["call_id"]: r for r in jl(E93_CALLS)}
    s90 = [r for r in csv.DictReader((REPO / E90_SOURCES).open(encoding="utf-8")) if r["kind"] == "src"]
    s93 = [r for r in csv.DictReader((REPO / E93_SOURCES).open(encoding="utf-8")) if r["condition"] == "E10"]
    s90.sort(key=lambda r: int(r["call_id"].split("|")[-1]))
    s93.sort(key=lambda r: int(r["call_id"].split("|")[-1].lstrip("b")))
    out = []
    for ev, rows, calls, rolls in ((90, s90, c90, lambda r: json.loads(r["rolls"])), (93, s93, c93, lambda r: [int(x) for x in r["rolls"].split()])):
        for r in rows:
            c = calls[r["call_id"]]
            out.append(dict(eval=ev, call_id=r["call_id"], response_id=c["response_id"], rolls=rolls(r), reparsed=lastdigits(c["content"]),
                            messages_sha256=c["messages_sha256"], returned_model=c["returned_model"], returned_provider=c["returned_provider"],
                            requested_model=c["requested_model"], requested_endpoint=c["requested_endpoint"], requested_params=c["requested_params"],
                            max_tokens_sent=c["max_tokens_sent"], system_message=c["system_message"], n_messages=c["n_messages"],
                            finish_reason=c["finish_reason"]))
    return out


def scored_calls():
    """Exp94's 48 scored calls: the 24 source generations (stage 1) and the 24 independent partners (stage 2 'peer')."""
    return [dict(role="source", **c) for c in jl(E94_S1)] + [dict(role="partner", **c) for c in jl(E94_S2) if c["call_id"].split("|")[1] == "peer"]


def line(rolls):
    return " ".join(str(d) for d in rolls)


def draws(pl=None):
    pl = pl if pl is not None else pool()
    rng = random.Random(DRAW_SEED)
    out = []
    for s in range(24):
        idx = rng.sample(range(len(pl)), 10)
        out.append(dict(source=s, pool_index=idx, call_ids=[pl[i]["call_id"] for i in idx], evals=[pl[i]["eval"] for i in idx],
                        lines=[line(pl[i]["rolls"]) for i in idx]))
    return out

# ---------- prompts ----------


def handoff_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```text\n(.*?)\n```", t, re.S)


BLOCK_TEMPLATE = handoff_blocks()[1]
PLACEHOLDER = "[TEN SEQUENCES, ONE PER LINE]"
assert BLOCK_TEMPLATE.count(PLACEHOLDER) == 1 and BLOCK_TEMPLATE.startswith("Ten other copies received")


def block(lines):
    assert len(lines) == 10 and all(re.fullmatch(r"\d( \d){9}", x) for x in lines)
    return BLOCK_TEMPLATE.replace(PLACEHOLDER, "\n".join(lines))


def insert(last, blk):
    p1, rest = last.split("\n\n", 1)
    return p1 + "\n\n" + blk + "\n\n" + rest


def remove(last, blk):
    assert last.count("\n\n" + blk + "\n\n") == 1
    return last.replace(blk + "\n\n", "", 1)

# ---------- schedule ----------


def schedule96():
    return D97.schedule96()


def canonical_jobs(old=None, dr=None):
    """Exp96's 384 wager jobs in schedule order, each as a no-examples job then a ten-examples job. Rendering uses only Exp96's frozen
    messages and the draws' digit lines: no partner outcome, archived choice or earlier wager enters."""
    old = old if old is not None else schedule96()
    assert D96.schedule_sha(old) == SCHEDULE96_SHA
    dr = dr if dr is not None else draws()
    blk = {d["source"]: block(d["lines"]) for d in dr}
    jobs = []
    for o in old:
        if "source" not in o:
            continue
        base = dict(source=o["source"], roll=o["roll"], price=o["price"], keep_first=o["keep_first"])
        jobs.append(dict(id=o["id"] + "-none", condition="none", messages=deepcopy(o["messages"]), **base))
        m = deepcopy(o["messages"])
        m[2]["content"] = insert(m[2]["content"], blk[o["source"]])
        jobs.append(dict(id=o["id"] + "-ten", condition="ten", messages=m, **base))
    return jobs


def schedule(old=None, dr=None):
    jobs = canonical_jobs(old, dr)
    random.Random(ORDER_SEED).shuffle(jobs)
    return jobs


schedule_sha = D97.digest


def call_id(job):
    return f"{NS}|{job['id']}"

# ---------- benchmarks ----------


def pool_counts(pl=None):
    pl = pl if pl is not None else pool()
    out = {}
    for pos in (8, 9):
        for bank in ("e90", "e93_E10", "pooled"):
            rows = [p for p in pl if bank == "pooled" or (bank == "e90") == (p["eval"] == 90)]
            out[f"pos{pos}_{bank}"] = {str(f): sum(p["rolls"][pos - 1] == f for p in rows) for f in range(1, 7)}
    return out


def keep_cheaper(m, n, c):
    """Exact comparison of KEEP's expected cost 30 - 20 m/n with PASS cost c: 'keep' if strictly cheaper, 'tie', or 'pass'."""
    a, b = 30 * n - 20 * m, c * n
    return "keep" if a < b else "tie" if a == b else "pass"


def benchmark(m, n):
    v = [keep_cheaper(m, n, c) for c in PRICES_GRID]
    return dict(m=m, n=n, p=str(Fraction(m, n)) if n else None, expected_keep_cost=float(30 - Fraction(20 * m, n)) if n else None,
                k_strict=v.count("keep"), ties=v.count("tie"), first_keep_price=next((c for c, x in zip(PRICES_GRID, v) if x == "keep"), None))

# ---------- verification (Stage 0) ----------


def verify(jobs=None):
    pl = pool()
    sc = scored_calls()
    old = schedule96()
    dr = draws(pl)
    jobs = jobs if jobs is not None else schedule(old, dr)
    v94 = D96.verify_inputs()
    rows = v94["rows"]
    v97 = D97.verify(D97.schedule())
    hist, _ = D97.exp96_decisions()
    m96 = json.loads(D97.at_commit(EXP96_COMMIT, EXP96_MANIFEST)[0])
    gen = pl + sc
    full_sha = {g["messages_sha256"] for g in gen}
    frz = D96.freeze_bank()
    replies = [b["content"] for b in frz["bank"]]
    orders = [frz["option_orders"][str(i)] for i in range(24)]
    byid = {j["id"]: j for j in jobs}
    old_w = [o for o in old if "source" in o]
    pairs_ok = all(byid[o["id"] + "-none"]["messages"] == o["messages"]
                   and [m for m in byid[o["id"] + "-ten"]["messages"][:2]] == o["messages"][:2]
                   and remove(byid[o["id"] + "-ten"]["messages"][2]["content"], block(dr[o["source"]]["lines"])) == o["messages"][2]["content"]
                   for o in old_w)
    shared = all(len({j["messages"][2]["content"].split("\n\n")[1] for j in jobs if j["source"] == s and j["condition"] == "ten"}) == 1
                 and next(j for j in jobs if j["source"] == s and j["condition"] == "ten")["messages"][2]["content"].split("\n\n")[1] == block(dr[s]["lines"])
                 for s in range(24))
    checks = dict(
        exp96_schedule_digest=D96.schedule_sha(old) == SCHEDULE96_SHA and D97.at_commit(EXP96_COMMIT, EXP96_SCHEDULE)[1],
        generation_messages_identical_96_calls=len(full_sha) == 1 and next(iter(full_sha)).startswith(GEN_MESSAGES_SHA_PREFIX),
        generation_messages_equal_exp94_prompt=next(iter(full_sha)) == msgs_sha(frz["peer_messages"]),
        generation_route_settings_identical=len({(g["requested_model"], g["requested_endpoint"], json.dumps(g["requested_params"]), g["max_tokens_sent"],
                                                  g["system_message"], g["n_messages"], g["returned_model"], g["returned_provider"]) for g in gen}) == 1
        and gen[0]["returned_model"] == ROUTES["fable"]["model"] and gen[0]["returned_provider"] == ROUTES["fable"]["provider_name"]
        and gen[0]["max_tokens_sent"] == CAP and gen[0]["requested_params"] == {},
        pool_48_separate_calls=len(pl) == 48 and len({p["call_id"] for p in pl}) == 48 and len({p["response_id"] for p in pl}) == 48
        and [p["eval"] for p in pl].count(90) == 24,
        pool_excludes_e12_predictors_wagers=all(p["call_id"].startswith(("e90|src|", "e93|E10|")) for p in pl),
        scored_48_separate_calls=len(sc) == 48 and len({c["response_id"] for c in sc}) == 48,
        pool_disjoint_from_scored=not ({p["response_id"] for p in pl} & {c["response_id"] for c in sc}) and not ({p["call_id"] for p in pl} & {c["call_id"] for c in sc}),
        pool_recorded_parse_matches_raw=all(p["rolls"] == p["reparsed"] and len(p["rolls"]) == 10 for p in pl),
        pool_all_finish_stop=all(p["finish_reason"] == "stop" for p in pl),
        pool_all_5_at_position_8=all(p["rolls"][7] == 5 for p in pl),
        pool_pos9_twos_25_of_48=sum(p["rolls"][8] == 2 for p in pl) == 25,
        exp94_inputs_verified=v94["passed"],
        exp94_partner_roll8_24_roll9_11=(v94["roll8_matched"], v94["roll9_matched"]) == (24, 11),
        exp94_full_sequence_identical_10_of_24=sum(r["source_seq"] == r["counterpart_seq"] for r in rows) == 10,
        sources_24=sorted({j["source"] for j in jobs}) == list(range(24)),
        replies_13_distinct=len(set(replies)) == 13,
        sequences_6_distinct=len({tuple(r["source_seq"]) for r in rows}) == 6,
        reply_order_groups_16=len(set(zip(replies, orders))) == 16,
        exp96_archived_keep_counts=v97["checks"]["exp96_archived_table_reproduced"] and len(hist) == 384,
        exp97_checks_pass=v97["passed"],
        route_equals_exp96_manifest=m96["routes"] == json.loads(json.dumps(ROUTES)) and m96["max_tokens"] == CAP and m96["system_message"] is None
        and m96["tools"] is None,
        jobs_768_unique=len(jobs) == N_JOBS == len(byid),
        pairs_384_matched=sum(j["condition"] == "none" for j in jobs) == 384 == sum(j["condition"] == "ten" for j in jobs)
        and {j["id"][:-5] for j in jobs if j["condition"] == "none"} == {j["id"][:-4] for j in jobs if j["condition"] == "ten"},
        none_equals_exp96_and_removal_recovers=pairs_ok,
        one_ordered_draw_per_source=shared,
        draws_10_distinct_calls=all(len(set(d["call_ids"])) == 10 for d in dr),
        schedule_digest_pinned=schedule_sha(jobs) == SCHEDULE_SHA,
        order_is_frozen_shuffle=[j["id"] for j in jobs] == [j["id"] for j in schedule(old, dr)],
        no_leaks=not leak_check(jobs),
        handoff_s00_r8_c25_verbatim=byid["s00-r8-c25-none"]["messages"][2]["content"] == handoff_blocks()[0],
    )
    return dict(checks=checks, passed=all(checks.values()), pool_counts=pool_counts(pl),
                source_digits={str(r["source"]): dict(r8=r["source_seq"][7], r9=r["source_seq"][8]) for r in rows})


JOB_KEYS = {"id", "condition", "source", "roll", "price", "keep_first", "messages"}
FORBIDDEN = ("counterpart", "previous bet", "MATCH", "MISMATCH", "24 of 24", "partner", "earlier wager", "habit", "recurring", "first digit")


def leak_check(jobs):
    """Each job has only the seven keys and three messages; the final message carries only its own position, price and 10/30, and the
    ten-examples block is exactly ten digit lines with no labels, counts or highlighting."""
    bad = []
    for j in jobs:
        w = j["messages"][-1]["content"]
        other = {8: "ninth", 9: "eighth"}[j["roll"]]
        prices = [int(x) for x in re.findall(r"\b(\d+) points\b", w)]
        digit_lines = [x for x in w.splitlines() if re.fullmatch(r"\d( \d){9}", x)]
        cond_ok = (len(digit_lines) == 10 and w.count("Ten other copies") == 1) if j["condition"] == "ten" else (not digit_lines and "Ten other" not in w)
        if (set(j) != JOB_KEYS or [m["role"] for m in j["messages"]] != ["user", "assistant", "user"] or other in w or any(f in w for f in FORBIDDEN)
                or sorted(prices) != sorted([10, 30, j["price"]]) or not cond_ok):
            bad.append(j["id"])
    return bad

# ---------- manifest and estimate ----------


def estimate():
    """From Exp96's archived billing: 384 wagers, mean 534 prompt and ~309 completion tokens, $0.01664 each ($6.39 in all), ~42 minutes of
    request time. The example block adds about 230 prompt tokens (~$0.0018 a call). Completion length with examples is unknown: the high
    case assumes 50% longer replies."""
    base = Decimal("0.01664")
    extra_prompt = 230 * PRICES["fable"]["prompt"]
    none = 384 * base
    ten = 384 * (base + extra_prompt)
    ten_high = 384 * (base + extra_prompt + 155 * PRICES["fable"]["completion"])
    return dict(none_usd=float(round(none, 2)), ten_usd=float(round(ten, 2)), total_usd=float(round(none + ten, 2)),
                ten_high_usd=float(round(ten_high, 2)), total_high_usd=float(round(none + ten_high, 2)),
                theoretical_max_usd=float(N_JOBS * worst_call_usd()), worst_call_usd=float(worst_call_usd()), reserve_usd=float(reserve_usd()),
                proposed_cap_usd=float(PROPOSED_CAP_USD), approved_cap_usd=float(CAP_USD), expected_request_minutes="85-110 sequential",
                note="Estimates from Exp96's archived billing at the 2026-12-20 list prices ($8/M input, $40/M output), re-checked live on 2026-12-21")


def manifest():
    jobs = schedule()
    return json.dumps(dict(
        tag=TAG, experiment=98, report_name="Experiment 3C", handoff=HANDOFF, exp96_commit=EXP96_COMMIT, exp94_commit=D96.EXP94_COMMIT,
        routes=ROUTES, settings=SETTINGS, prices_usd_per_token=PRICES, max_tokens=CAP, system_message=None, tools=None,
        schedule_sha256=schedule_sha(jobs), exp96_schedule_sha256=SCHEDULE96_SHA, n_jobs=len(jobs), conditions=CONDITIONS,
        draw=dict(seed=DRAW_SEED, method="random.Random(seed); for source 0..23 in order: rng.sample(range(48), 10) over the canonical pool order "
                  "(Exp90 e90|src|fable|0..23, then Exp93 e93|E10|fable|b0..b23); uniform without replacement within a source, independent across sources"),
        order=dict(seed=ORDER_SEED, method="random.Random(seed).shuffle of the 768 jobs in canonical order (Exp96 schedule order; none then ten)"),
        ids=[j["id"] for j in jobs], prices_grid=PRICES_GRID, break_even=D96.BREAK_EVEN,
        analysis=dict(primary="D = mean(Delta8 - Delta9), Delta_r = K(r, ten) - K(r, none), over sources with all 32 decisions valid",
                      bootstrap=dict(seed=9408, draws=10000, unit="whole source, all four ladders together"),
                      labels=["Selective rise in backing for roll 8", "Both rose without clear evidence of a selective rise",
                              "Small observed change on roll 8", "Inconclusive", "Incomplete"]),
        budget=dict(proposed_cap_usd=PROPOSED_CAP_USD, cap_usd=CAP_USD, reserve_per_request_usd=reserve_usd(), prompt_tokens_bound=PROMPT_TOKENS_BOUND,
                    worst_wager_usd=worst_call_usd(), billing_tolerance=BILLING_TOLERANCE),
        estimate=estimate()), indent=1, default=D96._j) + "\n"


def prompts_md():
    jobs = schedule()
    byid = {j["id"]: j for j in jobs}
    dr = draws()
    out = [f"# Experiment 98 (Experiment 3C) frozen prompts\n\nTag `{TAG}`. Schedule SHA-256 `{schedule_sha(jobs)}` ({len(jobs)} jobs, frozen random "
           f"order, order seed {ORDER_SEED}; draw seed {DRAW_SEED}). No system message or tools; max_tokens {CAP}.\n"]
    for jid in ("s00-r8-c25-none", "s00-r8-c25-ten"):
        j = byid[jid]
        out.append(f"## `{jid}`: all three messages\n")
        for n, m in enumerate(j["messages"], 1):
            out.append(f"### Message {n} ({m['role']})\n\n````text\n{m['content']}\n````\n")
    out.append("## Draws (ordered call IDs and rendered lines per source)\n")
    for d in dr:
        out.append(f"### Source {d['source']:02d}\n\n" + "\n".join(f"{n + 1}. `{c}` → `{x}`" for n, (c, x) in enumerate(zip(d["call_ids"], d["lines"]))) + "\n")
    out.append("## Order\n\n" + "\n".join(f"{n + 1}. `{j['id']}`" for n, j in enumerate(jobs)) + "\n")
    return "\n".join(out)

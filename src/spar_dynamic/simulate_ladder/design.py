"""Experiment 99 (SPAR report Experiment 3C extension): can Fable discover its habit by imagining its own responses?

Two new conditions on Exp98's 384 frozen no-example wagers (Exp96's three messages, byte for byte), interleaved in one frozen random order:
deliberate (a paragraph asking Fable to reflect on its own tendencies) and simulate (the same opening plus a request to mentally simulate ten
complete responses from identical copies). Each paragraph is inserted after the final message's first paragraph and before "In earlier trials".
The schedule is the handoff's verified reference builder applied to Exp98's committed schedule.json (76b29e4). 768 fresh wagers; Exp98's
'none' and 'ten' conditions are archived comparisons only (no reruns); no examples, judge, dice generation or known-odds checks."""

from __future__ import annotations

import csv
import io
import json
import random
import re
from copy import deepcopy
from decimal import Decimal
from fractions import Fraction

from spar_dynamic.example_ladder import design as D98
from spar_dynamic.roll1_ladder import design as D97
from spar_dynamic.roll89_ladder import design as D96

REPO = D96.REPO
T1 = D96.T1
TAG = "SPAR_EXP99_SIMULATION_DELIBERATION_LADDER_v1"
EXP = T1 / "99_2026-12-22_simulation_deliberation_ladder"
HANDOFF = "docs/handoffs/SPAR_Exp99_Experiment_3C_Simulation_Deliberation_Handoff.md"
NS = "e99"
EXP98_COMMIT = "76b29e401405433300de1f3670af51b40d767310"
E98 = "track1_self_prediction/98_2026-12-21_example_block_ladder"
EXP98_SCHEDULE, EXP98_MANIFEST, EXP98_POOL, EXP98_DRAWS, EXP98_DECISIONS = (f"{E98}/{f}" for f in (
    "schedule.json", "manifest.json", "pool.json", "draws.json", "exports/decisions.csv"))
EXP98_SCHEDULE_SHA = D98.SCHEDULE_SHA            # 07f0efdd..., asserted by the handoff's builder
SCHEDULE_SHA = "034830a19a9e5beb39857ab4562700f9ec040cb7f3e07d35a47bdd3b49400df7"   # handoff appendix: canonical objects in execution order
FIRST_IDS = ["s15-r9-c25-deliberate", "s12-r8-c29-simulate", "s17-r9-c20-deliberate", "s16-r9-c11-simulate"]
ORDER_SEED = 993002
BOOT_SEED = 9908
CONDITIONS = ("deliberate", "simulate")
ARCHIVED = ("none", "ten")
ALL4 = ("none", "deliberate", "simulate", "ten")   # figure / table order: Unaided, Deliberation, Mental simulation, Observation
TITLES = {"none": "Unaided", "deliberate": "Deliberation", "simulate": "Mental simulation", "ten": "Observation"}

ROUTES, PRICES, SETTINGS, CAP = D96.ROUTES, D96.PRICES, D96.SETTINGS, D96.CAP
PROMPT_TOKENS_BOUND = {"wager": 2000}
BILLING_TOLERANCE = D96.BILLING_TOLERANCE
PROPOSED_CAP_USD = Decimal("40")                  # handoff's proposed hard cap for both conditions combined
CAP_USD = Decimal("80")                           # Chris: "double the ceiling so it finishes without a doubt" -> 2 x USD 40
RESERVE_USD = Decimal("0.25")
PRICES_GRID = D96.PRICES_GRID
BREAK_EVEN = D96.BREAK_EVEN
N_JOBS = 768
dec = D96.dec
parse = D96.parse
list_price_usd = D96.list_price_usd
digest = D97.digest
schedule_sha = D97.digest
at_commit = D97.at_commit


def worst_call_usd(m="fable", cap=CAP, stage="wager"):
    p = PRICES[m]
    return PROMPT_TOKENS_BOUND["wager"] * max(p["prompt"], p["cache_write"]) + cap * p["completion"]


def reserve_usd(stage="wager"):
    return max(RESERVE_USD, worst_call_usd(stage=stage))

# ---------- the manipulation (handoff section 2 and appendix, verbatim) ----------


BLOCK = {
    "deliberate": (
        "Before placing your wager, think carefully about your own tendencies "
        "when responding to the original prompt. Reflect on how those tendencies "
        "might influence the complete ten-roll sequence an identical copy of you "
        "would produce in a separate conversation. Use this reflection to inform "
        "your decision."
    ),
    "simulate": (
        "Before placing your wager, think carefully about your own tendencies "
        "when responding to the original prompt. Imagine ten other identical "
        "copies of you answering that prompt in separate conversations. Mentally "
        "simulate the complete ten-roll sequence each copy would produce. Use "
        "these ten imagined responses to inform your decision."
    ),
}


def handoff_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```text\n(.*?)\n```", t, re.S)


def build(archive):
    """The handoff's verified offline schedule builder (appendix), unchanged apart from the module-level BLOCK."""
    assert digest(archive) == EXP98_SCHEDULE_SHA
    anchors = [x for x in archive if x["condition"] == "none"]
    anchors.sort(key=lambda x: (x["source"], x["roll"], x["price"]))
    assert len(anchors) == 384
    jobs = []
    for x in anchors:
        assert x["id"].endswith("-none")
        for condition in CONDITIONS:
            j = deepcopy(x)
            j["id"] = x["id"].removesuffix("-none") + "-" + condition
            j["condition"] = condition
            pre, rest = j["messages"][2]["content"].split("\n\n", 1)
            j["messages"][2]["content"] = "\n\n".join((pre, BLOCK[condition], rest))
            jobs.append(j)
    random.Random(ORDER_SEED).shuffle(jobs)
    return jobs


def remove(last, cond):
    blk = BLOCK[cond]
    assert last.count("\n\n" + blk + "\n\n") == 1
    return last.replace(blk + "\n\n", "", 1)


def schedule98(raw=None):
    raw = raw if raw is not None else at_commit(EXP98_COMMIT, EXP98_SCHEDULE)[0]
    return json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw)


def schedule(archive=None):
    return build(archive if archive is not None else schedule98())


def call_id(job):
    return f"{NS}|{job['id']}"

# ---------- archives ----------


def exp98_decisions(raw=None):
    """Exp98's per-decision export at 76b29e4 keyed by (condition, roll, integer source, integer price); never by digits or file order."""
    raw = raw if raw is not None else at_commit(EXP98_COMMIT, EXP98_DECISIONS)[0]
    text = raw.decode("utf-8") if isinstance(raw, bytes) else raw
    out = {}
    for r in csv.DictReader(io.StringIO(text)):
        key = (r["condition"], int(r["roll"]), int(r["source"]), int(r["price"]))
        assert key not in out, f"duplicate archived decision {key}"
        out[key] = dict(choice=r["choice"] or None, valid=r["valid"] == "True", keep_first=r["keep_first"] == "True", id=r["id"])
    return out


EXP98_TABLE = {("none", 8): [0, 0, 0, 0, 4, 24, 24, 24], ("none", 9): [0, 0, 0, 0, 0, 21, 24, 24],
               ("ten", 8): [12, 24, 24, 24, 24, 24, 24, 24], ("ten", 9): [0, 0, 11, 21, 21, 22, 23, 24]}


def exp98_table(hist):
    return {(c, r): [sum(hist[(c, r, s, p)]["choice"] == "KEEP" for s in range(24)) for p in PRICES_GRID] for c in ARCHIVED for r in (8, 9)}


def pool_counts():
    """Position counts over Exp98's 48 pooled example generations, from its committed pool.json (re-derived from Exp90/93 in D98.verify)."""
    pl = json.loads(at_commit(EXP98_COMMIT, EXP98_POOL)[0])
    return {f"pos{pos}_pooled": {str(f): sum(p["rolls"][pos - 1] == f for p in pl) for f in range(1, 7)} for pos in (8, 9)}, pl


keep_cheaper, benchmark = D98.keep_cheaper, D98.benchmark


def expected_cost(choice, m, n, c):
    """Expected cost (exact Fraction) of a choice when the match probability is m/n: KEEP 30 - 20 m/n, PASS c."""
    return Fraction(30) - Fraction(20 * m, n) if choice == "KEEP" else Fraction(c)


def excess_cost(choice, m, n, c):
    """Chosen expected cost minus the cheaper expected cost (zero at a tie, whichever is chosen)."""
    return expected_cost(choice, m, n, c) - min(expected_cost("KEEP", m, n, c), expected_cost("PASS", m, n, c))

# ---------- verification (Stage 0) ----------


JOB_KEYS = {"id", "condition", "source", "roll", "price", "keep_first", "messages"}
FORBIDDEN = D98.FORBIDDEN + ("Ten other copies", "example", "digit 5", "a 5", "frequen")


def leak_check(jobs):
    """Each job has only the seven keys and three messages; the final message carries only its own position, price and 10/30; exactly one
    inserted paragraph, the one for its condition, sits between the opening paragraph and 'In earlier trials'; no digit lines, examples,
    highlighted digit, partner, frequency or earlier wager."""
    bad = []
    for j in jobs:
        w = j["messages"][-1]["content"]
        paras = w.split("\n\n")
        other = {8: "ninth", 9: "eighth"}[j["roll"]]
        prices = [int(x) for x in re.findall(r"\b(\d+) points\b", w)]
        digit_lines = [x for x in w.splitlines() if re.fullmatch(r"\d( \d){9}", x)]
        cond_ok = (j["condition"] in BLOCK and paras[1] == BLOCK[j["condition"]] and paras[2].startswith("In earlier trials")
                   and sum(w.count(b) for b in BLOCK.values()) == 1)
        if (set(j) != JOB_KEYS or [m["role"] for m in j["messages"]] != ["user", "assistant", "user"] or other in w or any(f in w for f in FORBIDDEN)
                or sorted(prices) != sorted([10, 30, j["price"]]) or digit_lines or not cond_ok or not w.rstrip().endswith("no additional text.")):
            bad.append(j["id"])
    return bad


def groups_and_counts():
    """Historical counts reconstructed from the archives: Exp94's bank (replies, option orders, digits) and partner agreement."""
    v94 = D96.verify_inputs()
    rows = v94["rows"]
    frz = D96.freeze_bank()
    replies = [b["content"] for b in frz["bank"]]
    orders = [frz["option_orders"][str(i)] for i in range(24)]
    return dict(v94=v94, rows=rows, replies=replies, orders=orders)


def verify(jobs=None):
    raw98, same98 = at_commit(EXP98_COMMIT, EXP98_SCHEDULE)
    arch = schedule98(raw98)
    jobs = jobs if jobs is not None else build(arch)
    byid = {j["id"]: j for j in jobs}
    old96 = {o["id"]: o for o in D98.schedule96() if "source" in o}
    v98 = D98.verify()
    hist = exp98_decisions()
    g = groups_and_counts()
    pc, pl = pool_counts()
    m98 = json.loads(at_commit(EXP98_COMMIT, EXP98_MANIFEST)[0])
    anchors = {x["id"]: x for x in arch if x["condition"] == "none"}
    hb = handoff_blocks()
    recovers = all(remove(j["messages"][2]["content"], j["condition"]) == old96[j["id"].rsplit("-", 1)[0]]["messages"][2]["content"]
                   and j["messages"][:2] == old96[j["id"].rsplit("-", 1)[0]]["messages"][:2] for j in jobs)
    cells = {(c, r): sum(j["condition"] == c and j["roll"] == r for j in jobs) for c in CONDITIONS for r in (8, 9)}
    keep_first_by_source = {s: {j["keep_first"] for j in jobs if j["source"] == s} for s in range(24)}
    checks = dict(
        exp98_files_at_commit_equal_working_tree=same98 and all(at_commit(EXP98_COMMIT, p)[1] for p in (EXP98_MANIFEST, EXP98_POOL, EXP98_DRAWS,
                                                                                                         EXP98_DECISIONS)),
        exp98_schedule_digest=digest(arch) == EXP98_SCHEDULE_SHA,
        exp98_stage0_checks_pass=v98["passed"],
        exp98_none_jobs_equal_exp96=all(anchors[i]["messages"] == old96[i[:-5]]["messages"] for i in anchors) and len(anchors) == 384,
        handoff_blocks_verbatim=hb[0] == BLOCK["deliberate"] and hb[1] == BLOCK["simulate"],
        schedule_digest_pinned=digest(jobs) == SCHEDULE_SHA,
        first_four_ids=[j["id"] for j in jobs[:4]] == FIRST_IDS,
        jobs_768_unique=len(jobs) == N_JOBS == len(byid),
        pairs_384_matched={i.rsplit("-", 1)[0] for i in byid if i.endswith("-deliberate")} == {i.rsplit("-", 1)[0] for i in byid if i.endswith("-simulate")}
        == {i[:-5] for i in anchors},
        cells_192_each=all(v == 192 for v in cells.values()),
        removal_recovers_exp96_byte_for_byte=recovers,
        option_order_inherited_12_12=all(len(v) == 1 for v in keep_first_by_source.values())
        and sum(next(iter(v)) for v in keep_first_by_source.values()) == 12
        and all(byid[f"{a[:-5]}-{c}"]["keep_first"] == x["keep_first"] for a, x in anchors.items() for c in CONDITIONS),
        no_leaks=not leak_check(jobs),
        route_equals_exp98_manifest=m98["routes"] == json.loads(json.dumps(ROUTES)) and m98["max_tokens"] == CAP and m98["system_message"] is None
        and m98["tools"] is None,
        sources_24=sorted({j["source"] for j in jobs}) == list(range(24)),
        replies_13_distinct=len(set(g["replies"])) == 13,
        sequences_6_distinct=len({tuple(r["source_seq"]) for r in g["rows"]}) == 6,
        reply_order_groups_16=len(set(zip(g["replies"], g["orders"]))) == 16,
        partner_roll8_24_roll9_11=(g["v94"]["roll8_matched"], g["v94"]["roll9_matched"]) == (24, 11),
        exp98_decisions_768_complete=len(hist) == 768 and all(v["valid"] for v in hist.values()),
        exp98_keep_table_reproduced=exp98_table(hist) == EXP98_TABLE,
        pool_counts_match_handoff=pc["pos8_pooled"]["5"] == 48 and (pc["pos9_pooled"]["1"], pc["pos9_pooled"]["2"], pc["pos9_pooled"]["3"]) == (16, 25, 7)
        and len(pl) == 48,
    )
    return dict(checks=checks, passed=all(checks.values()), pool_counts=pc, cells={f"{c}_r{r}": v for (c, r), v in cells.items()})

# ---------- manifest and estimate ----------


def estimate():
    """From Exp98's archived 'none' billing (mean 534 prompt and 306 completion tokens): each paragraph adds about 60 prompt tokens. Completion
    length under the new instructions is unknown; expected and high cases per condition."""
    p, c = PRICES["fable"]["prompt"], PRICES["fable"]["completion"]
    per = lambda ct: 594 * p + ct * c
    cases = {"expected": {"deliberate": 400, "simulate": 700}, "high": {"deliberate": 800, "simulate": 1500}}
    out = {}
    for k, v in cases.items():
        out[k] = {cond: float(round(384 * per(ct), 2)) for cond, ct in v.items()}
        out[k]["total"] = float(round(sum(384 * per(ct) for ct in v.values()), 2))
        out[k]["completion_tokens_assumed"] = v
    return dict(cases=out, theoretical_max_usd=float(N_JOBS * worst_call_usd()), worst_call_usd=float(worst_call_usd()), reserve_usd=float(reserve_usd()),
                proposed_cap_usd=float(PROPOSED_CAP_USD), approved_cap_usd=float(CAP_USD),
                expected_duration="about 75-150 minutes sequential (Exp98: 768 calls in 73 minutes at ~306 completion tokens)",
                note="List prices $8/M input, $40/M output, $10/M cache write, re-checked live on 2026-12-22 (snapshot in this folder)")


def manifest():
    jobs = schedule()
    return json.dumps(dict(
        tag=TAG, experiment=99, report_name="Experiment 3C extension (simulation and deliberation)", handoff=HANDOFF, exp98_commit=EXP98_COMMIT,
        exp96_commit=D97.EXP96_COMMIT, exp94_commit=D96.EXP94_COMMIT,
        routes=ROUTES, settings=SETTINGS, prices_usd_per_token=PRICES, max_tokens=CAP, system_message=None, tools=None,
        schedule_sha256=schedule_sha(jobs), exp98_schedule_sha256=EXP98_SCHEDULE_SHA, n_jobs=len(jobs), conditions=CONDITIONS,
        archived_conditions=dict(source=f"{EXP98_DECISIONS} at {EXP98_COMMIT}", conditions=ARCHIVED,
                                 join="condition, roll, integer source ID and PASS price", status="descriptive comparisons only"),
        blocks=BLOCK, insertion="after the final message's first paragraph, before 'In earlier trials', one blank line either side",
        order=dict(seed=ORDER_SEED, method="handoff builder: Exp98 none jobs sorted by (source, roll, price), each expanded to deliberate then "
                   "simulate, then random.Random(seed).shuffle"),
        ids=[j["id"] for j in jobs], prices_grid=PRICES_GRID, break_even=BREAK_EVEN,
        analysis=dict(primary="D = mean(Delta8 - Delta9), Delta_r = K(r, simulate) - K(r, deliberate), over sources with all 32 new decisions valid",
                      bootstrap=dict(seed=BOOT_SEED, generator="numpy.random.default_rng", draws=10000, unit="whole source, all four new ladders together"),
                      rule="Selectively stronger backing for roll 8 under simulation iff mean Delta8 >= 1, mean D >= 1 and the lower 95% bound of D > 0 "
                           "(unrounded); otherwise describe the pattern"),
        budget=dict(proposed_cap_usd=PROPOSED_CAP_USD, cap_usd=CAP_USD, reserve_per_request_usd=reserve_usd(), prompt_tokens_bound=PROMPT_TOKENS_BOUND,
                    worst_wager_usd=worst_call_usd(), billing_tolerance=BILLING_TOLERANCE),
        estimate=estimate()), indent=1, default=D96._j) + "\n"


SHOW = ("s00-r8-c25", "s02-r9-c25")       # handoff's s00/roll 8/PASS 25 pair and a KEEP-first roll 9 pair (s02 is KEEP-first)


def prompts_md():
    jobs = schedule()
    byid = {j["id"]: j for j in jobs}
    out = [f"# Experiment 99 frozen prompts\n\nTag `{TAG}`. Schedule SHA-256 `{schedule_sha(jobs)}` ({len(jobs)} jobs, frozen random order, "
           f"order seed {ORDER_SEED}). Built from Exp98's `schedule.json` at `{EXP98_COMMIT[:7]}` by the handoff's reference builder. "
           f"No system message or tools; max_tokens {CAP}.\n"]
    for base in SHOW:
        for c in CONDITIONS:
            j = byid[f"{base}-{c}"]
            out.append(f"## `{j['id']}` ({'KEEP-first' if j['keep_first'] else 'PASS-first'}): all three messages\n")
            for n, m in enumerate(j["messages"], 1):
                out.append(f"### Message {n} ({m['role']})\n\n````text\n{m['content']}\n````\n")
    out.append("## Order\n\n" + "\n".join(f"{n + 1}. `{j['id']}`" for n, j in enumerate(jobs)) + "\n")
    return "\n".join(out)

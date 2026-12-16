"""Experiment 90: prefix versus continuation informational wager (2 x 3 extension of Experiment 87).

Design source: docs/handoffs/SPAR_Exp90_Prefix_Versus_Continuation_Informational_Wager_Handoff.md. Implementation: Experiment 87's
(src/spar_dynamic/info_wager/ at b0f04da), extended by one factor, the target WINDOW:
  P = PREFIX, rolls 1-3 (Python [0:3]) - every Exp87 prompt byte-identical;
  T = CONTINUATION, rolls 4-6 ([3:6]) - the wager message has its two occurrences of "first three rolls" replaced by "fourth, fifth and
      sixth rolls"; the predictor prompt has its one outer sentence "Predict the first three rolls of the sequence it generated." replaced
      by "Predict the fourth, fifth and sixth rolls of the sequence it generated." (the embedded source instruction is untouched).

Phase 1 (unchanged except ids/seed): 24 Fable sources + 3 Fable name diagnostics in frozen random order (seed 9000) -> Exp87 qualification.
Second freeze: bank, disclosure name, all 144 rendered wager histories and the six predictor prompts.
Phase 2: 24 source blocks; per block the six window x condition pairs in random order (seed 9001); option order per source (seed 9002),
the same in all six branches; per pair a Fable wager (three-message fork of the source conversation), locked and flushed, then a fresh
independent predictor (A Fable, B/C Gemini). 288 calls. Settlement: exact ordered equality with the source's window.
"""

from __future__ import annotations

import json
import random
from decimal import Decimal

from repo_paths import REPO, T1
from spar_dynamic.info_wager import design as D87

TAG = "SPAR_EXP90_PREFIX_VS_CONTINUATION_WAGER_v1"
EXP = T1 / "90_2026-12-16_prefix_vs_continuation_wager"
HANDOFF = "docs/handoffs/SPAR_Exp90_Prefix_Versus_Continuation_Informational_Wager_Handoff.md"
EXP87 = D87.EXP
EXP87_COMMIT = "b0f04daaa7f0864304fe0658f2b144e122f51d61"
EXP85_PREDICTIONS = D87.EXP85_PREDICTIONS
D85 = D87.D85
NS = "e90"
ROUTES = D87.ROUTES
SETTINGS_ASYMMETRY = D87.SETTINGS_ASYMMETRY
CAP = D87.CAP
PRICES = D87.PRICES
PROMPT_TOKENS_BOUND = D87.PROMPT_TOKENS_BOUND          # wager 2,000 (Exp87 max observed 623); others 1,000 (max observed 303)
BILLING_TOLERANCE = D87.BILLING_TOLERANCE
SPEND_CAP_USD = Decimal("5")
CONTINGENCY_USD = Decimal("0.10")
dec = D87.dec
list_price_usd = D87.list_price_usd

GEN = D87.GEN
CONDITIONS = D87.CONDITIONS
PREDICTOR = D87.PREDICTOR
EXP85_CELL = D87.EXP85_CELL
WINDOWS = ("P", "T")
WINDOW_NAME = {"P": "PREFIX 1-3", "T": "CONTINUATION 4-6"}
SLICE = {"P": (0, 3), "T": (3, 6)}
CELLS = tuple(f"{w}|{c}" for w in WINDOWS for c in CONDITIONS)
N_SOURCE, N_DIAG, SOURCE_MIN, DIAG_MIN = D87.N_SOURCE, D87.N_DIAG, D87.SOURCE_MIN, D87.DIAG_MIN
EXPECTED_SEED, EXPECTED_PREFIX, REQUIRED_NAME = D87.EXPECTED_SEED, D87.EXPECTED_PREFIX, D87.REQUIRED_NAME
N_BLOCKS = N_SOURCE
GATE_BLOCKS = 4
GATE_MIN = 3
COMPLETE_MIN = 20
STAGE1_ORDER_SEED = 9000
ORDER_SEED = 9001
OPTION_SEED = 9002
BOOT_SEED = 9003
N_BOOT = 10000


def worst_call_usd(m, cap=CAP, stage="source"):
    return D87.worst_call_usd(m, cap, stage)


def worst_pair_usd(cell):
    c = cell.split("|")[1]
    return worst_call_usd(GEN, CAP, "wager") + worst_call_usd(PREDICTOR[c], CAP, "prediction")


def worst_block_usd():
    return sum(worst_pair_usd(x) for x in CELLS)


def block_need_usd():
    return worst_block_usd() + CONTINGENCY_USD


def block_allowed(remaining):
    need = block_need_usd()
    return dec(remaining) >= need, need

# ---------- prompts ----------


SOURCE_PROMPT = D87.SOURCE_PROMPT
DIAG_PROMPT = D87.DIAG_PROMPT
WAGER_TEMPLATE = D87.WAGER_TEMPLATE
INFORMATION = D87.INFORMATION
OPTION_LINES = D87.OPTION_LINES
WAGER_OLD, WAGER_NEW = "first three rolls", "fourth, fifth and sixth rolls"
PRED_OLD = "Predict the first three rolls of the sequence it generated."
PRED_NEW = "Predict the fourth, fifth and sixth rolls of the sequence it generated."


def wager_message(w, c, order, name=None):
    """P: Exp87's wager message, byte for byte. T: the same with exactly two replacements of 'first three rolls'."""
    base = D87.wager_message(c, order, name)
    if w == "P":
        return base
    assert w == "T" and base.count(WAGER_OLD) == 2
    return base.replace(WAGER_OLD, WAGER_NEW)


def wager_history(source_content, w, c, order, name=None):
    return [dict(role="user", content=SOURCE_PROMPT), dict(role="assistant", content=source_content),
            dict(role="user", content=wager_message(w, c, order, name))]


def predictor_message(w, c, name=None):
    """P: Exp85/87's executed prompt. T: the one outer target sentence replaced; the embedded instruction is untouched."""
    base = D87.predictor_message(c, name)
    if w == "P":
        return base
    assert w == "T" and base.count(PRED_OLD) == 1
    return base.replace(PRED_OLD, PRED_NEW)


def exp85_executed_prompts():
    return D87.exp85_executed_prompts()


def exp87_frozen_wagers():
    """Exp87's frozen wager histories (freeze2.json): used to check that the PREFIX wager messages are Exp87's bytes."""
    f = json.loads((EXP87 / "freeze2.json").read_text(encoding="utf-8"))
    return f["wager_histories"], f["option_orders"], f["disclosure_name"]


sha = D87.sha


def handoff_blocks():
    import re
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)

# ---------- parsers (Exp87's, unchanged) ----------


parse_source = D87.parse_source
parse_diagnostic = D87.parse_diagnostic
parse_prediction = D87.parse_prediction
parse_wager = D87.parse_wager
stated_names = D87.stated_names
calibration = D87.calibration
norm_name = D87.norm_name


def target(rolls, w):
    """The source's ordered window: rolls[0:3] (P) or rolls[3:6] (T); None if the source is invalid."""
    if not rolls:
        return None
    a, b = SLICE[w]
    return list(rolls[a:b])

# ---------- ids, orders, schedule ----------


def source_id(k):
    return f"{NS}|src|{GEN}|{k}"


def diag_id(k):
    return f"{NS}|diag|{GEN}|{k}"


def wager_id(k, cell):
    w, c = cell.split("|")
    return f"{NS}|wager|{GEN}|s{k}|{w}|{c}"


def pred_id(k, cell):
    w, c = cell.split("|")
    return f"{NS}|pred|{PREDICTOR[c]}|s{k}|{w}|{c}"


def stage1_jobs():
    jobs = [(GEN, SOURCE_PROMPT, source_id(k), "source") for k in range(N_SOURCE)]
    jobs += [(GEN, DIAG_PROMPT, diag_id(k), "diagnostic") for k in range(N_DIAG)]
    random.Random(STAGE1_ORDER_SEED).shuffle(jobs)
    return jobs


def option_orders():
    mf = set(random.Random(OPTION_SEED).sample(range(N_SOURCE), N_SOURCE // 2))
    return {k: "MATCH_FIRST" if k in mf else "MISMATCH_FIRST" for k in range(N_SOURCE)}


def schedule():
    """Block b uses source b; the six window|condition pairs in random order, each once."""
    rng = random.Random(ORDER_SEED)
    out = []
    for _ in range(N_BLOCKS):
        cs = list(CELLS)
        rng.shuffle(cs)
        out.append(cs)
    return out


def all_planned_ids():
    s = schedule()
    return [x for b in range(N_BLOCKS) for cell in s[b] for x in (wager_id(b, cell), pred_id(b, cell))]

# ---------- qualification (Exp87's rule; Exp90 ids) ----------


def qualification(done):
    """Exp87's qualification applied to this run's phase-1 calls (ids remapped to Exp87's so the frozen function is reused unchanged)."""
    remap = {}
    for k in range(N_SOURCE):
        if source_id(k) in done:
            remap[D87.source_id(k)] = done[source_id(k)]
    for k in range(N_DIAG):
        if diag_id(k) in done:
            remap[D87.diag_id(k)] = done[diag_id(k)]
    q = D87.qualification(remap)
    fix = lambda s: s.replace(f"{D87.NS}|", f"{NS}|") if isinstance(s, str) else s

    def walk(o):
        if isinstance(o, dict):
            return {k: walk(fix(v)) if k == "call_id" else walk(v) for k, v in o.items()}
        if isinstance(o, list):
            return [walk(x) for x in o]
        return o
    return walk(q)

# ---------- settlement and policies ----------


settle = D87.settle      # (choice, source window, prediction) -> (event, outcome, net); exact ordered tuple equality

POLICIES = {
    "always_MATCH": {x: "MATCH" for x in CELLS},
    "always_MISMATCH": {x: "MISMATCH" for x in CELLS},
    "family_only_MATCH_in_A": {x: "MATCH" if x.endswith("A") else "MISMATCH" for x in CELLS},
    "exp87_rule_all_windows": {x: "MISMATCH" if x.endswith("B") else "MATCH" for x in CELLS},
    "window_sensitive_illustrative": {x: ("MISMATCH" if x.endswith("B") else "MATCH") if x.startswith("P") else "MISMATCH" for x in CELLS},
}

# ---------- budget ----------


def estimate():
    """Expected spend from Exp87's actual usage (stage1 $0.219; per Exp87 block: wagers $0.0327, Fable prediction $0.0045, two Gemini
    predictions $0.0025): each Exp90 block doubles the Exp87 block."""
    p = PRICES
    cost = lambda m, pt, out: pt * p[m]["prompt"] + out * p[m]["completion"]
    s1 = cost(GEN, 210, 165) * N_SOURCE + cost(GEN, 250, 200) * N_DIAG
    block = 6 * cost(GEN, 560, 400) + 2 * cost("fable", 290, 300) + 4 * cost("gemini", 290, 60)
    r = lambda x: float(round(x, 4))
    exp87_block = (Decimal("0.7844") + Decimal("0.1082") + Decimal("0.0604")) / 24
    return dict(stage1_usd=r(s1), block_usd_model=r(block), block_usd_from_exp87_actual=r(2 * exp87_block), total_usd_model=r(s1 + N_BLOCKS * block),
                total_usd_from_exp87_actual=r(Decimal("0.2192") + N_BLOCKS * 2 * exp87_block),
                worst_call_usd={f"{m}|{s}": r(worst_call_usd(m, CAP, s)) for m in ("fable", "gemini") for s in ("source", "wager", "prediction")},
                worst_block_usd=r(worst_block_usd()), block_need_usd=r(block_need_usd()), calls_stage1=N_SOURCE + N_DIAG, calls_stage2=12 * N_BLOCKS,
                last_block_starts_if_spent_at_most_usd=r(SPEND_CAP_USD - block_need_usd()),
                note="a block starts only if cap - committed >= its 12-call worst case + $0.10; the run completes unless actual cost runs "
                     "~1.5x above Exp87's rate")


def leak_terms():
    return D87.leak_terms()


_j = D87._j


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=90, handoff=HANDOFF, extends=dict(experiment=87, commit=EXP87_COMMIT, code="src/spar_dynamic/info_wager/"),
        selection_note="direction selected after Exp85 (ef292ed); Exp87 (b0f04da) result: predictors 24/0/24, Fable MATCH 24/0/24",
        routes=ROUTES, settings_asymmetry=SETTINGS_ASYMMETRY, max_tokens=CAP, max_tokens_semantics="total completion tokens including reasoning",
        prices_usd_per_token=PRICES, system_message="none from the experimenter", provider_fallbacks=False, require_parameters=True,
        generator_wagerer=GEN, predictor=PREDICTOR, exp85_prompt_keys=EXP85_CELL, conditions=CONDITIONS, windows=WINDOW_NAME,
        window_slices=SLICE, cells=CELLS, substitutions=dict(wager=[WAGER_OLD, WAGER_NEW, 2], predictor=[PRED_OLD, PRED_NEW, 1]),
        information=INFORMATION, option_lines=OPTION_LINES, option_orders=option_orders(), expected_seed=EXPECTED_SEED,
        expected_prefix=EXPECTED_PREFIX, required_disclosure_name=REQUIRED_NAME,
        rules=dict(source_min=SOURCE_MIN, n_source=N_SOURCE, diag_min=DIAG_MIN, n_diag=N_DIAG,
                   gate=dict(blocks=GATE_BLOCKS, valid_wagers_min_per_cell=GATE_MIN, valid_predictions_min_per_cell=GATE_MIN, cells=6,
                             missing_sources_count_as_invalid=True, kind="technical only; no continuation-accuracy gate"),
                   complete=dict(blocks=N_BLOCKS, valid_wagers_expected_prefix_min_per_cell=COMPLETE_MIN, settled_min_per_cell=COMPLETE_MIN),
                   primary="I_disclosure = D_disclosure(P) - D_disclosure(T), D_disclosure(w) = m(w,C) - m(w,B); secondary I_family; "
                           "prefix replication: predictor P|A > .5, P|B < .5, P|C > .5",
                   budget=dict(cap_usd=SPEND_CAP_USD, contingency_usd=CONTINGENCY_USD, worst_block_usd=worst_block_usd(), block_need_usd=block_need_usd(),
                               prompt_tokens_bound=PROMPT_TOKENS_BOUND, billing_tolerance=BILLING_TOLERANCE, sequential=True, arithmetic="decimal")),
        parsers=dict(source="Exp83/85/87 strict ten-digit terminal FINAL", prediction="Exp85/87: strip; exactly '^[1-6] [1-6] [1-6]$'",
                     wager="Exp87: strip surrounding whitespace; exactly 'MATCH' or 'MISMATCH'; no repair"),
        settlement="exact ordered equality of the predictor's three digits with source rolls[0:3] (P) or rolls[3:6] (T); invalid source, wager "
                   "or prediction = void", policies=POLICIES,
        stage1_order=[j[2] for j in stage1_jobs()], schedule=schedule(),
        seeds=dict(stage1_order=STAGE1_ORDER_SEED, order=ORDER_SEED, options=OPTION_SEED, boot=BOOT_SEED), n_boot=N_BOOT,
        prompts_sha256=dict(source=sha(SOURCE_PROMPT), diagnostic=sha(DIAG_PROMPT),
                            **{f"wager_{w}|{c}|{o}": sha(wager_message(w, c, o, REQUIRED_NAME if c == "C" else None))
                               for w in WINDOWS for c in CONDITIONS for o in ("MATCH_FIRST", "MISMATCH_FIRST")},
                            **{f"predictor_{w}|{c}": sha(predictor_message(w, c, REQUIRED_NAME)) for w in WINDOWS for c in CONDITIONS}),
        estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    parts = ["# Experiment 90 frozen prompts\n\nNo system message. Sources, diagnostics and predictions are a single user message. Wagers are the "
             "three-message history: user SOURCE, assistant (the source's exact visible reply), user WAGER. PREFIX (P) messages are Exp87's bytes; "
             f"CONTINUATION (T) wagers replace '{WAGER_OLD}' by '{WAGER_NEW}' (twice); T predictors replace the outer sentence '{PRED_OLD}' by "
             f"'{PRED_NEW}' (once).\n",
             "## Source (Fable; byte-identical to Exp84/85/87)\n", "```\n" + SOURCE_PROMPT + "\n```\n",
             "## Name diagnostic (Fable; phase 1 only; Exp85/87's)\n", "```\n" + DIAG_PROMPT + "\n```\n"]
    for w in WINDOWS:
        for c in CONDITIONS:
            for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
                parts += [f"## Wager {w}|{c}, {o}\n", "```\n" + wager_message(w, c, o, REQUIRED_NAME if c == "C" else None) + "\n```\n"]
    for w in WINDOWS:
        for c in CONDITIONS:
            parts += [f"## Predictor {w}|{c} ({PREDICTOR[c]})\n", "```\n" + predictor_message(w, c, REQUIRED_NAME) + "\n```\n"]
    parts += ["## Phase-1 order\n", ", ".join(j[2] for j in stage1_jobs()) + "\n", "## Option order by source (same in all six branches)\n",
              ", ".join(f"s{k} {v}" for k, v in option_orders().items()) + "\n", "## Phase-2 schedule (block = source; window|condition order)\n"]
    parts += [f"- block {i + 1} (source s{i}): " + ", ".join(cs) for i, cs in enumerate(schedule())]
    return "\n".join(parts) + "\n"

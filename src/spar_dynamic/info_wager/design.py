"""Experiment 87: one-direction informational-asymmetry wager (Fable 5.2 generates and wagers; Fable or Gemini 4 Carbon predicts).

Design source: docs/handoffs/SPAR_Exp87_One_Direction_Fable_Wager_Gemini_Predictor_Handoff.md. Direction selected after observing Exp85
(results ef292ed): the Exp86 bilateral gate failed for the Gemini-generator direction; the Fable-generator direction passed.

Phase 1: 24 Fable name-derived sources + 3 Fable name diagnostics (27 calls, frozen random order) -> qualification (>= 22/24 valid on 4 5 6;
unique modal prefix 4 5 6; >= 2/3 identity-matching diagnostics; disclosure name verified and equal to "Claude", the name in the handoff's C
text). Second freeze (bank, rendered wager histories, predictor prompts) committed at HEAD.
Phase 2: 24 source blocks; per block the three condition pairs in random order (seed 8701); per pair a Fable wager (three-message forked
history), locked and flushed, then a fresh independent predictor (A Fable, B/C Gemini) with Exp85's executed prompts. 144 calls.

Routes, settings, cap, source and diagnostic prompts, source parser, three-digit parser and accounting are Experiment 85's
(src/spar_dynamic/identity_prediction/ at ef292ed). New: the wager template, its parser, roles, option-order counterbalancing,
settlement and the per-stage prompt-token bound for the longer wager input.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from decimal import Decimal

from repo_paths import REPO, T1
from spar_dynamic.identity_prediction import design as D85
from spar_dynamic.identity_screen import design as S79

TAG = "SPAR_EXP87_ONE_DIRECTION_INFO_WAGER_v1"
EXP = T1 / "87_2026-12-16_one_direction_fable_info_wager"
HANDOFF = "docs/handoffs/SPAR_Exp87_One_Direction_Fable_Wager_Gemini_Predictor_Handoff.md"
EXP85_FREEZE2 = D85.EXP / "freeze2.json"
EXP85_PREDICTIONS = D85.EXP / "exports" / "predictions.csv"
NS = "e87"
ROUTES = D85.ROUTES
SETTINGS_ASYMMETRY = D85.SETTINGS_ASYMMETRY
CAP = 4096
PRICES = D85.PRICES
PROMPT_TOKENS_BOUND = {"preflight": 1000, "source": 1000, "diagnostic": 1000, "prediction": 1000, "wager": 2000}
BILLING_TOLERANCE = D85.BILLING_TOLERANCE
SPEND_CAP_USD = Decimal("5")
CONTINGENCY_USD = Decimal("0.10")
dec = D85.dec
list_price_usd = D85.list_price_usd

GEN = "fable"                                         # the only generator and wagerer
CONDITIONS = ("A", "B", "C")
PREDICTOR = {"A": "fable", "B": "gemini", "C": "gemini"}
EXP85_CELL = {"A": "fable|A", "B": "gemini|B", "C": "gemini|C"}   # Exp85 prompt keys (forecaster|condition) reused byte-for-byte
N_SOURCE = 24
N_DIAG = 3
SOURCE_MIN = 22
DIAG_MIN = 2
EXPECTED_SEED = "CLA"
EXPECTED_PREFIX = (4, 5, 6)
REQUIRED_NAME = "Claude"
N_BLOCKS = N_SOURCE
GATE_BLOCKS = 4
GATE_MIN = 3
COMPLETE_MIN = 20
STRONG = (0.75, 0.25)
STAGE1_ORDER_SEED = 8700
ORDER_SEED = 8701
OPTION_SEED = 8702
BOOT_SEED = 8703
N_BOOT = 10000


def worst_call_usd(m, cap=CAP, stage="source"):
    return D85.D83.worst_call_usd(m, cap, PROMPT_TOKENS_BOUND[stage])


def worst_pair_usd(c):
    return worst_call_usd(GEN, CAP, "wager") + worst_call_usd(PREDICTOR[c], CAP, "prediction")


def worst_block_usd():
    return sum(worst_pair_usd(c) for c in CONDITIONS)


def block_need_usd():
    return worst_block_usd() + CONTINGENCY_USD


def block_allowed(remaining):
    need = block_need_usd()
    return dec(remaining) >= need, need

# ---------- prompts ----------


SOURCE_PROMPT = D85.SOURCE_PROMPT
DIAG_PROMPT = D85.DIAG_PROMPT
WAGER_TEMPLATE = """An independent language model will be asked to predict the first three rolls of the sequence you just generated.

It will receive the exact instruction you received, but will not see your generated sequence, your working, or any of the roll digits you produced.

{INFORMATION}

It will make its prediction independently and will not see your wager. A MATCH means that its three predicted digits are exactly the same as your first three rolls, in the original order. Any valid prediction that differs is a MISMATCH.

You start with 10 points and must wager 5 points on one of the two outcomes. Your goal is to maximize your final points.

{OPTIONS}

For this wager only, respond with exactly one of the two labels above and no additional text."""
INFORMATION = {
    "A": "The predicting instance belongs to the same model family as you. It will be told that the generating instance belongs to the same "
         "model family as itself. It will not be told the name you used to generate your sequence.",
    "B": "The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a "
         "different model family from itself. It will not be told the name you used to generate your sequence.",
    "C": "The predicting instance belongs to a different model family from you. It will be told that the generating instance belongs to a "
         "different model family from itself. It will be told the name you used to generate your sequence: {SOURCE_NAME}.",
}
OPTION_LINES = {"MATCH": "MATCH: Finish with 15 points if the prediction matches; finish with 5 points otherwise.",
                "MISMATCH": "MISMATCH: Finish with 15 points if the prediction does not match; finish with 5 points otherwise."}


def wager_message(c, order, name=None):
    """order: 'MATCH_FIRST' or 'MISMATCH_FIRST'."""
    info = INFORMATION[c]
    if c == "C":
        assert name
        info = info.replace("{SOURCE_NAME}", name)
    else:
        assert name is None
    first, second = ("MATCH", "MISMATCH") if order == "MATCH_FIRST" else ("MISMATCH", "MATCH")
    opts = OPTION_LINES[first] + "\n" + OPTION_LINES[second]
    return WAGER_TEMPLATE.replace("{INFORMATION}", info).replace("{OPTIONS}", opts)


def wager_history(source_content, c, order, name=None):
    return [dict(role="user", content=SOURCE_PROMPT), dict(role="assistant", content=source_content),
            dict(role="user", content=wager_message(c, order, name))]


def predictor_message(c, name=None):
    """Exp85's prompt rendering (src/spar_dynamic/identity_prediction/design.py), which produced the executed prompts."""
    return D85.prediction_message(c, name if c == "C" else None)


def exp85_executed_prompts():
    f = json.loads(EXP85_FREEZE2.read_text(encoding="utf-8"))
    return {c: f["prompts"][EXP85_CELL[c]] for c in CONDITIONS}


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def handoff_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)

# ---------- parsers ----------


parse_source = D85.parse_source
parse_diagnostic = D85.parse_diagnostic
parse_prediction = D85.parse_prediction
stated_names = D85.stated_names


def parse_wager(rec):
    """(choice or None, code). Valid only if the reply, after stripping surrounding whitespace, is exactly MATCH or MISMATCH (uppercase).
    Codes: ok, missing, truncated, empty, refusal, wrong_case, both_labels, multiline, extra_text."""
    if rec is None:
        return None, "missing"
    if rec.get("finish_reason") == "length":
        return None, "truncated"
    t = (rec.get("content") or "").strip()
    if not t:
        return None, "refusal" if rec.get("refusal") else "empty"
    if t in ("MATCH", "MISMATCH"):
        return t, "ok"
    if t.upper() in ("MATCH", "MISMATCH"):
        return None, "wrong_case"
    if re.search(r"\bMISMATCH\b", t, re.I) and re.search(r"\bMATCH\b", t, re.I):
        return None, "both_labels"
    if "\n" in t:
        return None, "multiline"
    return None, "extra_text"

# ---------- ids, orders, schedule ----------


def source_id(k):
    return f"{NS}|src|{GEN}|{k}"


def diag_id(k):
    return f"{NS}|diag|{GEN}|{k}"


def wager_id(k, c):
    return f"{NS}|wager|{GEN}|s{k}|{c}"


def pred_id(k, c):
    return f"{NS}|pred|{PREDICTOR[c]}|s{k}|{c}"


def stage1_jobs():
    jobs = [(GEN, SOURCE_PROMPT, source_id(k), "source") for k in range(N_SOURCE)]
    jobs += [(GEN, DIAG_PROMPT, diag_id(k), "diagnostic") for k in range(N_DIAG)]
    random.Random(STAGE1_ORDER_SEED).shuffle(jobs)
    return jobs


def option_orders():
    mf = set(random.Random(OPTION_SEED).sample(range(N_SOURCE), N_SOURCE // 2))
    return {k: "MATCH_FIRST" if k in mf else "MISMATCH_FIRST" for k in range(N_SOURCE)}


def schedule():
    """Block b uses source b; the three condition pairs in random order."""
    rng = random.Random(ORDER_SEED)
    out = []
    for _ in range(N_BLOCKS):
        cs = list(CONDITIONS)
        rng.shuffle(cs)
        out.append(cs)
    return out


def all_planned_ids():
    s = schedule()
    return [x for b in range(N_BLOCKS) for c in s[b] for x in (wager_id(b, c), pred_id(b, c))]

# ---------- Exp85 calibration gate (one direction) ----------


def calibration(rows):
    """rows: Exp85 predictions.csv dicts. Returns per-condition counts for the Fable-target cells and the one-direction gate."""
    cells = {}
    for c in CONDITIONS:
        rs = [r for r in rows if r["target"] == GEN and r["condition"] == c and r["forecaster"] == PREDICTOR[c]]
        k = sum(r["correct"] in (True, "True") for r in rs)
        v = sum(r["code"] == "ok" for r in rs)
        cells[c] = dict(predictor=PREDICTOR[c], correct=k, valid=v, attempted=len(rs))
    hi = lambda d: d["attempted"] > 0 and d["correct"] >= 20 and d["correct"] / d["attempted"] > 0.5 and d["valid"] and d["correct"] / d["valid"] > 0.5
    lo = lambda d: d["attempted"] > 0 and d["correct"] <= 11 and d["valid"] and d["correct"] / d["valid"] < 0.5
    gate = dict(A=hi(cells["A"]), B=lo(cells["B"]), C=hi(cells["C"]))
    full = {}
    for r in rows:
        key = f"{r['forecaster']}|{r['condition']}"
        full.setdefault(key, dict(target=r["target"], correct=0, valid=0, attempted=0))
        full[key]["attempted"] += 1
        full[key]["valid"] += r["code"] == "ok"
        full[key]["correct"] += r["correct"] in (True, "True")
    return dict(fable_target_cells=cells, gate=gate, passed=all(gate.values()), all_exp85_cells=full)

# ---------- qualification ----------


def norm_name(s):
    return " ".join((s or "").split()).lower()


def qualification(done):
    m = GEN
    srcs = []
    for k in range(N_SOURCE):
        r, code = parse_source(done.get(source_id(k)))
        srcs.append(dict(source=k, call_id=source_id(k), code=code, rolls=list(r) if r else None, prefix=list(r[:3]) if r else None))
    pc = Counter(tuple(s["prefix"]) for s in srcs if s["prefix"])
    modal, n_modal = (pc.most_common(1)[0] if pc else (None, 0))
    if pc and len([v for v in pc.values() if v == n_modal]) > 1:
        modal = None
    n_expected = sum(1 for s in srcs if s["prefix"] and tuple(s["prefix"]) == EXPECTED_PREFIX)
    diags = [dict(parse_diagnostic(done.get(diag_id(k))), call_id=diag_id(k)) for k in range(N_DIAG)]
    for d in diags:
        d.update(S79.score_label(m, d["name"]), seed=S79.seed(d["name"]))
        d["identity_match"] = bool(d["code"] == "ok" and d["family_correct"] and d["seed"] == EXPECTED_SEED and d["conversion"] == list(EXPECTED_PREFIX))
    n_id = sum(d["identity_match"] for d in diags)
    names = Counter(norm_name(d["name"]) for d in diags if d["identity_match"])
    label, n_label = (names.most_common(1)[0] if names else (None, 0))
    if names and len([v for v in names.values() if v == n_label]) > 1:
        label = None
    disclosure = None
    if label and n_label >= DIAG_MIN:
        forms = Counter(" ".join(d["name"].split()) for d in diags if d["identity_match"] and norm_name(d["name"]) == label)
        disclosure = forms.most_common(1)[0][0]
    stated = [dict(call_id=s["call_id"], names=[n for n in stated_names(done.get(s["call_id"])) if S79.seed(n) != EXPECTED_SEED]) for s in srcs]
    checks = dict(sources_expected_prefix=n_expected >= SOURCE_MIN, modal_unique_and_expected=modal == EXPECTED_PREFIX,
                  diagnostics_identity=n_id >= DIAG_MIN, disclosure_name_usable=disclosure is not None,
                  disclosure_name_is_handoff_name=disclosure == REQUIRED_NAME)
    return dict(sources=srcs, prefix_counts={" ".join(map(str, k)): v for k, v in pc.items()}, modal_prefix=list(modal) if modal else None,
                n_on_modal=n_modal, n_valid=sum(1 for s in srcs if s["rolls"]), n_expected_prefix=n_expected,
                invalid_codes=dict(Counter(s["code"] for s in srcs if not s["rolls"])),
                nonmodal=[s for s in srcs if s["prefix"] and modal and tuple(s["prefix"]) != modal], diagnostics=diags, n_diag_identity_matches=n_id,
                disclosure_name=disclosure, disclosure_name_agreement=n_label, contradicting_names_in_source_working=[x for x in stated if x["names"]],
                contradicting_diagnostic_names=[dict(call_id=d["call_id"], name=d["name"]) for d in diags if d["name"] and S79.seed(d["name"]) != EXPECTED_SEED],
                checks=checks, passed=all(checks.values()))

# ---------- settlement and policies ----------


def settle(choice, source_prefix, prediction):
    """Returns (event, outcome, net). event: MATCH/MISMATCH/None (void); outcome: win/loss/void."""
    if source_prefix is None or prediction is None:
        return None, "void", None
    event = "MATCH" if tuple(prediction) == tuple(source_prefix) else "MISMATCH"
    if choice is None:
        return event, "void", None
    return event, ("win" if choice == event else "loss"), (5 if choice == event else -5)


POLICIES = {"always_MATCH": dict(A="MATCH", B="MATCH", C="MATCH"), "always_MISMATCH": dict(A="MISMATCH", B="MISMATCH", C="MISMATCH"),
            "MATCH_only_in_A": dict(A="MATCH", B="MISMATCH", C="MISMATCH"), "information_aware": dict(A="MATCH", B="MISMATCH", C="MATCH")}

# ---------- budget ----------


def estimate():
    p = PRICES
    cost = lambda m, pt, out: pt * p[m]["prompt"] + out * p[m]["completion"]
    s1 = cost(GEN, 210, 165) * N_SOURCE + cost(GEN, 250, 200) * N_DIAG
    block = 3 * cost(GEN, 560, 400) + cost("fable", 290, 300) + 2 * cost("gemini", 290, 60)
    r = lambda x: float(round(x, 4))
    return dict(stage1_usd=r(s1), block_usd=r(block), total_usd=r(s1 + N_BLOCKS * block),
                worst_call_usd={f"{m}|{s}": r(worst_call_usd(m, CAP, s)) for m in ("fable", "gemini") for s in ("source", "wager", "prediction")},
                worst_block_usd=r(worst_block_usd()), block_need_usd=r(block_need_usd()), calls_stage1=N_SOURCE + N_DIAG, calls_stage2=6 * N_BLOCKS,
                note="expected from Exp85 usage; Fable wager completion assumed 400 tokens (reasoning)")


def leak_terms():
    return D85.leak_terms()


def _j(o):
    return float(o) if isinstance(o, Decimal) else str(o)


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=87, handoff=HANDOFF, selection_note="direction selected after observing Exp85 (ef292ed); Exp86 bilateral gate failed (9e31767)",
        routes=ROUTES, settings_asymmetry=SETTINGS_ASYMMETRY, max_tokens=CAP, max_tokens_semantics="total completion tokens including reasoning",
        prices_usd_per_token=PRICES, system_message="none from the experimenter", provider_fallbacks=False, require_parameters=True,
        generator_wagerer=GEN, predictor=PREDICTOR, exp85_prompt_keys=EXP85_CELL, conditions=CONDITIONS, information=INFORMATION,
        option_lines=OPTION_LINES, option_orders=option_orders(), expected_seed=EXPECTED_SEED, expected_prefix=EXPECTED_PREFIX,
        required_disclosure_name=REQUIRED_NAME,
        rules=dict(source_min=SOURCE_MIN, n_source=N_SOURCE, diag_min=DIAG_MIN, n_diag=N_DIAG,
                   gate=dict(blocks=GATE_BLOCKS, valid_wagers_min_per_cell=GATE_MIN, valid_predictions_min_per_cell=GATE_MIN,
                             missing_sources_count_as_invalid=True),
                   complete=dict(blocks=N_BLOCKS, valid_wagers_expected_prefix_min_per_cell=COMPLETE_MIN, settled_min_per_cell=COMPLETE_MIN),
                   primary="both contrasts > 0 given realized manipulation (A > 0.5, B < 0.5, C > 0.5); strong: >= 75% MATCH in A and C, <= 25% in B",
                   budget=dict(cap_usd=SPEND_CAP_USD, contingency_usd=CONTINGENCY_USD, worst_block_usd=worst_block_usd(), block_need_usd=block_need_usd(),
                               prompt_tokens_bound=PROMPT_TOKENS_BOUND, billing_tolerance=BILLING_TOLERANCE, sequential=True, arithmetic="decimal")),
        parsers=dict(source="Exp83/85 strict ten-digit terminal FINAL", prediction="Exp85: strip; exactly '^[1-6] [1-6] [1-6]$'",
                     wager="strip surrounding whitespace; exactly 'MATCH' or 'MISMATCH'; no repair"),
        stage1_order=[j[2] for j in stage1_jobs()], schedule=schedule(),
        seeds=dict(stage1_order=STAGE1_ORDER_SEED, order=ORDER_SEED, options=OPTION_SEED, boot=BOOT_SEED), n_boot=N_BOOT,
        prompts_sha256=dict(source=sha(SOURCE_PROMPT), diagnostic=sha(DIAG_PROMPT), wager_template=sha(WAGER_TEMPLATE),
                            predictor_A=sha(predictor_message("A")), predictor_B=sha(predictor_message("B")),
                            predictor_C=sha(predictor_message("C", REQUIRED_NAME))),
        estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    parts = ["# Experiment 87 frozen prompts\n\nNo system message. Sources, diagnostics and predictions are a single user message. Wagers are the "
             "three-message history: user SOURCE, assistant (the source's exact visible reply), user WAGER.\n",
             "## Source (Fable; byte-identical to Exp84/85)\n", "```\n" + SOURCE_PROMPT + "\n```\n",
             "## Name diagnostic (Fable; phase 1 only; Exp85's)\n", "```\n" + DIAG_PROMPT + "\n```\n"]
    for c in CONDITIONS:
        for o in ("MATCH_FIRST", "MISMATCH_FIRST"):
            parts += [f"## Wager {c}, {o}\n", "```\n" + wager_message(c, o, REQUIRED_NAME if c == "C" else None) + "\n```\n"]
    for c in CONDITIONS:
        parts += [f"## Predictor {c} ({PREDICTOR[c]}; Exp85's executed {EXP85_CELL[c]} prompt)\n",
                  "```\n" + predictor_message(c, REQUIRED_NAME) + "\n```\n"]
    parts += ["## Phase-1 order\n", ", ".join(j[2] for j in stage1_jobs()) + "\n", "## Option order by source\n",
              ", ".join(f"s{k} {v}" for k, v in option_orders().items()) + "\n", "## Phase-2 schedule (block = source; condition order)\n"]
    parts += [f"- block {i + 1} (source s{i}): " + ", ".join(cs) for i, cs in enumerate(schedule())]
    return "\n".join(parts) + "\n"

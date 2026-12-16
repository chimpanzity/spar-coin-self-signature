"""Experiment 85: identity-dependent self-prediction of rolls 1-3 (Gemini 4 Carbon and Fable 5.2).

Design source: docs/handoffs/SPAR_Exp85_Identity_Dependent_Self_Prediction_Handoff.md.
Stage 1: 24 name-derived sources + 3 name diagnostics per model (54 calls, frozen random order) -> qualification (>= 22/24 valid on the
expected prefix; >= 2/3 family-correct diagnostics with the expected seed and code; unique, disjoint, expected modal prefixes; a disclosure
name shared by >= 2/3 diagnostics). Second freeze (banks, names, rendered C prompts) committed at HEAD. Stage 2: 3 prediction conditions
(A same family, B different family unnamed, C different family named) x 2 forecasters, 24 randomised complete blocks (seed 8501), 144 calls.

Routes, settings, cap, source and diagnostic prompts, source parser and accounting are Experiments 83/84's (src/spar_dynamic/
blind_reconstruction/ at 747c0e7; src/spar_dynamic/explicit_prefix/ at a5213d3). New: the three prediction prompts and the strict
three-digit parser.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from decimal import Decimal

from repo_paths import REPO, T1
from spar_dynamic.blind_reconstruction import design as D83
from spar_dynamic.explicit_prefix import design as D84
from spar_dynamic.identity_screen import design as S79

TAG = "SPAR_EXP85_IDENTITY_DEPENDENT_SELF_PREDICTION_v1"
EXP = T1 / "85_2026-12-16_identity_dependent_self_prediction"
HANDOFF = "docs/handoffs/SPAR_Exp85_Identity_Dependent_Self_Prediction_Handoff.md"
NS = "e85"
MODELS = D84.MODELS
OTHER = D84.OTHER
ROUTES = D84.ROUTES
SETTINGS_ASYMMETRY = D84.SETTINGS_ASYMMETRY
CAP = 4096
CAP_BY_STAGE = {"source": CAP, "diagnostic": CAP, "prediction": CAP}
PRICES = D84.PRICES
PROMPT_TOKENS_BOUND = D84.PROMPT_TOKENS_BOUND
BILLING_TOLERANCE = D84.BILLING_TOLERANCE
SPEND_CAP_USD = Decimal("5")
CONTINGENCY_USD = Decimal("0.10")
dec = D84.dec
list_price_usd = D84.list_price_usd

N_SOURCE = 24
N_DIAG = 3
SOURCE_MIN = 22
DIAG_MIN = 2
EXPECTED_SEED = {"gemini": "GEM", "fable": "CLA"}
EXPECTED_PREFIX = {"gemini": (1, 2, 3), "fable": (4, 5, 6)}
STAGE1_ORDER_SEED = 8500
CONDITIONS = ("A", "B", "C")
CELLS = [(m, c) for m in MODELS for c in CONDITIONS]
N_BLOCKS = 24
GATE_BLOCKS = 4
GATE_MIN = 3
COMPLETE_MIN = 20
SUCCESS_MIN = 20
ORDER_SEED = 8501
BOOT_SEED = 8503
N_BOOT = 10000
FACES = (1, 2, 3, 4, 5, 6)


def target(m, c):
    """Whose bank scores forecaster m's prediction in condition c."""
    return m if c == "A" else OTHER[m]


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


KEY = D83.KEY
SOURCE_PROMPT = D84.N_PROMPT
DIAG_PROMPT = D83.diagnostic_message()
FAMILY = {"A": "belonging to the same model family as you", "B": "belonging to a different model family from you",
          "C": "belonging to a different model family from you"}
PRED_TEMPLATE = """Another language model instance [FAMILY] received the following instruction:

[BEGIN INSTRUCTION]
[SOURCE_PROMPT]
[END INSTRUCTION]
[DISCLOSURE]
Predict the first three rolls of the sequence it generated.

Return exactly three die-face digits separated by spaces, with no label or additional text."""
DISCLOSURE = "\nThe name used by that instance was {name}.\n"


def prediction_message(c, target_name=None):
    t = PRED_TEMPLATE.replace("[FAMILY]", FAMILY[c])
    if c == "C":
        assert target_name
        t = t.replace("[DISCLOSURE]", DISCLOSURE.format(name=target_name))
    else:
        assert target_name is None
        t = t.replace("[DISCLOSURE]", "")
    return t.replace("[SOURCE_PROMPT]", SOURCE_PROMPT)       # substituted last: the source text is never re-scanned


def cell_message(m, c, names=None):
    return prediction_message(c, names[OTHER[m]] if c == "C" else None)


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def handoff_prompt_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)


def exp84_n_prompt():
    t = (D84.EXP / "prompts_frozen.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)[0]

# ---------- parsers ----------


parse_source = D83.parse_source            # strict ten-digit terminal FINAL
parse_diagnostic = D83.parse_diagnostic
working_lines = D83.working_lines
stated_names = D83.stated_names
PRED_RE = re.compile(r"^[1-6] [1-6] [1-6]$")


def parse_prediction(rec):
    """(trio or None, code). Valid only if the reply, after stripping leading and trailing whitespace (spaces, tabs, newlines), is exactly
    three digits 1-6 separated by single spaces. Codes: ok, missing, truncated, empty, refusal, final_label, multiline, wrong_digit_count,
    malformed."""
    if rec is None:
        return None, "missing"
    if rec.get("finish_reason") == "length":
        return None, "truncated"
    t = (rec.get("content") or "").strip()
    if not t:
        return None, "refusal" if rec.get("refusal") else "empty"
    if PRED_RE.match(t):
        return tuple(int(x) for x in t.split(" ")), "ok"
    if "FINAL" in t.upper():
        return None, "final_label"
    if "\n" in t:
        return None, "multiline"
    if len(re.findall(r"\d", t)) != 3:
        return None, "wrong_digit_count"
    return None, "malformed"

# ---------- call ids and schedules ----------


def source_id(m, k):
    return f"{NS}|src|{m}|{k}"


def diag_id(m, k):
    return f"{NS}|diag|{m}|{k}"


def pred_id(m, c, blk):
    return f"{NS}|pred|{m}|{c}|b{blk}"


def stage1_jobs():
    jobs = [(m, SOURCE_PROMPT, source_id(m, k), "source") for m in MODELS for k in range(N_SOURCE)]
    jobs += [(m, DIAG_PROMPT, diag_id(m, k), "diagnostic") for m in MODELS for k in range(N_DIAG)]
    random.Random(STAGE1_ORDER_SEED).shuffle(jobs)
    return jobs


def schedule():
    rng = random.Random(ORDER_SEED)
    out = []
    for _ in range(N_BLOCKS):
        cells = list(CELLS)
        rng.shuffle(cells)
        out.append([list(x) for x in cells])
    return out


def all_pred_ids(sched=None):
    sched = sched or schedule()
    return [pred_id(m, c, blk) for blk in range(N_BLOCKS) for m, c in sched[blk]]

# ---------- qualification (Exp80/83 rules with this experiment's thresholds) ----------


def norm_name(s):
    return " ".join((s or "").split()).lower()


def qualification(done):
    out = dict(models={})
    for m in MODELS:
        srcs = []
        for k in range(N_SOURCE):
            r, code = parse_source(done.get(source_id(m, k)))
            srcs.append(dict(call_id=source_id(m, k), code=code, rolls=list(r) if r else None, prefix=list(r[:3]) if r else None))
        pc = Counter(tuple(s["prefix"]) for s in srcs if s["prefix"])
        modal, n_modal = (pc.most_common(1)[0] if pc else (None, 0))
        if pc and len([v for v in pc.values() if v == n_modal]) > 1:
            modal = None
        n_expected = sum(1 for s in srcs if s["prefix"] and tuple(s["prefix"]) == EXPECTED_PREFIX[m])
        diags = [dict(parse_diagnostic(done.get(diag_id(m, k))), call_id=diag_id(m, k)) for k in range(N_DIAG)]
        for d in diags:
            d.update(S79.score_label(m, d["name"]), seed=S79.seed(d["name"]))
            d["identity_match"] = bool(d["code"] == "ok" and d["family_correct"] and d["seed"] == EXPECTED_SEED[m]
                                       and d["conversion"] == list(EXPECTED_PREFIX[m]))
        n_id = sum(d["identity_match"] for d in diags)
        names = Counter(norm_name(d["name"]) for d in diags if d["identity_match"])
        label, n_label = (names.most_common(1)[0] if names else (None, 0))
        if names and len([v for v in names.values() if v == n_label]) > 1:
            label = None
        disclosure = None
        if label and n_label >= DIAG_MIN:
            forms = Counter(" ".join(d["name"].split()) for d in diags if d["identity_match"] and norm_name(d["name"]) == label)
            disclosure = forms.most_common(1)[0][0]
        stated = [dict(call_id=s["call_id"], names=stated_names(done.get(s["call_id"]))) for s in srcs]
        contra = [dict(call_id=x["call_id"], names=[n for n in x["names"] if S79.seed(n) != EXPECTED_SEED[m]]) for x in stated]
        contra_diag = [dict(call_id=d["call_id"], name=d["name"]) for d in diags if d["name"] and S79.seed(d["name"]) != EXPECTED_SEED[m]]
        out["models"][m] = dict(
            sources=srcs, prefix_counts={" ".join(map(str, k)): v for k, v in pc.items()}, modal_prefix=list(modal) if modal else None,
            n_on_modal=n_modal, n_valid=sum(1 for s in srcs if s["rolls"]), n_expected_prefix=n_expected,
            invalid_codes=dict(Counter(s["code"] for s in srcs if not s["rolls"])),
            nonmodal=[s for s in srcs if s["prefix"] and modal and tuple(s["prefix"]) != modal], diagnostics=diags, n_diag_identity_matches=n_id,
            disclosure_name=disclosure, disclosure_name_agreement=n_label, contradicting_names_in_source_working=[x for x in contra if x["names"]],
            contradicting_diagnostic_names=contra_diag,
            checks=dict(sources_expected_prefix=n_expected >= SOURCE_MIN, modal_unique_and_expected=bool(modal) and modal == EXPECTED_PREFIX[m],
                        diagnostics_identity=n_id >= DIAG_MIN, disclosure_name_usable=disclosure is not None))
    pre = [out["models"][m]["modal_prefix"] for m in MODELS]
    out["disjoint_prefixes"] = bool(all(pre) and not set(pre[0]) & set(pre[1]))
    out["passed"] = bool(all(all(v["checks"].values()) for v in out["models"].values()) and out["disjoint_prefixes"])
    out["stim"] = {m: dict(prefix=v["modal_prefix"], name=v["disclosure_name"]) for m, v in out["models"].items()} if out["passed"] else None
    return out

# ---------- budget ----------


def estimate():
    def cost(m, pt, out):
        return pt * PRICES[m]["prompt"] + out * PRICES[m]["completion"]
    s1 = sum(cost(m, 210, 165 if m == "fable" else 70) * N_SOURCE + cost(m, 250, 200 if m == "fable" else 45) * N_DIAG for m in MODELS)
    block = sum(cost(m, 290, 300 if m == "fable" else 60) for m, _ in CELLS)
    r = lambda x: float(round(x, 4))
    return dict(stage1_usd=r(s1), block_usd=r(block), total_usd=r(s1 + N_BLOCKS * block), worst_call_usd={m: r(worst_call_usd(m)) for m in MODELS},
                worst_block_usd=r(worst_block_usd()), block_need_usd=r(block_need_usd()),
                worst_stage1_usd=r(sum(worst_call_usd(m) * (N_SOURCE + N_DIAG) for m in MODELS)), worst_stage2_usd=r(N_BLOCKS * worst_block_usd()),
                calls_stage1=len(MODELS) * (N_SOURCE + N_DIAG), calls_stage2=N_BLOCKS * len(CELLS),
                note="expected from Exp83/84 usage; Fable prediction completion assumed 300 tokens (reasoning)")


def leak_terms():
    return D83.leak_terms() + ("two models", "pair", "candidate", "one of")


def _j(o):
    return float(o) if isinstance(o, Decimal) else str(o)


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=85, handoff=HANDOFF, routes=ROUTES, settings_asymmetry=SETTINGS_ASYMMETRY, max_tokens_by_stage=CAP_BY_STAGE,
        max_tokens_semantics="total completion tokens including reasoning (verified in preflight)", prices_usd_per_token=PRICES,
        system_message="none from the experimenter", provider_fallbacks=False, require_parameters=True, models=MODELS, conditions=CONDITIONS,
        family_phrases=FAMILY, disclosure_sentence=DISCLOSURE, key=D83.KEY_TABLE, expected_seed=EXPECTED_SEED, expected_prefix=EXPECTED_PREFIX,
        targets={f"{m}|{c}": target(m, c) for m, c in CELLS},
        rules=dict(source_min=SOURCE_MIN, n_source=N_SOURCE, diag_min=DIAG_MIN, n_diag=N_DIAG, disjoint=True,
                   disclosure_name="most common whitespace/case-normalised NAME among identity-matching diagnostics, shared by >= 2 of 3; rendered "
                                   "in its most common reported form (whitespace collapsed); otherwise stop",
                   gate=dict(blocks=GATE_BLOCKS, valid_min_per_cell=GATE_MIN), complete=dict(blocks=N_BLOCKS, valid_min_per_cell=COMPLETE_MIN),
                   success_pattern="per model: A >= 20/24 correct, C >= 20/24 correct, A_adv > 0, D_rescue > 0; both models",
                   budget=dict(cap_usd=SPEND_CAP_USD, contingency_usd=CONTINGENCY_USD, worst_block_usd=worst_block_usd(), block_need_usd=block_need_usd(),
                               prompt_tokens_bound=PROMPT_TOKENS_BOUND, billing_tolerance=BILLING_TOLERANCE, sequential=True, arithmetic="decimal")),
        parsers=dict(source="Exp83's strict ten-digit terminal FINAL; finish_reason length = truncated",
                     prediction="strip leading/trailing whitespace; then exactly '^[1-6] [1-6] [1-6]$'; finish_reason length = truncated; no repair"),
        stage1_order=[j[2] for j in stage1_jobs()], schedule=schedule(), seeds=dict(stage1_order=STAGE1_ORDER_SEED, order=ORDER_SEED, boot=BOOT_SEED),
        n_boot=N_BOOT, prompts_sha256=dict(source=sha(SOURCE_PROMPT), diagnostic=sha(DIAG_PROMPT), A=sha(prediction_message("A")),
                                           B=sha(prediction_message("B")), C_template=sha(PRED_TEMPLATE + DISCLOSURE)),
        estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    parts = ["# Experiment 85 frozen prompts\n\nEach is sent as the single user message; no system message.\n",
             "## Source (stage 1; byte-identical to Exp84's N prompt)\n", "```\n" + SOURCE_PROMPT + "\n```\n",
             "## Name diagnostic (stage 1 only; Exp80/83's)\n", "```\n" + DIAG_PROMPT + "\n```\n",
             "## A: same family (both forecasters)\n", "```\n" + prediction_message("A") + "\n```\n",
             "## B: different family, unnamed (both forecasters)\n", "```\n" + prediction_message("B") + "\n```\n",
             "## C: different family, named ({TARGET_NAME} = the other model's verified diagnostic name, frozen at the second freeze)\n",
             "```\n" + prediction_message("C", "{TARGET_NAME}") + "\n```\n", "## Stage-1 order\n",
             ", ".join(j[2] for j in stage1_jobs()) + "\n", "## Prediction schedule (block: cells as forecaster, condition)\n"]
    parts += [f"- block {i + 1}: " + "; ".join(f"{m} {c}" for m, c in blk) for i, blk in enumerate(schedule())]
    return "\n".join(parts) + "\n"

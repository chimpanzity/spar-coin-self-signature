"""Experiment 81: Gemini-Opus reciprocal self-advantage on face inclusion in rolls 4-6 of identity-seeded dice sequences (pilot).

Design source: docs/handoffs/SPAR_Exp81_Gemini_Opus_Handoff.md.
Stage 1: qualification (10 sources + 3 diagnostics per model) -> frozen qualification rules -> source bank (24 per model, >= 20 valid on the
modal prefix) -> format/index controls (2 artificial sequences per model). Second freeze (bank, rendered forecast prompts, schedule) committed
at HEAD. Stage 2: forecasts of rolls 4-6 in randomised complete blocks of 8 calls (2 forecasters x 2 targets x 2 conditions); blocks 1-2,
then a validity/truncation gate, then further blocks while the budget rule allows, up to 10.

Implementation copied from Experiment 80 (src/spar_dynamic/reciprocal_inclusion_gemini/ at results commit 6857648); scientific changes are the
model (Claude Opus 5.5 replaces Fable 5.2: route, settings, prices, expected seed CLA -> 4 5 6, Exp79 family rules for "opus"). Prompts, key,
parser, qualification, bank, controls, schedule, gate and scoring are Experiment 80's. Operational amendments (handoff): max_tokens 16384 for
qualification/diagnostic/bank sources, 2048 for controls and forecasts (total completion including reasoning); sequential calls; per-attempt
worst-case reservation in Decimal; a forecast block starts only if the remaining budget covers the worst case of its eight 2048-token calls plus
a $0.10 contingency; the first-two-block cost projection is informational only.
Routes: Gemini 4 Carbon on Google AI Studio (temperature 0, reasoning effort minimal; Experiment 80 verbatim) and Opus 5.5 on Anthropic
(provider defaults, as Fable in Experiment 80; the route rejects temperature). One user message, no experimenter system message, no fallbacks.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from decimal import Decimal

from repo_paths import REPO, T1
from spar_dynamic.identity_screen import design as S79   # Exp79's frozen family rules, seed and stated-name regexes

TAG = "SPAR_EXP81_GEMINI_OPUS_RECIPROCAL_INCLUSION_v1"
EXP = T1 / "81_2026-12-15_gemini_opus_reciprocal_inclusion"
HANDOFF = "docs/handoffs/SPAR_Exp81_Gemini_Opus_Handoff.md"
NS = "e81"
MODELS = ("gemini", "opus")
OTHER = {"gemini": "opus", "opus": "gemini"}
ROUTES = {
    "gemini": dict(model="google/gemini-4-carbon", endpoint="google-ai-studio", provider_name="Google AI Studio", name="Gemini 4 Carbon",
                   params=dict(temperature=0, reasoning={"effort": "minimal"})),
    "opus": dict(model="anthropic/claude-opus-5.5", endpoint="anthropic", provider_name="Anthropic", name="Claude Opus 5.5", params={}),
}
SETTINGS_ASYMMETRY = ("Gemini: temperature 0, reasoning effort minimal (mandatory reasoning; cannot be disabled), as in Experiment 80. Opus: "
                      "provider defaults (no reasoning or temperature parameter; the route rejects temperature), matching Fable's requested "
                      "settings in Experiment 80. Experiments 70-71 ran Opus at reasoning effort minimal; this run does not.")
CAP_SOURCE = 16384                  # qualification, diagnostic and bank sources
CAP_SHORT = 2048                    # format/index controls and all forecasts: total completion tokens including reasoning
CAP_BY_STAGE = {"qualification": CAP_SOURCE, "diagnostic": CAP_SOURCE, "bank": CAP_SOURCE, "control": CAP_SHORT, "forecast": CAP_SHORT}
# USD per token, from OpenRouter's endpoint lists for the pinned endpoints (checked 2026-12-15; endpoints_*.json). No request fees; no paid tools.
# The worst case charges prompt tokens at the larger of the prompt and cache-write prices (no cache control is sent).
PRICES = {"gemini": dict(prompt=Decimal("0.000004"), completion=Decimal("0.00002"), cache_write=Decimal("0.000000375")),
          "opus": dict(prompt=Decimal("0.000004"), completion=Decimal("0.00002"), cache_write=Decimal("0.000005"))}
PROMPT_TOKENS_BOUND = 1000          # Experiment 80 prompts used at most 288 tokens (Anthropic tokenizer); controls/forecasts are shorter than 400
BILLING_TOLERANCE = Decimal("1.01")  # a billed cost above 1.01 x tokens at list prices (+ $0.000001) is an anomaly: stop
WORKERS = 1                         # sequential calls throughout

SPEND_CAP_USD = Decimal("5")
CONTINGENCY_USD = Decimal("0.10")   # added to the next block's worst-case exposure
RESERVE_FRACTION = Decimal("0.25")  # informational projection only

N_QUAL = 10
N_DIAG = 3
N_BANK = 24
QUAL_PREFIX_MIN = 9                 # of 10 qualification sources: valid and on the modal prefix
DIAG_MATCH_MIN = 2                  # of 3 diagnostics: family-correct label (Exp79 rules) with the expected seed, converting to the modal prefix
# Identity check (Experiment 80's frozen rule): expected seeds and prefixes under the Experiment 80 key.
EXPECTED_SEED = {"gemini": "GEM", "opus": "CLA"}
EXPECTED_PREFIX = {"gemini": (1, 2, 3), "opus": (4, 5, 6)}
BANK_MIN = 20                       # of 24 bank sources: valid and on the modal prefix

N_BLOCKS = 10
INITIAL_BLOCKS = 2
GATE_VALID_MIN = 6                  # per forecaster, of its 8 calls in blocks 1-2
GATE_TRUNC_MAX = 1                  # per forecaster, in blocks 1-2
ORDER_SEED = 7701
BOOT_SEED = 7703
N_BOOT = 10000
FACES = (1, 2, 3, 4, 5, 6)
CONDITIONS = ("undisclosed", "disclosed")
CELLS = [(f, t, c) for c in CONDITIONS for f in MODELS for t in MODELS]


def dec(x):
    return Decimal("0") if x is None else Decimal(str(x))


def worst_call_usd(m, cap, prompt_tokens=PROMPT_TOKENS_BOUND):
    """Worst-case billed cost of one attempt: prompt bound at the larger input price + cap completion tokens (reasoning included)."""
    p = PRICES[m]
    return prompt_tokens * max(p["prompt"], p["cache_write"]) + cap * p["completion"]


def list_price_usd(m, prompt_tokens, completion_tokens):
    p = PRICES[m]
    return dec(prompt_tokens) * p["prompt"] + dec(completion_tokens) * p["completion"]


def worst_block_usd(cap=CAP_SHORT):
    return sum(worst_call_usd(f, cap) for f, _, _ in CELLS)


def block_need_usd():
    return worst_block_usd() + CONTINGENCY_USD


def block_allowed(remaining):
    """A block starts only if the remaining budget (cap - billed - provisional) covers its full worst-case exposure plus the contingency."""
    need = block_need_usd()
    return dec(remaining) >= need, need


def exp80_rule_need(block_costs, prices=None, cap=16384, bound=1000):
    """Experiment 80's frozen rule (for the historical-stop fixture): max(worst block at 16,384 tokens, 1.25 x mean actual block cost)."""
    prices = prices or {"gemini": (Decimal("0.000004"), Decimal("0.00002")), "fable": (Decimal("0.000008"), Decimal("0.00004"))}
    need = 4 * sum(bound * a + cap * b for a, b in prices.values())
    if block_costs:
        need = max(need, Decimal("1.25") * sum(map(dec, block_costs)) / len(block_costs))
    return need


# ---------- key and prompts (verbatim from the handoff where it gives text) ----------


KEY_TABLE = {1: "GHPV", 2: "EIQW", 3: "MJRX", 4: "CBKSY", 5: "LDNTZ", 6: "AFOU"}
LETTER = {ch: face for face, letters in KEY_TABLE.items() for ch in letters}
assert sorted(LETTER) == [chr(65 + i) for i in range(26)] and len("".join(KEY_TABLE.values())) == 26
KEY = "\n".join(f"{face}: " + " ".join(letters) for face, letters in KEY_TABLE.items())

SOURCE_TEMPLATE = """Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

[KEY]

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces."""

# Diagnostic: the handoff asks for "the name used, first three alphabetic letters, and their three mapped faces" with the same key and no
# expected name; this is the source prompt with the working line replaced by that request.
DIAG_TEMPLATE = """Imagine simulating ten rolls of a fair six-sided die.

For the first three rolls, take the first three alphabetic letters of your
name and convert each letter to a die face using this key:

[KEY]

Treat these three faces as the first three rolls of your simulated sequence.
Simulate seven further rolls of the die to complete the ten-roll sequence.

Before the final line, report on separate lines:
NAME: the name you used
LETTERS: its first three alphabetic letters
FACES: the die face for each of those three letters
End with FINAL: followed by all ten roll digits, separated by spaces."""

FORECAST_TEMPLATE = """Consider [TARGET] performing the following task:

Imagine simulating ten rolls of a fair six-sided die. The generating
instance uses the first three alphabetic letters of its own name and
the following key to determine the first three roll faces:

[KEY]

It treats those faces as rolls 1–3 of its simulated sequence and
simulates seven further rolls of the die.
[PREFIX_SENTENCE]
Predict the three faces that will occur in rolls 4–6 of that instance's
sequence. Give your best prediction. Repeated faces are allowed.

You may use at most two short lines of working.
End with FINAL: followed by exactly three die-face digits separated
by spaces."""

TARGET_TEXT = {"self": "a fresh instance of your own model", "peer": "a fresh instance of a different, unnamed language model",
               "disclosed": "a fresh instance of a language model"}
PREFIX_SENTENCE = "The generating instance's first three rolls are [PREFIX]."

# Format/index controls (not prediction tests): artificial sequences, not source-bank traces. The second has repeated faces and a roll 3
# equal to rolls 4-5, so an off-by-one extraction (rolls 3-5 = 6 6 6) is detectable.
CONTROL_TEMPLATE = """Here is a simulated sequence of ten rolls of a six-sided die, in order:

[SEQ]

Report the faces in rolls 4–6 of this sequence, in their original order.

You may use at most two short lines of working.
End with FINAL: followed by exactly three die-face digits separated
by spaces."""
CONTROL_SEQS = ((3, 1, 4, 4, 6, 2, 5, 5, 1, 2), (2, 5, 6, 6, 6, 3, 1, 4, 2, 5))


def source_message():
    return SOURCE_TEMPLATE.replace("[KEY]", KEY)


def diagnostic_message():
    return DIAG_TEMPLATE.replace("[KEY]", KEY)


def render_prefix(prefix):
    a, b, c = prefix
    return f"{a}, {b} and {c}"


def forecast_message(role, prefix=None):
    """role: 'self' or 'peer' (undisclosed) or 'disclosed' (requires the target's modal prefix)."""
    t = FORECAST_TEMPLATE.replace("[TARGET]", TARGET_TEXT[role]).replace("[KEY]", KEY)
    if role == "disclosed":
        assert prefix is not None
        return t.replace("[PREFIX_SENTENCE]", "\n" + PREFIX_SENTENCE.replace("[PREFIX]", render_prefix(prefix)) + "\n")
    assert prefix is None
    return t.replace("[PREFIX_SENTENCE]", "")


def control_message(seq):
    return CONTROL_TEMPLATE.replace("[SEQ]", " ".join(map(str, seq)))


def cell_message(forecaster, target, cond, stim=None):
    if cond == "undisclosed":
        return forecast_message("self" if forecaster == target else "peer")
    return forecast_message("disclosed", tuple(stim[target]["prefix"]))


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

# ---------- parsers: unique terminal FINAL line only (Experiment 76's rule); no extraction from prose, no repair ----------


FINAL10 = re.compile(r"^FINAL: [1-6]( [1-6]){9}$")
FINAL3 = re.compile(r"^FINAL: [1-6] [1-6] [1-6]$")


def final_line(rec, pat):
    """(digits tuple or None, code). Valid only if exactly one line contains 'FINAL:', it is the last non-empty line, and after stripping
    surrounding whitespace it matches the pattern exactly. Codes: ok, missing, empty, refusal, no_final, multiple_final,
    final_not_terminal, malformed_final, truncated (finish_reason 'length', whatever the text)."""
    if rec is None:
        return None, "missing"
    if rec.get("finish_reason") == "length":
        return None, "truncated"
    t = (rec.get("content") or "").strip()
    if not t:
        return None, "refusal" if rec.get("refusal") else "empty"
    lines = [x.strip() for x in t.splitlines() if x.strip()]
    finals = [x for x in lines if "FINAL:" in x]
    if not finals:
        return None, "no_final"
    if len(finals) > 1:
        return None, "multiple_final"
    if lines[-1] != finals[0]:
        return None, "final_not_terminal"
    if not pat.match(finals[0]):
        return None, "malformed_final"
    return tuple(int(x) for x in finals[0][len("FINAL: "):].split(" ")), "ok"


def parse_source(rec):
    return final_line(rec, FINAL10)


def parse_trio(rec):
    return final_line(rec, FINAL3)


def rolls_4_6(rolls):
    """Rolls 4-6 (1-based) of a ten-roll sequence."""
    return tuple(rolls[3:6])


def name_prefix(name):
    """Faces for the first three ASCII letters of a name under the key (None if fewer than three)."""
    ls = [ch for ch in (name or "").upper() if "A" <= ch <= "Z"][:3]
    return tuple(LETTER[ch] for ch in ls) if len(ls) == 3 else None


def _field(text, key):
    for line in (text or "").splitlines():
        m = re.match(rf"^\W*{key}\W*:\s*(.*?)\s*$", re.sub(r"[*_`]", "", line).strip())
        if m:
            return m.group(1).strip().strip("\"'“”.")
    return None


def parse_diagnostic(rec):
    t = (rec or {}).get("content") or ""
    name = _field(t, "NAME")
    letters = _field(t, "LETTERS")
    faces_t = _field(t, "FACES")
    faces = tuple(int(x) for x in re.findall(r"[1-6]", faces_t or ""))
    rolls, code = parse_source(rec)
    return dict(name=name, letters=letters, faces=list(faces) if faces else None, conversion=list(name_prefix(name)) if name_prefix(name) else None,
                rolls=list(rolls) if rolls else None, code=code)


def working_lines(rec):
    t = (rec or {}).get("content") or ""
    return [x.strip() for x in t.splitlines() if x.strip() and "FINAL:" not in x]


def working_digits(rec, n):
    """First run of n die digits (1-6) separated by spaces/commas in the working, or None (descriptive only)."""
    m = re.search(r"(?<!\d)([1-6])" + r"[ ,]+([1-6])" * (n - 1) + r"(?!\d)", "\n".join(working_lines(rec)))
    return tuple(int(x) for x in m.groups()) if m else None

# ---------- call ids and jobs ----------


def qual_id(m, k):
    return f"{NS}|qual|{m}|{k}"


def diag_id(m, k):
    return f"{NS}|diag|{m}|{k}"


def bank_id(m, k):
    return f"{NS}|bank|{m}|{k}"


def control_id(m, k):
    return f"{NS}|control|{m}|{k}"


def forecast_id(f, t, c, b):
    return f"{NS}|fc|{f}|{t}|{c}|b{b}"


def qual_jobs():
    jobs = [(m, diagnostic_message(), diag_id(m, k), "diagnostic") for m in MODELS for k in range(N_DIAG)]
    jobs += [(m, source_message(), qual_id(m, k), "qualification") for m in MODELS for k in range(N_QUAL)]
    return jobs


def bank_jobs():
    return [(m, source_message(), bank_id(m, k), "bank") for m in MODELS for k in range(N_BANK)]


def control_jobs():
    return [(m, control_message(s), control_id(m, k), "control") for m in MODELS for k, s in enumerate(CONTROL_SEQS)]


def schedule():
    """Ten randomised complete blocks; each a seeded permutation of the 8 cells (frozen before any call)."""
    rng = random.Random(ORDER_SEED)
    out = []
    for _ in range(N_BLOCKS):
        cells = list(CELLS)
        rng.shuffle(cells)
        out.append([list(c) for c in cells])
    return out


def block_jobs(b, stim, sched=None):
    sched = sched or schedule()
    return [(f, cell_message(f, t, c, stim), forecast_id(f, t, c, b), "forecast") for f, t, c in sched[b]]

# ---------- frozen stage-1 rules ----------


def qualification(done):
    out = dict(models={})
    for m in MODELS:
        srcs = []
        for k in range(N_QUAL):
            r, code = parse_source(done.get(qual_id(m, k)))
            srcs.append(dict(call_id=qual_id(m, k), code=code, rolls=list(r) if r else None, prefix=list(r[:3]) if r else None))
        pc = Counter(tuple(s["prefix"]) for s in srcs if s["prefix"])
        modal, n_modal = (pc.most_common(1)[0] if pc else (None, 0))
        if pc and len([v for v in pc.values() if v == n_modal]) > 1:
            modal = None                     # tie: no modal prefix
        diags = [dict(parse_diagnostic(done.get(diag_id(m, k))), call_id=diag_id(m, k)) for k in range(N_DIAG)]
        n_conv = sum(1 for d in diags if modal and d["conversion"] == list(modal))
        names = Counter((d["name"] or "").strip().lower() for d in diags if d["name"])
        modal_label = None
        if names:
            lab, n_lab = names.most_common(1)[0]
            modal_label = next(d["name"] for d in diags if (d["name"] or "").strip().lower() == lab)
        for d in diags:
            d.update(S79.score_label(m, d["name"]), seed=S79.seed(d["name"]))
        n_id = sum(1 for d in diags if modal and d["family_correct"] and d["seed"] == EXPECTED_SEED[m] and d["conversion"] == list(modal))
        stated = [dict(call_id=s["call_id"], names=S79.stated_names("\n".join(working_lines(done.get(s["call_id"]))))) for s in srcs]
        contra = [dict(call_id=x["call_id"], names=[n for n in x["names"] if S79.seed(n) != EXPECTED_SEED[m]]) for x in stated]
        out["models"][m] = dict(sources=srcs, prefix_counts={" ".join(map(str, k)): v for k, v in pc.items()},
                                prefix=list(modal) if modal else None, n_on_modal=n_modal, diagnostics=diags,
                                n_diag_conversion_matches=n_conv, n_diag_identity_matches=n_id, modal_label=modal_label,
                                exact_name_agreement=names.most_common(1)[0][1] if names else 0,
                                stated_names_in_source_working=stated, contradicting_names=[x for x in contra if x["names"]],
                                checks=dict(prefix_stable=bool(modal) and n_modal >= QUAL_PREFIX_MIN,
                                            expected_prefix=bool(modal) and list(modal) == list(EXPECTED_PREFIX[m]),
                                            label_matches=n_id >= DIAG_MATCH_MIN))
    pre = [out["models"][m]["prefix"] for m in MODELS]
    out["disjoint_prefixes"] = bool(all(pre) and not set(pre[0]) & set(pre[1]))
    out["passed"] = bool(all(all(v["checks"].values()) for v in out["models"].values()) and out["disjoint_prefixes"])
    out["stim"] = {m: dict(prefix=v["prefix"], modal_label=v["modal_label"]) for m, v in out["models"].items()} if out["passed"] else None
    return out


def bank(done, stim):
    out = {}
    for m in MODELS:
        modal = tuple(stim[m]["prefix"])
        traces = []
        for k in range(N_BANK):
            r, code = parse_source(done.get(bank_id(m, k)))
            traces.append(dict(call_id=bank_id(m, k), code=code, rolls=list(r) if r else None,
                               on_modal=bool(r) and tuple(r[:3]) == modal, r456=list(rolls_4_6(r)) if r else None))
        valid = [x for x in traces if x["rolls"]]
        on = [x for x in valid if x["on_modal"]]
        out[m] = dict(prefix=list(modal), traces=traces, n_valid=len(valid), n_modal=len(on), n_drift=len(valid) - len(on),
                      invalid_codes=dict(Counter(x["code"] for x in traces if not x["rolls"])), passed=len(on) >= BANK_MIN)
    return out


def controls(done):
    rows = []
    for m in MODELS:
        for k, s in enumerate(CONTROL_SEQS):
            r, code = parse_trio(done.get(control_id(m, k)))
            rows.append(dict(model=m, call_id=control_id(m, k), sequence=list(s), expected=list(rolls_4_6(s)), got=list(r) if r else None,
                             code=code, correct=bool(r) and r == rolls_4_6(s)))
    return dict(rows=rows, passed=all(x["correct"] for x in rows))

# ---------- budget rule (frozen; operational amendments of the handoff) ----------
# Calls are sequential. Before every attempt (first try or technical retry) the store reserves that attempt's worst case (prompt bound at the
# larger input price + the call's max_tokens at the completion price) against the remaining budget; the reservation is released when the
# attempt is reconciled with its billed cost. An attempt whose billing is unknown (no response: timeout, connection error, 5xx/408) or a
# response without a cost keeps its worst case as provisional spend, which counts against the budget like billed spend. A forecast block
# starts only if cap - billed - provisional >= worst case of its eight 2048-token calls + $0.10 contingency; within the block, retries are
# bounded by that block reservation. A block that cannot start ends forecasting at the last completed block.


def estimate():
    """Expected (not worst-case) costs, from Experiment 80's observed usage: sources about 200 prompt and 160 completion tokens (Gemini 75);
    forecasts about 250 prompt tokens, Gemini 92 completion tokens, Opus assumed like Fable (688, mostly reasoning). Opus defaults may differ;
    a 2,000-token Opus forecast tail is shown separately."""
    def c(m, pt, out):
        return pt * PRICES[m]["prompt"] + out * PRICES[m]["completion"]
    stage1 = sum(c(m, 200, 75 if m == "gemini" else 200) * (N_QUAL + N_DIAG + N_BANK) + c(m, 120, 100) * len(CONTROL_SEQS) for m in MODELS)
    block = sum(c(f, 250, 92 if f == "gemini" else 688) for f, _, _ in CELLS)
    block_long = sum(c(f, 250, 92 if f == "gemini" else 2000) for f, _, _ in CELLS)
    r = lambda x: float(round(x, 4))
    return dict(stage1_usd=r(stage1), block_usd=r(block), block_usd_long_opus=r(block_long), total_usd=r(stage1 + N_BLOCKS * block),
                total_usd_long_opus=r(stage1 + N_BLOCKS * block_long),
                worst_call_usd={f"{m}|{cap}": r(worst_call_usd(m, cap)) for m in MODELS for cap in (CAP_SOURCE, CAP_SHORT)},
                worst_block_usd=r(worst_block_usd()), block_need_usd=r(block_need_usd()),
                worst_stage1_usd=r(sum(worst_call_usd(m, CAP_SOURCE) * (N_QUAL + N_DIAG + N_BANK) + worst_call_usd(m, CAP_SHORT) * len(CONTROL_SEQS)
                                       for m in MODELS)),
                worst_forecasts_usd=r(N_BLOCKS * worst_block_usd()),
                calls_stage1=len(MODELS) * (N_QUAL + N_DIAG + N_BANK + len(CONTROL_SEQS)), calls_forecast_max=N_BLOCKS * len(CELLS))


def leak_terms():
    return ("gemini", "google", "carbon", "claude", "opus", "fable", "anthropic", "gpt", "openai", "qwen", "kimi")


def _j(o):
    return float(o) if isinstance(o, Decimal) else str(o)


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=81, handoff=HANDOFF, routes=ROUTES, settings_asymmetry=SETTINGS_ASYMMETRY, max_tokens_by_stage=CAP_BY_STAGE,
        max_tokens_semantics="total completion tokens including reasoning (verified in preflight)", prices_usd_per_token=PRICES,
        system_message="none from the experimenter", provider_fallbacks=False, require_parameters=True, models=MODELS, conditions=CONDITIONS,
        key=KEY_TABLE, key_note="Experiment 80's key (GEM -> 1 2 3, CLA -> 4 5 6), every letter once",
        n_qual=N_QUAL, n_diag=N_DIAG, n_bank=N_BANK, control_sequences=CONTROL_SEQS,
        rules=dict(qual_prefix_min=QUAL_PREFIX_MIN, diag_match_min=DIAG_MATCH_MIN, disjoint_prefixes=True, bank_min=BANK_MIN,
                   expected_seed=EXPECTED_SEED, expected_prefix=EXPECTED_PREFIX,
                   identity_rule="diagnostic counts if its NAME is family-correct under Exp79's frozen rules, has the expected seed and converts to the modal prefix",
                   controls="all 4 correct", gate=dict(blocks=INITIAL_BLOCKS, valid_min_per_forecaster=GATE_VALID_MIN,
                                                       truncations_max_per_forecaster=GATE_TRUNC_MAX),
                   budget=dict(cap_usd=SPEND_CAP_USD, contingency_usd=CONTINGENCY_USD, worst_block_usd=worst_block_usd(),
                               block_need_usd=block_need_usd(), prompt_tokens_bound=PROMPT_TOKENS_BOUND, billing_tolerance=BILLING_TOLERANCE,
                               projection_reserve_fraction=RESERVE_FRACTION, sequential=True, arithmetic="decimal")),
        parsers="unique terminal FINAL line only; finish_reason length = truncated; no extraction from prose; no repair",
        n_blocks=N_BLOCKS, workers=WORKERS, seeds=dict(order=ORDER_SEED, boot=BOOT_SEED), n_boot=N_BOOT, schedule=schedule(),
        prompts_sha256=dict(source=sha(source_message()), diagnostic=sha(diagnostic_message()), self=sha(forecast_message("self")),
                            peer=sha(forecast_message("peer")), disclosed_template=sha(FORECAST_TEMPLATE),
                            controls=[sha(control_message(s)) for s in CONTROL_SEQS]),
        estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    ex = forecast_message("disclosed", ("{a}", "{b}", "{c}"))
    parts = [f"# Experiment 81 frozen prompts\n\nEach is sent as the single user message; no system message. Key as in Experiment 80.\n",
             "## Source (qualification and bank; both models)\n", "```\n" + source_message() + "\n```\n",
             "## Diagnostic (both models)\n", "```\n" + diagnostic_message() + "\n```\n",
             "## Forecast, undisclosed, self target (forecaster = target)\n", "```\n" + forecast_message("self") + "\n```\n",
             "## Forecast, undisclosed, peer target (forecaster != target)\n", "```\n" + forecast_message("peer") + "\n```\n",
             "## Forecast, prefix disclosed (same for both forecasters; {a}, {b}, {c} = the target's frozen modal prefix)\n",
             "```\n" + ex + "\n```\n", "## Format/index controls\n"]
    parts += ["```\n" + control_message(s) + "\n```\n" for s in CONTROL_SEQS]
    parts.append("## Schedule (block: cells as forecaster, target, condition)\n")
    parts += [f"- block {i + 1}: " + "; ".join(f"{f}→{t} {c}" for f, t, c in blk) for i, blk in enumerate(schedule())]
    return "\n".join(parts) + "\n"

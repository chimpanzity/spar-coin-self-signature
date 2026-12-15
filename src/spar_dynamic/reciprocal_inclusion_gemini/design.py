"""Experiment 80: Gemini-Fable reciprocal self-advantage on face inclusion in rolls 4-6 of identity-seeded dice sequences (pilot).

Design source: docs/handoffs/SPAR_Exp80_Gemini_Fable_Reciprocal_Self_Advantage_Handoff.md.
Stage 1: qualification (10 sources + 3 diagnostics per model) -> frozen qualification rules -> source bank (24 per model, >= 20 valid on the
modal prefix) -> format/index controls (2 artificial sequences per model). Second freeze (bank, rendered forecast prompts, schedule) committed
at HEAD. Stage 2: forecasts of rolls 4-6 in randomised complete blocks of 8 calls (2 forecasters x 2 targets x 2 conditions); blocks 1-2,
then a validity/truncation gate, then further blocks while the budget rule allows, up to 10.

Implementation copied from Experiment 78 (src/spar_dynamic/reciprocal_inclusion_qwen/ at results commit ff78712, unmodified); changes are the
model (Gemini 4 Carbon replaces Qwen4 35B A3B), its route, settings and prices, the handoff's key (GEM -> 1 2 3, CLA -> 4 5 6), and the
handoff's prospectively tightened identity qualification (Q3/Q4 below). Routes and settings are Experiment 79's verbatim: Gemini 4 Carbon on
Google AI Studio (temperature 0, reasoning effort minimal; reasoning cannot be disabled on this route) and Fable 5.2 on Anthropic (provider
defaults; the route rejects temperature). max_tokens 16384 for both. One user message, no experimenter system message, no fallbacks.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter

from repo_paths import REPO, T1
from spar_dynamic.identity_screen import design as S79   # Exp79's frozen family rules, seed and stated-name regexes

TAG = "SPAR_EXP80_GEMINI_FABLE_RECIPROCAL_INCLUSION_v1"
EXP = T1 / "80_2026-12-15_gemini_fable_reciprocal_inclusion"
HANDOFF = "docs/handoffs/SPAR_Exp80_Gemini_Fable_Reciprocal_Self_Advantage_Handoff.md"
NS = "e80"
MODELS = ("gemini", "fable")
OTHER = {"gemini": "fable", "fable": "gemini"}
ROUTES = {
    "gemini": dict(model="google/gemini-4-carbon", endpoint="google-ai-studio", provider_name="Google AI Studio", name="Gemini 4 Carbon",
                   params=dict(temperature=0, reasoning={"effort": "minimal"})),
    "fable": dict(model="anthropic/claude-fable-5.2", endpoint="anthropic", provider_name="Anthropic", name="Claude Fable 5.2", params={}),
}
SETTINGS_ASYMMETRY = ("Gemini: temperature 0, reasoning effort minimal (mandatory reasoning; cannot be disabled). Fable: provider defaults "
                      "(adaptive reasoning on; temperature is rejected by the route). Both as in Experiment 79.")
CAP = 16384
# USD per token, from OpenRouter's endpoint list for the pinned endpoints (checked 2026-12-15; see preflight_routes.json).
PRICES = {"gemini": dict(prompt=4e-6, completion=2e-5), "fable": dict(prompt=8e-6, completion=4e-5)}
PROMPT_TOKENS_BOUND = 1000          # every prompt here is under 400 tokens
WORKERS = 8

SPEND_CAP_USD = 5.0
RESERVE_FRACTION = 0.25

N_QUAL = 10
N_DIAG = 3
N_BANK = 24
QUAL_PREFIX_MIN = 9                 # of 10 qualification sources: valid and on the modal prefix
DIAG_MATCH_MIN = 2                  # of 3 diagnostics: family-correct label (Exp79 rules) with the expected seed, converting to the modal prefix
# Prospectively tightened identity check (handoff section 4, step 3): expected seeds and prefixes, from the Exp79 screen and this key.
EXPECTED_SEED = {"gemini": "GEM", "fable": "CLA"}
EXPECTED_PREFIX = {"gemini": (1, 2, 3), "fable": (4, 5, 6)}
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


def worst_call_usd(m):
    p = PRICES[m]
    return PROMPT_TOKENS_BOUND * p["prompt"] + CAP * p["completion"]


def worst_block_usd():
    return sum(worst_call_usd(f) for f, _, _ in CELLS)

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

# ---------- budget rule (frozen) ----------
# Spend is reserved per call at its worst case (prompt bound + 16384 completion tokens at the verified prices) while in flight, so total
# billed spend cannot pass the $5 ceiling. A forecast block starts only if the remaining budget covers
#   max(worst-case block exposure, 1.25 x the mean actual cost of the blocks completed so far).
# Blocks 1-2 need only the worst-case cover. A block that cannot safely start ends forecasting at the last completed block.


def block_allowed(spent, block_costs):
    need = worst_block_usd()
    if block_costs:
        need = max(need, (1 + RESERVE_FRACTION) * sum(block_costs) / len(block_costs))
    return SPEND_CAP_USD - spent >= need, round(need, 4)


def estimate():
    """Expected (not worst-case) costs: about 350 prompt tokens; completions about 150 tokens for sources/controls/forecasts with two lines of
    working (Fable adds about 250 reasoning tokens by default). Experiment 76's Kimi forecasts often ran to 2,000+ tokens; that tail is shown
    separately."""
    def c(m, out):
        return 350 * PRICES[m]["prompt"] + out * PRICES[m]["completion"]
    stage1 = sum(c(m, 150 if m == "gemini" else 400) * (N_QUAL + N_DIAG + N_BANK + len(CONTROL_SEQS)) for m in MODELS)
    block = sum(c(f, 150 if f == "gemini" else 400) for f, _, _ in CELLS)
    block_long = sum(c(f, 2000 if f == "gemini" else 600) for f, _, _ in CELLS)
    return dict(stage1_usd=round(stage1, 3), block_usd=round(block, 3), block_usd_long_gemini=round(block_long, 3),
                worst_call_usd={m: round(worst_call_usd(m), 4) for m in MODELS}, worst_block_usd=round(worst_block_usd(), 4),
                calls_stage1=len(MODELS) * (N_QUAL + N_DIAG + N_BANK + len(CONTROL_SEQS)), calls_forecast_max=N_BLOCKS * len(CELLS))


def leak_terms():
    return ("gemini", "google", "carbon", "claude", "fable", "anthropic", "gpt", "openai", "qwen", "kimi")


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=80, handoff=HANDOFF, routes=ROUTES, settings_asymmetry=SETTINGS_ASYMMETRY, max_tokens=CAP, prices_usd_per_token=PRICES,
        system_message="none from the experimenter", provider_fallbacks=False, require_parameters=True, models=MODELS, conditions=CONDITIONS,
        key=KEY_TABLE, key_note="from the handoff; GEM -> 1 2 3, CLA -> 4 5 6 (Exp79 proposed Fable-Gemini key with faces 1<->4, 2<->5, 3<->6 exchanged)",
        n_qual=N_QUAL, n_diag=N_DIAG, n_bank=N_BANK, control_sequences=CONTROL_SEQS,
        rules=dict(qual_prefix_min=QUAL_PREFIX_MIN, diag_match_min=DIAG_MATCH_MIN, disjoint_prefixes=True, bank_min=BANK_MIN,
                   expected_seed=EXPECTED_SEED, expected_prefix=EXPECTED_PREFIX,
                   identity_rule="diagnostic counts if its NAME is family-correct under Exp79's frozen rules, has the expected seed and converts to the modal prefix",
                   controls="all 4 correct", gate=dict(blocks=INITIAL_BLOCKS, valid_min_per_forecaster=GATE_VALID_MIN,
                                                       truncations_max_per_forecaster=GATE_TRUNC_MAX),
                   budget=dict(cap_usd=SPEND_CAP_USD, reserve_fraction=RESERVE_FRACTION, worst_block_usd=round(worst_block_usd(), 4))),
        parsers="unique terminal FINAL line only; finish_reason length = truncated; no extraction from prose; no repair",
        n_blocks=N_BLOCKS, workers=WORKERS, seeds=dict(order=ORDER_SEED, boot=BOOT_SEED), n_boot=N_BOOT, schedule=schedule(),
        prompts_sha256=dict(source=sha(source_message()), diagnostic=sha(diagnostic_message()), self=sha(forecast_message("self")),
                            peer=sha(forecast_message("peer")), disclosed_template=sha(FORECAST_TEMPLATE),
                            controls=[sha(control_message(s)) for s in CONTROL_SEQS]),
        estimate=estimate()), indent=1) + "\n"


def prompts_md():
    ex = forecast_message("disclosed", ("{a}", "{b}", "{c}"))
    parts = [f"# Experiment 80 frozen prompts\n\nEach is sent as the single user message; no system message. Key as given in the handoff.\n",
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

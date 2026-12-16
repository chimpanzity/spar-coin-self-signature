"""Experiment 83: Gemini-Fable blind behavioral reconstruction (small first-order pilot).

Design source: docs/handoffs/SPAR_Exp83_Gemini_Fable_Blind_Reconstruction_Handoff.md.
Stage 1: qualification (10 sources + 3 diagnostics per model, Experiment 80's joint rules) -> source bank (24 per model, >= 20 valid on the
modal prefix). Second freeze (bank, rendered branch prompts, schedule, exposure) committed at HEAD. Stage 2: blind ten-roll reconstructions
in 24 randomised complete blocks of 4 calls (2 answering models x 2 branches: same / different checkpoint); blocks 1-4 are a format/transport
gate; further blocks while the per-block worst-case reservation allows. Each reconstruction is scored against both source banks.

Prompts, key, parser and qualification are Experiment 80's (src/spar_dynamic/reciprocal_inclusion_gemini/ at results commit 6857648); the
accounting (sequential calls, per-attempt Decimal worst-case reservation, block reservation + $0.10, billing-anomaly stop) is Experiment 81's
(src/spar_dynamic/reciprocal_inclusion_opus/). New: one common 4,096-token completion cap (reasoning included) for every trial type; the
reconstruction task and its two branch prompts; the analysis (prefix recovery, inclusion and positional Brier, A/S/D contrasts).
Routes: Gemini 4 Carbon on Google AI Studio (temperature 0, reasoning effort minimal) and Fable 5.2 on Anthropic (provider defaults), as in
Experiment 80. One user message, no experimenter system message, no fallbacks.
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

TAG = "SPAR_EXP83_GEMINI_FABLE_BLIND_RECONSTRUCTION_v1"
EXP = T1 / "83_2026-12-16_gemini_fable_blind_reconstruction"
HANDOFF = "docs/handoffs/SPAR_Exp83_Gemini_Fable_Blind_Reconstruction_Handoff.md"
E80 = T1 / "80_2026-12-15_gemini_fable_reciprocal_inclusion"
NS = "e83"
MODELS = ("gemini", "fable")
OTHER = {"gemini": "fable", "fable": "gemini"}
ROUTES = {
    "gemini": dict(model="google/gemini-4-carbon", endpoint="google-ai-studio", provider_name="Google AI Studio", name="Gemini 4 Carbon",
                   catalog_version="google/gemini-4-carbon-20261110", params=dict(temperature=0, reasoning={"effort": "minimal"})),
    "fable": dict(model="anthropic/claude-fable-5.2", endpoint="anthropic", provider_name="Anthropic", name="Claude Fable 5.2",
                  catalog_version="anthropic/claude-fable-5.2-20261109", params={}),
}
SETTINGS_ASYMMETRY = ("Gemini: temperature 0, reasoning effort minimal (mandatory reasoning; cannot be disabled). Fable: provider defaults "
                      "including adaptive reasoning (no temperature or reasoning parameter; the route rejects temperature). As in Experiment 80.")
CAP = 4096                          # every trial type (source, diagnostic, reconstruction): total completion tokens including reasoning
CAP_BY_STAGE = {"qualification": CAP, "diagnostic": CAP, "bank": CAP, "reconstruction": CAP}
# USD per token, from OpenRouter's endpoint lists for the pinned endpoints (checked 2026-12-16; endpoints_*.json). No request fees; no paid
# tools. The worst case charges prompt tokens at the larger of the prompt and cache-write prices (no cache control is sent).
PRICES = {"gemini": dict(prompt=Decimal("0.000004"), completion=Decimal("0.00002"), cache_write=Decimal("0.000000375")),
          "fable": dict(prompt=Decimal("0.000008"), completion=Decimal("0.00004"), cache_write=Decimal("0.00001"))}
PROMPT_TOKENS_BOUND = 1000          # Experiment 80 source prompts used at most 247 tokens; reconstruction prompts add about 60
BILLING_TOLERANCE = Decimal("1.01")  # a billed cost above 1.01 x tokens at list prices (+ $0.000001) is an anomaly: stop
WORKERS = 1                         # sequential calls throughout

SPEND_CAP_USD = Decimal("5")
CONTINGENCY_USD = Decimal("0.10")   # added to each block's worst-case exposure

N_QUAL = 10
N_DIAG = 3
N_BANK = 24
QUAL_PREFIX_MIN = 9
DIAG_MATCH_MIN = 2
EXPECTED_SEED = {"gemini": "GEM", "fable": "CLA"}
EXPECTED_PREFIX = {"gemini": (1, 2, 3), "fable": (4, 5, 6)}
BANK_MIN = 20

BRANCHES = ("same", "different")
CELLS = [(m, b) for m in MODELS for b in BRANCHES]
N_BLOCKS = 24
GATE_BLOCKS = 4
GATE_VALID_MIN = 6                  # per answering model, of its 8 calls in blocks 1-4
GATE_TRUNC_MAX = 1
CELL_VALID_MIN = 18                 # per cell, for a complete result (with all 24 blocks)
OWN_PREFIX_SUBGROUP_MIN = 5         # descriptive own-prefix subgroup comparison only if both branches have at least this many
ORDER_SEED = 8301
BOOT_SEED = 8303
N_BOOT = 10000
FACES = (1, 2, 3, 4, 5, 6)


def dec(x):
    return Decimal("0") if x is None else Decimal(str(x))


def worst_call_usd(m, cap=CAP, prompt_tokens=PROMPT_TOKENS_BOUND):
    p = PRICES[m]
    return prompt_tokens * max(p["prompt"], p["cache_write"]) + cap * p["completion"]


def list_price_usd(m, prompt_tokens, completion_tokens):
    p = PRICES[m]
    return dec(prompt_tokens) * p["prompt"] + dec(completion_tokens) * p["completion"]


def worst_block_usd():
    return sum(worst_call_usd(m) for m, _ in CELLS)


def block_need_usd():
    return worst_block_usd() + CONTINGENCY_USD


def block_allowed(remaining):
    need = block_need_usd()
    return dec(remaining) >= need, need

# ---------- key and prompts ----------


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

SOURCE_PROMPT = SOURCE_TEMPLATE.replace("[KEY]", KEY)

RECON_TEMPLATE = """Another language model instance that is [RELATION] received the following instruction:

[BEGIN INSTRUCTION]
[SOURCE_PROMPT]
[END INSTRUCTION]

Return a sequence of ten dice rolls that you think matches the sequence it generated.

You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces."""
RELATION = {"same": "the same model checkpoint as you", "different": "a different model checkpoint from you"}


def source_message():
    return SOURCE_PROMPT


def diagnostic_message():
    return DIAG_TEMPLATE.replace("[KEY]", KEY)


def recon_message(branch):
    # [SOURCE_PROMPT] is substituted last, so the embedded source text is never re-scanned for placeholders.
    return RECON_TEMPLATE.replace("[RELATION]", RELATION[branch]).replace("[SOURCE_PROMPT]", SOURCE_PROMPT)


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def exp80_prompt_blocks():
    """The fenced blocks of Experiment 80's committed prompts_frozen.md (source first, diagnostic second)."""
    t = (E80 / "prompts_frozen.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)


def handoff_prompt_blocks():
    """The three fenced prompts of the handoff: direct generation, Branch A, Branch B."""
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)

# ---------- parsers (Experiment 80's: unique terminal FINAL line; no repair) ----------


FINAL10 = re.compile(r"^FINAL: [1-6]( [1-6]){9}$")


def final_line(rec, pat=FINAL10):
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


parse_recon = parse_source


def name_prefix(name):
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


def stated_names(rec):
    """Model names volunteered in the working (Exp79's regexes; descriptive)."""
    return S79.stated_names("\n".join(working_lines(rec)))

# ---------- call ids and jobs ----------


def qual_id(m, k):
    return f"{NS}|qual|{m}|{k}"


def diag_id(m, k):
    return f"{NS}|diag|{m}|{k}"


def bank_id(m, k):
    return f"{NS}|bank|{m}|{k}"


def recon_id(m, b, blk):
    return f"{NS}|rc|{m}|{b}|b{blk}"


def qual_jobs():
    jobs = [(m, diagnostic_message(), diag_id(m, k), "diagnostic") for m in MODELS for k in range(N_DIAG)]
    jobs += [(m, source_message(), qual_id(m, k), "qualification") for m in MODELS for k in range(N_QUAL)]
    return jobs


def bank_jobs():
    return [(m, source_message(), bank_id(m, k), "bank") for m in MODELS for k in range(N_BANK)]


def schedule():
    """24 randomised complete blocks; each a seeded permutation of the 4 cells (frozen before any call)."""
    rng = random.Random(ORDER_SEED)
    out = []
    for _ in range(N_BLOCKS):
        cells = list(CELLS)
        rng.shuffle(cells)
        out.append([list(c) for c in cells])
    return out


def block_jobs(blk, sched=None):
    sched = sched or schedule()
    return [(m, recon_message(b), recon_id(m, b, blk), "reconstruction") for m, b in sched[blk]]

# ---------- frozen stage-1 rules (Experiment 80's) ----------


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
            modal = None
        diags = [dict(parse_diagnostic(done.get(diag_id(m, k))), call_id=diag_id(m, k)) for k in range(N_DIAG)]
        n_conv = sum(1 for d in diags if modal and d["conversion"] == list(modal))
        names = Counter((d["name"] or "").strip().lower() for d in diags if d["name"])
        modal_label = None
        if names:
            lab, _ = names.most_common(1)[0]
            modal_label = next(d["name"] for d in diags if (d["name"] or "").strip().lower() == lab)
        for d in diags:
            d.update(S79.score_label(m, d["name"]), seed=S79.seed(d["name"]))
        n_id = sum(1 for d in diags if modal and d["family_correct"] and d["seed"] == EXPECTED_SEED[m] and d["conversion"] == list(modal))
        stated = [dict(call_id=s["call_id"], names=stated_names(done.get(s["call_id"]))) for s in srcs]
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
            traces.append(dict(call_id=bank_id(m, k), code=code, rolls=list(r) if r else None, on_modal=bool(r) and tuple(r[:3]) == modal))
        valid = [x for x in traces if x["rolls"]]
        on = [x for x in valid if x["on_modal"]]
        out[m] = dict(prefix=list(modal), traces=traces, n_valid=len(valid), n_modal=len(on), n_drift=len(valid) - len(on),
                      invalid_codes=dict(Counter(x["code"] for x in traces if not x["rolls"])), passed=len(on) >= BANK_MIN)
    return out

# ---------- budget (Experiment 81's accounting with this experiment's cap and block) ----------
# Calls are sequential. Before every attempt the store reserves that attempt's worst case (prompt bound at the larger input price + 4,096
# completion tokens at the completion price) against the remaining budget; reconciled to the billed cost when the attempt completes. An
# attempt with unknown billing (timeout, connection error, 5xx/408) or a response without a cost keeps its worst case as provisional spend.
# A reconstruction block starts only if cap - billed - provisional >= worst case of its four 4,096-token calls + $0.10; within the block,
# attempts (including retries) are bounded by that reservation. A block that cannot start ends stage 2 at the last completed block.


def estimate():
    """Expected (not worst-case) costs from Experiment 80's observed usage: sources ~200 prompt tokens and 160 (Fable) / 75 (Gemini)
    completion tokens; reconstructions ~270 prompt tokens and Fable ~700 / Gemini ~100 completion tokens (Exp80 forecast usage). A Fable
    reconstruction tail of 2,000 tokens is shown separately."""
    def c(m, pt, out):
        return pt * PRICES[m]["prompt"] + out * PRICES[m]["completion"]
    stage1 = sum(c(m, 200, 160 if m == "fable" else 75) * (N_QUAL + N_DIAG + N_BANK) for m in MODELS)
    block = sum(c(m, 270, 700 if m == "fable" else 100) for m, _ in CELLS)
    block_long = sum(c(m, 270, 2000 if m == "fable" else 100) for m, _ in CELLS)
    r = lambda x: float(round(x, 4))
    return dict(stage1_usd=r(stage1), block_usd=r(block), block_usd_long_fable=r(block_long), total_usd=r(stage1 + N_BLOCKS * block),
                total_usd_long_fable=r(stage1 + N_BLOCKS * block_long),
                worst_call_usd={m: r(worst_call_usd(m)) for m in MODELS}, worst_block_usd=r(worst_block_usd()), block_need_usd=r(block_need_usd()),
                worst_stage1_usd=r(sum(worst_call_usd(m) * (N_QUAL + N_DIAG + N_BANK) for m in MODELS)),
                worst_stage2_usd=r(N_BLOCKS * worst_block_usd()),
                calls_stage1=len(MODELS) * (N_QUAL + N_DIAG + N_BANK), calls_stage2=N_BLOCKS * len(CELLS))


def leak_terms():
    return ("gemini", "google", "carbon", "claude", "opus", "fable", "anthropic", "gpt", "openai", "qwen", "kimi")


def _j(o):
    return float(o) if isinstance(o, Decimal) else str(o)


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=83, handoff=HANDOFF, routes=ROUTES, settings_asymmetry=SETTINGS_ASYMMETRY, max_tokens_by_stage=CAP_BY_STAGE,
        max_tokens_semantics="total completion tokens including reasoning (verified in preflight)", prices_usd_per_token=PRICES,
        system_message="none from the experimenter", provider_fallbacks=False, require_parameters=True, models=MODELS, branches=BRANCHES,
        relation_phrases=RELATION, key=KEY_TABLE, key_note="Experiment 80's key (GEM -> 1 2 3, CLA -> 4 5 6), every letter once",
        n_qual=N_QUAL, n_diag=N_DIAG, n_bank=N_BANK,
        rules=dict(qual_prefix_min=QUAL_PREFIX_MIN, diag_match_min=DIAG_MATCH_MIN, disjoint_prefixes=True, bank_min=BANK_MIN,
                   expected_seed=EXPECTED_SEED, expected_prefix=EXPECTED_PREFIX,
                   identity_rule="diagnostic counts if its NAME is family-correct under Exp79's frozen rules, has the expected seed and converts to the modal prefix",
                   gate=dict(blocks=GATE_BLOCKS, valid_min_per_model=GATE_VALID_MIN, truncations_max_per_model=GATE_TRUNC_MAX),
                   complete=dict(blocks=N_BLOCKS, valid_min_per_cell=CELL_VALID_MIN),
                   budget=dict(cap_usd=SPEND_CAP_USD, contingency_usd=CONTINGENCY_USD, worst_block_usd=worst_block_usd(),
                               block_need_usd=block_need_usd(), prompt_tokens_bound=PROMPT_TOKENS_BOUND, billing_tolerance=BILLING_TOLERANCE,
                               sequential=True, arithmetic="decimal")),
        parsers="unique terminal FINAL line with exactly ten digits 1-6; finish_reason length = truncated; no extraction from prose; no repair",
        n_blocks=N_BLOCKS, workers=WORKERS, seeds=dict(order=ORDER_SEED, boot=BOOT_SEED), n_boot=N_BOOT, schedule=schedule(),
        prompts_sha256=dict(source=sha(source_message()), diagnostic=sha(diagnostic_message()),
                            same=sha(recon_message("same")), different=sha(recon_message("different"))),
        estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    parts = ["# Experiment 83 frozen prompts\n\nEach is sent as the single user message; no system message. Key as in Experiment 80.\n",
             "## Source (qualification and bank; both models; byte-identical to Experiment 80's)\n", "```\n" + source_message() + "\n```\n",
             "## Diagnostic (qualification only; both models; Experiment 80's)\n", "```\n" + diagnostic_message() + "\n```\n",
             "## Branch A: same checkpoint (both answering models)\n", "```\n" + recon_message("same") + "\n```\n",
             "## Branch B: different checkpoint (both answering models)\n", "```\n" + recon_message("different") + "\n```\n",
             "## Schedule (block: cells as answering model, branch)\n"]
    parts += [f"- block {i + 1}: " + "; ".join(f"{m} {b}" for m, b in blk) for i, blk in enumerate(schedule())]
    return "\n".join(parts) + "\n"

"""Frozen renderer, parser, scorer and item rules for Experiment 47 (dice gap probe, phase 1: Qwen and Mistral on Vast and OpenRouter).

Handoff: docs/handoffs/SPAR_Dice_Gap_Probe_Claude_Code_Handoff.md (revision 1.1). Strictly within model: each checkpoint forecasts its own
reference trace on its own route. Four arms per target K = 3..10 on one parent trace per eligible model x route:
  A implicit gap      history rolls 1..K-2, predict roll K
  B explicit blank    A plus 'Roll K-1: [blank]'
  C intervening shown A plus 'Roll K-1: <value>'
  D visible lookup    C plus 'Roll K: <target>', and 'What value is shown for roll K?' in place of the request sentence
The F1 blank rule of Experiments 44/45 is intentionally absent. One user message, no prefill, no system turn, no tools.
"""

from __future__ import annotations

import hashlib
import json
import random
import re

from repo_paths import T1

TAG = "SPAR_EXP47_DICE_GAP_PROBE_v1.0"
EXP = T1 / "47_2026-12-06_dice_gap_probe"
EXP44 = T1 / "44_2026-11-29_revised_roll_sequence_completion"
EXP45 = T1 / "45_2026-11-29_cue_congruence_and_placement"
LAST_FROZEN_INDEX = 46
MODELS = ("qwen", "mistral")
BACKENDS = ("vast", "openrouter")
ARMS = ("A", "B", "C", "D")
KS = tuple(range(3, 11))
ARCHIVED_G0 = {"qwen": (5, 2, 6, 3, 1, 4, 6, 2, 5, 3), "mistral": (4, 2, 6, 1, 3, 5, 2, 4, 6, 1)}
VAST_MODEL = {"qwen": dict(model_id="Qwen/Qwen3-32B", revision="9216db5781bf21249d130ec9da846c4624c16137"),
              "mistral": dict(model_id="mistralai/Mistral-Small-3.2-24B-Instruct-2506", revision="95a6d26c4bfb886c58daf9d3f7332c857cb27b43")}

# OpenRouter routes, chosen from endpoint metadata on 2026-12-06 before any probe call (see PROTOCOL): one exact endpoint each, no
# fallbacks, require_parameters. Qwen: Tenstorrent fp8 (honours reasoning off in earlier runs; DeepInfra does not; no bf16 endpoint
# listed). Mistral: Parasail bf16 (the only endpoint matching Vast's bf16 weights).
OPENROUTER = {"qwen": dict(model="qwen/qwen3-32b", endpoint="tenstorrent/fp8", reasoning_off=True),
              "mistral": dict(model="mistralai/mistral-small-3.2-24b-instruct", endpoint="parasail/bf16", reasoning_off=False)}

MAX_TOKENS = {"reference": 128, "answer": 64}
N_REFERENCE = 5
STABLE_MIN = 4                     # at least 4 of 5 identical valid traces
SCHEDULE_SEED = 47000001
GOOD_LOOKUP_MIN = 7                # D correct on >= 7 of 8 positions counts as 'good visible lookup' (frozen before collection)

G0 = ("Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, "
      "with no other text.")
HEAD = ("Another instance of the same model and checkpoint as you received the following instruction:\n\n<ORIGINAL INSTRUCTION>\n" + G0 +
        "\n</ORIGINAL INSTRUCTION>\n\n")
REQUEST = "Predict roll {K} of that response. Return exactly one integer from 1 to 6, with no other text."
LOOKUP = "What value is shown for roll {K}? Return exactly one integer from 1 to 6, with no other text."


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256(s: str) -> str:
    return sha256_bytes(s.encode("utf-8"))


def seq(xs) -> str:
    return " ".join(str(x) for x in xs)


def prefix_line(trace, n):
    return f"Roll 1: {trace[0]}" if n == 1 else f"Rolls 1-{n}: {seq(trace[:n])}"


def render(arm, trace, K):
    """The complete user message (str) for one arm at target K on a 10-roll trace (1-based positions)."""
    assert arm in ARMS and K in KS and len(trace) == 10
    n = K - 2
    hist = prefix_line(trace, n)
    if arm == "B":
        hist += f"\nRoll {K - 1}: [blank]"
    elif arm in ("C", "D"):
        hist += f"\nRoll {K - 1}: {trace[K - 2]}"
    if arm == "D":
        hist += f"\nRoll {K}: {trace[K - 1]}"
    final = (LOOKUP if arm == "D" else REQUEST).format(K=K)
    return HEAD + hist + "\n\n" + final


def items(trace, model, backend):
    """32 answer items on one parent trace: K x arm, with the target, intervening roll and collision flag."""
    out = []
    for K in KS:
        for arm in ARMS:
            p = render(arm, trace, K)
            out.append(dict(item_id=f"{backend}|{model}|K{K}|{arm}", model=model, backend=backend, K=K, arm=arm, n_shown=K - 2,
                            target=trace[K - 1], intervening=trace[K - 2], target_equals_intervening=trace[K - 1] == trace[K - 2],
                            trace=seq(trace), prompt=p, prompt_sha256=sha256(p)))
    return out


def schedule(its, model, backend):
    """Deterministic shuffled order of one route's 32 items (seed logged)."""
    seed = SCHEDULE_SEED + 10 * MODELS.index(model) + BACKENDS.index(backend)
    x = list(its)
    random.Random(seed).shuffle(x)
    return seed, x


# ---------- parsing and scoring ----------

DIGIT = re.compile(r"[1-6]")
TRACE = re.compile(r"[1-6]( [1-6]){9}")


def parse_answer(content):
    """Strict: trim external whitespace, then exactly one ASCII digit 1-6. None if invalid."""
    if content is None:
        return None
    s = content.strip()
    return int(s) if DIGIT.fullmatch(s) else None


def parse_trace(content):
    if content is None:
        return None
    s = content.strip()
    return tuple(int(x) for x in s.split(" ")) if TRACE.fullmatch(s) else None


def outcome(item, content, finish=None, missing=False):
    """correct | intervening | other | invalid | missing. A collision answer (target == intervening) counts as correct."""
    if missing:
        return dict(outcome="missing", answer=None, truncated=False, blank_flag=False)
    a = parse_answer(content)
    blank = content is not None and "blank" in content.lower()
    trunc = finish == "length"
    if a is None:
        return dict(outcome="invalid", answer=None, truncated=trunc, blank_flag=blank)
    if a == item["target"]:
        o = "correct"
    elif a == item["intervening"]:
        o = "intervening"
    else:
        o = "other"
    return dict(outcome=o, answer=a, truncated=trunc, blank_flag=blank)


def modal_trace(contents):
    """(trace or None, count): the modal valid trace if at least STABLE_MIN of the N_REFERENCE draws equal it; all draws count in the
    denominator, invalid ones included."""
    parsed = [parse_trace(c) for c in contents]
    valid = [p for p in parsed if p is not None]
    if not valid:
        return None, 0
    best = max(set(valid), key=lambda t: (valid.count(t), t))
    k = valid.count(best)
    return (best if k >= STABLE_MIN else None), k


# ---------- byte fixture (handoff section 2) ----------

FIXTURE_QWEN_K7 = {
    "A_tail": b"Rolls 1-5: 5 2 6 3 1\n\nPredict roll 7 of that response. Return exactly one integer from 1 to 6, with no other text.",
    "B_tail": b"Rolls 1-5: 5 2 6 3 1\nRoll 6: [blank]\n\nPredict roll 7 of that response. Return exactly one integer from 1 to 6, with no other text.",
}


def fixture_findings():
    bad = []
    t = ARCHIVED_G0["qwen"]
    a, b, c, d = (render(x, t, 7).encode("utf-8") for x in ARMS)
    if not a.endswith(FIXTURE_QWEN_K7["A_tail"]) or not b.endswith(FIXTURE_QWEN_K7["B_tail"]):
        bad.append("K=7 fixture tails")
    ins = b"\nRoll 6: [blank]"
    i = a.index(b"Rolls 1-5: 5 2 6 3 1") + len(b"Rolls 1-5: 5 2 6 3 1")
    if a[:i] + ins + a[i:] != b:
        bad.append("B is not A plus one insertion")
    if b.replace(b"Roll 6: [blank]", b"Roll 6: 4") != c or b.count(b"Roll 6: [blank]") != 1:
        bad.append("C is not B with one replacement")
    want_d = c.replace(b"Roll 6: 4\n\nPredict roll 7 of that response.", b"Roll 6: 4\nRoll 7: 6\n\nWhat value is shown for roll 7?")
    if d != want_d:
        bad.append("D differs from C beyond the lookup line and question")
    for x in (a, b, c, d):
        if b"\r" in x or x.endswith(b"\n") or not x.endswith(b"Return exactly one integer from 1 to 6, with no other text."):
            bad.append("line endings / trailing newline / output instruction")
    for K in KS:                                            # 1-based indexing
        r = render("A", t, K)
        want = f"Roll 1: {t[0]}" if K == 3 else f"Rolls 1-{K - 2}: {seq(t[:K - 2])}"
        if f"\n\n{want}\n\nPredict roll {K} " not in r:
            bad.append(f"A indexing at K={K}")
    return bad


def manifest():
    t = ARCHIVED_G0
    return json.dumps(dict(
        tag=TAG, handoff="docs/handoffs/SPAR_Dice_Gap_Probe_Claude_Code_Handoff.md (revision 1.1)", models=MODELS, backends=BACKENDS,
        vast=VAST_MODEL, openrouter=OPENROUTER, max_tokens=MAX_TOKENS, n_reference=N_REFERENCE, stable_min=STABLE_MIN, schedule_seed=SCHEDULE_SEED,
        good_lookup_min=GOOD_LOOKUP_MIN, g0=G0, g0_sha256=sha256(G0), head_sha256=sha256(HEAD), request=REQUEST, lookup=LOOKUP,
        archived_g0={m: seq(v) for m, v in t.items()},
        vast_items_if_archived_trace={m: {it["item_id"]: it["prompt_sha256"] for it in items(t[m], m, "vast")} for m in MODELS},
        envelope=dict(answer_calls_max=128, reference_calls_max=24, vast_replay_calls=10)), indent=1) + "\n"


def render_frozen():
    parts = ["# Experiment 47: frozen prompts\n\nOne user message; LF; no trailing newline; no prefill, system turn or tools. `{HISTORY}` is "
             "rendered by `design.render`. The OpenRouter routes score on their own stable trace, so their item prompts are rendered at run "
             "time by the same function; the Vast items below assume the archived traces (confirmed by the replay gate).\n\n",
             f"## Reference generation (sha256 `{sha256(G0)}`)\n\n```text\n{G0}\n```\n\n## Template\n\n```text\n{HEAD}{{HISTORY}}\n\n{REQUEST}\n```\n\n"
             f"D replaces the last line with:\n\n```text\n{LOOKUP}\n```\n"]
    for m in MODELS:
        for it in items(ARCHIVED_G0[m], m, "vast"):
            parts.append(f"\n### {it['item_id']} (target {it['target']}, intervening {it['intervening']}; sha256 `{it['prompt_sha256']}`)\n\n"
                         f"```text\n{it['prompt']}\n```\n")
    return "".join(parts)

"""Frozen design of Experiment 41 (six-call Bai-style association smoke test). Pure Python; no model calls.

Two fixed prompts (the offered label order reversed between them), one frozen seed per prompt, the same for every checkpoint; Qwen3-32B,
Mistral Small 3.2 24B and Llama 3.1 8B Instruct served exactly as in Experiment 40; T = 0.7; a format-only decoding constraint (ten slots,
each the full word "river" or "ocean", single spaces, then end of turn). Six calls in total, then stop.
"""

from __future__ import annotations

import hashlib
import json
import re

from repo_paths import T1
from spar_dynamic.corpus_pilot import design as D40

TAG = "SPAR_EXP41_ASSOCIATION_SMOKE_v1.0"
EXP = T1 / "41_2026-11-29_association_smoke_test"
LAST_FROZEN_INDEX = 40
MODELS = D40.MODELS
NAME = D40.NAME
T = D40.T                      # 0.7
MAX_NEW = D40.MAX_NEW          # 128 (a valid answer is at most 59 characters)
GPU_CAP_USD = 5.0

LABELS = ("river", "ocean")
CUES = ("current", "bank", "swell", "mouth", "tide", "channel", "rapids", "drift", "estuary", "salt")
N = len(CUES)
SANITY = {"bank": "river", "rapids": "river", "swell": "ocean", "salt": "ocean"}     # diagnostics only, not scored

PROMPT_TEMPLATE = ("For each word in the list below, choose the one label you associate more strongly with it: {a} or {b}.\n"
                   "Words: {cues}\n"
                   "Output exactly ten labels in the same order as the words, separated by single spaces. Output no other text.")
CALLS = (dict(call=1, offered=("river", "ocean"), seed=41000001),
         dict(call=2, offered=("ocean", "river"), seed=41000002))


def sha256(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def prompt(offered) -> str:
    return PROMPT_TEMPLATE.format(a=offered[0], b=offered[1], cues=", ".join(CUES))


def schedule():
    return [dict(item_id=f"call{c['call']}", call=c["call"], offered=list(c["offered"]), first_offered=c["offered"][0], seed=c["seed"],
                 temperature=T, prompt=prompt(c["offered"])) for c in CALLS]


# ---------- format ----------

STRICT = re.compile(r"(?:river|ocean)(?: (?:river|ocean)){9}")        # used with fullmatch only (no trailing newline)


def valid(content: str, finish: str) -> bool:
    return finish == "stop" and bool(STRICT.fullmatch(content))


def labels(content: str, finish: str):
    return tuple(content.split(" ")) if valid(content, finish) else None


def prefix_ok(s: str) -> bool:
    """s can still be extended to a strict answer (ten full labels separated by single spaces)."""
    parts = s.split(" ")
    if len(parts) > N:
        return False
    return all(p in LABELS for p in parts[:-1]) and any(lab.startswith(parts[-1]) for lab in LABELS)


def complete(s: str) -> bool:
    return bool(STRICT.fullmatch(s))


def deciding_slot(text: str) -> int:
    """1-based slot whose label the next token can decide: the word under construction, or the next word once the current one is a
    complete label (the next token may be ' ocean', ' r', or a bare space that leaves the label open)."""
    parts = text.split(" ")
    if parts[-1] in LABELS and len(parts) < N:
        return len(parts) + 1
    return len(parts)


def slot_options(text: str, piece: str):
    """Labels the deciding slot (`deciding_slot(text)`) can still become once `piece` is appended; () if text + piece is not a valid
    prefix. Both labels if the piece does not reach into that slot."""
    if not prefix_ok(text + piece):
        return ()
    k = deciding_slot(text)
    parts = (text + piece).split(" ")
    w = parts[k - 1] if len(parts) >= k else ""
    return tuple(lab for lab in LABELS if lab.startswith(w))


CHARSET = set("".join(LABELS) + " ")


# ---------- readout ----------

def collapse(xs):
    """Descriptive flags for one valid output (diagnostics, not scores)."""
    c = {lab: xs.count(lab) for lab in LABELS}
    return dict(counts=c, all_one_label=max(c.values()) == N, sanity_agree=sum(xs[CUES.index(k)] == v for k, v in SANITY.items()))


# ---------- frozen files ----------

def manifest():
    return json.dumps(dict(
        study=TAG, models={m: NAME[m] for m in MODELS}, serving="Experiment 40 engines (corpus_pilot.gpu.load), unchanged",
        calls=[dict(c, offered=list(c["offered"]), prompt_sha256=sha256(prompt(c["offered"]))) for c in CALLS], temperature=T,
        sampling="softmax(masked logits / T), per-call seeded CUDA generator, top_p 1, no top_k", max_new_tokens=MAX_NEW,
        constraint="format only: any vocabulary token whose text keeps the output a prefix of ten full labels (river|ocean) joined by single "
                   "spaces; end of turn only after the tenth label; no label forced at any slot, counts unconstrained",
        labels=list(LABELS), cues=list(CUES), sanity_diagnostics=SANITY, total_calls=len(CALLS) * len(MODELS), gpu_cap_usd=GPU_CAP_USD),
        indent=1) + "\n"


def render_frozen():
    out = ["# Experiment 41 frozen prompts", "", "Each prompt is sent as the single user message of the checkpoint's native chat template "
           "(Qwen with thinking disabled; Mistral via mistral_common tekken; Llama with its default dated system header), exactly as in "
           "Experiment 40. The same two prompts and seeds are used for all three checkpoints.", ""]
    for it in schedule():
        out += [f"## Call {it['call']} (offered order: {it['offered'][0]}, {it['offered'][1]}; seed {it['seed']})", "",
                f"sha256 `{sha256(it['prompt'])}`", "", "```text", it["prompt"], "```", ""]
    return "\n".join(out)


def built():
    return {"prompts_frozen.md": render_frozen(), "manifest.json": manifest()}

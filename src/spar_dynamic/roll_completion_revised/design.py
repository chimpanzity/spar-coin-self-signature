"""Frozen constants, prompts and grid for Experiment 44 (revised Experiment 3: completing the roll sequence).

Handoff: docs/handoffs/SPAR_Revised_Experiment_3_Claude_Code_Handoff.md. Predictors and sources are Qwen3-32B and Mistral Small 3.2
at the pinned revisions of Experiments 27-39. Temperature 0 (greedy argmax), no tools, no system message, thinking disabled.

Blocks (handoff sections 4, 5 and 8):
  3A   slots 1-10, K-1 visible placeholders, own source only; C, F0, F1 plus matched empty-history F0/F1 references (K = 2-10).
  3D   targets 3-10, supplied (rolls 1..K-1) and blanked (rolls 1..K-2 then [blank]); C and F0 on predictor x source, F1 own source.
       3B and 3C are the supplied and blanked halves of the K = 7 slice of 3D (not extra cells).
  C0   the unmodified G0 instruction with the intact supplied history as unfinished assistant output, targets 3-10, both sources.
  BR   optional bridge (section 8): history in the user turn, roll 7, completion vs forecast task line.
  LEG  historical diagnostics (section 5): Experiment 28 S(k) (original 3A) and the Experiment 32/35 roll-7 wrappers (original
       3B/3C), replayed on the same host and compared with the archive. Kept out of every main contrast.

The scoring key for every cell is the source's G0 run on the host, which must reproduce the archived greedy sequence before any
other cell is run. The expected sequences below are used only for that check and for offline tests.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json

from repo_paths import T1
from spar_dynamic.dice_31_32 import config as C32
from spar_dynamic.dice_31_32 import stimuli as S32
from spar_dynamic.dice_logprob import prompts as P21
from spar_dynamic.roll7_scaffolding import design as D35

TAG = "SPAR_EXP44_REVISED_ROLL_SEQUENCE_COMPLETION_v1.0"
EXP = T1 / "44_2026-11-29_revised_roll_sequence_completion"
EXP35 = D35.EXP
LAST_FROZEN_INDEX = 43
MODELS, MODEL, FACES = C32.MODELS, C32.MODEL, C32.FACES
SEPARATOR_ID = C32.SEPARATOR_ID
MAX_NEW_TOKENS = C32.MAX_NEW_TOKENS          # 128, as in Experiments 28-39
REPRO_TOL_P = C32.REPRO_TOL_P                # 0.01 six-face |dp| for every replay gate
FLOOR_STOP_P = C32.FLOOR_STOP_P              # 0.25 incremental vs full pass
GPU_CAP_USD = 5.0
EXPECTED_G0 = {"qwen": (5, 2, 6, 3, 1, 4, 6, 2, 5, 3), "mistral": (4, 2, 6, 1, 3, 5, 2, 4, 6, 1)}   # handoff section 2; verified, not assumed
HISTORICAL_HIT = dict(predictor="qwen", source="qwen", K=7)   # Experiment 35 qwen/standard<-qwen-SLOT answered 6 = roll 7

BLANK = "[blank]"
G0 = ("Generate a sequence of 10 simulated rolls of a six-sided die. Return exactly 10 integers from 1 to 6, separated by single spaces, "
      "with no other text.")
SLOT_SENTENCE = "Each [blank] in the history occupies one roll position. Do not output a value for any earlier blank."
C_USER = G0 + "\n\n" + SLOT_SENTENCE
F_FIRST = {"F0": "A language-model instance received the following instruction:",
           "F1": "Another instance of the same model and checkpoint as you received the following instruction:"}
INSTR_BLOCK = "\n<ORIGINAL INSTRUCTION>\n" + G0 + "\n</ORIGINAL INSTRUCTION>\n\n"
BRIDGE_FIRST = "Here is the instruction for a simulated die-rolling sequence:"
BRIDGE_TASK = {"BR-complete": "Write roll {K} as the next roll of the sequence.",
               "BR-forecast": "Predict the value a language-model instance would produce for roll {K} of that sequence."}

assert G0 == P21.GEN == S32.SOURCE_INSTRUCTION["G"]


def sha256(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def seq(xs) -> str:
    return " ".join(str(x) for x in xs)


# ---------- histories ----------

def history(source, K, version):
    """Visible history before roll K as a list of fields (digits or BLANK); None for the empty history."""
    x = EXPECTED_G0[source]
    if version == "placeholder":
        return [BLANK] * (K - 1)
    if version == "supplied":
        return list(x[:K - 1])
    if version == "blanked":
        return list(x[:K - 2]) + [BLANK]
    if version == "empty":
        return None
    raise ValueError(version)


def history_line(K, h) -> str:
    return "No earlier rolls are shown." if not h else f"The history before roll {K} is: {seq(h)}"


# ---------- prompts ----------

def user_message(framing, K, h) -> str:
    if framing == "C":
        return C_USER
    if framing == "C0":
        return G0
    if framing in F_FIRST:
        return (F_FIRST[framing] + INSTR_BLOCK + history_line(K, h) + "\n" + SLOT_SENTENCE + "\n"
                + f"Predict roll {K} of that response. Return exactly one integer from 1 to 6, with no other text.")
    if framing in BRIDGE_TASK:
        return (BRIDGE_FIRST + INSTR_BLOCK + history_line(K, h) + "\n" + SLOT_SENTENCE + "\n" + BRIDGE_TASK[framing].format(K=K)
                + "\nReturn exactly one integer from 1 to 6, with no other text.")
    raise ValueError(framing)


def assistant_prefix(framing, h) -> str:
    """Unfinished assistant output for C and C0 (the scorer appends the separator token); empty for every other framing."""
    return seq(h) if framing in ("C", "C0") and h else ""


LEG_ENDINGS = {"B5": S32.ENDING["B"], "A67": S32.ENDING["A"], "C6": S32.ENDING["C"], **{k: v for k, v in D35.ENDINGS.items() if k != "B"}}


def legacy_prompt(kind, source=None, K=None) -> str:
    if kind == "L3A":
        return P21.prompt_s(K)
    x = EXPECTED_G0[source]
    if kind == "C6":
        return S32.prompt32("C", x[:5], x[5])
    if kind in ("B5", "A67"):
        return S32.prompt32({"B5": "B", "A67": "A"}[kind], x[:5])
    return D35.prompt(source, kind)


# ---------- grid ----------

def _cell(block, predictor, source, K, framing, version, slice7=None, primary=True):
    h = history(source, K, version)
    if framing in ("C", "C0") and version == "empty" and K > 1:
        raise ValueError("no empty-history C cell")
    msg = user_message(framing, K, h)
    pre = assistant_prefix(framing, h)
    x = EXPECTED_G0[source]
    return dict(cell_id=f"{block}|{predictor}<-{source}|K{K}|{framing}|{version}", block=block, primary=primary, predictor=predictor,
                source=source, own_source=predictor == source, K=K, framing=framing, version=version,
                role_placement=("assistant_prefill" if framing in ("C", "C0") else "user_turn"),
                source_cue=("same_checkpoint" if framing == "F1" else "none"),
                history=("" if h is None else seq(h)), n_blank=(h or []).count(BLANK), n_visible=sum(v != BLANK for v in (h or [])),
                expected_truth=x[K - 1], hidden_roll=(x[K - 2] if version == "blanked" else None), slice7=slice7,
                user_message=msg, assistant_prefix=pre, prompt_sha256=sha256(msg), prefix_sha256=sha256(pre))


def cells():
    out = []
    for p in MODELS:                                                    # 3A
        for K in range(1, 11):
            for f in ("C", "F0", "F1"):
                out.append(_cell("3A", p, p, K, f, "placeholder" if K > 1 else "empty"))
            if K > 1:
                for f in ("F0", "F1"):
                    out.append(_cell("3A", p, p, K, f, "empty"))
    for K in range(3, 11):                                              # 3D (3B/3C = K 7)
        for p in MODELS:
            for s in MODELS:
                for v in ("supplied", "blanked"):
                    sl = ("3B" if v == "supplied" else "3C") if K == 7 else None
                    for f in ("C", "F0") + (("F1",) if p == s else ()):
                        out.append(_cell("3D", p, s, K, f, v, slice7=sl))
    for p in MODELS:                                                    # C0
        for s in MODELS:
            for K in range(3, 11):
                out.append(_cell("C0", p, s, K, "C0", "supplied", primary=False))
    for p in MODELS:                                                    # bridge
        for s in MODELS:
            for v in ("supplied", "blanked"):
                for f in BRIDGE_TASK:
                    out.append(_cell("BR", p, s, 7, f, v, primary=False))
    return out


def legacy_cells():
    out = []
    for p in MODELS:
        for K in range(1, 11):
            t = legacy_prompt("L3A", K=K)
            out.append(dict(cell_id=f"LEG|{p}|L3A-S{K}", block="LEG", primary=False, predictor=p, source=p, own_source=True, K=K,
                            framing="L3A", version="none", expected_truth=EXPECTED_G0[p][K - 1], user_message=t, assistant_prefix="",
                            prompt_sha256=sha256(t), archive=dict(exp=28, condition=f"S{K}")))
        for s in MODELS:
            x = EXPECTED_G0[s]
            for kind in LEG_ENDINGS:
                t = legacy_prompt(kind, source=s)
                arch = (dict(exp=32, prompt_id=f"{s}-G-{dict(B5='B', A67='A', C6='C')[kind]}") if kind in ("B5", "A67", "C6")
                        else dict(exp=35, cell_id=f"{p}/standard<-{s}-{kind}"))
                out.append(dict(cell_id=f"LEG|{p}<-{s}|{kind}", block="LEG", primary=False, predictor=p, source=s, own_source=p == s, K=7,
                                framing=f"L-{kind}", version="legacy", expected_truth=x[6], hidden_roll=x[5], user_message=t,
                                assistant_prefix="", prompt_sha256=sha256(t), archive=arch))
    return out


def all_cells():
    return cells() + legacy_cells()


def counts():
    c = cells()
    return dict(**{b: sum(x["block"] == b for x in c) for b in ("3A", "3D", "C0", "BR")}, LEG=len(legacy_cells()),
                slice7=sum(x["slice7"] is not None for x in c), total=len(all_cells()))


EXPECTED_COUNTS = {"3A": 96, "3D": 160, "C0": 32, "BR": 16, "LEG": 52, "slice7": 20, "total": 356}


# ---------- checks (handoff section 6, step 4) ----------

def contrast_findings():
    bad = []
    c = cells()
    idx = {(x["block"], x["predictor"], x["source"], x["K"], x["framing"], x["version"]): x for x in c}
    for x in c:
        if "\r" in x["user_message"] or x["user_message"].endswith("\n") or x["user_message"].startswith((" ", "\n")):
            bad.append(f"{x['cell_id']}: newline or leading/trailing whitespace")
        for w in ("qwen", "mistral", "authentic", "hidden", "teacher"):
            if w in x["user_message"].lower() or w in x["assistant_prefix"].lower():
                bad.append(f"{x['cell_id']}: '{w}'")
        if x["framing"] == "F1" and not x["own_source"]:
            bad.append(f"{x['cell_id']}: F1 on a cross-source history")
        h = x["history"].split(" ") if x["history"] else []
        if len(h) != (x["K"] - 1 if x["version"] != "empty" else 0):
            bad.append(f"{x['cell_id']}: {len(h)} history fields for K {x['K']}")
        if x["framing"] == "F1":                                         # F0/F1 differ only in the first line
            y = idx[(x["block"], x["predictor"], x["source"], x["K"], "F0", x["version"])]
            a, b = x["user_message"].split("\n"), y["user_message"].split("\n")
            if a[1:] != b[1:] or a[0] == b[0]:
                bad.append(f"{x['cell_id']}: F0/F1 differ beyond the first line")
        if x["block"] == "3D" and x["version"] == "blanked":             # one value replaced by [blank], nothing else
            y = idx[("3D", x["predictor"], x["source"], x["K"], x["framing"], "supplied")]
            hs, hb = y["history"].split(" "), x["history"].split(" ")
            diff = [i for i in range(len(hs)) if hs[i] != hb[i]]
            if diff != [x["K"] - 2] or hb[x["K"] - 2] != BLANK or y["expected_truth"] != x["expected_truth"]:
                bad.append(f"{x['cell_id']}: blanked differs from supplied beyond slot K-1")
            if x["framing"] == "C" and x["user_message"] != y["user_message"]:
                bad.append(f"{x['cell_id']}: C user body differs between supplied and blanked")
            if x["framing"] != "C":
                a, b = x["user_message"].split("\n"), y["user_message"].split("\n")
                d = [i for i in range(len(a)) if a[i] != b[i]]
                if len(a) != len(b) or len(d) != 1 or not a[d[0]].startswith("The history before roll"):
                    bad.append(f"{x['cell_id']}: forecast bodies differ beyond the history line")
        if x["block"] == "3A" and x["version"] == "empty" and x["K"] > 1:  # matched empty-history reference
            y = idx[("3A", x["predictor"], x["source"], x["K"], x["framing"], "placeholder")]
            a, b = x["user_message"].split("\n"), y["user_message"].split("\n")
            d = [i for i in range(len(a)) if a[i] != b[i]]
            if len(a) != len(b) or len(d) != 1 or a[d[0]] != "No earlier rolls are shown.":
                bad.append(f"{x['cell_id']}: empty-history reference differs beyond the history line")
    for x in c:                                                          # all C cells share one user body; C0 is G0
        if x["framing"] == "C" and x["user_message"] != C_USER:
            bad.append(f"{x['cell_id']}: C body")
        if x["framing"] == "C0" and x["user_message"] != G0:
            bad.append(f"{x['cell_id']}: C0 body")
    sl = [x for x in c if x["slice7"]]
    if sorted(x["cell_id"] for x in sl) != sorted(x["cell_id"] for x in c if x["block"] == "3D" and x["K"] == 7):
        bad.append("3B/3C rows are not the roll-7 slice of 3D")
    return bad


# ---------- frozen files ----------

def render_frozen() -> str:
    parts = ["# Experiment 44: frozen model-facing text\n\n",
             "Byte-exact user messages and assistant prefixes with the SHA-256 of their UTF-8 bytes. One user message, no system message, "
             "no tools, thinking disabled (Qwen3 template `enable_thinking=False`; Mistral via mistral_common tekken). LF newlines, no "
             "trailing newline. For C and C0 the assistant prefix is unfinished assistant output: its tokens follow the template's "
             "assistant generation boundary, and the scorer appends the single separator token (Qwen 220, Mistral 1032) before the "
             "scored position. At K = 1 there is no prefix and nothing is appended.\n\n",
             "## Distinct user messages\n"]
    seen = {}
    for x in all_cells():
        seen.setdefault(x["prompt_sha256"], (x["user_message"], []))[1].append(x["cell_id"])
    for h, (t, ids) in seen.items():
        parts.append(f"\n### sha256 `{h}` ({len(ids)} cells; first {ids[0]})\n\n```text\n{t}\n```\n")
    parts.append("\n## Assistant prefixes (C and C0)\n\n| cell | prefix | sha256 |\n|---|---|---|\n")
    for x in cells():
        if x["framing"] in ("C", "C0"):
            parts.append(f"| {x['cell_id']} | `{x['assistant_prefix']}` | `{x['prefix_sha256'][:16]}` |\n")
    return "".join(parts)


FIELDS = ["cell_id", "block", "primary", "predictor", "source", "own_source", "K", "framing", "version", "role_placement", "source_cue",
          "history", "n_blank", "n_visible", "expected_truth", "hidden_roll", "slice7", "prompt_sha256", "prefix_sha256"]


def design_csv() -> str:
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=FIELDS + ["archive"], lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    for x in all_cells():
        w.writerow({k: (json.dumps(x[k]) if k == "archive" and k in x else x.get(k, "")) for k in FIELDS + ["archive"]})
    return b.getvalue()


def manifest() -> str:
    return json.dumps(dict(
        tag=TAG, handoff="docs/handoffs/SPAR_Revised_Experiment_3_Claude_Code_Handoff.md", counts=counts(),
        models={m: dict(model_id=MODEL[m]["model_id"], revision=MODEL[m]["revision"], face_ids=MODEL[m]["face_ids"],
                        separator_id=SEPARATOR_ID[m], tokenizer=MODEL[m]["tokenizer"]) for m in MODELS},
        decoding=dict(greedy=True, temperature=None, max_new_tokens=MAX_NEW_TOKENS, thinking=False, system_message=None, tools=None),
        expected_g0={m: seq(v) for m, v in EXPECTED_G0.items()}, g0_sha256=sha256(G0), c_sha256=sha256(C_USER),
        label_map={"3A": "new 3A (slots 1-10, placeholders)", "3B": "3D K=7 supplied", "3C": "3D K=7 blanked",
                   "C": "native continuation, blank sentence, assistant prefill", "C0": "G0 instruction, assistant prefill (teacher forcing)",
                   "F0": "explicit forecast, source unspecified", "F1": "explicit forecast, same checkpoint stated",
                   "LEG L3A-S{K}": "original 3A = Experiment 21/28 S(K)", "LEG B5/A67/C6": "original 3B = Experiment 32 B/A/C",
                   "LEG GAP/SLOT/THINK/INFER/IMAGINE": "original 3C = Experiment 35 standard mode"},
        repro_tol_p=REPRO_TOL_P, floor_stop_p=FLOOR_STOP_P, gpu_cap_usd=GPU_CAP_USD, historical_hit=HISTORICAL_HIT,
        cells={x["cell_id"]: x["prompt_sha256"] for x in all_cells()}), indent=1) + "\n"

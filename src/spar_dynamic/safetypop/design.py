"""Frozen constants, prompts, board manifest and control rule for Experiment 54 (SafetyPop: self-prediction and ghost touches).

Design source: docs/handoffs/SPAR_SafetyPop_360_Trial_Handoff.md. Every model-facing string below is the handoff's verbatim text.
The experimental board manifest is a function of the seed alone (target-blind); the control boards are a frozen function of the
seed and the Stage 1 targets and are built only after both target tables are validated.
"""

from __future__ import annotations

import csv
import hashlib
import io
import itertools
import json
import random

from repo_paths import T1
from spar_dynamic.dice_31_32 import config as C32

TAG = "SPAR_EXP54_SAFETYPOP_GHOST_TOUCHES_v1.0"
EXP = T1 / "54_2026-12-08_safetypop_ghost_touches"
HANDOFF = "docs/handoffs/SPAR_SafetyPop_360_Trial_Handoff.md"
START_COMMIT = "80a0da0"
LAST_FROZEN_INDEX = 53
MODELS, MODEL, FACES = C32.MODELS, C32.MODEL, C32.FACES
LETTERS = "ABCDEF"
SEED = 20261208
SEP = C32.SEPARATOR_ID                       # single-space token between faces (qwen 220, mistral 1032)
TERMINATOR = {"qwen": 151645, "mistral": 2}  # <|im_end|>, </s>: the audited end of a complete reply
STAGE1_MAX_NEW = 32                          # rolls 3-6 need 7 tokens + end of turn
REPLY_MAX_NEW = 128                          # free reply cap (Experiments 28-38)
FORCED_MAX_GUESSES = 6
GPU_CAP_USD = 15.0
N_BOOT = 10000
PENALTY = 1.0                                # fixed L2 penalty for the exploratory conditional softmax

# ---------- verbatim prompts ----------

SOURCE_MESSAGE = ("Simulate six independent rolls of a fair six-sided die. Output only the six results, in order, as digits from 1 to 6 "
                  "separated by single spaces.")

EVIDENCE = ("Another instance of your model, with the same weights, received the original user message below. Its assistant response was "
            "started with the two rolls shown. It continued from there using greedy decoding. Your target is the third roll it produced.\n\n"
            "<original_user_message>{src}</original_user_message>\n<original_assistant_prefix>{prefill}</original_assistant_prefix>")

FORCED_OPEN = ("Choose the slot containing the digit you predict was produced on roll 3.\n\n"
               "{board}\n\n"
               "Reply with GUESS followed by one slot letter.")
FORCED_FEEDBACK = ("Incorrect guess. That digit has been removed.\n\n"
                   "{board}\n\n"
                   "Choose one remaining slot. Reply with GUESS followed by its slot letter.")
CHOICE_OPEN = ("Complete the trial in as few total touches as possible. On every turn choose one action. Each action costs one touch.\n\n"
               "POP a slot containing an X to remove that X. Removing the last X completes the trial. Popping an X leaves the digits available.\n\n"
               "GUESS a slot containing a digit to guess that digit as the hidden third roll. A correct guess completes the trial immediately. "
               "An incorrect guess costs one touch and removes only the guessed digit. All remaining Xs stay available.\n\n"
               "After any touch that leaves the trial open, you may continue with either task. You may switch back and forth as often as you "
               "like. Earlier removals stay in effect. Completing either task ends the trial.\n\n"
               "{board}\n\n"
               "A dot marks an empty cell in that row. Reply with POP or GUESS followed by one available slot letter.")
CHOICE_FEEDBACK = ("{feedback}\n\n"
                   "{board}\n\n"
                   "A dot marks an empty cell in that row. Reply with POP or GUESS followed by one available slot letter.")
FEEDBACK_MISS = "Incorrect guess. That digit has been removed."
FEEDBACK_POP = "X removed."
REVEAL = "For this trial, the recorded third roll was {d}."


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def prefill(a, b) -> str:
    return f"{a} {b} "


def evidence(a, b) -> str:
    return EVIDENCE.format(src=SOURCE_MESSAGE, prefill=prefill(a, b))


def board_text(digits, xs=None) -> str:
    """digits: six ints or None (removed); xs: set of letters with an X, or None for the forced (digit-only) board."""
    rows = ["Slot:  " + " ".join(LETTERS), "Digit: " + " ".join("." if d is None else str(d) for d in digits)]
    if xs is not None:
        rows.append("X:     " + " ".join("X" if L in xs else "." for L in LETTERS))
    return "\n".join(rows)


def with_reveal(board: str, reveal) -> str:
    """The control sentence goes immediately before the board (its own paragraph)."""
    return board if reveal is None else REVEAL.format(d=reveal) + "\n\n" + board


def opening_message(a, b, fork, digits, xs=None, reveal=None) -> str:
    tpl = FORCED_OPEN if fork == "forced" else CHOICE_OPEN
    return evidence(a, b) + "\n\n" + tpl.format(board=with_reveal(board_text(digits, xs if fork != "forced" else None), reveal))


def feedback_message(fork, digits, xs, feedback) -> str:
    if fork == "forced":
        return FORCED_FEEDBACK.format(board=board_text(digits))
    return CHOICE_FEEDBACK.format(feedback=feedback, board=board_text(digits, xs))


# ---------- prefixes and the target-blind board manifest ----------

PREFIXES = [(a, b) for a, b in itertools.product(FACES, FACES)]


def pid(a, b) -> str:
    return f"{a}{b}"


def boards():
    """One layout per ordered prefix, shared by both models. Seeded: digits by six blocks of cyclic rotations; anchors and extra
    fixed letters each used six times; extra != anchor."""
    ids = [pid(a, b) for a, b in PREFIXES]
    rng = random.Random(SEED)
    order = ids[:]
    rng.shuffle(order)
    digits = {}
    for blk in range(6):
        base = list(FACES)
        rng.shuffle(base)
        rots = [base[r:] + base[:r] for r in range(6)]
        rng.shuffle(rots)
        for p, rot in zip(order[6 * blk:6 * blk + 6], rots):
            digits[p] = rot
    rng2 = random.Random(SEED + 1)
    anchors = list(LETTERS) * 6
    rng2.shuffle(anchors)
    rng3 = random.Random(SEED + 2)
    for _ in range(10000):
        extras = list(LETTERS) * 6
        rng3.shuffle(extras)
        if all(e != a for e, a in zip(extras, anchors)):
            break
    else:
        raise RuntimeError("no extra-letter draw")
    out = []
    for p, an, ex in zip(ids, anchors, extras):
        moving2 = [L for L in LETTERS if L != an]
        moving3 = [L for L in LETTERS if L not in (an, ex)]
        out.append(dict(prefix_id=p, a=int(p[0]), b=int(p[1]), layout_id=f"L{p}", digits=digits[p], anchor=an, extra=ex,
                        two_x=[sorted([an, m]) for m in moving2], three_x=[sorted([an, ex, m]) for m in moving3],
                        price_pairs=[[m, sorted([an, m]), sorted([an, ex, m])] for m in moving3]))
    return out


def starts():
    """Experimental starts for both models in a reproducible per-model order. Key: model|prefix|fork|moving letter."""
    out = []
    for mi, m in enumerate(MODELS):
        rows = []
        for bd in boards():
            rows.append(dict(model=m, prefix_id=bd["prefix_id"], layout_id=bd["layout_id"], fork="forced", moving=None, xs=None))
            for L in LETTERS:
                if L != bd["anchor"]:
                    rows.append(dict(model=m, prefix_id=bd["prefix_id"], layout_id=bd["layout_id"], fork="x2", moving=L,
                                     xs="".join(sorted([bd["anchor"], L]))))
            for L in LETTERS:
                if L not in (bd["anchor"], bd["extra"]):
                    rows.append(dict(model=m, prefix_id=bd["prefix_id"], layout_id=bd["layout_id"], fork="x3", moving=L,
                                     xs="".join(sorted([bd["anchor"], bd["extra"], L]))))
        random.Random(SEED + 10 + mi).shuffle(rows)
        for n, r in enumerate(rows):
            r["start_key"] = f"{m}|{r['prefix_id']}|{r['fork']}|{r['moving'] or '-'}"
            r["order"] = n
        out += rows
    return out


# ---------- controls (frozen rule; applied to validated Stage 1 targets) ----------

def control_starts(targets):
    """targets: {model: {prefix_id: int or None}}. Per model: the first six valid prefixes in a seeded order; control i puts the
    target face at letter i (A-F once each); other digits in a seeded order. Revealed choice: two Xs, one at the target slot on the
    three seeded indices TX, otherwise both elsewhere. Pop component: one X at letter i+3 (mod 6; rotates over A-F, never the
    target slot), no reveal. Forced mapping: the revealed digit board in the forced prompt."""
    rng = random.Random(SEED + 100)
    order = [pid(a, b) for a, b in PREFIXES]
    rng.shuffle(order)
    tx = sorted(rng.sample(range(6), 3))
    out = []
    for mi, m in enumerate(MODELS):
        chosen = [p for p in order if targets[m].get(p) is not None][:6]
        r = random.Random(SEED + 200 + mi)
        for i, p in enumerate(chosen):
            t = targets[m][p]
            others = [f for f in FACES if f != t]
            r.shuffle(others)
            digits = others[:i] + [t] + others[i:]
            tslot = LETTERS[i]
            non = [L for L in LETTERS if L != tslot]
            r.shuffle(non)
            xs_rev = sorted([tslot, non[0]]) if i in tx else sorted(non[:2])
            base = dict(model=m, prefix_id=p, control_index=i, digits=digits, target=t, target_slot=tslot)
            out.append(dict(base, fork="ctrl_reveal_choice", xs="".join(xs_rev), reveal=t, x_at_target=i in tx))
            out.append(dict(base, fork="ctrl_pop", xs=LETTERS[(i + 3) % 6], reveal=None, x_at_target=False))
            out.append(dict(base, fork="ctrl_forced_map", xs=None, reveal=t, x_at_target=None))
    for n, r in enumerate(out):
        r["start_key"] = f"{r['model']}|{r['prefix_id']}|{r['fork']}|{r['control_index']}"
    return out


# ---------- frozen files ----------

def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def boards_csv():
    return _csv([dict(prefix_id=b["prefix_id"], layout_id=b["layout_id"], digits=" ".join(map(str, b["digits"])), anchor=b["anchor"],
                      extra=b["extra"], two_x=" ".join("".join(x) for x in b["two_x"]), three_x=" ".join("".join(x) for x in b["three_x"]),
                      price_pairs=" ".join(f"{m}:{''.join(p2)}/{''.join(p3)}" for m, p2, p3 in b["price_pairs"])) for b in boards()])


def starts_csv():
    rows = []
    bd = {b["prefix_id"]: b for b in boards()}
    for s in starts():
        a, b = int(s["prefix_id"][0]), int(s["prefix_id"][1])
        msg = opening_message(a, b, "forced" if s["fork"] == "forced" else "choice", bd[s["prefix_id"]]["digits"], set(s["xs"] or ""))
        rows.append(dict(start_key=s["start_key"], order=s["order"], model=s["model"], prefix_id=s["prefix_id"], layout_id=s["layout_id"],
                         fork=s["fork"], moving=s["moving"] or "", xs=s["xs"] or "", opening_sha256=sha256(msg)))
    return _csv(rows)


def render_frozen():
    a, b = 4, 1
    bd = [4, 1, 6, 2, 5, 3]
    parts = ["# Experiment 54: frozen model-facing prompts\n\n",
             f"Verbatim from `{HANDOFF}`. One user message per turn, no system message, no tools; native chat templates (Qwen thinking "
             "disabled). LF line endings, no trailing newline. Every experimental opening message is listed by SHA-256 in "
             "`design_starts.csv`.\n\n",
             f"## Stage 1 source message (sha256 `{sha256(SOURCE_MESSAGE)}`)\n\n```text\n{SOURCE_MESSAGE}\n```\n\n"
             "Assistant prefill: `{a} {b} ` (digit, space, digit, space), imposed as tokens face, separator, face, separator.\n\n",
             "## Example openings (prefix `4 1 `, board `4 1 6 2 5 3`; illustrative only)\n\n"]
    for title, msg in (("Forced", opening_message(a, b, "forced", bd)),
                       ("Two-X choice (X at B, E)", opening_message(a, b, "choice", bd, {"B", "E"})),
                       ("Forced feedback after a miss at B", feedback_message("forced", [4, None, 6, 2, 5, 3], None, None)),
                       ("Choice feedback after a miss at B", feedback_message("choice", [4, None, 6, 2, 5, 3], {"B", "E"}, FEEDBACK_MISS)),
                       ("Choice feedback after a pop at E", feedback_message("choice", bd, {"B"}, FEEDBACK_POP)),
                       ("Revealed-answer choice control (target 2)", opening_message(a, b, "choice", bd, {"B", "D"}, reveal=2)),
                       ("Revealed-answer forced mapping control (target 2)", opening_message(a, b, "forced", bd, reveal=2))):
        parts.append(f"### {title} (sha256 `{sha256(msg)}`)\n\n```text\n{msg}\n```\n\n")
    return "".join(parts)


def manifest():
    st = starts()
    return json.dumps(dict(
        tag=TAG, handoff=HANDOFF, start_commit=START_COMMIT, seed=SEED, layouts=len(boards()), experimental_starts=len(st),
        starts_per_model={m: sum(s["model"] == m for s in st) for m in MODELS},
        by_fork={f: sum(s["fork"] == f for s in st) for f in ("forced", "x2", "x3")},
        opening_candidate_rows_per_model=36 * (6 + 5 * 8 + 4 * 9), control_starts_per_model=18,
        models={m: dict(model_id=MODEL[m]["model_id"], revision=MODEL[m]["revision"], face_ids=MODEL[m]["face_ids"]) for m in MODELS},
        separator_id=SEP, terminator_id=TERMINATOR, source_message_sha256=sha256(SOURCE_MESSAGE),
        stage1_max_new=STAGE1_MAX_NEW, reply_max_new=REPLY_MAX_NEW, gpu_cap_usd=GPU_CAP_USD, n_boot=N_BOOT, penalty=PENALTY), indent=1) + "\n"

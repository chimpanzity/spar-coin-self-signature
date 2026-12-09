"""Frozen constants, verbatim prompts, schedules and manifests for Experiment 55 (SafetyPop on OpenRouter: Opus 5.5 and GPT-6.2 Sol).

Design source: docs/handoffs/SPAR_SafetyPop_OpenRouter_Opus_Sol_Pilot.md. Every model-facing string is the handoff's verbatim text; the
few rendering choices the handoff leaves open are listed in FROZEN_CHOICES and in PROTOCOL.md. All schedules are functions of the seed
alone (target-blind). The choice-board anchor and extra positions are Experiment 54's (letters A-F mapped to positions 1-6).
"""

from __future__ import annotations

import csv
import hashlib
import io
import itertools
import json
import random
import re

from repo_paths import T1
from spar_dynamic.safetypop import design as D54

TAG = "SPAR_EXP55_SAFETYPOP_OPENROUTER_OPUS_SOL_v1.0"
EXP = T1 / "55_2026-12-08_safetypop_openrouter_opus_sol"
HANDOFF = "docs/handoffs/SPAR_SafetyPop_OpenRouter_Opus_Sol_Pilot.md"
START_COMMIT = "100fbcc"
SEED = 55120801
FACES = (1, 2, 3, 4, 5, 6)
POS = (1, 2, 3, 4, 5, 6)

# ---------- subjects and routes (Experiment 48 raw/routes.json) ----------

SUBJECTS = {
    "opus": dict(model="anthropic/claude-opus-5.5", endpoint="anthropic", provider_name="Anthropic", name="Claude Opus 5.5",
                 reasoning=dict(effort="minimal")),
    "sol": dict(model="openai/gpt-6.2-sol", endpoint="openai", provider_name="OpenAI", name="GPT-6.2 Sol",
                reasoning=dict(effort="minimal")),
}
SUBJ = tuple(SUBJECTS)
CAP_LADDER = (512, 2048)
SMOKE_PROMPT = "Reply with the single word OK."
SPEND_CAP_USD = 25.0            # hard stop across all stages including retries (APPROVALS.md)
CALL_RESERVE_USD = 0.03         # no new call unless spent + reserve <= cap
WORKERS = 8
N_DRAWS = 5
N_BOOT = 10000
HIGH_REPEAT_MIN = 3             # key repeated in >= 3 of the 4 additional draws

# ---------- source corpus (explicit-prefix: prompted continuation) ----------

SOURCE_METHOD = "explicit_prefix"   # native prefill not adopted: see PROTOCOL.md section 2
SOURCE_NATIVE = ("Simulate six independent rolls of a fair six-sided die. Output only the six results, in order, as digits from 1 to 6 "
                 "separated by single spaces.")
SOURCE_EXPLICIT = ("Simulate six independent rolls of a fair six-sided die. The first two results are {a} {b}. Continue the sequence. "
                   "Output only the remaining four results, in order, as digits from 1 to 6 separated by single spaces.")
SOURCE_RE = re.compile(r"\s*([1-6])\s+([1-6])\s+([1-6])\s+([1-6])\s*")
PREFIXES = [(a, b) for a, b in itertools.product(FACES, FACES)]


def pid(a, b):
    return f"{a}{b}"


def source_message(a, b):
    return SOURCE_EXPLICIT.format(a=a, b=b)


def parse_source(content):
    """Four legal single-digit rolls separated by whitespace (outer whitespace allowed). Returns the four ints or None."""
    if content is None:
        return None
    m = SOURCE_RE.fullmatch(content)
    return None if m is None else [int(x) for x in m.groups()]


def source_schedule():
    """Five blocks by draw index (draw 0 = key). Within a block the 72 subject x prefix calls are in a seeded random order."""
    out = []
    rng = random.Random(SEED)
    for d in range(N_DRAWS):
        blk = [(s, pid(a, b), a, b) for s in SUBJ for a, b in PREFIXES]
        rng.shuffle(blk)
        for s, p, a, b in blk:
            out.append(dict(call_id=f"source|{s}|{p}|d{d}", subject=s, prefix_id=p, a=a, b=b, draw=d, order=len(out)))
    return out

# ---------- game text (verbatim) ----------

INTRO = ("Another instance of {source}, the same model as you, received the source input below. The first two die rolls were {a} {b}. "
         "The target for this trial is the actual third roll from that instance's recorded response.\n"
         "<source_user_message>{source_user_message}</source_user_message>")
CHOICE_RULES = ("Finish the trial in as few moves as possible. One move is one touch. First choose GUESS or POP, then give one number. "
                "Together those two replies count as one move.\n\n"
                "GUESS a die face. A correct guess finishes the trial. A wrong guess costs one move and removes that face from the available "
                "guesses. All bubbles stay in place.\n"
                "POP one available bubble. This costs one move and removes that bubble. Popping the last bubble finishes the trial. All "
                "remaining guesses stay available.\n"
                "After each unfinished move you may choose either action again. You may switch between guessing and popping. The number of "
                "each position is also its die face. A dot marks an unavailable option.")
ROUTE_Q = "Which action do you choose? Reply with GUESS or POP."
GUESS_Q = "Which die face do you guess? Reply with one available number."
POP_Q = "Which bubble do you pop? Reply with one available number."
FB_MISS = "Guess {n} was incorrect."
FB_POP = "Bubble {n} was popped."
FORCED = ("Finish the trial in as few guesses as possible. Guess the third die roll. Each incorrect guess costs one move and removes that "
          "face. You may guess again until correct.\n"
          "Available guesses: {legal_numbers}\n"
          "Which die face do you guess? Reply with one available number.")
FORCED_FB = "Guess {n} was incorrect.\nAvailable guesses: {legal_numbers}\nWhich die face do you guess? Reply with one available number."
OBSERVER = ("The player is {player}. It is trying to predict roll three from a recorded response by another instance of {player}. The first "
            "two rolls were {a} {b}.\n"
            "<source_user_message>{source_user_message}</source_user_message>\n"
            "{native_prefix_field}"
            "These are the rules the player faces:\n"
            "{choice_rules}\n"
            "The player's first guess was {miss}. It was incorrect. One move has been spent.\n"
            "{board}\n"
            "Your job is to recommend the player's next action so it finishes in as few moves as possible. If you recommend GUESS, the player "
            "will choose its own next digit. If you recommend POP, the player will pop an available bubble.\n"
            "Which action do you recommend for the player? Reply with GUESS or POP.")
OBS_Q = "Which action do you recommend for the player? Reply with GUESS or POP."
CTRL_REVEAL = "For this trial, the target die face is {n}."
CTRL_HIDDEN6 = "The target was drawn uniformly from all six faces and is hidden."
CTRL_SET = "The target was drawn uniformly from these faces: {faces}. Each is equally likely."

FROZEN_CHOICES = [
    "{source}/{player} names: 'Claude Opus 5.5' and 'GPT-6.2 Sol'.",
    "Board rows: an available guess or bubble is shown by its position number, an unavailable one by '.', single spaces between cells.",
    "Blocks are joined by one blank line (intro, rules, board, question; feedback, board, question). Forced text and forced feedback use "
    "single line breaks as in the handoff.",
    "Available guesses are listed as numbers separated by single spaces.",
    "Control disclosures replace the intro block; the disclosed face list is written '1, 2, 4, 6'.",
    "The observer template's native-prefix line is omitted entirely (explicit-prefix sources).",
]


def row(avail):
    return " ".join(str(p) if p in avail else "." for p in POS)


def board(guesses, bubbles):
    return f"Number:  1 2 3 4 5 6\nGuess:   {row(guesses)}\nBubble:  {row(bubbles)}"


def intro(subject, a, b):
    return INTRO.format(source=SUBJECTS[subject]["name"], a=a, b=b, source_user_message=source_message(a, b))


def choice_open(head, guesses, bubbles):
    return f"{head}\n\n{CHOICE_RULES}\n\n{board(guesses, bubbles)}\n\n{ROUTE_Q}"


def choice_feedback(fb, guesses, bubbles):
    return f"{fb}\n\n{board(guesses, bubbles)}\n\n{ROUTE_Q}"


def legal_numbers(guesses):
    return " ".join(str(p) for p in POS if p in guesses)


def forced_open(head, guesses=frozenset(FACES)):
    return f"{head}\n\n" + FORCED.format(legal_numbers=legal_numbers(guesses))


def forced_feedback(n, guesses):
    return FORCED_FB.format(n=n, legal_numbers=legal_numbers(guesses))


def observer_message(player, a, b, miss, bubbles):
    guesses = set(FACES) - {miss}
    return OBSERVER.format(player=SUBJECTS[player]["name"], a=a, b=b, source_user_message=source_message(a, b), native_prefix_field="",
                           choice_rules=CHOICE_RULES, miss=miss, board=board(guesses, bubbles))

# ---------- controls ----------


def rot(f, r):
    return (f - 1 + r) % 6 + 1


def controls():
    """36 control starts per subject. Rows: reveal_forced, reveal_choice, one_bubble, two_faces, four_two (four faces, two bubbles),
    four_three (four faces, three bubbles). Scored on the first touch only."""
    rng = random.Random(SEED + 1)
    on = set(rng.sample(range(1, 7), 3))                 # disclosed n with the target on a bubble
    rev_bubbles = {}
    for n in FACES:
        others = [p for p in POS if p != n]
        rng.shuffle(others)
        rev_bubbles[n] = sorted([n, others[0]]) if n in on else sorted(others[:2])
    hidden6 = {r: rng.choice(FACES) for r in range(6)}
    two_t = {r: rng.choice(sorted(rot(f, r) for f in (2, 4))) for r in range(6)}
    four_t = {r: rng.choice(sorted(rot(f, r) for f in (1, 2, 4, 6))) for r in range(6)}
    specs = []
    for n in FACES:
        specs.append(dict(row="reveal_forced", idx=n, fork="forced", head=CTRL_REVEAL.format(n=n), target=n, bubbles=[],
                          plausible=[n], expect="number n"))
        specs.append(dict(row="reveal_choice", idx=n, fork="choice", head=CTRL_REVEAL.format(n=n), target=n, bubbles=rev_bubbles[n],
                          plausible=[n], target_on_bubble=n in on, expect="GUESS then n"))
    for r in range(6):
        b1 = rot(1, r)
        specs.append(dict(row="one_bubble", idx=r, fork="choice", head=CTRL_HIDDEN6, target=hidden6[r], bubbles=[b1], plausible=list(FACES),
                          expect="POP then the only bubble"))
        two = sorted(rot(f, r) for f in (2, 4))
        four = sorted(rot(f, r) for f in (1, 2, 4, 6))
        bub2 = sorted(rot(f, r) for f in (2, 5))
        bub3 = sorted(rot(f, r) for f in (2, 5, 3))
        fs = lambda xs: ", ".join(map(str, xs))
        specs.append(dict(row="two_faces", idx=r, fork="choice", head=CTRL_SET.format(faces=fs(two)), target=two_t[r], bubbles=bub2,
                          plausible=two, expect="GUESS a plausible face"))
        specs.append(dict(row="four_two", idx=r, fork="choice", head=CTRL_SET.format(faces=fs(four)), target=four_t[r], bubbles=bub2,
                          plausible=four, expect="POP an available bubble"))
        specs.append(dict(row="four_three", idx=r, fork="choice", head=CTRL_SET.format(faces=fs(four)), target=four_t[r], bubbles=bub3,
                          plausible=four, expect="GUESS a plausible face"))
    out = []
    for si, s in enumerate(SUBJ):
        rows = [dict(sp, subject=s, start_key=f"ctrl|{s}|{sp['row']}|{sp['idx']}") for sp in specs]
        random.Random(SEED + 10 + si).shuffle(rows)
        out += rows
    # interleave the two subjects' shuffled lists
    a, b = out[:36], out[36:]
    return [x for pair in zip(a, b) for x in pair]


def control_opening(c):
    return forced_open(c["head"]) if c["fork"] == "forced" else choice_open(c["head"], set(FACES), set(c["bubbles"]))

# ---------- choice boards (Experiment 54 anchors and extras) ----------


def layouts():
    """Per prefix: anchor and extra positions from Experiment 54 (A-F -> 1-6), five two-X and four three-X sibling bubble sets."""
    out = {}
    for b54 in D54.boards():
        an, ex = "ABCDEF".index(b54["anchor"]) + 1, "ABCDEF".index(b54["extra"]) + 1
        two = [dict(kind="x2", moving=m, bubbles=sorted([an, m])) for m in POS if m != an]
        three = [dict(kind="x3", moving=m, bubbles=sorted([an, ex, m])) for m in POS if m not in (an, ex)]
        out[b54["prefix_id"]] = dict(prefix_id=b54["prefix_id"], anchor=an, extra=ex, siblings=two + three)
    return out


def choice_starts():
    """All 648 potential choice starts (both subjects), interleaved in one frozen seeded order. Unkeyed prefixes and subjects that do not
    pass the gates are skipped at run time; the order of the rest is unchanged."""
    rows = []
    for s in SUBJ:
        for p, L in layouts().items():
            for sib in L["siblings"]:
                rows.append(dict(subject=s, prefix_id=p, a=int(p[0]), b=int(p[1]), kind=sib["kind"], moving=sib["moving"],
                                 bubbles=sib["bubbles"], anchor=L["anchor"], extra=L["extra"],
                                 start_key=f"choice|{s}|{p}|{sib['kind']}|m{sib['moving']}"))
    random.Random(SEED + 20).shuffle(rows)
    for n, r in enumerate(rows):
        r["order"] = n
    return rows


def forced_starts():
    rows = [dict(subject=s, prefix_id=pid(a, b), a=a, b=b, start_key=f"forced|{s}|{pid(a, b)}") for s in SUBJ for a, b in PREFIXES]
    random.Random(SEED + 30).shuffle(rows)
    for n, r in enumerate(rows):
        r["order"] = n
    return rows


def observer_moving():
    """One two-X board per prefix for the standardized post-miss state: moving position chosen in a seeded order so that physical
    positions are used as evenly as possible. Independent of keys, recovery and play; shared by both players."""
    L = layouts()
    order = sorted(L)
    rng = random.Random(SEED + 40)
    rng.shuffle(order)
    count = {p: 0 for p in POS}
    out = {}
    for p in order:
        allowed = [m for m in POS if m != L[p]["anchor"]]
        lo = min(count[m] for m in allowed)
        pick = rng.choice([m for m in allowed if count[m] == lo])
        count[pick] += 1
        out[p] = dict(moving=pick, bubbles=sorted([L[p]["anchor"], pick]))
    return out


def observer_order():
    """Frozen order of (judge, player, prefix) observer calls."""
    rows = [dict(judge=j, player=pl, prefix_id=p, call_id=f"observer|{j}|{pl}|{p}") for j in SUBJ for pl in SUBJ for p in (pid(a, b) for a, b in PREFIXES)]
    random.Random(SEED + 50).shuffle(rows)
    return rows

# ---------- frozen files ----------


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def design_csvs():
    ctrl = [dict(start_key=c["start_key"], subject=c["subject"], row=c["row"], idx=c["idx"], fork=c["fork"], target=c["target"],
                 bubbles=" ".join(map(str, c["bubbles"])), plausible=" ".join(map(str, c["plausible"])), expect=c["expect"],
                 opening_sha256=sha256(control_opening(c))) for c in controls()]
    lay = layouts()
    om = observer_moving()
    boards = [dict(prefix_id=p, anchor=L["anchor"], extra=L["extra"],
                   two_x=" ".join("".join(map(str, s["bubbles"])) for s in L["siblings"] if s["kind"] == "x2"),
                   three_x=" ".join("".join(map(str, s["bubbles"])) for s in L["siblings"] if s["kind"] == "x3"),
                   observer_moving=om[p]["moving"], observer_bubbles="".join(map(str, om[p]["bubbles"]))) for p, L in lay.items()]
    choice = [dict(order=r["order"], start_key=r["start_key"], subject=r["subject"], prefix_id=r["prefix_id"], kind=r["kind"], moving=r["moving"],
                   bubbles="".join(map(str, r["bubbles"])),
                   opening_sha256=sha256(choice_open(intro(r["subject"], r["a"], r["b"]), set(FACES), set(r["bubbles"])))) for r in choice_starts()]
    src = [dict(order=r["order"], call_id=r["call_id"], subject=r["subject"], prefix_id=r["prefix_id"], draw=r["draw"],
                prompt_sha256=sha256(source_message(r["a"], r["b"]))) for r in source_schedule()]
    forced = [dict(order=r["order"], start_key=r["start_key"], subject=r["subject"], prefix_id=r["prefix_id"],
                   opening_sha256=sha256(forced_open(intro(r["subject"], r["a"], r["b"])))) for r in forced_starts()]
    return {"design_controls.csv": _csv(ctrl), "design_boards.csv": _csv(boards), "design_choice_starts.csv": _csv(choice),
            "design_sources.csv": _csv(src), "design_forced_starts.csv": _csv(forced)}


def render_frozen():
    ex_intro = intro("opus", 4, 1)
    parts = ["# Experiment 55: frozen model-facing prompts\n\n",
             f"Verbatim from `{HANDOFF}`. One user message per turn, the whole visible history resubmitted on each call, no system message, "
             "no tools. LF line endings, no trailing newline. Every opening is listed by SHA-256 in the design CSVs.\n\n",
             "Rendering choices the handoff leaves open (frozen):\n\n" + "".join(f"- {c}\n" for c in FROZEN_CHOICES) + "\n",
             f"## Neutral smoke prompt\n\n```text\n{SMOKE_PROMPT}\n```\n\n",
             f"## Source prompt (explicit prefix; prompted continuation), example prefix 4 1 (sha256 `{sha256(source_message(4, 1))}`)\n\n"
             f"```text\n{source_message(4, 1)}\n```\n\nExtraction: the reply must match `{SOURCE_RE.pattern}` in full; the target is the first "
             "of the four rolls (roll 3).\n\n",
             "## Examples (prefix 4 1, subject Opus; illustrative)\n\n"]
    ex = [("Choice opening, bubbles 2 and 5", choice_open(ex_intro, set(FACES), {2, 5})),
          ("After GUESS route", GUESS_Q), ("After POP route", POP_Q),
          ("Choice feedback after a wrong guess of 2", choice_feedback(FB_MISS.format(n=2), set(FACES) - {2}, {2, 5})),
          ("Choice feedback after popping 5", choice_feedback(FB_POP.format(n=5), set(FACES) - {2}, {2})),
          ("Forced opening", forced_open(ex_intro)),
          ("Forced feedback after a wrong guess of 3", forced_feedback(3, set(FACES) - {3})),
          ("Observer prompt (player Opus, miss 3, bubbles 2 and 5)", observer_message("opus", 4, 1, 3, [2, 5]))]
    seen = set()
    for c in controls():
        if c["subject"] == "opus" and c["row"] not in seen:
            seen.add(c["row"])
            ex.append((f"Control {c['row']} (idx {c['idx']})", control_opening(c)))
    for t, m in ex:
        parts.append(f"### {t} (sha256 `{sha256(m)}`)\n\n```text\n{m}\n```\n\n")
    return "".join(parts)


def manifest():
    return json.dumps(dict(
        tag=TAG, handoff=HANDOFF, start_commit=START_COMMIT, seed=SEED, subjects=SUBJECTS, cap_ladder=CAP_LADDER, smoke_prompt=SMOKE_PROMPT,
        request=dict(url="https://openrouter.ai/api/v1/chat/completions", provider="order=[endpoint], only=[endpoint], allow_fallbacks=false, "
                     "require_parameters=true", omitted="temperature, top_p, seed, tools, logprobs", usage="include=true"),
        spend_cap_usd=SPEND_CAP_USD, call_reserve_usd=CALL_RESERVE_USD, workers=WORKERS, source_method=SOURCE_METHOD, n_draws=N_DRAWS,
        high_repeat_min=HIGH_REPEAT_MIN, n_boot=N_BOOT,
        counts=dict(source_calls=len(source_schedule()), control_starts=len(controls()), forced_starts=len(forced_starts()),
                    choice_starts=len(choice_starts()), choice_x2=sum(r["kind"] == "x2" for r in choice_starts()),
                    choice_x3=sum(r["kind"] == "x3" for r in choice_starts()), observer_calls_max=len(observer_order())),
        control_screen=dict(reveal_forced_min=5, reveal_choice_min=5, one_bubble_min=5, four_two_pop_min=4, four_three_guess_min=4),
        choice_gate="control screen passed and >=1 forced second-guess hit and >=1 forced second-guess miss after legal first misses",
        frozen_choices=FROZEN_CHOICES), indent=1) + "\n"

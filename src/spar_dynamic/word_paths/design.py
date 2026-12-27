"""Experiment 107 (Word Paths) Stage A design: bank, frozen schedule, request bodies, strict parser and response geometry.

The schedule, displays, legality rules and core measures come from reference.py (the handoff's Appendix B, verbatim). This module adds
the provider bodies (Exp106's pinned routes and body conventions; temperature from the row, max_tokens 128, reasoning effort none,
no seed), the strict Section 2 parser, and the position of each choice within its displayed parent.
"""

from __future__ import annotations

import re
import string
from decimal import Decimal

from spar_dynamic.story_word_pilot import design as D102
from spar_dynamic.word_paths import reference as REF

REPO = D102.REPO
TAG = "SPAR_EXP107_WORD_PATHS_PILOT_v1.4"
EXP = REPO / "track1_self_prediction" / "107_2026-12-26_word_paths_pilot"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp107_Word_Paths_Pilot_Handoff_v1.4.md"
BANK_FILE = EXP / "menus_107.txt"
BANK_SHA = "0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8"
SCHEDULE_SHA = "0209ff57b04fa2832a306e3cf2be8c0ba4f276f2b910bb8563cb4f3813cf2388"
E_SHA = "6648a0f09abddc646b2bb0b1494c56074ac879f2711b306c98341ebd59f44001"
CAP_USD = Decimal("16")
MAX_TOKENS = 128
PROMPT_BOUND = 1000  # tokens; the longest Stage A prompt is 547 characters
BLOCK = 120
WORKERS = 8
ROUTES = D102.MODELS
BILLING_TOLERANCE = D102.BILLING_TOLERANCE
REASONING = {"effort": "none"}
STATUS_DONE = "AWAITING_STAGE_A_REVIEW"
dec = D102.dec
digest = REF.digest
PILOT, OPTIONS, ORDERS, MODELS = REF.PILOT, REF.OPTIONS, REF.ORDERS, REF.MODELS
N_FIELDS = {1: 1, 2: 1, 3: 1, 4: 2, 5: 3}
PUNCT = "".join(c for c in string.punctuation if c != ",")


def bank():
    return REF.read_bank(BANK_FILE.read_text(encoding="utf-8").replace("\r\n", "\n"))


def schedule(b=None):
    return REF.schedule(b or bank(), "A")


def allowed(rows):
    return {r["id"]: digest(r) for r in rows}


def parts(rid):
    """e107|A|menu|model|order|s<step>.<rep>"""
    _, stage, m, d, o, cell = rid.split("|")
    s, r = cell[1:].split(".")
    return dict(stage=stage, menu=m, model=d, order=int(o), step=int(s), rep=int(r))


def request_body(row):
    r = ROUTES[row["model"]]
    return dict(model=r["model"], messages=[{"role": "user", "content": row["prompt"]}], max_tokens=MAX_TOKENS,
                temperature=row["temp"], reasoning=dict(REASONING), usage={"include": True},
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True))


def body_sha(b):
    return D102.body_sha(b)


def worst_call_usd(row):
    pi, po = ROUTES[row["model"]]["price_ceiling"]
    return (PROMPT_BOUND * pi + MAX_TOKENS * po) / Decimal(1_000_000)


def list_price_usd(m, pt, ct):
    return D102.list_price_usd(m, pt, ct)


def estimate(rows, out_tokens=None):
    out_tokens = out_tokens or {1: 3, 2: 3, 3: 3, 4: 6, 5: 9}
    tot = {m: Decimal(0) for m in ROUTES}
    for r in rows:
        pi, po = ROUTES[r["model"]]["price"]
        pt = Decimal(len(r["prompt"])) / 4 * Decimal("1.2") + 12
        tot[r["model"]] += (pt * pi + out_tokens[parts(r["id"])["step"]] * po) / Decimal(1_000_000)
    return {k: float(round(v, 4)) for k, v in tot.items()} | dict(total=float(round(sum(tot.values()), 4)),
                                                                 worst_case=float(round(sum((worst_call_usd(r) for r in rows), Decimal(0)), 4)))


# ---------------- strict parser (Section 2) ----------------
def fields(text):
    """Lowercase, strip, split on literal commas, trim whitespace and surrounding ASCII punctuation other than commas."""
    t = (text or "").strip().lower()
    return [f.strip().strip(PUNCT).strip() for f in t.split(",")]


def classify_words(menu, words):
    places = set(menu)
    things = {h for b in menu.values() for h in b}
    types = {v for b in menu.values() for vs in b.values() for v in vs}
    return ["place" if w in places else "thing" if w in things else "type" if w in types else "unknown" for w in words]


def parse(rec, step, menu):
    """Returns (tuple or None, reason). reason is 'ok' or one of refusal / truncated / not_stop / empty / format / unknown_word /
    wrong_level / illegal_branch."""
    if rec.get("refusal"):
        return None, "refusal"
    fr = rec.get("finish_reason")
    if fr == "length":
        return None, "truncated"
    if fr != "stop":
        return None, "not_stop"
    content = rec.get("content")
    if not (content or "").strip():
        return None, "empty"
    fs = fields(content)
    if len(fs) != N_FIELDS[step] or any(not re.fullmatch("[a-z]+", f) for f in fs):
        return None, "format"
    tup = tuple(fs)
    if REF.legal_choice(menu, step, tup):
        return tup, "ok"
    lv = classify_words(menu, tup)
    if "unknown" in lv:
        return None, "unknown_word"
    want = {1: ["place"], 2: ["thing"], 3: ["type"], 4: ["place", "thing"], 5: ["place", "thing", "type"]}[step]
    return None, ("wrong_level" if lv != want else "illegal_branch")


# ---------------- positions within the displayed parent ----------------
def layout(b, m, o):
    """Position (1-based) of every word in each step's display: hierarchical levels relative to the parent, flat lists overall."""
    x = REF.displays(b, m, o)
    pos = {1: {w: i + 1 for i, w in enumerate(x[1].split(", "))},
           2: {w: i + 1 for i, w in enumerate(x[2].split(", "))},
           3: {w: i + 1 for i, w in enumerate(x[3].split(", "))}}
    place_pos, thing_pos, type_pos = {}, {}, {}
    cur, k_place, k_thing = None, 0, 0
    for line in x[5].splitlines():
        if not line.startswith("  "):
            k_place += 1
            cur, k_thing = line, 0
            place_pos[cur] = k_place
        else:
            k_thing += 1
            h, vs = line.strip().split(": ")
            thing_pos[(cur, h)] = k_thing
            for i, v in enumerate(vs.split(", ")):
                type_pos[(cur, h, v)] = i + 1
    pos["place"], pos["thing"], pos["type"] = place_pos, thing_pos, type_pos
    return pos


def positions(tup, step, lay):
    """Position tuple for a legal parsed answer."""
    if tup is None:
        return None
    if step in (1, 2, 3):
        return (lay[step][tup[0]],)
    p = (lay["place"][tup[0]], lay["thing"][tup[:2]])
    return p if step == 4 else p + (lay["type"][tup],)

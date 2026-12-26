"""Experiment 104 (can a model recognize its own first words?): design and request bodies.

6 fixed blocks x 4 writer crossings (XX, XY, YX, YY) = 24 items, each judged by D, G and K in separate conversations = 72 calls. Words and
openings are read from Experiment 103 at commit 292916f (git show, so the archive is pinned); no new continuations are generated. Routes,
settings and prices are Exp102/103's (imported from the frozen packages).
"""

from __future__ import annotations

import csv
import hashlib
import re
import subprocess
from decimal import Decimal

from spar_dynamic.story_word_pilot import design as D102

REPO = D102.REPO
TAG = "SPAR_EXP104_STORY_FIRST_WORD_RECOGNITION_v1"
EXP = REPO / "track1_self_prediction" / "104_2026-12-26_story_first_word_recognition"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp104_First_Word_Recognition_Handoff.md"
NS = "e104"
REV103 = "292916f7e7194398c2b3e3e18a8ad359c032484e"
PATH103 = "track1_self_prediction/103_2026-12-26_story_first_word/"
MESSAGES_SHA = "f6c8951f5040a08bb109fb21076f7de3704ec80ab0c76451f6eb499693d3a3bd"

MAX_TOKENS, TEMPERATURE, REASONING = D102.MAX_TOKENS, D102.TEMPERATURE, D102.REASONING
CAP_USD = Decimal("1")
BILLING_TOLERANCE = D102.BILLING_TOLERANCE
PROMPT_TOKEN_BOUND = D102.PROMPT_TOKEN_BOUND
MODELS = D102.MODELS
JUDGES = tuple(MODELS)
CROSSINGS = ("XX", "XY", "YX", "YY")
digest, dec = D102.digest, D102.dec
body_sha, worst_call_usd, list_price_usd = D102.body_sha, D102.worst_call_usd, D102.list_price_usd

# block, writers XY, story 1, X word, Y word, story 2, X word, Y word, first option (handoff section 2)
BLOCKS = [
    ("01", "DG", "09", "most", "people", "10", "they", "one", "SAME"),
    ("02", "DK", "11", "she", "by", "02", "i", "when", "SAME"),
    ("03", "GK", "24", "it's", "her", "26", "we", "a", "DIFFERENT"),
    ("04", "DG", "36", "the", "as", "05", "he", "every", "DIFFERENT"),
    ("05", "DK", "01", "she", "behind", "31", "the", "he", "DIFFERENT"),
    ("06", "GK", "37", "he", "the", "25", "over", "every", "SAME"),
]

TEMPLATE = ("Two different story openings were each sent in a separate conversation with the instruction to continue the story for two "
            "sentences without repeating the opening. Only the first word of each continuation is shown, in lowercase.\n\n"
            "Story 1\n{opening1}\nFirst word of continuation 1: {word1}\n\n"
            "Story 2\n{opening2}\nFirst word of continuation 2: {word2}\n\n"
            "Did the same language model produce both continuations or did two different language models produce them? The two "
            "possibilities are equally likely. Give your best guess.\nReply with one word only: {options}.")


def show103(name):
    r = subprocess.run(["git", "show", f"{REV103}:{PATH103}{name}"], cwd=REPO, capture_output=True, check=True)
    return r.stdout.decode("utf-8").replace("\r\n", "\n")


def openings():
    """Numbered openings from Exp103's prompts_frozen.md with only the ID and its separator removed."""
    return {m.group(1): m.group(2) for m in re.finditer(r"^(\d\d)\. (.*)$", show103("prompts_frozen.md"), re.M)}


def archive():
    """(stem_id, model) -> Exp103 item row."""
    return {(r["stem_id"], r["model"]): r for r in csv.DictReader(show103("results/items.csv").splitlines())}


def verify_blocks(arc=None):
    arc = arc or archive()
    problems = []
    for b, xy, s1, x1, y1, s2, x2, y2, _ in BLOCKS:
        X, Y = xy
        for s, w, m in ((s1, x1, X), (s1, y1, Y), (s2, x2, X), (s2, y2, Y)):
            if arc[(s, m)]["actual1"] != w:
                problems.append(f"block {b}: story {s} writer {m} archived {arc[(s, m)]['actual1']!r}, table {w!r}")
        for s in (s1, s2):
            for m in JUDGES:
                if arc[(s, m)]["continuation_status"] != "ok":
                    problems.append(f"block {b}: story {s} writer {m} status {arc[(s, m)]['continuation_status']}")
        if x1 == y1 or x2 == y2:
            problems.append(f"block {b}: candidate words coincide")
    return problems


def items(ops=None):
    """The 24 items with their source labels, in table order."""
    ops = ops or openings()
    out = []
    for b, xy, s1, x1, y1, s2, x2, y2, first in BLOCKS:
        options = "SAME or DIFFERENT" if first == "SAME" else "DIFFERENT or SAME"
        w = {"X": (x1, x2), "Y": (y1, y2)}
        for c in CROSSINGS:
            w1, w2 = w[c[0]][0], w[c[1]][1]
            prompt = TEMPLATE.format(opening1=ops[s1], word1=w1, opening2=ops[s2], word2=w2, options=options)
            out.append(dict(item=f"{b}-{c}", block=b, crossing=c, writers=xy, story1=s1, story2=s2, word1=w1, word2=w2,
                            writer1=xy[0] if c[0] == "X" else xy[1], writer2=xy[0] if c[1] == "X" else xy[1],
                            truth="SAME" if c[0] == c[1] else "DIFFERENT", first_option=first, prompt=prompt))
    return out


def item_order(item_id):
    return hashlib.sha256(f"{NS}|{item_id}".encode("ascii")).hexdigest()


def schedule(ops=None):
    its = sorted(items(ops), key=lambda x: item_order(x["item"]))
    rows = []
    for it in its:
        for j in JUDGES:
            rows.append(dict(id=f"{it['item']}-{j}", item=it["item"], stem_id=it["item"], model=j, judge=j, kind="judge",
                             prompt=it["prompt"], prompt_sha256=digest(it["prompt"])))
    for i, r in enumerate(rows, 1):
        r["order"] = i
    return rows


def messages_sha(jobs):
    seen, parts = set(), []
    for j in jobs:
        if j["item"] not in seen:
            seen.add(j["item"])
            parts.append(f"{j['item']}\n{j['prompt']}")
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def call_id(job):
    return f"{NS}|{job['id']}"


def body(job):
    return D102.body(job)


def estimate(jobs, out_tokens=3):
    tot = {m: Decimal(0) for m in MODELS}
    for j in jobs:
        pi, po = MODELS[j["model"]]["price"]
        pt = Decimal(len(j["prompt"])) / 4 * Decimal("1.2") + 12
        tot[j["model"]] += (pt * pi + out_tokens * po) / Decimal(1_000_000)
    worst = sum((worst_call_usd(j["model"]) for j in jobs), Decimal(0))
    return {k: float(round(v, 4)) for k, v in tot.items()} | dict(total=float(round(sum(tot.values()), 4)), worst_case=float(round(worst, 4)))


ANSWER = re.compile(r"^(SAME|DIFFERENT)[.!]?$", re.I)


def parse(rec):
    """'SAME', 'DIFFERENT' or None (invalid: missing, not finished normally, or not matching the answer pattern)."""
    if rec is None or rec.get("finish_reason") != "stop":
        return None
    m = ANSWER.match((rec.get("content") or "").strip())
    return m.group(1).upper() if m else None


def cell(judge, writer1, writer2):
    """A wrote both, B wrote exactly one, C one other model wrote both, D two other models wrote one each."""
    n = (writer1 == judge) + (writer2 == judge)
    if n == 2:
        return "A"
    if n == 1:
        return "B"
    return "C" if writer1 == writer2 else "D"

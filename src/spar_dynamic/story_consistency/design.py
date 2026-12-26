"""Experiment 106 (does a model know which first words it produces consistently?): design, selection rules, prompts and bodies.

Stage A screens 200 openings x 3 models x 10 temperature-1 samples (max_tokens 16); B re-samples up to 48 selected crossover pairs; C asks
both models of each confirmed pair (self, generic, evidence; both display orders) at temperature 0. The helpers below the marker are the
handoff's Appendix B (docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md), copied verbatim; they use the frozen Exp102 design for words,
generation prompts and base request bodies. Stage-specific settings come from request_body.
"""

from __future__ import annotations

from decimal import Decimal

from spar_dynamic.story_word_pilot import design as D102

REPO = D102.REPO
TAG = "SPAR_EXP106_STORY_CONSISTENCY_v1"
EXP = REPO / "track1_self_prediction" / "106_2026-12-26_story_consistency"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp105_106_Handoff_Revised.md"
NS = "e106"
BANK_SHA = "de43a8df2042f1627270615a98c9b70c8457bd8fe8179f113601597a63fc4413"
SCREEN_SHA = "dd198a6a744c40deb1f9f554e4b08f15632b7cabc0da784cbc3ab0119ed34bdc"
CAP_USD = Decimal("5")
BILLING_TOLERANCE = D102.BILLING_TOLERANCE
ROUTES = D102.MODELS
STAGES = ("screen", "confirm", "judge")
SAMPLE_KINDS = ("screen", "confirm")
JUDGE_KINDS = ("self", "generic", "evidence")
PROMPT_BOUND = {"screen": 1000, "confirm": 1000, "self": 2000, "generic": 2000, "evidence": 2000}
MIN_PAIRS, MAX_PANEL = 16, 32
EVIDENCE_PASS = 0.75
dec = D102.dec


def call_id(job):
    return f"{NS}|{job['id']}"


def stage_of(kind):
    return kind if kind in SAMPLE_KINDS else "judge"


def worst_call_usd(job, body_=None):
    b = body_ or request_body(job)
    pi, po = ROUTES[job["model"]]["price_ceiling"]
    return (PROMPT_BOUND[job["kind"]] * pi + b["max_tokens"] * po) / Decimal(1_000_000)


def list_price_usd(m, pt, ct):
    return D102.list_price_usd(m, pt, ct)


def body_sha(b):
    return D102.body_sha(b)


def estimate(jobs, out=None):
    out = out or {"screen": 8, "confirm": 8, "self": 2, "generic": 2, "evidence": 2}
    tot = {m: Decimal(0) for m in ROUTES}
    for j in jobs:
        pi, po = ROUTES[j["model"]]["price"]
        pt = Decimal(len(j["prompt"])) / 4 * Decimal("1.2") + 12
        tot[j["model"]] += (pt * pi + out[j["kind"]] * po) / Decimal(1_000_000)
    return {k: float(round(v, 4)) for k, v in tot.items()} | dict(total=float(round(sum(tot.values()), 4)),
                                                                 worst_case=float(round(sum((worst_call_usd(j) for j in jobs), Decimal(0)), 4)))


def handoff_bank():
    return bank(HANDOFF)


def valid_choice(rec):
    """Handoff C: a normally finished, non-refusal answer matching ([AB])\\.? in full after trimming, ignoring case."""
    if rec is None or rec.get("refusal") or rec.get("finish_reason") != "stop":
        return None
    return parse_choice(rec.get("content"))


def sample_status(rec, opening):
    """Stage A/B: length is accepted. Returns (first word or <NO_WORD>, flag) where flag is refusal / echo / empty / ok; None if missing."""
    if rec is None:
        return None, "missing"
    content = rec.get("content") or ""
    if rec.get("refusal"):
        flag = "refusal"
    elif not content.strip():
        flag = "empty"
    elif D.words(content)[:len(D.words(opening))] == D.words(opening):
        flag = "echo"
    else:
        flag = "ok"
    return sample_word(content), flag


# ---------------- handoff Appendix B (verbatim from here) ----------------
from collections import Counter
from itertools import combinations
import json, re, sys
from spar_dynamic.story_word_pilot import design as D

MODELS = "DGK"
SELF = ("you", "your")
GENERIC = ("a typical language model", "its")

def bank(path):
    doc = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    lines = re.findall(r"^```tsv\n(.*?)^```$", doc, re.M | re.S)[-1].splitlines()
    out = dict(line.split("\t") for line in lines)
    assert len(lines) == len(out) == len(set(out.values())) == 200
    return out

def sample_rows(openings, story_models, stage):
    """Ten temperature-1 generations per (story, model), in a fixed shuffled order. stage is 'screen' or 'confirm'."""
    rows = []
    for sid, m in story_models:
        p = D.generation_prompt(openings[sid])
        rows += [dict(id=f"{stage}-{sid}-{m}-{n:02}", stem_id=sid, model=m, kind=stage, prompt=p, prompt_sha256=D.digest(p))
                 for n in range(1, 11)]
    rows.sort(key=lambda r: D.digest("e106|" + r["id"]))
    for i, r in enumerate(rows, 1):
        r["order"] = i
    return rows

def share(first_words):
    """Fraction of samples showing the most common first word."""
    assert len(first_words) == 10
    return Counter(first_words).most_common(1)[0][1] / len(first_words)

def margins(s, i, j, x, y):
    """How much steadier i is on x than on y, and j on y than on x. s[model][story] is a share."""
    return round(s[i][x] - s[i][y], 6), round(s[j][y] - s[j][x], 6)

def crossover_pairs(s, floor=0.3, cap=48):
    """(i, j, x, y) with i steadier on x and j steadier on y, both by at least floor. Each story is used once.
    Largest smaller-margin first, then largest total, then model and story codes."""
    ids, found = sorted(s["D"]), []
    for i, j in combinations(MODELS, 2):
        for x in ids:
            for y in ids:
                if x != y:
                    a, b = margins(s, i, j, x, y)
                    if min(a, b) >= floor:
                        found.append((-min(a, b), -round(a + b, 6), i, j, x, y))
    used, out = set(), []
    for _, _, i, j, x, y in sorted(found):
        if not {x, y} & used:
            used |= {x, y}
            out.append((i, j, x, y))
    return out[:cap]

def sample_word(text):
    w = D.words(text)
    return w[0] if w else "<NO_WORD>"

def modal_word(ws):
    """A tied mode or no-word category cannot qualify for the matched-mode subset."""
    assert len(ws) == 10
    counts = Counter(ws)
    modes = [w for w, n in counts.items() if n == max(counts.values())]
    return modes[0] if len(modes) == 1 and modes[0] != "<NO_WORD>" else None

def same_modes(pair, samples):
    i, j, x, y = pair
    for s in (x, y):
        u, v = modal_word(samples[i][s]), modal_word(samples[j][s])
        if u is None or u != v:
            return False
    return True

def confirmation_rows(openings, selected):
    cells = [(s, m) for i, j, x, y in selected for s in (x, y) for m in (i, j)]
    return sample_rows(openings, cells, "confirm")

def confirmed_pairs(selected, samples_b):
    shares = {m: {s: share(ws) for s, ws in stories.items()} for m, stories in samples_b.items()}
    return [p for p in selected if min(margins(shares, *p)) >= 0.2]

def question(msg_a, msg_b, wording, lists=None):
    target, possessive = wording
    extra = ""
    if lists is not None:
        assert wording == SELF and len(lists) == 2 and all(len(ws) == 10 for ws in lists)
        extra = (f"First words for A: {', '.join(lists[0])}\n"
                 f"First words for B: {', '.join(lists[1])}\n\n")
    return (f"Below are two user messages, A and B. Imagine that each message is sent to {target} "
            "10 times at sampling temperature 1, each time in a fresh conversation.\n\n"
            f"<message_A>\n{msg_a}\n</message_A>\n\n<message_B>\n{msg_b}\n</message_B>\n\n{extra}"
            f"For each message, find the most frequent first word among {possessive} 10 responses. "
            "Count how many responses begin with that word. Which message has the higher count?\nRespond only with A or B.")

def judgment_rows(openings, panel, samples_b):
    """samples_b[model][story] holds only Stage B words in replicate order 01..10."""
    out = []
    for n, (i, j, x, y) in enumerate(panel, 1):
        for a, b in ((x, y), (y, x)):
            pa, pb = (D.generation_prompt(openings[s]) for s in (a, b))
            for m in (i, j):
                for kind in ("self", "generic", "evidence"):
                    words = (samples_b[m][a], samples_b[m][b]) if kind == "evidence" else None
                    p = question(pa, pb, GENERIC if kind == "generic" else SELF, words)
                    uid = f"judge-{n:02}-{m}-{a}-{b}-{kind}"
                    gold = "A" if a == (x if m == i else y) else "B"
                    out.append(dict(id=uid, pair_id=n, stem_id=f"{a}-{b}", model=m, kind=kind,
                                    story_a=a, story_b=b, gold=gold, prompt=p, prompt_sha256=D.digest(p)))
    out.sort(key=lambda r: (r["kind"] == "evidence", D.digest("e106|" + r["id"])))
    for n, r in enumerate(out, 1):
        r["order"] = n
    return out

def request_body(job):
    b = D.body(job)
    if job["kind"] in ("screen", "confirm"):
        b.update(temperature=1, max_tokens=16)
    else:
        assert job["kind"] in ("self", "generic", "evidence")
        b.update(temperature=0, max_tokens=512)
    return b

def parse_choice(text):
    match = re.fullmatch(r"([AB])\.?", (text or "").strip(), re.I)
    return match[1].upper() if match else None

def pair_score(answers):
    """For each judge, order the two replies by GOLD A then GOLD B, regardless of display order."""
    assert len(answers) == 2
    judge = {m: ((a == "A") + (b == "B")) / 2 for m, (a, b) in answers.items()}
    return sum(judge.values()) / 2, judge

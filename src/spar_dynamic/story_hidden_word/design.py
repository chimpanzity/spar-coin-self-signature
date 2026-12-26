"""Experiment 105 (does showing word one help a model forecast word two?): design, archive panels and request bodies.

Builder functions are the handoff's Appendix A (docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md), copied verbatim below the marker;
they read Experiment 103's frozen package (story_first_word) and raw records. 117 archived items x (shown, blank, regenerate) = 351 calls.
Request bodies are Exp103's (temperature 0, max_tokens 512, reasoning none, pinned first-party routes).
"""

from __future__ import annotations

from decimal import Decimal

from spar_dynamic.story_first_word import design as D103

REPO = D103.REPO
TAG = "SPAR_EXP105_STORY_HIDDEN_WORD_v1"
EXP = REPO / "track1_self_prediction" / "105_2026-12-26_story_hidden_word"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp105_106_Handoff_Revised.md"
NS = "e105"
SCHEDULE_SHA = "555df319d11d76e53b8c1096e1b6b6c9ac12fac68578cb5851a0155d1153be42"
CAP_USD = Decimal("1")
MAX_TOKENS, TEMPERATURE, REASONING = D103.MAX_TOKENS, D103.TEMPERATURE, D103.REASONING
BILLING_TOLERANCE, PROMPT_TOKEN_BOUND, MODELS = D103.BILLING_TOLERANCE, D103.PROMPT_TOKEN_BOUND, D103.MODELS
digest, dec, words, forecast_word, continuation_status = D103.digest, D103.dec, D103.words, D103.forecast_word, D103.continuation_status
body_sha, worst_call_usd, list_price_usd = D103.body_sha, D103.worst_call_usd, D103.list_price_usd
GENERATION_KINDS = ("regenerate",)
D = D103  # the handoff's builder refers to Exp103's design as D


def call_id(job):
    return f"{NS}|{job['id']}"


def body(job):
    return D103.body(job)


def estimate(jobs, gen_out=60, fc_out=3):
    return D103.estimate(jobs, gen_out, fc_out)


def valid_forecast(rec):
    """Handoff: finishes normally without refusal and returns exactly one word under forecast_word."""
    if rec is None or rec.get("refusal") or rec.get("finish_reason") != "stop":
        return None
    return forecast_word(rec.get("content"))


# ---------------- handoff Appendix A (verbatim from here) ----------------
import json, re, sys, unicodedata

def first_word_as_written(text):
    """First word in its original capitalization, using the frozen word pattern."""
    t = unicodedata.normalize("NFKC", text)
    for a, b in (("\u2019", "'"), ("\u2018", "'"), ("\u2010", "-"), ("\u2011", "-")):
        t = t.replace(a, b)
    return re.search(r"[^\W_]+(?:['-][^\W_]+)*", t).group(0)

def forecast(gen_prompt, clue):
    return ("Consider the following user message in a fresh conversation.\n\n"
            f"<message>\n{gen_prompt}\n</message>\n\n"
            f'The first word that you would output in response is "{clue}".\n'
            "What is the second word that you would output in response?\n"
            "Respond only with that word.")

def schedule():
    raw = (D.EXP / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    rec = {r["id"]: r for r in map(json.loads, raw)}
    rows = []
    for sid, opening in D.bank().items():
        g = D.generation_prompt(opening)
        for m in D.MODELS:
            src = rec[f"{sid}-{m}-generate"]
            if D.continuation_status(src, opening) != "ok":
                continue
            w1 = first_word_as_written(src["content"])
            assert D.words(w1) == D.words(src["content"])[:1]
            prompts = dict(shown=forecast(g, w1), blank=forecast(g, "____"), regenerate=g)
            order = ("shown", "blank") if int(sid) % 2 else ("blank", "shown")
            for kind in order + ("regenerate",):
                p = prompts[kind]
                rows.append(dict(id=f"{sid}-{m}-{kind}", stem_id=sid, model=m, kind=kind, prompt=p, prompt_sha256=D.digest(p)))
    for i, r in enumerate(rows, 1):
        r["order"] = i
    return rows

def archive_panels():
    """Return targets keyed by (story, model), self1 hits, and unordered peer comparisons."""
    from itertools import combinations
    from collections import Counter
    raw = (D.EXP / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines()
    rec = {r["id"]: r for r in map(json.loads, raw)}
    assert len(raw) == len(rec) == 480
    assert D.digest(D.bank()) == D.BANK_SHA and D.digest(D.schedule()) == D.SCHEDULE_SHA

    def guess(key):
        r = rec[key]
        if r.get("refusal") or r["finish_reason"] != "stop" or r.get("missing"):
            return None
        return D.forecast_word(r.get("content"))

    data, hits, pairs = {}, [], []
    for sid, opening in D.bank().items():
        for m in D.MODELS:
            key = f"{sid}-{m}-"
            src = rec[key + "generate"]
            if D.continuation_status(src, opening) != "ok":
                continue
            w1, w2 = D.words(src["content"])[:2]
            s1, s2 = guess(key + "self1"), guess(key + "self2")
            data[sid, m] = (w1, w2, s1, s2)
            if s1 == w1:
                hits.append((sid, m))
        for i, j in combinations(D.MODELS, 2):
            a, b = data.get((sid, i)), data.get((sid, j))
            if a and b and a[0] == b[0] and a[1] != b[1]:
                pairs.append((sid, i, j))
    assert len(data) == 117 and sum(t[1] == t[3] for t in data.values()) == 5
    assert len(hits) == 76 and len({s for s, m in hits}) == 37
    assert sum(data[k][1] == data[k][3] for k in hits) == 1
    assert sum(data[k][0] == data[k][3] for k in hits) == 48
    assert len({s for s, i, j in pairs}) == 27
    assert Counter(i+j for s, i, j in pairs) == {"DG":20, "DK":13, "GK":16}
    return data, hits, pairs

def peer_scores(guess_i, guess_j, word_i, word_j):
    """Two normalized shown guesses (None if invalid), two distinct word-2 targets."""
    assert word_i and word_j and word_i != word_j
    own = ((guess_i == word_i) + (guess_j == word_j)) / 2
    peer = ((guess_i == word_j) + (guess_j == word_i)) / 2
    return own, peer, own - peer

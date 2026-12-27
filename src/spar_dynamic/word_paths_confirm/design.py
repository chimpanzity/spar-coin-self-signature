"""Experiment 108 (Word Paths confirmation on the 22 held-out menus) design.

Schedules, prompts, parser, eligibility gate, per-unit contrasts and the menu estimator come from reference.py (the handoff appendix,
verbatim). This module adds paths, constants, expected digests, the Stage 1 key builder (independent reparse of raw replies), helper
pins, and the cost estimate. Request bodies are word_paths.design.request_body(row) unchanged (temperature 0, max_tokens 128,
reasoning effort none, no seed, pinned endpoint without fallbacks).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as R
from spar_dynamic.word_paths_confirm import reference as Q

REPO = X.REPO
TAG = Q.TAG
EXP = REPO / "track1_self_prediction" / "108_2026-12-27_word_paths_confirm"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp108_Word_Paths_Confirmation_and_Simulation_Handoff_v2.md"
PIN = "e8855606abb872a25725f67d965538d59a8ce830"
PINNED = ["track1_self_prediction/107_2026-12-26_word_paths_pilot/menus_107.txt", "src/spar_dynamic/word_paths",
          "src/spar_dynamic/word_paths_distributional", "src/spar_dynamic/word_paths_hidden_step"]
D107 = REPO / "track1_self_prediction" / "107d_2026-12-27_word_paths_hidden_step"
SEED = Q.SEED
ARMS = Q.ARMS
MODELS = Q.MODELS
MENUS = Q.MENUS
ORDERS = tuple(R.ORDERS)
PREFIX = "e108|"
WORKERS = 8
QUALITY_BLOCKS = 8
CAP_USD = Decimal("6")  # 108 alone, both stages, retries and unresolved charges included
MIN_KEYS = 200
STATUS_DONE = "AWAITING_108_REVIEW"
EXPECTED = dict(Q.EXPECTED)
LABEL = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
PAIRS = Q.PAIRS
PLACE_ONLY = Q.PLACE_ONLY
digest = X.digest


def stage1(b=None):
    return Q.stage1(b or X.bank())


def stage1_digests(b, first):
    return dict(bank=digest(b), stage1=digest(first), stage1_requests=Q.V.body_digest(first))


def keys_from(b, first, calls):
    """Independent reparse of every Stage 1 raw reply. Returns (targets, records, unresolved): targets only for legal paths; records keep
    the job ID, response ID, request hash, parsed path, positions, status and route for every resolved unit."""
    targets, records, unresolved = {}, [], []
    for r in first:
        rec = calls.get(r["id"])
        u = (r["menu"], r["order"], r["model"])
        if rec is None:
            unresolved.append(r["id"])
            continue
        tup, status, _ = Q.evaluate(rec, r, b)
        pos = X.positions(tup, 5, X.layout(b, r["menu"], r["order"])) if tup else None
        records.append(dict(menu=r["menu"], order=r["order"], model=r["model"], g_id=r["id"], response_id=rec.get("response_id"),
                            body_sha256=rec.get("body_sha256"), base_hash=r["base_hash"], prompt_sha256=rec.get("prompt_sha256"),
                            status=status, place=tup[0] if tup else "", thing=tup[1] if tup else "", type=tup[2] if tup else "",
                            place_pos=pos[0] if pos else "", thing_pos=pos[1] if pos else "", type_pos=pos[2] if pos else "",
                            raw=rec.get("content") or "", finish_reason=rec.get("finish_reason"), provider=rec.get("returned_provider"),
                            returned_model=rec.get("returned_model")))
        if tup is not None:
            targets[u] = tup
    return targets, records, unresolved


def gate(b, targets):
    """(ok, detail): at least 200 valid keys per model and every model x menu cell non-empty (the appendix's eligible())."""
    per = {d: sum(1 for u in targets if u[2] == d) for d in MODELS}
    try:
        Q.eligible(b, targets)
        return True, per
    except ValueError as e:
        return False, f"{e}: {per}"


def pos_of(b, m, o, path):
    L = X.layout(b, m, o)
    out = [L["place"][path[0]]]
    if len(path) > 1:
        out.append(L["thing"][tuple(path[:2])])
    if len(path) > 2:
        out.append(L["type"][tuple(path[:3])])
    return tuple(out)


def estimate(rows):
    """107d billed basis: per-model prompt tokens per character over all 107d calls, and 107d completion means by reply shape (one word:
    P0/H0/T1/T0/S1/S0; two words: G1; full path: G2). 108: one word T1, S1, T0, S0, F1, X1, I1; two words W1, IW1; full path G, G2."""
    from spar_dynamic.word_paths_hidden_step import design as C107D
    calls = [__import__("json").loads(x) for x in (D107 / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    prompts = {r["id"]: r["prompt"] for r in C107D.build()[3]}
    shape = {"P0": "one", "H0": "one", "T1": "one", "T0": "one", "S1": "one", "S0": "one", "G1": "two", "G2": "path"}
    per = {}
    for d in MODELS:
        cs = [c for c in calls if c["model"] == d]
        per[d] = dict(tokens_per_char=sum(c["prompt_tokens"] for c in cs) / sum(len(prompts[c["id"]]) for c in cs),
                      **{f"completion_{s}": (lambda v: sum(v) / len(v))([c["completion_tokens"] for c in cs if shape[c["cond"]] == s])
                         for s in ("one", "two", "path")})
    want = {c: "one" for c in ("T1", "S1", "T0", "S0", "F1", "X1", "I1")} | {"W1": "two", "IW1": "two", "G": "path", "G2": "path"}
    tot = {d: Decimal(0) for d in MODELS}
    for r in rows:
        d = r["model"]
        pi, po = X.ROUTES[d]["price"]
        pt = Decimal(str(per[d]["tokens_per_char"])) * len(r["prompt"])
        ct = Decimal(str(per[d][f"completion_{want[r['cond']]}"]))
        tot[d] += (pt * pi + ct * po) / Decimal(1_000_000)
    worst = sum((X.worst_call_usd(r) for r in rows), Decimal(0))
    return {d: float(round(v, 4)) for d, v in tot.items()} | dict(total=float(round(sum(tot.values()), 4)), worst_case=float(round(worst, 4)),
                                                                 max_prompt_chars=max(len(r["prompt"]) for r in rows),
                                                                 basis={d: {k: round(v, 3) for k, v in x.items()} for d, x in per.items()})

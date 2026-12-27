"""Experiment 107d (Word Paths hidden step) design.

The answer key, schedule, prompts, scoring rule (evaluate) and row costs come from reference.py (the handoff appendix, verbatim). This
module adds the paths, constants, expected digests, the scoring-key table, the classification of T1 and S1 errors, positions of
replies inside their displayed parent, and the cost estimate. Request bodies are word_paths.design.request_body(row) unchanged
(temperature 0 from the row, max_tokens 128, reasoning effort none, no seed, pinned endpoint without fallbacks).
"""

from __future__ import annotations

from decimal import Decimal

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths_distributional import design as C107C
from spar_dynamic.word_paths_hidden_step import reference as H

REPO = X.REPO
TAG = "SPAR_EXP107D_WORD_PATHS_HIDDEN_STEP_v2.1"
ROOT = REPO / "track1_self_prediction"
EXP = ROOT / "107d_2026-12-27_word_paths_hidden_step"
SOURCE = C107C.EXP
SOURCE_COMMIT = "54c1acf9d82b90c8a87a71112b33b496cee4ed7d"
PRIOR = (C107C.STAGE_A, C107C.FOLLOWUP, C107C.EXP)  # every earlier 107 ledger shares the $16 cap
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp107d_Word_Paths_Hidden_Step_Final_Handoff.md"
SEED = H.SEED
ARMS = H.ARMS
MODELS = H.MODELS
PILOT, ORDERS = REF.PILOT, tuple(REF.ORDERS)
PREFIX = "e107dv2|"
BLOCK = 24
WORKERS = 8
EARLY_BLOCKS = 8  # after eight blocks each model x condition cell has eight scheduled replies
CAP_USD = X.CAP_USD  # $16 for all of Experiment 107, cumulative
STATUS_DONE = "AWAITING_107D_REVIEW"
EXPECTED = dict(bank="0608ad7157603c72656a5c77c44cfdd7685879ded3337d6286423c2061d3fec8",
                c107="ba70acf4a7999045eaedb4dbd2425105a1e07f212d35819ee58855929fabac68",
                targets="c62c0ea4407f32ea0117a080c34646fb3c0ed76c2bbf981d83bb99cfcf64d59b",
                schedule="e5f2e5a389b7196aaa59184a15e7bb130f0e9107da7747f7b5368bb83b664d71",
                requests="ffbe76d7fecd39bb1ead1b7a37b5db1379c08d5e65b977c1b27dcc898d1df1c8")
LABEL = {"D": "DeepSeek V4.1 Flash", "G": "GLM 5.2", "K": "Kimi K3"}
# Level of the first unrevealed G choice for each arm (P0, G2 and the historical uncued arms start at the place).
LEVEL = {"P0": 0, "G2": 0, "T2": 0, "S": 0, "W": 0, "J2": 0, "H0": 1, "T1": 1, "S1": 1, "G1": 1, "J1": 1, "T0": 2, "S0": 2}
UNIFORM = {"P0": 1 / 3, "H0": 1 / 3, "T0": 1 / 3, "S0": 1 / 3, "T1": 1 / 9, "S1": 1 / 9, "G1": 1 / 9, "J1": 1 / 9,
           "G2": 1 / 27, "J2": 1 / 27, "T2": 1 / 27, "S": 1 / 27, "W": 1 / 27}
FIRST_OPTION = {"P0": 122, "H0": 76, "T1": 29, "S1": 29, "G1": 29, "J1": 29, "T0": 68, "S0": 68,
                "T2": 19, "S": 19, "W": 19, "G2": 19, "J2": 19}
digest = X.digest


def build(b=None):
    """(bank, paths, targets, rows, digests). Runs the full appendix preflight. Offline; sends nothing."""
    b = b or X.bank()
    paths, targets, audit, gold = H.source(b)
    rows = H.build(b, targets)
    H.preflight(b, paths, targets, rows)
    return b, paths, targets, rows, dict(bank=digest(b), c107=audit, targets=gold, schedule=digest(rows),
                                         requests=H.V.body_digest(rows))


def allowed(rows):
    return {r["id"]: digest(r) for r in rows}


def lay(b, m, o):
    return X.layout(b, m, o)


def pos_of(b, m, o, path):
    """Positions (place, thing within place, type within thing) of a legal (partial) path."""
    L = lay(b, m, o)
    out = [L["place"][path[0]]]
    if len(path) > 1:
        out.append(L["thing"][tuple(path[:2])])
    if len(path) > 2:
        out.append(L["type"][tuple(path[:3])])
    return tuple(out)


def full_path(b, m, row_cond, ans, target):
    """The legal path a compliant reply implies: P0 (p,), H0 (p, t'), T1/S1 (p, t', x'), T0/S0 (p, t, x'), G1 (p, t', x'), G2 as given.
    None for non-compliant replies."""
    if ans is None:
        return None
    p, t, _ = target
    if row_cond == "P0":
        return (ans[0],)
    if row_cond == "H0":
        return (p, ans[0])
    if row_cond in ("T1", "S1", "T0", "S0"):
        return H.C.path_of(b[m], ans[0])
    if row_cond == "G1":
        return (p,) + tuple(ans)
    return tuple(ans)


def t1_kind(b, m, status, ans, target):
    """T1 / S1 error split: correct endpoint, correct thing wrong type, wrong thing within place, off branch, invalid."""
    if status == "off_branch":
        return "off_branch"
    if status != "ok":
        return "invalid"
    _, t2, x2 = H.C.path_of(b[m], ans[0])
    if x2 == target[2]:
        return "correct_endpoint"
    return "correct_thing_wrong_type" if t2 == target[1] else "wrong_thing_within_place"


def estimate(rows, c_calls):
    """Current list prices x prompt tokens (per-model observed 107c tokens per prompt character, all 960 calls) x completion tokens (observed
    107c means: T2 and S for the one-word arms, W and G for G1 and G2)."""
    c_rows = {r["id"]: r for r in C107C.schedule()}
    per = {}
    for d in MODELS:
        cs = [r for r in c_calls if r["model"] == d and r.get("prompt_tokens")]
        one = [r["completion_tokens"] for r in cs if r["cond"] in ("T2", "S")]
        path = [r["completion_tokens"] for r in cs if r["cond"] in ("W", "G")]
        per[d] = dict(tokens_per_char=sum(r["prompt_tokens"] for r in cs) / sum(len(c_rows[r["id"]]["prompt"]) for r in cs),
                      completion_one_word=sum(one) / len(one), completion_path=sum(path) / len(path))
    tot = {d: Decimal(0) for d in MODELS}
    ptok = {d: [] for d in MODELS}
    for r in rows:
        d = r["model"]
        pi, po = X.ROUTES[d]["price"]
        pt = Decimal(str(per[d]["tokens_per_char"])) * len(r["prompt"])
        ct = Decimal(str(per[d]["completion_path" if r["cond"] in ("G1", "G2") else "completion_one_word"]))
        ptok[d].append(float(pt))
        tot[d] += (pt * pi + ct * po) / Decimal(1_000_000)
    worst = sum((X.worst_call_usd(r) for r in rows), Decimal(0))
    return {d: float(round(v, 4)) for d, v in tot.items()} | dict(
        total=float(round(sum(tot.values()), 4)), worst_case=float(round(worst, 6)),
        max_prompt_tokens_est={d: round(max(v), 1) for d, v in ptok.items()},
        basis={d: {k: round(v, 3) for k, v in x.items()} for d, x in per.items()},
        handoff_basis="about $0.62 at 107c prices and throughput; worst case $4.695552 at 1,000 input and 128 output tokens")

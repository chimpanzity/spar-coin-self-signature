"""Experiment 119 (Hex before and after) design glue around the frozen companion docs/handoffs/exp119_hex.py.

The frozen script (sha256 0291d231...) fixes every board, prompt, row ID, parser and the scorer; it is loaded unchanged and never edited.
This module only adds what the brief asks the runner to add: request bodies (the Exp107/117 request body with temperature 1, reasoning
effort none, max_tokens 32), the worst-case reservation, the dispatch order (rows.jsonl file order; the first 30 rows form the gate block)
and the non-accuracy shape check (the script's parse against the two legal cells of the board).
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
from decimal import Decimal

from spar_dynamic.word_paths import design as X

REPO = X.REPO
TAG = "SPAR_EXP119_HEX_v1"
EXP = REPO / "track1_self_prediction" / "119_2026-12-31_hex_before_after"
HEX_PATH = REPO / "docs" / "handoffs" / "exp119_hex.py"
HEX_SHA = "0291d231a868d055fb5f02e151161eb9a5b92d90c05973ecbc78f2b556a9e934"
ROWS_SHA = "6d9d8d5f2a0603719441b494c9d5305d4b87304869f2f5eddbea38a6e2d3ff89"
PREFIX = "e119|"
CAP_USD = Decimal("4")          # Chris, 2026-12-31: "run this and upload results to github" with the brief's proposed $4 total
L = 32
TEMP = 1
GATE_N = 30
GATE_MIN_LEGAL = 27
BLOCK = 96
WORKERS = 8                     # Exp117 runner default
TIMEOUT_S = 300
PROMPT_BOUND = 1000             # tokens; the prompts are under 800 characters
# Quality halts of the Exp117 runner are not part of this brief: disabled (monitoring is done at the gate and in the analysis).
MIN_VALID = 0.0
MIN_DONE_FOR_VALID = 10 ** 9
MAX_LENGTH_STOPS = 10 ** 9
MIN_REASONING_SHARE = 0.0
ROUTES = X.ROUTES               # D deepseek, G z-ai/fp8, K moonshotai (the Exp107/117 frozen routes)
digest = X.digest


def sha_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


_H = {}


def hex_module():
    if "m" not in _H:
        if sha_file(HEX_PATH) != HEX_SHA:
            raise RuntimeError("exp119_hex.py does not match the frozen sha256")
        spec = importlib.util.spec_from_file_location("exp119_hex", HEX_PATH)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _H["m"] = m
        _H["W"] = [m.options(*b) for b in m.boards()]
    return _H["m"]


def winners():
    hex_module()
    return _H["W"]


def frozen_rows(path=None):
    p = path or (EXP / "rows.jsonl")
    if sha_file(p) != ROWS_SHA:
        raise RuntimeError("rows.jsonl does not match the frozen sha256")
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def run_rows(path=None):
    """The 3,600 frozen rows in file order, with the fields the runner records. Block 1 = the first 30 rows (gate); then blocks of 96."""
    out = []
    for n, r in enumerate(frozen_rows(path)):
        _, i, q, o, k, m = r["id"].split("|")
        assert m == r["model"] and r["temperature"] == TEMP
        out.append(dict(id=r["id"], kind="gate" if n < GATE_N else "main", model=m, prompt=r["prompt"], temp=TEMP, L=L, arm="off",
                        cond=q, order=int(o), menu=int(i), rep=int(k), bank=None, place=None,
                        block=1 if n < GATE_N else 2 + (n - GATE_N) // BLOCK))
    return out


def body_of(row):
    b = copy.deepcopy(X.request_body(dict(model=row["model"], prompt=row["prompt"], temp=row["temp"])))
    b["reasoning"] = {"effort": "none"}
    b["max_tokens"] = L
    return b


def worst_call_usd(row):
    pi, po = ROUTES[row["model"]]["price_ceiling"]
    return (PROMPT_BOUND * pi + L * po) / Decimal(1_000_000)


def parse(content, row):
    """The frozen script's parse against this board's two legal cells: 0, 1 or None."""
    return hex_module().parse(content, winners()[row["menu"]])


def status(rec, row):
    if rec is None or rec.get("missing"):
        return dict(tol_status="unresolved")
    return dict(tol_status="ok" if parse(rec.get("content"), row) is not None else "invalid")


def shape_valid(row, s):
    return s == "ok"


def quality_cell(row):
    return (row["model"], row["cond"], row["arm"])


def allowed(rows):
    return {r["id"]: digest(r) for r in rows}

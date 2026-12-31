"""Experiment 120 (Hex, habit first) design glue around the frozen companion docs/handoffs/exp120_hex.py (sha256 202b309f...).

The frozen script fixes boards, prompts, row IDs, the habit rule, Stage 2 selection, the parser and the scorer; it is loaded unchanged.
This module adds request bodies (Exp119 body with max_tokens 64), the worst-case reservation, dispatch order (file order; the first 30
Stage 1 rows form the format-check block) and the shape check (the script's parse against the board's two marked cells).
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
from decimal import Decimal

from spar_dynamic.word_paths import design as X

REPO = X.REPO
TAG = "SPAR_EXP120_HEX_v1"
EXP = REPO / "track1_self_prediction" / "120_2026-12-31_hex_habit_first"
HEX_PATH = REPO / "docs" / "handoffs" / "exp120_hex.py"
HEX_SHA = "202b309f16d365eef560eaebf6d205775261e1e3e195bd7e1d693d28a9b58a59"
ROWS1_SHA = "36b27d247444958ef8b299fa9c46c747a6ec120691abd6fc3922b45ffa4e4bf2"
PREFIX = "e120|"
CAP_USD = Decimal("4")          # handoff's proposed cap; Chris: "run this next one and upload to github when done"
L = 64
TEMP = 1
GATE_N = 30
GATE_MIN_LEGAL = 27
DROP_UNREADABLE = 0.20          # a model with more than 20% unreadable Stage 1 replies is dropped
BLOCK = 96
WORKERS = 8
TIMEOUT_S = 300
PROMPT_BOUND = 1000
MIN_VALID = 0.0                 # Exp117 quality halts are not part of this handoff
MIN_DONE_FOR_VALID = 10 ** 9
MAX_LENGTH_STOPS = 10 ** 9
MIN_REASONING_SHARE = 0.0
ROUTES = X.ROUTES
digest = X.digest


def sha_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


_H = {}


def hex_module():
    if "m" not in _H:
        if sha_file(HEX_PATH) != HEX_SHA:
            raise RuntimeError("exp120_hex.py does not match the frozen sha256")
        spec = importlib.util.spec_from_file_location("exp120_hex", HEX_PATH)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _H["m"] = m
        _H["W"] = [m.options(*b) for b in m.boards()]
    return _H["m"]


def winners():
    hex_module()
    return _H["W"]


def load_rows(path, sha=None):
    if sha and sha_file(path) != sha:
        raise RuntimeError(f"{path.name} does not match the frozen sha256")
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def run_rows(path, stage, sha=None):
    """Frozen rows in file order with the fields the runner records. Stage 1: block 1 = first 30 rows (format check), then blocks of 96."""
    out = []
    for n, r in enumerate(load_rows(path, sha)):
        _, st, i, q, k, m = r["id"].split("|")
        assert st == stage and m == r["model"] and r["temperature"] == TEMP
        if stage == "s1":
            kind, block = ("gate", 1) if n < GATE_N else ("stage1", 2 + (n - GATE_N) // BLOCK)
        else:
            kind, block = "stage2", 1 + n // BLOCK
        out.append(dict(id=r["id"], kind=kind, stage=st, model=m, prompt=r["prompt"], temp=TEMP, L=L, arm="off", cond=q, order=None,
                        menu=int(i), rep=int(k), bank=None, place=None, block=block))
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

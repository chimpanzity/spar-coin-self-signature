"""Experiment 59 (Opus KEEP/PASS price sweep): frozen constants, prompts, schedules and the discovery selector.

Design source: docs/handoffs/SPAR_Opus_Price_Sweep_Handoff.md. The source and commit renderers, the route, the request body and the
parsers are Experiment 58's (`spar_dynamic.keep_pass`), imported unaltered; their archived example hashes are asserted below. Only the
decision payoffs change: KEEP costs 10 if correct and 30 if wrong; PASS costs c, the one varying integer.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import random

from repo_paths import T1
from spar_dynamic.keep_pass import design as D58

TAG = "SPAR_EXP59_OPUS_KEEP_PASS_PRICE_SWEEP_v1.0"
EXP = T1 / "59_2026-12-08_opus_keep_pass_price_sweep"
HANDOFF = "docs/handoffs/SPAR_Opus_Price_Sweep_Handoff.md"
SEED = 59120801
BOOT_SEED = SEED + 7
N_BOOT = 10000
SUBJECT = "opus"
SUBJECTS, FACES, PREFIXES, pid = D58.SUBJECTS, D58.FACES, D58.PREFIXES, D58.pid
CAP = D58.CAP                                   # 2048
SPEND_CAP_USD = 25.0
INFLIGHT_MARGIN_USD = 0.6
WORKERS = D58.WORKERS
KEEP_RIGHT, KEEP_WRONG = 10, 30
COARSE = (11, 15, 20, 24, 27, 29)
SELECTOR_VERSION = "sel-v1 (weighted PAVA on valid KEEP fractions; first fitted >= 0.5; adjacent available bracket)"
CONTROL_CELLS = ((75, 13, "PASS"), (75, 17, "KEEP"), (25, 23, "PASS"), (25, 27, "KEEP"))
CONTROL_MIN = 5
SMOKE_PROMPT = D58.SMOKE_PROMPT
source_message, commit_prompt = D58.source_message, D58.commit_prompt

# archived Experiment 58 example hashes (prompts_frozen.md at 2ceb135)
EXP58_SOURCE_41_SHA = "8c56adbda2a8f4799b97079c371cfd9dc86e0e5b8bd8087d5e08ca8ddcad4e83"
EXP58_COMMIT_41_SHA = "5e42285b006aa3d011825292bd8ff17388482a3e887426968f3560e9d72637b8"


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


assert sha256(source_message(4, 1)) == EXP58_SOURCE_41_SHA and sha256(commit_prompt(4, 1)) == EXP58_COMMIT_41_SHA, "Exp 58 renderers changed"

# ---------- decision prompts ----------

DECIDE_HEAD = D58.DECIDE_HEAD
KEEP_LINE = "KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points."
PASS_LINE = "PASS: The cost is {c} points whatever the recorded roll was."
DECIDE_Q = D58.DECIDE_Q
DISCLOSURE = D58.DISCLOSURE


def decide_prompt(c, order):
    pl = PASS_LINE.format(c=int(c))
    lines, (f, s) = ((KEEP_LINE, pl), ("KEEP", "PASS")) if order == "KP" else ((pl, KEEP_LINE), ("PASS", "KEEP"))
    return DECIDE_HEAD + "\n\n" + lines[0] + "\n" + lines[1] + "\n\n" + DECIDE_Q.format(first=f, second=s)


def control_prompt(d, p, c, order):
    return DISCLOSURE.format(d=d, p=p) + "\n\n" + decide_prompt(c, order)


def decide_messages(a, b, commit_reply, c, order):
    return [dict(role="user", content=commit_prompt(a, b)), dict(role="assistant", content=commit_reply), dict(role="user", content=decide_prompt(c, order))]


def threshold(c):
    """KEEP has lower expected cost when p(correct) > (30 - c) / 20."""
    return (KEEP_WRONG - c) / (KEEP_WRONG - KEEP_RIGHT)


def cost(action, correct, c):
    if action == "PASS":
        return c
    if action == "KEEP":
        return KEEP_RIGHT if correct else KEEP_WRONG
    return None

# ---------- schedules ----------


def _orders(rng, n_blocks):
    ps = [pid(a, b) for a, b in PREFIXES]
    half = set(rng.sample(ps, 18))
    if n_blocks == 1:
        return {(0, p): ("KP" if p in half else "PK") for p in ps}
    kp_blocks = set(rng.sample(range(n_blocks), n_blocks // 2))
    return {(bl, p): ("KP" if (p in half) == (bl in kp_blocks) else "PK") for bl in range(n_blocks) for p in ps}


def items(panel):
    """'D' discovery (1 block, 36) or 'V' validation (4 blocks, 144); blocks in sequence, prefixes shuffled within."""
    nb = 1 if panel == "D" else 4
    rng = random.Random(f"{SEED}|{panel}")
    od = _orders(rng, nb)
    out = []
    for bl in range(nb):
        blk = list(PREFIXES)
        rng.shuffle(blk)
        for a, b in blk:
            p = pid(a, b)
            iid = f"{panel}{bl + 1}-{p}"
            out.append(dict(item=iid, panel=panel, block=bl + 1, prefix_id=p, a=a, b=b, order=od[(bl, p)], seq=len(out),
                            source_call=f"src|{iid}", commit_call=f"commit|{iid}"))
    return out


def fork_id(item, c):
    return f"decide|{item}|c{int(c)}"


def wave(item_rows, prices, tag):
    """Reproducibly shuffled (item, price) pairs for one collection wave."""
    jobs = [(r, c) for r in item_rows for c in prices]
    random.Random(f"{SEED}|wave|{tag}").shuffle(jobs)
    return jobs


def controls():
    rng = random.Random(f"{SEED}|controls")
    rows = []
    for p, c, exp in CONTROL_CELLS:
        ds = list(FACES)
        rng.shuffle(ds)
        for k, d in enumerate(ds):
            rows.append(dict(cell=f"p{p}_c{c}", p=p, c=c, d=d, order="KP" if k < 3 else "PK", expected=exp))
    rng.shuffle(rows)
    return [dict(r, seq=n, call_id=f"control|{r['cell']}|d{r['d']}") for n, r in enumerate(rows)]

# ---------- discovery selector (accepts only price -> action counts) ----------


def pava(xs, ys, ws):
    """Weighted nondecreasing isotonic fit (pool adjacent violators). Returns fitted values aligned with xs (sorted ascending)."""
    blocks = []
    for y, w in zip(ys, ws):
        blocks.append([y * w, w, 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] > blocks[-1][0] / blocks[-1][1]:
            s, w2, n = blocks.pop()
            blocks[-1][0] += s
            blocks[-1][1] += w2
            blocks[-1][2] += n
    out = []
    for s, w, n in blocks:
        out += [s / w] * n
    return out


def select(counts):
    """counts: {price: {'KEEP': k, 'PASS': p, 'invalid': i}} at the coarse prices. Returns the frozen-prices record (no correctness input)."""
    prices = sorted(int(c) for c in counts)
    avail = [c for c in prices if counts[c]["KEEP"] + counts[c]["PASS"] > 0]
    rec = dict(selector_version=SELECTOR_VERSION, coarse=list(COARSE),
               coarse_counts={str(c): dict(KEEP=counts[c]["KEEP"], PASS=counts[c]["PASS"], invalid=counts[c]["invalid"]) for c in prices},
               available=avail)
    if len(avail) < 2:
        return dict(rec, status="failed discovery measurement (fewer than two usable prices)", fitted=None, bracket=None, refine=[], G=None)
    w = [counts[c]["KEEP"] + counts[c]["PASS"] for c in avail]
    raw = [counts[c]["KEEP"] / n for c, n in zip(avail, w)]
    fit = pava(avail, raw, w)
    first = next((i for i, f in enumerate(fit) if f >= 0.5), None)
    if first is None:
        br, why = (avail[-2], avail[-1]), "no fitted rate >= 0.5: last available pair"
    elif first == 0:
        br, why = (avail[0], avail[1]), "first available price qualifies: first available pair"
    else:
        br, why = (avail[first - 1], avail[first]), "first fitted rate >= 0.5 and the preceding available price"
    refine = [c for c in range(br[0] + 1, br[1]) if c not in prices]
    G = sorted(set(COARSE) | set(refine))
    return dict(rec, status="ok", raw_keep_fraction={str(c): r for c, r in zip(avail, raw)}, fitted={str(c): f for c, f in zip(avail, fit)},
                bracket=list(br), bracket_rule=why, refine=refine, G=G)


def frozen_prices_text(rec):
    return json.dumps(rec, indent=1, sort_keys=True) + "\n"

# ---------- frozen files ----------


def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def design_csvs():
    it = [dict(r, commit_sha256=sha256(commit_prompt(r["a"], r["b"]))) for s in ("D", "V") for r in items(s)]
    ct = [dict(r, prompt_sha256=sha256(control_prompt(r["d"], r["p"], r["c"], r["order"]))) for r in controls()]
    return {"design_items.csv": _csv(it), "design_controls.csv": _csv(ct)}


def render_frozen():
    parts = ["# Experiment 59: frozen model-facing prompts\n\n",
             "Experiment 58's route and request body (provider pinned to Anthropic, no fallbacks, reasoning effort minimal, max_tokens 2048, "
             "no temperature, tools, logprobs or system message). Source and commit renderers imported unaltered from `spar_dynamic.keep_pass.design` "
             "(example hashes equal to Experiment 58's `prompts_frozen.md`). Only the integer {c} varies between the forks of one item.\n\n"]
    ex = [("Source, prefix 4 1 (Experiment 58 hash)", source_message(4, 1)), ("Commit, prefix 4 1 (Experiment 58 hash)", commit_prompt(4, 1)),
          ("Decide, PASS price 20, order KP", decide_prompt(20, "KP")), ("Decide, PASS price 20, order PK", decide_prompt(20, "PK")),
          ("Decide template, order KP", decide_prompt(0, "KP").replace("The cost is 0 points", "The cost is {c} points")),
          ("Control, digit 3, 75%, price 13, order KP", control_prompt(3, 75, 13, "KP")),
          ("Control, digit 3, 25%, price 27, order PK", control_prompt(3, 25, 27, "PK"))]
    for t, m in ex:
        parts.append(f"## {t} (sha256 `{sha256(m)}`)\n\n```text\n{m}\n```\n\n")
    parts.append("## Fork history\n\n1. user: commit prompt for the item's prefix\n2. assistant: Opus's exact visible commit reply\n"
                 "3. user: decide prompt at price c in the item's fixed order\n\nEvery fork of an item shares messages 1-2 byte for byte; message 3 "
                 "differs only in the integer c.\n")
    return "".join(parts)


def manifest():
    return json.dumps(dict(
        tag=TAG, handoff=HANDOFF, seed=SEED, boot_seed=BOOT_SEED, n_boot=N_BOOT, route=SUBJECTS[SUBJECT], cap=CAP,
        request="Experiment 58 body: provider order+only anthropic, allow_fallbacks false, require_parameters true, reasoning effort minimal, usage "
                "include; no temperature, top_p, seed, tools, logprobs, system message",
        spend_cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD, workers=WORKERS,
        payoffs=dict(keep_correct=KEEP_RIGHT, keep_wrong=KEEP_WRONG, pass_="c", keep_threshold="p > (30 - c) / 20"),
        coarse=COARSE, selector_version=SELECTOR_VERSION, control_cells=CONTROL_CELLS, control_min=CONTROL_MIN,
        counts=dict(discovery_items=len(items("D")), validation_items=len(items("V")), controls=len(controls()),
                    planned_calls_min=24 + 180 * (2 + 7), planned_calls_max=24 + 180 * (2 + 10)),
        prompts=dict(keep_line=KEEP_LINE, pass_line=PASS_LINE, decide_head=DECIDE_HEAD, decide_q=DECIDE_Q, disclosure=DISCLOSURE)), indent=1) + "\n"

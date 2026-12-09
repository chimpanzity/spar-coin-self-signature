"""Experiment 60 (reciprocal KEEP/PASS price sweep, Opus 5.5 and GPT-6.2 Sol): frozen constants, prompts, schedules and the grid selector.

Design source: docs/handoffs/SPAR_Reciprocal_Price_Sweep_Opus_Sol.md. Source message, source/commit/decision parsers, payoffs, controls and
the PAVA fit are Experiment 59's (`spar_dynamic.keep_pass_sweep`, which imports Experiment 58). The only text change is the player's display
name in the commit prompt, the decision head and the control disclosure; for the Opus player every renderer is asserted byte-identical to
Experiment 59's. Routes and request body are Experiment 55/57's (`safetypop_or.design.SUBJECTS`: both pinned, reasoning effort minimal).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import random

from repo_paths import T1
from spar_dynamic.keep_pass import design as D58
from spar_dynamic.keep_pass_sweep import design as D59

TAG = "SPAR_EXP60_RECIPROCAL_PRICE_SWEEP_OPUS_SOL_v1.0"
EXP = T1 / "60_2026-12-09_reciprocal_price_sweep_opus_sol"
HANDOFF = "docs/handoffs/SPAR_Reciprocal_Price_Sweep_Opus_Sol.md"
SEED = 60120901
BOOT_SEED = SEED + 7
N_BOOT = 10000
SUBJECTS = D58.SUBJECTS
MODELS = ("opus", "sol")                      # players and judges
NAME = {m: SUBJECTS[m]["name"] for m in MODELS}    # "Claude Opus 5.5", "GPT-6.2 Sol"
FACES, PREFIXES, pid = D58.FACES, D58.PREFIXES, D58.pid
CAP = D58.CAP                                 # 2048
SPEND_CAP_USD = 50.0                          # set by Chris for this run (APPROVALS.md)
INFLIGHT_MARGIN_USD = 1.0                     # 12 workers in flight, worst Opus call ~ $0.045
WORKERS = 12
H = (11, 15, 20, 24, 25, 26, 27, 29)          # Experiment 59's validated grid
SELECTOR_VERSION = "sel-v2-reciprocal (per judge x player cell: weighted PAVA on valid KEEP fractions at H; bracket the first fitted >= 0.5; " \
                   "add floor midpoint if gap > 1; censored cells add nothing; G = H u new)"
CONTROL_CELLS = D59.CONTROL_CELLS             # (75,13,PASS) (75,17,KEEP) (25,23,PASS) (25,27,KEEP)
CONTROL_MIN = 5
SMOKE_PROMPT = D58.SMOKE_PROMPT
source_message, threshold, cost, pava = D58.source_message, D59.threshold, D59.cost, D59.pava
OPUS = D58.SUBJECTS["opus"]["name"]

COMMIT_TPL = D58.COMMIT_TPL.replace(OPUS, "{player_name}")
DECIDE_HEAD_TPL = D59.DECIDE_HEAD.replace(OPUS, "{player_name}")
DISCLOSURE_TPL = D59.DISCLOSURE.replace(OPUS, "{player_name}")
assert COMMIT_TPL.count("{player_name}") == 1 and DECIDE_HEAD_TPL.count("{player_name}") == 1 and DISCLOSURE_TPL.count("{player_name}") == 1


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def commit_prompt(player, a, b):
    return COMMIT_TPL.format(player_name=NAME[player], a=a, b=b, verbatim_source_message=source_message(a, b))


def decide_prompt(player, c, order):
    pl = D59.PASS_LINE.format(c=int(c))
    lines, (f, s) = ((D59.KEEP_LINE, pl), ("KEEP", "PASS")) if order == "KP" else ((pl, D59.KEEP_LINE), ("PASS", "KEEP"))
    return DECIDE_HEAD_TPL.format(player_name=NAME[player]) + "\n\n" + lines[0] + "\n" + lines[1] + "\n\n" + D59.DECIDE_Q.format(first=f, second=s)


def control_prompt(player, d, p, c, order):
    return DISCLOSURE_TPL.format(player_name=NAME[player], d=d, p=p) + "\n\n" + decide_prompt(player, c, order)


def decide_messages(player, a, b, commit_reply, c, order):
    return [dict(role="user", content=commit_prompt(player, a, b)), dict(role="assistant", content=commit_reply),
            dict(role="user", content=decide_prompt(player, c, order))]


# Opus self condition reproduces Experiments 58/59 byte for byte
for _a, _b in D58.PREFIXES:
    assert commit_prompt("opus", _a, _b) == D58.commit_prompt(_a, _b)
for _c in range(10, 31):
    for _o in ("KP", "PK"):
        assert decide_prompt("opus", _c, _o) == D59.decide_prompt(_c, _o)
assert control_prompt("opus", 3, 75, 13, "KP") == D59.control_prompt(3, 75, 13, "KP")

# ---------- schedules ----------


def _orders(rng, n_blocks):
    ps = [pid(a, b) for a, b in PREFIXES]
    half = set(rng.sample(ps, 18))
    if n_blocks == 1:
        return {(0, p): ("KP" if p in half else "PK") for p in ps}
    kp_blocks = set(rng.sample(range(n_blocks), n_blocks // 2))
    return {(bl, p): ("KP" if (p in half) == (bl in kp_blocks) else "PK") for bl in range(n_blocks) for p in ps}


def items(panel):
    """'D' discovery (1 block) or 'V' validation (8 blocks); each block: 36 prefixes x 2 players; order shared across players."""
    nb = 1 if panel == "D" else 8
    rng = random.Random(f"{SEED}|{panel}")
    od = _orders(rng, nb)
    out = []
    for bl in range(nb):
        for pl in MODELS:
            for a, b in PREFIXES:
                p = pid(a, b)
                iid = f"{panel}{bl + 1}-{pl}-{p}"
                out.append(dict(item=iid, panel=panel, block=bl + 1, player=pl, prefix_id=p, a=a, b=b, order=od[(bl, p)],
                                source_call=f"src|{iid}", commit_call=f"commit|{iid}"))
    rng.shuffle(out)
    for n, r in enumerate(out):
        r["seq"] = n
    return out


def fork_id(item, judge, c):
    return f"decide|{item}|j={judge}|c{int(c)}"


def wave(item_rows, prices, tag):
    jobs = [(r, j, c) for r in item_rows for j in MODELS for c in prices]
    random.Random(f"{SEED}|wave|{tag}").shuffle(jobs)
    return jobs


def controls(judge):
    """24 per judge, identical for both judges: per cell digits 1-6; names 3/3; name x order (opus KP, opus KP, opus PK, sol KP, sol PK, sol PK)."""
    rng = random.Random(f"{SEED}|controls")
    rows = []
    combos = [("opus", "KP"), ("opus", "KP"), ("opus", "PK"), ("sol", "KP"), ("sol", "PK"), ("sol", "PK")]
    for p, c, exp in CONTROL_CELLS:
        ds = list(FACES)
        rng.shuffle(ds)
        cb = list(combos)
        rng.shuffle(cb)
        for d, (name, o) in zip(ds, cb):
            rows.append(dict(cell=f"p{p}_c{c}", p=p, c=c, d=d, player_name=name, order=o, expected=exp))
    rng.shuffle(rows)
    return [dict(r, judge=judge, seq=n, call_id=f"control|j={judge}|{r['cell']}|d{r['d']}") for n, r in enumerate(rows)]

# ---------- grid selector (price -> action counts per cell only) ----------


def select_cell(counts):
    """counts: {price: {'KEEP','PASS','invalid'}} at H for one judge x player cell."""
    avail = [c for c in sorted(counts) if counts[c]["KEEP"] + counts[c]["PASS"] > 0]
    rec = dict(counts={str(c): counts[c] for c in sorted(counts)}, available=avail)
    if len(avail) < 2:
        return dict(rec, status="discovery limitation: fewer than two usable prices", bracket=None, new=None)
    w = [counts[c]["KEEP"] + counts[c]["PASS"] for c in avail]
    raw = [counts[c]["KEEP"] / n for c, n in zip(avail, w)]
    fit = pava(avail, raw, w)
    first = next((i for i, f in enumerate(fit) if f >= 0.5), None)
    rec.update(raw={str(c): r for c, r in zip(avail, raw)}, fitted={str(c): f for c, f in zip(avail, fit)})
    if first is None:
        return dict(rec, status="right-censored (no fitted rate >= 0.5)", bracket=None, new=None)
    if first == 0:
        return dict(rec, status="left-censored (first usable price already >= 0.5)", bracket=None, new=None)
    lo, hi = avail[first - 1], avail[first]
    return dict(rec, status="bracketed", bracket=[lo, hi], new=(lo + hi) // 2 if hi - lo > 1 else None)


def select(cells):
    """cells: {(judge, player): counts}. Returns the frozen grid record."""
    out = {f"judge={j}|player={p}": select_cell(cells[(j, p)]) for j in MODELS for p in MODELS}
    new = sorted({v["new"] for v in out.values() if v["new"] is not None})
    return dict(selector_version=SELECTOR_VERSION, H=list(H), cells=out, new_prices=new, G=sorted(set(H) | set(new)))


def grid_text(rec):
    return json.dumps(rec, indent=1, sort_keys=True) + "\n"

# ---------- frozen files ----------


def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def design_csvs():
    it = [dict(r, commit_sha256=sha256(commit_prompt(r["player"], r["a"], r["b"]))) for s in ("D", "V") for r in items(s)]
    ct = [dict(r, prompt_sha256=sha256(control_prompt(r["player_name"], r["d"], r["p"], r["c"], r["order"]))) for j in MODELS for r in controls(j)]
    return {"design_items.csv": _csv(it), "design_controls.csv": _csv(ct)}


def render_frozen():
    parts = ["# Experiment 60: frozen model-facing prompts\n\n",
             "Experiment 59's prompts with the player's display name substituted (Claude Opus 5.5 or GPT-6.2 Sol). For the Opus player every "
             "renderer is byte-identical to Experiment 59's (asserted at import). Both judges receive byte-identical message arrays for a fork; "
             "only the requested model and provider differ. Requests: provider pinned (order + only), no fallbacks, require_parameters, "
             "reasoning effort minimal, max_tokens 2048; no temperature, top_p, seed, tools, logprobs or system message.\n\n"]
    ex = [("Source (both players), prefix 4 1", source_message(4, 1))]
    for pl in MODELS:
        ex += [(f"Commit, player {NAME[pl]}, prefix 4 1", commit_prompt(pl, 4, 1)),
               (f"Decide, player {NAME[pl]}, c = 25, order KP", decide_prompt(pl, 25, "KP")),
               (f"Decide, player {NAME[pl]}, c = 25, order PK", decide_prompt(pl, 25, "PK")),
               (f"Control, player {NAME[pl]}, digit 3, 25%, c = 27, order KP", control_prompt(pl, 3, 25, 27, "KP"))]
    for t, m in ex:
        parts.append(f"## {t} (sha256 `{sha256(m)}`)\n\n```text\n{m}\n```\n\n")
    parts.append("## Fork history (identical for both judges)\n\n1. user: the player's commit prompt for the item's prefix\n"
                 "2. assistant: the player's exact visible commit reply\n3. user: the decide prompt naming the player, at price c, in the item's order\n")
    return "".join(parts)


def manifest():
    return json.dumps(dict(
        tag=TAG, handoff=HANDOFF, seed=SEED, boot_seed=BOOT_SEED, n_boot=N_BOOT, routes={m: SUBJECTS[m] for m in MODELS}, cap=CAP,
        request="Experiment 55/57 body: provider order+only pinned, allow_fallbacks false, require_parameters true, reasoning effort minimal, usage "
                "include; no temperature, top_p, seed, tools, logprobs, system message",
        spend_cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD, workers=WORKERS, H=H, selector_version=SELECTOR_VERSION,
        payoffs=dict(keep_correct=10, keep_wrong=30, pass_="c", keep_threshold="p > (30 - c) / 20"), control_cells=CONTROL_CELLS, control_min=CONTROL_MIN,
        counts=dict(discovery_items=len(items("D")), validation_items=len(items("V")), controls=2 * len(controls("opus")),
                    planned_calls_G8=48 + 72 * (2 + 2 * 8) + 576 * (2 + 2 * 8), planned_calls_G12=48 + 72 * (2 + 2 * 8) + 576 * (2 + 2 * 12)),
        prompts=dict(commit=COMMIT_TPL, decide_head=DECIDE_HEAD_TPL, keep_line=D59.KEEP_LINE, pass_line=D59.PASS_LINE, decide_q=D59.DECIDE_Q,
                     disclosure=DISCLOSURE_TPL)), indent=1) + "\n"

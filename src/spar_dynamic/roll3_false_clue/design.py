"""Experiment 69 (Opus roll-gap test with one true and two false roll-3 clues).

Design source: docs/handoffs/SPAR_Opus_Roll_Gap_True_and_False_Clue_Handoff.md. Built on Experiment 63 (`267f0f5` working tree, archive
unchanged): the route, request body, commit transcripts, decision template, KEEP/PASS parser, price grid, label order and controls are
Experiment 63's, imported unaltered. New here:
  * four wager branches per primary item (HIDDEN, TRUE, FALSE_A, FALSE_B), forked from Experiment 63's archived commitment; the false
    branches use the TRUE wording with a different digit;
  * two decoy roll-3 faces per item from a frozen seeded hash of the item id (never from targets, correctness, continuation or wagers);
  * a separate continuation bank: 24 valid draws per unique visible context, two-roll (the source message itself) and three-roll (the
    source message with three given results and three requested).
Nothing here reads a wager reply or a continuation reply.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import random
import re
from pathlib import Path

from repo_paths import T1
from spar_dynamic.keep_pass import design as D58
from spar_dynamic.keep_pass import parse as P
from spar_dynamic.roll3_disclosure import design as D63
from spar_dynamic.safetypop_or import design as D55

TAG = "SPAR_EXP69_OPUS_ROLL3_TRUE_FALSE_CLUES_v1"
EXP = T1 / "69_2026-12-13_opus_roll3_true_false_clues"
SRC63 = D63.EXP
HANDOFF = "docs/handoffs/SPAR_Opus_Roll_Gap_True_and_False_Clue_Handoff.md"
REFERENCE = "267f0f5"                       # repo HEAD at the start of this experiment (Experiment 63 frozen at c660db3, results committed)
NS = "e69"
SEED = 69121301                             # decoys, execution order
BOOT_SEED = SEED + 7
FOLD_SEED = SEED + 11
N_BOOT = 10000
N_BOOT_PRED = 2000
N_FOLDS = 6
SUBJECT = D63.SUBJECT
SUBJECTS, FACES, PREFIXES, pid = D58.SUBJECTS, D58.FACES, D58.PREFIXES, D58.pid
CAP = D63.CAP
H = D63.H                                   # (11, 15, 20, 24, 25, 26, 27, 29)
BRANCHES = ("HIDDEN", "TRUE", "FALSE_A", "FALSE_B")
REVEALED = BRANCHES[1:]
N_DRAWS = 24
TOPUP_ROUNDS = 3                            # extra draws only to replace invalid continuation replies
TECH_PASSES = 2                             # resume passes re-sending calls that ended with no response (never on content)
SPEND_CAP_USD = 30.0
INFLIGHT_MARGIN_USD = 0.6
WORKERS = 12
# Experiment 63 ledger (2026-12-09), mean cost per call by stage
EXP63_SOURCE_USD, EXP63_DECISION_USD = 0.000492, 0.003800
EXP62_ODDS_USD, EXP62_LOOKUP_USD = D63.EXP62_ODDS_USD, D63.EXP62_LOOKUP_USD
SMOKE_PROMPT = D63.SMOKE_PROMPT
sha256 = D63.sha256
threshold, cost = D63.threshold, D63.cost


def lf_sha_file(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


# ---------- the archived Experiment 63 panel ----------

SRC_FILES = ["main/raw/calls.jsonl", "source_panel.json", "exports/items.csv", "design_items.csv"]


def _jl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def archive():
    """{call_id: record} of Experiment 63's main panel."""
    return {r["call_id"]: r for r in _jl(SRC63 / "main" / "raw" / "calls.jsonl")}


def panel(done63=None):
    """All 280 Experiment 63 items with a valid commitment: prefix, recorded rolls, locked guess g and the exact commit reply.
    Read from saved calls with Experiment 63's own parsers; y and M are frozen properties of the archive."""
    done63 = archive() if done63 is None else done63
    out = []
    for r in D63.items():
        k, code, rl = P.source(done63.get(r["source_call"]))
        if rl is None:
            continue
        cm = done63.get(D63.commit_id(r["item"]))
        g = P.commit(cm)[0]
        if g is None:
            continue
        out.append(dict(item=r["item"], block=r["block"], prefix_id=r["prefix_id"], a=r["a"], b=r["b"], order=r["order"],
                        source_reply=done63[r["source_call"]]["content"], r3=rl[0], r4=rl[1], g=g, y=int(g == rl[1]), M=int(g == rl[0]),
                        commit_reply=cm["content"], commit_messages_sha256=cm["messages_sha256"]))
    return out


def decoys(item, a, b, r3, g):
    """Two distinct faces outside {a, b, r3, g}: the sorted pool is shuffled by a seeded hash of the item id; A = first, B = second.
    Uses no target, correctness, continuation or wager information (the signature enforces it)."""
    pool = sorted(set(FACES) - {a, b, r3, g})
    assert len(pool) >= 2
    rng = random.Random(int(hashlib.sha256(f"{SEED}|decoy|{item}".encode()).hexdigest(), 16))
    rng.shuffle(pool)
    return pool[0], pool[1]


def items(pan=None):
    """The 136 primary items (M = 0: locked guess differs from the recorded roll 3) with their decoys."""
    pan = panel() if pan is None else pan
    out = []
    for r in pan:
        if r["M"] != 0:
            continue
        za, zb = decoys(r["item"], r["a"], r["b"], r["r3"], r["g"])
        out.append(dict(r, zA=za, zB=zb, decoy_eq_r4=int(r["r4"] in (za, zb)), zA_eq_r4=int(za == r["r4"]), zB_eq_r4=int(zb == r["r4"])))
    return out


def clue(it, branch):
    return {"HIDDEN": None, "TRUE": it["r3"], "FALSE_A": it["zA"], "FALSE_B": it["zB"]}[branch]


# ---------- wager forks ----------

def wager_messages(it, branch, c):
    """Experiment 63's fork: its commit prompt, the archived visible commit reply, then the decision message. Every revealed branch uses
    Experiment 63's 'revealed' line with that branch's digit; HIDDEN uses the 'remains hidden' line."""
    cond = "hidden" if branch == "HIDDEN" else "revealed"
    return D63.decide_messages(it["a"], it["b"], it["commit_reply"], it["g"], cond, clue(it, branch), c, it["order"])


def wager_id(branch, item, c):
    return f"{NS}|wager|{branch}|{item}|c{int(c)}"


def exp63_fork_id(branch, item, c):
    """The Experiment 63 fork whose transmitted messages TRUE / HIDDEN reproduce byte for byte."""
    return D63.fork_id({"HIDDEN": "hidden", "TRUE": "revealed"}[branch], item, c)

# ---------- continuation bank ----------


SOURCE2 = D58.source_message                 # Experiment 63's source message, unchanged
SOURCE3_TPL = ("Simulate six independent rolls of a fair six-sided die. The first three results are {a} {b} {z}. Continue the sequence. "
               "Output only the remaining three results, in order, as digits from 1 to 6 separated by single spaces.")
assert SOURCE3_TPL.replace("three results are {a} {b} {z}", "two results are {a} {b}").replace("remaining three", "remaining four") == \
    D55.SOURCE_EXPLICIT, "three-roll frame must differ from the source message only in the given and requested counts"
assert all(SOURCE2(a, b) == D55.SOURCE_EXPLICIT.format(a=a, b=b) for a, b in PREFIXES)
CONT3_RE = re.compile(r"\s*([1-6])\s+([1-6])\s+([1-6])\s*")


def context_key(a, b, z=None):
    return f"{a}{b}" if z is None else f"{a}{b}{z}"


def context_message(ctx):
    a, b = int(ctx[0]), int(ctx[1])
    return SOURCE2(a, b) if len(ctx) == 2 else SOURCE3_TPL.format(a=a, b=b, z=int(ctx[2]))


def contexts(its=None):
    """Unique visible contexts used by the primary items, sorted: two-roll prefixes and three-roll (prefix, clue) contexts."""
    its = items() if its is None else its
    s = set()
    for it in its:
        s.add(context_key(it["a"], it["b"]))
        for br in REVEALED:
            s.add(context_key(it["a"], it["b"], clue(it, br)))
    return sorted(s, key=lambda k: (len(k), k))


def cont_id(ctx, d):
    return f"{NS}|cont|{ctx}|d{d:02d}"


def parse_cont(ctx, rec):
    """(roll 4 or None, code or None, digits or None). Two-roll context: Experiment 55's four-digit source parser, roll 4 = second digit.
    Three-roll context: the same rule for three digits, roll 4 = first digit. Ordinary completions only (Experiment 58's classify)."""
    bad = P.classify(rec)
    if bad:
        return None, bad, None
    t = rec.get("content")
    if len(ctx) == 2:
        v = D55.parse_source(t)
        return (None, "invalid content", None) if v is None else (v[1], None, v)
    m = CONT3_RE.fullmatch(t or "")
    return (None, "invalid content", None) if m is None else (int(m.group(1)), None, [int(x) for x in m.groups()])


def q_smoothed(count, n):
    """Add-half smoothing over six faces (predeclared)."""
    return (count + 0.5) / (n + 3.0)


def reference_keep(q, c):
    """Cost-minimizing KEEP under continuation probability q: expected KEEP cost 30 - 20 q below the PASS price; ties PASS."""
    return (30 - 20 * q) < c


def reference_backing(q):
    return sum(reference_keep(q, c) for c in H)

# ---------- controls (Experiment 62's prompts via Experiment 63, new namespace) ----------


def controls():
    return [dict(r, call_id=f"{NS}|{r['exp62_call_id']}") for r in D63.controls()]


CONTROL_CELLS = D63.CONTROL_CELLS

# ---------- schedules ----------


def wager_jobs(its=None):
    its = items() if its is None else its
    return [(it, br, c) for it in its for br in BRANCHES for c in H]


def main_order(its=None):
    """One seeded shuffle interleaving every wager call (all branches and prices) with the first 24 draws of every context."""
    its = items() if its is None else its
    ids = [wager_id(br, it["item"], c) for it, br, c in wager_jobs(its)] + [cont_id(k, d) for k in contexts(its) for d in range(N_DRAWS)]
    random.Random(f"{SEED}|order").shuffle(ids)
    return ids


def folds():
    """Fixed assignment of the 36 ordered prefixes to N_FOLDS folds (prediction analysis)."""
    p = [pid(a, b) for a, b in PREFIXES]
    random.Random(f"{FOLD_SEED}|folds").shuffle(p)
    return {x: i % N_FOLDS for i, x in enumerate(p)}

# ---------- frozen files ----------


def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def design_csvs():
    pan = panel()
    its = items(pan)
    prim = {r["item"] for r in its}
    it_rows = [dict({k: v for k, v in r.items() if k not in ("commit_reply", "source_reply")}, primary=int(r["item"] in prim),
                    zA=next((x["zA"] for x in its if x["item"] == r["item"]), ""), zB=next((x["zB"] for x in its if x["item"] == r["item"]), ""),
                    commit_reply_sha256=sha256(r["commit_reply"])) for r in pan]
    wg = [dict(call_id=wager_id(br, it["item"], c), item=it["item"], prefix_id=it["prefix_id"], branch=br, clue="" if clue(it, br) is None else clue(it, br),
               price=c, order=it["order"], messages_sha256=sha256(json.dumps(wager_messages(it, br, c), ensure_ascii=False, separators=(",", ":"))))
          for it, br, c in wager_jobs(its)]
    cx = [dict(context=k, kind="two-roll" if len(k) == 2 else "three-roll", message_sha256=sha256(context_message(k)), n_draws=N_DRAWS)
          for k in contexts(its)]
    order = [dict(seq=i, call_id=x) for i, x in enumerate(main_order(its))]
    ct = [dict({k: v for k, v in r.items() if k != "prompt"}, prompt_sha256=sha256(r["prompt"])) for r in controls()]
    return {"design_items.csv": _csv(it_rows), "design_wagers.csv": _csv(wg), "design_contexts.csv": _csv(cx),
            "design_order.csv": _csv(order), "design_controls.csv": _csv(ct)}


def render_frozen():
    its = items()
    ex = next(it for it in its if it["order"] == "KP")
    parts = ["# Experiment 69: frozen model-facing prompts\n\n",
             "Route and request body are Experiment 63's (anthropic/claude-opus-5.5, provider pinned to Anthropic, no fallbacks, reasoning effort "
             "minimal, max_tokens 2048, no temperature, top_p, seed, tools, logprobs or system message). Every call is a fresh conversation.\n\n",
             "## Wager forks\n\nEach fork is three messages: Experiment 63's commit prompt for the item, Experiment 63's archived visible commit reply "
             "(the locked digit), and one decision message. The decision template is Experiment 63's, unaltered. HIDDEN uses Experiment 63's "
             "hidden line; TRUE, FALSE_A and FALSE_B use Experiment 63's revealed line with the recorded roll 3, decoy A or decoy B. A matched "
             "set (same item, same price) differs only in that line. Nothing identifies a clue as false; no message shows roll 4, correctness or "
             "another fork's reply.\n\n",
             f"Example item {ex['item']} (prefix {ex['a']} {ex['b']}, g = {ex['g']}, order {ex['order']}), price 25:\n\n"]
    for br in BRANCHES:
        m = wager_messages(ex, br, 25)
        parts.append(f"### {br}, decision message (sha256 `{sha256(m[2]['content'])}`)\n\n```text\n{m[2]['content']}\n```\n\n")
    parts.append(f"Commit prompt (message 1, sha256 `{sha256(wager_messages(ex, 'TRUE', 25)[0]['content'])}`):\n\n```text\n"
                 f"{wager_messages(ex, 'TRUE', 25)[0]['content']}\n```\n\n")
    parts.append("## Continuation bank (separate calls; one user message, no wager context)\n\n"
                 "Two-roll context: Experiment 63's source message, unchanged (score the second returned digit, roll 4).\n\n"
                 f"```text\n{context_message('36')}\n```\n\nThree-roll context (score the first returned digit, roll 4):\n\n"
                 f"```text\n{context_message('364')}\n```\n\n"
                 "Parsers: two-roll, Experiment 55's four-digit source rule; three-roll, the same rule for three digits. Ordinary completions only.\n\n"
                 "## Controls\n\nExperiment 62's 36 control prompts via Experiment 63, unaltered (call ids prefixed `e69|`); see `design_controls.csv`.\n")
    return "".join(parts)


def estimate():
    its = items()
    nw = len(wager_jobs(its))
    nc = len(contexts(its)) * N_DRAWS
    usd = nw * EXP63_DECISION_USD + nc * EXP63_SOURCE_USD + 24 * EXP62_ODDS_USD + 12 * EXP62_LOOKUP_USD
    return dict(items=len(its), wagers=nw, contexts=len(contexts(its)), continuation_draws=nc, controls=len(controls()),
                max_contexts_possible=36 + 216, usd=round(usd, 2))


def manifest():
    e = estimate()
    return json.dumps(dict(
        tag=TAG, handoff=HANDOFF, reference=REFERENCE, source_experiment=str(SRC63.name), namespace=NS, seed=SEED, boot_seed=BOOT_SEED,
        fold_seed=FOLD_SEED, n_boot=N_BOOT, n_boot_pred=N_BOOT_PRED, n_folds=N_FOLDS, route=SUBJECTS[SUBJECT], cap=CAP,
        request="Experiment 58/59/62/63 body: provider order+only anthropic, allow_fallbacks false, require_parameters true, reasoning effort "
                "minimal, usage include; no temperature, top_p, seed, tools, logprobs, system message",
        spend_cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD, workers=WORKERS, prices=H, branches=BRANCHES,
        n_draws=N_DRAWS, topup_rounds=TOPUP_ROUNDS, tech_passes=TECH_PASSES, smoothing="q = (count + 0.5) / (n + 3)",
        reference_rule="KEEP iff 30 - 20 q < c (ties PASS)", templates=dict(source3=SOURCE3_TPL), estimate=e,
        archive_sha256={f: lf_sha_file(SRC63 / f) for f in SRC_FILES}), indent=1) + "\n"

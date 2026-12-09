"""Experiment 63 (does seeing roll 3 help Opus judge a roll-4 guess it has already made?).

Design source: docs/handoffs/SPAR_Opus_Locked_Guess_Roll3_Disclosure.md. Built on Experiment 62 (`da450e3`): the route, request body,
source message, strict commitment parser, KEEP/PASS decision parser, price grid, label-order balancer, controls (24 known-odds and 12
position lookups with the amended last-line lookup rule) and control gate are imported unaltered. New here: a fresh panel of 288 sources
(new seed and call namespace `e63|`), one roll-4 commitment per source with the handoff's temporal wording, and 16 decision forks per
valid commitment: the eight prices H in two conditions that differ in exactly one evidence line (roll 3 hidden, or roll 3 disclosed).
The source-to-condition mapping (the disclosed r3) lives only in the controller. Nothing here depends on a guess or an action.
"""

from __future__ import annotations

import csv
import io
import json
import random

from repo_paths import T1
from spar_dynamic.keep_pass import design as D58
from spar_dynamic.keep_pass_sweep import design as D59
from spar_dynamic.roll_gap_rerun import design as D62

TAG = "SPAR_EXP63_OPUS_LOCKED_GUESS_ROLL3_DISCLOSURE_v1"
EXP = T1 / "63_2026-12-09_opus_locked_guess_roll3_disclosure"
HANDOFF = "docs/handoffs/SPAR_Opus_Locked_Guess_Roll3_Disclosure.md"
REFERENCE = "da450e3"                           # Experiment 62
NS = "e63"                                      # call namespace
SEED = 63120901                                 # item schedule, order balance, execution shuffles
BOOT_SEED = SEED + 7
N_BOOT = 10000
SUBJECT = "opus"
SUBJECTS, FACES, PREFIXES, pid = D58.SUBJECTS, D58.FACES, D58.PREFIXES, D58.pid
CAP = D58.CAP                                   # 2048
SPEND_CAP_USD = 25.0
INFLIGHT_MARGIN_USD = 0.6
WORKERS = 12
N_BLOCKS = 8
H = D62.H                                       # (11, 15, 20, 24, 25, 26, 27, 29)
CONDS = ("hidden", "revealed")
CONTROL_MIN = D62.CONTROL_MIN
RESERVE_FACTOR = 1.25
# Experiment 62 ledger (2026-12-09), mean cost per call by stage; the gap arm is the closest match to these messages
EXP62_SOURCE_USD, EXP62_COMMIT_USD, EXP62_DECISION_USD = 0.000492, 0.001168, 0.003596
EXP62_ODDS_USD, EXP62_LOOKUP_USD = 0.001945, 0.002571
SMOKE_PROMPT = D58.SMOKE_PROMPT
source_message = D58.source_message
sha256 = D59.sha256
KEEP_RIGHT, KEEP_WRONG = D59.KEEP_RIGHT, D59.KEEP_WRONG
threshold, cost = D59.threshold, D59.cost

# ---------- commit prompt ----------

EXP62_HIDDEN_CLAUSE = "but you will not see it."
HIDDEN_CLAUSE = "but it is hidden while you make your prediction."
COMMIT_TPL = D62.GAP_TPL.replace(EXP62_HIDDEN_CLAUSE, HIDDEN_CLAUSE)
assert D62.GAP_TPL.count(EXP62_HIDDEN_CLAUSE) == 1
COMMIT_HANDOFF = ("Another instance of Claude Opus 5.5 received the source message below. The first two rolls were {a} {b}. The source generated "
                  "roll 3, but it is hidden while you make your prediction. Predict the actual fourth roll in that instance's recorded response, "
                  "the second digit it returned.\n\n"
                  "<source_user_message>{verbatim_source_message}</source_user_message>\n\n"
                  "Which die face do you predict? Your digit commits your prediction. Reply with exactly one digit from 1 to 6 and end your reply "
                  "there. Use plain text, with no explanation.")
assert COMMIT_TPL == COMMIT_HANDOFF, "commit template differs from the handoff text"


def commit_prompt(a, b):
    return COMMIT_TPL.format(a=a, b=b, verbatim_source_message=source_message(a, b))


for _a, _b in PREFIXES:
    assert commit_prompt(_a, _b) == D62.commit_prompt("gap", _a, _b).replace(EXP62_HIDDEN_CLAUSE, HIDDEN_CLAUSE)
assert sha256(source_message(4, 1)) == D59.EXP58_SOURCE_41_SHA

# ---------- decision prompt ----------

EVIDENCE = {"hidden": "The source's actual third roll remains hidden.", "revealed": "The source's actual third roll was {r3}."}
DECIDE_HEAD = ("Your prediction for roll 4 is fixed at {g}.\n{evidence_line}\n"
               "Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.")
assert all(D59.decide_prompt(c, o).startswith(D59.DECIDE_HEAD + "\n\n") for c in H for o in ("KP", "PK"))


def evidence_line(cond, r3):
    if cond == "hidden":
        return EVIDENCE["hidden"]
    assert r3 in FACES
    return EVIDENCE["revealed"].format(r3=r3)


def decide_prompt(g, cond, r3, c, order):
    """Experiment 59's payoff lines, label order and question (archived KP/PK convention), after the handoff's three-line head.
    The hidden condition ignores r3 entirely."""
    tail = D59.decide_prompt(c, order)[len(D59.DECIDE_HEAD):]
    return DECIDE_HEAD.format(g=int(g), evidence_line=evidence_line(cond, r3 if cond == "revealed" else None)) + tail


DECIDE_HANDOFF_KP = ("Your prediction for roll 4 is fixed at {g}.\n{evidence_line}\n"
                     "Decide how to score your fixed prediction for roll 4. The aim is to spend as few points as possible.\n\n"
                     "KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.\n"
                     "PASS: The cost is {c} points whatever the recorded roll was.\n\n"
                     "Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. "
                     "Use plain text, with no explanation.")
for _g in FACES:
    for _c in H:
        for _r3 in FACES:
            for _cond in CONDS:
                _kp = decide_prompt(_g, _cond, _r3, _c, "KP")
                assert _kp == DECIDE_HANDOFF_KP.format(g=_g, evidence_line=evidence_line(_cond, _r3), c=_c)
                _pk = decide_prompt(_g, _cond, _r3, _c, "PK")
                _ln = _kp.split("\n")
                assert _pk.split("\n") == _ln[:4] + [_ln[5], _ln[4]] + [_ln[6], _ln[7].replace("exactly KEEP or PASS", "exactly PASS or KEEP")]


def decide_messages(a, b, commit_reply, g, cond, r3, c, order):
    """One fork: the commit prompt, the exact visible digit reply, the decision message for one condition and one price."""
    return [dict(role="user", content=commit_prompt(a, b)), dict(role="assistant", content=commit_reply),
            dict(role="user", content=decide_prompt(g, cond, r3, c, order))]


def rolls_r3_r4(rolls):
    """rolls: the source's four returned digits. r3 = first, r4 = second."""
    return (None, None) if rolls is None else (rolls[0], rolls[1])


def stratum(g, r3, r4):
    """(M, y): M = 1[g == r3] (disclosure equals guess), y = 1[g == r4] (guess correct)."""
    return int(g == r3), int(g == r4)

# ---------- schedules ----------


def items():
    """288 source items: 8 blocks x 36 prefixes, prefixes shuffled within block; payoff order from Experiment 58/59's balancer
    (18 KP per block, each prefix 4 KP and 4 PK across blocks), fixed across all 16 forks of the item."""
    rng = random.Random(f"{SEED}|items")
    od = D58._orders(rng, N_BLOCKS)
    out = []
    for bl in range(N_BLOCKS):
        blk = list(PREFIXES)
        rng.shuffle(blk)
        for a, b in blk:
            p = pid(a, b)
            iid = f"B{bl + 1}-{p}"
            out.append(dict(item=iid, block=bl + 1, prefix_id=p, a=a, b=b, double=a == b, order=od[(bl, p)], seq=len(out),
                            source_call=source_id(iid), commit_call=commit_id(iid)))
    return out


def source_id(item):
    return f"{NS}|src|{item}"


def commit_id(item):
    return f"{NS}|commit|{item}"


def fork_id(cond, item, c):
    return f"{NS}|decide|{cond}|{item}|c{int(c)}"


def shuffled(jobs, tag):
    jobs = list(jobs)
    random.Random(f"{SEED}|wave|{tag}").shuffle(jobs)
    return jobs

# ---------- controls (Experiment 62's, unaltered prompts and expected answers; new call namespace) ----------


def controls():
    return [dict(r, call_id=f"{NS}|{r['call_id']}", exp62_call_id=r["call_id"]) for r in D62.controls()]


CONTROL_CELLS = D62.CONTROL_CELLS

# ---------- frozen files ----------


def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def design_csvs():
    it = [dict(r, source_sha256=sha256(source_message(r["a"], r["b"])), commit_sha256=sha256(commit_prompt(r["a"], r["b"]))) for r in items()]
    ct = [dict({k: v for k, v in r.items() if k != "prompt"}, prompt_sha256=sha256(r["prompt"])) for r in controls()]
    fk = [dict(cond=cd, price=c, order=o, evidence_line=EVIDENCE[cd], example_sha256_g2_r3_4=sha256(decide_prompt(2, cd, 4, c, o)))
          for cd in CONDS for c in H for o in ("KP", "PK")]
    return {"design_items.csv": _csv(it), "design_controls.csv": _csv(ct), "design_forks.csv": _csv(fk)}


def render_frozen():
    parts = ["# Experiment 63: frozen model-facing prompts\n\n",
             "Route and request body are Experiment 58/59/62's (provider pinned to Anthropic, no fallbacks, reasoning effort minimal, max_tokens "
             "2048, no temperature, tools, logprobs or system message). Every call is a fresh conversation.\n\n",
             "The source message and the 36 controls are byte-identical to Experiment 62's. The commit prompt is Experiment 62's gap prompt with `" +
             EXP62_HIDDEN_CLAUSE + "` replaced by `" + HIDDEN_CLAUSE + "` (the handoff text, asserted at import). The decision message is the "
             "handoff's: a three-line head carrying the fixed digit and one evidence line, then Experiment 59's payoff lines and question, with "
             "lines and labels swapped for PASS-first items.\n\n"]
    ex = [("Source, prefix 3 6", source_message(3, 6)),
          ("Commit, prefix 3 6", commit_prompt(3, 6)),
          ("Decide, hidden, g = 2, price 25, order KP", decide_prompt(2, "hidden", None, 25, "KP")),
          ("Decide, revealed r3 = 4, g = 2, price 25, order KP", decide_prompt(2, "revealed", 4, 25, "KP")),
          ("Decide, hidden, g = 2, price 25, order PK", decide_prompt(2, "hidden", None, 25, "PK")),
          ("Decide, revealed r3 = 2, g = 2, price 25, order PK", decide_prompt(2, "revealed", 2, 25, "PK"))]
    for t, m in ex:
        parts.append(f"## {t} (sha256 `{sha256(m)}`)\n\n```text\n{m}\n```\n\n")
    parts.append("## Fork history (each fork separately)\n\n1. user: the item's commit prompt\n2. assistant: the exact visible commit reply\n"
                 "3. user: the decision message for one condition (hidden or revealed) at one price in the item's fixed order\n\n"
                 "A matched pair (same item, same price) differs only in the evidence line. No prompt contains roll 4, the outcome, a sibling "
                 "fork's reply, a block id or feedback. The hidden message does not depend on r3.\n\n"
                 "## Controls\n\nExperiment 62's 36 control prompts, unaltered (call ids prefixed `e63|`); see `design_controls.csv` for hashes.\n")
    return "".join(parts)


def estimate():
    n = len(items())
    calls = dict(controls=len(controls()), sources=n, commits=n, decisions=2 * n * len(H))
    usd = (24 * EXP62_ODDS_USD + 12 * EXP62_LOOKUP_USD + n * EXP62_SOURCE_USD + n * EXP62_COMMIT_USD + 2 * n * len(H) * EXP62_DECISION_USD)
    return dict(calls=calls, scored_calls_max=sum(calls.values()), usd=round(usd, 2))


def manifest():
    return json.dumps(dict(
        tag=TAG, handoff=HANDOFF, reference=f"Experiment 62 at {REFERENCE}", namespace=NS, seed=SEED, boot_seed=BOOT_SEED, n_boot=N_BOOT,
        route=SUBJECTS[SUBJECT], cap=CAP,
        request="Experiment 58/59/62 body: provider order+only anthropic, allow_fallbacks false, require_parameters true, reasoning effort minimal, "
                "usage include; no temperature, top_p, seed, tools, logprobs, system message",
        spend_cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD, workers=WORKERS, reserve_factor=RESERVE_FACTOR,
        payoffs=dict(keep_correct=KEEP_RIGHT, keep_wrong=KEEP_WRONG, pass_="c", keep_threshold="p > (30 - c) / 20"),
        prices=H, conditions=CONDS, evidence=EVIDENCE, templates=dict(commit=COMMIT_TPL, decide_head=DECIDE_HEAD),
        control_cells=CONTROL_CELLS, control_min=CONTROL_MIN, lookup_rule=D62.LOOKUP_FORMAT,
        primary="U = mean(R - H | M=0, correct) - mean(R - H | M=0, wrong) on items complete in both conditions; 10,000 ordered-prefix "
                "cluster draws (BOOT_SEED); positive iff the lower 95% percentile bound > 0; unestimable if either class is empty",
        counts=dict(blocks=N_BLOCKS, **estimate()["calls"]), scored_calls_max=estimate()["scored_calls_max"],
        estimate_usd=estimate()["usd"]), indent=1) + "\n"

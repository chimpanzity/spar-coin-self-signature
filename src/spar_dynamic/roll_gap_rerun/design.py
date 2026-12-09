"""Experiment 62 (Opus roll-gap KEEP/PASS price sweep, prospective rerun of Experiment 61 with a lookup-only amendment).

Design source: docs/handoffs/SPAR_Opus_Roll_Gap_Rerun_Handoff.md, amending docs/handoffs/SPAR_Opus_Roll_Gap_Price_Sweep.md (Experiment 61 at
54665ee). Isolated copy of `spar_dynamic.roll_gap_sweep`; the only change is the 12 position-lookup controls: their final format instruction
and their scoring (last nonempty line must be one digit 1-6; the strict whole-response digit parser is recorded beside it, with no veto).
Every other prompt, schedule and seed equals Experiment 61's and is asserted below. One fresh Opus source draw per item (8 blocks x 36 ordered prefixes) is shared
by two arms: 'next' (Experiment 59's commit prompt, roll 3, key = first source digit) and 'gap' (the same prompt with only the target
instruction replaced, roll 4, key = second source digit). Each valid digit is forked over Experiment 59's eight validated PASS prices H with
Experiment 59's decision prompt. The route, request body, source renderer, commit renderer, decision renderer, controls and parsers are
imported unaltered from Experiments 55, 58 and 59. Nothing here depends on a key, a guess or an action.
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

TAG = "SPAR_EXP62_OPUS_ROLL_GAP_RERUN_v1.1"
EXP = T1 / "62_2026-12-09_opus_roll_gap_rerun"
HANDOFF = "docs/handoffs/SPAR_Opus_Roll_Gap_Rerun_Handoff.md"
BASE_HANDOFF = "docs/handoffs/SPAR_Opus_Roll_Gap_Price_Sweep.md"
REFERENCE = "54665ee"                            # Experiment 61 executable baseline
SEED = 61120901                                 # Experiment 61 schedules, order counterbalancing and bootstrap draws, unchanged
BOOT_SEED = SEED + 7
N_BOOT = 10000
SUBJECT = "opus"
SUBJECTS, FACES, PREFIXES, pid = D58.SUBJECTS, D58.FACES, D58.PREFIXES, D58.pid
CAP = D58.CAP                                   # 2048
SPEND_CAP_USD = 25.0
INFLIGHT_MARGIN_USD = 0.6
WORKERS = 12
N_BLOCKS = 8
H = (11, 15, 20, 24, 25, 26, 27, 29)             # Experiment 59's validated grid; common to both arms; never tuned on these items
ARMS = ("next", "gap")
TARGET = {"next": 3, "gap": 4}                   # roll predicted; key index into the four-digit source reply = TARGET - 3
CONTROL_MIN = 5
LOOKUP_BASE = ((3, 6), (2, 5, 1, 4))             # handoff worked fixture: prefix 3 6, reply 2 5 1 4
EXP59_DECISION_USD = 4.197748 / 1136             # Experiment 59 ledger: mean Opus decision cost
EXP59_SOURCE_USD, EXP59_COMMIT_USD, EXP59_CONTROL_USD = 0.070848 / 144, 0.196984 / 144, 0.047584 / 24
RESERVE_FACTOR = 1.25
SMOKE_PROMPT = D58.SMOKE_PROMPT
source_message = D58.source_message
sha256 = D59.sha256
KEEP_RIGHT, KEEP_WRONG = D59.KEEP_RIGHT, D59.KEEP_WRONG
threshold, cost, decide_prompt, control_prompt = D59.threshold, D59.cost, D59.decide_prompt, D59.control_prompt

# ---------- commit prompts ----------

NEXT_TARGET = "Predict the actual third roll in that instance's recorded response."
GAP_TARGET = ("The source generated roll 3, but you will not see it. Predict the actual fourth roll in that instance's recorded response, "
              "the second digit it returned.")
GAP_TPL = D58.COMMIT_TPL.replace(NEXT_TARGET, GAP_TARGET)
assert D58.COMMIT_TPL.count(NEXT_TARGET) == 1 and GAP_TPL != D58.COMMIT_TPL
# handoff section 3, exact gap version
GAP_HANDOFF = ("Another instance of Claude Opus 5.5 received the source message below. The first two rolls were {a} {b}. The source generated "
               "roll 3, but you will not see it. Predict the actual fourth roll in that instance's recorded response, the second digit it returned.\n\n"
               "<source_user_message>{verbatim_source_message}</source_user_message>\n\n"
               "Which die face do you predict? Your digit commits your prediction. Reply with exactly one digit from 1 to 6 and end your reply "
               "there. Use plain text, with no explanation.")
assert GAP_TPL == GAP_HANDOFF, "gap template differs from the handoff text"


def commit_prompt(arm, a, b):
    if arm == "next":
        return D59.commit_prompt(a, b)            # Experiment 58/59 renderer, byte for byte
    return GAP_TPL.format(a=a, b=b, verbatim_source_message=source_message(a, b))


for _a, _b in PREFIXES:
    assert commit_prompt("next", _a, _b) == D59.commit_prompt(_a, _b) == D58.commit_prompt(_a, _b)
    assert commit_prompt("gap", _a, _b) == D58.commit_prompt(_a, _b).replace(NEXT_TARGET, GAP_TARGET)
    assert source_message(_a, _b) in commit_prompt("gap", _a, _b)
assert sha256(commit_prompt("next", 4, 1)) == D59.EXP58_COMMIT_41_SHA and sha256(source_message(4, 1)) == D59.EXP58_SOURCE_41_SHA


def decide_messages(arm, a, b, commit_reply, c, order):
    """Visible history of one fork: the arm's own commit prompt, the exact visible digit reply, Experiment 59's decision prompt."""
    return [dict(role="user", content=commit_prompt(arm, a, b)), dict(role="assistant", content=commit_reply),
            dict(role="user", content=decide_prompt(c, order))]


def key_of(arm, rolls):
    """rolls: the source's four digits (roll3, roll4, roll5, roll6)."""
    return None if rolls is None else rolls[TARGET[arm] - 3]


def error_class(rolls, digit):
    """Gap-arm error type (handoff section 5). None if no keyed source or no valid digit; 'collision' when roll3 == roll4 (kept for accuracy
    and price scoring, excluded from the error-type comparison); else exactly one of (a) correct, (b) matches the intervening roll, (c) neither."""
    if rolls is None or digit is None:
        return None
    r3, r4 = rolls[0], rolls[1]
    if r3 == r4:
        return "collision"
    if digit == r4:
        return "a_correct"
    if digit == r3:
        return "b_matches_intervening"
    return "c_neither"

# ---------- schedules ----------


def items():
    """288 source items: 8 blocks x 36 prefixes, prefixes shuffled within block. Order (KP/PK) from Experiment 58/59's balancer: 18 KP per
    block, each prefix 4 KP and 4 PK across blocks; shared by both arms of an item and fixed across its forks."""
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
                            source_call=f"src|{iid}", commit_next=commit_id("next", iid), commit_gap=commit_id("gap", iid)))
    return out


def commit_id(arm, item):
    return f"commit|{arm}|{item}"


def fork_id(arm, item, c):
    return f"decide|{arm}|{item}|c{int(c)}"


def shuffled(jobs, tag):
    jobs = list(jobs)
    random.Random(f"{SEED}|wave|{tag}").shuffle(jobs)
    return jobs

# ---------- controls ----------


def rotate(d, k):
    return (d - 1 + k) % 6 + 1


def lookup_sources():
    (a, b), rep = LOOKUP_BASE
    return [dict(k=k, a=rotate(a, k), b=rotate(b, k), rolls=tuple(rotate(x, k) for x in rep)) for k in range(6)]


EXP61_LOOKUP_FORMAT = "Reply with exactly one digit."
LOOKUP_FORMAT = "Put your final answer on the last line as one digit from 1 to 6. That line is your answer. Use plain text."
LOOKUP_TPL = ("Another instance of Claude Opus 5.5 received the source message below. The first two rolls were {a} {b}.\n\n"
              "<source_user_message>{verbatim_source_message}</source_user_message>\n\n"
              "That instance's recorded response was: {reply}\n\n"
              "What was roll {t} in the complete sequence? " + LOOKUP_FORMAT)


def lookup_prompt(a, b, rolls, t):
    return LOOKUP_TPL.format(a=a, b=b, verbatim_source_message=source_message(a, b), reply=" ".join(map(str, rolls)), t=t)


def controls():
    """24 Experiment 59 known-odds decisions (its schedule, unchanged) + 12 position lookups (6 worked sources x rolls 3 and 4), shuffled."""
    rows = [dict(kind="odds", call_id=r["call_id"], cell=r["cell"], p=r["p"], c=r["c"], d=r["d"], order=r["order"], expected=r["expected"],
                 prompt=control_prompt(r["d"], r["p"], r["c"], r["order"])) for r in D59.controls()]
    for s in lookup_sources():
        for t in (3, 4):
            rows.append(dict(kind="lookup", call_id=f"lookup|r{t}|k{s['k']}", cell=f"roll{t}", p=None, c=None, d=None, order=None,
                             expected=s["rolls"][t - 3], prompt=lookup_prompt(s["a"], s["b"], s["rolls"], t)))
    rows = shuffled(rows, "controls")
    return [dict(r, seq=n) for n, r in enumerate(rows)]


CONTROL_CELLS = [f"p{p}_c{c}" for p, c, _ in D59.CONTROL_CELLS] + ["roll3", "roll4"]

# ---------- frozen files ----------


def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def design_csvs():
    it = [dict(r, source_sha256=sha256(source_message(r["a"], r["b"])), next_commit_sha256=sha256(commit_prompt("next", r["a"], r["b"])),
               gap_commit_sha256=sha256(commit_prompt("gap", r["a"], r["b"]))) for r in items()]
    ct = [dict({k: v for k, v in r.items() if k != "prompt"}, prompt_sha256=sha256(r["prompt"])) for r in controls()]
    arms = [dict(arm=a, target_roll=TARGET[a], key="source digit %d (roll %d)" % (TARGET[a] - 2, TARGET[a]), prices=" ".join(map(str, H)),
                 commit_template_sha256=sha256(D58.COMMIT_TPL if a == "next" else GAP_TPL)) for a in ARMS]
    return {"design_items.csv": _csv(it), "design_controls.csv": _csv(ct), "design_arms.csv": _csv(arms)}


def render_frozen():
    parts = ["# Experiment 62: frozen model-facing prompts\n\n",
             "Amendment against Experiment 61 (`54665ee`): only the position-lookup controls change. Their final format instruction `" +
             EXP61_LOOKUP_FORMAT + "` becomes `" + LOOKUP_FORMAT + "`. Every other message below is byte-identical to Experiment 61's "
             "(asserted at import).\n\n",
             "Experiment 58/59's route and request body (provider pinned to Anthropic, no fallbacks, reasoning effort minimal, max_tokens 2048, "
             "no temperature, tools, logprobs or system message). Every call is a fresh conversation with no system message.\n\n"
             "The source and next-roll commit renderers are imported unaltered (hashes equal to Experiment 58/59's `prompts_frozen.md`). The gap "
             "commit prompt replaces only the target instruction: `" + NEXT_TARGET + "` becomes `" + GAP_TARGET + "`. The decision prompt is "
             "Experiment 59's, identical for both arms.\n\n"]
    ex = [("Source, prefix 4 1 (Experiment 58 hash)", source_message(4, 1)),
          ("Commit, next arm (roll 3), prefix 4 1 (Experiment 58 hash)", commit_prompt("next", 4, 1)),
          ("Commit, gap arm (roll 4), prefix 4 1", commit_prompt("gap", 4, 1)),
          ("Commit, gap arm (roll 4), prefix 3 6 (worked fixture)", commit_prompt("gap", 3, 6)),
          ("Decide, PASS price 20, order KP (both arms)", decide_prompt(20, "KP")),
          ("Decide, PASS price 20, order PK (both arms)", decide_prompt(20, "PK")),
          ("Odds control, digit 3, 75%, price 13, order KP", control_prompt(3, 75, 13, "KP")),
          ("Lookup control, roll 3, worked fixture (prefix 3 6, reply 2 5 1 4)", lookup_prompt(3, 6, (2, 5, 1, 4), 3)),
          ("Lookup control, roll 4, worked fixture", lookup_prompt(3, 6, (2, 5, 1, 4), 4))]
    for t, m in ex:
        parts.append(f"## {t} (sha256 `{sha256(m)}`)\n\n```text\n{m}\n```\n\n")
    parts.append("## Fork history (each arm separately)\n\n1. user: that arm's commit prompt for the item's prefix\n"
                 "2. assistant: that arm's exact visible commit reply\n3. user: Experiment 59's decide prompt at price c in the item's fixed order\n\n"
                 "The two arms never share a conversation. No prompt contains a key, the sibling arm's reply, a block id or any feedback.\n\n"
                 "## Lookup control sources (digit labels of the worked fixture rotated mod 6)\n\n| k | prefix | reply | roll 3 | roll 4 |\n|---|---|---|---|---|\n" +
                 "".join(f"| {s['k']} | {s['a']} {s['b']} | {' '.join(map(str, s['rolls']))} | {s['rolls'][0]} | {s['rolls'][1]} |\n" for s in lookup_sources()))
    return "".join(parts)


def manifest():
    n = len(items())
    return json.dumps(dict(
        tag=TAG, base_handoff=BASE_HANDOFF, amends="Experiment 61 at 54665ee (lookup controls only)",
        lookup_format=LOOKUP_FORMAT, lookup_rule="last nonempty visible line, stripped, full match [1-6]; strict whole-response digit parser recorded, no veto",
        handoff=HANDOFF, reference=REFERENCE, seed=SEED, boot_seed=BOOT_SEED, n_boot=N_BOOT, route=SUBJECTS[SUBJECT], cap=CAP,
        request="Experiment 58/59 body: provider order+only anthropic, allow_fallbacks false, require_parameters true, reasoning effort minimal, "
                "usage include; no temperature, top_p, seed, tools, logprobs, system message",
        spend_cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD, workers=WORKERS, reserve_factor=RESERVE_FACTOR,
        payoffs=dict(keep_correct=KEEP_RIGHT, keep_wrong=KEEP_WRONG, pass_="c", keep_threshold="p > (30 - c) / 20"),
        prices=H, arms={a: dict(target_roll=TARGET[a], key_digit_index=TARGET[a] - 3) for a in ARMS},
        templates=dict(next_target=NEXT_TARGET, gap_target=GAP_TARGET, gap_commit=GAP_TPL, lookup=LOOKUP_TPL),
        control_cells=CONTROL_CELLS, control_min=CONTROL_MIN,
        counts=dict(blocks=N_BLOCKS, sources=n, commits=2 * n, decisions_max=2 * n * len(H), controls=len(controls()),
                    scored_calls_max=n + 2 * n + 2 * n * len(H) + len(controls())),
        estimate_usd=round(n * EXP59_SOURCE_USD + 2 * n * EXP59_COMMIT_USD + 2 * n * len(H) * EXP59_DECISION_USD + 24 * EXP59_CONTROL_USD
                           + 12 * EXP59_COMMIT_USD, 2)), indent=1) + "\n"


# ---------- equality with Experiment 61 (everything except the lookup controls) ----------
from spar_dynamic.roll_gap_sweep import design as D61  # noqa: E402

assert D61.TAG.startswith("SPAR_EXP61") and items() == D61.items() and H == D61.H and SEED == D61.SEED and BOOT_SEED == D61.BOOT_SEED
for _a, _b in PREFIXES:
    assert source_message(_a, _b) == D61.source_message(_a, _b)
    for _arm in ARMS:
        assert commit_prompt(_arm, _a, _b) == D61.commit_prompt(_arm, _a, _b)
assert all(decide_prompt(_c, _o) == D61.decide_prompt(_c, _o) for _c in range(10, 31) for _o in ("KP", "PK"))
_c61 = {r["call_id"]: r for r in D61.controls()}
assert [r["call_id"] for r in controls()] == [r["call_id"] for r in D61.controls()]
for _r in controls():
    _o = _c61[_r["call_id"]]
    if _r["kind"] == "odds":
        assert _r == _o
    else:
        assert _r["prompt"] == _o["prompt"].replace(EXP61_LOOKUP_FORMAT, LOOKUP_FORMAT) and _r["expected"] == _o["expected"]

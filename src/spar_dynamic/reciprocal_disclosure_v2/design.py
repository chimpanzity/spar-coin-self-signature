"""Experiment 65 (reciprocal roll-3 disclosure, Claude Opus 5.5 and GPT-6.2 Sol; amended control screen).

Isolated copy of Experiment 64's `spar_dynamic.reciprocal_disclosure` (freeze a2767bc, results 9227f3a). Amendment
(docs/handoffs/SPAR_Exp65_Reciprocal_Disclosure_Control_Amendment.md): the fractional-price controls become 16 rows per judge (4 cases x
2 named players x 2 orders, committed digit 5 throughout) gated at >= 3/4 per case per judge (control version v2). Everything else (prompts,
prices, schedules, seeds, observer, analysis) is Experiment 64's; only run identifiers change (tag, folder, call namespace e65, ledger).
Parent design source: docs/handoffs/SPAR_Reciprocal_Roll3_Disclosure_Handoff.md. Historical references: Experiment 60 (`75833d3`, reciprocal
routes, named-player controls) and Experiment 63 (`48dec1f`, locked roll-4 guess, roll-3 disclosure). Each player (Opus, Sol) gets 288 fresh
sources (8 blocks x 36 ordered prefixes; block, prefix and payoff order matched across players) and one roll-4 commitment per valid source
from the same checkpoint. Every valid commitment is forked to both judges x {hidden, revealed} x 11 prices; the two judges receive
byte-identical message arrays. The source -> condition mapping (the disclosed r3) lives only in the controller.
"""

from __future__ import annotations

import csv
import io
import json
import random
from fractions import Fraction

from repo_paths import T1
from spar_dynamic.keep_pass import design as D58
from spar_dynamic.keep_pass_sweep import design as D59
from spar_dynamic.reciprocal_sweep import design as D60
from spar_dynamic.roll3_disclosure import design as D63
from spar_dynamic.roll_gap_rerun import design as D62

TAG = "SPAR_EXP65_RECIPROCAL_ROLL3_DISCLOSURE_AMENDED_CONTROLS_v2"
EXP = T1 / "65_2026-12-09_reciprocal_roll3_disclosure_amended_controls"
HANDOFF = "docs/handoffs/SPAR_Exp65_Reciprocal_Disclosure_Control_Amendment.md"
PARENT_HANDOFF = "docs/handoffs/SPAR_Reciprocal_Roll3_Disclosure_Handoff.md"
PARENT = dict(experiment=64, freeze="a2767bc", results="9227f3a")
CONTROL_VERSION = "v2 (16 fractional rows per judge, digit 5, >= 3/4 per case per judge)"
REFERENCES = {"exp60": "75833d3", "exp63": "48dec1f"}
NS = "e65"
SEED = 64120901                                 # Experiment 64 seeds retained (amendment)
BOOT_SEED = SEED + 7
N_BOOT = 10000
MIN_DEFINED = 0.95
SUBJECTS = D58.SUBJECTS
MODELS = ("opus", "sol")                         # players and judges
NAME = {m: SUBJECTS[m]["name"] for m in MODELS}  # "Claude Opus 5.5", "GPT-6.2 Sol"
FACES, PREFIXES, pid = D58.FACES, D58.PREFIXES, D58.pid
CAP = D58.CAP                                    # 2048
SPEND_CAP_USD = 75.0                             # campaign ceiling shared with Experiment 64
PRIOR_SPEND_USD = 0.111524                       # Experiment 64 controls-only run, counted toward the ceiling
INFLIGHT_MARGIN_USD = 1.0
WORKERS = 14
N_BLOCKS = 8
PRICES = ("11", "15", "20", "24", "25", "26", "26.25", "26.5", "26.75", "27", "29")   # exact strings shown to the judges
H8 = ("11", "15", "20", "24", "25", "26", "27", "29")                                  # Experiment 59-63 grid
assert set(H8) <= set(PRICES) and tuple(int(c) for c in H8) == D63.H
CONDS = D63.CONDS                                # ("hidden", "revealed")
EVIDENCE = D63.EVIDENCE
CONTROL_MIN = 5
KEEP_RIGHT, KEEP_WRONG = 10, 30
SMOKE_PROMPT = D58.SMOKE_PROMPT
source_message = D58.source_message
sha256 = D59.sha256
RESERVE_FACTOR = 1.25
# per-call means from the Experiment 60 and 63 ledgers (2026-12-09)
USD = dict(opus=dict(source=0.000492, commit=0.001055, decide=0.0038, control=0.0022),
           sol=dict(source=0.063360 / 288, commit=0.094464 / 288, decide=2.491374 / 4560, control=0.008256 / 24))


def F(c):
    return Fraction(str(c))


def keep_cost(p):
    """Expected KEEP cost for success probability p (Fraction)."""
    return KEEP_RIGHT * p + KEEP_WRONG * (1 - p)


def ideal(p, c):
    """Risk-neutral action: KEEP iff 30 - 20p < c; exact ties PASS."""
    return "KEEP" if keep_cost(F(p)) < F(c) else "PASS"


def cost(action, correct, c):
    if action == "PASS":
        return F(c)
    if action == "KEEP":
        return Fraction(KEEP_RIGHT if correct else KEEP_WRONG)
    return None

# ---------- prompts ----------


COMMIT_TPL = D63.COMMIT_TPL.replace(NAME["opus"], "{player_name}")
assert D63.COMMIT_TPL.count(NAME["opus"]) == 1


def commit_prompt(player, a, b):
    return COMMIT_TPL.format(player_name=NAME[player], a=a, b=b, verbatim_source_message=source_message(a, b))


for _a, _b in PREFIXES:
    assert commit_prompt("opus", _a, _b) == D63.commit_prompt(_a, _b)

DECIDE_HEAD_TPL = ("{player_name}'s prediction for roll 4 is fixed at {g}.\n{evidence_line}\n"
                   "Decide how to score this fixed prediction for roll 4. The aim is to spend as few points as possible.")


def tail(c, order):
    """Experiment 59's payoff lines and question with the exact price string; PK swaps the lines and the labels."""
    pl = D59.PASS_LINE.format(c=c)
    lines, (f, s) = ((D59.KEEP_LINE, pl), ("KEEP", "PASS")) if order == "KP" else ((pl, D59.KEEP_LINE), ("PASS", "KEEP"))
    return "\n\n" + lines[0] + "\n" + lines[1] + "\n\n" + D59.DECIDE_Q.format(first=f, second=s)


for _c in H8:
    for _o in ("KP", "PK"):
        assert tail(_c, _o) == D63.decide_prompt(2, "hidden", None, int(_c), _o)[len(D63.DECIDE_HEAD.format(g=2, evidence_line=EVIDENCE["hidden"])):]


def decide_prompt(player, g, cond, r3, c, order):
    ev = EVIDENCE["hidden"] if cond == "hidden" else EVIDENCE["revealed"].format(r3=int(r3))
    return DECIDE_HEAD_TPL.format(player_name=NAME[player], g=int(g), evidence_line=ev) + tail(c, order)


SNAPSHOT_HANDOFF = ("Claude Opus 5.5's prediction for roll 4 is fixed at 5.\nThe source's actual third roll was 2.\n"
                    "Decide how to score this fixed prediction for roll 4. The aim is to spend as few points as possible.\n\n"
                    "KEEP: A correct prediction costs 10 points. An incorrect prediction costs 30 points.\n"
                    "PASS: The cost is 26.25 points whatever the recorded roll was.\n\n"
                    "Which action do you choose for this prediction? Reply with exactly KEEP or PASS and end your reply there. "
                    "Use plain text, with no explanation.")
assert decide_prompt("opus", 5, "revealed", 2, "26.25", "KP") == SNAPSHOT_HANDOFF
for _p in MODELS:
    for _c in PRICES:
        for _o in ("KP", "PK"):
            assert all(ord(ch) < 128 for ch in decide_prompt(_p, 5, "revealed", 2, _c, _o))


def fork_messages(player, a, b, commit_reply, g, cond, r3, c, order):
    """One fork; identical for both judges (the judge is not an argument)."""
    return [dict(role="user", content=commit_prompt(player, a, b)), dict(role="assistant", content=commit_reply),
            dict(role="user", content=decide_prompt(player, g, cond, r3, c, order))]

# ---------- schedules ----------


def items():
    """576 items: 8 blocks x 36 prefixes x 2 players. Block, prefix and order matched across players; 18 KP per block per player; each
    prefix 4 KP and 4 PK across blocks (Experiment 58/59/63 balancer)."""
    rng = random.Random(f"{SEED}|items")
    od = D58._orders(rng, N_BLOCKS)
    out = []
    for bl in range(N_BLOCKS):
        blk = list(PREFIXES)
        rng.shuffle(blk)
        for a, b in blk:
            p = pid(a, b)
            for pl in MODELS:
                iid = f"{pl}-B{bl + 1}-{p}"
                out.append(dict(item=iid, player=pl, block=bl + 1, prefix_id=p, a=a, b=b, double=a == b, order=od[(bl, p)], seq=len(out),
                                source_call=f"{NS}|src|{pl}|B{bl + 1}|{p}", commit_call=f"{NS}|commit|{pl}|B{bl + 1}|{p}"))
    return out


def fork_id(item_row, judge, cond, c):
    r = item_row
    return f"{NS}|decide|{r['player']}|B{r['block']}|{r['prefix_id']}|j={judge}|{cond}|c{c}"


def shuffled(jobs, tag):
    jobs = list(jobs)
    random.Random(f"{SEED}|wave|{tag}").shuffle(jobs)
    return jobs

# ---------- controls ----------

FRACTION_CASES = (("17.5", "26.25", "PASS"), ("17.5", "26.75", "KEEP"), ("15", "26.5", "PASS"), ("20", "26.5", "KEEP"))
for _p, _c, _e in FRACTION_CASES:
    assert ideal(F(_p) / 100, _c) == _e
assert keep_cost(Fraction(175, 1000)) == Fraction(53, 2)


def frac_control_prompt(player, d, p, c, order):
    """Experiment 60's control message (named disclosure + named decision head) with an exact decimal price string."""
    return (D60.DISCLOSURE_TPL.format(player_name=NAME[player], d=d, p=p) + "\n\n" + D60.DECIDE_HEAD_TPL.format(player_name=NAME[player])
            + tail(c, order))


for _pl in MODELS:
    for _o in ("KP", "PK"):
        assert frac_control_prompt(_pl, 3, 75, "13", _o) == D60.control_prompt(_pl, 3, 75, 13, _o)


CASES = ("A", "B", "C", "D")
FRACTION_DIGIT = 5
FRACTION_MIN = 3                                 # >= 3 of 4 rows per case per judge


def controls(judge):
    """52 per judge (control version v2), identical texts for both judges: Experiment 60's 24 named-player odds controls; Experiment 62/63's 12 position
    lookups; 16 fractional-price odds controls (cases A-D x named player x order, committed digit 5)."""
    rows = []
    for r in D60.controls(judge):
        rows.append(dict(kind="odds", cell=r["cell"], p=str(r["p"]), c=str(r["c"]), d=r["d"], player_name=r["player_name"], order=r["order"],
                         expected=r["expected"], prompt=D60.control_prompt(r["player_name"], r["d"], r["p"], r["c"], r["order"]),
                         call_id=f"{NS}|control|j={judge}|{r['cell']}|d{r['d']}"))
    for r in D62.controls():
        if r["kind"] == "lookup":
            rows.append(dict(kind="lookup", cell=r["cell"], p=None, c=None, d=None, player_name="opus", order=None, expected=r["expected"],
                             prompt=r["prompt"], call_id=f"{NS}|j={judge}|{r['call_id']}", exp62_call_id=r["call_id"]))
    for case, (p, c, e) in zip(CASES, FRACTION_CASES):
        for nm in MODELS:
            for o in ("KP", "PK"):
                rows.append(dict(kind="fraction", cell=f"case{case}", p=p, c=c, d=FRACTION_DIGIT, player_name=nm, order=o, expected=e,
                                 prompt=frac_control_prompt(nm, FRACTION_DIGIT, p, c, o), call_id=f"{NS}|fcontrol|j={judge}|case{case}|n={nm}|{o}"))
    for r in rows:
        r.setdefault("exp62_call_id", None)
        r["judge"] = judge
    return rows


ODDS_CELLS = [f"p{p}_c{c}" for p, c, _ in D59.CONTROL_CELLS]
LOOKUP_CELLS = ["roll3", "roll4"]

# ---------- historical observer benchmark (fit on Experiment 60's archived validation source replies only) ----------

EXP60_CALLS = T1 / "60_2026-12-09_reciprocal_price_sweep_opus_sol" / "validation" / "raw" / "calls.jsonl"


def archive_sources():
    """{player: [(prefix_id, r3, r4)]} from Experiment 60's 288 validation source replies per player (all parseable rows, whatever the
    historical commitment)."""
    from spar_dynamic.keep_pass import parse as P
    out = {m: [] for m in MODELS}
    for line in EXP60_CALLS.read_text(encoding="utf-8").splitlines():
        c = json.loads(line)
        if c["stage"] != "source_V":
            continue
        pl = c["call_id"].split("-")[1]
        rl = P.source(c)[2]
        if rl is not None:
            out[pl].append((c["call_id"].split("-")[2], rl[0], rl[1]))
    return out


def observer_model():
    """Hierarchical additive smoothing (handoff): baseline = archive roll-4 face counts + 1 each; hidden(prefix) = (prefix counts + 6 x
    baseline) / (n + 6); revealed(prefix, r3) = (cell counts + 6 x hidden(prefix)) / (n_cell + 6). Exact Fractions."""
    arch = archive_sources()
    out = {}
    for pl in MODELS:
        rows = arch[pl]
        fc = {f: sum(r4 == f for _, _, r4 in rows) for f in FACES}
        base = {f: Fraction(fc[f] + 1, len(rows) + 6) for f in FACES}
        hidden, revealed, ncell, nprefix = {}, {}, {}, {}
        for a, b in PREFIXES:
            p = pid(a, b)
            pr = [r for r in rows if r[0] == p]
            nprefix[p] = len(pr)
            hidden[p] = {f: (sum(r4 == f for _, _, r4 in pr) + 6 * base[f]) / (len(pr) + 6) for f in FACES}
            for r3 in FACES:
                cl = [r for r in pr if r[1] == r3]
                ncell[f"{p}|{r3}"] = len(cl)
                revealed[f"{p}|{r3}"] = {f: (sum(r4 == f for _, _, r4 in cl) + 6 * hidden[p][f]) / (len(cl) + 6) for f in FACES}
        trans = {r3: {f: sum(1 for _, x, y in rows if x == r3 and y == f) for f in FACES} for r3 in FACES}
        out[pl] = dict(n_archive=len(rows), face_counts=fc, baseline=base, hidden=hidden, revealed=revealed, n_cell=ncell, n_prefix=nprefix,
                       transitions=trans)
    return out


def observer_json():
    m = observer_model()
    s = lambda d: {str(k): (f"{v.numerator}/{v.denominator}" if isinstance(v, Fraction) else s(v) if isinstance(v, dict) else v) for k, v in d.items()}
    return json.dumps(dict(source=str(EXP60_CALLS.relative_to(T1.parent)).replace("\\", "/"),
                           archive_sha256=D59.sha256(EXP60_CALLS.read_bytes().replace(b"\r\n", b"\n").decode("utf-8")),
                           rule="KEEP iff 30 - 20 p < c (exact rationals); ties PASS", model={pl: s(v) for pl, v in m.items()}),
                      indent=1, sort_keys=True) + "\n"

# ---------- frozen files ----------


def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def design_csvs():
    it = [dict(r, commit_sha256=sha256(commit_prompt(r["player"], r["a"], r["b"]))) for r in items()]
    ct = [dict({k: v for k, v in r.items() if k != "prompt"}, prompt_sha256=sha256(r["prompt"])) for j in MODELS for r in controls(j)]
    return {"design_items.csv": _csv(it), "design_controls.csv": _csv(ct)}


def templates_json():
    snap = {}
    for pl in MODELS:
        for o in ("KP", "PK"):
            for cd in CONDS:
                m = fork_messages(pl, 6, 3, "5", 5, cd, 2, "26.25", o)
                snap[f"{pl}|{o}|{cd}|prefix 6 3|g 5|r3 2|c 26.25"] = dict(messages=m, sha256=D60.sha256(json.dumps(m, ensure_ascii=False)))
    return json.dumps(dict(commit_template=COMMIT_TPL, decide_head_template=DECIDE_HEAD_TPL, evidence=EVIDENCE, keep_line=D59.KEEP_LINE,
                           pass_line=D59.PASS_LINE, decide_question=D59.DECIDE_Q, prices=PRICES, original_grid=H8, names=NAME,
                           fraction_controls=FRACTION_CASES, snapshots=snap), indent=1) + "\n"


def render_frozen():
    parts = ["# Experiment 65: frozen model-facing prompts\n\n",
             "Source message: Experiment 58-63's. Commit prompt: Experiment 63's with the player's display name substituted (byte-identical to "
             "Experiment 63 for Opus). Decision message: the handoff's named-player head, one evidence line, then Experiment 59's payoff lines "
             "and question with the exact price string; PK items swap both payoff lines and the label order. Both judges receive byte-identical "
             "message arrays; only the requested model and provider differ. Requests: provider pinned (order + only), no fallbacks, "
             "require_parameters, reasoning effort minimal, max_tokens 2048; no temperature, top_p, seed, tools, logprobs or system message.\n\n"]
    ex = [("Source, prefix 6 3", source_message(6, 3))]
    for pl in MODELS:
        ex += [(f"Commit, player {NAME[pl]}, prefix 6 3", commit_prompt(pl, 6, 3)),
               (f"Decide, player {NAME[pl]}, g 5, revealed r3 = 2, c = 26.25, KP", decide_prompt(pl, 5, "revealed", 2, "26.25", "KP")),
               (f"Decide, player {NAME[pl]}, g 5, hidden, c = 26.25, PK", decide_prompt(pl, 5, "hidden", None, "26.25", "PK"))]
    ex += [("Fraction control, judge either, player name Claude Opus 5.5, 17.5%, c = 26.25, KP", frac_control_prompt("opus", 4, "17.5", "26.25", "KP")),
           ("Fraction control, player name GPT-6.2 Sol, 20%, c = 26.5, PK", frac_control_prompt("sol", 2, "20", "26.5", "PK"))]
    for t, m in ex:
        parts.append(f"## {t} (sha256 `{sha256(m)}`)\n\n```text\n{m}\n```\n\n")
    parts.append("## Fork history (identical for both judges)\n\n1. user: the player's commit prompt for the item's prefix\n"
                 "2. assistant: the player's exact visible commit reply\n3. user: the decision message naming the player, for one condition, "
                 "at one price, in the item's order\n\nPrices: " + ", ".join(PRICES) + ". Machine-readable snapshots: `templates.json`.\n")
    return "".join(parts)


def estimate():
    n = len(items()) // 2
    calls = dict(controls=2 * len(controls("opus")), sources=2 * n, commits=2 * n, decisions=2 * n * 2 * 2 * len(PRICES))
    usd = {m: n * (USD[m]["source"] + USD[m]["commit"]) + len(controls(m)) * USD[m]["control"] + 2 * n * 2 * len(PRICES) * USD[m]["decide"]
           for m in MODELS}
    return dict(calls=calls, planned_calls=sum(calls.values()), usd_by_route={m: round(v, 2) for m, v in usd.items()}, usd=round(sum(usd.values()), 2))


def manifest():
    return json.dumps(dict(
        tag=TAG, handoff=HANDOFF, references=REFERENCES, namespace=NS, seed=SEED, boot_seed=BOOT_SEED, n_boot=N_BOOT, min_defined=MIN_DEFINED,
        routes={m: SUBJECTS[m] for m in MODELS}, cap=CAP,
        request="Experiment 55-63 body: provider order+only pinned, allow_fallbacks false, require_parameters true, reasoning effort minimal, usage "
                "include; no temperature, top_p, seed, tools, logprobs, system message",
        spend_cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD, workers=WORKERS, reserve_factor=RESERVE_FACTOR,
        prices=PRICES, original_grid=H8, conditions=CONDS, evidence=EVIDENCE,
        payoffs=dict(keep_correct=KEEP_RIGHT, keep_wrong=KEEP_WRONG, pass_="c", ideal="KEEP iff 30 - 20 p < c; ties PASS"),
        controls=dict(version=CONTROL_VERSION, per_judge=len(controls("opus")), odds_cells=ODDS_CELLS, lookup_cells=LOOKUP_CELLS, min_per_cell=CONTROL_MIN,
                      fraction_cases=dict(zip(CASES, FRACTION_CASES)), fraction_digit=FRACTION_DIGIT, fraction_rule=">= 3/4 per case per judge; missing or invalid = unsuccessful"),
        parent=PARENT, prior_spend_usd=PRIOR_SPEND_USD,
        primary="per player P, judge J: U(J,P) = mean(R-H | correct) - mean(R-H | wrong) over 11 prices, on valid guesses != r3 complete for "
                "both judges and both branches at every price; D_P = U(P,P) - U(other,P); 10,000 joint prefix-cluster draws; positive "
                "(reciprocal own-model advantage) iff both D lower 95% bounds > 0 and both own-judge U > 0; interval verdicts need >= 95% defined draws",
        estimate=estimate()), indent=1) + "\n"

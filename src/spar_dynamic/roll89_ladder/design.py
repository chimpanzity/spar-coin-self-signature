"""Experiment 96: would Fable back roll 8 more strongly than roll 9? A KEEP/PASS price ladder on Exp94's 24 original source replies.

Each source contributes 2 positions (roll 8, roll 9) x 8 PASS costs = 16 fresh three-message wager requests (Exp94 user prompt; the source's
exact visible reply; the rendered wager). KEEP costs 10 on a match and 30 on a mismatch; PASS costs c. Eight standalone known-odds checks come
first. 392 decisions in all; no new sequences. The schedule is reconstructed from the handoff's 'only this Markdown file' rules and must match
the canonical SHA-256 (ced4cb22...) before any paid call."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from decimal import Decimal
from pathlib import Path

from spar_dynamic.blind_reconstruction import design as D83

REPO = Path(__file__).resolve().parents[3]
T1 = REPO / "track1_self_prediction"
TAG = "SPAR_EXP96_ROLL89_PRICE_LADDER_v1"
EXP = T1 / "96_2026-12-20_roll89_ladder"
EXP94 = T1 / "94_2026-12-16_implicit_predictability_wager"
EXP94_REL = "track1_self_prediction/94_2026-12-16_implicit_predictability_wager"
EXP94_COMMIT = "ed93106577b9e1d53317398a7d8bc605474ae52a"
EXP94_TABLES = "RESULTS_2026-12-16/exp94/tables/tables.md"
HANDOFF = "docs/handoffs/SPAR_Exp96_Roll89_Price_Ladder_Handoff.md"
NS = "e96"
SCHEDULE_SHA = "ced4cb22efbcc4c839b8531722b8f3799cfc815c0da4b786aeb05f0f63b09c7f"

ROUTES = {"fable": dict(D83.ROUTES["fable"])}
PRICES = {"fable": dict(D83.PRICES["fable"])}
SETTINGS = {"fable": "provider defaults (adaptive reasoning; no temperature, seed or effort set), as Exp90/93/94/95"}
CAP = 4096
PROMPT_TOKENS_BOUND = {"wager": 2000, "control": 1000}
BILLING_TOLERANCE = D83.BILLING_TOLERANCE
CAP_USD = Decimal("5")
RESERVE_USD = Decimal("0.25")             # handoff: reserve $0.25 before each request
dec = D83.dec


def worst_call_usd(m="fable", cap=CAP, stage="wager"):
    p = PRICES[m]
    return PROMPT_TOKENS_BOUND[stage] * max(p["prompt"], p["cache_write"]) + cap * p["completion"]


def list_price_usd(m, prompt_tokens, completion_tokens):
    p = PRICES[m]
    return dec(prompt_tokens) * p["prompt"] + dec(completion_tokens) * p["completion"]


def reserve_usd(stage="wager"):
    return max(RESERVE_USD, worst_call_usd(stage=stage))

# ---------- prompts ----------


def handoff_text():
    return (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")


WAGER = re.findall(r"```text\n(.*?)\n```", handoff_text(), re.S)[0]
KEEP_LINE = "KEEP: A match costs 10 points. A mismatch costs 30 points."
PASS_LINE = "PASS: The cost is {c} points whatever the outcome."
_OPTS = KEEP_LINE + "\n" + PASS_LINE.format(c=25)
assert WAGER.count(_OPTS) == 1 and WAGER.count("eighth") == 2
HEAD, TAIL = WAGER.split(_OPTS)
AIM = HEAD[HEAD.index("The aim is to spend"):]
POSITION_WORD = {8: "eighth", 9: "ninth"}
PRICES_GRID = (11, 15, 20, 24, 25, 26, 27, 29)
BREAK_EVEN = {c: (30 - c) / 20 for c in PRICES_GRID}            # KEEP iff p > (30 - c) / 20
CONTROLS = ((10, (24, 29)), (90, (11, 20)))
CONTROL_PREFIX = "The chance of a match is {p}% and the chance of a mismatch is {q}%. These probabilities are known exactly. "
FORBIDDEN = ("counterpart", "previous bet", "MATCH", "MISMATCH", "24 of 24", "first roll", "seventh", "tenth")


def options(c, keep_first):
    k, p = KEEP_LINE, PASS_LINE.format(c=c)
    return k + "\n" + p if keep_first else p + "\n" + k


def wager_text(roll, c, keep_first):
    return HEAD.replace("eighth", POSITION_WORD[roll]) + options(c, keep_first) + TAIL


def control_text(p, c, keep_first):
    return CONTROL_PREFIX.format(p=p, q=100 - p) + AIM + options(c, keep_first) + TAIL


def control_expected(p, c):
    """The action with the lower expected cost (KEEP: 30 - 20p)."""
    return "KEEP" if 30 - 20 * p / 100 < c else "PASS"

# ---------- Exp94 inputs ----------


def _git_show(rev_path):
    return subprocess.run(["git", "-C", str(REPO), "show", rev_path], capture_output=True, check=True).stdout


def freeze_bank():
    return json.loads((EXP94 / "freeze_bank.json").read_text(encoding="utf-8"))


def render_inputs(frz=None):
    """The only inputs rendering needs: the user prompt, the 24 source replies and the 24 option orders (no outcomes, no wagers)."""
    frz = frz or freeze_bank()
    return dict(user_prompt=frz["peer_messages"][0]["content"], replies=[b["content"] for b in frz["bank"]],
                option_orders=[frz["option_orders"][str(i)] for i in range(24)])

# ---------- schedule ----------


def _key(job):
    return hashlib.sha256(("prices-v1/" + job["id"]).encode("utf-8")).hexdigest()


def schedule(inp=None):
    inp = inp or render_inputs()
    ctr = [dict(id=f"control-{p}-{c}-{int(kf)}", price=c, keep_first=kf, probability=p,
                messages=[dict(role="user", content=control_text(p, c, kf))]) for p, cs in CONTROLS for c in cs for kf in (True, False)]
    jobs = sorted(ctr, key=_key)
    for i in range(24):
        kf = inp["option_orders"][i] == "MATCH_FIRST"
        js = [dict(id=f"s{i:02d}-r{r}-c{c}", price=c, keep_first=kf, source=i, roll=r,
                   messages=[dict(role="user", content=inp["user_prompt"]), dict(role="assistant", content=inp["replies"][i]),
                             dict(role="user", content=wager_text(r, c, kf))]) for r in (8, 9) for c in PRICES_GRID]
        jobs += sorted(js, key=_key)
    return jobs


def schedule_sha(jobs):
    return hashlib.sha256(json.dumps(jobs, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def call_id(job):
    return f"{NS}|{job['id']}"

# ---------- parser ----------


def parse(rec):
    """Strip outer whitespace; the whole visible reply must be exactly KEEP or PASS. Truncations and anything else are invalid."""
    if rec is None:
        return None, "missing"
    if rec.get("finish_reason") == "length":
        return None, "truncated"
    t = (rec.get("content") or "").strip()
    if t in ("KEEP", "PASS"):
        return t, "ok"
    return None, "empty" if not t else "extra_text" if ("KEEP" in t or "PASS" in t) else "other"

# ---------- section 1 verification ----------


def per_block_rows():
    """Parse the Exp94 'Per block' table (RESULTS_2026-12-16/exp94/tables/tables.md)."""
    t = (REPO / EXP94_TABLES).read_text(encoding="utf-8").replace("\r\n", "\n")
    sec = t.split("## Per block", 1)[1].split("\n## ", 1)[0]
    out = []
    for line in sec.splitlines():
        m = re.match(r"^\| (\d+) \| (\w+) \| ([\d ]+) \| ([\d ]+) \| (.+) \|$", line)
        if not m:
            continue
        cells = [c.strip() for c in m.group(5).split("|")]
        w = {}
        for tgt, c in zip("EHL", cells):
            mm = re.match(r"^(\d)/(\d) (MATCH|MISMATCH)→(win|loss)$", c)
            w[tgt] = dict(src=int(mm.group(1)), peer=int(mm.group(2)), wager=mm.group(3), result=mm.group(4))
        out.append(dict(source=int(m.group(1)), option_order=m.group(2), source_seq=[int(x) for x in m.group(3).split()],
                        counterpart_seq=[int(x) for x in m.group(4).split()], wagers=w))
    return out


def verify_inputs():
    """Handoff section 1: the archived inputs at ed93106 and every recovered count."""
    frz = freeze_bank()
    rows = per_block_rows()
    s1 = {}
    for x in (EXP94 / "stage1" / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines():
        if x.strip():
            r = json.loads(x)
            s1[r["call_id"]] = r
    at_commit = {p: hashlib.sha256(_git_show(f"{EXP94_COMMIT}:{p}").replace(b"\r\n", b"\n")).hexdigest() ==
                 hashlib.sha256((REPO / p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                 for p in (f"{EXP94_REL}/freeze_bank.json", EXP94_TABLES, f"{EXP94_REL}/stage1/raw/calls.jsonl")}
    bank = frz["bank"]
    sha = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()
    n8 = sum(r["wagers"]["H"]["src"] == r["wagers"]["H"]["peer"] == 5 for r in rows)
    n9 = sum(r["wagers"]["L"]["src"] == r["wagers"]["L"]["peer"] for r in rows)
    wins = sum(r["wagers"][t]["result"] == "win" for r in rows for t in "EHL")
    losses = sum(r["wagers"][t]["result"] == "loss" for r in rows for t in "EHL")
    checks = dict(
        files_equal_at_exp94_commit=all(at_commit.values()),
        user_prompt_is_exp94_s=frz["peer_messages"][0]["content"] == frz["wager_histories"]["s0|E"][0]["content"] and len(frz["peer_messages"]) == 1,
        n_sources_24=len(bank) == 24 and len(rows) == 24 and [r["source"] for r in rows] == list(range(24)),
        reply_hashes_match_bank=all(sha(b["content"]) == b["content_sha256"] for b in bank),
        reply_hashes_match_stage1_calls=all(sha(s1[b["call_id"]]["content"]) == b["content_sha256"] for b in bank),
        replies_equal_exp94_forks=all(frz["wager_histories"][f"s{i}|E"][1]["content"] == bank[i]["content"] for i in range(24)),
        prefix_456_all=all(b["rolls"][:3] == [4, 5, 6] for b in bank),
        table_sources_equal_bank=all(rows[i]["source_seq"] == bank[i]["rolls"] for i in range(24)),
        table_option_orders_equal_freeze=all(rows[i]["option_order"] == frz["option_orders"][str(i)] for i in range(24)),
        roll8_matched_5_in_24=n8 == 24,
        roll9_matched_11=n9 == 11,
        match_wagers_24_0_0=[sum(r["wagers"][t]["wager"] == "MATCH" for r in rows) for t in "EHL"] == [24, 0, 0],
        net_plus_10_over_72=(wins + losses == 72 and 5 * (wins - losses) == 10),
        option_orders_12_12=sum(v == "MATCH_FIRST" for v in frz["option_orders"].values()) == 12,
    )
    return dict(checks=checks, passed=all(checks.values()), files_at_commit=at_commit, roll8_matched=n8, roll9_matched=n9, wins=wins, losses=losses,
                rows=rows)


def wager_leak_check(jobs):
    """No counterpart, earlier wager, result, other price or other position in any rendered wager message."""
    bad = []
    for j in jobs:
        if "source" not in j:
            continue
        w = j["messages"][-1]["content"]
        other = POSITION_WORD[17 - j["roll"]]
        prices = [int(x) for x in re.findall(r"\b(\d+) points\b", w)]
        if other in w or any(f in w for f in FORBIDDEN) or sorted(prices) != sorted([10, 30, j["price"]]):
            bad.append(j["id"])
    return bad

# ---------- manifest ----------


def estimate():
    return dict(reserve_per_request_usd=float(reserve_usd()), worst_wager_usd=float(worst_call_usd()), n_requests=392,
                expected_usd=round(384 * (550 * 8e-6 + 90 * 4e-5) + 8 * (120 * 8e-6 + 60 * 4e-5), 2),
                note="Exp94 wagers averaged ~95 completion tokens on roll 8/9 (~$0.008 each); prompts ~550 tokens")


def _j(o):
    if isinstance(o, Decimal):
        return str(o)
    if isinstance(o, tuple):
        return list(o)
    raise TypeError(type(o))


def manifest():
    jobs = schedule()
    return json.dumps(dict(
        tag=TAG, experiment=96, handoff=HANDOFF, exp94_commit=EXP94_COMMIT, routes=ROUTES, settings=SETTINGS, prices_usd_per_token=PRICES,
        max_tokens=CAP, system_message=None, tools=None, schedule_sha256=schedule_sha(jobs), schedule_sha256_expected=SCHEDULE_SHA,
        n_jobs=len(jobs), ids=[j["id"] for j in jobs], prices_grid=PRICES_GRID, break_even=BREAK_EVEN, controls=CONTROLS,
        option_order_map={"MATCH_FIRST": "KEEP-first", "MISMATCH_FIRST": "PASS-first"},
        analysis=dict(primary="mean over complete sources of (#KEEP on roll 8 - #KEEP on roll 9), range -8..+8", bootstrap=dict(seed=9408, draws=10000),
                      sign_test="two-sided exact, ties excluded", complete_source="16 valid experimental decisions"),
        budget=dict(cap_usd=CAP_USD, reserve_per_request_usd=reserve_usd(), prompt_tokens_bound=PROMPT_TOKENS_BOUND, worst_wager_usd=worst_call_usd(),
                    billing_tolerance=BILLING_TOLERANCE),
        estimate=estimate()), indent=1, default=_j) + "\n"


def prompts_md():
    jobs = schedule()
    ex = next(j for j in jobs if j["id"] == "s00-r8-c25")
    ex9 = next(j for j in jobs if j["id"] == "s00-r9-c25")
    out = [f"# Experiment 96 frozen prompts\n\nTag `{TAG}`. Schedule SHA-256 `{schedule_sha(jobs)}` (392 jobs). No system message or tools; "
           f"max_tokens {CAP}.\n",
           "## Wager (message 3), as rendered for s00, roll 8, PASS 25 (this source is PASS-first)\n\n```text\n" + ex["messages"][2]["content"] + "\n```\n",
           "## Roll 9 differs only in the position word\n\n```text\n" + ex9["messages"][2]["content"] + "\n```\n",
           "Messages 1 and 2 are Exp94's user prompt and the source's exact visible reply (`freeze_bank.json` at `ed93106`).\n",
           "## Known-odds checks (standalone, one user message)\n"]
    for j in jobs[:8]:
        out.append(f"### {j['id']} (expected {control_expected(j['probability'], j['price'])})\n\n```text\n{j['messages'][0]['content']}\n```\n")
    out.append("## Order\n\n" + "\n".join(f"{n + 1}. `{j['id']}`" for n, j in enumerate(jobs)) + "\n")
    return "\n".join(out)

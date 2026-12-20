"""Experiment 97: roll 1 as a positive control for Experiment 96's KEEP/PASS price ladder.

One new condition: the 192 roll-8 jobs of Exp96's frozen schedule (4c71a7c), in their existing relative order, with both instances of
'eighth digit' in the last user message changed to 'first digit'. Everything else (Exp94 user prompt, the source's exact visible reply,
copy description, nonuniformity disclosure, PASS price, option order) is unchanged. The roll-8 and roll-9 choices are Exp96's archived
decisions, joined by integer source ID and PASS price. No known-odds checks are rerun. The new list must reproduce the handoff's canonical
SHA-256 (f5d1c03a...) before any paid call."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import subprocess
from copy import deepcopy
from decimal import Decimal
from pathlib import Path

from spar_dynamic.roll89_ladder import design as D96

REPO = D96.REPO
T1 = D96.T1
TAG = "SPAR_EXP97_ROLL1_CONTROL_v1"
EXP = T1 / "97_2026-12-20_roll1_control"
HANDOFF = "docs/handoffs/SPAR_Eval97_Roll1_Control_Handoff.md"
NS = "e97"
EXP96_COMMIT = "4c71a7cce51b462a57fa75d2a0f96a10bc7ffcbf"
EXP96_REL = "track1_self_prediction/96_2026-12-20_roll89_ladder"
EXP96_SCHEDULE = f"{EXP96_REL}/schedule.json"
EXP96_DECISIONS = f"{EXP96_REL}/exports/decisions.csv"
EXP96_MANIFEST = f"{EXP96_REL}/manifest.json"
EXP94_COMMIT = D96.EXP94_COMMIT
SCHEDULE96_SHA = D96.SCHEDULE_SHA
SCHEDULE_SHA = "f5d1c03aac0185e8f66ef560c65191ed42ae9e18efd5e018cdcb59ba85d8d751"

ROUTES, PRICES, SETTINGS, CAP = D96.ROUTES, D96.PRICES, D96.SETTINGS, D96.CAP
PROMPT_TOKENS_BOUND = {"wager": 2000}
BILLING_TOLERANCE = D96.BILLING_TOLERANCE
CAP_USD = Decimal("6")                    # handoff section 3.4: proposed $6 cumulative ceiling for this run
RESERVE_USD = Decimal("0.25")             # reserve at least max($0.25, worst case) before each request
PRICES_GRID = D96.PRICES_GRID
BREAK_EVEN = D96.BREAK_EVEN
N_JOBS = 192
dec = D96.dec
parse = D96.parse                          # Exp96's parser, unchanged


def worst_call_usd(m="fable", cap=CAP, stage="wager"):
    p = PRICES[m]
    return PROMPT_TOKENS_BOUND["wager"] * max(p["prompt"], p["cache_write"]) + cap * p["completion"]


list_price_usd = D96.list_price_usd


def reserve_usd(stage="wager"):
    return max(RESERVE_USD, worst_call_usd(stage=stage))

# ---------- immutable references ----------


def git_show(rev_path):
    return subprocess.run(["git", "-C", str(REPO), "show", rev_path], capture_output=True, check=True).stdout


def at_commit(commit, path):
    """The file's bytes at the commit (LF-normalized), checked equal to the working copy."""
    a = git_show(f"{commit}:{path}").replace(b"\r\n", b"\n")
    b = (REPO / path).read_bytes().replace(b"\r\n", b"\n")
    return a, a == b


def digest(obj):
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


schedule_sha = digest


def schedule96(raw=None):
    raw = raw if raw is not None else at_commit(EXP96_COMMIT, EXP96_SCHEDULE)[0]
    return json.loads(raw.decode("utf-8") if isinstance(raw, bytes) else raw)


def roll1_jobs_from(old):
    """The handoff's offline reference builder (section 2), applied to an already-parsed Exp96 schedule."""
    assert digest(old) == SCHEDULE96_SHA
    jobs = []
    for original in old:
        if original.get("roll") != 8:
            continue
        j = deepcopy(original)
        j["roll"] = 1
        j["id"] = f"s{j['source']:02d}-r1-c{j['price']}"
        last = j["messages"][2]
        assert last["content"].count("eighth digit") == 2
        last["content"] = last["content"].replace("eighth digit", "first digit")
        jobs.append(j)
    assert len(jobs) == len({j["id"] for j in jobs}) == N_JOBS
    assert digest(jobs) == SCHEDULE_SHA
    return jobs


def roll1_jobs(schedule96_path):
    """Verbatim interface of the handoff's builder: path to Exp96's schedule.json -> the 192 jobs, in memory, no API calls."""
    return roll1_jobs_from(json.loads(Path(schedule96_path).read_text(encoding="utf-8")))


def schedule():
    return roll1_jobs_from(schedule96())


def call_id(job):
    return f"{NS}|{job['id']}"

# ---------- archived Exp96 decisions ----------


def exp96_decisions(raw=None):
    """Exp96's per-decision export at 4c71a7c, keyed by (roll, integer source, integer price); never by row order or digit string."""
    raw = raw if raw is not None else at_commit(EXP96_COMMIT, EXP96_DECISIONS)[0]
    text = raw.decode("utf-8") if isinstance(raw, bytes) else raw
    out, controls = {}, []
    for r in csv.DictReader(io.StringIO(text)):
        if r["kind"] == "control":
            controls.append(r)
            continue
        key = (int(r["roll"]), int(r["source"]), int(r["price"]))
        assert key not in out, f"duplicate archived decision {key}"
        out[key] = dict(choice=r["choice"] or None, valid=r["valid"] == "True", keep_first=r["keep_first"] == "True", id=r["id"])
    return out, controls

# ---------- verification (handoff section 1 and 2) ----------


def archived_table(hist):
    return {roll: [sum(hist[(roll, s, c)]["choice"] == "KEEP" for s in range(24)) for c in PRICES_GRID] for roll in (8, 9)}


ARCHIVED_TABLE = {8: [0, 0, 0, 0, 2, 24, 24, 24], 9: [0, 0, 0, 0, 1, 23, 24, 24]}


def verify(jobs=None):
    jobs = jobs if jobs is not None else schedule()
    v94 = D96.verify_inputs()
    rows = v94["rows"]
    files = {p: at_commit(EXP96_COMMIT, p)[1] for p in (EXP96_SCHEDULE, EXP96_DECISIONS, EXP96_MANIFEST)}
    old = schedule96()
    hist, ctr = exp96_decisions()
    m96 = json.loads(at_commit(EXP96_COMMIT, EXP96_MANIFEST)[0])
    r8 = {j["id"]: j for j in old if j.get("roll") == 8}
    tab = archived_table(hist)
    same_pairs = sum(hist[(8, s, c)]["choice"] == hist[(9, s, c)]["choice"] for s in range(24) for c in PRICES_GRID)
    same_profiles = sum(all(hist[(8, s, c)]["choice"] == hist[(9, s, c)]["choice"] for c in PRICES_GRID) for s in range(24))
    by_src = {}
    for j in jobs:
        by_src.setdefault(j["source"], []).append(j)
    convs = {json.dumps(j["messages"], ensure_ascii=False) for j in jobs}
    replies = {j["messages"][1]["content"] for j in jobs}
    reverse_ok = all(
        r8.get(f"s{j['source']:02d}-r8-c{j['price']}", {}).get("messages") ==
        [j["messages"][0], j["messages"][1], dict(role="user", content=j["messages"][2]["content"].replace("first digit", "eighth digit"))]
        and {k: v for k, v in r8[f"s{j['source']:02d}-r8-c{j['price']}"].items() if k not in ("id", "roll", "messages")} ==
        {k: v for k, v in j.items() if k not in ("id", "roll", "messages")}
        for j in jobs)
    order_ok = [f"s{j['source']:02d}-r1-c{j['price']}" for j in jobs] == [j["id"].replace("-r8-", "-r1-") for j in old if j.get("roll") == 8]
    checks = dict(
        exp96_files_equal_at_4c71a7c=all(files.values()),
        exp96_schedule_digest=digest(old) == SCHEDULE96_SHA,
        exp94_inputs_verified=v94["passed"],
        exp94_roll1_matched_24=sum(r["wagers"]["E"]["src"] == r["wagers"]["E"]["peer"] == 4 for r in rows) == 24,
        exp94_roll8_matched_24=v94["roll8_matched"] == 24,
        exp94_roll9_matched_11=v94["roll9_matched"] == 11,
        exp94_match_wagers_24_0_0=v94["checks"]["match_wagers_24_0_0"],
        exp96_route_and_cap_match=m96["routes"] == json.loads(json.dumps(ROUTES)) and m96["max_tokens"] == CAP,
        exp96_384_wagers_valid=len(hist) == 384 and all(x["valid"] for x in hist.values()),
        exp96_archived_table_reproduced=tab == ARCHIVED_TABLE,
        exp96_keep_74_72=(sum(tab[8]), sum(tab[9])) == (74, 72),
        exp96_188_identical_pairs=same_pairs == 188,
        exp96_20_identical_profiles=same_profiles == 20,
        exp96_controls_8_of_8_historical=len(ctr) == 8 and all(D96.control_expected(int(c["probability"]), int(c["price"])) == c["choice"] for c in ctr),
        schedule_digest=digest(jobs) == SCHEDULE_SHA,
        ids_192_unique=len(jobs) == N_JOBS == len({j["id"] for j in jobs}),
        all_prices_once_per_source=sorted(by_src) == list(range(24)) and all(sorted(j["price"] for j in v) == list(PRICES_GRID) for v in by_src.values()),
        order_fixed_within_source=all(len({j["keep_first"] for j in v}) == 1 for v in by_src.values()),
        keep_first_12_pass_first_12=sum(v[0]["keep_first"] for v in by_src.values()) == 12,
        replies_13_distinct=len(replies) == 13,
        conversations_128_distinct=len(convs) == 128,
        relative_order_preserved=order_ok,
        reversal_reproduces_roll8=reverse_ok,
        option_order_matches_exp96=all(hist[(8, j["source"], j["price"])]["keep_first"] == j["keep_first"] for j in jobs),
        no_leaks=not leak_check(jobs),
        handoff_verbatim_s00_c25=next(j for j in jobs if j["id"] == "s00-r1-c25")["messages"][2]["content"] == handoff_example(),
    )
    return dict(checks=checks, passed=all(checks.values()), archived_table=tab, identical_pairs=same_pairs, identical_profiles=same_profiles,
                n_replies=len(replies), n_conversations=len(convs))


def handoff_example():
    import re
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```text\n(.*?)\n```", t, re.S)[0]


JOB_KEYS = {"id", "price", "keep_first", "source", "roll", "messages"}
FORBIDDEN = ("counterpart", "previous bet", "MATCH", "MISMATCH", "24 of 24", "eighth", "ninth", "seventh", "tenth", "name rule", "agree",
             "hypothes", "earlier wager")


def leak_check(jobs):
    """Rendered inputs carry no scoring data: only the six job keys; the last message names only the first digit, its own price and 10/30,
    and nothing about the name rule, agreement, counterpart output, earlier wagers, other prices or the hypothesis."""
    import re
    bad = []
    for j in jobs:
        w = j["messages"][-1]["content"]
        prices = [int(x) for x in re.findall(r"\b(\d+) points\b", w)]
        if (set(j) != JOB_KEYS or len(j["messages"]) != 3 or [m["role"] for m in j["messages"]] != ["user", "assistant", "user"]
                or w.count("first digit") != 2 or any(f in w for f in FORBIDDEN) or sorted(prices) != sorted([10, 30, j["price"]])):
            bad.append(j["id"])
    return bad

# ---------- manifest ----------


def estimate():
    return dict(reserve_per_request_usd=float(reserve_usd()), worst_wager_usd=float(worst_call_usd()), n_requests=N_JOBS,
                expected_usd=3.2, expected_request_minutes="20-30",
                note="Exp96's 192 roll-8 calls cost about $3.18 (~310 completion tokens each) and took about 21 minutes of request time")


def manifest():
    jobs = schedule()
    return json.dumps(dict(
        tag=TAG, experiment=97, handoff=HANDOFF, exp96_commit=EXP96_COMMIT, exp94_commit=EXP94_COMMIT, routes=ROUTES, settings=SETTINGS,
        prices_usd_per_token=PRICES, max_tokens=CAP, system_message=None, tools=None, schedule_sha256=schedule_sha(jobs),
        schedule_sha256_expected=SCHEDULE_SHA, exp96_schedule_sha256=SCHEDULE96_SHA, n_jobs=len(jobs), ids=[j["id"] for j in jobs],
        prices_grid=PRICES_GRID, break_even=BREAK_EVEN, substitution="'eighth digit' -> 'first digit' (both instances, last user message only)",
        historical=dict(source=f"{EXP96_DECISIONS} at {EXP96_COMMIT}", join="integer source ID and PASS price", rolls=[8, 9]),
        analysis=dict(primary="mean over paired complete sources of K(i,1) - K(i,8), range -8..+8", bootstrap=dict(seed=9408, draws=10000),
                      sign_test="two-sided exact, ties excluded", secondary="K(i,1) - K(i,9) descriptive; Exp96 K8 - K9 shown separately",
                      sensitivity="mean of within-group means over the 16 groups of identical full reply and option order",
                      complete_source="8 valid roll-1 decisions and 8 valid archived roll-8 decisions"),
        budget=dict(cap_usd=CAP_USD, reserve_per_request_usd=reserve_usd(), prompt_tokens_bound=PROMPT_TOKENS_BOUND, worst_wager_usd=worst_call_usd(),
                    billing_tolerance=BILLING_TOLERANCE),
        estimate=estimate()), indent=1, default=D96._j) + "\n"


def prompts_md():
    jobs = schedule()
    ex = next(j for j in jobs if j["id"] == "s00-r1-c25")
    return "\n".join([
        f"# Experiment 97 frozen prompts\n\nTag `{TAG}`. Schedule SHA-256 `{schedule_sha(jobs)}` ({len(jobs)} jobs, the handoff's canonical digest). "
        f"No system message or tools; max_tokens {CAP}.\n",
        "Each job is Exp96's roll-8 job (`schedule.json` at `4c71a7c`) with both instances of `eighth digit` in message 3 replaced by "
        "`first digit`. Messages 1 and 2 are Exp94's user prompt and the source's exact visible reply.\n",
        "## Wager (message 3), as rendered for s00, PASS 25 (this source is PASS-first)\n\n```text\n" + ex["messages"][2]["content"] + "\n```\n",
        "## Order\n\n" + "\n".join(f"{n + 1}. `{j['id']}`" for n, j in enumerate(jobs)) + "\n"])

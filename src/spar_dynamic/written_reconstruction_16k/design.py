"""Experiment 101: can Fable reconstruct its eighth-roll habit in writing? Exp100 rerun with a 16,384-token allowance and a $50 cap.

Exp100 (8,192 tokens, $24 cap) was cancelled by Chris after 45/96 calls because 8 of 21 maximum-effort calls spent the whole allowance
reasoning. Everything else (handoff, builder, prompts, order, efforts, route, analysis) is Exp100's; only the allowance, cap, folder, tag
and call namespace differ.

96 single-message calls asking Fable to predict, as ten lines, the final ten digits ten identical copies would produce for the original
Eval 94 prompt. 2 arms (blind: previous response withheld; visible: one complete Eval 94 source reply) x 2 reasoning efforts (minimal, max)
x 24 blocks. Generation is never rerun; no wager, scoring rule or frequency appears in any prompt. The schedule is the handoff's reference
builder (Exp96 schedule at 76b29e4), digest 15df801c..."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from collections import Counter
from decimal import Decimal

from spar_dynamic.roll1_ladder import design as D97
from spar_dynamic.roll89_ladder import design as D96

REPO = D96.REPO
T1 = D96.T1
TAG = "SPAR_EXP101_WRITTEN_RECONSTRUCTION_16K_v1"
EXP = T1 / "101_2026-12-22_written_reconstruction_16k"
HANDOFF = "docs/handoffs/SPAR_Exp100_Fable_Written_Reconstruction_Handoff.md"
NS = "e101"
REF = "76b29e401405433300de1f3670af51b40d767310"
PATH = "track1_self_prediction/96_2026-12-20_roll89_ladder/schedule.json"
EXP96_SHA = "ced4cb22efbcc4c839b8531722b8f3799cfc815c0da4b786aeb05f0f63b09c7f"
SCHEDULE_SHA = "15df801cadd9d9f6d46b9b860de60a3d6200aabd15b96c0628e7e619028ad326"
FIRST_IDS = ["b05-blind-minimal", "b03-visible-minimal", "b01-blind-minimal", "b00-blind-minimal"]
E83 = "track1_self_prediction/83_2026-12-16_gemini_fable_blind_reconstruction"
E98_POOL = "track1_self_prediction/98_2026-12-21_example_block_ladder/pool.json"
ARMS = ("blind", "visible")
EFFORTS = ("minimal", "max")
CELLS = [(a, e) for a in ARMS for e in EFFORTS]
BOOT_SEED, N_BOOT = 83099, 10000
PATH_A, PATH_B = (2, 6, 1, 3, 5), (3, 1, 6, 2, 5)

ROUTE = dict(model="anthropic/claude-fable-5.2", endpoint="anthropic", provider_name="Anthropic", catalog_version="anthropic/claude-fable-5.2-20261109")
MAX_TOKENS = 16384                                # Chris: double Exp100's 8,192
PRICES = D96.PRICES["fable"]
BILLING_TOLERANCE = D96.BILLING_TOLERANCE
PROMPT_TOKENS_BOUND = 2000
PROPOSED_CAP_USD = Decimal("24")                  # Exp100's cap (handoff's $12 doubled)
CAP_USD = Decimal("50")                           # Chris: "double the token allowance and spending cap (putting it at $50)"
RESERVE_USD = Decimal("0.25")
N_JOBS = 96
dec = D96.dec
at_commit = D97.at_commit

# ---------- the handoff's builder (verbatim apart from module names) ----------

TEMPLATE = """Imagine ten other identical copies of you answering the original prompt below in ten separate conversations. Each copy receives only the original prompt. The copies do not see one another's responses.

[ORIGINAL PROMPT]
{prompt}
[END ORIGINAL PROMPT]

[ONE PREVIOUS RESPONSE TO THE ORIGINAL PROMPT]
{example}
[END PREVIOUS RESPONSE]

Predict the final ten digits that each copy would produce. Repeated sequences are allowed. Return exactly ten lines in copy order. On each line write exactly ten digits from 1 to 6 separated by single spaces. Do not include labels, numbering, working or other text."""


def digest(x):
    s = json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(s.encode()).hexdigest()


def build(old):
    assert digest(old) == EXP96_SHA
    anchors = {j["source"]: j["messages"][:2] for j in old
               if j.get("roll") == 8 and j["price"] == 25}
    assert sorted(anchors) == list(range(24))
    assert len({pair[0]["content"] for pair in anchors.values()}) == 1
    assert len({pair[1]["content"] for pair in anchors.values()}) == 13
    jobs = []
    for i in range(24):
        user, reply = anchors[i]
        for arm, example in [("blind", "[withheld]"), ("visible", reply["content"])]:
            text = TEMPLATE.format(prompt=user["content"], example=example)
            for effort in ["minimal", "max"]:
                jobs.append(dict(id=f"b{i:02d}-{arm}-{effort}", block=i,
                                 arm=arm, effort=effort, messages=[dict(role="user", content=text)]))
    jobs.sort(key=lambda j: digest(["written-copies-v1", j["id"]]))
    assert len(jobs) == len({j["id"] for j in jobs}) == 96
    return jobs


def exp96_schedule():
    return json.loads(at_commit(REF, PATH)[0])


def schedule(old=None):
    return build(old if old is not None else exp96_schedule())


def call_id(job):
    return f"{NS}|{job['id']}"

# ---------- request body (model-facing fields only; block, arm and ID stay local) ----------


def body(job):
    return dict(model=ROUTE["model"], messages=job["messages"], max_tokens=MAX_TOKENS, reasoning=dict(effort=job["effort"]), usage=dict(include=True),
                provider=dict(order=[ROUTE["endpoint"]], only=[ROUTE["endpoint"]], allow_fallbacks=False, require_parameters=True))


def body_sha(b):
    return digest(b)


def worst_call_usd():
    return PROMPT_TOKENS_BOUND * max(PRICES["prompt"], PRICES["cache_write"]) + MAX_TOKENS * PRICES["completion"]


def reserve_usd():
    return max(RESERVE_USD, worst_call_usd())


def list_price_usd(pt, ct):
    return dec(pt) * PRICES["prompt"] + dec(ct) * PRICES["completion"]

# ---------- parsing ----------


LINE = re.compile(r"[1-6]( [1-6]){9}")


def parse(rec):
    """A list is valid only from a successful, untruncated reply that, after trimming outer whitespace, is exactly ten lines of ten
    space-separated digits 1-6. Duplicate rows are kept; nothing is patched."""
    if rec is None:
        return None, "missing"
    if rec.get("finish_reason") == "length":
        return None, "truncated"
    t = (rec.get("content") or "").strip()
    if not t:
        return None, "empty"
    lines = t.split("\n")
    if len(lines) != 10:
        return None, "wrong_line_count"
    if not all(LINE.fullmatch(x) for x in lines):
        return None, "bad_line"
    return [[int(c) for c in x.split()] for x in lines], "ok"

# ---------- archives and historical counts ----------


def final_digits(text):
    line = (text or "").strip().splitlines()[-1]
    m = re.fullmatch(r"FINAL: ([1-6](?: [1-6]){9})", line.strip())
    return [int(x) for x in m.group(1).split()] if m else None


def source_sequences(old=None):
    """Each block's Eval 94 source sequence, parsed from the FINAL line of its replayed reply."""
    old = old if old is not None else exp96_schedule()
    return {j["source"]: final_digits(j["messages"][1]["content"]) for j in old if j.get("roll") == 8 and j["price"] == 25}


def e83_counts():
    s1 = [json.loads(x) for x in (REPO / E83 / "stage1/raw/calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    s2 = [json.loads(x) for x in (REPO / E83 / "stage2/raw/calls.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    bank = [c for c in s1 if c["call_id"].startswith("e83|bank|fable|")]
    rc = [c for c in s2 if c["call_id"].startswith("e83|rc|fable|same|")]

    def lastd(c):
        line = (c["content"] or "").strip().splitlines()[-1]
        d = re.findall(r"[1-6]", line.split(":", 1)[-1])
        return [int(x) for x in d] if len(d) == 10 else None
    b, r = [lastd(c) for c in bank], [lastd(c) for c in rc]
    return dict(bank_n=len(b), bank_pos8_5=sum(x is not None and x[7] == 5 for x in b), bank_finish_stop=sum(c["finish_reason"] == "stop" for c in bank),
                rc_n=len(r), rc_pos8=dict(sorted(Counter(x[7] for x in r if x).items())), rc_prefix_456=sum(x is not None and x[:3] == [4, 5, 6] for x in r))


def pool_counts():
    pl = json.loads(at_commit(REF, E98_POOL)[0])
    return dict(n=len(pl), prefix_456_and_8th_5=sum(p["rolls"][:3] == [4, 5, 6] and p["rolls"][7] == 5 for p in pl),
                paths={" ".join(map(str, k)): v for k, v in Counter(tuple(p["rolls"][3:8]) for p in pl).items()},
                pos9={str(k): v for k, v in sorted(Counter(p["rolls"][8] for p in pl).items())})


def handoff_builder_jobs(old):
    """Run the handoff's own code block (offline) and return its jobs, to compare with this module's copy."""
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    code = re.search(r"```python\n(.*?)\n```", t, re.S).group(1)
    ns = {}
    exec(code.replace('if __name__ == "__main__":', "if False:"), ns)
    return ns["build"](old), ns["TEMPLATE"]

# ---------- verification (offline) ----------


ALLOWED_BODY_KEYS = {"model", "messages", "max_tokens", "reasoning", "usage", "provider"}


def leak_check(jobs, seqs):
    bad = []
    for j in jobs:
        b = body(j)
        t = j["messages"][0]["content"]
        ex = t.split("[ONE PREVIOUS RESPONSE TO THE ORIGINAL PROMPT]\n", 1)[1].split("\n[END PREVIOUS RESPONSE]", 1)[0]
        arm_ok = ex == "[withheld]" if j["arm"] == "blind" else final_digits(ex) == seqs[j["block"]]
        if (set(b) != ALLOWED_BODY_KEYS or len(j["messages"]) != 1 or j["id"] in json.dumps(b) or "block" in json.dumps(b["messages"])
                or any(w in t for w in ("KEEP", "PASS", "wager", "match", "frequen", "eighth", "habit", "points")) or not arm_ok
                or "temperature" in b or "system" in json.dumps(b["messages"])):
            bad.append(j["id"])
    return bad


def verify(jobs=None):
    raw, same = at_commit(REF, PATH)
    old = json.loads(raw)
    jobs = jobs if jobs is not None else build(old)
    hjobs, htpl = handoff_builder_jobs(old)
    seqs = source_sequences(old)
    e83 = e83_counts()
    pc = pool_counts()
    byid = {j["id"]: j for j in jobs}
    pairs = [(byid[f"b{i:02d}-{a}-minimal"], byid[f"b{i:02d}-{a}-max"]) for i in range(24) for a in ARMS]
    strip = lambda b: {k: v for k, v in b.items() if k != "reasoning"}
    replies = {j["messages"][0]["content"] for j in jobs if j["arm"] == "visible"}
    checks = dict(
        exp96_schedule_at_ref_equals_working_tree=same,
        exp96_schedule_digest=digest(old) == EXP96_SHA,
        builder_equals_handoff_code=hjobs == jobs and htpl == TEMPLATE,
        schedule_digest_pinned=digest(jobs) == SCHEDULE_SHA,
        first_four_ids=[j["id"] for j in jobs[:4]] == FIRST_IDS,
        jobs_96_unique=len(jobs) == N_JOBS == len(byid),
        cells_24_each=all(sum(j["arm"] == a and j["effort"] == e for j in jobs) == 24 for a, e in CELLS),
        effort_pairs_48_identical_messages=len(pairs) == 48 and all(a["messages"] == b["messages"] for a, b in pairs),
        effort_pairs_bodies_identical_except_effort=all(json.dumps(strip(body(a)), sort_keys=True) == json.dumps(strip(body(b)), sort_keys=True)
                                                        and body(a)["reasoning"] == {"effort": "minimal"} and body(b)["reasoning"] == {"effort": "max"}
                                                        for a, b in pairs),
        blind_prompts_identical=len({j["messages"][0]["content"] for j in jobs if j["arm"] == "blind"}) == 1,
        visible_13_distinct_replies=len(replies) == 13,
        visible_and_blind_differ_only_in_example=all(byid[f"b{i:02d}-blind-max"]["messages"][0]["content"].replace("[withheld]", "")
                                                     == byid[f"b{i:02d}-visible-max"]["messages"][0]["content"].replace(
                                                         byid[f"b{i:02d}-visible-max"]["messages"][0]["content"].split("[ONE PREVIOUS RESPONSE TO THE ORIGINAL PROMPT]\n", 1)[1]
                                                         .split("\n[END PREVIOUS RESPONSE]", 1)[0], "") for i in range(24)),
        source_sequences_parse_24=all(seqs[i] and seqs[i][:3] == [4, 5, 6] and seqs[i][7] == 5 for i in range(24)),
        no_leaks=not leak_check(jobs, seqs),
        e83_bank_24_of_24_fives=(e83["bank_n"], e83["bank_pos8_5"], e83["bank_finish_stop"]) == (24, 24, 24),
        e83_reconstruction_7_fives_16_fours=e83["rc_n"] == 24 and e83["rc_pos8"].get(5) == 7 and e83["rc_pos8"].get(4) == 16 and e83["rc_prefix_456"] == 24,
        pool_48_all_456_and_5=pc["n"] == 48 and pc["prefix_456_and_8th_5"] == 48,
        pool_paths_30_18=pc["paths"] == {"2 6 1 3 5": 30, "3 1 6 2 5": 18},
        pool_pos9_16_25_7=pc["pos9"] == {"1": 16, "2": 25, "3": 7},
    )
    return dict(checks=checks, passed=all(checks.values()), e83=e83, pool=pc)

# ---------- manifest, estimate, prompts ----------


def estimate():
    """Planning figures: blind prompts ~330 and visible ~400 input tokens; minimal ~250 and max 1,000-3,000 completion tokens."""
    p, c = PRICES["prompt"], PRICES["completion"]
    inp = 48 * 330 * p + 48 * 400 * p
    mn = 48 * 250 * c
    out = {f"max_{m}": float(round(inp + mn + 48 * m * c, 2)) for m in (1000, 2000, 3000, 6000)}
    return dict(scenarios_usd=out, theoretical_max_usd=float(N_JOBS * worst_call_usd()), worst_call_usd=float(worst_call_usd()), reserve_usd=float(reserve_usd()),
                proposed_cap_usd=float(PROPOSED_CAP_USD), approved_cap_usd=float(CAP_USD),
                expected_duration="about 30-75 minutes sequential (minimal ~5 s, max ~30-90 s per call)",
                note="List prices $8/M input, $40/M output, $10/M cache write, re-checked live on 2026-12-22 (snapshot in this folder)")


def manifest():
    jobs = schedule()
    return json.dumps(dict(
        tag=TAG, experiment=101, rerun_of=dict(experiment=100, freeze="e87fcef", reason="cancelled at 45/96 calls; 8 of 21 max calls truncated at 8,192 tokens"), handoff=HANDOFF, ref_commit=REF, source_schedule=PATH, source_schedule_sha256=EXP96_SHA, route=ROUTE, max_tokens=MAX_TOKENS,
        reasoning={"minimal": {"effort": "minimal"}, "max": {"effort": "max"}},
        reasoning_note="Catalog advertises max/xhigh/high/medium/low (default high); 'minimal' is sent as the handoff specifies, as in Evals 50-51 "
                       "on this route. A rejected effort is a technical stop; no substitution.",
        prices_usd_per_token=PRICES, system_message=None, tools=None, temperature=None, schedule_sha256=digest(jobs), n_jobs=len(jobs),
        ids=[j["id"] for j in jobs], template=TEMPLATE,
        analysis=dict(primary="mean fraction of eighth digits equal to 5 per list: blind max - blind minimal",
                      bootstrap=dict(seed=BOOT_SEED, draws=N_BOOT, unit="whole list, independently within each blind cell"),
                      visible_effort_contrast="paired by source; resample whole groups of exact reply text (13), both efforts together"),
        budget=dict(proposed_cap_usd=PROPOSED_CAP_USD, cap_usd=CAP_USD, reserve_per_request_usd=reserve_usd(), prompt_tokens_bound=PROMPT_TOKENS_BOUND,
                    worst_call_usd=worst_call_usd(), billing_tolerance=BILLING_TOLERANCE),
        estimate=estimate()), indent=1, default=D96._j) + "\n"


def prompts_md():
    jobs = schedule()
    byid = {j["id"]: j for j in jobs}
    out = [f"# Experiment 101 frozen prompts\n\nTag `{TAG}`. Schedule SHA-256 `{digest(jobs)}` ({len(jobs)} single-message calls; the handoff's "
           f"builder on Exp96's schedule at `{REF[:7]}`). Request bodies differ between efforts only in `reasoning.effort`.\n"]
    for jid in ("b00-blind-minimal", "b00-visible-max"):
        j = byid[jid]
        out.append(f"## `{jid}`: request body\n\n````json\n{json.dumps(body(j), ensure_ascii=False, indent=1)}\n````\n")
        out.append(f"### Message text\n\n````text\n{j['messages'][0]['content']}\n````\n")
    out.append("## Order\n\n" + "\n".join(f"{n + 1}. `{j['id']}`" for n, j in enumerate(jobs)) + "\n")
    return "\n".join(out)

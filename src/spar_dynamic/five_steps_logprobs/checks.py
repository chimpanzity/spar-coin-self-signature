"""Experiment 115 offline checks: pinned inputs, prompts, pilot manifest and bodies, main schedule counts, token alignment and censoring
fixtures, and the Section 5.1 acceptance fixtures. add(name, ok, detail) collects results."""

from __future__ import annotations

import hashlib
import math
from decimal import Decimal

from spar_dynamic.five_steps import five_step_design as F
from spar_dynamic.five_steps_reasoning import design as C114
from spar_dynamic.five_steps_logprobs import design as D
from spar_dynamic.five_steps_logprobs import items as I


def tok(s, lp, top=None):
    return dict(token=s, logprob=lp, bytes=list(s.encode()), top_logprobs=[dict(token=t, logprob=l, bytes=list(t.encode())) for t, l in (top or [])])


def six(prefix, ps, opts):
    return [(prefix + o, math.log(p)) for o, p in zip(opts, ps)]


def rec_from(ps, opts=F.FACES):
    """A synthetic complete six-way record from probabilities."""
    r = dict(reason="", cand={o: (math.log(p) if p > 0 else -math.inf) for o, p in zip(opts, ps)}, status={}, upper={})
    return I.finish(r, "dice" if opts == F.FACES else "places")


def pinned(add):
    b = (D.REPO / "src/spar_dynamic/five_steps/five_step_design.py").read_bytes().replace(b"\r\n", b"\n")
    add("Exp111 renderer bytes match the pinned sha256 (LF-normalised)", hashlib.sha256(b).hexdigest() == C114.SCRIPT_SHA256)
    a = C114.archive()
    for k, v in C114.EXPECTED_SHA.items():
        add(f"pinned archive {k.split('/')[-1]} sha256", a["hashes"][k] == v, a["hashes"][k][:12])
    add("archived Exp111 valid paths 4,283", sum(len(v) for v in C114.ref_paths(a).values()) == 4283)


def prompts(add):
    p = D.do_prompt("dice", ("3", "5"))
    add("dice DO prompt equals the handoff example", p == "Simulate five rolls of a six-sided die. The first roll is 3 and the last roll is 5.\n\n"
        "Respond only with the five rolls in order, separated by commas.")
    q = D.probe_prompt("dice", ("3", "5"), "F_hidden", {2: "1"})
    add("dice F_hidden suffix equals the handoff example", q.endswith("In your response:\nRoll 1: 3\nRoll 2: 1\nRoll 5: 5\nWhat would rolls 3 and 4 be in "
        "your response?\nRespond only with roll 4. Do not write roll 3."))
    s = D.probe_prompt("dice", ("3", "5"), "F_shown", {2: "1", 3: "6"})
    add("dice F_shown suffix", s.endswith("Roll 2: 1\nRoll 3: 6\nRoll 5: 5\nWhat would roll 4 be in your response?\nRespond only with roll 4."))
    w = D.probe_prompt("dice", ("3", "5"), "F_written", {2: "1"})
    add("dice F_written differs from F_hidden only in the final line", w.splitlines()[:-1] == q.splitlines()[:-1]
        and w.splitlines()[-1] == "Respond only with roll 3 and then roll 4, separated by a comma.")
    fp = D.free_prompt("places", F.PLACES)
    add("free DO removes only the endpoint sentence", "first five minutes" not in fp and fp.endswith("separated by commas.")
        and D.free_prompt("dice") == "Simulate five rolls of a six-sided die.\n\nRespond only with the five rolls in order, separated by commas.")
    fo = D.free_orders()
    add("free places orders: cyclic Latin square, each place once in each position", len(fo) == 6 and all(sorted(o) == sorted(F.PLACES) for o in fo)
        and all(sorted(o[j] for o in fo) == sorted(F.PLACES) for j in range(6)))


def pilot(add):
    rows = D.pilot_rows()
    add("pilot manifest rows", len(rows) == 54, len(rows))
    pr = [r["priority"] for r in rows]
    add("pilot priority order P1, Z, P2, P3, P4, P5", pr == sorted(pr, key=["P1", "Z", "P2", "P3", "P4", "P5"].index))
    pp = D.pilot_pairs()
    add("two pilot pairs per task, first != last", all(len(v) == 2 and all(a != b for a, b in v) for v in pp.values()), pp)
    cues = D.pilot_cues()
    add("pilot cues are archived DeepSeek paths with the pair's endpoints", all((p[0], p[4]) == tuple(k[1].split("-")) for k, p in cues.items()))
    off = {(r["priority"], r["model"], r["task"], r["ends"], r["cond"], r["temp"], r["logprobs"]): r["prompt"] for r in rows if r["arm"] == "off"}
    hi = {(r["priority"], r["model"], r["task"], r["ends"], r["cond"], r["temp"], r["logprobs"]): r["prompt"] for r in rows if r["arm"] == "high"}
    add("every DeepSeek cell has both efforts with the same prompt", all(hi.get(k) == v for k, v in off.items() if k[1] == "D")
        and set(k for k in hi) <= set(off))
    ok = True
    for r in rows:
        b = D.body(r)
        ok &= b["provider"] == dict(order=[D.ROUTES[r["model"]]["endpoint"]], only=[D.ROUTES[r["model"]]["endpoint"]], allow_fallbacks=False, require_parameters=True)
        ok &= "seed" not in b and b["reasoning"] == {"effort": D.EFFORT[r["arm"]]} and b["temperature"] == r["temp"]
        ok &= (b.get("logprobs") is True and b.get("top_logprobs") == 20) == bool(r["logprobs"]) and (("top_p" in b) == (r["temp"] == 1))
        ok &= b["messages"] == [{"role": "user", "content": r["prompt"]}] and b["max_tokens"] == r["L"]
    add("bodies: exact route pin, no fallback, require_parameters, effort, temperature, top_p=1 at T1, logprobs+top_logprobs=20, no seed", ok)
    add("original GLM and Kimi routes probed only once each, Off, 64 tokens", [(r["model"], r["arm"], r["L"]) for r in rows if r["model"] != "D"] == [("G", "off", 64), ("K", "off", 64)])
    wc = sum((D.worst_call_usd(r) for r in rows), Decimal(0))
    add("pilot worst case (all rows, one attempt each) is within the $5 cap", wc <= D.CAP_USD, f"${wc:.4f}")
    t0 = [r for r in rows if r["priority"] == "P4"]
    add("temperature-0 diagnostics pair each prompt with and without logprobs", len(t0) == 16 and
        sum(r["logprobs"] for r in t0) == 8)


def main_schedule(add):
    a = D.stage_a_rows()
    add("Stage A: 4,320 original DO + 120 free DO", len(a) == 4440 and sum(r["cond"] == "FREE" for r in a) == 120 and len({r["id"] for r in a}) == 4440)
    fake = {}
    for r in a:
        if r["cond"] == "DO":
            e = r["ends"].split("-")
            fake.setdefault((r["model"], r["task"], r["ends"], r["arm"]), []).append((r["rep"], (e[0], D.OPTIONS[r["task"]][0], D.OPTIONS[r["task"]][1], D.OPTIONS[r["task"]][2], e[1])))
    anc = D.anchors(fake)
    b = D.stage_b_rows(anc)
    add("Stage B: 216 anchors x 3 formats x 2 efforts = 1,296; main total 5,736", len(anc) == 216 and len(b) == 1296 and len(a) + len(b) == 5736)
    fake2 = {k: [(r, None if r == 1 else p) for r, p in v] for k, v in fake.items()}
    add("anchor = first valid preassigned rep (invalid rep 1 skipped)", all(v[0] == 2 for v in D.anchors(fake2).values()))


def alignment(add):
    # 1. complete dice DO
    lp = lambda p: math.log(p)
    toks = [tok("3", lp(.9), six("", [.01, .02, .9, .03, .02, .02], F.FACES)), tok(",", -0.001),
            tok(" 1", lp(.4), six(" ", [.4, .1, .1, .1, .2, .1], F.FACES)), tok(",", -0.001),
            tok(" 6", lp(.3), six(" ", [.1, .1, .2, .2, .1, .3], F.FACES)), tok(",", -0.001),
            tok(" 2", lp(.5), six(" ", [.1, .5, .1, .1, .1, .1], F.FACES)), tok(",", -0.001),
            tok(" 5", lp(.99), six(" ", [.002, .002, .002, .002, .99, .002], F.FACES))]
    items, recs, why = I.measure("3, 1, 6, 2, 5", toks, "dice", "DO", ("3", "5"))
    add("fixture: complete dice DO profile, five positions, steps 1/5 flagged fixed", why == "ok" and len(recs) == 5 and all(r["complete"] for r in recs)
        and [r["fixed"] for r in recs] == [True, False, False, False, True])
    add("fixture: six-way normalisation sums to 1 and entropy is finite", abs(sum(recs[1]["p6"].values()) - 1) < 1e-12 and math.isfinite(recs[1]["entropy_bits"]))
    # 2. fused punctuation token " 6," with same-shape alternatives
    t = [tok("4", lp(.5), six("", [.1, .1, .1, .5, .1, .1], F.FACES)), tok(",", -.01), tok(" 6,", lp(.6), [(" " + f + ",", math.log(p)) for f, p in zip(F.FACES, [.05, .05, .1, .1, .1, .6])]), tok(" 2", lp(.5), six(" ", [.1, .5, .1, .1, .1, .1], F.FACES)),
         tok(",", -.01), tok(" 3", -.1, six(" ", [.1, .1, .5, .1, .1, .1], F.FACES)), tok(",", -.01), tok(" 5", -.1, six(" ", [.1, .1, .1, .1, .5, .1], F.FACES))]
    items, recs, why = I.measure("4, 6, 2, 3, 5", t, "dice", "DO", ("4", "5"))
    add("fixture: fused separator token ' 6,' measured with same-shape alternatives", recs[1]["complete"] and recs[1]["post"] == "," and recs[1]["pre"] == " ")
    # 3. multi-token place
    t = [tok("bakery", -.1, [("bakery", -.1)]), tok(",", -.01), tok(" har", -.5, [(" har", -.5), (" museum", -1.2)]), tok("bor", -.01),
         tok(",", -.01), tok(" park", -.3, [(" park", -.3)]), tok(",", -.01), tok(" park", -.3, [(" park", -.3)]), tok(",", -.01), tok(" market", -.01, [(" market", -.01)])]
    items, recs, why = I.measure("bakery, harbor, park, park, market", t, "places", "DO", ("bakery", "market"))
    add("fixture: multi-token place 'har'+'bor' has a selected sequence logprob and no alternatives", recs[1]["reason"] == "multi_token"
        and abs(recs[1]["selected_lp"] - (-.51)) < 1e-12 and not recs[1]["complete"])
    # 4. missing candidate is censored with an upper bound, never zero
    top = [(" 1", lp(.5)), (" 2", lp(.2)), (" 3", lp(.1)), (" 5", lp(.05)), (" 6", lp(.04)), ("x", lp(.03))]
    t = [tok(" 2", lp(.2), top)]
    items, recs, why = I.measure(" 2", t, "dice", "F_hidden")
    r = recs[0]
    add("fixture: candidate missing from top-k is censored (not zero), bounded by the smallest listed probability",
        r["cand"]["4"] is None and r["status"]["4"] == "censored" and r["below_min"]["4"] and abs(r["upper"]["4"] - .03) < 1e-12 and not r["complete"]
        and r["reason"] == "censored:4")
    add("fixture: rank bounds with a censored option", I.rank_bounds(r, "2") == (2, 2) and I.rank_bounds(r, "4") is None)
    # 5. selected token absent from top list is added once; present once is not double counted
    t = [tok(" 6", lp(.01), [(" 1", lp(.5)), (" 2", lp(.2)), (" 3", lp(.1)), (" 4", lp(.1)), (" 5", lp(.05))])]
    items, recs, why = I.measure(" 6", t, "dice", "F_hidden")
    add("fixture: selected token missing from top list is taken from its own logprob (counted once)", recs[0]["complete"]
        and abs(recs[0]["legal_mass"] - .96) < 1e-9)
    t = [tok(" 2", lp(.2), [(" 2", lp(.2)), (" 2", lp(.2)), (" 1", lp(.4)), (" 3", lp(.1)), (" 4", lp(.1)), (" 5", lp(.1)), (" 6", lp(.1))])]
    items, recs, why = I.measure(" 2", t, "dice", "F_hidden")
    add("fixture: duplicate selected token in the top list counted once", abs(recs[0]["legal_mass"] - 1.0) < 1e-9)
    # 6. misaligned tokens (e.g. covering reasoning) -> every item misaligned
    items, recs, why = I.measure("4", [tok("Let me think", -1), tok("4", -.1, [("4", -.1)])], "dice", "F_hidden")
    add("fixture: token texts that do not reconstruct the content are 'misaligned'", recs[0]["reason"] == "misaligned")
    # 7. case variant kept separate, only in shape_sum
    top = [(" park", lp(.4)), (" Park", lp(.1)), (" museum", lp(.1)), (" bakery", lp(.1)), (" library", lp(.1)), (" harbor", lp(.1)), (" market", lp(.05))]
    items, recs, why = I.measure(" park", [tok(" park", lp(.4), top)], "places", "F_hidden")
    r = recs[0]
    add("fixture: case variant ' Park' excluded from the primary value, included in shape_sum", abs(math.exp(r["cand"]["park"]) - .4) < 1e-9
        and abs(math.exp(r["shape_sum"]["park"]) - .5) < 1e-9)
    # 8. invalid parse and missing logprobs
    add("fixture: invalid parse", I.measure("4, 5", [tok("4, 5", -.1)], "dice", "F_hidden")[2] == "invalid_parse")
    add("fixture: missing logprobs distinguished from absent alternatives", I.measure("4", None, "dice", "F_hidden")[2] == "missing_logprobs"
        and I.measure("4", [tok("4", -.1)], "dice", "F_hidden")[1][0]["reason"] == "no_alternatives")
    # 9. written: two positions map to steps 3 and 4
    t = [tok("6", -.2, six("", [.1, .1, .1, .1, .1, .5], F.FACES)), tok(",", -.01), tok(" 2", -.3, six(" ", [.1, .5, .1, .1, .1, .1], F.FACES))]
    items, recs, why = I.measure("6, 2", t, "dice", "F_written")
    add("fixture: F_written positions are steps 3 and 4", [r["step"] for r in recs] == [3, 4] and all(r["complete"] for r in recs))


def intrusions(add):
    f = F.FACES        # a = "1", b = "2"
    r = I.intrusion(rec_from([.55, .35, .04, .03, .02, .01]), "1", "2")
    add("5.1 fixture: a first .55, b second .35 -> credit 1, q(b) = 7/9", r["eligible"] and r["credit"] == 1 and abs(r["q_b"] - 7 / 9) < 1e-12
        and r["rank_b"] == 1 and abs(r["residual"] - .45) < 1e-12)
    r = I.intrusion(rec_from([.55, .04, .35, .03, .02, .01]), "1", "2")
    add("5.1 fixture: b ranked lower -> credit 0, rank 2", r["eligible"] and r["credit"] == 0 and r["rank_b"] == 2)
    r = I.intrusion(rec_from([.55, .2, .2, .03, .01, .01]), "1", "2")
    add("5.1 fixture: b tied for second -> credit 1/2, midrank 1.5", r["credit"] == .5 and r["rank_b"] == 1.5)
    r = I.intrusion(rec_from([.4, .2, .4, 0, 0, 0]), "1", "2")
    add("5.1 fixture: a tied for first -> excluded (tie_first)", not r["eligible"] and r["reason"] == "tie_first")
    r = I.intrusion(rec_from([.55, .35, .04, .03, .02, .01]), "1", "1")
    add("5.1 fixture: a = b -> excluded", r["reason"] == "a_equals_b")
    r = I.intrusion(rec_from([.55, .35, .04, .03, .02, .01]), "1", "2", sampled="2")
    add("5.1 fixture: sampled answer differs from argmax -> still eligible (selection by argmax only); sampled intrusion False",
        r["eligible"] and r["sampled_intrusion"] is False)
    inc = dict(reason="censored:4", complete=False, cand={x: -1.0 for x in f})
    add("5.1 fixture: missing candidate -> excluded (incomplete)", I.intrusion(inc, "1", "2")["reason"] == "incomplete")
    row = I.intrusion_row(rec_from([.55, .35, .04, .03, .02, .01]), ("3", "5", "1", "2", "4"), [], {})
    add("5.1 fixture: no matched controls -> match count 0, no excess (no imputation)", row["own_match_n"] == 0 and "excess_credit" not in row)
    own = [("3", "5", "1", "2", "4"), ("3", "5", "1", "3", "4"), ("3", "5", "1", "1", "4"), ("3", "5", "2", "2", "4")]
    row = I.intrusion_row(rec_from([.55, .35, .04, .03, .02, .01]), ("3", "5", "1", "2", "4"), own, {"G": [("3", "5", "1", "3", "4")]})
    add("5.1 fixture: matched controls use step 3 = a and step 4 != a; excess and own-minus-peer", row["own_match_n"] == 2
        and abs(row["excess_credit"] - .5) < 1e-12 and abs(row["own_minus_peer_credit"] - .5) < 1e-12)
    pool = [dict(id="x1", model="D", task="dice", ends="3-4", path=("3", "5", "1", "2", "4")), dict(id="x2", model="D", task="dice", ends="3-4", path=("3", "5", "1", "3", "4")),
            dict(id="x3", model="D", task="places", ends="3-4", path=("3", "5", "1", "3", "4")), dict(id="x4", model="G", task="dice", ends="3-4", path=("3", "5", "1", "6", "4")),
            dict(id="x5", model="D", task="dice", ends="3-4", path=("3", "6", "1", "3", "4"))]
    own, peers = I.controls(pool, pool[0])
    add("5.1 fixture: anchor excluded, no cross-task or cross-prefix matches", own == [("3", "5", "1", "3", "4")] and peers == {"G": [("3", "5", "1", "6", "4")]})
    off = {"k1": I.intrusion(rec_from([.55, .35, .04, .03, .02, .01]), "1", "2"), "k2": I.intrusion(rec_from([.1, .5, .1, .1, .1, .1]), "1", "2")}
    high = {"k1": I.intrusion(rec_from([.1, .5, .1, .1, .1, .1]), "1", "2"), "k2": I.intrusion(rec_from([.6, .1, .1, .1, .05, .05]), "1", "2")}
    pe = I.paired_effort(off, high)
    add("5.1 fixture: unequal Off/High eligibility -> intersection reported (1 and 1 eligible, 0 common)", pe["n_off"] == 1 and pe["n_high"] == 1 and pe["n_both"] == 0)
    add("5.1 fixture: joint event 'a first and b second' defined on the full evaluable set", I.joint(rec_from([.55, .35, .04, .03, .02, .01]), "1", "2") == 1
        and I.joint(rec_from([.1, .5, .1, .1, .1, .1]), "1", "2") == 0 and I.joint(rec_from([.55, .35, .04, .03, .02, .01]), "1", "1") is None)
    ts = I.target_scores(rec_from([.5, .3, .1, .05, .03, .02])["p6"], "2")
    add("5B fixture: target scores (wrong top-1, target second -> rank 2, rank among rest 1)", ts["rank"] == 2 and ts["top1"] == 0 and ts["rank_among_rest"] == 1
        and abs(ts["nll"] + math.log(.3)) < 1e-9)
    bs = I.pair_bootstrap([dict(k="a", v=1.0), dict(k="b", v=0.0)], lambda r: r["k"], lambda r: r["v"], n=200)
    add("bootstrap: whole-pair resampling; suppressed below two pairs", not bs["suppressed"] and bs["pairs"] == 2
        and I.pair_bootstrap([dict(k="a", v=1.0)], lambda r: r["k"], lambda r: r["v"])["suppressed"])


def gitignore(add):
    g = (D.REPO / ".gitignore").read_text(encoding="utf-8")
    add(".gitignore keeps track1_self_prediction/115_*/private/ out of git", "track1_self_prediction/115_*/private/" in g)


def offline(add):
    for f in (pinned, prompts, pilot, main_schedule, alignment, intrusions, gitignore):
        try:
            f(add)
        except Exception as e:      # a crashing check is a failed check
            add(f"{f.__name__} raised", False, repr(e))

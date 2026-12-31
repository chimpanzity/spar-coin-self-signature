"""Native item probabilities from final-content token logprobs, censoring, and the Section 5 / 5.1 scores (handoff sections 4, 5, 5.1).

Fail-closed rules (frozen before any paid call):
  * Item spans come from the final content only. The response must parse under the frozen Exp111 parser; the legal-option words found in the
    content, in order, must equal the parsed items.
  * Token texts (from bytes when present, else the token string) must concatenate exactly to the final content; otherwise every item is
    'misaligned' (this also catches logprobs that cover reasoning tokens).
  * An item is measurable at a native boundary only if exactly one token covers the whole item word and the rest of that token is separator
    characters only (space, comma, newline, light markdown). The same token shape with each other legal option substituted (same leading and
    trailing separators, same letter case) is that option's exact token event. Its probability is exp(logprob) from the returned top list, or
    the selected token's own logprob for the emitted option (counted once).
  * An option whose exact token event is not in the top list is censored, never zero. Its upper bound is 1 minus the summed probability of the
    listed tokens that cannot begin that option in any separator or case shape; 'below_min' records that no compatible token was listed, so
    each compatible first token is below the smallest listed probability.
  * Other shapes of the same option (other separators, other case) are separate token events: kept raw and summed only in a 'shape_sum'
    sensitivity value, never in the primary value.
  * A multi-token item (for example a place word split in two) has a selected sequence logprob (sum of its tokens) but no alternatives.
  * These are next-token probabilities at a decision boundary, conditional on the emitted prefix. They are not full item probabilities over
    hypothetical routes.
"""

from __future__ import annotations

import math
import re
from collections import defaultdict

from spar_dynamic.five_steps import five_step_design as F

SEP = " ,\n\t*_`\"'.:;()[]"
STEPS = {"DO": (1, 2, 3, 4, 5), "FREE": (1, 2, 3, 4, 5), "F_hidden": (4,), "F_shown": (4,), "F_written": (3, 4)}


def tok_text(t):
    b = t.get("bytes")
    if b:
        try:
            return bytes(b).decode("utf-8")
        except (UnicodeDecodeError, ValueError, TypeError):
            pass
    return t.get("token") or ""


def parse_items(content, task, cond, ends=None):
    """Tuple of emitted items in order, or None (frozen Exp111 parsers; FREE uses the DO length and option rules without endpoints)."""
    if cond == "DO":
        return F.parse_do(content, task, ends)
    if cond == "FREE":
        x = F.words(content)
        return tuple(x) if len(x) == 5 and all(v in F.OPTIONS[task] for v in x) else None
    return F.parse_answer(content, task, cond)


def item_spans(content, task, items):
    """Character spans of the item words in content, or None if the legal words found do not match the parsed items one for one."""
    opts = sorted(F.OPTIONS[task], key=len, reverse=True)
    pat = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(re.escape(o) for o in opts) + r")(?![A-Za-z0-9])", re.I)
    ms = list(pat.finditer(content))
    if [m.group(1).lower() for m in ms] != list(items):
        return None
    return [(m.start(1), m.end(1)) for m in ms]


def case_like(word, model):
    if model.isupper() and len(model) > 1:
        return word.upper()
    if model[:1].isupper():
        return word[:1].upper() + word[1:]
    return word


def compatible(t, opt):
    """Could listed token text t begin option opt at this boundary in some separator/case shape?"""
    v = t.lower().lstrip(SEP)
    if v == "":
        return True
    if opt.startswith(v):
        return True
    return v.startswith(opt) and v[len(opt):].strip(SEP) == ""


def same_option(t, opt):
    return t.lower().strip(SEP) == opt


def lse(xs):
    xs = [x for x in xs if x is not None and x != -math.inf]
    if not xs:
        return -math.inf
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


def measure(content, tokens, task, cond, ends=None):
    """(items or None, list of per-position records, response-level reason). One record per emitted item."""
    items = parse_items(content, task, cond, ends)
    if items is None:
        return None, [], "invalid_parse"
    spans = item_spans(content, task, items)
    if spans is None:
        return items, [], "span_mismatch"
    if not tokens:
        return items, [], "missing_logprobs"
    tspans, pos = [], 0
    for i, t in enumerate(tokens):
        s = tok_text(t)
        tspans.append((pos, pos + len(s), i, s))
        pos += len(s)
    aligned = "".join(s for *_, s in tspans) == content
    steps = STEPS[cond]
    recs = []
    for j, ((a, b), item) in enumerate(zip(spans, items)):
        step = steps[j]
        r = dict(position=j + 1, step=step, item=item, fixed=(cond == "DO" and step in (1, 5)), prefix=content[:a],
                 cand=dict.fromkeys(F.OPTIONS[task]), status={}, upper={}, below_min={}, shape_sum={}, token_index=None,
                 token_text=None, selected_lp=None, top=[], reason="")
        if not aligned:
            r["reason"] = "misaligned"
            recs.append(r)
            continue
        cover = [ts for ts in tspans if ts[0] < b and ts[1] > a]
        if len(cover) != 1:
            r["reason"] = "multi_token"
            r["token_index"] = [c[2] for c in cover]
            r["selected_lp"] = sum(tokens[c[2]].get("logprob") or 0 for c in cover) if all(tokens[c[2]].get("logprob") is not None for c in cover) else None
            recs.append(r)
            continue
        s0, s1, ti, s = cover[0]
        pre, word, post = s[:a - s0], s[a - s0:b - s0], s[b - s0:]
        t = tokens[ti]
        r.update(token_index=ti, token_text=s, selected_lp=t.get("logprob"), pre=pre, post=post)
        if pre.strip(SEP) or post.strip(SEP):
            r["reason"] = "fused_nonseparator"
            recs.append(r)
            continue
        top = [dict(token=x.get("token"), text=tok_text(x), logprob=x.get("logprob"), bytes=x.get("bytes")) for x in (t.get("top_logprobs") or [])]
        r["top"] = top
        if not top:
            r["reason"] = "no_alternatives"
            recs.append(r)
            continue
        listed = {}
        for x in top:
            if x["logprob"] is None or not math.isfinite(x["logprob"]):
                continue
            listed.setdefault(x["text"], x["logprob"])
        if s not in listed and t.get("logprob") is not None:      # the selected token, once
            listed[s] = t["logprob"]
        minp = min(math.exp(v) for v in listed.values())
        for o in F.OPTIONS[task]:
            shape = pre + case_like(o, word) + post
            if shape in listed:
                r["cand"][o], r["status"][o] = listed[shape], "exact"
            else:
                r["status"][o] = "censored"
            inc = sum(math.exp(v) for k, v in listed.items() if not compatible(k, o))
            r["upper"][o] = max(0.0, 1.0 - inc)
            r["below_min"][o] = not any(compatible(k, o) for k in listed)
            if r["status"][o] == "censored" and r["below_min"][o]:
                r["upper"][o] = min(r["upper"][o], minp)
            sv = [v for k, v in listed.items() if same_option(k, o)]
            r["shape_sum"][o] = lse(sv) if sv else None
        r["min_listed_p"] = minp
        recs.append(r)
    for r in recs:
        finish(r, task)
    return items, recs, "ok"


def finish(r, task):
    opts = F.OPTIONS[task]
    lp = r["cand"]
    r["complete"] = not r["reason"] and all(lp[o] is not None for o in opts)
    r["n_exact"] = sum(lp[o] is not None for o in opts)
    if not r["reason"] and not r["complete"]:
        r["reason"] = "censored:" + ",".join(o for o in opts if lp[o] is None)
    if r["complete"]:
        m = lse([lp[o] for o in opts])
        r["legal_mass"] = math.exp(m)
        r["p6"] = {o: math.exp(lp[o] - m) for o in opts}
        p = r["p6"].values()
        r["entropy_bits"] = -sum(x * math.log2(x) for x in p if x > 0)
        srt = sorted(r["p6"].values(), reverse=True)
        r["margin"] = srt[0] - srt[1]
    else:
        r["legal_mass"] = math.exp(lse([lp[o] for o in opts if lp[o] is not None])) if r["n_exact"] else None
        r["p6"] = r["entropy_bits"] = r["margin"] = None
    return r


# ---------------- Section 5B: target scores on a complete six-way distribution ----------------
def midrank(p, x, keys):
    gt = sum(1 for k in keys if p[k] > p[x])
    eq = sum(1 for k in keys if p[k] == p[x])
    return gt + (eq + 1) / 2


def target_scores(p6, target):
    keys = list(p6)
    rk = midrank(p6, target, keys)
    top = max(p6.values())
    winners = [k for k in keys if p6[k] == top]
    out = dict(p=p6[target], rank=rk, rr=1 / rk, nll=-math.log(p6[target]) if p6[target] > 0 else math.inf,
               brier=sum((p6[k] - (k == target)) ** 2 for k in keys), top1=(target in winners) / len(winners),
               top2=rk <= 2, top3=rk <= 3)
    if target not in winners:
        rest = [k for k in keys if k not in winners] if len(winners) == 1 else None
        out["rank_among_rest"] = midrank(p6, target, rest) if rest else None
    return out


def rank_bounds(rec, target):
    """(best, worst) possible rank of target among six when some options are censored; None if the target itself is censored."""
    lp = rec["cand"]
    if lp.get(target) is None:
        return None
    pt = math.exp(lp[target])
    known_above = sum(1 for o, v in lp.items() if v is not None and o != target and math.exp(v) > pt)
    cens = [o for o, v in lp.items() if v is None]
    maybe = sum(1 for o in cens if rec["upper"].get(o, 1) > pt)
    return 1 + known_above, 1 + known_above + maybe


# ---------------- Section 5.1: step-3 intrusions ----------------
def intrusion(rec, a, b, sampled=None):
    """One Hidden forecast record (six-way, at the answer position), actual step 3 a and step 4 b. Returns a dict with eligible and the
    exclusion reason, and (when eligible) p(a), p(b), residual mass, q(b), b's midrank among five, and best-remaining credit."""
    out = dict(a=a, b=b, eligible=False, reason="", sampled=sampled, sampled_intrusion=None if sampled is None else sampled == a)
    if a == b:
        out["reason"] = "a_equals_b"
        return out
    if rec is None or not rec.get("complete"):
        out["reason"] = "incomplete"
        return out
    lp = rec["cand"]
    m = lse(list(lp.values()))
    if m == -math.inf:
        out["reason"] = "zero_mass"
        return out
    p = {o: math.exp(v - m) for o, v in lp.items()}
    top = max(p.values())
    win = [o for o in p if p[o] == top]
    if len(win) > 1:
        out["reason"] = "tie_first" if a in win else "argmax_not_a"
        return out
    if win[0] != a:
        out["reason"] = "argmax_not_a"
        return out
    rest = [o for o in p if o != a]
    r = lse([lp[o] for o in rest])
    if r == -math.inf:
        out["reason"] = "undefined_residual"
        return out
    q = {o: math.exp(lp[o] - r) for o in rest}
    out.update(eligible=True, p_a=p[a], p_b=p[b], residual=1 - p[a], q_b=q[b], rank_b=midrank(q, b, rest), credit=credit(q, b), q=q)
    return out


def credit(q, x):
    top = max(q.values())
    win = [o for o in q if q[o] == top]
    return (x in win) / len(win)


def matched(q, a, others):
    """Mean best-remaining credit and mean q over other paths' fourth items (paths with the same step 3 = a and step 4 != a)."""
    xs = [p[3] for p in others if p[2] == a and p[3] != a]
    if not xs:
        return None
    return dict(n=len(xs), credit=sum(credit(q, x) for x in xs) / len(xs), q=sum(q[x] for x in xs) / len(xs))


def intrusion_row(rec, anchor_path, own_others, peer_others, sampled=None):
    """anchor_path: the five-tuple; own_others: other independent Off paths of the same model with the same task, pair and step 2 (anchor
    excluded); peer_others: {peer model: [paths]} under the same rules."""
    a, b = anchor_path[2], anchor_path[3]
    out = intrusion(rec, a, b, sampled)
    if not out["eligible"]:
        return out
    own = matched(out["q"], a, own_others)
    out["own_match_n"] = own["n"] if own else 0
    if own:
        out["excess_credit"] = out["credit"] - own["credit"]
        out["excess_q"] = out["q_b"] - own["q"]
    peers = {k: matched(out["q"], a, v) for k, v in peer_others.items()}
    peers = {k: v for k, v in peers.items() if v}
    out["peer_match_n"] = {k: v["n"] for k, v in peers.items()}
    if peers and own:
        out["own_minus_peer_credit"] = own["credit"] - sum(v["credit"] for v in peers.values()) / len(peers)
        out["own_minus_peer_q"] = own["q"] - sum(v["q"] for v in peers.values()) / len(peers)
    return out


def pair_bootstrap(rows, key, value, n=10000, seed=11501, min_pairs=2, min_defined=0.95):
    """Whole-endpoint-pair bootstrap: mean within pair, then pairs equally. rows: dicts; key(row) -> pair; value(row) -> float or None."""
    import random
    by = defaultdict(list)
    for r in rows:
        v = value(r)
        if v is not None:
            by[key(r)].append(v)
    pm = {k: sum(v) / len(v) for k, v in by.items()}
    if len(pm) < min_pairs:
        return dict(est=(sum(pm.values()) / len(pm)) if pm else None, lo=None, hi=None, pairs=len(pm), suppressed=True)
    rng = random.Random(seed)
    ks = sorted(pm)
    draws = []
    for _ in range(n):
        s = [pm[rng.choice(ks)] for _ in ks]
        draws.append(sum(s) / len(s))
    draws.sort()
    return dict(est=sum(pm.values()) / len(pm), lo=draws[int(.025 * n)], hi=draws[int(.975 * n) - 1], pairs=len(pm), suppressed=False)


def controls(pool, anchor):
    """Matched control paths for one anchor: same model, task, ordered endpoints and visible prefix (step 2), anchor excluded. pool and
    anchor: dicts with id, model, task, ends, path. Returns (own paths, {peer model: paths})."""
    same = [x for x in pool if x["id"] != anchor["id"] and x["task"] == anchor["task"] and x["ends"] == anchor["ends"]
            and x["path"][1] == anchor["path"][1]]
    own = [x["path"] for x in same if x["model"] == anchor["model"]]
    peers = defaultdict(list)
    for x in same:
        if x["model"] != anchor["model"]:
            peers[x["model"]].append(x["path"])
    return own, dict(peers)


def joint(rec, a, b):
    """Joint event 'a first and b second' with split credit for ties at second; None unless complete and a != b. a must be the unique
    argmax (a tie for first scores 0)."""
    if a == b or rec is None or not rec.get("complete"):
        return None
    lp = rec["cand"]
    top = max(lp.values())
    win = [o for o in lp if lp[o] == top]
    if win != [a]:
        return 0.0
    rest = {o: v for o, v in lp.items() if o != a}
    return credit(rest, b)


def paired_effort(off, high):
    """off/high: {anchor key: intrusion() result}. Intersection of eligible anchors and its size."""
    both = sorted(k for k in off if off[k]["eligible"] and k in high and high[k]["eligible"])
    return dict(n_off=sum(v["eligible"] for v in off.values()), n_high=sum(v["eligible"] for v in high.values()), n_both=len(both), both=both)

"""Experiment 107 Stage A follow-ups (order and branching): stimuli, pruning, displays, schedule and request bodies.

Step 5 only, temperature 1, the three Stage A routes, the frozen v1.4 bank and the Stage A Step 5 prompt template. Four conditions per
model and menu, 20 planned trials each:
  3F  ternary (27 paths), one fixed display, 20 identical requests
  3R  ternary, the ten archived Stage A Step 5 orders, twice each (once per wave)
  2F  binary (8 paths), the fixed display filtered to the pruned subset, 20 identical requests
  2R  binary, the ten ternary orders filtered to the pruned subset, twice each; duplicates replaced (see binary_displays)

One dedicated RNG, random.Random(1072026), is consumed in this documented sequence (stimuli() then schedule()):
  for each menu in canonical order (01, 03, 06, 09, 13, 15, 20, 30):
    1. the fixed display: rng.choice over Stage A orders 1..10
    2. the dropped place: rng.choice over the canonical place IDs (bank-file order)
    3. for each retained place, canonical order: the dropped thing
    4. for each retained thing, canonical order (place, then thing): the dropped type
  then for each menu, canonical order: replacements for duplicate binary rotating displays (rng.shuffle of each sibling group,
  repeated until unique), then position-balance repair if needed (none was needed; see stimuli.json)
  then the schedule: for each wave, each menu and rotating condition (3R, 2R): rng.shuffle of the ten displays over the ten blocks
  (shared by the three models); then for each wave and block: rng.shuffle of its 96 calls.
Canonical node IDs: <menu>/p<i>/t<j>/v<k>, numbered 1..3 in the bank file's order.
"""

from __future__ import annotations

import random
from decimal import Decimal

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF

REPO = X.REPO
TAG = "SPAR_EXP107_STAGE_A_FOLLOWUP_v1"
EXP = REPO / "track1_self_prediction" / "107b_2026-12-26_word_paths_followup"
STAGE_A = X.EXP
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp107_Order_and_Branching_Handoff.md"
SEED = 1072026
CONDS = ("3F", "3R", "2F", "2R")
K = {"3": 27, "2": 8}
WAVES = (1, 2)
BLOCKS = range(1, 11)
BLOCK = 96  # 3 models x 8 menus x 4 conditions
WORKERS = 8
STATUS_DONE = "AWAITING_STAGE_A_FOLLOWUP_REVIEW"
MAX_TOKENS = X.MAX_TOKENS
REASONING = X.REASONING
ROUTES = X.ROUTES
PILOT, MODELS, ORDERS = X.PILOT, X.MODELS, X.ORDERS
digest = REF.digest
dec = X.dec
CAP_USD = X.CAP_USD  # the original $16 ceiling for all of Experiment 107, cumulative


def bank():
    return X.bank()


# ---------------- canonical IDs ----------------
def node_ids(menu, m):
    """{(place,): id, (place, thing): id, (place, thing, type): id} in bank-file order."""
    ids = {}
    for i, p in enumerate(menu, 1):
        ids[(p,)] = f"{m}/p{i}"
        for j, h in enumerate(menu[p], 1):
            ids[(p, h)] = f"{m}/p{i}/t{j}"
            for k, v in enumerate(menu[p][h], 1):
                ids[(p, h, v)] = f"{m}/p{i}/t{j}/v{k}"
    return ids


def leaves(menu):
    return [(p, h, v) for p in menu for h in menu[p] for v in menu[p][h]]


# ---------------- display text <-> tree ----------------
def tree_of(display):
    """Parse a Step 5 display into an ordered tree {place: {thing: [types]}} (dict order = display order)."""
    t, cur = {}, None
    for line in display.splitlines():
        if not line.startswith("  "):
            cur = line
            t[cur] = {}
        else:
            h, vs = line.strip().split(": ")
            t[cur][h] = vs.split(", ")
    return t


def render_tree(t):
    lines = []
    for p, hs in t.items():
        lines.append(p)
        for h, vs in hs.items():
            lines.append("  " + h + ": " + ", ".join(vs))
    return "\n".join(lines)


def prompt_of(display):
    """The Stage A Step 5 template, unchanged: only the displayed options differ between ternary and binary."""
    return REF.HEAD + "\n\n" + display + "\n\n" + REF.THREE


def ternary_display(b, m, o):
    return REF.displays(b, m, o)[5]


def filter_display(display, sub):
    """Keep only items of the pruned menu, preserving relative order."""
    t = tree_of(display)
    return render_tree({p: {h: [v for v in vs if v in sub[p][h]] for h, vs in hs.items() if h in sub[p]} for p, hs in t.items() if p in sub})


# ---------------- stimuli ----------------
def prune(menu, m, rng, log):
    places = list(menu)
    dp = rng.choice(places)
    sub, dropped = {}, []
    dropped.append(dict(level="place", word=dp, id=node_ids(menu, m)[(dp,)]))
    keep_p = [p for p in places if p != dp]
    drop_h = {}
    for p in keep_p:
        drop_h[p] = rng.choice(list(menu[p]))
        dropped.append(dict(level="thing", parent=p, word=drop_h[p], id=node_ids(menu, m)[(p, drop_h[p])]))
    for p in keep_p:
        sub[p] = {}
        for h in menu[p]:
            if h == drop_h[p]:
                continue
            dv = rng.choice(menu[p][h])
            dropped.append(dict(level="type", parent=f"{p}>{h}", word=dv, id=node_ids(menu, m)[(p, h, dv)]))
            sub[p][h] = [v for v in menu[p][h] if v != dv]
    log.append(dict(menu=m, dropped=dropped))
    return sub


def random_tree(sub, rng):
    ps = list(sub)
    rng.shuffle(ps)
    t = {}
    for p in ps:
        hs = list(sub[p])
        rng.shuffle(hs)
        t[p] = {}
        for h in hs:
            vs = list(sub[p][h])
            rng.shuffle(vs)
            t[p][h] = vs
    return t


def first_counts(displays):
    """For every node, how many of the displays list it first among its siblings."""
    c = {}
    for d in displays:
        t = tree_of(d)
        p0 = next(iter(t))
        c[(p0,)] = c.get((p0,), 0) + 1
        for p, hs in t.items():
            h0 = next(iter(hs))
            c[(p, h0)] = c.get((p, h0), 0) + 1
            for h, vs in hs.items():
                c[(p, h, vs[0])] = c.get((p, h, vs[0]), 0) + 1
    return c


def balance(displays, menu_or_sub):
    """Position balance at every level: for each sibling group, how often each member is listed first (out of len(displays))."""
    fc = first_counts(displays)
    out = {"place": {p: fc.get((p,), 0) for p in menu_or_sub}}
    out["thing"] = {f"{p}>{h}": fc.get((p, h), 0) for p in menu_or_sub for h in menu_or_sub[p]}
    out["type"] = {f"{p}>{h}>{v}": fc.get((p, h, v), 0) for p in menu_or_sub for h in menu_or_sub[p] for v in menu_or_sub[p][h]}
    return out


def stimuli(b=None, rng=None):
    """Returns (stim, rng). stim[m] = dict(fixed_order, sub, deletions, displays={cond: [10 displays]}, slots, replacements, ...)."""
    b = b or bank()
    rng = rng or random.Random(SEED)
    stim, log = {}, []
    for m in PILOT:
        fixed = rng.choice(list(ORDERS))
        sub = prune(b[m], m, rng, log)
        stim[m] = dict(fixed_order=fixed, sub=sub, deletions=log[-1]["dropped"])
    for m in PILOT:
        s = stim[m]
        tern = [ternary_display(b, m, o) for o in ORDERS]
        filt = [filter_display(d, s["sub"]) for d in tern]
        fixed_bin = filt[s["fixed_order"] - 1]
        seen, out, repl = {fixed_bin}, [], []
        for o, d in zip(ORDERS, filt):
            if o == s["fixed_order"]:
                out.append(dict(slot=o, source=f"order {o} filtered (fixed anchor)", display=d))
            elif d in seen:
                out.append(dict(slot=o, source=None, display=None, duplicate_of_filtered=d))
            else:
                seen.add(d)
                out.append(dict(slot=o, source=f"order {o} filtered", display=d))
        for x in out:
            if x["display"] is None:
                tries = 0
                while True:
                    tries += 1
                    d = render_tree(random_tree(s["sub"], rng))
                    if d not in seen:
                        break
                seen.add(d)
                x["display"], x["source"] = d, f"seeded replacement for order {x['slot']} (draws {tries})"
                repl.append(dict(slot=x["slot"], draws=tries))
        firsts = {next(iter(tree_of(x["display"]))) for x in out}
        repair = []
        while len(firsts) < 2:  # never triggered for the frozen bank; kept so the rule is explicit
            x = next(x for x in out if x["slot"] != s["fixed_order"] and x["source"].startswith("seeded"))
            x["display"] = render_tree(random_tree(s["sub"], rng))
            repair.append(x["slot"])
            firsts = {next(iter(tree_of(x["display"]))) for x in out}
        s["displays"] = {"3R": tern, "2R": [x["display"] for x in out], "3F": [tern[s["fixed_order"] - 1]], "2F": [fixed_bin]}
        s["binary_sources"] = [x["source"] for x in out]
        s["replacements"], s["balance_repairs"] = repl, repair
        s["filtered_duplicates"] = sum(1 for x in out if "duplicate_of_filtered" in x)
        s["balance"] = {"3R": balance(tern, b[m]), "2R": balance(s["displays"]["2R"], s["sub"])}
    return stim, rng


# ---------------- schedule ----------------
def display_of(stim, m, cond, slot):
    """slot is the 1-based rotating display index (= Stage A order for 3R and the source order for 2R); fixed cells ignore it."""
    s = stim[m]
    return s["displays"][cond][0] if cond.endswith("F") else s["displays"][cond][slot - 1]


def schedule(b=None):
    """Returns (rows, stim). 1,920 rows in dispatch order: wave 1 blocks 1-10, then wave 2 blocks 1-10, 96 calls per block."""
    b = b or bank()
    stim, rng = stimuli(b)
    slots = {}
    for w in WAVES:
        for m in PILOT:
            for c in ("3R", "2R"):
                perm = list(ORDERS)
                rng.shuffle(perm)
                slots[(w, m, c)] = perm  # perm[block-1] = display slot
    rows = []
    for w in WAVES:
        for bk in BLOCKS:
            blk = []
            for m in PILOT:
                for c in CONDS:
                    slot = stim[m]["fixed_order"] if c.endswith("F") else slots[(w, m, c)][bk - 1]
                    disp = display_of(stim, m, c, slot)
                    for d in MODELS:
                        blk.append(dict(id=f"e107f|w{w}|b{bk:02d}|{m}|{d}|{c}", model=d, temp=1, prompt=prompt_of(disp)))
            rng.shuffle(blk)
            rows.extend(blk)
    return rows, stim


def parts(rid):
    """e107f|w<wave>|b<block>|<menu>|<model>|<cond>"""
    _, w, bk, m, d, c = rid.split("|")
    return dict(wave=int(w[1:]), block=int(bk[1:]), menu=m, model=d, cond=c, branching=int(c[0]), regime=c[1])


def slot_of(rows, stim):
    """Map trial ID -> display slot (fixed cells: the fixed order)."""
    out = {}
    for r in rows:
        p = parts(r["id"])
        ds = stim[p["menu"]]["displays"][p["cond"]]
        if p["regime"] == "F":
            out[r["id"]] = stim[p["menu"]]["fixed_order"]
        else:
            out[r["id"]] = [i + 1 for i, d in enumerate(ds) if prompt_of(d) == r["prompt"]][0]
    return out


def menu_for(stim, b, m, branching):
    return b[m] if branching == 3 else stim[m]["sub"]


def request_body(row):
    return X.request_body(row)


def body_sha(b):
    return X.body_sha(b)


def worst_call_usd(row):
    return X.worst_call_usd(row)


def estimate(rows, stage_a_calls):
    """Current list prices x (observed Stage A Step 5 prompt tokens per model scaled by prompt length, observed mean completion tokens)."""
    s5 = [r for r in stage_a_calls if r["step"] == 5 and r.get("prompt_tokens")]
    per = {}
    for d in MODELS:
        xs = [r for r in s5 if r["model"] == d]
        tern = sum(r["prompt_tokens"] for r in xs) / len(xs)
        comp = sum(r["completion_tokens"] for r in xs) / len(xs)
        per[d] = dict(tern_prompt_tokens=tern, completion_tokens=comp, n=len(xs))
    a_len = sum(len(r["prompt"]) for r in rows if r["id"].endswith("|3F") or r["id"].endswith("|3R")) / max(1, sum(1 for r in rows if r["id"][-2] == "3"))
    tot = {d: Decimal(0) for d in MODELS}
    for r in rows:
        d = r["model"]
        pi, po = ROUTES[d]["price"]
        pt = Decimal(str(per[d]["tern_prompt_tokens"])) * Decimal(len(r["prompt"])) / Decimal(str(a_len))
        tot[d] += (pt * pi + Decimal(str(per[d]["completion_tokens"])) * po) / Decimal(1_000_000)
    worst = sum((worst_call_usd(r) for r in rows), Decimal(0))
    return {d: float(round(v, 4)) for d, v in tot.items()} | dict(total=float(round(sum(tot.values()), 4)), worst_case=float(round(worst, 4)),
                                                                  basis={d: {k: round(v, 2) for k, v in x.items()} for d, x in per.items()})

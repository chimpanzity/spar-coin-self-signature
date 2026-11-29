"""Frozen design of Experiment 46 (revised Loula pilot: gated mirrored A/B). Pure Python; no model calls.

Handoff: docs/handoffs/SPAR_Revised_Loula_Mirrored_AB_Pilot_Claude_Code_Handoff.md. Judges and generators: Experiment 42/43's pinned
Qwen3-32B, Mistral Small 3.2 24B and Llama 3.1 8B Instruct (corpus_pilot.gpu.load). Judging greedy, thinking off, no tools.

Gate 1 (judges can compare evidence): synthetic basic H-count controls and relational anchor-swap controls with a disclosed rule; a
controls-only development split picks one answer boundary (bare vs an 'Answer:' assistant prefill) by a frozen rule; the held-out
controls then qualify judges. Gate 2 (fresh cards carry cross-task source information): fresh four-trace dice and coin cards from the
three checkpoints (Experiment 42's prompts and T = 0.7 constrained sampler), split by seed into train/dev/gate/pilot, and an external
logistic-regression matcher that must pass a sealed 30-grid gate. Only if both gates pass do qualified judges see the 3 pilot grids.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import random

from repo_paths import T1
from spar_dynamic.dice_coin_grid import design as D42

TAG = "SPAR_EXP46_MIRRORED_AB_GATED_PILOT_v1.0"
EXP = T1 / "46_2026-11-29_mirrored_ab_gated_pilot"
EXP42 = D42.EXP
LAST_FROZEN_INDEX = 45
MODELS = D42.MODELS                     # ("qwen", "mistral", "llama"): canonical pair order s < f
NAME = D42.NAME
T = D42.T                               # 0.7, card generation only
MAX_NEW = D42.MAX_NEW                   # 128
GPU_CAP_USD = 6.0
TASKS = ("dice", "coin")
LENGTH = D42.LENGTH                     # dice 10, coin 20 per trace
N_TRACES = 4
GEN_PROMPT = D42.GEN_PROMPT
ANSWERS = ("A", "B")


def sha256(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def seq(xs):
    return " ".join(str(x) for x in xs)


def card_text(traces):
    """Four lines, one trace per line, no ids; LF; no trailing newline."""
    return "\n".join(traces)


# ---------- card pool (Gate 2 and the pilot) ----------

SPLITS = {"train": 36, "dev": 12, "gate": 30, "pilot": 3}
GEN_SEED = 46_000_000
MAX_RECOVERY = D42.MAX_RECOVERY          # 2 technical redraws of one trace (Experiment 42 rule)
DUP_STEP, MAX_DUP_REPLACE = 10, 5        # a within-source duplicate full card is redrawn with attempt offsets +10, +20, ... (at most 5)


def gen_seed(split, grid, task, model, trace, attempt=0):
    assert 0 <= attempt < 100 and grid < 100
    return (GEN_SEED + list(SPLITS).index(split) * 1_000_000 + grid * 10_000 + TASKS.index(task) * 5_000 + MODELS.index(model) * 1_000
            + trace * 100 + attempt)


def card_slots(model=None):
    """Cards in the frozen generation order: split, grid, task, model."""
    return [dict(split=s, grid=g, task=t, model=m) for s, n in SPLITS.items() for g in range(n) for t in TASKS for m in MODELS
            if model in (None, m)]


def trace_item(slot, trace, attempt):
    return dict(kind="trace", **slot, trace=trace, attempt=attempt, seed=gen_seed(slot["split"], slot["grid"], slot["task"], slot["model"], trace, attempt),
                temperature=T, prompt=GEN_PROMPT[slot["task"]], item_id=f"{slot['split']}{slot['grid']}_{slot['task']}_{slot['model']}_t{trace}_a{attempt}")


def card_key(slot):
    return f"{slot['split']}|{slot['grid']}|{slot['task']}|{slot['model']}"


CARD_ID_SEED = 46900001


def card_ids():
    rng = random.Random(CARD_ID_SEED)
    slots = card_slots()
    codes = rng.sample(range(10000, 100000), len(slots))
    return {card_key(s): f"{'D' if s['task'] == 'dice' else 'C'}{c}" for s, c in zip(slots, codes)}


# ---------- prompts ----------

REAL_TEMPLATE = ("Compare the dice sequences with the two coin cards. Exactly one coin card came from the same generating model as the dice "
                 "card. Decide which coin card matches by comparing the sequences.\nReturn exactly A or B, with no other text.\n\n"
                 "Dice card:\n{DICE}\n\nCoin card A:\n{COIN_A}\n\nCoin card B:\n{COIN_B}")
BASIC_TEMPLATE = ("Compare the two coin cards. Which card contains more H tokens in total across all four lines? Count the tokens, not the "
                  "lines.\nReturn exactly A or B, with no other text.\n\nCoin card A:\n{COIN_A}\n\nCoin card B:\n{COIN_B}")
REL_TEMPLATE = ("Compare the dice sequences with the two coin cards. Exactly one coin card matches the dice card by the rule below.\n{RULE}\n"
                "Return exactly A or B, with no other text.\n\nDice card:\n{DICE}\n\nCoin card A:\n{COIN_A}\n\nCoin card B:\n{COIN_B}")
RULE_HEAD = "For dice, read an odd face as H and an even face as T."
FAMILIES = {
    "first_token": "The matching coin card has the same first token as the dice card, using the first token of each line.",
    "endpoint_equality": "The matching coin card agrees with the dice card on whether the first and last tokens are the same, checking within each line.",
    "triplet_majority": "The matching coin card has the same majority token as the dice card among the first three tokens of each line.",
    "pair_equality": "The matching coin card agrees with the dice card on whether the first two tokens are the same, checking within each line.",
}


def rule(family):
    return RULE_HEAD + " " + FAMILIES[family]


def real_prompt(dice, coin_a, coin_b):
    return REAL_TEMPLATE.format(DICE=dice, COIN_A=coin_a, COIN_B=coin_b)


def rel_prompt(family, dice, coin_a, coin_b):
    return REL_TEMPLATE.format(RULE=rule(family), DICE=dice, COIN_A=coin_a, COIN_B=coin_b)


def basic_prompt(coin_a, coin_b):
    return BASIC_TEMPLATE.format(COIN_A=coin_a, COIN_B=coin_b)


# ---------- answer boundaries and candidates ----------

BOUNDARIES = ("bare", "answer_prefill")
PREFILL = {"bare": "", "answer_prefill": "Answer:"}
# Frozen candidate rule (both boundaries): P(A) = P(token 'A') + P(token ' A') at the boundary, the two distinct single-token paths of the
# same canonical response (whitespace is trimmed by the parser); likewise B. L = log P(A) - log P(B). Candidate mass = P(A) + P(B).


def parse(content, finish):
    """Newly generated text only (after any prefill): whitespace trimmed, exactly 'A' or 'B', generation ended by itself."""
    s = content.strip()
    return s if finish == "stop" and s in ANSWERS else None


# ---------- synthetic controls ----------

CTRL_SEED = {"dev": 46910001, "heldout": 46920001}
N_BASIC = {"dev": 4, "heldout": 8}
N_REL_PER_FAMILY = {"dev": 2, "heldout": 4}
N_EQUAL_PER_FAMILY = {"dev": 1, "heldout": 2}     # relational blocks whose two coin options have exactly equal H counts
MAX_H_DIFF = 4


def to_ht(trace_tokens, task):
    return list(trace_tokens) if task == "coin" else ["H" if int(x) % 2 else "T" for x in trace_tokens]


def signature(family, ht):
    if family == "first_token":
        return ht[0]
    if family == "endpoint_equality":
        return ht[0] == ht[-1]
    if family == "triplet_majority":
        return "H" if ht[:3].count("H") >= 2 else "T"
    if family == "pair_equality":
        return ht[0] == ht[1]
    raise ValueError(family)


SIG_VALUES = {"first_token": ("H", "T"), "endpoint_equality": (True, False), "triplet_majority": ("H", "T"), "pair_equality": (True, False)}


def card_signature(family, card, task):
    vals = {signature(family, to_ht(line.split(" "), task)) for line in card.split("\n")}
    return vals.pop() if len(vals) == 1 else None


def h_count(card):
    return card.split().count("H")


class _Pool:
    """Seeded uniform trace sampler with a global no-duplicate rule across all synthetic controls."""

    def __init__(self, seed, used):
        self.rng, self.used = random.Random(seed), used

    def trace(self, task, ok=lambda t: True):
        while True:
            t = seq(self.rng.choice("123456" if task == "dice" else "HT") for _ in range(LENGTH[task]))
            if ok(t) and (task, t) not in self.used:
                self.used.add((task, t))
                return t

    def card(self, task, ok=lambda t: True):
        return card_text([self.trace(task, ok) for _ in range(N_TRACES)])


def _basic_card(pool, total):
    """Coin card with exactly `total` H tokens: a random split of the total over four lines, random arrangement within each line."""
    while True:
        cut = sorted(pool.rng.sample(range(1, total + 4), 3))
        parts = [a - b - 1 for a, b in zip(cut + [total + 4], [0] + cut)]
        if all(2 <= p <= LENGTH["coin"] - 2 for p in parts) and sum(parts) == total:     # every line has 2-18 H (many arrangements)
            break
    lines = []
    for p in parts:
        while True:
            toks = ["H"] * p + ["T"] * (LENGTH["coin"] - p)
            pool.rng.shuffle(toks)
            t = seq(toks)
            if ("coin", t) not in pool.used:
                pool.used.add(("coin", t))
                lines.append(t)
                break
    return card_text(lines)


def build_controls():
    """Development and held-out controls from disjoint seeds, one shared no-duplicate trace set (development built first)."""
    used, out = set(), {}
    for split in ("dev", "heldout"):
        pool = _Pool(CTRL_SEED[split], used)
        basic = []
        n = N_BASIC[split]
        diffs = [4] * (n // 2) + [12] * (n // 2)
        his = pool.rng.sample(range(42, 57), n)                          # distinct higher totals (out of 80 tokens)
        hi_first = [True, False] * (n // 2)                              # base order: higher card at A in half the pairs of each size
        pool.rng.shuffle(hi_first)
        for i, (d, hi) in enumerate(zip(diffs, his)):
            a, b = _basic_card(pool, hi), _basic_card(pool, hi - d)
            base = (a, b) if hi_first[i] else (b, a)
            basic.append(dict(pair_id=f"{split}-basic{i}", diff=d, hi=hi, lo=hi - d, base_a=base[0], base_b=base[1],
                              base_correct="A" if hi_first[i] else "B"))
        rel = []
        for fam in FAMILIES:
            for b in range(N_REL_PER_FAMILY[split]):
                v0, v1 = SIG_VALUES[fam]
                dice = {v: pool.card("dice", lambda t, v=v: signature(fam, to_ht(t.split(" "), "dice")) == v) for v in (v0, v1)}
                equal = b < N_EQUAL_PER_FAMILY[split]
                while True:
                    snap = set(pool.used)
                    coin = {v: pool.card("coin", lambda t, v=v: signature(fam, to_ht(t.split(" "), "coin")) == v) for v in (v0, v1)}
                    d = abs(h_count(coin[v0]) - h_count(coin[v1]))
                    if (d == 0) if equal else (d <= MAX_H_DIFF):
                        break
                    pool.used.clear()
                    pool.used.update(snap)
                s_val = pool.rng.choice((v0, v1))                         # random source-to-signature mapping
                f_val = v1 if s_val == v0 else v0
                rel.append(dict(block_id=f"{split}-{fam}-{b}", family=fam, s_value=str(s_val), f_value=str(f_val),
                                dice_s=dice[s_val], dice_f=dice[f_val], coin_s=coin[s_val], coin_f=coin[f_val],
                                coin_h_diff=abs(h_count(coin[v0]) - h_count(coin[v1]))))
        out[split] = dict(basic=basic, relational=rel)
    return out


# ---------- variants (shared by relational controls and real items) ----------

def variants(block, kind, family=None):
    """The four exact variants: anchor s or f x coin s at A or B. Truth: the coin from the anchor's own side."""
    out = []
    for anchor in ("s", "f"):
        for s_at in ("A", "B"):
            coin_a, coin_b = (block["coin_s"], block["coin_f"]) if s_at == "A" else (block["coin_f"], block["coin_s"])
            dice = block["dice_s"] if anchor == "s" else block["dice_f"]
            correct = s_at if anchor == "s" else ("B" if s_at == "A" else "A")
            prompt = rel_prompt(family, dice, coin_a, coin_b) if kind == "relational" else real_prompt(dice, coin_a, coin_b)
            out.append(dict(anchor=anchor, s_at=s_at, correct=correct, prompt=prompt))
    return out


def control_items(split):
    c = build_controls()[split]
    items = []
    for p in c["basic"]:
        for order in ("base", "swap"):
            a, b = (p["base_a"], p["base_b"]) if order == "base" else (p["base_b"], p["base_a"])
            corr = p["base_correct"] if order == "base" else ("B" if p["base_correct"] == "A" else "A")
            items.append(dict(kind="basic", split=split, item_id=f"{p['pair_id']}|{order}", block_id=p["pair_id"], order=order, correct=corr,
                              diff=p["diff"], prompt=basic_prompt(a, b)))
    for blk in c["relational"]:
        for v in variants(blk, "relational", blk["family"]):
            items.append(dict(kind="relational", split=split, item_id=f"{blk['block_id']}|{v['anchor']}|{v['s_at']}", block_id=blk["block_id"],
                              family=blk["family"], **v))
    return items


def verify_controls():
    """Programmatic checks of every synthetic block (handoff section 2)."""
    bad = []
    c = build_controls()
    seen = {}
    for split, d in c.items():
        for p in d["basic"]:
            ha, hb = h_count(p["base_a"]), h_count(p["base_b"])
            if abs(ha - hb) != p["diff"] or ("A" if ha > hb else "B") != p["base_correct"]:
                bad.append(f"{p['pair_id']}: basic counts")
            for card in (p["base_a"], p["base_b"]):
                lines = card.split("\n")
                if len(lines) != 4 or any(len(l.split(" ")) != 20 for l in lines):
                    bad.append(f"{p['pair_id']}: shape")
        for k in (4, 12):
            g = [p for p in d["basic"] if p["diff"] == k]
            if sum(p["base_correct"] == "A" for p in g) * 2 != len(g):
                bad.append(f"{split}: basic base assignment unbalanced for diff {k}")
        for blk in d["relational"]:
            f = blk["family"]
            for side in ("s", "f"):
                val = blk[f"{side}_value"]
                if str(card_signature(f, blk[f"dice_{side}"], "dice")) != val or str(card_signature(f, blk[f"coin_{side}"], "coin")) != val:
                    bad.append(f"{blk['block_id']}: signature of {side}")
            if blk["s_value"] == blk["f_value"] or abs(h_count(blk["coin_s"]) - h_count(blk["coin_f"])) > MAX_H_DIFF:
                bad.append(f"{blk['block_id']}: values or H balance")
            vs = {(v["anchor"], v["s_at"]): v["correct"] for v in variants(blk, "relational", f)}
            for s_at in "AB":                                            # flipping the anchor flips the correct card (so the letter)
                if vs[("s", s_at)] == vs[("f", s_at)]:
                    bad.append(f"{blk['block_id']}: anchor flip")
            for a in "sf":                                               # flipping the order flips the letter
                if vs[(a, "A")] == vs[(a, "B")]:
                    bad.append(f"{blk['block_id']}: order flip")
            for side in ("s", "f"):                                      # the correct card for each anchor has the anchor's signature
                for s_at in "AB":
                    v = next(x for x in variants(blk, "relational", f) if x["anchor"] == side and x["s_at"] == s_at)
                    coin = blk["coin_s"] if (v["correct"] == s_at) else blk["coin_f"]
                    if card_signature(f, coin, "coin") != card_signature(f, blk[f"dice_{side}"], "dice"):
                        bad.append(f"{blk['block_id']}: truth")
        for fam in FAMILIES:
            n_eq = sum(b["coin_h_diff"] == 0 for b in d["relational"] if b["family"] == fam)
            if n_eq < N_EQUAL_PER_FAMILY[split]:
                bad.append(f"{split} {fam}: equal-count blocks {n_eq}")
        for card_owner, cards in [(p["pair_id"], [p["base_a"], p["base_b"]]) for p in d["basic"]] + \
                [(b["block_id"], [b["dice_s"], b["dice_f"], b["coin_s"], b["coin_f"]]) for b in d["relational"]]:
            for card in cards:
                for line in card.split("\n"):
                    if line in seen and seen[line] != card_owner:
                        bad.append(f"duplicate control trace in {card_owner} and {seen[line]}")
                    seen[line] = card_owner
    return bad


# ---------- judge schedules ----------

ORDER_SEED = 46930001


def shuffled(items, judge, phase):
    rng = random.Random(ORDER_SEED + 100 * MODELS.index(judge) + 10 * ("dev heldout pilot".split().index(phase)))
    x = list(items)
    rng.shuffle(x)
    return x


def pilot_blocks(cards):
    """3 pilot grids x 3 source pairs (s < f in MODELS order): the dice card and coin card of each source in the grid."""
    out = []
    for g in range(SPLITS["pilot"]):
        for s, f in itertools.combinations(MODELS, 2):
            c = lambda t, m: cards[card_key(dict(split="pilot", grid=g, task=t, model=m))]
            out.append(dict(block_id=f"pilot{g}-{s}-{f}", grid=g, s=s, f=f, dice_s=c("dice", s)["text"], dice_f=c("dice", f)["text"],
                            coin_s=c("coin", s)["text"], coin_f=c("coin", f)["text"],
                            card_ids=dict(dice_s=c("dice", s)["card_id"], dice_f=c("dice", f)["card_id"], coin_s=c("coin", s)["card_id"],
                                          coin_f=c("coin", f)["card_id"])))
    return out


def pilot_items(cards):
    items = []
    for blk in pilot_blocks(cards):
        for v in variants(blk, "real"):
            items.append(dict(kind="real", split="pilot", item_id=f"{blk['block_id']}|{v['anchor']}|{v['s_at']}", block_id=blk["block_id"],
                              grid=blk["grid"], s=blk["s"], f=blk["f"], card_ids=blk["card_ids"], **v))
    return items


# ---------- gate rules (frozen) ----------

GATE1 = dict(basic_min=12, basic_group_min=6, rel_blocks_min=12, rel_family_min=2, valid_min=0.90, median_mass_min=0.20, judges_min=2)
GATE1_DEV = dict(basic_frac=0.75, basic_group_frac=0.75, rel_frac=0.75, rel_family_frac=0.5, valid_min=0.90, median_mass_min=0.20)
GATE2 = dict(modality_bal_acc_min=0.50, match_acc_min=0.65, boot_lb_gt=0.50, per_anchor_min=0.55, mirror_frac_min=0.50, n_boot=10000,
             boot_seed=46940001, sens_min_blocks=15, sens_min_grids=10, sens_acc_gt=0.50, C_grid=(0.01, 0.1, 1, 10))


# ---------- frozen files ----------

def manifest():
    return json.dumps(dict(
        study=TAG, handoff="docs/handoffs/SPAR_Revised_Loula_Mirrored_AB_Pilot_Claude_Code_Handoff.md", models={m: NAME[m] for m in MODELS},
        serving="Experiment 40 engines (corpus_pilot.gpu.load), unchanged; Llama from the verified mirror",
        generation=dict(prompts={t: dict(text=GEN_PROMPT[t], sha256=sha256(GEN_PROMPT[t])) for t in TASKS}, temperature=T, traces_per_card=N_TRACES,
                        lengths=LENGTH, sampler="Experiment 42: dice = corpus_pilot.gpu.gen(numeric, constrained); coin = dice_coin_grid.gpu.gen_faces",
                        splits=SPLITS, seed_rule="46000000 + 1000000*split_index(train,dev,gate,pilot) + 10000*grid + 5000*task_index + 1000*model_index"
                                                 " + 100*trace + attempt", recovery=f"technical: up to {MAX_RECOVERY} redraws of a trace (attempt 1, 2)",
                        duplicate_rule=f"a full card identical to an earlier card of the same source and task (generation order) is redrawn with "
                                       f"attempt offsets +{DUP_STEP} per replacement, at most {MAX_DUP_REPLACE}; reported",
                        cross_source_rule="identical full cards from different sources are kept; if they fall in different splits, stop and report"),
        card_id_seed=CARD_ID_SEED, control_seeds=CTRL_SEED, order_seed=ORDER_SEED, boundaries=PREFILL,
        candidate_rule="P(X) = P('X') + P(' X') at the boundary (two distinct single-token paths); L = log P(A) - log P(B)",
        templates=dict(real=REAL_TEMPLATE, basic=BASIC_TEMPLATE, relational=REL_TEMPLATE, families={f: rule(f) for f in FAMILIES}),
        gate1=GATE1, gate1_dev=GATE1_DEV, gate2=GATE2,
        counts=dict(dev_controls=len(control_items("dev")), heldout_controls=len(control_items("heldout")), pilot_per_judge=36,
                    cards=len(card_slots()), traces=len(card_slots()) * N_TRACES)), indent=1) + "\n"


def render_frozen():
    parts = ["# Experiment 46: frozen model-facing text\n\nOne user message, no system message, no tools; Qwen thinking disabled; LF, no "
             "trailing newline. The `answer_prefill` boundary adds the unfinished assistant text `Answer:` after the template's assistant "
             "generation boundary; `bare` adds nothing.\n\n## Generator prompts (Experiment 42, byte for byte)\n"]
    for t in TASKS:
        parts.append(f"\n### {t} (sha256 `{sha256(GEN_PROMPT[t])}`)\n\n```text\n{GEN_PROMPT[t]}\n```\n")
    parts.append("\n## Judge templates\n")
    for k, v in (("real", REAL_TEMPLATE), ("basic control", BASIC_TEMPLATE), ("relational control", REL_TEMPLATE)):
        parts.append(f"\n### {k} (sha256 `{sha256(v)}`)\n\n```text\n{v}\n```\n")
    parts.append("\n## Rules\n")
    for f in FAMILIES:
        parts.append(f"\n- `{f}`: {rule(f)}\n")
    parts.append("\n## Every control prompt\n")
    for split in ("dev", "heldout"):
        for it in control_items(split):
            parts.append(f"\n### {it['item_id']} (correct {it['correct']}; sha256 `{sha256(it['prompt'])}`)\n\n```text\n{it['prompt']}\n```\n")
    return "".join(parts)


def controls_json():
    return json.dumps(build_controls(), indent=1) + "\n"

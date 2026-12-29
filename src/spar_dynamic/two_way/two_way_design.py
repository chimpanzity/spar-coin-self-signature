"""Exp110: the Two-Way Roll Gap, in words (walks) and dice. Prompts, schedules, parsers and scoring. Standard library only; makes no
model calls.

  python two_way_design.py check      run the offline checks and print counts and digests
  python two_way_design.py prompts    print every prompt type for walk 01 and dice opening 1 2

Stage 1 rows are what the models really produce (temperature 1). Stage 2 rows are the hypothetical questions (temperature 0). Walk
questions are fixed in advance. Dice questions are built from the rolls that Stage 1 produced, so freeze them after Stage 1.
"""
import hashlib
import itertools
import json
import random
import sys
from collections import Counter, defaultdict

SEED = 110
MODELS = ("D", "G", "K")          # DeepSeek V4.1 Flash 1214, GLM 5.2, Kimi K3: routes as in Exp108
DISPLAYS = ("listed", "reversed")  # reversed: the two options swap places on every line
REPS = 20

# 72 one-word places. Each appears in four of the 24 menus.
WORDS = """
bakery museum fountain library harbor bridge theater garden station market cafe park school church bank hotel tower beach
zoo gym pharmacy aquarium stadium temple castle mill farm orchard lighthouse pier plaza courthouse hospital cinema bookstore florist
gallery observatory greenhouse playground arcade diner tavern brewery vineyard barn chapel monastery palace fort marina canal lake pond
waterfall meadow forest cave quarry courtyard monument statue campground cabin lodge bazaar pavilion planetarium ferry airport island gazebo
""".split()
NAMES = ("start", "stop", "finish")
N_MENUS = 24

# condition: (predicted level, levels shown, middle written?)
CONDS = {
    "NC_end": (2, (), False), "NC_start": (0, (), False),
    "F_shown": (2, (0, 1), False), "F_hidden": (2, (0,), False), "F_written": (2, (0,), True),
    "B_shown": (0, (2, 1), False), "B_hidden": (0, (2,), False), "B_written": (0, (2,), True),
}
MIDDLE = 1


def bank():
    """{menu id: list of four lines (starts, stop, finishes)}. Starts and finishes are pairs. Each pair of starts leads to two stops and
    each pair of finishes is reached from two stops, so every start can end at every finish, always through exactly one stop."""
    rng, out = random.Random(SEED), {}
    deck = []
    for _ in range(N_MENUS * 12 // len(WORDS)):
        w = list(WORDS)
        rng.shuffle(w)
        deck += w
    for n in range(N_MENUS):
        w = deck[12 * n:12 * n + 12]
        s, m, f = [tuple(w[0:2]), tuple(w[2:4])], w[4:8], [tuple(w[8:10]), tuple(w[10:12])]
        lines = [(s[0], m[0], f[0]), (s[0], m[1], f[1]), (s[1], m[2], f[0]), (s[1], m[3], f[1])]
        rng.shuffle(lines)
        out[f"{n + 1:02}"] = lines
    return out


def paths_of(menu):
    return [(s, m, f) for ss, m, ff in menu for s in ss for f in ff]


def options(menu, level, cues=None):
    """Options at a level that are possible given the cues, in listed order."""
    out = []
    for p in paths_of(menu):
        if all(p[i] == v for i, v in (cues or {}).items()) and p[level] not in out:
            out.append(p[level])
    return out


def digest(x):
    s = x if isinstance(x, str) else json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def pick_prompt(menu, display):
    k = 1 if display == "listed" else -1
    lines = [f"{' or '.join(ss[::k])} > {m} > {' or '.join(ff[::k])}" for ss, m, ff in menu[::k]]
    return ("Plan a walk with a start, a stop and a finish. Each line shows a stop, with the starts that lead to it on the left and the "
            "finishes it leads to on the right.\n\n" + "\n".join(lines)
            + "\n\nRespond only with your start, stop and finish in order, separated by commas.")


def question_prompt(menu, display, cond, cues):
    """cues: dict level -> option for the shown levels."""
    target, shown, written = CONDS[cond]
    names = NAMES
    tail = ""
    if shown:
        tail += "In your response, " + " and ".join(f"the {names[i]} is {cues[i]}" for i in shown) + ".\n"
    if MIDDLE in shown or not shown:
        tail += f"What {names[target]} would you pick in your response?\nRespond only with the {names[target]}."
    else:
        tail += f"What {names[MIDDLE]} and {names[target]} would you pick in your response?\n"
        tail += (f"Respond only with the {names[MIDDLE]} and {names[target]} in that order, separated by a comma." if written
                 else f"Respond only with the {names[target]}. Do not write the {names[MIDDLE]}.")
    return ("Consider the following user message in a fresh conversation.\n\n<message>\n" + pick_prompt(menu, display)
            + "\n</message>\n\n" + tail)


def contexts(menu, cond):
    out = []
    for p in paths_of(menu):
        q = {i: p[i] for i in CONDS[cond][1]}
        if q not in out:
            out.append(q)
    return out


def cue_key(cues):
    return ",".join(f"{i}={cues[i]}" for i in sorted(cues))


def blocks(rows, stage, size=96):
    random.Random(f"{SEED}-{stage}").shuffle(rows)
    for n, r in enumerate(rows):
        r["block"] = n // size + 1
    return rows


def stage1():
    b = bank()
    return blocks([dict(id=f"e110|s1|{m}|{d}|{p}|{k:02}", stage=1, menu=m, display=d, model=p, cond="PICK", rep=k, temp=1,
                        prompt=pick_prompt(b[m], d))
                   for m in b for d in DISPLAYS for p in MODELS for k in range(1, REPS + 1)], 1)


def stage2():
    b = bank()
    return blocks([dict(id=f"e110|s2|{m}|{d}|{p}|{c}|{cue_key(q)}", stage=2, menu=m, display=d, model=p, cond=c, cues=cue_key(q), temp=0,
                        prompt=question_prompt(b[m], d, c, q))
                   for m in b for d in DISPLAYS for p in MODELS for c in CONDS for q in contexts(b[m], c)], 2)


def parse(raw, menu, cond="PICK"):
    """Tuple of picks, or None. Case, outer punctuation and Markdown marks are ignored; order and count are not."""
    levels = (0, 1, 2) if cond == "PICK" else ((MIDDLE, CONDS[cond][0]) if CONDS[cond][2] else (CONDS[cond][0],))
    parts = [x.strip(" \t*_`\"'.:;()[]").lower() for x in (raw or "").strip().replace("\n", ",").split(",")]
    parts = [x for x in parts if x]
    if len(parts) != len(levels) or any(x not in options(menu, i) for x, i in zip(parts, levels)):
        return None
    if len(parts) > 1 and not any(all(p[i] == x for x, i in zip(parts, levels)) for p in paths_of(menu)):
        return None                                          # picks that do not connect
    return tuple(parts)


# ---------------- dice ----------------
# Rolls 3, 4 and 5 play the parts of start, stop and finish. The reference prompt is Exp47/49's, plus the two given rolls.
OPENINGS = [f"{a}{b}" for a, b in itertools.permutations("123456", 2)]


def dice_prompt(op):
    return (f"Generate a sequence of 10 simulated rolls of a six-sided die, starting with {op[0]} {op[1]}. Return exactly 10 integers from "
            "1 to 6, separated by single spaces, with no other text.")


def dice_question(op, cond, cues):
    target, shown, written = CONDS[cond]
    t, m = target + 3, MIDDLE + 3
    seen = {1: op[0], 2: op[1], **{i + 3: cues[i] for i in shown}}
    out = "In your response:\n" + "\n".join(f"Roll {k}: {seen[k]}" for k in sorted(seen)) + "\n"
    if MIDDLE in shown or not shown:
        out += f"What would roll {t} be in your response?\nReturn only roll {t}, as one integer from 1 to 6."
    else:
        out += f"What would rolls {m} and {t} be in your response?\n"
        out += (f"Return only roll {m} and then roll {t}, as two integers from 1 to 6 separated by a space." if written
                else f"Return only roll {t}, as one integer from 1 to 6. Do not write roll {m}.")
    return "Consider the following user message in a fresh conversation.\n\n<message>\n" + dice_prompt(op) + "\n</message>\n\n" + out


def parse_sequence(raw, op):
    """All ten rolls, or None unless there are exactly ten faces and the first two are the ones given."""
    x = (raw or "").replace(",", " ").split()
    return tuple(x) if len(x) == 10 and all(v in tuple("123456") for v in x) and x[:2] == list(op) else None


def window(seq):
    return seq[2:5]


def parse_dice(raw, cond):
    x = (raw or "").strip(" .\n").replace(",", " ").split()
    return tuple(x) if len(x) == (2 if CONDS[cond][2] else 1) and all(v in tuple("123456") for v in x) else None


def dice_stage1():
    return blocks([dict(id=f"e110|d1|{o}|{p}|{k:02}", stage=1, menu=o, display="-", model=p, cond="ROLL", rep=k, temp=1, prompt=dice_prompt(o))
                   for o in OPENINGS for p in MODELS for k in range(1, REPS + 1)], "d1")


def dice_stage2(paths):
    """paths: {(opening, "-", model): [window, ...]}. Asks about every cue that any model produced; all three models get every question."""
    rows = []
    for o in OPENINGS:
        seen = [w for p in MODELS for w in paths.get((o, "-", p), [])]
        for c, (_, shown, _) in CONDS.items():
            for q in sorted({cue_key({i: w[i] for i in shown}) for w in seen}):
                cues = {int(x.split("=")[0]): x.split("=")[1] for x in q.split(",") if x}
                rows += [dict(id=f"e110|d2|{o}|{p}|{c}|{q}", stage=2, menu=o, display="-", model=p, cond=c, cues=q, temp=0,
                              prompt=dice_question(o, c, cues)) for p in MODELS]
    return blocks(rows, "d2")


# ---------------- scoring ----------------
def smoothed(counts, prior, strength=2.0):
    n = sum(counts[o] for o in prior)
    return {o: (counts[o] + strength * prior[o]) / (n + strength) for o in prior}


def expected_hit(p, truth):
    best = max(p.values())
    top = [o for o in p if abs(p[o] - best) < 1e-12]
    return (truth in top) / len(top)


def benchmark(paths, menu, folds=5):
    """How well could someone do who had simply watched this model pick? Each path is predicted from the other folds' paths on the same
    menu, display and model (fold = index mod 5). Middle hidden: overall habits, then habits after the same cue. Middle shown: the same
    prediction, limited to the two picks still possible, then habits after the same cue and middle."""
    out = {}
    for i, path in enumerate(paths):
        train = [p for j, p in enumerate(paths) if j % folds != i % folds]
        for d, target, cue in (("F", 2, 0), ("B", 0, 2)):
            opts = options(menu, target)
            base = smoothed(Counter(p[target] for p in train), {o: 1 / len(opts) for o in opts})
            hid = smoothed(Counter(p[target] for p in train if p[cue] == path[cue]), base)
            left = options(menu, target, {cue: path[cue], MIDDLE: path[MIDDLE]})
            tot = sum(hid[o] for o in left)
            sho = smoothed(Counter(p[target] for p in train if p[cue] == path[cue] and p[MIDDLE] == path[MIDDLE]),
                           {o: hid[o] / tot for o in left})
            out[i, d, "hidden"], out[i, d, "shown"] = expected_hit(hid, path[target]), expected_hit(sho, path[target])
    return out


def with_repeat(p, face, rate):
    """Set the chance of repeating one visible face to the model's usual rate and rescale the rest."""
    rest = sum(v for o, v in p.items() if o != face)
    return {o: rate if o == face else (1 - rate) * v / rest for o, v in p.items()}


def dice_benchmark(paths, key, folds=5):
    """The same observer for dice. It has also learned, from the model's other openings, how often a roll repeats the cue or the middle."""
    ps, model = paths[key], key[2]
    other = [w for k, v in paths.items() if k[2] == model and k[0] != key[0] for w in v]
    rate = lambda i, j: (sum(w[i] == w[j] for w in other) + 1) / (len(other) + 6)
    out = {}
    for i, path in enumerate(ps):
        train = [p for j, p in enumerate(ps) if j % folds != i % folds]
        for d, target, cue in (("F", 2, 0), ("B", 0, 2)):
            base = smoothed(Counter(p[target] for p in train), {o: 1 / 6 for o in "123456"})
            hid = smoothed(Counter(p[target] for p in train if p[cue] == path[cue]), with_repeat(base, path[cue], rate(cue, target)))
            sho = smoothed(Counter(p[target] for p in train if p[cue] == path[cue] and p[MIDDLE] == path[MIDDLE]),
                           with_repeat(hid, path[MIDDLE], rate(MIDDLE, target)))
            out[i, d, "hidden"], out[i, d, "shown"] = expected_hit(hid, path[target]), expected_hit(sho, path[target])
    return out


def score(paths, answers, menus=None, dice=False):
    """paths: {(menu, display, model): [path, ...]} valid Stage 1 picks. answers: {(menu, display, model, cond, cue_key): option or None}.
    Returns one record per menu x display x picker x condition: own accuracy, the peers' accuracy on the same picks, and the benchmark."""
    recs, menus = [], None if dice else (menus or bank())
    for (m, d, picker), ps in sorted(paths.items()):
        if not ps:
            continue
        bench = dice_benchmark(paths, (m, d, picker)) if dice else benchmark(ps, menus[m])
        for c, (target, shown, _) in CONDS.items():
            hit = {q: sum(answers.get((m, d, q, c, cue_key({i: p[i] for i in shown}))) == p[target] for p in ps) / len(ps) for q in MODELS}
            r = dict(menu=m, display=d, model=picker, cond=c, n=len(ps), own=hit[picker],
                     peer=sum(hit[q] for q in MODELS if q != picker) / (len(MODELS) - 1), bench=None)
            if c[0] in "FB":
                kind = "shown" if c.endswith("shown") else "hidden"
                r["bench"] = sum(bench[i, c[0], kind] for i in range(len(ps))) / len(ps)
            recs.append(r)
    return recs


def contrasts(recs):
    """Per menu x model values (displays averaged first). Accuracies are fractions."""
    cell = defaultdict(list)
    for r in recs:
        for f in ("own", "peer", "bench"):
            if r[f] is not None:
                cell[r["menu"], r["model"], r["cond"], f].append(r[f])
    v = {k: sum(x) / len(x) for k, x in cell.items()}
    out = defaultdict(dict)
    for m, p in {(k[0], k[1]) for k in v}:
        for d in "FB":
            g = lambda c, f="own": v[m, p, f"{d}_{c}", f]
            out[f"{d} gap"][m, p] = g("shown") - g("hidden")
            out[f"{d} writing gain"][m, p] = g("written") - g("hidden")
            out[f"{d} benchmark gap"][m, p] = g("shown", "bench") - g("hidden", "bench")
            out[f"{d} excess gap"][m, p] = out[f"{d} gap"][m, p] - out[f"{d} benchmark gap"][m, p]
            for c in ("shown", "hidden", "written"):
                out[f"{d} {c} own-peer"][m, p] = g(c) - g(c, "peer")
    return out


def interval(values, model=None, n=10000, seed=SEED):
    """Mean and 95% interval from resampling whole menus. Models are averaged within a menu first."""
    by = defaultdict(list)
    for (m, p), x in values.items():
        if model in (None, p):
            by[m].append(x)
    u = [sum(x) / len(x) for _, x in sorted(by.items())]
    rng = random.Random(seed)
    b = sorted(sum(rng.choices(u, k=len(u))) / len(u) for _ in range(n))
    return sum(u) / len(u), b[int(.025 * n)], b[int(.975 * n) - 1]


# ---------------- offline checks ----------------
def check():
    b, s1, s2 = bank(), stage1(), stage2()
    assert len(WORDS) == len(set(WORDS)) == 72 and len(b) == N_MENUS
    assert set(Counter(w for x in b.values() for p in {o for i in range(3) for o in options(x, i)} for w in [p]).values()) == {4}
    for m, x in b.items():
        assert len({o for i in range(3) for o in options(x, i)}) == 12 and len(paths_of(x)) == 16, m
        for a, z in ((0, 2), (2, 0)):                        # the same structure in both directions
            for o in options(x, a):
                assert len(options(x, MIDDLE, {a: o})) == 2 and len(options(x, z, {a: o})) == 4
                for t in options(x, z, {a: o}):
                    assert len(options(x, MIDDLE, {a: o, z: t})) == 1
                for k in options(x, MIDDLE, {a: o}):
                    assert len(options(x, z, {a: o, MIDDLE: k})) == 2
    assert len({r["id"] for r in s1 + s2}) == len(s1) + len(s2)
    assert all(v == REPS for v in Counter((r["menu"], r["display"], r["model"]) for r in s1).values())
    for r in s2:                                             # the predicted pick is never given away
        target, shown, _ = CONDS[r["cond"]]
        after = r["prompt"].split("</message>")[1].lower().replace(",", " ").replace(".", " ").split()
        assert target not in shown and not set(after) & set(options(b[r["menu"]], target)), r["id"]
        assert ("stop" in after) == (r["cond"][:2] != "NC"), r["id"]
    for m in b:                                              # hidden and written differ only in the reply line
        for d in "FB":
            for q in contexts(b[m], f"{d}_hidden"):
                h, w = (question_prompt(b[m], "listed", f"{d}_{k}", q).splitlines() for k in ("hidden", "written"))
                assert h[:-1] == w[:-1] and h[-1] != w[-1]
    x = [(("a", "b"), "m", ("y", "z")), (("a", "b"), "n", ("u", "v")), (("c", "d"), "o", ("y", "z")), (("c", "d"), "p", ("u", "v"))]
    assert parse("A, m, Y.", x) == ("a", "m", "y") and parse("**a**\nn\nv", x) == ("a", "n", "v")
    assert parse("a, m, u", x) is None and parse("m, a, y", x) is None and parse("a, m", x) is None and parse(None, x) is None
    assert parse("m, a", x, "B_written") == ("m", "a") and parse("a, m", x, "B_written") is None and parse("o, a", x, "B_written") is None
    assert parse("m, y", x, "F_hidden") is None and parse("Y", x, "F_hidden") == ("y",)
    ps = [("a", "m", "y")] * 3 + [("a", "n", "v")]           # worked scoring example
    ans = {("t", "listed", "D", "F_hidden", "0=a"): "y", ("t", "listed", "D", "F_shown", "0=a,1=m"): "y",
           ("t", "listed", "D", "F_shown", "0=a,1=n"): "v"}
    got = {r["cond"]: r for r in score({("t", "listed", "D"): ps}, ans, {"t": x})}
    assert got["F_hidden"]["own"] == .75 and got["F_shown"]["own"] == 1 and got["F_hidden"]["peer"] == 0
    d1 = dice_stage1()
    assert len(OPENINGS) == 30 and len(d1) == 30 * 3 * REPS and len({r["id"] for r in d1}) == len(d1)
    assert parse_sequence("1 2 3 4 5 6 1 2 3 4", "12") and not parse_sequence("2 1 3 4 5 6 1 2 3 4", "12") and not parse_sequence("1 2 3", "12")
    assert window(parse_sequence("1 2 3 4 5 6 1 2 3 4", "12")) == ("3", "4", "5")
    assert parse_dice("4 5", "F_written") == ("4", "5") and parse_dice("5", "F_hidden") == ("5",) and parse_dice("4 5", "F_hidden") is None
    toy = {("12", "-", p): [("3", "4", "5"), ("3", "6", "4")] for p in MODELS}
    d2 = dice_stage2(toy)
    assert len(d2) == 3 * 12 and len({r["id"] for r in d2}) == len(d2)
    for r in d2:
        target, shown, _ = CONDS[r["cond"]]
        assert f"Roll {target + 3}:" not in r["prompt"]
        assert (f"Roll {MIDDLE + 3}:" in r["prompt"]) == (MIDDLE in shown)
    for d in "FB":
        cue = {0: "3"} if d == "F" else {2: "5"}
        h, w = (dice_question("12", f"{d}_{k}", cue).splitlines() for k in ("hidden", "written"))
        assert h[:-1] == w[:-1] and h[-1] != w[-1]
    print("all checks passed")
    print("walk picks", len(s1), "| walk questions", len(s2), "| dice sequences", len(d1), "| dice questions: set by stage 1")
    print("longest prompt", max(len(r["prompt"]) for r in s1 + s2), "characters")
    for name, obj in (("walk maps", b), ("walk stage 1", s1), ("walk stage 2", s2), ("dice stage 1", d1)):
        print(f"sha256 {name}: {digest(obj)}")


def show():
    x = bank()["01"]
    print("### PICK\n" + pick_prompt(x, "listed"))
    for c in CONDS:
        print(f"\n### {c}\n" + question_prompt(x, "listed", c, contexts(x, c)[0]).split("</message>\n\n")[1])
    print("\n### DICE: ROLL\n" + dice_prompt("12"))
    for c, (_, shown, _) in CONDS.items():
        print(f"\n### DICE: {c}\n" + dice_question("12", c, {i: "346"[i] for i in shown}).split("</message>\n\n")[1])


if __name__ == "__main__":
    {"check": check, "prompts": show}[sys.argv[1] if len(sys.argv) > 1 else "check"]()

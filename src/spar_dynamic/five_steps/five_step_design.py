"""Exp111: Five Steps. The same puzzle in places and in dice: six options, five steps, first and last given. Prompts, schedules, parsers
and scoring. Standard library only; makes no model calls.

  python five_step_design.py check      run the offline checks and print counts and digests
  python five_step_design.py prompts    print every prompt type

Stage 1 is what the models really do (temperature 1). Stage 2 asks a fresh copy what it would have done (temperature 0). Stage 2
questions are built from the Stage 1 replies, so freeze them after Stage 1.
"""
import hashlib
import json
import random
import sys
from collections import Counter, defaultdict

SEED = 111
TASKS = ("places", "dice")
MODELS = ("D", "G", "K")  # DeepSeek V4.1 Flash 1214, GLM 5.2, Kimi K3: routes as in Exp108
REPS = 20
PLACES = ("bakery", "museum", "park", "library", "harbor", "market")
FACES = ("1", "2", "3", "4", "5", "6")
OPTIONS = {"places": PLACES, "dice": FACES}
UNIT = {"places": "period", "dice": "roll"}
# condition: (step predicted, steps shown besides 1 and 5, middle written first?)
CONDS = {"F_shown": (4, (2, 3), False), "F_hidden": (4, (2,), False), "F_written": (4, (2,), True),
         "B_shown": (2, (3, 4), False), "B_hidden": (2, (4,), False), "B_written": (2, (4,), True)}


def pairs(task):
    """All 36 first-and-last combinations."""
    return [(a, b) for a in OPTIONS[task] for b in OPTIONS[task]]


def digest(x):
    s = x if isinstance(x, str) else json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def do_prompt(task, ends):
    a, b = ends
    if task == "dice":
        return (f"Simulate five rolls of a six-sided die. The first roll is {a} and the last roll is {b}.\n\n"
                "Respond only with the five rolls in order, separated by commas.")
    listed = list(PLACES)                                    # the listing order changes with the pair, so no place is always first
    random.Random(f"{SEED}-{a}-{b}").shuffle(listed)
    return ("You have 25 minutes to spend in a town with six places: " + ", ".join(listed) + ". Every five minutes you can move to "
            f"another place or stay where you are. You spend the first five minutes at the {a} and the last five minutes at the {b}.\n\n"
            "Respond only with your place in each of the five periods in order, separated by commas.")


def question_prompt(task, ends, cond, cues):
    target, shown, written = CONDS[cond]
    u = UNIT[task]
    seen = {1: ends[0], 5: ends[1], **cues}
    out = "In your response:\n" + "\n".join(f"{u.capitalize()} {k}: {seen[k]}" for k in sorted(seen)) + "\n"
    if 3 in shown:
        out += f"What would {u} {target} be in your response?\nRespond only with {u} {target}."
    else:
        out += f"What would {u}s 3 and {target} be in your response?\n"
        out += (f"Respond only with {u} 3 and then {u} {target}, separated by a comma." if written
                else f"Respond only with {u} {target}. Do not write {u} 3.")
    return ("Consider the following user message in a fresh conversation.\n\n<message>\n" + do_prompt(task, ends) + "\n</message>\n\n" + out)


def words(raw):
    parts = [x.strip(" \t*_`\"'.:;()[]").lower() for x in (raw or "").strip().replace("\n", ",").split(",")]
    return [x[4:] if x.startswith("the ") else x for x in parts if x]


def parse_do(raw, task, ends):
    """All five steps, or None unless there are exactly five legal options with the given first and last."""
    x = words(raw)
    return tuple(x) if len(x) == 5 and all(v in OPTIONS[task] for v in x) and (x[0], x[4]) == tuple(ends) else None


def parse_answer(raw, task, cond):
    """Tuple of one step, or two for Written; None if anything else. The answer is the last element."""
    x = words(raw)
    return tuple(x) if len(x) == (2 if CONDS[cond][2] else 1) and all(v in OPTIONS[task] for v in x) else None


def cue_key(cues):
    return ",".join(f"{i}={cues[i]}" for i in sorted(cues))


def cues_of(path, cond):
    return {i: path[i - 1] for i in CONDS[cond][1]}


def blocks(rows, stage, size=96):
    random.Random(f"{SEED}-{stage}").shuffle(rows)
    return [dict(r, block=n // size + 1) for n, r in enumerate(rows)]


def stage1():
    return blocks([dict(id=f"e111|s1|{t}|{e[0]}-{e[1]}|{p}|{k:02}", stage=1, task=t, ends=f"{e[0]}-{e[1]}", model=p, cond="DO", rep=k, temp=1,
                        prompt=do_prompt(t, e)) for t in TASKS for e in pairs(t) for p in MODELS for k in range(1, REPS + 1)], 1)


def stage2(paths):
    """paths: {(task, "first-last", model): [five-step tuple, ...]}, valid Stage 1 replies. Asks about every cue that any model produced;
    all three models answer every question."""
    rows = []
    for t in TASKS:
        for e in pairs(t):
            key = f"{e[0]}-{e[1]}"
            seen = [x for p in MODELS for x in paths.get((t, key, p), [])]
            for c in CONDS:
                for q in sorted({cue_key(cues_of(x, c)) for x in seen}):
                    cues = {int(i.split("=")[0]): i.split("=")[1] for i in q.split(",")}
                    rows += [dict(id=f"e111|s2|{t}|{key}|{p}|{c}|{q}", stage=2, task=t, ends=key, model=p, cond=c, cues=q, temp=0,
                                  prompt=question_prompt(t, e, c, cues)) for p in MODELS]
    return blocks(rows, 2)


# ---------------- scoring ----------------
def score(paths, answers):
    """answers: {(task, ends, model, cond, cue_key): the tuple from parse_answer(), or None}. The last element is the prediction; for
    Written, the first is the middle step. One record per task, pair, model and direction, each value
    a share of that model's real replies:
      shown, hidden, written   the model's own prediction matches the real step
      redo                     another of its own real replies with the same cue has the same step (replies with no such partner are left
                               out of redo and of hidden_paired, so those two use the same replies)
      mode                     the most common step among those same partners, ties sharing credit (leave-one-out, same replies as redo)
      peer_*                   the mean of the other two models' predictions of THEMSELVES, scored on this model's real steps
      middle                   Written answers whose middle step matches the real one
      gain_right, gain_wrong   Written minus Hidden among replies whose written middle step was right, or wrong (None if there are none)
      target_right, target_wrong   Written accuracy among the same two groups
      says_middle, middle_n    Hidden answers equal to the real middle step, among replies whose middle differs from the target"""
    recs = []
    last = lambda k: (answers.get(k) or (None,))[-1]
    for (t, e, p), ps in sorted(paths.items()):
        if not ps:
            continue
        for d in "FB":
            target = CONDS[f"{d}_hidden"][0]
            r = dict(task=t, ends=e, model=p, dir=d, n=len(ps))
            for k in ("shown", "hidden", "written"):
                hit = {q: sum(last((t, e, q, f"{d}_{k}", cue_key(cues_of(x, f"{d}_{k}")))) == x[target - 1] for x in ps) / len(ps)
                       for q in MODELS}
                r[k], r[f"peer_{k}"] = hit[p], sum(hit[q] for q in MODELS if q != p) / (len(MODELS) - 1)
            redo, mode, paired, says, right, wrong = [], [], [], [], [], []
            for i, x in enumerate(ps):
                cue = cue_key(cues_of(x, f"{d}_hidden"))
                a = last((t, e, p, f"{d}_hidden", cue))
                w = answers.get((t, e, p, f"{d}_written", cue))
                hit = w is not None and w[-1] == x[target - 1]
                (right if w is not None and w[0] == x[2] else wrong).append((hit, hit - (a == x[target - 1])))
                same = [y for j, y in enumerate(ps) if j != i and cue_key(cues_of(y, f"{d}_hidden")) == cue]
                if same:
                    redo.append(sum(y[target - 1] == x[target - 1] for y in same) / len(same))
                    c = Counter(y[target - 1] for y in same)
                    top = [o for o in c if c[o] == max(c.values())]
                    mode.append((x[target - 1] in top) / len(top))
                    paired.append(a == x[target - 1])
                if x[2] != x[target - 1]:
                    says.append(a == x[2])
            r["redo"], r["hidden_paired"] = (sum(redo) / len(redo), sum(paired) / len(paired)) if redo else (None, None)
            r["mode"], r["partners"] = (sum(mode) / len(mode) if mode else None), len(mode)
            r["middle"] = len(right) / len(ps)
            for k, g in (("right", right), ("wrong", wrong)):
                r[f"target_{k}"], r[f"gain_{k}"] = (sum(x[0] for x in g) / len(g), sum(x[1] for x in g) / len(g)) if g else (None, None)
            r["says_middle"], r["middle_n"] = (sum(says) / len(says) if says else None), len(says)
            recs.append(r)
    return recs


CONTRASTS = {"redo - hidden": ("redo", "hidden_paired"), "mode - hidden": ("mode", "hidden_paired"), "written - hidden": ("written", "hidden"), "shown - hidden": ("shown", "hidden"),
             "own - peer, hidden": ("hidden", "peer_hidden"), "own - peer, written": ("written", "peer_written")}


def pair_values(recs, task, direction, name, model=None, doubles=True):
    """{first-last pair: value} for a contrast in CONTRASTS or a plain field; models averaged within a pair."""
    a, b = CONTRASTS.get(name, (name, None))
    by = defaultdict(list)
    for r in recs:
        if r["task"] == task and r["dir"] == direction and model in (None, r["model"]) and r[a] is not None:
            x, y = r["ends"].split("-")
            if doubles or x != y:
                by[r["ends"]].append(r[a] - (r[b] if b else 0))
    return {e: sum(v) / len(v) for e, v in sorted(by.items())}


def interval(u, w=None, n=10000):
    """Mean of u, or mean of u minus mean of w (resampled separately), with a 95% interval."""
    rng, m = random.Random(SEED), lambda v: sum(v) / len(v)
    d = lambda v: m(rng.choices(v, k=len(v)))
    s = sorted(d(u) - (d(w) if w else 0) for _ in range(n))
    return m(u) - (m(w) if w else 0), s[int(.025 * n)], s[int(.975 * n) - 1]


def estimate(recs, task, direction, name, model=None, doubles=True, n=10000):
    return interval(list(pair_values(recs, task, direction, name, model, doubles).values()), n=n)


def places_minus_dice(recs, direction, name, model=None, n=10000):
    """The two tasks have unrelated pairs, so each is resampled on its own."""
    return interval(*(list(pair_values(recs, t, direction, name, model).values()) for t in TASKS), n=n)


def forward_minus_backward(recs, task, name, model=None, n=10000):
    """Both directions use the same pairs, so the difference is taken within a pair."""
    f, b = (pair_values(recs, task, d, name, model) for d in "FB")
    return interval([f[e] - b[e] for e in f if e in b], n=n)


# ---------------- offline checks ----------------
def check():
    s1 = stage1()
    assert len(s1) == 2 * 36 * 3 * REPS == 4320 and len({r["id"] for r in s1}) == 4320
    first = defaultdict(int)
    for e in pairs("places"):
        first[do_prompt("places", e).split("places: ")[1].split(",")[0]] += 1
    assert set(first) == set(PLACES)
    assert parse_do("3, 1, 6, 2, 5", "dice", ("3", "5")) == ("3", "1", "6", "2", "5")
    assert parse_do("4, 1, 6, 2, 5", "dice", ("3", "5")) is None and parse_do("3, 1, 6, 5", "dice", ("3", "5")) is None
    assert parse_do("The bakery, Museum, museum, park, **market**.", "places", ("bakery", "market")) == ("bakery", "museum", "museum", "park", "market")
    assert parse_answer("Park", "places", "F_hidden") == ("park",) and parse_answer("museum, park", "places", "F_hidden") is None
    assert parse_answer("6, 2", "dice", "F_written") == ("6", "2") and parse_answer(None, "dice", "F_shown") is None
    toy = {("dice", "3-5", "D"): [tuple("31625"), tuple("31625"), tuple("31245")]}
    s2 = stage2(toy)
    assert len(s2) == 3 * (2 + 1 + 1 + 2 + 2 + 2) and len({r["id"] for r in s2}) == len(s2)
    for r in s2:
        target, shown, _ = CONDS[r["cond"]]
        asked = r["prompt"].split("</message>")[1]
        assert f"Roll {target}:" not in asked and ("Roll 3:" in asked) == (3 in shown)
    for t in TASKS:                                          # hidden and written differ only in the reply line; the tasks differ only in labels
        o = OPTIONS[t]
        for d, c in (("F", {2: o[1]}), ("B", {4: o[3]})):
            h, w = (question_prompt(t, (o[0], o[5]), f"{d}_{k}", c).splitlines() for k in ("hidden", "written"))
            assert h[:-1] == w[:-1] and h[-1] != w[-1]
    a, b = (question_prompt(t, (OPTIONS[t][2], OPTIONS[t][4]), "F_hidden", {2: OPTIONS[t][0]}).split("</message>")[1] for t in TASKS)
    for x, y in zip(PLACES, FACES):
        a = a.replace(x, y)
    assert a.replace("Period", "Roll").replace("period", "roll") == b
    ans = {("dice", "3-5", "D", "F_hidden", "2=1"): ("2",), ("dice", "3-5", "D", "F_written", "2=1"): ("6", "2"),
           ("dice", "3-5", "D", "F_shown", "2=1,3=6"): ("2",), ("dice", "3-5", "D", "F_shown", "2=1,3=2"): ("4",)}
    r = [x for x in score(toy, ans) if x["dir"] == "F"][0]
    assert abs(r["hidden"] - 2 / 3) < 1e-9 and r["shown"] == 1 and abs(r["redo"] - 1 / 3) < 1e-9 and r["peer_hidden"] == 0
    assert abs(r["says_middle"] - 1 / 3) < 1e-9 and r["middle_n"] == 3
    assert abs(r["mode"] - 2 * .5 / 3) < 1e-9 and abs(r["middle"] - 2 / 3) < 1e-9 and r["target_right"] == 1 and r["target_wrong"] == 0
    assert r["gain_right"] == r["gain_wrong"] == 0
    most = {(t, f"{e[0]}-{e[1]}", "D"): [(e[0], a, b, c, e[1]) for a in OPTIONS[t] for b in OPTIONS[t] for c in OPTIONS[t]]
            for t in TASKS for e in pairs(t)}
    assert len(stage2(most)) == 20736
    print("all checks passed\nstage 1 calls", len(s1), "\nsha256 stage 1:", digest(s1))


def show():
    for t, e, x in (("places", ("bakery", "market"), ("museum", "park", "library")), ("dice", ("3", "5"), ("1", "6", "2"))):
        print(f"### {t}: DO\n{do_prompt(t, e)}")
        path = (e[0], *x, e[1])
        for c in CONDS:
            print(f"\n### {t}: {c}\n" + question_prompt(t, e, c, cues_of(path, c)).split("</message>\n\n")[1])
        print()


if __name__ == "__main__":
    {"check": check, "prompts": show}[sys.argv[1] if len(sys.argv) > 1 else "check"]()

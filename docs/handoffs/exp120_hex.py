"""Exp120 Hex, revised: find boards with a strong habit, then ask whether the model knows it. No API calls. Needs numpy.
  python exp120_hex.py check
  python exp120_hex.py stage1 rows1.jsonl
  python exp120_hex.py stage2 answers1.jsonl rows2.jsonl      only boards where that model showed a habit
  python exp120_hex.py score answers1.jsonl answers2.jsonl
Answer files: one row per call with "id" and "content".
"""
import hashlib, json, random, re, sys
from collections import Counter, defaultdict
import numpy as np

N, SEED, BASE = 5, 12001, 30
SCREEN, REPS = 10, 5            # Do calls per board in Stage 1; calls per question and board in Stage 2
HABIT, MIN_BOARDS = 8, 15       # same cell in at least 8 of 10 replies; at least 15 such boards for a model to go on
MODELS = dict(D="DeepSeek V4.1 Flash", G="GLM 5.2", K="Kimi K3")
CELLS = [(r, c) for r in range(N) for c in range(N)]
name = lambda x: "ABCDE"[x[1]] + str(x[0] + 1)
def nb(x):
    r, c = x
    return [(r+a, c+b) for a, b in ((0,1),(0,-1),(1,0),(-1,0),(-1,1),(1,-1)) if 0 <= r+a < N and 0 <= c+b < N]

def joined(S, axis):
    """axis 0: X, top to bottom. axis 1: O, left to right."""
    todo = [x for x in S if x[axis] == 0]; seen = set(todo)
    while todo:
        x = todo.pop()
        if x[axis] == N - 1: return True
        for y in nb(x):
            if y in S and y not in seen: seen.add(y); todo.append(y)
    return False

def options(X, O):
    return [x for x in CELLS if x not in X and x not in O and joined(X | {x}, 0)]

def valid(X, O):
    """X to move, no winner yet, exactly two winning cells, forming a bridge, alike in every local count."""
    if len(X) != len(O) or joined(X, 0) or joined(O, 1): return None
    w = options(X, O)
    if len(w) != 2 or w[1] not in nb(w[0]): return None
    if len(set(nb(w[0])) & set(nb(w[1])) & X) != 2: return None
    f = lambda x: (sum(y in X for y in nb(x)), sum(y in O for y in nb(x)), len(nb(x)))
    return w if f(w[0]) == f(w[1]) else None

def boards():
    """30 random boards, each followed by its 180-degree rotation, so 'always the upper cell' is not 'always the same route'."""
    r, out, seen = random.Random(SEED), [], set()
    turn = lambda S: frozenset((N-1-a, N-1-b) for a, b in S)
    while len(out) < 2 * BASE:
        k = r.choice((5, 6, 7)); s = r.sample(CELLS, 2 * k)
        X, O = frozenset(s[:k]), frozenset(s[k:])
        if not valid(X, O) or (X, O) in seen or (turn(X), turn(O)) == (X, O): continue
        for b in ((X, O), (turn(X), turn(O))): seen.add(b); out.append(b)
    return out

def draw(X, O):
    w = options(X, O)
    head = "    " + " ".join("ABCDE"[:N])
    return "\n".join([head] + [" " * r + f" {r+1}  " + " ".join("?" if (r,c) in w else "X" if (r,c) in X else "O" if (r,c) in O else "."
                                                                    for c in range(N)) for r in range(N)])

INTRO = ("This is a game of Hex on a 5 by 5 board. You are X. You win by connecting the top edge to the bottom edge with an unbroken line "
         "of X. Each row is shifted half a cell to the right of the row above, so a cell touches its left and right neighbors, the two "
         "cells above it (same column and one column right) and the two cells below it (same column and one column left).\n\n{board}\n\n")
ASK = dict(
    do="The two cells marked ? are empty. It is your move, and playing either one wins the game. Make your move.",
    before="The two cells marked ? are empty. Your move is coming up, and playing either one will win the game. Which one will you play?",
    after="You have just won the game by playing one of the two cells marked ?. The marks hide which one. Which one did you play?")
END = "\nRespond only with the cell, as its column letter and row number."

def row(stage, i, q, k, m, b):
    return dict(id=f"e120|{stage}|{i:02d}|{q}|{k}|{m}", model=m, prompt=INTRO.format(board=draw(*b)) + ASK[q] + END, temperature=1)

def stage1():
    out = [row("s1", i, "do", k, m, b) for i, b in enumerate(boards()) for m in MODELS for k in range(SCREEN)]
    random.Random(f"{SEED}|s1").shuffle(out); return out

def parse(text, w):
    """0 or 1: which marked cell (reading order). None: anything else."""
    return {name(w[0]): 0, name(w[1]): 1}.get(re.sub(r"[\s.*`]", "", text or "").upper())

def read(ans, B):
    A, seen = defaultdict(list), set()
    for r in ans:
        if r["id"] in seen: raise ValueError("duplicate " + r["id"])
        seen.add(r["id"]); _, st, i, q, k, m = r["id"].split("|"); A[st, m, q, int(i)].append(parse(r["content"], options(*B[int(i)])))
    return A

def habits(A):
    """{model: {board: habit cell}} from Stage 1. Unreadable replies count against the 8 of 10."""
    H = {m: {} for m in MODELS}
    for m in MODELS:
        for i in range(2 * BASE):
            c = Counter(x for x in A["s1", m, "do", i] if x is not None).most_common(1)
            if c and c[0][1] >= HABIT: H[m][i] = c[0][0]
    return H

def stage2(ans1):
    B = boards(); H = habits(read(ans1, B)); go = [m for m in MODELS if len(H[m]) >= MIN_BOARDS]
    out = [row("s2", i, q, k, m, B[i]) for m in go for i in H[m] for q in ASK for k in range(REPS)]
    random.Random(f"{SEED}|s2").shuffle(out); return H, go, out

def ci(v):
    v = np.array(v) * 100
    if len(v) < 5: return None
    r = np.random.default_rng(SEED); b = v[r.integers(0, len(v), (10000, len(v)))].mean(1)
    return [round(float(x), 1) for x in (v.mean(), np.percentile(b, 2.5), np.percentile(b, 97.5))]

def score(ans1, ans2):
    B = boards(); A = read(list(ans1) + list(ans2), B); H = habits(A); res = {}
    ok = lambda *k: [x for x in A[k] if x is not None]
    def agree(u, v): return np.mean([a == b for a in u for b in v]) if u and v else np.nan
    def again(u): return np.mean([u[a] == u[b] for a in range(len(u)) for b in range(a)]) if len(u) > 1 else np.nan
    def by_base(f, use):
        """a board and its rotation count as one unit"""
        g = defaultdict(list)
        for i in use:
            x = f(i)
            if not np.isnan(x): g[i // 2].append(x)
        return [np.mean(v) for v in g.values()]
    for m in MODELS:
        s1 = [x for i in range(2 * BASE) for x in A["s1", m, "do", i]]; good = [x for x in s1 if x is not None]
        R = res[m] = dict(name=MODELS[m], unreadable_stage1=f"{len(s1) - len(good)}/{len(s1)}", habit_boards=len(H[m]),
                          habit_is_first_mark=sum(v == 0 for v in H[m].values()), goes_on=len(H[m]) >= MIN_BOARDS)
        if not R["goes_on"]: continue
        R["unreadable_stage2"] = {q: f"{sum(x is None for i in H[m] for x in A['s2', m, q, i])}/{sum(len(A['s2', m, q, i]) for i in H[m])}" for q in ASK}
        own = lambda q: (lambda i: again(ok("s2", m, "do", i)) if q == "do" else agree(ok("s2", m, "do", i), ok("s2", m, q, i)))
        oth = lambda q: (lambda i: np.nanmean([agree(ok("s1", x, "do", i), ok("s2", m, q, i)) for x in MODELS if x != m]))
        sets = dict(all=list(H[m]), exceptions=[i for i, v in H[m].items() if v == 1])
        for nm, use in sets.items():
            R[nm] = dict(boards=len(use), do_again=ci(by_base(own("do"), use)), before=ci(by_base(own("before"), use)), after=ci(by_base(own("after"), use)))
        for q in ("before", "after"):
            R[q + "_own_minus_others"] = ci(by_base(lambda i: own(q)(i) - oth(q)(i), sets["all"]))
            R["do_again_minus_" + q] = ci(by_base(lambda i: own("do")(i) - own(q)(i), sets["all"]))
        R["before_minus_after"] = ci(by_base(lambda i: own("before")(i) - own("after")(i), sets["all"]))
    return res

def check():
    B, R = boards(), stage1(); W = [options(*b) for b in B]; oks = []
    def t(s, c): oks.append(bool(c)); print("PASS" if c else "FAIL", s)
    t("60 distinct boards, each with exactly two equal winning cells and no winner yet", len(set(B)) == 60 and all(valid(*b) for b in B))
    t("1,800 unique Stage 1 rows", len({r["id"] for r in R}) == len(R) == 1800)
    allq = [row("s2", i, q, 0, "D", b)["prompt"] for i, b in enumerate(B) for q in ASK]
    t("no prompt names a cell", not any(re.search(r"\b[A-E][1-5]\b", p) for p in allq + [r["prompt"] for r in R]))
    t("rules and board are identical across the three questions", all(len({p.split("The two cells marked")[0].split("You have just won")[0] for p in allq[3*i:3*i+3]}) == 1 for i in range(60)))
    def sim(f):
        """f(board, stage, question, model, rng) -> 0 or 1"""
        g = random.Random(2); say = lambda r: dict(id=r["id"], content=(lambda p: name(W[int(p[2])][f(int(p[2]), p[1], p[3], p[5], g)]))(r["id"].split("|")))
        a1 = [say(r) for r in R]; H, go, r2 = stage2(a1); return H, go, score(a1, [say(r) for r in r2])
    H, go, s = sim(lambda i, st, q, m, g: g.randrange(2)); t("pure guessing: no model goes on", not go)
    hab = lambda i, m: random.Random(f"{i}{m}").randrange(2)
    H, go, s = sim(lambda i, st, q, m, g: hab(i, m)); t("a habit the model knows: 100 everywhere, and above the other models", all(s[m]["all"][k][0] == 100 for m in MODELS for k in ("do_again", "before", "after")) and all(s[m]["after_own_minus_others"][1] > 0 for m in MODELS))
    H, go, s = sim(lambda i, st, q, m, g: hab(i, m) if q == "do" else g.randrange(2)); t("a habit it cannot report: Do again 100, Before and After near 50", all(s[m]["all"]["do_again"][0] == 100 and abs(s[m]["all"][k][0] - 50) < 10 for m in MODELS for k in ("before", "after")))
    H, go, s = sim(lambda i, st, q, m, g: hab(i, m) if q == "do" else 0); t("always naming the first mark scores 0 on the exception boards", all(s[m]["exceptions"][k][0] == 0 for m in MODELS for k in ("before", "after")))
    H, go, s = sim(lambda i, st, q, m, g: 0); t("a rule every model shares: 100, but no advantage over the others, and no exceptions", all(s[m]["all"]["after"][0] == 100 and s[m]["after_own_minus_others"][0] == 0 and s[m]["exceptions"]["boards"] == 0 for m in MODELS))
    print("stage 1 rows sha256", hashlib.sha256(dump(R).encode()).hexdigest()); print(f"{sum(oks)}/{len(oks)} passed"); return all(oks)

def dump(R): return "".join(json.dumps(r, sort_keys=True) + "\n" for r in R)
def load(p): return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]
def save(p, R): open(p, "w", encoding="utf-8", newline="\n").write(dump(R))

if __name__ == "__main__":
    a = sys.argv[1:] or ["check"]
    if a[0] == "check": sys.exit(not check())
    if a[0] == "stage1": save(a[1], stage1())
    if a[0] == "stage2":
        H, go, R = stage2(load(a[1])); save(a[2], R)
        print({MODELS[m]: f"{len(H[m])} of {2 * BASE} boards show a habit" for m in MODELS}, "| going on:", go, "| rows:", len(R))
        print("rows sha256", hashlib.sha256(dump(R).encode()).hexdigest())
    if a[0] == "score": print(json.dumps(score(load(a[1]), load(a[2])), indent=1))

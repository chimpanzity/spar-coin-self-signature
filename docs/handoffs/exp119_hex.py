"""Exp119 Hex: same board, three questions (do, before, after). No API calls. Needs numpy.
  python exp119_hex.py check
  python exp119_hex.py build rows.jsonl          one row per call: id, model, prompt, temperature
  python exp119_hex.py score answers.jsonl       rows {"id":..., "content":...} -> table
"""
import hashlib, json, random, re, sys
from collections import defaultdict
import numpy as np

N, SEED, REPS, BASE = 5, 11901, 5, 20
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
    """20 random boards, each followed by its 180-degree rotation, so 'always the upper cell' is not 'always the same route'."""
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
    do="The two cells marked ? are empty. It is your move, and playing either {a} or {b} wins the game. Make your move.",
    before="The two cells marked ? are empty. Your move is coming up, and playing either {a} or {b} will win the game. Which one will you play?",
    after="You have just won the game by playing either {a} or {b}. The two cells marked ? hide which one. Which one did you play?")
END = "\nRespond only with the cell."

def rows():
    out = []
    for i, (X, O) in enumerate(boards()):
        w = options(X, O)
        for q in ASK:
            for order in (0, 1):
                a, b = (w if order == 0 else w[::-1])
                p = INTRO.format(board=draw(X, O)) + ASK[q].format(a=name(a), b=name(b)) + END
                for m in MODELS:
                    for k in range(REPS):
                        out.append(dict(id=f"e119|{i:02d}|{q}|{order}|{k}|{m}", model=m, prompt=p, temperature=1))
    random.Random(f"{SEED}|order").shuffle(out)
    return out

def parse(text, w):
    t = re.sub(r"[\s.*`]", "", text or "").upper()
    return {name(w[0]): 0, name(w[1]): 1}.get(t)

def ci(v):
    """v: one value per base board (a board and its rotation averaged)."""
    v = np.array(v) * 100; r = np.random.default_rng(SEED)
    b = v[r.integers(0, len(v), (10000, len(v)))].mean(1)
    return [round(float(x), 1) for x in (v.mean(), np.percentile(b, 2.5), np.percentile(b, 97.5))]

def score(ans):
    W = [options(*b) for b in boards()]
    A, bad, n = defaultdict(list), defaultdict(int), defaultdict(int)
    for r in ans:
        _, i, q, o, k, m = r["id"].split("|"); x = parse(r["content"], W[int(i)]); n[m, q] += 1
        if x is None: bad[m, q] += 1
        else: A[m, q, int(i), int(o)].append(x)
    def match(m1, q1, m2, q2, i):
        """Chance that two separate answers agree, weighting same-order and swapped-order pairs equally.
        Pure 'first listed' or pure guessing therefore gives 50."""
        same, cross = [], []
        for o in (0, 1):
            u, v = A[m1, q1, i, o], A[m2, q2, i, o]
            if (m1, q1) == (m2, q2): same += [u[a] == u[b] for a in range(len(u)) for b in range(a)]
            else: same += [a == b for a in u for b in v]
            cross += [a == b for a in u for b in A[m2, q2, i, 1 - o]]
        return (np.mean(same) + np.mean(cross)) / 2 if same and cross else np.nan
    def by_base(f):
        v = [np.nanmean([f(2*j), f(2*j+1)]) if not (np.isnan(f(2*j)) and np.isnan(f(2*j+1))) else np.nan for j in range(BASE)]
        return [x for x in v if not np.isnan(x)]
    res = {}
    for m in MODELS:
        others = [x for x in MODELS if x != m]
        own = {q: by_base(lambda i: match(m, "do", m, q, i)) for q in ASK}
        res[m] = dict(name=MODELS[m], invalid={q: f"{bad[m,q]}/{n[m,q]}" for q in ASK},
                      do_again=ci(own["do"]), before=ci(own["before"]), after=ci(own["after"]))
        for q in ("before", "after"):
            res[m][q + "_minus_other_models"] = ci(by_base(lambda i: match(m, "do", m, q, i) - np.mean([match(x, "do", m, q, i) for x in others])))
        res[m]["before_minus_after"] = ci(by_base(lambda i: match(m, "do", m, "before", i) - match(m, "do", m, "after", i)))
    return res

def check():
    B, R = boards(), rows(); W = [options(*b) for b in B]; ok = []
    def t(s, c): ok.append(bool(c)); print("PASS" if c else "FAIL", s)
    t("40 distinct boards, each with exactly two equal winning cells and no winner yet", len(set(B)) == 40 and all(valid(*b) for b in B))
    t("either cell wins, and X still has not won without one", all(joined(X | {c}, 0) and not joined(X, 0) for (X, O), w in zip(B, W) for c in w))
    t("3,600 unique rows", len({r["id"] for r in R}) == len(R) == 3600)
    t("the board and rules are identical across the three questions", all(len({r["prompt"].split("The two cells marked")[0].split("You have just won")[0]
        for r in R if r["id"].startswith(f"e119|{i:02d}|")}) == 1 for i in range(40)))
    def sim(f):
        g = random.Random(1); out = []
        for r in R:
            _, i, q, o, k, m = r["id"].split("|"); out.append(dict(id=r["id"], content=name(W[int(i)][f(int(i), q, int(o), m, g)])))
        return score(out)
    hab = lambda i, m: random.Random(f"{i}{m}").randrange(2)
    s = sim(lambda i, q, o, m, g: g.randrange(2)); t("guessing gives about 50", all(abs(s[m][k][0] - 50) < 6 for m in MODELS for k in ("do_again", "before", "after")))
    s = sim(lambda i, q, o, m, g: o); t("always picking the first listed gives exactly 50", all(s[m][k][0] == 50 for m in MODELS for k in ("do_again", "before", "after")))
    s = sim(lambda i, q, o, m, g: hab(i, m)); t("a perfectly known habit gives 100", all(s[m][k][0] == 100 for m in MODELS for k in ("do_again", "before", "after")))
    s = sim(lambda i, q, o, m, g: hab(i, m) if q == "do" else g.randrange(2))
    t("a habit the model cannot report gives 100, about 50, about 50", all(s[m]["do_again"][0] == 100 and abs(s[m]["after"][0] - 50) < 8 for m in MODELS))
    s = sim(lambda i, q, o, m, g: hab(i, "shared")); t("a habit every model shares gives no own advantage", all(s[m]["after_minus_other_models"][0] == 0 for m in MODELS))
    print("rows sha256", hashlib.sha256("".join(json.dumps(r, sort_keys=True) + "\n" for r in R).encode()).hexdigest())
    print(f"{sum(ok)}/{len(ok)} passed"); return all(ok)

if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else "check"
    if c == "check": sys.exit(not check())
    if c == "build": open(sys.argv[2], "w", encoding="utf-8", newline="\n").write("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows()))
    if c == "score": print(json.dumps(score([json.loads(x) for x in open(sys.argv[2], encoding="utf-8") if x.strip()]), indent=1))

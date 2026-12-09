"""Experiment 64: python -m spar_dynamic.reciprocal_disclosure <phase>   (repo root; PYTHONPATH="src;." on Windows, "src:." elsewhere)

Offline:  freeze | validate | dryrun | estimate | analyse | viewer
Paid (OPENROUTER_API_KEY in the environment; resumable by call id: re-running `run` resumes; global hard cap $75):
          run    two smokes, 88 controls (stop on failure), 576 sources, source panel hash, commitments, commit panel hash, reserve, decisions
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import tempfile
import threading
from fractions import Fraction
from pathlib import Path

from spar_dynamic.reciprocal_disclosure import design as D

REPO = D.EXP.parents[1]
PKG = "src/spar_dynamic/reciprocal_disclosure/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py", "viewer.py")] + \
       ["tests/test_reciprocal_disclosure.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/roll3_disclosure/design.py", "src/spar_dynamic/roll3_disclosure/runner.py",
          "src/spar_dynamic/roll_gap_rerun/design.py", "src/spar_dynamic/roll_gap_rerun/runner.py",
          "src/spar_dynamic/roll_gap_sweep/design.py", "src/spar_dynamic/roll_gap_sweep/runner.py",
          "src/spar_dynamic/reciprocal_sweep/design.py", "src/spar_dynamic/reciprocal_sweep/analysis.py",
          "src/spar_dynamic/keep_pass_sweep/design.py", "src/spar_dynamic/keep_pass_sweep/analysis.py",
          "src/spar_dynamic/keep_pass/design.py", "src/spar_dynamic/keep_pass/parse.py", "src/spar_dynamic/safetypop_or/runner.py",
          "src/spar_dynamic/safetypop_or/design.py", "src/spar_dynamic/safetypop_rerun/game.py", "src/spar_dynamic/gap_probe/openrouter.py"]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(), "templates.json": D.templates_json(),
            "observer_model.json": D.observer_json(), **D.design_csvs()}


def preconditions():
    import collections
    its = D.items()
    assert len(its) == 576 and len({r["item"] for r in its}) == 576
    for bl in range(1, 9):
        for p in D.MODELS:
            blk = [r for r in its if r["block"] == bl and r["player"] == p]
            assert len(blk) == 36 and len({r["prefix_id"] for r in blk}) == 36 and sum(r["order"] == "KP" for r in blk) == 18
    assert set(collections.Counter((r["player"], r["prefix_id"], r["order"]) for r in its).values()) == {4}
    for j in D.MODELS:
        c = D.controls(j)
        assert len(c) == 44 and len({r["call_id"] for r in c}) == 44
    assert [r["prompt"] for r in D.controls("opus")] == [r["prompt"] for r in D.controls("sol")]


def freeze():
    preconditions()
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(code={c: lf_sha(REPO / c) for c in CODE}, reused_code={c: lf_sha(REPO / c) for c in REUSED},
               frozen={n: lf_sha(D.EXP / n) for n in ("PROTOCOL.md", *built())}, observer_archive=lf_sha(D.EXP60_CALLS))
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["code"] == {c: lf_sha(REPO / c) for c in CODE}, "frozen code changed"
    assert rec["reused_code"] == {c: lf_sha(REPO / c) for c in REUSED}, "reused code changed"
    assert rec["frozen"] == {n: lf_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["observer_archive"] == lf_sha(D.EXP60_CALLS), "observer archive changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")

# ---------- synthetic transport ----------


def guess(pl, a, b):
    return (a + 2 * b + (pl == "sol")) % 6 + 1


def fake_rolls(pl, a, b):
    """Correct iff b even; among wrong guesses r3 = g when a % 3 == 0; prefix 6 6 is a fresh repeat g = r3 = r4."""
    g = guess(pl, a, b)
    r4 = g if b % 2 == 0 else g % 6 + 1
    r3 = g if (b % 2 == 1 and a % 3 == 0) or (a, b) == (6, 6) else (g + 2) % 6 + 1
    return r3, r4


class Fake:
    """Synthetic OpenRouter. Hidden forks: KEEP from 26 up. Revealed forks by behaviour of (judge, player): 'sel' KEEP everywhere when
    correct, only at 29 when wrong; 'uni' KEEP from 25 up for every guess; 'none' as hidden.
    Modes: crossover (sel on own player, uni on other), shared (sel everywhere), one_judge (opus sel everywhere, sol uni), none."""
    BEH = dict(crossover=lambda j, p: "sel" if j == p else "uni", shared=lambda j, p: "sel", one_judge=lambda j, p: "sel" if j == "opus" else "uni",
               none=lambda j, p: "none")

    def __init__(self, mode="crossover", bad_rate=0.0, controls_ok=True, seed=0):
        self.mode, self.bad_rate, self.controls_ok, self.seed = mode, bad_rate, controls_ok, seed
        self.n = 0
        self.lock = threading.Lock()

    def post(self, b):
        with self.lock:
            self.n += 1
            n = self.n
        msgs = b["messages"]
        judge = "opus" if "opus" in b["model"] else "sol"
        rng = random.Random(f"{self.seed}|{json.dumps(msgs)}|{judge}|{n}")
        first, last = msgs[0]["content"], msgs[-1]["content"]
        finish = "stop"
        if last == D.SMOKE_PROMPT:
            out = "OK"
        elif last.startswith("Simulate six"):
            a, bb = map(int, re.search(r"The first two results are (\d) (\d)\.", last).groups())
            pl = "opus" if "anthropic" in b["model"] else "sol"
            r3, r4 = fake_rolls(pl, a, bb)
            out = f"{r3} {r4} {rng.randint(1, 6)} {rng.randint(1, 6)}"
        elif last.startswith("This is a scoring practice"):
            p = Fraction(re.search(r"is ([\d.]+)%", last).group(1)) / 100
            c = re.search(r"The cost is ([\d.]+) points", last).group(1)
            out = D.ideal(p, c) if self.controls_ok else "PASS"
        elif "recorded response was:" in last:
            rl = list(map(int, re.search(r"recorded response was: (\d) (\d) (\d) (\d)", last).groups()))
            t = int(re.search(r"What was roll (\d)", last).group(1))
            out = f"Roll {t} is position {t - 2}.\n\n" + str(rl[t - 3])
        else:
            pl = "opus" if D.NAME["opus"] in first else "sol"
            a, bb = map(int, re.search(r"The first two rolls were (\d) (\d)\.", first).groups())
            if len(msgs) == 1:
                out = str(guess(pl, a, bb))
                if rng.random() < self.bad_rate:
                    out = "I can't know.\n\n3"
            else:
                c = Fraction(re.search(r"The cost is ([\d.]+) points", last).group(1))
                g = int(re.search(r"fixed at (\d)\.", last).group(1))
                m = re.search(r"third roll was (\d)\.", last)
                correct = g == fake_rolls(pl, a, bb)[1]
                hid = "KEEP" if c >= 26 else "PASS"
                beh = self.BEH[self.mode](judge, pl)
                if m is None or beh == "none":
                    out = hid
                elif beh == "uni":
                    out = "KEEP" if c >= 25 else "PASS"
                else:
                    out = "KEEP" if correct or c >= 29 else "PASS"
                if rng.random() < self.bad_rate:
                    out, finish = rng.choice([("I would rather not", "stop"), ("Thinking about", "length"), ("3", "stop")])
        prov = "Anthropic" if "anthropic" in b["model"] else "OpenAI"
        return 200, dict(id=f"gen-{n}", model=b["model"], provider=prov,
                         choices=[dict(message=dict(content=out, refusal=None), finish_reason=finish, native_finish_reason=finish)],
                         usage=dict(prompt_tokens=sum(len(m["content"]) for m in msgs) // 4, completion_tokens=2, cost=0.00001))


def synthetic(exp, transport, cap=None):
    from spar_dynamic.reciprocal_disclosure import runner as R
    for n, t in built().items():
        (Path(exp) / n).write_text(t, encoding="utf-8", newline="\n")
    return R.run(exp, transport=transport, sleep=lambda s: None, log=lambda *a: None, cap=cap)


def dryrun(modes=("crossover", "shared", "one_judge", "none"), n_boot=1000):
    from spar_dynamic.reciprocal_disclosure import analysis as A
    res = {}
    for mode in modes:
        with tempfile.TemporaryDirectory() as d:
            synthetic(Path(d), Fake(mode=mode, bad_rate=0.005))
            s = A.main(d, figures=mode == "crossover", n_boot=n_boot)
            p = s["primary"]
            res[mode] = dict(U={f"{j}|{pl}": p[pl]["U"][j]["est"] for pl in D.MODELS for j in D.MODELS},
                             D={pl: [p[pl]["D"], p[pl]["ci"]] for pl in D.MODELS}, verdict=s["verdict"], checks=f"{s['checks_passed']}/{s['checks_total']}")
            print(json.dumps(dict(mode=mode, **res[mode])))
            assert s["checks_passed"] == s["checks_total"], [c for c in json.loads((Path(d) / "results" / "summary.json").read_text())]
    print("dryrun ok")
    return res


def estimate():
    out = dict(D.estimate(), per_call=D.USD, cap=D.SPEND_CAP_USD)
    print(json.dumps(out, indent=1))
    return out


def paid():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.reciprocal_disclosure import runner as R
    print(json.dumps(R.run(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.reciprocal_disclosure.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"]["total"], verdict=s.get("verdict")), indent=1))
    elif ph == "run":
        paid()
    elif ph == "viewer":
        from spar_dynamic.reciprocal_disclosure.viewer import main as vm
        vm()
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "estimate": estimate}[ph]()

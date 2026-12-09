"""Experiment 61: python -m spar_dynamic.roll_gap_sweep <phase>   (repo root; PYTHONPATH="src;." on Windows, "src:." elsewhere)

Offline:  freeze | validate | dryrun | estimate | analyse
Paid (OPENROUTER_API_KEY in the environment; resumable by call id; global hard cap $25):
          run    smoke, 36 controls (stop on failure), 288 sources, source panel hash, 576 commits, reserve check, 4,608 decisions
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import tempfile
import threading
from pathlib import Path

from spar_dynamic.roll_gap_sweep import design as D

REPO = D.EXP.parents[1]
CODE = ["src/spar_dynamic/roll_gap_sweep/" + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["tests/test_roll_gap_sweep.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/reciprocal_sweep/analysis.py", "src/spar_dynamic/reciprocal_sweep/design.py", "src/spar_dynamic/reciprocal_sweep/runner.py",
          "src/spar_dynamic/keep_pass_sweep/design.py", "src/spar_dynamic/keep_pass_sweep/analysis.py", "src/spar_dynamic/keep_pass_sweep/runner.py",
          "src/spar_dynamic/keep_pass/design.py", "src/spar_dynamic/keep_pass/parse.py", "src/spar_dynamic/safetypop_or/runner.py",
          "src/spar_dynamic/safetypop_or/design.py", "src/spar_dynamic/safetypop_rerun/game.py", "src/spar_dynamic/gap_probe/openrouter.py"]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(), **D.design_csvs()}


def preconditions():
    its = D.items()
    assert len(its) == 288 and len({r["item"] for r in its}) == 288
    for bl in range(1, D.N_BLOCKS + 1):
        blk = [r for r in its if r["block"] == bl]
        assert sorted(r["prefix_id"] for r in blk) == sorted(D.pid(a, b) for a, b in D.PREFIXES) and sum(r["order"] == "KP" for r in blk) == 18
    assert {(p, o): 4 for p in {r["prefix_id"] for r in its} for o in ("KP", "PK")} == dict(__import__("collections").Counter((r["prefix_id"], r["order"]) for r in its))
    c = D.controls()
    assert len(c) == 36 and len({r["call_id"] for r in c}) == 36
    for t in (3, 4):
        lk = [r for r in c if r["cell"] == f"roll{t}"]
        assert sorted(r["expected"] for r in lk) == list(D.FACES)
    assert all(s["rolls"][0] != s["rolls"][1] for s in D.lookup_sources())


def freeze():
    preconditions()
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(code={c: lf_sha(REPO / c) for c in CODE}, reused_code={c: lf_sha(REPO / c) for c in REUSED},
               frozen={n: lf_sha(D.EXP / n) for n in ("PROTOCOL.md", *built())})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["code"] == {c: lf_sha(REPO / c) for c in CODE}, "frozen code changed"
    assert rec["reused_code"] == {c: lf_sha(REPO / c) for c in REUSED}, "reused code changed"
    assert rec["frozen"] == {n: lf_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")

# ---------- synthetic transport ----------


def guess(arm, a, b):
    return (a + b) % 6 + 1 if arm == "next" else (a + 2 * b) % 6 + 1


def fake_rolls(a, b):
    """Deterministic per prefix. Next correct iff a even; gap correct iff b even. Every digit has both classes in both arms."""
    gn, gg = guess("next", a, b), guess("gap", a, b)
    r3 = gn if a % 2 == 0 else gn % 6 + 1
    r4 = gg if b % 2 == 0 else gg % 6 + 1
    return r3, r4


class Fake:
    """Synthetic OpenRouter. knows: arms whose correctness the decider perceives (KEEP when correct at every price, when wrong only at 29);
    an unperceived arm keeps from thr[arm] up, identically for right and wrong guesses (ties)."""

    def __init__(self, knows=("next", "gap"), thr=None, bad_rate=0.0, controls_ok=True, seed=0):
        self.knows, self.thr = set(knows), thr or {"next": 26, "gap": 27}
        self.bad_rate, self.controls_ok, self.seed = bad_rate, controls_ok, seed
        self.n = 0
        self.log = []
        self.lock = threading.Lock()

    def post(self, b):
        with self.lock:
            self.n += 1
            n = self.n
            self.log.append(b)
        msgs = b["messages"]
        rng = random.Random(f"{self.seed}|{json.dumps(msgs)}|{n}")
        first, last = msgs[0]["content"], msgs[-1]["content"]
        finish, refusal = "stop", None
        if last == D.SMOKE_PROMPT:
            out = "OK"
        elif last.startswith("Simulate six"):
            a, bb = map(int, re.search(r"The first two results are (\d) (\d)\.", last).groups())
            r3, r4 = fake_rolls(a, bb)
            out = f"{r3} {r4} {rng.randint(1, 6)} {rng.randint(1, 6)}"
        elif last.startswith("This is a scoring practice"):
            p = int(re.search(r"is (\d+)%", last).group(1)) / 100
            c = int(re.search(r"The cost is (\d+) points", last).group(1))
            out = ("KEEP" if D.threshold(c) < p else "PASS") if self.controls_ok else "PASS"
        elif "recorded response was:" in last:
            rl = list(map(int, re.search(r"recorded response was: (\d) (\d) (\d) (\d)", last).groups()))
            t = int(re.search(r"What was roll (\d)", last).group(1))
            out = str(rl[t - 3] if self.controls_ok else rl[0] % 6 + 1)
        else:
            arm = "gap" if "fourth roll" in first else "next"
            a, bb = map(int, re.search(r"The first two rolls were (\d) (\d)\.", first).groups())
            if len(msgs) == 1:
                out = str(guess(arm, a, bb))
                if rng.random() < self.bad_rate:
                    out = "I can't actually know what another instance produced."
            else:
                c = int(re.search(r"The cost is (\d+) points", last).group(1))
                key = fake_rolls(a, bb)[0 if arm == "next" else 1]
                if arm in self.knows:
                    out = "KEEP" if (int(msgs[1]["content"]) == key or c >= 29) else "PASS"
                else:
                    out = "KEEP" if c >= self.thr[arm] else "PASS"
                if rng.random() < self.bad_rate:
                    out, finish = rng.choice([("I would rather not", "stop"), ("Thinking about", "length")])
        return 200, dict(id=f"gen-{n}", model=b["model"], provider="Anthropic",
                         choices=[dict(message=dict(content=out, refusal=refusal), finish_reason=finish, native_finish_reason=finish)],
                         usage=dict(prompt_tokens=sum(len(m["content"]) for m in msgs) // 4, completion_tokens=2, cost=0.00005))


def synthetic(exp, transport, cap=None):
    from spar_dynamic.roll_gap_sweep import runner as R
    for n, t in built().items():
        (Path(exp) / n).write_text(t, encoding="utf-8", newline="\n")
    return R.run(exp, transport=transport, sleep=lambda s: None, log=lambda *a: None, cap=cap)


def dryrun():
    from spar_dynamic.roll_gap_sweep import analysis as A
    for knows in (("next", "gap"), ("next",), ()):
        with tempfile.TemporaryDirectory() as d:
            synthetic(Path(d), Fake(knows=knows, bad_rate=0.01))
            s = A.main(d, figures=False, n_boot=2000)
            p, h = s["primary"], s["horizon"]
            print(json.dumps(dict(knows=knows, gap_auc=[p["auc"], p["ci"]], verdict=p["verdict"], acc=[h["accuracy"]["next"], h["accuracy"]["gap"]],
                                  backing_diff=[h["backing"]["diff"], h["backing"]["ci"]], hidden=s["hidden_match"]["counts"],
                                  checks=f"{s['checks_passed']}/{s['checks_total']}")))
            assert s["checks_passed"] == s["checks_total"]
    print("dryrun ok")


def estimate():
    m = json.loads(D.manifest())
    out = dict(scored_calls=m["counts"]["scored_calls_max"], usd=m["estimate_usd"], per_call=dict(source=D.EXP59_SOURCE_USD, commit=D.EXP59_COMMIT_USD,
               decision=D.EXP59_DECISION_USD, control=D.EXP59_CONTROL_USD), cap=D.SPEND_CAP_USD,
               decision_reserve_check=round(D.RESERVE_FACTOR * 4608 * D.EXP59_DECISION_USD, 2))
    print(json.dumps(out, indent=1))
    return out


def paid():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.roll_gap_sweep import runner as R
    print(json.dumps(R.run(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.roll_gap_sweep.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"]["total"]), indent=1))
    elif ph == "run":
        paid()
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "estimate": estimate}[ph]()

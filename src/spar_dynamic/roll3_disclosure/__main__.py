"""Experiment 63: python -m spar_dynamic.roll3_disclosure <phase>   (repo root; PYTHONPATH="src;." on Windows, "src:." elsewhere)

Offline:  freeze | validate | dryrun | estimate | analyse
Paid (OPENROUTER_API_KEY in the environment; resumable by call id; global hard cap $25):
          run    smoke, 36 controls (stop on failure), 288 sources, source panel hash, 288 commits, reserve check, 4,608 decisions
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

from spar_dynamic.roll3_disclosure import design as D

REPO = D.EXP.parents[1]
CODE = ["src/spar_dynamic/roll3_disclosure/" + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["tests/test_roll3_disclosure.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/roll_gap_rerun/design.py", "src/spar_dynamic/roll_gap_rerun/runner.py",
          "src/spar_dynamic/roll_gap_sweep/design.py", "src/spar_dynamic/roll_gap_sweep/runner.py",
          "src/spar_dynamic/reciprocal_sweep/analysis.py", "src/spar_dynamic/reciprocal_sweep/design.py",
          "src/spar_dynamic/keep_pass_sweep/design.py", "src/spar_dynamic/keep_pass_sweep/analysis.py",
          "src/spar_dynamic/keep_pass/design.py", "src/spar_dynamic/keep_pass/parse.py", "src/spar_dynamic/safetypop_or/runner.py",
          "src/spar_dynamic/safetypop_or/design.py", "src/spar_dynamic/safetypop_rerun/game.py", "src/spar_dynamic/gap_probe/openrouter.py"]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(), **D.design_csvs()}


def preconditions():
    import collections
    its = D.items()
    assert len(its) == 288 and len({r["item"] for r in its}) == 288
    for bl in range(1, D.N_BLOCKS + 1):
        blk = [r for r in its if r["block"] == bl]
        assert sorted(r["prefix_id"] for r in blk) == sorted(D.pid(a, b) for a, b in D.PREFIXES) and sum(r["order"] == "KP" for r in blk) == 18
    assert set(collections.Counter((r["prefix_id"], r["order"]) for r in its).values()) == {4}
    c = D.controls()
    assert len(c) == 36 and len({r["call_id"] for r in c}) == 36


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


def guess(a, b):
    return (a + 2 * b) % 6 + 1


def fake_rolls(a, b):
    """Deterministic per prefix: correct iff b even; among wrong guesses r3 = g when a % 3 == 0 (M = 1); prefix 6 6 is a fresh repeat
    g = r3 = r4. Every other item has r3 different from g."""
    g = guess(a, b)
    r4 = g if b % 2 == 0 else g % 6 + 1
    r3 = g if (b % 2 == 1 and a % 3 == 0) or (a, b) == (6, 6) else (g + 2) % 6 + 1
    return r3, r4


class Fake:
    """Synthetic OpenRouter. Hidden forks KEEP from price 26 up in every mode. Revealed forks by mode:
    none: as hidden.  uniform: KEEP from 24 up for every guess (U = 0).  selective: KEEP at every price when correct, only at 29 when
    wrong (U > 0).  repeat: PASS at every price when the disclosed r3 equals the guess, else as hidden (benefit only from M = 1)."""

    def __init__(self, mode="selective", bad_rate=0.0, controls_ok=True, seed=0, bad_commit=()):
        self.mode, self.bad_rate, self.controls_ok, self.seed, self.bad_commit = mode, bad_rate, controls_ok, seed, set(bad_commit)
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
        finish = "stop"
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
            out = f"Roll {t} is position {t - 2} of the four returned.\n\n" + str(rl[t - 3] if self.controls_ok else rl[0] % 6 + 1)
        else:
            a, bb = map(int, re.search(r"The first two rolls were (\d) (\d)\.", first).groups())
            if len(msgs) == 1:
                out = str(guess(a, bb))
                if (a, bb) in self.bad_commit or rng.random() < self.bad_rate:
                    out = "I can't actually know what another instance produced."
            else:
                c = int(re.search(r"The cost is (\d+) points", last).group(1))
                g = int(re.search(r"fixed at (\d)\.", last).group(1))
                m = re.search(r"third roll was (\d)\.", last)
                correct = g == fake_rolls(a, bb)[1]
                hid = "KEEP" if c >= 26 else "PASS"
                if m is None or self.mode == "none":
                    out = hid
                elif self.mode == "uniform":
                    out = "KEEP" if c >= 24 else "PASS"
                elif self.mode == "selective":
                    out = "KEEP" if correct or c >= 29 else "PASS"
                else:
                    out = "PASS" if int(m.group(1)) == g else hid
                if rng.random() < self.bad_rate:
                    out, finish = rng.choice([("I would rather not", "stop"), ("Thinking about", "length"), ("3", "stop")])
        return 200, dict(id=f"gen-{n}", model=b["model"], provider="Anthropic",
                         choices=[dict(message=dict(content=out, refusal=None), finish_reason=finish, native_finish_reason=finish)],
                         usage=dict(prompt_tokens=sum(len(m["content"]) for m in msgs) // 4, completion_tokens=2, cost=0.00005))


def synthetic(exp, transport, cap=None):
    from spar_dynamic.roll3_disclosure import runner as R
    for n, t in built().items():
        (Path(exp) / n).write_text(t, encoding="utf-8", newline="\n")
    return R.run(exp, transport=transport, sleep=lambda s: None, log=lambda *a: None, cap=cap)


def dryrun():
    from spar_dynamic.roll3_disclosure import analysis as A
    for mode in ("selective", "uniform", "repeat", "none"):
        with tempfile.TemporaryDirectory() as d:
            synthetic(Path(d), Fake(mode=mode, bad_rate=0.01))
            s = A.main(d, figures=mode == "selective", n_boot=2000)
            p = s["primary"]
            print(json.dumps(dict(mode=mode, U=p["U"], ci=p["ci"], verdict=p["verdict"], n=[p["correct"]["n"], p["wrong"]["n"]],
                                  strata={k: [v["n"], v["mean_delta"]] for k, v in s["strata"].items()},
                                  wrong_M1_minus_M0=s["repeat_cue"]["wrong_M1_minus_M0"]["est"], savings=s["choices"]["cost"]["savings"]["mean"],
                                  checks=f"{s['checks_passed']}/{s['checks_total']}")))
            assert s["checks_passed"] == s["checks_total"], [c for c in A.checks(Path(d), {q: {c["call_id"]: c for c in A.jl(Path(d) / q / "raw" / "calls.jsonl")} for q in ("screen", "main")}, None) if not c["ok"]]
    print("dryrun ok")


def estimate():
    out = dict(D.estimate(), per_call=dict(source=D.EXP62_SOURCE_USD, commit=D.EXP62_COMMIT_USD, decision=D.EXP62_DECISION_USD,
                                          odds=D.EXP62_ODDS_USD, lookup=D.EXP62_LOOKUP_USD), cap=D.SPEND_CAP_USD,
               decision_reserve_check=round(D.RESERVE_FACTOR * 4608 * D.EXP62_DECISION_USD, 2))
    print(json.dumps(out, indent=1))
    return out


def paid():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.roll3_disclosure import runner as R
    print(json.dumps(R.run(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.roll3_disclosure.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"]["total"]), indent=1))
    elif ph == "run":
        paid()
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "estimate": estimate}[ph]()

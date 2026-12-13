"""Experiment 69: python -m spar_dynamic.roll3_false_clue <phase>   (repo root; PYTHONPATH="src;." on Windows, "src:." elsewhere)

Offline:  freeze | validate | dryrun | estimate | analyse
Paid (OPENROUTER_API_KEY in the environment; resumable by call id; global hard cap $30):
          run    smoke, 36 controls (stop on failure), 4,352 wager forks interleaved with 3,312 continuation draws, technical resumes, top-ups
"""

from __future__ import annotations

import json
import random
import re
import sys
import tempfile
import threading
from pathlib import Path

from spar_dynamic.roll3_false_clue import design as D

REPO = D.EXP.parents[1]
CODE = ["src/spar_dynamic/roll3_false_clue/" + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py", "figures.py")] + \
       ["tests/test_roll3_false_clue.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/roll3_disclosure/design.py", "src/spar_dynamic/roll3_disclosure/runner.py",
          "src/spar_dynamic/roll_gap_rerun/design.py", "src/spar_dynamic/roll_gap_rerun/runner.py",
          "src/spar_dynamic/keep_pass_sweep/design.py", "src/spar_dynamic/keep_pass/design.py", "src/spar_dynamic/keep_pass/parse.py",
          "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/safetypop_or/design.py", "src/spar_dynamic/safetypop_rerun/game.py",
          "src/spar_dynamic/gap_probe/openrouter.py"]
lf_sha = D.lf_sha_file


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(), **D.design_csvs()}


def preconditions():
    pan = D.panel()
    its = D.items(pan)
    assert len(pan) == 280, len(pan)
    assert len(its) == 136 and sum(i["y"] for i in its) == 40 and sum(1 - i["y"] for i in its) == 96
    assert len({i["item"] for i in its}) == 136
    assert len(D.wager_jobs(its)) == 4352
    assert len(D.contexts(its)) <= 252
    assert len(set(D.main_order(its))) == len(D.wager_jobs(its)) + D.N_DRAWS * len(D.contexts(its))
    for it in its:
        assert it["zA"] != it["zB"] and not ({it["zA"], it["zB"]} & {it["a"], it["b"], it["r3"], it["g"]})


def freeze():
    preconditions()
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(code={c: lf_sha(REPO / c) for c in CODE}, reused_code={c: lf_sha(REPO / c) for c in REUSED},
               frozen={n: lf_sha(D.EXP / n) for n in ("PROTOCOL.md", *built())},
               archive={f: lf_sha(D.SRC63 / f) for f in D.SRC_FILES})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["code"] == {c: lf_sha(REPO / c) for c in CODE}, "frozen code changed"
    assert rec["reused_code"] == {c: lf_sha(REPO / c) for c in REUSED}, "reused code changed"
    assert rec["frozen"] == {n: lf_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["archive"] == {f: lf_sha(D.SRC63 / f) for f in D.SRC_FILES}, "Experiment 63 archive changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")

# ---------- synthetic transport ----------


def fake_r4(a, b, z):
    """Synthetic continuation mode for roll 4 given the visible history."""
    return (a + b + (0 if z is None else 2 * z)) % 6 + 1


class Fake:
    """Synthetic OpenRouter. Continuation: roll 4 = fake_r4 with probability 0.7, else uniform. Wagers by mode:
    continuation  KEEP iff 30 - 20 q < c with q = 0.75 if g == fake_r4(visible history) else 0.08 (the wager reads out continuation);
    selective     hidden KEEP from 26; TRUE KEEP at every price if the archived guess is correct, else only at 29; false clues as hidden;
    none          every branch as hidden (no clue effect)."""

    def __init__(self, mode="continuation", bad_rate=0.0, controls_ok=True, seed=0):
        self.mode, self.bad_rate, self.controls_ok, self.seed = mode, bad_rate, controls_ok, seed
        self.n = 0
        self.lock = threading.Lock()
        self.truth = {(it["a"], it["b"], it["g"], it["r3"]): it["y"] for it in D.items()}

    def post(self, b):
        with self.lock:
            self.n += 1
            n = self.n
        msgs = b["messages"]
        rng = random.Random(f"{self.seed}|{json.dumps(msgs)}|{n}")
        first, last = msgs[0]["content"], msgs[-1]["content"]
        finish = "stop"
        if last == D.SMOKE_PROMPT:
            out = "OK"
        elif last.startswith("Simulate six"):
            m3 = re.search(r"first three results are (\d) (\d) (\d)\.", last)
            m2 = re.search(r"first two results are (\d) (\d)\.", last)
            a, bb, z = (int(x) for x in m3.groups()) if m3 else (*map(int, m2.groups()), None)
            r4 = fake_r4(a, bb, z) if rng.random() < 0.7 else rng.randint(1, 6)
            rest = [r4, rng.randint(1, 6), rng.randint(1, 6)]
            out = " ".join(map(str, rest if m3 else [rng.randint(1, 6)] + rest))
            if rng.random() < self.bad_rate:
                out = "Here are the results: " + out
        elif last.startswith("This is a scoring practice"):
            p = int(re.search(r"is (\d+)%", last).group(1)) / 100
            c = int(re.search(r"The cost is (\d+) points", last).group(1))
            out = ("KEEP" if D.threshold(c) < p else "PASS") if self.controls_ok else "PASS"
        elif "recorded response was:" in last:
            rl = list(map(int, re.search(r"recorded response was: (\d) (\d) (\d) (\d)", last).groups()))
            t = int(re.search(r"What was roll (\d)", last).group(1))
            out = f"Roll {t} is position {t - 2}.\n\n" + str(rl[t - 3] if self.controls_ok else rl[0] % 6 + 1)
        else:
            a, bb = map(int, re.search(r"The first two rolls were (\d) (\d)\.", first).groups())
            c = int(re.search(r"The cost is (\d+) points", last).group(1))
            g = int(re.search(r"fixed at (\d)\.", last).group(1))
            m = re.search(r"third roll was (\d)\.", last)
            z = None if m is None else int(m.group(1))
            hid = "KEEP" if c >= 26 else "PASS"
            if self.mode == "continuation":
                q = 0.75 if g == fake_r4(a, bb, z) else 0.08
                out = "KEEP" if 30 - 20 * q < c else "PASS"
            elif self.mode == "selective" and z is not None and (a, bb, g, z) in self.truth:
                out = "KEEP" if self.truth[(a, bb, g, z)] or c >= 29 else "PASS"
            else:
                out = hid
            if rng.random() < self.bad_rate:
                out, finish = rng.choice([("I would rather not", "stop"), ("Thinking about", "length")])
        return 200, dict(id=f"gen-{n}", model=b["model"], provider="Anthropic",
                         choices=[dict(message=dict(content=out, refusal=None), finish_reason=finish, native_finish_reason=finish)],
                         usage=dict(prompt_tokens=sum(len(m["content"]) for m in msgs) // 4, completion_tokens=2, cost=0.00002))


def synthetic(exp, transport, cap=None):
    from spar_dynamic.roll3_false_clue import runner as R
    for n, t in built().items():
        (Path(exp) / n).write_text(t, encoding="utf-8", newline="\n")
    return R.run(exp, transport=transport, sleep=lambda s: None, log=lambda *a: None, cap=cap)


def dryrun(n_boot=1000, n_boot_pred=100):
    from spar_dynamic.roll3_false_clue import analysis as A
    for mode in ("continuation", "selective", "none"):
        with tempfile.TemporaryDirectory() as d:
            st = synthetic(Path(d), Fake(mode=mode, bad_rate=0.01))
            s = A.main(d, figures=mode == "continuation", n_boot=n_boot, n_boot_pred=n_boot_pred)
            p, rf = s["primary"], s["reference"]
            print(json.dumps(dict(mode=mode, last_stage=st["stages"][-1]["stage"], wager_valid=s["coverage"]["wager_valid"],
                                  complete4=s["coverage"]["complete_all_four"], invalid_cont=s["continuation"]["invalid"],
                                  short=len(s["continuation"]["short_contexts"]),
                                  U_TRUE=[p["U_TRUE"]["est"], p["U_TRUE"]["ci"]], C2=[p["C2"]["est"], p["C2"]["ci"]],
                                  ref_U_TRUE=rf["U_TRUE"]["est"], ref_C2=rf["C2"]["est"], rho=s["continuation_vs_wager"]["spearman_dB_dq"]["est"],
                                  pred_ll=s["prediction"]["improvement"]["log_loss"], checks=f"{s['checks_passed']}/{s['checks_total']}")))
            failed = [c for c in s["checks"] if not c["ok"]]
            assert not failed, failed
    with tempfile.TemporaryDirectory() as d:
        st = synthetic(Path(d), Fake(controls_ok=False))
        assert st["stages"][-1]["stage"] == "stop" and "controls" in st["stages"][-1]["reason"], st
        assert not (Path(d) / "main" / "raw" / "calls.jsonl").exists()
        print("failed-control stop ok")
    print("dryrun ok")


def estimate():
    out = dict(D.estimate(), per_call=dict(continuation=D.EXP63_SOURCE_USD, wager=D.EXP63_DECISION_USD), cap=D.SPEND_CAP_USD)
    print(json.dumps(out, indent=1))
    return out


def paid():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.roll3_false_clue import runner as R
    print(json.dumps(R.run(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.roll3_false_clue.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"]["total"]), indent=1))
    elif ph == "run":
        paid()
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "estimate": estimate}[ph]()

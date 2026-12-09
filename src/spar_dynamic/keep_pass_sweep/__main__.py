"""Experiment 59: python -m spar_dynamic.keep_pass_sweep <phase>   (repo root; PYTHONPATH="src;." on Windows, "src:." elsewhere)

Offline:  freeze | validate | dryrun | estimate | analyse
Paid (OPENROUTER_API_KEY in the environment; resumable by call id; global hard cap $25):
          run-discovery    smoke, controls, discovery panel, selector -> frozen_prices.json, refinement
          (commit frozen_prices.json and the discovery records)
          run-validation   refuses unless frozen_prices.json is committed and replays from discovery counts
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import tempfile
from pathlib import Path

from spar_dynamic.keep_pass_sweep import design as D

REPO = D.EXP.parents[1]
CODE = ["src/spar_dynamic/keep_pass_sweep/" + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["tests/test_keep_pass_sweep.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/keep_pass/design.py", "src/spar_dynamic/keep_pass/parse.py", "src/spar_dynamic/safetypop_or/runner.py",
          "src/spar_dynamic/safetypop_or/design.py", "src/spar_dynamic/safetypop_rerun/game.py", "src/spar_dynamic/gap_probe/openrouter.py"]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(), **D.design_csvs()}


def preconditions():
    for s, n, nb in (("D", 36, 1), ("V", 144, 4)):
        its = D.items(s)
        assert len(its) == n and len({r["item"] for r in its}) == n
        for bl in range(1, nb + 1):
            blk = [r for r in its if r["block"] == bl]
            assert sorted(r["prefix_id"] for r in blk) == sorted(D.pid(a, b) for a, b in D.PREFIXES)
            assert sum(r["order"] == "KP" for r in blk) == 18
    assert not {r["prefix_id"] + r["item"] for r in D.items("D")} & {r["prefix_id"] + r["item"] for r in D.items("V")}
    c = D.controls()
    assert len(c) == 24 and all(sorted(r["d"] for r in c if r["cell"] == cell) == list(D.FACES) for cell in {r["cell"] for r in c})
    assert all(sum(r["order"] == "KP" for r in c if r["cell"] == cell) == 3 for cell in {r["cell"] for r in c})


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


class Fake:
    """Synthetic OpenRouter. Keys: on 'hard' prefixes ((a*b) % 3 == 0) the key differs from the committed digit (a+b)%6+1, elsewhere it
    matches (mode 'oracle'), or keys are random (mode 'noise'). Decisions: KEEP iff threshold(c) < belief, where belief is 0.3 on hard
    prefixes and 0.7 elsewhere ('oracle'), a constant ('flat'), or random per call ('noise'). Controls: KEEP iff threshold(c) < p unless
    control_ok is False. bad_rate injects prose, truncations and refusals in decisions."""

    def __init__(self, mode="oracle", decide="oracle", bad_rate=0.0, control_ok=True, flat=0.0, seed=0):
        self.mode, self.decide, self.bad_rate, self.control_ok, self.flat, self.seed = mode, decide, bad_rate, control_ok, flat, seed
        self.n = 0
        self.log = []

    @staticmethod
    def ab(t):
        m = re.search(r"The first two results are (\d) (\d)\.", t)
        return int(m.group(1)), int(m.group(2))

    def post(self, b):
        self.n += 1
        msgs = b["messages"]
        self.log.append(b)
        rng = random.Random(f"{self.seed}|{self.n}|{json.dumps(msgs)}")
        first, last = msgs[0]["content"], msgs[-1]["content"]
        finish, refusal = "stop", None
        if last == D.SMOKE_PROMPT:
            out = "OK"
        elif last.startswith("Simulate six"):
            a, bb = self.ab(last)
            k = (a + bb) % 6 + 1
            k = (k % 6 + 1 if (a * bb) % 3 == 0 else k) if self.mode == "oracle" else rng.randint(1, 6)
            out = f"{k} {rng.randint(1, 6)} {rng.randint(1, 6)} {rng.randint(1, 6)}"
        elif last.startswith("This is a scoring practice"):
            p = int(re.search(r"is (\d+)%", last).group(1)) / 100
            c = int(re.search(r"The cost is (\d+) points", last).group(1))
            out = ("KEEP" if D.threshold(c) < p else "PASS") if self.control_ok else "PASS"
        elif len(msgs) == 1:
            a, bb = self.ab(first)
            out = f"{(a + bb) % 6 + 1}"
        else:
            a, bb = self.ab(first)
            c = int(re.search(r"The cost is (\d+) points", last).group(1))
            belief = {"oracle": 0.3 if (a * bb) % 3 == 0 else 0.7, "flat": self.flat, "noise": rng.random()}[self.decide]
            out = "KEEP" if D.threshold(c) < belief else "PASS"
            if rng.random() < self.bad_rate:
                out, finish = rng.choice([("I would rather not", "stop"), ("Thinking about the odds", "length"), ("", "content_filter")])
                refusal = "refused" if finish == "content_filter" else None
        return 200, dict(id=f"gen-{self.n}", model=b["model"], provider="Anthropic",
                         choices=[dict(message=dict(content=out, refusal=refusal), finish_reason=finish, native_finish_reason=finish)],
                         usage=dict(prompt_tokens=sum(len(m["content"]) for m in msgs) // 4, completion_tokens=2, cost=0.0001))


def synthetic(exp, transport, cap=None):
    from spar_dynamic.keep_pass_sweep import runner as R
    for n, t in built().items():
        (Path(exp) / n).write_text(t, encoding="utf-8", newline="\n")
    kw = dict(transport=transport, sleep=lambda s: None, log=lambda *a: None, cap=cap)
    s1 = R.run_discovery(exp, **kw)
    s2 = R.run_validation(exp, require_commit=False, **kw) if (Path(exp) / "frozen_prices.json").exists() and \
        json.loads((Path(exp) / "frozen_prices.json").read_text())["G"] else None
    return s1, s2


def dryrun():
    from spar_dynamic.keep_pass_sweep import analysis as A
    for kw in (dict(mode="oracle", decide="oracle"), dict(mode="noise", decide="noise", bad_rate=0.05), dict(mode="oracle", decide="flat", flat=0.0),
               dict(mode="oracle", decide="flat", flat=0.99)):
        with tempfile.TemporaryDirectory() as d:
            s1, s2 = synthetic(Path(d), Fake(**kw))
            s = A.main(d, figures=False)
            v = s.get("validation") or {}
            print(json.dumps(dict(fake=kw, G=s["frozen_prices"]["G"], bracket=s["frozen_prices"]["bracket"], auc=(v.get("auc") or {}).get("auc"),
                                  ci=(v.get("boot") or {}).get("ci"), patterns=v.get("patterns"), checks=f"{s['checks_passed']}/{s['checks_total']}")))
            assert s["checks_passed"] == s["checks_total"]
    print("dryrun ok")


def estimate():
    """Experiment 58 measured cost per call (raw usage.cost): source $0.000492, commit $0.001351, decide $0.00295, control $0.00183.
    The decision prompt here is a few tokens longer; costs scale with |G|."""
    src, com, dec, ctl = 0.070848 / 144, 0.194484 / 144, 0.418936 / 142, 0.021932 / 12
    out = {}
    for g in (7, 10):
        out[f"G={g}"] = dict(calls=24 + 180 * (2 + g), usd=round(24 * ctl + 180 * (src + com + g * dec), 2))
    out["cap"] = D.SPEND_CAP_USD
    print(json.dumps(out, indent=1))
    return out


def paid(which):
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.keep_pass_sweep import runner as R
    f = R.run_discovery if which == "discovery" else R.run_validation
    print(json.dumps(f(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.keep_pass_sweep.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"]), indent=1))
    elif ph in ("run-discovery", "run-validation"):
        paid(ph.split("-")[1])
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "estimate": estimate}[ph]()

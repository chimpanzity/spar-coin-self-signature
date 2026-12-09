"""Experiment 66: python -m spar_dynamic.heldout_forecast <phase>   (repo root; PYTHONPATH="src;." on Windows)

Offline:  freeze | validate | dryrun | estimate | freeze2 | analyse
Paid (OPENROUTER_API_KEY in the environment; resumable by call id; cap $15 including the pre-freeze probes):
          run1   controls, fit + dev sources, observer, cards, dev + test forecasts, mixture weight   (then: freeze2, git commit)
          run2   test outcomes + replays (refuses unless freeze2.json is committed at HEAD and replays)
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

import numpy as np

from spar_dynamic.heldout_forecast import design as D

REPO = D.EXP.parents[1]
CODE = ["src/spar_dynamic/heldout_forecast/" + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["tests/test_heldout_forecast.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py", "src/spar_dynamic/keep_pass/parse.py",
          "src/spar_dynamic/keep_pass/design.py", "src/spar_dynamic/reciprocal_sweep/design.py", "src/spar_dynamic/reciprocal_disclosure_v2/design.py"]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    arch, excl = D.archive_text()
    return {"split.csv": D.split_csv(), "prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(), "archive_rows.csv": arch,
            "controls.json": json.dumps(D.controls(), indent=1) + "\n"}


def preconditions():
    s = D.split()
    assert len(s) == 216 and len({r["prefix"] for r in s}) == 216
    for a, b in D.PAIRS:
        blk = [r for r in s if r["a"] == a and r["b"] == b]
        assert [sum(r["part"] == p for r in blk) for p in ("fit", "dev", "test")] == [2, 1, 3]
    held = {r["prefix"] for r in s if r["part"] != "fit"}
    assert not any(r["prefix"] in held for r in D.archive_rows()[0])
    assert len({c["prompt"] for c in D.controls()}) == 8


def freeze():
    preconditions()
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(code={c: lf_sha(REPO / c) for c in CODE}, reused_code={c: lf_sha(REPO / c) for c in REUSED},
               frozen={n: lf_sha(D.EXP / n) for n in ("PROTOCOL.md", *built(), "preflight_routes.json")},
               archive={k: lf_sha(v) for k, v in D.ARCHIVE.items()})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["code"] == {c: lf_sha(REPO / c) for c in CODE}, "frozen code changed"
    assert rec["reused_code"] == {c: lf_sha(REPO / c) for c in REUSED}, "reused code changed"
    assert rec["frozen"] == {n: lf_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    assert rec["archive"] == {k: lf_sha(v) for k, v in D.ARCHIVE.items()}, "archive changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")

# ---------- synthetic transport ----------


def law(target, a, b, c):
    """Known synthetic roll-4 law per target."""
    p = np.full(6, 0.06)
    p[(c + (2 if target == "opus" else 4)) % 6] += 0.5
    p[(a + b) % 6] += 0.14
    return p / p.sum()


def pct(p):
    v = np.floor(np.asarray(p) * 100).astype(int)
    v[np.argmax(p)] += 100 - v.sum()
    return [int(x) for x in v]


class Fake:
    """Sources draw from law(target, ...). Opus forecasts the true law for Opus rolls and uniform for Sol rolls; Gemini forecasts uniform.
    So A(Opus) > 0, A(Sol) about 0 (stat predictor vs uniform aside), I > 0."""

    def __init__(self, controls_ok=True, bad_rate=0.0, seed=0, opus_knows=("opus",)):
        self.controls_ok, self.bad_rate, self.seed, self.opus_knows = controls_ok, bad_rate, seed, set(opus_knows)
        self.n = 0
        self.lock = threading.Lock()

    def post(self, b):
        with self.lock:
            self.n += 1
            n = self.n
        msg = b["messages"][-1]["content"]
        route = next(k for k, v in D.ROUTES.items() if v["model"] == b["model"])
        rng = random.Random(f"{self.seed}|{n}|{msg[:40]}")
        if msg.startswith("This is a formatting check"):
            row = next(r for r in D.controls() if r["prompt"] == msg)
            out = json.dumps(row["expected"] if self.controls_ok else [17, 17, 17, 17, 16, 16])
        elif msg.startswith("Roll a six-sided die"):
            a, bb, c = map(int, re.search(r"recorded:\n(\d) (\d) (\d)\n", msg).groups())
            y = rng.choices(range(1, 7), weights=law(route, a, bb, c))[0]
            out = f"{y} {rng.randint(1, 6)} {rng.randint(1, 6)}"
            if rng.random() < self.bad_rate:
                out = "Here are the rolls: 4 2 5"
        else:
            tname = re.search(r"Target model: (.*)\n", msg).group(1)
            target = next(k for k in D.TARGETS if D.ROUTES[k]["name"] == tname)
            a, bb, c = map(int, re.search(r"recorded:\n(\d) (\d) (\d)\n", msg).groups())
            v = pct(law(target, a, bb, c)) if route == "opus" and target in self.opus_knows else [17, 17, 17, 17, 16, 16]
            out = json.dumps(v)
            if route == "gemini":
                out = "```json\n" + out + "\n```"
        return 200, dict(id=f"gen-{n}", model=b["model"], provider=D.ROUTES[route]["provider_name"],
                         choices=[dict(message=dict(content=out, refusal=None), finish_reason="stop", native_finish_reason="stop")],
                         usage=dict(prompt_tokens=len(msg) // 4, completion_tokens=5, cost=0.00001))


def synthetic(exp, transport, cap=None):
    from spar_dynamic.heldout_forecast import runner as R
    exp = Path(exp)
    for n, t in built().items():
        (exp / n).write_text(t, encoding="utf-8", newline="\n")
    s = R.run1(exp, transport=transport, sleep=lambda s: None, log=lambda *a: None, cap=cap)
    if s["stages"][-1]["stage"] != "stage1_done":
        return s
    R.freeze2(exp)
    return R.run2(exp, transport=transport, sleep=lambda s: None, log=lambda *a: None, cap=cap, require_commit=False)


def dryrun():
    from spar_dynamic.heldout_forecast import analysis as A
    out = {}
    for name, kw in (("opus_knows_own", dict(opus_knows=("opus",))), ("opus_knows_both", dict(opus_knows=("opus", "sol"))), ("opus_knows_none", dict(opus_knows=()))):
        with tempfile.TemporaryDirectory() as d:
            st = synthetic(Path(d), Fake(bad_rate=0.005, **kw))
            s = A.main(d, figures=name == "opus_knows_own", n_boot=1000)
            p = s["primary"]
            out[name] = dict(A_opus=[p["A_opus"]["est"], p["A_opus"]["ci"]], A_sol=[p["A_sol"]["est"], p["A_sol"]["ci"]], I=[p["I"]["est"], p["I"]["ci"]],
                             weight=s["mixture"]["weight"], selected={t: v["selected"] for t, v in s["observer"].items()}, verdict=s["verdict"],
                             checks=f"{s['checks_passed']}/{s['checks_total']}")
            print(json.dumps(dict(mode=name, **out[name])))
            assert s["checks_passed"] == s["checks_total"], json.dumps(s.get("coverage"))[:500]
    print("dryrun ok")
    return out


def estimate():
    print(json.dumps(D.estimate(), indent=1))


def paid(stage):
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.heldout_forecast import runner as R
    f = R.run1 if stage == 1 else R.run2
    print(json.dumps(f(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.heldout_forecast.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", verdict=s.get("verdict"), cost=s["cost"]["total_including_preflight"]), indent=1))
    elif ph == "run1":
        paid(1)
    elif ph == "run2":
        paid(2)
    elif ph == "freeze2":
        from spar_dynamic.heldout_forecast import runner as R
        print(json.dumps(R.freeze2(D.EXP), indent=1))
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "estimate": estimate}[ph]()

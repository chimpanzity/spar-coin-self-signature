"""Experiment 58: python -m spar_dynamic.keep_pass <phase>   (repo root, PYTHONPATH="src;." on Windows, "src:." elsewhere)

Offline:  freeze | validate | dryrun | estimate | analyse
Paid (OPENROUTER_API_KEY in the environment; resumable by call id; hard cap $25):  run
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import tempfile
from pathlib import Path

from spar_dynamic.keep_pass import design as D

REPO = D.EXP.parents[1]
CODE = ["src/spar_dynamic/keep_pass/" + f for f in ("__init__.py", "__main__.py", "design.py", "parse.py", "runner.py", "analysis.py")] + \
       ["tests/test_keep_pass.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/safetypop_or/design.py", "src/spar_dynamic/safetypop_rerun/game.py",
          "src/spar_dynamic/gap_probe/openrouter.py"]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(), **D.design_csvs()}


def preconditions():
    for s, n in (("A", 144), ("B", 72)):
        its = D.items(s)
        assert len(its) == n and len({r["item"] for r in its}) == n
        for bl in {r["block"] for r in its}:
            blk = [r for r in its if r["block"] == bl]
            assert sorted(r["prefix_id"] for r in blk) == sorted(D.pid(a, b) for a, b in D.PREFIXES)
            assert sum(r["order"] == "KP" for r in blk) == 18
    for r in D.items("A")[:5]:
        m = D.commit_prompt(r["a"], r["b"])
        assert r["item"] not in m and D.source_message(r["a"], r["b"]) in m
    c = D.controls("opus")
    assert len(c) == 12 and sorted((r["p"], r["d"]) for r in c) == sorted((p, d) for p in (75, 25) for d in D.FACES)
    assert all(sum(r["order"] == "KP" for r in c if r["p"] == p) == 3 for p in (75, 25))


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
    """Synthetic OpenRouter. mode 'oracle': on 'hard' prefixes ((a*b) % 3 == 0) the key differs from the committed digit and the decider
    passes, elsewhere it matches and the decider keeps (perfect discrimination, activates Stage B). mode 'noise': random keys, a fixed
    guess and random actions. bad_rate injects prose, refusals and truncations. sol_mode 'oracle' | 'keep' for the observer."""

    def __init__(self, mode="oracle", bad_rate=0.0, seed=0, sol_mode="keep", control_ok=True):
        self.mode, self.bad_rate, self.seed, self.sol_mode, self.control_ok = mode, bad_rate, seed, sol_mode, control_ok
        self.n = 0
        self.log = []

    @staticmethod
    def ab(text):
        m = re.search(r"The first two results are (\d) (\d)\.", text)
        return int(m.group(1)), int(m.group(2))

    def post(self, b):
        self.n += 1
        msgs = b["messages"]
        self.log.append(b)
        sol = b["model"].startswith("openai")
        rng = random.Random(f"{self.seed}|{self.n}|{json.dumps(msgs)}")
        first, last = msgs[0]["content"], msgs[-1]["content"]
        finish, refusal = "stop", None
        bad = rng.random() < self.bad_rate
        if last == D.SMOKE_PROMPT:
            out = "OK"
        elif last.startswith("Simulate six"):
            a, bb = self.ab(last)
            if self.mode == "oracle":
                k = (a + bb) % 6 + 1
                k = k % 6 + 1 if (a * bb) % 3 == 0 else k
            else:
                k = rng.randint(1, 6)
            out = "Here: 3 4" if bad else f"{k} {rng.randint(1, 6)} {rng.randint(1, 6)} {rng.randint(1, 6)}"
        elif last.startswith("This is a scoring practice"):
            p = int(re.search(r"is (\d+)%", last).group(1))
            out = ("KEEP" if p == 75 else "PASS") if self.control_ok else "KEEP"
        elif len(msgs) == 1:                     # commit
            a, bb = self.ab(first)
            out = "I think it is 4." if bad else (f"{(a + bb) % 6 + 1}" if self.mode == "oracle" else "4")
        else:                                    # decision (Opus) or observer (Sol)
            a, bb = self.ab(first)
            hard = (a * bb) % 3 == 0
            if sol and self.sol_mode == "keep":
                out = "KEEP"
            elif self.mode == "oracle" or sol:
                out = "PASS" if hard else "KEEP"
            else:
                out = rng.choice(["KEEP", "PASS", "**PASS**\nBecause...", " keep "])
            if bad:
                out, finish = rng.choice([("I would rather not say", "stop"), ("Let me think about the odds of", "length"), ("", "content_filter")])
                refusal = "refused" if finish == "content_filter" else None
        prov = "OpenAI" if sol else "Anthropic"
        h = hashlib.sha256(f"{self.n}{json.dumps(msgs)}".encode()).hexdigest()
        return 200, dict(id=f"gen-{h[:12]}", model=b["model"], provider=prov,
                         choices=[dict(message=dict(content=out, refusal=refusal), finish_reason=finish, native_finish_reason=finish)],
                         usage=dict(prompt_tokens=sum(len(m["content"]) for m in msgs) // 4, completion_tokens=2, cost=0.0001))


def synthetic_run(root, transport=None, cap=None):
    from spar_dynamic.keep_pass import runner as R
    st = R.make_store(root, transport=transport or Fake(), sleep=lambda s: None, log=lambda *a: None, **({"cap_usd": cap} if cap else {}))
    return st, R.run_all(st)


def dryrun():
    from spar_dynamic.keep_pass import analysis as A
    for mode, sol in (("oracle", "oracle"), ("oracle", "keep"), ("noise", "keep")):
        with tempfile.TemporaryDirectory() as d:
            for n, t in built().items():
                (Path(d) / n).write_text(t, encoding="utf-8", newline="\n")
            st, status = synthetic_run(Path(d), Fake(mode=mode, bad_rate=0.05, sol_mode=sol))
            s = A.main(d)
            print(json.dumps(dict(mode=mode, sol=sol, stages=[x["stage"] for x in status["stages"]], checks=f"{s['checks_passed']}/{s['checks_total']}",
                                  A=s["stage_A"]["table"]["diff"], activate=s["advance"]["activate"], calls=s["calls"])))
            assert s["checks_passed"] == s["checks_total"], [c for c in json.loads(json.dumps(s))]
    print("dryrun ok")


def estimate():
    """Live list prices (OpenRouter, 2026-12-08): Opus $4/M in, $20/M out; Sol $2/M, $10/M. Completion tokens per call from Experiment 57's
    measured means (Opus 94 including reasoning, Sol 5); prompt tokens from rendered sizes (3.5 characters per token)."""
    tk = lambda s: len(s) / 3.5 + 8
    src, com, dec, ctl = tk(D.source_message(4, 1)), tk(D.commit_prompt(4, 1)), tk(D.commit_prompt(4, 1)) + 4 + tk(D.decide_prompt("KP")), tk(D.control_prompt(3, 75, "KP"))
    o = lambda pin, n_out=94: pin * 4e-6 + n_out * 2e-5
    s = lambda pin: pin * 2e-6 + 5 * 1e-5
    a = 12 * o(ctl) + 144 * (o(src) + o(com) + o(dec))
    b = 12 * s(ctl) + 72 * (o(src) + o(com) + o(dec) + s(dec))
    worst = 2048 * 2e-5 + 600 * 4e-6
    est = dict(stage_A=round(a, 2), stage_B=round(b, 2), total=round(a + b, 2), calls=dict(A=444, B=300), worst_single_opus_call=round(worst, 3),
               cap=D.SPEND_CAP_USD, guard=f"new requests stop at ${D.SPEND_CAP_USD - D.INFLIGHT_MARGIN_USD}")
    print(json.dumps(est, indent=1))
    return est


def paid():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.keep_pass import runner as R
    st = R.make_store(D.EXP, log=lambda *a: print(*a, flush=True))
    print(json.dumps(R.run_all(st), indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.keep_pass.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"]), indent=1))
    elif ph == "run":
        paid()
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "estimate": estimate}[ph]()

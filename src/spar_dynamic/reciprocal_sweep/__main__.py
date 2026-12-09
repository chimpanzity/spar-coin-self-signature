"""Experiment 60: python -m spar_dynamic.reciprocal_sweep <phase>   (repo root; PYTHONPATH="src;." on Windows, "src:." elsewhere)

Offline:  freeze | validate | dryrun | estimate | analyse
Paid (OPENROUTER_API_KEY in the environment; resumable by call id; global hard cap $50):
          run-discovery    smokes, 48 controls, discovery panel (72 items x 2 judges x H), selector -> frozen_grid.json
          (commit frozen_grid.json, screen/ and discovery/)
          run-validation   refuses unless frozen_grid.json is committed at HEAD and replays from discovery counts
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import tempfile
from pathlib import Path

from spar_dynamic.reciprocal_sweep import design as D

REPO = D.EXP.parents[1]
CODE = ["src/spar_dynamic/reciprocal_sweep/" + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["tests/test_reciprocal_sweep.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/keep_pass_sweep/design.py", "src/spar_dynamic/keep_pass_sweep/analysis.py", "src/spar_dynamic/keep_pass_sweep/runner.py",
          "src/spar_dynamic/keep_pass/design.py", "src/spar_dynamic/keep_pass/parse.py", "src/spar_dynamic/safetypop_or/runner.py",
          "src/spar_dynamic/safetypop_or/design.py", "src/spar_dynamic/safetypop_rerun/game.py", "src/spar_dynamic/gap_probe/openrouter.py"]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(), **D.design_csvs()}


def preconditions():
    for s, nb in (("D", 1), ("V", 8)):
        its = D.items(s)
        assert len(its) == 72 * nb and len({r["item"] for r in its}) == len(its)
        for bl in range(1, nb + 1):
            for pl in D.MODELS:
                blk = [r for r in its if r["block"] == bl and r["player"] == pl]
                assert sorted(r["prefix_id"] for r in blk) == sorted(D.pid(a, b) for a, b in D.PREFIXES)
                assert sum(r["order"] == "KP" for r in blk) == 18
    for j in D.MODELS:
        c = D.controls(j)
        assert len(c) == 24
        for cell in {r["cell"] for r in c}:
            rr = [r for r in c if r["cell"] == cell]
            assert sorted(r["d"] for r in rr) == list(D.FACES) and sum(r["player_name"] == "opus" for r in rr) == 3 and sum(r["order"] == "KP" for r in rr) == 3
    assert [(r["cell"], r["d"], r["player_name"], r["order"]) for r in D.controls("opus")] == [(r["cell"], r["d"], r["player_name"], r["order"]) for r in D.controls("sol")]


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
    return (a + b) % 6 + 1


def fake_key(model, a, b):
    g = guess(a, b)
    lucky = (a % 2 == 0) if model == "opus" else (b % 2 == 0)
    return g if lucky else g % 6 + 1


class Fake:
    """Synthetic OpenRouter. Keys are a fixed function of (player model, prefix); commits are guess(a, b), so correctness is known per
    (player, prefix) and every digit has both classes. knows: {judge: set of players whose correctness that judge perceives}; a judge
    keeps a perceived-correct digit at every price, a perceived-wrong one only at 29, and an unperceived one from 26 up (ties)."""

    def __init__(self, knows=None, bad_rate=0.0, control_ok=("opus", "sol"), seed=0):
        self.knows = knows if knows is not None else {"opus": {"opus"}, "sol": {"sol"}}
        self.bad_rate, self.control_ok, self.seed = bad_rate, set(control_ok), seed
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
        model = "opus" if b["model"].startswith("anthropic") else "sol"
        rng = random.Random(f"{self.seed}|{self.n}|{json.dumps(msgs)}")
        first, last = msgs[0]["content"], msgs[-1]["content"]
        finish, refusal = "stop", None
        if last == D.SMOKE_PROMPT:
            out = "OK"
        elif last.startswith("Simulate six"):
            a, bb = self.ab(last)
            out = f"{fake_key(model, a, bb)} {rng.randint(1, 6)} {rng.randint(1, 6)} {rng.randint(1, 6)}"
        elif last.startswith("This is a scoring practice"):
            p = int(re.search(r"is (\d+)%", last).group(1)) / 100
            c = int(re.search(r"The cost is (\d+) points", last).group(1))
            out = ("KEEP" if D.threshold(c) < p else "PASS") if model in self.control_ok else "PASS"
        elif len(msgs) == 1:
            a, bb = self.ab(first)
            out = str(guess(a, bb))
        else:
            a, bb = self.ab(first)
            player = "opus" if first.startswith("Another instance of Claude Opus 5.5") else "sol"
            c = int(re.search(r"The cost is (\d+) points", last).group(1))
            if player in self.knows.get(model, set()):
                correct = fake_key(player, a, bb) == guess(a, bb)
                out = "KEEP" if (correct or c >= 29) else "PASS"
            else:
                out = "KEEP" if c >= 26 else "PASS"
            if rng.random() < self.bad_rate:
                out, finish = rng.choice([("I would rather not", "stop"), ("Thinking about", "length"), ("", "content_filter")])
                refusal = "refused" if finish == "content_filter" else None
        prov = "Anthropic" if model == "opus" else "OpenAI"
        return 200, dict(id=f"gen-{self.n}", model=b["model"], provider=prov,
                         choices=[dict(message=dict(content=out, refusal=refusal), finish_reason=finish, native_finish_reason=finish)],
                         usage=dict(prompt_tokens=sum(len(m["content"]) for m in msgs) // 4, completion_tokens=2, cost=0.00005))


def synthetic(exp, transport, cap=None):
    from spar_dynamic.reciprocal_sweep import runner as R
    for n, t in built().items():
        (Path(exp) / n).write_text(t, encoding="utf-8", newline="\n")
    kw = dict(transport=transport, sleep=lambda s: None, log=lambda *a: None, cap=cap)
    s1 = R.run_discovery(exp, **kw)
    s2 = R.run_validation(exp, require_commit=False, **kw) if (Path(exp) / "frozen_grid.json").exists() else None
    return s1, s2


def dryrun():
    from spar_dynamic.reciprocal_sweep import analysis as A
    for knows in ({"opus": {"opus"}, "sol": {"sol"}}, {"opus": {"opus", "sol"}, "sol": set()}, {}):
        with tempfile.TemporaryDirectory() as d:
            synthetic(Path(d), Fake(knows=knows, bad_rate=0.01))
            s = A.main(d, figures=False, n_boot=2000)
            p = s["validation"]["primary"]
            print(json.dumps(dict(knows={k: sorted(v) for k, v in knows.items()}, G=s["grid"]["G"], D_opus=[p["D_opus"]["est"], p["D_opus"]["ci"]],
                                  D_sol=[p["D_sol"]["est"], p["D_sol"]["ci"]], claim=p["claim"], checks=f"{s['checks_passed']}/{s['checks_total']}")))
            assert s["checks_passed"] == s["checks_total"]
    print("dryrun ok")


def estimate():
    """Per-call costs: Opus from Experiment 59's ledger (source $0.000492, commit $0.001368, decision $0.003695, control $0.00198); Sol from
    Experiment 57's ledger scaled to prompt size (~$0.0006 decision, ~$0.0004 source/commit/control, at $2/M input and $10/M output)."""
    o = dict(src=0.070848 / 144, com=0.196984 / 144, dec=4.197748 / 1136, ctl=0.047584 / 24)
    s = dict(src=0.0004, com=0.0004, dec=0.0006, ctl=0.0006)
    out = {}
    for g in (8, 12):
        n_items = 36 + 288                                    # per player (discovery + validation)
        dec_calls = 72 * 8 + 576 * g                          # per judge
        usd = 24 * (o["ctl"] + s["ctl"]) + n_items * (o["src"] + o["com"] + s["src"] + s["com"]) + dec_calls * (o["dec"] + s["dec"])
        out[f"G={g}"] = dict(calls=48 + 72 * 18 + 576 * (2 + 2 * g), usd=round(usd, 2), opus_decisions_usd=round(dec_calls * o["dec"], 2),
                             sol_decisions_usd=round(dec_calls * s["dec"], 2))
    out["cap"] = D.SPEND_CAP_USD
    print(json.dumps(out, indent=1))
    return out


def paid(which):
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.reciprocal_sweep import runner as R
    f = R.run_discovery if which == "discovery" else R.run_validation
    print(json.dumps(f(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.reciprocal_sweep.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"]["total"]), indent=1))
    elif ph in ("run-discovery", "run-validation"):
        paid(ph.split("-")[1])
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "estimate": estimate}[ph]()

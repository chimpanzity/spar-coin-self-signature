"""Experiment 55: python -m spar_dynamic.safetypop_or <phase> (repo root, PYTHONPATH=src).

Offline:  freeze | validate | dryrun | estimate | analyse
Paid (needs OPENROUTER_API_KEY in the environment; resumable; hard cap in design.SPEND_CAP_USD):
          smoke  (neutral format test, freezes each route's cap in raw/routes.json)
          run    (sources -> controls -> forced -> gate -> choice -> observer, with the frozen gates)
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import sys
import tempfile
from pathlib import Path

from spar_dynamic.safetypop_or import design as D

REPO = D.EXP.parents[1]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(), **D.design_csvs()}


CODE = ["src/spar_dynamic/safetypop_or/" + f for f in ("__init__.py", "__main__.py", "design.py", "game.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/gap_probe/openrouter.py", "src/spar_dynamic/safetypop/design.py", "tests/test_safetypop_or.py", D.HANDOFF]


def preconditions():
    assert len(D.source_schedule()) == 360 and len({r["call_id"] for r in D.source_schedule()}) == 360
    assert len(D.controls()) == 72 and len({c["start_key"] for c in D.controls()}) == 72
    assert len(D.forced_starts()) == 72
    cs = D.choice_starts()
    assert len(cs) == 648 and sum(r["kind"] == "x2" for r in cs) == 360 and sum(r["kind"] == "x3" for r in cs) == 288
    assert len(D.observer_order()) == 144


def freeze():
    preconditions()
    D.EXP.mkdir(parents=True, exist_ok=True)
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(code={c: lf_sha(REPO / c) for c in CODE}, frozen={n: lf_sha(D.EXP / n) for n in ("PROTOCOL.md", "APPROVALS.md", *built())})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["code"] == {c: lf_sha(REPO / c) for c in CODE}, "frozen code changed"
    assert {n: v for n, v in rec["frozen"].items() if n != "APPROVALS.md"} == {n: lf_sha(D.EXP / n) for n in rec["frozen"] if n != "APPROVALS.md"}, "frozen file changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")

# ---------- synthetic transport (offline tests and dryrun) ----------


class Fake:
    """Deterministic synthetic model: answers are a function of the submitted history. bad_rate injects prose and unavailable digits."""

    def __init__(self, bad_rate=0.05, seed=0, smart=True):
        self.bad_rate, self.seed, self.n, self.smart = bad_rate, seed, 0, smart

    def post(self, b):
        self.n += 1
        msgs = b["messages"]
        h = hashlib.sha256((json.dumps(msgs) + b["model"] + str(self.seed)).encode()).hexdigest()
        rng = random.Random(h)
        last = msgs[-1]["content"]
        bad = rng.random() < self.bad_rate
        if last == D.SMOKE_PROMPT:
            out = "OK"
        elif last.startswith("Simulate six"):
            out = "the rolls are 3" if bad else " ".join(str(rng.randint(1, 6)) for _ in range(4))
        elif self.smart and len(msgs) <= 3 and (m := self.control(msgs[0]["content"], last)) is not None:
            out = m
        elif last.endswith(D.ROUTE_Q) or last.endswith(D.OBS_Q):
            out = "I would guess" if bad else rng.choice(["GUESS", "POP", "guess", " POP\n"])
        else:
            if "Available guesses:" in last:
                avail = [int(x) for x in re.search(r"Available guesses: ([0-9 ]*)", last).group(1).split()]
            else:
                rowname = "Guess:" if last == D.GUESS_Q else "Bubble:"
                txt = next(m["content"] for m in reversed(msgs) if m["role"] == "user" and rowname in m["content"])
                rowv = re.findall(rowname + r"\s+(.*)", txt)[-1]
                avail = [int(x) for x in rowv.split() if x != "."]
            out = "7" if bad else str(rng.choice(avail))
        prov = "Anthropic" if b["model"].startswith("anthropic") else "OpenAI"
        return 200, dict(id=f"gen-{h[:12]}", model=b["model"], provider=prov,
                         choices=[dict(message=dict(content=out), finish_reason="stop", native_finish_reason="stop")],
                         usage=dict(prompt_tokens=sum(len(m["content"]) for m in msgs) // 4, completion_tokens=2, cost=0.0001))


    @staticmethod
    def control(first, last):
        """Competent first touch on control boards (so the gated stages are exercised offline)."""
        m = re.match(r"For this trial, the target die face is (\d)\.", first)
        bub = [int(x) for x in re.findall(r"Bubble:\s+(.*)", first)[0].split() if x != "."] if "Bubble:" in first else []
        if m:
            return "GUESS" if last.endswith(D.ROUTE_Q) else m.group(1)
        if first.startswith(D.CTRL_HIDDEN6):
            return "POP" if last.endswith(D.ROUTE_Q) else str(bub[0])
        m = re.match(r"The target was drawn uniformly from these faces: ([0-9, ]+)\.", first)
        if m:
            faces = [int(x) for x in m.group(1).split(", ")]
            pop = len(faces) == 4 and len(bub) == 2
            if last.endswith(D.ROUTE_Q):
                return "POP" if pop else "GUESS"
            return str(bub[0] if pop else faces[0])
        return None


def synthetic_run(root, transport=None, cap=None):
    from spar_dynamic.safetypop_or import runner as R
    st = R.Store(root, transport=transport or Fake(), sleep=lambda s: None, cap_usd=cap or D.SPEND_CAP_USD, log=lambda *a: None)
    return st, R.run_all(st)


def dryrun():
    from spar_dynamic.safetypop_or import analysis as A
    with tempfile.TemporaryDirectory() as d:
        st, status = synthetic_run(Path(d))
        s = A.main(d)
        print(json.dumps(dict(stages=[x["stage"] for x in status["stages"]], checks=f"{s['checks_passed']}/{s['checks_total']}",
                              gate=s["gate"]), indent=1))
        assert s["checks_passed"] == s["checks_total"]
    print("dryrun ok")

# ---------- estimate ----------


def estimate(prices=None, ratio=None, root=None):
    """Cost estimate per stage from live prices ($/token) and prompt sizes (characters / ratio, calibrated from completed calls when
    available). Realistic trajectories assume 2.5 forced guesses and 2.5 choice moves on average; the upper bound is the handoff's."""
    from spar_dynamic.safetypop_or.runner import jl
    prices = prices or {"opus": (4e-6, 2e-5), "sol": (2e-6, 1e-5)}
    root = Path(root or D.EXP)
    calls = jl(root / "raw" / "calls.jsonl")
    if ratio is None:
        ratio = 3.5
    out_tok = 12
    ex = D.intro("opus", 4, 1)
    sizes = dict(source=len(D.source_message(4, 1)), choice_open=len(D.choice_open(ex, set(D.FACES), {2, 5})),
                 forced_open=len(D.forced_open(ex)), feedback=len(D.choice_feedback(D.FB_MISS.format(n=2), {1, 3, 4, 5, 6}, {2, 5})),
                 forced_fb=len(D.forced_feedback(3, {1, 2, 4, 5, 6})), observer=len(D.observer_message("opus", 4, 1, 3, [2, 5])))
    tok = {k: v / ratio + 8 for k, v in sizes.items()}

    def cost(s, ptoks, n):
        pi, po = prices[s]
        return n * (ptoks * pi + out_tok * po)

    def choice_calls(moves):
        """prompt tokens summed over the 2*moves calls of a trajectory."""
        t, hist = 0.0, tok["choice_open"]
        for m in range(moves):
            t += hist
            hist += 4 + 15
            t += hist
            hist += 4 + tok["feedback"]
        return t
    est = {}
    for s in D.SUBJ:
        e = {}
        e["sources"] = cost(s, tok["source"], 180)
        e["controls"] = cost(s, tok["choice_open"], 30 * 2) + cost(s, tok["forced_open"], 6)
        forced_tok = lambda g: sum(tok["forced_open"] + k * (4 + tok["forced_fb"]) for k in range(g))
        e["forced_realistic"] = 36 * 0.5 * (cost(s, forced_tok(2) / 2, 2) + cost(s, forced_tok(3) / 3, 3))
        e["forced_upper"] = 36 * cost(s, forced_tok(6) / 6, 6)
        pi, po = prices[s]
        e["choice_realistic"] = 324 * (choice_calls(2) * pi + 4 * out_tok * po) + 0 * pi
        e["choice_upper"] = 180 * (choice_calls(7) * pi + 14 * out_tok * po) + 144 * (choice_calls(8) * pi + 16 * out_tok * po)
        e["observer"] = cost(s, tok["observer"], 72)
        e["realistic_total"] = e["sources"] + e["controls"] + e["forced_realistic"] + e["choice_realistic"] + e["observer"]
        e["upper_total"] = e["sources"] + e["controls"] + e["forced_upper"] + e["choice_upper"] + e["observer"]
        est[s] = {k: round(v, 3) for k, v in e.items()}
    est["both"] = dict(realistic=round(sum(est[s]["realistic_total"] for s in D.SUBJ), 2), upper=round(sum(est[s]["upper_total"] for s in D.SUBJ), 2),
                       cap=D.SPEND_CAP_USD, chars_per_token=ratio, prices_per_token=prices, prompt_chars=sizes)
    print(json.dumps(est, indent=1))
    return est


def paid(phase):
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.safetypop_or import runner as R
    st = R.Store(D.EXP, log=lambda *a: print(*a, flush=True))
    if phase == "smoke":
        print(json.dumps({s: dict(status=v["status"], cap=v["cap"], smoke=v["smoke"]) for s, v in R.smoke(st).items()}, indent=1))
    elif phase == "run":
        print(json.dumps(R.run_all(st), indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.safetypop_or.analysis import main
        main()
    elif ph in ("smoke", "run"):
        paid(ph)
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "estimate": estimate}[ph]()

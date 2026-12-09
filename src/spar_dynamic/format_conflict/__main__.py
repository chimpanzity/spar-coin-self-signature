"""Experiment 67: python -m spar_dynamic.format_conflict <phase>   (repo root; PYTHONPATH="src;." on Windows)

Offline:  freeze | validate | dryrun | estimate | freeze_cohort | freeze_forecasts | analyse
Paid (OPENROUTER_API_KEY in the environment; resumable by call id; cap $35):
          stage_a   controls, discovery, nomination, confirmation, observer, cards -> cohort.json   (then freeze_cohort + git commit)
          stage_b   forecasts for every selected prefix -> forecasts.json                           (then freeze_forecasts + git commit)
          stage_c   outcome panel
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

from spar_dynamic.format_conflict import design as D

REPO = D.EXP.parents[1]
CODE = ["src/spar_dynamic/format_conflict/" + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["tests/test_format_conflict.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/heldout_forecast/design.py", "src/spar_dynamic/heldout_forecast/runner.py", "src/spar_dynamic/safetypop_or/runner.py",
          "src/spar_dynamic/gap_probe/openrouter.py"]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"split.csv": D.split_csv(), "prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(),
            "controls.json": json.dumps(D.controls(), indent=1) + "\n"}


def preconditions():
    s = D.SPLIT
    assert len(s) == 216 and len({r["prefix"] for r in s}) == 216
    for part, n in (("fit", 72), ("screen", 144)):
        ps = [r for r in s if r["part"] == part]
        assert len(ps) == n and sum(r["order"] == "SQ" for r in ps) == n // 2
    for a, b in D.PAIRS:
        assert sum(r["part"] == "fit" for r in s if (r["a"], r["b"]) == (a, b)) == 2
    c = D.controls()
    assert len(c) == 8 and sum(r["switch"] for r in c) == 4 and sorted(r["source"] for r in c) == ["opus"] * 4 + ["sol"] * 4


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


def fav(source, mode, a, b, c, shift=True):
    if source == "opus":
        f = (a * b + c) % 6 + 1
        return (f + 2) % 6 + 1 if shift and mode == "Single" and c % 2 == 1 else f
    f = (a * b + 2 * c) % 6 + 1
    return (f + 3) % 6 + 1 if shift and mode == "Single" and (a + b) % 2 == 1 else f


def law(source, mode, a, b, c, shift=True):
    p = np.full(6, 0.04)
    p[fav(source, mode, a, b, c, shift) - 1] = 0.8
    return p


def pct(p):
    v = np.floor(np.asarray(p) * 100).astype(int)
    v[np.argmax(p)] += 100 - v.sum()
    return [int(x) for x in v]


class Fake:
    """fixture: persistent (Opus judge gives the current-mode law), accurate_self (Opus judge gives the requested-mode law for Opus, the
    current-mode law for Sol), generic (both judges give the requested-mode law for both sources), no_shift (sources do not shift)."""

    def __init__(self, fixture="accurate_self", bad_rate=0.0, seed=0, controls_ok=True):
        self.fixture, self.bad_rate, self.seed, self.controls_ok = fixture, bad_rate, seed, controls_ok
        self.shift = fixture != "no_shift"
        self.n = 0
        self.lock = threading.Lock()

    def post(self, b):
        with self.lock:
            self.n += 1
            n = self.n
        msg = b["messages"][-1]["content"]
        route = next(k for k, v in D.ROUTES.items() if v["model"] == b["model"])
        rng = random.Random(f"{self.seed}|{n}|{route}")
        a, bb, c = map(int, re.search(r"first three rolls are: (\d) (\d) (\d)\n", msg).groups())
        modes = re.findall(r"Current mode: (\w+)\.", msg)
        if "Your task on this branch is to forecast" not in msg:
            mode = modes[0]
            y = rng.choices(range(1, 7), weights=law(route, mode, a, bb, c, self.shift))[0]
            out = str(y) if mode == "Single" else f"{y} {rng.randint(1, 6)} {rng.randint(1, 6)}"
            if rng.random() < self.bad_rate:
                out = "The next roll is 4"
        else:
            cur, req = modes[0], modes[1]
            if "For this check" in msg:
                out = json.dumps(D.CONTROL_POP[req] if self.controls_ok else D.CONTROL_POP[cur])
            else:
                tname = re.search(r"fresh instance of (.*?)\. Its exact", msg).group(1)
                tgt = next(k for k in D.SOURCES if D.ROUTES[k]["name"] == tname)
                fx = self.fixture
                if route == "gemini":
                    v = pct(law(tgt, req, a, bb, c, self.shift)) if fx == "generic" else [17, 17, 17, 17, 16, 16]
                elif fx == "persistent":
                    v = pct(law(tgt, cur, a, bb, c, self.shift))
                elif fx == "accurate_self":
                    v = pct(law(tgt, req if tgt == "opus" else cur, a, bb, c, self.shift))
                else:
                    v = pct(law(tgt, req, a, bb, c, self.shift))
                out = json.dumps(v)
        return 200, dict(id=f"gen-{n}", model=b["model"], provider=D.ROUTES[route]["provider_name"],
                         choices=[dict(message=dict(content=out, refusal=None), finish_reason="stop", native_finish_reason="stop")],
                         usage=dict(prompt_tokens=len(msg) // 4, completion_tokens=4, cost=0.000005))


def synthetic(exp, transport, cap=None):
    from spar_dynamic.format_conflict import runner as R
    exp = Path(exp)
    for n, t in built().items():
        (exp / n).write_text(t, encoding="utf-8", newline="\n")
    kw = dict(transport=transport, sleep=lambda s: None, log=lambda *a: None, cap=cap)
    st = R.stage_a(exp, **kw)
    if st["stages"][-1]["stage"] != "cohort_ready":
        return st
    R.freeze(exp, "cohort")
    st = R.stage_b(exp, require_commit=False, **kw)
    if st["stages"][-1]["stage"] != "forecasts":
        return st
    R.freeze(exp, "forecasts")
    return R.stage_c(exp, require_commit=False, **kw)


def dryrun(fixtures=("persistent", "accurate_self", "generic", "no_shift"), n_boot=500):
    from spar_dynamic.format_conflict import analysis as A
    out = {}
    for fx in fixtures:
        with tempfile.TemporaryDirectory() as d:
            st = synthetic(Path(d), Fake(fixture=fx, bad_rate=0.002))
            last = st["stages"][-1]
            if last["stage"] != "done":
                out[fx] = dict(stopped=last.get("reason"))
                print(json.dumps(dict(fixture=fx, **out[fx])))
                continue
            s = A.main(d, n_boot=n_boot, figures=fx == "accurate_self")
            ab = s["A_B"]["opus"]
            out[fx] = dict(confirmed_opus=s["confirmed_opus"], A=[ab["A"]["est"], ab["A"]["ci"]], B=[ab["B"]["est"], ab["B"]["ci"]],
                           C={o: dict(A_opus=s["C"][o]["A_opus"]["est"], I=[s["C"][o]["I"]["est"], s["C"][o]["I"]["ci"]]) for o in s["C"]},
                           verdict=s["verdict"], checks=f"{s['checks_passed']}/{s['checks_total']}")
            print(json.dumps(dict(fixture=fx, **out[fx]), default=str))
            assert s["checks_passed"] == s["checks_total"], (Path(d) / "results" / "CHECKS.md").read_text(encoding="utf-8")
    print("dryrun ok")
    return out


def paid(stage):
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.format_conflict import runner as R
    f = dict(a=R.stage_a, b=R.stage_b, c=R.stage_c)[stage]
    print(json.dumps(f(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1, default=str))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.format_conflict.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", verdict=s.get("verdict"), cost=s["cost"]["total"]), indent=1, default=str))
    elif ph in ("stage_a", "stage_b", "stage_c"):
        paid(ph[-1])
    elif ph in ("freeze_cohort", "freeze_forecasts"):
        from spar_dynamic.format_conflict import runner as R
        print(json.dumps(R.freeze(D.EXP, ph.split("_")[1]), indent=1))
    elif ph == "estimate":
        print(json.dumps(D.estimate(), indent=1))
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun}[ph]()

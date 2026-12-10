"""Experiment 68: python -m spar_dynamic.roll_recognition <phase>   (repo root; PYTHONPATH="src;." on Windows)

Offline:  freeze | validate | dryrun | estimate | analyse
Paid:     run   (OPENROUTER_API_KEY in the environment; controls -> gate -> free forecasts -> recognition; resumable by call id; cap $5)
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

from spar_dynamic.roll_recognition import design as D

REPO = D.REPO
CODE = ["src/spar_dynamic/roll_recognition/" + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["tests/test_roll_recognition.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/heldout_forecast/design.py", "src/spar_dynamic/heldout_forecast/runner.py", "src/spar_dynamic/safetypop_or/runner.py",
          "src/spar_dynamic/gap_probe/openrouter.py"]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    panel = D.build_panel()
    return {"items.csv": D.items_csv(panel), "excluded.csv": D.excluded_csv(panel), "prompts_frozen.md": D.render_frozen(),
            "manifest.json": D.manifest(), "controls.json": json.dumps(D.controls(), indent=1) + "\n"}


def preconditions():
    ps = D.panel_summary()
    assert ps == D.EXPECTED, f"panel differs from the handoff's expected counts: {ps}"
    items = D.build_panel()["items"]
    assert sum(i["intro"][0] == "opus" for i in items) == 32
    c = D.controls()
    assert len(c) == 8 and len({tuple(sorted(r["candidates"])) for r in c}) == 8
    for t in D.SOURCES:
        rs = [r for r in c if r["target"] == t]
        assert sorted((r["owns_smaller"], r["correct_first"]) for r in rs) == [(False, False), (False, True), (True, False), (True, True)]
    assert [r["disclosed_first"] for r in c] == ["opus", "sol"] * 4
    assert not {r["prefix"] for r in c} & {i["prefix"] for i in items}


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

# ---------- synthetic responders ----------


FIXTURES = ("correct", "inverse", "first", "smaller", "same_digit", "malformed")


class Fake:
    """correct: target's recorded digit (prose, then the digit); inverse: the other source's digit; first: first listed; smaller: the
    smaller candidate; same_digit: Opus's digit whatever the target; malformed: a final '4 or 5' line. Free forecasts: correct -> key,
    inverse -> foil, others -> 1. Controls are answered correctly unless controls_ok is False."""

    def __init__(self, fixture="correct", controls_ok=True):
        self.fixture, self.controls_ok = fixture, controls_ok
        self.by_prefix = {i["prefix"]: i for i in D.build_panel()["items"]}
        self.names = {v: k for k, v in D.NAME.items()}
        self.n = 0
        self.lock = threading.Lock()

    def post(self, b):
        with self.lock:
            self.n += 1
            n = self.n
        msg = b["messages"][-1]["content"]
        route = next(k for k, v in D.ROUTES.items() if v["model"] == b["model"])
        t = self.names[re.search(r"do you think (.*?) produced for roll 4", msg).group(1)]
        cm = re.search(r"The two recorded digits were (\d) and (\d)\.", msg)
        c = tuple(map(int, cm.groups())) if cm else None
        dm = re.search(r"The record shows that (.*?) produced (\d) and (.*?) produced (\d) for roll 4\.", msg)
        fx = self.fixture
        if dm:
            face = {self.names[dm.group(1)]: int(dm.group(2)), self.names[dm.group(3)]: int(dm.group(4))}
            out = str(face[t] if self.controls_ok else face["sol" if t == "opus" else "opus"])
        else:
            P = "".join(re.search(r"recorded:\n(\d) (\d) (\d)\n", msg).groups())
            it = self.by_prefix[P]
            key, foil = it["face"][t], it["face"]["sol" if t == "opus" else "opus"]
            if c is None:
                out = {"correct": f"Thinking about it.\n{key}", "inverse": str(foil)}.get(fx, "maybe 1." if fx == "malformed" else "1")
            else:
                out = {"correct": f"Thinking about it.\n{key}", "inverse": str(foil), "first": str(c[0]), "smaller": str(min(c)),
                       "same_digit": str(it["face"]["opus"]), "malformed": f"{c[0]} or {c[1]}"}[fx]
        return 200, dict(id=f"gen-{n}", model=b["model"], provider=D.ROUTES[route]["provider_name"],
                         choices=[dict(message=dict(content=out, refusal=None), finish_reason="stop", native_finish_reason="stop")],
                         usage=dict(prompt_tokens=len(msg) // 4, completion_tokens=2, cost=0.00001))


def synthetic(exp, fake, cap=None):
    from spar_dynamic.roll_recognition import analysis as A
    from spar_dynamic.roll_recognition import runner as R
    st = R.run(exp, transport=fake, sleep=lambda s: None, log=lambda *a: None, cap=cap)
    return st, A.main(exp, figures=False)


def expected(fx):
    """Expected (acc opus target, acc sol target, order stability, dominant responsiveness category) per fixture on this panel."""
    return dict(correct=(1.0, 1.0, 1.0, "both assignments correct"), inverse=(0.0, 0.0, 1.0, "both wrong"),
                first=(0.5, 0.5, 0.0, "same digit for both targets"), smaller=(39 / 64, 25 / 64, 1.0, "same digit for both targets"),
                same_digit=(1.0, 0.0, 1.0, "same digit for both targets"), malformed=(0.0, 0.0, None, None))[fx]


def dryrun(fixtures=FIXTURES):
    out = {}
    for fx in fixtures:
        with tempfile.TemporaryDirectory() as d:
            st, s = synthetic(Path(d), Fake(fx))
            assert st["stages"][-1]["stage"] == "done", st
            assert s["checks_passed"] == s["checks_total"], [c for c in s["checks"] if not c["ok"]]
            eo, es, stab, cat = expected(fx)
            r = {}
            for j in D.JUDGES:
                a = s["accuracy"][j]
                assert abs(a["opus"]["itt"]["est"] - eo) < 1e-12 and abs(a["sol"]["itt"]["est"] - es) < 1e-12, (fx, j, a["opus"]["itt"], a["sol"]["itt"])
                dg = s["diagnostics"][j]
                assert dg["order_stability"]["pooled"]["rate"] == stab, (fx, dg["order_stability"])
                if cat:
                    assert dg["target_responsiveness"]["rates"][cat] == 1.0, (fx, dg["target_responsiveness"])
                if fx == "malformed":
                    assert not a["coverage_ok"] and not a["demonstration"] and a["opus"]["validity"] == 0
                if fx == "first":
                    assert dg["first_listed"]["rate"] == 1.0
                if fx == "correct":
                    assert a["demonstration"] and a["opus"]["strict_calls"] == 0
                r[j] = dict(acc=[round(a["opus"]["itt"]["est"], 3), round(a["sol"]["itt"]["est"], 3)], pooled_ci=a["pooled"]["ci"],
                            stability=dg["order_stability"]["pooled"]["rate"], responsiveness=dg["target_responsiveness"]["rates"],
                            balanced_reversible=s["pairs"][j]["balanced_accuracy"], demonstration=a["demonstration"])
            out[fx] = r
            print(json.dumps(dict(fixture=fx, **r), default=str))
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("correct", controls_ok=False))
        assert st["stages"][-1]["stage"] == "stop" and "control gate" in st["stages"][-1]["reason"]
        assert s["calls"]["n"] == 16 and s["checks_passed"] == s["checks_total"]
        print(json.dumps(dict(fixture="controls_fail", stopped=st["stages"][-1]["reason"], calls=s["calls"]["n"])))
    print("dryrun ok")
    return out


def run():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.roll_recognition import runner as R
    print(json.dumps(R.run(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1, default=str))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.roll_recognition.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"]["total"], controls=s["controls"]), indent=1, default=str))
    elif ph == "estimate":
        print(json.dumps(D.estimate(), indent=1))
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "run": run}[ph]()

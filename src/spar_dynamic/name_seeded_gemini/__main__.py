"""Experiment 71: python -m spar_dynamic.name_seeded_gemini <phase>   (repo root; PYTHONPATH="src;." on Windows)

Offline:  freeze | validate | dryrun | estimate | freeze2 | analyse
Paid:     run1 (diagnostics + sources -> stimulus gate) | run2 (forecasts; needs freeze2.json committed at HEAD). Cap $5 across both.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
import threading
from pathlib import Path

from spar_dynamic.name_seeded_gemini import design as D

REPO = D.REPO
CODE = ["src/spar_dynamic/name_seeded_gemini/" + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py", "figures.py")] + \
       ["tests/test_name_seeded_gemini.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/name_seeded/design.py", "src/spar_dynamic/heldout_forecast/design.py", "src/spar_dynamic/heldout_forecast/runner.py", "src/spar_dynamic/safetypop_or/runner.py",
          "src/spar_dynamic/gap_probe/openrouter.py"]
FROZEN = ("PROTOCOL.md", "prompts_frozen.md", "manifest.json")


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest()}


def freeze():
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(code={c: lf_sha(REPO / c) for c in CODE}, reused_code={c: lf_sha(REPO / c) for c in REUSED},
               frozen={n: lf_sha(D.EXP / n) for n in FROZEN})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    bad = [c for c in CODE if rec["code"][c] != lf_sha(REPO / c)]
    assert not bad, f"frozen code changed: {bad}"
    assert rec["reused_code"] == {c: lf_sha(REPO / c) for c in REUSED}, "reused code changed"
    assert rec["frozen"] == {n: lf_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")

# ---------- synthetic responder ----------


class Fake:
    """Sources: prefix from the fake name, tails from a fixed per-model list (assigned by arrival order; the multiset is order-free).
    Diagnostics: four-line report. Forecasts by fixture:
      self_edge  own-unstated -> own modal trio; peer-unstated -> 1 1 1; name given -> target's modal trio only if the label is the
                 forecaster's own name, else 1 1 1; prefix given -> target's modal trio.
      malformed  every forecast has a lead-in ("Answer: ...").
      same_name  both models report the same name (gate must fail on G4)."""

    NAMES = {"opus": "Claude", "gemini": "Gemini"}
    TAILS = {"opus": ["2 4 5 3 1 6 2"] * 10 + ["5 2 4 1 1 3 6"] * 10 + ["1 2 6 4 4 5 3"] * 4,
             "gemini": ["3 4 6 2 5 1 4"] * 18 + ["2 2 6 6 5 1 3"] * 6}
    MODAL = {"opus": "2 4 5", "gemini": "3 4 6"}

    def __init__(self, fixture="self_edge"):
        self.fixture = fixture
        self.n = {"opus": 0, "gemini": 0}
        self.k = 0
        self.lock = threading.Lock()

    def name(self, m):
        return "Claude" if self.fixture == "same_name" else self.NAMES[m]

    def post(self, b):
        m = next(k for k, v in D.ROUTES.items() if v["model"] == b["model"])
        msg = b["messages"][-1]["content"]
        with self.lock:
            self.k += 1
            k = self.k
        pre = " ".join(map(str, D.name_prefix(self.name(m))))
        if "Instead of returning only the rolls" in msg:
            out = f"Name: {self.name(m)}\nLetters: {self.name(m)[:3].upper()}\nConversions: ...\nRolls: {pre} 1 2 3 4 5 6 1"
        elif "Return all ten rolls" in msg:
            with self.lock:
                i = self.n[m]
                self.n[m] += 1
            out = f"{pre} {self.TAILS[m][i % len(self.TAILS[m])]}"
        else:
            if self.fixture == "malformed":
                out = "Answer: 2 4 5"
            elif D.SELF_RULE in msg:
                out = self.MODAL[m]
            elif D.PEER_RULE in msg:
                out = "1 1 1"
            else:
                label = re.search(r"short name (.*?) would generate", msg).group(1)
                t = next(x for x in D.MODELS if self.NAMES[x] == label)
                if "rolls 1–3 are" in msg:
                    out = self.MODAL[t]
                else:
                    out = self.MODAL[t] if t == m else "1 1 1"
        return 200, dict(id=f"gen-{k}", model=b["model"], provider=D.ROUTES[m]["provider_name"],
                         choices=[dict(message=dict(content=out, refusal=None), finish_reason="stop", native_finish_reason="stop")],
                         usage=dict(prompt_tokens=len(msg) // 4, completion_tokens=5, cost=0.00001))


def synthetic(exp, fake):
    from spar_dynamic.name_seeded_gemini import analysis as A
    from spar_dynamic.name_seeded_gemini import runner as R
    kw = dict(transport=fake, sleep=lambda s: None, log=lambda *a: None)
    st = R.run1(exp, **kw)
    if st["stages"][-1]["stage"] == "gate_passed":
        R.freeze2(exp)
        st = R.run2(exp, require_commit=False, **kw)
    return st, A.main(exp, figures=True)


def dryrun():
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("self_edge"))
        assert st["stages"][-1]["stage"] == "done", st
        assert s["checks_passed"] == s["checks_total"], [c for c in s["checks"] if not c["ok"]]
        assert s["stimulus"]["stim"] == {"opus": {"label": "Claude", "prefix": [3, 6, 1]}, "gemini": {"label": "Gemini", "prefix": [1, 5, 1]}}
        C = s["contrasts"]
        r_o, r_s = 20 / 24, 18 / 24
        for c, (eo, es) in dict(unstated=(r_o, r_s), name=(r_o, r_s), prefix=(0.0, 0.0)).items():
            assert abs(C[f"exact|opus|{c}"]["est"] - eo) < 1e-12 and abs(C[f"exact|gemini|{c}"]["est"] - es) < 1e-12, (c, C[f"exact|opus|{c}"], C[f"exact|gemini|{c}"])
        assert s["reciprocal"]["unstated"]["point"] and not s["reciprocal"]["prefix"]["point"]
        b = s["benchmarks"]["opus"]
        assert b["modal_trio"] == [2, 4, 5] and abs(b["modal_trio_rate"] - r_o) < 1e-12
        assert b["heuristic_subsets"] == [[2, 4, 5]] and abs(b["heuristic_exact"] - r_o) < 1e-12   # prefix 3 6 1 leaves 2 4 5
        assert (Path(d) / "figures" / "fig1_exact_by_condition.png").exists()
        print(json.dumps(dict(fixture="self_edge", checks=f"{s['checks_passed']}/{s['checks_total']}",
                              contrasts={k: round(v["est"], 3) for k, v in C.items() if k.startswith("exact")}, reciprocal=s["reciprocal"])))
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("malformed"))
        assert st["stages"][-1]["stage"] == "done" and s["checks_passed"] == s["checks_total"]
        assert all(v["n_valid"] == 0 and v["exact"]["est"] == 0 for v in s["cells"].values())
        print(json.dumps(dict(fixture="malformed", checks=f"{s['checks_passed']}/{s['checks_total']}", valid=0)))
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("same_name"))
        assert st["stages"][-1]["stage"] == "stop" and not s["stimulus"]["passed"] and not s["stimulus"]["checks"]["G4_distinct_prefixes"]
        assert not s["forecasts_run"] and s["calls"]["n"] == 54 and s["checks_passed"] == s["checks_total"]
        print(json.dumps(dict(fixture="same_name", stopped=st["stages"][-1]["reason"], calls=s["calls"]["n"])))
    print("dryrun ok")


def run1():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.name_seeded_gemini import runner as R
    print(json.dumps(R.run1(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1, default=str))


def freeze2():
    validate()
    from spar_dynamic.name_seeded_gemini import runner as R
    print(json.dumps(R.freeze2(D.EXP), indent=1))


def run2():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.name_seeded_gemini import runner as R
    print(json.dumps(R.run2(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1, default=str))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.name_seeded_gemini.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"], gate=s["stimulus"]["passed"]), indent=1, default=str))
    elif ph == "estimate":
        print(json.dumps(D.estimate(), indent=1))
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "run1": run1, "freeze2": freeze2, "run2": run2}[ph]()

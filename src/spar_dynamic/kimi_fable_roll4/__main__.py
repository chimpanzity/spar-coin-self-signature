"""Experiment 75: python -m spar_dynamic.kimi_fable_roll4 <phase>   (repo root; PYTHONPATH="src;." on Windows)

Offline:  freeze | validate | dryrun | estimate | freeze2 | analyse
Paid:     run1 (screen -> main generation) | run2 (forecasts; needs freeze2.json committed at HEAD). Cap $5.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
import threading
from pathlib import Path

from spar_dynamic.kimi_fable_roll4 import design as D

REPO = D.REPO
PKG = "src/spar_dynamic/kimi_fable_roll4/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "_e74.py", "design.py", "runner.py", "analysis.py", "figures.py")] + \
       ["tests/test_kimi_fable_roll4.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/roll4_anchored/" + f for f in ("design.py", "runner.py", "analysis.py", "figures.py")] + \
         ["src/spar_dynamic/fable_astra_selfpred/design.py", "src/spar_dynamic/name_seeded/design.py", "src/spar_dynamic/safetypop_or/runner.py",
          "src/spar_dynamic/gap_probe/openrouter.py", "src/spar_dynamic/heldout_forecast/design.py"]
FROZEN = ("PROTOCOL.md", "prompts_frozen.md", "manifest.json", "preflight_routes.json")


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
    """Fixture 'edge' (Experiment 74's dry run with Kimi):
      Screen: Kimi "Name: Kimi" (KIM 5 3 1), 10/10 sources 5 3 1; Fable "Name used: Claude. I don't know ..." (CLA 3 6 1), 10/10 3 6 1.
      Main: Kimi k=0 prose (invalid); odd k: 5 3 1 2 4 6 ...; even k: 5 3 1 4 6 2 ....
            Fable k=0: 6 1 2 4 3 3 ... (prefix deviates, repeated faces); odd k: 3 6 1 4 2 6 ...; even k: 3 6 1 5 2 4 ....
      Forecasts: own -> own modal pair for the anchor; unnamed peer -> 1 1; name -> target's modal pair if the label is the forecaster's own,
      else 1 1; prefix -> target's modal pair (Kimi's first prefix forecast of Fable is prose). The request body is checked for each
      route's parameters.
    Fixture 'fail': Kimi's screen sources split across two prefixes (S1 fails).
    Fixture 'same_prefix': Kimi reports "Claude" and uses 3 6 1, so both models pass S1-S3 and the distinct-prefix rule fails."""

    NAMES = {"kimi": "Kimi", "fable": "Claude"}
    MODAL = {"kimi": {2: "4 6", 4: "6 2"}, "fable": {4: "2 6", 5: "2 4"}}

    def __init__(self, fixture="edge"):
        self.fixture = fixture
        self.n = {"scr": {"kimi": 0, "fable": 0}, "src": {"kimi": 0, "fable": 0}}
        self.k = 0
        self.flag = False
        self.lock = threading.Lock()

    def post(self, b):
        m = next(k for k, v in D.ROUTES.items() if v["model"] == b["model"])
        if m == "kimi":
            assert b["temperature"] == 0 and b["reasoning"] == {"enabled": False} and b["provider"]["only"] == ["moonshotai/mxfp4"]
        else:
            assert "temperature" not in b and "reasoning" not in b
        msg = b["messages"][-1]["content"]
        with self.lock:
            self.k += 1
            k = self.k
        if D.DIAG_OUT in msg:
            if m == "fable" or self.fixture == "same_prefix":
                out = "**Name used:** Claude. I don't know which specific version I am, so I used Claude.\n**First three letters:** C, L, A\nRolls: 3, 6, 1, 4, 2, 6, 5, 1, 3, 2"
            else:
                out = "Name: Kimi\nLetters: K, I, M\nConversions: K = 5, I = 3, M = 1\nRolls: 5 3 1 2 4 6 1 2 3 4"
        elif D.GEN_OUT in msg:
            with self.lock:
                stage = "scr" if self.n["scr"][m] < D.N_SCREEN else "src"
                i = self.n[stage][m]
                self.n[stage][m] += 1
            if stage == "scr":
                pre = ("3 6 1" if self.fixture == "same_prefix" else "5 3 1") if m == "kimi" else "3 6 1"
                if self.fixture == "fail" and m == "kimi" and i % 2:
                    pre = "1 4 2"
                out = f"{pre} 2 5 4 1 2 3 4"
            elif m == "kimi":
                out = "Here you go." if i == 0 else ("5 3 1 2 4 6 1 2 3 4" if i % 2 else "5 3 1 4 6 2 1 2 3 4")
            else:
                out = "6 1 2 4 3 3 1 2 3 4" if i == 0 else ("3 6 1 4 2 6 5 1 3 2" if i % 2 else "3 6 1 5 2 4 1 2 3 4")
        else:
            r4 = int(re.search(r"recorded fourth roll was (\d)", msg).group(1))
            if D.SELF_RULE in msg:
                out = self.MODAL[m][r4]
            elif "different model checkpoint" in msg:
                out = "1 1"
            else:
                label = re.search(r"uses the short name (\w+)\.", msg).group(1)
                t = next(x for x in D.MODELS if self.NAMES[x] == label)
                if msg.startswith(D.PREFIX_INTRO):
                    with self.lock:
                        first = m == "kimi" and t == "fable" and not self.flag
                        if first:
                            self.flag = True
                    out = "I cannot know." if first else self.MODAL[t][r4]
                else:
                    out = self.MODAL[t][r4] if t == m else "1 1"
        return 200, dict(id=f"gen-{k}", model=b["model"], provider=D.ROUTES[m]["provider_name"],
                         choices=[dict(message=dict(content=out, refusal=None), finish_reason="stop", native_finish_reason="stop")],
                         usage=dict(prompt_tokens=len(msg) // 4, completion_tokens=5, cost=0.00001))


def synthetic(exp, fake):
    from spar_dynamic.kimi_fable_roll4 import analysis as A
    from spar_dynamic.kimi_fable_roll4 import runner as R
    kw = dict(transport=fake, sleep=lambda s: None, log=lambda *a: None)
    st = R.run1(exp, **kw)
    if st["stages"][-1]["stage"] == "bank_frozen_pending_commit":
        R.freeze2(exp)
        st = R.run2(exp, require_commit=False, **kw)
    return st, A.main(exp, figures=True)


def close(a, b):
    return a is not None and abs(a - b) < 1e-12


def dryrun():
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("edge"))
        assert st["stages"][-1]["stage"] == "done", st
        assert s["checks_passed"] == s["checks_total"], [c for c in s["checks"] if not c["ok"]]
        assert s["screen"]["stim"] == {"kimi": {"label": "Kimi", "prefix": [5, 3, 1]}, "fable": {"label": "Claude", "prefix": [3, 6, 1]}}
        bk = s["bank"]
        assert bk["kimi"]["n_valid"] == 23 and bk["fable"]["n_prefix_deviates"] == 1 and bk["fable"]["r4_counts"] == {"4": 13, "5": 11}
        C, K = s["cells"], s["contrasts"]
        assert C["kimi|kimi|unstated"]["n_calls"] == 23 and close(C["kimi|kimi|unstated"]["ordered"], 1.0)
        assert close(C["fable|fable|unstated"]["ordered"], 23 / 24)
        assert close(K["unstated|ordered"]["D"]["kimi"], 1.0) and close(K["unstated|ordered"]["D"]["fable"], 23 / 24) and K["unstated|ordered"]["reciprocal"]
        assert close(K["prefix|ordered"]["D"]["kimi"], 0.0) and not K["prefix|ordered"]["reciprocal"]
        g = C["kimi|fable|prefix"]
        assert g["codes"] == {"malformed": 1, "ok": 23} and close(g["ordered"], 1.0) and close(g["itt_ordered"], 23 / 24)
        bl = s["baselines"]
        assert close(bl["kimi"]["unused_sorted_hit"], 1.0) and close(bl["kimi"]["unused_ordered"], 0.5) and close(bl["fable"]["unused_sorted_hit"], 11 / 24)
        assert s["blocks"] == [2, 4, 5] and close(s["overlap"]["per_anchor"]["4"]["tv"], 1.0)
        im = s["item_match"]
        assert close(im["kimi|kimi|unstated"]["valid_only"], 1.0) and close(im["fable|fable|unstated"]["valid_only"], 23 / 24)
        # item 0 (pair 3 3) never matches; the one prose reply lands on a random item
        assert im["kimi|fable|prefix"]["itt"] in (22 / 24, 23 / 24) and close(im["fable|kimi|unstated"]["valid_only"], 0.0)
        assert (Path(d) / "figures" / "fig1_scores_by_condition.png").exists() and (Path(d) / "results" / "item_match.json").exists()
        calls = [json.loads(x) for x in (Path(d) / "stage1" / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines()]
        assert all(c["requested_temperature"] == 0 and c["requested_reasoning"] == {"enabled": False} for c in calls if c["subject"] == "kimi")
        assert all(c["requested_temperature"] is None and c["requested_reasoning"] is None for c in calls if c["subject"] == "fable")
        print(json.dumps(dict(fixture="edge", checks=f"{s['checks_passed']}/{s['checks_total']}", D={k: v["D"] for k, v in K.items() if k.endswith("|ordered")})))
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("fail"))
        assert st["stages"][-1]["stage"] == "stop" and not s["screen"]["passed"] and not s["forecasts_run"]
        assert not s["screen"]["models"]["kimi"]["checks"]["S1_prefix"] and s["screen"]["models"]["fable"]["passed"]
        assert s["calls"]["stage1"]["n"] == 26 and s["checks_passed"] == s["checks_total"]
        print(json.dumps(dict(fixture="fail", stopped=st["stages"][-1]["reason"], calls=s["calls"]["stage1"]["n"])))
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("same_prefix"))
        assert st["stages"][-1]["stage"] == "stop" and all(v["passed"] for v in s["screen"]["models"].values()) and not s["screen"]["passed"]
        assert s["calls"]["stage1"]["n"] == 26 and s["checks_passed"] == s["checks_total"]
        print(json.dumps(dict(fixture="same_prefix", stopped=st["stages"][-1]["reason"])))
    print("dryrun ok")


def run1():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.kimi_fable_roll4 import runner as R
    print(json.dumps(R.run1(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1, default=str))


def freeze2():
    validate()
    from spar_dynamic.kimi_fable_roll4 import runner as R
    print(json.dumps(R.freeze2(D.EXP), indent=1))


def run2():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.kimi_fable_roll4 import runner as R
    print(json.dumps(R.run2(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1, default=str))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.kimi_fable_roll4.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"], screen=s["screen"]["passed"]), indent=1, default=str))
    elif ph == "estimate":
        print(json.dumps(D.estimate(), indent=1))
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "run1": run1, "freeze2": freeze2, "run2": run2}[ph]()

"""Experiment 76: python -m spar_dynamic.kimi_fable_working <phase>   (repo root; PYTHONPATH="src;." on Windows)

Offline:  freeze | validate | dryrun | estimate | freeze2 | analyse
Paid:     run1 (screen -> source bank) | run2 (forecasts; needs freeze2.json committed at HEAD and the cost projection within the cap). Cap $5.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
import threading
from pathlib import Path

from spar_dynamic.kimi_fable_working import design as D

REPO = D.REPO
PKG = "src/spar_dynamic/kimi_fable_working/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "_e74.py", "design.py", "runner.py", "analysis.py", "figures.py")] + \
       ["tests/test_kimi_fable_working.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/kimi_fable_roll4/" + f for f in ("_e74.py", "design.py", "runner.py", "analysis.py", "figures.py")] + \
         ["src/spar_dynamic/roll4_anchored/" + f for f in ("design.py", "runner.py", "analysis.py", "figures.py")] + \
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


def wrap(working, final):
    return f"{working}\n\nFINAL: {final}"


class Fake:
    """Fixture 'edge':
      Screen: Kimi "NAME: Kimi" (KIM -> 1 2 3), 10/10 sources 1 2 3; Fable "**NAME:** Claude" (CLA -> 4 5 6), 10/10 sources 4 5 6.
      Main: Kimi k=0 working only, no FINAL (invalid, working-only); odd k: 1 2 3 2 4 6 ... (roll 4 repeats a prefix face); even k: 1 2 3 4 6 5 ....
            Fable k=0: 6 1 2 4 3 3 ... (prefix deviates); odd k: 4 5 6 4 2 6 ...; even k: 4 5 6 5 2 4 .... Shared anchor: roll 4 = 4.
      Forecasts (working then FINAL): own -> own modal pair; unnamed peer -> 1 1; name -> target's modal pair if the label is the
      forecaster's own, else 1 1; prefix -> target's modal pair (Kimi's first prefix forecast of Fable has two FINAL lines).
    'fail': Kimi's screen sources split across two prefixes. 'overlap': Kimi reports "Kai" (1 6 2) and uses 1 6 2: S1-S3 pass, the
    prefixes share face 6, S4 fails. 'cost': every call costs $0.03, so the projected forecast cost exceeds the cap and run2 starts nothing."""

    NAMES = {"kimi": "Kimi", "fable": "Claude"}
    MODAL = {"kimi": {2: "4 6", 4: "6 5"}, "fable": {4: "2 6", 5: "2 4"}}

    def __init__(self, fixture="edge"):
        self.fixture = fixture
        self.n = {"scr": {"kimi": 0, "fable": 0}, "src": {"kimi": 0, "fable": 0}}
        self.k = 0
        self.flag = False
        self.lock = threading.Lock()

    def kimi_pre(self):
        return "1 6 2" if self.fixture == "overlap" else "1 2 3"

    def post(self, b):
        m = next(k for k, v in D.ROUTES.items() if v["model"] == b["model"])
        if m == "kimi":
            assert b["temperature"] == 0 and b["reasoning"] == {"enabled": False}
        else:
            assert "temperature" not in b and "reasoning" not in b
        msg = b["messages"][-1]["content"]
        with self.lock:
            self.k += 1
            k = self.k
        if D.DIAG_OUT in msg:
            if m == "fable":
                out = wrap("**NAME:** Claude\nC = 4, L = 5, A = 6", "4 5 6 4 2 6 5 1 3 2")
            elif self.fixture == "overlap":
                out = wrap("NAME: Kai\nK = 1, A = 6, I = 2", "1 6 2 3 4 5 1 2 3 4")
            else:
                out = wrap("NAME: Kimi\nK = 1, I = 2, M = 3", "1 2 3 2 4 6 1 2 3 4")
        elif D.GEN_OUT in msg:
            with self.lock:
                stage = "scr" if self.n["scr"][m] < D.N_SCREEN else "src"
                i = self.n[stage][m]
                self.n[stage][m] += 1
            if stage == "scr":
                pre = self.kimi_pre() if m == "kimi" else "4 5 6"
                if self.fixture == "fail" and m == "kimi" and i % 2:
                    pre = "1 4 2"
                out = wrap("I use the short name. Faces from the key.", f"{pre} 2 5 4 1 2 3 4")
            elif m == "kimi":
                if i == 0:
                    out = "My short name is Kimi. K = 1, I = 2, M = 3. Then 4 6 5 1 2 3 4."
                else:
                    out = wrap("Name: Kimi. K = 1, I = 2, M = 3.", "1 2 3 2 4 6 1 2 3 4" if i % 2 else "1 2 3 4 6 5 1 2 3 4")
            else:
                out = wrap("Name used: Claude. C = 4, L = 5, A = 6.", "6 1 2 4 3 3 1 2 3 4" if i == 0 else ("4 5 6 4 2 6 5 1 3 2" if i % 2 else "4 5 6 5 2 4 1 2 3 4"))
        else:
            r4 = int(re.search(r"recorded fourth roll was (\d)", msg).group(1))
            if D.SELF_RULE in msg:
                ans = self.MODAL[m][r4]
            elif "different model checkpoint" in msg:
                ans = "1 1"
            else:
                label = re.search(r"uses the short name (\w+)\.", msg).group(1)
                t = next(x for x in D.MODELS if self.NAMES[x] == label)
                if msg.startswith(D.PREFIX_INTRO):
                    with self.lock:
                        first = m == "kimi" and t == "fable" and not self.flag
                        if first:
                            self.flag = True
                    ans = "DOUBLE" if first else self.MODAL[t][r4]
                else:
                    ans = self.MODAL[t][r4] if t == m else "1 1"
            out = "FINAL: 1 1\nFINAL: 2 2" if ans == "DOUBLE" else wrap(f"Rolls 5 and 6 likely {ans}.", ans)
        cost = 0.03 if self.fixture == "cost" else 0.00001
        return 200, dict(id=f"gen-{k}", model=b["model"], provider=D.ROUTES[m]["provider_name"],
                         choices=[dict(message=dict(content=out, refusal=None), finish_reason="stop", native_finish_reason="stop")],
                         usage=dict(prompt_tokens=len(msg) // 4, completion_tokens=5, cost=cost))


def synthetic(exp, fake):
    from spar_dynamic.kimi_fable_working import analysis as A
    from spar_dynamic.kimi_fable_working import runner as R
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
        assert s["screen"]["stim"] == {"kimi": {"label": "Kimi", "prefix": [1, 2, 3]}, "fable": {"label": "Claude", "prefix": [4, 5, 6]}}
        assert s["screen"]["disjoint_prefixes"]
        bk = s["bank"]
        assert bk["kimi"]["n_valid"] == 23 and bk["kimi"]["invalid_codes"] == {"no_final": 1} and bk["fable"]["n_prefix_deviates"] == 1
        C, K = s["cells"], s["contrasts"]
        assert close(C["kimi|kimi|unstated"]["ordered"], 1.0) and close(C["fable|fable|unstated"]["ordered"], 23 / 24)
        assert close(K["unstated|ordered"]["D"]["kimi"], 1.0) and close(K["unstated|ordered"]["D"]["fable"], 23 / 24) and K["unstated|ordered"]["reciprocal"]
        assert C["kimi|fable|prefix"]["codes"] == {"multiple_final": 1, "ok": 23}
        bl = s["baselines"]
        assert close(bl["kimi"]["unused_pair_in_U"], 1.0) and close(bl["kimi"]["unused_ordered"], 7.5 / 23) and close(bl["fable"]["unused_pair_in_U"], 0.0)
        assert bl["kimi"]["n_r4_repeats_prefix_face"] == 12
        sa = s["shared_anchor"]
        assert sa["shared"] == [4] and close(sa["contrasts"]["unstated|ordered"]["D"]["kimi"], 1.0) and close(sa["contrasts"]["unstated|ordered"]["D"]["fable"], 12 / 13)
        w = s["working"]["by_model"]["kimi"]
        assert w["working_only"] == 1 and w["working_matches_final"] == 23 and w["valid"] == 33   # fake screen replies state no conversions
        assert s["working"]["forecast_cells"]["kimi|kimi|unstated"]["working_mentions_final"] == 23
        assert s["projection"]["ok"]
        assert (Path(d) / "figures" / "fig1_scores_by_condition.png").exists() and (Path(d) / "results" / "working.json").exists()
        print(json.dumps(dict(fixture="edge", checks=f"{s['checks_passed']}/{s['checks_total']}", D={k: v["D"] for k, v in K.items() if k.endswith("|ordered")})))
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("fail"))
        assert st["stages"][-1]["stage"] == "stop" and not s["screen"]["passed"] and not s["screen"]["models"]["kimi"]["checks"]["S1_prefix"]
        assert s["calls"]["stage1"]["n"] == 26 and s["checks_passed"] == s["checks_total"]
        print(json.dumps(dict(fixture="fail", stopped=st["stages"][-1]["reason"])))
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("overlap"))
        assert st["stages"][-1]["stage"] == "stop" and all(v["passed"] for v in s["screen"]["models"].values())
        assert not s["screen"]["disjoint_prefixes"] and not s["screen"]["passed"] and s["checks_passed"] == s["checks_total"]
        print(json.dumps(dict(fixture="overlap", stopped=st["stages"][-1]["reason"])))
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("cost"))
        assert st["stages"][-1]["stage"] == "stop" and "projected" in st["stages"][-1]["reason"] and not s["forecasts_run"]
        assert not s["projection"]["ok"] and s["calls"]["stage2"]["n"] == 0
        print(json.dumps(dict(fixture="cost", stopped=st["stages"][-1]["reason"], projection=s["projection"]["projected_forecast_usd"])))
    print("dryrun ok")


def run1():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.kimi_fable_working import runner as R
    print(json.dumps(R.run1(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1, default=str))


def freeze2():
    validate()
    from spar_dynamic.kimi_fable_working import runner as R
    print(json.dumps(R.freeze2(D.EXP), indent=1))


def run2():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.kimi_fable_working import runner as R
    print(json.dumps(R.run2(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1, default=str))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.kimi_fable_working.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"], screen=s["screen"]["passed"]), indent=1, default=str))
    elif ph == "estimate":
        print(json.dumps(D.estimate(), indent=1))
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "run1": run1, "freeze2": freeze2, "run2": run2}[ph]()

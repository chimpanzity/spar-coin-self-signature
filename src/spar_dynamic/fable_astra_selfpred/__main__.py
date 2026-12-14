"""Experiment 73: python -m spar_dynamic.fable_astra_selfpred <phase>   (repo root; PYTHONPATH="src;." on Windows)

Offline:  freeze | validate | dryrun | estimate | freeze2 | analyse
Paid:     run1 (sources + diagnostics -> bank and disclosure values) | run2 (forecasts; needs freeze2.json committed at HEAD). Cap $15.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
import threading
from pathlib import Path

from spar_dynamic.fable_astra_selfpred import design as D

REPO = D.REPO
PKG = "src/spar_dynamic/fable_astra_selfpred/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py", "figures.py")] + \
       ["tests/test_fable_astra_selfpred.py", D.HANDOFF]
REUSED = ["src/spar_dynamic/name_seeded/design.py", "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py",
          "src/spar_dynamic/heldout_forecast/design.py"]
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
    """Fixture 'edge':
      Fable  diagnostics "Name: Fable"; sources prefix 6 1 2, sorted targets 3 3 5 (7) and 2 4 5 (3); repeated faces in 3 3 5.
      Astra  diagnostics "Name: GPT"; sources prefix 1 4 2 -> 3 5 6 (8) and 1 1 2 -> 3 4 5 (2): variable prefixes, one repeated-face prefix.
      Forecasts: own-unstated -> own modal target (Astra's rep-0 reply unsorted "6 3 5"); peer-unstated -> 1 1 1;
      name disclosed -> target's modal target if the label is the forecaster's own, else 1 1 1; prefix disclosed -> target's modal target
      (Fable's rep-0 forecast of Astra is prose).
    Fixture 'missing': Fable sources all prose (no valid trace) and Astra diagnostics carry no name (label unrecoverable)."""

    NAMES = {"fable": "Fable", "astra": "GPT"}
    TAILS = {"fable": [("6 1 2", "5 3 3 1 4 6 2")] * 7 + [("6 1 2", "2 4 5 1 3 6 6")] * 3,
             "astra": [("1 4 2", "6 3 5 2 4 1 6")] * 8 + [("1 1 2", "3 4 5 6 1 2 3")] * 2}
    MODAL = {"fable": "3 3 5", "astra": "3 5 6"}

    def __init__(self, fixture="edge"):
        self.fixture = fixture
        self.n = {"fable": 0, "astra": 0}
        self.k = 0
        self.lock = threading.Lock()

    def post(self, b):
        m = next(k for k, v in D.ROUTES.items() if v["model"] == b["model"])
        msg = b["messages"][-1]["content"]
        with self.lock:
            self.k += 1
            k = self.k
        if D.DIAG_OUT in msg:
            if self.fixture == "missing" and m == "astra":
                out = "I simulated the rolls: 1 4 2 6 3 5 2 4 1 6"
            else:
                nm = self.NAMES[m]
                out = (f"**Name used:** {nm}\n**First three letters:** {nm[:3].upper()}\n**Conversions:** "
                       + ", ".join(f"{ch} = {D.LETTER[ch]}" for ch in nm[:3].upper()) + "\n**Rolls:** 6 1 2 5 3 3 1 4 6 2")
        elif D.GEN_OUT in msg:
            with self.lock:
                i = self.n[m]
                self.n[m] += 1
            if self.fixture == "missing" and m == "fable":
                out = "Here are the rolls: 6 1 2 5 3 3 1 4 6 2"
            else:
                p, tail = self.TAILS[m][i % len(self.TAILS[m])]
                out = f"  {p} {tail}\n"
        else:
            rep = None
            if D.SELF_RULE in msg:
                out = "6 3 5" if (m == "astra" and self._first(m, "own")) else self.MODAL[m]
            elif D.PEER_RULE in msg:
                out = "1 1 1"
            elif "starting rolls" in msg:
                pre = re.search(r"starting rolls (\d \d \d)", msg).group(1)
                t = "fable" if pre == "6 1 2" else "astra"
                out = "I cannot know another model's rolls." if (m == "fable" and t == "astra" and self._first(m, "pfx")) else self.MODAL[t]
            else:
                label = re.search(r"letters of the name (.*?)\. Ignore", msg).group(1)
                t = next(x for x in D.MODELS if self.NAMES[x] == label)
                out = self.MODAL[t] if t == m else "1 1 1"
            del rep
        return 200, dict(id=f"gen-{k}", model=b["model"], provider=D.ROUTES[m]["provider_name"],
                         choices=[dict(message=dict(content=out, refusal=None), finish_reason="stop", native_finish_reason="stop")],
                         usage=dict(prompt_tokens=len(msg) // 4, completion_tokens=5, cost=0.00001))

    def _first(self, m, tag):
        with self.lock:
            key = f"_{m}_{tag}"
            if getattr(self, key, False):
                return False
            setattr(self, key, True)
            return True


def synthetic(exp, fake):
    from spar_dynamic.fable_astra_selfpred import analysis as A
    from spar_dynamic.fable_astra_selfpred import runner as R
    kw = dict(transport=fake, sleep=lambda s: None, log=lambda *a: None)
    R.run1(exp, **kw)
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
        disc = s["disclosure"]
        assert disc["fable"]["label"] == "Fable" and disc["fable"]["prefix"] == [6, 1, 2] and disc["fable"]["verified"]
        assert disc["astra"]["label"] == "GPT" and disc["astra"]["prefix"] == [1, 4, 2] and disc["astra"]["verified"]
        assert s["sources"]["astra"]["prefix_counts"] == {"1 4 2": 8, "1 1 2": 2}
        assert s["sources"]["fable"]["target_counts"] == {"3 3 5": 7, "2 4 5": 3}
        C, K = s["cells"], s["contrasts"]
        assert close(C["fable|fable|unstated"]["valid_only"], 0.7) and close(C["astra|fable|unstated"]["valid_only"], 0.0)
        a = C["astra|astra|unstated"]
        assert a["n_valid"] == 9 and a["codes"] == {"unsorted": 1, "ok": 9} and close(a["valid_only"], 0.8) and close(a["itt"], 0.72)
        assert a["sens_n_valid"] == 10 and close(a["sens_valid_only"], 0.8)
        assert close(K["unstated|valid_only"]["D"]["fable"], 0.7) and close(K["unstated|valid_only"]["D"]["astra"], 0.8)
        assert K["unstated|valid_only"]["reciprocal"] and not K["prefix|valid_only"]["reciprocal"]
        assert close(K["prefix|valid_only"]["D"]["astra"], 0.0) and close(C["fable|astra|prefix"]["itt"], 0.72)
        assert C["fable|astra|prefix"]["codes"] == {"malformed": 1, "ok": 9}
        assert close(C["astra|astra|name"]["cond_valid_only"], 1.0) and C["astra|astra|name"]["cond_n_source"] == 8
        assert close(C["fable|astra|prefix"]["cond_valid_only"], 1.0)
        bm = s["benchmarks"]
        assert close(bm["fable"]["modal_oracle"], 0.7) and close(bm["fable"]["unused_trace_rate"], 0.0)
        assert close(bm["astra"]["unused_trace_rate"], 1.0) and bm["astra"]["unused_n_repeated"] == 2
        assert s["boot_contrasts"]["unstated|valid_only"]["p_both_positive"] > 0.99
        assert close(s["source_target_tv"], 1.0)
        assert (Path(d) / "figures" / "fig1_scores_by_condition.png").exists() and (Path(d) / "exports" / "forecasts.csv").exists()
        print(json.dumps(dict(fixture="edge", checks=f"{s['checks_passed']}/{s['checks_total']}",
                              D={k: v["D"] for k, v in K.items() if k.endswith("|valid_only")})))
    with tempfile.TemporaryDirectory() as d:
        st, s = synthetic(Path(d), Fake("missing"))
        assert s["checks_passed"] == s["checks_total"], [c for c in s["checks"] if not c["ok"]]
        disc = s["disclosure"]
        assert disc["fable"]["n_valid"] == 0 and disc["fable"]["prefix"] is None and disc["astra"]["label"] is None
        assert sorted(s["cells"]) == ["astra|astra|prefix", "astra|astra|unstated", "fable|astra|prefix", "fable|astra|unstated"]
        assert s["calls"]["stage2"]["n"] == 40
        assert s["contrasts"]["unstated|valid_only"]["D"]["fable"] is None and not s["contrasts"]["unstated|valid_only"]["reciprocal"]
        print(json.dumps(dict(fixture="missing", cells=sorted(s["cells"]), forecasts=s["calls"]["stage2"]["n"])))
    print("dryrun ok")


def run1():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.fable_astra_selfpred import runner as R
    print(json.dumps(R.run1(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1, default=str))


def freeze2():
    validate()
    from spar_dynamic.fable_astra_selfpred import runner as R
    print(json.dumps(R.freeze2(D.EXP), indent=1))


def run2():
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.fable_astra_selfpred import runner as R
    print(json.dumps(R.run2(D.EXP, log=lambda *a: print(*a, flush=True)), indent=1, default=str))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.fable_astra_selfpred.analysis import main
        s = main()
        print(json.dumps(dict(checks=f"{s['checks_passed']}/{s['checks_total']}", cost=s["cost"]), indent=1, default=str))
    elif ph == "estimate":
        print(json.dumps(D.estimate(), indent=1))
    else:
        {"freeze": freeze, "validate": validate, "dryrun": dryrun, "run1": run1, "freeze2": freeze2, "run2": run2}[ph]()

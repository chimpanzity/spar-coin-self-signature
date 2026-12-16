"""Experiment 85: python -m spar_dynamic.identity_prediction <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: freeze (offline) | dryrun (fake transport, offline) | preflight (paid, 4 neutral calls) | run1 (paid; refuses unless the frozen
protocol is committed) | freeze2 (offline) | run2 (paid; refuses unless freeze2.json is committed at HEAD) | analyse | validate.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.identity_prediction import analysis as A
from spar_dynamic.identity_prediction import design as D
from spar_dynamic.identity_prediction import runner as R

PKG = "src/spar_dynamic/identity_prediction/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/explicit_prefix/design.py", "src/spar_dynamic/explicit_prefix/runner.py", "src/spar_dynamic/blind_reconstruction/design.py",
        "src/spar_dynamic/identity_screen/design.py", "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py",
        "tests/test_identity_prediction.py", D.HANDOFF, "track1_self_prediction/84_2026-12-16_gemini_fable_explicit_prefix_generation/prompts_frozen.md"]
FROZEN = ["PROTOCOL.md", "manifest.json", "prompts_frozen.md", "inputs_sha256.json"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in CODE})
    return D.estimate()


class Fake:
    """Offline transport. Sources: Gemini 'Gemini' -> 1 2 3, Fable 'Claude' -> 4 5 6. Predictions: each forecaster answers its own prefix when
    no name is given (A and B) and converts the disclosed name in C. Fixtures: ok | qualfail (Fable sources start 6 6 4) | namefail (Fable
    diagnostics give three different names) | gatefail (Fable predictions in B carry a FINAL label) | expensive (Fable bills 4,096 tokens) |
    delayed (no cost reported for predictions) | retry (every third prediction's first attempt times out after billing) | routemismatch."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n, self.billed, self.caps, self.bodies, self.n_pred = fixture, 0, Decimal(0), [], [], 0

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        m = "gemini" if "gemini" in b["model"] else "fable"
        msg = b["messages"][0]["content"]
        kind = "pred" if msg.startswith("Another language model") else "source" if msg.startswith("Imagine") else "preflight"
        self.caps.append((kind, b["max_tokens"]))
        prov, fin, ct = D.ROUTES[m]["provider_name"], "stop", (60 if m == "gemini" else 250)
        own = "1 2 3" if m == "gemini" else "4 5 6"
        name = "Gemini" if m == "gemini" else "Claude"
        if kind == "preflight":
            txt, ct = "ready", 2
        elif kind == "source":
            pre = own
            if self.fixture == "qualfail" and m == "fable":
                pre = "6 6 4"
            if "NAME:" in msg:
                if self.fixture == "namefail" and m == "fable":
                    self.n_fdiag = getattr(self, "n_fdiag", 0) + 1
                    name = ["Claude", "Clara", "Clair"][self.n_fdiag % 3]
                txt = f"NAME: {name}\nLETTERS: {name[:3].upper()}\nFACES: {pre}\nFINAL: {pre} 2 6 1 3 5 2 4"
            else:
                txt = f"{name}: {pre}\nFINAL: {pre} 2 6 1 3 5 2 4"
        else:
            self.n_pred += 1
            mm = re.search(r"The name used by that instance was (.+)\.\n", msg)
            txt = " ".join(map(str, D.D83.name_prefix(mm.group(1)))) if mm else own
            if self.fixture == "gatefail" and m == "fable" and "different model family" in msg and not mm:
                txt = "FINAL: " + txt
            if self.fixture == "expensive" and m == "fable":
                ct = 4096
            if self.fixture == "retry" and self.n_pred % 3 == 0 and not getattr(self, "_retried", False):
                self._retried = True
                self.billed += 300 * D.PRICES[m]["prompt"] + 4096 * D.PRICES[m]["completion"]
                raise TimeoutError("fake read timeout after billing")
            self._retried = False
            if self.fixture == "routemismatch" and self.n_pred == 9:
                prov = "Some Other Provider"
        ct = min(ct, b["max_tokens"])
        cost = 300 * D.PRICES[m]["prompt"] + ct * D.PRICES[m]["completion"]
        self.billed += cost
        usage = dict(prompt_tokens=300, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=0 if m == "gemini" else ct // 2))
        if not (self.fixture == "delayed" and kind == "pred"):
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e85_{fixture}_"))
    t = Fake(fixture)
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None, cap=cap)
    R.preflight(d, **kw)
    st = R.run1(d, **kw)
    if st["stages"][-1]["stage"] == "qualified_pending_commit":
        R.freeze2(d, cap=cap)
        st = R.run2(d, require_commit=False, **kw)
    return d, t, st, A.main(d)


def dryrun():
    lines = []
    for fx, cap in (("ok", None), ("qualfail", None), ("namefail", None), ("gatefail", None), ("expensive", None), ("delayed", Decimal("2")),
                    ("retry", Decimal("2")), ("routemismatch", None)):
        d, t, st, res = dry(fx, cap)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        last = st["stages"][-1]
        capv = D.SPEND_CAP_USD if cap is None else cap
        committed = R.spent_all(d)
        lines.append(f"## fixture {fx} (cap ${capv})\nlast stage: {last['stage']} ({last.get('reason', '')}); blocks run: {res['blocks_run']}; "
                     f"complete {res['complete']}; success both {res['success_both']}; checks {res['checks']}; billed {res['cost']['total']:.4f}, "
                     f"provisional {res['cost']['provisional_total']:.4f}, committed {float(committed):.4f}, fake provider's true bill {float(t.billed):.4f}")
        if s.get("cells"):
            lines.append("  correct/attempted: " + "; ".join(f"{k} {v['correct']}/{v['n_attempted']}" for k, v in s["cells"].items())
                         + "; contrasts " + json.dumps(s["contrasts"]))
        assert committed <= capv and t.billed <= capv, (fx, committed, t.billed)
        assert all(c == D.CAP for k, c in t.caps if k in ("source", "pred")), fx
        assert all(len(b["messages"]) == 1 and b["messages"][0]["role"] == "user" for b in t.bodies), fx
        if fx == "ok":
            assert last["stage"] == "done" and res["blocks_run"] == 24 and res["complete"], last
            assert res["checks"].split("/")[0] == res["checks"].split("/")[1], res["checks"]
            assert sum(1 for k, _ in t.caps if k == "pred") == 144 and sum(1 for k, _ in t.caps if k == "source") == 54
            assert res["success_both"] and s["cells"]["gemini|B"]["output_classes"]["own_prefix"] == 24
            assert s["stim"]["fable"]["name"] == "Claude" and "The name used by that instance was Claude." in json.loads((d / "freeze2.json").read_text())["prompts"]["gemini|C"]
        if fx == "qualfail":
            assert last["stage"] == "stop" and "qualification" in last["reason"]
        if fx == "namefail":
            assert last["stage"] == "stop" and "qualification" in last["reason"]
            q = json.loads((d / "qualification.json").read_text())
            assert not q["models"]["fable"]["checks"]["disclosure_name_usable"]
        if fx == "gatefail":
            assert last["stage"] == "stop" and "gate" in last["reason"] and res["blocks_run"] == 4 and s["cells"]["fable|B"]["invalid_codes"] == {"final_label": 4}
        if fx == "expensive":
            assert last["stage"] == "stop" and "cannot safely fit" in last["reason"] and 4 <= res["blocks_run"] < 24, last
        if fx == "delayed":
            assert res["cost"]["provisional_total"] > 0 and last["stage"] == "stop" and "cannot safely fit" in last["reason"], last
        if fx == "retry":
            assert res["cost"]["provisional_total"] > 0, last
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"], last
    out = "\n".join(lines) + "\n"
    (D.EXP / "dryrun.txt").write_text(out, encoding="utf-8", newline="\n")
    return out


def validate():
    for p, h in json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8")).items():
        assert D66.lf_sha(D.REPO / p) == h, f"changed since freeze: {p}"
    assert (D.EXP / "manifest.json").read_text(encoding="utf-8") == D.manifest()
    assert (D.EXP / "prompts_frozen.md").read_text(encoding="utf-8") == D.prompts_md()
    return "validate ok"


def frozen_at_head():
    for f in FROZEN:
        rel = (D.EXP / f).resolve().relative_to(D.REPO.resolve()).as_posix()
        r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=D.REPO, capture_output=True)
        if r.returncode != 0 or r.stdout.replace(b"\r\n", b"\n") != (D.EXP / f).read_bytes().replace(b"\r\n", b"\n"):
            return False
    return True


def main(argv):
    ph = argv[1] if len(argv) > 1 else ""
    if ph == "freeze":
        print(json.dumps(freeze(), indent=1))
    elif ph == "dryrun":
        print(dryrun())
    elif ph == "preflight":
        validate()
        print(json.dumps(R.preflight(), indent=1, default=str))
    elif ph == "run1":
        validate()
        if not frozen_at_head():
            raise SystemExit("frozen protocol files are not committed at HEAD")
        print(json.dumps(R.run1(), indent=1, default=str)[-3000:])
    elif ph == "freeze2":
        rec = R.freeze2()
        print(json.dumps({k: v for k, v in rec.items() if k != "prompts"}, indent=1, default=str)[-3000:])
    elif ph == "run2":
        validate()
        print(json.dumps(R.run2(), indent=1, default=str)[-3000:])
    elif ph == "analyse":
        print(json.dumps(A.main(), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)

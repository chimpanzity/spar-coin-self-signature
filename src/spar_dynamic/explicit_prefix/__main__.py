"""Experiment 84: python -m spar_dynamic.explicit_prefix <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: freeze (frozen prompts, manifest, input hashes; offline) | dryrun (fake transport, offline) | preflight (paid, 4 calls) |
run (paid; refuses unless the frozen protocol is committed at HEAD) | analyse | validate.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.explicit_prefix import analysis as A
from spar_dynamic.explicit_prefix import design as D
from spar_dynamic.explicit_prefix import runner as R
from spar_dynamic.heldout_forecast import design as D66

PKG = "src/spar_dynamic/explicit_prefix/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/blind_reconstruction/design.py", "src/spar_dynamic/blind_reconstruction/runner.py", "src/spar_dynamic/identity_screen/design.py",
        "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py", "tests/test_explicit_prefix.py", D.HANDOFF,
        "track1_self_prediction/83_2026-12-16_gemini_fable_blind_reconstruction/prompts_frozen.md"]
FROZEN = ["PROTOCOL.md", "manifest.json", "prompts_frozen.md", "inputs_sha256.json"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in CODE})
    return D.estimate()


class Fake:
    """Offline transport. N: Gemini 'Gemini' -> 1 2 3, Fable 'Claude' -> 4 5 6; E: the supplied digits. Fable continues 4 5 6 with 2 6 1 under
    N and with 1 2 3 under E456. Fixtures: ok | gatefail (Fable E123 replies start 4 5 6) | expensive (Fable bills 4,096 tokens) | delayed
    (no cost reported) | retry (every third call's first attempt times out after being billed at 4,096) | routemismatch (10th call)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n, self.billed, self.caps, self.bodies = fixture, 0, Decimal(0), [], []

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        m = "gemini" if "gemini" in b["model"] else "fable"
        msg = b["messages"][0]["content"]
        kind = "main" if msg.startswith("Imagine") else "preflight"
        self.caps.append((kind, b["max_tokens"]))
        prov, fin = D.ROUTES[m]["provider_name"], "stop"
        ct = 100 if m == "gemini" else 300
        if kind == "preflight":
            txt, ct = "ready", 2
        else:
            mm = re.search(r"die faces (\d), (\d) and (\d)", msg)
            pre = " ".join(mm.groups()) if mm else ("1 2 3" if m == "gemini" else "4 5 6")
            if self.fixture == "gatefail" and m == "fable" and pre == "1 2 3":
                pre = "4 5 6"
            if m == "fable":
                tail = "2 6 1 3 5 2 4" if not mm else ("1 2 3 6 4 5 1" if pre == "4 5 6" else "4 5 6 2 1 3 6")
            else:
                tail = ["5 6 4 1 2 6 3", "5 2 6 4 1 3 5"][self.n % 2] if pre == "1 2 3" else "1 2 3 6 4 5 1"
            txt = f"Start {pre}.\nFINAL: {pre} {tail}"
            if self.fixture == "expensive" and m == "fable":
                ct = 4096
            if self.fixture == "retry" and self.n % 3 == 0 and not getattr(self, "_retried", False):
                self._retried = True
                self.billed += 300 * D.PRICES[m]["prompt"] + 4096 * D.PRICES[m]["completion"]
                raise TimeoutError("fake read timeout after billing")
            self._retried = False
            if self.fixture == "routemismatch" and self.n == 14:
                prov = "Some Other Provider"
        ct = min(ct, b["max_tokens"])
        cost = 300 * D.PRICES[m]["prompt"] + ct * D.PRICES[m]["completion"]
        self.billed += cost
        usage = dict(prompt_tokens=300, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=0 if m == "gemini" else ct // 2))
        if not (self.fixture == "delayed" and kind == "main"):
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e84_{fixture}_"))
    t = Fake(fixture)
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None, cap=cap)
    R.preflight(d, **kw)
    st = R.run(d, **kw)
    return d, t, st, A.main(d)


def dryrun():
    lines = []
    for fx, cap in (("ok", None), ("gatefail", None), ("expensive", None), ("delayed", Decimal("2")), ("retry", Decimal("1")), ("routemismatch", None)):
        d, t, st, res = dry(fx, cap)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        last = st["stages"][-1]
        capv = D.SPEND_CAP_USD if cap is None else cap
        committed = R.spent_all(d)
        lines.append(f"## fixture {fx} (cap ${capv})\nlast stage: {last['stage']} ({last.get('reason', '')}); blocks run: {res['blocks_run']}; "
                     f"complete {res['complete']}; checks {res['checks']}; billed {res['cost']['total']:.4f}, provisional {res['cost']['provisional_total']:.4f}, "
                     f"committed {float(committed):.4f}, fake provider's true bill {float(t.billed):.4f}")
        if s.get("delta6") and s["delta6"]["delta"] is not None:
            dd = s["delta6"]
            lines.append(f"  Fable face 6: E456 {dd['E456']['k']}/{dd['E456']['n']}, N {dd['N']['k']}/{dd['N']['n']}, delta6 {dd['delta']:.3f}; "
                         f"matched 4 5 6 d_inclusion {s['comparisons']['matched prefix 4 5 6: Gemini E456 vs Fable E456']['d_inclusion']:.3f}")
        assert committed <= capv and t.billed <= capv, (fx, committed, t.billed)
        assert all(c == D.CAP for k, c in t.caps if k == "main"), fx
        assert all(len(b["messages"]) == 1 and b["messages"][0]["role"] == "user" for b in t.bodies), fx
        if fx == "ok":
            assert last["stage"] == "done" and res["blocks_run"] == 24 and res["complete"], last
            assert res["checks"].split("/")[0] == res["checks"].split("/")[1], res["checks"]
            assert sum(1 for k, _ in t.caps if k == "main") == 144
            assert s["delta6"]["delta"] == -1.0 and s["delta6"]["N"]["k"] == 24
        if fx == "gatefail":
            assert last["stage"] == "stop" and "gate" in last["reason"] and res["blocks_run"] == 4 and not res["complete"]
            assert s["cells"]["fable|E123"]["n_wrong_prefix"] == 4 and s["cells_all_valid"]["fable|E123"]["n"] == 4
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
    elif ph == "run":
        validate()
        if not frozen_at_head():
            raise SystemExit("frozen protocol files are not committed at HEAD")
        print(json.dumps(R.run(), indent=1, default=str)[-3000:])
    elif ph == "analyse":
        print(json.dumps(A.main(), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)

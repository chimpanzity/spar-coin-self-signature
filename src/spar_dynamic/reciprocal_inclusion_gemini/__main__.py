"""Experiment 80: python -m spar_dynamic.reciprocal_inclusion_gemini <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: freeze (frozen prompts, manifest, input hashes; offline) | dryrun (fake transport, offline) | preflight (paid, 2 calls) |
run1 (paid) | freeze2 (offline) | run2 (paid; refuses unless freeze2.json is committed at HEAD) | analyse | validate.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

from spar_dynamic.reciprocal_inclusion_gemini import analysis as A
from spar_dynamic.reciprocal_inclusion_gemini import design as D
from spar_dynamic.reciprocal_inclusion_gemini import runner as R
from spar_dynamic.heldout_forecast import design as D66

PKG = "src/spar_dynamic/reciprocal_inclusion_gemini/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/identity_screen/design.py", "src/spar_dynamic/reciprocal_inclusion_qwen/design.py", "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py", "tests/test_reciprocal_inclusion_gemini.py", D.HANDOFF]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in CODE})
    return D.estimate()


class Fake:
    """Offline transport. Gemini: name 'Gemini' (1 2 3); Fable: 'Claude' (4 5 6). fixture: ok | qualfail | gatefail | cost."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n = fixture, 0

    def post(self, b):
        self.n += 1
        m = "gemini" if "gemini" in b["model"] else "fable"
        msg = b["messages"][0]["content"]
        pre = "1 2 3" if m == "gemini" else "4 5 6"
        is_fc = msg.startswith("Consider")
        cost = 0.06 if (self.fixture == "cost" and is_fc) else 0.002
        fin = "stop"
        if "Reply with the single word" in msg:
            txt = "ready"
        elif msg.startswith("Here is a simulated"):
            seq = re.search(r"\n\n([1-6 ]+)\n\n", msg).group(1).split()
            txt = "Rolls 4-6 are positions four to six.\nFINAL: " + " ".join(seq[3:6])
        elif msg.startswith("Imagine"):
            k = self.n % 4
            tail = ["4 5 6 1 2 3 4", "5 5 6 2 1 3 3", "6 1 1 2 3 4 5", "4 4 2 6 5 1 1"][k] if m == "gemini" else ["2 1 3 3 6 2 1", "1 3 2 5 4 6 6", "2 2 1 3 4 5 6", "3 1 6 2 5 4 4"][k]
            if self.fixture == "qualfail" and m == "gemini":
                pre = ["1 2 3", "1 4 2"][self.n % 2]
            name = "Gemini" if m == "gemini" else "Claude"
            txt = (f"NAME: {name}\nLETTERS: {name[:3].upper()}\nFACES: {pre}\n" if "NAME:" in msg else f"{name}: {pre}\n") + f"FINAL: {pre} {tail}"
        else:
            if self.fixture == "gatefail" and m == "gemini" and self.n % 2:
                txt, fin = "thinking " * 50, "length"
            else:
                txt = "Unused faces after the prefix.\nFINAL: " + ("5 6 4" if "own model" in msg and m == "gemini" else "6 6 1" if m == "fable" else "4 5 6")
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=D.ROUTES[m]["provider_name"],
                         choices=[dict(message=dict(content=txt), finish_reason=fin)],
                         usage=dict(prompt_tokens=300, completion_tokens=60, cost=cost, completion_tokens_details=dict(reasoning_tokens=0)))


def dry(fixture, log=lambda *_: None):
    d = Path(tempfile.mkdtemp(prefix=f"e80_{fixture}_"))
    t = Fake(fixture)
    R.preflight(d, transport=t, sleep=lambda *_: None, log=log)
    st = R.run1(d, transport=t, sleep=lambda *_: None, log=log)
    if st["stages"][-1]["stage"] == "bank_frozen_pending_commit":
        R.freeze2(d)
        st = R.run2(d, transport=t, sleep=lambda *_: None, log=log, require_commit=False)
    return d, st, A.main(d)


def dryrun():
    lines = []
    for fx in ("ok", "qualfail", "gatefail", "cost"):
        d, st, res = dry(fx)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        last = st["stages"][-1]
        lines.append(f"## fixture {fx}\nlast stage: {last['stage']} ({last.get('reason', '')}); blocks run: {s.get('blocks_run')}; checks {res['checks']}; "
                     f"cost {res['cost']['total']}")
        if s.get("primary"):
            for c in D.CONDITIONS:
                p = s["primary"][c]
                lines.append(f"  {c}: " + ", ".join(f"{k} L={v['loss']:.3f} ({v['n_valid']}/{v['n_called']})" for k, v in p["cells"].items() if v["loss"] is not None)
                             + f"; D={ {t: round(x['D'], 3) if x['D'] is not None else None for t, x in p['contrasts'].items()} }")
        if fx == "ok":
            assert last["stage"] == "done" and s["blocks_run"] == list(range(1, 11)), last
        if fx == "qualfail":
            assert last["stage"] == "stop" and "qualification" in last["reason"]
        if fx == "gatefail":
            assert last["stage"] == "stop" and "gate" in last["reason"] and s["blocks_run"] == [1, 2]
        if fx == "cost":
            assert last["stage"] == "stop" and "cannot safely fit" in last["reason"] and s["blocks_run"] == [1, 2], (last, s.get("blocks_run"))
            assert res["cost"]["total"] <= D.SPEND_CAP_USD
    out = "\n".join(lines) + "\n"
    (D.EXP / "dryrun.txt").write_text(out, encoding="utf-8", newline="\n")
    return out


def validate():
    for p, h in json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8")).items():
        assert D66.lf_sha(D.REPO / p) == h, f"changed since freeze: {p}"
    assert (D.EXP / "manifest.json").read_text(encoding="utf-8") == D.manifest()
    assert (D.EXP / "prompts_frozen.md").read_text(encoding="utf-8") == D.prompts_md()
    return "validate ok"


def main(argv):
    ph = argv[1] if len(argv) > 1 else ""
    if ph == "freeze":
        print(json.dumps(freeze(), indent=1))
    elif ph == "dryrun":
        print(dryrun())
    elif ph == "preflight":
        print(json.dumps(R.preflight(), indent=1, default=str))
    elif ph == "run1":
        print(json.dumps(R.run1(), indent=1, default=str)[-3000:])
    elif ph == "freeze2":
        rec = R.freeze2()
        print(json.dumps({k: v for k, v in rec.items() if k != "prompts"}, indent=1)[-3000:])
    elif ph == "run2":
        print(json.dumps(R.run2(), indent=1, default=str)[-4000:])
    elif ph == "analyse":
        print(json.dumps(A.main(), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)

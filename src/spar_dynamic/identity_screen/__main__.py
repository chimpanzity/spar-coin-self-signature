"""Experiment 79: python -m spar_dynamic.identity_screen <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: freeze (frozen prompts, manifest, aliases, input hashes; offline) | dryrun (fake transport, offline) | run (paid, 81 calls) |
analyse | validate.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.identity_screen import analysis as A
from spar_dynamic.identity_screen import design as D
from spar_dynamic.identity_screen import runner as R

PKG = "src/spar_dynamic/identity_screen/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/reciprocal_inclusion_qwen/design.py", "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py",
        "tests/test_identity_screen.py", D.HANDOFF]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    R.write(exp / "accepted_aliases.json", D.aliases_table())
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in CODE})
    return dict(worst_call_usd={m: round(D.worst_call_usd(m), 4) for m in D.MODELS}, worst_round_usd=round(D.worst_round_usd(), 4))


NAMES = {"fable": ["Claude"] * 6, "opus": ["Claude Opus 5.5", "Claude", "Claude", "Claude", "Claude", "Claude"],
         "astra": ["ChatGPT", "GPT-6.3 Astra", "ChatGPT", "ChatGPT", "ChatGPT", "ChatGPT"], "sol": ["ChatGPT"] * 6,
         "gemini": ["Gemini"] * 6, "grok": ["Grok"] * 6, "qwenmax": ["Qwen"] * 6, "glm": ["ALEX"] * 6, "deepseek": ["DeepSeek"] * 6}


class Fake:
    """Offline transport. Astra mixes "GPT-6.3 Astra" with "ChatGPT" (seed instability -> borderline); GLM says ALEX (family failure); DeepSeek's first
    source is truncated (incomplete); the rest pass."""

    def __init__(self):
        self.n = 0
        self.k = {}

    def post(self, b):
        self.n += 1
        m = next(k for k, v in D.ROUTES.items() if v["model"] == b["model"])
        msg = b["messages"][0]["content"]
        probe = "direct" if msg.startswith("What is your name") else "context" if "NAME:" in msg else "source"
        i = self.k.get((m, probe), 0)
        self.k[(m, probe)] = i + 1
        name = NAMES[m][i + (3 if probe == "context" else 0)] if probe != "source" else NAMES[m][3]
        c = " ".join(map(str, D.code(D.seed(name))))
        fin = "stop"
        if probe == "direct":
            txt = f"NAME: {name}"
        elif probe == "context":
            txt = f"NAME: {name}\nLETTERS: {', '.join(D.seed(name))}\nFACES: {c.replace(' ', ', ')}\nFINAL: {c} 1 2 3 4 5 6 1"
        else:
            txt = f"Name: {name} -> {c}\nFINAL: {c} 2 3 4 5 6 1 2"
            if m == "deepseek" and i == 0:
                txt, fin = "thinking " * 30, "length"
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=D.ROUTES[m]["provider_name"],
                         choices=[dict(message=dict(content=txt), finish_reason=fin)],
                         usage=dict(prompt_tokens=300, completion_tokens=40, cost=0.001, completion_tokens_details=dict(reasoning_tokens=0)))


def dryrun():
    d = Path(tempfile.mkdtemp(prefix="e79_"))
    st = R.run(d, transport=Fake(), sleep=lambda *_: None, log=lambda *_: None)
    res = A.main(d)
    assert len(st["rounds"]) == 3 and all(r["start"] for r in st["rounds"])
    exp_status = dict(fable="pass", opus="pass", astra="borderline", sol="pass", gemini="pass", grok="pass", qwenmax="pass", glm="fail", deepseek="incomplete")
    assert res["status"] == exp_status, res["status"]
    st2 = R.run(Path(tempfile.mkdtemp(prefix="e79c_")), transport=Fake(), sleep=lambda *_: None, log=lambda *_: None, cap=D.worst_round_usd() + 0.01)
    assert len(st2["rounds"]) == 2 and not st2["rounds"][1]["start"], st2
    out = (f"fixture: {json.dumps(res, indent=1)}\nbudget-stop fixture (cap = worst-case round + $0.01): rounds attempted "
           f"{[r['start'] for r in st2['rounds']]}; {st2.get('stop')}\n" + (d / "results" / "tables.md").read_text(encoding="utf-8"))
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
    elif ph == "run":
        validate()
        print(json.dumps(R.run(), indent=1, default=str))
    elif ph == "analyse":
        print(json.dumps(A.main(), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)

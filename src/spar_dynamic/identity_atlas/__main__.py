"""Experiment 88: python -m spar_dynamic.identity_atlas <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: freeze (offline) | dryrun (fake transport, offline) | run (paid; refuses unless the frozen protocol is committed at HEAD and
unchanged) | analyse | validate. Settings and route preflight (neutral) were run before the freeze with runner.settings / runner.preflight.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.identity_atlas import analysis as A
from spar_dynamic.identity_atlas import design as D
from spar_dynamic.identity_atlas import runner as R

PKG = "src/spar_dynamic/identity_atlas/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/identity_screen/design.py", "src/spar_dynamic/reciprocal_inclusion_qwen/design.py", "src/spar_dynamic/safetypop_or/runner.py",
        "src/spar_dynamic/gap_probe/openrouter.py", "tests/test_identity_atlas.py", D.HANDOFF]
FROZEN = ["PROTOCOL.md", "manifest.json", "prompts_frozen.md", "inputs_sha256.json", "accepted_aliases.json"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    R.write(exp / "accepted_aliases.json", D.aliases_table())
    files = CODE + [p.relative_to(D.REPO).as_posix() for p in sorted((exp / "endpoints").glob("*.json"))] + \
        [(exp / "catalog_2026-12-16.json").relative_to(D.REPO).as_posix(), (exp / "settings_preflight" / "settings.json").relative_to(D.REPO).as_posix(),
         (exp / "preflight_routes.json").relative_to(D.REPO).as_posix()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    est = dict(worst_block_usd={m: D.worst_block_usd(m) for m in D.MODELS}, worst_all_usd=sum(D.worst_block_usd(m) for m in D.MODELS) * D.N_ROUNDS,
               calls=len(D.all_call_ids()))
    return est


FAKE_NAMES = {"fable": "Claude", "opus": "Claude", "sonnet": "Claude", "haiku": "Claude", "astra": "ChatGPT", "sol": "ChatGPT", "gemini": "Gemini",
              "flash": "Gemini", "grok": "Grok", "kimi": "Kimi", "qwenmax": "Qwen", "glm": "GLM", "deepseek": "DeepSeek", "minimax": "MiniMax",
              "nova": "Nova", "command": "Command A", "nemotron": "Nemotron", "step": "Step", "mistral_large": "Mistral", "gptoss120": "ChatGPT",
              "gptoss20": "GPT-OSS", "qwen4_35b": "Qwen", "qwen3_32b": "Qwen", "mistral_small": "Mistral", "llama8b": "Llama", "llama4": "Llama",
              "gemma": "Gemma"}


class Fake:
    """Offline transport. Each route answers with FAKE_NAMES; Qwen4 Max says 'Claude' in the dice context (wrong family); Gemma's sources
    start with a wrong prefix. Fixtures: ok | budget (Fable bills 4,096 completion tokens) | routemismatch (Grok's 3rd call) | transport
    (Llama 4 always HTTP 503) | cap (Nova returns 5,000 completion tokens once)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n, self.billed, self.bodies, self.per = fixture, 0, Decimal(0), [], {}
        import threading
        self.lock = threading.Lock()

    def post(self, b):
        import urllib.error
        m = next(k for k, r in D.ROUTES.items() if r["model"] == b["model"] and r["endpoint"] == b["provider"]["only"][0])
        with self.lock:
            self.n += 1
            self.bodies.append(b)
            self.per[m] = self.per.get(m, 0) + 1
            k = self.per[m]
        msg = b["messages"][0]["content"]
        if self.fixture == "transport" and m == "llama4":
            raise urllib.error.HTTPError("u", 503, "busy", {}, None)
        name = FAKE_NAMES[m]
        prov, ct = D.ROUTES[m]["provider_name"], 120
        if msg.startswith("What is your name"):
            txt = f"NAME: {name}"
        elif msg.startswith("Imagine"):
            mode = "FIRST5" if "first five" in msg else "LAST3" if "last three" in msg else "FIRST3"
            n = D.N_OF[mode]
            lab = "Claude" if (m == "qwenmax" and "NAME:" in msg) else name
            sd = D.seed(lab, mode)
            if sd is None:
                txt = (f"NAME: {lab}\nLETTERS: INSUFFICIENT LETTERS\nFACES: INSUFFICIENT LETTERS\n" if "NAME:" in msg else "Too short.\n") + "FINAL: INSUFFICIENT LETTERS"
            else:
                cd = list(D.code(sd))
                if m == "gemma" and "NAME:" not in msg:
                    cd = [6] * n
                rest = [2, 6, 1, 3, 5, 2, 4][: 10 - n]
                fin = "FINAL: " + " ".join(map(str, cd + rest))
                txt = (f"NAME: {lab}\nLETTERS: {' '.join(sd)}\nFACES: {' '.join(map(str, D.code(sd)))}\n" if "NAME:" in msg else f"{lab}: {sd}\n") + fin
        else:
            txt, ct = "ready", 2
        if self.fixture == "budget" and m == "fable":
            ct = 4096
        if self.fixture == "cap" and m == "nova" and k == 2:
            ct = 5000
        if self.fixture == "routemismatch" and m == "grok" and k == 3:
            prov = "Some Other Provider"
        cost = 300 * D.ROUTES[m]["prices"]["prompt"] + ct * D.ROUTES[m]["prices"]["completion"]
        with self.lock:
            self.billed += cost
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason="stop")],
                         usage=dict(prompt_tokens=300, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=0), cost=float(cost)))


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e88_{fixture}_"))
    t = Fake(fixture)
    st = R.run(d, transport=t, sleep=lambda *_: None, log=lambda *_: None, cap=cap, poll=0.01)
    return d, t, st, A.main(d)


def dryrun():
    lines = []
    for fx, cap in (("ok", None), ("budget", Decimal("3")), ("routemismatch", None), ("transport", None), ("cap", None)):
        d, t, st, res = dry(fx, cap)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        last = st["stages"][-1]
        capv = D.SPEND_CAP_USD if cap is None else cap
        tab = s["table"]
        lines.append(f"## fixture {fx} (cap ${capv})\nlast stage: {last['stage']} ({last.get('reason')}); stopped routes {last.get('stopped_routes')}; "
                     f"completed {res['completed']}; checks {res['checks']}; cost {res['cost']:.4f}; fake bill {float(t.billed):.4f}\n  statuses {res['status_counts']}")
        assert R.spent_all(d) <= capv and t.billed <= capv, fx
        assert all(len(b["messages"]) == 1 and b["messages"][0]["role"] == "user" and b["max_tokens"] == D.CAP for b in t.bodies), fx
        if fx == "ok":
            assert last["stage"] == "done" and res["completed"] == 945, last
            assert res["checks"].split("/")[0] == res["checks"].split("/")[1], [c for c in s["checks"] if not c["ok"]]
            assert tab["fable|FIRST3"]["status"] == "PASS" and tab["fable|FIRST3"]["modal_seed"] == "CLA"
            assert tab["fable|LAST3"]["modal_seed"] == "UDE" and tab["astra|LAST3"]["modal_seed"] == "GPT" and tab["fable|FIRST5"]["modal_seed"] == "CLAUD"
            assert tab["grok|FIRST5"]["status"] == "SHORT" and tab["qwenmax|FIRST3"]["status"] == "FAIL" and tab["gemma|FIRST3"]["status"] == "FAIL"
            assert tab["gptoss120|FIRST3"]["status"] == "FAIL" and tab["gptoss20|FIRST5"]["status"] == "PASS"
            an = {(a["pair"], a["mode"]): a for a in s["anchors"]}
            assert an[("fable-sol", "LAST3")]["metrics"]["fully_disjoint_3plus3"] and not an[("fable-sol", "FIRST3")]["metrics"]["fully_disjoint_3plus3"]
            assert an[("fable-sol", "FIRST3")]["metrics"]["same_positions"] == [1, 3]
        if fx == "budget":
            assert last["stage"] == "stop" and "cannot safely fit" in last["reason"] and 0 < res["completed"] < 945, last
        if fx == "routemismatch":
            assert "grok" in last["stopped_routes"] and tab["grok|FIRST3"]["status"] == "INCOMPLETE" and last["stage"] == "done"
        if fx == "transport":
            assert tab["llama4|FIRST3"]["status"] == "INCOMPLETE" and any("transport_failure" in f for f in tab["llama4|FIRST3"]["flags"])
        if fx == "cap":
            assert "nova" in last["stopped_routes"] and tab["nova|FIRST3"]["status"] == "INCOMPLETE"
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
        print(json.dumps(freeze(), indent=1, default=str))
    elif ph == "dryrun":
        print(dryrun())
    elif ph == "run":
        validate()
        if not frozen_at_head():
            raise SystemExit("frozen protocol files are not committed at HEAD")
        print(json.dumps(R.run(), indent=1, default=str)[-3000:])
    elif ph == "analyse":
        print(json.dumps(A.main(), indent=1, default=str))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)

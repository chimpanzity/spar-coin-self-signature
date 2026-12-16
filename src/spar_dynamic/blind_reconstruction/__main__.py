"""Experiment 83: python -m spar_dynamic.blind_reconstruction <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: freeze (frozen prompts, manifest, input hashes; offline) | dryrun (fake transport, offline) | preflight (paid, 4 calls) |
run1 (paid) | freeze2 (offline) | run2 (paid; refuses unless freeze2.json is committed at HEAD) | analyse | validate.
"""

from __future__ import annotations

import json
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.blind_reconstruction import analysis as A
from spar_dynamic.blind_reconstruction import design as D
from spar_dynamic.blind_reconstruction import runner as R
from spar_dynamic.heldout_forecast import design as D66

PKG = "src/spar_dynamic/blind_reconstruction/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/identity_screen/design.py", "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py",
        "tests/test_blind_reconstruction.py", D.HANDOFF, "track1_self_prediction/80_2026-12-15_gemini_fable_reciprocal_inclusion/prompts_frozen.md"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in CODE})
    return D.estimate()


class Fake:
    """Offline transport. Gemini: name 'Gemini' (1 2 3); Fable: 'Claude' (4 5 6). Reconstructions: 'same' -> the answering model's own
    prefix, 'different' -> the other's; suffixes fixed per model and branch. Billed cost = tokens at list prices; `billed` is the fake
    provider's true bill, including attempts that time out or responses that omit the cost.
    Fixtures: ok | qualfail | bankfail | gatefail (Gemini reconstructions truncated) | expensive (Fable reconstructions bill 4,096 tokens) |
    delayed (reconstruction responses omit the cost) | retry (every third reconstruction's first attempt times out after being billed at
    4,096 tokens) | routemismatch (the 7th reconstruction returns a different provider)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n, self.billed, self.caps, self.n_rc, self.bodies = fixture, 0, Decimal(0), [], 0, []

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        m = "gemini" if "gemini" in b["model"] else "fable"
        msg = b["messages"][0]["content"]
        pre = "1 2 3" if m == "gemini" else "4 5 6"
        kind = "recon" if msg.startswith("Another language model") else "source" if msg.startswith("Imagine") else "preflight"
        self.caps.append((kind, b["max_tokens"]))
        fin, prov = "stop", D.ROUTES[m]["provider_name"]
        ct = 100 if m == "gemini" else 400
        if kind == "preflight":
            txt, ct = "ready", 2
        elif kind == "source":
            k = self.n % 4
            tail = ["4 5 6 1 2 3 4", "5 5 6 2 1 3 3", "6 1 1 2 3 4 5", "4 4 2 6 5 1 1"][k] if m == "gemini" else ["2 6 1 3 6 2 1", "2 6 1 5 4 6 6", "3 1 6 3 4 5 6", "2 6 1 2 5 4 4"][k]
            if self.fixture == "qualfail" and m == "gemini":
                pre = ["1 2 3", "1 4 2"][self.n % 2]
            if self.fixture == "bankfail" and m == "fable" and self.n > 30 and self.n % 3 == 0:   # bank calls only (4 preflight + 26 qualification calls precede them)
                tail = "2 6 1"           # too short: invalid
            name = "Gemini" if m == "gemini" else "Claude"
            txt = (f"NAME: {name}\nLETTERS: {name[:3].upper()}\nFACES: {pre}\n" if "NAME:" in msg else f"{name}: {pre}\n") + f"FINAL: {pre} {tail}"
        else:
            self.n_rc += 1
            same = "the same model checkpoint" in msg
            own, oth = ("1 2 3", "4 5 6") if m == "gemini" else ("4 5 6", "1 2 3")
            suffix = {("gemini", True): "4 5 6 2 1 3 4", ("gemini", False): "1 2 3 4 5 6 1",
                      ("fable", True): "2 6 1 3 1 5 2", ("fable", False): "4 5 6 1 2 3 1"}[(m, same)]
            txt = f"Simulating the instruction.\nFINAL: {own if same else oth} {suffix}"
            ct = 92 if m == "gemini" else 700
            if self.fixture == "expensive" and m == "fable":
                ct = 4096
            if self.fixture == "gatefail" and m == "gemini" and self.n % 2:
                txt, fin, ct = "thinking " * 50, "length", 4096
            if self.fixture == "retry" and self.n_rc % 3 == 0:
                self.billed += 300 * D.PRICES[m]["prompt"] + 4096 * D.PRICES[m]["completion"]
                raise TimeoutError("fake read timeout after billing")
            if self.fixture == "routemismatch" and self.n_rc == 7:
                prov = "Some Other Provider"
        ct = min(ct, b["max_tokens"])
        cost = 300 * D.PRICES[m]["prompt"] + ct * D.PRICES[m]["completion"]
        self.billed += cost
        usage = dict(prompt_tokens=300, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=0 if m == "gemini" else ct // 2))
        if not (self.fixture == "delayed" and kind == "recon"):
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None, log=lambda *_: None):
    d = Path(tempfile.mkdtemp(prefix=f"e83_{fixture}_"))
    t = Fake(fixture)
    kw = dict(transport=t, sleep=lambda *_: None, log=log, cap=cap)
    R.preflight(d, **kw)
    st = R.run1(d, **kw)
    if st["stages"][-1]["stage"] == "bank_frozen_pending_commit":
        R.freeze2(d, cap=cap)
        st = R.run2(d, require_commit=False, **kw)
    return d, t, st, A.main(d)


def dryrun():
    lines = []
    for fx, cap in (("ok", None), ("qualfail", None), ("bankfail", None), ("gatefail", None), ("expensive", None), ("delayed", Decimal("2")),
                    ("retry", Decimal("2")), ("routemismatch", None)):
        d, t, st, res = dry(fx, cap)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        last = st["stages"][-1]
        capv = D.SPEND_CAP_USD if cap is None else cap
        committed = R.spent_all(d)
        lines.append(f"## fixture {fx} (cap ${capv})\nlast stage: {last['stage']} ({last.get('reason', '')}); blocks run: {len(s.get('blocks_run') or [])}; "
                     f"complete {s.get('complete')}; checks {res['checks']}; billed {res['cost']['total']:.4f}, provisional "
                     f"{res['cost']['provisional_total']:.4f}, committed {float(committed):.4f}, fake provider's true bill {float(t.billed):.4f}")
        if s.get("primary_inclusion"):
            for key in ("primary_inclusion", "secondary_positional"):
                c = s[key]["contrasts"]
                lines.append(f"  {key}: " + "; ".join(f"{m}: A={c[m]['A']:.3f} S={c[m]['S']:.3f} D={c[m]['D']:.3f}" for m in D.MODELS))
            pr = s["prefix_recovery"]
            lines.append("  own prefix: " + "; ".join(f"{m}|{b} {pr[f'{m}|{b}']['own_prefix']}/{pr[f'{m}|{b}']['n_scheduled']}" for m, b in D.CELLS))
        bj = json.loads((d / "blocks.json").read_text(encoding="utf-8")) if (d / "blocks.json").exists() else None
        if bj:
            lines.append(f"  blocks: first {bj['decisions'][0]['reserved_usd']:.4f} reserved; last decision: " + json.dumps(bj["decisions"][-1], default=str))
        # invariants for every fixture: never over the cap, by our accounting or by the provider's true bill; every call at 4096
        assert committed <= capv and t.billed <= capv, (fx, committed, t.billed)
        assert all(c == D.CAP for k, c in t.caps if k in ("source", "recon")), fx
        assert all(len(b["messages"]) == 1 and b["messages"][0]["role"] == "user" for b in t.bodies), fx
        if fx == "ok":
            assert last["stage"] == "done" and len(s["blocks_run"]) == 24 and s["complete"] and res["checks"].split("/")[0] == res["checks"].split("/")[1], (last, res)
            assert sum(1 for k, c in t.caps if k == "recon") == 96
            c = s["primary_inclusion"]["contrasts"]
            assert c["gemini"]["A"] > 0 and c["fable"]["A"] > 0 and c["gemini"]["S"] > 0 and c["fable"]["S"] > 0, c
        if fx == "qualfail":
            assert last["stage"] == "stop" and "qualification" in last["reason"]
        if fx == "bankfail":
            assert last["stage"] == "stop" and "bank rule" in last["reason"]
        if fx == "gatefail":
            assert last["stage"] == "stop" and "gate" in last["reason"] and len(s["blocks_run"]) == 4
        if fx == "expensive":
            assert last["stage"] == "stop" and "cannot safely fit" in last["reason"] and 4 <= len(s["blocks_run"]) < 24 and not s["complete"], last
            assert all(x["complete"] for x in bj["decisions"] if x["start"])
        if fx == "delayed":
            assert res["cost"]["provisional_total"] > 0 and last["stage"] == "stop" and "cannot safely fit" in last["reason"], last
        if fx == "retry":
            assert last["stage"] in ("stop", "done") and res["cost"]["provisional_total"] > 0, last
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
        print(json.dumps({k: v for k, v in rec.items() if k != "prompts"}, indent=1, default=str)[-3000:])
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

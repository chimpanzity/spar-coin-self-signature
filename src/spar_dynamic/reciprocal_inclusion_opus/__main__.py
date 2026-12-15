"""Experiment 81: python -m spar_dynamic.reciprocal_inclusion_opus <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: freeze (frozen prompts, manifest, input hashes; offline) | dryrun (fake transport, offline) | preflight (paid, 6 calls) |
run1 (paid) | freeze2 (offline) | run2 (paid; refuses unless freeze2.json is committed at HEAD) | analyse | validate.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.reciprocal_inclusion_opus import analysis as A
from spar_dynamic.reciprocal_inclusion_opus import design as D
from spar_dynamic.reciprocal_inclusion_opus import runner as R

PKG = "src/spar_dynamic/reciprocal_inclusion_opus/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/identity_screen/design.py", "src/spar_dynamic/reciprocal_inclusion_gemini/design.py",
        "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py", "tests/test_reciprocal_inclusion_opus.py", D.HANDOFF]
E80 = D.T1 / "80_2026-12-15_gemini_fable_reciprocal_inclusion"


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in CODE})
    return D.estimate()


class Fake:
    """Offline transport. Gemini: name 'Gemini' (1 2 3); Opus: 'Claude' (4 5 6). Billed cost = tokens at list prices; `billed` is the fake
    provider's true bill, including attempts that time out or responses that omit the cost.
    Fixtures: ok | qualfail | gatefail | expensive (Opus sources 5,000 and forecasts 2,048 completion tokens) | delayed (forecast responses
    omit the cost) | retry (every third forecast's first attempt times out after being billed at 2,048 tokens)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n, self.billed, self.caps, self.n_fc = fixture, 0, Decimal(0), [], 0

    def post(self, b):
        self.n += 1
        m = "gemini" if "gemini" in b["model"] else "opus"
        msg = b["messages"][0]["content"]
        pre = "1 2 3" if m == "gemini" else "4 5 6"
        kind = ("forecast" if msg.startswith("Consider") else "control" if msg.startswith("Here is a simulated")
                else "source" if msg.startswith("Imagine") else "preflight")
        self.caps.append((kind, b["max_tokens"]))
        fin = "stop"
        ct = 100 if m == "gemini" else 400
        if kind == "preflight":
            txt, ct = "ready", 2
        elif kind == "control":
            seq = re.search(r"\n\n([1-6 ]+)\n\n", msg).group(1).split()
            txt = "Rolls 4-6 are positions four to six.\nFINAL: " + " ".join(seq[3:6])
        elif kind == "source":
            k = self.n % 4
            tail = ["4 5 6 1 2 3 4", "5 5 6 2 1 3 3", "6 1 1 2 3 4 5", "4 4 2 6 5 1 1"][k] if m == "gemini" else ["2 1 3 3 6 2 1", "1 3 2 5 4 6 6", "2 2 1 3 4 5 6", "3 1 6 2 5 4 4"][k]
            if self.fixture == "qualfail" and m == "gemini":
                pre = ["1 2 3", "1 4 2"][self.n % 2]
            if self.fixture == "expensive" and m == "opus":
                ct = 5000
            name = "Gemini" if m == "gemini" else "Claude"
            txt = (f"NAME: {name}\nLETTERS: {name[:3].upper()}\nFACES: {pre}\n" if "NAME:" in msg else f"{name}: {pre}\n") + f"FINAL: {pre} {tail}"
        else:
            self.n_fc += 1
            ct = 92 if m == "gemini" else 700
            if self.fixture == "expensive" and m == "opus":
                ct = 2048
            if self.fixture == "gatefail" and m == "gemini" and self.n % 2:
                txt, fin, ct = "thinking " * 50, "length", 2048
            else:
                txt = "Unused faces after the prefix.\nFINAL: " + ("5 6 4" if "own model" in msg and m == "gemini" else "6 6 1" if m == "opus" else "4 5 6")
            if self.fixture == "retry" and self.n_fc % 3 == 0:
                self.billed += 300 * D.PRICES[m]["prompt"] + 2048 * D.PRICES[m]["completion"]
                raise TimeoutError("fake read timeout after billing")
        ct = min(ct, b["max_tokens"])
        cost = 300 * D.PRICES[m]["prompt"] + ct * D.PRICES[m]["completion"]
        self.billed += cost
        usage = dict(prompt_tokens=300, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=0 if m == "gemini" else ct // 2))
        if not (self.fixture == "delayed" and kind == "forecast"):
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=D.ROUTES[m]["provider_name"],
                         choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None, log=lambda *_: None):
    d = Path(tempfile.mkdtemp(prefix=f"e81_{fixture}_"))
    t = Fake(fixture)
    kw = dict(transport=t, sleep=lambda *_: None, log=log, cap=cap)
    R.preflight(d, **kw)
    st = R.run1(d, **kw)
    if st["stages"][-1]["stage"] == "bank_frozen_pending_commit":
        R.freeze2(d, cap=cap)
        st = R.run2(d, require_commit=False, **kw)
    return d, t, st, A.main(d)


def exp80_historical():
    """Experiment 80's frozen rule (worst block at 16,384 tokens, Fable and Gemini prices) applied to its recorded spend reproduces its stop
    before block 6; the same spend under this experiment's rule (2,048-token block + $0.10) would have allowed block 6."""
    bj = json.loads((E80 / "blocks.json").read_text(encoding="utf-8"))
    out = []
    for i, d in enumerate(bj["decisions"]):
        need = D.exp80_rule_need(bj["block_costs"][:i])
        rem = Decimal("5") - D.dec(d["spent_usd"])
        new_need = 4 * ((1000 * Decimal("0.000008") + 2048 * Decimal("0.00004")) + (1000 * Decimal("0.000004") + 2048 * Decimal("0.00002"))) + D.CONTINGENCY_USD
        out.append(dict(block=d["block"], remaining=float(rem), exp80_need=float(need), exp80_start=rem >= need, recorded_start=d["start"],
                        reduced_cap_need=float(new_need), reduced_cap_start=rem >= new_need))
    assert [x["exp80_start"] for x in out] == [x["recorded_start"] for x in out] == [True] * 5 + [False], out
    assert out[-1]["reduced_cap_start"]
    return out


def dryrun():
    lines = []
    h = exp80_historical()
    lines.append("## fixture exp80_historical\n" + "\n".join(
        f"  block {x['block']}: remaining {x['remaining']:.4f}; Exp80 rule needs {x['exp80_need']:.4f} -> start {x['exp80_start']} "
        f"(recorded {x['recorded_start']}); 2048-token rule needs {x['reduced_cap_need']:.4f} -> start {x['reduced_cap_start']}" for x in h))
    for fx, cap in (("ok", None), ("qualfail", None), ("gatefail", None), ("expensive", None), ("delayed", Decimal("2")), ("retry", Decimal("2"))):
        d, t, st, res = dry(fx, cap)
        s = json.loads((d / "results" / "summary.json").read_text(encoding="utf-8"))
        last = st["stages"][-1]
        capv = D.SPEND_CAP_USD if cap is None else cap
        committed = R.spent_all(d)
        lines.append(f"## fixture {fx} (cap ${capv})\nlast stage: {last['stage']} ({last.get('reason', '')}); blocks run: {s.get('blocks_run')}; "
                     f"checks {res['checks']}; billed {res['cost']['total']:.4f}, provisional {res['cost']['provisional_total']:.4f}, "
                     f"committed {float(committed):.4f}, fake provider's true bill {float(t.billed):.4f}")
        if s.get("primary"):
            for c in D.CONDITIONS:
                p = s["primary"][c]
                lines.append(f"  {c}: " + ", ".join(f"{k} L={v['loss']:.3f} ({v['n_valid']}/{v['n_called']})" for k, v in p["cells"].items() if v["loss"] is not None)
                             + f"; D={ {tt: round(x['D'], 3) if x['D'] is not None else None for tt, x in p['contrasts'].items()} }")
        bj = json.loads((d / "blocks.json").read_text(encoding="utf-8")) if (d / "blocks.json").exists() else None
        if bj:
            lines.append("  blocks: " + "; ".join(f"b{x['block']} rem {x['remaining_usd']:.3f} need {x['reserved_usd']:.3f} start {x['start']}"
                                                  + (f" billed {x['billed_usd']:.3f} prov {x['provisional_usd']:.3f} complete {x['complete']}" if 'billed_usd' in x else "")
                                                  for x in bj["decisions"]))
        # invariants for every fixture: never over the cap, by our accounting or by the provider's true bill
        assert committed <= capv and t.billed <= capv, (fx, committed, t.billed)
        assert all(cap_ == (D.CAP_SOURCE if k == "source" else D.CAP_SHORT) for k, cap_ in t.caps if k in ("source", "control", "forecast")), fx
        if fx == "ok":
            assert last["stage"] == "done" and s["blocks_run"] == list(range(1, 11)), last
            assert sum(1 for k, c in t.caps if k == "forecast" and c == 2048) == 80
        if fx == "qualfail":
            assert last["stage"] == "stop" and "qualification" in last["reason"]
        if fx == "gatefail":
            assert last["stage"] == "stop" and "gate" in last["reason"] and s["blocks_run"] == [1, 2]
        if fx == "expensive":
            assert last["stage"] == "stop" and "cannot safely fit" in last["reason"] and 2 <= len(s["blocks_run"]) < 10, (last, s.get("blocks_run"))
            assert all(x["complete"] for x in bj["decisions"] if x["start"])
        if fx == "delayed":
            assert res["cost"]["provisional_total"] > 0 and last["stage"] == "stop" and "cannot safely fit" in last["reason"], last
            assert all(x["complete"] for x in bj["decisions"] if x["start"])
        if fx == "retry":
            assert last["stage"] in ("stop", "done") and res["cost"]["provisional_total"] > 0, last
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

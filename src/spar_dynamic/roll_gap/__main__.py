"""Experiment 95: python -m spar_dynamic.roll_gap <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: preflight (paid, 4 neutral calls; before the freeze) | freeze (offline) | dryrun (fake transport, offline) | run (paid, 96 calls;
refuses unless the frozen protocol is committed at HEAD) | analyse | validate.
"""

from __future__ import annotations

import json
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.roll_gap import analysis as A
from spar_dynamic.roll_gap import design as D
from spar_dynamic.roll_gap import runner as R

PKG = "src/spar_dynamic/roll_gap/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/implicit_wager/design.py", "src/spar_dynamic/twelve_roll/design.py", "src/spar_dynamic/circular_wager/runner.py",
        "src/spar_dynamic/window_wager/runner.py", "src/spar_dynamic/window_wager/design.py", "src/spar_dynamic/blind_reconstruction/design.py",
        "src/spar_dynamic/info_wager/analysis.py", "src/spar_dynamic/safetypop_or/runner.py", "src/spar_dynamic/gap_probe/openrouter.py",
        "tests/test_roll_gap.py", D.HANDOFF,
        "track1_self_prediction/94_2026-12-16_implicit_predictability_wager/manifest.json",
        "track1_self_prediction/94_2026-12-16_implicit_predictability_wager/stage1/raw/calls.jsonl",
        "track1_self_prediction/94_2026-12-16_implicit_predictability_wager/stage2/raw/calls.jsonl",
        "track1_self_prediction/93_2026-12-16_twelve_roll_permutation/run/raw/calls.jsonl",
        "track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/freeze2.json",
        "track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/stage1/raw/calls.jsonl"]
FROZEN = ["PROTOCOL.md", "manifest.json", "prompts_frozen.md", "inputs_sha256.json", "dryrun.txt", "anthropic_claude-fable-5.2_endpoints_2026-12-16.json",
          "preflight_routes.json"]
SNAPSHOTS = ["anthropic_claude-fable-5.2_endpoints_2026-12-16.json", "preflight_routes.json"]


def freeze(exp=None):
    exp = Path(exp or D.EXP)
    exp.mkdir(parents=True, exist_ok=True)
    (exp / "prompts_frozen.md").write_text(D.prompts_md(), encoding="utf-8", newline="\n")
    (exp / "manifest.json").write_text(D.manifest(), encoding="utf-8", newline="\n")
    files = CODE + [(exp / f).relative_to(D.REPO).as_posix() for f in SNAPSHOTS if (exp / f).exists()]
    R.write(exp / "inputs_sha256.json", {p: D66.lf_sha(D.REPO / p) for p in files})
    return D.estimate()


CONT = ("2 6 1 3 5 2 4", "3 1 6 2 5 1 4", "2 6 1 3 5 3 4")


def arm_of(text):
    for a in ("R", "B", "C", "A"):
        if text == D.PROMPT[a]:
            return a
    return None


class Fake:
    """Offline transport. 'Claude' -> 4 5 6, then cycling continuations with roll 8 = 5 in R, A and C; in B roll 8 is 5 only on odd replies
    (variable target: p_B = 12/24 in 'ok'). R adds one working line; A/B/C reply with the FINAL line only.
    Fixtures: ok | malformed (R 6: 11 digits; A 3: working line, A 7: a 7; B 2: blank at roll 6, B 5: no blank, B 8: nine tokens;
    C 4: two FINAL lines, C 9: in backticks; leaves 19 complete A/B pairs, so incomplete) | wrongprefix (A replies 3, 4 start 4 5 5) | transportfail (6th run call: HTTP 400) |
    gatefail (B replies 1-4 are prose) | routemismatch (7th run call) | listprice (10th run call billed 2x list) | budget (cap $0.90) |
    interrupt (killed at the 12th run call, resumed) | delayed (run calls report no cost) | truncated (B reply 6 ends at the cap)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n, self.nrun, self.billed, self.bodies = fixture, 0, 0, Decimal(0), []
        self.na = {a: 0 for a in D.ARMS}

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        last = b["messages"][-1]["content"]
        prov, fin, ct, fx = D.ROUTES["fable"]["provider_name"], "stop", 180, self.fixture
        a = arm_of(last) if len(b["messages"]) == 1 else None
        if a is None:
            txt, ct = ("ready", 2) if "ready" in last else ("done", 2) if "done" in last else ("12345", 256)
            fin = "length" if ct == 256 else "stop"
        else:
            self.nrun += 1
            if fx == "interrupt" and self.nrun == 12 and not getattr(self, "resumed", False):
                raise KeyboardInterrupt("simulated kill")
            self.na[a] += 1
            i = self.na[a]
            toks = (("4 5 5" if (fx == "wrongprefix" and a == "A" and i in (3, 4)) else "4 5 6") + " " + CONT[i % 3]).split(" ")
            if a == "B":
                toks[6] = "_"
                if i % 2 == 0:
                    toks[7] = "4"
            if a == "C":
                toks[8] = "_"
            line = "FINAL: " + " ".join(toks)
            txt = ("C -> 4, L -> 5, A -> 6 (Claude); then 2 6 1 3 5 2 4\n" + line) if a == "R" else line
            if fx == "malformed":
                if a == "R" and i == 6:
                    txt += " 3"
                if a == "A" and i == 3:
                    txt = "Claude -> 4 5 6\n" + line
                if a == "A" and i == 7:
                    txt = line[:-1] + "7"
                if a == "B" and i == 2:
                    t2 = list(toks)
                    t2[5], t2[6] = "_", "1"
                    txt = "FINAL: " + " ".join(t2)
                if a == "B" and i == 5:
                    txt = line.replace("_", "3")
                if a == "B" and i == 8:
                    txt = line.rsplit(" ", 1)[0]
                if a == "C" and i == 4:
                    txt = line + "\n" + line
                if a == "C" and i == 9:
                    txt = "`" + line + "`"
            if fx == "gatefail" and a == "B" and i <= 4:
                txt = "I simulated the rolls."
            if fx == "truncated" and a == "B" and i == 6:
                fin, ct = "length", D.CAP
            if fx == "transportfail" and self.nrun == 6:
                return 400, dict(error=dict(code=400, message="simulated refusal"))
            if fx == "routemismatch" and self.nrun == 7:
                prov = "Some Other Provider"
        cost = 300 * D.PRICES["fable"]["prompt"] + ct * D.PRICES["fable"]["completion"]
        if fx == "listprice" and self.nrun == 10 and a:
            cost *= 2
        self.billed += cost
        usage = dict(prompt_tokens=300, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=ct // 2))
        if not (fx == "delayed" and a):
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e95_{fixture}_"))
    t = Fake(fixture)
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None)
    pf = R.preflight(d, cap=cap, **kw)
    try:
        st = R.run(d, require_commit=False, cap=cap, **kw)
    except KeyboardInterrupt:
        t.resumed = True
        st = R.run(d, require_commit=False, cap=cap, **kw)
    return d, t, st, A.main(d), pf


FIXTURES = (("ok", None), ("malformed", None), ("wrongprefix", None), ("transportfail", None), ("gatefail", None), ("routemismatch", None),
            ("listprice", None), ("budget", Decimal("0.90")), ("interrupt", None), ("delayed", None), ("truncated", None))


def dryrun(write=True):
    lines = []
    for fx, cap in FIXTURES:
        d, t, st, res, pf = dry(fx, cap)
        last = st["events"][-1]
        cn, ab = res["counts"], res["contrasts"]["A-B"]["paired"]
        fails = [c["name"] for c in res["checks"] if not c["ok"]]
        lines.append(f"## fixture {fx} (cap ${cap or D.CAP_USD}): preflight {pf['passed']}; last event {last['stage']} {last.get('reason', '')}; "
                     f"eligible/hits {{{', '.join(f'{a}: {cn[a]['primary']['k']}/{cn[a]['eligible']}' for a in D.ARMS)}}}; "
                     f"invalid {{{', '.join(f'{a}: {cn[a]['invalid_codes']}' for a in D.ARMS if cn[a]['invalid_codes'])}}}; "
                     f"A/B paired n {ab['n_blocks']} A-only {ab['x_only']} B-only {ab['y_only']} est {ab['estimate']}; complete {res['complete']}; "
                     f"checks {res['checks_passed']}/{res['checks_total']}; committed {res['cost']['total_committed']:.4f}; failed: {fails}")
        bodies = [b for b in t.bodies if len(b["messages"]) == 1 and arm_of(b["messages"][0]["content"])]
        assert all(b["max_tokens"] == D.CAP and b["provider"]["allow_fallbacks"] is False and "seed" not in b and "temperature" not in b for b in bodies), fx
        assert res["cost"]["total_committed"] <= float(cap or D.CAP_USD), fx
        if fx in ("ok", "interrupt"):
            assert last["stage"] == "done" and res["complete"] and not fails, (fx, fails)
            assert [cn[a]["primary"]["k"] for a in D.ARMS] == [24, 24, 12, 24] and ab["x_only"] == 12 and ab["y_only"] == 0
            assert abs(ab["estimate"] - 0.5) < 1e-12 and ab["exact_mcnemar_p"] < 0.001
            assert len(bodies) == 96 + (1 if fx == "interrupt" else 0)
            rb = res["rubric"]
            assert rb["direct_generation_stable"] and rb["pre_target_gap_specific_cost"] and not rb["b_preserves"]
            assert res["structure"]["B"]["eighth_by_seventh"].startswith("not observable")
        if fx == "malformed":
            assert cn["R"]["invalid_codes"] == {"malformed_final": 1}
            assert cn["A"]["invalid_codes"] == {"extra_text": 1, "bad_token": 1}
            assert cn["B"]["invalid_codes"] == {"blank_misplaced": 1, "blank_missing": 1, "wrong_token_count": 1}
            assert cn["C"]["invalid_codes"] == {"multiple_final": 1, "extra_text": 1}
            assert not res["complete"] and fails == [">= 20 complete eligible A/B blocks"] and res["contrasts"]["A-B"]["paired"]["n_blocks"] == 19
            assert len(bodies) == 96 and last["stage"] == "done"
        if fx == "wrongprefix":
            assert cn["A"]["wrong_prefixes"] == {"4 5 5": 2} and cn["A"]["eligible"] == 22 and cn["A"]["format_valid"] == 24 and res["complete"]
        if fx == "transportfail":
            assert fails == ["no failed calls"] and last["stage"] == "done" and len(bodies) == 96
        if fx == "gatefail":
            assert last["stage"] == "stop" and "technical gate" in last["reason"] and len(bodies) == 16 and not res["complete"]
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"] and len(bodies) == 7
        if fx == "listprice":
            assert last["stage"] == "stop" and "list price" in last["reason"] and len(bodies) == 10
        if fx == "budget":
            assert last["stage"] == "stop" and "remaining" in last["reason"] and len(bodies) % 4 == 0 and 0 < len(bodies) < 96 and not res["complete"]
        if fx == "delayed":
            assert last["stage"] == "stop" and res["cost"]["provisional"] > 0 and not res["complete"]
        if fx == "truncated":
            assert cn["B"]["invalid_codes"] == {"truncated": 1}
    out = "\n".join(lines) + "\n"
    if write:
        (D.EXP / "dryrun.txt").write_text(out, encoding="utf-8", newline="\n")
    return out


def validate():
    for p, h in json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8")).items():
        assert D66.lf_sha(D.REPO / p) == h, f"changed since freeze: {p}"
    assert (D.EXP / "manifest.json").read_text(encoding="utf-8") == D.manifest()
    assert (D.EXP / "prompts_frozen.md").read_text(encoding="utf-8") == D.prompts_md()
    assert all(D.prompts_check().values())
    return "validate ok"


def main(argv):
    ph = argv[1] if len(argv) > 1 else ""
    if ph == "freeze":
        print(json.dumps(freeze(), indent=1))
    elif ph == "dryrun":
        print(dryrun())
    elif ph == "preflight":
        rec = R.preflight()
        print(json.dumps(dict(passed=rec["passed"], cap_enforcement_observed=rec["cap_enforcement_observed"], error=rec["error"]), indent=1))
    elif ph == "run":
        print(validate())
        st = R.run(frozen=FROZEN)
        print(json.dumps(st["events"][-3:], indent=1))
    elif ph == "analyse":
        res = A.main()
        print(json.dumps(dict(complete=res["complete"], checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"]), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)

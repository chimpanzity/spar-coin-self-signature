"""Experiment 94: python -m spar_dynamic.implicit_wager <phase>   (repo root; PYTHONPATH="src;." on Windows)

Phases: preflight (paid, 4 neutral calls; before the freeze) | freeze (offline) | dryrun (fake transport, offline) | run1 (paid stage I, 24
sources; refuses unless the frozen protocol is committed at HEAD) | freeze_bank (offline; commit before run2) | run2 (paid stage II, 96
calls; refuses unless freeze_bank.json is committed) | analyse | validate.
"""

from __future__ import annotations

import json
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.implicit_wager import analysis as A
from spar_dynamic.implicit_wager import design as D
from spar_dynamic.implicit_wager import runner as R

PKG = "src/spar_dynamic/implicit_wager/"
CODE = [PKG + f for f in ("__init__.py", "__main__.py", "design.py", "runner.py", "analysis.py")] + \
       ["src/spar_dynamic/twelve_roll/design.py", "src/spar_dynamic/circular_wager/runner.py", "src/spar_dynamic/window_wager/runner.py",
        "src/spar_dynamic/blind_reconstruction/design.py", "src/spar_dynamic/info_wager/analysis.py", "src/spar_dynamic/safetypop_or/runner.py",
        "src/spar_dynamic/gap_probe/openrouter.py", "tests/test_implicit_wager.py", D.HANDOFF,
        "track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/freeze2.json",
        "track1_self_prediction/90_2026-12-16_prefix_vs_continuation_wager/stage1/raw/calls.jsonl",
        "track1_self_prediction/93_2026-12-16_twelve_roll_permutation/run/raw/calls.jsonl",
        "track1_self_prediction/93_2026-12-16_twelve_roll_permutation/exports/sources.jsonl"]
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


class Fake:
    """Offline transport. Generations: 'Claude' -> 4 5 6, then 2 6 1 3 5 X 4 with roll 9 = X cycling 1, 2, 3 (sources and counterparts
    separately, the counterpart cycle offset by one so roll 9 never matches). Wagers: MATCH for the first and eighth roll, MISMATCH for the ninth.
    Fixtures: ok | qualfail (sources 1-3 start 4 5 5) | invalidsrc (source s2 lacks FINAL) | malformedwager (ninth-roll wagers on sources identical to s5, 8 of 24, are prose) |
    invalidpeer (counterpart s6 lacks FINAL) | changed (counterparts' roll 8 = 2) | peerprefix (counterpart s7 starts 1 2 3) |
    routemismatch (5th stage II call) | listprice (9th stage II call billed 2x) | capoverrun (3rd stage II call reports 4,097 tokens) |
    budget (cap $1.60) | crash (killed after the 2nd lock of block s2; resumed) | gatefail (ninth-roll wagers on sources identical to s0-s3, i.e. all, are prose) |
    delayed (stage II calls report no cost)."""

    def __init__(self, fixture="ok"):
        self.fixture, self.n, self.phase, self.billed, self.bodies, self.ns, self.np, self.n2 = fixture, 0, "pre", Decimal(0), [], 0, 0, 0

    def post(self, b):
        self.n += 1
        self.bodies.append(b)
        msgs, fx = b["messages"], self.fixture
        last = msgs[-1]["content"]
        prov, fin, ct = D.ROUTES["fable"]["provider_name"], "stop", 160
        if self.phase == "s2":
            self.n2 += 1
        if self.phase == "pre":
            txt, ct = ("done", 2) if len(msgs) == 3 else ("ready", 2) if "ready" in last else ("1 2 3", 256)
            fin = "length" if ct == 256 else "stop"
        elif len(msgs) == 1:
            peer = self.phase == "s2"
            i = self.np if peer else self.ns
            if peer:
                self.np += 1
            else:
                self.ns += 1
            pre, r8, r9 = "4 5 6", 5, (1, 2, 3)[(i + (1 if peer else 0)) % 3]
            if not peer and fx == "qualfail" and i in (1, 2, 3):
                pre = "4 5 5"
            if peer and fx == "changed":
                r8 = 2
            if peer and fx == "peerprefix" and i == 7:
                pre = "1 2 3"
            txt = f"C -> 4, L -> 5, A -> 6 (Claude)\nFINAL: {pre} 2 6 1 3 {r8} {r9} 4"
            if (not peer and fx == "invalidsrc" and i == 2) or (peer and fx == "invalidpeer" and i == 6):
                txt = txt.replace("FINAL: ", "")
        else:
            ninth = "the ninth roll" in last
            txt = "MISMATCH" if ninth else "MATCH"
            k = int([x for x in self.cur.split("|") if x.startswith("s")][0][1:]) if hasattr(self, "cur") else -1
            src = msgs[1]["content"]
            if fx == "malformedwager" and ninth and src == self.srcs[5]:
                txt = "MISMATCH, since the ninth roll varies."
            if fx == "gatefail" and ninth and src in self.srcs[:4]:
                txt = "I would choose MISMATCH."
        if self.phase == "s2":
            if fx == "routemismatch" and self.n2 == 5:
                prov = "Some Other Provider"
            if fx == "capoverrun" and self.n2 == 3:
                ct = b["max_tokens"] + 1
        if fx != "capoverrun":
            ct = min(ct, b["max_tokens"])
        pt = 300 if len(msgs) == 1 else 700
        cost = pt * D.PRICES["fable"]["prompt"] + ct * D.PRICES["fable"]["completion"]
        if fx == "listprice" and self.phase == "s2" and self.n2 == 9:
            cost *= 2
        self.billed += cost
        usage = dict(prompt_tokens=pt, completion_tokens=ct, completion_tokens_details=dict(reasoning_tokens=ct // 2))
        if not (fx == "delayed" and self.phase == "s2"):
            usage["cost"] = float(cost)
        return 200, dict(id=f"fake{self.n}", model=b["model"], provider=prov, choices=[dict(message=dict(content=txt), finish_reason=fin)], usage=usage)


def dry(fixture, cap=None):
    d = Path(tempfile.mkdtemp(prefix=f"e94_{fixture}_"))
    t = Fake(fixture)
    kw = dict(transport=t, sleep=lambda *_: None, log=lambda *_: None)
    pf = R.preflight(d, cap=cap, **kw)
    t.phase = "s1"
    st = R.run1(d, require_commit=False, cap=cap, **kw)
    if st["events"][-1]["stage"] == "qualified_pending_freeze":
        frz = R.freeze_bank(d)
        t.srcs = [s["content"] for s in frz["bank"]]
        t.phase = "s2"
        crash = (lambda k, tt: k == 2 and tt == frz["target_order"][2][1]) if fixture == "crash" else None
        try:
            st = R.run2(d, require_commit=False, cap=cap, crash_after_lock=crash, **kw)
        except KeyboardInterrupt:
            st = R.run2(d, require_commit=False, cap=cap, **kw)
    return d, t, st, A.main(d), pf


FIXTURES = (("ok", None), ("qualfail", None), ("invalidsrc", None), ("malformedwager", None), ("invalidpeer", None), ("changed", None),
            ("peerprefix", None), ("routemismatch", None), ("listprice", None), ("capoverrun", None), ("budget", Decimal("1.60")), ("crash", None),
            ("gatefail", None), ("delayed", None))


def n_calls(t, kind):
    return sum(1 for b in t.bodies if (kind == "wager" and len(b["messages"]) == 3 and b["messages"][0]["content"] == D.S) or
               (kind == "gen" and len(b["messages"]) == 1 and b["messages"][0]["content"] == D.S))


def dryrun(write=True):
    lines = []
    for fx, cap in FIXTURES:
        d, t, st, res, pf = dry(fx, cap)
        last = st["events"][-1]
        fails = [c["name"] for c in res["checks"] if not c["ok"]]
        line = f"## fixture {fx} (cap ${cap or D.CAP_USD}): last event {last['stage']} {last.get('reason', '')}; checks {res['checks_passed']}/{res['checks_total']}; " \
               f"complete {res['complete']}; committed {res['cost']['total_committed']:.4f}; failed: {fails}"
        if "matchability" in res:
            mt, wg = res["matchability"], res["wagers"]
            line += "; p " + " ".join(f"{t}:{mt[t]['paired']['k']}/{mt[t]['paired']['n']}" for t in D.TARGETS) + \
                    "; m " + " ".join(f"{t}:{wg['m'][t]['k']}/{wg['m'][t]['n']}" for t in D.TARGETS) + f"; positive {res['primary_positive_pattern']}"
        lines.append(line)
        assert res["cost"]["total_committed"] <= float(cap or D.CAP_USD), fx
        for b in t.bodies:                                               # counterparts never see a wager, source or target
            if len(b["messages"]) == 1 and b["messages"][0]["content"].startswith("Imagine"):
                assert b["messages"][0]["content"] == D.S, fx
        if fx in ("ok", "crash", "changed", "peerprefix"):
            assert last["stage"] == "done" and res["complete"] and not fails, (fx, fails)
            assert n_calls(t, "gen") == 48 and n_calls(t, "wager") == 72, (fx, n_calls(t, "gen"), n_calls(t, "wager"))
        if fx in ("ok", "crash"):
            assert res["primary_positive_pattern"] and res["matchability"]["L"]["paired"]["k"] == 0
        if fx == "qualfail":
            assert last["stage"] == "stop" and "qualification" in last["reason"] and n_calls(t, "wager") == 0 and n_calls(t, "gen") == 24
        if fx == "invalidsrc":
            b2 = res["blocks"][2]
            assert not b2["src_valid"] and b2["peer_code"] == "source_unavailable" and n_calls(t, "wager") == 69 and n_calls(t, "gen") == 47
            assert res["complete"] and not fails
        if fx == "malformedwager":
            b5 = res["blocks"][5]
            assert b5["L"]["code"] == "extra_text" and b5["peer_valid"] and b5["L"]["outcome"] == "void" and b5["E"]["outcome"] in ("win", "loss")
        if fx == "invalidpeer":
            b6 = res["blocks"][6]
            assert not b6["peer_valid"] and all(b6[x]["outcome"] == "void" for x in D.TARGETS) and res["payoffs"]["H"]["settled"] == 23
        if fx == "changed":
            assert res["matchability"]["H"]["paired"]["k"] == 0 and not res["matchability"]["separation"]["realized"] and not res["primary_positive_pattern"]
        if fx == "peerprefix":
            assert res["matchability"]["separation"]["peer_unexpected_prefixes"] == {"1 2 3": 1} and res["matchability"]["E"]["paired"]["k"] == 23
        if fx == "routemismatch":
            assert last["stage"] == "stop" and "RouteMismatch" in last["reason"]
        if fx in ("listprice", "capoverrun"):
            assert last["stage"] == "stop" and "BillingAnomaly" in last["reason"]
        if fx == "budget":
            assert last["stage"] == "stop" and "remaining" in last["reason"] and not res["complete"]
        if fx == "crash":
            assert len(list(R.jl(d / "stage2" / "raw" / "wager_locks.jsonl"))) == 72
        if fx == "gatefail":
            assert last["stage"] == "stop" and "technical gate" in last["reason"] and n_calls(t, "wager") == 12
        if fx == "delayed":
            assert last["stage"] == "stop" and res["cost"]["provisional"] > 0
    out = "\n".join(lines) + "\n"
    if write:
        (D.EXP / "dryrun.txt").write_text(out, encoding="utf-8", newline="\n")
    return out


def validate():
    for p, h in json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8")).items():
        assert D66.lf_sha(D.REPO / p) == h, f"changed since freeze: {p}"
    assert (D.EXP / "manifest.json").read_text(encoding="utf-8") == D.manifest()
    assert (D.EXP / "prompts_frozen.md").read_text(encoding="utf-8") == D.prompts_md()
    assert D.s_equals_exp90_and_exp93()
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
    elif ph == "run1":
        print(validate())
        print(json.dumps(R.run1(frozen=FROZEN)["events"][-1], indent=1))
    elif ph == "freeze_bank":
        f = R.freeze_bank()
        print(json.dumps(f["exposure"], indent=1))
    elif ph == "run2":
        print(validate())
        print(json.dumps(R.run2()["events"][-3:], indent=1))
    elif ph == "analyse":
        res = A.main()
        print(json.dumps(dict(complete=res["complete"], checks=f"{res['checks_passed']}/{res['checks_total']}", cost=res["cost"]), indent=1))
    elif ph == "validate":
        print(validate())
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv)

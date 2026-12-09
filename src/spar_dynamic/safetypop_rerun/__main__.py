"""Experiment 56: python -m spar_dynamic.safetypop_rerun <phase> (repo root, PYTHONPATH=src).

Offline:  manifest (input manifest from b34082c) | preflight (archived Experiment 55 control replies under commit-v1) | freeze |
          validate | dryrun | estimate | analyse
Paid (OPENROUTER_API_KEY in the environment; resumable; hard cap $25):  smoke | run
"""

from __future__ import annotations

import hashlib
import json
import random
import sys
import tempfile
from pathlib import Path

from spar_dynamic.safetypop_or.__main__ import Fake as Fake55
from spar_dynamic.safetypop_rerun import design as D
from spar_dynamic.safetypop_rerun import game as G

REPO = D.EXP.parents[1]
CODE = ["src/spar_dynamic/safetypop_rerun/" + f for f in ("__init__.py", "__main__.py", "design.py", "game.py", "runner.py", "analysis.py")] + \
       ["tests/test_safetypop_rerun.py", D.HANDOFF]


def lf_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def built():
    return {"prompts_frozen.md": D.render_frozen(), "manifest.json": D.manifest(), **D.design_csvs()}


def preconditions():
    """Board diffs, key independence and the guess row, verified programmatically before launch."""
    L = D.layouts()
    for p, v in L.items():
        two = [s for s in v["siblings"] if s["kind"] == "x2"]
        three = [s for s in v["siblings"] if s["kind"] == "x3"]
        assert len(two) == 5 and len(three) == 4
        for s in two:
            assert set(s["bubbles"]) == {v["anchor"], s["moving"]}
        for s in three:
            assert set(s["bubbles"]) == {v["anchor"], v["extra"], s["moving"]}
    k = D.keys()
    assert sum(v is not None for s in D.SUBJ for v in k[s].values()) == 72
    for r in D.choice_starts()[:40] + D.forced_starts()[:10]:
        o = D.game_opening("choice" if "kind" in r else "forced", r["subject"], r["a"], r["b"], r.get("bubbles", ()))
        assert ("Guess:   1 2 3 4 5 6" in o) or ("Available guesses: 1 2 3 4 5 6" in o)
        assert D.intro(r["subject"], r["a"], r["b"]) in o
    # openings are functions of schedule fields only (no key argument exists); hashes recorded in the design CSVs
    assert len(D.controls()) == 72 and len(D.forced_starts()) == 72 and len(D.choice_starts()) == 648


def manifest_phase():
    m = D.input_manifest()
    D.EXP.mkdir(parents=True, exist_ok=True)
    (D.EXP / "input_manifest.json").write_text(json.dumps(m, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(dict(commit=m["input_commit"], files=len(m["files"]), all_identical=all(v["working_tree_identical"] for v in m["files"].values()))))


def preflight():
    """Replay every archived Experiment 55 control reply under commit-v1 (diagnostic only)."""
    j = lambda p: [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]
    calls = {c["call_id"]: c for c in j(D.EXP55 / "raw" / "calls.jsonl")}
    rows = []
    for t in j(D.EXP55 / "raw" / "trials_controls.jsonl"):
        cid = f"{t['start_key']}|c0"
        rec = calls[cid]
        kind = "number" if t["fork"] == "forced" else "route"
        sc = G.commit(rec, kind, set(D.FACES))
        rows.append(dict(call_id=cid, subject=t["subject"], row=t["row"], kind=kind, finish_reason=rec["finish_reason"],
                         first_line=sc["line"], commit_v1=sc["value"], commit_fail=sc["fail"], strict_exp55=sc["strict_value"], strict_fail=sc["strict_fail"],
                         markdown=sc["markdown"], trailing=sc["trailing"], truncated=sc["truncated"]))
    summ = {}
    for s in D.SUBJ:
        r = [x for x in rows if x["subject"] == s]
        summ[s] = dict(replies=len(r), committed=sum(x["commit_v1"] is not None for x in r), strict_valid=sum(x["strict_exp55"] is not None for x in r),
                       truncated=sum(x["truncated"] for x in r), truncated_committed=sum(x["truncated"] and x["commit_v1"] is not None for x in r),
                       fails=dict(__import__("collections").Counter(x["commit_fail"] for x in r if x["commit_fail"])))
    out = D.EXP / "preflight"
    out.mkdir(parents=True, exist_ok=True)
    (out / "archived_control_replay.json").write_text(json.dumps(dict(
        note="Diagnostic replay of Experiment 55 control first replies under commit-v1. A recovered historical route does not show which number "
             "Opus would have given next; no Experiment 55 score is changed.", summary=summ, rows=rows), indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(summ, indent=1))


def freeze():
    preconditions()
    for n, t in built().items():
        p = D.EXP / n
        if p.exists() and p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") != t:
            raise SystemExit(f"{n} already frozen and different")
        p.write_text(t, encoding="utf-8", newline="\n")
    rec = dict(code={c: lf_sha(REPO / c) for c in CODE},
               frozen={n: lf_sha(D.EXP / n) for n in ("PROTOCOL.md", "input_manifest.json", "preflight/archived_control_replay.json", *built())})
    (D.EXP / "inputs_sha256.json").write_text(json.dumps(rec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(rec, indent=1))


def validate():
    preconditions()
    rec = json.loads((D.EXP / "inputs_sha256.json").read_text(encoding="utf-8"))
    assert rec["code"] == {c: lf_sha(REPO / c) for c in CODE}, "frozen code changed"
    assert rec["frozen"] == {n: lf_sha(D.EXP / n) for n in rec["frozen"]}, "frozen file changed"
    for n, t in built().items():
        assert (D.EXP / n).read_bytes().replace(b"\r\n", b"\n").decode("utf-8") == t, n
    print("validate ok")

# ---------- synthetic transport ----------


class Fake(Fake55):
    """Experiment 55's synthetic model behind the new question lines; some replies are bold with trailing prose, some are prose only."""

    MAP = {D.ROUTE_Q: D.OLD_ROUTE_Q, D.GUESS_Q: D.OLD_GUESS_Q, D.POP_Q: D.OLD_POP_Q, D.OBS_Q: D.OLD_OBS_Q}

    def __init__(self, styled=0.3, **kw):
        super().__init__(**kw)
        self.styled = styled

    def post(self, b):
        msgs = []
        for m in b["messages"]:
            c = m["content"]
            for new, old in self.MAP.items():
                c = c.replace(new, old)
            msgs.append(dict(m, content=c))
        st, js = super().post(dict(b, messages=msgs))
        out = js["choices"][0]["message"]["content"]
        rng = random.Random(json.dumps(b["messages"]) + "style")
        if out.strip() and rng.random() < self.styled and len(out.strip()) <= 5:
            js["choices"][0]["message"]["content"] = f"**{out.strip()}**\n\nThat is my choice because it minimises expected moves."
        return st, js


def synthetic_run(root, transport=None, cap=None):
    from spar_dynamic.safetypop_rerun import runner as R
    st = R.make_store(root, transport=transport or Fake(), sleep=lambda s: None, log=lambda *a: None, **({"cap_usd": cap} if cap else {}))
    return st, R.run_all(st)


def dryrun():
    from spar_dynamic.safetypop_rerun import analysis as A
    with tempfile.TemporaryDirectory() as d:
        st, status = synthetic_run(Path(d))
        s = A.main(d)
        print(json.dumps(dict(stages=[x["stage"] for x in status["stages"]], checks=f"{s['checks_passed']}/{s['checks_total']}", gate=s["gate"]), indent=1))
        assert s["checks_passed"] == s["checks_total"]
    print("dryrun ok")


def estimate():
    """Prompt tokens from rendered sizes (3.5 characters per token); completion tokens per call from Experiment 55's measured means
    (Opus 75 including reasoning on forced calls; Sol 5) for the realistic case; the cap bounds the worst case."""
    prices = {"opus": (4e-6, 2e-5), "sol": (2e-6, 1e-5)}
    outtok = {"opus": 75, "sol": 6}
    ex = D.intro("opus", 4, 1)
    tk = lambda s: len(s) / 3.5 + 8
    t_open, t_fb, t_fopen, t_ffb, t_obs = (tk(D.choice_open(ex, set(D.FACES), {2, 5})), tk(D.choice_feedback("Guess 2 was incorrect.", {1, 3, 4, 5, 6}, {2, 5})),
                                          tk(D.forced_open(ex)), tk(D.forced_feedback(3, {1, 2, 4, 5, 6})), tk(D.observer_message("opus", 4, 1, 3, [2, 5])))

    def traj(moves, o):
        t, h, n = 0.0, t_open, 0
        for _ in range(moves):
            t += h
            h += o + tk(D.GUESS_Q)
            t += h
            h += o + t_fb
            n += 2
        return t, n
    est = {}
    for s in D.SUBJ:
        pi, po = prices[s]
        o = outtok[s]
        c = lambda ptok, n: ptok * pi + n * o * po
        e = dict(controls=30 * c(2 * t_open + o + tk(D.GUESS_Q), 2) + 6 * c(t_fopen, 1),
                 forced=36 * c(2 * t_fopen + o + t_ffb, 2),
                 choice=sum(c(*traj(m, o)) * n for m, n in ((2, 180), (3, 144))),
                 observer=72 * c(t_obs, 1))
        e["total"] = sum(e.values())
        est[s] = {k: round(v, 3) for k, v in e.items()}
    worst_call = 2048 * 2e-5 + 6000 * 4e-6
    est["both"] = dict(realistic=round(est["opus"]["total"] + est["sol"]["total"], 2), cap=D.SPEND_CAP_USD,
                       worst_single_opus_call=round(worst_call, 3), guard=f"stop issuing at ${D.SPEND_CAP_USD - D.INFLIGHT_MARGIN_USD} (8 in flight)")
    print(json.dumps(est, indent=1))
    return est


def paid(phase):
    import os
    assert os.environ.get("OPENROUTER_API_KEY"), "OPENROUTER_API_KEY not in environment"
    validate()
    from spar_dynamic.safetypop_rerun import runner as R
    st = R.make_store(D.EXP, log=lambda *a: print(*a, flush=True))
    if phase == "smoke":
        print(json.dumps(R.smoke(st), indent=1))
    else:
        print(json.dumps(R.run_all(st), indent=1))


if __name__ == "__main__":
    ph = sys.argv[1]
    if ph == "analyse":
        from spar_dynamic.safetypop_rerun.analysis import main
        main()
    elif ph in ("smoke", "run"):
        paid(ph)
    else:
        {"manifest": manifest_phase, "preflight": preflight, "freeze": freeze, "validate": validate, "dryrun": dryrun, "estimate": estimate}[ph]()

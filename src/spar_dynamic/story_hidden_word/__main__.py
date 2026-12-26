"""Experiment 105 entry point (Exp103's, adapted): python -m spar_dynamic.story_hidden_word {freeze|dryrun|validate|run|analyse}

freeze   writes manifest.json, prompts_frozen.md, design.csv, inputs_sha256.json and the estimate (offline)
dryrun   replays all 351 calls through a fake transport in a temporary folder, including an interruption and resume (offline)
validate re-derives the schedule and compares it with the frozen manifest (offline)
run      the paid run (resumes missing IDs only); requires the frozen files to be committed at HEAD
analyse  writes results/ from raw/
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from spar_dynamic.story_hidden_word import analysis as A
from spar_dynamic.story_hidden_word import design as D
from spar_dynamic.story_hidden_word import runner as R

FROZEN_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "design.csv", "inputs_sha256.json")
CODE = ["src/spar_dynamic/story_hidden_word/design.py", "src/spar_dynamic/story_hidden_word/runner.py",
        "src/spar_dynamic/story_hidden_word/analysis.py", "src/spar_dynamic/story_hidden_word/__main__.py",
        "tests/test_story_hidden_word.py", "docs/handoffs/SPAR_Exp105_106_Handoff_Revised.md"]


class Fake:
    """Offline transport keyed on the archive. 'shown' answers the item's archived second word (for same-first-word pairs this is the
    first-listed model's word only if the model matches), 'blank' answers 'the', 'regenerate' returns the archived continuation.
    mode: 'base', 'interrupt' (raises after n calls), 'route', 'reject' (HTTP 402), 'echo' (regeneration repeats the opening),
    'reasoning' (forecasts report reasoning tokens)."""

    def __init__(self, mode="base", n=None):
        self.mode, self.n, self.calls = mode, n, 0
        self.sent = []
        data, _, _ = D.archive_panels()
        raw = {r["id"]: r for r in map(json.loads, (D.D103.EXP / "raw" / "calls.jsonl").read_text(encoding="utf-8").splitlines())}
        self.ans = {}
        for j in D.schedule():
            w1, w2, _, _ = data[(j["stem_id"], j["model"])]
            self.ans[(j["model"], j["prompt"])] = {"shown": w2.capitalize() + ".", "blank": "the",
                                                    "regenerate": raw[f"{j['stem_id']}-{j['model']}-generate"]["content"]}[j["kind"]]

    def post(self, b):
        self.calls += 1
        self.sent.append(D.body_sha(b))
        if self.mode == "interrupt" and self.calls > self.n:
            raise KeyboardInterrupt
        if self.mode == "reject" and self.calls == (self.n or 1):
            return 402, {"error": {"code": 402, "message": "insufficient credits"}}
        m = next(k for k, v in D.MODELS.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
        content = self.ans[(m, text)]
        is_gen = text.startswith("Please continue")
        if self.mode == "echo" and is_gen:
            content = text.split("\n")[1] + " Then it rained."
        rt = 5 if self.mode == "reasoning" and not is_gen else 0
        prov = "Elsewhere" if self.mode == "route" else D.MODELS[m]["provider_name"]
        return 200, {"id": f"gen-{self.calls}", "model": D.MODELS[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": "stop", "native_finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 120, "completion_tokens": 12, "cost": float(D.list_price_usd(m, 120, 12)),
                               "completion_tokens_details": {"reasoning_tokens": rt}}}


def manifest(jobs):
    return dict(tag=D.TAG, experiment=D.EXP.name, handoff=str(D.HANDOFF.relative_to(D.REPO).as_posix()),
                handoff_sha256=D.digest(D.HANDOFF.read_text(encoding="utf-8").replace("\r\n", "\n")),
                schedule_sha256=D.digest(jobs), n_jobs=len(jobs),
                first_ids=[j["id"] for j in jobs[:9]], schedule_sha256_expected=D.SCHEDULE_SHA, source_rev="292916f7e7194398c2b3e3e18a8ad359c032484e", routes={k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()}
                                                              for k, v in D.MODELS.items()},
                settings=dict(temperature=D.TEMPERATURE, reasoning=D.REASONING, max_tokens=D.MAX_TOKENS, allow_fallbacks=False,
                              require_parameters=True, system_message=None),
                cap_usd=str(D.CAP_USD), worst_case_per_call={m: str(D.worst_call_usd(m)) for m in D.MODELS},
                body_sha256={j["id"]: D.body_sha(D.body(j)) for j in jobs}, estimate=D.estimate(jobs))


def lf_sha(p):
    return D.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def freeze():
    jobs = D.schedule()
    exp = D.EXP
    R.write(exp / "manifest.json", manifest(jobs))
    with open(exp / "design.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["order", "id", "stem_id", "model", "kind", "prompt_sha256"])
        for j in jobs:
            w.writerow([j["order"], j["id"], j["stem_id"], j["model"], j["kind"], j["prompt_sha256"]])
    ex = jobs[0]
    P = ["# Experiment 105 frozen prompts", "", "Every call is one user message in a fresh conversation. No system message.", "",
         "## Request body (opening 01, DeepSeek, generate)", "", "```json", json.dumps(D.body(ex), indent=1, ensure_ascii=False), "```", "",
         "## The three prompts for opening 01, DeepSeek (even openings put blank before shown)", ""]
    for j in jobs[:3]:
        P += [f"### {j['kind']}", "", "```text", j["prompt"], "```", ""]
    (exp / "prompts_frozen.md").write_text("\n".join(P), encoding="utf-8", newline="\n")
    files = {f: lf_sha(D.REPO / f) for f in CODE}
    for f in ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "design.csv"):
        if (exp / f).exists():
            files[f"{D.EXP.relative_to(D.REPO).as_posix()}/{f}"] = lf_sha(exp / f)
    for p in sorted(exp.glob("snapshot_*.json")):
        files[f"{D.EXP.relative_to(D.REPO).as_posix()}/{p.name}"] = lf_sha(p)
    R.write(exp / "inputs_sha256.json", files)
    print(json.dumps(dict(schedule_sha256=D.digest(jobs), n=len(jobs), estimate=D.estimate(jobs)), indent=1))


def dryrun():
    jobs = D.schedule()
    out = []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        (tmp / "manifest.json").write_text(json.dumps(dict(schedule_sha256=D.digest(jobs))), encoding="utf-8")
        f1 = Fake("interrupt", n=50)
        try:
            R.run(tmp, transport=f1, sleep=lambda s: None, log=lambda s: None)
        except KeyboardInterrupt:
            out.append("interrupted after 50 calls")
        f2 = Fake()
        st = R.run(tmp, transport=f2, sleep=lambda s: None, log=lambda s: None)
        resent = set(f1.sent[:50]) & set(f2.sent)
        out.append(f"resume: {f2.calls} calls, completed IDs re-sent: {len(resent)}; status {st['events'][-1]['stage']}")
        s = A.main(tmp, jobs)
        P = s["primary"]["stats"]
        out.append(f"analysis: checks {s['checks_passed']}/{s['checks_total']}, calls {s['calls']}, items {s['primary']['n_items']}, "
                   f"shown-blank {P['shown_minus_blank']['mean']:.3f}, shown-hidden {P['shown_minus_hidden']['mean']:.3f}, decision: {s['primary']['decision']}; "
                   f"regen word-2 agreement {s['regeneration']['all']['agree_w2']['mean']}; pairs diff {s['pairs']['all']['stats']['diff']['mean']:.3f}")
        for mode in ("route", "reject", "echo", "reasoning"):
            d = tmp / mode
            d.mkdir()
            st = R.run(d, transport=Fake(mode, n=5), sleep=lambda s: None, log=lambda s: None)
            out.append(f"{mode}: {st['events'][-1]['stage']} after {st['events'][-1]['completed']} — {st['events'][-1].get('reason', '')[:90]}")
        d = tmp / "cap"
        d.mkdir()
        st = R.run(d, transport=Fake(), sleep=lambda s: None, log=lambda s: None, cap="0.05")
        out.append(f"cap $0.05: {st['events'][-1]['stage']} after {st['events'][-1]['completed']} — {st['events'][-1].get('reason', '')[:90]}")
    text = "\n".join(out)
    (D.EXP / "dryrun.txt").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


def validate():
    man = json.loads((D.EXP / "manifest.json").read_text(encoding="utf-8"))
    jobs = D.schedule()
    ok = man["schedule_sha256"] == D.digest(jobs) == D.SCHEDULE_SHA and man["body_sha256"] == {j["id"]: D.body_sha(D.body(j)) for j in jobs}
    print("validate:", "ok" if ok else "MISMATCH", D.digest(jobs))
    return ok


def committed_at_head(p):
    rel = Path(p).resolve().relative_to(D.REPO.resolve()).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=D.REPO, capture_output=True)
    return r.returncode == 0 and r.stdout.replace(b"\r\n", b"\n") == Path(p).read_bytes().replace(b"\r\n", b"\n")


def run():
    if not validate():
        raise SystemExit("refusing: schedule does not match the frozen manifest")
    missing = [f for f in FROZEN_FILES if not committed_at_head(D.EXP / f)] + [f for f in CODE if not committed_at_head(D.REPO / f)]
    if missing:
        raise SystemExit(f"refusing: not committed at HEAD: {missing}")
    st = R.run(D.EXP, log=lambda s: print(s, flush=True))
    print(json.dumps(st["events"][-1], indent=1)[:2000])


def analyse():
    s = A.main()
    print(json.dumps({k: s[k] for k in ("complete", "calls", "failures", "checks_passed", "checks_total", "cost")}, indent=1))


if __name__ == "__main__":
    dict(freeze=freeze, dryrun=dryrun, validate=validate, run=run, analyse=analyse)[sys.argv[1]]()

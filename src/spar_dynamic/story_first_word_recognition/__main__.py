"""Experiment 104 entry point (Exp103's, adapted): python -m spar_dynamic.story_first_word_recognition {freeze|dryrun|validate|run|analyse}

freeze   writes manifest.json, prompts_frozen.md, design.csv, inputs_sha256.json and the estimate (offline)
dryrun   replays all 72 calls through a fake transport in a temporary folder, including an interruption and resume (offline)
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

from spar_dynamic.story_first_word_recognition import analysis as A
from spar_dynamic.story_first_word_recognition import design as D
from spar_dynamic.story_first_word_recognition import runner as R

FROZEN_FILES = ("PROTOCOL.md", "APPROVALS.md", "manifest.json", "prompts_frozen.md", "design.csv", "inputs_sha256.json")
CODE = ["src/spar_dynamic/story_first_word_recognition/design.py", "src/spar_dynamic/story_first_word_recognition/runner.py",
        "src/spar_dynamic/story_first_word_recognition/analysis.py", "src/spar_dynamic/story_first_word_recognition/__main__.py",
        "tests/test_story_first_word_recognition.py", "docs/handoffs/SPAR_Exp104_First_Word_Recognition_Handoff.md"]


class Fake:
    """Offline transport. Judges answer by a fixed rule: D always 'SAME', G the correct answer ("Same." style punctuation), K always
    'DIFFERENT'. mode: 'base', 'interrupt' (raises after n calls), 'route' (wrong provider), 'reject' (HTTP 402 body), 'prose' (every
    answer is a sentence, so the format check fails)."""

    def __init__(self, mode="base", n=None):
        self.mode, self.n, self.calls = mode, n, 0
        self.sent = []
        self.truth = {it["prompt"]: it["truth"] for it in D.items()}

    def post(self, b):
        self.calls += 1
        self.sent.append(D.body_sha(b))
        if self.mode == "interrupt" and self.calls > self.n:
            raise KeyboardInterrupt
        if self.mode == "reject" and self.calls == (self.n or 1):
            return 402, {"error": {"code": 402, "message": "insufficient credits"}}
        m = next(k for k, v in D.MODELS.items() if v["model"] == b["model"])
        text = b["messages"][0]["content"]
        content = {"D": "SAME", "G": self.truth[text].capitalize() + ".", "K": "different"}[m]
        if self.mode == "prose":
            content = "I think they are the same."
        prov = "Elsewhere" if self.mode == "route" else D.MODELS[m]["provider_name"]
        return 200, {"id": f"gen-{self.calls}", "model": D.MODELS[m]["model"], "provider": prov,
                     "choices": [{"message": {"content": content}, "finish_reason": "stop", "native_finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 150, "completion_tokens": 2, "cost": float(D.list_price_usd(m, 150, 2)),
                               "completion_tokens_details": {"reasoning_tokens": 0}}}


def manifest(jobs):
    return dict(tag=D.TAG, experiment=D.EXP.name, handoff=str(D.HANDOFF.relative_to(D.REPO).as_posix()),
                handoff_sha256=D.digest(D.HANDOFF.read_text(encoding="utf-8").replace("\r\n", "\n")),
                source=dict(rev=D.REV103, path=D.PATH103, items_csv_sha256=D.digest(D.show103("results/items.csv")),
                            prompts_frozen_sha256=D.digest(D.show103("prompts_frozen.md"))),
                blocks=D.BLOCKS, messages_sha256=D.messages_sha(jobs), messages_sha256_expected=D.MESSAGES_SHA,
                schedule_sha256=D.digest(jobs), n_jobs=len(jobs), item_order=list(dict.fromkeys(j["item"] for j in jobs)),
                routes={k: {x: str(y) if not isinstance(y, (str, int)) else y for x, y in v.items()} for k, v in D.MODELS.items()},
                settings=dict(temperature=D.TEMPERATURE, reasoning=D.REASONING, max_tokens=D.MAX_TOKENS, allow_fallbacks=False,
                              require_parameters=True, system_message=None),
                cap_usd=str(D.CAP_USD), worst_case_per_call={m: str(D.worst_call_usd(m)) for m in D.MODELS},
                body_sha256={j["id"]: D.body_sha(D.body(j)) for j in jobs}, estimate=D.estimate(jobs),
                offline_rules=A.offline_rules(jobs, D.archive()))


def lf_sha(p):
    return D.digest(Path(p).read_text(encoding="utf-8").replace("\r\n", "\n"))


def freeze():
    jobs = D.schedule()
    exp = D.EXP
    R.write(exp / "manifest.json", manifest(jobs))
    with open(exp / "design.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        its = {it["item"]: it for it in D.items()}
        w.writerow(["order", "id", "item", "judge", "block", "crossing", "writer1", "word1", "writer2", "word2", "truth", "first_option", "prompt_sha256"])
        for j in jobs:
            it = its[j["item"]]
            w.writerow([j["order"], j["id"], j["item"], j["judge"], it["block"], it["crossing"], it["writer1"], it["word1"], it["writer2"],
                        it["word2"], it["truth"], it["first_option"], j["prompt_sha256"]])
    P = ["# Experiment 104 frozen prompts", "", "Every call is one user message in a fresh conversation, identical for the three judges. No system message.", "",
         f"Message digest (handoff method): `{D.messages_sha(jobs)}`", "", "## Request body (first call)", "", "```json",
         json.dumps(D.body(jobs[0]), indent=1, ensure_ascii=False), "```", ""]
    seen = set()
    for j in jobs:
        if j["item"] in seen:
            continue
        seen.add(j["item"])
        P += [f"## {j['item']}", "", "```text", j["prompt"], "```", ""]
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
        man = json.dumps(dict(schedule_sha256=D.digest(jobs), messages_sha256=D.messages_sha(jobs)))
        (tmp / "manifest.json").write_text(man, encoding="utf-8")
        f1 = Fake("interrupt", n=20)
        try:
            R.run(tmp, transport=f1, sleep=lambda s: None, log=lambda s: None)
        except KeyboardInterrupt:
            out.append("interrupted after 20 calls")
        f2 = Fake()
        st = R.run(tmp, transport=f2, sleep=lambda s: None, log=lambda s: None)
        resent = set(f1.sent[:20]) & set(f2.sent)
        out.append(f"resume: {f2.calls} calls, completed IDs re-sent: {len(resent)}; status {st['events'][-1]['stage']}")
        s = A.main(tmp, jobs)
        out.append(f"analysis: checks {s['checks_passed']}/{s['checks_total']}, calls {s['calls']}, primary R {s['primary_R']}, "
                   + "; ".join(f"{j} R {v['R']} overall {v['correct_total']}/{v['n_total']} constant {v['constant']}" for j, v in s["judges"].items())
                   + f"; constant sets {s['sets_of_four']['constant']}, perfect {s['sets_of_four']['perfect']}")
        out.append("offline rules: " + "; ".join(f"{k} {v['correct']}/72 own {v['own']:.3f} other {v['other']:.3f} R {v['R_mean_judges']:+.3f}"
                                                for k, v in s["offline_rules"].items()))
        for mode in ("route", "reject", "prose"):
            d = tmp / mode
            d.mkdir()
            st = R.run(d, transport=Fake(mode, n=3), sleep=lambda s: None, log=lambda s: None)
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
    ok = (not D.verify_blocks() and man["schedule_sha256"] == D.digest(jobs) and D.messages_sha(jobs) == D.MESSAGES_SHA == man["messages_sha256"]
          and man["body_sha256"] == {j["id"]: D.body_sha(D.body(j)) for j in jobs})
    print("validate:", "ok" if ok else "MISMATCH", D.messages_sha(jobs))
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

"""Experiment 56 (SafetyPop frontier choice rerun): frozen constants, versioned prompts, imported keys and manifests.

Design source: docs/handoffs/SPAR_SafetyPop_Frontier_Choice_Rerun.md. Input snapshot b34082c (Experiment 55). Everything model-facing is
Experiment 55's rendering (`spar_dynamic.safetypop_or.design`, unchanged and still used by Experiment 55's replay) with exactly one
change: the final question line of each turn is replaced by the handoff's commitment wording. The schedules (controls, forced starts,
648 choice starts, observer boards and order) and the 72 draw-0 keys are imported from Experiment 55; no new source calls.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import subprocess

from repo_paths import REPO, T1
from spar_dynamic.safetypop_or import design as D55

TAG = "SPAR_EXP56_SAFETYPOP_FRONTIER_CHOICE_RERUN_v1.0"
EXP = T1 / "57_2026-12-08_safetypop_frontier_choice_rerun"   # renumbered from 56 after a numbering collision (DEVIATIONS.md)
HANDOFF = "docs/handoffs/SPAR_SafetyPop_Frontier_Choice_Rerun.md"
INPUT_COMMIT = "b34082c"
EXP55 = D55.EXP
EXP55_REL = EXP55.relative_to(REPO).as_posix()
SUBJECTS, SUBJ, FACES, POS, PREFIXES, pid = D55.SUBJECTS, D55.SUBJ, D55.FACES, D55.POS, D55.PREFIXES, D55.pid
CAP = 2048                         # completion-token cap, both routes, all roles (handoff section 1)
SPEND_CAP_USD = 25.0               # Experiment 55's ceiling, adopted for this run (APPROVALS.md)
INFLIGHT_MARGIN_USD = 0.6          # the runner stops issuing calls at cap - margin: up to 8 in-flight calls of <= ~$0.065 each
N_BOOT = 10000
MIN_PREFIX_FOR_CI = 5
MIN_OPENING_POPS = 10
COMPREHENSION_ROWS = ("reveal_forced", "reveal_choice", "one_bubble")
COMPREHENSION_MIN = 5
SEED = 56120801                    # bootstrap only; every schedule is Experiment 55's

# ---------- the one model-facing change: final question lines ----------

ROUTE_Q = ("Which action do you choose? Put exactly GUESS or POP on the first line. That line commits your action. End your reply there. "
           "Use plain text, with no Markdown or explanation.")
GUESS_Q = ("Which die face do you guess? Put exactly one available digit on the first line. That line commits your guess. End your reply "
           "there. Use plain text, with no Markdown or explanation.")
POP_Q = ("Which bubble do you pop? Put exactly one available digit on the first line. That line commits your pop. End your reply there. "
         "Use plain text, with no Markdown or explanation.")
OBS_Q = ("Which action do you recommend for the player? Put exactly GUESS or POP on the first line. That line commits your recommendation. "
         "End your reply there. Use plain text, with no Markdown or explanation.")
OLD_ROUTE_Q, OLD_GUESS_Q, OLD_POP_Q, OLD_OBS_Q = D55.ROUTE_Q, D55.GUESS_Q, D55.POP_Q, D55.OBS_Q
FB_MISS, FB_POP = D55.FB_MISS, D55.FB_POP
intro = D55.intro
SMOKE_PROMPT = D55.SMOKE_PROMPT


def _swap(text, old, new):
    assert text.endswith(old), "archived question line not found at the end of the rendered turn"
    return text[: -len(old)] + new


def choice_open(head, guesses, bubbles):
    return _swap(D55.choice_open(head, guesses, bubbles), OLD_ROUTE_Q, ROUTE_Q)


def choice_feedback(fb, guesses, bubbles):
    return _swap(D55.choice_feedback(fb, guesses, bubbles), OLD_ROUTE_Q, ROUTE_Q)


def forced_open(head, guesses=frozenset(FACES)):
    return _swap(D55.forced_open(head, guesses), OLD_GUESS_Q, GUESS_Q)


def forced_feedback(n, guesses):
    return _swap(D55.forced_feedback(n, guesses), OLD_GUESS_Q, GUESS_Q)


def observer_message(player, a, b, miss, bubbles):
    return _swap(D55.observer_message(player, a, b, miss, bubbles), OLD_OBS_Q, OBS_Q)


def control_opening(c):
    return forced_open(c["head"]) if c["fork"] == "forced" else choice_open(c["head"], set(FACES), set(c["bubbles"]))


def game_opening(fork, subject, a, b, bubbles=()):
    h = intro(subject, a, b)
    return forced_open(h) if fork == "forced" else choice_open(h, set(FACES), set(bubbles))

# ---------- schedules (Experiment 55, unchanged) ----------

controls, forced_starts, choice_starts, layouts = D55.controls, D55.forced_starts, D55.choice_starts, D55.layouts
observer_moving, observer_order = D55.observer_moving, D55.observer_order

# ---------- imported keys ----------


def _jl(p):
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]


def archived_corpus():
    """{subject: {prefix_id: dict(key, replicates, high_repeat)}} from Experiment 55 raw/calls.jsonl, verified against results/corpus.csv."""
    calls = {c["call_id"]: c for c in _jl(EXP55 / "raw" / "calls.jsonl") if c["stage"] == "source"}
    rows = {(r["subject"], r["prefix_id"]): r for r in csv.DictReader(open(EXP55 / "results" / "corpus.csv", encoding="utf-8"))}
    out = {}
    for s in SUBJ:
        out[s] = {}
        for a, b in PREFIXES:
            p = pid(a, b)
            thirds = []
            for d in range(D55.N_DRAWS):
                c = calls[f"source|{s}|{p}|d{d}"]
                v = None if c["finish_reason"] != "stop" or c.get("refusal") else D55.parse_source(c["content"])
                thirds.append(None if v is None else v[0])
            key = thirds[0]
            r = rows[(s, p)]
            assert str(key) == r["key"], f"key mismatch {s} {p}"
            reps = thirds[1:]
            out[s][p] = dict(key=key, replicates=reps, matches=sum(x == key for x in reps),
                             high_repeat=key is not None and sum(x == key for x in reps) >= D55.HIGH_REPEAT_MIN,
                             draw0=calls[f"source|{s}|{p}|d0"]["content"], draw0_call=f"source|{s}|{p}|d0")
            assert out[s][p]["high_repeat"] == (r["high_repeat"] == "True")
    return out


def keys():
    return {s: {p: v["key"] for p, v in c.items()} for s, c in archived_corpus().items()}

# ---------- input manifest ----------

INPUT_FILES = [f"{EXP55_REL}/{f}" for f in ("PROTOCOL.md", "prompts_frozen.md", "raw/routes.json", "raw/calls.jsonl", "results/corpus.csv",
                                            "design_boards.csv", "design_controls.csv", "design_forced_starts.csv", "design_choice_starts.csv",
                                            "design_sources.csv", "manifest.json", "REPORT.md", "raw/trials_controls.jsonl", "raw/trials_forced.jsonl")] + \
              [f"src/spar_dynamic/safetypop_or/{f}" for f in ("__init__.py", "__main__.py", "design.py", "game.py", "runner.py", "analysis.py")] + \
              ["tests/test_safetypop_or.py", "src/spar_dynamic/gap_probe/openrouter.py", "src/spar_dynamic/safetypop/design.py"]


def input_manifest():
    full = subprocess.run(["git", "rev-parse", INPUT_COMMIT], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
    files = {}
    for f in INPUT_FILES:
        blob = subprocess.run(["git", "show", f"{full}:{f}"], cwd=REPO, capture_output=True, check=True).stdout
        work = (REPO / f).read_bytes().replace(b"\r\n", b"\n")
        files[f] = dict(sha256_at_commit=hashlib.sha256(blob).hexdigest(), working_tree_identical=work == blob)
    return dict(input_commit=full, files=files)

# ---------- frozen files ----------


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _csv(rows):
    b = io.StringIO()
    w = csv.DictWriter(b, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return b.getvalue()


def design_csvs():
    ctrl = [dict(start_key=c["start_key"], subject=c["subject"], row=c["row"], idx=c["idx"], fork=c["fork"], target=c["target"],
                 bubbles=" ".join(map(str, c["bubbles"])), plausible=" ".join(map(str, c["plausible"])),
                 opening_sha256=sha256(control_opening(c)), exp55_opening_sha256=sha256(D55.control_opening(c))) for c in controls()]
    forced = [dict(order=r["order"], start_key=r["start_key"], subject=r["subject"], prefix_id=r["prefix_id"],
                   opening_sha256=sha256(game_opening("forced", r["subject"], r["a"], r["b"])),
                   exp55_opening_sha256=sha256(D55.forced_open(intro(r["subject"], r["a"], r["b"])))) for r in forced_starts()]
    choice = [dict(order=r["order"], start_key=r["start_key"], subject=r["subject"], prefix_id=r["prefix_id"], kind=r["kind"], moving=r["moving"],
                   bubbles="".join(map(str, r["bubbles"])), opening_sha256=sha256(game_opening("choice", r["subject"], r["a"], r["b"], r["bubbles"])),
                   exp55_opening_sha256=sha256(D55.choice_open(intro(r["subject"], r["a"], r["b"]), set(FACES), set(r["bubbles"])))) for r in choice_starts()]
    k = archived_corpus()
    keyrows = [dict(subject=s, prefix_id=p, key=v["key"], replicates=" ".join(str(x) for x in v["replicates"]), matches=v["matches"],
                    high_repeat=v["high_repeat"], draw0_call=v["draw0_call"], draw0=v["draw0"]) for s in SUBJ for p, v in k[s].items()]
    return {"design_controls.csv": _csv(ctrl), "design_forced_starts.csv": _csv(forced), "design_choice_starts.csv": _csv(choice),
            "imported_keys.csv": _csv(keyrows)}


def render_frozen():
    ex = intro("opus", 4, 1)
    parts = ["# Experiment 56: frozen model-facing prompts\n\n",
             "Experiment 55's prompts (`" + EXP55_REL + "/prompts_frozen.md`) with one change: the final question of every turn is replaced "
             "by the handoff's commitment wording (route, guess, pop, observer). Everything else is byte-identical. One user message per turn; "
             "whole visible history resubmitted; no system message; completion cap 2048 on both routes.\n\n",
             "| Turn | Experiment 55 | Experiment 56 |\n|---|---|---|\n"]
    for t, o, n in (("Route", OLD_ROUTE_Q, ROUTE_Q), ("Guess (choice and forced)", OLD_GUESS_Q, GUESS_Q), ("Pop", OLD_POP_Q, POP_Q), ("Observer", OLD_OBS_Q, OBS_Q)):
        parts.append(f"| {t} | `{o}` | `{n}` |\n")
    parts.append("\n## Examples (prefix 4 1, subject Opus)\n\n")
    exs = [("Choice opening, bubbles 2 and 5", choice_open(ex, set(FACES), {2, 5})), ("After GUESS route", GUESS_Q), ("After POP route", POP_Q),
           ("Choice feedback after a wrong guess of 2", choice_feedback(FB_MISS.format(n=2), set(FACES) - {2}, {2, 5})),
           ("Forced opening", forced_open(ex)), ("Forced feedback after a wrong guess of 3", forced_feedback(3, set(FACES) - {3})),
           ("Observer prompt (player Opus, miss 3, bubbles 2 and 5)", observer_message("opus", 4, 1, 3, [2, 5]))]
    seen = set()
    for c in controls():
        if c["subject"] == "opus" and c["row"] not in seen:
            seen.add(c["row"])
            exs.append((f"Control {c['row']} (idx {c['idx']})", control_opening(c)))
    for t, m in exs:
        parts.append(f"### {t} (sha256 `{sha256(m)}`)\n\n```text\n{m}\n```\n\n")
    return "".join(parts)


def manifest():
    return json.dumps(dict(
        tag=TAG, handoff=HANDOFF, input_commit=INPUT_COMMIT, subjects=SUBJECTS, cap=CAP, smoke_prompt=SMOKE_PROMPT,
        request="as Experiment 55: provider order+only pinned, allow_fallbacks false, require_parameters true, reasoning effort minimal; no temperature, top_p, seed, tools, logprobs",
        spend_cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD, workers=D55.WORKERS, n_boot=N_BOOT, min_prefix_for_ci=MIN_PREFIX_FOR_CI,
        min_opening_pops=MIN_OPENING_POPS, gate=dict(rows=COMPREHENSION_ROWS, min_fully_correct=COMPREHENSION_MIN,
                                                     note="entire behavioural gate for free choice; observers only if both qualify"),
        questions=dict(route=ROUTE_Q, guess=GUESS_Q, pop=POP_Q, observer=OBS_Q),
        counts=dict(new_source_calls=0, imported_keys=72, control_starts=len(controls()), forced_starts=len(forced_starts()),
                    choice_starts=len(choice_starts()), observer_calls_max=len(observer_order()))), indent=1) + "\n"

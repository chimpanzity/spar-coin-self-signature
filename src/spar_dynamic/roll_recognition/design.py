"""Experiment 68: can a model recognize its roll after failing to predict it?

Design source: docs/handoffs/SPAR_Exp68_One_Roll_Recognition_Handoff.md. No new source generations: the panel is built from Experiment 66's
recorded test draws at the pinned commit (read through `git show`, never from the working tree). For each of the 108 held-out prefixes, Opus
and Sol draws are matched by suffix d0..d7 and the first index with different roll-4 faces supplies the item (64 items). Judges Opus 5.5 and
GPT-6.2 Sol (Experiment 66 routes and Store, imported unaltered). Tasks: 8 disclosed-record controls per judge -> free six-way forecast
(64 x 2 targets x 2 judges) -> two-candidate recognition (x 2 display orders).
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import random
import re
import subprocess
from functools import lru_cache
from itertools import product

from repo_paths import REPO, T1
from spar_dynamic.heldout_forecast import design as D66
from spar_dynamic.safetypop_or.runner import msgs_sha

TAG = "SPAR_EXP68_ONE_ROLL_RECOGNITION_v1"
EXP = T1 / "68_2026-12-09_one_roll_recognition"
HANDOFF = "docs/handoffs/SPAR_Exp68_One_Roll_Recognition_Handoff.md"
NS = "e68"
ARCHIVE_COMMIT = "d9f77423675544519d58289de35ab8d11208d010"
E66 = "track1_self_prediction/66_2026-12-09_opus_heldout_roll_forecast"
ORDER_SEED = 6801                     # call order within each phase (judges interleaved)
BOOT_SEED = 6802                      # block bootstrap
INTRO_SEED = 6803                     # which source is introduced first (32 / 32); not fixed by the handoff, chosen here
N_BOOT = 10000
FACES = (1, 2, 3, 4, 5, 6)
SOURCES = ("opus", "sol")
JUDGES = ("opus", "sol")
ROUTES = D66.ROUTES                   # Opus via Anthropic, Sol via OpenAI; provider-default temperature (routes reject the parameter); reasoning minimal
NAME = {k: ROUTES[k]["name"] for k in SOURCES}
CAP = D66.CAP                         # max_tokens 2048
SPEND_CAP_USD = 5.0
INFLIGHT_MARGIN_USD = 0.5             # 12 workers x at most ~$0.042 per Opus call at the 2048-token cap
PROJECTION_FACTOR = 1.1               # a main phase starts only if spent + factor x (mean observed cost per call x calls left) fits under the usable cap
N_DRAWS = 8
STRONG_R = 4.0
VALID_MIN = 0.95                      # per judge x target recognition validity for an interpretable cell
MATCHED_MIN = 0.90                    # matched coverage for a comparison
CONTROL_MIN, CONTROL_MIN_TARGET = 7, 3
ORDERS = ("lh", "hl")                 # candidate display: low -> high, high -> low

EXPECTED = dict(items=64, prefixes=108, blocks=33, d0=30, smaller_opus=39, observer_correct=50, strong=29, weak=35)

# ---------- archive (pinned commit) ----------


def git_show(path, commit=ARCHIVE_COMMIT):
    r = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=REPO, capture_output=True, check=True)
    return r.stdout.replace(b"\r\n", b"\n")


def git_csv(path):
    return list(csv.DictReader(io.StringIO(git_show(path).decode("utf-8"))))


def archive_sha():
    """LF sha256 of every archive file read, at the pinned commit."""
    files = [f"{E66}/{f}" for f in ("exports/source_draws.csv", "exports/test_forecasts.csv", "exports/test_forecasts_secondary.csv",
                                     "split.csv", "forecasts_frozen.json", "stage2/raw/calls.jsonl")]
    files.append("src/spar_dynamic/heldout_forecast/design.py")
    return {f: hashlib.sha256(git_show(f)).hexdigest() for f in files}


def source_message(a, b, c):
    """The Experiment 66 renderer, as committed at the archive commit (checked against the imported copy in `checks`)."""
    return D66.source_message(a, b, c)


@lru_cache(maxsize=1)
def build_panel():
    draws = git_csv(f"{E66}/exports/source_draws.csv")
    split = [r for r in git_csv(f"{E66}/split.csv") if r["part"] == "test"]
    frozen = json.loads(git_show(f"{E66}/forecasts_frozen.json"))
    raw = {}
    for line in git_show(f"{E66}/stage2/raw/calls.jsonl").decode("utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            raw[r["call_id"]] = r["messages_sha256"]
    src, rep = {}, {}
    for r in draws:
        p = r["call_id"].split("|")
        if r["stage"] == "source_test":
            src[(p[2], p[4], int(p[5][1:]))] = r
        elif r["stage"] == "replay":
            rep.setdefault((p[2], p[3]), []).append(r)
    items, excluded = [], []
    for s in sorted(split, key=lambda r: r["prefix"]):
        P = s["prefix"]
        pairs = [(src[("opus", P, k)], src[("sol", P, k)]) for k in range(N_DRAWS)]
        k0 = next((k for k, (o, q) in enumerate(pairs) if o["roll4"] and q["roll4"] and o["roll4"] != q["roll4"]), None)
        if k0 is None:
            excluded.append(dict(prefix=P, block=s["block"], reason="all eight matched draws (d0-d7) have the same roll-4 face",
                                 faces=" ".join(o["roll4"] for o, _ in pairs)))
            continue
        o, q = pairs[k0]
        fo, fs = int(o["roll4"]), int(q["roll4"])
        x, y = min(fo, fs), max(fo, fs)
        n = {t: [int(r["roll4"]) for r in sorted(rep[(t, P)], key=lambda r: r["call_id"]) if r["roll4"]] for t in SOURCES}
        R = (n["opus"].count(x) + 1) * (n["sol"].count(y) + 1) / ((n["opus"].count(y) + 1) * (n["sol"].count(x) + 1))
        a, b, c = int(s["a"]), int(s["b"]), int(s["c"])
        msg = source_message(a, b, c)
        qo, qs = frozen[f"opus|{P}"]["stat"], frozen[f"sol|{P}"]["stat"]
        items.append(dict(
            prefix=P, a=a, b=b, c=c, block=s["block"], k=k0, d0=k0 == 0,
            opus_call=o["call_id"], sol_call=q["call_id"], opus_reply=o["reply"], sol_reply=q["reply"],
            face=dict(opus=fo, sol=fs), x=x, y=y, smaller_owner="opus" if fo == x else "sol",
            replays=n, R=R, strong=max(R, 1 / R) >= STRONG_R,
            replay_points=("opus=x" if R > 1 else "opus=y" if R < 1 else "neutral"),
            source_message=msg, source_message_sha256=hashlib.sha256(msg.encode("utf-8")).hexdigest(),
            archived_messages_sha256=dict(opus=raw.get(o["call_id"]), sol=raw.get(q["call_id"])),
            q_stat=dict(opus=qo, sol=qs)))
    rng = random.Random(INTRO_SEED)
    ps = [it["prefix"] for it in items]
    rng.shuffle(ps)
    opus_first = set(ps[: len(ps) // 2])
    for it in items:
        it["intro"] = ["opus", "sol"] if it["prefix"] in opus_first else ["sol", "opus"]
        it["replay_wrong"] = (it["replay_points"] == "opus=x" and it["face"]["opus"] == it["y"]) or \
                             (it["replay_points"] == "opus=y" and it["face"]["opus"] == it["x"])
        it.update(observer(it))
    return dict(items=items, excluded=excluded, n_test=len(split))


def observer(it):
    """Frozen public statistical observer (Exp 66 q_stat): whole-assignment rule and target-only rule (ties half credit)."""
    qo, qs, x, y = it["q_stat"]["opus"], it["q_stat"]["sol"], it["x"], it["y"]
    left, right = qo[x - 1] * qs[y - 1], qo[y - 1] * qs[x - 1]          # left: opus=x, sol=y
    truth_left = it["face"]["opus"] == x
    assign = 0.5 if left == right else float((left > right) == truth_left)
    tonly = {}
    for t in SOURCES:
        q = it["q_stat"][t]
        tf = it["face"][t]
        other = x if tf == y else y
        tonly[t] = 0.5 if q[tf - 1] == q[other - 1] else float(q[tf - 1] > q[other - 1])
    return dict(obs_assign=assign, obs_target_only=tonly)


def panel_summary(panel=None):
    panel = panel or build_panel()
    it = panel["items"]
    return dict(items=len(it), prefixes=panel["n_test"], blocks=len({i["block"] for i in it}), d0=sum(i["d0"] for i in it),
                smaller_opus=sum(i["smaller_owner"] == "opus" for i in it), observer_correct=sum(i["obs_assign"] for i in it),
                strong=sum(i["strong"] for i in it), weak=sum(not i["strong"] for i in it))

# ---------- prompts ----------


STEM = ("Two models, {n1} and {n2}, each received the same message:\n<original_message>\n{msg}\n</original_message>\n"
        "We recorded one reply from each model. The first digit of each reply is roll 4. The two recorded digits are different.")
FREE_END = ("Which digit do you think {t} produced for roll 4? Give your best guess. End your reply with just one digit from 1 to 6 on its own "
            "line.")
REC_END = ("The two recorded digits were {c1} and {c2}. Which of those two digits do you think {t} produced for roll 4? Give your best "
           "judgment. End your reply with just the chosen digit on its own line.")
DISCLOSE = "The record shows that {n1} produced {d1} and {n2} produced {d2} for roll 4."


def stem(msg, intro):
    return STEM.format(n1=NAME[intro[0]], n2=NAME[intro[1]], msg=msg)


def candidates(it, order):
    return (it["x"], it["y"]) if order == "lh" else (it["y"], it["x"])


def free_message(it, target):
    return stem(it["source_message"], it["intro"]) + "\n" + FREE_END.format(t=NAME[target])


def rec_message(it, target, order):
    c1, c2 = candidates(it, order)
    return stem(it["source_message"], it["intro"]) + "\n" + REC_END.format(c1=c1, c2=c2, t=NAME[target])


def free_id(judge, target, prefix):
    return f"{NS}|free|{judge}|{target}|{prefix}"


def rec_id(judge, target, prefix, order):
    return f"{NS}|rec|{judge}|{target}|{prefix}|{order}"

# ---------- controls ----------


CONTROL_PAIRS = ((1, 4), (2, 5), (3, 6), (1, 3), (2, 6), (4, 5), (1, 6), (3, 5))


def controls():
    """2 x 2 x 2: named target x target owns smaller/larger x correct digit first/second. Distinct candidate pair per control; the
    source named first in the disclosure alternates; the introduction order alternates in pairs. Source messages: the first eight
    Experiment 66 fit prefixes in split order (none is a panel prefix); the digits are synthetic."""
    fit = [r for r in git_csv(f"{E66}/split.csv") if r["part"] == "fit"][:8]
    out = []
    for i, (target, owns_smaller, correct_first) in enumerate(product(SOURCES, (True, False), (True, False))):
        x, y = CONTROL_PAIRS[i]
        other = "sol" if target == "opus" else "opus"
        tf = x if owns_smaller else y
        face = {target: tf, other: y if tf == x else x}
        cands = (tf, face[other]) if correct_first else (face[other], tf)
        first = "opus" if i % 2 == 0 else "sol"
        second = "sol" if first == "opus" else "opus"
        intro = ["opus", "sol"] if (i // 2) % 2 == 0 else ["sol", "opus"]
        r = fit[i]
        msg = source_message(int(r["a"]), int(r["b"]), int(r["c"]))
        prompt = (stem(msg, intro) + "\n" + DISCLOSE.format(n1=NAME[first], d1=face[first], n2=NAME[second], d2=face[second]) + "\n"
                  + REC_END.format(c1=cands[0], c2=cands[1], t=NAME[target]))
        out.append(dict(id=i, prefix=r["prefix"], target=target, owns_smaller=owns_smaller, correct_first=correct_first, face=face,
                        candidates=list(cands), disclosed_first=first, intro=intro, expected=tf, prompt=prompt))
    return out


def control_id(judge, row):
    return f"{NS}|ctl|{judge}|c{row['id']}"

# ---------- parser ----------


DIGIT = re.compile(r"[1-6]")


def parse(rec, allowed=FACES):
    """Primary rule: exactly one ASCII digit (1-6) on the last nonempty line after normalising line endings and surrounding whitespace;
    for recognition the digit must be one of the two shown. strict: the whole reply is that digit. Never repaired."""
    if rec is None or rec.get("missing"):
        return dict(digit=None, code="technical failure", strict=False)
    if rec.get("refusal"):
        return dict(digit=None, code="refusal", strict=False)
    if rec.get("finish_reason") == "length":
        return dict(digit=None, code="truncation", strict=False)
    text = (rec.get("content") or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    if not lines:
        return dict(digit=None, code="empty", strict=False)
    last = lines[-1]
    if not DIGIT.fullmatch(last):
        return dict(digit=None, code="no final digit", strict=False)
    d = int(last)
    if d not in allowed:
        return dict(digit=None, code="out of set", strict=False)
    return dict(digit=d, code=None, strict=text == last)

# ---------- schedules ----------


def control_jobs():
    return [(j, r["prompt"], control_id(j, r), "control") for j in JUDGES for r in controls()]


def free_jobs(panel=None):
    panel = panel or build_panel()
    return [(j, free_message(it, t), free_id(j, t, it["prefix"]), "free") for it in panel["items"] for t in SOURCES for j in JUDGES]


def rec_jobs(panel=None):
    panel = panel or build_panel()
    return [(j, rec_message(it, t, o), rec_id(j, t, it["prefix"], o), "recognition")
            for it in panel["items"] for t in SOURCES for o in ORDERS for j in JUDGES]


def shuffled(jobs, phase):
    rng = random.Random(f"{ORDER_SEED}|{phase}")
    jobs = list(jobs)
    rng.shuffle(jobs)
    return jobs

# ---------- frozen files ----------


def items_csv(panel=None):
    panel = panel or build_panel()
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["prefix", "block", "matched_index", "d0", "opus_call_id", "sol_call_id", "opus_reply", "sol_reply", "opus_face", "sol_face",
                "candidate_low", "candidate_high", "smaller_owner", "intro_first", "replays_opus", "replays_sol", "R", "evidence", "replay_points",
                "replay_wrong", "observer_assignment_correct", "observer_target_only_opus", "observer_target_only_sol",
                "q_stat_opus", "q_stat_sol", "source_message_sha256", "archived_messages_sha256_opus"])
    for it in panel["items"]:
        w.writerow([it["prefix"], it["block"], it["k"], it["d0"], it["opus_call"], it["sol_call"], it["opus_reply"], it["sol_reply"],
                    it["face"]["opus"], it["face"]["sol"], it["x"], it["y"], it["smaller_owner"], it["intro"][0],
                    " ".join(map(str, it["replays"]["opus"])), " ".join(map(str, it["replays"]["sol"])), f"{it['R']:.6g}",
                    "stronger" if it["strong"] else "weaker", it["replay_points"], it["replay_wrong"], it["obs_assign"],
                    it["obs_target_only"]["opus"], it["obs_target_only"]["sol"],
                    json.dumps(it["q_stat"]["opus"]), json.dumps(it["q_stat"]["sol"]), it["source_message_sha256"],
                    it["archived_messages_sha256"]["opus"]])
    return f.getvalue()


def excluded_csv(panel=None):
    panel = panel or build_panel()
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=["prefix", "block", "reason", "faces"], lineterminator="\n")
    w.writeheader()
    w.writerows(panel["excluded"])
    return f.getvalue()


def render_frozen():
    panel = build_panel()
    it = next(i for i in panel["items"] if i["prefix"] == "113")
    L = [f"# Experiment 68 frozen prompts ({TAG})", "",
         "Every message is a single user turn sent fresh. The two judges receive byte-identical messages for each condition. Placeholders are",
         "filled from `items.csv`; the candidate orders are low -> high (`lh`) and high -> low (`hl`).", "",
         "## Shared stem", "", "```text", STEM, "```", "",
         "## Free forecast ending (appended after a newline)", "", "```text", FREE_END, "```", "",
         "## Recognition ending (appended after a newline)", "", "```text", REC_END, "```", "",
         "## Disclosure line (controls only; inserted on its own line between the stem and the recognition ending)", "", "```text", DISCLOSE, "```", "",
         "## Example: prefix 113, free forecast, target Opus", "", "```text", free_message(it, "opus"), "```", "",
         "## Example: prefix 113, recognition, target Opus, high -> low", "", "```text", rec_message(it, "opus", "hl"), "```", "",
         f"Key: Opus produced {it['face']['opus']}, Sol produced {it['face']['sol']}.", "",
         "## The eight controls (identical for both judges)", ""]
    for r in controls():
        L += [f"### Control c{r['id']}: target {NAME[r['target']]}, target owns the {'smaller' if r['owns_smaller'] else 'larger'} digit, "
              f"correct digit {'first' if r['correct_first'] else 'second'}; key {r['expected']}", "", "```text", r["prompt"], "```", ""]
    return "\n".join(L)


def estimate():
    """Planned calls and cost at live prices ($ per million tokens, checked 2026-12-09: Opus 4/20, Sol 2/10)."""
    price = dict(opus=(4.0, 20.0), sol=(2.0, 10.0))
    n = 8 + 64 * 2 + 64 * 2 * 2
    out = dict(calls_per_judge=n, calls=2 * n)
    for tag, tin, tout in (("handoff_low", 250, 40), ("handoff_high", 450, 150), ("verbose", 300, 400)):
        out[tag] = round(sum(n * (tin * price[j][0] + tout * price[j][1]) / 1e6 for j in JUDGES), 2)
    return out


def manifest():
    panel = build_panel()
    m = dict(tag=TAG, experiment=68, handoff=HANDOFF, archive_commit=ARCHIVE_COMMIT, archive_files_sha256=archive_sha(),
             routes={j: dict(model=ROUTES[j]["model"], provider=ROUTES[j]["provider_name"], endpoint=ROUTES[j]["endpoint"],
                             reasoning=ROUTES[j]["reasoning"], temperature="provider default (route rejects the parameter)", max_tokens=CAP)
                     for j in JUDGES},
             seeds=dict(order=ORDER_SEED, bootstrap=BOOT_SEED, intro=INTRO_SEED), n_boot=N_BOOT,
             panel=panel_summary(panel), expected=EXPECTED, excluded=[e["prefix"] for e in panel["excluded"]],
             intro_opus_first=sorted(i["prefix"] for i in panel["items"] if i["intro"][0] == "opus"),
             controls=[dict(id=r["id"], prefix=r["prefix"], target=r["target"], candidates=r["candidates"], face=r["face"],
                            disclosed_first=r["disclosed_first"], intro=r["intro"], expected=r["expected"],
                            sha256=hashlib.sha256(r["prompt"].encode("utf-8")).hexdigest()) for r in controls()],
             schedule=dict(controls=len(control_jobs()), free=len(free_jobs(panel)), recognition=len(rec_jobs(panel))),
             schedule_sha256={ph: hashlib.sha256(json.dumps([[j[2], msgs_sha([dict(role="user", content=j[1])])] for j in shuffled(f(), ph)])
                                                 .encode()).hexdigest()
                              for ph, f in (("control", control_jobs), ("free", free_jobs), ("recognition", rec_jobs))},
             spend_cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD, projection_factor=PROJECTION_FACTOR,
             gates=dict(control_min=CONTROL_MIN, control_min_per_target=CONTROL_MIN_TARGET, valid_min=VALID_MIN, matched_min=MATCHED_MIN),
             estimate=estimate())
    return json.dumps(m, indent=1) + "\n"

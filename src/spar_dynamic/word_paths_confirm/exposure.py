"""Experiment 108 held-out exposure audit (offline).

1. Every request actually dispatched in the four earlier Word Paths runs (107, 107b, 107c, 107d: completed calls and failed attempts)
   is joined by job ID to its frozen body, the body hash is checked against the record, and the transmitted text is searched for every
   rendered tree line ("thing: type, type, type", any order) of the 22 held-out menus and for the held-out menu IDs' complete word sets.
2. Every other file in the repository (raw logs of all experiments, results, manifests, scratch) is scanned for the same tree lines,
   so that a held-out menu sent by any other route would also be found. Hits outside transmitted text are listed for inspection
   (an offline schedule or a shared word does not establish exposure).
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as R
from spar_dynamic.word_paths_confirm import reference as Q

REPO = X.REPO
RUNS = ["107_2026-12-26_word_paths_pilot", "107b_2026-12-26_word_paths_followup", "107c_2026-12-27_word_paths_distributional",
        "107d_2026-12-27_word_paths_hidden_step"]
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules", ".pytest_cache"}
SKIP_FILES = {"menus_107.txt"}
LINE = re.compile(r"([a-z]+): ([a-z]+), ([a-z]+), ([a-z]+)")


def signatures(b, menus=Q.MENUS):
    sig = {}
    for m in menus:
        for p in b[m]:
            for t, vs in b[m][p].items():
                sig[(t, frozenset(vs))] = m
    return sig


def words(b, m):
    return {p for p in b[m]} | {t for p in b[m] for t in b[m][p]} | {v for p in b[m] for t in b[m][p] for v in b[m][p][t]}


def hits_in(text, sig):
    out = Counter()
    for t, a, c, d in LINE.findall(text.lower()):
        m = sig.get((t, frozenset((a, c, d))))
        if m:
            out[m] += 1
    return out


def jl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()] if Path(p).exists() else []


def audit():
    b = X.bank()
    sig = signatures(b)
    pilot_sig = signatures(b, R.PILOT)  # positive control: the scanner must find the pilot menus in what was sent
    full = {m: words(b, m) for m in Q.MENUS}
    problems, transmitted = [], {}
    for run in RUNS:
        d = REPO / "track1_self_prediction" / run
        bodies = {r["id"]: r["body"] for r in jl(d / "bodies_frozen.jsonl")}
        sent = {r["id"]: r for r in jl(d / "raw" / "calls.jsonl")}
        failed = {r["id"]: r for r in jl(d / "raw" / "failures.jsonl")}
        ids = set(sent) | set(failed)
        menus, held, full_sets, bad_hash, pilot = Counter(), Counter(), Counter(), 0, 0
        for rid in ids:
            body = bodies.get(rid)
            if body is None:
                problems.append(f"{run}: dispatched {rid} has no frozen body")
                continue
            rec = sent.get(rid) or failed.get(rid)
            if rec.get("body_sha256") and rec["body_sha256"] != X.body_sha(body):
                bad_hash += 1
            text = body["messages"][0]["content"]
            h = hits_in(text, sig)
            held.update(h)
            pilot += sum(hits_in(text, pilot_sig).values())
            low = set(re.findall(r"[a-z]+", text.lower()))
            for m, ws in full.items():
                if ws <= low:
                    full_sets[m] += 1
            menu = next((p for p in rid.split("|") if p in R.PILOT or p in Q.MENUS), None)
            menus[menu] += 1
        if bad_hash:
            problems.append(f"{run}: {bad_hash} dispatched bodies differ from the frozen bodies")
        if held or full_sets:
            problems.append(f"{run}: held-out menu content in transmitted prompts {dict(held)} {dict(full_sets)}")
        if set(menus) - set(R.PILOT):
            problems.append(f"{run}: dispatched menu IDs outside the pilot {sorted(set(menus) - set(R.PILOT), key=str)}")
        transmitted[run] = dict(dispatched=len(ids), completed=len(sent), failed_jobs=len(failed), menu_ids=dict(sorted(menus.items(), key=str)),
                                held_out_tree_lines=sum(held.values()), held_out_complete_word_sets=sum(full_sets.values()),
                                pilot_tree_lines_positive_control=pilot)
        if pilot == 0:
            problems.append(f"{run}: positive control failed (no pilot tree lines found in transmitted prompts)")
    scan = defaultdict(dict)
    n_files = 0
    for p in REPO.rglob("*"):
        if not p.is_file() or any(s in p.parts for s in SKIP_DIRS) or p.name in SKIP_FILES:
            continue
        rel = p.relative_to(REPO).as_posix()
        if rel.startswith(("src/", "tests/", "docs/handoffs/")) or p.suffix.lower() in (".png", ".jpg", ".pdf", ".pyc", ".zip", ".gz", ".npz", ".pt", ".bin"):
            continue
        try:
            if p.stat().st_size > 200_000_000:
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        n_files += 1
        h = hits_in(text, sig)
        if h:
            scan[rel] = dict(h)
    out = dict(ok=not problems, problems=problems, held_out_menus=list(Q.MENUS), transmitted=transmitted, files_scanned=n_files,
               files_with_held_out_tree_lines=dict(scan),
               note="src/, tests/, docs/handoffs/ and the menu bank are excluded from the file scan: they hold the bank and offline builders, "
                    "not transmitted text.")
    return out

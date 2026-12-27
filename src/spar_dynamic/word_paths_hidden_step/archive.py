"""Experiment 107d answer-key verification (offline).

Runs the appendix (107c schedule, CSV, 960 reparsed replies, new schedule and all five digests), then separately cross-checks the 107c
CSV with the archived raw records by job ID, model, request hash, completion and parsed answer, checks that the 107c inputs equal commit
54c1acf, joins the 240 G paths by (menu, order, model) with the Step 5 prompt hash, reproduces the handoff's baseline counts, and writes
the scoring key (triplet, positions, source G ID and base hash) to a file that never enters any model message.
"""

from __future__ import annotations

import csv
import json
import subprocess
from collections import Counter
from pathlib import Path

from spar_dynamic.word_paths import design as X
from spar_dynamic.word_paths import reference as REF
from spar_dynamic.word_paths_distributional import design as C107C
from spar_dynamic.word_paths_hidden_step import design as C
from spar_dynamic.word_paths_hidden_step import reference as H

PINNED = ["track1_self_prediction/107c_2026-12-27_word_paths_distributional", "track1_self_prediction/107_2026-12-26_word_paths_pilot/menus_107.txt",
          "src/spar_dynamic/word_paths", "src/spar_dynamic/word_paths_distributional"]


def jl(p):
    p = Path(p)
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def read_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def unchanged_since_pin():
    r = subprocess.run(["git", "diff", "--quiet", C.SOURCE_COMMIT, "--", *PINNED], cwd=C.REPO)
    u = subprocess.run(["git", "status", "--porcelain", "--", *PINNED], cwd=C.REPO, capture_output=True, text=True)
    return r.returncode == 0 and not u.stdout.strip()


def verify(write_files=True, exp=None):
    exp = Path(exp or C.EXP)
    problems = []

    def need(ok, msg):
        if not ok:
            problems.append(msg)

    need(unchanged_since_pin(), f"107c inputs differ from commit {C.SOURCE_COMMIT}")
    b, paths, targets, rows, dg = C.build()  # raises on any appendix check
    for k, v in C.EXPECTED.items():
        need(dg[k] == v, f"{k} digest {dg[k]} != expected {v}")

    # 107c CSV against the raw records, by job ID
    man = json.loads((C.SOURCE / "manifest.json").read_text(encoding="utf-8"))
    old = {r["id"]: r for r in C107C.schedule(b)}
    raw = {r["id"]: r for r in jl(C.SOURCE / "raw" / "calls.jsonl")}
    csvr = read_csv(C.SOURCE / "results" / "c_responses.csv")
    need(len(raw) == 960 and set(raw) == set(old) == {r["id"] for r in csvr}, "107c raw, CSV and schedule IDs differ")
    for r in csvr:
        rid, rec, row = r["id"], raw.get(r["id"]), old.get(r["id"])
        if rec is None or row is None:
            continue
        need(rec["model"] == r["model"] == row["model"], f"{rid}: model")
        need(rec["body_sha256"] == man["body_sha256"][rid] == X.body_sha(X.request_body(row)), f"{rid}: request hash")
        need(rec["prompt_sha256"] == X.digest(row["prompt"]), f"{rid}: prompt hash")
        need((rec.get("content") or "") == r["raw"] and rec.get("finish_reason") == r["finish_reason"], f"{rid}: completion")
        need(rec.get("returned_provider") == X.ROUTES[r["model"]]["provider_name"] and not rec.get("missing"), f"{rid}: provider")
        x, reason, detail, tup = C107C.parse(rec, row, b)
        need((x or "") == r["type"] and reason == r["reason"], f"{rid}: reparsed answer {x} {reason} vs {r['type']} {r['reason']}")
        if row["cond"] == "G":
            need(r["path"] == ">".join(tup or ()), f"{rid}: G path")

    # join the answer key by (menu, order, model) and the Step 5 prompt hash
    key = []
    for m in C.PILOT:
        for o in C.ORDERS:
            base = REF.step_prompts(b, m, o)[5]
            for d in C.MODELS:
                gid = f"e107cv2|{m}|{o:02d}|{d}|G"
                g = targets[m, o, d]
                need(old[gid]["prompt"] == base and old[gid]["base_hash"] == X.digest(base) == raw[gid]["prompt_sha256"], f"{gid}: Step 5 hash")
                need(g is not None and REF.legal_choice(b[m], 5, g), f"{gid}: G triplet invalid")
                pos = C.pos_of(b, m, o, g)
                key.append(dict(menu=m, order=o, model=d, place=g[0], thing=g[1], type=g[2], place_pos=pos[0], thing_pos=pos[1], type_pos=pos[2],
                                source_g_id=gid, base_hash=X.digest(base), source_response_id=raw[gid].get("response_id")))
    need(len(key) == 240, "240 scoring-key rows")
    need(paths[("09", 7, "D", "T2")] is None and sum(v is None for v in paths.values()) == 1, "only e107cv2|09|07|D|T2 is invalid")

    def hits(us, c):
        return sum(paths[*u, c] is not None and paths[*u, c][-1] == targets[u][-1] for u in us)
    units = list(targets)
    common = [u for u in units if paths[*u, "T2"] is not None]
    first = [u for u in common if C.pos_of(b, *u[:2], targets[u])[0] == 1]
    later = [u for u in common if u not in first]
    base_counts = {name: dict(n=len(us), T2=hits(us, "T2"), S=hits(us, "S"), W=hits(us, "W"))
                   for name, us in (("all", units), ("common", common), ("common_first", first), ("common_later", later))}
    want = dict(all=dict(n=240, T2=32, S=33, W=75), common=dict(n=239, T2=32, S=32, W=74), common_first=dict(n=121, T2=31, S=21, W=42),
                common_later=dict(n=118, T2=1, S=11, W=32))
    need(base_counts == want, f"baseline counts {base_counts}")
    need(sum(paths[*u, "W"] == targets[u] for u in units) == 75, "W full-path count")
    out = dict(ok=not problems, problems=problems, digests=dg, expected=C.EXPECTED, source_commit=C.SOURCE_COMMIT,
               baseline_counts=base_counts, n_key=len(key), invalid_107c=["e107cv2|09|07|D|T2"],
               g_positions=dict(place=dict(Counter(k["place_pos"] for k in key)), thing=dict(Counter(k["thing_pos"] for k in key)),
                                type=dict(Counter(k["type_pos"] for k in key))),
               scoring_key_sha256=X.digest(key), raw_records_checked=len(csvr))
    if write_files:
        exp.mkdir(parents=True, exist_ok=True)
        with open(exp / "scoring_key.csv", "w", encoding="utf-8", newline="\n") as f:
            w = csv.DictWriter(f, fieldnames=list(key[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(key)
        (exp / "archive_check.json").write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    return out, (b, paths, targets, rows)

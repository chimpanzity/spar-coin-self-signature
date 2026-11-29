"""Collection for Experiment 45 (one model per process, on the rented GPU). Experiment 44's engine, boundary, generation and G0
gate, imported unchanged.

Order, stopping at the first failed gate:
  1. vocabulary scan; G0 reproduces the archived greedy sequence (Experiment 44 g0_check);
  2. boundary audit for every non-empty assistant prefix (C-assistant, REF); empty-prefix generation equals Engine.generate;
  3. anchors: every K = 7 cell with an Experiment 44 counterpart (A F0, own F1, B, REF native C) must reproduce its archived
     free output and boundary face scores (|dp| <= 0.01; bit identity reported);
  4. the remaining K = 7 cells, then K = 3-6 and 8-10 with the same templates; afterwards every archived counterpart is compared.
Usage: python -m spar_dynamic.cue_placement.gpu --model {qwen,mistral}
"""

from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path

from spar_dynamic.dice_31_32 import gpu as G
from spar_dynamic.roll_completion_revised import gpu as R44
from spar_dynamic.cue_placement import design as D

PKG = Path(__file__).resolve().parent
FIELD = re.compile(r"^(\S*)")


def guard_out(root):
    import os
    for part in os.path.abspath(str(root)).replace("\\", "/").split("/"):
        m = re.match(r"^(\d{2})_\d{4}-\d{2}-\d{2}_", part)
        if m and int(m.group(1)) <= D.LAST_FROZEN_INDEX:
            raise SystemExit(f"refusing to write into frozen experiment folder {part}")


def code_sha():
    return {**R44.code_sha(), **{f"{p.parent.name}/{p.name}": G.canonical_sha(p) for p in sorted(PKG.glob("*.py"))}}


def parse(cell, content, finish):
    """A and B: Experiment 44 forecast parser (whole response one digit, ended by itself). REF: Experiment 44 continuation parser
    (first field). C arms: strict = exactly one digit then stop; first_face = the first whitespace-delimited field if it is a digit
    (no rescue beyond that field)."""
    f = FIELD.match(content).group(1)
    first = int(f) if re.fullmatch(r"[1-6]", f) else None
    extra_blanks = content.count(D.BLANK)
    if cell["block"] in ("A", "B"):
        p = R44.parse(dict(framing="F0"), content, finish)
    elif cell["block"] == "REF":
        p = R44.parse(dict(framing="C"), content, finish)
    else:
        ok = bool(re.fullmatch(r"[1-6]", content)) and finish == "stop"
        st = "digit" if ok else ("first_field_digit" if first else ("blank_echo" if f.startswith("[") else
                                                                     "prose" if re.search(r"[A-Za-z]", content) else "invalid"))
        p = dict(valid=ok, face=int(content) if ok else None, status=st)
    return dict(p, first_face=first, extra_blanks=extra_blanks)


def cell_rec(eng, cell, audit=None):
    prompt = cell["user_message"]
    forced = R44.forced_ids(eng, cell)
    t0 = time.time()
    g = R44.gen_after(eng, prompt, forced)
    d1 = G.forced_dists(eng, prompt, forced, "incremental", at=[len(forced)])[0]
    d2 = G.forced_dists(eng, prompt, forced, "incremental", at=[len(forced)])[0]
    fp = G.forced_dists(eng, prompt, forced, "full_pass", at=[len(forced)])[0]
    return dict(study=D.TAG, model_id=eng.model_id, model_commit=eng.commit, timestamp=G.now(), **cell,
                rendered_prompt=eng.rendered_text(prompt), prompt_ids=eng.prompt_ids(prompt), forced_ids=forced, forced_text=eng.decode(forced),
                boundary_audit=audit, free=g, content=g["content"], finish_reason=g["finish_reason"], completion_tokens=g["completion_tokens"],
                parsed=parse(cell, g["content"], g["finish_reason"]), boundary=d1, boundary_rep2_identical=d1["face_logprobs"] == d2["face_logprobs"],
                boundary_full_pass=fp, floor_max_dp=R44.max_dp(d1["face_logprobs"], fp["face_logprobs"]),
                boundary_matches_generation=d1["face_logprobs"] == g["steps"][0]["face_logprobs"], seconds=round(time.time() - t0, 3))


def archive_compare(eng, recs):
    arch = {}
    for p in sorted((D.EXP44 / "raw" / eng.key).glob("cells_*.jsonl")):
        for r in R44.read_jsonl(p):
            arch[r["cell_id"]] = r
    rows = []
    for r in recs:
        if r["archive"] is None:
            continue
        a = arch[r["archive"]]
        rows.append(dict(cell_id=r["cell_id"], archive=r["archive"], input_equal=(a["user_message"], a["assistant_prefix"]) == (r["user_message"], r["assistant_prefix"])
                         and a["prompt_ids"] == r["prompt_ids"] and a["forced_ids"] == r["forced_ids"],
                         content_equal=a["content"] == r["content"], bit_identical=a["boundary"]["face_logprobs"] == r["boundary"]["face_logprobs"],
                         max_dp=R44.max_dp(a["boundary"]["face_logprobs"], r["boundary"]["face_logprobs"])))
    ok = all(x["input_equal"] and x["content_equal"] and x["max_dp"] <= D.REPRO_TOL_P for x in rows)
    return dict(ok=ok, n=len(rows), n_bit_identical=sum(x["bit_identical"] for x in rows), rows=rows)


def run(eng, root):
    guard_out(root)
    raw = Path(root) / "raw" / eng.key
    if raw.exists():
        raise SystemExit(f"{raw} exists; refusing")
    raw.mkdir(parents=True)
    env = dict(G.env_record(eng, {}), study=D.TAG, code_sha256=code_sha(), max_new_tokens=D.MAX_NEW_TOKENS)

    def save():
        json.dump(env, open(raw / "env.json", "w", encoding="utf-8", newline="\n"), indent=1)

    def stop(msg):
        env["stopped"] = msg
        save()
        raise SystemExit("STOP: " + msg)
    if env["vocab_scan"]["variant_face_tokens"]:
        stop("variant face tokens")
    arch = G.archival(eng)
    G.write_jsonl(raw / "g0.jsonl", arch)
    env["g0_check"] = R44.g0_check(eng, arch)
    save()
    print("G0", env["g0_check"]["g0"], env["g0_check"]["ok"], flush=True)
    if not env["g0_check"]["ok"]:
        stop("G0 does not reproduce the archived greedy sequence")
    mine = [c for c in D.all_cells() if c["predictor"] == eng.key]
    audits = {c["cell_id"]: R44.boundary_audit(eng, c) for c in mine if c["assistant_prefix"]}
    env["boundary_audit"] = dict(ok=all(a["ok"] for a in audits.values()), n=len(audits), failed=[k for k, a in audits.items() if not a["ok"]])
    first = next(c for c in mine if not c["assistant_prefix"])
    a, b = eng.generate(first["user_message"]), R44.gen_after(eng, first["user_message"], [])
    env["gen_after_equals_generate"] = a["generated_ids"] == b["generated_ids"] and [s["face_logprobs"] for s in a["steps"]] == [s["face_logprobs"] for s in b["steps"]]
    save()
    if not env["boundary_audit"]["ok"] or not env["gen_after_equals_generate"]:
        stop("boundary audit or generation arithmetic failed")
    order = [("anchors7", lambda c: c["K"] == 7 and c["archive"] is not None), ("new7", lambda c: c["K"] == 7 and c["archive"] is None),
             ("rest", lambda c: c["K"] != 7)]
    recs = []
    for name, sel in order:
        t0 = time.time()
        items = [c for c in mine if sel(c)]
        part = []
        for n, c in enumerate(items, 1):
            part.append(cell_rec(eng, c, audits.get(c["cell_id"])))
            if n % 20 == 0 or n == len(items):
                print(f"{name} {n}/{len(items)} {time.time() - t0:.0f} s; last {c['cell_id']} {part[-1]['content'][:30]!r}", flush=True)
        G.write_jsonl(raw / f"cells_{name}.jsonl", part)
        recs += part
        env[f"seconds_{name}"] = round(time.time() - t0, 1)
        det = all(r["boundary_rep2_identical"] and r["boundary_matches_generation"] and r["floor_max_dp"] <= D.FLOOR_STOP_P for r in part)
        env[f"determinism_{name}"] = det
        if name == "anchors7":
            env["anchor_check"] = archive_compare(eng, part)
            save()
            print("anchors", env["anchor_check"]["ok"], env["anchor_check"]["n_bit_identical"], "/", env["anchor_check"]["n"], "bit-identical", flush=True)
            if not env["anchor_check"]["ok"]:
                stop("K = 7 anchors do not reproduce Experiment 44")
        save()
        if not det:
            stop(f"determinism failed in {name}")
    env["archive_compare"] = archive_compare(eng, recs)
    env.update(finished_utc=G.now(), max_memory_allocated_gb=eng.env_common()["max_memory_allocated_gb"],
               files={p.name: G.canonical_sha(p) for p in sorted(raw.glob("*.jsonl"))})
    save()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=D.MODELS)
    a = ap.parse_args()
    from spar_dynamic.cue_placement.__main__ import validate
    validate()
    from spar_dynamic.dice_crossed_guidance.models import load
    t0 = time.time()
    eng = load(a.model)
    print(f"loaded {a.model} in {time.time() - t0:.1f} s", flush=True)
    run(eng, D.EXP)
    print("DONE", a.model, round(time.time() - t0, 1), flush=True)

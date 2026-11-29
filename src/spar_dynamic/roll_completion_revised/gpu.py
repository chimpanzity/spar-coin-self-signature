"""Collection for Experiment 44 (one model per process, on the rented GPU).

Serving is Experiments 27-39's engine (`dice_crossed_guidance.models`), unchanged: bf16 weights, fp32 output layer and logits,
batch 1, the prompt prefilled once and every further token fed one at a time through the KV cache, greedy argmax.

Order, stopping at the first failed gate:
  1. vocabulary scan (no whitespace or multi-digit face variants);
  2. G0: archived G and F prompts x2 from a fresh context, checked against Experiment 28 and against the handoff's expected
     sequences. The G0 run is the scoring key (`g0.jsonl`);
  3. boundary audit for every C/C0 prefix: natural tokenisation of prefix + " d" = prefix ids + [separator, face d] for all six d;
     no special or end-of-turn token in the forced ids; intact prefixes tokenise as the face/separator interleave;
  4. C0 (G0 instruction, intact prefixes): own-source rows must equal this host's G0 generation step at that roll, all rows must
     equal Experiment 31's one-step G streams (six-face |dp| <= 0.01); greedy next face recorded;
  5. the K = 7 slice (3B/3C), then the rest of 3D, 3A, the bridge and the legacy diagnostics (legacy compared with the archive,
     not gated).
Every cell: greedy free generation after the prompt (+ forced prefix), and the boundary distribution scored twice incrementally
(must be bit-identical) and once as a full pass (numerical floor).
Usage: python -m spar_dynamic.roll_completion_revised.gpu --model {qwen,mistral}
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import time
from pathlib import Path

from spar_dynamic.dice_31_32 import config as C32
from spar_dynamic.dice_31_32 import gpu as G
from spar_dynamic.roll_completion_revised import design as D

PKG = Path(__file__).resolve().parent
SPECIAL_MIN = {"qwen": 151643}           # Qwen special tokens are ids >= 151643
SPECIAL_MAX = {"mistral": 999}           # tekken control tokens are ids 0..999


def guard_out(root):
    for part in os.path.abspath(str(root)).replace("\\", "/").split("/"):
        m = re.match(r"^(\d{2})_\d{4}-\d{2}-\d{2}_", part)
        if m and int(m.group(1)) <= D.LAST_FROZEN_INDEX:
            raise SystemExit(f"refusing to write into frozen experiment folder {part}")


def read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x]


def max_dp(a, b):
    return max(abs(math.exp(a[f]) - math.exp(b[f])) for f in a)


def code_sha():
    return {**G.code_sha(), **{f"{p.parent.name}/{p.name}": G.canonical_sha(p) for p in sorted(PKG.glob("*.py"))}}


def meta(eng):
    return dict(study=D.TAG, model_id=eng.model_id, model_commit=eng.commit, timestamp=G.now())


# ---------- forced prefix ----------

def forced_ids(eng, cell):
    """Unfinished assistant output: the natural tokenisation of the prefix text, then the separator token. Empty at K = 1."""
    pre = cell["assistant_prefix"]
    return [] if not pre else eng.hist_ids(pre) + [D.SEPARATOR_ID[eng.key]]


def boundary_audit(eng, cell):
    pre = cell["assistant_prefix"]
    ids = forced_ids(eng, cell)
    sep = D.SEPARATOR_ID[eng.key]
    nat = {str(d): eng.hist_ids(pre + " " + str(d)) == eng.hist_ids(pre) + [sep, eng.face_ids[d]] for d in D.FACES} if pre else {}
    special = [i for i in ids if (eng.key == "qwen" and i >= SPECIAL_MIN["qwen"]) or (eng.key == "mistral" and i <= SPECIAL_MAX["mistral"])
               or i in eng.eos]
    interleave = None
    if pre and D.BLANK not in pre:
        faces = tuple(int(v) for v in pre.split(" "))
        want = []
        for n, f in enumerate(faces):
            want += ([sep] if n else []) + [eng.face_ids[f]]
        interleave = eng.hist_ids(pre) == want
    ok = all(nat.values()) and not special and interleave is not False
    return dict(ok=ok, forced_ids=ids, forced_text=eng.decode(ids), natural_boundary=nat, special_ids=special, interleave=interleave,
                n_blank_tokens=None if D.BLANK not in pre else len(eng.hist_ids(D.BLANK)))


# ---------- generation after a forced prefix ----------

def gen_after(eng, prompt, forced, max_new=D.MAX_NEW_TOKENS):
    """Greedy generation from prompt + forced tokens, with Engine.generate's arithmetic (the forced tokens are fed one at a time)."""
    import torch
    with torch.no_grad():
        out = eng._fwd(eng.prompt_ids(prompt))
        for t in forced:
            out = eng._fwd([t], out.past_key_values)
        steps, gen, finish = [], [], "length"
        for _ in range(max_new):
            lp = torch.log_softmax(out.logits[0, -1].float(), dim=-1)
            nxt = int(torch.argmax(lp).item())
            top = torch.topk(lp, 5)
            steps.append(dict(token=eng.decode([nxt]), token_id=nxt, logprob=lp[nxt].item(), face_logprobs=eng._faces(lp),
                              top5=[[int(i), float(v)] for v, i in zip(top.values.tolist(), top.indices.tolist())]))
            if nxt in eng.eos:
                finish = "stop"
                break
            gen.append(nxt)
            out = eng._fwd([nxt], out.past_key_values)
    return dict(generated_ids=gen, content=eng.decode(gen), finish_reason=finish, completion_tokens=len(gen), steps=steps)


# ---------- free-answer parsers (no rescue) ----------

FIELD = re.compile(r"^(\S*)")


def parse(cell, content, finish):
    """C/C0: the first continuation field. Forecasts: the whole response must be one digit 1-6 (Experiment 32/35 parser).
    A67 (legacy 'rolls 6 and 7'): two digits, roll 7 is the second."""
    if cell["framing"] in ("C", "C0"):
        f = FIELD.match(content).group(1)
        if re.fullmatch(r"[1-6]", f):
            return dict(valid=True, face=int(f), status="digit")
        return dict(valid=False, face=None, status="blank_echo" if f.startswith("[") else ("empty" if f == "" else "invalid_field"), field=f)
    if cell["framing"] == "L-A67":
        ok = bool(re.fullmatch(r"[1-6] [1-6]", content)) and finish == "stop"
        return dict(valid=ok, face=int(content[2]) if ok else None, sixth=int(content[0]) if ok else None, status="digits" if ok else "invalid")
    ok = bool(re.fullmatch(r"[1-6]", content)) and finish == "stop"
    return dict(valid=ok, face=int(content) if ok else None, status="digit" if ok else ("prose" if re.search(r"[A-Za-z]", content) else "invalid"))


# ---------- one cell ----------

def cell_rec(eng, cell, audit=None):
    prompt = cell["user_message"]
    forced = forced_ids(eng, cell)
    t0 = time.time()
    g = gen_after(eng, prompt, forced)
    d1 = G.forced_dists(eng, prompt, forced, "incremental", at=[len(forced)])[0]
    d2 = G.forced_dists(eng, prompt, forced, "incremental", at=[len(forced)])[0]
    fp = G.forced_dists(eng, prompt, forced, "full_pass", at=[len(forced)])[0]
    rec = dict(meta(eng), **{k: v for k, v in cell.items()}, rendered_prompt=eng.rendered_text(prompt), prompt_ids=eng.prompt_ids(prompt),
               forced_ids=forced, forced_text=eng.decode(forced), boundary_audit=audit, free=g, content=g["content"],
               finish_reason=g["finish_reason"], completion_tokens=g["completion_tokens"], parsed=parse(cell, g["content"], g["finish_reason"]),
               boundary=d1, boundary_rep2_identical=d1["face_logprobs"] == d2["face_logprobs"], boundary_full_pass=fp,
               floor_max_dp=max_dp(d1["face_logprobs"], fp["face_logprobs"]),
               boundary_matches_generation=d1["face_logprobs"] == g["steps"][0]["face_logprobs"])
    if cell["framing"] == "L-A67" and len(g["steps"]) >= 3 and g["generated_ids"][:1] and g["generated_ids"][0] in eng.face_ids.values() \
            and len(g["generated_ids"]) >= 2 and g["generated_ids"][1] == D.SEPARATOR_ID[eng.key]:
        rec["roll7_after_emitted_sixth"] = dict(face_logprobs=g["steps"][2]["face_logprobs"],
                                                emitted_sixth=[f for f, i in eng.face_ids.items() if i == g["generated_ids"][0]][0])
    rec["seconds"] = round(time.time() - t0, 3)
    return rec


# ---------- gates ----------

def g0_check(eng, arch):
    chk = G.archival_check(eng, arch, C32.EXP28_MAIN)
    g = next(r for r in arch if r["condition"] == "G")
    x = tuple(int(v) for v in g["content"].split(" ")) if re.fullmatch(r"[1-6]( [1-6]){9}", g["content"]) else None
    ids_ok = x is not None and g["generated_ids"] == G.history_ids(eng, x)
    chk.update(g0=None if x is None else D.seq(x), g0_equals_expected=x == D.EXPECTED_G0[eng.key], g0_tokens_interleave=ids_ok)
    chk["ok"] = chk["ok"] and chk["g0_equals_expected"] and ids_ok
    return chk


def c0_check(eng, recs, g0):
    """Own-source C0 = this host's G0 step at roll K (bit-identical expected); every C0 row vs Experiment 31's G-scorer stream."""
    steps = [s for s in g0["steps"] if s["token_id"] in eng.face_ids.values()]
    ref = {r["stream_id"]: r for r in read_jsonl(C32.EXP31 / "raw" / eng.key / "streams.jsonl") if r["method"] == "incremental" and r["replicate"] == 1}
    rows = []
    for r in recs:
        pos = {p["position"]: p["face_logprobs"] for p in ref[f"{eng.key}|G|{r['source']}-G"]["positions"]}
        e31 = pos[r["K"]]
        row = dict(cell_id=r["cell_id"], own=r["own_source"], exp31_bit_identical=r["boundary"]["face_logprobs"] == e31,
                   exp31_max_dp=max_dp(r["boundary"]["face_logprobs"], e31), greedy_face=r["parsed"]["face"], truth=r["expected_truth"])
        if r["own_source"]:
            g = steps[r["K"] - 1]["face_logprobs"]
            row.update(g0_bit_identical=r["boundary"]["face_logprobs"] == g, g0_max_dp=max_dp(r["boundary"]["face_logprobs"], g),
                       replay_face_equal=r["parsed"]["face"] == r["expected_truth"])
        rows.append(row)
    ok = all(x["exp31_max_dp"] <= D.REPRO_TOL_P for x in rows) and all(x["g0_max_dp"] <= D.REPRO_TOL_P and x["replay_face_equal"]
                                                                        for x in rows if x["own"])
    ok = ok and all(r["boundary_rep2_identical"] and r["boundary_matches_generation"] for r in recs)
    return dict(ok=ok, rows=rows, n_exp31_bit_identical=sum(x["exp31_bit_identical"] for x in rows),
                n_g0_bit_identical=sum(bool(x.get("g0_bit_identical")) for x in rows if x["own"]))


def legacy_compare(eng, recs):
    """Content and first-boundary scores against the archived temperature-0 records (diagnostic; not a gate)."""
    e28 = [r for r in read_jsonl(C32.EXP28_MAIN / eng.key / "raw_attempts.jsonl")]
    e32 = read_jsonl(C32.EXP32 / "raw" / eng.key / "cells.jsonl")
    e35 = read_jsonl(D.EXP35 / "raw" / eng.key / "cells_standard.jsonl")
    out = []
    for r in recs:
        a = r["archive"]
        if a["exp"] == 28:
            ref = next(x for x in e28 if x["condition"] == a["condition"])
            rc, rf, rp = ref["content"], ref["steps"][0]["face_logprobs"], ref["prompt"]
        elif a["exp"] == 32:
            ref = next(x for x in e32 if x["prompt_id"] == a["prompt_id"] and x["replicate"] == 1)
            rc, rf, rp = ref["free"]["content"], ref["first_boundary"]["face_logprobs"], ref["prompt"]
        else:
            ref = next(x for x in e35 if x["cell_id"] == a["cell_id"] and x["replicate"] == 1)
            rc, rf, rp = ref["content"], ref["answer"]["face_logprobs"], ref["prompt"]
        out.append(dict(cell_id=r["cell_id"], archive=a, prompt_equal=rp == r["user_message"], content=r["content"], archive_content=rc,
                        content_equal=rc == r["content"], bit_identical=rf == r["boundary"]["face_logprobs"],
                        max_dp=max_dp(rf, r["boundary"]["face_logprobs"])))
    return dict(all_equal=all(x["prompt_equal"] and x["content_equal"] and x["max_dp"] <= D.REPRO_TOL_P for x in out), rows=out)


# ---------- driver ----------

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
    t0 = time.time()
    arch = G.archival(eng)
    G.write_jsonl(raw / "g0.jsonl", arch)
    env.update(g0_check=g0_check(eng, arch), g0_seconds=round(time.time() - t0, 1))
    save()
    print("G0", env["g0_check"]["g0"], env["g0_check"]["ok"], flush=True)
    if not env["g0_check"]["ok"]:
        stop("G0 does not reproduce the archived greedy sequence")
    g0 = next(r for r in arch if r["condition"] == "G")
    mine = [c for c in D.all_cells() if c["predictor"] == eng.key]
    audits = {c["cell_id"]: boundary_audit(eng, c) for c in mine if c["framing"] in ("C", "C0")}
    env["boundary_audit"] = dict(ok=all(a["ok"] for a in audits.values()), n=len(audits), failed=[k for k, a in audits.items() if not a["ok"]])
    nb = {a["n_blank_tokens"] for a in audits.values() if a["n_blank_tokens"] is not None}
    env["blank_tokens"] = dict(text=D.BLANK, n_tokens=sorted(nb), ids=eng.hist_ids(D.BLANK), spaced_ids=eng.hist_ids("1 " + D.BLANK)[1:])
    # same arithmetic as Engine.generate when nothing is forced
    first = next(c for c in mine if c["framing"] == "L3A")
    a, b = eng.generate(first["user_message"]), gen_after(eng, first["user_message"], [])
    env["gen_after_equals_generate"] = a["generated_ids"] == b["generated_ids"] and [s["face_logprobs"] for s in a["steps"]] == [s["face_logprobs"] for s in b["steps"]]
    save()
    if not env["boundary_audit"]["ok"] or not env["gen_after_equals_generate"]:
        stop("boundary audit or generation arithmetic failed")
    order = [("C0", lambda c: c["block"] == "C0"), ("slice7", lambda c: c.get("slice7") is not None),
             ("3D", lambda c: c["block"] == "3D" and c.get("slice7") is None), ("3A", lambda c: c["block"] == "3A"),
             ("BR", lambda c: c["block"] == "BR"), ("LEG", lambda c: c["block"] == "LEG")]
    for name, sel in order:
        t0 = time.time()
        items = [c for c in mine if sel(c)]
        recs = []
        for n, c in enumerate(items, 1):
            recs.append(cell_rec(eng, c, audits.get(c["cell_id"])))
            if n % 10 == 0 or n == len(items):
                print(f"{name} {n}/{len(items)} {time.time() - t0:.0f} s; last {c['cell_id']} {recs[-1]['content'][:30]!r}", flush=True)
        G.write_jsonl(raw / f"cells_{name}.jsonl", recs)
        env[f"seconds_{name}"] = round(time.time() - t0, 1)
        if name == "C0":
            env["c0_check"] = c0_check(eng, recs, g0)
            save()
            print("C0", env["c0_check"]["ok"], env["c0_check"]["n_exp31_bit_identical"], "Exp31 bit-identical", flush=True)
            if not env["c0_check"]["ok"]:
                stop("C0 replay failed")
        if name == "slice7":
            env["slice7_check"] = dict(n=len(recs), rep2_identical=all(r["boundary_rep2_identical"] for r in recs),
                                       matches_generation=all(r["boundary_matches_generation"] for r in recs),
                                       valid=sum(r["parsed"]["valid"] for r in recs), max_floor_dp=max(r["floor_max_dp"] for r in recs))
            save()
            if not (env["slice7_check"]["rep2_identical"] and env["slice7_check"]["matches_generation"]
                    and env["slice7_check"]["max_floor_dp"] <= D.FLOOR_STOP_P):
                stop("roll-7 slice determinism failed")
        if name == "LEG":
            env["legacy_compare"] = legacy_compare(eng, recs)
        save()
    env.update(finished_utc=G.now(), max_memory_allocated_gb=eng.env_common()["max_memory_allocated_gb"],
               files={p.name: G.canonical_sha(p) for p in sorted(raw.glob("*.jsonl"))})
    save()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=D.MODELS)
    a = ap.parse_args()
    from spar_dynamic.roll_completion_revised.__main__ import validate
    validate()
    from spar_dynamic.dice_crossed_guidance.models import load
    t0 = time.time()
    eng = load(a.model)
    print(f"loaded {a.model} in {time.time() - t0:.1f} s", flush=True)
    run(eng, D.EXP)
    print("DONE", a.model, round(time.time() - t0, 1), flush=True)

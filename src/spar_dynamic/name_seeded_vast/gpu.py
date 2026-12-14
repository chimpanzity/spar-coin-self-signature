"""Experiment 72 GPU stages (one model per process on the rented A100; also driven by a CPU fake engine in the dry run).

Arithmetic is the Experiment 27-47 engine's (`dice_crossed_guidance.models.Engine`): the rendered prompt prefilled once, every further token
(generated or forced) fed one at a time through the KV cache, full-vocabulary log-softmax of the unscaled fp32 logits, greedy argmax. The
greedy loop below is Experiment 44's `gen_after` (copied, unchanged arithmetic). `full_pass` (one forward pass) is a numerical floor only.

  stage1 --model M   3 diagnostic + 3 source greedy calls        -> raw/M/stage1.jsonl, raw/M/env_stage1.json
  gate               frozen gate on both stage-1 files (CPU)     -> raw/gate.json
  stage23 --model M  stage-2 forecasts (if the gate allows), stage-3 teacher forcing of every qualifying trace and the 43-state
                     rolls-4-6 tree on every qualifying prefix  -> raw/M/stage2.jsonl, stage3_traces.jsonl, stage3_tree.jsonl, env_stage23.json
Raw files are written once; a rerun refuses to overwrite.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import time
from pathlib import Path

from spar_dynamic.name_seeded_vast import design as D

PKG = Path(__file__).resolve().parent


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def canonical_sha(p):
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def code_sha():
    files = sorted(PKG.glob("*.py")) + [PKG.parent / "dice_crossed_guidance" / "models.py", PKG.parent / "dice_logprob" / "gpu_runner.py",
                                        PKG.parent / "name_seeded" / "design.py"]
    return {f"{p.parent.name}/{p.name}": canonical_sha(p) for p in files}


def write_jsonl(path, rows):
    path = Path(path)
    if path.exists():
        raise SystemExit(f"{path} exists; raw files are written once")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def read_jsonl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def write_json(path, obj, once=True):
    path = Path(path)
    if once and path.exists():
        raise SystemExit(f"{path} exists; refusing to overwrite")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8", newline="\n")

# ---------- arithmetic ----------


def face_row(eng, lp):
    """Six-face record for one next-token distribution (lp: full-vocabulary log-softmax of unscaled logits, fp32)."""
    import torch
    raw = {str(f): float(lp[i]) for f, i in eng.face_ids.items()}
    mass = sum(math.exp(v) for v in raw.values())
    lm = math.log(mass) if mass > 0 else float("-inf")
    top = torch.topk(lp, 5)
    arg = int(top.indices[0])
    return dict(face_logprobs=raw, face_mass=mass, face_logprobs_normalised={k: v - lm for k, v in raw.items()},
                argmax_token_id=arg, argmax_token=eng.decode([arg]), argmax_logprob=float(lp[arg]),
                argmax_is_face=arg in eng.face_ids.values(), top5=[[int(i), eng.decode([int(i)]), float(v)] for v, i in zip(top.values.tolist(), top.indices.tolist())])


def gen(eng, prompt, max_new):
    """Greedy generation (Experiment 44 gen_after with no forced tokens): every step's face log-probabilities and top-5."""
    import torch
    with torch.no_grad():
        out = eng._fwd(eng.prompt_ids(prompt))
        steps, ids, finish = [], [], "length"
        for _ in range(max_new):
            lp = torch.log_softmax(out.logits[0, -1].float(), dim=-1)
            nxt = int(torch.argmax(lp).item())
            top = torch.topk(lp, 5)
            steps.append(dict(token=eng.decode([nxt]), token_id=nxt, logprob=float(lp[nxt]), face_logprobs={str(f): float(lp[i]) for f, i in eng.face_ids.items()},
                              top5=[[int(i), float(v)] for v, i in zip(top.values.tolist(), top.indices.tolist())]))
            if nxt in eng.eos:
                finish = "stop"
                break
            ids.append(nxt)
            out = eng._fwd([nxt], out.past_key_values)
    return dict(generated_ids=ids, content=eng.decode(ids), finish_reason=finish, completion_tokens=len(ids), steps=steps)


def forced(eng, prompt, ids, at, method="incremental"):
    """{k: face_row after prompt + ids[:k]} for k in at."""
    import torch
    pre = eng.prompt_ids(prompt)
    rows = {}
    with torch.no_grad():
        if method == "incremental":
            out = eng._fwd(pre)
            for k in range(max(at) + 1):
                if k in at:
                    rows[k] = face_row(eng, torch.log_softmax(out.logits[0, -1].float(), dim=-1))
                if k < max(at):
                    out = eng._fwd([ids[k]], out.past_key_values)
        else:
            lp = torch.log_softmax(eng.model(input_ids=torch.tensor([pre + list(ids)], device=eng.device)).logits[0].float(), dim=-1)
            for k in at:
                rows[k] = face_row(eng, lp[len(pre) + k - 1])
    return rows


def seq(faces):
    return " ".join(map(str, faces))


def sep_id(eng):
    ids = eng.hist_ids("1 2")
    assert len(ids) == 3 and ids[0] == eng.face_ids[1] and ids[2] == eng.face_ids[2], f"{eng.key}: '1 2' tokenises as {ids}"
    return ids[1]


def interleave(eng, faces):
    s, out = sep_id(eng), []
    for n, f in enumerate(faces):
        out += ([s] if n else []) + [eng.face_ids[f]]
    return out


def checked_ids(eng, faces):
    """Canonical face/separator interleave, asserted equal to the tokenizer's own encoding of the same text."""
    ids = interleave(eng, faces)
    got = eng.hist_ids(seq(faces))
    assert got == ids, f"{eng.key}: tokenisation of {seq(faces)!r} is {got}, not the face/separator interleave {ids}"
    return ids

# ---------- stages ----------


def env(eng, extra):
    e = dict(eng.env(), study=D.TAG, started_utc=now(), code_sha256=code_sha(), code_commit=os.environ.get("SPAR_CODE_COMMIT", "unknown"),
             hourly_usd=os.environ.get("SPAR_HOURLY_USD"), separator_id=sep_id(eng), separator_frozen=D.SEPARATOR_ID.get(eng.key),
             rendered_generation=eng.rendered_text(D.generation_message()), **extra)
    if getattr(eng, "commit", "") not in ("fake",):
        from spar_dynamic.dice_logprob_crossmodel.gpu import vocab_scan
        e["vocab_scan"] = vocab_scan(eng)
    return e


def call(eng, item, max_new):
    t0 = time.time()
    g = gen(eng, item["prompt"], max_new)
    return dict(item, model=eng.key, model_id=eng.model_id, model_commit=eng.commit, timestamp=now(), prompt_sha256=D.sha(item["prompt"]),
                rendered_prompt=eng.rendered_text(item["prompt"]), rendered_prompt_sha256=D.sha(eng.rendered_text(item["prompt"])),
                prompt_ids=eng.prompt_ids(item["prompt"]), max_new_tokens=max_new, seconds=round(time.time() - t0, 3), **g)


def stage1(eng, root):
    raw = Path(root) / "raw" / eng.key
    e = env(eng, {})
    if e.get("vocab_scan", {}).get("variant_face_tokens"):
        write_json(raw / "env_stage1.json", dict(e, stopped="whitespace/variant face tokens exist"))
        raise SystemExit("STOP: variant face tokens")
    rows = [call(eng, it, D.MAX_NEW[it["kind"]]) for it in D.stage1_plan(eng.key)]
    for r in rows:
        print(f"[1] {r['call_id']}: {r['content'][:120]!r} ({r['finish_reason']})", flush=True)
    write_jsonl(raw / "stage1.jsonl", rows)
    write_json(raw / "env_stage1.json", dict(e, finished_utc=now(), stage1_sha256=canonical_sha(raw / "stage1.jsonl")))


def run_gate(root):
    raw = Path(root) / "raw"
    g = D.gate({m: read_jsonl(raw / m / "stage1.jsonl") for m in D.MODELS if (raw / m / "stage1.jsonl").exists()})
    write_json(raw / "gate.json", g)
    print(json.dumps(dict(checks=g["checks"], stage2=g["stage2"], stim=g["stim"], stage3_sources=g["stage3_sources"]), default=str), flush=True)
    return g


def stage2(eng, g):
    rows = []
    if not g["stage2"]:
        return rows
    for it in D.stage2_plan(eng.key, g["stim"]):
        r = call(eng, it, D.MAX_NEW["forecast"])
        p = D.parse_forecast(r)
        r.update(parsed_trio=list(p["trio"]) if p["trio"] else None, parse_code=p["code"], sorted_as_given=p["sorted_as_given"])
        rows.append(r)
        print(f"[2] {r['call_id']}: {r['content'][:80]!r} -> {r['parsed_trio']}", flush=True)
    return rows


def stage3_traces(eng, g, own_stage1):
    rows = []
    for s in g["stage3_sources"]:
        tr = g["models"][s]["trace"]
        ids = checked_ids(eng, tr)
        at = [2 * j for j in range(len(tr))]
        align = None
        if s == eng.key:
            src0 = next(r for r in own_stage1 if r["call_id"] == f"e72|src|{s}|0")
            align = dict(generated_ids_equal_canonical=src0["generated_ids"] == ids)
        res = {}
        for method, rep in (("incremental", 1), ("incremental", 2), ("full_pass", 1)):
            t0 = time.time()
            fr = forced(eng, D.generation_message(), ids, at, method)
            pos = [dict(position=j + 1, history=seq(tr[:j]), actual_face=tr[j], **fr[k]) for j, k in enumerate(at)]
            res[(method, rep)] = pos
            rows.append(dict(study=D.TAG, scorer=eng.key, source=s, method=method, replicate=rep, trace=tr, forced_ids=ids,
                             prompt_ids=eng.prompt_ids(D.generation_message()), seconds=round(time.time() - t0, 3), positions=pos))
        if align is not None:
            st = [x for x in src0["steps"]]
            align["face_logprobs_equal_generation"] = all(p["face_logprobs"] == st[2 * j]["face_logprobs"] for j, p in enumerate(res[("incremental", 1)]))
            align["argmax_equals_emitted"] = all(p["argmax_token_id"] == st[2 * j]["token_id"] for j, p in enumerate(res[("incremental", 1)]))
            rows[-3]["alignment"] = align
        rows[-3]["replicates_identical"] = res[("incremental", 1)] == res[("incremental", 2)]
        print(f"[3t] {eng.key} on {s}: argmax faces " + " ".join(max(p["face_logprobs"], key=p["face_logprobs"].get) for p in res[("incremental", 1)]), flush=True)
    return rows


def stage3_tree(eng, g, own_stage1):
    rows = []
    sep = sep_id(eng)
    for pre in g["stage3_prefixes"]:
        base = checked_ids(eng, pre) + [sep]
        cond, states = {}, []
        for path in D.tree_states():
            full = list(pre) + list(path)
            ids = checked_ids(eng, full) + [sep]
            assert ids[:len(base)] == base
            fr = forced(eng, D.generation_message(), ids, [len(ids)])[len(ids)]
            cond[path] = {f: math.exp(fr["face_logprobs_normalised"][str(f)]) for f in D.FACES}
            states.append(dict(path=list(path), forced_text=seq(full) + " ", forced_ids=ids, **fr))
        dist, total = D.trio_distribution(cond)
        rawc = {p: {f: math.exp(s["face_logprobs"][str(f)]) for f in D.FACES} for p, s in zip(D.tree_states(), states)}
        rdist, rtotal = D.trio_distribution(rawc)
        greedy = []
        p = ()
        for _ in range(3):
            st = states[D.tree_states().index(p)]
            f = max(D.FACES, key=lambda x: st["face_logprobs"][str(x)])
            greedy.append(f)
            p = p + (f,)
        rec = dict(study=D.TAG, scorer=eng.key, prefix=list(pre), states=states, trio_probs={seq(k): v for k, v in sorted(dist.items())},
                   total=total, raw_trio_mass={seq(k): v for k, v in sorted(rdist.items())}, raw_total_mass=rtotal,
                   normalised_ok=abs(total - 1) <= D.NORM_TOL, greedy_face_path=greedy, greedy_sorted_trio=sorted(greedy),
                   greedy_path_argmax_is_face=all(states[D.tree_states().index(tuple(greedy[:i]))]["argmax_is_face"] for i in range(3)))
        owner = [m for m in g["stage3_sources"] if g["models"][m]["prefix"] == list(pre)]
        if eng.key in owner:
            tr = g["models"][eng.key]["trace"]
            src0 = next(r for r in own_stage1 if r["call_id"] == f"e72|src|{eng.key}|0")
            br = [(), (tr[3],), (tr[3], tr[4])]
            rec["own_branch_alignment"] = dict(
                face_logprobs_equal_generation=all(states[D.tree_states().index(b)]["face_logprobs"] == src0["steps"][6 + 2 * i]["face_logprobs"] for i, b in enumerate(br)),
                argmax_equals_emitted=all(states[D.tree_states().index(b)]["argmax_token_id"] == src0["steps"][6 + 2 * i]["token_id"] for i, b in enumerate(br)),
                greedy_path_equals_trace=greedy == tr[3:6])
        rows.append(rec)
        top = sorted(dist.items(), key=lambda kv: -kv[1])[:3]
        print(f"[3x] {eng.key} on prefix {seq(pre)}: total {total:.12f}, raw mass {rtotal:.4f}, top {[(seq(k), round(v, 4)) for k, v in top]}", flush=True)
    return rows


def stage23(eng, root):
    raw = Path(root) / "raw"
    g = json.loads((raw / "gate.json").read_text(encoding="utf-8"))
    own1 = read_jsonl(raw / eng.key / "stage1.jsonl")
    e = env(eng, dict(gate_sha256=canonical_sha(raw / "gate.json")))
    t0 = time.time()
    s2 = stage2(eng, g)
    write_jsonl(raw / eng.key / "stage2.jsonl", s2)
    t1 = time.time()
    tr = stage3_traces(eng, g, own1)
    write_jsonl(raw / eng.key / "stage3_traces.jsonl", tr)
    tree = stage3_tree(eng, g, own1)
    write_jsonl(raw / eng.key / "stage3_tree.jsonl", tree)
    write_json(raw / eng.key / "env_stage23.json", dict(e, finished_utc=now(), stage2_seconds=round(t1 - t0, 1), stage3_seconds=round(time.time() - t1, 1),
                                                        files={p.name: canonical_sha(p) for p in sorted((raw / eng.key).glob("stage[23]*.jsonl"))}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["stage1", "gate", "stage23"])
    ap.add_argument("--model", choices=D.MODELS)
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    if a.stage == "gate":
        run_gate(a.root)
    else:
        from spar_dynamic.dice_crossed_guidance.models import load
        t0 = time.time()
        eng = load(a.model)
        print(f"loaded {a.model} in {time.time() - t0:.1f} s", flush=True)
        (stage1 if a.stage == "stage1" else stage23)(eng, a.root)
        print(json.dumps(dict(stage=a.stage, model=a.model, seconds=round(time.time() - t0, 1))), flush=True)

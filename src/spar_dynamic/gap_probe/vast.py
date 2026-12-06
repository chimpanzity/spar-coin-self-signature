"""Experiment 47 Vast transport (one model per process, on the rented GPU). Experiment 44's engine, generation and scoring, imported unchanged.

1. Historical replay (5 calls): G0 from a fresh context vs Experiment 44's g0.jsonl (output and digit-step face scores), and the four
   own-history K = 7 anchors rendered by Experiment 44's frozen renderer (native C supplied/blanked, F1 supplied/blanked) vs Experiment
   44's raw rows (prompt ids, forced ids, raw response, parsed face, boundary six-face scores; tolerance 0.01, bit identity reported).
   If G0 or an anchor's greedy decision does not match, the portable pilot is not run on this model (diagnose first).
2. Portable reference: the G0 user message 5 times (128-token cap), modal trace; must equal the archived trace.
3. 32 answer calls (64-token cap) in the frozen shuffled order: free greedy answer, plus a secondary boundary six-face score (diagnostic
   only; it never changes decoding).
4. Postflight reference (1 call).
Usage: python -m spar_dynamic.gap_probe.vast --model {qwen,mistral}
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from spar_dynamic.dice_31_32 import gpu as G
from spar_dynamic.gap_probe import design as D
from spar_dynamic.roll_completion_revised import design as D44
from spar_dynamic.roll_completion_revised import gpu as R44

PKG = Path(__file__).resolve().parent
ANCHORS = ("3D|{m}<-{m}|K7|C|supplied", "3D|{m}<-{m}|K7|C|blanked", "3D|{m}<-{m}|K7|F1|supplied", "3D|{m}<-{m}|K7|F1|blanked")


def code_sha():
    return {**R44.code_sha(), **{f"{p.parent.name}/{p.name}": G.canonical_sha(p) for p in sorted(PKG.glob("*.py"))}}


def archive(m):
    rows = {}
    for p in sorted((D.EXP44 / "raw" / m).glob("cells_*.jsonl")):
        for r in R44.read_jsonl(p):
            rows[r["cell_id"]] = r
    g0 = next(r for r in R44.read_jsonl(D.EXP44 / "raw" / m / "g0.jsonl") if r["condition"] == "G")
    return rows, g0


def replay(eng):
    rows, g0a = archive(eng.key)
    out = []
    g = eng.generate(D.G0)
    steps = lambda x: [s["face_logprobs"] for s in x["steps"] if s["token_id"] in eng.face_ids.values()]
    a, b = steps(g), steps(g0a)
    out.append(dict(kind="replay", replay_id=f"{eng.key}|G0", prompt_sha256=D.sha256(D.G0), content=g["content"], archived_content=g0a["content"],
                    output_equal=g["content"] == g0a["content"], greedy_equal=g["content"] == g0a["content"],
                    bit_identical=a == b, max_dp=max(R44.max_dp(x, y) for x, y in zip(a, b)) if len(a) == len(b) else None))
    cells = {c["cell_id"]: c for c in D44.cells()}
    for k in ANCHORS:
        cid = k.format(m=eng.key)
        c, ar = cells[cid], rows[cid]
        assert D44.sha256(c["user_message"]) == ar["prompt_sha256"] == c["prompt_sha256"]
        r = R44.cell_rec(eng, c, R44.boundary_audit(eng, c) if c["assistant_prefix"] else None)
        out.append(dict(kind="replay", replay_id=f"{eng.key}|{cid}", prompt_sha256=c["prompt_sha256"], prefix_sha256=c["prefix_sha256"],
                        input_ids_equal=r["prompt_ids"] == ar["prompt_ids"] and r["forced_ids"] == ar["forced_ids"], content=r["content"],
                        archived_content=ar["content"], output_equal=r["content"] == ar["content"], parsed_face=r["parsed"]["face"],
                        archived_face=ar["parsed"]["face"], greedy_equal=r["parsed"]["face"] == ar["parsed"]["face"],
                        boundary=r["boundary"]["face_logprobs"], archived_boundary=ar["boundary"]["face_logprobs"],
                        bit_identical=r["boundary"]["face_logprobs"] == ar["boundary"]["face_logprobs"],
                        max_dp=R44.max_dp(r["boundary"]["face_logprobs"], ar["boundary"]["face_logprobs"])))
    ok = all(x["greedy_equal"] and x["output_equal"] and (x["max_dp"] is not None and x["max_dp"] <= D44.REPRO_TOL_P) for x in out)
    return ok, out


def call(eng, prompt, cap, kind, extra):
    t0 = time.time()
    g = R44.gen_after(eng, prompt, [], max_new=cap)
    rec = dict(kind=kind, backend="vast", model=eng.key, model_id=eng.model_id, model_commit=eng.commit, timestamp=G.now(), **extra,
               prompt=prompt, prompt_sha256=D.sha256(prompt), prompt_ids=eng.prompt_ids(prompt), rendered_prompt=eng.rendered_text(prompt),
               content=g["content"], finish_reason=g["finish_reason"], completion_tokens=g["completion_tokens"], generated_ids=g["generated_ids"],
               latency_ms=int(1000 * (time.time() - t0)), max_tokens=cap)
    if kind == "answer":
        d = G.forced_dists(eng, prompt, [], "incremental", at=[0])[0]
        rec["boundary_face_logprobs"] = d["face_logprobs"]
        rec["boundary_matches_generation"] = d["face_logprobs"] == g["steps"][0]["face_logprobs"]
    return rec


def run(eng, root):
    raw = Path(root) / "raw" / "vast" / eng.key
    if raw.exists():
        raise SystemExit(f"{raw} exists; refusing")
    raw.mkdir(parents=True)
    env = dict(G.env_record(eng, {}), study=D.TAG, code_sha256=code_sha(), max_tokens=D.MAX_TOKENS)

    def save():
        json.dump(env, open(raw / "env.json", "w", encoding="utf-8", newline="\n"), indent=1)
    ok, rep = replay(eng)
    G.write_jsonl(raw / "replay.jsonl", rep)
    env["replay"] = dict(ok=ok, n=len(rep), n_bit_identical=sum(bool(x["bit_identical"]) for x in rep),
                         rows=[{k: v for k, v in x.items() if k not in ("boundary", "archived_boundary")} for x in rep])
    save()
    print("replay", ok, env["replay"]["n_bit_identical"], "/", len(rep), "bit-identical", flush=True)
    if not ok:
        env["stopped"] = "historical replay failed; portable pilot not run on this model"
        save()
        raise SystemExit("STOP: replay")
    calls = [call(eng, D.G0, D.MAX_TOKENS["reference"], "reference", dict(call_id=f"vast|{eng.key}|ref{i}", draw=i)) for i in range(D.N_REFERENCE)]
    trace, k = D.modal_trace([c["content"] for c in calls])
    env["reference"] = dict(trace=None if trace is None else D.seq(trace), modal_count=k, equals_archived=trace == D.ARCHIVED_G0[eng.key])
    print("reference", env["reference"], flush=True)
    if trace is None or trace != D.ARCHIVED_G0[eng.key]:
        G.write_jsonl(raw / "calls.jsonl", calls)
        env["stopped"] = "no stable reference trace equal to the archived trace"
        save()
        raise SystemExit("STOP: reference")
    seed, sched = D.schedule(D.items(trace, eng.key, "vast"), eng.key, "vast")
    env["schedule_seed"] = seed
    for n, it in enumerate(sched, 1):
        calls.append(call(eng, it["prompt"], D.MAX_TOKENS["answer"], "answer", dict(call_id=it["item_id"], order=n, **{k: v for k, v in it.items() if k not in ("prompt", "model", "backend", "prompt_sha256")})))
        print(n, it["item_id"], repr(calls[-1]["content"][:40]), flush=True)
    calls.append(call(eng, D.G0, D.MAX_TOKENS["reference"], "reference_post", dict(call_id=f"vast|{eng.key}|post")))
    env["postflight"] = dict(content=calls[-1]["content"], equals_reference=D.parse_trace(calls[-1]["content"]) == trace)
    G.write_jsonl(raw / "calls.jsonl", calls)
    env.update(finished_utc=G.now(), files={p.name: G.canonical_sha(p) for p in sorted(raw.glob("*.jsonl"))})
    save()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=D.MODELS)
    a = ap.parse_args()
    from spar_dynamic.gap_probe.__main__ import validate
    validate()
    from spar_dynamic.dice_crossed_guidance.models import load
    eng = load(a.model)
    run(eng, D.EXP)
    print("DONE", a.model, flush=True)

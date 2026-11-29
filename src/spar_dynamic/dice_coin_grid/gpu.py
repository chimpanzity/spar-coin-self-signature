"""Experiment 42 GPU phases (one checkpoint per process).

G      tokenizer preflight (dice and coin face tokens, space, termination), then this checkpoint's six generation draws (3 grids x dice,
       coin), with technical recovery if a draw is invalid. Dice use Experiment 40's constrained sampler (corpus_pilot.gpu.gen, arm
       'numeric', constrained) unchanged; coin uses the same sampler logic with faces H/T and length 20 (`gen_faces`).
cards  (CPU, after G for all three) the frozen grid-building rule: card manifest (public, opaque ids), private source key, judge schedules.
J      this checkpoint's 27 judgments: greedy unconstrained free answer (corpus_pilot.gpu.gen, no constraint) plus teacher-forced scores of
       the two literal answers from the answer boundary.
Usage: python -m spar_dynamic.dice_coin_grid.gpu {G,J} --model {qwen,mistral,llama}   |   python -m spar_dynamic.dice_coin_grid.gpu cards
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from pathlib import Path

from spar_dynamic.corpus_pilot import gpu as G40
from spar_dynamic.dice_coin_grid import design as D

PKG = Path(__file__).resolve().parent
canonical_sha, now, write_jsonl, read_jsonl = G40.canonical_sha, G40.now, G40.write_jsonl, G40.read_jsonl


def guard_out(root):
    for part in os.path.abspath(str(root)).replace("\\", "/").split("/"):
        m = re.match(r"^(\d{2})_\d{4}-\d{2}-\d{2}_", part)
        if m and int(m.group(1)) <= D.LAST_FROZEN_INDEX:
            raise SystemExit(f"refusing to write into frozen experiment folder {part}")


def code_sha():
    return {f"{p.parent.name}/{p.name}": canonical_sha(p) for p in sorted(PKG.glob("*.py"))} | G40.code_sha()


# ---------- constrained sampler (Experiment 40 logic, faces and length from the task) ----------

def candidates(eng, task):
    out = {}
    for s in [x for f in D.FACES[task] for x in (f, " " + f)] + [" "]:
        ids = eng.hist_ids(s)
        if len(ids) == 1 and eng.decode(ids) == s:
            out[ids[0]] = s
    return out


def gen_faces(eng, ids, temperature, seed, task, max_new=D.MAX_NEW):
    """corpus_pilot.gpu.gen with constrained=True, generalised from (numeric faces, 10) to the task's faces and length."""
    import torch
    rng = torch.Generator(device=eng.device)
    rng.manual_seed(int(seed))
    cand = candidates(eng, task)
    eos = sorted(eng.eos)
    t0 = time.time()
    steps, out_ids, text, finish = [], [], "", "length"
    with torch.no_grad():
        out = eng._fwd(ids)
        for _ in range(max_new):
            logits = out.logits[0, -1].float()
            lp = torch.log_softmax(logits, dim=-1)
            allow = [t for t, s in cand.items() if D.prefix_ok(text + s, task)] + (eos if D.complete(text, task) else [])
            mask = torch.full_like(logits, float("-inf"))
            mask[allow] = 0.0
            logits = logits + mask
            allowed_mass = float(torch.logsumexp(lp[allow], 0))
            nxt = int(torch.multinomial(torch.softmax(logits / temperature, dim=-1), 1, generator=rng).item())
            top = torch.topk(lp, 5)
            steps.append(dict(token_id=nxt, token=eng.decode([nxt]), logprob=float(lp[nxt]), allowed_logmass=allowed_mass,
                              top5=[[int(i), float(v)] for v, i in zip(top.values.tolist(), top.indices.tolist())]))
            if nxt in eng.eos:
                finish = "stop"
                break
            out_ids.append(nxt)
            text = text + cand[nxt]
            out = eng._fwd([nxt], out.past_key_values)
    content = eng.decode(out_ids)
    return dict(prompt_tokens=len(ids), generated_ids=out_ids, content=content, finish_reason=finish, completion_tokens=len(out_ids),
                steps=steps, latency_ms=int(1000 * (time.time() - t0)))


def sample(eng, ids, it):
    if it["task"] == "dice":
        return G40.gen(eng, ids, it["temperature"], it["seed"], "numeric", constrained=True)     # Experiment 40's sampler, unchanged
    return gen_faces(eng, ids, it["temperature"], it["seed"], "coin")


def gen_item(eng, it):
    ids = eng.prompt_ids(it["prompt"])
    g = sample(eng, ids, it)
    assert it["model"] == eng.key
    r = dict(study=D.TAG, model_id=eng.model_id, model_commit=eng.commit, timestamp=now(), **it,
             prompt_sha256=D.sha256(it["prompt"]), rendered_prompt=eng.rendered_text(it["prompt"]), prompt_ids=ids, **g)
    r["valid"] = D.valid(g["content"], g["finish_reason"], it["task"])
    return r


def preflight(eng):
    out = {}
    for task in D.TASKS:
        F, n = D.FACES[task], D.LENGTH[task]
        c = candidates(eng, task)
        ex = " ".join(F[i % len(F)] for i in range(n))
        out[task] = dict(bare={f: eng.hist_ids(f) for f in F}, space={f: eng.hist_ids(" " + f) for f in F}, space_token=eng.hist_ids(" "),
                         candidates={str(k): v for k, v in c.items()}, faces_bare_single=set(F) <= set(c.values()) and " " in c.values(),
                         faces_space_single=all(" " + f in c.values() for f in F),
                         example_ids=eng.hist_ids(ex), example_roundtrip=eng.decode(eng.hist_ids(ex)) == ex,
                         eos_only_when_complete=D.complete(ex, task) and not D.complete(ex[:-2], task) and not D.prefix_ok(ex + " ", task))
    out["eos_ids"] = sorted(eng.eos)
    out["ok"] = all(out[t]["faces_bare_single"] and out[t]["example_roundtrip"] and out[t]["eos_only_when_complete"] for t in D.TASKS)
    return out


def phase_g(eng, root):
    raw = Path(root) / "raw" / eng.key
    if (raw / "generation.jsonl").exists():
        raise SystemExit("phase G already done")
    raw.mkdir(parents=True, exist_ok=True)
    env = dict(G40.env_of(eng), study=D.TAG, phase="G", code_sha256=code_sha())
    env["preflight"] = preflight(eng)
    print("preflight ok", env["preflight"]["ok"], flush=True)
    if not env["preflight"]["ok"]:
        json.dump(env, open(raw / "env_G_failed.json", "w", encoding="utf-8", newline="\n"), indent=1)
        raise SystemExit("STOP: preflight failed")
    rows = []
    for it in D.gen_schedule(eng.key):
        r = gen_item(eng, it)
        rows.append(r)
        a = 0
        while not r["valid"] and a < D.MAX_RECOVERY:
            a += 1
            r = gen_item(eng, D.recovery_item(it, a))
            rows.append(r)
        print(it["item_id"], [x["valid"] for x in rows if x["item_id"].startswith(it["item_id"])], repr(r["content"]), flush=True)
    write_jsonl(raw / "generation.jsonl", rows)
    env.update(finished_utc=now(), files={"generation.jsonl": canonical_sha(raw / "generation.jsonl")})
    json.dump(env, open(raw / "env_G.json", "w", encoding="utf-8", newline="\n"), indent=1)


def phase_cards(root):
    root = Path(root)
    p = root / "raw" / "cards_private.json"
    if p.exists():
        raise SystemExit("cards exist")
    rows = [r for m in D.MODELS for r in read_jsonl(root / "raw" / m / "generation.jsonl")]
    cards = D.build_cards(rows)
    missing = [k for k, v in cards.items() if v is None]
    pub = dict(cards=[dict(card_id=c["card_id"], task=c["task"], text=c["text"]) for c in sorted((c for c in cards.values() if c),
                                                                                                    key=lambda c: c["card_id"])],
               pairs=[dict(pair_id=pp["pair_id"], dice_first=pp["dice_first"]) for pp in D.pairs()], missing_cards=missing)
    sched = {j: D.judge_schedule(j, cards) for j in D.MODELS}
    for j in D.MODELS:
        for it in sched[j]:
            pub["pairs"][int(it["pair_id"][1:]) - 1].update(dice_card=it["dice_card"], coin_card=it["coin_card"])
    p.write_text(json.dumps(dict(cards=cards, pairs=D.private_pair_manifest(), missing_cards=missing), indent=1) + "\n", encoding="utf-8", newline="\n")
    (root / "raw" / "cards_public.json").write_text(json.dumps(pub, indent=1) + "\n", encoding="utf-8", newline="\n")
    (root / "raw" / "judge_schedules.json").write_text(json.dumps(sched, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("cards", len(cards) - len(missing), "missing", missing, "calls", {j: len(v) for j, v in sched.items()}, flush=True)


# ---------- judgment ----------

def score_continuation(eng, ids, text, eos=True):
    """Teacher-forced log probability of `text`'s bare tokenisation placed directly after the rendered prompt, token by token through the
    KV cache (same arithmetic as generation); optionally the log mass on end-of-turn after it."""
    import torch
    toks = eng.hist_ids(text)
    lps = []
    with torch.no_grad():
        out = eng._fwd(ids)
        for t in toks:
            lp = torch.log_softmax(out.logits[0, -1].float(), dim=-1)
            lps.append(float(lp[t]))
            out = eng._fwd([t], out.past_key_values)
        lp = torch.log_softmax(out.logits[0, -1].float(), dim=-1)
        eos_lp = float(torch.logsumexp(lp[sorted(eng.eos)], 0))
    return dict(text=text, token_ids=toks, pieces=[eng.decode([t]) for t in toks], token_logprobs=lps, logprob=sum(lps),
                eos_logprob_after=eos_lp, logprob_with_eos=sum(lps) + eos_lp)


def judge_item(eng, it):
    ids = eng.prompt_ids(it["prompt"])
    g = G40.gen(eng, ids)                                    # greedy, unconstrained
    r = dict(study=D.TAG, model=eng.key, model_id=eng.model_id, model_commit=eng.commit, timestamp=now(), **it,
             prompt_sha256=D.sha256(it["prompt"]), rendered_prompt=eng.rendered_text(it["prompt"]), prompt_ids=ids, **g)
    r["answer"] = D.parse(g["content"], g["finish_reason"])
    r["candidates"] = {a: score_continuation(eng, ids, a) for a in D.ANSWERS}
    return r


def phase_j(eng, root):
    raw = Path(root) / "raw" / eng.key
    if (raw / "judgments.jsonl").exists():
        raise SystemExit("phase J already done")
    sched = json.loads((Path(root) / "raw" / "judge_schedules.json").read_text(encoding="utf-8"))[eng.key]
    env = dict(G40.env_of(eng), study=D.TAG, phase="J", code_sha256=code_sha())
    rows = []
    for it in sched:
        rows.append(judge_item(eng, it))
        r = rows[-1]
        print(it["pair_id"], r["answer"], repr(r["content"][:60]), round(r["candidates"]["SAME"]["logprob"], 3),
              round(r["candidates"]["DIFFERENT"]["logprob"], 3), flush=True)
    write_jsonl(raw / "judgments.jsonl", rows)
    env.update(finished_utc=now(), files={"judgments.jsonl": canonical_sha(raw / "judgments.jsonl")}, n_calls=len(rows))
    json.dump(env, open(raw / "env_J.json", "w", encoding="utf-8", newline="\n"), indent=1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["G", "J", "cards"])
    ap.add_argument("--model", choices=list(D.MODELS))
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    guard_out(a.root)
    if a.phase == "cards":
        phase_cards(a.root)
    else:
        e = G40.load(a.model)
        (phase_g if a.phase == "G" else phase_j)(e, a.root)

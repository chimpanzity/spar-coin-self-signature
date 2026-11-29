"""Experiment 46 GPU phases (one checkpoint per process).

G  Experiment 42's generation preflight, then this checkpoint's 162 four-trace cards (648 traces) in the frozen order, with Experiment
   42's technical recovery per trace and the frozen within-source duplicate-card replacement.
D  judge preflight (letters, prefill tokens, boundaries), then the 40 development controls under both answer boundaries.
H  the 80 held-out controls under the locked boundary (raw/boundary_lock.json, written by `gates lock` from development data only).
P  the 36 pilot judgments under the locked boundary, only if raw/go_pilot.json lists this judge (both gates passed).
Usage: python -m spar_dynamic.mirrored_ab.gpu {G,D,H,P} --model {qwen,mistral,llama}
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

from spar_dynamic.corpus_pilot import gpu as G40
from spar_dynamic.dice_coin_grid import design as D42
from spar_dynamic.dice_coin_grid import gpu as G42
from spar_dynamic.mirrored_ab import design as D

PKG = Path(__file__).resolve().parent
canonical_sha, now, write_jsonl, read_jsonl = G40.canonical_sha, G40.now, G40.write_jsonl, G40.read_jsonl


def guard_out(root):
    for part in os.path.abspath(str(root)).replace("\\", "/").split("/"):
        m = re.match(r"^(\d{2})_\d{4}-\d{2}-\d{2}_", part)
        if m and int(m.group(1)) <= D.LAST_FROZEN_INDEX:
            raise SystemExit(f"refusing to write into frozen experiment folder {part}")


def code_sha():
    return {f"{p.parent.name}/{p.name}": canonical_sha(p) for p in sorted(PKG.glob("*.py"))} | G42.code_sha()


# ---------- G: cards ----------

def gen_trace(eng, it):
    ids = eng.prompt_ids(it["prompt"])
    g = G42.sample(eng, ids, it)                                 # Experiment 42's samplers, unchanged
    return dict(study=D.TAG, model_id=eng.model_id, model_commit=eng.commit, timestamp=now(), **it, prompt_sha256=D.sha256(it["prompt"]),
                prompt_ids=ids, generated_ids=g["generated_ids"], content=g["content"], finish_reason=g["finish_reason"],
                allowed_logmass=[s["allowed_logmass"] for s in g["steps"]], valid=D42.valid(g["content"], g["finish_reason"], it["task"]))


def gen_card(eng, slot, offset, rows):
    """Four traces; each trace redrawn up to MAX_RECOVERY times if invalid (attempt offset+1, offset+2). None if a trace never validates."""
    traces = []
    for k in range(D.N_TRACES):
        for a in range(D.MAX_RECOVERY + 1):
            r = gen_trace(eng, D.trace_item(slot, k, offset + a))
            rows.append(r)
            if r["valid"]:
                traces.append(r["content"])
                break
        else:
            return None
    return traces


def phase_g(eng, root):
    raw = Path(root) / "raw" / eng.key
    if (raw / "cards.json").exists():
        raise SystemExit("phase G already done")
    raw.mkdir(parents=True, exist_ok=True)
    env = dict(G40.env_of(eng), study=D.TAG, phase="G", code_sha256=code_sha(), preflight=G42.preflight(eng))
    if not env["preflight"]["ok"]:
        json.dump(env, open(raw / "env_G_failed.json", "w", encoding="utf-8", newline="\n"), indent=1)
        raise SystemExit("STOP: generation preflight failed")
    rows, cards, seen, replacements = [], {}, {}, []
    for n, slot in enumerate(D.card_slots(eng.key)):
        key = D.card_key(slot)
        for rep in range(D.MAX_DUP_REPLACE + 1):
            traces = gen_card(eng, slot, rep * D.DUP_STEP, rows)
            if traces is None:
                raise SystemExit(f"STOP: a trace of {key} failed every recovery attempt")
            text = D.card_text(traces)
            dup = seen.get((slot["task"], text))
            if dup is None:
                break
            replacements.append(dict(card=key, duplicate_of=dup, replacement=rep + 1))
        else:
            raise SystemExit(f"STOP: {key} still duplicates an earlier card after {D.MAX_DUP_REPLACE} replacements")
        seen[(slot["task"], text)] = key
        cards[key] = dict(**slot, text=text, traces=traces, replacement=rep)
        if n % 20 == 0:
            print(f"card {n + 1}/{len(D.card_slots(eng.key))} {key} {traces[0]!r}", flush=True)
    write_jsonl(raw / "generation.jsonl", rows)
    (raw / "cards.json").write_text(json.dumps(cards, indent=1) + "\n", encoding="utf-8", newline="\n")
    env.update(finished_utc=now(), n_traces_drawn=len(rows), n_invalid=sum(not r["valid"] for r in rows), duplicate_replacements=replacements,
               files={p.name: canonical_sha(p) for p in (raw / "generation.jsonl", raw / "cards.json")})
    json.dump(env, open(raw / "env_G.json", "w", encoding="utf-8", newline="\n"), indent=1)


# ---------- judging ----------

def single(eng, s):
    ids = eng.hist_ids(s)
    return ids[0] if len(ids) == 1 and eng.decode(ids) == s else None


def cand_ids(eng):
    return {a: [i for i in (single(eng, a), single(eng, " " + a)) if i is not None] for a in D.ANSWERS}


def boundary_ids(eng, prompt, boundary):
    pre = D.PREFILL[boundary]
    return eng.prompt_ids(prompt) + (eng.hist_ids(pre) if pre else [])


def natural_check(eng, prompt, boundary):
    """Does each candidate follow the boundary as its own token? HF: tokenise rendered text + prefill + candidate; Mistral: assistant
    prefix message (prefill + candidate) with continue_final_message."""
    ids, out = boundary_ids(eng, prompt, boundary), {}
    for a in D.ANSWERS:
        for c in (a, " " + a):
            t = D.PREFILL[boundary] + c
            if hasattr(eng, "tok"):
                full = eng.tok(eng.rendered_text(prompt) + t, add_special_tokens=False).input_ids
            else:
                from mistral_common.protocol.instruct.messages import AssistantMessage, UserMessage
                from mistral_common.protocol.instruct.request import ChatCompletionRequest
                full = list(eng.mt.encode_chat_completion(ChatCompletionRequest(
                    messages=[UserMessage(content=prompt), AssistantMessage(content=t, prefix=True)], continue_final_message=True)).tokens)
            out[repr(c)] = full == ids + ([single(eng, c)] if single(eng, c) is not None else [-1])
    return out


def judge_preflight(eng):
    ex = D.control_items("dev")[0]["prompt"]
    C = cand_ids(eng)
    pre_ids = eng.hist_ids(D.PREFILL["answer_prefill"])
    out = dict(candidates=C, bare_single=all(single(eng, a) is not None for a in D.ANSWERS), eos_ids=sorted(eng.eos), prefill_ids=pre_ids,
               prefill_pieces=[eng.decode([i]) for i in pre_ids], rendered_tail=eng.rendered_text(ex)[-60:])
    out["distinct"] = not (set(C["A"]) & set(C["B"])) and not ((set(C["A"]) | set(C["B"])) & set(eng.eos)) and not (set(pre_ids) & set(eng.eos))
    for b in D.BOUNDARIES:
        try:
            out[f"natural_{b}"] = natural_check(eng, ex, b)
        except Exception as e:
            out[f"natural_{b}"] = dict(error=repr(e))
    out["ok"] = out["bare_single"] and out["distinct"]
    return out


def score_boundary(eng, ids):
    import torch
    C = cand_ids(eng)
    eos = sorted(eng.eos)
    with torch.no_grad():
        lp = torch.log_softmax(eng._fwd(ids).logits[0, -1].float(), dim=-1)
        top = torch.topk(lp, 5)
        per = {a: {eng.decode([i]): float(lp[i]) for i in C[a]} for a in D.ANSWERS}
        tot = {a: float(torch.logsumexp(lp[C[a]], 0)) for a in D.ANSWERS}
        return dict(per_token=per, logp=tot, L=tot["A"] - tot["B"], mass=float(torch.exp(lp[C["A"] + C["B"]]).sum()),
                    eos=float(torch.logsumexp(lp[eos], 0)), argmax_id=int(torch.argmax(lp).item()),
                    top5=[[int(i), eng.decode([int(i)]), float(v)] for v, i in zip(top.values.tolist(), top.indices.tolist())])


def judge_item(eng, it, boundary):
    ids = boundary_ids(eng, it["prompt"], boundary)
    s = score_boundary(eng, ids)
    g = G40.gen(eng, ids)                                       # greedy, unconstrained; content = newly generated text only
    return dict(study=D.TAG, judge=eng.key, model_id=eng.model_id, model_commit=eng.commit, timestamp=now(), boundary=boundary, **it,
                prompt_sha256=D.sha256(it["prompt"]), rendered_prompt=eng.rendered_text(it["prompt"]), input_ids=ids, scores=s,
                content=g["content"], finish_reason=g["finish_reason"], completion_tokens=g["completion_tokens"], generated_ids=g["generated_ids"],
                answer=D.parse(g["content"], g["finish_reason"]), greedy_first_equals_argmax=bool(g["generated_ids"][:1] == [s["argmax_id"]]
                                                                                                  or (not g["generated_ids"] and s["argmax_id"] in eng.eos)))


def run_phase(eng, root, phase, items, boundaries):
    raw = Path(root) / "raw" / eng.key
    out = raw / f"judgments_{phase}.jsonl"
    if out.exists():
        raise SystemExit(f"phase {phase} already done")
    raw.mkdir(parents=True, exist_ok=True)
    env = dict(G40.env_of(eng), study=D.TAG, phase=phase, code_sha256=code_sha(), preflight=judge_preflight(eng))
    if not env["preflight"]["ok"]:
        json.dump(env, open(raw / f"env_{phase}_failed.json", "w", encoding="utf-8", newline="\n"), indent=1)
        raise SystemExit("STOP: judge preflight failed")
    rows = []
    for b in boundaries:
        for it in items:
            rows.append(judge_item(eng, it, b))
            r = rows[-1]
            print(phase, b, it["item_id"], r["answer"], repr(r["content"][:30]), round(r["scores"]["L"], 3), round(r["scores"]["mass"], 3), flush=True)
    write_jsonl(out, rows)
    env.update(finished_utc=now(), n_calls=len(rows), files={out.name: canonical_sha(out)})
    json.dump(env, open(raw / f"env_{phase}.json", "w", encoding="utf-8", newline="\n"), indent=1)


def phase_items(root, phase, judge):
    root = Path(root)
    if phase == "D":
        return D.shuffled(D.control_items("dev"), judge, "dev"), list(D.BOUNDARIES)
    lock = json.loads((root / "raw" / "boundary_lock.json").read_text(encoding="utf-8"))
    if phase == "H":
        return D.shuffled(D.control_items("heldout"), judge, "heldout"), [lock["boundary"]]
    go = json.loads((root / "raw" / "go_pilot.json").read_text(encoding="utf-8"))
    if not go["go"] or judge not in go["judges"]:
        raise SystemExit(f"pilot not scheduled for {judge}: {go['reason']}")
    cards = json.loads((root / "raw" / "cards_private.json").read_text(encoding="utf-8"))["cards"]
    return D.shuffled(D.pilot_items(cards), judge, "pilot"), [lock["boundary"]]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["G", "D", "H", "P"])
    ap.add_argument("--model", choices=list(D.MODELS), required=True)
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    guard_out(a.root)
    if a.phase == "P":
        phase_items(a.root, "P", a.model)                        # refuses before loading the model if the pilot is not scheduled
    e = G40.load(a.model)
    if a.phase == "G":
        phase_g(e, a.root)
    else:
        items, bs = phase_items(a.root, a.phase, a.model)
        run_phase(e, a.root, a.phase, items, bs)

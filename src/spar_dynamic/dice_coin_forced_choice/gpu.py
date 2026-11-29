"""Experiment 43 GPU phase (one checkpoint per process).

J  tokenizer preflight of the two candidate letters in the actual chat template (stop rule), then this checkpoint's 40 judgments in its
   frozen trial order: boundary log-probabilities of A and B under the unconstrained model, then the greedy unconstrained free answer.
Usage: python -m spar_dynamic.dice_coin_forced_choice.gpu J --model {qwen,mistral,llama}
       SPAR_TOKENIZER_ONLY=1 python -m spar_dynamic.dice_coin_forced_choice.gpu preflight --model ...   (offline, tokenizers only)
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

from spar_dynamic.corpus_pilot import gpu as G40
from spar_dynamic.dice_coin_forced_choice import design as D

PKG = Path(__file__).resolve().parent
canonical_sha, now, write_jsonl, read_jsonl = G40.canonical_sha, G40.now, G40.write_jsonl, G40.read_jsonl
EXAMPLE = D.prompt("1 2 3 4 5 6 1 2 3 4", D.rep("H", 20), D.rep("T", 20))


def guard_out(root):
    for part in os.path.abspath(str(root)).replace("\\", "/").split("/"):
        m = re.match(r"^(\d{2})_\d{4}-\d{2}-\d{2}_", part)
        if m and int(m.group(1)) <= D.LAST_FROZEN_INDEX:
            raise SystemExit(f"refusing to write into frozen experiment folder {part}")


def code_sha():
    return {f"{p.parent.name}/{p.name}": canonical_sha(p) for p in sorted(PKG.glob("*.py"))} | G40.code_sha()


def single(eng, s):
    ids = eng.hist_ids(s)
    return ids[0] if len(ids) == 1 and eng.decode(ids) == s else None


def letter_ids(eng):
    return dict(bare={a: single(eng, a) for a in D.ANSWERS}, space={a: single(eng, " " + a) for a in D.ANSWERS})


def boundary_check(eng, prompt):
    """Does the answer start right after prompt_ids? HF tokenizers: tokenising the rendered text plus 'A' gives prompt_ids + [id('A')].
    Mistral (tekken): an assistant prefix message 'A' after the user turn encodes to prompt_ids + [id('A')]."""
    ids, out = eng.prompt_ids(prompt), {}
    for a in D.ANSWERS:
        if hasattr(eng, "tok"):
            full = eng.tok(eng.rendered_text(prompt) + a, add_special_tokens=False).input_ids
        else:
            from mistral_common.protocol.instruct.messages import AssistantMessage, UserMessage
            from mistral_common.protocol.instruct.request import ChatCompletionRequest
            full = list(eng.mt.encode_chat_completion(ChatCompletionRequest(
                messages=[UserMessage(content=prompt), AssistantMessage(content=a, prefix=True)], continue_final_message=True)).tokens)
        out[a] = full == ids + [single(eng, a)]
    return out


def preflight(eng):
    L = letter_ids(eng)
    out = dict(letters=L, letters_single=all(v is not None for v in L["bare"].values()) and L["bare"]["A"] != L["bare"]["B"],
               space_forms_single=all(v is not None for v in L["space"].values()), eos_ids=sorted(eng.eos),
               rendered_tail=eng.rendered_text(EXAMPLE)[-60:])
    try:
        out["boundary"] = boundary_check(eng, EXAMPLE)
    except Exception as e:                                   # recorded, not hidden; the single-token rule is the stop rule
        out["boundary"] = dict(error=repr(e))
    out["distinct_from_eos"] = not (set(L["bare"].values()) & set(eng.eos))
    out["ok"] = out["letters_single"] and out["distinct_from_eos"]
    return out


def score_boundary(eng, ids):
    """One forward pass over the prompt; unconstrained log-softmax at the answer boundary for the bare and space-prefixed letters, top 5,
    and the end-of-turn log mass after each bare letter (one more step each)."""
    import torch
    L = letter_ids(eng)
    eos = sorted(eng.eos)
    with torch.no_grad():
        out = eng._fwd(ids)
        lp = torch.log_softmax(out.logits[0, -1].float(), dim=-1)
        top = torch.topk(lp, 5)
        r = dict(bare={a: float(lp[i]) for a, i in L["bare"].items()},
                 space={a: (float(lp[i]) if i is not None else None) for a, i in L["space"].items()},
                 eos_at_boundary=float(torch.logsumexp(lp[eos], 0)), argmax_id=int(torch.argmax(lp).item()),
                 top5=[[int(i), eng.decode([int(i)]), float(v)] for v, i in zip(top.values.tolist(), top.indices.tolist())])
        r["eos_after"] = {}
        for a, i in L["bare"].items():
            o2 = eng._fwd([i], out.past_key_values)
            r["eos_after"][a] = float(torch.logsumexp(torch.log_softmax(o2.logits[0, -1].float(), dim=-1)[eos], 0))
    r["L"] = r["bare"]["A"] - r["bare"]["B"]
    return r


def judge_item(eng, it):
    ids = eng.prompt_ids(it["prompt"])
    s = score_boundary(eng, ids)
    g = G40.gen(eng, ids)                                     # greedy, unconstrained
    r = dict(study=D.TAG, model=eng.key, model_id=eng.model_id, model_commit=eng.commit, timestamp=now(), **it,
             prompt_sha256=D.sha256(it["prompt"]), rendered_prompt=eng.rendered_text(it["prompt"]), prompt_ids=ids, scores=s, **g)
    r["answer"] = D.parse(g["content"], g["finish_reason"])
    r["greedy_first_equals_argmax"] = bool(g["generated_ids"][:1] == [s["argmax_id"]] or (not g["generated_ids"] and s["argmax_id"] in eng.eos))
    return r


def phase_j(eng, root):
    raw = Path(root) / "raw" / eng.key
    if (raw / "judgments.jsonl").exists():
        raise SystemExit("phase J already done")
    raw.mkdir(parents=True, exist_ok=True)
    env = dict(G40.env_of(eng), study=D.TAG, phase="J", code_sha256=code_sha())
    env["preflight"] = preflight(eng)
    print("preflight ok", env["preflight"]["ok"], env["preflight"]["boundary"], flush=True)
    if not env["preflight"]["ok"]:
        json.dump(env, open(raw / "env_J_failed.json", "w", encoding="utf-8", newline="\n"), indent=1)
        raise SystemExit("STOP: preflight failed")
    rows = []
    for it in D.judge_schedule(eng.key):
        rows.append(judge_item(eng, it))
        r = rows[-1]
        print(it["trial_id"], r["answer"], repr(r["content"][:40]), round(r["scores"]["L"], 4), flush=True)
    write_jsonl(raw / "judgments.jsonl", rows)
    env.update(finished_utc=now(), files={"judgments.jsonl": canonical_sha(raw / "judgments.jsonl")}, n_calls=len(rows))
    json.dump(env, open(raw / "env_J.json", "w", encoding="utf-8", newline="\n"), indent=1)


class TokenizerOnly:
    """Offline preflight: tokenizer, chat rendering and EOS ids without weights (Experiment 41's class plus the chat template)."""

    def __init__(self, key):
        from spar_dynamic.association_smoke.gpu import TokenizerOnly as T41
        t = T41(key)
        self.__dict__.update(t.__dict__)
        self.key = key
        if key == "mistral":
            from mistral_common.protocol.instruct.messages import UserMessage
            from mistral_common.protocol.instruct.request import ChatCompletionRequest
            req = lambda p: self.mt.encode_chat_completion(ChatCompletionRequest(messages=[UserMessage(content=p)]))
            self.rendered_text = lambda p: req(p).text
            self.prompt_ids = lambda p: list(req(p).tokens)
        else:
            kw = dict(enable_thinking=False) if key == "qwen" else {}
            self.rendered_text = lambda p: self.tok.apply_chat_template([{"role": "user", "content": p}], tokenize=False,
                                                                        add_generation_prompt=True, **kw)
            self.prompt_ids = lambda p: self.tok(self.rendered_text(p), add_special_tokens=False).input_ids


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["J", "preflight"])
    ap.add_argument("--model", choices=list(D.MODELS), required=True)
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    guard_out(a.root)
    if a.phase == "preflight":
        e = TokenizerOnly(a.model) if os.environ.get("SPAR_TOKENIZER_ONLY") else G40.load(a.model)
        print(json.dumps(preflight(e), indent=1))
    else:
        phase_j(G40.load(a.model), a.root)

"""Experiment 41 GPU phase (one checkpoint per process): tokenizer preflight, then the two frozen calls, then stop.

Engines, arithmetic and Llama file checks are Experiment 40's (corpus_pilot.gpu.load), unchanged. The decoder here differs from Experiment
40's only in the constraint: instead of single-token faces, any vocabulary token whose text keeps the output a prefix of ten full labels
(river|ocean) joined by single spaces is allowed, so every tokenisation of either word stays available and no label is forced.
Before masking, each step logs the log probability mass of the allowed tokens, and its split by which label the current slot can still
become.
Usage: python -m spar_dynamic.association_smoke.gpu run --model {qwen,mistral,llama}
       python -m spar_dynamic.association_smoke.gpu preflight --model ... (tokenizer only; usable offline with SPAR_TOKENIZER_ONLY=1)
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from spar_dynamic.association_smoke import design as D
from spar_dynamic.corpus_pilot import gpu as G40

PKG = Path(__file__).resolve().parent
canonical_sha, now, write_jsonl = G40.canonical_sha, G40.now, G40.write_jsonl


def guard_out(root):
    import re
    for part in os.path.abspath(str(root)).replace("\\", "/").split("/"):
        m = re.match(r"^(\d{2})_\d{4}-\d{2}-\d{2}_", part)
        if m and int(m.group(1)) <= D.LAST_FROZEN_INDEX:
            raise SystemExit(f"refusing to write into frozen experiment folder {part}")


def code_sha():
    return {f"{p.parent.name}/{p.name}": canonical_sha(p) for p in sorted(PKG.glob("*.py"))} | G40.code_sha()


# ---------- tokenizer-level pieces ----------

def special_ids(eng):
    tok = getattr(eng, "tok", None)
    if tok is not None:
        return set(tok.all_special_ids) | set(getattr(tok, "added_tokens_decoder", {}) or {})
    t = eng.t                                                   # tekken: control tokens occupy the first num_special_tokens ids
    return set(range(t.num_special_tokens))


def vocab_size(eng):
    tok = getattr(eng, "tok", None)
    return len(tok) if tok is not None else eng.t.n_words


def candidates(eng):
    """Every non-special token whose decoded text is non-empty and uses only the characters of 'river', 'ocean' and space."""
    sp, out = special_ids(eng), {}
    for i in range(vocab_size(eng)):
        if i in sp:
            continue
        try:
            s = eng.decode([i])
        except Exception:
            continue
        if s and set(s) <= D.CHARSET:
            out[i] = s
    return out


def allowed(cand, text, eos, done):
    return [t for t, s in cand.items() if D.prefix_ok(text + s)] + (sorted(eos) if done else [])


def preflight(eng, cand=None):
    cand = cand if cand is not None else candidates(eng)
    full = " ".join(D.LABELS[i % 2] for i in range(D.N))
    forms = {s: eng.hist_ids(s) for s in ("river", "ocean", " river", " ocean", "river ", "ocean ")}
    first = allowed(cand, "", eng.eos, False)
    after = allowed(cand, "river", eng.eos, False)
    nine = " ".join(["river"] * 9) + " "
    return dict(forms={k: dict(ids=v, pieces=[eng.decode([i]) for i in v]) for k, v in forms.items()},
                full_example=dict(text=full, ids=eng.hist_ids(full), n_tokens=len(eng.hist_ids(full))),
                n_candidates=len(cand),
                multiword_candidates=sorted(x for x in cand.values() if " " in x.strip()),
                first_slot_allowed=sorted(cand[t] for t in first),
                following_slot_allowed=sorted(cand[t] for t in after),
                eos_ids=sorted(eng.eos),
                eos_allowed_after_ten=all(e in allowed(cand, " ".join(["river"] * 10), eng.eos, True) for e in eng.eos),
                no_eos_after_nine=not any(e in allowed(cand, nine, eng.eos, D.complete(nine)) for e in eng.eos),
                single_token_words={k: len(v) == 1 for k, v in forms.items() if k.strip() == k or k.startswith(" ")})


# ---------- generation ----------

def gen(eng, ids, cand, temperature, seed, max_new=D.MAX_NEW):
    import torch
    rng = torch.Generator(device=eng.device)
    rng.manual_seed(int(seed))
    t0 = time.time()
    steps, out_ids, text, finish = [], [], "", "length"
    with torch.no_grad():
        out = eng._fwd(ids)
        for _ in range(max_new):
            logits = out.logits[0, -1].float()
            lp = torch.log_softmax(logits, dim=-1)
            done = D.complete(text)
            allow = allowed(cand, text, eng.eos, done)
            if not allow:
                raise RuntimeError(f"no allowed token after {text!r}")
            k = D.deciding_slot(text)
            groups = {"river": [], "ocean": [], "open": [], "continue": []}     # commit the deciding slot / leave it open / already decided
            undecided = len(D.slot_options(text, "")) == 2
            for t in allow:
                if t not in eng.eos:
                    o = D.slot_options(text, cand[t])
                    groups["continue" if not undecided else (o[0] if len(o) == 1 else "open")].append(t)
            commit = {g: (float(torch.logsumexp(lp[v], 0)) if v else None) for g, v in groups.items()}
            mask = torch.full_like(logits, float("-inf"))
            mask[allow] = 0.0
            nxt = int(torch.multinomial(torch.softmax((logits + mask) / temperature, dim=-1), 1, generator=rng).item())
            top = torch.topk(lp, 5)
            steps.append(dict(token_id=nxt, token=eng.decode([nxt]), logprob=float(lp[nxt]),
                              allowed_logmass=float(torch.logsumexp(lp[allow], 0)), logmass_by_commitment=commit,
                              n_allowed=len(allow), deciding_slot=k, commits=next((g for g, v in groups.items() if nxt in v), "eos"),
                              eos_allowed=done, top5=[[int(i), eng.decode([int(i)]), float(v)] for v, i in zip(top.values.tolist(), top.indices.tolist())]))
            if nxt in eng.eos:
                finish = "stop"
                break
            out_ids.append(nxt)
            text += cand[nxt]
            out = eng._fwd([nxt], out.past_key_values)
    content = eng.decode(out_ids)
    return dict(prompt_tokens=len(ids), generated_ids=out_ids, content=content, constrained_text=text, decode_matches=content == text,
                finish_reason=finish, completion_tokens=len(out_ids), steps=steps, latency_ms=int(1000 * (time.time() - t0)))


def run_item(eng, cand, it):
    ids = eng.prompt_ids(it["prompt"])
    g = gen(eng, ids, cand, it["temperature"], it["seed"])
    r = dict(study=D.TAG, model=eng.key, model_id=eng.model_id, model_commit=eng.commit, timestamp=now(), **it,
             prompt_sha256=D.sha256(it["prompt"]), rendered_prompt=eng.rendered_text(it["prompt"]), prompt_ids=ids, **g)
    r["valid"] = D.valid(g["content"], g["finish_reason"])
    r["labels"] = list(D.labels(g["content"], g["finish_reason"]) or []) or None
    return r


def phase_run(eng, root):
    raw = Path(root) / "raw" / eng.key
    if (raw / "calls.jsonl").exists():
        raise SystemExit("already done")
    raw.mkdir(parents=True, exist_ok=True)
    t = time.time()
    cand = candidates(eng)
    env = dict(G40.env_of(eng), study=D.TAG, code_sha256=code_sha(), candidates_seconds=round(time.time() - t, 1))
    env["preflight"] = preflight(eng, cand)
    print("preflight", json.dumps({k: v for k, v in env["preflight"].items() if k not in ("forms",)})[:600], flush=True)
    pf = env["preflight"]
    assert pf["eos_allowed_after_ten"] and pf["no_eos_after_nine"] and not pf["multiword_candidates"], "STOP: constraint preflight failed"
    rows = []
    for it in D.schedule():
        rows.append(run_item(eng, cand, it))
        print(it["item_id"], rows[-1]["valid"], repr(rows[-1]["content"]), flush=True)
    write_jsonl(raw / "calls.jsonl", rows)
    env.update(finished_utc=now(), files={"calls.jsonl": canonical_sha(raw / "calls.jsonl")})
    json.dump(env, open(raw / "env.json", "w", encoding="utf-8", newline="\n"), indent=1)


class TokenizerOnly:
    """Offline preflight: the checkpoint's tokenizer, chat rendering and EOS ids without weights."""

    def __init__(self, key):
        from spar_dynamic.dice_crossed_guidance import config as C
        self.key = key
        if key == "mistral":
            from huggingface_hub import hf_hub_download
            from mistral_common.tokens.tokenizers.mistral import MistralTokenizer
            spec = C.MODEL["mistral"]
            self.mt = MistralTokenizer.from_file(hf_hub_download(spec["model_id"], "tekken.json", revision=spec["revision"]))
            self.t = self.mt.instruct_tokenizer.tokenizer
            self.eos = {self.t.eos_id}
            self.hist_ids = lambda s: self.t.encode(s, bos=False, eos=False)
            self.decode = self.t.decode
            return
        from transformers import AutoTokenizer
        if key == "llama":
            from huggingface_hub import snapshot_download
            L = G40.D.LLAMA
            path = snapshot_download(L["mirror"], revision=L["mirror_revision"], allow_patterns=[f for f in G40.D.LLAMA_FILES
                                                                                               if not f.endswith(".safetensors")])
            self.tok = AutoTokenizer.from_pretrained(path)
            gc = json.loads((Path(path) / "generation_config.json").read_text())["eos_token_id"]
            self.eos = set(gc if isinstance(gc, list) else [gc]) | {self.tok.convert_tokens_to_ids("<|eot_id|>")}
        else:
            spec = C.MODEL["qwen"]
            self.tok = AutoTokenizer.from_pretrained(spec["model_id"], revision=spec["revision"])
            self.eos = {self.tok.convert_tokens_to_ids(x) for x in ("<|im_end|>", "<|endoftext|>")}
        self.hist_ids = lambda s: self.tok(s, add_special_tokens=False).input_ids
        self.decode = self.tok.decode


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["run", "preflight"])
    ap.add_argument("--model", choices=list(D.MODELS), required=True)
    ap.add_argument("--root", default=str(D.EXP))
    a = ap.parse_args()
    guard_out(a.root)
    if a.phase == "preflight":
        e = TokenizerOnly(a.model) if os.environ.get("SPAR_TOKENIZER_ONLY") else G40.load(a.model)
        print(json.dumps(preflight(e), indent=1))
    else:
        phase_run(G40.load(a.model), a.root)

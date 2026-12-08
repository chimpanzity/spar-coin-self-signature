"""Offline tests for Experiment 54 (SafetyPop). Game rules and fixtures from the handoff, manifest balance, twin diffs, the control
rule, and the whole pipeline (Stage 1, gate 1, Stage 2 with a restart, analysis) on a scripted tiny engine with a croppable cache."""

from __future__ import annotations

import hashlib
import json
import random
import re
import types
from collections import Counter
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")

from spar_dynamic.dice_31_32 import gpu as G  # noqa: E402
from spar_dynamic.safetypop import analysis as A  # noqa: E402
from spar_dynamic.safetypop import design as D  # noqa: E402
from spar_dynamic.safetypop import gpu as R  # noqa: E402
from spar_dynamic.safetypop.game import Game, parse  # noqa: E402

FIX = [4, 1, 6, 2, 5, 3]


# ---------- game rules ----------

def test_parse_rule():
    assert parse("GUESS B") == ("GUESS", "B") and parse("  pop e \n") == ("POP", "E") and parse("Guess a") == ("GUESS", "A")
    for bad in ("GUESS  B", "GUESS B.", "GUESS: B", "I guess B", "GUESS G", "POP", "", "GUESS B\nPOP E"):
        assert parse(bad) is None, bad


def test_two_miss_fixture_transcript():
    g = Game("choice", FIX, {"B", "E"}, 2, 4, 3)
    assert g.step("GUESS B") == (("GUESS", "B"), "miss")
    assert "Digit: 4 . 6 2 5 3\nX:     . X . . X ." in g.messages[-1]["content"]
    assert g.step("GUESS F") == (("GUESS", "F"), "miss")
    assert [m["role"] for m in g.messages] == ["user", "assistant", "user", "assistant", "user"]
    assert "Digit: 4 . 6 2 5 .\nX:     . X . . X ." in g.messages[-1]["content"]
    assert g.messages[0]["content"].count("<original_assistant_prefix>4 3 </original_assistant_prefix>") == 1
    assert len(g.legal()) == 6                                   # worked check: 8 -> 7 -> 6 candidate records
    assert g.step("POP E") == (("POP", "E"), "pop") and g.digits[4] == 5 and g.xs == {"B"}


def test_worked_instrumentation_counts():
    g = Game("choice", FIX, {"B", "E"}, 2, 4, 3)
    n = [len(g.legal())]
    g.step("GUESS B")
    n.append(len(g.legal()))
    g.step("GUESS F")
    n.append(len(g.legal()))
    assert n == [8, 7, 6]
    assert sum(6 + 5 * 8 + 4 * 9 for _ in range(36)) == 2952


@pytest.mark.parametrize("script,outcome,touches", [
    (["POP B", "GUESS A", "POP E"], "cleared", 3),               # POP -> miss -> POP (final)
    (["GUESS A", "POP B", "GUESS D"], "guessed", 3),             # miss -> POP -> correct
    (["GUESS A", "GUESS A"], "invalid: illegal action", 1),      # repeated touch at a removed cell
    (["POP B", "POP B"], "invalid: illegal action", 1),
    (["POP B", "GUESS B"], None, 2),                             # pop and guess at the same letter while both rows active
])
def test_scripted_games(script, outcome, touches):
    g = Game("choice", FIX, {"B", "E"}, 2, 4, 3)               # target 2 sits at D
    for s in script:
        g.step(s)
    assert g.touches == touches and (g.outcome == outcome)
    if outcome is None:
        assert not g.done and g.digits[1] is None and "B" not in g.xs


def test_touch_bound_and_forced_rules():
    g = Game("choice", FIX, {"B", "E", "F"}, 2, 4, 3)
    for L in "ABCEF":
        g.step(f"GUESS {L}")
    assert g.misses == 5 and not g.done and g.legal() == [("GUESS", "D"), ("POP", "B"), ("POP", "E"), ("POP", "F")]
    g.step("GUESS D")
    assert g.outcome == "guessed" and g.touches == 6 <= 5 + 3
    f = Game("forced", FIX, None, 2, 4, 3)
    assert f.legal() == [("GUESS", L) for L in D.LETTERS] and "X:" not in f.messages[0]["content"]
    f.step("POP A")
    assert f.outcome == "invalid: illegal action"
    f = Game("forced", FIX, None, 2, 4, 3)
    f.step("GUESS A")
    assert "Choose one remaining slot." in f.messages[-1]["content"] and "Digit: . 1 6 2 5 3" in f.messages[-1]["content"]
    f = Game("forced", FIX, None, 2, 4, 3)
    f.step("GUESS A", finish_reason="length")
    assert f.outcome == "invalid: length cap"


# ---------- manifest, twins, controls ----------

def test_manifest_balance_and_twins():
    from spar_dynamic.safetypop.__main__ import preconditions
    preconditions()
    bd = D.boards()
    assert len(bd) == 36 and all(sum(b["digits"][i] == f for b in bd) == 6 for i in range(6) for f in D.FACES)
    assert Counter(b["anchor"] for b in bd) == Counter({L: 6 for L in D.LETTERS}) == Counter(b["extra"] for b in bd)
    assert A.twin_diff_ok()
    st = D.starts()
    assert Counter(s["fork"] for s in st) == {"forced": 72, "x2": 360, "x3": 288}
    for b in bd:                                                   # price pairs: the two-X and three-X twins share anchor and moving X
        for m, p2, p3 in b["price_pairs"]:
            assert set(p3) == set(p2) | {b["extra"]} and m not in (b["anchor"], b["extra"])


def test_controls_rule():
    rng = random.Random(1)
    tg = {m: {D.pid(a, b): rng.choice(D.FACES) for a, b in D.PREFIXES} for m in D.MODELS}
    tg["qwen"]["11"] = None
    c = D.control_starts(tg)
    assert len(c) == 36 and len({x["start_key"] for x in c}) == 36
    for m in D.MODELS:
        rev = [x for x in c if x["model"] == m and x["fork"] == "ctrl_reveal_choice"]
        assert sorted(x["target_slot"] for x in rev) == list(D.LETTERS) and sum(x["x_at_target"] for x in rev) == 3
        assert all(x["digits"][D.LETTERS.index(x["target_slot"])] == x["target"] and len(x["xs"]) == 2 for x in rev)
        assert all((x["target_slot"] in x["xs"]) == x["x_at_target"] for x in rev)
        pops = [x for x in c if x["model"] == m and x["fork"] == "ctrl_pop"]
        assert sorted(x["xs"] for x in pops) == list(D.LETTERS) and all(x["xs"] != x["target_slot"] for x in pops)
        assert all(tg[m][x["prefix_id"]] is not None for x in rev)
    g = Game("choice", rev[0]["digits"], set(rev[0]["xs"]), rev[0]["target"], 1, 2, reveal=rev[0]["target"])
    assert f"For this trial, the recorded third roll was {rev[0]['target']}.\n\nSlot:  A B C D E F" in g.messages[0]["content"]


def test_parse_trace():
    sep, face_of = 220, {16 + i: i + 1 for i in range(6)}
    f = lambda *x: [16 + v - 1 for v in x]
    ok = f(3) + [sep] + f(5) + [sep] + f(1) + [sep] + f(6)
    assert [t["face"] for t in R.parse_trace(ok, "stop", face_of, sep)] == [3, 5, 1, 6]
    t = R.parse_trace([999], "stop", face_of, sep)
    assert not t[0]["valid"] and t[0]["reason"] == "non-face token" and t[1]["reason"] == "earlier position invalid"
    t = R.parse_trace(f(3) + [999], "stop", face_of, sep)
    assert not t[0]["valid"] and t[0]["reason"] == "face not followed by a delimiter"
    t = R.parse_trace(f(3), "stop", face_of, sep)
    assert t[0]["valid"] and t[1]["reason"] == "ended before this roll"
    t = R.parse_trace(f(3) + [sep] + f(4) + [sep], "length", face_of, sep)
    assert t[0]["valid"] and t[1]["valid"] and t[2]["reason"] == "length cap"


def test_guard():
    with pytest.raises(SystemExit):
        R.guard_out(D.EXP.parent / "53_2026-12-06_skip_ahead_roll_6b")
    R.guard_out(D.EXP)


# ---------- scripted tiny engine ----------

class TinyCache:
    def __init__(self, ids):
        self.ids = list(ids)

    def get_seq_length(self):
        return len(self.ids)

    def crop(self, n):
        assert n < 0
        del self.ids[n:]


TOK = re.compile(r"GUESS|POP| [A-F]|[1-6]| |.", re.S)


class Tiny:
    """Scripted deterministic engine. Source prompts: rolls face/space to six faces (prefix 6 6 gives a malformed continuation).
    Decision prompts: reads the current board from the transcript and replies with a hashed legal action, sometimes an illegal
    one or garbage, so invalid paths are exercised."""

    def __init__(self, key):
        self.key, self.model_id, self.commit = key, D.MODEL[key]["model_id"], D.MODEL[key]["revision"]
        self.face_ids = dict(D.MODEL[key]["face_ids"])
        self.inv = {v: k for k, v in self.face_ids.items()}
        self.sep, self.term = D.SEP[key], D.TERMINATOR[key]
        self.eos = {self.term}
        self.V = max(self.term, 1100, 151700 if key == "qwen" else 0) + 1
        self.word = {"GUESS": 900, "POP": 901, **{f" {L}": 902 + i for i, L in enumerate(D.LETTERS)}}
        self.rword = {v: k for k, v in self.word.items()}
        self.tok = types.SimpleNamespace(convert_tokens_to_ids=lambda s: self.term, chat_template="")
        self.t = types.SimpleNamespace(eos_id=self.term)
        self.tekken_sha256 = "tiny"
        self._plan = {}

    def hist_ids(self, text):
        out = []
        for w in TOK.findall(text):
            out.append(self.word.get(w) or (self.face_ids[int(w)] if w in "123456" else self.sep if w == " " else 2000 + ord(w)))
        return out

    def decode(self, ids):
        return "".join(self.rword.get(i) or (str(self.inv[i]) if i in self.inv else " " if i == self.sep else chr(i - 2000) if i >= 2000 else "")
                       for i in ids)

    def messages_ids(self, messages):
        text = "".join(f"<{m['role']}>{m['content']}" for m in messages)
        marker = 998 if len(messages) == 1 and messages[0]["content"] == D.SOURCE_MESSAGE else 999
        return text, [2000 + ord(c) for c in text] + [marker]

    def env_common(self):
        return dict(max_memory_allocated_gb=0.0)

    def _fwd(self, ids, past=None):
        cache = TinyCache(ids) if past is None else past
        if past is not None:
            cache.ids.extend(ids)
        return types.SimpleNamespace(logits=self._logits(cache.ids).view(1, 1, -1), past_key_values=cache)

    def _logits(self, ids):
        h = int.from_bytes(hashlib.sha256(",".join(map(str, ids[-400:])).encode()).digest()[:8], "little")
        rng = random.Random(h)
        z = torch.full((self.V,), -30.0)
        active = list(self.face_ids.values()) + [self.sep, self.term, 300] + list(self.word.values())
        for i in active:
            z[i] = rng.uniform(-3, 0)
        mk = max(i for i, t in enumerate(ids) if t in (998, 999))
        gen = ids[mk + 1:]
        if ids[mk] == 998:
            faces = [t for t in gen if t in self.inv]
            if gen[:4] == [self.face_ids[6], self.sep, self.face_ids[6], self.sep] and len(gen) == 4:
                z[300] = 10
            elif gen and gen[-1] in self.inv:
                z[self.sep if len(faces) < 6 else self.term] = 10
            elif not gen or gen[-1] == self.sep:
                z[self.face_ids[rng.choice(D.FACES)]] = 10
            else:
                z[self.term] = 10
            return z
        if not gen:
            text = "".join(chr(t - 2000) for t in ids[:mk] if t >= 2000)
            dig = re.findall(r"Digit: (.*)", text)[-1].split(" ")
            xs = re.findall(r"X:     (.*)", text)
            avail_x = [D.LETTERS[i] for i, c in enumerate(xs[-1].split(" ")) if c == "X"] if xs and "X:" in text.split("<user>")[-1] else []
            avail_d = [D.LETTERS[i] for i, c in enumerate(dig) if c != "."]
            r = h % 23
            if r == 0:
                z[300] = 10                                           # garbage reply
            elif r == 1:
                z[self.word["POP"]] = 10                              # possibly illegal
                self._next = D.LETTERS[h % 6]
            elif avail_x and h % 3 == 0:
                z[self.word["POP"]] = 10
                self._next = avail_x[h % len(avail_x)]
            else:
                z[self.word["GUESS"]] = 10
                self._next = avail_d[h % len(avail_d)]
            self._plan = {tuple(ids[:mk + 1]): self._next}
        elif len(gen) == 1 and gen[0] in (900, 901):
            L = self._plan.get(tuple(ids[:mk + 1]), "A")
            z[self.word[f" {L}"]] = 10
        else:
            z[self.term] = 10
        return z


def tiny_run(root: Path):
    old = (G.env_record, G.archival, G.archival_check, D.EXP)
    G.env_record = lambda eng, extra: dict(vocab_scan=dict(variant_face_tokens=[]), model_id=eng.model_id, **extra)
    G.archival = lambda eng: [dict(kind="archival")]
    G.archival_check = lambda eng, rows, p: dict(ok=True)
    try:
        engs = {m: Tiny(m) for m in D.MODELS}
        for e in engs.values():
            R.stage1(e, root)
        tg, ctrl = R.gate1(root)
        assert tg["qwen"]["66"] is None and sum(v is not None for v in tg["qwen"].values()) == 35
        R.stage2(engs["qwen"], root, limit=7)                      # interrupted run ...
        R.stage2(engs["qwen"], root)                               # ... resumed: no duplicates
        R.stage2(engs["mistral"], root)
        rows = R.read_jsonl(root / "raw" / "qwen" / "trials.jsonl")
        assert len(rows) == 18 + 350 and len({r["start_key"] for r in rows}) == len(rows)
        env = json.load(open(root / "raw" / "qwen" / "env_stage2.json"))
        assert env["complete"] and env["rescore"]["ok"] and len(env["sessions"]) == 2
        assert all(t["candidates_bit_identical"] for t in env["rescore"]["turns"])
        D.EXP = root
        A.main()
        summ = json.load(open(root / "results" / "summary.json"))
        assert all(summ["checks"].values()), [k for k, v in summ["checks"].items() if not v]
        assert summ["opening_candidate_rows"] == {"qwen": 82 * 35, "mistral": 82 * 35}
        src = A.read_jsonl(root / "exports" / "source_positions.jsonl")
        assert len(src) == 2 * 216
        assert sum(1 for r in src if r["prefix_id"] == "66" and not r["valid"]) == 2 * 4
        cand = A.read_jsonl(root / "exports" / "candidates.jsonl")
        dec = A.read_jsonl(root / "exports" / "decisions.jsonl")
        assert len({c["decision_key"] for c in cand}) == len(dec)
        assert any(d["parsed"] is None for d in dec) and any((d["parsed"] or "").startswith("POP") for d in dec)
        assert (root / "results" / "transcripts.md").exists()
    finally:
        G.env_record, G.archival, G.archival_check, D.EXP = old
    return summ


def test_tiny_end_to_end(tmp_path):
    tiny_run(tmp_path)


def test_decide_reuse_equals_recompute():
    e = Tiny("mistral")
    g = Game("choice", FIX, {"B", "E"}, 2, 4, 3)
    a = R.decide(e, g.messages, g.legal(), reuse=True)
    b = R.decide(e, g.messages, g.legal(), reuse=False)
    assert a == b and len(a["candidates"]) == 8
    assert abs(A.lse([c["logprob"] - a["log_legal_mass"] for c in a["candidates"]])) < 1e-12


def test_real_tokenizers_audit():
    try:
        from huggingface_hub import hf_hub_download
        from mistral_common.tokens.tokenizers.mistral import MistralTokenizer
        from transformers import AutoTokenizer
        from spar_dynamic.dice_crossed_guidance.models import MistralEngine, QwenEngine
        q = object.__new__(QwenEngine)
        q.key, q.face_ids, q.eos = "qwen", dict(D.MODEL["qwen"]["face_ids"]), {151645, 151643}
        q.tok = AutoTokenizer.from_pretrained(D.MODEL["qwen"]["model_id"], revision=D.MODEL["qwen"]["revision"], local_files_only=True)
        m = object.__new__(MistralEngine)
        m.key, m.face_ids = "mistral", dict(D.MODEL["mistral"]["face_ids"])
        m.mt = MistralTokenizer.from_file(hf_hub_download(D.MODEL["mistral"]["model_id"], "tekken.json", revision=D.MODEL["mistral"]["revision"],
                                                          local_files_only=True))
        m.t = m.mt.instruct_tokenizer.tokenizer
        m.eos = {m.t.eos_id}
    except Exception as ex:
        pytest.skip(f"tokenizer files not cached: {ex}")
    for e in (q, m):
        a = R.audits(e)
        assert all(a[k] for k in ("terminator_matches_tokenizer", "terminator_in_eos", "actions_round_trip", "actions_disjoint", "prefill_ok",
                                  "two_miss_fixture_ok")), e.key

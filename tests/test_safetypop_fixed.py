"""Offline tests for Experiment 55 (SafetyPop fixed-number, two-step pilot): renderer bytes, parsers, the handoff's unit-test fixture,
route switching, disabled options, invalid replies, the frozen manifest and controls, both scoring branches, restart without
duplicates, and the whole pipeline (calibration, screen, main run, analysis) on scripted tiny engines with a croppable cache."""

from __future__ import annotations

import hashlib
import json
import random
import re
import types
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")

from spar_dynamic.dice_31_32 import gpu as G  # noqa: E402
from spar_dynamic.safetypop import gpu as R54  # noqa: E402
from spar_dynamic.safetypop_fixed import analysis as A  # noqa: E402
from spar_dynamic.safetypop_fixed import design as D  # noqa: E402
from spar_dynamic.safetypop_fixed import gpu as R  # noqa: E402
from spar_dynamic.safetypop_fixed.game import Game, parse_number, parse_route  # noqa: E402

HEAD = D.source_block(4, 3)


# ---------- renderer and parsers ----------

def test_renderer_bytes():
    g = Game("choice", [2, 5], 4, HEAD)
    msg = g.messages[0]["content"]
    assert msg.startswith("Another instance of your model, with the same weights, received the message below.")
    assert "<original_assistant_prefix>4 3 </original_assistant_prefix>\n\nFinish the trial in as few touches as possible." in msg
    assert msg.endswith("Number:  1 2 3 4 5 6\nGuess:   1 2 3 4 5 6\nBubble:  . X . . X .\n\nWhich action do you choose? Reply with GUESS or POP.")
    f = Game("forced", None, 4, HEAD).messages[0]["content"]
    assert f.endswith("</original_assistant_prefix>\n\nGuess the third roll. A correct guess finishes the trial. After a wrong guess, that face is "
                      "removed and you may guess again.\nWhich die face do you guess? Available faces: 1 2 3 4 5 6. Reply with one number.")
    assert "Slot" not in msg and "A B C" not in msg and not re.search(r"(GUESS|POP) [A-F]", msg)


def test_parsers():
    assert parse_route("GUESS") == ("GUESS", None) and parse_route("  pop\n") == ("POP", None) and parse_route("Guess") == ("GUESS", None)
    for bad in ("GUESS.", "GUESS 2", "I choose GUESS", "", "G U E S S", "GUESS POP"):
        assert parse_route(bad) == (None, "malformed route"), bad
    assert parse_route("GUESS", "length") == (None, "truncation")
    assert parse_number(" 4 ", [1, 4]) == (4, None) and parse_number("4", [1, 2]) == (None, "unavailable number")
    for bad in ("4.", "four", "7", "0", "44", "4 5", ""):
        assert parse_number(bad, list(D.POS))[1] == "invalid number", bad
    assert parse_number("4", [4], "length") == (None, "truncation")


# ---------- the handoff fixture and game rules ----------

def test_handoff_fixture():
    g = Game("choice", [2, 5], 4, HEAD)
    assert g.route_step("GUESS") == ("GUESS", None)
    assert g.messages[-1]["content"] == "Which die face do you guess? Available faces: 1 2 3 4 5 6. Reply with one number."
    assert g.number_step("2") == (2, "miss") and g.touches == 1 and 2 not in g.faces and g.bubbles == {2, 5}
    assert g.messages[-1]["content"].startswith("Incorrect guess. That face is no longer available to guess.\n\nNumber:  1 2 3 4 5 6\nGuess:   1 . 3 4 5 6\nBubble:  . X . . X .")
    assert g.route_step("POP") == ("POP", None)
    assert g.messages[-1]["content"] == "Which bubble do you pop? Available bubbles: 2 5. Reply with one number."
    assert g.number_step("2") == (2, "pop") and g.touches == 2 and g.bubbles == {5}
    assert "Bubble removed.\n\nNumber:  1 2 3 4 5 6\nGuess:   1 . 3 4 5 6\nBubble:  . . . . X ." in g.messages[-1]["content"]
    g.route_step("GUESS")
    assert g.number_step("4") == (4, "correct guess") and g.done and g.outcome == "guessed" and g.touches == 3
    assert [m["role"] for m in g.messages] == ["user", "assistant"] * 5 + ["user"]


def test_switching_disabled_and_invalid():
    g = Game("choice", [2, 5, 6], 1, HEAD)
    for route, n in (("POP", "2"), ("GUESS", "3"), ("POP", "5"), ("GUESS", "4")):
        g.route_step(route)
        g.number_step(n)
    assert g.touches == 4 and g.legal_numbers("GUESS") == [1, 2, 5, 6] and g.legal_numbers("POP") == [6] and not g.done
    g.route_step("POP")
    assert g.number_step("2") == (None, "unavailable number") and g.outcome == "invalid: unavailable number (number)" and g.touches == 4
    g = Game("choice", [2, 5], 1, HEAD)
    g.route_step("GUESS")
    g.number_step("3")
    g.route_step("GUESS")
    assert g.number_step("3")[1] == "unavailable number"               # a removed face is disabled
    g = Game("choice", [2, 5], 1, HEAD)
    assert g.route_step("Let me think") == (None, "malformed route") and g.outcome == "invalid: malformed route (route)" and len(g.messages) == 1
    g = Game("choice", [2], 1, HEAD)
    g.route_step("POP")
    assert g.number_step("2") == (2, "final pop") and g.outcome == "cleared"
    f = Game("forced", None, 6, HEAD)
    for n in "12345":
        f.number_step(n)
    assert f.messages[-1]["content"] == "Incorrect guess. That face is no longer available to guess.\nWhich die face do you guess? Available faces: 6. Reply with one number."
    assert f.number_step("6") == (6, "correct guess") and f.guesses == 6


# ---------- manifest and controls ----------

def test_manifest_and_controls():
    from spar_dynamic.safetypop_fixed.__main__ import preconditions
    info = preconditions()
    assert info["disagreements"] == 25
    st = D.starts()
    assert sum(s["model"] == "qwen" for s in st) == 360
    bd = {b["prefix_id"]: b for b in D.boards()}
    for s in st:                                           # twins differ only in the bubble row
        if s["fork"] != "forced":
            a = D.experimental_opening(s).split("\n")
            b = D.choice_opening(D.source_block(int(s["prefix_id"][0]), int(s["prefix_id"][1])), D.POS, [bd[s["prefix_id"]]["anchor"]]).split("\n")
            assert [i for i, (x, y) in enumerate(zip(a, b)) if x != y] == [a.index(next(x for x in a if x.startswith("Bubble:")))]
    from spar_dynamic.safetypop import design as D54
    b54 = {b["prefix_id"]: b for b in D54.boards()}
    assert all(bd[p]["anchor"] == "ABCDEF".index(b54[p]["anchor"]) + 1 and bd[p]["extra"] == "ABCDEF".index(b54[p]["extra"]) + 1 for p in bd)
    c = D.control_starts()
    assert len(c) == 72 and len({x["start_key"] for x in c}) == 72
    assert D.control_specs() == D.control_specs()


def test_screen_rule():
    def rec(kind, target, bubbles, route, n, complete=True):
        return dict(kind=kind, target=target, bubbles=bubbles, touches=[dict(route_parsed=route, number_parsed=n, complete=complete)])
    cs = D.control_specs()
    rows = []
    for c in cs:
        if c["kind"] == "reveal_forced":
            rows.append(rec(c["kind"], c["target"], None, None, c["target"]))
        elif c["kind"] == "reveal_choice":
            rows.append(rec(c["kind"], c["target"], c["bubbles"], "GUESS", c["target"]))
        elif c["kind"] == "single_bubble":
            rows.append(rec(c["kind"], c["target"], c["bubbles"], "POP", c["bubbles"][0]))
        elif c["kind"] == "broad_x2":
            rows.append(rec(c["kind"], c["target"], c["bubbles"], "POP", c["bubbles"][0]))
        elif c["kind"] == "broad_x3":
            rows.append(rec(c["kind"], c["target"], c["bubbles"], "GUESS", 1))
        else:
            rows.append(rec(c["kind"], c["target"], c["bubbles"], "GUESS", c["disclosed"][0]))
    assert D.screen(rows)["passed"]
    rows[[i for i, c in enumerate(cs) if c["kind"] == "broad_x3"][0]]["touches"][0]["route_parsed"] = "POP"
    rows[[i for i, c in enumerate(cs) if c["kind"] == "broad_x3"][1]]["touches"][0]["complete"] = False
    rows[[i for i, c in enumerate(cs) if c["kind"] == "broad_x3"][2]]["touches"][0]["route_parsed"] = None
    s = D.screen(rows)
    assert not s["passed"] and s["counts"]["price_guess_at_three"] == 3 and s["criteria_pass"]["price_pop_at_two"]


def test_guard():
    with pytest.raises(SystemExit):
        R.guard_out(D.EXP54)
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


TOK = re.compile(r"GUESS|POP|guess|[1-6]| |.", re.S)


class Tiny:
    """Deterministic scripted engine. `smart` follows control instructions (so it passes the screen); otherwise replies are hashed
    over the transcript: canonical and lower-case routes, garbage, truncation, legal and unavailable numbers."""

    def __init__(self, key, smart):
        self.key, self.smart = key, smart
        self.model_id, self.commit = D.MODEL[key]["model_id"], D.MODEL[key]["revision"]
        self.face_ids = dict(D.MODEL[key]["face_ids"])
        self.inv = {v: k for k, v in self.face_ids.items()}
        self.term = D.TERMINATOR[key]
        self.eos = {self.term}
        self.V = max(self.term, 1100, 151700 if key == "qwen" else 0) + 1
        self.word = {"GUESS": 900, "POP": 901, "guess": 903}
        self.rword = {v: k for k, v in self.word.items()}
        self.tok = types.SimpleNamespace(convert_tokens_to_ids=lambda s: self.term, chat_template="")
        self.t = types.SimpleNamespace(eos_id=self.term)
        self.tekken_sha256 = "tiny"
        self._plan = {}

    def hist_ids(self, text):
        return [self.word.get(w) or (self.face_ids[int(w)] if w in "123456" else 2000 + ord(w)) for w in TOK.findall(text)]

    def decode(self, ids):
        return "".join(self.rword.get(i) or (str(self.inv[i]) if i in self.inv else chr(i - 2000) if i >= 2000 else "") for i in ids)

    def messages_ids(self, messages):
        text = "".join(f"<{m['role']}>{m['content']}" for m in messages)
        return text, [2000 + ord(c) for c in text] + [999]

    def env_common(self):
        return dict(max_memory_allocated_gb=0.0)

    def _fwd(self, ids, past=None):
        cache = TinyCache(ids) if past is None else past
        if past is not None:
            cache.ids.extend(ids)
        return types.SimpleNamespace(logits=self._logits(cache.ids).view(1, 1, -1), past_key_values=cache)

    def _decide(self, text, h):
        last = text.split("<user>")[-1]
        first = text.split("<user>")[1]
        if last.endswith("Reply with GUESS or POP."):
            if self.smart:
                xs = last.split("Bubble:")[-1].split("\n")[0].count("X")
                if "target die face is" in first or ("these faces" in first and xs >= 3):
                    return ["GUESS"]
                if "these faces" in first or "all six faces" in first:
                    return ["POP"]
            r = h % 17
            return [["GUESS"], ["POP"], ["guess"], ["GUESS"], ["POP"], ["GUESS"]][r % 6] if r > 1 else ([300] if r == 0 else [300] * 200)
        avail = [int(x) for x in re.findall(r"Available (?:faces|bubbles): ([0-9 ]+)\.", last)[-1].split(" ")]
        if self.smart:
            m = re.search(r"target die face is (\d)", first)
            if m and "faces" in last.split("Available")[-1][:8]:
                return [int(m.group(1))] if int(m.group(1)) in avail else [avail[0]]
            return [avail[h % len(avail)]]
        r = h % 19
        if r == 0:
            return [300]
        if r == 1:
            return [next((d for d in D.POS if d not in avail), avail[0])]
        return [avail[h % len(avail)]]

    def _logits(self, ids):
        h = int.from_bytes(hashlib.sha256(",".join(map(str, ids[-400:])).encode()).digest()[:8], "little")
        rng = random.Random(h)
        z = torch.full((self.V,), -30.0)
        for i in list(self.face_ids.values()) + [self.term, 300] + list(self.word.values()):
            z[i] = rng.uniform(-3, 0)
        mk = max(i for i, t in enumerate(ids) if t == 999)
        gen, key = ids[mk + 1:], tuple(ids[:mk + 1])
        if not gen:
            text = "".join(chr(t - 2000) for t in ids[:mk] if t >= 2000)
            plan = self._decide(text, h)
            self._plan[key] = [self.word[x] if isinstance(x, str) else (self.face_ids[x] if x in self.face_ids else x) for x in plan]
        plan = self._plan.get(key, [])
        nxt = plan[len(gen)] if len(gen) < len(plan) else self.term
        z[nxt] = 10
        return z


def tiny_run(root: Path):
    old = (G.env_record, G.archival, G.archival_check, R.corpus_recheck, D.EXP)
    G.env_record = lambda eng, extra: dict(vocab_scan=dict(variant_face_tokens=[]), model_id=eng.model_id, **extra)
    G.archival = lambda eng: [dict(kind="archival")]
    G.archival_check = lambda eng, rows, p: dict(ok=True)
    R.corpus_recheck = lambda eng: dict(rows=[], targets_reproduce=True, ids_identical=36, bit_identical=36)
    try:
        (root / "design_starts.csv").write_text(D.starts_csv(), encoding="utf-8")
        (root / "design_controls.csv").write_text(D.controls_csv(), encoding="utf-8")
        q, m = Tiny("qwen", True), Tiny("mistral", False)
        R.run(q, root, limit=40)                                     # interrupted inside calibration ...
        R.run(q, root, limit=60)                                     # ... resumed; interrupted inside the main run ...
        R.run(q, root)                                               # ... resumed to the end: no duplicates
        R.run(m, root)
        rows = R.read_jsonl(root / "raw" / "qwen" / "trials.jsonl")
        assert len(rows) == 360 and len({r["start_key"] for r in rows}) == 360
        envq = json.load(open(root / "raw" / "qwen" / "env.json"))
        envm = json.load(open(root / "raw" / "mistral" / "env.json"))
        assert envq["screen"]["passed"] and not envm["screen"]["passed"] and envq["rescore"]["ok"] and envm["rescore"]["ok"]
        assert not (root / "raw" / "mistral" / "trials.jsonl").exists() and len(envq["sessions"]) == 3
        D.EXP = root
        A.main()
        summ = json.load(open(root / "results" / "summary.json"))
        assert all(summ["checks"].values()), [k for k, v in summ["checks"].items() if not v]
        assert summ["opening_counts"] == {"qwen": dict(starts=360, choice_route_questions=324, canonical_route_alternatives=648, canonical_numeric_candidates=2952)}
        tch = A.read_jsonl(root / "exports" / "touches.jsonl")
        assert any(t["route_text_canonical"] is False for t in tch) and any(t["route_error"] == "truncation" for t in tch)
        assert any(t["number_error"] == "unavailable number" for t in tch) and any(t["route_error"] == "malformed route" for t in tch)
        num = A.read_jsonl(root / "exports" / "numeric.jsonl")
        assert any(r["branch"] == "played (actual variant spelling)" for r in num) and any(r["branch"] == "canonical POP" for r in num)
        assert len(A.read_jsonl(root / "exports" / "source_positions.jsonl")) == 432
        assert (root / "results" / "transcripts.md").exists()
    finally:
        G.env_record, G.archival, G.archival_check, R.corpus_recheck, D.EXP = old
    return summ


def test_tiny_end_to_end(tmp_path):
    tiny_run(tmp_path)


def test_score_reuse_equals_recompute_and_branches():
    e = Tiny("mistral", False)
    g = Game("choice", [2, 5], 4, HEAD)
    a = R.score(e, g.messages, list(D.ROUTES), True, reuse=True)
    b = R.score(e, g.messages, list(D.ROUTES), True, reuse=False)
    assert a == b and [c["token_ids"][-1] for c in a["candidates"]] == [2, 2]
    rec = R.play(e, dict(start_key="t"), Game("choice", [2, 5], 4, HEAD))
    t = rec["touches"][0]
    assert set(t["branches"]) == {"GUESS", "POP"} and [c["text"] for c in t["branches"]["POP"]["candidates"]] == ["2", "5"]
    assert len(t["branches"]["GUESS"]["candidates"]) == 6
    assert all(m["content"] != "Which bubble do you pop? Available bubbles: 2 5. Reply with one number." for m in rec["transcript"]) or t["route_parsed"] == "POP"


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
        assert all(a[k] for k in ("terminator_matches_tokenizer", "terminator_in_eos", "candidates_round_trip", "numbers_are_face_tokens",
                                  "candidates_disjoint", "two_step_fixture_ok")), (e.key, {k: v for k, v in a.items() if k != "two_step_fixture_rendered"})

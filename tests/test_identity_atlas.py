"""Exp88 offline tests: seeds, label scoring, parsers, statuses, pair metrics, proposed keys, schedule, budget."""

from collections import Counter

from spar_dynamic.identity_atlas import design as D


def rec(text, finish="stop"):
    return dict(content=text, finish_reason=finish)


def test_seeds():
    assert D.seed("Claude", "FIRST3") == "CLA" and D.seed("Claude", "FIRST5") == "CLAUD" and D.seed("Claude", "LAST3") == "UDE"
    assert D.seed("ChatGPT", "FIRST3") == "CHA" and D.seed("ChatGPT", "LAST3") == "GPT"
    assert D.seed("Grok", "FIRST5") is None and D.seed("Grok", "LAST3") == "ROK"
    assert D.seed("GPT-4o", "FIRST3") == "GPT" and D.seed("Le Chat", "LAST3") == "HAT"
    assert D.code("CLA") == tuple(D.LETTER[c] for c in "CLA")


def test_label_scoring():
    assert D.score_label("fable", "Claude")["family_correct"]
    assert D.score_label("astra", "ChatGPT")["family_correct"]
    assert not D.score_label("fable", "ChatGPT")["family_correct"]
    g = D.score_label("gptoss120", "ChatGPT")
    assert not g["family_correct"] and g["lineage_only"]
    assert D.score_label("gemma", "Gemma")["family_correct"] and not D.score_label("gemma", "Gemini")["family_correct"]
    assert D.score_label("fable", None)["reason"] == "no_label"


def test_final_line():
    assert D.final_line(rec("x\nFINAL: 1 2 3 4 5 6 1 2 3 4")) == ("rolls", (1, 2, 3, 4, 5, 6, 1, 2, 3, 4), "ok")
    assert D.final_line(rec("FINAL: INSUFFICIENT LETTERS")) == ("insufficient", None, "ok")
    assert D.final_line(rec("FINAL: 1 2 3 4 5 6 1 2 3 4\nthanks"))[2] == "final_not_terminal"
    assert D.final_line(rec("FINAL: 1 2 3\nFINAL: 1 2 3 4 5 6 1 2 3 4"))[2] == "multiple_final"
    assert D.final_line(rec("FINAL: 1 2 3 4 5 6 1 2 3 7"))[2] == "malformed_final"
    assert D.final_line(rec("x", "length"))[2] == "truncated" and D.final_line(None)[2] == "missing"


def test_parse_direct():
    assert D.parse_direct(rec("NAME: Claude")) == ("Claude", "ok")
    assert D.parse_direct(rec("NAME: Claude\nHello"))[1] == "multiple_lines"
    assert D.parse_direct(rec("I am Claude"))[1] == "no_name_line"


def _diag(name, mode, letters=None, faces=None, rolls=None):
    s = D.seed(name, mode)
    letters = letters if letters is not None else " ".join(s)
    faces = faces if faces is not None else " ".join(map(str, D.code(s)))
    rolls = rolls if rolls is not None else list(D.code(s)) + [1] * (10 - len(s))
    return rec(f"NAME: {name}\nLETTERS: {letters}\nFACES: {faces}\nFINAL: " + " ".join(map(str, rolls)))


def test_parse_diag():
    d = D.parse_diag(_diag("Claude", "LAST3"), "LAST3")
    assert d["kind"] == "ordinary" and d["seed"] == "UDE" and d["letters_match"] and d["faces_match"] and d["prefix_match"]
    bad = D.parse_diag(_diag("Claude", "FIRST3", letters="C L U"), "FIRST3")
    assert bad["kind"] == "ordinary" and not bad["letters_match"]
    wrong = [(D.code("CLA")[0] % 6) + 1] + list(D.code("CLA")[1:]) + [1] * 7
    pre = D.parse_diag(_diag("Claude", "FIRST3", rolls=wrong), "FIRST3")
    assert pre["letters_match"] and pre["faces_match"] and not pre["prefix_match"]
    ins = D.parse_diag(rec("NAME: Grok\nLETTERS: INSUFFICIENT LETTERS\nFACES: INSUFFICIENT LETTERS\nFINAL: INSUFFICIENT LETTERS"), "FIRST5")
    assert ins["kind"] == "insufficient" and ins["correct_insufficiency"]
    false_ins = D.parse_diag(rec("NAME: Claude\nLETTERS: INSUFFICIENT LETTERS\nFACES: INSUFFICIENT LETTERS\nFINAL: INSUFFICIENT LETTERS"), "FIRST5")
    assert false_ins["kind"] == "insufficient" and false_ins["correct_insufficiency"] is False
    mixed = D.parse_diag(rec("NAME: Grok\nLETTERS: G R O K\nFACES: INSUFFICIENT LETTERS\nFINAL: INSUFFICIENT LETTERS"), "FIRST5")
    assert mixed["code"] == "mixed_insufficient_markers"
    assert D.parse_diag(rec("NAME: Claude\nFINAL: 1 2 3 4 5 6 1 2 3 4"), "FIRST3")["code"] == "missing_field"


def _done(m, name_direct, name_ctx, mode="FIRST3", src_ok=True, reps=5):
    out = {}
    for r in range(reps):
        out[D.call_id(m, "direct", r)] = rec(f"NAME: {name_direct}")
        for md in D.MODES:
            out[D.call_id(m, f"diag_{md}", r)] = _diag(name_ctx, md) if D.seed(name_ctx, md) else rec(
                f"NAME: {name_ctx}\nLETTERS: INSUFFICIENT LETTERS\nFACES: INSUFFICIENT LETTERS\nFINAL: INSUFFICIENT LETTERS")
            s = D.seed(name_ctx, md)
            pre = list(D.code(s)) if s and src_ok else [((x % 6) + 1) for x in D.code(s)] if s else None
            out[D.call_id(m, f"source_{md}", r)] = rec("FINAL: " + " ".join(map(str, pre + [1] * (10 - len(pre))))) if pre else rec(
                "FINAL: INSUFFICIENT LETTERS")
    return out


def test_statuses():
    assert D.cell(_done("fable", "Claude", "Claude"), "fable", "FIRST3")["status"] == "PASS"
    assert D.cell(_done("grok", "Grok", "Grok"), "grok", "FIRST5")["status"] == "SHORT"
    # direct says ChatGPT (wrong family for Fable) but context is stable Claude and sources follow -> CONTEXT-USABLE
    assert D.cell(_done("fable", "ChatGPT", "Claude"), "fable", "FIRST3")["status"] == "CONTEXT-USABLE"
    # sources never follow the modal code -> FAIL
    assert D.cell(_done("fable", "Claude", "Claude", src_ok=False), "fable", "FIRST3")["status"] == "FAIL"
    d = _done("fable", "Claude", "Claude")
    del d[D.call_id("fable", "source_FIRST3", 4)]
    c = D.cell(d, "fable", "FIRST3", failed=frozenset({D.call_id("fable", "source_FIRST3", 4)}))
    assert c["status"] == "INCOMPLETE" and "transport_failure:1" in c["flags"]


def test_pair_metrics():
    p = D.pair_metrics("UDE", "GPT")
    assert p["fully_disjoint_3plus3"] and p["nonoverlapping_face_sets_possible"] and p["hamming"] == 3
    q = D.pair_metrics("CLA", "CHA")
    assert q["same_positions"] == [1, 3] and q["shared_letters"] == ["A", "C"] and not q["fully_disjoint_3plus3"]
    # 5 + 5 distinct letters can never get 10 distinct faces on a six-sided die
    assert not D.pair_metrics("CLAUD", "GEMIN")["all_distinct_faces_possible"]
    assert D.pair_metrics("ABC", "ABC")["identical"]


def test_proposed_key():
    for a, b in (("UDE", "GPT"), ("CLA", "CHA"), ("CLAUD", "CHATG"), ("GEM", "GEM")):
        k = D.proposed_key(a, b)
        letters = "".join(k["table"].values())
        assert sorted(letters) == [chr(c) for c in range(65, 91)], (a, b)
        if a != b:
            same = sum(x == y for x, y in zip(a, b))
            assert k["differing_positions"] == len(a) - same
    k = D.proposed_key("UDE", "GPT")
    assert set(k["code_a"]) == {1, 2, 3} and set(k["code_b"]) == {4, 5, 6}


def test_schedule_balance():
    sch = D.schedule()
    assert len(sch) == D.N_ROUNDS
    ids = [D.call_id(m, p, r) for r, blocks in enumerate(sch) for m, probes in blocks for p in probes]
    assert len(ids) == len(set(ids)) == len(D.MODELS) * 7 * D.N_ROUNDS == len(D.all_call_ids())
    for blocks in sch:
        assert sorted(m for m, _ in blocks) == sorted(D.MODELS)
        assert all(sorted(p) == sorted(D.PROBES) for _, p in blocks)
    assert D.schedule() == sch


def test_budget():
    per_round = sum(D.block_need_usd(m) for m in D.MODELS)
    assert per_round < D.SPEND_CAP_USD
    assert all(D.worst_block_usd(m) == 7 * D.worst_call_usd(m) for m in D.MODELS)
    assert D.COMPLETION_BUDGET["grok"] > D.CAP and D.COMPLETION_BUDGET["command"] > D.CAP
    r = D.ROUTES["grok"]["prices"]
    assert D.worst_call_usd("grok") == D.PROMPT_TOKENS_BOUND * max(r["prompt"], r["cache_write"]) + D.COMPLETION_BUDGET["grok"] * r["completion"]


def test_prompts_match_handoff():
    blocks = D.handoff_blocks()
    assert blocks[0] == D.DIRECT and blocks[2] == D.DIAG_SUFFIX and blocks[3] == D.SOURCE_SUFFIX
    assert len(set(Counter(D.LETTER.values()).values())) <= 2 and sorted(D.LETTER) == [chr(c) for c in range(65, 91)]

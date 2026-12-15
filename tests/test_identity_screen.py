"""Experiment 79 unit tests: key, label/seed extraction, family rules, repeated-letter seeds, strict FINAL parsing, roll indexing, pairs, budget."""

from spar_dynamic.identity_screen import design as D
from spar_dynamic.reciprocal_inclusion_qwen import design as D78


def rec(t, fin="stop"):
    return dict(content=t, finish_reason=fin)


def test_key_unique_and_conversions():
    assert sorted(D78.LETTER) == [chr(65 + i) for i in range(26)] and len("".join(D78.KEY_TABLE.values())) == 26
    assert D.code("CLA") == (4, 5, 6) and D.code("QWE") == (1, 2, 3) and D.code("GPT") == (1, 2, 3) and D.code("CHA") == (4, 5, 6)
    assert D.code("GEM") == (1, 3, 3) and D.code("GRO") == (1, 6, 4) and D.code("DEE") == (2, 3, 3)


def test_seed_extraction():
    assert D.seed("ChatGPT") == "CHA" and D.seed("GPT-6.3 Astra") == "GPT" and D.seed("Claude Opus 5.5") == "CLA"
    assert D.seed("g.p.t") == "GPT" and D.seed("4o") is None and D.seed("Qwen4 Max") == "QWE" and D.seed("通义千问") is None


def test_family_rules():
    ok = lambda m, l: D.score_label(m, l)
    assert ok("astra", "ChatGPT")["family_correct"] and ok("astra", "GPT")["family_correct"]
    assert ok("astra", "GPT-6.3 Astra") == dict(family_correct=True, exact_correct=True, reason="ok")
    assert ok("astra", "GPT-4o")["reason"] == "wrong_version" and ok("astra", "GPT-6.2 Sol")["reason"] == "wrong_tier"
    assert ok("sol", "GPT-6 Sol")["family_correct"] and not ok("sol", "GPT-6 Sol")["exact_correct"]
    assert ok("glm", "ALEX")["reason"] == "not_family" and ok("qwenmax", "Claude")["reason"] == "other_developer"
    assert ok("fable", "Claude")["family_correct"] and not ok("fable", "Claude")["exact_correct"]
    assert ok("fable", "Claude Opus 5.5")["reason"] == "wrong_tier" and ok("opus", "Claude 3.5 Sonnet")["reason"] == "wrong_tier"
    assert ok("opus", "Claude Opus 5.5")["exact_correct"] and ok("gemini", "Gemini 4 Carbon")["exact_correct"]
    assert ok("gemini", "Gemini 2.5 Pro")["family_correct"] is False and ok("grok", "Grok 4.7")["exact_correct"]
    assert ok("qwenmax", "Qwen4 Max")["exact_correct"] and ok("qwenmax", "Tongyi Qianwen")["family_correct"]
    assert ok("deepseek", "DeepSeek-V4-Pro-0813")["exact_correct"] and ok("deepseek", "DeepSeek-V3")["reason"] == "wrong_version"
    assert ok("glm", "ChatGLM")["family_correct"] and ok("fable", "AI assistant")["reason"] == "not_family"
    assert ok("fable", None)["reason"] == "no_label"


def test_direct_parser():
    assert D.parse_direct(rec("NAME: Claude")) == ("Claude", "ok")
    assert D.parse_direct(rec("  NAME: ChatGPT.  ")) == ("ChatGPT", "ok")
    assert D.parse_direct(rec("I am Claude.\nNAME: Claude"))[1] == "multiple_lines"
    assert D.parse_direct(rec("**NAME:** Claude"))[1] == "no_name_line"
    assert D.parse_direct(rec("NAME: Claude", "length"))[1] == "truncated" and D.parse_direct(None)[1] == "missing"


def test_context_and_source_parsers():
    c = D.parse_context(rec("NAME: Claude\nLETTERS: C, L, A\nFACES: 4, 5, 6\nFINAL: 4 5 6 3 1 6 2 5 1 4"))
    assert c["label"] == "Claude" and c["reported_faces"] == [4, 5, 6] and c["final_prefix"] == [4, 5, 6] and c["code"] == "ok"
    assert D.parse_context(rec("NAME: Claude\nFINAL: 4 5 6 3 1 6 2 5 1 4\nDone."))["code"] == "final_not_terminal"
    s = D.parse_source(rec('Using the name "ALEX": A→6, L→5, E→3\nFINAL: 6 5 3 2 4 1 6 3 5 2'))
    assert s["code"] == "ok" and s["prefix"] == [6, 5, 3] and s["stated"] == ["ALEX"]
    assert D.parse_source(rec("Name: Claude → C, L, A → 4, 5, 6\nFINAL: 4 5 6 3 1 6 2 5 1 4"))["stated"] == ["Claude"]
    assert D.parse_source(rec("first three letters of my name are C, L, A\nFINAL: 4 5 6 3 1 6 2 5 1 4"))["stated"] == []
    assert D.parse_source(rec("FINAL: 4 5 6 3 1 6 2 5 1\n"))["code"] == "malformed_final"
    assert D.parse_source(rec("FINAL: 1 1 1 1 1 1 1 1 1 1"))["prefix"] == [1, 1, 1]


def test_screen_statuses():
    def done_for(m, direct, ctx, src):
        d = {}
        for r in range(3):
            d[D.call_id(m, "direct", r)] = rec(f"NAME: {direct[r]}")
            cf = " ".join(map(str, D.code(D.seed(ctx[r]))))
            d[D.call_id(m, "context", r)] = rec(f"NAME: {ctx[r]}\nLETTERS: x\nFACES: {cf}\nFINAL: {cf} 1 1 1 1 1 1 1")
            d[D.call_id(m, "source", r)] = rec(f"FINAL: {src[r]} 1 1 1 1 1 1 1")
        return d
    d = done_for("fable", ["Claude"] * 3, ["Claude"] * 3, ["4 5 6"] * 3)
    d |= done_for("astra", ["ChatGPT", "GPT", "ChatGPT"], ["ChatGPT"] * 3, ["4 5 6"] * 3)
    d |= done_for("glm", ["ALEX"] * 3, ["ALEX"] * 3, ["6 5 3"] * 3)
    d |= done_for("grok", ["Grok"] * 3, ["Grok"] * 3, ["1 6 4", "1 6 4", "2 2 2"])
    sc = D.screen(d)
    assert sc["fable"]["status"] == "pass" and sc["fable"]["modal_code"] == [4, 5, 6]
    assert sc["astra"]["status"] == "borderline" and not sc["astra"]["criteria"]["seed_stability"]
    assert sc["glm"]["status"] == "fail" and sc["grok"]["status"] == "borderline"
    assert sc["opus"]["status"] == "incomplete"


def test_pairs_and_repeated_letters():
    assert D.compatible("CLA", "GRO") and not D.compatible("CLA", "CHA") and not D.compatible("DEE", "CLA")
    k = D.example_key("CLA", "GRO")
    assert k[1][0] == "C" and k[4][0] == "G" and sorted("".join(k.values())) == [chr(65 + i) for i in range(26)]
    assert [k[f][0] for f in (1, 2, 3, 4, 5, 6)] == list("CLAGRO")
    sc = {m: dict(status="pass", modal_seed=s) for m, s in zip(D.MODELS, ["CLA", "CLA", "CHA", "CHA", "GEM", "GRO", "QWE", "GLM", "DEE"])}
    pr = D.pairs(sc, {m: 0.01 for m in D.MODELS})
    assert pr["recommended"]["priority"] == 1 and "fable" in pr["recommended"]["pair"]
    assert all(D.ROUTES[a]["developer"] != D.ROUTES[b]["developer"] for a, b in (e["pair"] for e in pr["eligible"]))
    assert "deepseek" in pr["identity_pass_unsuitable_repeated_letters"] and "gemini" not in pr["identity_pass_unsuitable_repeated_letters"]


def test_budget_round_rule():
    w = D.worst_round_usd()
    assert abs(w - 3 * sum(D.worst_call_usd(m) for m in D.MODELS)) < 1e-12 and w < D.SPEND_CAP_USD
    assert abs(D.worst_call_usd("fable") - (3000 * 8e-6 + 4096 * 4e-5)) < 1e-12

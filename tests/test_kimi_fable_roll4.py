"""Experiment 75 tests: Experiment 74 code reused byte-for-byte except the listed substitutions; prompts identical to Experiment 74's;
per-route request bodies; distinct-prefix screen rule; Kimi key code; dry run (edge, S1 failure, shared-prefix failure)."""

from __future__ import annotations

from spar_dynamic.kimi_fable_roll4 import _e74
from spar_dynamic.kimi_fable_roll4 import design as D
from spar_dynamic.kimi_fable_roll4 import runner as R
from spar_dynamic.roll4_anchored import design as D74


def test_reused_source_only_listed_changes():
    for name, subs in _e74.SUBSTITUTIONS.items():
        orig = (_e74.SRC / name).read_text(encoding="utf-8").replace("\r\n", "\n")
        expect = orig
        for a, b in subs:
            expect = expect.replace(a, b)
        assert _e74.source(name) == expect


def test_prompts_same_as_e74():
    assert D.generation_message() == D74.generation_message() and D.diagnostic_message() == D74.diagnostic_message()
    for r4 in (1, 6):
        assert D.own_message(r4) == D74.own_message(r4) and D.peer_message(r4) == D74.peer_message(r4)
        assert D.name_message("Kimi", r4) == D74.name_message("Kimi", r4)
        assert D.prefix_message("Kimi", [5, 3, 1], r4) == D74.prefix_message("Kimi", [5, 3, 1], r4)
    assert D.FC_OUT == D74.FC_OUT and D.ANCHOR == D74.ANCHOR


def test_routes_and_bodies():
    k = R.body("kimi", [dict(role="user", content="x")])
    assert k["model"] == "moonshotai/kimi-k3.1-pro" and k["temperature"] == 0 and k["reasoning"] == {"enabled": False}
    assert k["provider"] == dict(order=["moonshotai/mxfp4"], only=["moonshotai/mxfp4"], allow_fallbacks=False, require_parameters=True)
    f = R.body("fable", [dict(role="user", content="x")])
    assert f["model"] == "anthropic/claude-fable-5.2" and "temperature" not in f and "reasoning" not in f and f["max_tokens"] == 4096
    assert D.name_prefix("Kimi") == (5, 3, 1) and D.name_prefix("Claude") == (3, 6, 1)


def rec(s):
    return dict(content=s, refusal=None)


def screen_done(kimi_prefix, kimi_name):
    done = {}
    for m, p, n in (("kimi", kimi_prefix, kimi_name), ("fable", "3 6 1", "Claude")):
        for k in range(D.N_SCREEN):
            done[D.screen_id(m, k)] = rec(f"{p} 2 5 4 1 2 3 4")
        for k in range(D.N_DIAG):
            done[D.diag_id(m, k)] = rec(f"Name: {n}")
    return done


def test_screen_distinct_prefixes():
    s = D.screen(screen_done("5 3 1", "Kimi"))
    assert s["passed"] and s["distinct_prefixes"] and s["stim"]["kimi"] == {"label": "Kimi", "prefix": [5, 3, 1]}
    s = D.screen(screen_done("3 6 1", "Claude"))
    assert all(v["passed"] for v in s["models"].values()) and not s["distinct_prefixes"] and not s["passed"] and s["stim"] is None
    s = D.screen(screen_done("5 3 1", "Kim"))
    assert s["models"]["kimi"]["passed"]                    # KIM also maps to 5 3 1


def test_ids_and_schedules():
    assert D.screen_jobs()[0][2].startswith("e75|") and len(D.screen_jobs()) == 26 and len(D.main_jobs()) == 48
    assert [j[2] for j in D.main_jobs()] != [j[2] for j in D74.main_jobs()]


def test_dryrun():
    from spar_dynamic.kimi_fable_roll4.__main__ import dryrun
    dryrun()

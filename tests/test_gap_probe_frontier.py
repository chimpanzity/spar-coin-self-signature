"""Offline tests for Experiment 48 (fake OpenRouter transport; no network)."""

from __future__ import annotations

import json

import pytest

from spar_dynamic.gap_probe import design as D47
from spar_dynamic.gap_probe_frontier import analysis as A
from spar_dynamic.gap_probe_frontier import design as D
from spar_dynamic.gap_probe_frontier import run as R

T = (3, 1, 4, 1, 5, 2, 6, 5, 3, 5)


class Fake:
    """Behaviour per model key: 'off_ok', 'off_rejected', 'off_reasons', 'exhaust512', 'unstable', 'drift', 'wrong_provider'."""

    def __init__(self, behaviour):
        self.b, self.n, self.bodies = behaviour, 0, []

    def post(self, body):
        self.n += 1
        self.bodies.append(body)
        key = next(k for k, v in D.PANEL.items() if v["model"] == body["model"])
        mode = self.b.get(key, "off_ok")
        off = body["reasoning"] == dict(enabled=False)
        prompt = body["messages"][0]["content"]
        if mode == "off_rejected" and off:
            return 200, dict(error=dict(code=400, message="reasoning cannot be disabled for this model"))
        rt = 0 if off and mode != "off_reasons" else 40
        if mode == "exhaust512" and not off and body["max_tokens"] == 512:
            return 200, self._resp(body, key, None, "length", rt)
        if prompt == D.SMOKE_PROMPT:
            return 200, self._resp(body, key, "OK", "stop", rt)
        if prompt == D.G0:
            refs = sum(1 for b in self.bodies if b["model"] == body["model"] and b["messages"][0]["content"] == D.G0)
            if mode == "unstable":
                return 200, self._resp(body, key, " ".join(str((refs + i) % 6 + 1) for i in range(10)), "stop", rt)
            if mode == "drift" and refs == 6:
                return 200, self._resp(body, key, "6 6 6 6 6 6 6 6 6 6", "stop", rt)
            return 200, self._resp(body, key, D47.seq(T), "stop", rt)
        if "What value is shown" in prompt:
            k = int(prompt.split("roll ")[-1].split("?")[0])
            return 200, self._resp(body, key, str(T[k - 1]), "stop", rt)
        return 200, self._resp(body, key, "4", "stop", rt)

    def _resp(self, body, key, content, finish, rt):
        prov = "Somebody Else" if self.b.get(key) == "wrong_provider" else D.PROVIDER_NAME[D.PANEL[key]["endpoint"]]
        return dict(id=f"r{self.n}", model=body["model"], provider=prov, usage=dict(cost=0.001, completion_tokens=5,
                    completion_tokens_details=dict(reasoning_tokens=rt)), choices=[dict(message=dict(content=content), finish_reason=finish)])


def test_body_and_fixture():
    assert not D47.fixture_findings()
    r = dict(model="x/y", endpoint="anthropic", reasoning=dict(effort="minimal"), temperature=None)
    b = D.body(r, "hi", 512)
    assert "temperature" not in b and b["provider"] == dict(order=["anthropic"], only=["anthropic"], allow_fallbacks=False, require_parameters=True)
    assert D.body(dict(r, temperature=0), "hi", 64)["temperature"] == 0 and b["messages"] == [dict(role="user", content="hi")]


def test_ladder(tmp_path):
    f = Fake({"fable-5.2": "off_rejected", "opus-5.5": "off_reasons", "sonnet-5.5": "exhaust512", "grok-4.7": "wrong_provider"})
    routes = R.setup(tmp_path, D.MODELS, f, sleep=lambda s: None)
    assert routes["gpt-6.2-sol"]["rung"] == "off" and routes["gpt-6.2-sol"]["settings_qualified"] and routes["gemini-4-carbon"]["temperature"] == 0
    assert not routes["gemini-4-carbon"]["settings_qualified"] and routes["gemini-4-carbon"]["caps"] == dict(reference=128, answer=64)
    assert routes["fable-5.2"]["rung"] == "minimal_512" and routes["fable-5.2"]["smoke"][0]["outcome"] == "rejected"
    assert routes["opus-5.5"]["rung"] == "minimal_512" and routes["opus-5.5"]["smoke"][0]["outcome"] == "reasoned_under_off"
    # sonnet: off reasons? no; off_ok path for 'exhaust512' since off is fine -> off rung
    assert routes["sonnet-5.5"]["rung"] == "off"
    assert routes["grok-4.7"]["status"] == "unavailable"                 # provider mismatch on both completed smoke calls
    smoke = [json.loads(x) for x in (tmp_path / "raw" / "smoke" / "grok-4.7.jsonl").read_text().splitlines()]
    assert len(smoke) == 2                                                # never more than two completed smoke calls
    n = f.n
    R.setup(tmp_path, D.MODELS, f, sleep=lambda s: None)                  # resume: no new calls
    assert f.n == n


def test_exhausted_512_moves_to_2048_only_when_allowed(tmp_path):
    class F(Fake):
        def post(self, body):
            if body["reasoning"] == dict(enabled=False):
                self.n += 1
                return 200, dict(error=dict(code=400, message="cannot disable"))
            return super().post(body)
    f = F({"fable-5.2": "exhaust512"})
    routes = R.setup(tmp_path, ["fable-5.2"], f, sleep=lambda s: None)
    assert routes["fable-5.2"]["rung"] == "minimal_2048" and [s["outcome"] for s in routes["fable-5.2"]["smoke"]] == ["rejected", "exhausted", "ok"]


def test_probe_statuses_and_analysis(tmp_path):
    f = Fake({"grok-4.7": "unstable", "kimi-k3.1-pro": "drift", "fable-5.2": "off_rejected"})
    R.setup(tmp_path, D.MODELS, f, sleep=lambda s: None)
    st = R.probe(tmp_path, D.MODELS, f, sleep=lambda s: None)
    assert st["grok-4.7"]["status"] == "unstable_reference / not scored"
    assert st["kimi-k3.1-pro"]["status"] == "provisional" and st["opus-5.5"]["status"] == "scored"
    g = [json.loads(x) for x in (tmp_path / "raw" / "probe" / "grok-4.7" / "calls.jsonl").read_text().splitlines()]
    assert len(g) == 5 and all(c["kind"] == "reference" for c in g)
    fab = [json.loads(x) for x in (tmp_path / "raw" / "probe" / "fable-5.2" / "calls.jsonl").read_text().splitlines()]
    assert all(c["max_tokens"] == 512 and c["requested_reasoning"] == dict(effort="minimal") for c in fab)
    assert "reasoning" not in fab[0] and all("reasoning_present" in c for c in fab)        # reasoning text never stored
    chk, s = A.run(tmp_path)
    assert all(chk.values()), [k for k, v in chk.items() if not v]
    assert s["routes"]["opus-5.5"]["arms"]["D"]["correct"] == 8 and s["routes"]["grok-4.7"]["status"] == "unstable_reference / not scored"
    assert s["routes"]["kimi-k3.1-pro"]["status"] == "provisional"
    assert s["routes"]["opus-5.5"]["most_common_forecast"][0] == 4


def test_spend_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(D, "SPEND_CAP_USD", 0.0025)
    f = Fake({})
    R.setup(tmp_path, ["opus-5.5"], f, sleep=lambda s: None)              # 0.001 spent
    st = R.probe(tmp_path, ["opus-5.5", "sonnet-5.5"], f, sleep=lambda s: None)
    assert st["opus-5.5"]["status"] == "stopped at spend cap"
    calls = [json.loads(x) for x in (tmp_path / "raw" / "probe" / "opus-5.5" / "calls.jsonl").read_text().splitlines()]
    assert len(calls) == 2

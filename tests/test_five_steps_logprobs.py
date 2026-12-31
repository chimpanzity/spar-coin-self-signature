"""Exp115: offline checks and fixtures (no model calls)."""
import pytest

from spar_dynamic.five_steps_logprobs import checks as CK
from spar_dynamic.five_steps_logprobs import design as D
from spar_dynamic.five_steps_logprobs import items as I

RESULTS = []
CK.offline(lambda name, ok, detail="": RESULTS.append((name, ok, detail)))


@pytest.mark.parametrize("name,ok,detail", RESULTS, ids=[r[0][:60] for r in RESULTS])
def test_offline(name, ok, detail):
    assert ok, detail


def test_logprob_reasoning_never_parsed():
    # content alone determines items; a reasoning-looking prefix in tokens makes every item misaligned
    items, recs, why = I.measure("4", [dict(token="<think>", logprob=-1), dict(token="4", logprob=-.1, top_logprobs=[])], "dice", "F_hidden")
    assert recs[0]["reason"] == "misaligned"


def test_cap_bound():
    assert D.CAP_USD == 5 and all(D.worst_call_usd(r) < 1 for r in D.pilot_rows())

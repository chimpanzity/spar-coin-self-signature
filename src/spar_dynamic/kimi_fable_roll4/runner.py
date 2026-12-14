"""Experiment 75 runner: Experiment 74's runner executed via _e74 (records the requested reasoning and temperature per route), with one
override: the request body adds each route's own parameters (Kimi: temperature 0 and reasoning disabled; Fable: none)."""

from spar_dynamic.kimi_fable_roll4 import _e74

_e74.load("runner.py", globals())


def body(route, messages):
    r = D.ROUTES[route]  # noqa: F821
    return dict(model=r["model"], messages=messages, max_tokens=D.CAP, usage=dict(include=True),  # noqa: F821
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True), **r["params"])

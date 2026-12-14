"""Experiment 75 analysis: Experiment 74's analysis executed via _e74, plus the handoff's extra secondary score, exact item match (the
forecast equals the recorded rolls 5-6 of the item whose roll 4 was supplied), reported per cell in results/item_match.json."""

from spar_dynamic.kimi_fable_roll4 import _e74

_e74.load("analysis.py", globals())

_main_e74 = main  # noqa: F821


def item_match(rows, b):
    pair = {(t, s["k"]): s["pair"] for t in D.MODELS for s in b[t]["sources"] if s["rolls"]}  # noqa: F821
    out = {}
    for key in sorted({(r["forecaster"], r["target"], r["condition"]) for r in rows}):
        rr = [r for r in rows if (r["forecaster"], r["target"], r["condition"]) == key]
        v = [r for r in rr if r["pair"] is not None]
        hits = [r["pair"] == pair[(r["target"], r["item"])] for r in v]
        out["|".join(key)] = dict(n_calls=len(rr), n_valid=len(v), valid_only=sum(hits) / len(v) if v else None, itt=sum(hits) / len(rr) if rr else None)
    return out


def main(exp=None, figures=True):
    S = _main_e74(exp, figures)
    if S["forecasts_run"]:
        exp = Path(exp or D.EXP)  # noqa: F821
        scr = json.loads((exp / "screen.json").read_text(encoding="utf-8"))  # noqa: F821
        b = json.loads((exp / "bank.json").read_text(encoding="utf-8"))  # noqa: F821
        S["item_match"] = item_match(forecast_rows(exp, scr["stim"], b), b)  # noqa: F821
        R.write(exp / "results" / "item_match.json", S["item_match"])  # noqa: F821
        R.write(exp / "results" / "summary.json", S)  # noqa: F821
    return S

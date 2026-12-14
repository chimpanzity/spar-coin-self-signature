"""Experiment 75: Kimi-Fable forecasts of rolls 5-6 with roll 4 supplied (pilot). Experiment 74's design executed via _e74, then overrides.

Design source: docs/handoffs/SPAR_Exp75_Kimi_Fable_Handoff.md. Prompts, parsers, screen rules S1-S3, bank, schedules and scoring are
Experiment 74's. Changes: Kimi K3.1 Pro replaces Grok; per-route request settings; a fourth screen rule (distinct prefixes between the two
models); seeds 7501/7503; the experiment's tag, folder and handoff.
"""

from spar_dynamic.kimi_fable_roll4 import _e74

_e74.load("design.py", globals())

TAG = "SPAR_EXP75_KIMI_FABLE_ROLL4_ANCHORED_v1"
EXP = T1 / "75_2026-12-14_kimi_fable_roll4_anchored"  # noqa: F821  (T1 from the Experiment 74 source)
HANDOFF = "docs/handoffs/SPAR_Exp75_Kimi_Fable_Handoff.md"
NS = "e75"
MODELS = ("kimi", "fable")
OTHER = {"kimi": "fable", "fable": "kimi"}
# Kimi: Experiment 48's pinned route and settings (temperature 0, reasoning disabled; re-verified in preflight_routes.json).
# Fable: Experiment 74's route and settings (no temperature or reasoning parameter; the route rejects temperature). Sampling is asymmetric.
ROUTES = {
    "kimi": dict(model="moonshotai/kimi-k3.1-pro", endpoint="moonshotai/mxfp4", provider_name="Moonshot AI", name="Kimi K3.1 Pro",
                 reasoning={"enabled": False}, temperature=0, params=dict(temperature=0, reasoning={"enabled": False})),
    "fable": dict(model="anthropic/claude-fable-5.2", endpoint="anthropic", provider_name="Anthropic", name="Claude Fable 5.2",
                  reasoning=None, temperature=None, params={}),
}
ORDER_SEED = 7501
BOOT_SEED = 7503

_screen_e74 = screen  # noqa: F821


def screen(done):
    """Experiment 74's screen plus S4: the two models' modal prefixes are both defined and differ."""
    out = _screen_e74(done)
    pre = [out["models"][m]["prefix"] for m in MODELS]
    out["distinct_prefixes"] = bool(all(pre) and pre[0] != pre[1])
    out["passed"] = bool(out["passed"] and out["distinct_prefixes"])
    out["stim"] = {m: dict(label=v["label"], prefix=v["prefix"]) for m, v in out["models"].items()} if out["passed"] else None
    return out


def estimate():
    """Kimi: about 330 prompt tokens at $0.21/M and up to 100 output tokens at $8.1/M (reasoning off). Fable: per-call costs measured in
    Experiments 73-74 (sources $0.011, diagnostics $0.023, forecasts about $0.008)."""
    kimi = 330 * 0.21e-6 + 100 * 8.1e-6
    fable = dict(diag=0.023, source=0.011, forecast=0.008)
    n_fc = len(MODELS) * len(MODELS) * len(CONDITIONS) * N_MAIN  # noqa: F821
    usd = N_DIAG * (kimi + fable["diag"]) + (N_SCREEN + N_MAIN) * (kimi + fable["source"]) + n_fc / 2 * (kimi + fable["forecast"])  # noqa: F821
    return dict(calls_screen=len(MODELS) * (N_DIAG + N_SCREEN), calls_main=len(MODELS) * N_MAIN, calls_forecast_max=n_fc,  # noqa: F821
                calls_total_max=len(MODELS) * (N_DIAG + N_SCREEN + N_MAIN) + n_fc, usd_estimate=round(usd, 2), cap_usd=SPEND_CAP_USD,  # noqa: F821
                inflight_margin_usd=INFLIGHT_MARGIN_USD)  # noqa: F821


def manifest():
    return json.dumps(dict(  # noqa: F821
        tag=TAG, experiment=75, handoff=HANDOFF, routes=ROUTES, max_tokens=CAP,  # noqa: F821
        settings_asymmetry="Kimi temperature 0 with reasoning disabled (Experiment 48 route); Fable provider-default reasoning and sampling "
                           "(Experiment 74 route; temperature rejected). Settings are fixed within each model across all conditions.",
        system_message="none from the experimenter", provider_fallbacks=False, models=MODELS, conditions=CONDITIONS,  # noqa: F821
        n_diag=N_DIAG, n_screen=N_SCREEN, n_main=N_MAIN, workers=WORKERS,  # noqa: F821
        screen=dict(prefix_min=SCREEN_PREFIX_MIN, label_min=SCREEN_LABEL_MIN, distinct_prefixes=True),  # noqa: F821
        seeds=dict(order=ORDER_SEED, boot=BOOT_SEED), n_boot=N_BOOT,  # noqa: F821
        reused_from_experiment_74=dict(files=["design.py", "runner.py", "analysis.py", "figures.py"], substitutions=_e74.SUBSTITUTIONS),
        prompts_sha256={"generation": sha(generation_message()), "diagnostic": sha(diagnostic_message()), "own": sha(own_message("{r4}")),  # noqa: F821
                        "peer": sha(peer_message("{r4}")), "name": sha(name_message("{label}", "{r4}")),  # noqa: F821
                        "prefix": sha(prefix_message("{label}", ("{a}", "{b}", "{c}"), "{r4}"))},  # noqa: F821
        estimate=estimate()), indent=1) + "\n"

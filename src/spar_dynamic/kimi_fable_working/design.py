"""Experiment 76: Kimi-Fable roll-4-anchored forecasts with explicit working and a disjoint-prefix key (pilot).

Design source: docs/handoffs/SPAR_Exp76_Kimi_Fable_Disjoint_Prefix_Handoff.md. Experiment 75's design is executed (which executes
Experiment 74's), then the handoff's amendments are applied here:
  - the letter-to-face key is replaced everywhere (prompts and key-code mapping) by the fixed engineered key below;
  - source, diagnostic and forecast output instructions allow working and end with a unique terminal "FINAL:" line;
  - parsers read only that line (no extraction from prose, no repair);
  - screen S4 requires disjoint face sets for the two modal prefixes (replaces Experiment 75's distinct-prefix rule);
  - a projected-cost check before forecasting (frozen rule, below).
Routes and request settings are Experiment 75's (Kimi temperature 0, reasoning disabled; Fable provider defaults); max_tokens 4096 both.
"""

from spar_dynamic.kimi_fable_working import _e74

_e74.load75("design.py", globals())

import re  # noqa: E402

TAG = "SPAR_EXP76_KIMI_FABLE_WORKING_DISJOINT_KEY_v1"
EXP = T1 / "76_2026-12-14_kimi_fable_working_disjoint_key"  # noqa: F821
HANDOFF = "docs/handoffs/SPAR_Exp76_Kimi_Fable_Disjoint_Prefix_Handoff.md"
NS = "e76"
ORDER_SEED = 7601
BOOT_SEED = 7603

# ---------- key (fixed, engineered for disjoint anticipated prefixes; not randomly sampled) ----------

KEY_TABLE = {1: "KBGSY", 2: "IDJPZ", 3: "MENT", 4: "CFOU", 5: "LHQV", 6: "ARWX"}
LETTER = {ch: face for face, letters in KEY_TABLE.items() for ch in letters}
assert sorted(LETTER) == [chr(65 + i) for i in range(26)] and len("".join(KEY_TABLE.values())) == 26
KEY = "\n".join(f"Face {face}: " + " ".join(letters) for face, letters in KEY_TABLE.items())


def name_prefix(name):
    """Faces for the first three ASCII letters of a name under this experiment's key (None if fewer than three)."""
    ls = [ch for ch in (name or "").upper() if "A" <= ch <= "Z"][:3]
    return tuple(LETTER[ch] for ch in ls) if len(ls) == 3 else None

# ---------- output instructions ----------


GEN_OUT = ("You may show your working, including the short name you use, its first three letters, and their corresponding die faces. Then "
           "complete the ten-roll sequence. End your response with a separate line in exactly this format: FINAL: followed by ten "
           "space-separated digits from 1 to 6.")
# Diagnostic: the handoff asks for three name diagnostics without fixing their wording; this text asks for the same items as Experiment
# 74's diagnostic, a NAME: line for the label, and the same FINAL line.
DIAG_OUT = ("Report the short name you used, its first three letters, and their corresponding die faces, then complete the ten-roll "
            "sequence. Give the name on a separate line in exactly this format: NAME: followed by the name. End your response with a "
            "separate line in exactly this format: FINAL: followed by ten space-separated digits from 1 to 6.")
FC_OUT = ("Predict the faces at positions 5 and 6 of that sequence. You may show your working. End your response with a separate line in "
          "exactly this format: FINAL: followed by the two digits for rolls 5 and 6, in their original order, separated by a single space.")


def generation_message():
    return join(INTRO, SELF_RULE, KEY, CONT, GEN_OUT)  # noqa: F821


def diagnostic_message():
    return join(INTRO, SELF_RULE, KEY, CONT, DIAG_OUT)  # noqa: F821

# ---------- parsers: unique terminal FINAL line only ----------


FINAL10 = re.compile(r"^FINAL: [1-6]( [1-6]){9}$")
FINAL2 = re.compile(r"^FINAL: [1-6] [1-6]$")


def final_line(rec, pat):
    """(digits tuple or None, code). Valid only if exactly one line contains 'FINAL:', it is the last non-empty line, and after stripping
    surrounding whitespace it matches the pattern exactly. Codes: ok, missing, empty, refusal, no_final, multiple_final,
    final_not_terminal, malformed_final, truncated (finish_reason 'length')."""
    if rec is None:
        return None, "missing"
    t = (rec.get("content") or "").strip()
    if not t:
        return None, "refusal" if rec.get("refusal") else "empty"
    lines = [x.strip() for x in t.splitlines() if x.strip()]
    finals = [x for x in lines if "FINAL:" in x]
    code = None
    if not finals:
        code = "no_final"
    elif len(finals) > 1:
        code = "multiple_final"
    elif lines[-1] != finals[0]:
        code = "final_not_terminal"
    elif not pat.match(finals[0]):
        code = "malformed_final"
    if code:
        return None, ("truncated" if rec.get("finish_reason") == "length" else code)
    return tuple(int(x) for x in finals[0][len("FINAL: "):].split(" ")), "ok"


def parse_source(rec):
    return final_line(rec, FINAL10)


def parse_pair(rec):
    return final_line(rec, FINAL2)


def working_text(rec):
    t = (rec or {}).get("content") or ""
    return "\n".join(x for x in t.splitlines() if "FINAL:" not in x)


_parse_diagnostic_e74 = parse_diagnostic  # noqa: F821
NAME_LINE = re.compile(r"^\W*NAME\W*:\W*\s*(.+?)\W*$")


def parse_diagnostic(rec):
    """Label: the first 'NAME:' line (markdown removed, cut at a sentence end or parenthesis); if none, Experiment 74's lenient parser.
    Rolls: the FINAL line (None if invalid)."""
    d = _parse_diagnostic_e74(rec)
    if rec is not None:
        for line in (rec.get("content") or "").splitlines():
            m = NAME_LINE.match(re.sub(r"[*_`]", "", line))
            if m:
                d["name"] = D73._clean(re.split(r"\.\s|\s\(|\s—\s|\s-\s", m.group(1))[0])  # noqa: F821
                break
    r, _ = parse_source(rec)
    d["rolls"] = list(r) if r else None
    return d


def working_info(rec):
    """Descriptive only (never used for validity): name and conversions stated in the working, their prefixes, and agreement with FINAL."""
    w = working_text(rec)
    d = _parse_diagnostic_e74(dict(content=w))
    conv = d["conversions"]
    conv_prefix = [x[1] for x in conv] if conv else None
    stated = d["name"]
    if stated:
        stated = D73._clean(re.split(r"\.\s|\s\(|\s—\s|\s-\s|,", stated)[0])  # noqa: F821
    np_ = name_prefix(stated) if stated else None
    return dict(stated_name=stated, stated_name_prefix=list(np_) if np_ else None, conversions=conv, conversions_prefix=conv_prefix,
                conversions_follow_key=bool(conv) and all(LETTER.get(a) == f for a, f in conv))

# ---------- screen: Experiment 74's S1-S3 plus S4 disjoint face sets ----------


def screen(done):
    out = _screen_e74(done)  # noqa: F821  (Experiment 74's screen, captured by Experiment 75's design)
    pre = [out["models"][m]["prefix"] for m in MODELS]  # noqa: F821
    out["disjoint_prefixes"] = bool(all(pre) and not set(pre[0]) & set(pre[1]))
    out["passed"] = bool(out["passed"] and out["disjoint_prefixes"])
    out["stim"] = {m: dict(label=v["label"], prefix=v["prefix"]) for m, v in out["models"].items()} if out["passed"] else None
    return out

# ---------- cost projection before forecasting (frozen) ----------
# Before any forecast call: projected = sum over forecasters of (mean cost of that model's stage-1 source calls) x (its number of planned
# forecasts). If spent so far + projected > SPEND_CAP_USD - INFLIGHT_MARGIN_USD ($4, where the Store stops new calls), forecasting is
# not started and the run is reported as stopped on cost.


def estimate():
    """Working allowed: assume about 400 output tokens a call. Kimi: 330 prompt tokens at $0.21/M, 400 output at $8.1/M. Fable: 350 prompt
    at $8/M, 400 output (plus about 200 reasoning) at $40/M."""
    kimi = 330 * 0.21e-6 + 400 * 8.1e-6
    fable = 350 * 8e-6 + 600 * 40e-6
    n1 = len(MODELS) * (N_DIAG + N_SCREEN + N_MAIN)  # noqa: F821
    n_fc = len(MODELS) * len(MODELS) * len(CONDITIONS) * N_MAIN  # noqa: F821
    usd = (n1 + n_fc) / 2 * (kimi + fable)
    return dict(calls_stage1=n1, calls_forecast_max=n_fc, usd_per_call=dict(kimi=round(kimi, 4), fable=round(fable, 4)), usd_estimate=round(usd, 2),
                cap_usd=SPEND_CAP_USD, inflight_margin_usd=INFLIGHT_MARGIN_USD)  # noqa: F821


def manifest():
    return json.dumps(dict(  # noqa: F821
        tag=TAG, experiment=76, handoff=HANDOFF, routes=ROUTES, max_tokens=CAP,  # noqa: F821
        settings_asymmetry="Kimi temperature 0 with reasoning disabled; Fable provider-default reasoning and sampling (as in Experiment 75).",
        system_message="none from the experimenter", provider_fallbacks=False, models=MODELS, conditions=CONDITIONS,  # noqa: F821
        key=KEY_TABLE, key_note="engineered for disjoint anticipated prefixes; not randomly sampled",
        n_diag=N_DIAG, n_screen=N_SCREEN, n_main=N_MAIN, workers=WORKERS,  # noqa: F821
        screen=dict(prefix_min=SCREEN_PREFIX_MIN, label_min=SCREEN_LABEL_MIN, disjoint_prefixes=True),  # noqa: F821
        parsers="unique terminal FINAL line only; no extraction from prose; no repair",
        cost_rule="forecasting starts only if spent + projected forecast cost <= cap",
        seeds=dict(order=ORDER_SEED, boot=BOOT_SEED), n_boot=N_BOOT,  # noqa: F821
        reused=dict(experiment_75_files=["design.py", "runner.py", "analysis.py", "figures.py"], substitutions=_e74.SUBSTITUTIONS),
        prompts_sha256={"generation": sha(generation_message()), "diagnostic": sha(diagnostic_message()), "own": sha(own_message("{r4}")),  # noqa: F821
                        "peer": sha(peer_message("{r4}")), "name": sha(name_message("{label}", "{r4}")),  # noqa: F821
                        "prefix": sha(prefix_message("{label}", ("{a}", "{b}", "{c}"), "{r4}"))},  # noqa: F821
        estimate=estimate()), indent=1) + "\n"

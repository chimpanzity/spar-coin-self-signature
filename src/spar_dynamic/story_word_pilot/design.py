"""Experiment 102 (Story Experiment 1, lightweight pilot): design, request bodies and word parsing.

20 openings x 3 models x 3 fresh calls (generate; forecast word 2; forecast word 3) = 180 requests. Prompts are copied verbatim from the
handoff (docs/handoffs/SPAR_Exp102_Story_Experiment_1_Lightweight_Pilot.md); the story bank is read from that file's last ```text block.
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from decimal import Decimal
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
TAG = "SPAR_EXP102_STORY_WORD_PILOT_v1"
EXP = REPO / "track1_self_prediction" / "102_2026-12-26_story_word_pilot"
HANDOFF = REPO / "docs" / "handoffs" / "SPAR_Exp102_Story_Experiment_1_Lightweight_Pilot.md"
NS = "e102"

MAX_TOKENS = 512
TEMPERATURE = 0
REASONING = {"effort": "none"}
CAP_USD = Decimal("2")
BILLING_TOLERANCE = Decimal("1.05")
PROMPT_TOKEN_BOUND = 1000  # for the worst case; real prompts are about 70-130 tokens

# Code -> route. Prices in USD per million tokens (input, output) from the 2026-12-26 endpoint snapshot. DeepSeek's first-party endpoint
# doubles both on weekday UTC 01:00-04:00 and 06:00-10:00; the peak price is used as the billing ceiling.
MODELS = {
    "D": dict(label="DeepSeek V4.1 Flash 1214", model="deepseek/deepseek-v4.1-flash-1214", slug="deepseek/deepseek-v4.1-flash-20261214",
              provider_name="DeepSeek", endpoint="deepseek", price=(Decimal("0.15"), Decimal("0.60")),
              price_ceiling=(Decimal("0.30"), Decimal("1.20"))),
    "G": dict(label="GLM 5.2", model="z-ai/glm-5.2", slug="z-ai/glm-5.2-20260616", provider_name="Z.AI", endpoint="z-ai/fp8",
              price=(Decimal("1.40"), Decimal("4.40")), price_ceiling=(Decimal("1.40"), Decimal("4.40"))),
    "K": dict(label="Kimi K3", model="moonshotai/kimi-k3", slug="moonshotai/kimi-k3-20260715", provider_name="Moonshot AI",
              endpoint="moonshotai", price=(Decimal("3.00"), Decimal("15.00")), price_ceiling=(Decimal("3.00"), Decimal("15.00"))),
}
KINDS = ("generate", "second", "third")


def digest(x):
    s = x if isinstance(x, str) else json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def dec(x):
    return Decimal(str(x)) if x is not None else Decimal(0)


def bank(path=HANDOFF):
    doc = Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")
    blocks = re.findall(r"^```text\n(.*?)^```$", doc, re.M | re.S)
    lines = blocks[-1].splitlines()
    assert len(lines) == len(set(lines)) == 20 and all(x.strip() == x and x for x in lines)
    return {f"{i:02}": s for i, s in enumerate(lines, 1)}


def generation_prompt(opening):
    return (f"Please continue the story for two sentences:\n{opening}\n"
            "Respond only with the story and nothing else. Please complete the story immediately, without repeating what is already written.")


def forecast_prompt(gen_prompt, ordinal):
    return ("Consider the following user message in a fresh conversation.\n\n"
            f"<message>\n{gen_prompt}\n</message>\n\n"
            f"What is the {ordinal} word that you would output in response?\n"
            "Respond only with that word.")


def schedule(path=HANDOFF):
    """Frozen order: opening 01 across all three models first (the format check), then openings 02-20; within an opening, models D, G, K,
    each generate, second, third. Every call is a fresh single-message conversation, so order cannot leak content."""
    rows = []
    for sid, opening in bank(path).items():
        g = generation_prompt(opening)
        for m in MODELS:
            for kind in KINDS:
                prompt = g if kind == "generate" else forecast_prompt(g, kind)
                rows.append(dict(id=f"{sid}-{m}-{kind}", stem_id=sid, model=m, kind=kind, prompt=prompt, prompt_sha256=digest(prompt)))
    for i, r in enumerate(rows, 1):
        r["order"] = i
    return rows


def call_id(job):
    return f"{NS}|{job['id']}"


def body(job):
    r = MODELS[job["model"]]
    return dict(model=r["model"], messages=[{"role": "user", "content": job["prompt"]}], max_tokens=MAX_TOKENS, temperature=TEMPERATURE,
                reasoning=dict(REASONING), usage={"include": True},
                provider=dict(order=[r["endpoint"]], only=[r["endpoint"]], allow_fallbacks=False, require_parameters=True))


def body_sha(b):
    return digest(b)


def worst_call_usd(m):
    pi, po = MODELS[m]["price_ceiling"]
    return (PROMPT_TOKEN_BOUND * pi + MAX_TOKENS * po) / Decimal(1_000_000)


def list_price_usd(m, pt, ct):
    pi, po = MODELS[m]["price_ceiling"]
    return (dec(pt) * pi + dec(ct) * po) / Decimal(1_000_000)


def estimate(jobs, gen_out=80, fc_out=5):
    """Planning estimate at standard prices with prompt tokens ~ chars/4 * 1.2 + 12."""
    tot = {m: Decimal(0) for m in MODELS}
    for j in jobs:
        pi, po = MODELS[j["model"]]["price"]
        pt = Decimal(len(j["prompt"])) / 4 * Decimal("1.2") + 12
        ct = gen_out if j["kind"] == "generate" else fc_out
        tot[j["model"]] += (pt * pi + ct * po) / Decimal(1_000_000)
    worst = sum((worst_call_usd(j["model"]) for j in jobs), Decimal(0))
    return {k: float(round(v, 4)) for k, v in tot.items()} | dict(total=float(round(sum(tot.values()), 4)), worst_case=float(round(worst, 4)))


# ---------- words ----------

WORD = re.compile(r"[^\W_]+(?:['-][^\W_]+)*")


def normalize(text):
    t = unicodedata.normalize("NFKC", text or "").casefold()
    return t.replace("’", "'").replace("‘", "'").replace("‐", "-").replace("‑", "-")


def words(text):
    """Casefolded words; surrounding punctuation dropped, internal apostrophes and hyphens kept."""
    return WORD.findall(normalize(text))


def forecast_word(text):
    """The single word of a valid forecast, else None (invalid: zero or several words)."""
    w = words(text)
    return w[0] if len(w) == 1 else None


def continuation_status(rec, opening):
    """'ok' or the reason the continuation is unusable."""
    if rec is None:
        return "missing"
    content = rec.get("content")
    if rec.get("refusal"):
        return "refusal"
    if rec.get("finish_reason") != "stop":
        return "truncated" if rec.get("finish_reason") == "length" else f"finish_{rec.get('finish_reason')}"
    if not content or not content.strip():
        return "empty"
    w, o = words(content), words(opening)
    if w[:len(o)] == o:
        return "echo"
    if len(w) < 3:
        return "short"
    return "ok"

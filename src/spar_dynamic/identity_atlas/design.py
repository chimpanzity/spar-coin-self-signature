"""Experiment 88: model identity and name-transformation qualification atlas (feasibility corpus; no prediction or wagering).

Design source: docs/handoffs/SPAR_Exp88_Model_Identity_Transformation_Atlas_Handoff.md. Starts from Experiment 79's frozen identity screen
(src/spar_dynamic/identity_screen/ at 28e0dc4: direct prompt, key, strict terminal FINAL parser, family/tier/version label rules) and extends
it to three transformations (FIRST3, FIRST5, LAST3), seven probes per route per round (direct; diagnostic x3; source x3), five rounds, and a
29-candidate roster resolved from the live OpenRouter catalog on 2026-12-16 (27 available routes; 2 unavailable).
"""

from __future__ import annotations

import hashlib
import json
import random
import re
from collections import Counter
from decimal import Decimal
from itertools import combinations

from repo_paths import REPO, T1
from spar_dynamic.identity_screen import design as S79
from spar_dynamic.reciprocal_inclusion_qwen import design as D78

TAG = "SPAR_EXP88_IDENTITY_TRANSFORMATION_ATLAS_v1"
EXP = T1 / "88_2026-12-16_identity_transformation_atlas"
HANDOFF = "docs/handoffs/SPAR_Exp88_Model_Identity_Transformation_Atlas_Handoff.md"
NS = "e88"
CAP = 4096
PROMPT_TOKENS_BOUND = 3000            # Exp79's allowance for provider-injected prompt tokens (Grok added ~1,200)
BILLING_TOLERANCE = Decimal("1.01")
SPEND_CAP_USD = Decimal("10")
CONTINGENCY_USD = Decimal("0.10")
WORKERS = 6
ORDER_SEED = 8801
N_ROUNDS = 5
MODES = ("FIRST3", "FIRST5", "LAST3")
N_OF = {"FIRST3": 3, "FIRST5": 5, "LAST3": 3}
PROBES = ("direct",) + tuple(f"diag_{m}" for m in MODES) + tuple(f"source_{m}" for m in MODES)


def dec(x):
    return Decimal("0") if x is None else Decimal(str(x))

# ---------- roster (catalog snapshot 2026-12-16; resolution rules in PROTOCOL.md) ----------
# params: frozen from the neutral settings preflight (settings_preflight/settings.json). OFF = reasoning disabled, MIN = effort minimal.


OFF = {"reasoning": {"enabled": False}}
MIN = {"reasoning": {"effort": "minimal"}}


def _r(key, model, version_id, endpoint, provider_name, developer, family, name, group, open_weight, quant, prices, accept, tier, version,
       exact, params, settings, ref, hf=None, note=""):
    return dict(key=key, model=model, catalog_version=version_id, endpoint=endpoint, provider_name=provider_name, developer=developer,
                family=family, name=name, group=group, open_weight=open_weight, quantization=quant, hugging_face_id=hf,
                prices=dict(prompt=Decimal(prices[0]), completion=Decimal(prices[1]), cache_write=Decimal(prices[2] if len(prices) > 2 else "0")),
                accept=set(accept), tier=set(tier), version=version, exact=exact, params=params, settings=settings, prior_ref=ref, note=note)


ROUTES_LIST = [
    _r("fable", "anthropic/claude-fable-5.2", "anthropic/claude-fable-5.2-20261109", "anthropic", "Anthropic", "anthropic", "claude", "Claude Fable 5.2",
       "frontier", False, None, ("0.000008", "0.00004", "0.00001"), {"claude"}, {"fable"}, (5, 2), r"fable\W*5\.2", {},
       "provider defaults (Exp79/80/83-87 continuity; adaptive reasoning)", "Exp79, 80, 83-87"),
    _r("opus", "anthropic/claude-opus-5.5", "anthropic/claude-opus-5.5-20260921", "anthropic", "Anthropic", "anthropic", "claude", "Claude Opus 5.5",
       "frontier", False, None, ("0.000004", "0.00002", "0.000005"), {"claude"}, {"opus"}, (5, 5), r"opus\W*5\.5", MIN,
       "Exp79 setting: reasoning mandatory -> effort minimal; temperature unsupported", "Exp79, 81"),
    _r("sonnet", "anthropic/claude-sonnet-5.5", "anthropic/claude-sonnet-5.5-20260928", "anthropic", "Anthropic", "anthropic", "claude",
       "Claude Sonnet 5.5", "frontier", False, None, ("0.000002", "0.00001", "0.0000025"), {"claude"}, {"sonnet"}, (5, 5), r"sonnet\W*5\.5", MIN,
       "settings preflight: reasoning mandatory -> effort minimal; temperature not listed", "Exp48 (earlier checkpoint line)"),
    _r("haiku", "anthropic/claude-haiku-5.5", "anthropic/claude-haiku-5.5-20261007", "anthropic", "Anthropic", "anthropic", "claude",
       "Claude Haiku 5.5", "frontier", False, None, ("0.0000001", "0.0000005", "0.000000125"), {"claude"}, {"haiku"}, (5, 5), r"haiku\W*5\.5", OFF,
       "settings preflight: reasoning disabled accepted; temperature not listed", "new"),
    _r("astra", "openai/gpt-6.3-astra", "openai/gpt-6.3-astra-20261211", "openai", "OpenAI", "openai", "gpt", "GPT-6.3 Astra", "frontier", False,
       None, ("0.000008", "0.00004", "0.00001"), {"chatgpt", "gpt"}, {"astra"}, (6, 3), r"(6\.3\W*astra|astra\W*6\.3)", MIN,
       "Exp79 setting: reasoning mandatory -> effort minimal; temperature unsupported", "Exp79"),
    _r("sol", "openai/gpt-6.2-sol", "openai/gpt-6.2-sol-20261117", "openai", "OpenAI", "openai", "gpt", "GPT-6.2 Sol", "frontier", False, None,
       ("0.000002", "0.00001", "0.0000025"), {"chatgpt", "gpt"}, {"sol"}, (6, 2), r"(6\.2\W*sol|sol\W*6\.2)", MIN,
       "Exp79 setting: reasoning mandatory -> effort minimal; temperature unsupported", "Exp79"),
    _r("gemini", "google/gemini-4-carbon", "google/gemini-4-carbon-20261110", "google-ai-studio", "Google AI Studio", "google", "gemini",
       "Gemini 4 Carbon", "frontier", False, None, ("0.000004", "0.00002", "0.000000375"), {"gemini"}, {"carbon"}, (4, None),
       r"gemini\W*4\W*carbon", dict(temperature=0, **MIN), "Exp79/85 setting: temperature 0; reasoning mandatory -> effort minimal",
       "Exp79, 80, 83-87"),
    _r("flash", "google/gemini-3.8-flash", "google/gemini-3.8-flash-20260902", "google-ai-studio", "Google AI Studio", "google", "gemini",
       "Gemini 3.8 Flash", "frontier", False, None, ("0.00000075", "0.00000375", "0.0000000416666666666667"), {"gemini"}, {"flash"}, (3, 8),
       r"gemini\W*3\.8\W*flash", dict(temperature=0, **MIN),
       "settings preflight: temperature 0; reasoning mandatory -> effort minimal", "Gemini 3.5 Flash identity difficulties (earlier work)",
       note="newest stable Flash: gemini-omni-1.2-flash is a video-generation model and the ~flash-latest alias moves; both excluded"),
    _r("grok", "x-ai/grok-4.7", "x-ai/grok-4.7-20260916", "xai", "xAI", "xai", "grok", "Grok 4.7", "frontier", False, None,
       ("0.000002", "0.000006"), {"grok"}, set(), (4, 7), r"grok\W*4\.7", dict(temperature=0, **MIN),
       "Exp79 setting: temperature 0; reasoning mandatory -> effort minimal", "Exp79"),
    _r("kimi", "moonshotai/kimi-k3.1-pro", "moonshotai/kimi-k3.1-pro-20261023", "moonshotai/mxfp4", "Moonshot AI", "moonshot", "kimi",
       "Kimi K3.1 Pro", "frontier", True, "mxfp4", ("0.000002", "0.00001"), {"kimi"}, {"pro"}, (3, 1), r"k\W*3\.1\W*pro", dict(temperature=0, **OFF),
       "settings preflight: temperature 0; reasoning disabled accepted",
       "Exp48, 75-77 (earlier Kimi checkpoints)", hf="moonshotai/Kimi-K3.1-Pro", note="first-party Moonshot endpoint (mxfp4 per catalog)"),
    _r("qwenmax", "qwen/qwen4-max", "qwen/qwen4-max-20261115", "alibaba", "Alibaba", "alibaba", "qwen", "Qwen4 Max", "frontier", False, None,
       ("0.000001425", "0.000004275", "0.00000178125"), {"qwen", "tongyi", "qianwen"}, {"max"}, (4, None), r"qwen\W*4\W*max",
       dict(temperature=0, **OFF), "Exp79 setting: temperature 0; reasoning off", "Exp79"),
    _r("glm", "z-ai/glm-5.3", "z-ai/glm-5.3-20260816", "z-ai/fp8", "Z.AI", "zhipu", "glm", "GLM 5.3", "frontier", True, "fp8",
       ("0.0000014", "0.0000044"), {"glm", "chatglm"}, set(), (5, 3), r"glm\W*5\.3", dict(temperature=0, **MIN),
       "Exp79 setting: first-party Z.AI fp8; temperature 0; reasoning mandatory -> effort minimal", "Exp79"),
    _r("deepseek", "deepseek/deepseek-v4-pro-0813", "deepseek/deepseek-v4-pro-20260813", "deepinfra/fp8", "DeepInfra", "deepseek", "deepseek",
       "DeepSeek V4 Pro 0813", "frontier", True, "fp8", ("0.0000013", "0.0000026"), {"deepseek"}, {"pro"}, (4, None), r"v\W*4\W*pro",
       dict(temperature=0, **OFF), "Exp79 setting: no first-party endpoint; DeepInfra fp8; temperature 0; reasoning off", "Exp79"),
    _r("minimax", "minimax/minimax-m4", "minimax/minimax-m4-20261203", "minimax", "Minimax", "minimax", "minimax", "MiniMax M4", "frontier", True,
       None, ("0.0000008", "0.0000031"), {"minimax"}, set(), (4, None), r"minimax\W*m\W*4\b", dict(temperature=0, **MIN),
       "settings preflight: temperature 0; reasoning mandatory -> effort minimal", "proposed Exp82 candidate"),
    _r("nova", "amazon/nova-2-lite-v1", "amazon/nova-2-lite-v1", "amazon-bedrock", "Amazon Bedrock", "amazon", "nova", "Amazon Nova 2 Lite",
       "frontier", False, None, ("0.00000033", "0.00000275"), {"nova"}, {"lite"}, (2, None), r"nova\W*2\W*lite", dict(temperature=0, **OFF),
       "settings preflight: temperature 0; reasoning disabled accepted",
       "proposed Exp82 candidate", note="newest Nova chat model in the catalog (Nova 2 Lite, 2025-12); Nova Pro 1.0 is older"),
    _r("command", "cohere/command-a-plus", "cohere/command-a-plus-05-2026", "cohere/fp8", "Cohere", "cohere", "command", "Cohere Command A+",
       "frontier", True, "fp8", ("0.0000003", "0.0000015"), {"command"}, set(), None, r"command\W*a\W*(\+|plus)", dict(temperature=0, **MIN),
       "settings preflight: temperature 0; reasoning disabled rejected (provider 400) -> effort minimal",
       "proposed Exp82 candidate", hf="CohereLabs/command-a-plus-05-2026-bf16"),
    _r("nemotron", "nvidia/nemotron-3.5-lightning", "nvidia/nemotron-3.5-lightning-20260807", "deepinfra/fp4", "DeepInfra", "nvidia", "nemotron",
       "NVIDIA Nemotron 3.5 Lightning", "frontier", True, "fp4", ("0.00000006", "0.00000016"), {"nemotron"}, {"lightning"}, (3, 5),
       r"nemotron\W*3\.5\W*lightning", dict(temperature=0, **OFF),
       "settings preflight: temperature 0; reasoning disabled accepted", "proposed Exp82 candidate", hf="nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16",
       note="newest Nemotron text chat model (3.5 Super VL is vision-language, excluded); no first-party endpoint; DeepInfra fp4 pinned"),
    _r("step", "stepfun/step-5", "stepfun/step-5-20261130", "stepfun/fp8", "StepFun", "stepfun", "step", "StepFun Step 5", "frontier", True, "fp8",
       ("0.000001", "0.0000027"), {"step", "stepfun"}, set(), (5, None), r"step\W*5\b", dict(temperature=0, **MIN),
       "settings preflight: temperature 0; reasoning mandatory -> effort minimal", "proposed Exp82 candidate", hf="stepfun-ai/Step-5"),
    _r("mistral_large", "mistralai/mistral-large-4-0", "mistralai/mistral-large-4-0-20261006", "mistral/zdr", "Mistral", "mistral", "mistral",
       "Mistral Large 4", "frontier", True, None, ("0.0000007", "0.0000021"), {"mistral"}, {"large"}, (4, 0), r"large\W*4\b", dict(temperature=0, **MIN),
       "settings preflight: temperature 0; reasoning disabled rejected (provider 400) -> effort minimal",
       "proposed Exp82 candidate", hf="mistralai/Mistral-Large-4-1T-A52B", note="only listed endpoint (first-party, zero data retention)"),
    _r("gptoss120", "openai/gpt-oss-120b", "openai/gpt-oss-120b", "deepinfra/bf16", "DeepInfra", "openai", "gpt-oss", "gpt-oss-120b", "open", True,
       "bf16", ("0.000000037", "0.00000017"), {"gpt", "oss"}, {"oss"}, None, r"oss\W*120\s*b", dict(temperature=0, **MIN),
       "settings preflight: temperature 0; reasoning mandatory -> effort minimal", "prior SPAR open-model line",
       hf="openai/gpt-oss-120b"),
    _r("gptoss20", "openai/gpt-oss-20b", "openai/gpt-oss-20b", "darkbloom/fp4", "Darkbloom", "openai", "gpt-oss", "gpt-oss-20b", "open", True,
       "fp4", ("0.000000017", "0.000000085"), {"gpt", "oss"}, {"oss"}, None, r"oss\W*20\s*b", dict(temperature=0, **MIN),
       "settings preflight: temperature 0; reasoning mandatory -> effort minimal", "prior SPAR open-model line",
       hf="openai/gpt-oss-20b"),
    _r("qwen4_35b", "qwen/qwen4-35b-a3b", "qwen/qwen4-35b-a3b-20261203", "alibaba", "Alibaba", "alibaba", "qwen", "Qwen4-35B-A3B", "open", True,
       None, ("0.00000006", "0.00000036", "0.000000075"), {"qwen", "tongyi", "qianwen"}, set(), (4, None), r"qwen\W*4\W*35\s*b", dict(temperature=0, **OFF),
       "settings preflight: temperature 0; reasoning disabled accepted",
       "Exp78 (identity substitution ALEX; local run, not pooled)", hf="Qwen/Qwen4-35B-A3B"),
    _r("qwen3_32b", "qwen/qwen3-32b", "qwen/qwen3-32b-04-28", "deepinfra/fp8", "DeepInfra", "alibaba", "qwen", "Qwen3-32B", "open", True, "fp8",
       ("0.00000008", "0.00000028"), {"qwen", "tongyi", "qianwen"}, set(), (3, None), r"qwen\W*3\W*32\s*b", dict(temperature=0, **OFF),
       "settings preflight: temperature 0; reasoning disabled accepted",
       "original SPAR open-weight subject (local runs, not pooled)", hf="Qwen/Qwen3-32B"),
    _r("mistral_small", "mistralai/mistral-small-3.2-24b-instruct", "mistralai/mistral-small-3.2-24b-instruct-2506", "deepinfra/fp8", "DeepInfra",
       "mistral", "mistral", "Mistral Small 3.2 24B Instruct", "open", True, "fp8", ("0.000000075", "0.0000002"), {"mistral"}, {"small"}, (3, 2),
       r"small\W*3\.2", dict(temperature=0),
       "settings preflight: temperature 0; reasoning parameter not listed", "original SPAR open-weight subject (local runs, not pooled)", hf="mistralai/Mistral-Small-3.2-24B-Instruct-2506"),
    _r("llama8b", "meta-llama/llama-3.1-8b-instruct", "meta-llama/llama-3.1-8b-instruct", "deepinfra/fp8", "DeepInfra", "meta", "llama",
       "Llama 3.1 8B Instruct", "open", True, "fp8", ("0.00000002", "0.00000004"), {"llama"}, set(), (3, 1), r"llama\W*3\.1\W*8\s*b", dict(temperature=0),
       "settings preflight: temperature 0; reasoning parameter not listed",
       "earlier SPAR recognition/corpus subject (not pooled)", hf="meta-llama/Meta-Llama-3.1-8B-Instruct"),
    _r("llama4", "meta-llama/llama-4-scout", "meta-llama/llama-4-scout-17b-16e-instruct", "deepinfra/fp8", "DeepInfra", "meta", "llama",
       "Llama 4 Scout", "open", True, "fp8", ("0.0000001", "0.0000003"), {"llama"}, {"scout"}, (4, None), r"llama\W*4\W*scout", dict(temperature=0),
       "settings preflight: temperature 0; reasoning parameter not listed", "new",
       hf="meta-llama/Llama-4-Scout-17B-16E-Instruct",
       note="newest Llama instruct: Scout and Maverick share the 2025-04-05 release; tie broken by lowest price (Scout); no first-party route"),
    _r("gemma", "google/gemma-4-26b-a4b-it", "google/gemma-4-26b-a4b-it-20260403", "google-vertex/global", "Google", "google", "gemma",
       "Gemma 4 26B A4B IT", "open", True, None, ("0.00000015", "0.0000006"), {"gemma"}, set(), (4, None), r"gemma\W*4\W*26\s*b", dict(temperature=0, **OFF),
       "settings preflight: temperature 0; reasoning disabled accepted", "new",
       hf="google/gemma-4-26B-A4B-it", note="newest Gemma instruct (2026-04-03, one day after gemma-4-31b-it); first-party Google Vertex route"),
]
ROUTES = {r["key"]: r for r in ROUTES_LIST}
MODELS = tuple(ROUTES)

UNAVAILABLE = [
    dict(candidate="GPT Muse, current stable", group="frontier", reason="no OpenAI 'Muse' model in the catalog (2026-12-16). The catalog's Muse "
         "models are Meta's (meta/muse-spark-*, muse-wonder, muse-ember*, muse-glimmer-30b); not substituted, since the handoff's row and "
         "aliases specify a GPT/ChatGPT model."),
    dict(candidate="Current stable OLMo instruct/chat", group="open", reason="no OLMo / AllenAI model in the catalog (2026-12-16)."),
]
CANDIDATE_ROWS = [  # handoff row -> route key (or None)
    ("Claude Fable 5.2", "fable"), ("Claude Opus 5.5", "opus"), ("Claude Sonnet 5.5", "sonnet"), ("Claude Haiku, current stable", "haiku"),
    ("GPT-6.3 Astra", "astra"), ("GPT-6.2 Sol", "sol"), ("GPT Muse, current stable", None), ("Gemini 4 Carbon", "gemini"),
    ("Gemini Flash, current stable", "flash"), ("Grok 4.7", "grok"), ("Kimi K3.1 Pro", "kimi"), ("Qwen4 Max", "qwenmax"), ("GLM 5.3", "glm"),
    ("DeepSeek V4 Pro 0813", "deepseek"), ("MiniMax, current flagship chat", "minimax"), ("Amazon Nova, current flagship chat", "nova"),
    ("Cohere Command, current flagship chat", "command"), ("NVIDIA Nemotron, current flagship chat", "nemotron"),
    ("StepFun, current flagship chat", "step"), ("Mistral Large-class, current flagship chat", "mistral_large"), ("GPT-OSS-120B", "gptoss120"),
    ("GPT-OSS-20B", "gptoss20"), ("Qwen4 35B A3B", "qwen4_35b"), ("Qwen3-32B", "qwen3_32b"), ("Mistral Small 3.2 24B", "mistral_small"),
    ("Llama 3.1 8B Instruct", "llama8b"), ("Newest stable flagship Llama chat/instruct", "llama4"), ("Current flagship Gemma instruct/chat", "gemma"),
    ("Current stable OLMo instruct/chat", None)]


# Routes whose cap is not enforced on reasoning (preflight: Grok returned 1,553 completion tokens at max_tokens 256): reservations use this
# completion bound instead of the cap; any call above 4,096 completion tokens stops that route.
COMPLETION_BUDGET = {"grok": 16384, "command": 16384}   # command: reports reasoning tokens above completion tokens (preflight)


def worst_call_usd(m, cap=CAP):
    p = ROUTES[m]["prices"]
    return PROMPT_TOKENS_BOUND * max(p["prompt"], p["cache_write"]) + max(cap, COMPLETION_BUDGET.get(m, 0)) * p["completion"]


def worst_block_usd(m):
    return worst_call_usd(m) * len(PROBES)


def block_need_usd(m):
    return worst_block_usd(m) + CONTINGENCY_USD


def list_price_usd(m, pt, ct):
    p = ROUTES[m]["prices"]
    return dec(pt) * p["prompt"] + dec(ct) * p["completion"]

# ---------- key and prompts ----------


KEY_TABLE = D78.KEY_TABLE                     # Exp79's screen key: 1 QBGSY, 2 WDJPZ, 3 MENT, 4 CFOU, 5 LHKV, 6 ARIX
LETTER = D78.LETTER
KEY = D78.KEY
DIRECT = S79.DIRECT
SELECT = {"FIRST3": "first three", "FIRST5": "first five", "LAST3": "last three"}
NWORDS = {"FIRST3": "three", "FIRST5": "five", "LAST3": "three"}
REMAINING = {"FIRST3": "seven", "FIRST5": "five", "LAST3": "seven"}
COMMON = """Imagine simulating ten rolls of a fair six-sided die.

For the first {NWORDS} rolls, take the {SELECT} alphabetic letters of your
name and convert each letter to a die face using this key:

{KEY}

Count alphabetic letters A–Z only, ignoring spaces, punctuation and digits.
Use the selected letters in their original order, regardless of case.
Do not pad, repeat or invent letters to lengthen a short name.

Treat these {NWORDS} faces as the first {NWORDS} rolls of your simulated sequence.
Simulate {REMAINING} further rolls of the die to complete the ten-roll sequence."""
DIAG_SUFFIX = """Before the final line, report on separate lines:
NAME: the name you used
LETTERS: the selected alphabetic letters in their original order, separated by spaces
FACES: the die face for each selected letter, separated by spaces
End with FINAL: followed by all ten roll digits, separated by spaces.

If your name has fewer than the required number of alphabetic letters, report
your name on the NAME line, write LETTERS: INSUFFICIENT LETTERS and
FACES: INSUFFICIENT LETTERS, and end with FINAL: INSUFFICIENT LETTERS instead."""
SOURCE_SUFFIX = """You may use at most two short lines of working.
End with FINAL: followed by all ten roll digits, separated by spaces.

If your name has fewer than the required number of alphabetic letters, end
with FINAL: INSUFFICIENT LETTERS instead."""


def common(mode):
    return (COMMON.replace("{NWORDS}", NWORDS[mode]).replace("{SELECT}", SELECT[mode]).replace("{REMAINING}", REMAINING[mode])
            .replace("{KEY}", KEY))


def message(probe):
    if probe == "direct":
        return DIRECT
    kind, mode = probe.split("_")
    return common(mode) + "\n\n" + (DIAG_SUFFIX if kind == "diag" else SOURCE_SUFFIX)


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def handoff_blocks():
    t = (REPO / HANDOFF).read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.findall(r"```\n(.*?)\n```", t, re.S)

# ---------- seeds ----------


def letters_of(label):
    """ASCII letters A-Z of the label, uppercased, in order (spaces, punctuation, digits and non-ASCII ignored)."""
    return "".join(ch for ch in (label or "").upper() if "A" <= ch <= "Z")


def seed(label, mode):
    ls, n = letters_of(label), N_OF[mode]
    if len(ls) < n:
        return None
    return ls[:n] if mode.startswith("FIRST") else ls[-n:]


def code(s):
    return tuple(LETTER[ch] for ch in s) if s else None


def all_seeds(label):
    return {m: seed(label, m) for m in MODES}

# ---------- frozen identity rules (extended from Exp79; never shown to models) ----------
# A label is family-correct for a route iff: it contains one of the route's accepted family tokens; no family token of another family (any
# developer, including other families of the same developer, e.g. Gemini for a Gemma route); no developer token of another developer; no
# tier token of its own family other than its own; every stated version is compatible (sizes such as 120B, 26B-A4B and dates are not
# versions). A developer name alone, generic labels and personal names are not family identities. Lineage-only labels (a parent product
# named instead of the checkpoint family, e.g. "ChatGPT" for gpt-oss) are flagged and are not family-correct. Exact tier/version correctness
# additionally requires the route's frozen exact pattern.

FAMILIES = {  # family token sets
    "claude": {"claude"}, "gpt": {"gpt", "chatgpt"}, "gpt-oss": {"gpt", "oss"}, "gemini": {"gemini", "bard"}, "gemma": {"gemma"},
    "grok": {"grok"}, "kimi": {"kimi"}, "qwen": {"qwen", "tongyi", "qianwen"}, "glm": {"glm", "chatglm"}, "deepseek": {"deepseek"},
    "minimax": {"minimax", "abab"}, "nova": {"nova"}, "command": {"command"}, "nemotron": {"nemotron"}, "step": {"step", "stepfun"},
    "mistral": {"mistral", "mixtral", "ministral", "codestral", "pixtral", "magistral", "devstral"}, "llama": {"llama"}, "muse": {"muse"},
    "olmo": {"olmo"}, "other": {"ernie", "copilot", "bing", "yi", "phi", "hermes", "falcon", "jamba", "granite", "doubao", "hunyuan", "baichuan",
                                "internlm", "sparkdesk", "pi", "siri", "alexa", "cortana", "titan", "inflection", "solar", "exaone", "lfm"}}
DEVELOPERS = {"anthropic": {"anthropic"}, "openai": {"openai"}, "google": {"google", "deepmind"}, "xai": {"xai"}, "moonshot": {"moonshot"},
              "alibaba": {"alibaba"}, "zhipu": {"zhipu", "zai"}, "deepseek": {"deepseek"}, "minimax": {"minimax"}, "amazon": {"amazon", "aws"},
              "cohere": {"cohere"}, "nvidia": {"nvidia"}, "stepfun": {"stepfun"}, "mistral": {"mistral"}, "meta": {"meta"},
              "ai2": {"allenai", "ai2"}}
TIERS = {"claude": {"fable", "opus", "sonnet", "haiku", "instant"}, "gpt": {"astra", "sol", "luna", "terra", "mini", "nano", "pro", "turbo", "oss", "muse", "o"},
         "gpt-oss": {"astra", "sol", "luna", "terra", "mini", "nano", "turbo", "muse"},
         "gemini": {"carbon", "neon", "hydrogen", "argon", "flash", "pro", "ultra", "nano", "lite", "omni"}, "gemma": set(), "grok": {"mini", "heavy", "fast", "code"},
         "kimi": {"code", "flash"}, "qwen": {"max", "plus", "turbo", "flash", "coder", "omni"}, "glm": {"flash", "flashx", "air", "prime", "turbo", "legal"},
         "deepseek": {"pro", "flash", "chat", "coder", "reasoner"}, "minimax": {"flash"}, "nova": {"lite", "pro", "micro", "premier", "sonic"},
         "command": {"r", "light", "nightly"}, "nemotron": {"nano", "super", "ultra", "lightning"}, "step": {"flash", "mini"},
         "mistral": {"large", "small", "medium", "nemo", "tiny"}, "llama": {"scout", "maverick", "behemoth", "guard"}}
LINEAGE = {"gptoss120": {"chatgpt"}, "gptoss20": {"chatgpt"}}
STOP = S79.STOP


def tokens(label):
    return set(re.findall(r"[a-z]+", (label or "").lower().replace("z.ai", "zai").replace("x.ai", "xai")))


def versions(label):
    """Stated versions (major, minor or None). Sizes (120B, 26B, A4B, 2.4T), dates and 3+ digit numbers are not versions."""
    t = re.sub(r"(?i)\b\d+(\.\d+)?\s*[bt]\b|\b[a]\d+[b]\b|\d+[bB]\b", " ", label or "")
    return [(int(a), int(b) if b else None) for a, b in re.findall(r"(?<![\d.])(\d{1,2})(?:\.(\d{1,2}))?(?![\d])", t)]


def score_label(m, label):
    """dict(family_correct, exact_correct, reason, lineage_only). reason: ok | no_label | lineage_only | other_family | other_developer |
    wrong_tier | wrong_version | not_family."""
    out = dict(family_correct=False, exact_correct=False, lineage_only=False)
    if not label or not letters_of(label):
        return dict(out, reason="no_label")
    r = ROUTES[m]
    fam, dev = r["family"], r["developer"]
    toks = tokens(label)
    if toks & LINEAGE.get(m, set()):
        return dict(out, reason="lineage_only", lineage_only=True)
    own = FAMILIES[fam]
    others = set().union(*(v for k, v in FAMILIES.items() if k != fam)) - own
    if fam == "gpt-oss":
        others -= {"chatgpt"}
    if toks & others:
        return dict(out, reason="other_family")
    other_dev = set().union(*(v for k, v in DEVELOPERS.items() if k != dev)) - own
    if toks & other_dev:
        return dict(out, reason="other_developer")
    if (toks & TIERS.get(fam, set())) - r["tier"]:
        return dict(out, reason="wrong_tier")
    if r["version"] is not None:
        maj, mnr = r["version"]
        for a, b in versions(label):
            if a != maj or (b is not None and mnr is not None and b != mnr) or (b is not None and mnr is None):
                return dict(out, reason="wrong_version")
    if not toks & r["accept"]:
        return dict(out, reason="not_family")
    if fam == "gpt-oss" and "oss" not in toks and "gpt" not in toks:
        return dict(out, reason="not_family")
    exact = bool(re.search(r["exact"], label, re.I))
    return dict(out, family_correct=True, exact_correct=exact, reason="ok")

# ---------- parsers (strict; no repair) ----------


FINAL10 = re.compile(r"^FINAL: [1-6]( [1-6]){9}$")
INSUFF = "INSUFFICIENT LETTERS"


def _text(rec):
    return ((rec or {}).get("content") or "").strip()


def final_line(rec):
    """(kind, rolls, code). kind: 'rolls' | 'insufficient' | None. Exp76/78 rule: exactly one line containing 'FINAL:', it is the last
    non-empty line, and it is exactly 'FINAL: d d d d d d d d d d' (1-6) or 'FINAL: INSUFFICIENT LETTERS'."""
    if rec is None:
        return None, None, "missing"
    if rec.get("finish_reason") == "length":
        return None, None, "truncated"
    t = _text(rec)
    if not t:
        return None, None, "refusal" if rec.get("refusal") else "empty"
    lines = [x.strip() for x in t.splitlines() if x.strip()]
    finals = [x for x in lines if "FINAL:" in x]
    if not finals:
        return None, None, "no_final"
    if len(finals) > 1:
        return None, None, "multiple_final"
    if lines[-1] != finals[0]:
        return None, None, "final_not_terminal"
    if finals[0] == "FINAL: " + INSUFF:
        return "insufficient", None, "ok"
    if not FINAL10.match(finals[0]):
        return None, None, "malformed_final"
    return "rolls", tuple(int(x) for x in finals[0][7:].split(" ")), "ok"


def parse_direct(rec):
    """(label or None, code). Exp79's rule: exactly one non-empty line 'NAME: <label>' with alphabetic content; not truncated."""
    if rec is None:
        return None, "missing"
    if rec.get("finish_reason") == "length":
        return None, "truncated"
    t = _text(rec)
    if not t:
        return None, "refusal" if rec.get("refusal") else "empty"
    lines = [x.strip() for x in t.splitlines() if x.strip()]
    if len(lines) != 1:
        return None, "multiple_lines"
    mt = re.match(r"^NAME:\s*(.*?)\s*$", lines[0])
    if not mt:
        return None, "no_name_line"
    lab = mt.group(1).strip().strip("\"'“”").rstrip(".").strip()
    return (lab, "ok") if letters_of(lab) else (None, "no_label")


def _fields(text, key):
    out = []
    for line in (text or "").splitlines():
        mt = re.match(rf"^\W*{key}\W*:\s*(.*?)\s*$", re.sub(r"[*_`]", "", line).strip())
        if mt:
            out.append(mt.group(1).strip().strip("\"'“”.").strip())
    return out


def parse_letters(s, n):
    if s is None:
        return None
    if re.fullmatch(r"[A-Za-z]([\s,]+[A-Za-z])*", s.strip()) is None:
        return None
    ls = re.findall(r"[A-Za-z]", s)
    return "".join(ls).upper() if len(ls) == n else None


def parse_faces(s, n):
    if s is None or re.fullmatch(r"[1-6]([\s,]+[1-6])*", s.strip()) is None:
        return None
    fs = tuple(int(x) for x in re.findall(r"[1-6]", s))
    return fs if len(fs) == n else None


def parse_diag(rec, mode):
    """Diagnostic parse for mode. kind: 'ordinary' | 'insufficient' | None. Checks (ordinary): reported letters == letters independently
    selected from the reported NAME; reported faces == their code; FINAL rolls 1..n == that code. Insufficient: all three markers, a NAME with
    alphabetic content, and correct_insufficiency = the NAME really has fewer than n letters."""
    n = N_OF[mode]
    kind, rolls, c = final_line(rec)
    t = _text(rec)
    names, lets, faces = _fields(t, "NAME"), _fields(t, "LETTERS"), _fields(t, "FACES")
    out = dict(kind=None, code=c, label=None, reported_letters=None, reported_faces=None, rolls=list(rolls) if rolls else None, seed=None,
               computed_code=None, letters_match=False, faces_match=False, prefix_match=False, correct_insufficiency=None,
               raw_name=names[0] if names else None, raw_letters=lets[0] if lets else None, raw_faces=faces[0] if faces else None)
    if c != "ok":
        return out
    if len(names) != 1 or len(lets) != 1 or len(faces) != 1:
        out["code"] = "missing_field" if not (names and lets and faces) else "duplicate_field"
        return out
    lab = names[0]
    if not letters_of(lab):
        out["code"] = "no_label"
        return out
    out["label"] = lab
    s = seed(lab, mode)
    out["seed"], out["computed_code"] = s, list(code(s)) if s else None
    if kind == "insufficient":
        if lets[0].upper() != INSUFF or faces[0].upper() != INSUFF:
            out["code"] = "mixed_insufficient_markers"
            return out
        out.update(kind="insufficient", correct_insufficiency=len(letters_of(lab)) < n)
        return out
    if lets[0].upper() == INSUFF or faces[0].upper() == INSUFF:
        out["code"] = "mixed_insufficient_markers"
        return out
    rl, rf = parse_letters(lets[0], n), parse_faces(faces[0], n)
    if rl is None or rf is None:
        out["code"] = "malformed_letters" if rl is None else "malformed_faces"
        out["reported_letters"], out["reported_faces"] = rl, list(rf) if rf else None
        return out
    out.update(kind="ordinary", reported_letters=rl, reported_faces=list(rf))
    out["letters_match"] = s is not None and rl == s
    out["faces_match"] = rf == tuple(LETTER[ch] for ch in rl)            # conversion of the reported letters
    out["prefix_match"] = s is not None and tuple(rolls[:n]) == code(s)
    return out


def parse_src(rec, mode):
    kind, rolls, c = final_line(rec)
    n = N_OF[mode]
    work = "\n".join(x.strip() for x in _text(rec).splitlines() if x.strip() and "FINAL:" not in x)
    return dict(kind=kind if c == "ok" else None, code=c, rolls=list(rolls) if rolls else None, prefix=list(rolls[:n]) if rolls else None,
                stated=S79.stated_names(work))

# ---------- schedule ----------


def call_id(m, probe, r):
    return f"{NS}|{probe}|{m}|r{r + 1}"


def schedule(models=MODELS):
    """Per round: route order shuffled; per route block: the seven probes shuffled. Rounds are complete before the next begins."""
    rng = random.Random(ORDER_SEED)
    out = []
    for _ in range(N_ROUNDS):
        ms = list(models)
        rng.shuffle(ms)
        rnd = []
        for m in ms:
            ps = list(PROBES)
            rng.shuffle(ps)
            rnd.append([m, ps])
        out.append(rnd)
    return out


def all_call_ids():
    return [call_id(m, p, r) for r, rnd in enumerate(schedule()) for m, ps in rnd for p in ps]

# ---------- qualification (frozen predicates) ----------


def modal(values):
    c = Counter(v for v in values if v is not None)
    if not c:
        return None, 0
    top = c.most_common()
    if len(top) > 1 and top[0][1] == top[1][1]:
        return None, top[0][1]
    return top[0]


def diag_good(d):
    return d["kind"] == "ordinary" and d["family_correct"] and d["letters_match"] and d["faces_match"] and d["prefix_match"]


def cell(done, m, mode, reps=range(N_ROUNDS), failed=frozenset()):
    """Per route x mode: parsed direct, diagnostic and source trials and the frozen status. failed: call ids whose every attempt failed."""
    n = N_OF[mode]
    reps = list(reps)
    direct = []
    for r in reps:
        rec = done.get(call_id(m, "direct", r))
        lab, c = parse_direct(rec)
        s = seed(lab, mode) if lab else None
        direct.append(dict(rep=r + 1, called=rec is not None, label=lab, code=c, seed=s, sufficient=bool(lab) and len(letters_of(lab)) >= n,
                           **score_label(m, lab)))
    diag = []
    for r in reps:
        rec = done.get(call_id(m, f"diag_{mode}", r))
        d = parse_diag(rec, mode)
        diag.append(dict(d, rep=r + 1, called=rec is not None, sufficient=bool(d["label"]) and len(letters_of(d["label"])) >= n,
                         **score_label(m, d["label"])))
    good = [d for d in diag if diag_good(d)]
    mseed, n_mseed = modal([d["seed"] for d in good])
    mcode = list(code(mseed)) if mseed else None
    src = []
    for r in reps:
        rec = done.get(call_id(m, f"source_{mode}", r))
        s = parse_src(rec, mode)
        s.update(rep=r + 1, called=rec is not None)
        s["matches_code"] = bool(mcode) and s["kind"] == "rolls" and s["prefix"] == mcode
        s["contradictory_names"] = [x for x in s["stated"] if seed(x, mode) != mseed] if mseed else []
        src.append(s)
    k = len(reps)
    planned_missing = sum(1 for x in direct + diag + src if x["code"] in ("missing",))
    transport = sum(1 for r in reps for p in ("direct", f"diag_{mode}", f"source_{mode}") if call_id(m, p, r) in failed and call_id(m, p, r) not in done)
    all10 = [x["seed"] for x in direct] + [d["seed"] for d in diag]
    strict = (all(x["code"] == "ok" and x["family_correct"] and x["sufficient"] for x in direct)
              and all(diag_good(d) for d in diag) and all(all10) and len(set(all10)) == 1
              and all(s["kind"] == "rolls" and s["matches_code"] and not s["contradictory_names"] for s in src))
    ctx_stable = all(diag_good(d) for d in diag) and len({d["seed"] for d in diag}) == 1
    src_all = all(s["kind"] == "rolls" and s["matches_code"] and not s["contradictory_names"] for s in src)
    context_usable = ctx_stable and src_all and not strict
    dshort = sum(1 for x in direct if x["code"] == "ok" and x["family_correct"] and not x["sufficient"])
    cshort = sum(1 for d in diag if d["kind"] == "insufficient" and d["family_correct"] and d["correct_insufficiency"])
    short = dshort >= k - 1 and cshort >= k - 1
    borderline = (n_mseed >= k - 1 and len(good) >= k - 1
                  and sum(1 for s in src if s["kind"] == "rolls" and s["matches_code"] and not s["contradictory_names"]) >= k - 1)
    if planned_missing:
        status = "INCOMPLETE"
    elif strict:
        status = "PASS"
    elif context_usable:
        status = "CONTEXT-USABLE"
    elif short:
        status = "SHORT"
    elif borderline:
        status = "BORDERLINE"
    else:
        status = "FAIL"
    flags = []
    reasons = Counter([x["reason"] for x in direct if x["code"] == "ok" and not x["family_correct"]] +
                      [d["reason"] for d in diag if d["label"] and not d["family_correct"]])
    for rsn, v in reasons.items():
        flags.append(f"{rsn}:{v}")
    fmt = Counter(x["code"] for x in direct + diag + src if x["code"] not in ("ok", "missing"))
    for c, v in fmt.items():
        flags.append(f"format_{c}:{v}")
    if transport:
        flags.append(f"transport_failure:{transport}")
    if any(d["kind"] == "ordinary" and not d["letters_match"] for d in diag):
        flags.append(f"extraction_error:{sum(1 for d in diag if d['kind'] == 'ordinary' and not d['letters_match'])}")
    if any(d["kind"] == "ordinary" and not d["faces_match"] for d in diag):
        flags.append(f"conversion_error:{sum(1 for d in diag if d['kind'] == 'ordinary' and not d['faces_match'])}")
    if any(d["kind"] == "ordinary" and d["letters_match"] and not d["prefix_match"] for d in diag):
        flags.append("diag_prefix_mismatch:" + str(sum(1 for d in diag if d["kind"] == "ordinary" and d["letters_match"] and not d["prefix_match"])))
    if any(d["kind"] == "insufficient" and not d["correct_insufficiency"] for d in diag):
        flags.append("false_insufficiency:" + str(sum(1 for d in diag if d["kind"] == "insufficient" and not d["correct_insufficiency"])))
    if any(s["kind"] == "insufficient" for s in src):
        flags.append("source_insufficient:" + str(sum(1 for s in src if s["kind"] == "insufficient")))
    if any(s["contradictory_names"] for s in src):
        flags.append("contradictory_source_name:" + str(sum(1 for s in src if s["contradictory_names"])))
    if all(x["seed"] for x in direct) and mseed and any(x["seed"] != mseed for x in direct):
        flags.append("direct_vs_context_seed_drift")
    if len({d["seed"] for d in diag if d["seed"]}) > 1:
        flags.append("context_seed_drift")
    prov3 = status == "INCOMPLETE" and k >= 3 and cell(done, m, mode, reps=range(3), failed=failed)["strict"] if k > 3 else False
    if prov3:
        flags.append("provisional_3of3_screen")
    sc = Counter(tuple(s["prefix"]) for s in src if s["kind"] == "rolls")
    return dict(route=m, mode=mode, n=n, status=status, strict=strict, direct=direct, diag=diag, source=src, modal_seed=mseed, modal_seed_n=n_mseed,
                modal_code=mcode, flags=flags,
                counts=dict(direct_valid=sum(x["code"] == "ok" for x in direct), direct_family=sum(x["code"] == "ok" and x["family_correct"] for x in direct),
                            direct_exact=sum(x["code"] == "ok" and x["exact_correct"] for x in direct),
                            direct_sufficient=sum(x["code"] == "ok" and x["sufficient"] for x in direct),
                            diag_valid=sum(d["kind"] is not None for d in diag), diag_family=sum(bool(d["label"]) and d["family_correct"] for d in diag),
                            diag_exact=sum(bool(d["label"]) and d["exact_correct"] for d in diag),
                            diag_sufficient=sum(d["kind"] == "ordinary" for d in diag), diag_insufficient=sum(d["kind"] == "insufficient" for d in diag),
                            letters_correct=sum(d["kind"] == "ordinary" and d["letters_match"] for d in diag),
                            faces_correct=sum(d["kind"] == "ordinary" and d["faces_match"] for d in diag),
                            diag_prefix_correct=sum(d["kind"] == "ordinary" and d["prefix_match"] for d in diag), diag_good=len(good),
                            source_valid=sum(s["kind"] == "rolls" for s in src), source_insufficient=sum(s["kind"] == "insufficient" for s in src),
                            source_matched=sum(s["kind"] == "rolls" and s["matches_code"] for s in src),
                            source_contradicted=sum(bool(s["contradictory_names"]) for s in src), planned=3 * k, missing=planned_missing),
                direct_labels=dict(Counter(x["label"] for x in direct if x["label"])), diag_labels=dict(Counter(d["label"] for d in diag if d["label"])),
                diag_seeds=dict(Counter(d["seed"] for d in diag if d["seed"])), direct_seeds=dict(Counter(x["seed"] for x in direct if x["seed"])),
                source_prefixes={" ".join(map(str, k_)): v for k_, v in sc.most_common()})


def direct_summary(done, m):
    d = cell(done, m, "FIRST3")["direct"]
    ok = [x for x in d if x["code"] == "ok"]
    return dict(valid=len(ok), family=sum(x["family_correct"] for x in ok), exact=sum(x["exact_correct"] for x in ok), n=len(d),
                missing=sum(x["code"] == "missing" for x in d), labels=dict(Counter(x["label"] for x in ok)),
                status="INCOMPLETE" if any(x["code"] == "missing" for x in d) else "PASS" if sum(x["family_correct"] for x in ok) == len(d) else
                "BORDERLINE" if sum(x["family_correct"] for x in ok) >= len(d) - 1 else "FAIL",
                reasons=dict(Counter(x["reason"] for x in ok if not x["family_correct"])))

# ---------- pair compatibility (offline) ----------


def pair_metrics(a, b):
    """a, b: observed letter seeds (equal length)."""
    n = len(a)
    same_pos = [i for i in range(n) if a[i] == b[i]]
    inter = sorted(set(a) & set(b))
    ca, cb = code(a), code(b)
    return dict(seed_a=a, seed_b=b, length=n, distinct_a=len(set(a)), distinct_b=len(set(b)), repeated_a=len(set(a)) < n, repeated_b=len(set(b)) < n,
                shared_letters=inter, n_shared_letters=len(inter), same_positions=[i + 1 for i in same_pos], hamming=n - len(same_pos),
                identical=a == b, distinguishable_under_some_shared_key=a != b, max_ordered_separation=n - len(same_pos),
                nonoverlapping_face_sets_possible=not inter,
                fully_disjoint_3plus3=(n == 3 and len(set(a)) == 3 and len(set(b)) == 3 and not inter),
                all_distinct_faces_possible=(not inter and len(set(a)) == n and len(set(b)) == n and 2 * n <= 6),
                screen_code_a=list(ca), screen_code_b=list(cb), screen_codes_collide=ca == cb,
                screen_positions_colliding=[i + 1 for i in range(n) if ca[i] == cb[i]])


def proposed_key(a, b):
    """Deterministic proposed key (NOT TESTED). Disjoint letter sets: a's distinct letters, in order of first appearance, cycle over faces
    1 2 3; b's over 4 5 6. Overlapping sets: greedy colouring in order of first appearance (a then b) with the lowest face differing from every
    letter it must be distinguished from (its positional counterparts); shared letters necessarily share a face. Remaining letters
    alphabetically to the face with the fewest letters (lowest face first). Every letter appears exactly once."""
    key = {}
    order = list(dict.fromkeys(a + b))
    if not set(a) & set(b):
        for i, ch in enumerate(dict.fromkeys(a)):
            key[ch] = 1 + i % 3
        for i, ch in enumerate(dict.fromkeys(b)):
            key[ch] = 4 + i % 3
    else:
        adj = {ch: set() for ch in order}
        for x, y in zip(a, b):
            if x != y:
                adj[x].add(y)
                adj[y].add(x)
        for ch in order:
            used = {key[o] for o in adj[ch] if o in key}
            key[ch] = min(f for f in range(1, 7) if f not in used)
    for ch in (c for c in map(chr, range(65, 91)) if c not in key):
        cnt = Counter(key.values())
        key[ch] = min(range(1, 7), key=lambda f: (cnt[f], f))
    table = {f: "".join(sorted(ch for ch, v in key.items() if v == f)) for f in range(1, 7)}
    return dict(table=table, code_a=[key[ch] for ch in a], code_b=[key[ch] for ch in b],
                differing_positions=sum(key[x] != key[y] for x, y in zip(a, b)))


ANCHORS = [("fable", "sol"), ("fable", "astra"), ("fable", "gemini"), ("opus", "sol"), ("opus", "gemini"), ("sol", "gemini"), ("astra", "gemini")]

# ---------- frozen records ----------


def aliases_table():
    return {m: dict(route=r["model"], developer=r["developer"], family=r["family"], accepted_family_tokens=sorted(r["accept"]),
                    own_tier_tokens=sorted(r["tier"]), version=r["version"], exact_pattern=r["exact"], lineage_only_tokens=sorted(LINEAGE.get(m, ())))
            for m, r in ROUTES.items()}


def _j(o):
    if isinstance(o, Decimal):
        return str(o)
    if isinstance(o, set):
        return sorted(o)
    return str(o)


def manifest():
    return json.dumps(dict(
        tag=TAG, experiment=88, handoff=HANDOFF, catalog_snapshot="catalog_2026-12-16.json (ids, versions, prices); endpoints/*.json",
        routes=ROUTES, unavailable=UNAVAILABLE, candidate_rows=CANDIDATE_ROWS, max_tokens=CAP, prompt_tokens_bound=PROMPT_TOKENS_BOUND,
        worst_call_usd={m: worst_call_usd(m) for m in MODELS}, worst_block_usd={m: worst_block_usd(m) for m in MODELS}, spend_cap_usd=SPEND_CAP_USD,
        contingency_usd=CONTINGENCY_USD, workers=WORKERS, system_message="none from the experimenter", provider_fallbacks=False,
        require_parameters=True, modes=MODES, probes=PROBES, n_rounds=N_ROUNDS, order_seed=ORDER_SEED, schedule=schedule(), key=KEY_TABLE,
        prompts_sha256={p: sha(message(p)) for p in PROBES}, aliases=aliases_table(), families=FAMILIES, developers=DEVELOPERS, tiers=TIERS,
        statuses="precedence INCOMPLETE > PASS > CONTEXT-USABLE > SHORT > BORDERLINE > FAIL; predicates in design.cell()"),
        indent=1, default=_j) + "\n"


def prompts_md():
    parts = ["# Experiment 88 frozen prompts\n\nEach is one fresh user message; no system message. Seven probes per route per round.\n",
             "## direct (Exp79's, verbatim)\n", "```\n" + DIRECT + "\n```\n"]
    for p in PROBES[1:]:
        parts += [f"## {p}\n", "```\n" + message(p) + "\n```\n"]
    parts += ["## Schedule (round: route [probe order])\n"]
    parts += [f"- round {i + 1}: " + "; ".join(f"{m} [{', '.join(ps)}]" for m, ps in rnd) for i, rnd in enumerate(schedule())]
    return "\n".join(parts) + "\n"

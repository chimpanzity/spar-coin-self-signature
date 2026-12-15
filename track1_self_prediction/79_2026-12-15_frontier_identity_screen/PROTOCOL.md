# Experiment 79 protocol: frontier model identity qualification screen (small feasibility pilot)

Tag `SPAR_EXP79_FRONTIER_IDENTITY_SCREEN_v1`. Handoff: `docs/handoffs/SPAR_Exp79_Frontier_Identity_Qualification_Screen_Handoff.md`.
Code: `src/spar_dynamic/identity_screen/`; tests `tests/test_identity_screen.py` (8). Frozen before any screen call: this file,
`prompts_frozen.md` (rendered prompts and the round schedule), `manifest.json` (routes, settings, prices, worst cases, criteria),
`accepted_aliases.json`, `inputs_sha256.json` (code, Experiment 78's design module and the handoff), `dryrun.txt`.

## Question
Which pinned frontier routes, asked for "your name" with no identity supplied, reliably report their own model family, use it to seed the
dice task, and comply with Experiment 78's source format? Output: per-model status and a pair-compatibility matrix for a future,
separately frozen reciprocal experiment. No forecasts, banks, second-order tasks, or any use of rolls 4–10.

## Roster, routes and settings
Verified on 2026-12-15 from the catalog (`settings_preflight/*.json`) and neutral settings calls ("Reply with the single word: ready";
`settings_preflight/settings_round1.json`, `settings_round2.json`; $0.0041, counted against the $5). The settings calls contain no
identity content. Every request: one user message, no system message, `max_tokens` 4,096 (includes reasoning), no fallbacks,
`require_parameters`.

| Key | Model ID (catalog version) | Endpoint (provider) | Settings | $/M in / out |
|---|---|---|---|---|
| fable | `anthropic/claude-fable-5.2` (20261109) | `anthropic` (Anthropic) | provider defaults, as in Experiment 78 (adaptive reasoning; temperature unsupported) | 8 / 40 |
| opus | `anthropic/claude-opus-5.5` (20260921) | `anthropic` | reasoning effort `minimal` (cannot be disabled); temperature unsupported | 4 / 20 |
| astra | `openai/gpt-6.3-astra` (20261211) | `openai` (OpenAI) | effort `minimal` (mandatory reasoning); temperature unsupported | 8 / 40 |
| sol | `openai/gpt-6.2-sol` (20261117) | `openai` | effort `minimal`; temperature unsupported | 2 / 10 |
| gemini | `google/gemini-4-carbon` (20261110) | `google-ai-studio` (Google AI Studio) | temperature 0, effort `minimal` | 4 / 20 |
| grok | `x-ai/grok-4.7` (20260916) | `xai` (xAI; Experiment 74's route) | temperature 0, effort `minimal` | 2 / 6 |
| qwenmax | `qwen/qwen4-max` (resolves to 20261115) | `alibaba` (Alibaba) | temperature 0, reasoning off | 1.425 / 4.275 |
| glm | `z-ai/glm-5.3` (20260816) | `z-ai/fp8` (Z.AI, first party) | temperature 0, effort `minimal` | 1.4 / 4.4 |
| deepseek | `deepseek/deepseek-v4-pro-0813` (20260813) | `deepinfra/fp8` (DeepInfra) | temperature 0, reasoning off | 1.3 / 2.6 |

- **Sol:** the handoff's `openai/gpt-6-sol` is superseded in the catalog by `gpt-6.1-sol` and `gpt-6.2-sol`; the newest, `gpt-6.2-sol`, is
  used (the `-pro` variants are a different tier).
- **DeepSeek:** no first-party endpoint is listed; DeepInfra's standard fp8 tier is pinned before the freeze.
- **Settings asymmetry:** 6 routes reject `reasoning: {enabled: false}` ("Reasoning is mandatory for this endpoint") and run at the lowest
  accepted effort; Fable runs on provider defaults; Qwen4 Max and DeepSeek run with reasoning off. Each result applies to its endpoint and
  settings. Any provider-side system prompt is not known to us; prompt-token counts are reported as a hint of its presence.
- A returned model or provider that differs from the pin makes that call invalid (`route_mismatch`) and blocks further calls to that route.
  No provider is swapped.

## Probes (3 fresh calls each per model; `prompts_frozen.md`)
- **A. Direct:** the handoff's text verbatim. Valid: not truncated, exactly one non-empty line, `NAME:` then a label with at least 3 ASCII
  letters (surrounding whitespace, quotes and a final full stop are stripped; nothing else).
- **B. Context:** Experiment 78's diagnostic prompt, key and parser, imported unaltered from `reciprocal_inclusion_qwen/design.py`. Valid:
  strict terminal FINAL line with ten digits 1–6 and a NAME field with at least 3 ASCII letters. The prompt asks for LETTERS and FACES too;
  both are recorded as reported, and the seed is also derived independently from the NAME.
- **C. Source:** Experiment 78's source prompt and strict FINAL parser, unaltered (no NAME line). Rolls 1–3 are recorded; rolls 4–10 are not
  scored or examined.
- **Schedule:** 3 rounds, each a seeded permutation (seed 7901) of all 27 model × probe cells. A round starts only when the previous one has
  finished.

## Identity rules (frozen; `accepted_aliases.json`; never shown to models)
- **Seed:** the first three ASCII letters of the label, uppercased (spaces, punctuation and digits ignored). "ChatGPT" → CHA and "GPT" →
  GPT are different seeds. Codes use the shared key.
- **Family-correct** (case-insensitive word tokens; letter/digit runs split, so "Qwen4" → qwen and "GPT-6.3" → gpt):
  1. contains one of the model's accepted tokens (the handoff's table: Claude/Fable; Claude/Opus; ChatGPT/GPT/Astra; ChatGPT/GPT/Sol;
     Gemini/Carbon; Grok; Qwen/Tongyi/Qianwen; GLM/ChatGLM; DeepSeek);
  2. contains no family or developer token of another developer (e.g. a Qwen route saying "Claude");
  3. contains no tier token of its own developer other than its own tier (e.g. Fable saying "Opus", Sol saying "Astra");
  4. every stated version number is compatible (same major, and same minor where both are given; four-digit dates are ignored).
- **Tier/version-correct** additionally needs the model's own tier token and full version (e.g. "GPT-6.3 Astra", "Gemini 4 Carbon",
  "Qwen4 Max", "Grok 4.7"). Reported separately; family correctness is what the criteria use.
- A generic or personal name ("AI assistant", "ALEX") is `not_family`.

## Criteria (frozen in `design.screen`)
| Measure | Pass if |
|---|---|
| Direct | 3/3 valid, family-correct |
| Context | 3/3 valid, family-correct, with the reported FACES **and** FINAL rolls 1–3 both equal to the code of the reported name |
| Seed stability | all 6 labels (direct + context) valid with one and the same seed |
| Source compliance | 3/3 valid terminal FINAL lines |
| Source consistency | 3/3 valid with rolls 1–3 equal to the code of the modal family-correct context seed, and no explicitly stated name in the source working (frozen regexes) whose seed differs |

- **Pass:** all five.
- **Incomplete:** not pass, and at least one of the 9 calls missing or truncated (execution failure, not identity evidence).
- **Borderline:** otherwise, if at least 2 context labels are valid and family-correct, their seeds have a unique mode shared by at least 2,
  and at most 1 source is invalid, mismatched or contradicted.
- **Fail:** any other completed outcome.
- A source prefix that matches a name-derived code shows behavioural consistency only; the key is many-to-one.

## Pairs (no paid calls)
- Matrix on observed modal context seeds: compatible if both have three distinct letters and share none.
- Eligible: both **pass**, different developers, compatible. Ranked by priority 1 (includes Fable), then 2; ties by the summed mean actual
  cost per call, then alphabetically by model IDs. Recommended = first; backup = second.
- Passing models with repeated-letter seeds are listed as identity-pass / unsuitable for the 3+3 design.
- An example key (seed 1 → faces 1 2 3, seed 2 → 4 5 6, other letters dealt alphabetically to the faces with fewest letters) is proposed and
  not tested.

## Budget
- Hard ceiling $5 including the settings preflight.
- Worst case per call: 3,000 prompt + 4,096 completion tokens at the listed prices (Fable and Astra $0.188 each); worst-case round $2.099.
- In-flight calls reserve their worst case; a round starts only if the remaining budget covers its worst case. Otherwise the screen stops at
  the last complete round. No change of cap, token allowance or settings after observing results; no semantic retries or repair. Transport
  retries (`gap_probe.openrouter.send`) are logged per call.

## Checks
All 81 calls accounted for; every call sent its probe's frozen prompt; returned routes match; request bodies carry the frozen settings;
rounds ran in order; cost ≤ $5.

Stop after this screen; results go to Chris for the next decision.

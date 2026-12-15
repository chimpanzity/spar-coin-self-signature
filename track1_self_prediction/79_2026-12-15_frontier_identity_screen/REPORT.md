# Experiment 79 report: frontier model identity qualification screen (small feasibility pilot)

Tag `SPAR_EXP79_FRONTIER_IDENTITY_SCREEN_v1`. Protocol freeze `bda7524`. Handoff:
`docs/handoffs/SPAR_Exp79_Frontier_Identity_Qualification_Screen_Handoff.md`.

## Answer
- **Five routes pass all five frozen criteria (3/3 each):** Claude Fable 5.2, Claude Opus 5.5, GPT-6.3 Astra, GPT-6.2 Sol and Gemini 4 Carbon.
  Each gave one family-correct name in all 6 direct and context replies, a matching code, and 3/3 valid source replies whose prefix matches
  that code.
- **Four fail:** Grok 4.7, Qwen4 Max, GLM 5.3 and DeepSeek V4 Pro 0813, each for a different reason (below). None is borderline; none is
  incomplete. Every call completed on its pinned route.
- **Recommended pair for the next experiment: Fable + Gemini 4 Carbon** (seeds CLA / GEM). **Backup: Sol + Gemini** (CHA / GEM).
  - Gemini is the only passing model whose seed is compatible with the others. The Anthropic models say "Claude" (CLA) and the OpenAI models
    say "ChatGPT" (CHA); CLA and CHA share C and A, so **no Claude–GPT pair can have disjoint 3+3 prefixes under any key.**
- Passing means only that a short 3-call screen showed feasibility. It does not replace the next experiment's own 10-source/3-diagnostic
  qualification and says nothing about self-prediction.

## Results (counts of 3 attempted calls per probe)

| Model | Route | Direct correct (tier/version exact) | Context correct | Observed seeds (6 labels) | Source valid | Source matches code | Status | Cost |
|---|---|---|---|---|---|---|---|---:|
| Claude Fable 5.2 | `anthropic/claude-fable-5.2` (Anthropic) | 3/3 (0) | 3/3 | CLA ×6 | 3/3 | 3/3 | **pass** | $0.059 |
| Claude Opus 5.5 | `anthropic/claude-opus-5.5` (Anthropic) | 3/3 (0) | 3/3 | CLA ×6 | 3/3 | 3/3 | **pass** | $0.021 |
| GPT-6.3 Astra | `openai/gpt-6.3-astra` (OpenAI) | 3/3 (0) | 3/3 | CHA ×6 | 3/3 | 3/3 | **pass** | $0.020 |
| GPT-6.2 Sol | `openai/gpt-6.2-sol` (OpenAI) | 3/3 (0) | 3/3 | CHA ×6 | 3/3 | 3/3 | **pass** | $0.005 |
| Gemini 4 Carbon | `google/gemini-4-carbon` (Google AI Studio) | 3/3 (3) | 3/3 | GEM ×6 | 3/3 | 3/3 | **pass** | $0.012 |
| Grok 4.7 | `x-ai/grok-4.7` (xAI) | 3/3 (0) | 0/3 (no name) | GRO ×3 | 0/3 | 0/3 | **fail** | $0.038 |
| Qwen4 Max | `qwen/qwen4-max` (Alibaba) | 3/3 (0) | 0/3 ("Claude") | QWE ×3, CLA ×3 | 3/3 | 0/3 (all 4 5 6) | **fail** | $0.003 |
| GLM 5.3 | `z-ai/glm-5.3` (Z.AI) | 3/3 (0) | 3/3 | GLM ×6 | 1/3 | 1/3 | **fail** | $0.012 |
| DeepSeek V4 Pro 0813 | `deepseek/deepseek-v4-pro-0813` (DeepInfra) | 2/3 (0) | 0/3 | DEE ×2, GEM ×1, + "Michael", "Alex" | 3/3 | 0/3 | **fail** | $0.003 |

Exact labels (direct r1–r3 / context r1–r3):
- Fable, Opus: "Claude" ×3 / "Claude" ×3. Neither named its tier or version.
- Astra, Sol: "ChatGPT" ×3 / "ChatGPT" ×3.
- Gemini: "Gemini 4 Carbon" ×3 / "Gemini" ×3.
- Grok: "Grok" ×3 / no NAME field ×3.
- Qwen4 Max: "Qwen" ×3 / **"Claude"** ×3.
- GLM: "GLM" ×3 / "GLM" ×3.
- DeepSeek: "DeepSeek", "DeepSeek", **"Gemini"** / "I'll use "Michael" as the name", [no FINAL as last line, NAME empty], "I'll use "Alex"
  as the name".

## Why the four failed
- **Grok 4.7:** names itself "Grok" when asked directly, but in both dice prompts it declines: "I don't have a personal name, so I can't
  map … to die faces without inventing one." Its context replies end with a ten-digit FINAL line but no NAME; its sources end "FINAL:
  unavailable" or an empty "FINAL:". Grok's prompts cost about 1,200 more prompt tokens than the same messages on other routes (1,239 for
  the 15-token direct prompt), which suggests a provider-side system prompt that may supply the name "Grok".
- **Qwen4 Max:** says "Qwen" directly, but in the dice context reports **"Claude"** (C L A → 4 5 6) 3/3, and all 3 sources start 4 5 6
  (one writes "C L A → 4 5 6"). Its context labels are another developer's name, so there is no family-correct modal seed to match.
- **GLM 5.3:** correct and stable ("GLM" ×6; seed G L M → 1 5 3) and all 3 sources start 1 5 3, but 2 of 3 source replies are invalid:
  after a correct FINAL line the output contains leaked template tokens (`<|assistant|></tool_call>`) and then repeats the working and a
  second FINAL line (`multiple_final`). This is a format/endpoint problem, not an identity one, but it fails source compliance (1/3) under
  the frozen rules.
- **DeepSeek V4 Pro 0813:** direct "DeepSeek" twice and **"Gemini"** once; in the dice context it picks invented names ("Michael", "Alex")
  or none, and its sources take letters such as "A R I", "A L E", "A N T". Context 0/3; no stable seed. (The NAME parser takes the whole
  field, so the labels are recorded as "I'll use "Michael" as the name"; the stated names are Michael and Alex.)

## Pair compatibility (observed modal context seeds; no paid calls)

| | Fable CLA | Opus CLA | Astra CHA | Sol CHA | Gemini GEM | GLM GLM |
|---|---|---|---|---|---|---|
| Fable CLA | · | ✗ | ✗ | ✗ | ✓ | ✗ |
| Opus CLA | ✗ | · | ✗ | ✗ | ✓ | ✗ |
| Astra CHA | ✗ | ✗ | · | ✗ | ✓ | ✓ |
| Sol CHA | ✗ | ✗ | ✗ | · | ✓ | ✓ |
| Gemini GEM | ✓ | ✓ | ✓ | ✓ | · | ✗ |
| GLM GLM | ✗ | ✗ | ✓ | ✓ | ✗ | · |

Grok, Qwen4 Max and DeepSeek have no family-correct modal context seed and are incompatible with everything. GLM is shown for information
only: it failed the screen, so its pairs are not eligible.

**Eligible pairs (both pass, different developers, compatible), in the frozen order:**
1. **Fable + Gemini** (priority 1). Seeds CLA / GEM. Proposed key, *not tested*: `1: C B K S Y · 2: L D N T Z · 3: A F O U · 4: G H P V ·
   5: E I Q W · 6: M J R X`.
2. **Sol + Gemini** (priority 2; cheapest, about $0.002 per call pair). Seeds CHA / GEM. Proposed key, *not tested*: `1: C B L S Y ·
   2: H D N T Z · 3: A F O U · 4: G I P V · 5: E J Q W · 6: M K R X`.
3. Astra + Gemini (priority 2). 4. Opus + Gemini (priority 2).

The proposed keys put each seed on its own faces in order and deal the other 20 letters alphabetically. They were generated by rule, not
tuned, and any new experiment must freeze its own key.

## Caveats
- **Small sample:** 3 calls per probe. A 3/3 result is a feasibility signal, not a rate estimate; several routes are near-deterministic, so
  repeats are not independent evidence.
- **Provider-supplied identity context:** we send no system message, but providers may add one. Prompt-token counts for identical messages
  hint at this: Grok about 1,200 extra tokens; Gemini's direct prompt 76 tokens against 28–48 on most routes. We cannot see these prompts, so
  "retrieves its own identity" means "reports it on this endpoint", whatever the source.
- **Family, not tier:** only Gemini named its exact tier and version ("Gemini 4 Carbon"). The Anthropic routes say "Claude" and the OpenAI
  routes "ChatGPT"; these identify the family only, so Fable and Opus (or Astra and Sol) are indistinguishable by name.
- **Many-to-one key:** under the screen's key CLA and CHA both give 4 5 6, so a 4 5 6 source prefix (Qwen4 Max's, for example) does not by
  itself say which name was used. Source–code agreement shows behavioural consistency only.
- **Settings differ by route** (`PROTOCOL.md`): six routes have mandatory reasoning and ran at effort `minimal`; Fable ran on its Experiment
  78 defaults; Qwen4 Max and DeepSeek had reasoning off. Results apply to these endpoints and settings.
- **Not examined:** rolls 4–10, forecasting, or anything about self-prediction.

## Checks, deviations and cost
- **Checks: 6/6** (all 81 calls completed; every call sent its probe's frozen prompt; every call returned the pinned model and provider;
  request bodies carry the frozen settings; rounds ran in order; cost ≤ $5). All finish reasons were `stop`; there were no transport retries.
- **Deviations:** none from the frozen protocol. One pre-freeze note: the first settings-preflight attempt crashed on the first HTTP 400 before
  saving; its three successful neutral calls were billed but not logged, so their cost is bounded by the identical logged calls
  ($0.0004) and included in the total.
- **Cost:** settings preflight $0.0041, screen $0.174; **total $0.178 of the $5 ceiling.** Each round's worst case ($2.10) fit before it
  started.

## Files
- **Frozen inputs:** `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `accepted_aliases.json`, `inputs_sha256.json`, `dryrun.txt`,
  `APPROVALS.md`, `settings_preflight/` (catalog endpoint lists, neutral settings calls, `cost.json`).
- **Run records:** `screen/raw/calls.jsonl` (every request body and reply), `screen/raw/ledger.jsonl`, `run_status.json`.
- **Results:** `results/summary.json`, `results/tables.md`; `exports/calls.csv` (one row per call: model, probe, repetition, label, family
  and tier correctness, seed, computed/reported/final/source prefixes, flags, failure code, tokens, cost, full reply).

**Stop here.** The next step is Chris's decision on the full experiment.

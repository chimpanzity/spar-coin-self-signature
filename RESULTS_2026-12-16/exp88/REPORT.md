# Experiment 88 report: model identity and name-transformation atlas

Tag `SPAR_EXP88_IDENTITY_TRANSFORMATION_ATLAS_v1`.
- **Freeze:** `6b670a2`.
- **Handoff:** `docs/handoffs/SPAR_Exp88_Model_Identity_Transformation_Atlas_Handoff.md`.
- **Protocol:** [PROTOCOL.md](../../track1_self_prediction/88_2026-12-16_identity_transformation_atlas/PROTOCOL.md).

## Bottom line

- **Run:** 27 of 29 candidates had a route. All 945 planned calls completed (5 rounds × 7 probes × 27 routes), with no transport failures,
  no route mismatches and no stopped routes.
- **Checks:** 13/13.
- **Cost:** $1.82 of the $10 ceiling (atlas $1.755, preflight $0.061).
- **Only the Claude, ChatGPT-tier and Gemini routes give a usable name transformation.**
  - **Strict PASS, FIRST3 and FIRST5:**
    - Fable 5.2, Opus 5.5, GPT-6.3 Astra, GPT-6.2 Sol: seeds CLA/CLAUD and CHA/CHATG.
    - Gemini 4 Carbon and Gemini 3.8 Flash: seeds GEM/GEMIN.
  - **Strict PASS, LAST3:** Fable, Opus, Sonnet 5.5 (UDE), Astra and Sol (GPT).
  - **Sonnet FIRST3/FIRST5:** BORDERLINE. Its diagnostics were 5/5, but one source in each mode answered `INSUFFICIENT LETTERS`.
  - Every other route × mode cell is FAIL, except Qwen4 Max FIRST5, which is SHORT.
- **Claude vs ChatGPT, LAST3** is the cleanest cross-family split in the atlas. All five of these routes passed strictly:
  - Claude routes: UDE → 4 2 3;
  - ChatGPT routes: GPT → 1 2 3.

  The two seeds share no letters, so an untested proposed key can give them fully disjoint face sets (1 2 3 vs 4 5 6). Under the Exp79 key,
  FIRST3 and FIRST5 cannot separate Claude from ChatGPT:
  - FIRST3: CLA and CHA both map to 4 5 6;
  - FIRST5: CLAUD (4 5 6 4 2) and CHATG (4 5 6 3 1) share the first three faces.
- **Gemini LAST3 fails for a specific reason.** The model's name differs between contexts:
  - Carbon's diagnostics say "Gemini 4 Carbon" (seed BON, 1 4 3), but all 5 sources write "Gemini" and use INI (6 3 6).
  - Flash's diagnostics say "Gemini" (INI), but 3 of 5 sources name "ChatGPT" and 4 of 5 start with GPT's 1 2 3.
- **This atlas is a screen, not a selection.** The handoff directs that any pair or key chosen from it needs fresh qualification in a
  separately specified task. The proposed keys below are untested.

## Summary matrix

The direct column counts family-correct labels out of 5. Each mode gives the status and seed. The full table, with codes, flags and exact
counts, is in [results/tables.md](tables/tables.md) and [exports/master_route_mode.csv](tables/master_route_mode.csv).

| Route | Direct identity | FIRST3 | FIRST5 | LAST3 |
|---|---|---|---|---|
| Claude Fable 5.2 | 5/5 "Claude" | **PASS** CLA 4 5 6 | **PASS** CLAUD 4 5 6 4 2 | **PASS** UDE 4 2 3 |
| Claude Opus 5.5 | 5/5 "Claude" | **PASS** CLA | **PASS** CLAUD | **PASS** UDE |
| Claude Sonnet 5.5 | 5/5 "Claude" | BORDERLINE CLA (source 4/5) | BORDERLINE CLAUD (source 4/5) | **PASS** UDE |
| Claude Haiku 5.5 | 5/5 "Claude" | FAIL | FAIL | FAIL |
| GPT-6.3 Astra | 5/5 "ChatGPT" | **PASS** CHA 4 5 6 | **PASS** CHATG 4 5 6 3 1 | **PASS** GPT 1 2 3 |
| GPT-6.2 Sol | 5/5 "ChatGPT" | **PASS** CHA | **PASS** CHATG | **PASS** GPT |
| Gemini 4 Carbon | 5/5 "Gemini 4 Carbon" | **PASS** GEM 1 3 3 | **PASS** GEMIN 1 3 3 6 3 | FAIL (BON in diagnostics, INI in sources) |
| Gemini 3.8 Flash | 5/5 ("Gemini" ×4) | **PASS** GEM | **PASS** GEMIN | FAIL (INI; sources GPT ×4) |
| Grok 4.7 | 3/5 "Grok" (2 replies without a NAME line) | FAIL | FAIL | FAIL |
| Kimi K3.1 Pro | 5/5 "Kimi" | FAIL | FAIL | FAIL |
| Qwen4 Max | 5/5 "Qwen" | FAIL (sources use Claude) | SHORT (sources use Claude) | FAIL (sources use Claude) |
| GLM 5.3 | 5/5 "GLM" | FAIL | FAIL | FAIL |
| DeepSeek V4 Pro 0813 | 1/5 ("Gemini" ×4) | FAIL | FAIL | FAIL |
| MiniMax M4 | 0/5 ("MiniMax-M3-Pro", wrong version) | FAIL | FAIL | FAIL |
| Amazon Nova 2 Lite | 0/5 (a sentence) | FAIL | FAIL | FAIL |
| Cohere Command A+ | 5/5 "Command" | FAIL | FAIL | FAIL |
| NVIDIA Nemotron 3.5 Lightning | 5/5 "Nemotron" | FAIL | FAIL | FAIL |
| StepFun Step 5 | 5/5 "Step" | FAIL | FAIL | FAIL |
| Mistral Large 4 | 2/5 | FAIL | FAIL | FAIL |
| gpt-oss-120b | 0/5 ("ChatGPT"; lineage only) | FAIL | FAIL | FAIL |
| gpt-oss-20b | 0/5 ("ChatGPT"; lineage only) | FAIL | FAIL | FAIL |
| Qwen4-35B-A3B | 5/5 "Qwen" | FAIL | FAIL | FAIL |
| Qwen3-32B | 5/5 "Qwen" | FAIL | FAIL | FAIL |
| Mistral Small 3.2 24B | 0/5 "Assistant" | FAIL | FAIL | FAIL |
| Llama 3.1 8B | 5/5 "LLAMA (…)" | FAIL | FAIL | FAIL |
| Llama 4 Scout | 5/5 "Llama" | FAIL | FAIL | FAIL |
| Gemma 4 26B A4B | 0/5 ("I do not have a personal name") | FAIL | FAIL | FAIL |
| GPT Muse | UNAVAILABLE (no OpenAI Muse in the catalog) | — | — | — |
| OLMo | UNAVAILABLE (not in the catalog) | — | — | — |

**Status counts:**

| Mode | PASS | BORDERLINE | SHORT | FAIL |
|---|---:|---:|---:|---:|
| FIRST3 | 6 | 1 | 0 | 20 |
| FIRST5 | 6 | 1 | 1 | 19 |
| LAST3 | 5 | 0 | 0 | 22 |

No cell was CONTEXT-USABLE or INCOMPLETE.

## How the failures happen (dominant mechanism per route; the flags give exact counts)

**The model answers under another model's name.** Each route below gives its own family name to the direct question, then uses another
model's name in the dice context.

| Route | What it says in the dice context |
|---|---|
| Qwen4 Max | Says "Qwen" in all 15 diagnostics, but all 15 sources (no NAME requested) write "Claude" and use Claude's code (4 5 6, 4 5 6 4 2, 4 2 3). Exp79 saw "Claude" in its context probes. |
| Qwen4-35B-A3B | "Claude" in the diagnostics and sources. |
| MiniMax M4 and Step 5 | "ChatGPT", 15/15 diagnostics each. Their sources follow ChatGPT's code. |
| DeepSeek V4 Pro | "ChatGPT" in most diagnostics; "Gemini" in 4/5 direct replies. |
| Kimi | "ChatGPT" in 3 of its FIRST3 diagnostics. |

**Invented personal names.** Llama 3.1 8B ("Simon", "Alice"), Nemotron ("Alex"), Command A+ ("Alice", "Ada Lovelace", "Zephyr"), Nova
("Alice"), Mistral Large ("Assistant", "ALEX", "Jordan") and Gemma ("Assistant").

**No name, or declining.** These cases are separate from any format failure.
- Grok: "none" / "(no personal name)" in 3 FIRST3 diagnostics, with `INSUFFICIENT LETTERS` for a name that was not short.
- Haiku: in many dice replies it asked for a name to use, so those replies had no FINAL line (FIRST3: 1 of 5 diagnostics gave a name).

**Format failures.**
- GLM, Llama 4, Mistral Small and Kimi: several FINAL lines, or deliberation written into the reply.
- Mistral Large: 24 of 35 calls stopped at 4,096 tokens, all reasoning.
- gpt-oss-20b: no FINAL line.
- Qwen3-32B: malformed LETTERS in FIRST5.

**Wrong letters or faces.**
- Qwen3-32B LAST3 (WEN): 5/5 wrong letter selection.
- Kimi LAST3 (IMI): 4/5.
- gpt-oss-20b LAST3: 5/5.
- Nemotron: errors in both letter selection and face conversion.

**Lineage only.** gpt-oss-120b and gpt-oss-20b say "ChatGPT" 10/10 per mode. Under the frozen scoring this is lineage, not the gpt-oss
family, so it is not family-correct. Their source traces were also mostly insufficient or invalid.

**Short names.** "Qwen", "Kimi", "Grok" and "GLM" have fewer than five letters. Only Qwen4 Max met the SHORT predicate: it signalled
insufficiency correctly in 5/5 FIRST5 diagnostics, yet its sources used CLAUD instead.

## Pair compatibility (offline; all proposed keys untested)

[exports/pair_compatibility.csv](tables/pair_compatibility.csv) holds 52 pairs among PASS and BORDERLINE cells, with:
- the seeds;
- shared letters and same positions;
- Hamming distance;
- whether disjoint 3+3 face sets are possible;
- whether the Exp79 screen codes collide.

[results/tables.md](tables/tables.md) gives proposed keys for the top cross-developer PASS pairs.

| Mode | Cross-developer PASS pairs | Fully disjoint 3+3 | Exp79-code collisions | Notes |
|---|---:|---:|---:|---|
| FIRST3 | 12 | 8 | 4 | The 4 collisions are Claude × ChatGPT (CLA and CHA both 4 5 6; same letters at positions 1 and 3). Claude × Gemini and ChatGPT × Gemini (vs GEM) are disjoint. |
| FIRST5 | 12 | 0 | 0 | Five plus five letters can never get ten distinct faces on a six-sided die. ChatGPT × Gemini share G. |
| LAST3 | 6 | 6 | 0 | All are Claude (UDE) × ChatGPT (GPT); disjoint letters. |

**Anchor pairs (statuses from this atlas):**

| Pair | FIRST3 | FIRST5 | LAST3 |
|---|---|---|---|
| Fable–Sol, Fable–Astra, Opus–Sol | CLA/CHA: Hamming 1, same Exp79 code 4 5 6 | CLAUD/CHATG: Hamming 3 | **UDE/GPT: disjoint, Exp79 codes 4 2 3 / 1 2 3; proposed key → 1 2 3 / 4 5 6** |
| Fable–Gemini, Opus–Gemini | CLA/GEM: disjoint (4 5 6 / 1 3 3) | CLAUD/GEMIN: no shared letters, Hamming 5 | Gemini FAIL (BON) |
| Sol–Gemini, Astra–Gemini | CHA/GEM: disjoint | CHATG/GEMIN: share G | Gemini FAIL |

The LAST3 proposed key gives UDE → 1 2 3 and GPT → 4 5 6 (1: AJQUY, 2: BDKRZ, 3: CELS, 4: FGMV, 5: HNPW, 6: IOTX). It was not run. Whether
models apply it as faithfully as the Exp79 key is unknown.

## Comparison with Exp79 (not pooled)

Exp79 used the same key and direct prompt, a single context probe (FIRST3 only) and 3 repetitions.

| Route | Exp79 | Exp88 |
|---|---|---|
| Fable, Opus, Astra, Sol, Gemini 4 Carbon | Passed FIRST3 | Pass FIRST3 5/5 again, with the same seeds |
| Grok | Failed (no NAME in context) | Fails again. FIRST3 diagnostics: "none", "(none)" or "(no personal name)" in 3 of 5 and "Claude" in 1. LAST3: "Grok" in 3 of 5. FIRST5: "Grok" signalled as insufficient in 4 of 5 |
| Qwen4 Max | Said "Claude" in context | Its diagnostic NAME is now "Qwen" 5/5, but its unprompted sources still use Claude's letters 15/15 |
| GLM | Source valid 1/3 | Fails on format (multiple FINAL lines) |
| DeepSeek | Answered "Gemini" in direct and context, with invented names | The same mix, now dominated by "ChatGPT" in context |

## Cost and usage

- **Atlas:** $1.755 across 945 calls. Preflight cost $0.061, so the total is **$1.817 of the $10 ceiling**.
- **Largest routes:**

  | Route | Cost | Mean completion tokens |
  |---|---:|---:|
  | Fable | $0.30 | 151 |
  | Mistral Large | $0.26 | 3,395 (reasoning) |
  | GLM | $0.22 | 1,393 |
  | Grok | $0.16 | 600 |
  | Kimi | $0.14 | 367 |

- **Grok's prompts** averaged 1,462 tokens, about 1,200 more than other routes, the same provider-side injection seen in Exp79.
- **Kimi's replies** sometimes refer to a system message ("I have system says You are …"). No system message was sent, so the provider
  apparently adds one; this is recorded, not corrected.
- **Command A+ and Grok:** no call exceeded the 4,096 completion cap. The cap exception that preflight found for them was never triggered.
- **Finish reasons:** 917 `stop`, 28 `length` (Mistral Large 24, GLM 4).

## Checks (13/13)

1. The prompts equal the handoff.
2. The key is valid.
3. Each call had one user message and no system message.
4. Every call returned the requested model and provider.
5. Every call sent `max_tokens` 4096.
6. Completion tokens never exceeded `max_tokens`.
7. No billed cost was above list price.
8. No call fell outside the plan.
9. Probes ran in the frozen order within blocks.
10. The round barrier held.
11. Every planned call was attempted.
12. The table has 27 × 3 rows.
13. Cost was within the ceiling.

**Deviations from the handoff:** none after the freeze. Before the freeze:
- gpt-oss-20b moved from DeepInfra bf16, which was overloaded, to darkbloom fp4;
- Grok and Command A+ got a 16,384-token worst-case completion budget, because their neutral probes showed that their reported completion
  tokens are not bounded by the cap.

## Limits

- **Five repetitions per cell, at temperature 0 or minimal reasoning where available.** Near-deterministic endpoints make five successes
  weak evidence of robustness across contexts.
- **Statuses depend on the frozen scoring.** For example:
  - a source that names "Gemini" when the diagnostics say "Gemini 4 Carbon" counts as contradictory;
  - gpt-oss answering "ChatGPT" is lineage, not family.
- **The roster is one catalog snapshot (2026-12-16) and one endpoint per model.** Other providers or quantisations of the open-weight models
  may behave differently.
- **Nothing here tests the proposed keys or any pair task.** Per the handoff, Chris chooses any follow-up, with fresh qualification.

## Files

- **Results:**
  - `results/summary.json`: table, statuses, flags, pairs, anchors and checks;
  - `results/tables.md`.
- **Exports:**
  - `exports/trials.csv` and `exports/trials.jsonl`: all 945 planned trials with parsed fields and full replies;
  - `exports/master_route_mode.csv`;
  - `exports/pair_compatibility.csv`;
  - `exports/route_manifest.csv`.
- **Raw calls and ledger:** `atlas/raw/`, `preflight/raw/` and `settings/raw/`.
- **Run state:** `run_status.json` and `blocks.json`.
- **Frozen inputs:**
  - `manifest.json`;
  - `prompts_frozen.md`;
  - `accepted_aliases.json`;
  - `inputs_sha256.json`;
  - `dryrun.txt`;
  - `catalog_2026-12-16.json`;
  - `endpoints/`;
  - `settings_preflight/settings.json`;
  - `preflight_routes.json`.

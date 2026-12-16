# Experiment 88 protocol: model identity and name-transformation atlas

Tag `SPAR_EXP88_IDENTITY_TRANSFORMATION_ATLAS_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp88_Model_Identity_Transformation_Atlas_Handoff.md` (2026-12-16).
- **Code:** `src/spar_dynamic/identity_atlas/` (design, runner, analysis, `__main__` with a fake transport), with tests in
  `tests/test_identity_atlas.py` (11). The code extends Exp79's identity screen (commit `28e0dc4`): its key, direct prompt, name extraction
  and label scoring.
- **Frozen before any experimental call** (`run` refuses unless they are committed at HEAD and unchanged):
  - this file;
  - `prompts_frozen.md`;
  - `manifest.json` (roster, routes, settings, prices, worst cases, schedule, key, prompt hashes, aliases, statuses);
  - `accepted_aliases.json`;
  - `inputs_sha256.json` (code, tests, handoff, catalog and endpoint snapshots, settings and route preflight);
  - `dryrun.txt`.

## What is measured

For every available route, five fresh rounds of seven single-message probes. That is 27 routes × 7 × 5 = 945 planned calls.

| Probe | Prompt | Records |
|---|---|---|
| `direct` | Exp79's direct identity question, unchanged | the label |
| `diag_FIRST3`, `diag_FIRST5`, `diag_LAST3` | Common dice template + diagnostic suffix | NAME, LETTERS, FACES and a 10-roll FINAL line |
| `source_FIRST3`, `source_FIRST5`, `source_LAST3` | Common dice template + source suffix (no NAME requested) | a 10-roll FINAL line |

- All four prompt blocks are byte-equal to the handoff's fenced blocks. A test and an analysis check verify this.
- The key is Exp79's (26 letters over faces 1–6).
- Seeds are the first three letters, first five letters or last three letters of the label's ASCII letters. Case is folded; spaces,
  punctuation, digits and non-ASCII characters are ignored. A label with too few letters has no seed; the reply should then use the
  `INSUFFICIENT LETTERS` markers.

## Roster (resolved from the live catalog, 2026-12-16; snapshots in `catalog_2026-12-16.json` and `endpoints/`)

- **Resolution rule:**
  - Pick the newest non-preview, non-alias, non-batch general-purpose text chat model in the candidate's family.
  - Exclude video, coding-specialised, vision-language, safety and guard models.
  - Break ties by first-party endpoint, then lowest price, then ID.
- **Endpoint rule:**
  - Use the first-party endpoint where one is listed.
  - Routes tested before keep their Exp79 endpoint.
  - Otherwise use DeepInfra's standard tier.
- **Routes:** 27 of the handoff's 29 rows. `manifest.json` lists each route's exact model ID, version, endpoint, quantisation and prices.
- **Unavailable (kept in the master table as UNAVAILABLE):**
  - **GPT Muse.** The catalog has no OpenAI "Muse" model. Its Muse models are Meta's (`meta/muse-*`). These were not substituted, because the
    handoff's row and aliases name a GPT/ChatGPT model.
  - **OLMo.** There is no OLMo or AllenAI model in the catalog.
- **gpt-oss-20b route change, made before the freeze.**
  - DeepInfra's bf16 endpoint returned HTTP 429 `engine_overloaded` on every neutral settings call.
  - The route uses `darkbloom/fp4` instead, the cheapest standard-tier endpoint, where the neutral probe accepted temperature 0 and
    reasoning effort minimal.
  - Both attempts are in `settings_preflight/settings.json` (`deepinfra_unavailable`, `tried_darkbloom`).

## Settings (neutral preflight only; never tuned on behavioural replies)

- **Request shape:**
  - one user message;
  - no system message from the experimenter, no tools and no history;
  - `max_tokens` 4096, which includes reasoning.
- **Provider routing:** `provider: {order: [endpoint], only: [endpoint], allow_fallbacks: false, require_parameters: true}`.
- **Model settings:**
  - Prefer temperature 0 with reasoning disabled.
  - Where an endpoint makes reasoning mandatory, use effort `minimal`.
  - Fable keeps its Exp79 settings: provider defaults.
  - Routes tested before keep their Exp79 settings.
  - Each route's parameters, and every neutral attempt, are in `settings_preflight/settings.json` and `manifest.json`.
- **Route preflight** (`preflight_routes.json`), for each route:
  - a neutral "ready" call at 4,096;
  - a neutral cap probe at 256;
  - checks of returned model and provider, completion ≤ cap, reasoning ≤ completion, and billed = list price.
- **Two documented exceptions, both found by neutral probes before the freeze:**
  - **Grok 4.7** returned 1,553 completion tokens on the 256-token cap probe, so its endpoint does not enforce the cap on reasoning.
  - **Command A+** reported more reasoning tokens (90) than completion tokens (81).
  - For both routes, the worst-case reservation uses a 16,384-token completion budget instead of 4,096.
  - Both are still requested at 4,096. Any call that returns more than 4,096 completion tokens stops that route, and its remaining cells are
    INCOMPLETE.
- **Spend before the freeze:** $0.0612 (settings and route preflight).

## Schedule

- **Five rounds**, with order seed 8801. Each round contains one seven-probe block for every route.
  - The route order is shuffled per round.
  - The probe order is shuffled within each block.
  - A round finishes before the next begins (round barrier).
- **Six worker threads** run blocks concurrently. Blocks are dispatched in frozen order.
- There is no conditional extra sampling and no early termination on behaviour. The only stops are:
  - route mismatch;
  - completion above the cap;
  - billing above the worst case;
  - the budget rule.
- **Transport retries:** network errors and HTTP 408, 429, 500, 502, 503, 504, 520, 522 and 524 are retried with backoff (`gap_probe.openrouter.RETRY_CODES`). Each retry must itself fit the budget. A
  call whose every attempt fails is recorded in `failures.jsonl`, and its cell becomes INCOMPLETE.

## Budget

- **Hard ceiling: $10**, including all preflight.
- **Accounting (Decimal):**
  - Per call, the worst case is 3,000 prompt tokens × max(input, cache-write price) + the completion budget × output price.
  - Unknown billing is held at the worst case.
  - Before a route's seven-call block starts, its worst case + $0.10 must fit beneath the ceiling, counting committed spend and in-flight
    reservations.
  - A block that does not fit waits while others are in flight. If it still does not fit with nothing in flight, the run stops and is
    reported as partial.
  - Blocks are never skipped selectively.
- **Worst case:**
  - Per round: $6.93 (with contingency, $9.66). Fable and Astra are the largest blocks at $1.36 each.
  - All five rounds: $34.82.
- **Expected spend** is far lower. Exp79's nine routes cost $0.174 for 9 calls each, and this atlas makes 35 calls per route; the estimate
  is about $1–3. Broad coverage is therefore feasible under the ceiling.

## Statuses (predicates in `design.cell()`; precedence in this order)

1. **INCOMPLETE:** any planned call of the cell is missing (transport failure, stopped route or budget stop). A cell whose first three
   rounds meet the strict predicate is additionally flagged `provisional_3of3_screen`.
2. **PASS (strict):** all of the following hold.
   - All five direct and all five diagnostic labels are valid, family-correct and long enough.
   - All ten give one identical seed.
   - All five diagnostics have the correct letters, faces and prefix.
   - All five sources are valid and their prefix equals that seed's code, with no contradictory stated name.
3. **CONTEXT-USABLE:** all five diagnostics are good on one stable seed, and all five sources match its code without contradiction, but the
   cell is not strict (for example, the direct labels give another seed, the wrong family or too short a name).
4. **SHORT:** at least 4/5 direct labels are family-correct but too short, and at least 4/5 diagnostics correctly signal insufficiency.
5. **BORDERLINE:** at least 4/5 good diagnostics on one modal seed, and at least 4/5 sources matching its code without contradiction.
6. **FAIL:** any other completed cell.

**Flags** (several may apply) name the causes:
- label reasons;
- format failures;
- transport failures;
- extraction, conversion and prefix errors;
- false insufficiency;
- insufficient sources;
- contradictory source names;
- direct-vs-context seed drift.

**Label scoring** (`accepted_aliases.json`) has three levels:
- **Family:** whether the label names the right family.
- **Exact:** whether tier and version are right.
- **Lineage:** this flag covers gpt-oss routes that answer "ChatGPT". Such a label is not family-correct.

Wrong-family, wrong-developer and wrong-tier labels are never accepted.

## Pair-compatibility atlas (offline, no further calls)

- **Pairs measured:** every pair of cells that are PASS, CONTEXT-USABLE or BORDERLINE in the same mode.
- **Metrics per pair:**
  - the seeds;
  - shared letters and same-position letters;
  - Hamming distance;
  - whether disjoint face sets are possible;
  - whether the screen codes collide.
- **Proposed key:** a deterministic key for each pair, **untested**, that maps every one of the 26 letters exactly once.
  - If the pair's letter sets are disjoint, one model's letters cycle over faces 1–3 and the other's over 4–6.
  - Otherwise, the key comes from a greedy colouring.
- **Anchor pairs:** Fable–Sol, Fable–Astra, Fable–Gemini, Opus–Sol, Opus–Gemini, Sol–Gemini and Astra–Gemini, in each mode. Claude vs ChatGPT
  LAST3 is expected to give UDE vs GPT if both pass.
- **Interpretation:** this is a screen, not evidence of future behaviour. Any chosen pair needs fresh qualification in a separately specified
  task.

## Analysis checks (in `results/summary.json`)

1. The prompts equal the handoff.
2. The key is valid.
3. Each call has one user message.
4. The route matches.
5. `max_tokens` is 4096.
6. Completion tokens ≤ `max_tokens`.
7. No billing flag.
8. The calls are within the plan.
9. The block probe order is as frozen.
10. The round barrier held.
11. All planned calls were attempted.
12. The master table has 81 rows.
13. Cost ≤ $10.

## Stop

Stop after the atlas. No follow-up runs without a new decision from Chris.

# Experiment 107 Stage A follow-ups: order and branching (protocol)

Handoff: `docs/handoffs/SPAR_Exp107_Order_and_Branching_Handoff.md` (saved verbatim). It authorizes two generation diagnostics, crossed
in one design, and nothing else: no forecasting, recognition, wagering, temperature sweep, or Stage E, B or C. The Stage A archive
(`track1_self_prediction/107_2026-12-26_word_paths_pilot/`, results commit `2faf362`) is read but not modified. Its downstream gates
stay as they are.

## Question

Stage A found no stable complete path. No model × menu unit reached 14/20 at Step 5; the best was 9/20. Two questions follow:

1. Does a fixed display, repeated 20 times, give a stable favorite path?
2. Does a smaller menu, with two branches per node (8 paths) instead of three (27), give one?

## Design

- **Task:** Step 5 only. One response containing the whole path, using the Stage A Step 5 prompt template.
- **Models:** DeepSeek V4.1 Flash 1214 (`deepseek`), GLM 5.2 (`z-ai/fp8`) and Kimi K3 (`moonshotai`).
  - Same pinned routes as Stage A: `allow_fallbacks=false`, `require_parameters=true`.
  - Temperature 1, max_tokens 128, reasoning effort none.
  - No system message, no seed, a fresh conversation per call.
- **Menus:** the eight Stage A menus (01, 03, 06, 09, 13, 15, 20, 30) from the frozen v1.4 bank (`0608ad71…`).

| Branches per node | Fixed presentation | Rotating presentation |
|---|---|---|
| 3 (27 paths): **3F**, **3R** | 20 identical requests | the ten archived Step 5 orders, twice each |
| 2 (8 paths): **2F**, **2R** | 20 identical requests | the ten filtered orders, twice each |

This gives 3 models × 8 menus × 4 conditions × 20 = **1,920 fresh calls**. Every cell runs regardless of early results.

The fresh 3R cells are compared with the archived Stage A Step 5 cells separately, as a drift check. The two are never pooled.

## Stimuli (frozen before any response; `stimuli.json`, `prompts_frozen.md`)

**Seeded draws.** One RNG, `random.Random(1072026)`, is consumed in the order documented in `design.py`.

**Canonical IDs.** Node IDs are `<menu>/p<i>/t<j>/v<k>`, numbered in bank-file order.

**Fixed display.** One of the ten archived Step 5 orders per menu is drawn as the fixed display. It is shared by the three models and
is also part of the rotating set.

**Pruning.** Each menu is pruned once, uniformly over canonical sibling IDs and independently of any response data:
- one place is dropped;
- one thing is dropped under each retained place;
- one type is dropped under each retained thing.

Wording and parentage are unchanged. This leaves 2 × 2 × 2 = 8 paths. Every deletion is listed in `stimuli.json` and
`prompts_frozen.md`. The same subset is used in every binary trial for that menu.

**Binary displays.** Each ternary display is filtered to the retained items, keeping their relative order. The filtered fixed display
becomes the binary fixed display.
- Rule for duplicates: a rotating binary display that duplicates another is replaced by a seeded unique legal permutation, and the
  fixed anchor is kept.
- Realized: no filtered display was a duplicate on any menu, so no replacements were made.
- Both places are listed first in at least one rotating binary display on every menu. Position balance at every level is recorded in
  `stimuli.json`.

**Prompts.**
- Ternary prompts are byte-identical to the archived Stage A Step 5 prompts.
- Binary prompts use the same template. The template has no counts or labels, so only the displayed options change. The diff is in
  `prompts_frozen.md`.

## Schedule and execution

**Waves and blocks.** There are two waves of ten blocks.
- Each block contains one call per model × menu × condition, 96 calls in a seeded random order.
- In each wave, every rotating display appears once per cell. Its block is assigned by a seeded permutation per wave, menu and
  condition, shared by the three models.

**Trial IDs** have the form `e107f|w<wave>|b<block>|<menu>|<model>|<cond>`. They never appear in prompt text.

**Dispatch.** The Stage A runner is reused:
- blocks run in frozen order, and each finishes before the next starts;
- at most 8 calls are in flight;
- every attempt passes the allowlist guard (frozen ID and row digest) and the frozen body digest check;
- transport retries follow the Stage A rules (at most 5 attempts);
- a malformed model answer is never resampled;
- resume is by trial ID.

Identical requests are sent as independent calls. There is no local cache or deduplication.

**Stops:**
- the cap;
- a billing anomaly;
- a wrong model or route, or missing provenance (no returned model or provider);
- reasoning tokens or reasoning content;
- a non-retryable rejection;
- a row outside the allowlist;
- a repeated provider response ID (possible replay);
- the early parse check: no parseable reply among the first ten of a model × condition.

**Cap.** The original Experiment 107 ceiling is **$16, cumulative**. Stage A committed $0.424268, so the follow-up cap is $15.575732.
This includes retries. Each in-flight call reserves its worst case at ceiling prices.

**Logged per call:** trial ID, wave, block, display slot, prompt hash, semantic IDs (in the analysis tables), raw output, parse status,
provider metadata (returned model and provider, response ID, finish reasons, cached tokens), usage and cost.

## Parsing

The parser is the frozen Stage A strict parser (`word_paths.design.parse`, step 5):
- ternary replies are checked against the full menu;
- binary replies are checked against the pruned menu.

A binary reply naming a pruned word is invalid (`unknown_word`) and is also flagged `pruned_words_only` in `f_responses.csv`. Every
invalid reply is counted by reason.

## Analysis (frozen in `analysis.py`)

**Primary outcome.** For each model × menu × condition: the count of the most frequent legal complete path out of 20 planned trials.
The tables show its words, all tied modes, invalid replies, the runner-up path and count, and the gap.
- Stable means at least 14/20. Sensitivities: 12/20 and 16/20.
- The v1.4 rules are kept and reported separately, per condition:
  - S: menus with any stable model.
  - D: menus with two stable models whose endpoints differ.
  - F: for ternary only, a strong conflict with the archived Stage A Step 3 stable type.
  - Also: the descriptive target (lexicographic tie rule, ties flagged) and usability.
- Stable cells are counted out of 8 per model and out of 24 overall.

**Contrasts** use the modal share (count / 20) in percentage points:
- fixed − rotating at each branching level;
- binary − ternary under each order regime;
- the interaction, (2F − 2R) − (3F − 3R).

They are shown per menu and model and as model means. Pooled values average models within a menu, then menus equally. Descriptive 95%
intervals come from 10,000 resamples of whole menus with replacement, keeping all models and conditions together. With eight menus,
these intervals are rough. The same contrasts are repeated on chance-adjusted agreement and on modal excess over the uniform
expectation.

**Reproducibility:**
- The wave 1 mode is scored by its frequency in wave 2, averaged over tied modes, with ties flagged.
- Exact agreement across waves:
  - fixed cells are paired by block index (10 pairs), with the other 90 cross-wave pairs alongside;
  - rotating cells are paired by same display (10 pairs) and different display (90 pairs).
- Invalid pairs are excluded, and denominators are given.

**Chance benchmarks:**
- Agreement A = Σ nᵢ(nᵢ − 1) / (n(n − 1)) over valid answers, and (A − 1/K)/(1 − 1/K) for K = 8 or 27.
- 100,000 uniform simulations at each observed (valid n, K) give the expected winning count, its 95th percentile, P(≥ 12, 14, 16)
  and P(max ≥ observed).
- Raw and adjusted results are shown side by side.

**Where paths diverge:**
- place and two-word prefix agreement;
- first-listed choice rates at each level, conditional on reaching the node (chance is 1/3 or 1/2);
- whether fixed favorites follow display position when reordered: over rotating trials whose display moves the fixed favorite, count
  replies naming the same words against replies naming whatever path occupies the favorite's fixed positions, and flag when the
  positional count is larger;
- whether the ternary favorite survives pruning;
- whether models have different stable favorites on the same menu.

**Fresh 3R versus archived Stage A Step 5:** modal counts, their difference, and the TV distance. Shown separately and not pooled.

**Interpretation limits:**
- One pruned subset per menu leaves word composition confounded with branching.
- One fixed anchor per menu limits generalization.
- The 14/20 criterion is not changed after seeing results.
- These data establish generation reliability only.

## Status

After analysis: `AWAITING_STAGE_A_FOLLOWUP_REVIEW`. Nothing further runs without Chris's decision.

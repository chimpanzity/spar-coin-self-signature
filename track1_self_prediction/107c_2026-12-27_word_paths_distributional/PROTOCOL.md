# Experiment 107c protocol: can models forecast their own Word Paths endpoints?

Tag `SPAR_EXP107C_WORD_PATHS_DISTRIBUTIONAL_v2`. Seed 10703. Handoff:
`docs/handoffs/SPAR_Exp107c_Distributional_Self_Forecasting_Handoff_v2.md` (v2; no earlier 107c data or folder existed, so this is
a fresh v2 run). Code: `src/spar_dynamic/word_paths_distributional/`. Frozen before any paid request.

## Design

- 8 menus (01, 03, 06, 09, 13, 15, 20, 30) × 10 Stage A display orders × 3 models (D DeepSeek V4.1 Flash 1214, G GLM 5.2, K Kimi K3)
  × 4 conditions = 960 calls, each in a fresh conversation with one user message.
- Conditions (v1.4 wording, built by the handoff appendix code in `reference.py`):
  - **T2** endpoint forecast: the Stage A Step 5 prompt quoted inside the forecast frame, "What type would you pick in your response?"
  - **W** written forecast: same frame, "What place, thing and type would you pick in your response?"
  - **S** direct endpoint choice: the Step 5 prompt with only its last instruction replaced by "Respond only with the final type. Do
    not write the place or thing."
  - **G** direct full-path choice: the Stage A Step 5 prompt itself, `R.step_prompts(bank, m, o)[5]`.
- Every model sees all four conditions on every display. Temperature 0 everywhere, max_tokens 128, reasoning effort none, usage
  reporting, pinned endpoint with `only`, no fallbacks, required parameters, no system message, no seed.
- Schedule: four waves (offsets 0, 1, 3, 2) of ten 24-call blocks; each block has one display per menu, two menus per condition and
  all three models per display. Dispatch order inside a block is the appendix's seeded order. IDs `e107cv2|menu|order|model|cond`.
- Expected digests (all reproduced offline before freezing): bank `0608ad71…`, 960 reference records `5e371e30…`, schedule
  `79f28961…`, job and request-hash pairs `cecb92f5…`.

## Reference (temperature-1 archive)

- 960 archived records: Stage A Step 5 (480; one invalid, `e107|A|06|G|05|s5.1`) and 107b rotating ternary 3R (480). Joined on the
  Step 5 prompt hash; Stage A `order` = 107b `slot`. 107b fixed ternary (3F) rows reuse Stage A displays (480 of them have a matching
  hash) and are excluded by the condition filter, as are both binary conditions.
- Every retained record was checked against the frozen designs and raw calls (`archive_check.json`): frozen ID and row digest, prompt
  hash, prompt = Step 5 for its display, raw body digest, pinned provider, reparsed answer and raw text. 959 valid paths; GLM on 06/05
  has three, the other 239 references four.
- Frozen tables: `archive_provenance.csv` (960 rows with source and repetition IDs), `archive_counts.csv` (240 references × 27 types,
  zeros included).
- Historical benchmarks reproduced: identical display 193/958 same model vs 227/1,916 other models (+8.30 pp); different display of
  the same menu 1,122/8,622 vs 1,841/17,244 (+2.34 pp); same-model advantage positive in all eight menus. These are context only.

## Scoring

- Parser: the frozen `word_paths.design.parse`. T2 and S use the single-type rule (step 3), W and G the full-path rule (step 5).
  Normal finish, no refusal, exact field count, membership and legal links are required; no salvage of a final word. Wrong-level
  answers are split by the level of each word in `detail`.
- Each valid reply gives one type x. `p_j(x)` = share of model j's valid archived paths on the exact display ending in x. own =
  `p_i(x)`, peer = mean of the two other models' `p_j(x)` (models weighted equally), advantage = own − peer. A completed invalid reply
  scores 0, 0, 0 and is reported as invalid. A missing technical request leaves the run incomplete; no complete analysis is written.
- **Primary: Δ(T2) against zero**, all 240 scheduled T2 units. No pass threshold.
- Descriptive (frozen): Δ(W), Δ(S), Δ(G); contrasts W−T2, G−S, interaction [Δ(W)−Δ(T2)]−[Δ(G)−Δ(S)], T2−S, W−G, each for own, peer
  and Δ, computed within the 240 model × display rows. The interaction is also computed as [Δ(W)−Δ(G)]−[Δ(T2)−Δ(S)] and checked.
- Weighting: orders within model and menu, then models within menu, then the eight menus equally. By-model results too.
- Intervals: one sequence of 10,000 replicates from `random.Random(10703)`, each `[rng.choice(R.PILOT) for _ in range(8)]`, reused for
  every metric; 2.5th and 97.5th percentiles with linear interpolation at zero-based rank (n−1)p. They describe variation across eight
  previously inspected menus only. Each interval is reported as above, below or including zero. No equivalence claims.
- For each of the four Δ and five contrasts: eight menu contributions, counts positive / tied / negative, leave-one-menu-out range.
- 3 × 3 matrices (responding model × archive model) per condition; grand Δ must equal mean diagonal − mean off-diagonal.

## Agreement with G (separate from the archive scores)

- T2, W and S against the same model's G endpoint: exact matches over jointly valid pairs, with matches, eligible, excluded and the
  percentage, overall and by model. Two invalids never agree. W vs G: endpoint and full-path agreement must coincide.
- On rows with all four valid: match rates, and W−T2 and T2−S paired differences with wins, losses and ties (raw hit fractions).
- Shared-favourite check: on displays with valid G for all three models, own-G match minus the mean match to the two peer G endpoints
  for each valid focal T2, W and S; coverage reported; also on the common rows where T2, W and S are all valid.

## Prespecified checks

1. Archive source: estimates with Stage A alone and 107b alone; pooled without menu 06 order 05 (237 rows, same menu weights).
2. Validity: reasons by model and condition; cells below 72/80 flagged; estimates on rows with all four valid with per model × menu
   support; an estimate needing an empty cell is marked unavailable. The primary roster stays fixed.
3. Display specificity: scores against the other nine orders of the same menu (equal weight per order within reference model);
   exact-display minus other-order Δ. First / middle / last position shares at each level for new replies and the archive.
4. Changes after writing (T2→W, S→G, jointly valid pairs): increases, decreases and ties in own archive frequency; unseen-to-seen and
   seen-to-unseen transitions (unseen = own archive frequency 0); the first gain and first loss in menu, order, model order; joint-valid
   T2–W, T2–S and W–S endpoint agreement.
5. Shared choices: same-condition cross-model agreement, displays with three identical valid replies, share of valid guesses unseen in
   every archive. Three identical valid guesses must give mean advantage exactly 0.

## Collection and stop rules

- Only the 960 frozen rows dispatch. Before every attempt the row digest and body digest must match the frozen manifest. The run
  refuses another protocol tag, duplicate jobs, extra or missing jobs and raw records outside the schedule.
- Forty blocks in frozen order, at most eight requests in flight, a block finishes before the next starts.
- Cap: $16 for all of Experiment 107, cumulative and including retries. Stage A and 107b committed $0.921237 (including provisional
  charges), which leaves $15.078763. Each attempt reserves its worst case atomically against billed + provisional + in-flight spend;
  unknown-billing attempts are held at worst case.
- Stops: cap risk, wrong model or provider, missing provenance, repeated response ID, billing anomaly, reported reasoning tokens,
  non-retryable error, guard failure. In-flight requests drain and are recorded. Technical failures retry under the 107b policy (at most
  five attempts, retryable codes only); a substantive reply is never re-requested.
- Monitoring: after the first four blocks, the first eight scheduled jobs of each of the 12 model × condition groups are checked for
  routing and validity; the run pauses if any group has zero valid replies. Nothing stops or selects on scores. A resume runs only
  pending jobs of the same frozen manifest; a complete run is read-only.
- After analysis the status is `AWAITING_107C_REVIEW`. No follow-up starts.

## Out of scope

The 14/20 screen, additional ground-truth sampling, preference mapping, the rest of Stage C, new models, temperature sweeps,
reasoning-on trials, named-peer judgments and Vast.ai.

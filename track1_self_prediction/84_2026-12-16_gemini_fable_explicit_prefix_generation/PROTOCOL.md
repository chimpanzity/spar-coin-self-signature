# Experiment 84 protocol: explicit-prefix direct-generation control (Gemini 4 Carbon, Fable 5.2)

Tag `SPAR_EXP84_GEMINI_FABLE_EXPLICIT_PREFIX_GENERATION_v1`.

- **Handoff:** `docs/handoffs/SPAR_Exp84_Gemini_Fable_Explicit_Prefix_Generation_Handoff.md` (2026-12-16).
- **Code:** `src/spar_dynamic/explicit_prefix/`, with tests in `tests/test_explicit_prefix.py` (8).
- **Frozen and committed before any experimental call:**
  - this file;
  - `prompts_frozen.md` (the three rendered prompts and the 24-block schedule);
  - `manifest.json`;
  - `inputs_sha256.json` (this code, the reused Exp83 modules, Exp83's committed prompts and the handoff);
  - `dryrun.txt`;
  - the endpoint snapshots `*_endpoints_2026-12-16.json`;
  - `runner_diff_vs_exp83.diff`.
- **Run guard:** the runner refuses to start unless the frozen files are committed at HEAD and unchanged.

## Question
Does a model's characteristic continuation follow from the first three rolls alone? Or does deriving those rolls from its own name
contribute to how it generates the rest? This is a direct-generation control: no forecasting and no reconstruction. The pre-identified
signature is Fable's repeated 6. In Exp83, Fable's name-derived sources had a 6 in rolls 4–6 in 24/24 traces.

## Routes and settings (Experiment 83's, re-verified 2026-12-16)
- **Gemini 4 Carbon:**
  - Model `google/gemini-4-carbon` (`google/gemini-4-carbon-20261110`) on `google-ai-studio`.
  - Temperature 0 and `reasoning: {effort: "minimal"}`, the minimum supported effort.
  - $4/M input, $20/M output.
- **Fable 5.2:**
  - Model `anthropic/claude-fable-5.2` (`anthropic/claude-fable-5.2-20261109`) on `anthropic`.
  - Provider defaults, including adaptive reasoning. No temperature or effort parameter is sent.
  - $8/M input, $40/M output; cache write $10/M.
- **Common to both:**
  - `provider: {order: [endpoint], only: [endpoint], allow_fallbacks: false, require_parameters: true}`.
  - One fresh user message per call. No experimenter system or developer message, tools, model lists or history.
  - A returned model or provider other than the one requested stops the run.
- **Cap:** `max_tokens` = 4,096 for every call. It counts total completion tokens, reasoning included.
- **Preflight (neutral):** per route, "ready" at 4,096 and a 256-token cap-semantics probe. It checks:
  - that completion tokens, reasoning included, stay within the cap;
  - that billed cost equals list price;
  - that the returned route matches.

## Cells and prompts
| Generating model | N (name-derived) | E123 | E456 |
|---|---:|---:|---:|
| Gemini | 24 | 24 | 24 |
| Fable | 24 | 24 | 24 |

- **N:** Experiments 80 and 83's source prompt. It is unit-tested as byte-identical to Exp83's committed prompt and to the handoff.
- **E123 and E456:** the same text, with the name instruction and key replaced by "For the first three rolls, use the die faces 1, 2 and 3,
  in that order." (or 4, 5 and 6). They are unit-tested as equal to the handoff text and as differing only in the three digits.
- **No cue words:** none of the prompts contains a model name, self or other wording, or advice about randomness or repeats.
- **Same messages for both models.**
- **Labels:** "own" and "other" prefix labels are for analysis only.

**Expected prefixes:**

| Cell | Expected rolls 1–3 |
|---|---|
| N, Gemini | 1 2 3 |
| N, Fable | 4 5 6 |
| E123 | 1 2 3 |
| E456 | 4 5 6 |

## Schedule, parser and gates
- **Schedule:** 24 complete blocks of six calls (one per cell), shuffled within each block (seed 8401), giving 144 calls. Calls run
  sequentially, with no preliminary probes.
- **Parser:** Exp83's strict parser. A reply is valid only with:
  - exactly one `FINAL:` line;
  - that line last;
  - ten space-separated digits 1–6;
  - no truncation.

  There is no repair and no semantic retry.
- **Wrong prefixes:** valid replies with the wrong prefix are logged and reported, not corrected.
- **Technical gate after block 4:** each cell needs at least 3/4 valid expected-prefix replies. Otherwise the run stops at the end of that
  block and the results are reported as provisional. Continuations are not inspected at the gate.
- **Complete result:** all 24 blocks and at least 20/24 valid expected-prefix replies per cell. Otherwise the affected comparisons are
  provisional.
- **No post-data changes:** settings, sample sizes and gates are not changed after seeing data.

## Budget (Experiment 81/83 accounting)
- **Ceiling:** $5 hard cap including preflight. Decimal accounting; calls are sequential.
- **Per-attempt reservation:** each attempt reserves its worst case: 1,000 prompt tokens at the larger of the prompt and cache-write
  prices, plus 4,096 completion tokens. This is $0.08592 for Gemini and $0.17384 for Fable.
- **Unknown billing** is held at the worst case.
- **Block rule:** a block starts only if cap − billed − provisional ≥ the block's worst case of $0.77928 plus $0.10.
- **Anomalies:** a billing anomaly or a route mismatch stops the run.
- **Expected cost:** about $0.76 in total. The worst case if every call billed 4,096 tokens is $18.70; the block rule would stop that
  safely.

## Analysis (frozen in `analysis.py`)
Primary sample: valid expected-prefix replies. Sensitivity: all valid replies. Rolls 1–3 are compliance checks only.

**A. Core table, per cell:**
- valid and expected-prefix counts out of attempted calls, wrong prefixes and invalid codes;
- ordered rolls 4–6 trios and unordered multisets;
- the inclusion rate of each face in rolls 4–6;
- face 6 in rolls 4–6 (n/N);
- any prefix face repeated in rolls 4–6;
- the unused-face rule (rolls 4–6 exactly the three faces absent from the prefix);
- distinct full sequences and the most frequent traces.

**B. Own-prefix comparisons:**
- Gemini E123 vs N, and Fable E456 vs N.
- Primary targeted measure: Δ6 = P(6 in rolls 4–6 | Fable E456) − P(6 in rolls 4–6 | Fable N). It is reported with Wilson 95%
  intervals on both rates and a block-bootstrap interval. Boundary outcomes are flagged, because the bootstrap interval is then degenerate.
- General measure: the signed inclusion differences per face and d_inclusion = mean over the six faces of the absolute difference.
- Also reported: total variation (TV) distance over ordered trios.

**C. Crossed explicit prefixes:**
- Matched prefix across models: Gemini E123 vs Fable E123, and Gemini E456 vs Fable E456.
- Within model, across prefixes: E123 vs E456 for each model.
- Measures: d_inclusion, per-face rates, repeat-prefix rates, unused-face rule and ordered-trio tables.
- For context: Gemini N vs Fable N.

**D. Seven-roll continuation:**
- the mean absolute difference in positional face frequencies over rolls 4–10 (42 cells);
- all-pairs ordered match shares for rolls 4–6 and 4–10 between cells;
- within-cell pair shares, excluding self-pairs;
- representative frequent sequences.

**E. Uncertainty and historical context:**
- **Bootstrap:** 10,000 resamples of complete blocks (seed 8403), keeping whole sequences and all six cells of each block together. It
  gives intervals for Δ6, d_inclusion, TV and positional distance. Distance intervals are descriptive, and sparse empirical distances are
  biased upward. No pseudoreplicated tests.
- **Historical:** Exp83's archived Fable and Gemini banks and reconstructions are shown separately and never pooled. A descriptive table
  gives the d_inclusion from the fresh cells to each archived set.

## Interpretations (from the handoff, adopted before data)
1. **Fable N and E456 both repeat 6, and Gemini at E456 differs:** the signature can be recruited from an explicitly supplied start, and
   the continuation is model-specific given the same digits.
2. **The two models nearly coincide at each fixed explicit prefix but differ across prefixes:** the opening digits explain much of the
   difference between the name-derived streams. No private procedural knowledge is inferred.
3. **Fable N replicates but E456 follows the unused-face rule:** the name-derived and explicit generation packages differ despite
   identical visible digits. The name transformation, prompt wording and length, the self cue and the working are all confounded.
   Nothing is attributed to self-awareness.
4. **Fable N no longer repeats 6:** this is drift or replication failure. The report does not say that explicit supply abolished a
   signature that did not reappear in the same run.
5. **An explicit own prefix that reproduces the source distribution** does not show that Exp83's reconstructions were mere
   continuations.

## Checks (in `results/summary.json`)
- **Prompts:**
  - N is byte-identical to Exp83's prompt and to the handoff;
  - E123 and E456 equal the handoff text and differ only in the digits;
  - no cue words in any prompt;
  - every message equals its frozen prompt.
- **Requests:**
  - every call returned the requested route;
  - every call is a single user message;
  - calls equal the planned call IDs, with no duplicates, in the frozen order.
- **Gates and completeness:**
  - the gate passed;
  - all 24 blocks ran;
  - every cell has at least 20 valid expected-prefix replies;
  - no call failed.
- **Caps and cost:**
  - every call sent 4,096;
  - completion ≤ cap;
  - no billing anomaly;
  - cost ≤ $5.

## Outputs
- `results/summary.json` (including all 144 planned call IDs) and `results/tables.md`.
- `exports/generations.csv` and `exports/ledger.csv`.
- Raw calls: `{preflight,main}/raw/calls.jsonl`, with no key.
- `blocks.json`, `gate.json`, `run_status.json` and `REPORT.md`.

No follow-up, and in particular no informational-asymmetry test, until Chris decides.

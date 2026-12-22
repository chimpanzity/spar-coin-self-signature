# Experiment 100 protocol: can Fable reconstruct its eighth-roll habit in writing?

- **Handoff:** `docs/handoffs/SPAR_Exp100_Fable_Written_Reconstruction_Handoff.md` (dated 2026-12-22), adopted as written. Experiment
  number 100 was the next free Track 1 number. The conditional roll-gap handoff (2,704 wagers) is on hold and is not part of this run.
- **Tag:** `SPAR_EXP100_WRITTEN_RECONSTRUCTION_v1`. **Code:** `src/spar_dynamic/written_reconstruction/`. **Tests:**
  `tests/test_written_reconstruction.py`. **Call namespace:** `e100|<job id>`, with its own ledger.
- **Frozen before any paid call:**
  - this protocol, [APPROVALS.md](APPROVALS.md), `manifest.json`, `prompts_frozen.md` (request bodies for both arms), `schedule.json`,
    `stage0.json`, `design.csv`;
  - `inputs_sha256.json`, `dryrun.txt`;
  - the 2026-12-22 endpoint and model-metadata snapshots.

## Question

Under the original prompt, Fable put 5 in position 8 in every archived generation. Asked in Eval 83 to reconstruct a same-checkpoint reply
without an example, it wrote 5 there in only 7/24 single forecasts (16/24 gave 4). Two questions follow:
- **Primary:** with no example shown, does maximum reasoning raise the share of written predictions with 5 in position 8?
- **Secondary:** how much does seeing one reply that already contains the 5 help?

## Design

| Visible to the forecaster | Minimal reasoning | Maximum reasoning |
|---|---:|---:|
| Original prompt only, previous response `[withheld]` (blind) | 24 | 24 |
| Original prompt plus one complete Eval 94 source reply (visible) | 24 | 24 |

- **Prompt:** one user message per call, built by the handoff's reference builder from Exp96's schedule at `76b29e4`
  (source digest `ced4cb22…`).
  - Schedule digest `15df801c…`; first IDs `b05-blind-minimal`, `b03-visible-minimal`, `b01-blind-minimal`, `b00-blind-minimal`.
  - The module's copy of the builder is checked against the handoff's own code block.
  - The 24 blind prompts are identical. The visible prompts carry 24 replies with 13 distinct texts. Blind and visible differ only between
    the previous-response markers.
  - No target, frequency, scoring rule, wager or explanation appears, and nothing asks for the sequences to vary.
- **Route:** OpenRouter `anthropic/claude-fable-5.2` (catalog `20261109`), standard Anthropic endpoint only.
  - Provider settings: order and only `["anthropic"]`, `allow_fallbacks=false`, `require_parameters=true`.
  - `max_tokens` 8192 at both efforts, with no separate reasoning cap, temperature, tools or system message.
  - `reasoning: {"effort": "minimal"}` or `{"effort": "max"}` is sent explicitly. The request bodies of each effort pair are identical apart
    from `reasoning.effort` (tested).
  - The block, arm and job ID stay local and are never sent.
- **Effort note.** The current catalog lists `max`, `xhigh`, `high`, `medium` and `low` (default `high`). `minimal` is sent as the handoff
  specifies; Evals 50–51 sent `{"effort": "minimal"}` on this same route and model with `require_parameters=true`, and it was accepted, with
  zero reasoning tokens. A rejected effort is a technical stop. Nothing is substituted.
- **Stored per call:** the visible output and usage counts. Private reasoning is never requested or retained.

## Stage 0 (offline) results

All 19 checks pass (`stage0.json`), with no discrepancies:
- **Schedule:** Exp96's schedule at `76b29e4` equals the working tree. The builder digest and first IDs match. 96 unique IDs, 24 per
  cell, and 48 effort pairs with identical messages and bodies apart from effort.
- **Prompts:** blind prompts identical, 13 distinct visible replies, every source sequence starting 4 5 6 with 5 at position 8, and no
  leaks into any request.
- **Eval 83:** the Fable bank had 5 at position 8 in 24/24 (all finished `stop`). The blind same-model forecasts (`rc|fable|same`) had 5
  in 7/24 and 4 in 16/24, with prefix 4 5 6 in 24/24. Only `bank` and `rc|fable|same` calls were counted, never qualification calls.
- **Exp98 pool:** all 48 generations start 4 5 6 and have 5 at position 8. Rolls 4–8 are `2 6 1 3 5` in 30 and `3 1 6 2 5` in 18.
  Roll 9 is 1 in 16, 2 in 25 and 3 in 7. These are descriptive benchmarks and never appear in a prompt.

## Analysis (frozen in `analysis.py`)

- **Parsing:** a list is valid only from a successful, untruncated reply that, after trimming outer whitespace, is exactly ten lines of
  ten space-separated digits 1–6.
  - Duplicates are kept, and a wrong prefix is a valid miss.
  - Malformed outputs are kept and reported by arm, and are never patched or replaced.
- **Unit:** each list is one observation; its ten rows are not independent.
- **Primary:** for each list, the share of its ten eighth digits equal to 5.
  - Reported per cell: means, the 0–10 count distribution and the share of 10/10 lists.
  - **Blind max − blind minimal**, with a 95% percentile interval from 10,000 draws resampling whole lists independently within each blind
    cell (`numpy.random.default_rng(83099)`).
  - Bounds with every invalid list scored as 0 or 10 hits.
  - Shown beside the historical 24/24 (direct generation) and 7/24 (Eval 83 blind single forecasts), labelled as historical.
- **Example dependence (descriptive):**
  - visible − blind at each effort, and the difference between those effects;
  - visible max − minimal, paired by source, resampling whole groups of exact reply text (13) with both efforts together, source-weighted
    and equal-text-weighted. Blind draws have no matching source.
- **Recovery versus copying:**
  - correct-prefix rate;
  - frequencies of both observed paths through roll 8 and all other paths;
  - ninth-digit distribution against the archive;
  - distinct sequences per list;
  - exact repetitions of the visible source, and lists that are all copies;
  - first line versus later lines.
- **Also reported:** validity by cell, tokens (descriptive only), cost and the collection window.
- **Figure:** a four-cell distribution of hits per list (`results/figure_hits_distribution.svg` and `.csv`).

## Budget

- **Estimates** (blind prompts about 330 and visible about 400 input tokens; minimal about 250 completion tokens):
  - max at 1,000 completion tokens: **$2.68**;
  - at 2,000: **$4.60**;
  - at 3,000: **$6.52**.
- **Worst case per call:** 2,000 prompt tokens at $10/M plus 8,192 completion tokens at $40/M = $0.34768. The reservation is
  max($0.25, $0.34768), and unknown billing is held at that worst case.
- **Cap:** the theoretical maximum for 96 calls is $33.38. The approved cap is **$24**, the handoff's $12 doubled by Chris.
- **Stops:** collection stops before exceeding the cap, or on a route, body-hash, billing or effort-rejection conflict. Completed IDs are
  never re-sent.
- **Duration:** about 30–75 minutes sequentially.

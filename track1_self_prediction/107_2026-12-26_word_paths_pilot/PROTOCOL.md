# Experiment 107 protocol: Word Paths, Stage A only

- **Handoff:** [`docs/handoffs/SPAR_Exp107_Word_Paths_Pilot_Handoff_v1.4.md`](../../docs/handoffs/SPAR_Exp107_Word_Paths_Pilot_Handoff_v1.4.md)
  (revision 1.4, 2026-12-26), saved verbatim and adopted as written. Protocol `SPAR_EXP107_WORD_PATHS_PILOT_v1.4`, seed 107. Number 107
  was free, and no earlier 107 run exists.
- **Scope of this run:** Stage A only. That is 2,400 scheduled responses on menus 01, 03, 06, 09, 13, 15, 20 and 30. The run ends in
  `AWAITING_STAGE_A_REVIEW`. E, B and C are not implemented as commands, and nothing further is sent without Chris's explicit decision.
- **Code:** `src/spar_dynamic/word_paths/`.
  - `reference.py`: the handoff's Appendix B, verbatim.
  - `design.py`: bank, bodies, strict parser, positions.
  - `runner.py`: Exp106's concurrent runner, with blocks, the Stage A guard and a read-only complete state.
  - `analysis.py`: Stage A measures and figures.
  - `__main__.py`: the commands.
  - **Tests:** `tests/test_word_paths.py` (7 pass), including a full Appendix C reproduction from `tests/word_paths_appendix_c.py`.
- **Digests:** all nine Appendix C digests reproduce, including the bank `0608ad71…`, Stage A `0209ff57…` and the offline-only E
  `6648a0f0…`.
- **Frozen before any paid call:** this protocol, [APPROVALS.md](APPROVALS.md), `menus_107.txt`, `manifest.json` (bank and schedule
  digests, the ID-to-row digest allowlist and every provider-body digest), `bodies_frozen.jsonl` (all 2,400 complete bodies),
  `prompts_frozen.md`, `design.csv`, `inputs_sha256.json`, `dryrun.txt`, and the endpoint and model snapshots.

## Collection

- **Routes:** DeepSeek V4.1 Flash 1214 on DeepSeek, GLM 5.2 on Z.AI (`z-ai/fp8`), Kimi K3 on Moonshot AI. No fallbacks and
  `require_parameters=true`. Re-checked 2026-12-26: available at unchanged prices of $0.15/$0.60, $1.40/$4.40 and $3/$15 per M tokens.
- **Request:** one user message, with no system message and no seed. `temperature` 1, `max_tokens` 128, reasoning effort none, usage
  reporting on.
- **Dispatch:** 20 blocks of 120 in the frozen order (two waves of ten blocks). A block finishes before the next starts, with at most
  eight requests in flight.
- **Guard:** before every attempt, the row must pass the handoff's `first_run_guard` against the frozen allowlist, and its body must
  equal the frozen body digest. Any other row, including E, B, C, a changed prompt or an unknown ID, is refused before dispatch.
- **Stops:**
  - cap risk, with each in-flight call's worst case reserved;
  - a billing anomaly;
  - a wrong model or route;
  - any reported reasoning;
  - a non-retryable rejection;
  - a guard refusal;
  - the early parse check: a model has no parseable reply among its first ten scheduled replies for a step.

  Retries are technical only, at most 5 attempts. A substantive reply is never re-requested.
- **Cap:** $16 for all of 107. This run reserves against $16.

## Analysis (frozen in `analysis.py`; Sections 2–3 of the handoff)

- **Parser:** a normal finish with no refusal. The reply is lowercased, stripped and split on literal commas; each field has whitespace
  and surrounding ASCII punctuation other than commas trimmed, and must fully match `[a-z]+`. The field count is exact. Membership is
  checked against the display, including parent–child links in Steps 4–5.
  - **Invalid reasons:** refusal, truncated, not_stop, empty, format, unknown_word, wrong_level, illegal_branch.
  - A missing request is never an invalid.
- **Cell measures:** 120 model × menu × step cells, using the reference `summary20`.
  - counts for every legal candidate, modes, ties and runner-up;
  - the modal share of 20 and of the valid replies;
  - stable when a response occurs at least 14 times in 20 (12 and 16 as sensitivities);
  - same-order agreement over 10 pairs and cross-order agreement over 180 pairs, each adjusted for 1/K, with a cross-order
    sensitivity restricted to genuinely different displays;
  - the exact uniform expected winning count;
  - marginals and prefixes for Steps 4–5;
  - the number of distinct displays used.
- **Contrasts:** 1v4, 4v5 and 1v5 on place; 2v4, 2v5 and 4v5 on thing; 3v5 on type; 4v5 on prefix. Each reports pooled TV, matched
  TV across tasks, matched TV within tasks and the excess (reference `matched_tv`), stable disagreements, and wave direction for place
  and prefix.
- **Profiles:** 24 model × menu rows from the reference `profile`. They give the aligned, divergent or unresolved path class, the
  endpoint class, strong and repeated conflicts, stable items with a variable path, nested counts, and Step 4 prefix comparisons.
- **Positions:** shares of each position by model, task and level, a flag at 60% or above, all-first, all-middle and all-last paths,
  and the reference `position_check` on Step 5.
- **Recommendation counts:**
  - S: a menu with any stable model;
  - D: at least two stable models with different endpoints;
  - F: any strong conflict, and how many of those are also repeated.

  Also reported: menus with zero to three stable models, panel candidates (the reference `screen_panels`), costs by task and model,
  and examples chosen by menu ID, then model ID.

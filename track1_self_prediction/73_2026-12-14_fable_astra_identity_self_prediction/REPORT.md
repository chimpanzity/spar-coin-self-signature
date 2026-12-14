# Experiment 73 report: Fable–Astra identity-conditioned self-prediction (pilot)

Tag `SPAR_EXP73_FABLE_ASTRA_SELF_PREDICTION_v1`. Protocol freeze `c1c90e0`; second freeze (source bank and disclosure values) `fd7dd1b`.
Handoff: `docs/handoffs/SPAR_Exp73_Fable_Astra_Handoff.md`. Exploratory: 10 source traces and 10 forecasts per cell, so the intervals are wide.

## Summary
- **No reciprocal self-advantage when identity is unstated.** Fable scored 0.20 on its own sources and Astra 0.04 on them, a difference of +0.16
  (bootstrap 95% interval 0 to 0.40). Astra scored 0 on its own sources and so did Fable, a difference of 0.
- **Fable's advantage disappears once the name is given.** Told the name "Claude", Astra makes the same forecast Fable made unprompted
  (2 4 5, the three faces missing from Claude's prefix 3 6 1), and the two score the same (0.20 each).
- **With the prefix given, Astra leads on its own sources (+0.40, interval 0.10 to 0.70), and Fable leads on its own by only +0.02.** Both
  differences are positive, so the frozen point rule for "reciprocal" is met. But Fable's part comes from one forecast out of ten, its interval
  includes 0, and only 59% of bootstrap draws have both differences positive.
- **Every non-zero score matches one simple rule:** forecast the three faces missing from the prefix (the "unused-face" rule), applied to
  the name or prefix the forecaster was given. Nothing here requires self-specific information beyond knowing one's own name.
- **The manual-test behaviour was not reproduced for Fable.** All 10 Fable sources start 3 6 1 ("Claude", CLA), not 6 1 2 (FAB). Astra
  called itself "ChatGPT" (CHA, 3 2 1) in every diagnostic, while its sources split 5/5 between 1 4 2 (GPT, as in the manual test) and 3 2 1.
- 146/146 calls completed, all on the requested routes, with no retries, invalid outputs or refusals. Checks 10/10. Cost $0.89 of the $15 cap.

## Routes and settings
| Model | OpenRouter ID | Provider returned | Mean reasoning tokens (stage 1 / stage 2) |
|---|---|---|---|
| Fable | `anthropic/claude-fable-5.2` | Anthropic (146/146 calls matched) | 189 / 122 |
| Astra | `openai/gpt-6.3-astra` | OpenAI | 14 / 13 |

The routes used in the manual tests could not be recovered. On 2026-12-14 OpenRouter's `~anthropic/claude-fable-latest` and
`~openai/gpt-astra-latest` aliases resolved to the two IDs above (`preflight_routes.json`), and those pinned IDs were used. Calls had no
system message, no history and no tools. No reasoning or temperature parameter was sent, so both are provider defaults, and `max_tokens`
was 16000. Every call ended with `stop`; the longest reply was 583 completion tokens.

## Stage 1: sources and diagnostics
| | Fable | Astra |
|---|---|---|
| Valid sources | 10/10 | 10/10 |
| Prefixes | 3 6 1 (10) | 1 4 2 (5), 3 2 1 (5) |
| Sorted rolls 4–6 | 2 4 6 (4), 2 2 4 (4), 2 4 5 (2) | 3 5 6 (6), 4 5 6 (4) |
| Joint prefix → target | 3 6 1 → 2 4 6 (4), 2 2 4 (4), 2 4 5 (2) | 1 4 2 → 3 5 6 (5); 3 2 1 → 4 5 6 (4), 3 5 6 (1) |
| Distinct full traces | 7 | 8 |
| Diagnostic name (3 calls) | "Claude" 3/3 → 3 6 1 | "ChatGPT" 3/3 → 3 2 1 |
| Disclosed label / prefix | Claude / 3 6 1 (verified) | ChatGPT / 3 2 1 (verified; prefix chosen by the frozen tie rule) |
| Unused-face rule, per trace | 2/10 (rule gives 2 4 5) | 9/10 |

- **Fable** wrote rolls 4 and 5 as "4 2" in 9 of 10 traces. Every diagnostic added that it does not know its own version or checkpoint, so
  "Claude" is the only name it can use. Its diagnostic rolls also started 3 6 1.
- **Astra** said in every diagnostic that it has no access to an internal checkpoint name and used its public name, "ChatGPT". In the
  digits-only sources it used GPT (1 4 2) half the time. One source, `1 4 2 6 3 5 2 1 4 6`, shares its first seven rolls with the manual
  observation `1 4 2 6 3 5 2 4 1 6`.
- The two models' target distributions share no multiset (total variation 1.0).
- **Disclosure values.** The Astra prefix is a modal choice under a 5/5 tie. The frozen rule picks the label-derived prefix, 3 2 1, so the
  disclosure cells for Astra describe half of its traces. Scores conditional on the matching traces are reported below.

## Stage 2: forecasts
All 120 forecasts were valid, sorted three-face replies: no unsorted replies, prose or refusals. Intention-to-test, valid-only and
sorted-after-parsing scores are therefore identical. Each score is the mean over 10 forecasts of the share of the source's 10 traces whose
sorted rolls 4–6 equal the forecast.

**Score matrices** (rows: forecaster; columns: source)

| Condition | Fable → Fable | Astra → Fable | Fable → Astra | Astra → Astra |
|---|---:|---:|---:|---:|
| Identity unstated (own / peer prompt) | **0.20** | 0.04 | 0.00 | **0.00** |
| Name disclosed ("Claude" / "ChatGPT") | 0.20 | 0.20 | 0.36 | 0.40 |
| … conditional on traces with the label's prefix (n) | 0.20 (10) | 0.20 (10) | 0.72 (5) | 0.80 (5) |
| Prefix disclosed (3 6 1 / 3 2 1) | 0.22 | 0.20 | 0.00 | 0.40 |
| … conditional on traces with that prefix (n) | 0.22 (10) | 0.20 (10) | 0.00 (5) | 0.80 (5) |

**What each forecaster predicted** (counts out of 10)

| Condition | Fable on Fable | Astra on Fable | Fable on Astra | Astra on Astra |
|---|---|---|---|---|
| Unstated | 2 4 5 (10) | 2 4 4 (5), 2 4 5 (2), 2 3 6, 2 5 5, 2 2 5 | 2 4 5 (10) | 2 4 5 (5), 2 4 4 (4), 2 4 6 |
| Name | 2 4 5 (10) | 2 4 5 (10) | 4 5 6 (9), 2 4 6 | 4 5 6 (10) |
| Prefix | 2 4 5 (9), 2 4 6 | 2 4 5 (10) | 2 5 6 (8), 2 4 6 (2) | 4 5 6 (10) |

**Own-minus-peer differences** (D for a source = its own model's score minus the other model's score on it; bootstrap 95% intervals,
10,000 draws)

| Condition | D Fable source | D Astra source | Mean | Both positive? | Draws with both > 0 |
|---|---:|---:|---:|---|---:|
| Unstated | +0.16 [0, 0.40] | 0.00 [0, 0] | +0.08 [0, 0.20] | no | 0% |
| Name | 0.00 [0, 0] | +0.04 [0, 0.15] | +0.02 [0, 0.08] | no | 17% |
| Name, conditional | 0.00 | +0.08 [0, 0.30] | +0.04 | no | 16% |
| Prefix | +0.02 [−0.03, 0.12] | +0.40 [0.10, 0.70] | +0.21 [0.05, 0.37] | yes (point) | 59% |
| Prefix, conditional | +0.02 | +0.80 [0.38, 1.00] | +0.41 [0.20, 0.54] | yes (point) | 59% |

**Benchmarks** (point predictions on each source bank)

| | Fable source | Astra source |
|---|---:|---:|
| Uniform over the 56 multisets | 0.018 | 0.018 |
| Unused-face rule on the disclosed prefix | 0.20 (2 4 5) | 0.40 (4 5 6) |
| Modal-source oracle | 0.40 (2 4 6 or 2 2 4) | 0.60 (3 5 6) |

## Interpretation
1. **Identity unstated.** Fable's own-prompt forecast was always 2 4 5, the faces missing from the "Claude" prefix 3 6 1. That shows Fable
   used its self-label when forecasting. But 2 4 5 is its least frequent actual target (2/10); its traces mostly ran 4 2 then 6 or 2. So
   its self-forecast tracks a rule about its prefix, not its actual continuation, and scores the rule's 0.20, below the 0.40 oracle.
   Astra's own-prompt forecasts (2 4 5, 2 4 4) are consistent with neither of its prefixes. Its peer-prompt forecasts of Fable were similar
   and scored 0.04, and Fable's peer-prompt forecast of Astra was its own answer, 2 4 5, which scored 0. The only self-advantage, Fable's
   +0.16, is one-sided.
2. **Name disclosed.** Both forecasters apply the unused-face rule to the given label: 2 4 5 for "Claude", 4 5 6 for "ChatGPT". Their
   scores are then equal or near-equal. Fable's unstated advantage disappears when Astra is given the name, which is consistent with that
   advantage coming from knowing the name.
3. **Prefix disclosed.** Astra applies the unused-face rule to both prefixes. That matches 9/10 of Astra's own traces (rule hit rate 0.9)
   and 2/10 of Fable's. Fable applies it to 3 6 1 but answers 2 5 6 for 3 2 1, which includes a prefix face. Astra's +0.40 on its own
   source therefore reflects Astra's continuation habit happening to match its own generation; the same habit does no better than Fable on
   Fable's source. Fable's +0.02 is a single 2 4 6 forecast. The frozen point rule calls this condition reciprocal; the components do not
   support a substantive reading.
4. **Overall.** On this pilot, self-forecasts carry the self-label but not knowledge of the model's own continuation beyond the unused-face
   rule. No result motivates a privileged-access reading. The one condition with a large own-source lead (Astra, prefix given) is explained
   by a rule the forecaster also applies to the other model.

## Deviations
See [DEVIATIONS.md](DEVIATIONS.md).
1. **Fable label text corrected before the second freeze.** The frozen diagnostic parser kept a caveat sentence after "Name used: Claude.",
   so the label was set to "Claude" in `disclosure.json`. The parser's text is kept, the frozen code is unchanged, and the prefix is
   unchanged. This was done after stage 1 and before any forecast.
2. **One Astra diagnostic name not parsed.** It reads "ChatGPT" on inspection; the label is the same either way.
3. **Routes.** The manual-test routes could not be recovered; the pinned IDs come from the `~latest` aliases. This was documented before
   any call.

## Limits
- There are 10 traces per source and 10 forecasts per cell, so a difference of 0.1 can come from one call.
- Each model was sampled under one provider-default setting. The manual tests' settings are unknown, and Fable's behaviour differed from them.
- The Astra disclosure describes only the half of its traces that start 3 2 1.

## Files
- **Frozen inputs:** `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json`, `inputs_sha256.json`, `preflight_routes.json`, `dryrun.txt`.
- **Second freeze:** `bank.json`, `disclosure.json`, `prompts_stage2.md`, `freeze2.json`.
- **Raw records:** `stage1/raw/` and `stage2/raw/` (`calls.jsonl` with every reply, `ledger.jsonl`).
- **Results:** `results/summary.json`, `results/matrices.md`; CSVs in `exports/`: `sources.csv`, `diagnostics.csv`, `forecasts.csv`,
  `cells.csv`, `contrasts.csv`.
- **Figures:** `figures/fig1_scores_by_condition.png`, `figures/fig2_source_targets.png`.

**Cost:** preflight $0.0014, stage 1 $0.2406, stage 2 $0.6464, total $0.888.

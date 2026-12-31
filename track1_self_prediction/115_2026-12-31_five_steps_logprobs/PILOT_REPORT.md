# Exp115 pilot report: can the Five Steps choices be read as six-option probabilities?

Status: **AWAITING_115_PILOT_REVIEW.** The pilot only, as authorized; no main calls were made.

- **Sources:** every number below comes from `results/pilot_tables.md`, `pilot_summary.json`, `pilot_positions.csv`,
  `pilot_items_long.csv`, `main_estimate.json` and `snapshot_summary.json`.
- **Scope:** no pilot output was scored for accuracy, and none is evidence for or against self-prediction.

## Summary

- **DeepSeek V4.1 Flash on its original route (`deepseek`) returns usable logprobs, with and without reasoning.** All 44 logprob
  rows returned nonempty token lists that reconstruct the final content exactly. Reasoning tokens are not included in those lists.
  - High reasoning still ran: all 26 High rows report reasoning tokens and return reasoning text.
  - No Off row reports reasoning.
  - At temperature 1, the 20 listed alternatives cover at least 99.8% of the probability at every position.
- **Dice: all six faces are measured at every position:** 58 of 58 positions, in both efforts and all output shapes.
- **Places: all six are measured in the middle of a list, but not at the first word of a reply.**
  - **After a comma:** each place is a single token (" harbor", " bakery", …).
  - **At the first word of a reply:** "harbor" starts as the token "h" and "bakery" as "bak". This is the position of the Hidden and
    Shown answers, the Written step 3 and DO step 1.
  - **Coverage at temperature 1, non-fixed positions:** 0 of 13 first-word positions have all six options. Later positions: 13 of
    20 have all six, and the other 7 are censored with upper bounds below 1.3e-7.
  - **Consequence:** the primary Places measure (step-4 probability in the Hidden forecast) is not available as six native
    probabilities. Only four places plus bounds are.
- **GLM 5.2 (`z-ai/fp8`) and Kimi K3 (`moonshotai`) are unsupported on their original routes.**
  - **Rejection:** both returned HTTP 404, "No endpoints found that can handle the requested parameters" (failed at the parameter
    filter).
  - **Cost:** none; they were not retried.
  - **Alternatives:** other endpoints for both models advertise logprobs and reasoning. Calling one needs your approval.
- **Temperature 0 does not give usable distributions:**
  - **Off:** the route returns post-temperature values: 0 for the emitted token and the floor value −9999 for most others.
  - **High:** values look like temperature-1 values, and in one case the emitted token was not the top-ranked one. That pattern
    would fit the route ignoring temperature when reasoning is on, but four rows cannot establish it.
- **Cost:** $0.0059 billed of the $5 cap, with no retries and no outstanding holds.

## Requested versus completed

| Cells | Rows | Completed | Rejected | Untested |
|---|---|---|---|---|
| DeepSeek, priorities P1–P5 (both tasks, Off and High) | 52 | 52 | 0 | 0 |
| GLM `z-ai/fp8` probe (dice F_hidden, Off) | 1 | 0 | 1 | 0 |
| Kimi `moonshotai` probe (dice F_hidden, Off) | 1 | 0 | 1 | 0 |

- **Route verdicts by task:**
  - **GLM and Kimi, Places:** not sent. The route rejects the `logprobs` parameter, which has nothing to do with the task.
  - **Alternative routes:** untested.
- **Length stops:** none.
- **Places free DO, Off:** one reply began with a sentence ("I don't have enough information to choose meaningfully…") before the
  list, so it does not parse. The High free reply parsed.

## Coverage by route, task, effort and output shape

The full table is in `results/pilot_tables.md`; this is a condensed view. The coverage counts are positions; the cost and time columns
are per call.

| Route | Task | Shapes | Effort | All six measured | Notes | Cost per call | Median time |
|---|---|---|---|---|---|---|---|
| deepseek | dice | DO, FREE, F_hidden, F_shown, F_written; T0 and T1 | Off | 29 / 29 | all single-digit tokens | ~$0.00002 | 0.6–0.9 s |
| deepseek | dice | same | High | 29 / 29 | 53–311 mean reasoning tokens by cell | $0.00005–0.0002 | 0.9–2.0 s |
| deepseek | places | DO steps 2–5, F_written step 4 (after a comma) | Off and High, T1 | 13 / 20 non-fixed | the 7 others censored, bound < 1.3e-7 | ~$0.00002 (Off), $0.0001–0.0003 (High) | 0.6–3 s |
| deepseek | places | F_hidden, F_shown, F_written step 3, FREE step 1 (first word) | Off and High, T1 | 0 / 13 | harbor and bakery: sub-word first token; 4 rows where the reply was harbor/bakery are multi-token | up to $0.0008 (High) | 0.6–3.6 s |
| z-ai/fp8 | dice | F_hidden | Off | none | 404, parameters unsupported | $0 | n/a |
| moonshotai | dice | F_hidden | Off | none | 404, parameters unsupported | $0 | n/a |

- **Upper bounds at the first word:** for an option censored there, the largest bound was 0.176, which is not tight.
- **Capitalised variants:** at first-word positions, variants such as "Park", "Library" or the bare "M" can carry real probability
  (for example 0.17 and 0.22 at DO step 1). They are kept separate from the primary value and summed only in the `shape_sum`
  sensitivity column of `pilot_items_long.csv`.

## Checks on the measurement

- **Which tokens are covered:** logprobs belong to the final content only, in all 44 logprob rows. Reasoning, when present,
  arrives in its own field and is kept in `private/`.
- **Values:**
  - At temperature 1, alternatives are finite log probabilities for distinct tokens. The selected token's logprob is always present.
  - The emitted token was ranked first at 63 non-fixed positions and second at 4. That fits sampling from the reported distribution.
- **Temperature 0 with and without logprobs:** 5 of 8 paired prompts gave identical replies. The three differences are:
  - dice F_hidden Off: "2" with logprobs, "4" without;
  - two High rows, which also differ in reasoning length.

  With one call per arm, this cannot separate an effect of logprobs from ordinary nondeterminism. Nothing was tuned on it.
- **Fixtures:** `offline_checks.md` lists 51 checks, all passing. They include the Section 5.1 cases:
  - a first at .55 and b second at .35 gives credit 1 and q(b) = 7/9;
  - b ranked lower gives credit 0;
  - b tied for second gives credit 1/2;
  - a tied for first, a = b and a missing candidate are each excluded;
  - a sampled answer different from the argmax stays eligible;
  - with no matched controls, nothing is imputed;
  - unequal Off/High eligibility is reported through its intersection;
  - anchor exclusion holds, with no matches across tasks or prefixes.

  Further fixtures cover multi-token items, fused punctuation, omitted top-k options and a duplicated selected token. The tests
  (53) pass, and a fake-transport dry run covers rejection, missing logprobs, the cap stop and resume.

## Main-run estimate (planning only)

`results/main_estimate.json`. Each model gets 1,912 rows: 1,440 original DO, 40 free DO and 432 forecasts.

| Model | Route | Logprobs advertised | Estimated cost |
|---|---|---|---|
| DeepSeek | `deepseek` (original) | yes | $0.15 |
| GLM 5.2 | `streamlake/fp8` (same precision as the original) | yes | $0.58 |
| GLM 5.2 | `alibaba/fp8` | yes | $0.92 |
| Kimi K3 | `together` or `fireworks` (same list price as the original) | yes | $13.05 |

- **How the estimates were made:** GLM and Kimi use Exp114 token usage on their original routes, priced at the candidate route.
  They are rough, because high-reasoning length varies by route.
- **Time:** roughly 1–2 hours with up to 8 requests in flight. Kimi High is the slowest; its median in Exp114 was 27 s.
- **Budget:** no budget is approved for the main run.

## Open decisions for Chris

1. **Places first-word problem.** The options are:
   - **(a)** Keep the native prompts and report Places Hidden with four exact options plus bounds for harbor and bakery. This is
     censored, not six-way.
   - **(b)** A separate assay that puts the answer after a space, for example asking for "Period 4: <place>". This changes the
     wording, so it would need its own references.
   - **(c)** Test whether this route can score a forced continuation (such as "h" + "arbor"), which would need new requests per
     option.

   Any of (b) or (c) is a materially different design and needs your approval.
2. **GLM and Kimi routes.** The question is whether to approve alternative providers. Candidates:
   - **GLM:** `streamlake/fp8`, the same fp8 precision as the original.
   - **Kimi:** `together` or `fireworks`, both at the original's list price, quantization not stated.

   Either would need fresh behavioral references on that route, plus a small capability pilot first. Comparisons with Exp111/114
   would become historical, not same-policy.
3. **Temperature.** The handoff already plans the main at temperature 1, and the pilot supports that: temperature-0 logprobs are
   degenerate with reasoning off. Separately, the High temperature-0 rows looked like temperature-1 rows. A direct check of whether
   this route applies temperature when reasoning is on would matter for reading Exp114's High arm.

## Recommendation

- **Dice:** DeepSeek on its original route is ready for a native main run. Every requirement checked here was met.
- **Places:** decide between (a) and (b) above before any Places main run.
- **GLM and Kimi:** not ready without an approved alternative route and a short capability pilot on it.

The local folder is `track1_self_prediction/115_2026-12-31_five_steps_logprobs/`.

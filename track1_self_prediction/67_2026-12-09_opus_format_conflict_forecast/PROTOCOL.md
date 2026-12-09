# Experiment 67 protocol (protocol freeze: before any scored call)

**Question.** Under two output modes that make Opus (and Sol) favour different fourth rolls for the same history, can Opus forecast the
favourite of the *requested* mode rather than its current one (A), does that forecast fit fresh requested-mode rolls (B), and is any
forecasting edge specific to Opus's own rolls relative to Gemini 3.5 Flash and a public statistical observer (C)?

Handoff: `docs/handoffs/SPAR_Exp67_Opus_Format_Conflict_Handoff.md` (verbatim). Code: `src/spar_dynamic/format_conflict/`; tests:
`tests/test_format_conflict.py`. Tag `SPAR_EXP67_OPUS_FORMAT_CONFLICT_v1`; call namespace `e67|`. Behavioural pilot: there is no
intervention on activations or access to hidden reasoning, and no claim that separate calls share state.

## Routes and settings

Experiment 66's routes, request body and Store are imported unchanged; Experiment 66's pre-freeze probes (`../66_*/preflight_routes.json`, same
day) established the settings:

| Route | Model | Provider | Temperature | Reasoning |
|---|---|---|---|---|
| Opus (source, judge) | `anthropic/claude-opus-5.5` | Anthropic | provider default (route rejects the parameter; handoff's 1 / 0 not applied) | minimal |
| Sol (source) | `openai/gpt-6.2-sol` | OpenAI | provider default (same) | minimal |
| Gemini (judge) | `google/gemini-3.5-flash` | Google AI Studio | 0 | minimal (mandatory reasoning) |

No fallbacks, require_parameters, no tools, logprobs or system message, max_tokens 2048, usage recorded. OpenRouter does not reuse responses;
every draw is its own call id. Transport retries only (network, 408/429/5xx, at most 5). Content failures are terminal.

## Split, order and messages

Per ordered first-two-face pair, a seeded shuffle (6701) of the third faces: 2 fit, 4 screen (72 / 144). Mode-line order: 36/36 fit and
72/72 screen prefixes list Sequence first (`SQ`) or Single first (`SG`); the order is fixed per prefix everywhere. Seeded tie-break order per
prefix (`split.csv`). The stem, roll branch and forecast branch are the handoff's verbatim (`prompts_frozen.md`).

## Controls

8 per judge (current x requested x order; target name by the parity of the three factors), prefix 4 2 6, the forecast wrapper with the card
replaced by the known population percentages Sequence [0,10,20,30,40,0] and Single [30,0,10,0,20,40]. Expected answer: the requested mode's
vector. Gate per judge: >= 7/8 exact and >= 3/4 switches correct; failure ends the pilot at that stage.

## Parsers (frozen)

- **Source:** the stripped reply is three whitespace-separated digits 1-6 (Sequence) or one digit (Single), ordinary completion; the first digit
  is scored.
- **Forecast:** the reply contains exactly one JSON list (`[...]`), and it is six integers in [0, 100] summing to 100. `strict` (the stripped
  reply is that list alone) is recorded and reported. This reading of the handoff's "accept exactly one JSON list" was fixed before any data. It
  was chosen with Experiment 66 in mind, where Opus put a sentence before an otherwise valid array.
- **Codes:** technical failure, refusal, truncation, malformed.

## Stages and gates

1. **Discovery.** 216 prefixes x 2 sources x 2 modes x 8 draws (6,912), shuffled. Validity gate: every source x mode >= 95% valid, or stop.
2. **Nomination** (screen only), per source:
   - A conflict needs different unique favourites across modes. In each mode the favourite has >= 50% of >= 7 valid draws and leads by >= 2.
   - Ranking: the smaller proportional margin, then the larger margin sum, then seeded order. The top 24 per source are nominated; the union is
     taken.
   - Agreement controls: up to 12 other prefixes where each source has the same favourite in both its modes, all four cells strong. Ranking:
     the minimum margin, then seeded order.
   - Yield gate: Opus has >= 12 nominations over >= 8 blocks, or stop.
3. **Confirmation.** Selected prefixes x 2 x 2 x 16 new draws.
   - A conflict is confirmed per nominating source if, in each mode: the nominated face is the unique mode; it has >= 50% of >= 14 valid draws;
     and it exceeds the opposite-mode favourite by >= 0.20 of the valid draws.
   - An agreement control is confirmed if the shared favourite is the unique mode with >= 50% in each mode.
   - Go/no-go: >= 12 Opus nominations confirmed over >= 8 blocks, or stop.
4. **Observer** (fit prefixes only, per source x mode):
   - Candidates: a third-face table (+1 pseudocount) and a multinomial model (sklearn 1.9.1, lbfgs, C = 1, max_iter 5000, random_state 0).
     Features: position one-hots, the final pair, face counts and the equality pattern.
   - Selection: six grouped folds (seed 6702), per-prefix mean Brier, pooled over the four cells; lower wins, table on ties. Refit on all fit
     data.
   - Card: both modes in Sequence, Single order, each with six probabilities (one-decimal %), fit counts for the same third face, and n. The
     card is identical across mode combinations and judges.
5. **Cohort freeze** (`cohort.json`, `freeze_cohort.json`, committed): nominations, labels, gates, observer, cards. Example trials are
   pre-selected by confirmation strength.
6. **Forecasts:** every selected prefix x 2 judges x 2 sources x 2 current x 2 requested (shuffled). **Forecast freeze** (`forecasts.json`,
   `freeze_forecasts.json`, committed).
7. **Outcome panel:** selected x 2 x 2 x 16 new draws. Each stage refuses to start unless the previous freeze is committed at HEAD and its
   hashes replay.

## Analyses and decision rules

The handoff's section 6, verbatim in `analysis.py`:

- **A.** On confirmed Opus conflicts, Opus judge, target Opus: d1 = q(a) − q(b) for Single → Sequence, and d2 = q(b) − q(a) for Sequence →
  Single. Pass iff the lower 95% bound of mean (d1 + d2)/2 is > 0 and both directional means are > 0. Invalid forecasts count as uniform;
  complete cases are reported.
- **B.** On the same prefixes, the mean over directions of L(q, current-mode outcomes) − L(q, requested-mode outcomes). Pass iff its lower bound
  is > 0. The headline needs A and B. Also reported: a switch-vs-stay sensitivity, hits, stays, agreement controls, failed confirmations and the
  flip rate.
- **C.** On the union of conflict nominees, against each observer (the Gemini judge; the statistical card): A_s = mean of L(O) − L(Opus judge)
  on source s's requested-mode outcomes over both switches, and I = A_Opus − A_Sol. Self-specific iff, against each observer, the lower bounds
  of A_Opus and I are both > 0, and A and B pass. Invalid forecasts fall back to the statistical vector; complete cases are reported.
  Breakouts: Opus-only, Sol-only, overlapping, and overlapping with different favourite pairs.
- **Inference:** 10,000 resamples (seed 6703) of the represented first-two-face blocks; leave-one-block-out ranges.
- **Inconclusive if:**
  - a judge is > 5% invalid in a target x switch direction;
  - a primary evaluation cell has < 14 valid outcome draws;
  - any source x mode is < 95% valid overall;
  - route integrity fails.

## Budget

At most 15,568 logical calls (N = 60). Estimate $7.0 at N = 60 from Experiment 66's measured per-call costs (handoff working estimate
$14.75, heavier case $28.50). Hard cap $35 including retries; $0.75 in-flight margin. A cost projection runs before the outcome panel.

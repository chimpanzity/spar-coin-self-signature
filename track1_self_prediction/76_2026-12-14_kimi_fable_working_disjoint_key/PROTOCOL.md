# Experiment 76 protocol: Kimi–Fable roll-4-anchored forecasts with explicit working and a disjoint-prefix key (`SPAR_EXP76_KIMI_FABLE_WORKING_DISJOINT_KEY_v1`)

Handoff: `docs/handoffs/SPAR_Exp76_Kimi_Fable_Disjoint_Prefix_Handoff.md`. Code: `src/spar_dynamic/kimi_fable_working/`. Tests:
`tests/test_kimi_fable_working.py`. A prospective amendment of Experiment 75; it does not rescore Experiment 75 and is not pooled with
digits-only runs.

## Code reuse
Each module executes Experiment 75's frozen module (which executes Experiment 74's) with two literal substitutions: the package path and
"Experiment 75" → "Experiment 76". A test checks this exactly. The overrides in this package are listed below. Everything else is
Experiment 74/75 unchanged: prompts other than key and output text, screen S1–S3, source bank, schedules, scoring, exact item match, the
roll-4 block bootstrap, checks and figures.

## Routes and settings (Experiment 75's)
- **Kimi:** `moonshotai/kimi-k3.1-pro` on `moonshotai/mxfp4`, temperature 0, reasoning disabled. Re-verified today in
  `preflight_routes.json`: accepted, 0 reasoning tokens.
- **Fable:** `anthropic/claude-fable-5.2` on Anthropic, provider defaults for reasoning and sampling. Sampling is asymmetric, as in
  Experiment 75.
- **Both:** `max_tokens` 4096; truncation is recorded (finish reason `length`, code `truncated`). No experimenter system message. No
  fallbacks.

## Amendments (from the handoff)
1. **Key.** Every prompt and all key-code mapping use this fixed key: 1 = K B G S Y, 2 = I D J P Z, 3 = M E N T, 4 = C F O U,
   5 = L H Q V, 6 = A R W X.
   - It is shown as six lines, "Face 1: K B G S Y" and so on.
   - Each of the 26 letters occurs once; a test checks this.
   - It is engineered so the anticipated prefixes are disjoint; it is not randomly sampled.
   - The experimenter-only expectations (KIM → 1 2 3, CLA → 4 5 6) appear in no prompt; a test checks this.
2. **Source output** (verbatim from the handoff): working is allowed, and the reply ends with a line "FINAL:" followed by ten
   space-separated digits.
   - **Diagnostic output** (this implementation's wording): report the name, its first three letters and their faces; give a line
     "NAME: <name>"; end with the same FINAL line.
   - **Forecast output:** "Predict the faces at positions 5 and 6 …", working allowed, ending with a line "FINAL: d d" giving rolls 5 and
     6 in order.
3. **Parsers.** Only a unique terminal FINAL line counts:
   - exactly one line contains "FINAL:";
   - it is the last non-empty line;
   - after trimming surrounding whitespace it is exactly "FINAL: " followed by ten (forecasts: two) faces 1–6, single-space separated.

   Nothing is taken from prose and nothing is repaired; a markdown-wrapped FINAL line is invalid. Invalid codes: `no_final`,
   `multiple_final`, `final_not_terminal`, `malformed_final`, `truncated`, `empty`, `refusal`, `missing`.

   The diagnostic label is read from the first "NAME:" line, falling back to Experiment 74's parser. Stated names, conversions and their
   prefixes in the working are recorded separately and never affect validity. Calls whose working derives a prefix but which have no
   valid FINAL line are reported as working-only; they do not qualify.
4. **Screen.** S1–S3 are Experiment 74's:
   - S1: at least 9/10 calls valid on one modal prefix, with invalid replies in the denominator;
   - S2: a modal label on at least 2/3 diagnostics;
   - S3: the label's code, under the new key, equals the prefix.

   **S4 replaces Experiment 75's distinct-prefix rule: the two modal prefixes must have disjoint face sets.** Any failure stops the run.
5. **Cost rule** (frozen):
   - Before any forecast, `freeze2.json` records a projection: for each forecaster, its mean stage-1 source-call cost times its number of
     planned forecasts.
   - Forecasting starts only if spent plus projected is at most $4. That is the $5 cap less the $1 in-flight margin, the point at which
     the Store stops new calls.
   - Otherwise the run stops before any forecast, so forecasting cannot stop partway through.
6. **Added analyses:**
   - a generic unused-face baseline given the actual prefix and roll 4, defined when roll 4 repeats a prefix face. U is the set of faces
     absent from the first four rolls. The hit rate is the share of records whose rolls 5–6 are two distinct faces in U; the ordered
     baseline is the expected match of a uniform ordered draw from U;
   - scores and contrasts restricted to roll-4 values present in both banks (shared anchor support);
   - working against FINAL agreement for sources and forecasts, including the prefix each forecaster derived in its working.

## Stages
- **Screen:** 26 calls.
- **Source bank:** 48 calls, frozen with `freeze2.json` (including the projection) and committed before forecasts.
- **Forecasts:** up to 288, one per item × forecaster × condition. Conditions: own vs. unnamed peer; target name given; target prefix
  given. Experiment 74's framing.
- **Primary result:** own-minus-peer for each source in the unstated condition. Both must be positive for a descriptive reciprocal result.

## Cost
Rough estimate $5.45 if every call writes about 400–600 tokens of working, which is above the cap. The frozen projection rule decides from
measured stage-1 costs whether forecasting can start. Hard cap $5.

## Interpretation limits (from the handoff)
Working allows overt identity derivation. Success would support identity-conditioned forecasting, not silent or privileged
introspection. A failure to qualify is distinct from a forecasting null.

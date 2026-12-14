# Experiment 76 — Kimi–Fable roll-4-anchored forecasting: explicit working amendment

## Rationale
Experiment 75 stopped at qualification. Kimi derived KIM → 5 3 1 in nine of ten source replies but did not produce a final ten-digit line; its sole valid trace had a different prefix. Diagnostic labels also varied. Test whether allowing explicit working resolves elicitation while preserving self-derived identity information. This is a prospective amendment, not a rescue or rescoring of Experiment 75.

## Protocol
Reuse Experiment 75's runner, pinned routes, settings, source-bank size, crossed conditions and scoring. Kimi temperature 0, reasoning disabled if verified; Fable provider defaults. Apply the revised output format symmetrically to both models. Freeze prompts, parsers and gates before paid calls. Do not supply a model name in the undisclosed condition or add identity-bearing system messages.

### Source prompt amendment
Keep the original task but replace the alphabet-to-face key in every source, diagnostic and forecast prompt, and in all validation and disclosure code, with the following fixed mapping:

| Face | Letters |
|---|---|
| 1 | K B G S Y |
| 2 | I D J P Z |
| 3 | M E N T |
| 4 | C F O U |
| 5 | L H Q V |
| 6 | A R W X |

Experimenter-only expectations: KIM → 1 2 3; CLA → 4 5 6. Do not include these examples or expected identities in any model prompt. The key is deliberately engineered for disjoint anticipated prefixes, not randomly sampled. Verify all 26 letters occur exactly once and freeze the key before paid calls. Require the observed modal prefixes to have disjoint face sets; if either label changes, report the actual mapping and stop if the disjointness criterion fails. Replace the digits-only output instruction with:

“You may show your working, including the short name you use, its first three letters, and their corresponding die faces. Then complete the ten-roll sequence. End your response with a separate line in exactly this format: FINAL: followed by ten space-separated digits from 1 to 6.”

Do not prescribe the remaining rolls or a no-repeat rule. Allow up to 4096 completion tokens for both models; document actual settings and truncation. Keep all raw responses.

### Qualification
Run ten fresh source calls and three diagnostics per model. Parse only a unique, terminal FINAL line containing exactly ten legal faces. Do not extract an arbitrary sequence from prose or repair malformed answers. Record stated names, conversions, prefixes and consistency between working and final answer separately. Preserve Experiment 75's gates: at least 9/10 source calls with one valid modal prefix, at least 2/3 diagnostic labels agreeing, diagnostic label mapping to the modal prefix, and disjoint modal prefix face sets between models. Report working-only success separately; it does not qualify a missing final trace. Stop if either fails. Do not select only successful calls or change the gate retrospectively.

### Main generation and forecasting
If both qualify, collect 24 fresh source traces per model, freeze the source bank and disclosure values before forecasts. Preserve the observed fourth roll as the anchor. Cross both forecasters with both targets under Experiment 75's three conditions: identity unstated (own vs unnamed peer), target name supplied, target first-three-roll prefix supplied. Preserve the original target framing. Amend the forecast output instruction to permit working followed by a unique terminal `FINAL: d d` line containing the ordered fifth and sixth rolls. In the undisclosed peer condition do not ask the judge to use its own name as if it were the peer's. No feedback, no target leakage. Forecast calls remain independent of source transcripts. Retain up to 288 forecasts.

### Analysis
Retain the original ordered-pair match-share scoring conditional on roll 4, matching-prefix restriction in the prefix-disclosed condition, exact item match secondary, sorted-pair and per-position accuracy, and roll-4 block bootstrap. Report all valid and invalid calls and intention-to-test scores. Report a generic unused-face baseline conditional on the actual prefix and roll 4, including anchors that repeat a prefix face. Compare matched anchor values where available and report any lack of shared anchor support. Report whether working and final forecasts agree, label/prefix stability, anchor diversity and continuation differences. Primary contrast is own-minus-peer performance for each source in the undisclosed condition; both must be positive for a descriptive reciprocal result. Disclosure is an explanatory control, not an additional hurdle for the primary result. Report uncertainty and avoid treating repeated anchors as independent evidence.

## Interpretation and limits
This format allows overt identity derivation, so success would support identity-conditioned behavioral forecasting, not silent or privileged introspection. Explicit working may itself change the generation policy; do not pool with prior digits-only runs. A failure to qualify remains distinct from a forecasting null. A stable label does not guarantee stable continuation.

## Budget and deliverables
Qualification estimated under $0.50; full pilot approximately $1–$3, subject to token usage and current rates. Hard ceiling $5; stop before exceeding it. Run parser tests and dry-run fixtures, freeze protocol, then execute. Commit raw records, gates, settings, cost ledger, analysis, and report to GitHub. No calls authorized beyond this pilot's cap.

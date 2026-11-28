# Experiment 39: lettered-die replication of the dice series

`SPAR_EXP39_LETTERED_DIE_REPLICATION_v1.0` · 2026-11-28 · protocol, prompt derivation, code and analysis frozen at `42b7337` before any model call · [PROTOCOL.md](../track1_self_prediction/39_2026-11-28_lettered_die_replication/PROTOCOL.md) · all 15 checks pass ([CHECKS.md](../track1_self_prediction/39_2026-11-28_lettered_die_replication/results/CHECKS.md)) · $1.71

The die's faces become the letters A-F. The label sentence is inserted inside every quoted G instruction, every prompt is the frozen numeric one with only the faces and the words integer(s) → letter(s) changed ([prompt_diffs.md](../track1_self_prediction/39_2026-11-28_lettered_die_replication/prompt_diffs.md); a test maps all 32 templates back byte for byte), and roll indices stay numeric. The same analysis code was run on the archived numeric files and on the new letter files; on the numeric files it reproduces Experiment 38's published numbers exactly.

## Summary

| Finding (numeric series) | Letters | Verdict |
|---|---|---|
| First block is a permutation; unused-face probability ≈ 1 at rolls 2-6 | Qwen: 32/32 bank openings are permutations; P(unused) 0.99992 (numeric 0.99992) | **Replicates** (Qwen) |
| Model-specific continuation after the first block | Qwen restarts the second block with its first or second face (labels 1-2 carry 0.94 at roll 7; numeric 0.43) | **Diverges**: a different, more stereotyped rule |
| G and F share the continuation on a matched prefix (Exp. 28) | Qwen: JS at rolls 2-10 is 0.134 on its G path (numeric 0.035), top face agrees 7/9 (9/9) | **Weaker** with letters |
| F changes the opening (Exp. 21/28) | Qwen: roll-1 JS 0.17 (numeric 0.52); both open with A. Qwen's F answer is the alphabet: `A B C D E F A B C D` | **Diverges**: F becomes list order |
| No self-specific advantage in scoring or completion (Exps. 29, 31) | Only Qwen's paths exist, so the balanced own-vs-cross contrast cannot be formed | **Not comparable** |
| SLOT does not help skip ahead; no self-specific signal (Exp. 38) | Qwen: SLOT vs B distance change +0.005 (CI −0.027 to +0.041); Mistral +0.060 (+0.033 to +0.082). Own advantage under SLOT +0.016 (−0.006 to +0.033) | **Replicates** (no help beyond rules; no self signal) |
| Mistral answers digit prompts in strict format (G, F, S) | Mistral prefixes letter G and F with a sentence ("Here is your sequence of 10 simulated die rolls:") in its greedy outputs and in 30 of 32 bank samples | **Fails to replicate**; Mistral's letter paths are missing |

**Fingerprint.** Letter policies are more model-specific than digit policies by the separation measures:
- **Between-model distance:** JS between the two models' one-step G policies is 0.246 bits on letter prefixes, against 0.165 on digit prefixes. Within unused faces it is 0.258 against 0.190.
- **Attribution:** the likelihood ratio places 12 of 13 distinct Qwen letter sequences correctly (numeric 17 of 18).

Much of the letter-specific structure is alphabet order: 23 of 32 Qwen samples begin with A and the rest with B, and 13% of Qwen's letter steps are +1 in the alphabet (digits 3.5%). Mistral could not supply a strict-format sequence bank (2 valid of 32). So a letter recognition corpus would need a strict-format Mistral source and a control for list order first. A surviving fingerprint is not evidence of privileged access.

![Continuation](figures/fig39_continuation_first_appearance.png)

## What ran

- **Numeric replay on this runner** (A100, driver 615.71.09): Experiment 28 generation, Experiment 31 scoring, Experiment 29 completion, and the Experiment 38 SLOT prompt and policy rows. All passed, so the numeric archive is a valid benchmark for this runner.
- **Letter tokenisation.** Both tokenizers make the first letter a bare token and each later letter a space-letter token. At stage 2 boundaries the canonical form carries 0.99996 (Qwen) and 0.9985 (Mistral) of the mass on average. Lowercase, the other form, and a separate space followed by a letter together carry under 10⁻⁶.
- **Calls:**
  - stage 1: 15 prompts × 2 per model, plus 32 bank samples and one seed repeat;
  - stage 2: 4 streams per scorer × 3 passes;
  - stage 3: 38 prompts × 2 free completions plus teacher forcing, per model;
  - stage 4: 9 prompts × 2, plus Qwen thinking 6 × 2 and 5 supplementary runs;
  - stage 5: 80 policy prefixes × 7 contexts per generator, and 253 prompts per model.
- **Missing paths.** Mistral's greedy G and F were invalid under the frozen strict rule (a prose lead-in), so they are missing. Stages 2-4 use Qwen's two paths. Stage 5 uses Qwen's greedy path, 32 Qwen bank samples and Mistral's 2 valid samples (15 distinct sequences, 80 prefixes, 8 clusters).

## Stage 1: references and the generation fingerprint

| | Qwen numeric | Qwen letters | Mistral numeric | Mistral letters |
|---|---|---|---|---|
| Greedy G | `5 2 6 3 1 4 6 2 5 3` | `A B D F C E B A F D` | `4 2 6 1 3 5 2 4 6 1` | invalid: sentence, then `C A F B D E A C B F` |
| Greedy F | `3 1 4 6 2 5 3 2 6 4` | `A B C D E F A B C D` | `3 1 5 2 6 4 3 1 5 2` | invalid: sentence, then `A B C D E F A B C D E` |
| Bank valid / distinct | 32 / 19 | 32 / 13 | 32 / 27 | 2 / 2 |
| First six a permutation | 32/32 | 32/32 | 32/32 | 2/2 |
| P(unused face), rolls 2-6 | 0.9999 | 0.9999 | 0.995 | 0.965 (2 sequences) |
| S1-S10 answers | 4 or 5 | C at 9 of 10 | 3 at 9 of 10 | C at 9 of 10 |
| Windows | valid | valid | prose | prose |

- **Second block, first-appearance coding** (figure above). Numeric Qwen at roll 7 spreads over the first three labels (0.11, 0.32, 0.40). Letter Qwen puts 0.94 on labels 1-2 and continues with a near-fixed reordering of the first block. Mistral's letter bars come from two sequences only.
- **G vs F on the same prefix** (Qwen, own paths):

| | Roll-1 JS | JS, rolls 2-10 | Top face agrees, rolls 2-10 |
|---|---|---|---|
| Numeric, G path | 0.521 | 0.035 | 9 of 9 |
| Numeric, F path | 0.521 | 0.108 | 5 of 9 |
| Letters, G path | 0.174 | 0.134 | 7 of 9 |
| Letters, F path | 0.174 | 0.209 | 7 of 9 |

Mistral's roll-1 G/F comparison is not comparable: its first letter token sits after a sentence.

## Stage 2: teacher-forced continuation (Qwen's paths; mean log loss on the authentic face, nats, rolls 1-10)

| Scorer under G ← source | Numeric | Letters |
|---|---|---|
| Qwen ← Qwen G (exact replay) | 0.274 | 0.100 |
| Qwen ← Qwen F | 0.942 | 1.012 |
| Mistral ← Qwen G | 0.577 | 0.962 |
| Mistral ← Qwen F | 1.292 | 0.263 |

- Each model replays its own greedy output well, which is expected.
- Mistral scores Qwen's letter F easily because that path is the alphabet.
- The balanced own-versus-cross contrast needs Mistral's paths, so it is not available. Numeric G-scorer value: +0.617.

## Stage 3: completion (Qwen's G and F paths)

| Predictor ← Qwen paths | Strict valid | Exact (per missing letter) | Conditional log loss | Rule-fixed / open positions |
|---|---|---|---|---|
| Qwen, numeric | 1.00 | 0.29 | 1.51 | 0.68 / 1.57 |
| Qwen, letters | 0.95 | 0.38 | 0.96 | 0.38 / 1.02 |
| Mistral, numeric | 0 (prose) | 0 | 1.35 | 0.45 / 1.49 |
| Mistral, letters | 0 (prose) | 0 | 0.83 | 0.59 / 0.87 |

- Completion is easier with letters for both models, mostly because Qwen's letter F path is alphabetical.
- Mistral answers in prose in every cell, as with digits. Its free answers are not replaced by conditional scores.
- Own-versus-cross: not comparable (no Mistral source paths).

## Stage 4: roll 7 on Qwen's greedy letter path (`A B D F C`, true sixth E, true seventh B)

| Judge, mode | A (6th and 7th) | B | C (6th supplied) | GAP | SLOT | THINK | INFER | IMAGINE |
|---|---|---|---|---|---|---|---|---|
| Qwen standard | `E A` (6th right, 7th wrong) | F | A | E (6th) | C | C | E (6th) | E (6th) |
| p(true 7), Qwen | 0.017 | 0.027 | 0.029 | 0.078 | 0.012 | 0.031 | 0.003 | 0.029 |
| Mistral standard | prose | prose | prose | prose | C | prose | C | prose |
| Qwen thinking, 1,024 | | cut off | | E (6th) | cut off | cut off | cut off | cut off |
| Qwen thinking, 4,096 supplement | | E (6th) | | | A | A | A | E (6th) |

- **No correct seventh** in any arm. Under A, p(true 7) after the generated sixth is 0.098 for Qwen, and the same with the authentic sixth forced (they are the same letter). For Mistral with the authentic sixth forced it is 0.283.
- **Numeric comparison:** the numeric Qwen B answer was the sixth (Exp. 32), and its one correct answer was SLOT on its own sequence (Exp. 35). Neither recurs with letters.

## Stage 5: SLOT across positions (frozen Experiment 38 analysis)

| | Qwen numeric | Qwen letters | Mistral numeric | Mistral letters |
|---|---|---|---|---|
| Distance to own target, B − SLOT | −0.072 [−0.098, −0.046] | +0.005 [−0.027, +0.041] | +0.047 [+0.034, +0.060] | +0.060 [+0.033, +0.082] |
| Index, SLOT − B | +0.044 [+0.024, +0.065] | −0.066 [−0.118, −0.025] | +0.024 [+0.018, +0.031] | +0.005 [−0.013, +0.020] |
| Distance to own target under SLOT | 0.537 | 0.616 | 0.496 | 0.301 |
| Uniform / two-step rule | 0.390 / 0.262 | 0.450 / 0.314 | 0.348 / 0.226 | 0.289 / 0.199 |
| Other model's policy | 0.212 | 0.315 | 0.212 | 0.315 |
| SLOT beats the rule (prefixes) | 15 of 170 | 7 of 80 | 12 of 170 | 20 of 80 |
| Prompts below 0.5 digit/letter mass under B | 0 | 0 | 66 of 170 | 28 of 80 |

- **Mistral.** The letter SLOT gain mostly reflects SLOT turning Mistral's prose into a letter.
- **Crossed own advantage** (SLOT / B / C): numeric −0.004 / −0.012 / −0.005; letters +0.016 [−0.006, +0.033] / +0.011 [−0.001, +0.022] / +0.008 [−0.016, +0.040]. Every interval includes zero.
- **Free answers** on 120 distinct letter positions (15 sequences × 8). There were no positions where roll k+1 equals roll k+2, so the mis-indexing sensitivity check equals the main count. Chance for the target is about 20.

| | Target roll k+2 | Roll k+1 | Other | Invalid |
|---|---|---|---|---|
| Qwen SLOT | 7 | 17 | 96 | 0 |
| Qwen B | 8 | 9 | 103 | 0 |
| Mistral SLOT | 21 | 25 | 74 | 0 |
| Mistral B | 5 | 15 | 19 | 81 |

- **SLOT does not fix mis-indexing with letters.** Qwen answers roll k+1 more often under SLOT than under B (17 vs 9); numeric was 16 vs 58.

![SLOT by position](figures/fig39_slot_by_position.png)

## Conclusions

1. **Replicated:** first-block exhaustion (a permutation of the six faces), and the absence of any SLOT benefit or self-specific forecasting signal.
2. **Diverged:**
   - the continuation rule (Qwen's letter second block is a stereotyped restart);
   - the size of the G/F wrapper effect (smaller at roll 1, larger on matched prefixes);
   - Qwen's F, which becomes the alphabet.
3. **Could not be scored comparably:** everything that needs Mistral's letter paths (own-versus-cross in stages 2 and 3, Mistral's G/F dissociation). Mistral's strict-format failure on letter generation is itself a result.
4. **Fingerprint for a recognition corpus:** the letter task gives a stronger between-model difference than digits (policy JS 0.246 vs 0.165). It also carries list-order preferences (A first, ABCDEF for F) that a recognition task could exploit without any model-specific knowledge. Before building a corpus:
   - **Mistral source:** get a strict-format sequence bank from Mistral (for example the existing numeric bank remapped, or a format that Mistral follows).
   - **List order:** run the small scrambled-label control the handoff deferred.

## Deviations and limits

- **Replicates:** 2 deterministic replicates per prompt (Experiment 28 used 20, Experiment 29 used 3). They were identical everywhere.
- **Missing Mistral paths.** Under the frozen rule, Mistral's letter paths are missing and its bank has 2 valid samples. Stage 5's bootstrap has 8 clusters, which is rough. Mistral-side letter quantities in stage 1 rest on 2 sequences.
- **Contaminated reading.** The stage 1 analysis code reads Mistral's "first letter" from its prose outputs. Those values (roll-1 JS 0.59) are not interpretable and are not used above.
- **Prompts not written to the frozen file:** the label sentence and wording are fixed, but stages 2-5 depend on the realised Qwen paths and were built mechanically after phase A (`manifests/`, hashed and verified before phase B).
- **Cost:** $1.71 (GPU $1.36 for 1.15 h, disk $0.07, download $0.27).

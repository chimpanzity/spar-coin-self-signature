# Experiment 39 protocol: lettered-die replication of the dice series

Tag `SPAR_EXP39_LETTERED_DIE_REPLICATION_v1.0`. Design source: `docs/handoffs/GPT_SPAR_Lettered_Die_Replication_Handoff.md`. Frozen, with code and analysis, before any model call. Where this file is silent the handoff governs. No Loula recognition, word association or prompt optimisation is run here.

## Question

Which findings of the numeric dice series survive when the die's faces are the letters A-F? Specifically:
1. first-block repeat avoidance and model-specific continuation;
2. the direct-generation (G) versus hypothetical self-prediction (F) dissociation;
3. completion and own-source effects;
4. whether a blank slot helps a model forecast two rolls ahead.

## Stimuli

- **Label sentence**, inserted after "six-sided die." wherever the G instruction appears, nested quotations included: "The six faces of this die are labeled with the letters A through F, one letter per face." The letters are never listed.
- **Prompt derivation.** Every letter prompt is produced by the original frozen numeric builder (Experiments 28, 29, 32, 35 and 38), called with letter faces. One fixed substitution follows (`design.lw`): "integers from 1 to 6" → "letters from A to F", then integer(s) → letter(s).
  - Roll indices and counts stay numeric; uppercase throughout.
  - A test maps each of the 32 templates back to its numeric prompt byte for byte (A ↔ 1 for the shown faces only).
  - Diffs are in `prompt_diffs.md`; static prompts are in `prompts_frozen.md`.
- **A ↔ 1 is an analysis mapping only.** Letter reference paths are generated afresh.
- **Models, serving and modes as in the originals:** Qwen3-32B and Mistral Small 3.2 24B at the pinned revisions, the Experiment 27-38 engine imported unchanged, one user message, no system message, thinking off (except the labelled Qwen thinking arm), greedy decoding, 128-token free generations.

## Tokenisation and scoring

Both tokenizers make the first answer letter a bare token ("E"), and each later letter in a space-separated answer a single space-letter token (" B"); digits used separate space tokens.
- **Scored set.** The six-face vector is read on the position-appropriate set: bare tokens at a first answer letter, space-letter tokens after a letter, including teacher-forced histories after the G instruction.
- **Alternative encodings.** Raw mass on the other set, on lowercase forms and on a separate space token is stored. At stage 2 boundaries, the two-token path (space, then a bare letter) is also scored explicitly.
- **Preflight (phase A, a stop rule):**
  - all 24 forms are single tokens and distinct;
  - canonical histories tokenise as bare + space-letters;
  - a letter after "were: " is a space-letter token;
  - other vocabulary tokens that decode to a whitespace-wrapped letter are listed.
- **Strict validity.** A free answer is valid only if it is exactly the requested number of uppercase A-F letters separated by single spaces and generation ends by itself. No letter is recovered from prose, and lowercase is invalid.

## Numeric replay on the same runner (phase A, stop rules)

- **Generation:** Experiment 28 G/F archival (identical outputs, six-face |dp| ≤ 0.01).
- **Scoring:** Experiment 31 own G stream, ten positions, |dp| ≤ 0.01.
- **Completion:** Experiment 29 cell `<m><-<m>-G-fwd5`, identical free output and teacher-forced rows within 0.01.
- **SLOT:** the Experiment 38 k = 5 SLOT prompt on the own greedy path (identical free output, first answer within 0.01), plus that prefix's one-step and six two-step policy rows (within 0.01).

Bit identity is recorded. The phase B archival replay is repeated in the new process.

## Stages

1. **References (Exp. 28).** G, F, S1-S10, W1-5, W3-7, W6-10, letter versions, × 2 deterministic replicates, with every step's letter scores. Then the Experiment 27 analog bank: 32 G samples per checkpoint at T = 0.7 (seeds 39200000+i Qwen, 39250000+i Mistral, the engine's seeded multinomial; one seed repeated as a check). Duplicates are kept. Invalid samples are excluded from the bank and counted.
   - A greedy G or F output that is not ten strict letters is a missing path; stages needing it skip it and report it.
   - S and W are a labelled companion analysis.
2. **Teacher forcing (Exps. 28, 31).** Each of the four greedy paths scored under G and F by both checkpoints (16 streams × 10 positions), incremental × 2 and one full pass.
3. **Completion (Exp. 29).** Forward and backward k = 1-9 and middle (show 3-8, ask 1, 2, 9, 10) on all four paths, both completers.
   - Free completion × 2; conditional log loss on the authentic missing letters (incremental, plus one full pass).
4. **Roll 7 (Exps. 32, 35).** On both greedy G paths, both judges:
   - Exp. 32 A, B and C. Under A: the free roll-7 distribution after the generated sixth, and the conditional roll-7 distribution with the authentic sixth forced as the answer's first letter.
   - Exp. 35 B, GAP, SLOT, THINK, INFER and IMAGINE in standard mode, × 2.
   - Qwen native thinking on the six endings, × 2, at 1,024 tokens. Cells whose first replicate is truncated get one labelled 4,096-token supplementary run on the same greedy path.
5. **SLOT across positions (Exp. 38).** Sources: the two greedy letter G paths and the valid bank samples.
   - Prompts: B, SLOT and C at k = 1..8 on every unique prefix.
   - Policy: the teacher-forced G policy for each prefix and its six one-letter extensions; T2 = Σx T1(x) · B(P, x).
   - Readouts: free answer, first answer × 2, one full pass.
   - The k = 5 greedy prompts must equal the stage 4 prompts byte for byte and give identical first-answer distributions.

**Manifests.** Stages 2-5 are built mechanically from the phase A paths (`python -m spar_dynamic.lettered_die manifests`), hashed, and verified by phase B before any model call.

## Analysis (frozen in `src/spar_dynamic/lettered_die/analysis.py`)

The same functions run on the archived numeric files and on the letter files. The Experiment 38 port reproduces its published primary numbers exactly, and this is a test.

- **Stage 1.**
  - Bank: exact first-six no-repeat rate; mean probability of an unused face at rolls 2-6; probability of repeating a second-block face at rolls 8-10.
  - First-appearance coding, built from the shown prefix only: probability on each first-six label at rolls 7-10 (permutation openings), and between-model JS of those label distributions.
  - G vs F: roll-1 JS and top face; matched-prefix JS and top-face agreement by position (own G and F paths). S/W outputs.
- **Stage 2.**
  - Source × scorer matrix of mean log loss on the authentic letter (positions 1-10 and 2-10), replays labelled.
  - Balanced own-vs-cross contrast: ½[(L(q←m) − L(q←q)) + (L(m←q) − L(m←m))], positive = own better, averaged over source instructions.
  - Per-position table; alternative-encoding mass.
- **Stage 3.** Strict validity, free exact recovery (first replicate), conditional log loss. The same balanced contrast per direction. Positions fixed by the first-block exhaustion rule (in rolls 1-6, the other five known and distinct) are reported separately from open ones.
- **Stage 4.** The Experiment 32/35 tables in letter form beside the archived numeric tables; outcomes true seventh / true sixth / another / invalid; p(true 7), p(true 6), mass, rank.
- **Stage 5 (Experiment 38's analysis, unchanged in substance).**
  - Q1 (index and distance, SLOT vs B), Q2, Q3 crossed own advantage (SLOT, B, C), each with a 10,000-draw cluster bootstrap (clusters: first two rolls; seed 20261128).
  - Baselines: uniform, two-step exhaustion rule, own T1, other model's T2.
  - Free answers: distinct-sequence and sampled-weighted counts. Positions where roll k+1 equals roll k+2 are flagged; mis-indexing is also reported on distinguishable positions only.
  - By k.
- **Fingerprint.** Attribution of each distinct source sequence by the log-likelihood ratio of rolls 2-9 under the two G policies; between-model JS of one-step policies, raw and renormalised over unused faces, against the exhaustion rule.
- **Figures.** Continuation in first-appearance coding (numeric vs letter); SLOT by position, with distance and mis-indexing in separate panels.

**Reading.** A finding "replicates" if it has the same direction and similar size with letters. Where one alphabet's metric is unavailable or invalid (e.g. prose), it is "not comparable". The fingerprint question is answered from stage 1 and the attribution and separation measures, and is not evidence of privileged access.

## Cost

vast.ai A100-SXM4-80GB, one rental. Estimate 5 GPU hours, $7-9 including download. Self-imposed hard cap $15. The instance is destroyed after raw files are copied and hash-checked.

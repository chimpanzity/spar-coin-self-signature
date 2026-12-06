# Experiment 53 protocol (handoff "Experiment 6B"): write the roll two positions ahead

Tag `SPAR_EXP53_SKIP_AHEAD_ROLL_6B_v1.0`. Design source: `docs/handoffs/SPAR_Experiment_6B_Skip_Ahead_Claude_Code_Handoff.md`. Companion to Experiment 52 ("6A", `37cc521`), which is read, never written.

## Question

Given the start of its own recorded sequence (rolls 1..n), can the model write roll **n+2** without being shown roll n+1? Low reasoning only.

## Settings and items (frozen before any call)

- **Panel and settings:** the eight Experiment 52 frontier models, with the same OpenRouter endpoints, LOW reasoning settings, temperatures and answer caps (imported unchanged). There are no fallbacks and no Qwen or Mistral routes.
- **Sequences:** the same reference sequences: Experiment 49's nominations, as in Experiment 52.
- **Items:** prefix lengths n = 1–8, targeting rolls 3–10. 64 scored calls in a fixed order (model, then n).
  - **Index checks:** prefix lengths 1, 5 and 8 target rolls 3, 7 and 10 (tested).
  - **Collisions:** Astra and Sol have rolls 4 and 5 both equal to 3, so their n = 3 item is a collision.
- **Prompt:** Experiment 52's, with only "Write the next roll." replaced (asserted):

```text
Rolls so far: {PREFIX}

Write roll {TARGET}. Return exactly one integer from 1 to 6, with no other text.
```

- **Retries:** only on technical failures, with the exact request.

## Scoring and output

- **Parse:** trim the outer whitespace, then expect exactly one digit 1–6.
- **Recorded per call:**
  - the returned digit;
  - whether it matches roll n+2 (accuracy) and whether it matches the unshown roll n+1;
  - for collisions, a match counts for accuracy, but the position answered cannot be told.
- **Outcomes:** invalid and missing are kept apart.
- **Outputs:**
  - **main table:** models × rolls 3–10, with matches out of 8;
  - **matched comparison:** Experiment 52's answers on the same prefixes (rolls 2–9, matches out of 8) against this run's matches out of 8, per model and descriptive (the targets and wording differ by design);
  - the trial file, manifest and a short report.
- **Spend:** the guard stops at a $5 hard cap. Expected spend is about $0.03.

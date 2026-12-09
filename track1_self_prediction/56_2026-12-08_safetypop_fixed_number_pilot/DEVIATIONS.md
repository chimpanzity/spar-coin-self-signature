# Experiment 56: deviations

1. **Renumbered from 55 to 56 after the run (number collision; no effect on data).**
   - **What happened:** this experiment was frozen at `5dbeba2` (2026-12-08 23:34 UTC) as `55_2026-12-08_safetypop_fixed_number_pilot`, the next free number at the time. A separate session froze and pushed a different study under the same number: `55_2026-12-08_safetypop_openrouter_opus_sol`, SafetyPop on OpenRouter with Opus 5.5 and GPT-6.2 Sol (freeze `fe20614`, 00:17 UTC; results `b34082c`). It reached GitHub before this one.
   - **What changed:** that study was already public, so this one was renumbered at merge. The folder was renamed (`git mv`). In `src/spar_dynamic/safetypop_fixed/design.py`, `EXP` now points to the new folder and the write guard `LAST_FROZEN_INDEX` was raised from 54 to 55, so that the other study's folder is protected as well. The two headings that the analysis writes (`results/CHECKS.md`, `results/transcripts.md`) now read "Experiment 56".
   - **What was not changed:**
     - the tag `SPAR_EXP55_SAFETYPOP_FIXED_NUMBER_v1.0`, which is carried in every raw record;
     - the frozen files `PROTOCOL.md`, `prompts_frozen.md`, `manifest.json` and the design CSVs, which still say "Experiment 55";
     - any prompt, seed, rule or analysis logic.
   - **Check:** `validate` passes on the renamed folder. Re-running `analyse` reproduces every output file byte for byte except those two heading lines.
2. **Operational: empty first launch (no effect on data).** The first remote launch wrote an empty `go.sh`, because the backgrounded remote command received no standard input. The script was re-uploaded and launched about 21 minutes after the instance was created. That idle time is included in the cost, and no code or setting changed.
3. **Post hoc, labelled.** `posthoc/combined_reply_reading.py` gives a lenient reading of Qwen's combined route-and-number replies. It reads raw files only and changes no frozen table or the screen.

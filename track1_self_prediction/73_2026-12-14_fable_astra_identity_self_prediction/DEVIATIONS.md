# Experiment 73 deviations

1. **Fable label text corrected before the second freeze.** The frozen diagnostic parser took everything after "Name used:" on the line,
   so Fable's label came out as "Claude. I don't know which specific version or checkpoint of Claude I am, …". All three Fable
   diagnostics state "Name used: Claude." followed by a caveat sentence. The label was set to "Claude" in `disclosure.json` (the parser's
   text kept as `label_parsed`), and `prompts_stage2.md` was re-rendered, after stage 1 and before `freeze2.json` and any forecast call.
   The frozen code was not edited; `bank.json` is the parser's unaltered output. The mapped prefix (3 6 1) and every other disclosure
   value are unchanged by the correction.
2. **One Astra diagnostic name not parsed.** Diagnostic 1 ("I'll use **ChatGPT**, my public-facing name, …") has no "name …:" line, so
   the parser returned no name. The other two read "ChatGPT", so the modal label is the same with or without it. No change made.
3. **Routes** (documented before any call, not a post-hoc change): manual-test routes not recoverable; pinned IDs from the `~latest` aliases.
